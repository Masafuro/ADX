#!/usr/bin/env node
/**
 * Gate 5 (5_route): Apply Committed Tracks & Vias from 5_route/routes_state.json to EasyEDA Pro PCB
 * and Run Live DRC + Unrouted Airwire Verification (VERSO-4)
 *
 * - Strictly preserves all 288 frozen G4 footprints, 4-layer stackup, 5/5 locked Prohibited Areas,
 *   and all Gate 3 NetClasses (16/16) & DiffPairs (6/6).
 * - Clears prior signal tracks/vias on layers [1, 16, 2] before applying the complete deterministic
 *   state from 5_route/routes_state.json (idempotent!).
 * - Strictly asserts ZERO tracks on Layer 15 (L2 Inner1 = Sacred Solid GND Plane).
 * - Runs Live EasyEDA PCB DRC and reports non-Connection errors & per-net unrouted count!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const STATE_PATH = path.join(ROOT, "5_route/routes_state.json");
const OUT_DRC = path.join(ROOT, "5_route/pcb_drc_report.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const state = JSON.parse(fs.readFileSync(STATE_PATH, "utf8"));

// Flatten tracks & vias and verify L2 (15) == 0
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

console.log(`[Apply] Preparing to push ${allTracks.length} tracks & ${allVias.length} vias (${Object.keys(state.routed_nets).length}/214 nets) to EasyEDA Pro...`);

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
  // Step 1: Open project/PCB and clear existing copper tracks & vias (idempotent)
  const initRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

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
    return { deletedLines: oldLines.length, deletedVias: oldVias.length };
    `,
    { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid },
    120000
  );
  console.log(`[Step 1] Cleared prior routing: lines=${initRes.deletedLines}, vias=${initRes.deletedVias}`);

  // Step 2: Create tracks in chunks of 400 (avoids Bridge 120s per-invoke timeout)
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
  console.log(`[Step 2] Created tracks: ${createdTracks}/${allTracks.length} (fail=${failedTracks})`);

  // Step 3: Create vias in chunks of 250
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
            v.net, snap(v.x * MM), snap(v.y * MM), snap(v.drill * MM), snap(v.od * MM)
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
  console.log(`[Step 3] Created vias: ${createdVias}/${allVias.length} (fail=${failedVias})`);

  // Step 4: Save & run Live PCB DRC!
  const drcRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.pcb_Document.save();
    await sleep(1500);
    // Re-open document once so EasyEDA rebuilds fresh via connectivity ratline cache!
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
    return {
      savedTrackCount: lines.length,
      savedViaCount: vias.length,
      l2SignalTrackCount: l2Count,
      nonConnDrcCount: nonConn.length,
      nonConnDrcErrors: nonConn,
      unroutedByNet,
    };
    `,
    { pcbUuid: projectRef.pcbUuid },
    180000
  );

  const report = {
    checkedAt: new Date().toISOString(),
    project: projectRef.projectName,
    routedNetCount: Object.keys(state.routed_nets).length,
    ...drcRes,
  };
  fs.writeFileSync(OUT_DRC, JSON.stringify(report, null, 2) + "\n", "utf8");

  const routedSet = new Set(Object.keys(state.routed_nets));
  const routedStillUnrouted = Object.entries(drcRes.unroutedByNet).filter(([n]) => routedSet.has(n));

  console.log("=== LIVE EASYEDA PCB DRC SUMMARY ===");
  console.log(`Saved: tracks=${drcRes.savedTrackCount}, vias=${drcRes.savedViaCount}, L2_GND_intrusions=${drcRes.l2SignalTrackCount}`);
  console.log(`Live Non-Connection DRC Errors: ${drcRes.nonConnDrcCount}`);
  console.log(`Routed nets still showing unrouted airwires: ${routedStillUnrouted.length}`);
  if (routedStillUnrouted.length > 0) console.log("  UNROUTED ON ROUTED NETS:", routedStillUnrouted.slice(0, 20));
  if (drcRes.nonConnDrcCount > 0) console.log("  DRC ERRORS (first 20):", JSON.stringify(drcRes.nonConnDrcErrors.slice(0, 20), null, 2));
} finally {
  console.log(`[MCP] Closing session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
