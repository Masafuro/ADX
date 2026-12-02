#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * AI Batch Routing — P3 Power Rails (#24 VBUS_PROT_LDO, #25 3V3, #26 USB_COM_VBUS)
 *
 * Features:
 *  - Auto-saves full pre-batch snapshot (outputs/snap_pre_p3_24_26.json)
 *  - Supports `--rollback` to instantly restore exact pre-batch tracks, vias & soft placements
 *  - Moves ONLY the 2 unrouted floating N_ caps (N_C0702, N_C0801) next to their parent pins
 *  - Routes #24, #25, #26 with 45-deg clean geometry, NetClass default widths, standard 0.60/0.30mm vias
 *  - Preserves ALL 5 human locks, ALL P0/P1/P2/#55 tracks, and the U0901 top ADX-BUS highway
 *  - Runs live PCB DRC check and saves PCB ONLY if nonConnDRC === 0 & #24/#25/#26 unrouted === 0
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_p3_24_26.json");
const isRollback = process.argv.includes("--rollback");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p3_route_${Date.now()}.js`);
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
    await sleep(800);
    const MM_TO_MIL = 1 / 0.0254;
    const arr = (x) => (Array.isArray(x) ? x : []);
    const keepLineIds = new Set(INPUT.keepLineIds);
    const keepViaIds = new Set(INPUT.keepViaIds);
    let delLines = 0, delVias = 0;
    for (const l of arr(await eda.pcb_PrimitiveLine.getAll())) {
      if ([1, 2, 15, 16].includes(l.getState_Layer?.()) && !keepLineIds.has(l.getState_PrimitiveId())) {
        await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
        delLines++;
      }
    }
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (!keepViaIds.has(v.getState_PrimitiveId())) {
        await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
        delVias++;
      }
    }
    for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
      const ref = String(c.getState_Designator?.() || "").trim();
      const orig = INPUT.movedOrig[ref];
      if (orig) {
        await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), {
          x: orig.x_mm * MM_TO_MIL,
          y: orig.y_mm * MM_TO_MIL,
          rotation: orig.rot,
        });
      }
    }
    await eda.pcb_Document.save();
    return { delLines, delVias };
  `, { pcbUuid: REF.pcbUuid, keepLineIds: snap.lineIds, keepViaIds: snap.viaIds, movedOrig: snap.movedOrig });
  console.log("[ROLLBACK COMPLETE]", rb);
  process.exit(0);
}

// Step 1: Take snapshot if not already taken (or fresh snapshot of current pre-P3 state)
const snapRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(800);
  const MIL = 0.0254;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const arr = (x) => (Array.isArray(x) ? x : []);
  const lines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
  const vias = arr(await eda.pcb_PrimitiveVia.getAll());
  const comps = arr(await eda.pcb_PrimitiveComponent.getAll());
  const movedOrig = {};
  for (const c of comps) {
    const ref = String(c.getState_Designator?.() || "").trim();
    if (["N_C0702", "N_C0801"].includes(ref)) {
      movedOrig[ref] = {
        x_mm: r3(c.getState_X() * MIL),
        y_mm: r3(c.getState_Y() * MIL),
        rot: c.getState_Rotation(),
      };
    }
  }
  return {
    lineIds: lines.map((l) => l.getState_PrimitiveId()),
    viaIds: vias.map((v) => v.getState_PrimitiveId()),
    movedOrig,
  };
