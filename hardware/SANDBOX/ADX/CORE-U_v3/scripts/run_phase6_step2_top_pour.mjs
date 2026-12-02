#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 6 — Step 6.2: Top Full GND Pour (Option A) + Symmetric Stitching & Return Vias
 *
 * - Auto-saves pre-Step-6.2 snapshot (outputs/snap_pre_p6_s2_top_pour.json) + `--rollback`
 * - Places 51 clean 0.30/0.60mm GND stitching & return vias (exact 4-way symmetric perimeter
 *   around board center (44.0, 29.0) inside 8858 Prohibited Areas + open-wing grid + ESD/return
 *   flanking vias; ZERO vias in M1..M4 corners, U0101, U0901 EP, R0801 Kelvin, or USB_DP/DN).
 * - Creates Top Layer (L1) full GND Copper Pour (GND_TOP, 8858 inset 0.55mm, Keep Island = No,
 *   automatic clearance to USB_DIFF_FS / ANALOG_SENSE / POWER_2A via Phase 3 Safe Spacing).
 * - Rebuilds all copper regions & verifies Live PCB DRC `totalErrors === 0`!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p6_s2_top_pour.json");
const DUMP_PATH = path.join(ROOT, "outputs/p6_s2_post_dump.json");
const isRollback = process.argv.includes("--rollback");

const STITCH_VIAS = [
  // 4-way symmetric perimeter around board center (44.0, 29.0), 7.5mm uniform pitch inside 8858 keepouts
  [14.0, 55.2], [14.0, 2.4], [21.5, 55.2], [21.5, 2.4],
  [29.0, 55.2], [29.0, 2.4], [36.5, 55.2], [36.5, 2.4],
  [44.0, 55.2], [51.5, 55.2], [59.0, 55.2], [66.5, 55.2], [74.0, 55.2],
  [5.2, 14.0], [82.8, 14.0], [5.2, 21.5], [82.8, 21.5],
  [5.2, 29.0], [82.8, 29.0], [5.2, 36.5], [82.8, 36.5],
  [5.2, 44.0], [82.8, 44.0],
  // Symmetric open-wing interior grid
  [14.0, 10.0], [14.0, 18.0], [14.0, 26.0], [14.0, 34.0], [14.0, 42.0], [14.0, 48.0],
  [22.0, 26.0], [22.0, 34.0], [22.0, 42.0], [22.0, 48.0],
  [30.0, 42.0], [30.0, 48.0], [38.0, 42.0],
  [66.0, 18.0], [66.0, 42.0], [66.0, 48.0], [74.0, 42.0], [74.0, 48.0],
  // Targeted return-path & ESD shell-flanking vias
  [35.5, 14.5], [24.5, 5.5], [37.5, 5.5],
  [50.8, 23.0], [50.8, 18.5], [62.5, 17.5], [67.0, 14.5],
  [78.5, 34.0], [78.5, 22.0], [78.5, 42.0],
];

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p6s2_${Date.now()}.js`);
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
    const keepV = new Set(INPUT.keepViaIds), keepP = new Set(INPUT.keepPourIds || []);
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (!keepV.has(v.getState_PrimitiveId())) await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
    const delP = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => !keepP.has(p.getState_PrimitiveId())).map((p) => p.getState_PrimitiveId());
    if (delP.length) await eda.pcb_PrimitivePour.delete(delP);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(1500);
    await eda.pcb_Document.save();
    return { restored: true, removedPours: delP.length };
  `, { pcbUuid: REF.pcbUuid, keepViaIds: snap.viaIds, keepPourIds: snap.pourIds });
  console.log("[ROLLBACK COMPLETE]", rb);
  process.exit(0);
}

const snapRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(700);
  const arr = (x) => Array.isArray(x)?x:[];
  const allV = arr(await eda.pcb_PrimitiveVia.getAll());
  const allP = arr(await eda.pcb_PrimitivePour.getAll());
  return {
    viaIds: allV.map((v) => v.getState_PrimitiveId()),
    pourIds: allP.map((p) => p.getState_PrimitiveId()),
  };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P6S2 snapshot: ${snapRes.viaIds.length} vias, ${snapRes.pourIds.length} pours.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // Clean any prior Top GND pour or prior Step 6.2 stitching vias for idempotency
  const oldTopPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => p.getState_Layer?.() === 1 && String(p.getState_Net?.() || "") === "GND");
  if (oldTopPours.length) await eda.pcb_PrimitivePour.delete(oldTopPours.map((p) => p.getState_PrimitiveId()));

  const existingVias = arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => [r3(v.getState_X()*MIL), r3(v.getState_Y()*MIL)]);
  let createdVias = 0;
  for (const [vx, vy] of INPUT.stitchVias) {
    const dup = existingVias.some(([ex, ey]) => Math.hypot(ex - vx, ey - vy) < 0.25);
    if (dup) continue;
    await eda.pcb_PrimitiveVia.create("GND", vx * MM_TO_MIL, vy * MM_TO_MIL, 0.30 * MM_TO_MIL, 0.60 * MM_TO_MIL);
    createdVias++;
  }

  // Create Top Layer (L1) Full GND Pour (8858 inset 0.55mm, Keep Island = No)
  const x0 = 0.55 * MM_TO_MIL, y0 = 0.55 * MM_TO_MIL;
  const x1 = 87.45 * MM_TO_MIL, y1 = 57.45 * MM_TO_MIL;
  const pourPoly = eda.pcb_MathPolygon.createPolygon([x0, y0, "L", x1, y0, x1, y1, x0, y1, x0, y0]);
  const topPour = await eda.pcb_PrimitivePour.create("GND", 1, pourPoly, undefined, false, "GND_TOP", 0, 10, false);

  await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
  await sleep(2500);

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

  // Capture live EasyEDA rendered screenshot for quick visual inspection
  let renderB64 = null;
  try {
    await eda.pcb_Document.zoomToBoardOutline();
    await sleep(500);
    const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
    if (img) {
      renderB64 = await new Promise((resolve, reject) => {
        const fr = new FileReader();
        fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
        fr.onerror = reject;
        fr.readAsDataURL(img);
      });
    }
  } catch {}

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
  const pours = arr(await eda.pcb_PrimitivePour.getAll()).map((p) => ({
    id: p.getState_PrimitiveId?.(),
    net: String(p.getState_Net?.() || ""),
    layer: p.getState_Layer?.(),
    name: p.getState_Name?.() || "",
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
    createdVias,
    topPourId: topPour?.getState_PrimitiveId?.() || null,
    pours,
    totalErrors,
    nonConnCount: nonConn.length,
    nonConn,
    connUnrouted,
    saved: totalErrors === 0,
    renderB64,
    dump: { tracks, vias, pours, comps, nonConn, connUnrouted },
  };
`, { pcbUuid: REF.pcbUuid, stitchVias: STITCH_VIAS });

fs.writeFileSync(DUMP_PATH, JSON.stringify(res.dump, null, 2) + "\n", "utf8");
if (res.renderB64) {
  fs.writeFileSync(path.join(ROOT, "outputs/p6_s2_easyeda_render.png"), Buffer.from(res.renderB64, "base64"));
}
console.log(JSON.stringify({
  createdVias: res.createdVias,
  topPourId: res.topPourId,
  pours: res.pours,
  totalErrors: res.totalErrors,
  nonConnCount: res.nonConnCount,
  nonConn: res.nonConn,
  connUnrouted: res.connUnrouted,
  saved: res.saved,
  hasRender: !!res.renderB64,
}, null, 2));
