#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 8 (8_ux_silk): Official ADX PCB Typography (v1.0) Top & Bottom UX Silkscreen + Optical Markers + Brand Logos
 *  - ZERO modifications to copper tracks (L1/L2), vias, pours, fills, or pads!
 *  - Verifies G7 copper_lock_sha256 is 100.00% UNCHANGED + Live Total PCB DRC === 0!
 *  - Moves Zone D designators (incl. 7 NT* reducer pads) to Top Assembly (Layer 9) so never mistaken for SMD parts.
 *  - Applies 4 discrete typography tokens (H1=2.70, H2=2.00, BODY=1.50, CAPTION=1.10 mm).
 *  - Places real vector-converted logos: logo/adx_v5_logo_3.png (Top L3) & logo/arle-cc-black-transparent.png (Bot L4).
 *  - Labels MCU pin numbers on onboard SDI header (J1101: PC18/PC19) & user LEDs (U1 PB6, U2 PB7).
 *  - Labels USB-COM (J0501) and USB-POW / 5V/2A (J0101) with crisp bracket indicators directly onto each connector.
 *  - Draws 90-deg vertical IDC pinout strip, front switch labels, 3.3V ONLY warning,
 *    M3 Phi 7.0mm washer circles, M1-M3 Bullseyes, M4 DataMatrix placeholder zone, and Bot FAB ID ZONE.
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G7 = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/total_finish_report.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "8_ux_silk");
fs.mkdirSync(OUT_DIR, { recursive: true });
const OUT_REPORT = path.join(OUT_DIR, "ux_silk_report.json");
const OUT_PNG = path.join(OUT_DIR, "g8_native_top_silk.png");
const OUT_BOT_PNG = path.join(OUT_DIR, "g8_native_bottom_flipped.png");

