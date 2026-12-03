#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 8 (8_ux_silk): Designator Triage + Top & Bottom Silkscreen + Copper Lock Check + 3-View Capture
 *
 * - ZERO modifications to copper tracks (L1/L2), vias, pours, fills, pads, or component coordinates/Designator text!
 * - Designator Triage (Bare PCB Hand-Solder UX):
 *     * All 15 real hand-solderable components: upright (0 deg) on Layer 3 (Top Silkscreen), cleanly off all pads/vias
 *     * 2 NT* copper bridges (NT0201, NT0301): moved to Layer 9 (Top Assembly) so users never mistake them for SMD parts
 * - Top Silkscreen (Layer 3):
 *     * Top-Left ADX Logo + PROTO v1.1 // 8858 title block (clear of TL M3 corner & CN0101)
 *     * ADX-BUS v5.0 / 3.3V GPIO / 5V VBUS safety callout + CN0101 Pin 1 triangle
 *     * J0201 all 20-column 1:1 upright labels (G P1 G P2 G P3..P11 G 5V..5V)
 *     * Universal grid: Bottom I/O Edge 5.08mm pitch column numbers (1,3,5..25) + Left row letters (A..M) + SMD 1.27 labels
 *     * Smart Zone: J0401 3V3(+)/GND(-), LED0201(5V)/LED0401(3V3) cathode K bars, R0301 0R JP
 * - Bottom Silkscreen (Layer 4, viewed from Bottom):
 *     * Real-scale 1:1 CN0101 20P pinout + J0401 backside 3V3(+)/GND(-) polarity labels
 *     * Left pad-free wing: Oil-marker writable PROJECT / REV / DATE box + JLCJLCJLCJLC quarantine box
 *     * Right pad-free wing: ADX Logo + PROTOTYPE CARD v1.1 + 8858 / ENIG + LDO derating + ARLE.cc + Credits
 *     * Bottom I/O Edge mirrored 5.08mm column numbers (1,3,5..25)
 * - Verifies FINAL G7 copper_lock_sha256 is 100% UNCHANGED + Live Total PCB DRC === 0!
 * - Captures Top-Only, Bottom-Only (physically flipped), and Top-Assembly PNGs into 8_ux_silk/!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G7_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/copper_verification.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "8_ux_silk");
fs.mkdirSync(OUT_DIR, { recursive: true });

const adxB64  = fs.readFileSync(path.join(ROOT, "outputs/adx_logo_flat_bw.png")).toString("base64");
const arleB64 = fs.readFileSync(path.join(ROOT, "outputs/arle_dot_cc_logo_flat_bw.png")).toString("base64");

// 15 real hand-solderable components on Layer 3 (Top Silkscreen): [x_mm, y_mm, fontSize_mil, strokeWidth_mil, rot_deg]
const TOP_DESIGNATORS = {
  CN0101:  [15.2, 56.00, 34, 5.5, 0],
  J0201:   [19.6, 38.05, 34, 5.5, 0],
  R0203:   [33.8, 38.05, 26, 4.8, 0],
  R0201:   [36.5, 38.05, 26, 4.8, 0],
  R0202:   [43.8, 38.05, 26, 4.8, 0],
  U0301:   [59.5, 34.10, 26, 4.8, 0],
  N_C0301: [66.6, 37.55, 24, 4.5, 0],
  N_C0302: [67.2, 31.15, 24, 4.5, 0],
  N_C0303: [67.2, 30.05, 24, 4.5, 0],
  R0301:   [59.5, 32.15, 26, 4.8, 0],
  J0401:   [71.6, 29.95, 26, 4.8, 0],
  R0204:   [72.6, 42.15, 26, 4.8, 0],
  LED0201: [72.2, 39.40, 24, 4.5, 0],
  LED0401: [72.2, 36.25, 24, 4.5, 0],
  R0401:   [72.8, 33.15, 26, 4.8, 0],
};

