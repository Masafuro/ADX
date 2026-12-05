#!/usr/bin/env node
/**
 * VERSO-2 Gate 5.1 + Gate 6 (6_finish): Electrical Finish Applier & Live Total DRC Verifier
 *
 * Idempotently applies:
 *   1. Frozen G4 anchor locks (J0101, J1201, PS0501, U0401) — ZERO footprint moves.
 *   2. All 71/71 G5.1 non-GND signal/power vias & tracks (Via-Before-Track rule, L2=0).
 *   3. All G6 dedicated SMD GND vias (incl. 9x U0801 EP thermal array + CFILT) & short L1 GND stubs.
 *   4. Two mandatory L2 (Layer 15) copper cutouts (TOPO-02 MCU_VREG_LX & TOPO-05 499k HV divider).
 *   5. Two strictly isolated L2 (Layer 15) solid GND pours (GND_OTG perpendicular to GND_ISO) + rebuildAllCopperRegions().
 *      (ZERO Top/Bottom GND pours in Gate 6 — transparent view for naked-eye GND via audit!)
 *   6. Live ADX Reducer Pad sync (sync_reducer_pads.mjs -> 3/3 NT* bridges persisted).
 *   7. Live EasyEDA Pro TOTAL PCB DRC verification (targeting 0 Non-Connection + 0 Connection = 0 TOTAL!).
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const SYNC_REDUCER = path.join(REPO_ROOT, "hardware/library/reducer_pad/tools/sync_reducer_pads.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const G5_STATE_PATH = path.join(ROOT, "5_route/routes_state.json");
const G6_PLAN_PATH = path.join(ROOT, "6_finish/g6_gnd_plan.json");
const OUT_G5_DRC = path.join(ROOT, "5_route/pcb_drc_report.json");
const OUT_G6_DRC = path.join(ROOT, "6_finish/pcb_drc_report.json");
const OUT_SYNC_G5 = path.join(ROOT, "5_route/reducer_pad_sync_report.json");
const OUT_SYNC_G6 = path.join(ROOT, "6_finish/reducer_pad_sync_report.json");
const OUT_PNG_G6 = path.join(ROOT, "6_finish/g6_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });
fs.mkdirSync(path.join(ROOT, "6_finish"), { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const g5State = JSON.parse(fs.readFileSync(G5_STATE_PATH, "utf8"));
const g6Plan = JSON.parse(fs.readFileSync(G6_PLAN_PATH, "utf8"));

const g5Tracks = [];
const g5Vias = [];
for (const [net, info] of Object.entries(g5State.routed_nets || {})) {
  for (const t of info.tracks || []) {
    if (t.layer === 15) {
      console.error(`ANDON ABORT: Illegal trace on L2 Sacred GND Layer 15 for net ${net}!`);
      process.exit(1);
    }
    g5Tracks.push(t);
  }
  for (const v of info.vias || []) g5Vias.push(v);
}

const allVias = [...g5Vias, ...g6Plan.gnd_vias];
const allTracks = [...g5Tracks, ...g6Plan.gnd_tracks];

console.log(`[G6 Apply] Pushing G5.1 (${g5Tracks.length} trks, ${g5Vias.length} vias) + G6 (${g6Plan.gnd_tracks.length} GND stubs, ${g6Plan.gnd_vias.length} GND vias, ${g6Plan.l2_pours.length} L2 pours, ${g6Plan.l2_cutouts.length} L2 cutouts)...`);

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_apply_g6_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
console.log(`[MCP] Session opened: ${session}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  // Step 1: Open project/PCB, lock anchors, clear prior tracks, vias, pours, and L2 cutout regions (NEVER touch G4 prohibit regions!)
  const initRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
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
    if (!comps) throw new Error("PCB document did not become active after retries");

    const lockTargets = new Set(["J0101", "J1201", "PS0501", "U0401"]);
    const lockedAnchors = [];
    for (const c of comps) {
      const des = c.getState_Designator();
      if (lockTargets.has(des)) {
        try {
          await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { primitiveLock: true });
          lockedAnchors.push(des);
        } catch {}
      }
    }

    const oldPours = (await eda.pcb_PrimitivePour.getAll()) || [];
    if (oldPours.length > 0) {
      try { await eda.pcb_PrimitivePour.delete(oldPours.map((p) => p.getState_PrimitiveId())); } catch {}
    }

    // Delete ONLY prior L2 cutout regions (layer === 15), strictly preserving all 7 frozen G4 layer-12 prohibit regions!
    const oldRegions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    let deletedCutouts = 0;
    let preservedG4Regions = 0;
    for (const rg of oldRegions) {
      const ly = rg.getState_Layer?.();
      const nm = String(rg.getState_RuleName?.() || "");
      if (ly === 15 || nm.startsWith("VERSO2_L2_CUTOUT_")) {
        try { await eda.pcb_PrimitiveRegion.delete(rg.getState_PrimitiveId()); deletedCutouts++; } catch {}
      } else {
        preservedG4Regions++;
      }
    }

    const oldLines = ((await eda.pcb_PrimitiveLine.getAll()) || []).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
    if (oldLines.length > 0) {
      const ids = oldLines.map((l) => l.getState_PrimitiveId());
      try { await eda.pcb_PrimitiveLine.delete(ids); } catch {
        for (const id of ids) { try { await eda.pcb_PrimitiveLine.delete(id); } catch {} }
      }
    }
    const oldVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    if (oldVias.length > 0) {
      const ids = oldVias.map((v) => v.getState_PrimitiveId());
      try { await eda.pcb_PrimitiveVia.delete(ids); } catch {
        for (const id of ids) { try { await eda.pcb_PrimitiveVia.delete(id); } catch {} }
      }
    }
    return {
      deletedLines: oldLines.length,
      deletedVias: oldVias.length,
      deletedPours: oldPours.length,
      deletedCutouts,
      preservedG4Regions,
      lockedAnchors: lockedAnchors.sort(),
    };
    `,
    { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid },
    120000
  );
  console.log(`[Step 1] Anchors=${initRes.lockedAnchors.join(",")} | Preserved G4 regions=${initRes.preservedG4Regions} | Cleared lines=${initRes.deletedLines}, vias=${initRes.deletedVias}, pours=${initRes.deletedPours}, cutouts=${initRes.deletedCutouts}`);

  // Step 2: Create ALL Vias FIRST (Via-Before-Track rule!)
  const CHUNK_V = 250;
  let createdVias = 0, failedVias = 0;
  for (let i = 0; i < allVias.length; i += CHUNK_V) {
    const chunk = allVias.slice(i, i + CHUNK_V);
    const r = mcpInvoke(
      session,
      `
      const MM = 1 / 0.0254;
      const snap = (v) => Math.round(v * 1000) / 1000;
      let ok = 0, fail = 0;
      for (const v of INPUT.chunk) {
        try {
          const obj = await eda.pcb_PrimitiveVia.create(
            v.net, snap(v.x * MM), snap(v.y * MM), snap(v.drill * MM), snap(v.od * MM), 0, null, false
          );
          if (obj) ok++; else fail++;
        } catch { fail++; }
      }
      return { ok, fail };
      `,
      { chunk },
      120000
    );
    createdVias += r.ok;
    failedVias += r.fail;
  }
  console.log(`[Step 2] Created vias (G5.1+G6 Via-Before-Track): ${createdVias}/${allVias.length} (fail=${failedVias})`);

  // Step 3: Create ALL Tracks (G5.1 signal/power + G6 short L1 GND stubs)
  const CHUNK_T = 400;
  let createdTracks = 0, failedTracks = 0;
  for (let i = 0; i < allTracks.length; i += CHUNK_T) {
    const chunk = allTracks.slice(i, i + CHUNK_T);
    const r = mcpInvoke(
      session,
      `
      const MM = 1 / 0.0254;
      const snap = (v) => Math.round(v * 1000) / 1000;
      let ok = 0, fail = 0;
      for (const t of INPUT.chunk) {
        try {
          const obj = await eda.pcb_PrimitiveLine.create(
            t.net, t.layer, snap(t.x1 * MM), snap(t.y1 * MM), snap(t.x2 * MM), snap(t.y2 * MM), snap(t.w * MM), false
          );
          if (obj) ok++; else fail++;
        } catch { fail++; }
      }
      return { ok, fail };
      `,
      { chunk },
      120000
    );
    createdTracks += r.ok;
    failedTracks += r.fail;
  }
  console.log(`[Step 3] Created tracks (G5.1+G6): ${createdTracks}/${allTracks.length} (fail=${failedTracks})`);

  // Step 4: Create L2 (Layer 15) Cutout Regions (TOPO-02 VREG_LX & TOPO-05 499k) + L2 Isolated Solid GND Pours + Rebuild!
  const pourRes = mcpInvoke(
    session,
    `
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const toPoly = (ptsMm) => {
      const flat = [];
      for (let i = 0; i < ptsMm.length; i++) {
        const px = snap(ptsMm[i][0] * MM);
        const py = snap(ptsMm[i][1] * MM);
        if (i === 0) flat.push(px, py, "L");
        else flat.push(px, py);
      }
      return eda.pcb_MathPolygon.createPolygon(flat);
    };

    const createdCutouts = [];
    for (const c of INPUT.cutouts) {
      const poly = toPoly([[c.x1_mm, c.y1_mm], [c.x2_mm, c.y1_mm], [c.x2_mm, c.y2_mm], [c.x1_mm, c.y2_mm], [c.x1_mm, c.y1_mm]]);
      // Layer 15 (L2 Inner1 ONLY), ruleType [7, 8] = No Copper Pour / No Plane (NOT a Constraint Region [9]!)
      const rg = await eda.pcb_PrimitiveRegion.create(c.layer, poly, [7, 8], c.name, 10);
      if (rg) {
        try { await eda.pcb_PrimitiveRegion.modify(rg.getState_PrimitiveId(), { primitiveLock: true }); } catch {}
      }
      createdCutouts.push({ name: c.name, id: rg?.getState_PrimitiveId?.() || null, layer: c.layer });
    }

    const createdPours = [];
    for (const pr of INPUT.pours) {
      const poly = toPoly(pr.polygon_mm);
      const po = await eda.pcb_PrimitivePour.create(pr.net, pr.layer, poly, undefined, false, pr.name, 0, 10, false);
      createdPours.push({ name: pr.name, net: pr.net, layer: pr.layer, id: po?.getState_PrimitiveId?.() || null });
    }

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await eda.pcb_Document.save();
    return { createdCutouts, createdPours };
    `,
    { cutouts: g6Plan.l2_cutouts, pours: g6Plan.l2_pours },
    120000
  );
  console.log(`[Step 4] Created L2 cutouts=${pourRes.createdCutouts.length}, L2 pours=${pourRes.createdPours.length} & rebuilt copper regions.`);

  // Step 5: Sync all 3 ADX Reducer Pad (NT*) bridges (TOPO-06)
  const syncOut = execFileSync(
    "node",
    [SYNC_REDUCER, "--session", session, "--no-drc", "--report", OUT_SYNC_G6],
    { encoding: "utf8", maxBuffer: 20 * 1024 * 1024 }
  );
  fs.copyFileSync(OUT_SYNC_G6, OUT_SYNC_G5);
  console.log(`[Step 5] Reducer Pad Sync:\n${syncOut.trim()}`);
  const syncReport = JSON.parse(fs.readFileSync(OUT_SYNC_G6, "utf8"));

  // Step 6: Rebuild pours after sync, save, run FULL Live EasyEDA PCB DRC (Non-Connection AND Connection!), export PNG!
  const drcRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(1000);
    await eda.pcb_Document.save();
    await sleep(1500);
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(1500);

    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    const nonConn = [];
    const connErrors = [];
    const unroutedByNet = {};
    for (const cat of (drcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const it of (sub.list || [])) {
            const n = String(it?.obj1?.net || it?.explanation?.param?.net || sub.name || "UNKNOWN");
            unroutedByNet[n] = (unroutedByNet[n] || 0) + 1;
            connErrors.push({
              sub: sub.name,
              net: n,
              obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
              obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
              pos_mm: it.pos ? { x: +(it.pos.x * 0.254).toFixed(2), y: +(it.pos.y * 0.254).toFixed(2) } : null,
            });
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const it of (sub.list || [])) {
          nonConn.push({
            cat: cat.name,
            sub: sub.name,
            rule: it.ruleName,
            obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
            obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
            net1: it.obj1?.net || "",
            net2: it.obj2?.net || "",
            pos_mm: it.pos ? { x: +(it.pos.x * 0.254).toFixed(2), y: +(it.pos.y * 0.254).toFixed(2) } : null,
            explanation: it.explanation || null,
          });
        }
      }
    }

    const lines = ((await eda.pcb_PrimitiveLine.getAll()) || []).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
    const l2LineCount = lines.filter((l) => l.getState_Layer?.() === 15).length;
    const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
    const regions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const constraintRegionCount = regions.filter((r) => Array.isArray(r.getState_RuleType?.()) && r.getState_RuleType().includes(9)).length;
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];

    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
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
      savedTrackCount: lines.length,
      savedViaCount: vias.length,
      savedPourCount: pours.length,
      savedPours: pours.map((p) => ({ net: p.getState_Net?.(), layer: p.getState_Layer?.(), name: p.getState_Name?.() })),
      savedRegionCount: regions.length,
      constraintRegionCount,
      l2SignalTrackCount: l2LineCount,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      nonConnDrcCount: nonConn.length,
      connDrcCount: connErrors.length,
      totalDrcCount: nonConn.length + connErrors.length,
      nonConnDrcErrors: nonConn,
      connDrcErrors: connErrors,
      unroutedByNet,
      pngBase64,
    };
    `,
    { pcbUuid: projectRef.pcbUuid },
    180000
  );

  if (drcRes.pngBase64) {
    fs.writeFileSync(OUT_PNG_G6, Buffer.from(drcRes.pngBase64, "base64"));
    delete drcRes.pngBase64;
    console.log(`Wrote ${OUT_PNG_G6}`);
  }

  const report = {
    checkedAt: new Date().toISOString(),
    gate: "G6_ELECTRICAL_FINISH_WITH_G5_1",
    project: projectRef.projectName,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    lockedAnchors: initRes.lockedAnchors,
    routedNonGndNetCount: Object.keys(g5State.routed_nets).length,
    totalNetCount: Object.keys(g5State.routed_nets).length + 2,
    g5TrackCount: g5Tracks.length,
    g5ViaCount: g5Vias.length,
    g6GndTrackCount: g6Plan.gnd_tracks.length,
    g6GndViaCount: g6Plan.gnd_vias.length,
    l2CutoutCount: pourRes.createdCutouts.length,
    l2Cutouts: pourRes.createdCutouts,
    reducerPadSync: {
      detectedCount: syncReport.detectedCount ?? null,
      patchedCount: syncReport.patchedCount ?? null,
      created: syncReport.created ?? [],
    },
    ...drcRes,
  };
  fs.writeFileSync(OUT_G6_DRC, JSON.stringify(report, null, 2) + "\n", "utf8");
  fs.writeFileSync(OUT_G5_DRC, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== LIVE EASYEDA TOTAL PCB DRC SUMMARY (VERSO-2 G5.1 + G6) ===");
  console.log(`Saved: tracks=${drcRes.savedTrackCount}, vias=${drcRes.savedViaCount}, pours=${drcRes.savedPourCount} (L1/L4 pours=0!), L2_signal_tracks=${drcRes.l2SignalTrackCount}`);
  console.log(`Rules preserved: NetClasses=${drcRes.preservedNetClassCount}/16, DiffPairs=${drcRes.preservedDiffPairCount}/4, ConstraintRegions=${drcRes.constraintRegionCount}`);
  console.log(`Live Non-Connection DRC Errors : ${drcRes.nonConnDrcCount}`);
  console.log(`Live Connection (Unrouted) Errs: ${drcRes.connDrcCount}`);
  console.log(`>>> LIVE TOTAL PCB DRC ERRORS  : ${drcRes.totalDrcCount} <<<`);
  if (drcRes.nonConnDrcCount > 0) console.log("  NON-CONN ERRORS (first 20):", JSON.stringify(drcRes.nonConnDrcErrors.slice(0, 20), null, 2));
  if (drcRes.connDrcCount > 0) console.log("  CONN ERRORS (first 20):", JSON.stringify(drcRes.connDrcErrors.slice(0, 20), null, 2));
} finally {
  console.log(`[MCP] Closing session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
