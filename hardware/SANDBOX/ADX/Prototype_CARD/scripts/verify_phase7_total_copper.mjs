#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 7 (7_total_finish): Final Copper Lock Verification & Immutability Hash Generator (ANDON v0.4)
 *
 * Outputs (in 7_total_finish/):
 *   - 7_total_finish/pcb_drc_report.json          (Live EasyEDA Total PCB DRC === 0)
 *   - 7_total_finish/copper_verification.json     (All 10 total-copper gates + R9 SHA-256 + FINAL copper_lock_sha256!)
 *   - 7_total_finish/total_finish_easyeda.png     (Live EasyEDA Pro rendered view showing L1+L2 pours & 39 vias)
 * Cache dump (in outputs/):
 *   - outputs/p7_final_dump.json                  (Post-sync live geometry for vector PNG rendering)
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SYNC_REP = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/sync_report.json"), "utf8"));

function sha256File(p) { return crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex"); }
function sha256Obj(o) { return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex"); }
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_verify_g7_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const pagesDir = path.join(ROOT, "2_pages");
const diskSha = {};
for (const dir of fs.readdirSync(pagesDir).sort()) {
  const sp = path.join(pagesDir, dir, "sheet.json");
  if (fs.existsSync(sp)) diskSha[dir] = sha256File(sp);
}
const refSha = REF.source_sheets_sha256 || {};
const stalePages = [];
for (const k of new Set([...Object.keys(diskSha), ...Object.keys(refSha)])) {
  if (diskSha[k] !== refSha[k]) stalePages.push({ page: k, disk: diskSha[k], ref: refSha[k] });
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 7 Final Copper Lock verification...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const live = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    let totalErrors = 0;
    const nonConn = [];
    const connUnroutedByNet = {};
    for (const cat of arr(drcRaw)) {
      const cname = String(cat?.name || "");
      const isConn = cname.toLowerCase().includes("connection error");
      for (const sub of arr(cat?.list)) {
        const items = arr(sub?.list);
        totalErrors += items.length;
        if (isConn) connUnroutedByNet[String(sub?.name || "")] = items.length;
        else for (const it of items) nonConn.push({
          category: cname,
          subCategory: String(sub?.name || ""),
          rule: it?.ruleName || "",
          obj1: (it?.obj1?.typeName || "") + " " + (it?.obj1?.suffix || ""),
          obj2: it?.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
        });
      }
    }

    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => {
        const sx = r3(l.getState_StartX() * MIL), sy = r3(l.getState_StartY() * MIL);
        const ex = r3(l.getState_EndX() * MIL), ey = r3(l.getState_EndY() * MIL);
        return { net: String(l.getState_Net?.() || ""), layer: l.getState_Layer(), w_mm: r3(l.getState_LineWidth() * MIL), sx, sy, ex, ey, len_mm: r3(Math.hypot(ex - sx, ey - sy)) };
      });

    const vias = arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => ({
      net: String(v.getState_Net?.() || ""),
      x_mm: r3(v.getState_X() * MIL),
      y_mm: r3(v.getState_Y() * MIL),
      od_mm: r3((v.getState_Diameter?.() || 0) * MIL),
      drill_mm: r3((v.getState_HoleDiameter?.() || 0) * MIL),
    }));

    const pours = arr(await eda.pcb_PrimitivePour.getAll()).map((p) => ({
      net: String(p.getState_Net?.() || ""),
      layer: p.getState_Layer?.(),
      name: String(p.getState_Name?.() || ""),
    }));

    const fills = arr(await eda.pcb_PrimitiveFill?.getAll?.()).map((f) => ({
      net: String(f.getState_Net?.() || ""),
      layer: f.getState_Layer?.(),
    }));

    const regions = arr(await eda.pcb_PrimitiveRegion?.getAll?.());
    let prohibitCount = 0, constraintCount = 0;
    for (const rg of regions) {
      const rt = rg.getState_RuleType?.() || [];
      if (Array.isArray(rt) && rt.includes(9)) constraintCount++;
      else prohibitCount++;
    }

    const comps = [];
    for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
      const ref = String(c.getState_Designator?.() || "").trim();
      const pads = arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId())).map((p) => ({
        num: String(p.getState_PadNumber?.() ?? ""),
        net: String(p.getState_Net?.() || ""),
        x_mm: r3(p.getState_X() * MIL),
        y_mm: r3(p.getState_Y() * MIL),
      }));
      comps.push({ ref, x_mm: r3(c.getState_X() * MIL), y_mm: r3(c.getState_Y() * MIL), rot: c.getState_Rotation?.() || 0, locked: !!c.getState_PrimitiveLock?.(), pads });
    }
    comps.sort((a, b) => a.ref.localeCompare(b.ref));

    const freePads = arr(await eda.pcb_PrimitivePad.getAll())
      .filter((p) => /^(MH|UIO_|UTHT_|USMD_)/.test(String(p.getState_PadNumber?.() || "")))
      .map((p) => ({
        num: String(p.getState_PadNumber?.() || ""),
        layer: p.getState_Layer?.(),
        x_mm: r3(p.getState_X() * MIL),
        y_mm: r3(p.getState_Y() * MIL),
      }))
      .sort((a, b) => a.num.localeCompare(b.num));

    const toB64 = async (fileObj) => {
      const bytes = new Uint8Array(await fileObj.arrayBuffer());
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    let renderB64 = null;
    try {
      await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -180);
      await sleep(1000);
      const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (img) renderB64 = await toB64(img);
    } catch {}

    return { totalErrors, nonConn, connUnroutedByNet, tracks, vias, pours, fills, prohibitCount, constraintCount, comps, freePads, renderB64 };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  const nowIso = new Date().toISOString();
  if (live.renderB64) {
    fs.writeFileSync(path.join(ROOT, "7_total_finish/total_finish_easyeda.png"), Buffer.from(live.renderB64, "base64"));
  }
  delete live.renderB64;

  fs.writeFileSync(path.join(ROOT, "outputs/p7_final_dump.json"), JSON.stringify(live, null, 2) + "\n", "utf8");

  const unroutedNets = Object.keys(live.connUnroutedByNet).filter(Boolean).sort();
  const drcReport = {
    schema_version: "1.0",
    gate: "ANDON_G7_TOTAL_COPPER_FINISH",
    checkedAt: nowIso,
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    totalDrcErrors: live.totalErrors,
    nonConnectionDrcCount: live.nonConn.length,
    nonConnectionErrors: live.nonConn,
    connectionUnroutedByNet: live.connUnroutedByNet,
    unroutedNetCount: unroutedNets.length,
    gatePass: live.totalErrors === 0 && live.nonConn.length === 0 && unroutedNets.length === 0,
  };
  fs.writeFileSync(path.join(ROOT, "7_total_finish/pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  // FINAL Copper Immutability Lock Hash for Gate 8 (8_ux_silk) & Gate 9 (9_release)!
  const canonTracks = [...live.tracks].map((t) => [t.net, t.layer, t.w_mm, t.sx, t.sy, t.ex, t.ey]).sort();
  const canonVias = [...live.vias].map((v) => [v.net, v.x_mm, v.y_mm, v.od_mm, v.drill_mm]).sort();
  const canonPours = [...live.pours].map((p) => [p.net, p.layer]).sort();
  const canonFills = [...live.fills].map((f) => [f.net, f.layer]).sort();
  const canonComps = [...live.comps].map((c) => [c.ref, c.x_mm, c.y_mm, c.rot]).sort();
  const canonFreePads = [...live.freePads].map((p) => [p.num, p.layer, p.x_mm, p.y_mm]).sort();

  const copperLockSha256 = sha256Obj({
    tracks: canonTracks,
    vias: canonVias,
    pours: canonPours,
    fills: canonFills,
    comps: canonComps,
    freePads: canonFreePads,
  });

  const minViaDrill = live.vias.length ? Math.min(...live.vias.map((v) => v.drill_mm)) : 0;
  const minViaOd = live.vias.length ? Math.min(...live.vias.map((v) => v.od_mm)) : 0;
  const l1Tracks = live.tracks.filter((t) => t.layer === 1).length;
  const l2Tracks = live.tracks.filter((t) => t.layer === 2).length;
  const hasTopPour = live.pours.some((p) => p.net === "GND" && p.layer === 1);
  const hasBotPour = live.pours.some((p) => p.net === "GND" && p.layer === 2);

  const verification = {
    schema_version: "1.0",
    gate: "ANDON_G7_FINAL_COPPER_LOCK",
    verifiedAt: nowIso,
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    source_sheets_sha256: diskSha,
    r9_freshness: { status: stalePages.length === 0 ? "FRESH" : "STALE", checkedPages: Object.keys(diskSha).length, stalePages },
    copper_lock_sha256: copperLockSha256,
    counts: {
      components: live.comps.length,
      universal_and_mh_free_pads: live.freePads.length,
      tracks_total: live.tracks.length,
      tracks_l1: l1Tracks,
      tracks_l2: l2Tracks,
      vias_total: live.vias.length,
      vias_signal: live.vias.filter((v) => v.net !== "GND").length,
      vias_gnd: live.vias.filter((v) => v.net === "GND").length,
      pours_total: live.pours.length,
      fills_total: live.fills.length,
      prohibit_regions: live.prohibitCount,
      constraint_regions: live.constraintCount,
      nt_bridges_synced: SYNC_REP.createdCount ?? SYNC_REP.detectedCount ?? 0,
    },
    gates: {
      total_drc_zero: drcReport.gatePass,
      r9_all_fresh: stalePages.length === 0,
      zero_l2_signal_cuts: l2Tracks === 0,
      min_via_drill_ge_030mm: minViaDrill >= 0.299,
      constraint_region_zero: live.constraintCount === 0,
      prohibit_8858_8_of_8: live.prohibitCount === 8,
      nt_bridges_2_of_2: (SYNC_REP.createdCount ?? 0) === 2,
      top_gnd_pour_present: hasTopPour,
      bottom_gnd_pour_present: hasBotPour,
      gnd_stitching_vias_ge_35: live.vias.length >= 35,
      free_pads_602_present: live.freePads.length === 602,
    },
    metrics: { minViaDrill_mm: minViaDrill, minViaOd_mm: minViaOd },
  };
  verification.all_gates_pass = Object.values(verification.gates).every(Boolean);

  fs.writeFileSync(path.join(ROOT, "7_total_finish/copper_verification.json"), JSON.stringify(verification, null, 2) + "\n", "utf8");
  console.log("=== GATE 7 FINAL COPPER LOCK VERIFICATION ===");
  console.log(`ALL GATES PASS: ${verification.all_gates_pass}`);
  console.log(`FINAL copper_lock_sha256 = ${copperLockSha256}`);
  console.log(`Total DRC = ${live.totalErrors} | Tracks L1=${l1Tracks} L2=${l2Tracks} | Vias=${live.vias.length} (minDrill=${minViaDrill}mm) | Pours=${live.pours.length} (L1+L2) | FreePads=${live.freePads.length}`);
  console.log("Gates:", JSON.stringify(verification.gates));
  if (!verification.all_gates_pass) process.exit(1);
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