function sha256Obj(o) { return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex"); }
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 240000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g8_silk_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 128 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 8 UX & Silkscreen...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, MM = 1 / 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // 1) Designator Triage: 15 real components on Layer 3, 2 NT* on Layer 9 (Top Assembly)
    const attrs = arr(await eda.pcb_PrimitiveAttribute.getAll());
    let topDesUpdated = 0, ntMovedToAsm = 0;
    for (const a of attrs) {
      if (String(a.getState_Key?.() || "") !== "Designator") continue;
      const val = String(a.getState_Value?.() || "").trim();
      const id = a.getState_PrimitiveId();
      if (INPUT.topDes[val]) {
        const [xmm, ymm, fsz, sw, ang] = INPUT.topDes[val];
        await eda.pcb_PrimitiveAttribute.modify(id, {
          layer: 3, x: xmm * MM, y: ymm * MM, fontSize: fsz, lineWidth: sw, rotation: ang,
          valueVisible: true, keyVisible: false,
        });
        topDesUpdated++;
      } else {
        await eda.pcb_PrimitiveAttribute.modify(id, { layer: 9, valueVisible: true, keyVisible: false });
        ntMovedToAsm++;
      }
    }

    // 2) Idempotent cleanup of standalone silk primitives on Layer 3 & Layer 4 ONLY
    for (const s of arr(await eda.pcb_PrimitiveString.getAll()).filter((x) => [3, 4].includes(x.getState_Layer?.()))) {
      await eda.pcb_PrimitiveString.delete(s.getState_PrimitiveId());
    }
    for (const im of arr(await eda.pcb_PrimitiveImage.getAll()).filter((x) => [3, 4].includes(x.getState_Layer?.()))) {
      await eda.pcb_PrimitiveImage.delete(im.getState_PrimitiveId());
    }
    for (const pl of arr(await eda.pcb_PrimitivePolyline.getAll()).filter((x) => [3, 4].includes(x.getState_Layer?.()))) {
      await eda.pcb_PrimitivePolyline.delete(pl.getState_PrimitiveId());
    }

    function b64ToBlob(b64, mime = "image/png") {
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return new Blob([bytes], { type: mime });
    }
    const adxBlob  = b64ToBlob(INPUT.adxB64);
    const arleBlob = b64ToBlob(INPUT.arleB64);

    let createdStr = 0, createdLine = 0, createdImg = 0;
    async function topTxt(x, y, text, h = 0.85, w = 0.15, align = 5, rot = 0) {
      await eda.pcb_PrimitiveString.create(3, x * MM, y * MM, text, "default", h * MM, w * MM, align, rot, false, 0, false, false);
      createdStr++;
    }
    async function botTxt(x_bot, y, text, h = 0.85, w = 0.15, align = 5, rot = 0) {
      await eda.pcb_PrimitiveString.create(4, (88.0 - x_bot) * MM, y * MM, text, "default", h * MM, w * MM, align, rot, false, 0, false, false);
      createdStr++;
    }
    async function topLine(x1, y1, x2, y2, w = 0.15) {
      const p = eda.pcb_MathPolygon.createPolygon([x1 * MM, y1 * MM, "L", x2 * MM, y2 * MM]);
      await eda.pcb_PrimitivePolyline.create("", 3, p, w * MM, false);
      createdLine++;
    }
    async function botLine(xb1, y1, xb2, y2, w = 0.15) {
      const p = eda.pcb_MathPolygon.createPolygon([(88.0 - xb1) * MM, y1 * MM, "L", (88.0 - xb2) * MM, y2 * MM]);
      await eda.pcb_PrimitivePolyline.create("", 4, p, w * MM, false);
      createdLine++;
    }

    // =========================================================================
    // A) TOP SILKSCREEN (Layer 3) — Prototyping Instrument Face
    // =========================================================================
    // A1. Sleek Single-Line Top Instrument Banner (Y=55.50..57.37, 100% clear above CN0101 55.20 & inside EDGE_T 57.49!)
    const adxTopW = 4.5, adxTopH = r3(adxTopW * 188 / 452);
    const adxTopPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxTopW * MM, adxTopH * MM, 0.5, 0.3, 0, 0, true, false);
    await eda.pcb_PrimitiveImage.create(21.8 * MM, (55.50 + adxTopH) * MM, adxTopPoly, 3, adxTopW * MM, adxTopH * MM, 0, false, false);
    createdImg++;
    await topTxt(27.5, 56.40, "PROTOTYPE CARD v1.1  |  BUS v5.0  IO:3.3V", 0.88, 0.16, 2, 0);
    await topTxt(73.2, 56.40, "VBUS 5V (4.5-5.5V)", 0.86, 0.16, 8, 0);

    // A2. CN0101 Pin 1 Triangle Marker right below CN0101.1 (32.57, 49.73), clear above J0201 labels!
    await topLine(32.57, 46.72, 32.17, 46.20, 0.15);
    await topLine(32.17, 46.20, 32.97, 46.20, 0.15);
    await topLine(32.97, 46.20, 32.57, 46.72, 0.15);
    await topTxt(31.65, 46.46, "1", 0.64, 0.12, 8, 0);

    // A3. J0201 All 20-Column 1:1 Upright Pin Labels (Y=45.55, centered cleanly between J0201 silk 44.81 & CN0101 silk 46.80!)
    const j20Labels = ["G","P1","G","P2","G","P3","P4","P5","P6","P7","G","P8","P9","P10","P11","G","5V","5V","5V","5V"];
    for (let k = 0; k < 20; k++) {
      const cx = r3(19.870 + 2.540 * k);
      await topTxt(cx, 45.55, j20Labels[k], 0.68, 0.13, 5, 0);
    }

    // A5. Universal Grid Coordinates: Bottom I/O Edge 5.08mm Pitch Column Numbers (Y=1.22, clear of EDGE_B 0.508 & r=0 pad 1.925!)
    for (let c = 0; c < 26; c += 2) {
      const cx = r3(12.250 + 2.540 * c);
      await topTxt(cx, 1.22, String(c + 1), 0.74, 0.13, 5, 0);
    }
    // Left Universal Alley Row Letters A..M (X=10.74, between SMD wing 9.985 & THT c=0 11.490, rows r=4..16)
    const rowLetters = "ABCDEFGHIJKLM";
    for (let idx = 0; idx < rowLetters.length; idx++) {
      const ry = r3(2.900 + 2.540 * (idx + 4));
      await topTxt(10.74, ry, rowLetters[idx], 0.68, 0.12, 5, 0);
    }

    // A6. Left & Right SMD Wing Headers (Y=45.95, clear of TL/TR M3 corners 47.0 & top SMD row 45.32!)
    await topTxt(7.00, 46.05, "SMD 1.27", 0.68, 0.13, 5, 0);
    await topTxt(81.00, 46.05, "SMD 1.27", 0.68, 0.13, 5, 0);

    // A7. Smart Zone Polarity & Safety Marks (LED cathode K bars, J0401 +3V3/GND, R0301 0R)
    // LED0201 (74.40, 38.20): Pin 2 = Cathode (left, X=73.35) -> crisp K bar & "5V"
    await topLine(72.65, 37.55, 72.65, 38.85, 0.20);
    await topTxt(76.25, 38.20, "5V",  0.72, 0.13, 2, 0);
    // LED0401 (74.40, 35.00): Pin 2 = Cathode (left, X=73.35) -> crisp K bar & "3V"
    await topLine(72.65, 34.35, 72.65, 35.65, 0.20);
    await topTxt(76.25, 35.00, "3V",  0.72, 0.13, 2, 0);
    // J0401 Top Silk Polarity: +3V3 at top-left & GND at bottom-left (0.53mm clear of J0401 border 61.78 & c=18 pad 58.73!)
    await topTxt(61.25, 28.30, "+3V3", 0.70, 0.13, 8, 0);
    await topTxt(61.25, 25.76, "GND",  0.70, 0.13, 8, 0);

    // =========================================================================
    // B) BOTTOM SILKSCREEN (Layer 4, viewed from Bottom) — Reference & Memo Face
    // =========================================================================
    // B1. Real-Scale 1:1 CN0101 20P Pinout (0.90mm inside top board edge, 0.30mm clear of all pads!)
    const pinLabels = {
      1:"GND", 2:"AIN", 3:"GND", 4:"CLK", 5:"GND", 6:"DE", 7:"TX", 8:"RX",
      9:"SCL", 10:"SDA", 11:"GND", 12:"CS", 13:"MOSI", 14:"MISO", 15:"SCK", 16:"GND",
      17:"5V", 18:"5V", 19:"5V", 20:"5V",
    };
    const comps = arr(await eda.pcb_PrimitiveComponent.getAll());
    const cn = comps.find((c) => c.getState_Designator?.() === "CN0101");
    for (const p of arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cn.getState_PrimitiveId()))) {
      const num = parseInt(String(p.getState_PadNumber?.() || "0"), 10);
      if (!pinLabels[num]) continue;
      const x_bot = r3(88.0 - p.getState_X() * MIL);
      const padNum = num < 10 ? "0" + num : String(num);
      if (num % 2 === 0) await botTxt(x_bot, 55.20, padNum + " " + pinLabels[num], 0.68, 0.13, 5, 90);
      else               await botTxt(x_bot, 46.70, pinLabels[num] + " " + padNum, 0.68, 0.13, 5, 90);
    }
    await botTxt(44.0, 38.60, "ADX-BUS v5.0 (GPIO 3.3V / VBUS 5V)", 0.85, 0.15, 5, 0);

    // B2. J0401 Backside Polarity (G3 audit P3-04 handoff! J0401 X_top=62.15..74.11 -> X_bot=13.89..25.85)
    await botTxt(19.87, 30.10, "3V3 (+)", 0.85, 0.15, 5, 0);
    await botTxt(19.87, 24.42, "GND (-)", 0.85, 0.15, 5, 0);

    // B3. Bottom I/O Edge 5.08mm Mirrored Column Numbers (Y=1.22, matching Front 1,3,5..25!)
    for (let c = 0; c < 26; c += 2) {
      const cx_bot = r3(88.0 - (12.250 + 2.540 * c));
      await botTxt(cx_bot, 1.22, String(c + 1), 0.74, 0.13, 5, 0);
    }

    // B4. Backside Left Wing (X_bot = 3.5..10.5, Y = 11.5..46.0 — 100% PAD-FREE!)
    //     Writable Oil-Marker Memo Box (Y=22.8..46.0) + JLCJLCJLCJLC Order Number Quarantine Box (Y=11.5..22.0)
    await botLine(3.8, 22.8, 10.2, 22.8, 0.18);
    await botLine(10.2, 22.8, 10.2, 46.0, 0.18);
    await botLine(10.2, 46.0, 3.8, 46.0, 0.18);
    await botLine(3.8, 46.0, 3.8, 22.8, 0.18);
    // Internal vertical lane dividers inside writable box
    await botLine(6.0, 23.2, 6.0, 45.6, 0.14);
    await botLine(8.1, 23.2, 8.1, 45.6, 0.14);
    await botTxt(4.9, 44.8, "PROJ:", 0.76, 0.14, 8, 90);
    await botTxt(7.05, 44.8, "REV:",  0.76, 0.14, 8, 90);
    await botTxt(9.15, 44.8, "DATE:", 0.76, 0.14, 8, 90);
    // JLCJLCJLCJLC Quarantine Box at bottom of Left Wing (10.5mm tall, generous margin for 12-char JLCJLCJLCJLC!)
    await botLine(3.8, 11.5, 10.2, 11.5, 0.14);
    await botLine(10.2, 11.5, 10.2, 22.0, 0.14);
    await botLine(10.2, 22.0, 3.8, 22.0, 0.14);
    await botLine(3.8, 22.0, 3.8, 11.5, 0.14);
    await botTxt(5.4, 16.75, "JLC ORDER", 0.68, 0.13, 5, 90);
    await botTxt(8.1, 16.75, "JLCJLCJLCJLC", 0.72, 0.13, 5, 90);

    // B5. Backside Right Wing (X_bot = 77.5..84.5, Y = 11.5..46.0 — 100% PAD-FREE!)
    //     ADX Logo + Instrument Spec + LDO Derating + ARLE.cc + Credits (rotated 90 deg!)
    const adxBotW = 6.2, adxBotH = r3(adxBotW * 188 / 452);
    const adxBotPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxBotW * MM, adxBotH * MM, 0.5, 0.3, 0, 0, true, false);
    await eda.pcb_PrimitiveImage.create((88.0 - 77.9) * MM, (43.2 + adxBotH) * MM, adxBotPoly, 4, adxBotW * MM, adxBotH * MM, 0, false, false);
    createdImg++;

    await botTxt(78.2, 27.5, "ADX PROTOTYPE CARD v1.1 // 8858 ENIG", 0.74, 0.14, 5, 90);
    await botTxt(80.0, 27.5, "LDO 3.3V: 150mA@50C / 85mA@85C (4.5-5.5V)", 0.64, 0.12, 5, 90);
    await botTxt(81.8, 27.5, "I/O EDGE: 2.54/5.08mm | BARE PCB (REF BOM)", 0.64, 0.12, 5, 90);
    await botTxt(83.6, 27.5, "Gemini / masafuro | 2026-12-03 | CC-BY-4.0", 0.64, 0.12, 5, 90);

    const arleW = 6.4, arleH = r3(arleW * 180 / 826);
    const arlePoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(arleBlob, arleW * MM, arleH * MM, 0.5, 0.3, 0, 0, true, false);
    await eda.pcb_PrimitiveImage.create((88.0 - 77.8) * MM, (12.0 + arleH) * MM, arlePoly, 4, arleW * MM, arleH * MM, 0, false, false);
    createdImg++;

    await eda.pcb_Document.save();
    await sleep(2000);

    // 3) Recompute Copper Lock SHA-256 & Run Live Total PCB DRC (MUST be 100% unchanged & DRC === 0!)
    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    let totalDrcErrors = 0;
    const drcErrors = [];
    for (const cat of arr(drcRaw)) {
      for (const sub of arr(cat?.list)) {
        for (const it of arr(sub?.list)) {
          totalDrcErrors++;
          drcErrors.push({ cat: String(cat?.name || ""), sub: String(sub?.name || ""), rule: it?.ruleName || "" });
        }
      }
    }

    const canonTracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.() || ""), l.getState_Layer(), r3(l.getState_LineWidth() * MIL), r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL), r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL)]).sort();
    const canonVias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.() || ""), r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL), r3((v.getState_Diameter?.() || 0) * MIL), r3((v.getState_HoleDiameter?.() || 0) * MIL)]).sort();
    const canonPours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.()]).sort();
    const canonFills = arr(await eda.pcb_PrimitiveFill?.getAll?.())
      .map((f) => [String(f.getState_Net?.() || ""), f.getState_Layer?.()]).sort();
    const canonComps = arr(await eda.pcb_PrimitiveComponent.getAll())
      .map((c) => [String(c.getState_Designator?.() || "").trim(), r3(c.getState_X() * MIL), r3(c.getState_Y() * MIL), c.getState_Rotation?.() || 0]).sort();
    const canonFreePads = arr(await eda.pcb_PrimitivePad.getAll())
      .filter((p) => /^(MH|UIO_|UTHT_|USMD_)/.test(String(p.getState_PadNumber?.() || "")))
      .map((p) => [String(p.getState_PadNumber?.() || ""), p.getState_Layer?.(), r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)]).sort();

    // 4) Capture 3 isolated views: Top Silk+Copper, Bottom Silk+Copper, Top Assembly+Silk
    const origLayers = await eda.pcb_Layer.getAllLayers();
    const origCur = await eda.pcb_Layer.getCurrentLayer();
    const origVis = origLayers.filter((l) => l.layerStatus === 1).map((l) => l.id);
    const origHid = origLayers.filter((l) => l.layerStatus !== 1).map((l) => l.id);
    const allIds = origLayers.map((l) => l.id);

    async function grab(x1 = -180, x2 = 3650, y2 = 2450, y1 = -180) {
      await eda.dmt_EditorControl.zoomToRegion(x1, x2, y2, y1);
      await sleep(700);
      const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (!img) return null;
      const bytes = new Uint8Array(await img.arrayBuffer());
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    }
    async function showOnly(activeId, showIds) {
      const hideIds = allIds.filter((id) => !showIds.includes(id));
      await eda.pcb_Layer.setLayerVisible(showIds);
      await eda.pcb_Layer.selectLayer(activeId);
      await eda.pcb_Layer.setLayerInvisible(hideIds);
      await sleep(400);
    }

    let topB64 = null, topZoomB64 = null, botB64 = null, asmB64 = null;
    try {
      await showOnly(3, [1, 3, 11, 12]);
      topB64 = await grab();
      topZoomB64 = await grab(500, 3150, 2320, 920);
      await showOnly(4, [2, 4, 11, 12]);
      botB64 = await grab();
      await showOnly(9, [3, 9, 11, 12]);
      asmB64 = await grab();
    } finally {
      if (origVis.length) await eda.pcb_Layer.setLayerVisible(origVis);
      if (origHid.length) await eda.pcb_Layer.setLayerInvisible(origHid);
      if (origCur?.id) await eda.pcb_Layer.selectLayer(origCur.id);
    }

    return {
      topDesUpdated, ntMovedToAsm, createdStr, createdLine, createdImg,
      totalDrcErrors, drcErrors,
      copperState: { tracks: canonTracks, vias: canonVias, pours: canonPours, fills: canonFills, comps: canonComps, freePads: canonFreePads },
      topB64, topZoomB64, botB64, asmB64,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, topDes: TOP_DESIGNATORS, adxB64, arleB64 }
  );

  const postSha = sha256Obj(res.copperState);
  const copperMatch = postSha === G7_VER.copper_lock_sha256;

  if (res.topB64) fs.writeFileSync(path.join(OUT_DIR, "silk_top_only.png"), Buffer.from(res.topB64, "base64"));
  if (res.topZoomB64) fs.writeFileSync(path.join(OUT_DIR, "silk_top_zoom_active.png"), Buffer.from(res.topZoomB64, "base64"));
  if (res.botB64) {
    const rawBot = path.join(ROOT, "outputs/.tmp_bot_raw.png");
    fs.writeFileSync(rawBot, Buffer.from(res.botB64, "base64"));
    execFileSync("python3", ["-c", `from PIL import Image; Image.open(${JSON.stringify(rawBot)}).transpose(Image.FLIP_LEFT_RIGHT).save(${JSON.stringify(path.join(OUT_DIR, "silk_bottom_flipped.png"))})`]);
    try { fs.unlinkSync(rawBot); } catch {}
  }
  if (res.asmB64) fs.writeFileSync(path.join(OUT_DIR, "silk_assembly_top.png"), Buffer.from(res.asmB64, "base64"));

  const report = {
    schema_version: "1.0",
    gate: "ANDON_G8_UX_SILK",
    appliedAt: new Date().toISOString(),
    project: REF.projectName,
    source_sheets_sha256: REF.source_sheets_sha256,
    expected_copper_lock_sha256: G7_VER.copper_lock_sha256,
    actual_copper_lock_sha256: postSha,
    copper_lock_unchanged: copperMatch,
    total_drc_errors: res.totalDrcErrors,
    drc_errors: res.drcErrors,
    counts: {
      topDesignators: res.topDesUpdated,
      ntMovedToAssembly: res.ntMovedToAsm,
      silkStrings: res.createdStr,
      silkLines: res.createdLine,
      silkLogos: res.createdImg,
    },
    gate_pass: copperMatch && res.totalDrcErrors === 0 && res.topDesUpdated === 15 && res.ntMovedToAsm === 2,
  };
  fs.writeFileSync(path.join(OUT_DIR, "silk_verification.json"), JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== GATE 8 UX & SILKSCREEN SUMMARY ===");
  console.log(`Designators: Top(L3)=${res.topDesUpdated}/15 | Assembly(L9)=${res.ntMovedToAsm}/2`);
  console.log(`Artwork: strings=${res.createdStr} | lines=${res.createdLine} | logos=${res.createdImg}`);
  console.log(`COPPER LOCK UNCHANGED: ${copperMatch} (${postSha.slice(0, 12)} == ${G7_VER.copper_lock_sha256.slice(0, 12)})`);
  console.log(`TOTAL PCB DRC ERRORS:  ${res.totalDrcErrors}`);
  if (!report.gate_pass) {
    console.error("ANDON ABORT: Gate 8 check failed!", report);
    process.exit(1);
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
