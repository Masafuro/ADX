#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 7 — Step 7.2: Apply Top & Bottom Silkscreen Artwork, Real ADX & ARLE.cc Logos,
 *                     Real-Scale 20P Bottom Pinout, Author Credits & HAIKU!
 *
 * - Idempotent: removes ONLY standalone Layer 3/4 STRING, IMAGE, and silk LINE primitives before redrawing.
 * - ZERO edits to copper tracks (Layer 1/2), vias, pours, fills, components, pads, or Designator ATTRs!
 * - Verifies Phase 6 copper_lock_sha256 is 100% unchanged + Live PCB DRC === 0!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const P6_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "6_finish/copper_verification.json"), "utf8"));

const adxB64  = fs.readFileSync(path.join(ROOT, "outputs/adx_logo_flat_bw.png")).toString("base64");
const arleB64 = fs.readFileSync(path.join(ROOT, "outputs/arle_dot_cc_logo_flat_bw.png")).toString("base64");

function sha256Obj(o) {
  return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex");
}
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p7s2_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session");

const res = mcpInvoke(match.sessionId, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(600);
  const MIL = 0.0254, MM = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  // 1) Clean ONLY standalone silk primitives on Layer 3 & Layer 4 (idempotency; NEVER touch copper or component ATTR!)
  const oldStrs = arr(await eda.pcb_PrimitiveString.getAll()).filter((s) => [3, 4].includes(s.getState_Layer?.()));
  for (const s of oldStrs) await eda.pcb_PrimitiveString.delete(s.getState_PrimitiveId());
  const oldImgs = arr(await eda.pcb_PrimitiveImage.getAll()).filter((im) => [3, 4].includes(im.getState_Layer?.()));
  for (const im of oldImgs) await eda.pcb_PrimitiveImage.delete(im.getState_PrimitiveId());
  const oldSilkPolys = arr(await eda.pcb_PrimitivePolyline.getAll()).filter((l) => [3, 4].includes(l.getState_Layer?.()));
  for (const l of oldSilkPolys) await eda.pcb_PrimitivePolyline.delete(l.getState_PrimitiveId());

  function b64ToBlob(b64, mime = "image/png") {
    const bin = atob(b64);
    const bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Blob([bytes], { type: mime });
  }

  let createdStr = 0, createdLine = 0, createdImg = 0;
  // alignMode: 2=LEFT_MIDDLE, 5=CENTER_MIDDLE, 8=RIGHT_MIDDLE
  async function topTxt(x_mm, y_mm, text, h_mm = 1.05, w_mm = 0.16, align = 5, rot = 0) {
    await eda.pcb_PrimitiveString.create(3, x_mm * MM, y_mm * MM, text, "default", h_mm * MM, w_mm * MM, align, rot, false, 0, false, false);
    createdStr++;
  }
  // Bottom View helper: pass coordinates (x_bot, y) and Bottom-View alignment (2=LEFT, 5=CENTER, 8=RIGHT)!
  // On Layer 4 (Bottom Silkscreen), EasyEDA Pro natively renders mirror=false as mirrored in Top View
  // so it reads LEFT-TO-RIGHT when flipping the physical board over, and align=2 (LEFT) already extends in +X_bot!
  async function botTxt(x_bot_mm, y_mm, text, h_mm = 1.05, w_mm = 0.16, align = 5, rot = 0) {
    const x_top_mm = 88.0 - x_bot_mm;
    await eda.pcb_PrimitiveString.create(4, x_top_mm * MM, y_mm * MM, text, "default", h_mm * MM, w_mm * MM, align, rot, false, 0, false, false);
    createdStr++;
  }
  async function topLine(x1, y1, x2, y2, w_mm = 0.16) {
    const p = eda.pcb_MathPolygon.createPolygon([x1 * MM, y1 * MM, "L", x2 * MM, y2 * MM]);
    await eda.pcb_PrimitivePolyline.create("", 3, p, w_mm * MM, false);
    createdLine++;
  }
  async function botLine(xb1, y1, xb2, y2, w_mm = 0.16) {
    const p = eda.pcb_MathPolygon.createPolygon([(88.0 - xb1) * MM, y1 * MM, "L", (88.0 - xb2) * MM, y2 * MM]);
    await eda.pcb_PrimitivePolyline.create("", 4, p, w_mm * MM, false);
    createdLine++;
  }

  // Convert real PNG logos -> crisp vector complex polygons!
  const adxBlob  = b64ToBlob(INPUT.adxB64);
  const arleBlob = b64ToBlob(INPUT.arleB64);

  // =========================================================================
  // A) TOP SILKSCREEN (Layer 3) — Aerospace / Instrument Minimal
  // =========================================================================
  // 1. Left Wing Technical Nameplate (X = 6.8..20.8, Y = 12.0..45.5 — dodges ALL vias!)
  // Corner brackets
  for (const [bx, by, dx, dy] of [[6.8,45.5,2.2,-2.2],[20.8,45.5,-2.2,-2.2],[6.8,12.0,2.2,2.2],[20.8,12.0,-2.2,2.2]]) {
    await topLine(bx, by, bx + dx, by, 0.18);
    await topLine(bx, by, bx, by + dy, 0.18);
  }
  // Real ADX Serif Logo (13.2mm x 5.49mm) placed in Y=35.3..40.8 (cleanly between Y=34 & Y=42 via rows!)
  const adxTopW = 13.2, adxTopH = r3(adxTopW * 188 / 452);
  const adxTopPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxTopW * MM, adxTopH * MM, 0.5, 0.3, 0, 0, true, false);
  await eda.pcb_PrimitiveImage.create(7.2 * MM, (35.3 + adxTopH) * MM, adxTopPoly, 3, adxTopW * MM, adxTopH * MM, 0, false, false);
  createdImg++;

  await topTxt(13.8, 31.3, "CORE-U v3",       1.60, 0.24, 5, 0);
  await topTxt(13.8, 28.8, "REV 1.3 // 8858", 0.95, 0.16, 5, 0);
  await topLine(7.5, 27.3, 20.1, 27.3, 0.18);

  await topTxt(7.6, 24.0, "PWR  5V 2A eFuse", 0.90, 0.15, 2, 0);
  await topTxt(7.6, 22.0, "MCU  ATtiny1616",  0.90, 0.15, 2, 0);
  await topTxt(7.6, 20.0, "BUS  ADX-BUS v5",  0.90, 0.15, 2, 0);

  await topLine(7.5, 17.0, 20.1, 17.0, 0.15);
  await topTxt(13.8, 14.7, "2026-12-02",      1.00, 0.16, 5, 0);

  // 2. Top Edge: ADX-BUS v5.0 & Pin 1 Marker
  await topTxt(44.0, 56.4, "ADX-BUS v5.0 (20P)", 1.15, 0.18, 5, 0);
  // Pin 1 triangle right below CN1001.1 (32.57, 49.73)
  await topLine(32.57, 46.2, 31.95, 45.2, 0.18);
  await topLine(31.95, 45.2, 33.19, 45.2, 0.18);
  await topLine(33.19, 45.2, 32.57, 46.2, 0.18);
  await topTxt(31.0, 45.6, "1", 1.10, 0.18, 8, 0);

  // 3. Right-Top Zone: POWER / eFuse Technical Callout
  await topLine(63.0, 46.2, 77.5, 46.2, 0.18);
  await topTxt(70.25, 44.8, "POWER / eFuse 5V 2A", 0.95, 0.16, 5, 0);
  await topTxt(70.25, 43.1, "10mOhm SHUNT OVLO 5.5V", 0.82, 0.15, 5, 0);

  // 4. Bottom I/O Port Labels & JP_PWR_LED & Pin-3 LED Chamfer Marks (Phase 8 UX Enhanced)
  await topTxt(21.5, 8.6, "USB-COM",   1.15, 0.18, 5, 0);
  await topLine(17.3, 7.6, 25.7, 7.6, 0.16);
  await topTxt(21.5, 6.5, "DATA ONLY", 0.85, 0.15, 5, 0);

  await topTxt(43.5, 1.35, "MCU LED (PB4)",   0.92, 0.16, 5, 0);
  await topTxt(59.2, 1.35, "SYS LED (G/B/R)", 0.88, 0.15, 5, 0);

  await topTxt(79.8, 13.0, "USB-POW",  1.10, 0.18, 5, 0);
  await topLine(76.0, 12.1, 83.6, 12.1, 0.15);
  await topTxt(79.8, 11.1, "5V 2A IN", 0.90, 0.15, 5, 0);

  await topTxt(59.0, 17.0, "JP_PWR_LED", 0.85, 0.15, 5, 0);

  // Crisp Pin-3 chamfer corner ticks on LED1301 (43.5) and LED1101 (58.5)
  for (const lx of [43.5, 58.5]) {
    await topLine(lx - 2.15, 2.65, lx - 1.55, 2.65, 0.18);
    await topLine(lx - 2.15, 2.65, lx - 2.15, 3.25, 0.18);
    await topLine(lx - 1.55, 2.65, lx - 2.15, 3.25, 0.18);
  }

  // =========================================================================
  // B) BOTTOM SILKSCREEN (Layer 4, mirror=true) — Flip-Over Instrument Datasheet
  // =========================================================================
  // 1. Real-Scale 1:1 ADX-BUS v5.0 20-Pin Pinout right on CN1001 pins!
  const pinLabels = {
    1:"GND", 2:"AIN", 3:"GND", 4:"CLK", 5:"GND", 6:"DE", 7:"TX", 8:"RX",
    9:"SCL", 10:"SDA", 11:"GND", 12:"CS", 13:"MOSI", 14:"MISO", 15:"SCK", 16:"GND",
    17:"5V", 18:"5V", 19:"5V", 20:"5V",
  };
  const comps = arr(await eda.pcb_PrimitiveComponent.getAll());
  const cn = comps.find((c) => c.getState_Designator?.() === "CN1001");
  const cnPins = arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cn.getState_PrimitiveId()));
  for (const p of cnPins) {
    const num = parseInt(String(p.getState_PadNumber?.() || "0"), 10);
    if (!pinLabels[num]) continue;
    const x_bot = r3(88.0 - p.getState_X() * MIL);
    const lbl = pinLabels[num];
    const padNum = num < 10 ? "0" + num : String(num);
    if (num % 2 === 0) {
      // Even pins (top row, Y=52.27): label vertically above (Y=55.55)
      await botTxt(x_bot, 55.55, padNum + " " + lbl, 0.85, 0.15, 5, 90);
    } else {
      // Odd pins (bottom row, Y=49.73): label vertically below (Y=46.15)
      await botTxt(x_bot, 46.15, lbl + " " + padNum, 0.85, 0.15, 5, 90);
    }
  }
  await botTxt(44.0, 41.2, "ADX-BUS v5.0 20-PIN HEADER (BOTTOM VIEW)", 1.05, 0.17, 5, 0);
  await botLine(26.0, 40.0, 62.0, 40.0, 0.16);

  // 2. Center Instrument Spec & Status Reference Table (X_bot = 14.0..74.0, Y = 11.7..36.8)
  await botLine(14.0, 36.8, 74.0, 36.8, 0.22);

  // Small ADX logo at top-left of Bottom spec header (X_bot = 14.4..22.8 -> Layer 4 startX_top = 88.0 - 14.4 = 73.6!)
  const adxBotW = 8.4, adxBotH = r3(adxBotW * 188 / 452);
  const adxBotPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxBotW * MM, adxBotH * MM, 0.5, 0.3, 0, 0, true, false);
  await eda.pcb_PrimitiveImage.create((88.0 - 14.4) * MM, (32.8 + adxBotH) * MM, adxBotPoly, 4, adxBotW * MM, adxBotH * MM, 0, false, false);
  createdImg++;

  await botTxt(24.4, 34.6, "CORE-U v3", 1.50, 0.22, 2, 0);
  await botTxt(73.5, 34.6, "REV 1.3 // 8858 FORM FACTOR", 0.95, 0.16, 8, 0);
  await botLine(14.0, 32.3, 74.0, 32.3, 0.15);

  const specs = [
    ["POWER",   "USB-POW 5V 2A IN (OVLO 5.5V) | USB-COM = DATA ONLY"],
    ["SENSE",   "PA7: ISENSE 1.0V/A (10mOhm) | PA5: VSENSE 0.5V/V"],
    ["MCU",     "ATtiny1616 | CH342K CH0:UPDI(PA0) CH1:UART(PB2/3)"],
    ["SYS LED", "HW: [G] 5V  [B] COM(CYAN/PB5)  [R] eFuse FAULT"],
    ["MCU LED", "PB4 (PIN10/TCA0): AMBER PWM STATUS (Q1401)"],
    ["JUMPER",  "R1101 (0R): REMOVE TO DISABLE [G] 5V PWR LED"],
  ];
  let yCur = 30.2;
  for (const [k, val] of specs) {
    await botTxt(14.6, yCur, k,   0.90, 0.16, 2, 0);
    await botTxt(24.0, yCur, val, 0.85, 0.15, 2, 0);
    yCur -= 2.25;
  }

  // 3. Author Credits + Date + HAIKU Band (Y = 11.7 .. 17.5)
  await botLine(14.0, 17.5, 74.0, 17.5, 0.15);
  await botTxt(14.6, 16.0, "developer: Gemini 4 Neon", 0.90, 0.16, 2, 0);
  await botTxt(14.6, 14.3, "adviser:   masafuro",      0.90, 0.16, 2, 0);
  await botTxt(14.6, 12.8, "date: 2026-12-02 | CC-BY-4.0 / MIT", 0.82, 0.15, 2, 0);

  // HAIKU right-aligned on right half of the credit band
  await botTxt(73.5, 16.0, "Copper finds its way,",           0.84, 0.15, 8, 0);
  await botTxt(73.5, 14.5, "Andon halts the tangled trace -", 0.84, 0.15, 8, 0);
  await botTxt(73.5, 13.0, "Zero DRC.",                       0.84, 0.15, 8, 0);

  await botLine(14.0, 11.7, 74.0, 11.7, 0.20);

  // 4. Bottom Port Mirrors + ARLE.cc Logo + JLCJLCJLCJLC Quarantine Box (centered at X_bot = 37.0!)
  await botTxt(17.5, 10.75, "USB-POW 5V 2A IN",    0.90, 0.15, 5, 0);
  await botTxt(57.5, 10.75, "USB-COM (DATA ONLY)", 0.88, 0.15, 5, 0);

  const arleW = 15.0, arleH = r3(arleW * 180 / 826);
  const arlePoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(arleBlob, arleW * MM, arleH * MM, 0.5, 0.3, 0, 0, true, false);
  // Layer 4 image extends from startX_top to startX_top - arleW -> X_bot = [88 - startX_top, 88 - startX_top + arleW]
  // Centered at X_bot = 37.0 -> x_bot_left = 29.5 -> startX_top = 88.0 - 29.5 = 58.5!
  await eda.pcb_PrimitiveImage.create((88.0 - (37.0 - arleW / 2)) * MM, (6.0 + arleH) * MM, arlePoly, 4, arleW * MM, arleH * MM, 0, false, false);
  createdImg++;

  // JLCJLCJLCJLC order number quarantine box
  await botLine(29.5, 4.1, 44.5, 4.1, 0.15);
  await botLine(29.5, 1.8, 44.5, 1.8, 0.15);
  await botLine(29.5, 1.8, 29.5, 4.1, 0.15);
  await botLine(44.5, 1.8, 44.5, 4.1, 0.15);
  await botTxt(37.0, 2.95, "JLCJLCJLCJLC", 0.95, 0.16, 5, 0);

  await sleep(500);
  // Check DRC & verify copper fingerprint
  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  let totalErrors = 0;
  const nonConn = [];
  for (const cat of arr(drcRaw)) {
    const cname = String(cat?.name || "");
    for (const sub of arr(cat?.list)) {
      const items = arr(sub?.list);
      totalErrors += items.length;
      for (const it of items) nonConn.push({ cat: cname, sub: String(sub?.name || ""), pos_mm: it?.pos ? { x: r3(it.pos.x*0.254), y: r3(it.pos.y*0.254) } : null });
    }
  }

  const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
    .filter((l) => [1,2,15,16].includes(l.getState_Layer?.()))
    .map((l) => [
      String(l.getState_Net?.() || ""), l.getState_Layer(),
      r3(l.getState_LineWidth() * MIL),
      r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL),
      r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL),
    ]).sort();
  const vias = arr(await eda.pcb_PrimitiveVia.getAll())
    .map((v) => [
      String(v.getState_Net?.() || ""),
      r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL),
      r3((v.getState_Diameter?.() || 0) * MIL),
      r3((v.getState_HoleDiameter?.() || 0) * MIL),
    ]).sort();
  const pours = arr(await eda.pcb_PrimitivePour.getAll())
    .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.()])
    .sort();

  if (totalErrors === 0) await eda.pcb_Document.save();

  // Capture live EasyEDA rendered screenshot!
  let renderB64 = null;
  try {
    await eda.pcb_Document.zoomToBoardOutline();
    await sleep(600);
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

  return { createdStr, createdLine, createdImg, totalErrors, nonConn, canon: { tracks, vias, pours }, renderB64 };
`, { pcbUuid: REF.pcbUuid, adxB64, arleB64 });

const curSha = sha256Obj(res.canon);
const copperUnchanged = curSha === P6_VER.phase6_copper_lock_sha256;
if (res.renderB64) {
  fs.writeFileSync(path.join(ROOT, "outputs/p7_s2_easyeda_render.png"), Buffer.from(res.renderB64, "base64"));
}
console.log(JSON.stringify({
  createdStr: res.createdStr,
  createdLine: res.createdLine,
  createdImg: res.createdImg,
  totalErrors: res.totalErrors,
  nonConn: res.nonConn,
  copperUnchanged,
  curSha,
  hasRender: !!res.renderB64,
}, null, 2));
if (!copperUnchanged) {
  console.error("ERROR: Copper fingerprint changed!");
  process.exit(1);
}
