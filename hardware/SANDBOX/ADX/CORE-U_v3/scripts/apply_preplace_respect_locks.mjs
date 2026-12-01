#!/usr/bin/env node
/**
 * Phase 4 (4_preplace): Lock-Respecting Collaborative Pre-Place Updater (CORE-U v3)
 *
 * - If user has Sandbox_ADX_CORE_U_v3_INTEGRATED open with PCB tab active, operates live on that
 *   user GUI session (NEVER closing session, NEVER changing viewport, NEVER touching locked parts!).
 * - If PCB tab is closed (saved on disk), opens an isolated CLI session (always closed cleanly in finally{}),
 *   updates ONLY unlocked components (strictly skipping any component with locked === true in EasyEDA!),
 *   preserves all 8 locked ADX 8858 Prohibited Areas & all Phase 3 rules, runs live unrouted PCB DRC,
 *   exports 4_preplace/preplace_full.png, and writes 4_preplace/preplace_report.json.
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
const projectName = projectRef.projectName || projectRef.project;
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

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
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
  (s) => s.status === "alive" && String(s.title || s.path || "").includes(projectName)
);

let targetSession = null;
let openedCli = false;
let mode = null;

for (const us of userSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      mode = "live_user_gui";
      break;
    }
  } catch {}
}

if (!targetSession) {
  console.log(`[COLLAB] PCB tab not active in GUI; opening isolated CLI session for lock-respecting update on ${projectName}...`);
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  if (!targetSession) throw new Error(`Failed to open CLI session: ${JSON.stringify(openResp)}`);
  openedCli = true;
  mode = "isolated_cli";
  await new Promise((r) => setTimeout(r, 2500));
} else {
  console.log(`[COLLAB] Applying unlocked placements live to user GUI session ${targetSession} (NEVER closing session, NEVER touching locked parts)...`);
}

try {
  const applyRes = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { openedCli, projectUuid, pcbUuid, plan } = INPUT;

    if (openedCli) {
      await eda.dmt_Project.openProject(projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(pcbUuid);
      await sleep(3000);
    }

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
    await sleep(1200);

    const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
    const regions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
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

    let pngBase64 = null;
    if (openedCli) {
      try {
        await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -180);
        await sleep(900);
        const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
        if (imgFile) {
          const bytes = new Uint8Array(await imgFile.arrayBuffer());
          let bin = "";
          for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
          pngBase64 = btoa(bin);
        }
      } catch {}
    }

    return {
      collaborativeApply: { skippedLocked, movedCount: movedParts.length, unchangedCount: unchangedParts.length, movedParts },
      verify: {
        placedCount: placedReadback.length,
        lockedRefs: placedReadback.filter((x) => x.locked).map((x) => x.ref),
        preservedRegionCount: regions.length,
        copperTrackCount: copperLines.length,
        viaCount: vias.length,
        preservedNetClassCount: readbackClasses.length,
        preservedDiffPairCount: readbackDiffs.length,
        unroutedAirwireCount: unroutedCount,
        liveNonConnDrcErrorCount: nonConnDrcErrors.length,
        liveNonConnDrcErrors: nonConnDrcErrors,
        placedReadback,
      },
      pngBase64,
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid, plan }
  );

  if (applyRes.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(applyRes.pngBase64, "base64"));
    delete applyRes.pngBase64;
    console.log(`Wrote updated ${OUT_PNG}`);
  }

  const report = {
    schema_version: "1.2",
    appliedAt: new Date().toISOString(),
    mode,
    project: projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    collaborativeApply: applyRes.collaborativeApply,
    result: applyRes.verify,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  const vr = applyRes.verify;
  console.log(`=== COLLABORATIVE PRE-PLACE VERIFICATION SUMMARY (mode=${mode}) ===`);
  console.log(`Skipped Locked (${applyRes.collaborativeApply.skippedLocked.length}): ${applyRes.collaborativeApply.skippedLocked.map((x) => x.ref).join(", ")}`);
  console.log(`Moved unlocked: ${applyRes.collaborativeApply.movedCount} | Unchanged: ${applyRes.collaborativeApply.unchangedCount}`);
  console.log(`Placed: ${vr.placedCount}/70 | Locked preserved: ${vr.lockedRefs.join(", ")} | Regions preserved: ${vr.preservedRegionCount}`);
  console.log(`No-Routing check: copperTracks=${vr.copperTrackCount}, vias=${vr.viaCount}`);
  console.log(`Phase 3 rules preserved: NetClasses=${vr.preservedNetClassCount}/9, DiffPairs=${vr.preservedDiffPairCount}/1`);
  console.log(`Unrouted airwires: ${vr.unroutedAirwireCount} | Live Non-Connection PCB DRC Errors: ${vr.liveNonConnDrcErrorCount}`);
  if (vr.liveNonConnDrcErrorCount > 0) {
    console.log("DRC ERRORS:", JSON.stringify(vr.liveNonConnDrcErrors.slice(0, 10), null, 2));
  }
} finally {
  if (openedCli && targetSession) {
    console.log(`[MCP] Closing & destroying CLI session ${targetSession}...`);
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
