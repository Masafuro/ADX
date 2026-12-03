#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 4 (4_preplace): Read-only PCB Footprint & Pad Geometry Inspector (Prototype_CARD v1.1)
 *
 * Queries Sandbox_ADX_Prototype_CARD_INTEGRATED PCB document in an isolated EasyEDA CLI session
 * to capture exact component origins, rotations, pad local offsets, hole diameters, and bounding boxes
 * of all 17 footprints (15 reference components + 2 NT* ADX Reducer Pads).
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

    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const pads = (await eda.pcb_PrimitivePad.getAll()) || [];
    const lines = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
    const polylines = (await eda.pcb_PrimitivePolyline?.getAll?.()) || [];
    const holes = (await eda.pcb_PrimitiveHole?.getAll?.()) || [];

    // Also inspect pcb_PrimitivePad.create signature / helper APIs for universal pad generation!
    const padCreateStr = typeof eda.pcb_PrimitivePad?.create === "function" ? eda.pcb_PrimitivePad.create.toString().slice(0, 400) : null;
    const padMethods = Object.keys(eda.pcb_PrimitivePad || {});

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
          hole_mm: Array.isArray(hole) && hole.length >= 2 ? +(Number(hole[1]) * 0.0254).toFixed(3) : null,
          layer: pLayer,
          rot: pRot,
        });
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
        pads: cPads.sort((a, b) => String(a.num).localeCompare(String(b.num), undefined, { numeric: true })),
      });
    }

    compData.sort((a, b) => a.designator.localeCompare(b.designator, undefined, { numeric: true }));

    return {
      compCount: compData.length,
      totalPadCount: pads.length,
      existingLines: lines.length,
      existingPolylines: polylines.length,
      existingHoles: holes.length,
      padMethods,
      padCreateStr,
      components: compData,
    };
    `,
    {
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
    }
  );

  fs.writeFileSync(OUT_PATH, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log(`Wrote ${OUT_PATH}: ${res.compCount} comps, ${res.totalPadCount} pads`);
  console.log(`pcb_PrimitivePad methods: ${(res.padMethods || []).join(", ")}`);
  for (const c of res.components) {
    const holeSample = c.pads.find((p) => p.hole_mm)?.hole_mm ?? "-";
    const p1 = c.pads.find((p) => p.num === "1");
    const p2 = c.pads.find((p) => p.num === "2");
    console.log(
      `  ${c.designator.padEnd(8)} rot=${String(c.rot).padStart(3)} pads=${String(c.padCount).padStart(2)} hole=${String(holeSample).padStart(5)}mm box=${c.padBboxLocal_mm.w}x${c.padBboxLocal_mm.h}mm | P1(${p1?.net})=(${p1?.dx_mm},${p1?.dy_mm}) | P2(${p2?.net})=(${p2?.dx_mm},${p2?.dy_mm})`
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
