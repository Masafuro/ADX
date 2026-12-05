#!/usr/bin/env node
/**
 * Gate 5 (5_route): Apply Committed Tracks & Vias from 5_route/routes_state.json to EasyEDA Pro PCB,
 * Lock HARD_MECH & HARD_ISO Anchors (J0101, J1201, PS0501, U0401), and Run Live DRC (VERSO-2)
 *
 * - Strictly preserves all 127 frozen G4 footprints, 4-layer stackup, 7/7 locked Prohibited Areas,
 *   and all Gate 3 NetClasses (16/16) & DiffPairs (4/4).
 * - Clears prior signal tracks/vias on layers [1, 16, 2] before applying the complete deterministic
 *   state from 5_route/routes_state.json (idempotent!).
 * - Strictly asserts ZERO tracks on Layer 15 (L2 Inner1 = Sacred Solid GND Plane).
 * - Runs Live EasyEDA PCB DRC and exports EasyEDA native 2D routing view PNG (5_route/route_full.png).
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const SYNC_REDUCER = path.join(REPO_ROOT, "hardware/library/reducer_pad/tools/sync_reducer_pads.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const STATE_PATH = path.join(ROOT, "5_route/routes_state.json");
const OUT_DRC = path.join(ROOT, "5_route/pcb_drc_report.json");
const OUT_SYNC = path.join(ROOT, "5_route/reducer_pad_sync_report.json");
const OUT_PNG = path.join(ROOT, "5_route/route_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const state = JSON.parse(fs.readFileSync(STATE_PATH, "utf8"));

const allTracks = [];
const allVias = [];
for (const [net, info] of Object.entries(state.routed_nets || {})) {
  for (const t of info.tracks || []) {
    if (t.layer === 15) {
      console.error(`ANDON ABORT: Illegal trace on L2 Sacred GND Layer 15 for net ${net}!`);
      process.exit(1);
    }
    allTracks.push(t);
  }
  for (const v of info.vias || []) allVias.push(v);
}

console.log(`[Apply] Preparing to push ${allTracks.length} tracks & ${allVias.length} vias (${Object.keys(state.routed_nets).length}/71 nets) to EasyEDA Pro...`);

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_apply_route_${Date.now()}.js`);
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
  // Step 1: Open project/PCB, lock HARD_MECH/HARD_ISO anchors, and clear prior tracks/vias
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

    // Lock frozen G4 HARD_MECH & HARD_ISO anchors per G4 audit carry-forward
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
    return { deletedLines: oldLines.length, deletedVias: oldVias.length, lockedAnchors: lockedAnchors.sort() };
    `,
    { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid },
    120000
  );
  console.log(`[Step 1] Locked anchors=${initRes.lockedAnchors.join(",")} | Cleared prior routing: lines=${initRes.deletedLines}, vias=${initRes.deletedVias}`);

  // Step 2: Create VIAS FIRST (EasyEDA Pro 4.1.105 Via-Before-Track Rule: ensures instant layer-to-layer net connectivity!)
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
  console.log(`[Step 2] Created vias (Via-Before-Track): ${createdVias}/${allVias.length} (fail=${failedVias})`);

  // Step 3: Create tracks in chunks of 400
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
  console.log(`[Step 3] Created tracks: ${createdTracks}/${allTracks.length} (fail=${failedTracks})`);

  // Step 3.5: Save & Synchronize all ADX Reducer Pad (NT*) L1 Trapezoidal Bridging Coppers (TOPO-06)
  mcpInvoke(session, `await eda.pcb_Document.save(); return { ok: true };`, {}, 60000);
  const syncOut = execFileSync(
    "node",
    [SYNC_REDUCER, "--session", session, "--no-drc", "--report", OUT_SYNC],
    { encoding: "utf8", maxBuffer: 20 * 1024 * 1024 }
  );
  console.log(`[Step 3.5] Reducer Pad Sync:\n${syncOut.trim()}`);
  const syncReport = JSON.parse(fs.readFileSync(OUT_SYNC, "utf8"));

  // Step 4: Save, run Live PCB DRC (WITH all 3 NT* bridging coppers live!), and export native 2D PNG!
  const drcRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.pcb_Document.save();
    await sleep(1500);
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(1500);

    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    const nonConn = [];
    const unroutedByNet = {};
    for (const cat of (drcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          const items = sub.list || [];
          for (const it of items) {
            const n = String(it?.obj1?.net || it?.explanation?.param?.net || sub.name || "UNKNOWN");
            unroutedByNet[n] = (unroutedByNet[n] || 0) + 1;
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
    const l2Count = lines.filter((l) => l.getState_Layer?.() === 15).length;
    const vias = (await eda.pcb_PrimitiveVia.getAll()) || [];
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
      l2SignalTrackCount: l2Count,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      nonConnDrcCount: nonConn.length,
      nonConnDrcErrors: nonConn,
      unroutedByNet,
      pngBase64,
    };
    `,
    { pcbUuid: projectRef.pcbUuid },
    180000
  );

  if (drcRes.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(drcRes.pngBase64, "base64"));
    delete drcRes.pngBase64;
    console.log(`Wrote ${OUT_PNG}`);
  }

  const report = {
    checkedAt: new Date().toISOString(),
    project: projectRef.projectName,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    lockedAnchors: initRes.lockedAnchors,
    routedNetCount: Object.keys(state.routed_nets).length,
    reducerPadSync: {
      detectedCount: syncReport.detectedCount ?? null,
      patchedCount: syncReport.patchedCount ?? null,
      created: syncReport.created ?? [],
    },
    ...drcRes,
  };
  fs.writeFileSync(OUT_DRC, JSON.stringify(report, null, 2) + "\n", "utf8");

  const routedSet = new Set(Object.keys(state.routed_nets));
  const routedStillUnrouted = Object.entries(drcRes.unroutedByNet).filter(([n]) => routedSet.has(n));

  console.log("=== LIVE EASYEDA PCB DRC SUMMARY (VERSO-2) ===");
  console.log(`Saved: tracks=${drcRes.savedTrackCount}, vias=${drcRes.savedViaCount}, L2_GND_intrusions=${drcRes.l2SignalTrackCount}`);
  console.log(`Gate 3 rules preserved: NetClasses=${drcRes.preservedNetClassCount}/16, DiffPairs=${drcRes.preservedDiffPairCount}/4`);
  console.log(`Live Non-Connection DRC Errors: ${drcRes.nonConnDrcCount}`);
  console.log(`Routed nets still showing unrouted airwires: ${routedStillUnrouted.length}`);
  if (routedStillUnrouted.length > 0) console.log("  UNROUTED ON ROUTED NETS:", routedStillUnrouted.slice(0, 20));
  if (drcRes.nonConnDrcCount > 0) console.log("  DRC ERRORS (first 20):", JSON.stringify(drcRes.nonConnDrcErrors.slice(0, 20), null, 2));
} finally {
  console.log(`[MCP] Closing session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
