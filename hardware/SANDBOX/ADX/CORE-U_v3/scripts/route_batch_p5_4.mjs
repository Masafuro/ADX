#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P5 Batch 4 (DC Power Branches: #53, #54, #56, #57)
 *   #53 USB_POW_VBUS_DIV  (POWER_BRANCH, 0.25mm) — 2 vias (short L2 hop under #43 EFUSE_FLT_N, well outside U0101 sanctuary)
 *   #54 USB_POW_VBUS_LED  (POWER_BRANCH, 0.25mm) — 2 vias (short 2.5mm horizontal L2 hop under #43 EFUSE_FLT_N)
 *   #56 VBUS_PROT_LED_SYS (POWER_BRANCH, 0.25mm) — 0 vias (100% Top Layer!)
 *   #57 VBUS_PROT_LED_MCU (POWER_BRANCH, 0.25mm) — 2 vias (short 2.0mm horizontal L2 hop under #41 USB_COM_DET)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p5_53_57.json) + `--rollback`
 * - ZERO component moves! ZERO edits to any existing tracks/vias!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p5_53_57.json");
const DUMP_PATH = path.join(ROOT, "outputs/p5_b4_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p5b4_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P5B4 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  const TARGETS = new Set(["USB_POW_VBUS_DIV", "USB_POW_VBUS_LED", "VBUS_PROT_LED_SYS", "VBUS_PROT_LED_MCU"]);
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
  // #56 VBUS_PROT_LED_SYS (POWER_BRANCH, 0.25mm, 100% Top Layer, 0 vias)
  // =========================================================================
  const nt1102_2 = P("NT1102.2");
  const r1101_1  = P("R1101.1");
  const r1103_1  = P("R1103.1");
  const dx56 = r3(r1101_1[0] - nt1102_2[0]); // +0.800mm
  await poly("VBUS_PROT_LED_SYS", 1, 0.25, [
    nt1102_2,
    [nt1102_2[0], 16.00],
    [r1101_1[0], r3(16.00 - dx56)],
    r1101_1,
    r1103_1,
  ]);

  // =========================================================================
  // #57 VBUS_PROT_LED_MCU (POWER_BRANCH, 0.25mm, 2 vias — 2.0mm L2 hop under USB_COM_DET)
  // =========================================================================
  const nt1301_2 = P("NT1301.2");
  const r1302_1  = P("R1302.1");
  const r1301_1  = P("R1301.1");
  const v57_1 = [51.80, 10.80];
  const v57_2 = [49.80, 10.80];

  await poly("VBUS_PROT_LED_MCU", 1, 0.25, [
    nt1301_2,
    [nt1301_2[0], r3(v57_1[1] + (nt1301_2[0] - v57_1[0]))], // (52.799, 11.799)
    v57_1,
  ]);
  await via("VBUS_PROT_LED_MCU", v57_1[0], v57_1[1]);
  await poly("VBUS_PROT_LED_MCU", 2, 0.25, [v57_1, v57_2]);
  await via("VBUS_PROT_LED_MCU", v57_2[0], v57_2[1]);
  await poly("VBUS_PROT_LED_MCU", 1, 0.25, [
    v57_2,
    [r1302_1[0], r3(v57_2[1] - (v57_2[0] - r1302_1[0]))], // (48.529, 9.529)
    r1302_1,
    [r1302_1[0], r3(r1301_1[1] + Math.abs(r1301_1[0] - r1302_1[0]))],
    r1301_1,
  ]);

  // =========================================================================
  // #54 USB_POW_VBUS_LED (POWER_BRANCH, 0.25mm, 2 vias — 2.5mm L2 hop under EFUSE_FLT_N)
  // =========================================================================
  const nt1101_2 = P("NT1101.2");
  const r1104_1  = P("R1104.1");
  const v54_1 = [65.60, 15.80];
  const v54_2 = [r3(r1104_1[0]), 15.80];

  await poly("USB_POW_VBUS_LED", 1, 0.25, [
    nt1101_2,
    [r3(v54_1[0] + (nt1101_2[1] - v54_1[1])), nt1101_2[1]], // (66.325, 16.525)
    v54_1,
  ]);
  await via("USB_POW_VBUS_LED", v54_1[0], v54_1[1]);
  await poly("USB_POW_VBUS_LED", 2, 0.25, [v54_1, v54_2]);
  await via("USB_POW_VBUS_LED", v54_2[0], v54_2[1]);
  await poly("USB_POW_VBUS_LED", 1, 0.25, [v54_2, r1104_1]);

  // =========================================================================
  // #53 USB_POW_VBUS_DIV (POWER_BRANCH, 0.25mm, 2 vias — short L2 hop under EFUSE_FLT_N)
  // =========================================================================
  const nt0103_2 = P("NT0103.2");
  const r0103_1  = P("R0103.1");
  const r0101_1  = P("R0101.1");
  const v53_1 = [65.80, 19.60];
  const v53_2 = [64.00, 22.60];

  await poly("USB_POW_VBUS_DIV", 1, 0.25, [
    nt0103_2,
    [r3(v53_1[0] + (v53_1[1] - nt0103_2[1])), nt0103_2[1]], // (66.876, 18.524)
    v53_1,
  ]);
  await via("USB_POW_VBUS_DIV", v53_1[0], v53_1[1]);
  await poly("USB_POW_VBUS_DIV", 2, 0.25, [
    v53_1,
    [v53_2[0], r3(v53_1[1] + (v53_1[0] - v53_2[0]))], // (64.00, 21.40) exact 45-deg NW under EFUSE_FLT_N
    v53_2,
  ]);
  await via("USB_POW_VBUS_DIV", v53_2[0], v53_2[1]);
  await poly("USB_POW_VBUS_DIV", 1, 0.25, [
    v53_2,
    [v53_2[0], 25.00],
    [r3(v53_2[0] + (r0103_1[1] - 25.00)), r0103_1[1]], // (64.74, 25.74)
    r0103_1,
    [r0103_1[0], r3(r0101_1[1] - Math.abs(r0103_1[0] - r0101_1[0]))],
    r0101_1,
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
      USB_POW_VBUS_DIV: connUnrouted["USB_POW_VBUS_DIV"] || 0,
      USB_POW_VBUS_LED: connUnrouted["USB_POW_VBUS_LED"] || 0,
      VBUS_PROT_LED_SYS: connUnrouted["VBUS_PROT_LED_SYS"] || 0,
      VBUS_PROT_LED_MCU: connUnrouted["VBUS_PROT_LED_MCU"] || 0,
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
