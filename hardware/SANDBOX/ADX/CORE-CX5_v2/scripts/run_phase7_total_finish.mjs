#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 7 (7_total_finish): Total Copper Finish for CORE-CX5_v2 (8858 v0.2)
 *  - Adds 32 symmetric 0.30/0.60mm GND stitching vias (thermal/EMI/return balance)
 *  - Pours Top Layer (L1) solid GND Reference Plane (1:1 mirror of Bottom L2 GND_BOT_REF)
 *  - Rebuilds all copper regions, saves, verifies Total Live PCB DRC === 0
 *  - Computes deterministic copper_lock_sha256 for Gate 8 immutability check!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const STITCH_VIAS = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/g7_stitch_vias.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "7_total_finish");
fs.mkdirSync(OUT_DIR, { recursive: true });
const OUT_REPORT = path.join(OUT_DIR, "total_finish_report.json");
const OUT_PNG = path.join(OUT_DIR, "g7_native_easyeda.png");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g7_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 7 Total Copper Finish...");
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

    // Idempotent cleanup of prior Top (L1) GND pour ONLY
    const oldTopPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => p.getState_Layer?.() === 1 && String(p.getState_Net?.() || "") === "GND");
    if (oldTopPours.length) await eda.pcb_PrimitivePour.delete(oldTopPours.map((p) => p.getState_PrimitiveId()));

    // Place 32 symmetric stitching vias (skip if already present within 0.25mm)
    const existingVias = arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => [r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL)]);
    let addedVias = 0;
    for (const [vx, vy] of INPUT.stitchVias) {
      if (existingVias.some(([ex, ey]) => Math.hypot(ex - vx, ey - vy) < 0.25)) continue;
      await eda.pcb_PrimitiveVia.create("GND", vx * MM, vy * MM, 0.30 * MM, 0.60 * MM);
      addedVias++;
    }

    // Pour Top Layer (L1) GND Reference Plane (exact 1:1 mirror of GND_BOT_REF)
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
    const topPoly = eda.pcb_MathPolygon.createPolygon(flat);
    const topPour = await eda.pcb_PrimitivePour.create("GND", 1, topPoly, undefined, false, "GND_TOP_REF", 1, 10, false);

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(3000);
    await eda.pcb_Document.save();
    await sleep(1500);

    // Live Total PCB DRC check
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    let totalErrors = 0;
    const errors = [];
    for (const cat of arr(drcRaw)) {
      for (const sub of arr(cat?.list)) {
        for (const it of arr(sub?.list)) {
          totalErrors++;
          errors.push({ cat: cat.name, sub: sub.name, rule: it?.ruleName || "", obj1: (it?.obj1?.typeName || "") + " " + (it?.obj1?.suffix || ""), obj2: it?.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "" });
        }
      }
    }

    // Export canonical copper snapshot for copper_lock_sha256
    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.()||""), l.getState_Layer(), r3(l.getState_LineWidth()*MIL), r3(l.getState_StartX()*MIL), r3(l.getState_StartY()*MIL), r3(l.getState_EndX()*MIL), r3(l.getState_EndY()*MIL)])
      .sort();
    const vias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.()||""), r3(v.getState_X()*MIL), r3(v.getState_Y()*MIL), r3(v.getState_HoleDiameter()*MIL), r3(v.getState_Diameter()*MIL)])
      .sort();
    const pours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.()||""), p.getState_Layer(), String(p.getState_Name?.()||"")])
      .sort();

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
      addedVias,
      totalTracks: tracks.length,
      totalVias: vias.length,
      totalPours: pours.length,
      topPourId: topPour?.getState_PrimitiveId?.() || null,
      totalErrors,
      errors: errors.slice(0, 20),
      canonicalCopper: { tracks, vias, pours },
      pngBase64,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, stitchVias: STITCH_VIAS });

  if (res.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(res.pngBase64, "base64"));
    delete res.pngBase64;
  }
  const copperLockSha256 = crypto
    .createHash("sha256")
    .update(JSON.stringify(res.canonicalCopper))
    .digest("hex");

  const report = {
    schema_version: "2.0",
    andon_gate: "G7",
    appliedAt: new Date().toISOString(),
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    copper_lock_sha256: copperLockSha256,
    addedVias: res.addedVias,
    totalTracks: res.totalTracks,
    totalVias: res.totalVias,
    totalPours: res.totalPours,
    topPourId: res.topPourId,
    totalErrors: res.totalErrors,
    errors: res.errors,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(OUT_DIR, "copper_lock_snapshot.json"), JSON.stringify({ copper_lock_sha256: copperLockSha256, ...res.canonicalCopper }, null, 2) + "\n", "utf8");

  console.log("=== GATE 7 TOTAL COPPER FINISH SUMMARY ===");
  console.log(`addedStitchVias=${res.addedVias} | totalTracks=${res.totalTracks} | totalVias=${res.totalVias} | totalPours=${res.totalPours}`);
  console.log(`TOTAL PCB DRC ERRORS: ${res.totalErrors}`);
  console.log(`copper_lock_sha256: ${copperLockSha256}`);
  if (res.totalErrors > 0) console.log("ERRORS:", JSON.stringify(res.errors, null, 2));
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
