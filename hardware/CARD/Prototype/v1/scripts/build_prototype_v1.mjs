#!/usr/bin/env node
/**
 * ADX Prototype CARD v1 (8858 Form Factor v0.2) EasyEDA Pro Builder
 *
 * Implements hardware/CARD/Prototype/v1/concept.md:
 *  - New EPRJ3 project: ADX_Prototype_CARD_v1 (never touches user GUI sessions)
 *  - Schematic: CN1001 = C221002 (Nextron Z-230011020209, addIntoBom=false) + ADX-BUS-SPEC-v5.0
 *  - PCB Outline: 88.0 x 58.0 mm with R=4.0 mm corner fillets (straight 80.0 x 50.0 mm)
 *  - 4x M3 NPTH (Phi 3.30 mm) + Phi 7.0 mm washer silkscreen circles (Top & Bottom)
 *  - 8x Locked Multi-Layer Prohibited Areas (8858 v0.2: COPPER_PROHIBIT on EDGE_T/B)
 *  - NO Smart Zone SMD pads — pure minimalist universal board!
 *  - Unified 2.54 mm grid (15 rows x 26 cols = 390 THT holes):
 *      r=14 (Y=38.46): Top 1x20P breakout (c=3..22) + 6 free holes
 *      r=6..13 (Y=18.14..35.92): 8x26 = 208 free universal holes
 *      r=5  (Y=15.60): Bottom 1x20P breakout (c=3..22) + 6 free holes (clears 14mm DB142R-5.08!)
 *      r=2..4 (Y=7.98..13.06): 3x26 = 78 free universal holes (terminal block body zone, 0 traces!)
 *      r=0..1 (Y=2.90, 5.44): 2x26 = 52 large I/O Edge holes (Phi 1.25 / 1.95 mm, 2.54/5.08mm compatible)
 *  - Zero-crossing planar fanout (CN1001 -> r=14, L1 odd / L2 even) + straight L2 inter-column channels (r=14 -> r=5)
 *  - Left & Right Top-Only 1.27 mm SMD wings (5 x 26 x 2 = 260 pads, 0.89 x 0.89 mm)
 *  - Official ADX PCB Typography Rules v1.0 (H1 2.70 / H2 2.00 / Body 1.50 / Caption 1.10 mm, min W=0.15)
 *  - Vendor-neutral FAB ID ZONE (14 x 3 mm blank on Bottom) + Left-wing memo box (PROJ/REV/DATE)
 */

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const SCRIPT_DIR = path.dirname(new URL(import.meta.url).pathname);
const V1_DIR = path.resolve(SCRIPT_DIR, "..");
const DATA_DIR = path.join(V1_DIR, "data");
const LOGO_DIR = path.join(DATA_DIR, "logos");
const REPO_ROOT = path.resolve(V1_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_JSON = path.join(DATA_DIR, "project_ref.json");
const FAB_ID_MODE = (process.env.FAB_ID_MODE || "neutral").toLowerCase(); // "neutral" | "jlcpcb" | "jlcpcb_text" | "pcbway"
const IS_VENDOR_EXPORT = FAB_ID_MODE !== "neutral";
const GERBER_BASENAME = FAB_ID_MODE === "jlcpcb"
  ? "Gerber_ADX_Prototype_CARD_v1_JLCPCB"
  : FAB_ID_MODE === "pcbway"
    ? "Gerber_ADX_Prototype_CARD_v1_PCBWay"
    : "Gerber_ADX_Prototype_CARD_v1";
const PREVIEW_TOP_PNG = path.join(DATA_DIR, IS_VENDOR_EXPORT ? `adx_prototype_card_v1_${FAB_ID_MODE}_preview.png` : "adx_prototype_card_v1_preview.png");
const GERBER_ZIP = path.join(DATA_DIR, `${GERBER_BASENAME}.zip`);
const DRC_JSON = path.join(DATA_DIR, IS_VENDOR_EXPORT ? `drc_report_${FAB_ID_MODE}.json` : "drc_report.json");
console.log(`[CFG] FAB_ID_MODE=${FAB_ID_MODE} -> ${path.basename(GERBER_ZIP)}`);

const LOGO_ADX_TOP_B64 = fs.readFileSync(path.join(LOGO_DIR, "adx_v5_3_bw.png")).toString("base64");
const LOGO_ARLE_BOT_B64 = fs.readFileSync(path.join(LOGO_DIR, "arle_new_bw_rot90.png")).toString("base64");

fs.mkdirSync(DATA_DIR, { recursive: true });

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(DATA_DIR, `.tmp_proto_v1_${Date.now()}_${Math.random().toString(36).slice(2, 6)}.js`);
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
  console.log("[1A] Creating/Opening project ADX_Prototype_CARD_v1...");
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
      let name = "ADX_Prototype_CARD_v1";
      let slug = "adx-prototype-card-v1";
      try {
        projectUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX Prototype CARD v1 (8858 v0.2, R4 fillet, Right-Angle C221002, pure universal + dual 1x20P rows)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      } catch {}
      if (!projectUuid) {
        const tag = Date.now().toString().slice(-4);
        name = "ADX_Prototype_CARD_v1_" + tag;
        slug = "adx-prototype-card-v1-" + tag;
        projectUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX Prototype CARD v1 (8858 v0.2)",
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
  // PHASE 1B: Build Schematic (CN1001 = C221002, addIntoBom = false)
  // =========================================================================
  console.log("[1B] Building schematic (CN1001 = C221002, ADX-BUS-SPEC-v5.0)...");
  const schRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const snap = (v) => Math.round(v * 100) / 100;
    const { pageUuid } = INPUT;

    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(1500);
    try { await eda.dmt_Schematic.modifySchematicPageName(pageUuid, "BUS_INTERFACE"); } catch {}
    await sleep(500);

    const oldWires = (await eda.sch_PrimitiveWire.getAll?.()) || [];
    if (oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires.map(w => w.getState_PrimitiveId()));
    const oldComps = (await eda.sch_PrimitiveComponent.getAll?.()) || [];
    const delCompIds = oldComps.filter(c => String(c.getState_ComponentType?.() || "").toLowerCase() !== "sheet").map(c => c.getState_PrimitiveId());
    if (delCompIds.length) await eda.sch_PrimitiveComponent.delete(delCompIds);
    await sleep(500);

    const dev = await eda.lib_Device.getByLcscIds("C221002");
    if (!dev?.uuid) throw new Error("Failed to fetch C221002");
    const refObj = { libraryType: "3", libraryUuid: dev.libraryUuid, uuid: dev.uuid };
    // Bare PCB target: addIntoBom = false, convertToPcb = true
    const comp = await eda.sch_PrimitiveComponent.create(refObj, 500, 400, undefined, 90, false, false, true);
    const pid = comp.getState_PrimitiveId();
    const op = comp.getState_OtherProperty?.() || {};
    await eda.sch_PrimitiveComponent.modify(pid, { designator: "CN1001", addIntoBom: false, otherProperty: op });
    await sleep(500);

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

    const leftPins = [], rightPins = [];
    for (let i = 1; i <= 20; i++) {
      const k = String(i);
      const pt = pins[k];
      if (!pt) throw new Error("Missing schematic pin " + k);
      (pt.x < avgX ? leftPins : rightPins).push({ k, pt, spec: PIN_NETS[k] });
    }
    leftPins.sort((a, b) => b.pt.y - a.pt.y);
    rightPins.sort((a, b) => b.pt.y - a.pt.y);

    const wireSide = async (list, isLeft) => {
      const dir = isLeft ? -1 : 1;
      const n = list.length;
      const midIdx = (n - 1) / 2;
      const midY = (list[0].pt.y + list[n - 1].pt.y) / 2;
      const PITCH = 30;
      for (let i = 0; i < n; i++) {
        const it = list[i];
        const ty = snap(midY + (midIdx - i) * PITCH);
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
        if (Math.abs(it.pt.y - tpt.y) < 0.01) {
          await eda.sch_PrimitiveWire.create([it.pt.x, it.pt.y, tpt.x, tpt.y]);
        } else {
          await eda.sch_PrimitiveWire.create([it.pt.x, it.pt.y, turnX, it.pt.y, turnX, tpt.y, tpt.x, tpt.y]);
        }
      }
    };
    await wireSide(leftPins, true);
    await wireSide(rightPins, false);

    await eda.sch_Document.save();
    await sleep(2000);
    const schDrcRaw = await eda.sch_Drc.check(true, false, true);
    return {
      pcbUuid: INPUT.pcbUuid,
      projectName: INPUT.projectName,
      projectUuid: INPUT.projectUuid,
      pinCount: Object.keys(pins).length,
      schDrcSummary: (schDrcRaw || []).map(c => ({
        name: c.name,
        count: (c.list || []).reduce((a, s) => a + (s.list || []).length, 0),
      })),
    };
  `, projRes, 90000);
  console.log(`[1B] Schematic done: pins=${schRes.pinCount}, DRC=${JSON.stringify(schRes.schDrcSummary)}`);

  // =========================================================================
  // PHASE 2: PCB Sync, R=4.0mm Outline, M3 NPTH, Prohibited Areas, CN1001 & DocumentLayer Guides
  // =========================================================================
  console.log("[2] Building PCB outline (R=4.0mm), M3 holes, 8 Prohibited Areas, CN1001, DocumentLayer...");
  const pcbMechRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { pcbUuid } = INPUT;

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Clear prior primitives (idempotent)
    for (const api of [
      eda.pcb_PrimitivePolyline,
      eda.pcb_PrimitiveRegion,
      eda.pcb_PrimitivePour,
      eda.pcb_PrimitiveFill,
      eda.pcb_PrimitiveString,
      eda.pcb_PrimitiveLine,
      eda.pcb_PrimitiveImage,
    ]) {
      const items = (await api?.getAll?.()) || [];
      if (items.length) {
        try { await api.delete(items.map(x => x.getState_PrimitiveId())); } catch {}
      }
    }
    const existingPads = (await eda.pcb_PrimitivePad.getAll?.()) || [];
    const customPadIds = existingPads
      .filter(p => {
        const num = String(p.getState_PadNumber?.() || "");
        return num.startsWith("MH") || num.startsWith("U_") || num.startsWith("IO_") || num.startsWith("TB") || num.startsWith("BB") || num.startsWith("S_");
      })
      .map(p => p.getState_PrimitiveId());
    if (customPadIds.length) await eda.pcb_PrimitivePad.delete(customPadIds);
    await sleep(400);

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

    // 1. Board Outline: 88.0 x 58.0 mm with R=4.0 mm corner fillets
    const W = 88.0, H = 58.0, R = 4.0, SEG = 20;
    const outlinePts = [];
    const corners = [
      { cx: W - R, cy: R,     a0: -Math.PI / 2, a1: 0 },
      { cx: W - R, cy: H - R, a0: 0,            a1: Math.PI / 2 },
      { cx: R,     cy: H - R, a0: Math.PI / 2,  a1: Math.PI },
      { cx: R,     cy: R,     a0: Math.PI,      a1: 1.5 * Math.PI },
    ];
    for (const c of corners) {
      for (let i = 0; i <= SEG; i++) {
        const a = c.a0 + (c.a1 - c.a0) * (i / SEG);
        outlinePts.push([c.cx + R * Math.cos(a), c.cy + R * Math.sin(a)]);
      }
    }
    outlinePts.push(outlinePts[0]);
    await eda.pcb_PrimitivePolyline.create("", 11, toPoly(outlinePts), 10, false);

    // 2. 4x M3 NPTH Mounting Holes (Phi 3.30 mm)
    const hd = snap(3.30 * MM);
    for (const mh of [
      { name: "MH1", x: 6.0,  y: 6.0 },
      { name: "MH2", x: 6.0,  y: 52.0 },
      { name: "MH3", x: 82.0, y: 6.0 },
      { name: "MH4", x: 82.0, y: 52.0 },
    ]) {
      const hObj = await eda.pcb_PrimitivePad.create(
        12, mh.name, snap(mh.x * MM), snap(mh.y * MM), 0, ["ELLIPSE", hd, hd], "", ["ROUND", hd], 0, 0, 0, false
      );
      const hid = hObj?.getState_PrimitiveId?.();
      if (hid) {
        try { await eda.pcb_PrimitivePad.modify(hid, { metallization: false, plated: false, primitiveLock: true }); } catch {}
      }
    }

    // 3. 8x Standard 8858 v0.2 Multi-Layer Prohibited Areas (locked)
    const ALL_PROHIBIT = [2, 5, 6, 7, 8];
    const COPPER_PROHIBIT = [5, 6, 7, 8];
    const mkCornerProhibit = (corner) => {
      const pts = [], N = 20, rOut = 4.0;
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
      } else {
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
    for (const sp of prohibitSpecs) {
      const rg = await eda.pcb_PrimitiveRegion.create(12, sp.poly, sp.rules, sp.name, 10);
      if (rg) try { await eda.pcb_PrimitiveRegion.modify(rg.getState_PrimitiveId(), { primitiveLock: true }); } catch {}
    }

    // 4. DocumentLayer (L13) non-Gerber designer guides (enclosure walls + terminal depths)
    const docLine = async (pts, wMm = 0.15) => {
      await eda.pcb_PrimitivePolyline.create("", 13, toPoly(pts), snap(wMm * MM), false);
    };
    const docTxt = async (x, y, text, hMm = 1.1) => {
      await eda.pcb_PrimitiveString.create(13, snap(x * MM), snap(y * MM), text, "default", snap(hMm * MM), snap(0.15 * MM), 5, 0, false, 0, false, false);
    };
    await docLine([[11.0, -1.0], [77.0, -1.0]], 0.15);
    await docTxt(44.0, -2.8, "ENCLOSURE INNER FRONT (Y=-1.0mm)", 1.1);
    await docLine([[11.0, 10.0], [77.0, 10.0]], 0.10);
    await docLine([[11.0, 14.0], [77.0, 14.0]], 0.12);
    await docTxt(44.0, 14.5, "TERM DEPTH REF: Y=10mm / Y=14mm (DB142R-5.08)", 1.0);
    await docLine([[0.0, 72.4], [88.0, 72.4]], 0.12);
    await docTxt(44.0, 74.0, "C221002 CLOSED LATCH TIP (Y=72.4mm)", 1.1);
    await docLine([[0.0, 85.0], [88.0, 85.0]], 0.15);
    await docTxt(44.0, 86.6, "PLC D=90mm INNER REAR WALL (Y=85.0mm)", 1.1);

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
      throw new Error("Pin 1 coord mismatch: " + JSON.stringify(padCheck["1"]));
    }
    await eda.pcb_Document.save();
    await sleep(600);
    return { padCheck };
  `, { pcbUuid: schRes.pcbUuid });

  console.log("[2] CN1001 Pin1:", JSON.stringify(pcbMechRes.padCheck["1"]), "Pin20:", JSON.stringify(pcbMechRes.padCheck["20"]));

  // =========================================================================
  // PHASE 3A: Unified 2.54mm THT Grid (390 holes: r=0..14 x c=0..25)
  // =========================================================================
  console.log("[3A] Creating 390 THT universal / breakout / I/O Edge pads...");
  const BUS_NETS = [
    "GND", "P01_AIN", "GND", "P02_EXTCLK", "GND",
    "P03_UART_DE", "P04_UART_TX", "P05_UART_RX", "P06_I2C_SCL", "P07_I2C_SDA",
    "GND", "P08_SPI_CS", "P09_SPI_MOSI", "P10_SPI_MISO", "P11_SPI_SCK",
    "GND", "VBUS", "VBUS", "VBUS", "VBUS",
  ];
  // Batch in 2 chunks (rows 0..7, then rows 8..14) for speed & safety
  for (const [rStart, rEnd] of [[0, 7], [8, 14]]) {
    const gr = mcpInvoke(session, `
      const MM = 1 / 0.0254;
      const snap = (v) => Math.round(v * 1000) / 1000;
      const { rStart, rEnd, busNets } = INPUT;
      let count = 0;

      const dStd = snap(0.91 * MM), pStd = snap(1.52 * MM);
      const dLg  = snap(1.25 * MM), pLg  = snap(1.95 * MM);

      for (let r = rStart; r <= rEnd; r++) {
        const y = 2.90 + r * 2.54;
        for (let c = 0; c < 26; c++) {
          const x = 12.25 + c * 2.54;
          const isIo = (r === 0 || r === 1);
          const isBrkTop = (r === 14 && c >= 3 && c <= 22);
          const isBrkBot = (r === 5  && c >= 3 && c <= 22);

          let net = "";
          let name = "U_" + r + "_" + c;
          let hole = dStd, pad = pStd;
          if (isIo) {
            name = "IO_" + r + "_" + c;
            hole = dLg; pad = pLg;
          } else if (isBrkTop) {
            const bi = c - 3;
            name = "TB" + String(bi + 1).padStart(2, "0");
            net = busNets[bi];
          } else if (isBrkBot) {
            const bi = c - 3;
            name = "BB" + String(bi + 1).padStart(2, "0");
            net = busNets[bi];
          }

          const pObj = await eda.pcb_PrimitivePad.create(
            12, name, snap(x * MM), snap(y * MM), 0,
            ["ELLIPSE", pad, pad], net, ["ROUND", hole], 0, 0, 0, true
          );
          if (pObj) {
            const pid = pObj.getState_PrimitiveId();
            try { await eda.pcb_PrimitivePad.modify(pid, { metallization: true, plated: true, primitiveLock: true }); } catch {}
          }
          count++;
        }
      }
      return { count };
    `, { rStart, rEnd, busNets: BUS_NETS }, 120000);
    console.log(`    Rows ${rStart}..${rEnd}: created ${gr.count} pads`);
  }

  // =========================================================================
  // PHASE 3B: Left & Right Top-Only 1.27mm SMD Wings (5 x 26 x 2 = 260 pads)
  // =========================================================================
  console.log("[3B] Creating 260 Top-Only 1.27 mm SMD wing pads...");
  const smdRes = mcpInvoke(session, `
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const pw = snap(0.89 * MM);
    // 5 cols x 1.27 = 5.08mm span inside 8.0mm wing (centered at X=7.0 and X=81.0 -> 1.02mm margin/side)
    // 26 rows x 1.27 = 31.75mm span inside 36.0mm wing (Y=11..47, centered at Y=29.0 -> Y=13.125..44.875)
    let count = 0;
    for (const [side, xCenter] of [["L", 7.0], ["R", 81.0]]) {
      const x0 = xCenter - 2 * 1.27;
      const y0 = 29.0 - 12.5 * 1.27;
      for (let c = 0; c < 5; c++) {
        for (let r = 0; r < 26; r++) {
          const x = x0 + c * 1.27;
          const y = y0 + r * 1.27;
          const pObj = await eda.pcb_PrimitivePad.create(
            1, "S_" + side + "_" + r + "_" + c, snap(x * MM), snap(y * MM), 0,
            ["RECT", pw, pw, 4], "", undefined, 0, 0, 0, true
          );
          if (pObj) {
            try { await eda.pcb_PrimitivePad.modify(pObj.getState_PrimitiveId(), { primitiveLock: true }); } catch {}
          }
          count++;
        }
      }
    }
    return { count };
  `, {}, 120000);
  console.log(`    Created ${smdRes.count} SMD pads`);

  // =========================================================================
  // PHASE 3C: Routing — Zero-Crossing Fanout (CN1001 -> r=14) + Straight L2 (r=14 -> r=5)
  // =========================================================================
  console.log("[3C] Routing CN1001 -> r=14 (zero-crossing L1/L2) + r=14 -> r=5 (straight L2 channels)...");
  const routeRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { busNets, padCheck } = INPUT;

    const addSegs = async (net, layer, ptsMm, wMm) => {
      const w = snap(wMm * MM);
      for (let i = 0; i < ptsMm.length - 1; i++) {
        const [x1, y1] = ptsMm[i];
        const [x2, y2] = ptsMm[i + 1];
        if (Math.hypot(x2 - x1, y2 - y1) < 0.005) continue;
        await eda.pcb_PrimitiveLine.create(net, layer, snap(x1 * MM), snap(y1 * MM), snap(x2 * MM), snap(y2 * MM), w, false);
      }
    };

    const yTop = 38.46; // r=14
    const yBot = 15.60; // r=5
    let trackCount = 0;

    // 1. Odd pins (1,3,5,7,9,11,13,15,17,19) -> Top Layer (L1) planar fanout
    //    Bottom row of CN1001 (Y=45.73) drops monotonically into r=14 (Y=38.46)!
    const oddTurnY = {
      1: 44.0, 3: 43.3, 5: 42.6, 7: 41.9, 9: 41.2,
      11: 41.2, 13: 41.2, 15: 41.9, 17: 42.6, 19: 43.3,
    };
    for (let pn = 1; pn <= 19; pn += 2) {
      const bi = pn - 1;
      const net = busNets[bi];
      const w = (net === "GND" || net === "VBUS") ? 0.35 : 0.25;
      const p = padCheck[String(pn)];
      const bx = 19.87 + bi * 2.54;
      const ty = oddTurnY[pn];
      await addSegs(net, 1, [[p.x, p.y], [p.x, ty], [bx, ty], [bx, yTop]], w);
      trackCount++;
    }

    // 2. Even pins (2,4,6,8,10,12,14,16,18,20) -> Bottom Layer (L2) planar fanout
    //    Escape cleanly downward through exact mid-channels (p.x +/- 1.27) between odd pads!
    const evenTurnY = {
      2: 44.0, 4: 43.3, 6: 42.6, 8: 41.9, 10: 41.2,
      12: 41.2, 14: 41.9, 16: 42.6, 18: 43.3, 20: 44.0,
    };
    for (let pn = 2; pn <= 20; pn += 2) {
      const bi = pn - 1;
      const net = busNets[bi];
      const w = (net === "GND" || net === "VBUS") ? 0.35 : 0.25;
      const p = padCheck[String(pn)];
      const bx = 19.87 + bi * 2.54;
      const chDir = (pn <= 10) ? -1 : 1;
      const chX = p.x + chDir * 1.27;
      const ty = evenTurnY[pn];
      // Step sideways slightly at Y=48.27 -> mid-channel -> drop past odd row -> horizontal fanout -> r=14!
      await addSegs(net, 2, [[p.x, p.y], [chX, p.y], [chX, ty], [bx, ty], [bx, yTop]], w);
      trackCount++;
    }

    // 3. Straight vertical traces r=14 (38.46) -> r=5 (15.60) on Bottom Layer (L2) inter-column channels!
    for (let bi = 0; bi < 20; bi++) {
      const net = busNets[bi];
      const w = (net === "GND" || net === "VBUS") ? 0.40 : 0.25;
      const bx = 19.87 + bi * 2.54;
      const chX = bx + 1.27; // dead-center between col (3+bi) and col (4+bi) -> >= 0.31mm clear!
      await addSegs(net, 2, [
        [bx, yTop],
        [bx, yTop - 0.85],
        [chX, yTop - 1.27],
        [chX, yBot + 1.27],
        [bx, yBot + 0.85],
        [bx, yBot],
      ], w);
      trackCount++;
    }

    // 4. Local CN1001 copper buses (ONLY inside CN1001 footprint — ZERO hidden pours in universal area!)
    //    4a. VBUS 2x2 solid bond (Pins 17-20: X=52.89..55.43, Y=45.73..48.27) on Top & Bottom
    await addSegs("VBUS", 1, [[52.89, 45.73], [55.43, 45.73], [55.43, 48.27], [52.89, 48.27], [52.89, 45.73]], 1.00);
    await addSegs("VBUS", 2, [[52.89, 45.73], [55.43, 45.73], [55.43, 48.27], [52.89, 48.27], [52.89, 45.73]], 1.00);
    //    4b. GND rail tie across Pins 1,3,5,11,16 right along Y=49.75 (Top L1) & direct short links!
    //        Actually Pin 16 is top row (50.35, 48.27); Pins 1,3,5,11 are bottom row -> join 1,3,5,11 at Y=45.73
    //        Wait: odd pins have signals in between (2,4,6..), so join 1-3-5 at Y=45.73, then route up left of Pin 1 -> Y=50.10 -> over to Pin 16 & down to Pin 11!
    await addSegs("GND", 1, [[32.57, 45.73], [35.11, 45.73], [37.65, 45.73]], 0.50);
    await addSegs("GND", 1, [[32.57, 45.73], [30.20, 45.73], [30.20, 50.10], [50.35, 50.10], [50.35, 48.27]], 0.50);
    await addSegs("GND", 1, [[45.27, 50.10], [45.27, 49.60], [44.00, 49.60], [44.00, 45.73], [45.27, 45.73]], 0.25);

    await eda.pcb_Document.save();
    await sleep(800);
    return { trackCount };
  `, { busNets: BUS_NETS, padCheck: pcbMechRes.padCheck }, 120000);
  console.log(`[3C] Routed ${routeRes.trackCount} breakout & vertical bus paths + local VBUS/GND ties.`);

  // =========================================================================
  // PHASE 4: Silkscreen (PCB Typography Rules v1.0, Phi 7mm Washers, Memo Box, FAB ID ZONE)
  // =========================================================================
  console.log("[4] Drawing silkscreen (Typography v1.0, 90-deg pinouts, washers, memo box, FAB ID ZONE)...");
  const silkRes = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;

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

    const TYPE = {
      H1:      { h: 2.70, wReg: 0.36, wBold: 0.45 },
      H2:      { h: 2.00, wReg: 0.26, wBold: 0.33 },
      BODY:    { h: 1.50, wReg: 0.20, wBold: 0.25 },
      CAPTION: { h: 1.10, wReg: 0.15, wBold: 0.15 },
    };
    const drawToken = async (layer, x, y, text, tokenName, bold = false, align = 5, rot = 0) => {
      const tk = TYPE[tokenName];
      const wMm = (bold && tokenName !== "CAPTION") ? tk.wBold : tk.wReg;
      await eda.pcb_PrimitiveString.create(
        layer, snap(x * MM), snap(y * MM), text, "default",
        snap(tk.h * MM), snap(wMm * MM), align, rot, false, 0, false, false
      );
    };

    // 1. M3 Washer Circles (Phi 7.0 mm) Top & Bottom
    for (const [cx, cy] of [[6, 6], [6, 52], [82, 6], [82, 52]]) {
      await drawLine(3, mkCirclePts(cx, cy, 3.50, 32), 0.15);
      await drawLine(4, mkCirclePts(cx, cy, 3.50, 32), 0.15);
    }

    // Helper: decode base64 PNG -> Blob -> EasyEDA silkscreen vector image polygon
    const b64ToBlob = (b64) => {
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return new Blob([bytes], { type: "image/png" });
    };
    const placeLogo = async (b64, layer, cxMm, cyMm, wMm, hMm) => {
      const blob = b64ToBlob(b64);
      const poly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(
        blob, wMm * MM, hMm * MM, 0.5, 0.3, 0, 0, true, false
      );
      // On Top (L3), anchor is top-left (cx - w/2, cy + h/2) extending +X / -Y.
      // On Bottom (L4), EasyEDA mirrors around anchor X -> anchor is top-right (cx + w/2, cy + h/2) extending -X / -Y!
      const xAnchor = (layer === 4) ? (cxMm + wMm / 2) : (cxMm - wMm / 2);
      await eda.pcb_PrimitiveImage.create(
        xAnchor * MM, (cyMm + hMm / 2) * MM, poly, layer, wMm * MM, hMm * MM, 0, false, false
      );
    };

    // 2. Top Silkscreen Flanks — STRICTLY inside X=11.0..21.52 (left) and X=66.48..77.0 (right), ZERO CN1001 overlap!
    //    Left flank (center X=16.25): Updated ADX logo (adx_v5_logo_3.png) + PROTO v1 + 8858 v0.2
    await placeLogo(INPUT.logoAdxTop, 3, 16.25, 51.3, 9.0, 9.0 * 188 / 452);
    await drawToken(3, 16.25, 47.6, "PROTO v1",  "CAPTION", false, 5, 0);
    await drawToken(3, 16.25, 45.4, "8858 v0.2", "CAPTION", false, 5, 0);
    //    Right flank (center X=71.75): BUS / v5.0 / IO:3.3V / 4.5-5.5V
    await drawToken(3, 71.75, 53.0, "BUS",      "BODY",    true,  5, 0);
    await drawToken(3, 71.75, 50.5, "v5.0",     "BODY",    true,  5, 0);
    await drawToken(3, 71.75, 47.8, "IO:3.3V",  "CAPTION", false, 5, 0);
    await drawToken(3, 71.75, 45.4, "4.5-5.5V", "CAPTION", false, 5, 0);

    // 3. Top Breakout Row r=14 (Y=38.46) 90-deg Vertical 1:1 Pinout Labels (in Y=39.6..44.1 band!)
    const shortNames = [
      "G", "P1", "G", "P2", "G", "P3", "P4", "P5", "P6", "P7",
      "G", "P8", "P9", "P10", "P11", "G", "5V", "5V", "5V", "5V",
    ];
    // Clean box around r=14 breakout row (Y +/- 1.15mm -> clear of Phi 1.62mm mask openings!)
    await drawLine(3, [[18.7, 37.31], [69.3, 37.31], [69.3, 39.61], [18.7, 39.61], [18.7, 37.31]], 0.15);
    await drawToken(3, 17.5, 41.35, "1^", "BODY", true, 5, 0);
    for (let i = 0; i < 20; i++) {
      const px = 19.87 + i * 2.54;
      await drawToken(3, px, 41.35, shortNames[i], "BODY", i >= 16, 5, 90);
    }

    // 4. Lower Breakout Row r=5 (Y=15.60) Frame + subtle end cues (never hidden by 14mm terminal block!)
    await drawLine(3, [[18.7, 14.45], [69.3, 14.45], [69.3, 16.75], [18.7, 16.75], [18.7, 14.45]], 0.15);
    await drawToken(3, 17.5, 15.60, "G",  "CAPTION", false, 5, 0);
    await drawToken(3, 70.6, 15.60, "5V", "CAPTION", false, 5, 0);

    // 5. SMD Wing Labels (Top)
    await drawToken(3, 7.0,  46.0, "1.27", "CAPTION", false, 5, 0);
    await drawToken(3, 81.0, 46.0, "1.27", "CAPTION", false, 5, 0);

    // 6. Odd Column Numbers below r=0 (5.08mm pitch helper marks)
    for (let c = 0; c < 26; c += 2) {
      const x = 12.25 + c * 2.54;
      await drawToken(3, x, 1.35, String(c + 1), "CAPTION", false, 5, 0);
      await drawToken(4, x, 1.35, String(c + 1), "CAPTION", false, 5, 0);
    }

    // 7. Bottom Silkscreen: Unbroken r=14 frame, end-brackets for r=5 (no horizontal bar through staggered labels!)
    await drawLine(4, [[18.7, 37.31], [69.3, 37.31], [69.3, 39.61], [18.7, 39.61], [18.7, 37.31]], 0.15);
    await drawLine(4, [[19.5, 14.60], [18.7, 14.60], [18.7, 16.60], [19.5, 16.60]], 0.15);
    await drawLine(4, [[68.5, 14.60], [69.3, 14.60], [69.3, 16.60], [68.5, 16.60]], 0.15);
    for (let i = 0; i < 20; i++) {
      const px = 19.87 + i * 2.54;
      // r=14: wide open pad-free strip above row (Y=41.35)
      await drawToken(4, px, 41.35, shortNames[i], "BODY", i >= 16, 5, 90);
      // r=5: staggered 0-deg CAPTION in the pad-free horizontal alleys Y=14.33 (even) & Y=16.87 (odd) -> 5.08mm pitch!
      const ry = (i % 2 === 0) ? 14.33 : 16.87;
      await drawToken(4, px, ry, shortNames[i], "CAPTION", false, 5, 0);
      // Cut-to-isolate tick on inter-column channel just below r=14 (Y=36.55..37.05)
      const cx = px + 1.27;
      await drawLine(4, [[cx - 0.35, 36.55], [cx + 0.35, 37.05]], 0.15);
    }

    // Left-wing flat rear surface (X_cad=3..11): PROJ / REV / DATE memo box + full 14x3.5mm FAB ID ZONE
    await drawLine(4, [[3.5, 26.8], [10.5, 26.8], [10.5, 46.0], [3.5, 46.0], [3.5, 26.8]], 0.20);
    await drawLine(4, [[5.8, 26.8], [5.8, 46.0]], 0.15);
    await drawLine(4, [[8.1, 26.8], [8.1, 46.0]], 0.15);
    await drawToken(4, 4.7, 44.2, "PROJ", "CAPTION", false, 5, 90);
    await drawToken(4, 7.0, 44.2, "REV",  "CAPTION", false, 5, 90);
    await drawToken(4, 9.3, 44.2, "DATE", "CAPTION", false, 5, 90);

    // Vendor-neutral FAB ID ZONE (left-wing bottom, X_cad=4.5..9.5, Y=18.0..23.0; 7.0mm clear below for serial text!)
    // - "neutral"     : completely blank (vendor-neutral canonical Gerber; no stray block on other fabs)
    // - "jlcpcb"      : EXACT 5.000 x 5.000 mm solid filled square on Bottom Silkscreen for Mark on PCB -> Specify Position
    // - "jlcpcb_text" : legacy "JLCJLCJLCJLC" text inside 3.5x14.0mm frame (for Remove Order Number -> Specify a location)
    // - "pcbway"      : legacy "WayWayWay" text inside 3.5x14.0mm frame
    if (INPUT.fabIdMode === "jlcpcb") {
      // Exact 5.000 x 5.000 mm solid square via 0.25mm round-cap horizontal strokes + crisp corner border:
      // Centerline X=4.625..9.375 (+0.125 cap each end = 4.500..9.500), Y=18.125..22.875 (= 18.000..23.000)
      const wFill = 0.25, rCap = wFill / 2;
      const x1 = 4.5 + rCap, x2 = 9.5 - rCap;
      const y1 = 18.0 + rCap, y2 = 23.0 - rCap;
      for (let k = 0; k < 20; k++) {
        const y = y1 + k * wFill;
        await drawLine(4, [[x1, y], [x2, y]], wFill);
      }
      // Also vertical edge bars for perfectly square corners
      await drawLine(4, [[x1, y1], [x1, y2]], wFill);
      await drawLine(4, [[x2, y1], [x2, y2]], wFill);
    } else if (INPUT.fabIdMode === "jlcpcb_text") {
      await drawLine(4, [[5.25, 11.5], [8.75, 11.5], [8.75, 25.5], [5.25, 25.5], [5.25, 11.5]], 0.15);
      await drawToken(4, 7.0, 18.5, "JLCJLCJLCJLC", "CAPTION", false, 5, 90);
    } else if (INPUT.fabIdMode === "pcbway") {
      await drawLine(4, [[5.25, 11.5], [8.75, 11.5], [8.75, 25.5], [5.25, 25.5], [5.25, 11.5]], 0.15);
      await drawToken(4, 7.0, 18.5, "WayWayWay", "CAPTION", false, 5, 90);
    } else {
      // neutral: clean open 5x5mm reservation outline omitted on silkscreen (DocumentLayer only) to avoid blank-box confusion
      await drawLine(13, [[4.5, 18.0], [9.5, 18.0], [9.5, 23.0], [4.5, 23.0], [4.5, 18.0]], 0.12);
    }

    // Right-wing flat rear surface (X_cad=77..85 -> center 81.0): Minimal nameplate (Plan B)
    //   Upper: 2-line CAPTION spec plate | Lower: restrained ARLE logo (3.0 x 6.95 mm, rotated 90 deg)
    await drawToken(4, 79.6, 33.8, "PROTO v1 / 8858 v0.2", "CAPTION", false, 5, 90);
    await drawToken(4, 82.2, 33.8, "arle.cc / CC-BY-4.0",  "CAPTION", false, 5, 90);
    await placeLogo(INPUT.logoArleBot, 4, 81.0, 16.5, 3.0, 3.0 * 2624 / 1132);

    // 8. Position CN1001 Designator cleanly above ADX logo on Left flank (X=16.25, Y=55.2)
    await eda.pcb_Document.save();
    await sleep(500);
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
          body.x = snap(13.3 * MM);
          body.y = snap(54.8 * MM);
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
      await sleep(700);
    }

    await eda.pcb_Document.save();
    await sleep(1000);
    return { cnDesUpdated };
  `, {
    logoAdxTop: LOGO_ADX_TOP_B64,
    logoArleBot: LOGO_ARLE_BOT_B64,
    fabIdMode: FAB_ID_MODE,
  }, 120000);
  console.log("[4] Silkscreen done:", JSON.stringify(silkRes));

  // =========================================================================
  // PHASE 5: Strict PCB DRC + Preview PNG + Gerber ZIP
  // =========================================================================
  console.log("[5] Running strict PCB DRC & exporting Preview PNG + Gerber ZIP...");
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

    let pcbPng = null;
    try {
      try { await eda.pcb_Document.zoomToBoardOutline(); await sleep(1500); } catch {}
      const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (img) pcbPng = { name: img.name || "preview.png", size: img.size, b64: await toB64(img) };
    } catch (e) { pcbPng = { error: String(e?.message || e) }; }

    let gerber = null;
    try {
      const g = await eda.pcb_ManufactureData.getGerberFile(INPUT.gerberBasename);
      if (g) gerber = { name: g.name, size: g.size, b64: await toB64(g) };
    } catch (e) { gerber = { error: String(e?.message || e) }; }

    return { drcStrictPass, connErrors, nonConnErrors, pcbPng, gerber };
  `, { gerberBasename: GERBER_BASENAME }, 180000);

  if (expRes.pcbPng?.b64) {
    fs.writeFileSync(PREVIEW_TOP_PNG, Buffer.from(expRes.pcbPng.b64, "base64"));
    console.log(`[5] Wrote preview PNG: ${PREVIEW_TOP_PNG} (${expRes.pcbPng.size} bytes)`);
  }
  let gerberSha = null;
  if (expRes.gerber?.b64) {
    const buf = Buffer.from(expRes.gerber.b64, "base64");
    fs.writeFileSync(GERBER_ZIP, buf);
    gerberSha = crypto.createHash("sha256").update(buf).digest("hex");
    console.log(`[5] Wrote Gerber ZIP: ${GERBER_ZIP} (${buf.length} bytes, sha256=${gerberSha.slice(0, 12)}...)`);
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
  if (report.connErrorCount > 0) {
    console.log("Conn errors:", JSON.stringify(report.connErrors.slice(0, 10), null, 2));
  }
  if (report.nonConnErrorCount > 0) {
    console.log("Non-Conn errors:", JSON.stringify(report.nonConnErrors.slice(0, 15), null, 2));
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
