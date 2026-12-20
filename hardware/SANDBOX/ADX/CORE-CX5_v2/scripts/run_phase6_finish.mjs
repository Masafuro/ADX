#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 6 (6_finish): Electrical Finish for CORE-CX5_v2 (8858 v0.2)
 *  - Adds 39 GND stubs + 32 dedicated GND vias (incl. U0701 EPAD 4x, SY6280AAAC 3x, ME6211, USBLC6)
 *  - Pours single solid Bottom Layer (L2) GND Reference Plane respecting all 8 8858 v0.2 keepouts
 *  - ZERO edits to any non-GND routed tracks/vias or components
 *  - Rebuilds copper pours, saves, reloads via fresh check, and exports G6 report + native PNG
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const PLAN = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/g6_gnd_plan.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "6_finish");
fs.mkdirSync(OUT_DIR, { recursive: true });
const OUT_REPORT = path.join(OUT_DIR, "finish_report.json");
const OUT_PNG = path.join(OUT_DIR, "g6_native_easyeda.png");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g6_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 6 Electrical Finish...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254, MIL = 0.0254, r3 = (v) => Math.round(v * 1000) / 1000;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // Idempotent cleanup of ONLY GND tracks, GND vias, and GND pours
    for (let pass = 0; pass < 3; pass++) {
      const oldL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && String(l.getState_Net?.() || "") === "GND");
      const oldV = arr(await eda.pcb_PrimitiveVia.getAll()).filter((v) => String(v.getState_Net?.() || "") === "GND");
      if (!oldL.length && !oldV.length) break;
      if (oldL.length) await eda.pcb_PrimitiveLine.delete(oldL.map((x) => x.getState_PrimitiveId()));
      if (oldV.length) await eda.pcb_PrimitiveVia.delete(oldV.map((x) => x.getState_PrimitiveId()));
      await sleep(250);
    }
    const oldPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => String(p.getState_Net?.() || "") === "GND");
    if (oldPours.length) await eda.pcb_PrimitivePour.delete(oldPours.map((p) => p.getState_PrimitiveId()));

    // 1. Add GND stubs & dedicated/thermal vias (5-arg TH via signature!)
    for (const [layer, w, x1, y1, x2, y2] of INPUT.segs) {
      await eda.pcb_PrimitiveLine.create("GND", layer, x1 * MM, y1 * MM, x2 * MM, y2 * MM, w * MM, false);
    }
    for (const [x, y, drill, od] of INPUT.vias) {
      await eda.pcb_PrimitiveVia.create("GND", x * MM, y * MM, drill * MM, od * MM);
    }

    // 2. Pour single contiguous Bottom Layer (L2) GND Reference Plane inside 8858 v0.2 keepouts
    const ptsMm = [
      [11.20,  0.60], [76.80,  0.60], [76.80, 11.20], [84.90, 11.20],
      [84.90, 46.80], [76.80, 46.80], [76.80, 57.40], [11.20, 57.40],
      [11.20, 46.80], [ 3.10, 46.80], [ 3.10, 11.20], [11.20, 11.20],
      [11.20,  0.60],
    ];
    const flat = [];
    for (let i = 0; i < ptsMm.length; i++) {
      const px = r3(ptsMm[i][0] * MM), py = r3(ptsMm[i][1] * MM);
      if (i === 0) flat.push(px, py, "L");
      else flat.push(px, py);
    }
    const pourPoly = eda.pcb_MathPolygon.createPolygon(flat);
    const botPour = await eda.pcb_PrimitivePour.create("GND", 2, pourPoly, undefined, false, "GND_BOT_REF", 1, 10, false);

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(2500);
    await eda.pcb_Document.save();
    await sleep(1500);

    // Export tracks & vias for Gate 6 PNG
    const tracksExport = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => ({
        net: String(l.getState_Net?.() || ""),
        layer: l.getState_Layer(),
        w_mm: r3(l.getState_LineWidth() * MIL),
        x1_mm: r3(l.getState_StartX() * MIL),
        y1_mm: r3(l.getState_StartY() * MIL),
        x2_mm: r3(l.getState_EndX() * MIL),
        y2_mm: r3(l.getState_EndY() * MIL),
      }));
    const viasExport = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => ({
        net: String(v.getState_Net?.() || ""),
        x_mm: r3(v.getState_X() * MIL),
        y_mm: r3(v.getState_Y() * MIL),
        drill_mm: r3(v.getState_HoleDiameter() * MIL),
        od_mm: r3(v.getState_Diameter() * MIL),
      }));

    // Live DRC (fresh check after save + rebuild)
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    const summary = arr(drcRaw).map((c) => ({
      name: c.name,
      subs: arr(c.list).map((s) => ({
        name: s.name,
        count: arr(s.list).length,
        samples: arr(s.list).slice(0, 10).map((it) => ({
          rule: it.ruleName,
          obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
          obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
          param: it.explanation?.param || null,
        })),
      })),
    }));

    // Native 2D PNG
    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    let pngBase64 = null;
    try {
      await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -220);
      await sleep(1000);
      const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (imgFile) pngBase64 = await toB64(imgFile);
    } catch {}

    return {
      createdGndSegs: INPUT.segs.length,
      createdGndVias: INPUT.vias.length,
      botPourId: botPour?.getState_PrimitiveId?.() || null,
      totalTracks: tracksExport.length,
      totalVias: viasExport.length,
      summary,
      tracksExport,
      viasExport,
      pngBase64,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, segs: PLAN.segs, vias: PLAN.vias });

  if (res.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(res.pngBase64, "base64"));
    delete res.pngBase64;
  }
  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log("=== GATE 6 ELECTRICAL FINISH SUMMARY ===");
  console.log(`gndSegs=${res.createdGndSegs} gndVias=${res.createdGndVias} botPourId=${res.botPourId} | totalTracks=${res.totalTracks} totalVias=${res.totalVias}`);
  console.log("DRC Summary (same-session):", JSON.stringify(res.summary, null, 2));
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
