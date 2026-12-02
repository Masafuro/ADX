#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P4 Batch 4 (#37 MCU_UPDI, #38 CH342_UPDI_TX, #39 MCU_USB_TX)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p4_37_39.json) + `--rollback`
 * - ZERO component moves!
 * - #38 CH342_UPDI_TX : 0 vias, 100% Top Layer (~3.8mm)
 * - #37 MCU_UPDI      : 3 standard vias, threads cleanly between TX/CS into U0901.19
 * - #39 MCU_USB_TX    : 2 standard vias, cleanly routes U0201.6 -> U0901.12 via open South L2 pocket
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p4_37_39.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p4b4_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P4B4 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254;
  const MM_TO_MIL = 1 / 0.0254;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const arr = (x) => (Array.isArray(x) ? x : []);

  const TARGETS = new Set(["MCU_UPDI", "CH342_UPDI_TX", "MCU_USB_TX"]);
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

  // #38 CH342_UPDI_TX (SIG_STD, 0.20 mm, Top ONLY, 0 vias)
  await poly("CH342_UPDI_TX", 1, 0.20, [
    P("U0201.8"),
    [P("U0201.8")[0], 31.91],
    P("D0201.1"),
  ]);

  // #37 MCU_UPDI (SIG_STD, 0.18-0.20 mm, 3 standard vias)
  // U0201.9 -> left around D0201.1 -> D0201.2 -> Via #1 (35.40, 38.13) -> L2 under ADX_P01_AIN -> Via #2 (39.39, 39.30) -> R0901.2
  // -> L2 cleanly through Y=39.30 gap (between DE via 38.2 & RX via 40.2) -> up to Via #3 (43.30, 43.20) -> Top down X=43.10 (0.18mm) -> U0901.19
  await poly("MCU_UPDI", 1, 0.20, [
    P("U0201.9"),
    [P("U0201.9")[0], 30.80],
    [30.70, 31.64],
    [30.70, 33.43],
    P("D0201.2"),
    [32.03, 35.40],
    [34.76, 38.13],
    [35.40, 38.13],
  ]);
  await via("MCU_UPDI", 35.40, 38.13);
  await via("MCU_UPDI", 39.39, 39.30);
  await via("MCU_UPDI", 43.30, 43.20);
  await poly("MCU_UPDI", 2, 0.20, [
    [35.40, 38.13],
    [36.57, 39.30],
    [39.39, 39.30],
    [42.20, 39.30],
    [43.30, 40.40],
    [43.30, 43.20],
  ]);
  await poly("MCU_UPDI", 1, 0.20, [[39.39, 39.30], P("R0901.2")]);
  await poly("MCU_UPDI", 1, 0.18, [
    [43.30, 43.20],
    [43.10, 43.00],
    P("U0901.19"),
  ]);

  // #39 MCU_USB_TX (SIG_STD, 0.20 mm, 2 standard vias)
  // U0201.6 (34.54, 28.87) -> Top down-right to Via #1 (37.80, 27.60) -> L2 across wide-open South valley (Y=27.60)
  // -> up to Via #2 (45.75, 33.50) -> Top parallel under SDA -> U0901.12 (44.91, 34.60)
  await poly("MCU_USB_TX", 1, 0.20, [
    P("U0201.6"),
    [35.81, 27.60],
    [37.80, 27.60],
  ]);
  await via("MCU_USB_TX", 37.80, 27.60);
  await via("MCU_USB_TX", 45.75, 33.50);
  await poly("MCU_USB_TX", 2, 0.20, [
    [37.80, 27.60],
    [44.50, 27.60],
    [45.75, 28.85],
    [45.75, 30.20],
    [45.00, 30.95],
    [45.00, 32.75],
    [45.75, 33.50],
  ]);
  await poly("MCU_USB_TX", 1, 0.20, [
    [45.75, 33.50],
    [45.75, 34.00],
    [45.15, 34.60],
    P("U0901.12"),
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
        samples: arr(item.list).slice(0, 8).map((s) => ({
          name: s.name,
          detail: arr(s.list).slice(0, 4).map((e) => ({ o1: e.obj1?.suffix, o2: e.obj2?.suffix, type: e.errorType, pos: e.pos })),
        })),
      });
    }
  }

  const batchUnrouted = {
    MCU_UPDI: connUnrouted["MCU_UPDI"] || 0,
    CH342_UPDI_TX: connUnrouted["CH342_UPDI_TX"] || 0,
    MCU_USB_TX: connUnrouted["MCU_USB_TX"] || 0,
  };
  const ok = nonConn.length === 0 && Object.values(batchUnrouted).every((v) => v === 0);
  if (ok) await eda.pcb_Document.save();
  return { createdTracks, createdVias, batchUnrouted, nonConnCount: nonConn.length, nonConn, saved: ok };
`, {}, 120000);

console.log("[P4 BATCH 4 RESULT]", JSON.stringify(res, null, 2));
if (!res.saved) process.exit(2);
