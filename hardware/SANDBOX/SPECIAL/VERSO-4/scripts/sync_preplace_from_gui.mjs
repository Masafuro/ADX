#!/usr/bin/env node
/**
 * Gate 4 (4_preplace): Read-Only Collaborative Diff Inspector (Human GUI <-> preplace_plan.json) — VERSO-4
 *
 * Detects an active EasyEDA Pro user GUI session for Sandbox_VERSO4_INTEGRATED_87021
 * (strictly matched by project name & pcbUuid — NEVER closes or mutates user GUI!),
 * reads live coordinates & locked state of all 288 footprints (278 real + 10 NT/K_NT),
 * and diffs against 4_preplace/preplace_plan.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const PLAN_PATH = path.join(ROOT, "4_preplace/preplace_plan.json");
const OUT_DIFF = path.join(ROOT, "4_preplace/live_gui_snapshot.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const projectName = projectRef.projectName || projectRef.project;
const plan = JSON.parse(fs.readFileSync(PLAN_PATH, "utf8"));
const planByRef = Object.fromEntries(plan.placements.map((p) => [p.ref, p]));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 90000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_gui_read_${Date.now()}.js`);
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

const sl = mcpCall("session.list", {});
const aliveUserSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && String(s.title || s.path || "").includes(projectName)
);

const READ_JS = `
  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const rawL = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
  const copperLines = Array.isArray(rawL) ? rawL.filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.())) : [];
  const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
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
    items.push({ ref, x_mm, y_mm, rot, layer, locked });
  }
  items.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));
  return { compCount: items.length, copperTrackCount: copperLines.length, viaCount: vias.length, items };
`;

let live = null;
let usedSource = null;

for (const us of aliveUserSessions.reverse()) {
  try {
    const curDoc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (curDoc && curDoc.uuid === projectRef.pcbUuid) {
      live = mcpInvoke(us.sessionId, READ_JS, {}, 90000);
      usedSource = `user_gui:${us.sessionId}`;
      break;
    }
  } catch {}
}

if (!live) {
  console.log("[MCP] No active matching PCB tab in user GUI; opening isolated read-only CLI session...");
  const openResp = mcpCall("open", {});
  const session = openResp?.data?.sessionId || openResp?.sessionId;
  await new Promise((r) => setTimeout(r, 2500));
  try {
    live = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      await eda.dmt_Project.openProject(INPUT.projectUuid);
      await sleep(3500);
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
      ${READ_JS}
      `,
      { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid },
      120000
    );
    usedSource = `isolated_cli:${session}`;
  } finally {
    try { mcpCall("session.close", { session, destroy: true }); } catch {}
  }
}

const moved = [];
const lockedRefs = [];
for (const it of live.items) {
  if (it.locked) lockedRefs.push(it.ref);
  const pl = planByRef[it.ref];
  if (!pl) continue;
  const dx = +(it.x_mm - pl.x).toFixed(3);
  const dy = +(it.y_mm - pl.y).toFixed(3);
  const drot = ((it.rot - pl.rot) % 360 + 360) % 360;
  if (Math.hypot(dx, dy) > 0.02 || drot !== 0) {
    moved.push({ ref: it.ref, locked: it.locked, plan: [pl.x, pl.y, pl.rot], gui: [it.x_mm, it.y_mm, it.rot], delta: [dx, dy, drot] });
  }
}

const snap = {
  capturedAt: new Date().toISOString(),
  source: usedSource,
  compCount: live.compCount,
  copperTrackCount: live.copperTrackCount,
  viaCount: live.viaCount,
  lockedCount: lockedRefs.length,
  lockedRefs,
  movedCount: moved.length,
  moved,
  items: live.items,
};
fs.writeFileSync(OUT_DIFF, JSON.stringify(snap, null, 2) + "\n", "utf8");
console.log(`Captured ${OUT_DIFF} from ${usedSource}: comps=${live.compCount}, locked=${lockedRefs.length}, moved=${moved.length}, tracks=${live.copperTrackCount}, vias=${live.viaCount}`);
if (lockedRefs.length) console.log("Locked refs:", lockedRefs.join(", "));
if (moved.length) console.log("Moved refs:", moved.slice(0, 20));
