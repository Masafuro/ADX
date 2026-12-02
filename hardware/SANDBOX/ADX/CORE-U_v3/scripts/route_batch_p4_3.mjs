#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P4 Batch 3 (SPI 4-Pack: #33 CS, #34 MOSI, #35 MISO, #36 SCK)
 *
 * - Auto-saves full pre-batch snapshot (outputs/snap_pre_p4_33_36.json) + `--rollback`
 * - ZERO component moves!
 * - ALL 4 SPI lines on 100% Top Layer, ZERO vias, uniform 0.50mm parallel bus pitch!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p4_33_36.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p4b3_${Date.now()}.js`);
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
  console.log(`[SNAPSHOT] Saved pre-P4B3 snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

const res = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254;
  const MM_TO_MIL = 1 / 0.0254;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const arr = (x) => (Array.isArray(x) ? x : []);

  const TARGETS = new Set(["ADX_P08_CS", "ADX_P09_MOSI", "ADX_P10_MISO", "ADX_P11_SCK"]);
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

  let createdTracks = 0;
  async function poly(net, layer, w_mm, pts) {
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      if (Math.hypot(x2 - x1, y2 - y1) < 0.01) continue;
      await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM_TO_MIL, y1 * MM_TO_MIL, x2 * MM_TO_MIL, y2 * MM_TO_MIL, w_mm * MM_TO_MIL, false);
      createdTracks++;
    }
  }

  // #33 ADX_P08_CS (Top ONLY, 0 vias)
  await poly("ADX_P08_CS", 1, 0.20, [
    P("U0901.18"),
    [43.50, 41.20],
    [45.00, 42.70],
    [45.00, 45.20],
    [46.54, 46.74],
    [46.54, 51.00],
    P("CN1001.12"),
  ]);

  // #34 ADX_P09_MOSI (Top ONLY, 0 vias)
  await poly("ADX_P09_MOSI", 1, 0.20, [
    P("U0901.17"),
    [43.90, 40.60],
    [45.50, 42.20],
    [45.50, 44.70],
    [47.81, 47.01],
    P("CN1001.13"),
  ]);

  // #35 ADX_P10_MISO (Top ONLY, 0 vias)
  await poly("ADX_P10_MISO", 1, 0.20, [
    P("U0901.16"),
    [44.30, 40.00],
    [46.00, 41.70],
    [46.00, 44.20],
    [49.08, 47.28],
    [49.08, 51.00],
    P("CN1001.14"),
  ]);

  // #36 ADX_P11_SCK (Top ONLY, 0 vias, stays well clear of ANALOG_SENSE & SCL via)
  await poly("ADX_P11_SCK", 1, 0.20, [
    P("U0901.15"),
    [45.31, P("U0901.15")[1]],
    [46.50, 36.99],
    [46.50, 43.70],
    [50.35, 47.55],
    P("CN1001.15"),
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
    ADX_P08_CS: connUnrouted["ADX_P08_CS"] || 0,
    ADX_P09_MOSI: connUnrouted["ADX_P09_MOSI"] || 0,
    ADX_P10_MISO: connUnrouted["ADX_P10_MISO"] || 0,
    ADX_P11_SCK: connUnrouted["ADX_P11_SCK"] || 0,
  };
  const ok = nonConn.length === 0 && Object.values(batchUnrouted).every((v) => v === 0);
  if (ok) await eda.pcb_Document.save();
  return { createdTracks, createdVias: 0, batchUnrouted, nonConnCount: nonConn.length, nonConn, saved: ok };
`, {}, 120000);

console.log("[P4 BATCH 3 SPI RESULT]", JSON.stringify(res, null, 2));
if (!res.saved) process.exit(2);
