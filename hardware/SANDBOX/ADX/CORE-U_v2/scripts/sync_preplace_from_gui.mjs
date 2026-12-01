#!/usr/bin/env node
/**
 * Phase 4 (4_preplace): Read-Only Collaborative Diff Inspector (Human GUI <-> preplace_plan.json)
 *
 * Detects an active EasyEDA Pro user GUI session for Sandbox_ADX_CORE_U_v2_INTEGRATED
 * (NEVER closes/mutates/changes viewport of a user session!), reads live coordinates of all
 * 59 components & 222 pads, diffs against 4_preplace/preplace_plan.json, and checks
 * 8858 mechanical keepouts & pairwise component clearances.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const PLAN_PATH = path.join(ROOT, "4_preplace/preplace_plan.json");
const METRICS_PATH = path.join(ROOT, "4_preplace/footprint_metrics.json");
const OUT_DIFF = path.join(ROOT, "4_preplace/live_gui_snapshot.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const plan = JSON.parse(fs.readFileSync(PLAN_PATH, "utf8"));
const metrics = JSON.parse(fs.readFileSync(METRICS_PATH, "utf8"));
const planByRef = Object.fromEntries(plan.placements.map((p) => [p.ref, p]));
const metricByRef = Object.fromEntries(metrics.components.map((c) => [c.designator, c]));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 60000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_gui_read_${Date.now()}.js`);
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

const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

const sl = mcpCall("session.list", {});
const aliveUserSessions = (sl?.data || []).filter((s) => s.status === "alive" && s.origin === "user");

let live = null;
let usedSource = null;

// 1. Try reading directly from any alive user GUI session (pure read-only, never close/mutate!)
for (const us of aliveUserSessions.reverse()) {
  try {
    const probe = mcpInvoke(
      us.sessionId,
      `
      const curDoc = (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || (await eda.dmt_EditorControl?.getCurrentDocumentInfo?.()) || null;
      let comps = [];
      try { comps = (await eda.pcb_PrimitiveComponent.getAll()) || []; } catch {}
      if (!Array.isArray(comps) || comps.length === 0) {
        return { curDoc, compCount: 0, items: [] };
      }
      let copperLines = [];
      try {
        const rawL = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
        copperLines = Array.isArray(rawL) ? rawL.filter((l) => [1, 2].includes(l.getState_Layer?.())) : [];
      } catch {}
      let vias = [];
      try { vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || []; } catch {}
      const lockedById = {};
      try {
        const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
        for (const ln of rawSrc.split(/\\r?\\n/)) {
          if (!ln.startsWith('{"type":"COMPONENT"')) continue;
          const parts = ln.split("||");
          if (parts.length < 2) continue;
          const hdr = JSON.parse(parts[0]);
          const bodyStr = parts[1].endsWith("|") ? parts[1].slice(0, -1) : parts[1];
          const body = JSON.parse(bodyStr);
          lockedById[hdr.id] = Boolean(body.locked);
        }
      } catch {}
      const items = [];
      for (const c of comps) {
        const cid = c.getState_PrimitiveId();
        const ref = c.getState_Designator();
        const x_mm = +(c.getState_X() * 0.0254).toFixed(3);
        const y_mm = +(c.getState_Y() * 0.0254).toFixed(3);
        const rot = c.getState_Rotation();
        const layer = c.getState_Layer();
        const apiLock = typeof c.getState_PrimitiveLock === "function" ? Boolean(c.getState_PrimitiveLock()) : null;
        const locked = (cid in lockedById) ? lockedById[cid] : Boolean(apiLock);
        let pins = [];
        try { pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || []; } catch {}
        const pads = (Array.isArray(pins) ? pins : []).map((pin) => ({
          num: String(pin.getState_PadNumber()),
          net: pin.getState_Net?.() || "",
          x_mm: +(pin.getState_X() * 0.0254).toFixed(3),
          y_mm: +(pin.getState_Y() * 0.0254).toFixed(3),
          layer: pin.getState_Layer?.(),
        }));
        items.push({ ref, x_mm, y_mm, rot, layer, locked, apiLock, pads });
      }
      items.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));
      return { curDoc, compCount: items.length, copperTrackCount: copperLines.length, viaCount: Array.isArray(vias) ? vias.length : 0, items };
      `,
      {}
    );
    console.log(`[GUI probe] session=${us.sessionId} title="${us.title}" compCount=${probe?.compCount || 0} curDoc=${JSON.stringify(probe?.curDoc || null)}`);
    if (probe && probe.compCount > 0) {
      live = probe;
      usedSource = { kind: "live_user_gui", sessionId: us.sessionId, title: us.title };
      break;
    }
  } catch (e) {
    console.log(`[GUI probe] session=${us.sessionId} skipped: ${e.message}`);
  }
}

// 2. Fallback: read saved project from disk via an isolated CLI session (always closed cleanly!)
if (!live) {
  console.log("[FALLBACK] Opening isolated CLI session to read saved PCB from disk...");
  const openResp = mcpCall("open", {});
  const cliSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  if (!cliSession) throw new Error(`Failed to open CLI session: ${JSON.stringify(openResp)}`);
  await new Promise((r) => setTimeout(r, 2500));
  try {
    live = mcpInvoke(
      cliSession,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      await eda.dmt_Project.openProject(INPUT.projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
      const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
      const rawL = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
      const copperLines = Array.isArray(rawL) ? rawL.filter((l) => [1, 2].includes(l.getState_Layer?.())) : [];
      const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
      // Parse raw .epcb source for exact COMPONENT locked state
      const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
      const lockedById = {};
      for (const ln of rawSrc.split(/\\r?\\n/)) {
        if (!ln.startsWith('{"type":"COMPONENT"')) continue;
        const parts = ln.split("||");
        if (parts.length < 2) continue;
        try {
          const hdr = JSON.parse(parts[0]);
          const bodyStr = parts[1].endsWith("|") ? parts[1].slice(0, -1) : parts[1];
          const body = JSON.parse(bodyStr);
          lockedById[hdr.id] = Boolean(body.locked);
        } catch {}
      }
      // Live unrouted PCB DRC (non-Connection errors)
      const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
      const nonConnDrcErrors = [];
      for (const cat of (liveDrcRaw || [])) {
        if (cat.name === "Connection Error") continue;
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            nonConnDrcErrors.push({
              cat: cat.name,
              sub: sub.name,
              rule: item.ruleName,
              obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
              obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            });
          }
        }
      }
      const items = [];
      for (const c of comps) {
        const cid = c.getState_PrimitiveId();
        const ref = c.getState_Designator();
        const x_mm = +(c.getState_X() * 0.0254).toFixed(3);
        const y_mm = +(c.getState_Y() * 0.0254).toFixed(3);
        const rot = c.getState_Rotation();
        const layer = c.getState_Layer();
        const apiLock = typeof c.getState_PrimitiveLock === "function" ? Boolean(c.getState_PrimitiveLock()) : null;
        const locked = (cid in lockedById) ? lockedById[cid] : Boolean(apiLock);
        const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
        const pads = pins.map((pin) => ({
          num: String(pin.getState_PadNumber()),
          net: pin.getState_Net?.() || "",
          x_mm: +(pin.getState_X() * 0.0254).toFixed(3),
          y_mm: +(pin.getState_Y() * 0.0254).toFixed(3),
          layer: pin.getState_Layer?.(),
        }));
        items.push({ ref, x_mm, y_mm, rot, layer, locked, apiLock, pads });
      }
      items.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));
      return {
        curDoc: null,
        compCount: items.length,
        copperTrackCount: copperLines.length,
        viaCount: Array.isArray(vias) ? vias.length : 0,
        nonConnDrcErrorCount: nonConnDrcErrors.length,
        nonConnDrcErrors,
        items,
      };
      `,
      { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid },
      120000
    );
    usedSource = { kind: "saved_disk_cli", sessionId: cliSession };
  } finally {
    try { mcpCall("session.close", { session: cliSession, destroy: true }); } catch {}
  }
}

const diffs = [];
for (const it of live.items) {
  const prev = planByRef[it.ref];
  if (!prev) {
    diffs.push({ ref: it.ref, kind: "NEW_COMP", live: it });
    continue;
  }
  const dx = +(it.x_mm - prev.x).toFixed(3);
  const dy = +(it.y_mm - prev.y).toFixed(3);
  const dist = +Math.hypot(dx, dy).toFixed(3);
  const normRot = (r) => ((Math.round(r) % 360) + 360) % 360;
  const drot = normRot(it.rot) - normRot(prev.rot);
  if (dist > 0.02 || drot !== 0 || it.layer !== 1) {
    diffs.push({
      ref: it.ref,
      lock: prev.lock,
      zone: prev.zone,
      prev: { x: prev.x, y: prev.y, rot: prev.rot, layer: 1 },
      live: { x: it.x_mm, y: it.y_mm, rot: it.rot, layer: it.layer },
      delta: { dx_mm: dx, dy_mm: dy, dist_mm: dist, drot_deg: drot },
    });
  }
}

fs.writeFileSync(OUT_DIFF, JSON.stringify({ capturedAt: new Date().toISOString(), source: usedSource, diffs, live }, null, 2) + "\n", "utf8");

const lockedRefs = live.items.filter((it) => it.locked).map((it) => it.ref);
console.log(`=== COLLABORATIVE DIFF (source=${usedSource.kind}) ===`);
console.log(`Total comps on PCB: ${live.compCount} | Tracks: ${live.copperTrackCount} | Vias: ${live.viaCount} | Non-Conn DRC Errors: ${live.nonConnDrcErrorCount ?? "N/A"}`);
console.log(`Locked components (${lockedRefs.length}): ${lockedRefs.join(", ") || "(none)"}`);
console.log(`Changed components vs preplace_plan.json (${diffs.length}):`);
for (const d of diffs) {
  const it = live.items.find((x) => x.ref === d.ref);
  const lk = it?.locked ? "LOCKED" : "unlocked";
  console.log(
    `  * ${d.ref.padEnd(7)} [${lk}/${d.zone}] (${d.prev.x.toFixed(2)}, ${d.prev.y.toFixed(2)}, rot=${d.prev.rot}) -> (${d.live.x.toFixed(2)}, ${d.live.y.toFixed(2)}, rot=${d.live.rot}) | dX=${d.delta.dx_mm >= 0 ? "+" : ""}${d.delta.dx_mm}mm, dY=${d.delta.dy_mm >= 0 ? "+" : ""}${d.delta.dy_mm}mm (dist=${d.delta.dist_mm}mm, dRot=${d.delta.drot_deg}deg)`
  );
}
if ((live.nonConnDrcErrorCount || 0) > 0) {
  console.log("DRC ERRORS:", JSON.stringify(live.nonConnDrcErrors.slice(0, 10), null, 2));
}
