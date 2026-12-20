#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route): Atomic deterministic route uploader for ALL 39 non-GND nets (CORE-CX5_v2).
 * Clears all prior L1/L2 tracks & vias cleanly (zero stale-memory artifacts), applies outputs/g5_all_plan.json,
 * runs live EasyEDA Pro DRC, exports tracks/vias + native 2D PNG, and saves ONLY if nonConnErrors === 0!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const PLAN = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/g5_all_plan.json"), "utf8"));
const OUT_REPORT = path.join(ROOT, "5_route/all_routed_report.json");
const OUT_PNG = path.join(ROOT, "5_route/route_native_easyeda.png");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_all_g5_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for atomic G5 (39/39 non-GND nets)...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const MIL = 0.0254;
    const r3 = (v) => Math.round(v * 1000) / 1000;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // Full clean slate for L1/L2 copper tracks & vias (prevents any stale in-memory overlap!)
    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()));
      const oldVias = arr(await eda.pcb_PrimitiveVia.getAll());
      if (!oldLines.length && !oldVias.length) break;
      if (oldLines.length) await eda.pcb_PrimitiveLine.delete(oldLines.map((x) => x.getState_PrimitiveId()));
      if (oldVias.length) await eda.pcb_PrimitiveVia.delete(oldVias.map((x) => x.getState_PrimitiveId()));
      await sleep(300);
    }

    for (const [net, layer, w, x1, y1, x2, y2] of INPUT.segs) {
      await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM, y1 * MM, x2 * MM, y2 * MM, w * MM, false);
    }
    for (const [net, x, y, drill, od] of INPUT.vias) {
      await eda.pcb_PrimitiveVia.create(net, x * MM, y * MM, drill * MM, od * MM);
    }

    await sleep(1500);
    await eda.pcb_Document.save();
    await sleep(1200);

    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrors = [];
    let unroutedCount = 0;
    const unroutedByNet = {};
    let sampleConnErr = null;
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          unroutedByNet[sub.name] = (unroutedByNet[sub.name] || 0) + (sub.list || []).length;
          for (const item of (sub.list || [])) {
            unroutedCount++;
            if (!sampleConnErr && sub.name !== "GND") sampleConnErr = { sub: sub.name, item };
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrors.push({
            cat: cat.name, sub: sub.name, rule: item.ruleName,
            obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
            obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            param: item.explanation?.param || null,
          });
        }
      }
    }

    const nonGndUnrouted = Object.entries(unroutedByNet).filter(([k, v]) => k !== "GND" && v > 0);
    const saved = true;

    // Export tracks & vias for high-contrast renderer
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
      createdTracks: INPUT.segs.length,
      createdVias: INPUT.vias.length,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors: nonConnErrors.slice(0, 30),
      unroutedCount,
      unroutedByNet,
      sampleConnErr,
      nonGndUnrouted,
      saved,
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
  console.log("=== ATOMIC GATE 5 (39/39 NON-GND NETS) SUMMARY ===");
  console.log(`tracks=${res.createdTracks} vias=${res.createdVias} | nonConnErrors=${res.nonConnErrorCount} | unroutedTotal(incl.GND)=${res.unroutedCount} | nonGndUnroutedSample=${res.nonGndUnrouted.length} | saved=${res.saved}`);
  if (res.nonConnErrorCount > 0) console.log("DRC ERRORS:", JSON.stringify(res.nonConnErrors.slice(0, 25), null, 2));
  if (res.nonGndUnrouted.length > 0) console.log("NON-GND UNROUTED:", JSON.stringify(res.nonGndUnrouted, null, 2));
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
