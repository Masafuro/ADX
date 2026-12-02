#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P5 Batch 1 (#43 EFUSE_FLT_N, #44 Q502_GATE)
 * (Note: #42 MCU_LED_PWM is intentionally paused under Aesthetics Andon at U0901.10!)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p5_42_44.json) + `--rollback`
 * - ZERO component moves! ZERO edits to any existing tracks/vias!
 * - #43 EFUSE_FLT_N (HIGH_Z_PROT, 0.20mm): 100% Top Layer, 0 vias, routing around South of R1105.1
 *   to keep West side completely open for future #52 LED_SYS_R_A (also 0 vias).
 * - #44 Q502_GATE (SIG_STD, 0.20mm): 100% Top Layer, 0 vias, clean 45-deg dogleg.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p5_42_44.json");
const DUMP_PATH = path.join(ROOT, "outputs/p5_b1_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p5b1_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P5B1 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // Clean any prior run of #43, #44
  const TARGETS = new Set(["EFUSE_FLT_N", "Q502_GATE"]);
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

  // =========================================================================
  // #43 EFUSE_FLT_N (HIGH_Z_PROT, 0.20mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const u101_3 = P("U0101.3");
  const u101_4 = P("U0101.4");
  const d101_1 = P("D0101.1");
  const r1105_2 = P("R1105.2");
  const led1101_4 = P("LED1101.4");

  // U0101.3 -> U0101.4 -> South corridor (X=68.50) -> D0101.1
  await poly("EFUSE_FLT_N", 1, 0.20, [
    u101_3,
    u101_4,
    [68.50, r3(u101_4[1] - (u101_4[0] - 68.50))], // exact 45-deg SW -> (68.50, 27.029)
    [68.50, 22.80],
    [67.50, 21.80],
    [r3(d101_1[0] + (21.80 - d101_1[1])), 21.80], // exact 45-deg approach into D0101.1
    d101_1,
  ]);

  // D0101.1 -> East of R1104 (X=64.45) -> R1105.2
  await poly("EFUSE_FLT_N", 1, 0.20, [
    d101_1,
    [64.45, r3(d101_1[1] - (64.45 - d101_1[0]))], // 45-deg SE -> (64.45, 19.113)
    [64.45, r3(r1105_2[1] + (64.45 - 64.00))],    // (64.45, 5.703)
    [64.00, r3(r1105_2[1])],                      // (64.00, 5.253) clean T-junction
    r1105_2,
  ]);

  // T-junction (64.00, 5.253) -> South of R1105.1 (Y=2.65) -> LED1101.4
  // Leaves West of R1105 completely clear for #52 LED_SYS_R_A (0 vias)!
  await poly("EFUSE_FLT_N", 1, 0.20, [
    [64.00, r3(r1105_2[1])],
    [64.00, 3.05],
    [63.60, 2.65],
    [r3(led1101_4[0] + (led1101_4[1] - 2.65) + 0.75), 2.65], // horizontal at Y=2.65
    [r3(led1101_4[0] + 0.75), r3(led1101_4[1])],             // 45-deg NW to LED1101.4 level
    led1101_4,
  ]);

  // =========================================================================
  // #44 Q502_GATE (SIG_STD, 0.20mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const r1401_2 = P("R1401.2");
  const q1401_1 = P("Q1401.1");
  const dy44 = r3(q1401_1[1] - r1401_2[1]); // +0.876mm
  await poly("Q502_GATE", 1, 0.20, [
    r1401_2,
    [r3(r1401_2[0] - dy44), q1401_1[1]], // exact 45-deg NW
    q1401_1,
  ]);

  await sleep(300);
  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  const nonConn = [];
  const connUnrouted = {};
  for (const cat of arr(drcRaw)) {
    const cname = String(cat?.name || "");
    const isConn = cname.toLowerCase().includes("connection error");
    for (const sub of arr(cat?.list)) {
      if (isConn) {
        connUnrouted[String(sub?.name || "")] = arr(sub?.list).length;
      } else {
        for (const it of arr(sub?.list)) {
          nonConn.push({ cat: cname, sub: String(sub?.name || ""), msg: String(it?.errorObjType || "") + " " + String(it?.obj1 || "") + " / " + String(it?.obj2 || ""), pos: it?.pos });
        }
      }
    }
  }

  if (nonConn.length === 0) {
    await eda.pcb_Document.save();
  }

  // Dump full state for review + Andon rendering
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
      EFUSE_FLT_N: connUnrouted["EFUSE_FLT_N"] || 0,
      Q502_GATE: connUnrouted["Q502_GATE"] || 0,
      MCU_LED_PWM: connUnrouted["MCU_LED_PWM"] || 0,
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
