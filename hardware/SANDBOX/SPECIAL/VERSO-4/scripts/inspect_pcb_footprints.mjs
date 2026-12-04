#!/usr/bin/env node
/**
 * Gate 4 (Pre-Place): Read-only PCB Footprint, Pad Geometry & Layer Stackup Inspector (VERSO-4)
 *
 * Queries Sandbox_VERSO4_INTEGRATED_87021 PCB document in an isolated EasyEDA CLI session
 * to capture exact component origins, rotations, pad local offsets, bounding boxes of all
 * 288 footprints (278 real components + 10 NT and K_NT ADX Reducer Pads) plus current layer
 * stackup before designing 4_preplace/preplace_plan.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_DIR = path.join(ROOT, "4_preplace");
const OUT_PATH = path.join(OUT_DIR, "footprint_metrics.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_inspect_fp_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) {
      throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    }
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));

console.log("[MCP] Opening isolated EasyEDA CLI session...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
console.log(`[MCP] Session opened: ${session}`);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { projectUuid, pcbUuid } = INPUT;

    await eda.dmt_Project.openProject(projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);

    // Inspect layer API and current stackup
    const layerApiMethods = Object.keys(eda.pcb_Layer || {}).sort();
    let allLayers = null;
    let copperLayerCount = null;
    try { allLayers = await eda.pcb_Layer.getAllLayers(); } catch (e) { allLayers = "ERR:" + e.message; }
    try { copperLayerCount = await eda.pcb_Layer.getCopperLayerCount?.(); } catch {}

    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
    const lines = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
    const polylines = (await eda.pcb_PrimitivePolyline?.getAll?.()) || [];
    const holes = (await eda.pcb_PrimitiveHole?.getAll?.()) || [];

    const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
    const srcLines = rawSrc.split(/\\r?\\n/).filter(Boolean);
    const compSilkPts = {};
    const compIdToDes = {};
    for (const c of comps) {
      compIdToDes[c.getState_PrimitiveId()] = { des: c.getState_Designator(), x: c.getState_X(), y: c.getState_Y() };
    }

    for (const ln of srcLines) {
      let arr;
      try { arr = JSON.parse(ln); } catch { continue; }
      if (!Array.isArray(arr) || arr.length < 4) continue;
      const typ = arr[0];
      const parentId = arr[2];
      if (!parentId || !compIdToDes[parentId]) continue;
      const info = compIdToDes[parentId];
      if (!compSilkPts[parentId]) compSilkPts[parentId] = [];
      if ((typ === "LINE" && arr.length >= 9) || (typ === "ARC" && arr.length >= 10)) {
        const layer = arr[4];
        const x1 = Number(arr[5]), y1 = Number(arr[6]), x2 = Number(arr[7]), y2 = Number(arr[8]);
        if (Number.isFinite(x1) && Number.isFinite(y1)) {
          compSilkPts[parentId].push({ x: x1 - info.x, y: y1 - info.y, layer });
          compSilkPts[parentId].push({ x: x2 - info.x, y: y2 - info.y, layer });
        }
      }
    }

    const compData = [];
    for (const c of comps) {
      const id = c.getState_PrimitiveId();
      const des = c.getState_Designator();
      const x = c.getState_X();
      const y = c.getState_Y();
      const rot = c.getState_Rotation();
      const layer = c.getState_Layer();
      const locked = Boolean(c.getState_PrimitiveLock?.());
      let pins = [];
      try {
        pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id)) || [];
      } catch {}

      const cPads = [];
      let pMinX = Infinity, pMaxX = -Infinity, pMinY = Infinity, pMaxY = -Infinity;
      let sMinX = Infinity, sMaxX = -Infinity, sMinY = Infinity, sMaxY = -Infinity;

      for (const p of pins) {
        const px = p.getState_X();
        const py = p.getState_Y();
        const pnum = p.getState_PadNumber();
        const net = p.getState_Net?.() || "";
        const padShape = p.getState_Pad?.() || null;
        const hole = p.getState_Hole?.() || null;
        const pLayer = p.getState_Layer?.() || null;
        const pRot = p.getState_Rotation?.() || 0;
        const dx = +(px - x).toFixed(3);
        const dy = +(py - y).toFixed(3);
        let hw = 10, hh = 10;
        if (Array.isArray(padShape) && padShape.length >= 3) {
          hw = Number(padShape[1]) / 2;
          hh = Number(padShape[2] || padShape[1]) / 2;
          if (pRot === 90 || pRot === 270) { const t = hw; hw = hh; hh = t; }
        }
        pMinX = Math.min(pMinX, dx - hw);
        pMaxX = Math.max(pMaxX, dx + hw);
        pMinY = Math.min(pMinY, dy - hh);
        pMaxY = Math.max(pMaxY, dy + hh);
        cPads.push({
          num: String(pnum),
          net,
          dx_mil: dx,
          dy_mil: dy,
          dx_mm: +(dx * 0.0254).toFixed(3),
          dy_mm: +(dy * 0.0254).toFixed(3),
          pad: padShape,
          hole,
          layer: pLayer,
          rot: pRot,
        });
      }

      for (const pt of (compSilkPts[id] || [])) {
        if ([3, 12, 13, 14, 15, 47, 48].includes(pt.layer)) {
          sMinX = Math.min(sMinX, pt.x);
          sMaxX = Math.max(sMaxX, pt.x);
          sMinY = Math.min(sMinY, pt.y);
          sMaxY = Math.max(sMaxY, pt.y);
        }
      }

      const toMm = (v) => (Number.isFinite(v) ? +(v * 0.0254).toFixed(3) : null);
      compData.push({
        designator: des,
        primitiveId: id,
        x_mil: +x.toFixed(3),
        y_mil: +y.toFixed(3),
        rot,
        layer,
        locked,
        padCount: cPads.length,
        padBboxLocal_mm: {
          minX: toMm(pMinX), maxX: toMm(pMaxX),
          minY: toMm(pMinY), maxY: toMm(pMaxY),
          w: Number.isFinite(pMaxX - pMinX) ? +((pMaxX - pMinX) * 0.0254).toFixed(3) : null,
          h: Number.isFinite(pMaxY - pMinY) ? +((pMaxY - pMinY) * 0.0254).toFixed(3) : null,
        },
        silkBboxLocal_mm: {
          minX: toMm(sMinX), maxX: toMm(sMaxX),
          minY: toMm(sMinY), maxY: toMm(sMaxY),
          w: Number.isFinite(sMaxX - sMinX) ? +((sMaxX - sMinX) * 0.0254).toFixed(3) : null,
          h: Number.isFinite(sMaxY - sMinY) ? +((sMaxY - sMinY) * 0.0254).toFixed(3) : null,
        },
        pads: cPads.sort((a, b) => String(a.num).localeCompare(String(b.num), undefined, { numeric: true })),
      });
    }

    compData.sort((a, b) => a.designator.localeCompare(b.designator, undefined, { numeric: true }));

    return {
      layerApiMethods,
      copperLayerCount,
      allLayers: Array.isArray(allLayers) ? allLayers.map((l) => ({ id: l.id, name: l.name, type: l.type, status: l.layerStatus })) : allLayers,
      compCount: compData.length,
      totalPadCount: pads.length,
      existingLines: lines.length,
      existingPolylines: polylines.length,
      existingHoles: holes.length,
      docSrcLen: rawSrc.length,
      components: compData,
    };
    `,
    {
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
    }
  );

  fs.writeFileSync(OUT_PATH, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log(`Wrote ${OUT_PATH}: ${res.compCount} comps, ${res.totalPadCount} pads, existingLines=${res.existingLines}, existingPolylines=${res.existingPolylines}, existingHoles=${res.existingHoles}`);
  console.log("Layer API:", res.layerApiMethods);
  console.log("Copper layers:", res.copperLayerCount);
  if (Array.isArray(res.allLayers)) {
    const copper = res.allLayers.filter((l) => [1, 2, 15, 16, 17, 18].includes(l.id) || String(l.name || "").toLowerCase().includes("inner") || String(l.name || "").toLowerCase().includes("layer"));
    console.log("Key layers:", JSON.stringify(copper.slice(0, 12)));
  }
  const keyComps = [
    "J0101", "PS0501", "U0401", "U0301", "U0601", "U1101", "Y1201", "SW1301",
    "BZ2001", "K2101", "K2201", "K2301", "K2401", "K3501",
    "J2101", "J2102", "J2401", "J3301", "F3301", "R3301", "R3302",
    "U3101", "U3201", "U3301", "U3601", "U3701", "CN3901", "U4001"
  ];
  console.log("--- Major Components (Pad & Silk BBox mm) ---");
  for (const key of keyComps) {
    const c = res.components.find((x) => x.designator === key);
    if (!c) continue;
    console.log(
      `  ${c.designator.padEnd(8)} rot=${String(c.rot).padStart(3)} pads=${String(c.padCount).padStart(2)} ` +
      `padBox=${c.padBboxLocal_mm.w}x${c.padBboxLocal_mm.h}mm ` +
      `silkBox=${c.silkBboxLocal_mm.w}x${c.silkBboxLocal_mm.h}mm`
    );
  }
  console.log("--- NT* / K_NT* Reducer Pads (10) ---");
  for (const c of res.components.filter((x) => /^(?:[A-Z]_)?NT\d+$/i.test(x.designator))) {
    const p1 = c.pads.find((p) => p.num === "1");
    const p2 = c.pads.find((p) => p.num === "2");
    console.log(
      `  ${c.designator.padEnd(9)} rot=${c.rot} box=${c.padBboxLocal_mm.w}x${c.padBboxLocal_mm.h}mm | P1(${p1?.net})=(${p1?.dx_mm},${p1?.dy_mm}) | P2(${p2?.net})=(${p2?.dx_mm},${p2?.dy_mm})`
    );
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[MCP] Session closed cleanly.");
  } catch (e) {
    console.error("[MCP] Warning: session.close failed:", e.message);
  }
}
