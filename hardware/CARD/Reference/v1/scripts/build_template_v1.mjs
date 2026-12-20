#!/usr/bin/env node
/**
 * ADX 8858 v1 Template (Reference CARD v1) EasyEDA Pro Builder
 *
 * Builds the new ADX 8858 v1 master template directly in EasyEDA Pro via the local bridge:
 *  - New EPRJ3 project: ADX_Reference_CARD_v1 (never touches user GUI sessions)
 *  - Schematic: CN1001 = C221002 (Nextron Z-230011020209, Right-Angle Eject Header) + ADX-BUS-SPEC-v5.0 nets
 *  - PCB Outline: 88.0 x 58.0 mm with R=4.0 mm corner fillets (straight edges 80.0 x 50.0 mm)
 *  - 4x M3 NPTH (Phi 3.30 mm) at (6,6), (6,52), (82,6), (82,52) + Phi 7.0 mm washer silkscreen circles
 *  - 8x Locked Multi-Layer Prohibited Areas (Card Guides 3mm, Edges 20mil, 4x Corner M3 R=5mm polygons)
 *  - DocumentLayer (Layer 13) designer guides (66mm I/O Edge, +1.0/+1.5mm USB-C, PLC D=90mm rear wall, FAB ID ZONE)
 *  - CN1001 placed at (44.0, 47.0) mm, 180 deg (+Y opening, Pin 1 lower-left verified)
 *  - ADX-BUS-SPEC-v5.0 copper: VBUS 2x2 solid island (Pins 17-20) + Top/Bottom GND planes (Pins 1,3,5,11,16)
 *  - UX 4-tier silkscreen (min H >= 1.0mm, W >= 0.15mm) + Top-side 20P Pinout table
 *  - Chiral Optical Markers M1-M3 Bullseyes + M4 DataMatrix (Top 100010, Bottom 100011)
 *  - Live Sch/PCB DRC, Native PNG preview, and Gerber ZIP export to hardware/CARD/Reference/v1/data/
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const SCRIPT_DIR = path.dirname(new URL(import.meta.url).pathname);
const V1_DIR = path.resolve(SCRIPT_DIR, "..");
const DATA_DIR = path.join(V1_DIR, "data");
const REPO_ROOT = path.resolve(V1_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_JSON = path.join(DATA_DIR, "project_ref.json");
const DRC_JSON = path.join(DATA_DIR, "drc_report.json");
const PREVIEW_PNG = path.join(DATA_DIR, "adx_reference_card_v1_preview.png");
const GERBER_ZIP = path.join(DATA_DIR, "Gerber_ADX_RefCARD_v1.zip");

fs.mkdirSync(DATA_DIR, { recursive: true });

// Extract exact 10x10 DataMatrix bitmaps (1 = white silk cell = dark pixel in reference PNG)
function loadDmGrid(code) {
  const pngPath = path.join(V1_DIR, `../v0/data/adx_dm_${code}_4.0mm.png`);
  const out = execFileSync("python3", ["-c", `
from PIL import Image
import json, sys
img = Image.open(sys.argv[1]).convert("L")
w, h = img.size
grid = []
for r in range(10):
    row = []
    for c in range(10):
        px = img.getpixel((int((c + 0.5) * w / 10), int((r + 0.5) * h / 10)))
        row.append(1 if px < 128 else 0)
    grid.append(row)
print(json.dumps(grid))
`, pngPath], { encoding: "utf8" });
  return JSON.parse(out);
}

const DM_TOP_100010 = loadDmGrid("100010");
const DM_BOT_100011 = loadDmGrid("100011");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(DATA_DIR, `.tmp_build_v1_${Date.now()}_${Math.random().toString(36).slice(2, 6)}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) {
      throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    }
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));

// 0. Doctor check
console.log("[0] Checking EasyEDA Pro Bridge via doctor...");
const doc = mcpCall("doctor", {});
if (!doc?.data?.connected) throw new Error("Bridge not connected: " + JSON.stringify(doc));
console.log(`    Connected: ${doc.data.endpoint} (v${doc.data.bridgeVersion})`);

// Open isolated CLI session (never touches user GUI window)
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session;
if (!session) throw new Error("Failed to open CLI session: " + JSON.stringify(openResp));
console.log(`[0] Opened isolated CLI session: ${session}`);
await sleepMs(2500);

const existingRef = fs.existsSync(REF_JSON) ? JSON.parse(fs.readFileSync(REF_JSON, "utf8")) : null;
const forceNew = process.argv.includes("--new");

try {
  // =========================================================================
  // PHASE 1A: Create / Open Project
  // =========================================================================
  console.log("[1A] Creating/Opening project ADX_Reference_CARD_v1...");
  const projRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { existingUuid, forceNew } = INPUT;

    let projectUuid = (!forceNew && existingUuid) ? existingUuid : null;
    let created = false;
    if (projectUuid) {
      try {
        await eda.dmt_Project.openProject(projectUuid);
        await sleep(3000);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        const cur = await eda.dmt_Project.getCurrentProjectInfo?.();
        if (cur?.uuid !== projectUuid) projectUuid = null;
      } catch {
        projectUuid = null;
      }
    }

    if (!projectUuid) {
      let name = "ADX_Reference_CARD_v1";
      let slug = "adx-reference-card-v1";
      try {
        projectUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX 8858 v1 Master Template & Reference CARD v1 (R3 fillet, Right-Angle Eject Header C221002, ADX-BUS v5.0)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      } catch {}
      if (!projectUuid) {
        const tag = Date.now().toString().slice(-4);
        name = "ADX_Reference_CARD_v1_" + tag;
        slug = "adx-reference-card-v1-" + tag;
        projectUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX 8858 v1 Master Template & Reference CARD v1",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      }
      if (!projectUuid) throw new Error("createProject returned empty uuid");
      created = true;
      await eda.dmt_Project.openProject(projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    }

    const cur = await eda.dmt_Project.getCurrentProjectInfo();
    const pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
    const pageUuid = pages[0]?.uuid;
    const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
    const pcbUuid = pcbs[0]?.uuid;
    if (!pageUuid || !pcbUuid) throw new Error("Missing schematic page or pcb in project");

    return {
      created,
      projectUuid: cur.uuid,
      projectName: cur.friendlyName || cur.name,
      pageUuid,
      pcbUuid,
    };
  `, { existingUuid: existingRef?.projectUuid || null, forceNew }, 60000);

  console.log(`[1A] Project ready: "${projRes.projectName}" (${projRes.projectUuid}), created=${projRes.created}`);
  fs.writeFileSync(REF_JSON, JSON.stringify({
    projectName: projRes.projectName,
    projectUuid: projRes.projectUuid,
    pageUuid: projRes.pageUuid,
    pcbUuid: projRes.pcbUuid,
    createdAt: new Date().toISOString(),
  }, null, 2) + "\n", "utf8");

  // =========================================================================
  // PHASE 1B: Build ADX-BUS-SPEC-v5.0 Schematic (CN1001 = C221002 + exact pin wiring)
  // =========================================================================
  console.log("[1B] Placing CN1001 (C221002) & wiring ADX-BUS-SPEC-v5.0 nets...");
  const schRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const snap = (v) => Math.round(v * 100) / 100;
    const { pageUuid } = INPUT;

    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1500);
    try { await eda.dmt_Schematic.modifySchematicPageName(pageUuid, "BUS_INTERFACE"); } catch {}
    await sleep(600);

    // Clear existing schematic primitives (idempotent)
    const oldWires = (await eda.sch_PrimitiveWire.getAll?.()) || [];
    if (oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires.map(w => w.getState_PrimitiveId()));
    const oldComps = (await eda.sch_PrimitiveComponent.getAll?.()) || [];
    const delCompIds = oldComps.filter(c => String(c.getState_ComponentType?.() || "").toLowerCase() !== "sheet").map(c => c.getState_PrimitiveId());
    if (delCompIds.length) await eda.sch_PrimitiveComponent.delete(delCompIds);
    await sleep(600);

    // Fetch & place C221002 (Nextron Z-230011020209)
    const dev = await eda.lib_Device.getByLcscIds("C221002");
    if (!dev?.uuid) throw new Error("Failed to fetch C221002");
    const refObj = { libraryType: "3", libraryUuid: dev.libraryUuid, uuid: dev.uuid };
    // Place CN1001 rotated 90 deg so the 2x10 pins face cleanly Left (10 pins) and Right (10 pins)
    const comp = await eda.sch_PrimitiveComponent.create(refObj, 500, 400, undefined, 90, false, true, true);
    const pid = comp.getState_PrimitiveId();
    const op = comp.getState_OtherProperty?.() || {};
    await eda.sch_PrimitiveComponent.modify(pid, { designator: "CN1001", otherProperty: op });
    await sleep(500);

    // Measure exact schematic pin coordinates
    const pinsRaw = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    const pins = {};
    for (const p of pinsRaw) {
      const num = String(p.pinNumber ?? p.getState_PinNumber?.() ?? "");
      pins[num] = { x: snap(p.x ?? p.getState_X?.()), y: snap(p.y ?? p.getState_Y?.()) };
    }
    const avgX = Object.values(pins).reduce((a, b) => a + b.x, 0) / Object.values(pins).length;

    const PIN_NETS = {
      "1":  { net: "GND",         kind: "gnd" },
      "2":  { net: "P01_AIN",     kind: "port" },
      "3":  { net: "GND",         kind: "gnd" },
      "4":  { net: "P02_EXTCLK",  kind: "port" },
      "5":  { net: "GND",         kind: "gnd" },
      "6":  { net: "P03_UART_DE", kind: "port" },
      "7":  { net: "P04_UART_TX", kind: "port" },
      "8":  { net: "P05_UART_RX", kind: "port" },
      "9":  { net: "P06_I2C_SCL", kind: "port" },
      "10": { net: "P07_I2C_SDA", kind: "port" },
      "11": { net: "GND",         kind: "gnd" },
      "12": { net: "P08_SPI_CS",  kind: "port" },
      "13": { net: "P09_SPI_MOSI",kind: "port" },
      "14": { net: "P10_SPI_MISO",kind: "port" },
      "15": { net: "P11_SPI_SCK", kind: "port" },
      "16": { net: "GND",         kind: "gnd" },
      "17": { net: "VBUS",        kind: "vbus" },
      "18": { net: "VBUS",        kind: "vbus" },
      "19": { net: "VBUS",        kind: "vbus" },
      "20": { net: "VBUS",        kind: "vbus" },
    };

    const wiredPins = [];
    const leftPins = [], rightPins = [];
    for (let i = 1; i <= 20; i++) {
      const k = String(i);
      const pt = pins[k];
      if (!pt) throw new Error("Missing schematic pin " + k);
      (pt.x < avgX ? leftPins : rightPins).push({ k, pt, spec: PIN_NETS[k] });
    }
    // Sort top-to-bottom (descending Y)
    leftPins.sort((a, b) => b.pt.y - a.pt.y);
    rightPins.sort((a, b) => b.pt.y - a.pt.y);

    // Zero-crossing planar fanout: spread each side's 10 pins to Y pitch = 30 (well clear of all NetFlag/NetPort bodies!)
    const wireSide = async (list, isLeft) => {
      const dir = isLeft ? -1 : 1;
      const n = list.length;
      const midIdx = (n - 1) / 2;
      const midY = (list[0].pt.y + list[n - 1].pt.y) / 2;
      const PITCH = 30;

      for (let i = 0; i < n; i++) {
        const it = list[i];
        const ty = snap(midY + (midIdx - i) * PITCH);
        // Planar turn X: outer pins turn closest to symbol, inner pins turn furthest -> ZERO wire crossings!
        const distFromEdge = Math.min(i, n - 1 - i);
        const turnX = snap(it.pt.x + dir * (20 + distFromEdge * 15));
        const endX = snap(it.pt.x + dir * 150);

        let obj = null;
        if (it.spec.kind === "gnd") {
          obj = await eda.sch_PrimitiveComponent.createNetFlag("Ground", "GND", endX, ty, 0, false);
        } else if (it.spec.kind === "vbus") {
          obj = await eda.sch_PrimitiveComponent.createNetFlag("Power", "VBUS", endX, ty, 0, false);
        } else {
          obj = await eda.sch_PrimitiveComponent.createNetPort("BI", it.spec.net, endX, ty, isLeft ? 180 : 0, false);
        }
        const fpins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(obj.getState_PrimitiveId())) || [];
        const tpt = fpins[0]
          ? { x: snap(fpins[0].x ?? fpins[0].getState_X?.()), y: snap(fpins[0].y ?? fpins[0].getState_Y?.()) }
          : { x: endX, y: ty };

        // Strictly monotonic 3-segment orthogonal fanout: (pt.x, pt.y) -> (turnX, pt.y) -> (turnX, tpt.y) -> (tpt.x, tpt.y)
        if (Math.abs(it.pt.y - tpt.y) < 0.01) {
          await eda.sch_PrimitiveWire.create([it.pt.x, it.pt.y, tpt.x, tpt.y]);
        } else {
          await eda.sch_PrimitiveWire.create([it.pt.x, it.pt.y, turnX, it.pt.y, turnX, tpt.y, tpt.x, tpt.y]);
        }
        wiredPins.push({ pin: it.k, net: it.spec.net });
      }
    };
    await wireSide(leftPins, true);
    await wireSide(rightPins, false);

    await eda.sch_Document.save();
    await sleep(2000);
    const schDrcRaw = await eda.sch_Drc.check(true, false, true);

    return {
      projectUuid: INPUT.projectUuid,
      projectName: INPUT.projectName,
      pcbUuid: INPUT.pcbUuid,
      pinCount: Object.keys(pins).length,
      wiredCount: wiredPins.length,
      schDrcSummary: (schDrcRaw || []).map(c => ({
        name: c.name,
        count: (c.list || []).reduce((a, s) => a + (s.list || []).length, 0),
      })),
    };
  `, projRes, 90000);

  console.log(`[1B] Schematic done: wired=${schRes.wiredCount}/20, DRC=${JSON.stringify(schRes.schDrcSummary)}`);

  // =========================================================================
  // PHASE 2 & 3: PCB Sync, R=3mm Outline, M3 NPTH, Prohibited Areas, CN1001, Copper Pours
  // =========================================================================
  console.log("[2] Syncing PCB & constructing mechanical outline (R=4.0mm), M3 holes, Prohibited Areas, CN1001 & copper...");
  const pcbMechRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { pcbUuid } = INPUT;

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);

    // Import schematic changes cleanly without dialog
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Clean prior board primitives for clean idempotent rebuild
    for (const api of [
      eda.pcb_PrimitivePolyline,
      eda.pcb_PrimitiveRegion,
      eda.pcb_PrimitivePour,
      eda.pcb_PrimitiveFill,
      eda.pcb_PrimitiveString,
      eda.pcb_PrimitiveLine,
    ]) {
      const items = (await api?.getAll?.()) || [];
      if (items.length) {
        try { await api.delete(items.map(x => x.getState_PrimitiveId())); } catch {}
      }
    }
    const existingPads = (await eda.pcb_PrimitivePad.getAll?.()) || [];
    const mhIds = existingPads.filter(p => String(p.getState_PadNumber?.() || "").startsWith("MH")).map(p => p.getState_PrimitiveId());
    if (mhIds.length) await eda.pcb_PrimitivePad.delete(mhIds);
    await sleep(500);

    const toPoly = (ptsMm) => {
      const flat = [];
      for (let i = 0; i < ptsMm.length; i++) {
        const px = snap(ptsMm[i][0] * MM);
        const py = snap(ptsMm[i][1] * MM);
        if (i === 0) flat.push(px, py, "L");
        else flat.push(px, py);
      }
      return eda.pcb_MathPolygon.createPolygon(flat);
    };
    const mkRect = (x1, y1, x2, y2) => toPoly([[x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]]);

    // 1. Board Outline: 88.0 x 58.0 mm with R=4.0 mm corner fillets (straight edges 80.0 x 50.0 mm)
    const W = 88.0, H = 58.0, R = 4.0, SEG = 20;
    const outlinePts = [];
    const corners = [
      { cx: W - R, cy: R,     a0: -Math.PI / 2, a1: 0 },            // BR
      { cx: W - R, cy: H - R, a0: 0,            a1: Math.PI / 2 },  // TR
      { cx: R,     cy: H - R, a0: Math.PI / 2,  a1: Math.PI },      // TL
      { cx: R,     cy: R,     a0: Math.PI,      a1: 1.5 * Math.PI },// BL
    ];
    for (const c of corners) {
      for (let i = 0; i <= SEG; i++) {
        const a = c.a0 + (c.a1 - c.a0) * (i / SEG);
        outlinePts.push([c.cx + R * Math.cos(a), c.cy + R * Math.sin(a)]);
      }
    }
    outlinePts.push(outlinePts[0]);
    const outlineObj = await eda.pcb_PrimitivePolyline.create("", 11, toPoly(outlinePts), 10, false);

    // 2. 4x M3 NPTH Mounting Holes (Phi 3.30mm)
    const m3List = [
      { name: "MH1", x: 6.0,  y: 6.0 },
      { name: "MH2", x: 6.0,  y: 52.0 },
      { name: "MH3", x: 82.0, y: 6.0 },
      { name: "MH4", x: 82.0, y: 52.0 },
    ];
    const hd = snap(3.30 * MM);
    const holeResults = [];
    for (const mh of m3List) {
      const hObj = await eda.pcb_PrimitivePad.create(
        12, mh.name, snap(mh.x * MM), snap(mh.y * MM), 0, ["ELLIPSE", hd, hd], "", ["ROUND", hd], 0, 0, 0, false
      );
      const hid = hObj?.getState_PrimitiveId?.();
      if (hid) {
        try { await eda.pcb_PrimitivePad.modify(hid, { metallization: false, plated: false, primitiveLock: true }); } catch {}
      }
      holeResults.push({ name: mh.name, ok: Boolean(hid) });
    }

    // 3. 8x Standard Multi-Layer Prohibited Areas (locked)
    const ALL_PROHIBIT = [2, 5, 6, 7, 8];    // No Component, Track, Fill, Copper Pour, Plane (M3 corners & card guides)
    const COPPER_PROHIBIT = [5, 6, 7, 8];    // No Track, Fill, Copper Pour, Plane (allows overhanging Right-Angle IDC & USB-C bodies!)
    const mkCornerProhibit = (corner) => {
      // Unified corner keepout matching outer R=4.0mm fillet + inner R=5.0mm M3 washer keepout arc
      const pts = [];
      const N = 20;
      const rOut = 4.0;
      if (corner === "BL") {
        for (let i = 0; i <= N; i++) { const a = Math.PI + (Math.PI / 2) * (i / N); pts.push([rOut + rOut * Math.cos(a), rOut + rOut * Math.sin(a)]); }
        pts.push([11, 0], [11, 6]);
        for (let i = 0; i <= N; i++) { const a = (Math.PI / 2) * (i / N); pts.push([6 + 5 * Math.cos(a), 6 + 5 * Math.sin(a)]); }
        pts.push([0, 11], pts[0]);
      } else if (corner === "BR") {
        for (let i = 0; i <= N; i++) { const a = -Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([W - rOut + rOut * Math.cos(a), rOut + rOut * Math.sin(a)]); }
        pts.push([88, 11], [82, 11]);
        for (let i = 0; i <= N; i++) { const a = Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([82 + 5 * Math.cos(a), 6 + 5 * Math.sin(a)]); }
        pts.push([77, 0], pts[0]);
      } else if (corner === "TR") {
        for (let i = 0; i <= N; i++) { const a = (Math.PI / 2) * (i / N); pts.push([W - rOut + rOut * Math.cos(a), H - rOut + rOut * Math.sin(a)]); }
        pts.push([77, 58], [77, 52]);
        for (let i = 0; i <= N; i++) { const a = Math.PI + (Math.PI / 2) * (i / N); pts.push([82 + 5 * Math.cos(a), 52 + 5 * Math.sin(a)]); }
        pts.push([88, 47], pts[0]);
      } else if (corner === "TL") {
        for (let i = 0; i <= N; i++) { const a = Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([rOut + rOut * Math.cos(a), H - rOut + rOut * Math.sin(a)]); }
        pts.push([0, 47], [6, 47]);
        for (let i = 0; i <= N; i++) { const a = 1.5 * Math.PI + (Math.PI / 2) * (i / N); pts.push([6 + 5 * Math.cos(a), 52 + 5 * Math.sin(a)]); }
        pts.push([11, 58], pts[0]);
      }
      return toPoly(pts);
    };

    const prohibitSpecs = [
      { name: "ADX_8858_CARD_GUIDE_L", rules: ALL_PROHIBIT,    poly: mkRect(0.0, 4.0, 3.0, 54.0) },
      { name: "ADX_8858_CARD_GUIDE_R", rules: ALL_PROHIBIT,    poly: mkRect(85.0, 4.0, 88.0, 54.0) },
      { name: "ADX_8858_EDGE_B",       rules: COPPER_PROHIBIT, poly: mkRect(4.0, 0.0, 84.0, 0.508) },
      { name: "ADX_8858_EDGE_T",       rules: COPPER_PROHIBIT, poly: mkRect(4.0, 57.492, 84.0, 58.0) },
      { name: "ADX_8858_CORNER_BL",    rules: ALL_PROHIBIT,    poly: mkCornerProhibit("BL") },
      { name: "ADX_8858_CORNER_TL",    rules: ALL_PROHIBIT,    poly: mkCornerProhibit("TL") },
      { name: "ADX_8858_CORNER_BR",    rules: ALL_PROHIBIT,    poly: mkCornerProhibit("BR") },
      { name: "ADX_8858_CORNER_TR",    rules: ALL_PROHIBIT,    poly: mkCornerProhibit("TR") },
    ];
    let prohibitOk = 0;
    for (const sp of prohibitSpecs) {
      const rg = await eda.pcb_PrimitiveRegion.create(12, sp.poly, sp.rules, sp.name, 10);
      if (rg) {
        prohibitOk++;
        try { await eda.pcb_PrimitiveRegion.modify(rg.getState_PrimitiveId(), { primitiveLock: true }); } catch {}
      }
    }

    // 4. DocumentLayer (Layer 13) non-Gerber Designer Guides
    const docLine = async (pts, wMm = 0.15) => {
      await eda.pcb_PrimitivePolyline.create("", 13, toPoly(pts), snap(wMm * MM), false);
    };
    const docTxt = async (x, y, text, hMm = 1.2) => {
      await eda.pcb_PrimitiveString.create(13, snap(x * MM), snap(y * MM), text, "default", snap(hMm * MM), snap(0.16 * MM), 5, 0, false, 0, false, false);
    };
    // I/O Edge 66mm + USB-C protrusion guides (+1.0mm / +1.5mm)
    await docLine([[11.0, -1.0], [77.0, -1.0]], 0.15);
    await docLine([[11.0, -1.5], [77.0, -1.5]], 0.12);
    await docTxt(44.0, -3.2, "I/O EDGE 66mm | USB-C PROTRUSION +1.0..+1.5mm", 1.1);
    // PLC D=90mm rear inner wall (Y=85.0mm) & closed latch tip (Y=72.4mm)
    await docLine([[0.0, 72.4], [88.0, 72.4]], 0.12);
    await docTxt(44.0, 74.2, "C221002 CLOSED LATCH TIP (Y=72.4mm / +14.4mm)", 1.1);
    await docLine([[0.0, 85.0], [88.0, 85.0]], 0.15);
    await docTxt(44.0, 86.8, "PLC D=90mm INNER REAR WALL (Y=85.0mm / CABLE BEND ZONE)", 1.1);
    // Top-side IDC pinout reserve band (Y=33.5..44.0) & Bottom FAB ID ZONE (X=37..51, Y=14..17)
    await docLine([[31.0, 33.5], [57.0, 33.5], [57.0, 44.0], [31.0, 44.0], [31.0, 33.5]], 0.12);
    await docLine([[37.0, 14.0], [51.0, 14.0], [51.0, 17.0], [37.0, 17.0], [37.0, 14.0]], 0.12);
    await docTxt(44.0, 12.8, "BOT FAB ID ZONE (14x3mm)", 1.1);

    // 5. Place CN1001 at Plan B: (44.0, 47.0) mm, 180 deg (+Y opening)
    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const cn = comps.find(c => c.getState_Designator() === "CN1001");
    if (!cn) throw new Error("CN1001 not found on PCB after importChanges");
    const cnId = cn.getState_PrimitiveId();
    await eda.pcb_PrimitiveComponent.modify(cnId, {
      x: snap(44.0 * MM),
      y: snap(47.0 * MM),
      rotation: 180,
      layer: 1,
      primitiveLock: true,
    });
    await sleep(600);

    // Read back exact CN1001 pad world coordinates to verify Pin 1 lower-left (32.570, 45.730)
    const cnPins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cnId)) || [];
    const padCheck = {};
    for (const p of cnPins) {
      padCheck[String(p.getState_PadNumber())] = {
        net: p.getState_Net?.() || "",
        x: +(p.getState_X() * 0.0254).toFixed(3),
        y: +(p.getState_Y() * 0.0254).toFixed(3),
      };
    }
    if (Math.abs(padCheck["1"].x - 32.57) > 0.05 || Math.abs(padCheck["1"].y - 45.73) > 0.05) {
      throw new Error("Pin 1 coordinate mismatch! Got: " + JSON.stringify(padCheck["1"]));
    }
    // Strict netlist verification for all 20 ADX-BUS-SPEC-v5.0 pins!
    const EXPECTED_NETS = {
      "1":"GND","2":"P01_AIN","3":"GND","4":"P02_EXTCLK","5":"GND","6":"P03_UART_DE",
      "7":"P04_UART_TX","8":"P05_UART_RX","9":"P06_I2C_SCL","10":"P07_I2C_SDA",
      "11":"GND","12":"P08_SPI_CS","13":"P09_SPI_MOSI","14":"P10_SPI_MISO",
      "15":"P11_SPI_SCK","16":"GND","17":"VBUS","18":"VBUS","19":"VBUS","20":"VBUS"
    };
    const netMismatches = [];
    for (const [pn, exp] of Object.entries(EXPECTED_NETS)) {
      if (padCheck[pn]?.net !== exp) {
        netMismatches.push({ pin: pn, expected: exp, actual: padCheck[pn]?.net });
      }
    }
    if (netMismatches.length > 0) {
      throw new Error("ADX-BUS v5.0 NET MISMATCH: " + JSON.stringify(netMismatches));
    }

    // 6. Copper Pours:
    //    6a. VBUS 2x2 solid copper island (Pins 17-20: X=52.89..55.43, Y=45.73..48.27) on Top (L1) & Bottom (L2)
    //        Priority 0 (higher than GND) with >= 0.45mm clearance to adjacent Pin 15/16 (X=50.35)
    const vbusIsland = mkRect(51.80, 44.65, 56.55, 49.35);
    const vbusTop = await eda.pcb_PrimitivePour.create("VBUS", 1, vbusIsland, undefined, false, "VBUS_2x2_TOP", 0, 10, false);
    const vbusBot = await eda.pcb_PrimitivePour.create("VBUS", 2, vbusIsland, undefined, false, "VBUS_2x2_BOT", 0, 10, false);

    //    6b. Top & Bottom GND Planes (Priority 1, respecting 8858 keepouts & M1-M4 solid ground underneath)
    const gndPoly = toPoly([
      [11.20,  0.60], [76.80,  0.60], [76.80, 11.20], [84.90, 11.20],
      [84.90, 46.80], [76.80, 46.80], [76.80, 57.40], [11.20, 57.40],
      [11.20, 46.80], [ 3.10, 46.80], [ 3.10, 11.20], [11.20, 11.20],
      [11.20,  0.60],
    ]);
    const gndTop = await eda.pcb_PrimitivePour.create("GND", 1, gndPoly, undefined, false, "GND_TOP", 1, 10, false);
    const gndBot = await eda.pcb_PrimitivePour.create("GND", 2, gndPoly, undefined, false, "GND_BOT", 1, 10, false);

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(1000);
    await eda.pcb_Document.save();
    await sleep(1000);

    return {
      importOk,
      outlineOk: Boolean(outlineObj),
      holeResults,
      prohibitOk,
      pin1: padCheck["1"],
      pin2: padCheck["2"],
      pin16: padCheck["16"],
      pin17: padCheck["17"],
      pin20: padCheck["20"],
      poursOk: [Boolean(vbusTop), Boolean(vbusBot), Boolean(gndTop), Boolean(gndBot)],
    };
  `, { pcbUuid: schRes.pcbUuid });

  console.log("[2] PCB Mech & Copper:", JSON.stringify(pcbMechRes, null, 2));

  // =========================================================================
  // PHASE 4: UX 4-Tier Silkscreen, M3 Phi7 Washer Circles, Top 20P Pinout, Chiral Optical Markers M1-M4
  // =========================================================================
  console.log("[3] Drawing UX silkscreen, M3 Phi 7mm washer circles, Top 20P pinout, and Optical Markers M1-M4...");
  const silkRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { dmTop, dmBot } = INPUT;

    const toPoly = (ptsMm) => {
      const flat = [];
      for (let i = 0; i < ptsMm.length; i++) {
        const px = snap(ptsMm[i][0] * MM);
        const py = snap(ptsMm[i][1] * MM);
        if (i === 0) flat.push(px, py, "L");
        else flat.push(px, py);
      }
      return eda.pcb_MathPolygon.createPolygon(flat);
    };
    const mkCirclePts = (cx, cy, r, segs = 32) => {
      const pts = [];
      for (let i = 0; i <= segs; i++) {
        const a = (2 * Math.PI * i) / segs;
        pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
      }
      return pts;
    };
    const drawLine = async (layer, pts, wMm = 0.15) => {
      await eda.pcb_PrimitivePolyline.create("", layer, toPoly(pts), snap(wMm * MM), false);
    };
    // Official ADX PCB Typography Scale (memo/REPORT/development/PCB_TYPOGRAPHY_RULES.md v1.0)
    // Strictly 4 discrete tokens — zero arbitrary intermediate sizes!
    const TYPE = {
      H1:      { h: 2.70, wReg: 0.36, wBold: 0.45 }, // 11pt eq. — Brand / Board ID (50cm+)
      H2:      { h: 2.00, wReg: 0.26, wBold: 0.33 }, //  8pt eq. — User operation / Safety (40-50cm)
      BODY:    { h: 1.50, wReg: 0.20, wBold: 0.25 }, //  6pt eq. — Operator / Pinout Base (30-35cm)
      CAPTION: { h: 1.10, wReg: 0.15, wBold: 0.15 }, // 4.5pt eq. — Dev / Service / RefDes (20-25cm)
    };
    const drawToken = async (layer, x, y, text, tokenName, bold = false, align = 5, rot = 0) => {
      const tk = TYPE[tokenName];
      if (!tk) throw new Error("Invalid typography token: " + tokenName);
      const wMm = (bold && tokenName !== "CAPTION") ? tk.wBold : tk.wReg;
      try {
        await eda.pcb_PrimitiveString.create(
          layer, snap(x * MM), snap(y * MM), text, "default",
          snap(tk.h * MM), snap(wMm * MM), align, rot, false, 0, false, false
        );
      } catch (e) {
        throw new Error("drawToken failed (L" + layer + ", " + tokenName + ", " + text + "): " + String(e?.message || e));
      }
    };

    // 1. M3 Washer Circles (Phi 7.0mm -> R=3.50mm, stroke 0.15mm) on BOTH Top (L3) & Bottom (L4)
    const m3Pts = [[6, 6], [6, 52], [82, 6], [82, 52]];
    for (const [cx, cy] of m3Pts) {
      await drawLine(3, mkCirclePts(cx, cy, 3.50, 32), 0.15);
      await drawLine(4, mkCirclePts(cx, cy, 3.50, 32), 0.15);
    }

    // 2. Board Center Crosshair (44.0, 29.0) mm on Top Silkscreen (L3)
    await drawLine(3, mkCirclePts(44.0, 29.0, 1.0, 24), 0.15);
    await drawLine(3, [[42.2, 29.0], [45.8, 29.0]], 0.15);
    await drawLine(3, [[44.0, 27.2], [44.0, 30.8]], 0.15);

    // 3. UX Zone A: Board Identity (Left flank) & Bus Standard Badge (Right flank)
    //    Left flank (X=13..27, Y=32..41): clearly separated from M1 (6,44) and CN1001 pinout strip
    await drawToken(3, 19.5, 39.2, "ADX",       "H1",   true,  5, 0);
    await drawToken(3, 19.5, 35.6, "Ref CARD",  "H2",   false, 5, 0);
    await drawToken(3, 19.5, 32.8, "v1 / 8858", "BODY", false, 5, 0);

    //    Right flank (X=61..75, Y=32..41): clearly separated from M2 (82,44) and CN1001 pinout strip
    await drawToken(3, 68.5, 39.0, "BUS v5.0",   "H2",      true,  5, 0);
    await drawToken(3, 68.5, 35.8, "3V3 GPIO",   "BODY",    false, 5, 0);
    await drawToken(3, 68.5, 33.2, "R4 / RA-IDC","CAPTION", false, 5, 0);

    // 4. UX Zone B — Pattern A: Direct 1:1 Vertical (90-deg) Pinout Strip below CN1001 (X=32.57..55.43, Y=33.5..44.0)
    //    Pitch 2.54mm / BODY 1.50mm = 1.69x ideal typographic line spacing!
    const evenNames = ["AIN", "CLK", "DE",  "RX",  "SDA", "CS",  "MISO", "GND", "5V", "5V"];
    const oddNames  = ["GND", "GND", "GND", "TX",  "SCL", "GND", "MOSI", "SCK", "5V", "5V"];
    await drawLine(3, [[31.0, 44.0], [57.0, 44.0]], 0.18);
    await drawLine(3, [[31.2, 38.5], [56.8, 38.5]], 0.15);
    await drawToken(3, 29.8, 41.2, "E",  "CAPTION", false, 5, 0);
    await drawToken(3, 29.8, 35.8, "O",  "CAPTION", false, 5, 0);
    await drawToken(3, 29.8, 43.3, "1^", "BODY",    true,  5, 0);
    for (let c = 0; c < 10; c++) {
      const px = 32.57 + c * 2.54;
      const isVbus = c >= 8;
      await drawToken(3, px, 41.2, evenNames[c], "BODY", isVbus, 5, 90);
      await drawToken(3, px, 35.8, oddNames[c],  "BODY", isVbus, 5, 90);
    }

    // 5. UX Zone B — Pattern B: Full ADX PINOUT v5.0 Grid Legend Table (X=12..76 [64mm], Y=12..24 [12mm])
    //    Cell size 6.4 x 6.0mm -> comfortable breathing room for CAPTION (1.10) + BODY (1.50)!
    await drawToken(3, 44.0, 25.8, "ADX PINOUT v5.0 (4.5-5.5V / 3V3)", "BODY", true, 5, 0);
    const tblX0 = 12.0, tblW = 64.0, colW = 6.4;
    const yTop = 24.0, yMid = 18.0, yBot = 12.0;
    await drawLine(3, [[tblX0, yBot], [tblX0 + tblW, yBot], [tblX0 + tblW, yTop], [tblX0, yTop], [tblX0, yBot]], 0.20);
    await drawLine(3, [[tblX0, yMid], [tblX0 + tblW, yMid]], 0.15);
    for (let c = 1; c < 10; c++) {
      await drawLine(3, [[tblX0 + c * colW, yBot], [tblX0 + c * colW, yTop]], 0.15);
    }
    const evenIds = ["P01", "P02", "P03", "P05", "P07", "P08", "P10", "16", "18", "20"];
    const oddIds  = ["1",   "3",   "5",   "P04", "P06", "11",  "P09", "P11","17", "19"];
    for (let c = 0; c < 10; c++) {
      const cx = tblX0 + (c + 0.5) * colW;
      const isVbus = c >= 8;
      await drawToken(3, cx, yTop - 1.5, evenIds[c],   "CAPTION", false,  5, 0);
      await drawToken(3, cx, yMid + 1.8, evenNames[c], "BODY",    isVbus, 5, 0);
      await drawToken(3, cx, yMid - 1.5, oddIds[c],    "CAPTION", false,  5, 0);
      await drawToken(3, cx, yBot + 1.8, oddNames[c],  "BODY",    isVbus, 5, 0);
    }

    // 6. Bottom Margin Specs & Credits (UX Zone B/C, strictly clear of M3 Phi 7mm washer circles!)
    await drawToken(3, 44.0, 9.6, "5VBUSx4: 4.5-5.5V (5V +-10%) / OCP~2A / SCP / RCB", "CAPTION", false, 5, 0);
    await drawToken(3, 44.0, 5.2, "I/O EDGE 66mm",     "BODY",    false, 5, 0);
    await drawToken(3, 44.0, 2.2, "ARLE.cc / 2026-12", "CAPTION", false, 5, 0);

    // 7. Bottom Silkscreen (L4) Labels (strictly using 4 tokens; EasyEDA auto-mirrors L4 text)
    await drawToken(4,  7.0, 29.0, "NO THT",               "BODY",    false, 5, 90);
    await drawToken(4, 81.0, 29.0, "NO THT",               "BODY",    false, 5, 90);
    await drawToken(4, 44.0, 31.0, "ADX 8858 v1",          "H2",      false, 5, 0);
    await drawToken(4, 44.0, 27.6, "TEMPLATE / BUS v5.0",  "BODY",    false, 5, 0);
    await drawToken(4, 44.0, 24.6, "RA-IDC C221002 / R4",  "CAPTION", false, 5, 0);

    // 7. Chiral Optical Alignment & Board ID Markers M1-M4 (Top L3 & Bottom L4)
    //    Drawn with native Silkscreen Polylines (100% compatible with Top/Bottom Silkscreen layers):
    //    - Bullseye center dot Phi 1.20mm: circle R=0.30mm with stroke=0.60mm (fills 0..0.60mm solidly!)
    //    - Bullseye outer ring OD 4.00mm / ID 3.00mm: circle R=1.75mm with stroke=0.50mm
    const bullseyes = [[6.0, 44.0], [82.0, 44.0], [6.0, 14.0]];
    let markerPrimitives = 0;
    for (const [bx, by] of bullseyes) {
      const dotPoly = toPoly(mkCirclePts(bx, by, 0.30, 20));
      const ringPoly = toPoly(mkCirclePts(bx, by, 1.75, 32));
      for (const lyr of [3, 4]) {
        await eda.pcb_PrimitivePolyline.create("", lyr, dotPoly, snap(0.60 * MM), false);
        await eda.pcb_PrimitivePolyline.create("", lyr, ringPoly, snap(0.50 * MM), false);
        markerPrimitives += 2;
      }
    }

    //    M4 (82, 14): 4.0 x 4.0 mm DataMatrix ECC200 (10x10 cells of 0.40mm)
    //      Each 0.40x0.40mm cell is drawn as a closed 0.20x0.20mm inset box with 0.20mm stroke -> exact 0.40x0.40mm solid square!
    //      Top (L3): 100010 normal (L-finder at left X=80.0 & bottom Y=12.0)
    //      Bot (L4): 100011 X-mirrored in top-down CAD (L-finder at right X=84.0 & bottom Y=12.0 -> left/bottom when flipped!)
    const dmX0 = 80.0, dmYTop = 16.0, cell = 0.40, ins = 0.10, sw = snap(0.20 * MM);
    let dmTopCells = 0, dmBotCells = 0;
    for (let r = 0; r < 10; r++) {
      for (let c = 0; c < 10; c++) {
        if (dmTop[r][c] === 1) {
          const x1 = dmX0 + c * cell + ins, x2 = dmX0 + (c + 1) * cell - ins;
          const y2 = dmYTop - r * cell - ins, y1 = dmYTop - (r + 1) * cell + ins;
          const p = toPoly([[x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]]);
          await eda.pcb_PrimitivePolyline.create("", 3, p, sw, false);
          dmTopCells++;
        }
        if (dmBot[r][c] === 1) {
          const mc = 9 - c; // X-mirror in top-down CAD so physical flipped view is standard non-mirrored ECC200
          const x1 = dmX0 + mc * cell + ins, x2 = dmX0 + (mc + 1) * cell - ins;
          const y2 = dmYTop - r * cell - ins, y1 = dmYTop - (r + 1) * cell + ins;
          const p = toPoly([[x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]]);
          await eda.pcb_PrimitivePolyline.create("", 4, p, sw, false);
          dmBotCells++;
        }
      }
    }

    // 8. Position CN1001 Designator cleanly outside body & pads (X=17.0, Y=46.5, H=1.1mm, W=0.16mm)
    await eda.pcb_Document.save();
    await sleep(600);
    const curSrc = String(await eda.sys_FileManager.getDocumentSource());
    let cnDesUpdated = false;
    const outLines = curSrc.split(/\\r?\\n/).map((ln) => {
      if (!ln.startsWith('{"type":"ATTR"')) return ln;
      const parts = ln.split("||");
      if (parts.length < 2) return ln;
      try {
        const hasTrail = parts[1].endsWith("|");
        const body = JSON.parse(hasTrail ? parts[1].slice(0, -1) : parts[1]);
        if (body.key === "Designator" && body.value === "CN1001") {
          body.x = snap(14.5 * MM);
          body.y = snap(46.2 * MM);
          body.angle = 0;
          body.mirror = false;
          body.origin = "LEFT_BOTTOM";
          body.fontSize = snap(TYPE.CAPTION.h * MM);
          body.strokeWidth = snap(TYPE.CAPTION.wReg * MM);
          cnDesUpdated = true;
          return parts[0] + "||" + JSON.stringify(body) + (hasTrail ? "|" : "");
        }
      } catch {}
      return ln;
    });
    if (cnDesUpdated) {
      await eda.sys_FileManager.setDocumentSource(outLines.join("\\n"));
      await sleep(800);
    }

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(1000);
    await eda.pcb_Document.save();
    await sleep(1200);

    return { markerPrimitives, dmTopCells, dmBotCells, cnDesUpdated };
  `, { dmTop: DM_TOP_100010, dmBot: DM_BOT_100011 });

  console.log("[3] Silk & Markers:", JSON.stringify(silkRes));

  // =========================================================================
  // PHASE 5: Live PCB DRC + Native Preview PNG + Gerber ZIP Export
  // =========================================================================
  console.log("[4] Running PCB DRC & exporting Preview PNG + Gerber ZIP...");
  const expRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((resolve, reject) => {
        const fr = new FileReader();
        fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
        fr.onerror = (e) => reject(e);
        fr.readAsDataURL(blob);
      });
    }

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(800);
    await eda.pcb_Document.save();
    await sleep(1500);

    const drcStrictPass = await eda.pcb_Drc.check(true, false, false);
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    const connErrors = [];
    const nonConnErrors = [];
    for (const cat of (drcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            connErrors.push({ sub: sub.name, obj1: (item.obj1?.typeName||"")+" "+(item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"")+" "+(item.obj2.suffix||"")) : "" });
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrors.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"")+" "+(item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"")+" "+(item.obj2.suffix||"")) : "", param: item.explanation?.param || null });
        }
      }
    }

    // Export Preview PNG (isolated CLI session -> safe to zoom)
    let pcbPng = null;
    try {
      try { await eda.pcb_Document.zoomToBoardOutline(); await sleep(1500); } catch {}
      const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (img) pcbPng = { name: img.name || "preview.png", size: img.size, b64: await toB64(img) };
    } catch (e) {
      pcbPng = { error: String(e?.message || e) };
    }

    // Export Official Gerber + Drill ZIP
    let gerber = null;
    try {
      const g = await eda.pcb_ManufactureData.getGerberFile("Gerber_ADX_RefCARD_v1");
      if (g) gerber = { name: g.name, size: g.size, b64: await toB64(g) };
    } catch (e) {
      gerber = { error: String(e?.message || e) };
    }

    return { drcStrictPass, connErrors, nonConnErrors, pcbPng, gerber };
  `, {}, 180000);

  if (expRes.pcbPng?.b64) {
    fs.writeFileSync(PREVIEW_PNG, Buffer.from(expRes.pcbPng.b64, "base64"));
    console.log(`[4] Wrote preview PNG: ${PREVIEW_PNG} (${expRes.pcbPng.size} bytes)`);
  } else {
    console.log(`[4] Preview PNG warning:`, expRes.pcbPng);
  }

  let gerberSha = null;
  if (expRes.gerber?.b64) {
    const buf = Buffer.from(expRes.gerber.b64, "base64");
    fs.writeFileSync(GERBER_ZIP, buf);
    gerberSha = crypto.createHash("sha256").update(buf).digest("hex");
    console.log(`[4] Wrote Gerber ZIP: ${GERBER_ZIP} (${buf.length} bytes, sha256=${gerberSha.slice(0, 12)}...)`);
  } else {
    console.log(`[4] Gerber export warning:`, expRes.gerber);
  }

  const report = {
    verifiedAt: new Date().toISOString(),
    projectName: schRes.projectName,
    projectUuid: schRes.projectUuid,
    pcbUuid: schRes.pcbUuid,
    drcStrictPass: expRes.drcStrictPass,
    connErrorCount: expRes.connErrors.length,
    nonConnErrorCount: expRes.nonConnErrors.length,
    connErrors: expRes.connErrors,
    nonConnErrors: expRes.nonConnErrors,
    gerberSha256: gerberSha,
  };
  fs.writeFileSync(DRC_JSON, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log(`=== FINAL DRC: strictPass=${report.drcStrictPass}, conn=${report.connErrorCount}, nonConn=${report.nonConnErrorCount} ===`);
  if (report.nonConnErrorCount > 0) {
    console.log("Non-Conn DRC details:", JSON.stringify(report.nonConnErrors.slice(0, 15), null, 2));
  }
} finally {
  console.log(`[9] Closing & destroying isolated CLI session ${session}...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[9] Session closed cleanly.");
  } catch (e) {
    console.error("[9] Warning: session.close failed:", e.message);
  }
}
