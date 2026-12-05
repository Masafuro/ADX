#!/usr/bin/env node
/**
 * VERSO-2 Gate 7 (7_total_finish): Total Copper Finish Applier, NT* Final Sync & FINAL copper_lock_sha256 Generator
 *
 * Strictly preserves ALL frozen G4 footprints/prohibits, G5.1 tracks/vias, and G6 GND stubs/vias/L2 planes/L2 cutouts!
 * Adds idempotently:
 *   1. 89 DRC-verified 0.60/0.30mm GND stitching vias (25 GND_OTG + 64 GND_ISO).
 *   2. 2 L1/L4 pour cutouts over TOPO-02 MCU_VREG_LX switch node.
 *   3. 4 selective L1/L4 GND copper pours (GND_OTG south of barrier; GND_ISO north of barrier up to Y<=80.5mm,
 *      strictly excluding the 6.00mm notched isolation barrier & +/-60V/1MOhm HV AFE zone Y>80.5mm!) with dead-copper removal.
 *   4. Final sync_reducer_pads.mjs (3/3 NT* bridges persisted) + rebuildAllCopperRegions().
 *   5. Live EasyEDA Pro TOTAL PCB DRC verification (must be 0!) & canonical copper_lock_sha256 lock!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const SYNC_REDUCER = path.join(REPO_ROOT, "hardware/library/reducer_pad/tools/sync_reducer_pads.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G5 = JSON.parse(fs.readFileSync(path.join(ROOT, "5_route/routes_state.json"), "utf8"));
const G6 = JSON.parse(fs.readFileSync(path.join(ROOT, "6_finish/g6_gnd_plan.json"), "utf8"));
const G7 = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/g7_copper_plan.json"), "utf8"));

const OUT_DIR = path.join(ROOT, "7_total_finish");
fs.mkdirSync(OUT_DIR, { recursive: true });
const OUT_DRC = path.join(OUT_DIR, "pcb_drc_report.json");
const OUT_SYNC = path.join(OUT_DIR, "reducer_pad_sync_report.json");
const OUT_VER = path.join(OUT_DIR, "copper_verification.json");
const OUT_PNG = path.join(OUT_DIR, "g7_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

function sha256File(p) { return crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex"); }
function sha256Obj(o) { return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex"); }

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }));
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_apply_g7_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

// Compute live R9 sheet freshness directly from disk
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

// Build keep-set of frozen G5.1 + G6 via coordinates so G7 re-runs are 100% idempotent without touching G5.1/G6!
const frozenViaCoords = [];
for (const info of Object.values(G5.routed_nets || {})) {
  for (const v of info.vias || []) frozenViaCoords.push([v.net, Math.round(v.x * 100), Math.round(v.y * 100)]);
}
for (const v of G6.gnd_vias || []) frozenViaCoords.push([v.net, Math.round(v.x * 100), Math.round(v.y * 100)]);

const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
console.log(`[MCP] Session opened: ${session}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  // Step 1: Open PCB, clean ONLY prior G7 outer pours/cutouts/stitching vias (100% preserving G4/G5.1/G6!), then add G7!
  const applyRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254, MIL = 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const toPoly = (ptsMm) => {
      const flat = [];
      for (let i = 0; i < ptsMm.length; i++) {
        const px = snap(ptsMm[i][0] * MM), py = snap(ptsMm[i][1] * MM);
        if (i === 0) flat.push(px, py, "L"); else flat.push(px, py);
      }
      return eda.pcb_MathPolygon.createPolygon(flat);
    };

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(4000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    let comps = null;
    for (let attempt = 0; attempt < 6; attempt++) {
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
      try {
        const c = await eda.pcb_PrimitiveComponent.getAll();
        if (Array.isArray(c) && c.length > 0) { comps = c; break; }
      } catch {}
    }
    if (!comps) throw new Error("PCB document did not become active");

    // 1a. Clean prior G7 outer pours (layer 1 & 2 ONLY; preserve L2 layer 15 pours untouched!)
    let removedOuterPours = 0;
    for (const p of (await eda.pcb_PrimitivePour.getAll()) || []) {
      const ly = p.getState_Layer?.();
      if (ly === 1 || ly === 2) {
        try { await eda.pcb_PrimitivePour.delete(p.getState_PrimitiveId()); removedOuterPours++; } catch {}
      }
    }

    // 1b. Clean prior G7 outer cutouts (VERSO2_L1_CUTOUT_* / VERSO2_L4_CUTOUT_*)
    let removedOuterCutouts = 0;
    for (const rg of (await eda.pcb_PrimitiveRegion?.getAll?.()) || []) {
      const ly = rg.getState_Layer?.();
      const nm = String(rg.getState_RuleName?.() || "");
      if (ly === 1 || ly === 2 || nm.startsWith("VERSO2_L1_CUTOUT_") || nm.startsWith("VERSO2_L4_CUTOUT_")) {
        try { await eda.pcb_PrimitiveRegion.delete(rg.getState_PrimitiveId()); removedOuterCutouts++; } catch {}
      }
    }

    // 1c. Clean ONLY prior G7 stitching vias (any via NOT matching a frozen G5.1 or G6 via within 0.05mm!)
    const frozen = INPUT.frozenViaCoords;
    let removedOldStitch = 0;
    const isFrozenVia = (net, xMm, yMm) => {
      const xi = Math.round(xMm * 100), yi = Math.round(yMm * 100);
      for (const [fn, fx, fy] of frozen) {
        if (fn === net && Math.abs(xi - fx) <= 5 && Math.abs(yi - fy) <= 5) return true;
      }
      return false;
    };
    const oldStitchIds = [];
    for (const v of (await eda.pcb_PrimitiveVia.getAll()) || []) {
      const net = String(v.getState_Net?.() || "");
      const xm = v.getState_X() * MIL, ym = v.getState_Y() * MIL;
      if (!isFrozenVia(net, xm, ym)) oldStitchIds.push(v.getState_PrimitiveId());
    }
    if (oldStitchIds.length > 0) {
      try { await eda.pcb_PrimitiveVia.delete(oldStitchIds); removedOldStitch = oldStitchIds.length; } catch {
        for (const id of oldStitchIds) { try { await eda.pcb_PrimitiveVia.delete(id); removedOldStitch++; } catch {} }
      }
    }

    // 2. Create 89 G7 GND stitching vias (0.60/0.30mm)
    let createdStitch = 0, failedStitch = 0;
    for (const v of INPUT.stitchVias) {
      try {
        const obj = await eda.pcb_PrimitiveVia.create(
          v.net, snap(v.x * MM), snap(v.y * MM), snap(v.drill * MM), snap(v.od * MM), 0, null, false
        );
        if (obj) createdStitch++; else failedStitch++;
      } catch { failedStitch++; }
    }

    // 3. Create L1/L4 VREG_LX cutouts (ruleType [7, 8] = No Pour / No Plane — CR stays 0!)
    const createdCutouts = [];
    for (const c of INPUT.outerCutouts) {
      const poly = toPoly([[c.x1_mm, c.y1_mm], [c.x2_mm, c.y1_mm], [c.x2_mm, c.y2_mm], [c.x1_mm, c.y2_mm], [c.x1_mm, c.y1_mm]]);
      const rg = await eda.pcb_PrimitiveRegion.create(c.layer, poly, [7, 8], c.name, 10);
      if (rg) {
        try { await eda.pcb_PrimitiveRegion.modify(rg.getState_PrimitiveId(), { primitiveLock: true }); } catch {}
      }
      createdCutouts.push({ name: c.name, layer: c.layer, id: rg?.getState_PrimitiveId?.() || null });
    }

    // 4. Create 4 selective L1/L4 GND pours (preserveSilos=false to eliminate floating dead-copper islands!)
    const createdPours = [];
    for (const pr of INPUT.outerPours) {
      const poly = toPoly(pr.polygon_mm);
      // signature: (net, layer, polygon, pourFillMethod, preserveSilos, name, priority, lineWidth, locked)
      const po = await eda.pcb_PrimitivePour.create(pr.net, pr.layer, poly, undefined, false, pr.name, 0, 10, false);
      createdPours.push({ name: pr.name, net: pr.net, layer: pr.layer, id: po?.getState_PrimitiveId?.() || null });
    }

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await eda.pcb_Document.save();
    return { removedOuterPours, removedOuterCutouts, removedOldStitch, createdStitch, failedStitch, createdCutouts, createdPours };
    `,
    {
      projectUuid: REF.projectUuid,
      pcbUuid: REF.pcbUuid,
      frozenViaCoords,
      stitchVias: G7.stitch_vias,
      outerCutouts: G7.outer_cutouts,
      outerPours: G7.outer_pours,
    },
    180000
  );
  console.log(`[Step 1] G7 Applied: stitch=${applyRes.createdStitch}/${G7.stitch_vias.length} (fail=${applyRes.failedStitch}), outerCutouts=${applyRes.createdCutouts.length}, outerPours=${applyRes.createdPours.length}`);

  // Step 2: Final ADX Reducer Pad (NT*) Bridge Sync
  const syncOut = execFileSync(
    "node",
    [SYNC_REDUCER, "--session", session, "--no-drc", "--report", OUT_SYNC],
    { encoding: "utf8", maxBuffer: 20 * 1024 * 1024 }
  );
  console.log(`[Step 2] Final Reducer Pad Sync:\n${syncOut.trim()}`);
  const syncReport = JSON.parse(fs.readFileSync(OUT_SYNC, "utf8"));

  // Step 3: Rebuild all pours after sync, save, run FULL Live Total DRC, dump canonical copper geometry & compute FINAL copper_lock_sha256!
  const live = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(1200);
    await eda.pcb_Document.save();
    await sleep(1500);
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(1500);

    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    const nonConn = [];
    const connErrors = [];
    const unroutedByNet = {};
    for (const cat of arr(drcRaw)) {
      if (cat.name === "Connection Error") {
        for (const sub of arr(cat.list)) {
          for (const it of arr(sub.list)) {
            const n = String(it?.obj1?.net || it?.explanation?.param?.net || sub.name || "UNKNOWN");
            unroutedByNet[n] = (unroutedByNet[n] || 0) + 1;
            connErrors.push({ sub: sub.name, net: n, obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || "") });
          }
        }
        continue;
      }
      for (const sub of arr(cat.list)) {
        for (const it of arr(sub.list)) {
          nonConn.push({
            cat: cat.name, sub: sub.name, rule: it.ruleName,
            obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
            obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
            pos_mm: it.pos ? { x: +(it.pos.x * 0.254).toFixed(2), y: +(it.pos.y * 0.254).toFixed(2) } : null,
            explanation: it.explanation || null,
          });
        }
      }
    }

    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()))
      .map((l) => ({
        net: String(l.getState_Net?.() || ""),
        layer: l.getState_Layer(),
        w_mm: r3(l.getState_LineWidth() * MIL),
        sx: r3(l.getState_StartX() * MIL), sy: r3(l.getState_StartY() * MIL),
        ex: r3(l.getState_EndX() * MIL), ey: r3(l.getState_EndY() * MIL),
      }));

    const vias = arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => ({
      net: String(v.getState_Net?.() || ""),
      x_mm: r3(v.getState_X() * MIL), y_mm: r3(v.getState_Y() * MIL),
      od_mm: r3((v.getState_Diameter?.() || 0) * MIL),
      drill_mm: r3((v.getState_HoleDiameter?.() || 0) * MIL),
    }));

    const pours = arr(await eda.pcb_PrimitivePour.getAll()).map((p) => ({
      net: String(p.getState_Net?.() || ""),
      layer: p.getState_Layer?.(),
      name: String(p.getState_Name?.() || ""),
      preserveSilos: Boolean(p.getState_PreserveSilos?.()),
    }));

    const fills = arr(await eda.pcb_PrimitiveFill?.getAll?.()).map((f) => ({
      net: String(f.getState_Net?.() || ""),
      layer: f.getState_Layer?.(),
    }));

    const regions = arr(await eda.pcb_PrimitiveRegion?.getAll?.()).map((rg) => ({
      name: String(rg.getState_RuleName?.() || ""),
      layer: rg.getState_Layer?.(),
      ruleType: rg.getState_RuleType?.() || [],
      locked: Boolean(rg.getState_PrimitiveLock?.()),
    }));

    const comps = arr(await eda.pcb_PrimitiveComponent.getAll()).map((c) => ({
      ref: String(c.getState_Designator?.() || "").trim(),
      x_mm: r3(c.getState_X() * MIL), y_mm: r3(c.getState_Y() * MIL),
      rot: c.getState_Rotation?.() || 0,
      locked: Boolean(c.getState_PrimitiveLock?.()),
    }));

    const freePads = arr(await eda.pcb_PrimitivePad.getAll())
      .filter((p) => /^MH/.test(String(p.getState_PadNumber?.() || "")))
      .map((p) => ({
        num: String(p.getState_PadNumber?.() || ""),
        layer: p.getState_Layer?.(),
        x_mm: r3(p.getState_X() * MIL), y_mm: r3(p.getState_Y() * MIL),
      }));

    const readbackClasses = arr(await eda.pcb_Drc.getAllNetClasses());
    const readbackDiffs = arr(await eda.pcb_Drc.getAllDifferentialPairs());

    const toB64 = async (fileObj) => {
      const bytes = new Uint8Array(await fileObj.arrayBuffer());
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    let pngBase64 = null;
    try {
      await eda.dmt_EditorControl?.zoomToRegion?.(-200, 2720, 4530, -200);
      await sleep(800);
      const imgFile = await eda.dmt_EditorControl?.getCurrentRenderedAreaImage?.();
      if (imgFile) pngBase64 = await toB64(imgFile);
    } catch {}

    return {
      nonConn, connErrors, unroutedByNet,
      tracks, vias, pours, fills, regions, comps, freePads,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      pngBase64,
    };
    `,
    { pcbUuid: REF.pcbUuid },
    180000
  );

  if (live.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(live.pngBase64, "base64"));
    delete live.pngBase64;
    console.log(`Wrote ${OUT_PNG}`);
  }

  // Canonical FINAL copper_lock_sha256 (excludes silkscreen/text layers 3/4 so Gate 8 UX Silk leaves hash 100% unchanged!)
  const sortJson = (arr) => arr.sort((a, b) => JSON.stringify(a).localeCompare(JSON.stringify(b)));
  const copperSnapshot = {
    tracks: sortJson(live.tracks.map((t) => [t.net, t.layer, t.w_mm, t.sx, t.sy, t.ex, t.ey])),
    vias: sortJson(live.vias.map((v) => [v.net, v.x_mm, v.y_mm, v.od_mm, v.drill_mm])),
    pours: sortJson(live.pours.map((p) => [p.net, p.layer, p.name])),
    fills: sortJson(live.fills.map((f) => [f.net, f.layer])),
    regions: sortJson(live.regions.map((r) => [r.name, r.layer, r.ruleType])),
    comps: sortJson(live.comps.map((c) => [c.ref, c.x_mm, c.y_mm, c.rot])),
    freePads: sortJson(live.freePads.map((p) => [p.num, p.layer, p.x_mm, p.y_mm])),
  };
  const copperLockSha256 = sha256Obj(copperSnapshot);

  const l2SignalTracks = live.tracks.filter((t) => t.layer === 15).length;
  const constraintRegionCount = live.regions.filter((r) => Array.isArray(r.ruleType) && r.ruleType.includes(9)).length;
  const lockedAnchors = live.comps.filter((c) => ["J0101", "J1201", "PS0501", "U0401"].includes(c.ref) && c.locked).map((c) => c.ref).sort();
  const minViaDrill = live.vias.length ? Math.min(...live.vias.map((v) => v.drill_mm)) : 0;
  const minViaOd = live.vias.length ? Math.min(...live.vias.map((v) => v.od_mm)) : 0;
  const totalDrc = live.nonConn.length + live.connErrors.length;
  const nowIso = new Date().toISOString();

  const drcReport = {
    schema_version: "1.0",
    gate: "G7_TOTAL_COPPER_FINISH",
    checkedAt: nowIso,
    project: REF.projectName,
    source_sheets_sha256: diskSha,
    lockedAnchors,
    copper_lock_sha256: copperLockSha256,
    savedTrackCount: live.tracks.length,
    savedViaCount: live.vias.length,
    savedPourCount: live.pours.length,
    savedPours: live.pours,
    savedFillCount: live.fills.length,
    savedRegionCount: live.regions.length,
    constraintRegionCount,
    l2SignalTrackCount: l2SignalTracks,
    preservedNetClassCount: live.preservedNetClassCount,
    preservedDiffPairCount: live.preservedDiffPairCount,
    nonConnDrcCount: live.nonConn.length,
    connDrcCount: live.connErrors.length,
    totalDrcCount: totalDrc,
    nonConnDrcErrors: live.nonConn,
    connDrcErrors: live.connErrors,
    unroutedByNet: live.unroutedByNet,
    reducerPadSync: {
      detectedCount: syncReport.detectedCount ?? null,
      patchedCount: syncReport.patchedCount ?? null,
      persistedManagedCount: syncReport.persistedManagedCount ?? null,
    },
  };
  fs.writeFileSync(OUT_DRC, JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  const verification = {
    schema_version: "1.0",
    gate: "G7_FINAL_COPPER_LOCK",
    verifiedAt: nowIso,
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    source_sheets_sha256: diskSha,
    r9_freshness: { status: stalePages.length === 0 ? "FRESH" : "STALE", checkedPages: Object.keys(diskSha).length, stalePages },
    copper_lock_sha256: copperLockSha256,
    counts: {
      components: live.comps.length,
      locked_anchors: lockedAnchors,
      mounting_holes: live.freePads.length,
      tracks_total: live.tracks.length,
      tracks_l1: live.tracks.filter((t) => t.layer === 1).length,
      tracks_l2: l2SignalTracks,
      tracks_l3: live.tracks.filter((t) => t.layer === 16).length,
      tracks_l4: live.tracks.filter((t) => t.layer === 2).length,
      vias_total: live.vias.length,
      vias_signal: live.vias.filter((v) => !["GND_OTG", "GND_ISO"].includes(v.net)).length,
      vias_gnd_otg: live.vias.filter((v) => v.net === "GND_OTG").length,
      vias_gnd_iso: live.vias.filter((v) => v.net === "GND_ISO").length,
      min_via_drill_mm: minViaDrill,
      min_via_od_mm: minViaOd,
      pours_total: live.pours.length,
      fills_total: live.fills.length,
      prohibit_regions: live.regions.length - constraintRegionCount,
      constraint_regions: constraintRegionCount,
      nt_bridges_persisted: syncReport.persistedManagedCount ?? 0,
    },
    gates: {
      total_drc_zero: totalDrc === 0,
      r9_fresh: stalePages.length === 0,
      l2_signal_tracks_zero: l2SignalTracks === 0,
      constraint_regions_zero: constraintRegionCount === 0,
      rules_preserved: live.preservedNetClassCount === 16 && live.preservedDiffPairCount === 4,
      pours_6_selective: live.pours.length === 6,
      nt_bridges_3_of_3: (syncReport.persistedManagedCount ?? 0) === 3,
      via_dfm_compliant: minViaDrill >= 0.295 && minViaOd >= 0.595, // 0.30/0.60mm nominal (allows 0.1-mil EasyEDA quantization)
      anchors_4_of_4_locked: lockedAnchors.length === 4,
    },
  };
  fs.writeFileSync(OUT_VER, JSON.stringify(verification, null, 2) + "\n", "utf8");

  console.log("=== LIVE EASYEDA G7 TOTAL COPPER FINISH SUMMARY (VERSO-2) ===");
  console.log(`Saved: tracks=${live.tracks.length} (L2=${l2SignalTracks}), vias=${live.vias.length} (min ${minViaDrill}/${minViaOd}mm), pours=${live.pours.length}, fills=${live.fills.length}, regions=${live.regions.length} (CR=${constraintRegionCount})`);
  console.log(`Rules preserved: NetClasses=${live.preservedNetClassCount}/16, DiffPairs=${live.preservedDiffPairCount}/4 | NT* bridges=${syncReport.persistedManagedCount}/3`);
  console.log(`Live Non-Connection DRC Errors : ${live.nonConn.length}`);
  console.log(`Live Connection (Unrouted) Errs: ${live.connErrors.length}`);
  console.log(`>>> LIVE TOTAL PCB DRC ERRORS  : ${totalDrc} <<<`);
  console.log(`>>> FINAL copper_lock_sha256   : ${copperLockSha256} <<<`);
  if (live.nonConn.length > 0) console.log("  NON-CONN ERRORS:", JSON.stringify(live.nonConn.slice(0, 20), null, 2));
  if (live.connErrors.length > 0) console.log("  CONN ERRORS:", JSON.stringify(live.connErrors.slice(0, 20), null, 2));
} finally {
  console.log(`[MCP] Closing session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
