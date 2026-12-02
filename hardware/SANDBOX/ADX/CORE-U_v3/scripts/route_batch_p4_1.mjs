#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P4 Batch 1 (#27 ADX_P02_CLK, #28 ADX_P03_DE, #29 ADX_P04_TX)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p4_27_29.json)
 * - Supports `--rollback` for 1-click undo
 * - ZERO component moves!
 * - #27 ADX_P02_CLK: 0 vias, 100% Top Layer, >= 2.5mm separation from ADX_P01_AIN
 * - #28 ADX_P03_DE : 2 standard vias (0.60/0.30mm), 1 short L2 tunnel under 3V3_MCU_VDD, then Top Layer
 * - #29 ADX_P04_TX : 0 vias, 100% Top Layer, leaves clean room for #30..#37
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p4_27_29.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p4b1_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session for Sandbox_ADX_CORE_U_v3_INTEGRATED");
const session = match.sessionId;

if (isRollback) {
  const snap = JSON.parse(fs.readFileSync(SNAP_PATH, "utf8"));
  const rb = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(700);
    const arr = (x) => (Array.isArray(x) ? x : []);
    const keepL = new Set(INPUT.keepLineIds), keepV = new Set(INPUT.keepViaIds);
    let dl = 0, dv = 0;
    for (let pass = 0; pass < 3; pass++) {
      const del = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && !keepL.has(l.getState_PrimitiveId()));
      if (!del.length) break;
      for (const l of del) { await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId()); dl++; }
    }
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (!keepV.has(v.getState_PrimitiveId())) { await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId()); dv++; }
    }
    await eda.pcb_Document.save();
    return { dl, dv };
  `, { pcbUuid: REF.pcbUuid, keepLineIds: snap.lineIds, keepViaIds: snap.viaIds });
  console.log("[ROLLBACK COMPLETE]", rb);
  process.exit(0);
}

const snapRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(700);
  const arr = (x) => (Array.isArray(x) ? x : []);
  return {
    lineIds: arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.())).map((l) => l.getState_PrimitiveId()),
    viaIds: arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => v.getState_PrimitiveId()),
  };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P4B1 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254;
  const MM_TO_MIL = 1 / 0.0254;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const arr = (x) => (Array.isArray(x) ? x : []);

  const TARGETS = new Set(["ADX_P02_CLK", "ADX_P03_DE", "ADX_P04_TX"]);
  for (let pass = 0; pass < 3; pass++) {
    const oldL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && TARGETS.has(String(l.getState_Net?.() || "")));
    if (!oldL.length) break;
    for (const l of oldL) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    await sleep(150);
  }
  for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
    if (TARGETS.has(String(v.getState_Net?.() || ""))) await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
  }

  const padMap = {};
  for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
    const ref = String(c.getState_Designator?.() || "").trim();
    for (const p of arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()))) {
      padMap[ref + "." + String(p.getState_PadNumber?.() ?? "")] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
    }
  }
  const P = (k) => { if (!padMap[k]) throw new Error("Missing " + k); return padMap[k]; };

  let createdTracks = 0, createdVias = 0;
  async function poly(net, layer, w_mm, pts) {
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      if (Math.hypot(x2 - x1, y2 - y1) < 0.01) continue;
      await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM_TO_MIL, y1 * MM_TO_MIL, x2 * MM_TO_MIL, y2 * MM_TO_MIL, w_mm * MM_TO_MIL, false);
      createdTracks++;
    }
  }
  async function via(net, x_mm, y_mm, drill_mm = 0.30, od_mm = 0.60) {
    await eda.pcb_PrimitiveVia.create(net, x_mm * MM_TO_MIL, y_mm * MM_TO_MIL, drill_mm * MM_TO_MIL, od_mm * MM_TO_MIL);
    createdVias++;
  }

  // #27 ADX_P02_CLK (SIG_STD, 0.20 mm, Top ONLY, 0 vias, >=2.5mm away from ADX_P01_AIN)
  // U0901.2 (42.09, 35.40) -> X=41.00 up past R0901 -> 45-deg to X=36.38 (between CN1001.3 & .5) -> CN1001.4 (35.11, 52.27)
  await poly("ADX_P02_CLK", 1, 0.20, [
    P("U0901.2"),
    [41.00, P("U0901.2")[1]],
    [41.00, 41.20],
    [36.38, 45.82],
    [36.38, 51.00],
    P("CN1001.4"),
  ]);

  // #28 ADX_P03_DE (SIG_STD, 0.20 mm, 2 standard vias, 1 short 4.6mm L2 tunnel under 3V3_MCU_VDD -> Top parallel to #27)
  // U0901.5 (42.09, 34.20) -> Via #1 (41.30, 33.41) -> L2 up to Via #2 (41.55, 38.20) -> Top parallel to X=38.92 (between CN1001.5 & .7) -> CN1001.6 (37.65, 52.27)
  await poly("ADX_P03_DE", 1, 0.20, [
    P("U0901.5"),
    [41.30, 33.41],
  ]);
  await via("ADX_P03_DE", 41.30, 33.41);
  await via("ADX_P03_DE", 41.80, 38.20);
  await poly("ADX_P03_DE", 2, 0.20, [
    [41.30, 33.41],
    [41.30, 37.70],
    [41.80, 38.20],
  ]);
  await poly("ADX_P03_DE", 1, 0.20, [
    [41.80, 38.20],
    [41.80, 41.95],
    [38.92, 44.83],
    [38.92, 51.00],
    P("CN1001.6"),
  ]);

  // #29 ADX_P04_TX (SIG_STD, 0.20 mm, Top ONLY, 0 vias)
  // U0901.20 (42.70, 36.41) -> straight up to Y=43.00 -> 45-deg to X=40.19 -> CN1001.7 (40.19, 49.73)
  await poly("ADX_P04_TX", 1, 0.20, [
    P("U0901.20"),
    [P("U0901.20")[0], 43.00],
    [P("CN1001.7")[0], 45.51],
    P("CN1001.7"),
  ]);

  await sleep(900);

  const drcRaw = arr(await eda.pcb_Drc.check(false, false, true));
  const nonConn = [];
  const connUnrouted = {};
  for (const item of drcRaw) {
    const name = String(item?.name || "");
    if (name.toLowerCase().includes("connection error")) {
      for (const sub of arr(item.list)) connUnrouted[sub.name] = sub.count || arr(sub.list).length;
    } else {
      nonConn.push({
        name,
        count: item.count,
        samples: arr(item.list).slice(0, 6).map((s) => ({
          name: s.name,
          detail: arr(s.list).slice(0, 3).map((e) => ({ o1: e.obj1?.suffix, o2: e.obj2?.suffix, type: e.errorType, pos: e.pos })),
        })),
      });
    }
  }

  const batchUnrouted = {
    ADX_P02_CLK: connUnrouted["ADX_P02_CLK"] || 0,
    ADX_P03_DE: connUnrouted["ADX_P03_DE"] || 0,
    ADX_P04_TX: connUnrouted["ADX_P04_TX"] || 0,
  };
  const ok = nonConn.length === 0 && Object.values(batchUnrouted).every((v) => v === 0);
  if (ok) await eda.pcb_Document.save();
  return { createdTracks, createdVias, batchUnrouted, nonConnCount: nonConn.length, nonConn, saved: ok };
`, {}, 120000);

console.log("[P4 BATCH 1 RESULT]", JSON.stringify(res, null, 2));
if (!res.saved) process.exit(2);
