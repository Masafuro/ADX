#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P5 Batch 1 finish (#42 MCU_LED_PWM) + P5 Batch 2 (#45 LED_MCU_K, #46 LED_MCU_R_A, #47 LED_MCU_G_A)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p5_42_45_47.json) + `--rollback`
 * - ZERO component moves! ZERO edits to any existing tracks/vias!
 * - #42 MCU_LED_PWM (SIG_STD, 0.20mm): 2 vias only! Straight South on Top through masafuro's widened
 *   VBUS_ISENSE corridor (0.38mm to DET, 0.42mm to VBUS_ISENSE via), single clean L2 hop under 3V3 & USB_COM_DET.
 * - #45 LED_MCU_K   (SIG_STD, 0.20mm): 100% Top Layer, 0 vias (through LED1301 wide empty center channel).
 * - #46 LED_MCU_R_A (SIG_STD, 0.20mm): 100% Top Layer, 0 vias.
 * - #47 LED_MCU_G_A (SIG_STD, 0.20mm): 100% Top Layer, 0 vias.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p5_42_45_47.json");
const DUMP_PATH = path.join(ROOT, "outputs/p5_b2_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p5b2_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P5B2 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // Clean any prior run of #42, #45, #46, #47
  const TARGETS = new Set(["MCU_LED_PWM", "LED_MCU_K", "LED_MCU_R_A", "LED_MCU_G_A"]);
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
  async function via(net, x, y, drill = 0.30, od = 0.60) {
    await eda.pcb_PrimitiveVia.create(net, x * MM_TO_MIL, y * MM_TO_MIL, drill * MM_TO_MIL, od * MM_TO_MIL);
    createdVias++;
  }

  // =========================================================================
  // #42 MCU_LED_PWM (SIG_STD, 0.20mm, 2 vias)
  // =========================================================================
  const u901_10 = P("U0901.10");
  const r903_1  = P("R0903.1");
  const r1401_1 = P("R1401.1");

  const v42_1 = [47.70, 23.80];
  const v42_2 = [r3(r903_1[0]), 16.00];

  // Top Layer: U0901.10 -> X=45.06 corridor -> 45-deg SE -> Via 1 (47.70, 23.80)
  await poly("MCU_LED_PWM", 1, 0.20, [
    u901_10,
    [u901_10[0], 33.26],
    [45.06, r3(33.26 - (45.06 - u901_10[0]))], // (45.06, 32.50) exact 45-deg SE (>=0.25mm to DET, >=0.41mm to VBUS_ISENSE via)
    [45.06, 28.00],
    [v42_1[0], r3(28.00 - (v42_1[0] - 45.06))], // (47.70, 25.36) exact 45-deg SE
    v42_1,
  ]);
  await via("MCU_LED_PWM", v42_1[0], v42_1[1]);

  // Bottom Layer: single clean run East of USB_COM_DET via (47.23, 20.30) and under 3V3 & USB_COM_DET
  await poly("MCU_LED_PWM", 2, 0.20, [
    v42_1,
    [48.20, r3(v42_1[1] - (48.20 - v42_1[0]))], // (48.20, 23.30)
    [48.20, r3(v42_2[1] + (48.20 - v42_2[0]) + 0.50)], // (48.20, 17.453)
    [v42_2[0], r3(v42_2[1] + 0.50)],            // (47.247, 16.50)
    v42_2,
  ]);
  await via("MCU_LED_PWM", v42_2[0], v42_2[1]);

  // Top Layer: Via 2 -> R0903.1 -> R1401.1
  await poly("MCU_LED_PWM", 1, 0.20, [
    v42_2,
    r903_1,
    [r903_1[0], r3(r1401_1[1] + Math.abs(r903_1[0] - r1401_1[0]))],
    r1401_1,
  ]);

  // =========================================================================
  // #45 LED_MCU_K (SIG_STD, 0.20mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const q1401_3   = P("Q1401.3");
  const led1301_1 = P("LED1301.1");
  const led1301_4 = P("LED1301.4");

  await poly("LED_MCU_K", 1, 0.20, [
    q1401_3,
    [q1401_3[0], r3(led1301_1[1] + (q1401_3[0] - led1301_1[0]))], // 45-deg SW into LED1301.1
    led1301_1,
    [43.20, led1301_1[1]],
    [43.50, r3(led1301_1[1] - 0.30)],
    [43.50, r3(led1301_4[1] + 0.30)],
    [43.80, led1301_4[1]],
    led1301_4,
  ]);

  // =========================================================================
  // #46 LED_MCU_R_A (SIG_STD, 0.20mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const led1301_5 = P("LED1301.5");
  const r1301_2   = P("R1301.2");
  const dy46 = r3(led1301_5[1] - r1301_2[1]); // +0.701mm
  await poly("LED_MCU_R_A", 1, 0.20, [
    led1301_5,
    [r3(r1301_2[0] - dy46), led1301_5[1]],
    r1301_2,
  ]);

  // =========================================================================
  // #47 LED_MCU_G_A (SIG_STD, 0.20mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const led1301_6 = P("LED1301.6");
  const r1302_2   = P("R1302.2");
  const dy47 = r3(r1302_2[1] - led1301_6[1]); // +1.061mm
  await poly("LED_MCU_G_A", 1, 0.20, [
    led1301_6,
    [r3(r1302_2[0] - dy47), led1301_6[1]],
    r1302_2,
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
      MCU_LED_PWM: connUnrouted["MCU_LED_PWM"] || 0,
      LED_MCU_K: connUnrouted["LED_MCU_K"] || 0,
      LED_MCU_R_A: connUnrouted["LED_MCU_R_A"] || 0,
      LED_MCU_G_A: connUnrouted["LED_MCU_G_A"] || 0,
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