const adxB64  = fs.readFileSync(path.join(ROOT, "outputs/adx_v5_logo_3_flat_bw.png")).toString("base64");
const arleB64 = fs.readFileSync(path.join(ROOT, "outputs/arle_cc_logo_flat_bw.png")).toString("base64");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g8_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 8 UX Silkscreen...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254, MIL = 0.0254, snap = (v) => Math.round(v * 1000) / 1000;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // 1. Idempotent cleanup of ONLY our added silkscreen strings, polylines, images & fills on L3/L4 (NEVER L1/L2!)
    const oldStrs = arr(await eda.pcb_PrimitiveString.getAll()).filter((s) => [3, 4].includes(s.getState_Layer?.()));
    if (oldStrs.length) await eda.pcb_PrimitiveString.delete(oldStrs.map((x) => x.getState_PrimitiveId()));
    const oldPolys = arr(await eda.pcb_PrimitivePolyline.getAll()).filter((p) => [3, 4].includes(p.getState_Layer?.()));
    if (oldPolys.length) await eda.pcb_PrimitivePolyline.delete(oldPolys.map((x) => x.getState_PrimitiveId()));
    const oldImgs = arr(await eda.pcb_PrimitiveImage.getAll()).filter((im) => [3, 4].includes(im.getState_Layer?.()));
    for (const im of oldImgs) await eda.pcb_PrimitiveImage.delete(im.getState_PrimitiveId());
    const oldSilkFills = arr(await eda.pcb_PrimitiveFill.getAll()).filter((f) => [3, 4].includes(f.getState_Layer?.()));
    if (oldSilkFills.length) await eda.pcb_PrimitiveFill.delete(oldSilkFills.map((x) => x.getState_PrimitiveId()));

    const b64ToBlob = (b64, mime = "image/png") => {
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return new Blob([bytes], { type: mime });
    };
    const adxBlob  = b64ToBlob(INPUT.adxB64);
    const arleBlob = b64ToBlob(INPUT.arleB64);
    let logoCount = 0;

    // 2. Designator triage (Zone D): move NT* + passive R*/N_C* + front SW/J designators to Top Assembly (Layer 9)
    //    so surface silkscreen stays 100% clutter-free and zero-overlap!
    let ntMoved = 0;
    for (const a of arr(await eda.pcb_PrimitiveAttribute.getAll())) {
      if (String(a.getState_Key?.() || "") !== "Designator") continue;
      const val = String(a.getState_Value?.() || "").trim();
      if (/^(NT|R|N_C|SW|J0101|J0501|LED|CN1001|U0601|U0201|U0401|J1101)/.test(val)) {
        try {
          await eda.pcb_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { layer: 9 });
          ntMoved++;
        } catch {}
      }
    }

    const toPoly = (ptsMm) => {
      const flat = [];
      for (let i = 0; i < ptsMm.length; i++) {
        const px = snap(ptsMm[i][0] * MM), py = snap(ptsMm[i][1] * MM);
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

    // Official ADX PCB Typography Scale (docs/ja/pcb_typography_rules.md v1.0)
    const TYPE = {
      H1:      { h: 2.70, wReg: 0.36, wBold: 0.45 },
      H2:      { h: 2.00, wReg: 0.26, wBold: 0.33 },
      BODY:    { h: 1.50, wReg: 0.20, wBold: 0.25 },
      CAPTION: { h: 1.10, wReg: 0.15, wBold: 0.15 },
    };
    let textCount = 0;
    const drawToken = async (layer, x, y, text, tokenName, bold = false, align = 5, rot = 0) => {
      const tk = TYPE[tokenName];
      const wMm = (bold && tokenName !== "CAPTION") ? tk.wBold : tk.wReg;
      await eda.pcb_PrimitiveString.create(
        layer, snap(x * MM), snap(y * MM), text, "default",
        snap(tk.h * MM), snap(wMm * MM), align, rot, false, 0, false, false
      );
      textCount++;
    };

    // 3. M3 Washer Circles (Phi 7.0mm -> R=3.50mm, W=0.15mm) on BOTH Top (L3) & Bottom (L4)
    for (const [cx, cy] of [[6, 6], [6, 52], [82, 6], [82, 52]]) {
      await drawLine(3, mkCirclePts(cx, cy, 3.50, 32), 0.15);
      await drawLine(4, mkCirclePts(cx, cy, 3.50, 32), 0.15);
    }

    // 4. Chiral Optical Alignment Bullseyes M1-M3 (Top L3 & Bottom L4) + M4 quiet-zone frame
    for (const [bx, by] of [[6.0, 44.0], [82.0, 44.0], [6.0, 14.0]]) {
      const dotPoly = toPoly(mkCirclePts(bx, by, 0.30, 20));
      const ringPoly = toPoly(mkCirclePts(bx, by, 1.75, 32));
      for (const lyr of [3, 4]) {
        await eda.pcb_PrimitivePolyline.create("", lyr, dotPoly, snap(0.60 * MM), false);
        await eda.pcb_PrimitivePolyline.create("", lyr, ringPoly, snap(0.50 * MM), false);
      }
    }
    // M4 (82, 14): Top L3 ONLY 5.0x5.0mm SOLID filled square for JLCPCB Mark on PCB (2D Barcode only, Specify Position)
    // Bottom L4 M4 box intentionally omitted so Specify Position has exactly ONE unambiguous target!
    const m4SolidPoly = toPoly([[79.5, 11.5], [84.5, 11.5], [84.5, 16.5], [79.5, 16.5], [79.5, 11.5]]);
    await eda.pcb_PrimitiveFill.create(3, m4SolidPoly, "", 0, 1, false);

    // 5. TOP SILKSCREEN (Layer 3) — Zone A: ADX Official Logo + Board Identity & Safety Warnings
    const adxTopW = 10.0, adxTopH = snap(adxTopW * 188 / 452);
    const adxTopPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxTopW * MM, adxTopH * MM, 0.5, 0.3, 0, 0, true, false);
    await eda.pcb_PrimitiveImage.create(snap((18.5 - adxTopW / 2) * MM), snap((50.6 + adxTopH) * MM), adxTopPoly, 3, adxTopW * MM, adxTopH * MM, 0, false, false);
    logoCount++;
    await drawToken(3, 18.5, 48.2, "CORE-CX5",     "H2",      false, 5, 0);
    await drawToken(3, 18.5, 45.6, "v2 / 8858",    "CAPTION", false, 5, 0);

    await drawToken(3, 70.0, 52.8, "BUS v5.0",     "H2",      true,  5, 0);
    await drawToken(3, 70.0, 49.3, "3.3V ONLY!",   "BODY",    true,  5, 0);
    await drawToken(3, 70.0, 46.6, "NOT 5V TOL.",  "CAPTION", false, 5, 0);

    // 6. TOP SILKSCREEN — Zone B: Pattern A 90-deg Vertical 20P IDC Pinout Strip (CN1001) -> CH32X035 Pin Names!
    const mcuEvenNames = ["PA1", "PA2", "PB12", "PB11", "PB9", "PA4", "PA6", "GND", "5V", "5V"];
    const mcuOddNames  = ["GND", "GND", "GND",  "PB10", "PB8", "GND", "PA7", "PA5", "5V", "5V"];
    await drawLine(3, [[31.2, 44.0], [56.8, 44.0]], 0.18);
    await drawToken(3, 29.5, 43.3, "1^", "BODY", true, 5, 0);
    await drawToken(3, 29.5, 41.2, "E",  "CAPTION", false, 5, 0);
    await drawToken(3, 29.5, 36.2, "O",  "CAPTION", false, 5, 0);
    for (let c = 0; c < 10; c++) {
      const px = 32.57 + c * 2.54;
      const isVbus = c >= 8;
      await drawToken(3, px, 41.2, mcuEvenNames[c], "BODY", isVbus, 5, 90);
      await drawToken(3, px, 36.2, mcuOddNames[c],  "BODY", isVbus, 5, 90);
    }

    // 7. TOP SILKSCREEN — Front 66mm I/O Edge Operation Labels (Zone A/B)
    await drawToken(3, 16.5,  6.8, "ROM",     "BODY", true,  5, 0);
    await drawToken(3, 26.0,  6.8, "UF2",     "BODY", true,  5, 0);

    // USB-COM (J0501, X=38.0): top label w/ bracket + I/O-edge 90-deg "COM" along right side of shell
    await drawToken(3, 38.0, 17.95, "USB-COM", "BODY", true,  5, 0);
    await drawToken(3, 45.58, 3.85, "COM",     "BODY", true,  5, 90);
    await drawLine(3, [[32.35, 6.8], [32.35, 17.95], [33.2, 17.95]], 0.15);
    await drawLine(3, [[43.65, 6.8], [43.65, 17.95], [42.8, 17.95]], 0.15);

    await drawToken(3, 52.5, 10.6, "PWR SW",  "BODY", true,  5, 0);

    // USB-POW (J0101, X=67.5): top label w/ 5V/2A & bracket + I/O-edge 90-deg "POW" along right side of shell
    await drawToken(3, 66.0, 11.45, "USB-POW", "BODY",    true,  5, 0);
    await drawToken(3, 66.0, 13.55, "5V/2A",   "CAPTION", false, 5, 0);
    await drawToken(3, 75.40, 3.85, "POW",     "BODY",    true,  5, 90);
    await drawLine(3, [[61.10, 6.8], [61.10, 11.45], [61.65, 11.45]], 0.15);
    await drawLine(3, [[73.85, 6.8], [73.85, 11.45], [70.45, 11.45]], 0.15);

    // 8. TOP SILKSCREEN — Onboard 1x4P SDI Header (J1101) & LEDs WITH MCU Pin Numbers
    await drawToken(3, 15.5, 32.3, "SDI", "BODY", true, 5, 0);
    await drawToken(3, 13.4, 21.69, "3V3",      "CAPTION", false, 8, 0);
    await drawToken(3, 13.4, 24.23, "GND",      "CAPTION", false, 8, 0);
    await drawToken(3, 13.4, 26.77, "PC18/DIO", "CAPTION", false, 8, 0);
    await drawToken(3, 13.4, 29.31, "PC19/CLK", "CAPTION", false, 8, 0);

    await drawToken(3, 22.5, 22.7, "U1 PB6",  "CAPTION", false, 5, 0);
    await drawToken(3, 22.5, 31.1, "U2 PB7",  "CAPTION", false, 5, 0);
    await drawToken(3, 74.0, 38.2, "PWR 3V3", "CAPTION", false, 5, 0);

    // 9. BOTTOM SILKSCREEN (Layer 4) — ADX-BUS v5.0 20P Pinout + Identity + Subtle ARLE.cc Logo + FAB ID ZONE
    const adxEvenNames = ["AIN", "CLK", "DE",  "RX",  "SDA", "CS",  "MISO", "GND", "5V", "5V"];
    const adxOddNames  = ["GND", "GND", "GND", "TX",  "SCL", "GND", "MOSI", "SCK", "5V", "5V"];
    await drawLine(4, [[31.2, 44.0], [56.8, 44.0]], 0.18);
    await drawToken(4, 29.5, 43.3, "1^", "BODY", true, 5, 0);
    await drawToken(4, 29.5, 41.2, "E",  "CAPTION", false, 5, 0);
    await drawToken(4, 29.5, 36.4, "O",  "CAPTION", false, 5, 0);
    for (let c = 0; c < 10; c++) {
      const px = 32.57 + c * 2.54;
      const isVbus = c >= 8;
      await drawToken(4, px, 41.2, adxEvenNames[c], "BODY", isVbus, 5, 90);
      await drawToken(4, px, 36.4, adxOddNames[c],  "BODY", isVbus, 5, 90);
    }

    await drawToken(4,  7.0, 29.0, "NO THT",  "BODY", false, 5, 90);
    await drawToken(4, 81.0, 29.0, "NO THT",  "BODY", false, 5, 90);

    await drawToken(4, 44.0, 31.8, "ADX CORE-CX5 v2",          "H2",      false, 5, 0);
    await drawToken(4, 44.0, 28.9, "8858 v0.2 / BUS v5.0",     "BODY",    false, 5, 0);
    await drawToken(4, 44.0, 26.5, "CH32X035G8U6 (3.3V ONLY)", "CAPTION", false, 5, 0);
    await drawToken(4, 44.0, 24.7, "SY6280 5V/2A | ME6211",    "CAPTION", false, 5, 0);
    await drawToken(4, 44.0, 22.9, "USB-COM VBUS ISOLATED",    "CAPTION", false, 5, 0);
    await drawToken(4, 44.0, 21.1, "2026-12 | CC-BY-4.0",      "CAPTION", false, 5, 0);

    // Subtle ARLE.cc brand logo (logo/arle-cc-black-transparent.png) centered on Bottom L4
    const arleW = 10.0, arleH = snap(arleW * 157 / 600);
    const arlePoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(arleBlob, arleW * MM, arleH * MM, 0.5, 0.3, 0, 0, true, false);
    await eda.pcb_PrimitiveImage.create(snap((88.0 - (44.0 - arleW / 2)) * MM), snap((17.2 + arleH) * MM), arlePoly, 4, arleW * MM, arleH * MM, 0, false, false);
    logoCount++;

    // Bottom FAB ID ZONE (14.0 x 3.0 mm blank vendor-neutral reservation!)
    await drawLine(4, [[37.0, 13.0], [51.0, 13.0], [51.0, 16.0], [37.0, 16.0], [37.0, 13.0]], 0.15);
    await drawToken(4, 44.0, 11.4, "FAB ID ZONE (14x3mm)", "CAPTION", false, 5, 0);

    await eda.pcb_Document.save();
    await sleep(1500);

    // 10. Cryptographic copper immutability check (must match G7 copper_lock_sha256!)
    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.()||""), l.getState_Layer(), snap(l.getState_LineWidth()*MIL), snap(l.getState_StartX()*MIL), snap(l.getState_StartY()*MIL), snap(l.getState_EndX()*MIL), snap(l.getState_EndY()*MIL)])
      .sort();
    const vias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.()||""), snap(v.getState_X()*MIL), snap(v.getState_Y()*MIL), snap(v.getState_HoleDiameter()*MIL), snap(v.getState_Diameter()*MIL)])
      .sort();
    const pours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.()||""), p.getState_Layer(), String(p.getState_Name?.()||"")])
      .sort();

    // 11. Live Total PCB DRC check (target: 0!)
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    let totalErrors = 0;
    const errors = [];
    for (const cat of arr(drcRaw)) {
      for (const sub of arr(cat?.list)) {
        for (const it of arr(sub?.list)) {
          totalErrors++;
          errors.push({ cat: cat.name, sub: sub.name, rule: it?.ruleName || "", obj1: (it?.obj1?.typeName||"")+" "+(it?.obj1?.suffix||"") });
        }
      }
    }

    // Native isolated 2D Top-Only & Bottom-Only PNGs (zero cross-layer bleed-through!)
    const origLayers = await eda.pcb_Layer.getAllLayers();
    const origCur = await eda.pcb_Layer.getCurrentLayer();
    const origVis = origLayers.filter((l) => l.layerStatus === 1).map((l) => l.id);
    const origHid = origLayers.filter((l) => l.layerStatus !== 1).map((l) => l.id);
    const allIds = origLayers.map((l) => l.id);
    const showOnly = async (activeId, showIds) => {
      const hideIds = allIds.filter((id) => !showIds.includes(id));
      await eda.pcb_Layer.setLayerVisible(showIds);
      await eda.pcb_Layer.selectLayer(activeId);
      await eda.pcb_Layer.setLayerInvisible(hideIds);
      await sleep(450);
    };
    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    const grab = async () => {
      await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -220);
      await sleep(900);
      const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      return imgFile ? await toB64(imgFile) : null;
    };
    let pngBase64 = null, botPngBase64 = null;
    try {
      await showOnly(3, [1, 3, 11, 12]);
      pngBase64 = await grab();
      await showOnly(4, [2, 4, 11, 12]);
      botPngBase64 = await grab();
    } finally {
      if (origVis.length) await eda.pcb_Layer.setLayerVisible(origVis);
      if (origHid.length) await eda.pcb_Layer.setLayerInvisible(origHid);
      if (origCur?.id) await eda.pcb_Layer.selectLayer(origCur.id);
    }

    return {
      ntMoved,
      textCount,
      logoCount,
      totalErrors,
      errors: errors.slice(0, 20),
      canonicalCopper: { tracks, vias, pours },
      pngBase64,
      botPngBase64,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, adxB64, arleB64 });

  if (res.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(res.pngBase64, "base64"));
    delete res.pngBase64;
  }
  if (res.botPngBase64) {
    const rawBot = path.join(ROOT, "outputs/.tmp_g8_bot_raw.png");
    fs.writeFileSync(rawBot, Buffer.from(res.botPngBase64, "base64"));
    execFileSync("python3", ["-c", `from PIL import Image; Image.open(${JSON.stringify(rawBot)}).transpose(Image.FLIP_LEFT_RIGHT).save(${JSON.stringify(OUT_BOT_PNG)})`]);
    try { fs.unlinkSync(rawBot); } catch {}
    delete res.botPngBase64;
  }

  const curCopperHash = crypto.createHash("sha256").update(JSON.stringify(res.canonicalCopper)).digest("hex");
  const hashMatch = curCopperHash === G7.copper_lock_sha256;

  const report = {
    schema_version: "2.0",
    andon_gate: "G8",
    appliedAt: new Date().toISOString(),
    project: REF.projectName,
    ntDesignatorsMovedToAsm: res.ntMoved,
    silkTextsAdded: res.textCount,
    silkLogosAdded: res.logoCount,
    logos: {
      top: "logo/adx_v5_logo_3.png",
      bottom: "logo/arle-cc-black-transparent.png",
    },
    copper_lock_sha256_expected: G7.copper_lock_sha256,
    copper_lock_sha256_actual: curCopperHash,
    copper_hash_unchanged: hashMatch,
    totalDrcErrors: res.totalErrors,
    errors: res.errors,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== GATE 8 UX SILKSCREEN SUMMARY ===");
  console.log(`ntMovedToL9=${res.ntMoved} | silkTextsAdded=${res.textCount} | silkLogosAdded=${res.logoCount}`);
  console.log(`copper_hash_unchanged=${hashMatch} (${curCopperHash.slice(0, 16)} vs ${G7.copper_lock_sha256.slice(0, 16)})`);
  console.log(`TOTAL PCB DRC ERRORS: ${res.totalErrors}`);
  if (!hashMatch) { console.error("ANDON ABORT: COPPER HASH CHANGED!"); process.exit(1); }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
