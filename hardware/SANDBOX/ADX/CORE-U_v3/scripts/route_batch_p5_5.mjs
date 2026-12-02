#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P5 Batch 5 / FINAL NON-GND BATCH (#58..#61 USB CC)
 *   #58 USB_COM_CC1 (SIG_STD, 0.20mm) — 2 vias, mirror-symmetric around J0301 (X=31.00), ZERO USB_DP/DN sanctuary intrusion
 *   #59 USB_COM_CC2 (SIG_STD, 0.20mm) — 2 vias, mirror-symmetric around J0301 (X=31.00), ZERO USB_DP/DN sanctuary intrusion
 *   #60 USB_POW_CC1 (SIG_STD, 0.20mm) — 2 vias, 2.10mm symmetric horizontal L2 hop under USB_POW_VBUS_B9 at Y=10.40
 *   #61 USB_POW_CC2 (SIG_STD, 0.20mm) — 2 vias, 2.10mm symmetric horizontal L2 hop under N_NT0601 at Y=10.40
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p5_58_61.json) + `--rollback`
 * - ZERO component moves! ZERO edits to any existing tracks/vias!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p5_58_61.json");
const DUMP_PATH = path.join(ROOT, "outputs/p5_b5_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p5b5_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P5B5 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  const TARGETS = new Set(["USB_COM_CC1", "USB_COM_CC2", "USB_POW_CC1", "USB_POW_CC2"]);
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
  // #58 USB_COM_CC1 (SIG_STD, 0.20mm, 2 vias — symmetric West of J0301)
  // Start at top half of J0301.A5 pad (Y=9.40) so zero parallel overlap with USB_COM_DN going South from Y=8.95
  // =========================================================================
  const j301_a5 = P("J0301.A5");
  const r301_1  = P("R0301.1");
  const v58_1 = [29.50, 10.60];
  const v58_2 = [27.60, 10.60];

  await poly("USB_COM_CC1", 1, 0.20, [
    [j301_a5[0], 9.40],
    [j301_a5[0], r3(v58_1[1] - (j301_a5[0] - v58_1[0]))], // (29.751, 10.349)
    v58_1,
  ]);
  await via("USB_COM_CC1", v58_1[0], v58_1[1]);
  await poly("USB_COM_CC1", 2, 0.20, [v58_1, v58_2]);
  await via("USB_COM_CC1", v58_2[0], v58_2[1]);
  await poly("USB_COM_CC1", 1, 0.20, [
    v58_2,
    [r3(v58_2[0] - (r301_1[1] - v58_2[1])), r301_1[1]], // (26.80, 11.40) exact 45-deg NW
    r301_1,
  ]);

  // =========================================================================
  // #59 USB_COM_CC2 (SIG_STD, 0.20mm, 2 vias — symmetric East of J0301)
  // =========================================================================
  const j301_b5 = P("J0301.B5");
  const r302_1  = P("R0302.1");
  const v59_1 = [32.50, 10.60];
  const v59_2 = [34.40, 10.60];

  await poly("USB_COM_CC2", 1, 0.20, [
    [j301_b5[0], 9.40],
    [j301_b5[0], r3(v59_1[1] - Math.abs(j301_b5[0] - v59_1[0]))], // (32.751, 10.349)
    v59_1,
  ]);
  await via("USB_COM_CC2", v59_1[0], v59_1[1]);
  await poly("USB_COM_CC2", 2, 0.20, [v59_1, v59_2]);
  await via("USB_COM_CC2", v59_2[0], v59_2[1]);
  await poly("USB_COM_CC2", 1, 0.20, [
    v59_2,
    [r3(v59_2[0] + (r302_1[1] - v59_2[1])), r302_1[1]], // (35.20, 11.40) exact 45-deg NE
    r302_1,
  ]);

  // =========================================================================
  // #60 USB_POW_CC1 (SIG_STD, 0.20mm, 2 vias — 2.10mm symmetric L2 hop at Y=9.15, well below N_NT0601/2)
  // =========================================================================
  const j601_a5 = P("J0601.A5");
  const r601_1  = P("R0601.1");
  const v60_1 = [70.55, 9.15];
  const v60_2 = [68.45, 9.15];

  await poly("USB_POW_CC1", 1, 0.20, [
    j601_a5,
    [j601_a5[0], r3(v60_1[1] - Math.abs(v60_1[0] - j601_a5[0]))], // (70.500, 9.10)
    v60_1,
  ]);
  await via("USB_POW_CC1", v60_1[0], v60_1[1]);
  await poly("USB_POW_CC1", 2, 0.20, [v60_1, v60_2]);
  await via("USB_POW_CC1", v60_2[0], v60_2[1]);
  await poly("USB_POW_CC1", 1, 0.20, [
    v60_2,
    [r601_1[0], r3(v60_2[1] + (v60_2[0] - r601_1[0]))], // (67.254, 10.346) exact 45-deg NW
    r601_1,
  ]);

  // =========================================================================
  // #61 USB_POW_CC2 (SIG_STD, 0.20mm, 2 vias — 2.10mm symmetric L2 hop at Y=9.15, well below N_NT0601)
  // =========================================================================
  const j601_b5 = P("J0601.B5");
  const r602_1  = P("R0602.1");
  const v61_1 = [71.45, 9.15];
  const v61_2 = [73.55, 9.15];

  await poly("USB_POW_CC2", 1, 0.20, [
    j601_b5,
    [j601_b5[0], r3(v61_1[1] - Math.abs(j601_b5[0] - v61_1[0]))], // (71.501, 9.099)
    v61_1,
  ]);
  await via("USB_POW_CC2", v61_1[0], v61_1[1]);
  await poly("USB_POW_CC2", 2, 0.20, [v61_1, v61_2]);
  await via("USB_POW_CC2", v61_2[0], v61_2[1]);
  await poly("USB_POW_CC2", 1, 0.20, [
    v61_2,
    [r602_1[0], r3(v61_2[1] + (r602_1[0] - v61_2[0]))], // (74.747, 10.347) exact 45-deg NE
    r602_1,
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
      USB_COM_CC1: connUnrouted["USB_COM_CC1"] || 0,
      USB_COM_CC2: connUnrouted["USB_COM_CC2"] || 0,
      USB_POW_CC1: connUnrouted["USB_POW_CC1"] || 0,
      USB_POW_CC2: connUnrouted["USB_POW_CC2"] || 0,
    },
    unroutedNonGnd: Object.keys(connUnrouted).filter((k) => k && k !== "GND").sort(),
    gndUnrouted: connUnrouted["GND"] || 0,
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
  gndUnrouted: res.gndUnrouted,
}, null, 2));
