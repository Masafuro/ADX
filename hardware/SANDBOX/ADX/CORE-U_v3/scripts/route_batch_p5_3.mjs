#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P5 Batch 3 (LED_SYS local 5 nets: #48..#52)
 *   #48 LED_SYS_B_K  (SIG_STD, 0.20mm) — 100% Top, 0 vias
 *   #49 LED_SYS_B_A  (SIG_STD, 0.20mm) — 100% Top, 0 vias (through LED1101 wide center channel)
 *   #50 LED_SYS_G_JP (SIG_STD, 0.20mm) — 100% Top, 0 vias
 *   #51 LED_SYS_G_A  (SIG_STD, 0.20mm) — 100% Top, 0 vias
 *   #52 LED_SYS_R_A  (SIG_STD, 0.20mm) — 100% Top, 0 vias (West of R1105, zero crossings with #43!)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p5_48_52.json) + `--rollback`
 * - ZERO component moves! ZERO edits to any existing tracks/vias!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p5_48_52.json");
const DUMP_PATH = path.join(ROOT, "outputs/p5_b3_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p5b3_${Date.now()}.js`);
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
    for (let pass = 0; pass < 3; pass++) {
      const del = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && !keepL.has(l.getState_PrimitiveId()));
      if (!del.length) break;
      for (const l of del) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (!keepV.has(v.getState_PrimitiveId())) await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
    await eda.pcb_Document.save();
    return { restored: true };
  `, { pcbUuid: REF.pcbUuid, keepLineIds: snap.lineIds, keepViaIds: snap.viaIds });
  console.log("[ROLLBACK COMPLETE]", rb);
  process.exit(0);
}

const snapRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(700);
  const arr = (x) => Array.isArray(x)?x:[];
  const allL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()));
  const allV = arr(await eda.pcb_PrimitiveVia.getAll());
  return { lineIds: allL.map((l) => l.getState_PrimitiveId()), viaIds: allV.map((v) => v.getState_PrimitiveId()) };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P5B3 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  const TARGETS = new Set(["LED_SYS_B_K", "LED_SYS_B_A", "LED_SYS_G_JP", "LED_SYS_G_A", "LED_SYS_R_A"]);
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
      const [sx, sy] = pts[i], [ex, ey] = pts[i + 1];
      if (Math.hypot(ex - sx, ey - sy) < 0.005) continue;
      await eda.pcb_PrimitiveLine.create(net, layer, sx * MM_TO_MIL, sy * MM_TO_MIL, ex * MM_TO_MIL, ey * MM_TO_MIL, w_mm * MM_TO_MIL, false);
      createdTracks++;
    }
  }

  // #48 LED_SYS_B_K (0.20mm, 0 vias): Q1201.3 -> LED1101.3
  const q1201_3   = P("Q1201.3");
  const led1101_3 = P("LED1101.3");
  const dy48 = r3(q1201_3[1] - led1101_3[1]); // +0.125mm
  await poly("LED_SYS_B_K", 1, 0.20, [
    q1201_3,
    [55.90, q1201_3[1]],
    [r3(55.90 + dy48), led1101_3[1]],
    led1101_3,
  ]);

  // #49 LED_SYS_B_A (0.20mm, 0 vias): R1103.2 -> LED1101 center channel (X=58.30) -> LED1101.2
  const r1103_2   = P("R1103.2");
  const led1101_2 = P("LED1101.2");
  await poly("LED_SYS_B_A", 1, 0.20, [
    r1103_2,
    [r1103_2[0], 7.00],
    [58.30, r3(7.00 - (58.30 - r1103_2[0]))],
    [58.30, r3(led1101_2[1] + 0.30)],
    [58.00, led1101_2[1]],
    led1101_2,
  ]);

  // #50 LED_SYS_G_JP (0.20mm, 0 vias): R1101.2 -> R1102.1
  const r1101_2 = P("R1101.2");
  const r1102_1 = P("R1102.1");
  const dx50 = r3(r1102_1[0] - r1101_2[0]); // +0.599mm
  await poly("LED_SYS_G_JP", 1, 0.20, [
    r1101_2,
    [r1101_2[0], 12.40],
    [r1102_1[0], r3(12.40 - dx50)],
    r1102_1,
  ]);

  // #51 LED_SYS_G_A (0.20mm, 0 vias): R1102.2 -> LED1101.6
  const r1102_2   = P("R1102.2");
  const led1101_6 = P("LED1101.6");
  const dx51 = r3(r1102_2[0] - led1101_6[0]); // +0.599mm
  await poly("LED_SYS_G_A", 1, 0.20, [
    r1102_2,
    [r1102_2[0], 6.90],
    [led1101_6[0], r3(6.90 - dx51)],
    led1101_6,
  ]);

  // #52 LED_SYS_R_A (0.20mm, 0 vias): R1104.2 -> West of R1105 (X=61.65) -> LED1101.5 & R1105.1
  const r1104_2   = P("R1104.2");
  const led1101_5 = P("LED1101.5");
  const r1105_1   = P("R1105.1");
  await poly("LED_SYS_R_A", 1, 0.20, [
    r1104_2,
    [r1104_2[0], 11.80],
    [61.65, r3(11.80 - (r1104_2[0] - 61.65))],
    [61.65, led1101_5[1]],
    led1101_5,
  ]);
  await poly("LED_SYS_R_A", 1, 0.20, [
    [61.65, led1101_5[1]],
    [61.65, r3(r1105_1[1] + 0.40)],
    [r3(61.65 + 0.40), r1105_1[1]],
    r1105_1,
  ]);

  await sleep(300);
  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  const nonConn = [];
  const connUnrouted = {};
  for (const cat of arr(drcRaw)) {
    const cname = String(cat?.name || "");
    const isConn = cname.toLowerCase().includes("connection error");
    for (const sub of arr(cat?.list)) {
      if (isConn) connUnrouted[String(sub?.name || "")] = arr(sub?.list).length;
      else for (const it of arr(sub?.list)) nonConn.push({ cat: cname, sub: String(sub?.name || ""), msg: String(it?.errorObjType || "") + " " + String(it?.obj1 || "") + " / " + String(it?.obj2 || ""), pos: it?.pos });
    }
  }

  if (nonConn.length === 0) {
    await eda.pcb_Document.save();
  }

  const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
    .filter((l) => [1,2,15,16].includes(l.getState_Layer?.()))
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
  const comps = [];
  for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
    const ref = String(c.getState_Designator?.() || "").trim();
    const pads = arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId())).map((p) => ({
      num: String(p.getState_PadNumber?.() ?? ""),
      net: String(p.getState_Net?.() || ""),
      x_mm: r3(p.getState_X() * MIL), y_mm: r3(p.getState_Y() * MIL),
      w_mm: r3((p.getState_Width?.() || 0) * MIL), h_mm: r3((p.getState_Height?.() || 0) * MIL),
    }));
    comps.push({ ref, x_mm: r3(c.getState_X() * MIL), y_mm: r3(c.getState_Y() * MIL), rot: c.getState_Rotation?.() || 0, locked: !!c.getState_PrimitiveLock?.(), pads });
  }

  return {
    createdTracks, createdVias,
    saved: nonConn.length === 0,
    nonConnCount: nonConn.length,
    nonConn,
    targetUnrouted: {
      LED_SYS_B_K: connUnrouted["LED_SYS_B_K"] || 0,
      LED_SYS_B_A: connUnrouted["LED_SYS_B_A"] || 0,
      LED_SYS_G_JP: connUnrouted["LED_SYS_G_JP"] || 0,
      LED_SYS_G_A: connUnrouted["LED_SYS_G_A"] || 0,
      LED_SYS_R_A: connUnrouted["LED_SYS_R_A"] || 0,
    },
    unroutedNonGnd: Object.keys(connUnrouted).filter((k) => k && k !== "GND").sort(),
    dump: { tracks, vias, comps, nonConn, connUnrouted },
  };
`, { pcbUuid: REF.pcbUuid });

fs.writeFileSync(DUMP_PATH, JSON.stringify(res.dump, null, 2) + "\n", "utf8");
console.log(JSON.stringify({
  createdTracks: res.createdTracks,
  createdVias: res.createdVias,
  saved: res.saved,
  nonConnCount: res.nonConnCount,
  nonConn: res.nonConn,
  targetUnrouted: res.targetUnrouted,
  remainingNonGndCount: res.unroutedNonGnd.length,
  remainingNonGnd: res.unroutedNonGnd,
}, null, 2));
