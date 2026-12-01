#!/usr/bin/env node
/**
 * Phase 4 (Pre-Place): Read-only PCB Footprint & Pad Geometry Inspector
 *
 * Queries Sandbox_ADX_CORE_U_v2_INTEGRATED PCB document in an isolated EasyEDA CLI session
 * to capture exact component origins, rotations, pad local offsets, bounding boxes, and
 * available PCB drawing/export APIs before designing 4_preplace/preplace_plan.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_PATH = path.join(ROOT, "4_preplace/footprint_metrics.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_inspect_fp_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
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

    // Inspect available PCB APIs for outline/hole/ratsnest/image export
    const apiMethods = {
      pcb_Document: Object.keys(eda.pcb_Document || {}),
      pcb_Layer: Object.keys(eda.pcb_Layer || {}),
      pcb_PrimitiveComponent: Object.keys(eda.pcb_PrimitiveComponent || {}),
      pcb_PrimitiveLine: Object.keys(eda.pcb_PrimitiveLine || {}),
      pcb_PrimitivePolyline: Object.keys(eda.pcb_PrimitivePolyline || {}),
      pcb_PrimitiveHole: Object.keys(eda.pcb_PrimitiveHole || {}),
      pcb_PrimitivePad: Object.keys(eda.pcb_PrimitivePad || {}),
      pcb_Net: Object.keys(eda.pcb_Net || {}),
      pcb_ManufactureData: Object.keys(eda.pcb_ManufactureData || {}),
      dmt_EditorControl: Object.keys(eda.dmt_EditorControl || {}),
    };

    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
    const lines = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
    const polylines = (await eda.pcb_PrimitivePolyline?.getAll?.()) || [];
    const holes = (await eda.pcb_PrimitiveHole?.getAll?.()) || [];

    // Read raw .epcb source to extract exact silkscreen/courtyard/outline extents per component
    const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
    const srcLines = rawSrc.split(/\\r?\\n/).filter(Boolean);
    const compSilkPts = {}; // compId -> [{x,y,layer}]
    const compBodyDebug = {}; // for CN301, J101, J401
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
      if (typ === "LINE" && arr.length >= 9) {
        // ["LINE", id, parentId, net, layer, x1, y1, x2, y2, width, ...]
        const layer = arr[4];
        const x1 = Number(arr[5]), y1 = Number(arr[6]), x2 = Number(arr[7]), y2 = Number(arr[8]);
        if (Number.isFinite(x1) && Number.isFinite(y1)) {
          compSilkPts[parentId].push({ x: x1 - info.x, y: y1 - info.y, layer });
          compSilkPts[parentId].push({ x: x2 - info.x, y: y2 - info.y, layer });
        }
      } else if (typ === "POLY" && arr.length >= 6) {
        const layer = arr[4];
        const poly = arr[5];
        if (Array.isArray(poly)) {
          for (let i = 0; i < poly.length; i++) {
            const v = poly[i];
            if (typeof v === "number" && i + 1 < poly.length && typeof poly[i + 1] === "number") {
              // check pairs cautiously after L/M/R tokens
            }
          }
          // Extract numeric coordinate pairs after commands
          const flat = JSON.stringify(poly);
          if (["CN301", "J101", "J401", "LED501", "U301", "U101", "U201", "U401", "U402"].includes(info.des)) {
            if (!compBodyDebug[info.des]) compBodyDebug[info.des] = [];
            if (compBodyDebug[info.des].length < 20) compBodyDebug[info.des].push({ typ, layer, raw: flat.slice(0, 220) });
          }
        }
      } else if (typ === "ARC" && arr.length >= 10) {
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
        cPads.push({ num: pnum, net, dx_mil: dx, dy_mil: dy, dx_mm: +(dx * 0.0254).toFixed(3), dy_mm: +(dy * 0.0254).toFixed(3), pad: padShape, hole, layer: pLayer, rot: pRot });
      }

      for (const pt of (compSilkPts[id] || [])) {
        // layers 3=TopSilk, 4=BotSilk, 12=Doc/Courtyard, 13=TopAssembly
        if ([3, 12, 13, 14, 15].includes(pt.layer)) {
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

    // Also inspect 1 sample component's raw lines in .epcb for schema verification
    const sampleRaw = srcLines.filter((l) => l.includes(compData.find((x)=>x.designator==="CN301")?.primitiveId || "NONE")).slice(0, 15);
    const sampleRawJ401 = srcLines.filter((l) => l.includes(compData.find((x)=>x.designator==="J401")?.primitiveId || "NONE")).slice(0, 15);
    const sampleRawJ101 = srcLines.filter((l) => l.includes(compData.find((x)=>x.designator==="J101")?.primitiveId || "NONE")).slice(0, 15);

    return {
      compCount: compData.length,
      totalPadCount: pads.length,
      existingLines: lines.length,
      existingPolylines: polylines.length,
      existingHoles: holes.length,
      docSrcLen: rawSrc.length,
      compBodyDebug,
      sampleRaw,
      sampleRawJ401,
      sampleRawJ101,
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
  for (const key of ["CN301", "J101", "J401", "U101", "U102", "U201", "U301", "U401", "U402", "U404", "LED501", "LED502", "R201", "R501"]) {
    const c = res.components.find((x) => x.designator === key);
    if (!c) continue;
    console.log(`  ${c.designator.padEnd(7)} rot=${c.rot} pads=${c.padCount} padBox=${JSON.stringify(c.padBboxLocal_mm)} silkBox=${JSON.stringify(c.silkBboxLocal_mm)}`);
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
