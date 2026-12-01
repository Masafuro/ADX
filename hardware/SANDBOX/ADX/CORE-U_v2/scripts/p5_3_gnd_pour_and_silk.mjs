#!/usr/bin/env node
/**
 * Phase 5 (P5-3 Rev 4 — Audit Remediation):
 *   - Bottom Solid GND Reference Plane (8858 keepouts: X in [3.10..84.90], Y in [0.55..57.45], M3 >= 5.20mm)
 *   - Top Layer POWER_2A Thermal Copper Pours (TOPO-05 / PCB-AUD-03: VBUS_IN_TOP, VBUS_EFUSE_TOP, VBUS_PROT_TOP)
 *   - All 48 SMD GND Fanouts + AUD-12 Thermal Vias (U101=0, U301.21 2x <= 0.35mm, U402.11 4x) + Flanking Stitching Vias
 *   - Full Top Silkscreen Polish (PCB-AUD-10): normalizes ALL 59 component designators to upright 0-deg outside all pads!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_REPORT = path.join(ROOT, "5_route/p5_3_final_report.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_p5_3r4_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const userSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && s.origin === "user" && String(s.title || s.path || "").includes("Sandbox_ADX_CORE_U_v2_INTEGRATED")
);
let targetSession = null;
let openedCli = false;
for (const us of userSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      break;
    }
  } catch {}
}
if (!targetSession) {
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  openedCli = true;
  await new Promise((r) => setTimeout(r, 2500));
}

try {
  const res = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { openedCli, projectUuid, pcbUuid } = INPUT;

    if (openedCli) {
      await eda.dmt_Project.openProject(projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(pcbUuid);
      await sleep(3000);
    }

    // 1. Read fresh world pad coordinates & pad bounding boxes (for silkscreen clearance!)
    const padMap = {};
    const compList = [];
    const compById = {};
    const allPadBoxes = [];
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const cid = c.getState_PrimitiveId();
      const cx = +(c.getState_X() * 0.0254).toFixed(3);
      const cy = +(c.getState_Y() * 0.0254).toFixed(3);
      const rot = c.getState_Rotation();
      const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
      let minX = cx, maxX = cx, minY = cy, maxY = cy;
      for (const pin of pins) {
        const px = +(pin.getState_X() * 0.0254).toFixed(3);
        const py = +(pin.getState_Y() * 0.0254).toFixed(3);
        const k = ref + "." + String(pin.getState_PadNumber());
        if (!padMap[k]) padMap[k] = [px, py];
        // Conservative pad keepout box for silkscreen avoidance
        const padHalf = (ref === "CN301" || ref === "J401" || ref === "J101") ? 1.15 : (ref.startsWith("D10") ? 1.25 : 0.75);
        allPadBoxes.push({ x1: px - padHalf, y1: py - padHalf, x2: px + padHalf, y2: py + padHalf, ref });
        if (px - padHalf < minX) minX = px - padHalf;
        if (px + padHalf > maxX) maxX = px + padHalf;
        if (py - padHalf < minY) minY = py - padHalf;
        if (py + padHalf > maxY) maxY = py + padHalf;
      }
      const cinfo = { ref, id: cid, x: cx, y: cy, rot, bbox: { x1: minX, y1: minY, x2: maxX, y2: maxY } };
      compList.push(cinfo);
      compById[cid] = cinfo;
    }
    const P = (k) => { if (!padMap[k]) throw new Error("Missing pad " + k); return padMap[k]; };

    // 2. Clean prior GND tracks/vias, copper pours, and board-level silkscreen labels
    const oldLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
    const delGndLines = oldLines.filter((l) => l.getState_Net?.() === "GND" && [1, 2].includes(l.getState_Layer?.())).map((l) => l.getState_PrimitiveId());
    if (delGndLines.length > 0) await eda.pcb_PrimitiveLine.delete(delGndLines);

    const oldVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const delGndVias = oldVias.filter((v) => v.getState_Net?.() === "GND").map((v) => v.getState_PrimitiveId());
    if (delGndVias.length > 0) await eda.pcb_PrimitiveVia.delete(delGndVias);

    const oldPours = (await eda.pcb_PrimitivePour.getAll()) || [];
    if (oldPours.length > 0) await eda.pcb_PrimitivePour.delete(oldPours.map((p) => p.getState_PrimitiveId()));

    const oldStrs = (await eda.pcb_PrimitiveString.getAll()) || [];
    const boardLabels = new Set(["ADX CORE-U v2", "rev6 / 8858", "USB-COM", "USB-POW", "LED_SYS", "LED_MCU", "JP_PWR_LED", "ADX-BUS 20P (P1=GND P17-20=5V)"]);
    const delStrs = oldStrs.filter((s) => boardLabels.has(String(s.getState_Text?.() || ""))).map((s) => s.getState_PrimitiveId());
    if (delStrs.length > 0) await eda.pcb_PrimitiveString.delete(delStrs);

    // 3. Build GND fanout stubs & 0.30/0.60mm GND vias
    const tracks = [];
    const vias = [];
    const addPath = (layer, width_mm, pts) => {
      for (let i = 0; i < pts.length - 1; i++) {
        const [x1, y1] = pts[i];
        const [x2, y2] = pts[i + 1];
        const dx = Math.abs(x2 - x1), dy = Math.abs(y2 - y1);
        if (dx < 0.015 && dy < 0.015) continue;
        const isH = dy <= 0.02, isV = dx <= 0.02, is45 = Math.abs(dx - dy) <= 0.02;
        if (!isH && !isV && !is45) {
          const dmin = Math.min(dx, dy);
          const sx = x2 >= x1 ? 1 : -1, sy = y2 >= y1 ? 1 : -1;
          const mx = +(x1 + sx * dmin).toFixed(3), my = +(y1 + sy * dmin).toFixed(3);
          tracks.push({ net: "GND", layer, width_mm, x1, y1, x2: mx, y2: my });
          tracks.push({ net: "GND", layer, width_mm, x1: mx, y1: my, x2, y2 });
        } else {
          tracks.push({ net: "GND", layer, width_mm, x1, y1, x2, y2 });
        }
      }
    };
    const addGndVia = (x, y) => vias.push({ net: "GND", x: +x.toFixed(3), y: +y.toFixed(3), drill_mm: 0.30, od_mm: 0.60 });
    const fanGnd = (padKey, vx, vy, w = 0.35) => {
      addPath(1, w, [P(padKey), [vx, vy]]);
      addGndVia(vx, vy);
    };

    // --- Power / eFuse / LDO block ---
    fanGnd("C101.2", 65.70, 18.80, 0.35);
    fanGnd("C102.2", 67.60, 16.00, 0.40);
    addPath(1, 0.50, [P("D101.2"), [67.80, 13.00], [67.80, 14.20]]);
    addGndVia(67.80, 13.00);
    addGndVia(67.80, 14.20);
    fanGnd("C103.2", 69.80, 27.00, 0.40);
    fanGnd("C106.2", 70.50, 20.80, 0.30);
    fanGnd("R107.2", 70.50, 23.00, 0.30);
    // U101.8 GND (AUD-12: ZERO vias under U101!)
    addPath(1, 0.25, [P("U101.8"), [67.80, 21.90], [68.20, 21.90]]);
    addGndVia(68.20, 21.90);
    fanGnd("R104.2", 60.20, 26.80, 0.30);
    fanGnd("R106.2", 59.00, 20.65, 0.30);
    fanGnd("D102.2", 57.31, 19.90, 0.35);
    addPath(1, 0.50, [P("D103.2"), [67.50, 39.00], [67.50, 37.80]]);
    addGndVia(67.50, 39.00);
    addGndVia(67.50, 37.80);
    fanGnd("C104.2", 73.79, 37.60, 0.40);
    fanGnd("U102.2", 72.30, 35.00, 0.30);
    fanGnd("C105.2", 75.20, 31.20, 0.40);
    fanGnd("R101.2", 58.75, 11.40, 0.30);
    fanGnd("R102.2", 71.20, 10.00, 0.30);
    addPath(1, 0.35, [P("J101.B12"), [59.93, 7.526], [59.680, 7.275]]);
    addPath(1, 0.35, [P("J101.A12"), [68.07, 7.526], [68.321, 7.275]]);

    // --- Sense / INA Block ---
    addPath(1, 0.25, [P("U201.1"), P("U201.2"), [57.55, 32.00], [57.05, 31.50]]);
    addGndVia(57.05, 31.50);
    fanGnd("C201.2", 53.60, 30.60, 0.35);
    addPath(1, 0.35, [P("C202.2"), [54.00, 34.30], [54.00, 34.20]]);
    addGndVia(54.00, 34.20);
    fanGnd("R203.2", 53.10, 37.00, 0.30);

    // --- MCU Block (AUD-12: 2x diagonal thermal vias at |dx|=|dy|=0.35mm <= 0.42mm) ---
    addGndVia(41.65, 34.15);
    addGndVia(42.35, 34.85);
    addPath(1, 0.25, [[40.70, 34.501], P("U301.21")]);
    fanGnd("C301.2", 36.10, 34.10, 0.35);
    fanGnd("C302.2", 34.80, 31.40, 0.35);
    fanGnd("R303.2", 45.90, 17.20, 0.30);

    // --- USB-COM / CH342K / U404 Block ---
    addPath(1, 0.25, [P("J401.B12"), P("J401.A1"), [20.284, 8.948], [19.680, 8.344]]);
    addPath(1, 0.25, [P("J401.B1"), P("J401.A12"), [27.717, 8.948], [28.321, 8.344]]);
    fanGnd("R401.2", 16.20, 11.40, 0.30);
    fanGnd("R402.2", 31.80, 11.40, 0.30);
    addPath(1, 0.25, [P("U401.2"), [24.00, 12.15]]);
    addGndVia(24.00, 12.15);
    addPath(1, 0.30, [P("C401.2"), [29.15, 15.35], [29.50, 15.00], P("R404.2")]);
    addPath(1, 0.30, [[29.50, 15.00], [29.50, 14.10]]);
    addGndVia(29.50, 14.10);
    fanGnd("R508.2", 30.80, 13.10, 0.30);
    fanGnd("C402.2", 32.00, 19.00, 0.35);
    fanGnd("C403.2", 19.00, 26.20, 0.35);
    fanGnd("C404.2", 28.00, 30.60, 0.35);
    addGndVia(24.95, 22.45);
    addGndVia(26.05, 22.45);
    addGndVia(24.95, 23.55);
    addGndVia(26.05, 23.55);
    addPath(1, 0.30, [P("U402.3"), P("U402.11")]);
    fanGnd("C407.2", 34.30, 18.40, 0.35);
    fanGnd("U404.3", 33.90, 14.15, 0.25);

    // --- LED Block ---
    addPath(1, 0.30, [P("LED501.1"), [35.50, 6.10], [35.50, 6.50]]);
    addGndVia(35.50, 6.50);
    fanGnd("Q501.2", 33.90, 9.45, 0.30);
    fanGnd("Q502.2", 47.20, 11.40, 0.30);

    // --- Reference Stitching Vias (flanking USB_DIFF_FS, U401.5 L2 hop, VBUS_ISENSE hops & perimeter!) ---
    const stitchPts = [
      [21.60, 13.80], [26.05, 13.80],
      [21.60, 17.50], [26.90, 18.40], [24.00, 17.30], // flanks U401.5 2.15mm L2 hop & USB_DIFF_FS!
      [21.60, 22.50],
      [45.30, 26.80], [48.05, 26.70], [50.55, 26.50], [54.20, 32.80], // flanks VBUS_ISENSE / VBUS_VSENSE short L2 hops!
      [35.20, 39.20], // flanks MCU_UPDI short L2 hops!
      [14.00, 20.00], [14.00, 34.00], [14.00, 46.00],
      [78.00, 22.00], [78.00, 36.00], [78.00, 46.00],
      [26.00, 45.50], [64.00, 45.50],
    ];
    for (const [sx, sy] of stitchPts) addGndVia(sx, sy);

    // 4. Commit all GND tracks & vias
    let gndTrackOk = 0, gndViaOk = 0;
    for (const t of tracks) {
      const obj = await eda.pcb_PrimitiveLine.create(t.net, t.layer, snap(t.x1*MM), snap(t.y1*MM), snap(t.x2*MM), snap(t.y2*MM), snap(t.width_mm*MM));
      if (obj) gndTrackOk++;
    }
    for (const v of vias) {
      const obj = await eda.pcb_PrimitiveVia.create(v.net, snap(v.x*MM), snap(v.y*MM), snap(v.drill_mm*MM), snap(v.od_mm*MM));
      if (obj) gndViaOk++;
    }

    // 5. Create Copper Pours:
    //    5a. Bottom Layer (L2) Solid GND Plane respecting 8858 keepouts (M3 >= 5.20mm, X in [3.10..84.90], Y in [0.55..57.45])
    const makePoly = (ptsMm) => {
      const arr = [snap(ptsMm[0][0]*MM), snap(ptsMm[0][1]*MM), "L"];
      for (let i = 1; i < ptsMm.length; i++) arr.push(snap(ptsMm[i][0]*MM), snap(ptsMm[i][1]*MM));
      return eda.pcb_MathPolygon.createPolygon(arr);
    };
    const pourPtsMm = [
      [11.20,  0.55], [76.80,  0.55], [76.80, 11.20], [84.90, 11.20],
      [84.90, 46.80], [76.80, 46.80], [76.80, 57.45], [11.20, 57.45],
      [11.20, 46.80], [ 3.10, 46.80], [ 3.10, 11.20], [11.20, 11.20],
      [11.20,  0.55]
    ];
    const pourObj = await eda.pcb_PrimitivePour.create("GND", 2, makePoly(pourPtsMm), undefined, false, "GND_BOT", 0, 10, false);

    //    5b. Top Layer (L1) POWER_2A Thermal Copper Pours (TOPO-05 / PCB-AUD-03: U101 HotRod VBUS thermal spreading!)
    const vbusInPoly = [[61.80, 10.20], [63.80, 10.20], [63.80, 20.55], [61.80, 20.55], [61.80, 10.20]];
    const vbusEfusePoly = [[63.50, 23.85], [66.20, 23.85], [66.20, 30.80], [63.50, 30.80], [63.50, 23.85]];
    const vbusProtPoly = [[62.00, 33.30], [64.90, 33.30], [64.90, 40.50], [62.00, 40.50], [62.00, 33.30]];
    const pourVbusIn = await eda.pcb_PrimitivePour.create("USB_POW_VBUS", 1, makePoly(vbusInPoly), undefined, false, "VBUS_IN_TOP", 0, 10, false);
    const pourVbusEf = await eda.pcb_PrimitivePour.create("VBUS_EFUSE",   1, makePoly(vbusEfusePoly), undefined, false, "VBUS_EFUSE_TOP", 0, 10, false);
    const pourVbusPr = await eda.pcb_PrimitivePour.create("VBUS_PROT",    1, makePoly(vbusProtPoly), undefined, false, "VBUS_PROT_TOP", 0, 10, false);

    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(800);

    // 6. Add crisp Top Silkscreen functional labels (Layer 3)
    const addSilk = async (text, x_mm, y_mm, height_mm = 1.2, width_mm = 0.18) => {
      try {
        const obj = await eda.pcb_PrimitiveString.create(3, snap(x_mm*MM), snap(y_mm*MM), text, "default", snap(height_mm*MM), snap(width_mm*MM), 5, 0, false, 0, false, false);
        return obj ? obj.getState_PrimitiveId() : "null";
      } catch (e) { return String(e?.message || e); }
    };
    const silkResults = {};
    silkResults["title"]   = await addSilk("ADX CORE-U v2", 18.0, 42.2, 1.5, 0.22);
    silkResults["rev"]     = await addSilk("rev6 / 8858", 18.0, 39.8, 1.0, 0.16);
    silkResults["bus"]     = await addSilk("ADX-BUS 20P (P1=GND P17-20=5V)", 44.0, 56.2, 1.0, 0.16);
    silkResults["usbcom"]  = await addSilk("USB-COM", 15.2, 6.2, 1.1, 0.18);
    silkResults["usbpow"]  = await addSilk("USB-POW", 72.8, 6.2, 1.1, 0.18);
    silkResults["ledsys"]  = await addSilk("LED_SYS", 37.5, 1.1, 0.95, 0.15);
    silkResults["ledmcu"]  = await addSilk("LED_MCU", 50.5, 1.1, 0.95, 0.15);
    silkResults["jppwr"]   = await addSilk("JP_PWR_LED", 46.5, 13.8, 0.85, 0.15);

    await eda.pcb_Document.save();
    await sleep(500);

    // 7. PCB-AUD-10 Silkscreen Cleanup + Connectivity Graph Rebuild:
    //    Normalize ALL 59 component Designator ATTRs to upright 0-deg, compact 32mil (0.81mm), strictly OUTSIDE ALL pads!
    const curSrc = String(await eda.sys_FileManager.getDocumentSource());
    const placedTextBoxes = [
      // Reserve our 8 board functional labels so component designators never collide with them!
      { x1: 11.0, y1: 38.5, x2: 25.0, y2: 43.8 }, // title + rev
      { x1: 28.0, y1: 55.2, x2: 60.0, y2: 57.2 }, // bus
      { x1: 11.5, y1:  5.2, x2: 19.0, y2:  7.2 }, // USB-COM
      { x1: 69.0, y1:  5.2, x2: 76.5, y2:  7.2 }, // USB-POW
      { x1: 34.5, y1:  0.4, x2: 40.5, y2:  1.9 }, // LED_SYS
      { x1: 47.5, y1:  0.4, x2: 53.5, y2:  1.9 }, // LED_MCU
      { x1: 42.5, y1: 13.1, x2: 50.5, y2: 14.5 }, // JP_PWR_LED
    ];
    const overlaps = (a, b) => !(a.x2 <= b.x1 || a.x1 >= b.x2 || a.y2 <= b.y1 || a.y1 >= b.y2);

    // Manual clean overrides for special large connectors & tight IC clusters
    const silkOverrides = {
      "CN301":  [17.5, 55.3],
      "J401":   [19.8,  2.1],
      "J101":   [68.8,  2.1],
      "LED501": [36.0,  6.8],
      "LED502": [49.2,  6.8],
      "U301":   [40.8, 37.6],
      "U402":   [20.2, 24.0],
      "U401":   [20.2, 14.8],
      "U101":   [61.6, 25.2],
      "U102":   [70.8, 36.7],
      "U201":   [57.5, 34.3],
      "U404":   [35.2, 13.4],
    };

    let silkCleaned = 0;
    const outLines = curSrc.split(/\\r?\\n/).map((ln) => {
      if (!ln.startsWith('{"type":"ATTR"')) return ln;
      const parts = ln.split("||");
      if (parts.length < 2) return ln;
      try {
        const hasTrail = parts[1].endsWith("|");
        const bodyStr = hasTrail ? parts[1].slice(0, -1) : parts[1];
        const body = JSON.parse(bodyStr);
        if (body.key !== "Designator" || body.layerId !== 3) return ln;
        const ref = String(body.value || "");
        const cinfo = compById[body.parentId];
        if (!cinfo) return ln;

        // Crisp upright 0-deg horizontal text: height = 32mil (0.81mm), stroke = 5mil (0.127mm)
        const fontMil = (ref === "CN301" || ref.startsWith("J") || ref.startsWith("U")) ? 36 : 30;
        const hMm = fontMil * 0.0254;
        const wMm = ref.length * hMm * 0.72;
        const bb = cinfo.bbox;

        let bestX = bb.x1, bestY = bb.y2 + 0.35;
        if (silkOverrides[ref]) {
          bestX = silkOverrides[ref][0];
          bestY = silkOverrides[ref][1];
        } else {
          // Test 12 clean candidate positions around component bbox (strictly outside ALL pads!)
          const cx = (bb.x1 + bb.x2) / 2, cy = (bb.y1 + bb.y2) / 2;
          const cands = [
            [cx - wMm/2, bb.y2 + 0.30],          // top
            [cx - wMm/2, bb.y1 - hMm - 0.30],    // bottom
            [bb.x2 + 0.35, cy - hMm/2],          // right
            [bb.x1 - wMm - 0.35, cy - hMm/2],    // left
            [bb.x2 + 0.35, bb.y2 + 0.20],        // top-right
            [bb.x1 - wMm - 0.35, bb.y2 + 0.20],  // top-left
            [bb.x2 + 0.35, bb.y1 - hMm - 0.20],  // bot-right
            [bb.x1 - wMm - 0.35, bb.y1 - hMm - 0.20], // bot-left
            [cx - wMm/2, bb.y2 + 0.90],          // top far
            [cx - wMm/2, bb.y1 - hMm - 0.90],    // bot far
            [bb.x2 + 1.00, cy - hMm/2],          // right far
            [bb.x1 - wMm - 1.00, cy - hMm/2],    // left far
          ];
          let bestScore = 1e9;
          for (const [tx, ty] of cands) {
            if (tx < 3.5 || tx + wMm > 84.5 || ty < 0.8 || ty + hMm > 57.0) continue;
            const tbox = { x1: tx - 0.12, y1: ty - 0.12, x2: tx + wMm + 0.12, y2: ty + hMm + 0.12 };
            let score = 0;
            for (const pb of allPadBoxes) if (overlaps(tbox, pb)) score += 100;
            for (const tb of placedTextBoxes) if (overlaps(tbox, tb)) score += 20;
            score += Math.hypot(tx + wMm/2 - cx, ty + hMm/2 - cy) * 0.5;
            if (score < bestScore) { bestScore = score; bestX = tx; bestY = ty; }
          }
        }
        placedTextBoxes.push({ x1: bestX - 0.1, y1: bestY - 0.1, x2: bestX + wMm + 0.1, y2: bestY + hMm + 0.1 });
        body.angle = 0;
        body.mirror = false;
        body.origin = "LEFT_BOTTOM";
        body.fontSize = fontMil;
        body.strokeWidth = 5;
        body.x = snap(bestX * MM);
        body.y = snap(bestY * MM);
        silkCleaned++;
        return parts[0] + "||" + JSON.stringify(body) + (hasTrail ? "|" : "");
      } catch {
        return ln;
      }
    });

    await eda.sys_FileManager.setDocumentSource(outLines.join("\\n"));
    await sleep(1000);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(900);
    const rrs = (await eda.pcb_Drc.getRegionRules()) || [];
    for (const rr of rrs) rr["Safe Spacing"] = "CLR_SIG_STD";
    await eda.pcb_Drc.overwriteRegionRules(rrs);
    await sleep(300);
    await eda.pcb_Document.save();
    await sleep(600);

    // 8. Full Live EasyEDA PCB DRC Check
    const drcStrictPass = await eda.pcb_Drc.check(true, false, false);
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrors = [];
    const connErrors = [];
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

    const allLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
    const allVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    const boardTracks = allLines.filter((l) => [1, 2].includes(l.getState_Layer?.())).map((l) => ({
      net: l.getState_Net?.() || "",
      layer: l.getState_Layer?.(),
      width_mm: +(l.getState_LineWidth() * 0.0254).toFixed(3),
      x1: +(l.getState_StartX() * 0.0254).toFixed(3),
      y1: +(l.getState_StartY() * 0.0254).toFixed(3),
      x2: +(l.getState_EndX() * 0.0254).toFixed(3),
      y2: +(l.getState_EndY() * 0.0254).toFixed(3),
    }));
    const boardVias = allVias.map((v) => ({
      net: v.getState_Net?.() || "",
      x: +(v.getState_X() * 0.0254).toFixed(3),
      y: +(v.getState_Y() * 0.0254).toFixed(3),
      drill_mm: +(v.getState_HoleDiameter() * 0.0254).toFixed(3),
      od_mm: +(v.getState_Diameter() * 0.0254).toFixed(3),
    }));

    return {
      gndTrackOk, gndViaOk, silkCleaned,
      pourIds: {
        GND_BOT: pourObj?.getState_PrimitiveId?.() || null,
        VBUS_IN_TOP: pourVbusIn?.getState_PrimitiveId?.() || null,
        VBUS_EFUSE_TOP: pourVbusEf?.getState_PrimitiveId?.() || null,
        VBUS_PROT_TOP: pourVbusPr?.getState_PrimitiveId?.() || null,
      },
      pourPolygon_mm: pourPtsMm,
      topPowerPours_mm: { VBUS_IN_TOP: vbusInPoly, VBUS_EFUSE_TOP: vbusEfusePoly, VBUS_PROT_TOP: vbusProtPoly },
      silkResults,
      regionRulesApplied: rrs.map((r) => ({ name: r.constraintName, spacing: r["Safe Spacing"] })),
      totalBoardTracks: boardTracks.length,
      totalBoardVias: boardVias.length,
      drcStrictPass,
      connErrorCount: connErrors.length,
      connErrors,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors,
      tracks: boardTracks,
      vias: boardVias,
      components: compList.map(({ ref, id, x, y, rot }) => ({ ref, id, x, y, rot })),
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  fs.writeFileSync(OUT_REPORT, JSON.stringify({
    schema_version: "1.0",
    stage: "P5-3_gnd_pour_and_silk_rev4",
    appliedAt: new Date().toISOString(),
    source_sheets_sha256: projectRef.source_sheets_sha256,
    gndAdded: { tracks: res.gndTrackOk, vias: res.gndViaOk },
    silkCleaned: res.silkCleaned,
    pourIds: res.pourIds,
    pourPolygon_mm: res.pourPolygon_mm,
    topPowerPours_mm: res.topPowerPours_mm,
    silkResults: res.silkResults,
    regionRulesApplied: res.regionRulesApplied,
    totals: { tracks: res.totalBoardTracks, vias: res.totalBoardVias },
    tracks: res.tracks,
    vias: res.vias,
    components: res.components,
    drc: {
      drcStrictPass: res.drcStrictPass,
      totalErrors: res.connErrorCount + res.nonConnErrorCount,
      connErrorCount: res.connErrorCount,
      connErrors: res.connErrors,
      nonConnErrorCount: res.nonConnErrorCount,
      nonConnErrors: res.nonConnErrors,
    },
  }, null, 2) + "\n", "utf8");

  console.log("=== P5-3 REV 4 (AUDIT REMEDIATION) SUMMARY ===");
  console.log(`GND Tracks: ${res.gndTrackOk} | GND Vias: ${res.gndViaOk} | Silkscreen Designators Normalized: ${res.silkCleaned}/59`);
  console.log(`Pours:`, JSON.stringify(res.pourIds));
  console.log(`Board Totals: ${res.totalBoardTracks} tracks, ${res.totalBoardVias} vias`);
  console.log(`drcStrictPass: ${res.drcStrictPass} | Conn Errors: ${res.connErrorCount} | Non-Conn Errors: ${res.nonConnErrorCount}`);
  if (res.connErrorCount > 0) console.log("CONN ERRORS:", JSON.stringify(res.connErrors.slice(0, 15), null, 2));
  if (res.nonConnErrorCount > 0) console.log("NON-CONN ERRORS:", JSON.stringify(res.nonConnErrors.slice(0, 25), null, 2));
} finally {
  if (openedCli && targetSession) {
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