`, { pcbUuid: REF.pcbUuid });

if (!fs.existsSync(SNAP_PATH)) {
  fs.writeFileSync(SNAP_PATH, JSON.stringify(snapRes, null, 2) + "\n", "utf8");
  console.log(`[SNAPSHOT] Saved pre-P3 rollback snapshot: ${snapRes.lineIds.length} tracks, ${snapRes.viaIds.length} vias.`);
}

// Step 2: Move ONLY N_C0702 & N_C0801 (floating unrouted N_ caps) & route #24, #25, #26
const routeRes = mcpInvoke(session, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const MIL = 0.0254;
  const MM_TO_MIL = 1 / 0.0254;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const arr = (x) => (Array.isArray(x) ? x : []);

  // Delete any previous P3 tracks/vias cleanly (multi-pass because EasyEDA can split collinear segments)
  const P3_NETS = new Set(["VBUS_PROT_LDO", "3V3", "USB_COM_VBUS"]);
  for (let pass = 0; pass < 3; pass++) {
    const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()) && P3_NETS.has(String(l.getState_Net?.() || "")));
    if (!oldLines.length) break;
    for (const l of oldLines) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
    await sleep(200);
  }
  for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
    if (P3_NETS.has(String(v.getState_Net?.() || ""))) {
      await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
  }

  // Move ONLY the 2 floating unrouted N_ caps next to their page parent pins
  const MOVES = {
    N_C0702: { x_mm: 48.20, y_mm: 40.30, rot: 90 },  // Right above U0701 (p1 3V3 @ 48.20, 38.71, >0.55mm from U0701.3)
    N_C0801: { x_mm: 56.36, y_mm: 32.80, rot: 0 },   // Directly below N_NT0803.1 (p1 3V3 @ 55.66, 32.80)
  };
  for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
    const ref = String(c.getState_Designator?.() || "").trim();
    const mv = MOVES[ref];
    if (mv) {
      await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), {
        x: mv.x_mm * MM_TO_MIL,
        y: mv.y_mm * MM_TO_MIL,
        rotation: mv.rot,
      });
    }
  }
  await sleep(500);

  // Measure exact pad centers for all components
  const padMap = {};
  for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
    const ref = String(c.getState_Designator?.() || "").trim();
    const pads = arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()));
    for (const p of pads) {
      padMap[ref + "." + String(p.getState_PadNumber?.() ?? "")] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
    }
  }
  const P = (key) => {
    if (!padMap[key]) throw new Error("Missing pad " + key);
    return padMap[key];
  };

  let createdTracks = 0, createdVias = 0;
  async function poly(net, layer, w_mm, pts) {
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i];
      const [x2, y2] = pts[i + 1];
      if (Math.hypot(x2 - x1, y2 - y1) < 0.01) continue;
      await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM_TO_MIL, y1 * MM_TO_MIL, x2 * MM_TO_MIL, y2 * MM_TO_MIL, w_mm * MM_TO_MIL, false);
      createdTracks++;
    }
  }
  async function via(net, x_mm, y_mm, drill_mm = 0.30, od_mm = 0.60) {
    await eda.pcb_PrimitiveVia.create(net, x_mm * MM_TO_MIL, y_mm * MM_TO_MIL, drill_mm * MM_TO_MIL, od_mm * MM_TO_MIL);
    createdVias++;
  }

  // =========================================================================
  // #24 VBUS_PROT_LDO (POWER_LOGIC, 0.40 mm, Top ONLY, 0 vias)
  // =========================================================================
  await poly("VBUS_PROT_LDO", 1, 0.40, [
    P("NT0701.2"),
    [P("NT0701.2")[0], 40.73],
    P("N_C0701.1"),
    [P("N_C0701.1")[0], 37.88],
    P("U0701.1"),
  ]);

  // =========================================================================
  // #26 USB_COM_VBUS (POWER_BRANCH, 0.25 mm, Top主体 + 1 symmetric 4.40mm L2 cross-tie at U0401.5)
  // =========================================================================
  // Left wing: J0301.A4 + J0301.B9 -> (28.60, 10.20) -> (28.60, 16.15) -> N_C0401.1
  await poly("USB_COM_VBUS", 1, 0.25, [P("J0301.A4"), [28.45, 10.05], [28.60, 10.20]]);
  await poly("USB_COM_VBUS", 1, 0.25, [P("J0301.B9"), [28.75, 10.05], [28.60, 10.20]]);
  await poly("USB_COM_VBUS", 1, 0.25, [
    [28.60, 10.20],
    [28.60, 16.15],
    [28.60, 17.41],
    P("N_C0401.1"),
  ]);
  // Right wing: stay at X=32.85 past N_C0201.2 (GND @ 34.06, 18.62), then enter N_C0201.1 -> U0201.4 & R0501.1
  await poly("USB_COM_VBUS", 1, 0.25, [P("J0301.B4"), [33.25, 10.05], [33.40, 10.20]]);
  await poly("USB_COM_VBUS", 1, 0.25, [P("J0301.A9"), [33.55, 10.05], [33.40, 10.20]]);
  await poly("USB_COM_VBUS", 1, 0.25, [
    [33.40, 10.20],
    [33.40, 15.60],
    [32.85, 16.15],
    [32.85, 17.00],
    [32.45, 17.40],
    [32.45, 20.20],
    [32.86, 20.61],
    P("N_C0201.1"),
    [34.06, 22.00],
    [33.54, 22.52],
    P("U0201.4"),
  ]);
  await poly("USB_COM_VBUS", 1, 0.25, [
    P("N_C0201.1"),
    [36.97, P("N_C0201.1")[1]],
    P("R0501.1"),
  ]);
  // Center U0401.5 stub + symmetric 90-deg orthogonal L2 cross-tie (3 vias, 4.25 mm L2)
  await poly("USB_COM_VBUS", 1, 0.25, [P("U0401.5"), [31.00, 16.15]]);
  await via("USB_COM_VBUS", 28.60, 16.15);
  await via("USB_COM_VBUS", 31.00, 16.15);
  await via("USB_COM_VBUS", 32.85, 16.15);
  await poly("USB_COM_VBUS", 2, 0.25, [[28.60, 16.15], [31.00, 16.15], [32.85, 16.15]]);

  // =========================================================================
  // #25 3V3 (POWER_LOGIC, 0.40 mm, 5 standard vias, keeps U0901 top ADX-BUS 100% open!)
  // =========================================================================
  // 25A: U0701.5 -> cleanly through SOT-23-5 center Y=35.52 -> (47.30, 35.52) -> N_C0702.1 (Top ONLY, 0 vias!)
  await poly("3V3", 1, 0.40, [
    P("U0701.5"),
    [49.50, 35.17],
    [49.50, 35.52],
    [47.30, 35.52],
    [47.30, 37.81],
    P("N_C0702.1"),
  ]);

  // 25B: Via #1 at (47.30, 35.52) -> down to Y=31.90 (below VBUS_ISENSE L2 @ 50.50,32.89) -> right to Via #2 (55.66, 34.22) -> N_NT0803.1 & N_C0801.1
  await via("3V3", 47.30, 35.52);
  await via("3V3", 55.66, 34.22);
  await poly("3V3", 2, 0.40, [[47.30, 31.90], [53.34, 31.90], [55.66, 34.22]]);
  await poly("3V3", 1, 0.40, [[55.66, 34.22], P("N_NT0803.1")]);
  await poly("3V3", 1, 0.40, [[55.66, 34.22], P("N_C0801.1")]);

  // 25C: From Via #1 (47.30, 35.52) straight down on L2 (clear of VBUS_VSENSE via @ 46.10, 31.57) -> Via #3 (47.30, 28.20)
  await via("3V3", 47.30, 28.20);
  await poly("3V3", 2, 0.40, [[47.30, 35.52], [47.30, 28.20]]);

  // 25D: South-West Top highway: Via #3 (47.30, 28.20) -> N_C0501.1 & U0501.5 (Top ONLY!)
  await poly("3V3", 1, 0.40, [
    [47.30, 28.20],
    [47.30, 22.26],
    P("N_C0501.1"),
  ]);
  await poly("3V3", 1, 0.40, [
    [47.30, 22.26],
    [44.72, 19.68],
    P("U0501.5"),
  ]);

  // 25E: N_C0501.1 -> R0902.1 -> N_C0902.1 -> N_C0901.1 (Top ONLY, staying left of R0904!)
  await poly("3V3", 1, 0.40, [
    P("N_C0501.1"),
    [43.26, 24.00],
    [40.66, 26.60],
    P("R0902.1"),
    [40.66, 29.89],
    P("N_C0902.1"),
    [39.12, 32.53],
    P("N_C0901.1"),
  ]);

  // 25F: N_C0902.1 -> route BELOW N_C0902.2 (GND @ 37.12, 31.43) -> N_C0203.1 -> LEFT clear of U0201.6 -> U0201.7 (Top ONLY!)
  await poly("3V3", 1, 0.40, [
    P("N_C0902.1"),
    [39.12, 30.80],
    [38.52, 30.20],
    [35.73, 30.20],
    P("N_C0203.1"),
  ]);
  await poly("3V3", 1, 0.40, [
    P("N_C0203.1"),
    [33.54, 30.33],
    P("U0201.7"),
  ]);

  // 25G: N_C0901.1 -> tiny 1.85mm L2 hop under ADX_P01_AIN -> N_NT0901.1 & R0901.1
  await poly("3V3", 1, 0.40, [P("N_C0901.1"), [38.19, 35.60]]);
  await via("3V3", 38.19, 35.60);
  await via("3V3", 40.21, 35.60);
  await poly("3V3", 2, 0.40, [[38.19, 35.60], [40.21, 35.60]]);
  await poly("3V3", 1, 0.40, [[40.21, 35.60], P("N_NT0901.1")]);
  await poly("3V3", 1, 0.40, [[40.21, 35.60], [40.21, 37.35], P("R0901.1")]);

  await sleep(1000);

  // Run live PCB DRC check!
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
          title: s.title,
          detail: arr(s.list).slice(0, 4).map((e) => ({
            type: e.errorType,
            o1: e.obj1?.suffix,
            o2: e.obj2?.suffix,
            pos: e.pos,
            str: e.explanation?.str,
          })),
        })),
      });
    }
  }

  const p3Unrouted = {
    VBUS_PROT_LDO: connUnrouted["VBUS_PROT_LDO"] || 0,
    "3V3": connUnrouted["3V3"] || 0,
    USB_COM_VBUS: connUnrouted["USB_COM_VBUS"] || 0,
  };
  const cleanPass = nonConn.length === 0 && p3Unrouted.VBUS_PROT_LDO === 0 && p3Unrouted["3V3"] === 0 && p3Unrouted.USB_COM_VBUS === 0;
  if (cleanPass) {
    await eda.pcb_Document.save();
  }
  return {
    createdTracks,
    createdVias,
    p3Unrouted,
    nonConnCount: nonConn.length,
    nonConn,
    saved: cleanPass,
    newPads: {
      N_C0702_1: P("N_C0702.1"),
      N_C0801_1: P("N_C0801.1"),
    },
  };
`, {}, 120000);

console.log("[P3 ROUTE RESULT]", JSON.stringify(routeRes, null, 2));
if (!routeRes.saved) process.exit(2);
