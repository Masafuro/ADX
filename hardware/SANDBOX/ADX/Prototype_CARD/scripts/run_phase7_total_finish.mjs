#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 7 (7_total_finish): Total Copper Finish — Thermal, EMC & Mechanical Balance (Prototype_CARD v1.1 / ANDON v0.4)
 *
 * - Auto-saves pre-G7 snapshot (outputs/snap_pre_g7_total.json)
 * - ZERO edits to any existing tracks, components, 598 universal pads, or G6 Bottom L2 GND pour
 * - Adds 28 symmetric 0.30/0.60 mm L1<->L2 GND stitching & thermal vias across the Active L-Zone:
 *     * 10x Top perimeter above CN0101 (X=20..74, 6.0mm uniform pitch, Y=55.90)
 *     * 6x Upper-left & upper-right flanking CN0101
 *     * 6x Bus-option mid-corridor stitching (Y=38.60..39.00)
 *     * 6x Smart Zone thermal & perimeter stitching (incl. 2 extra thermal vias West of U0301)
 * - Pours Top Layer (L1) Active-Zone GND Copper Pour (GND_TOP_ACTIVE, exact 1:1 mirror polygon of
 *   GND_BOT_ACTIVE for balanced Top/Bottom copper & zero warp; Keep Island = No; 0 intrusion into
 *   all 338 universal THT holes & 260 Top SMD wings!)
 * - Rebuilds all copper regions & verifies Live EasyEDA Total PCB DRC === 0 before saving!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_g7_total.json");
const OUT_DIR = path.join(ROOT, "7_total_finish");
fs.mkdirSync(OUT_DIR, { recursive: true });

// 28 verified collision-free 0.30/0.60mm GND stitching vias inside Active L-Zone
const STITCH_VIAS = [
  // Top edge above CN0101 (6.0mm uniform pitch, Y=55.90)
  [20.0, 55.90], [26.0, 55.90], [32.0, 55.90], [38.0, 55.90], [44.0, 55.90],
  [50.0, 55.90], [56.0, 55.90], [62.0, 55.90], [68.0, 55.90], [74.0, 55.90],
  // Left & Right upper wings flanking CN0101
  [20.0, 51.00], [20.0, 46.80],
  [68.0, 51.00], [74.0, 51.00], [74.0, 46.80], [68.0, 46.80],
  // Mid bus-option corridor (below J0201, above r=13 universal holes)
  [20.0, 38.60], [25.5, 38.60], [36.4, 38.60],
  [47.8, 39.00], [53.0, 39.00], [58.0, 39.00],
  // Smart Zone thermal & perimeter stitching (far from U0301.3/4 EN/NC >=2.3mm!)
  [61.1, 35.70], [61.1, 33.40],
  [69.5, 38.40], [75.5, 29.50], [75.5, 25.80], [60.5, 25.80],
];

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
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 7 Total Copper Finish...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // Pre-G7 snapshot
    const preVias = arr(await eda.pcb_PrimitiveVia.getAll());
    const prePours = arr(await eda.pcb_PrimitivePour.getAll());
    const snap = {
      viaIds: preVias.map((v) => v.getState_PrimitiveId()),
      pourIds: prePours.map((p) => p.getState_PrimitiveId()),
    };

    // Idempotent cleanup of prior Top (L1) GND pour ONLY
    const oldTopPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => p.getState_Layer?.() === 1 && String(p.getState_Net?.() || "") === "GND");
    if (oldTopPours.length) await eda.pcb_PrimitivePour.delete(oldTopPours.map((p) => p.getState_PrimitiveId()));

    // Place 28 symmetric stitching vias (skip if already present within 0.25mm for idempotency)
    const existingVias = arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => [r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL)]);
    let addedVias = 0;
    for (const [vx, vy] of INPUT.stitchVias) {
      if (existingVias.some(([ex, ey]) => Math.hypot(ex - vx, ey - vy) < 0.25)) continue;
      await eda.pcb_PrimitiveVia.create("GND", vx * MM_TO_MIL, vy * MM_TO_MIL, 0.30 * MM_TO_MIL, 0.60 * MM_TO_MIL);
      addedVias++;
    }

    // Pour Top Layer (L1) Active-Zone GND Copper Pour (exact 1:1 mirror of GND_BOT_ACTIVE, Keep Island = No)
    const ptsMm = [
      [18.40, 37.05],
      [59.20, 37.05],
      [59.20, 24.45],
      [76.60, 24.45],
      [76.60, 57.40],
      [18.40, 57.40],
      [18.40, 37.05],
    ];
    const flat = [];
    for (let i = 0; i < ptsMm.length; i++) {
      const px = r3(ptsMm[i][0] * MM_TO_MIL);
      const py = r3(ptsMm[i][1] * MM_TO_MIL);
      if (i === 0) flat.push(px, py, "L");
      else flat.push(px, py);
    }
    const topPoly = eda.pcb_MathPolygon.createPolygon(flat);
    const topPour = await eda.pcb_PrimitivePour.create("GND", 1, topPoly, undefined, false, "GND_TOP_ACTIVE", 0, 10, false);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(3000);

    // Live Total PCB DRC check (must be 0!)
    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    let totalErrors = 0;
    const errors = [];
    for (const cat of arr(drcRaw)) {
      const cname = String(cat?.name || "");
      for (const sub of arr(cat?.list)) {
        for (const it of arr(sub?.list)) {
          totalErrors++;
          errors.push({
            cat: cname,
            sub: String(sub?.name || ""),
            rule: it?.ruleName || "",
            obj1: (it?.obj1?.typeName || "") + " " + (it?.obj1?.suffix || ""),
            obj2: it?.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
          });
        }
      }
    }

    let saved = false;
    if (totalErrors === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    const totalVias = arr(await eda.pcb_PrimitiveVia.getAll()).length;
    const totalPours = arr(await eda.pcb_PrimitivePour.getAll()).length;

    return {
      snap,
      addedVias,
      totalVias,
      totalPours,
      topPourId: topPour?.getState_PrimitiveId?.() || null,
      totalErrors,
      errors,
      saved,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, stitchVias: STITCH_VIAS }
  );

  if (!fs.existsSync(SNAP_PATH) && res.snap) {
    fs.writeFileSync(SNAP_PATH, JSON.stringify(res.snap, null, 2) + "\n", "utf8");
  }
  console.log("=== GATE 7 TOTAL COPPER FINISH SUMMARY ===");
  console.log(`addedStitchVias=${res.addedVias} | totalVias=${res.totalVias} | totalPours=${res.totalPours} (topPourId=${res.topPourId})`);
  console.log(`TOTAL PCB DRC ERRORS: ${res.totalErrors} | saved=${res.saved}`);
  if (res.totalErrors > 0) {
    console.error("ANDON DRC ERRORS:", JSON.stringify(res.errors, null, 2));
    process.exit(1);
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
