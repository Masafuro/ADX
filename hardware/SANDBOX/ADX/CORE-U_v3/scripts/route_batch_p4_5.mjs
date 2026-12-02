#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P4 Batch 5 / Final P4 (#39 MCU_USB_TX, #40 MCU_USB_RX, #41 USB_COM_DET)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p4_39_41.json) + `--rollback`
 * - ZERO component moves! ZERO analog track touches!
 * - Gently shifts our own P3 3V3 L2 vertical drop by +1.4mm East (X=47.30 -> X=48.70)
 *   to open a clean 1.5mm L2 exit corridor right below masafuro's newly opened SE pocket.
 * - Routes #39 MCU_USB_TX (2 vias), #40 MCU_USB_RX (2 vias), #41 USB_COM_DET (2 vias) -> 0 DRC!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p4_39_41.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p4b5_${Date.now()}.js`);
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
    const MM_TO_MIL = 1 / 0.0254;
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
    // Restore original 3V3 segments/via if deleted
    const curL = new Set(arr(await eda.pcb_PrimitiveLine.getAll()).map((l) => l.getState_PrimitiveId()));
    for (const seg of INPUT.saved3v3Lines) {
      if (!curL.has(seg.id)) {
        await eda.pcb_PrimitiveLine.create("3V3", seg.layer, seg.sx*MM_TO_MIL, seg.sy*MM_TO_MIL, seg.ex*MM_TO_MIL, seg.ey*MM_TO_MIL, seg.w*MM_TO_MIL, false);
      }
    }
    const curV = new Set(arr(await eda.pcb_PrimitiveVia.getAll()).map((v) => v.getState_PrimitiveId()));
    for (const v of INPUT.saved3v3Vias) {
      if (!curV.has(v.id)) {
        await eda.pcb_PrimitiveVia.create("3V3", v.x*MM_TO_MIL, v.y*MM_TO_MIL, v.drill*MM_TO_MIL, v.od*MM_TO_MIL);
      }
    }
    await eda.pcb_Document.save();
    return { restored: true };
  `, { pcbUuid: REF.pcbUuid, keepLineIds: snap.lineIds, keepViaIds: snap.viaIds, saved3v3Lines: snap.saved3v3Lines, saved3v3Vias: snap.saved3v3Vias });
  console.log("[ROLLBACK COMPLETE]", rb);
  process.exit(0);
}

const snapRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(700);
  const MIL = 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];
  const allL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()));
  const allV = arr(await eda.pcb_PrimitiveVia.getAll());
  const saved3v3Lines = allL.filter((l) => l.getState_Net?.() === "3V3").map((l) => ({
    id: l.getState_PrimitiveId(), layer: l.getState_Layer(), w: r3(l.getState_LineWidth()*MIL),
    sx: r3(l.getState_StartX()*MIL), sy: r3(l.getState_StartY()*MIL),
    ex: r3(l.getState_EndX()*MIL), ey: r3(l.getState_EndY()*MIL),
  }));
  const saved3v3Vias = allV.filter((v) => v.getState_Net?.() === "3V3").map((v) => ({
    id: v.getState_PrimitiveId(), x: r3(v.getState_X()*MIL), y: r3(v.getState_Y()*MIL),
    od: r3((v.getState_Diameter?.()||0)*MIL), drill: r3((v.getState_HoleDiameter?.()||0)*MIL),
  }));
  return { lineIds: allL.map((l) => l.getState_PrimitiveId()), viaIds: allV.map((v) => v.getState_PrimitiveId()), saved3v3Lines, saved3v3Vias };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P4B5 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // Clean any prior run of #39, #40, #41
  const TARGETS = new Set(["MCU_USB_TX", "MCU_USB_RX", "USB_COM_DET"]);
  for (let pass = 0; pass < 3; pass++) {
    const oldL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1,2,15,16].includes(l.getState_Layer?.()) && TARGETS.has(String(l.getState_Net?.() || "")));
    if (!oldL.length) break;
    for (const l of oldL) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    await sleep(150);
  }
  for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
    if (TARGETS.has(String(v.getState_Net?.() || ""))) await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
  }

  // Gently shift our 3V3 L2 vertical spine from X=47.30 -> X=48.70 (only between Y=28.20 and Y=35.52)
  // Delete only the old 3V3 vertical L2 segments at X=47.30 and Via at (47.30, 28.20) + Top vertical (47.30, 28.20)->(47.30, 22.26)
  for (let pass = 0; pass < 3; pass++) {
    const old3v3 = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => {
      if (l.getState_Net?.() !== "3V3") return false;
      const lay = l.getState_Layer?.();
      const sx = r3(l.getState_StartX()*MIL), sy = r3(l.getState_StartY()*MIL);
      const ex = r3(l.getState_EndX()*MIL), ey = r3(l.getState_EndY()*MIL);
      const isOldL2Vert = lay === 2 && Math.abs(sx - 47.30) < 0.1 && Math.abs(ex - 47.30) < 0.1 && Math.max(sy, ey) <= 35.6 && Math.min(sy, ey) >= 28.1;
      const isOldL2Horz = lay === 2 && Math.abs(sy - 31.90) < 0.1 && Math.abs(ey - 31.90) < 0.1 && Math.min(sx, ex) < 48.0;
      const isOldL1Drop = lay === 1 && Math.abs(sx - 47.30) < 0.1 && Math.abs(ex - 47.30) < 0.1 && Math.max(sy, ey) <= 28.3 && Math.min(sy, ey) >= 22.1;
      const isNewShifted = (lay === 2 && ((Math.abs(sx-48.70)<0.1 && Math.abs(ex-48.70)<0.1) || (Math.abs(sx-47.30)<0.1 && Math.abs(ex-48.70)<0.1))) ||
                           (lay === 1 && Math.abs(sx-48.70)<0.1 && Math.min(sy,ey)>=22.1 && Math.max(sy,ey)<=28.3);
      return isOldL2Vert || isOldL2Horz || isOldL1Drop || isNewShifted;
    });
    if (!old3v3.length) break;
    for (const l of old3v3) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    await sleep(150);
  }
  for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
    if (v.getState_Net?.() === "3V3") {
      const vx = r3(v.getState_X()*MIL), vy = r3(v.getState_Y()*MIL);
      if ((Math.abs(vx - 47.30) < 0.1 || Math.abs(vx - 48.70) < 0.1) && Math.abs(vy - 28.20) < 0.1) {
        await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
      }
    }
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

  // Reconnect shifted 3V3 L2 spine at X=48.70 (opens 1.5mm L2 highway at X=47.0..47.7!)
  await poly("3V3", 2, 0.40, [[47.30, 35.52], [48.70, 34.12], [48.70, 31.90], [48.70, 28.20]]);
  await poly("3V3", 2, 0.40, [[48.70, 31.90], [53.34, 31.90]]);
  await via("3V3", 48.70, 28.20);
  await poly("3V3", 1, 0.40, [[48.70, 28.20], [48.70, 23.66], [47.30, 22.26]]);

  // =========================================================================
  // #39 MCU_USB_TX (SIG_STD, 0.20 mm, 2 standard vias — outer rail X=47.55 -> lower Y=27.00)
  // =========================================================================
  await poly("MCU_USB_TX", 1, 0.20, [
    P("U0901.12"),
    [46.05, P("U0901.12")[1]],
    [46.30, 34.35],
  ]);
  await via("MCU_USB_TX", 46.30, 34.35);
  await via("MCU_USB_TX", 37.80, 27.00);
  await poly("MCU_USB_TX", 2, 0.20, [
    [46.30, 34.35],
    [47.55, 33.10],
    [47.55, 27.00],
    [37.80, 27.00],
  ]);
  await poly("MCU_USB_TX", 1, 0.20, [
    [37.80, 27.00],
    [36.41, 27.00],
    P("U0201.6"),
  ]);

  // =========================================================================
  // #40 MCU_USB_RX (SIG_STD, 0.20 mm, 2 standard vias — inner rail X=47.05 -> upper Y=27.90, ZERO crossing!)
  // =========================================================================
  await poly("MCU_USB_RX", 1, 0.20, [
    P("U0901.11"),
    [45.35, P("U0901.11")[1]],
    [45.80, 33.75],
    [45.80, 33.40],
  ]);
  await via("MCU_USB_RX", 45.80, 33.40);
  await via("MCU_USB_RX", 39.15, 27.90);
  await poly("MCU_USB_RX", 2, 0.20, [
    [45.80, 33.40],
    [47.05, 32.15],
    [47.05, 27.90],
    [39.15, 27.90],
  ]);
  await poly("MCU_USB_RX", 1, 0.20, [[39.15, 27.90], P("R0902.2")]);
  await poly("MCU_USB_RX", 1, 0.20, [
    [39.15, 27.90],
    [39.15, 26.80],
    [35.92, P("U0201.5")[1]],
    P("U0201.5"),
  ]);

  // =========================================================================
  // #41 USB_COM_DET (SIG_STD, 0.20 mm, 2 standard vias)
  // =========================================================================
  await poly("USB_COM_DET", 1, 0.20, [
    P("R0904.1"),
    [P("R0904.1")[0], 25.00],
    [45.20, 23.70],
    [45.20, 23.20],
  ]);
  await via("USB_COM_DET", 45.20, 23.20);
  await via("USB_COM_DET", 45.20, 18.40);
  await poly("USB_COM_DET", 2, 0.20, [[45.20, 23.20], [45.20, 18.40]]);
  await poly("USB_COM_DET", 1, 0.20, [
    [45.20, 18.40],
    [44.68, 17.88],
    P("U0501.4"),
  ]);
  await poly("USB_COM_DET", 1, 0.20, [
    P("U0501.4"),
    [46.46, 16.00],
    [50.80, 16.00],
    [50.80, 9.00],
    [53.25, 6.55],
    P("R1201.1"),
    [53.25, 4.72],
    P("Q1201.1"),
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
    "3V3": connUnrouted["3V3"] || 0,
    MCU_USB_TX: connUnrouted["MCU_USB_TX"] || 0,
    MCU_USB_RX: connUnrouted["MCU_USB_RX"] || 0,
    USB_COM_DET: connUnrouted["USB_COM_DET"] || 0,
  };
  const ok = nonConn.length === 0 && Object.values(batchUnrouted).every((v) => v === 0);
  if (ok) await eda.pcb_Document.save();
  return { createdTracks, createdVias, batchUnrouted, nonConnCount: nonConn.length, nonConn, saved: ok };
`, {}, 120000);

console.log("[P4 BATCH 5 FINAL RESULT]", JSON.stringify(res, null, 2));
if (!res.saved) process.exit(2);
