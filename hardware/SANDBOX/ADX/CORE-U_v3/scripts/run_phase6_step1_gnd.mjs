#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 6 — Step 6.1: Bottom Full GND Pour + All 61 GND Pad Connections & Dedicated Vias
 *
 * - Auto-saves pre-Phase-6 snapshot (outputs/snap_pre_p6_gnd_vias.json) + `--rollback`
 * - ZERO edits to any existing non-GND tracks/vias/fills or components!
 * - Creates Bottom Layer (L2) full GND Copper Pour (8858 outline inset 0.55mm, Keep Island = No,
 *   8858 §3.1 8 Prohibited Areas automatically respected).
 * - Connects all 48 SMD GND pads (13 THT pads auto-connect to Bottom GND pour):
 *     * U0901.21 EP: 2 diagonal 0.30/0.60mm vias + U0901.3 direct inward to EP
 *     * U0201.11 EP: 2 horizontal 0.30/0.60mm vias + U0201.3 direct inward to EP
 *     * U0701.2 LDO: 3 thermal vias in vertical chimney (49.80..49.85, 38.30..40.70) w=0.40mm
 *     * N_D0601.2 TVS: 2 parallel surge-return vias (74.60, 14.00 & 15.05) w=0.50mm
 *     * U0401.2 ESD: centered low-inductance via (31.00, 14.20) between DP/DN
 *     * U0101.8 HotRod: quiet East dogbone -> (72.70, 28.30), ZERO via under U0101 VBUS bar
 *     * J0301.A1/B12 -> J0301.20 THT shell; J0301.A12/B1 -> J0301.17 THT shell (shortest ESD shell tie)
 *     * J0601.B12 & A12 -> symmetric dedicated vias (68.30, 5.68) & (73.70, 5.68)
 *     * All 15 decoupling caps -> 1 dedicated closest GND via each (NO shared cap vias!)
 *     * All remaining diodes/FETs/resistors/IC GND pins -> clean dogbone + dedicated 0.30/0.60mm via
 * - Gate: Live EasyEDA PCB DRC `totalErrors === 0` (62/62 nets 100% connected!)
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p6_gnd_vias.json");
const DUMP_PATH = path.join(ROOT, "outputs/p6_s1_post_dump.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p6s1_${Date.now()}.js`);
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
    const keepL = new Set(INPUT.keepLineIds), keepV = new Set(INPUT.keepViaIds), keepP = new Set(INPUT.keepPourIds || []);
    for (let pass = 0; pass < 3; pass++) {
      const del = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && !keepL.has(l.getState_PrimitiveId()));
      if (!del.length) break;
      for (const l of del) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    }
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (!keepV.has(v.getState_PrimitiveId())) await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
    const delP = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => !keepP.has(p.getState_PrimitiveId())).map((p) => p.getState_PrimitiveId());
    if (delP.length) await eda.pcb_PrimitivePour.delete(delP);
    await eda.pcb_Document.save();
    return { restored: true, removedPours: delP.length };
  `, { pcbUuid: REF.pcbUuid, keepLineIds: snap.lineIds, keepViaIds: snap.viaIds, keepPourIds: snap.pourIds });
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
  const allP = arr(await eda.pcb_PrimitivePour.getAll());
  return {
    lineIds: allL.map((l) => l.getState_PrimitiveId()),
    viaIds: allV.map((v) => v.getState_PrimitiveId()),
    pourIds: allP.map((p) => p.getState_PrimitiveId()),
  };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P6S1 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias, ${snapRes.pourIds.length} pours.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // Clean any prior GND tracks, GND vias, or GND_BOT pours for idempotency
  for (let pass = 0; pass < 3; pass++) {
    const oldL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && String(l.getState_Net?.() || "") === "GND");
    if (!oldL.length) break;
    for (const l of oldL) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    await sleep(150);
  }
  for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
    if (String(v.getState_Net?.() || "") === "GND") await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
  }
  const oldPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => String(p.getState_Net?.() || "") === "GND");
  if (oldPours.length) await eda.pcb_PrimitivePour.delete(oldPours.map((p) => p.getState_PrimitiveId()));

  const padMap = {};
  for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
    const ref = String(c.getState_Designator?.() || "").trim();
    for (const p of arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()))) {
      const k = ref + "." + String(p.getState_PadNumber?.() ?? "");
      if (!padMap[k]) padMap[k] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
    }
  }
  const P = (k) => { if (!padMap[k]) throw new Error("Missing " + k); return padMap[k]; };

  let createdTracks = 0, createdVias = 0;
  async function poly(layer, w_mm, pts) {
    for (let i = 0; i < pts.length - 1; i++) {
      const [sx, sy] = pts[i], [ex, ey] = pts[i + 1];
      if (Math.hypot(ex - sx, ey - sy) < 0.005) continue;
      await eda.pcb_PrimitiveLine.create("GND", layer, sx * MM_TO_MIL, sy * MM_TO_MIL, ex * MM_TO_MIL, ey * MM_TO_MIL, w_mm * MM_TO_MIL, false);
      createdTracks++;
    }
  }
  async function via(x, y, drill = 0.30, od = 0.60) {
    await eda.pcb_PrimitiveVia.create("GND", x * MM_TO_MIL, y * MM_TO_MIL, drill * MM_TO_MIL, od * MM_TO_MIL);
    createdVias++;
  }
  async function dogbone(padKey, vx, vy, w_mm = 0.30) {
    const [px, py] = P(padKey);
    await poly(1, w_mm, [[px, py], [vx, vy]]);
    await via(vx, vy);
  }

  // =========================================================================
  // 1) IC Exposed Pads (EP) & Direct-Inward IC GND Pins
  // =========================================================================
  // U0901.21 EP (43.50, 35.00): 2 diagonal 0.30/0.60mm vias (solder-wicking safe) + U0901.3 direct inward
  // Start at inner/East half of U0901.3 pad (X=42.40) at w=0.25mm (GND_PLANE minWidth=0.25mm) to clear U0901.2/4 tracks going West
  const u901_ep = P("U0901.21");
  const u901_3  = P("U0901.3");
  await via(r3(u901_ep[0] - 0.38), r3(u901_ep[1] - 0.38));
  await via(r3(u901_ep[0] + 0.38), r3(u901_ep[1] + 0.38));
  await poly(1, 0.25, [[r3(u901_3[0] + 0.30), u901_3[1]], u901_ep]);

  // U0201.11 EP (32.53, 26.22): 2 horizontal 1x2 vias (pitch 1.20mm) + U0201.3 direct inward
  const u201_ep = P("U0201.11");
  await via(r3(u201_ep[0] - 0.60), u201_ep[1]);
  await via(r3(u201_ep[0] + 0.60), u201_ep[1]);
  await poly(1, 0.25, [P("U0201.3"), u201_ep]);

  // =========================================================================
  // 2) Thermal-Critical LDO (U0701.2) & HotRod Quiet GND (U0101.8)
  // =========================================================================
  // U0701.2 (49.50, 36.83): 3 thermal vias straight up open chimney between N_C0702 & N_C0701
  const u701_2 = P("U0701.2");
  await poly(1, 0.40, [
    u701_2,
    [u701_2[0], 38.00],
    [49.80, 38.30],
    [49.85, 39.50],
    [49.85, 40.70],
  ]);
  await via(49.80, 38.30);
  await via(49.85, 39.50);
  await via(49.85, 40.70);

  // U0101.8 (70.90, 28.30): quiet East exit between EFUSE_ILM & EFUSE_DVDT (w=0.25mm GND_PLANE minWidth, ZERO via under U0101!)
  await poly(1, 0.25, [P("U0101.8"), [72.70, P("U0101.8")[1]]]);
  await via(72.70, P("U0101.8")[1]);

  // =========================================================================
  // 3) TVS / ESD / Protection GND
  // =========================================================================
  // N_D0601.2 (SMF12A surge return): 2 parallel vias East with 0.50mm wide tracks
  const nd601_2 = P("N_D0601.2");
  await poly(1, 0.50, [nd601_2, [74.10, nd601_2[1]], [74.60, 14.03]]);
  await poly(1, 0.50, [[74.10, nd601_2[1]], [74.60, 15.03]]);
  await via(74.60, 14.03);
  await via(74.60, 15.03);

  // U0401.2 (USBLC6 ESD GND): dead-center via at (31.00, 14.20) between DP & DN
  await dogbone("U0401.2", 31.00, 14.20, 0.25);

  // J0301 SMD GND pairs -> shortest direct Top tie to adjacent THT GND shell mounts!
  await poly(1, 0.30, [P("J0301.B12"), P("J0301.A1"), [27.29, P("J0301.A1")[1]], P("J0301.20")]);
  await poly(1, 0.30, [P("J0301.B1"), P("J0301.A12"), [34.71, P("J0301.A12")[1]], P("J0301.17")]);

  // J0601 SMD GND -> symmetric dedicated vias South (clear of J0601 mount pads & CC)
  await dogbone("J0601.B12", 68.30, 5.68, 0.30);
  await dogbone("J0601.A12", 73.70, 5.68, 0.30);

  // U0801.1 & U0801.2 (TP181A2 adjacent GND pins) -> paired straight West to quiet via
  const u801_1 = P("U0801.1"), u801_2 = P("U0801.2");
  await poly(1, 0.25, [u801_2, u801_1, [56.24, u801_1[1]]]);
  await via(56.24, u801_1[1]);

  // U0501.3 -> straight South
  await dogbone("U0501.3", P("U0501.3")[0], 16.40, 0.25);

  // =========================================================================
  // 4) All 15 Decoupling & Filter Capacitors (1 dedicated via each, NO sharing!)
  // =========================================================================
  await dogbone("C0103.2",   75.43, 26.27, 0.30);
  await dogbone("C0601.2",   75.19, 21.03, 0.40);
  await dogbone("C0802.2",   51.00, 28.39, 0.25);
  await dogbone("N_C0101.2", 72.60, 23.52, 0.35);
  await dogbone("N_C0102.2", 70.10, 37.12, 0.35);
  await dogbone("N_C0201.2", 35.37, 17.31, 0.30);
  await dogbone("N_C0202.2", 26.83, 29.78, 0.30);
  await dogbone("N_C0203.2", 34.57, 34.16, 0.30);
  await dogbone("N_C0401.2", 26.99, 17.20, 0.30);
  await dogbone("N_C0501.2", 40.87, 23.25, 0.30);
  await dogbone("N_C0701.2", 51.50, 44.72, 0.35);
  await dogbone("N_C0702.2", 49.68, 43.38, 0.35);
  await dogbone("N_C0801.2", 58.05, 33.79, 0.30);
  await dogbone("N_C0901.2", 35.80, 34.45, 0.30);
  await dogbone("N_C0902.2", 35.99, 32.56, 0.30);

  // =========================================================================
  // 5) Remaining Diodes / LED / FETs / Resistors (dedicated closest vias)
  // =========================================================================
  await dogbone("D0101.2",   60.43, 21.59, 0.30);
  await dogbone("D0701.2",   60.00, 44.03, 0.40);
  await dogbone("LED1101.1", 57.00,  7.20, 0.25);
  await dogbone("Q1201.2",   51.60,  2.58, 0.30);
  await dogbone("Q1401.2",   40.15, 11.52, 0.30);
  await dogbone("R0102.2",   64.45, 30.18, 0.25);
  await dogbone("R0104.2",   65.44, 24.45, 0.25);
  await dogbone("R0105.2",   75.48, 28.27, 0.25);
  await dogbone("R0301.2",   23.26, 12.39, 0.25);
  await dogbone("R0302.2",   38.54, 12.39, 0.25);
  await dogbone("R0502.2",   38.64, 20.13, 0.25);
  await dogbone("R0601.2",   65.75, 11.80, 0.25);
  await dogbone("R0602.2",   77.24, 11.39, 0.25);
  await dogbone("R0803.2",   47.50, 27.62, 0.25);
  await dogbone("R0903.2",   49.74, 15.02, 0.25);
  await dogbone("R1201.2",   55.74,  7.51, 0.25);

  // =========================================================================
  // 6) Bottom Layer (L2) Full GND Copper Pour (8858 inset 0.55mm, Keep Island = No)
  // =========================================================================
  const x0 = 0.55 * MM_TO_MIL, y0 = 0.55 * MM_TO_MIL;
  const x1 = 87.45 * MM_TO_MIL, y1 = 57.45 * MM_TO_MIL;
  const pourPoly = eda.pcb_MathPolygon.createPolygon([x0, y0, "L", x1, y0, x1, y1, x0, y1, x0, y0]);
  const botPour = await eda.pcb_PrimitivePour.create("GND", 2, pourPoly, undefined, false, "GND_BOT", 0, 10, false);
  await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
  await sleep(2000);

  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  let totalErrors = 0;
  const nonConn = [];
  const connUnrouted = {};
  for (const cat of arr(drcRaw)) {
    const cname = String(cat?.name || "");
    const isConn = cname.toLowerCase().includes("connection error");
    for (const sub of arr(cat?.list)) {
      const items = arr(sub?.list);
      totalErrors += items.length;
      if (isConn) {
        connUnrouted[String(sub?.name || "")] = items.length;
      } else {
        for (const it of items) {
          nonConn.push({
            cat: cname,
            sub: String(sub?.name || ""),
            type: String(it?.errorObjType || ""),
            pos_mm: it?.pos ? { x: r3(it.pos.x * 0.254), y: r3(it.pos.y * 0.254) } : null,
          });
        }
      }
    }
  }

  if (totalErrors === 0) {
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
    botPourId: botPour?.getState_PrimitiveId?.() || null,
    totalErrors,
    nonConnCount: nonConn.length,
    nonConn,
    connUnrouted,
    saved: totalErrors === 0,
    dump: { tracks, vias, comps, nonConn, connUnrouted },
  };
`, { pcbUuid: REF.pcbUuid });

fs.writeFileSync(DUMP_PATH, JSON.stringify(res.dump, null, 2) + "\n", "utf8");
console.log(JSON.stringify({
  createdTracks: res.createdTracks,
  createdVias: res.createdVias,
  botPourId: res.botPourId,
  totalErrors: res.totalErrors,
  nonConnCount: res.nonConnCount,
  nonConn: res.nonConn,
  connUnrouted: res.connUnrouted,
  saved: res.saved,
}, null, 2));
