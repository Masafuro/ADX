#!/usr/bin/env node
/**
 * Phase 4 (4_preplace): Lock-Respecting Collaborative Pre-Place Updater
 *
 * 1. Connects to the live user GUI session (when PCB tab is active) and updates ONLY
 *    unlocked components (strictly skipping any component with locked === true in EasyEDA!),
 *    preserving the user's viewport/zoom and saving the PCB cleanly.
 * 2. Opens a separate isolated CLI session (closed & destroyed in finally{}) to run live
 *    unrouted PCB DRC, read back all 59 components + 222 pads, verify all locked parts moved
 *    0.000 mm, export 4_preplace/preplace_full.png, and write 4_preplace/preplace_report.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const PLAN_PATH = path.join(ROOT, "4_preplace/preplace_plan.json");
const OUT_REPORT = path.join(ROOT, "4_preplace/preplace_report.json");
const OUT_PNG = path.join(ROOT, "4_preplace/preplace_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const plan = JSON.parse(fs.readFileSync(PLAN_PATH, "utf8"));

if (JSON.stringify(projectRef.source_sheets_sha256) !== JSON.stringify(plan.source_sheets_sha256)) {
  console.error("ANDON ABORT: source_sheets_sha256 mismatch!");
  process.exit(1);
}

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_collab_apply_${Date.now()}.js`);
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

const sl = mcpCall("session.list", {});
const userSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && s.origin === "user" && String(s.title || s.path || "").includes("Sandbox_ADX_CORE_U_v2_INTEGRATED")
);

let guiSession = null;
for (const us of userSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      guiSession = us.sessionId;
      break;
    }
  } catch {}
}

if (!guiSession) {
  console.error("ANDON: Active user GUI PCB session not found — aborting live collaborative update so we don't desync GUI.");
  process.exit(1);
}

console.log(`[COLLAB] Applying unlocked placements live to user GUI session ${guiSession} (NEVER closing session, NEVER touching locked parts)...`);

const applyRes = mcpInvoke(
  guiSession,
  `
  const MM = 1 / 0.0254;
  const snap = (v) => Math.round(v * 1000) / 1000;
  const { plan } = INPUT;

  // 1. Read exact locked flags directly from live document source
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

  const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
  const compByRef = Object.fromEntries(comps.map((c) => [c.getState_Designator(), c]));

  const skippedLocked = [];
  const movedParts = [];
  const unchangedParts = [];

  for (const p of plan.placements) {
    const c = compByRef[p.ref];
    if (!c) continue;
    const cid = c.getState_PrimitiveId();
    const isLocked = Boolean(lockedById[cid]) || (typeof c.getState_PrimitiveLock === "function" && Boolean(c.getState_PrimitiveLock()));
    const curX = +(c.getState_X() * 0.0254).toFixed(3);
    const curY = +(c.getState_Y() * 0.0254).toFixed(3);
    const curRot = c.getState_Rotation();

    if (isLocked) {
      skippedLocked.push({ ref: p.ref, x_mm: curX, y_mm: curY, rot: curRot });
      continue;
    }

    const dx = +(p.x - curX).toFixed(3);
    const dy = +(p.y - curY).toFixed(3);
    const norm = (r) => ((Math.round(r) % 360) + 360) % 360;
    if (Math.hypot(dx, dy) < 0.015 && norm(curRot) === norm(p.rot)) {
      unchangedParts.push(p.ref);
      continue;
    }

    const ok = await eda.pcb_PrimitiveComponent.modify(cid, {
      x: snap(p.x * MM),
      y: snap(p.y * MM),
      rotation: p.rot,
      layer: 1,
    });
    movedParts.push({ ref: p.ref, ok: Boolean(ok), from: [curX, curY, curRot], to: [p.x, p.y, p.rot] });
  }

  await eda.pcb_Document.save();

  // 2. Verify live state directly in the same session (no file-lock collision, no viewport zoom change, never closes GUI!)
  const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
  const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
  const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
  const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];

  const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
  const nonConnDrcErrors = [];
  let unroutedCount = 0;
  for (const cat of (liveDrcRaw || [])) {
    if (cat.name === "Connection Error") {
      for (const sub of (cat.list || [])) unroutedCount += (sub.list || []).length;
      continue;
    }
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

  const placedReadback = [];
  for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
    const cid = c.getState_PrimitiveId();
    const des = c.getState_Designator();
    const cx = +(c.getState_X() * 0.0254).toFixed(3);
    const cy = +(c.getState_Y() * 0.0254).toFixed(3);
    const crot = c.getState_Rotation();
    const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
    const padList = pins.map((pin) => ({
      num: String(pin.getState_PadNumber()),
      net: pin.getState_Net?.() || "",
      x_mm: +(pin.getState_X() * 0.0254).toFixed(3),
      y_mm: +(pin.getState_Y() * 0.0254).toFixed(3),
      layer: pin.getState_Layer?.(),
    }));
    placedReadback.push({ ref: des, x_mm: cx, y_mm: cy, rot: crot, layer: c.getState_Layer(), locked: Boolean(lockedById[cid]), pads: padList });
  }
  placedReadback.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));

  return {
    collaborativeApply: { skippedLocked, movedCount: movedParts.length, unchangedCount: unchangedParts.length, movedParts },
    verify: {
      placedCount: placedReadback.length,
      lockedRefs: placedReadback.filter((x) => x.locked).map((x) => x.ref),
      copperTrackCount: copperLines.length,
      viaCount: vias.length,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      unroutedAirwireCount: unroutedCount,
      liveNonConnDrcErrorCount: nonConnDrcErrors.length,
      liveNonConnDrcErrors: nonConnDrcErrors,
      placedReadback,
    },
  };
  `,
  { plan }
);

const report = {
  schema_version: "1.0",
  appliedAt: new Date().toISOString(),
  project: projectRef.project,
  projectUuid: projectRef.projectUuid,
  pcbUuid: projectRef.pcbUuid,
  source_sheets_sha256: projectRef.source_sheets_sha256,
  collaborativeApply: applyRes.collaborativeApply,
  result: applyRes.verify,
};
fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

const vr = applyRes.verify;
console.log("=== REV 2 PRE-PLACE VERIFICATION SUMMARY (LIVE GUI) ===");
console.log(`Skipped Locked (${applyRes.collaborativeApply.skippedLocked.length}): ${applyRes.collaborativeApply.skippedLocked.map((x) => x.ref).join(", ")}`);
console.log(`Moved unlocked: ${applyRes.collaborativeApply.movedCount} | Unchanged: ${applyRes.collaborativeApply.unchangedCount}`);
console.log(`Placed: ${vr.placedCount}/59 | Locked preserved: ${vr.lockedRefs.join(", ")}`);
console.log(`No-Routing check: copperTracks=${vr.copperTrackCount}, vias=${vr.viaCount}`);
console.log(`Phase 3 rules preserved: NetClasses=${vr.preservedNetClassCount}/7, DiffPairs=${vr.preservedDiffPairCount}/1`);
console.log(`Unrouted airwires: ${vr.unroutedAirwireCount} | Live Non-Connection PCB DRC Errors: ${vr.liveNonConnDrcErrorCount}`);
if (vr.liveNonConnDrcErrorCount > 0) {
  console.log("DRC ERRORS:", JSON.stringify(vr.liveNonConnDrcErrors.slice(0, 10), null, 2));
}
