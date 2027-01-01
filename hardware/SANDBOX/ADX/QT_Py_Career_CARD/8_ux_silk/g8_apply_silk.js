
const sleep = ms => new Promise(r => setTimeout(r, ms));
const MM = 1000 / 25.4, MIL = 0.0254, snap = v => Math.round(v * 1000) / 1000;
const arr = x => Array.isArray(x) ? x : [];

// 1. Idempotent cleanup of ONLY silkscreen primitives on L3/L4 (NEVER touch L1/L2 copper!)
const oldStrs = arr(await eda.pcb_PrimitiveString.getAll()).filter(s => [3, 4].includes(s.getState_Layer?.()));
if (oldStrs.length) await eda.pcb_PrimitiveString.delete(oldStrs.map(x => x.getState_PrimitiveId()));
const oldPolys = arr(await eda.pcb_PrimitivePolyline.getAll()).filter(p => [3, 4].includes(p.getState_Layer?.()));
if (oldPolys.length) await eda.pcb_PrimitivePolyline.delete(oldPolys.map(x => x.getState_PrimitiveId()));
const oldImgs = arr(await eda.pcb_PrimitiveImage.getAll()).filter(im => [3, 4].includes(im.getState_Layer?.()));
for (const im of oldImgs) await eda.pcb_PrimitiveImage.delete(im.getState_PrimitiveId());
const oldFills = arr(await eda.pcb_PrimitiveFill.getAll()).filter(f => [3, 4].includes(f.getState_Layer?.()));
if (oldFills.length) await eda.pcb_PrimitiveFill.delete(oldFills.map(x => x.getState_PrimitiveId()));

// 2. Zone D Designator Triage: move ALL 16 component RefDes to Top Assembly (Layer 9)
let movedRef = 0;
for (const a of arr(await eda.pcb_PrimitiveAttribute.getAll())) {
  if (String(a.getState_Key?.() || "") !== "Designator") continue;
  try {
    await eda.pcb_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { layer: 9 });
    movedRef++;
  } catch {}
}

const b64ToBlob = (b64, mime = "image/png") => {
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new Blob([bytes], { type: mime });
};
const adxBlob  = b64ToBlob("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");
const arleBlob = b64ToBlob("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");

const toPoly = ptsMm => {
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
const drawRect = async (layer, x0, y0, x1, y1, wMm = 0.15) => {
  await drawLine(layer, [[x0,y0],[x1,y0],[x1,y1],[x0,y1],[x0,y0]], wMm);
};
const drawDashedRect = async (layer, x0, y0, x1, y1, dash = 1.2, gap = 0.8, wMm = 0.15) => {
  const seg = async (ax, ay, bx, by) => {
    const L = Math.hypot(bx-ax, by-ay);
    const ux = (bx-ax)/L, uy = (by-ay)/L;
    for (let d = 0; d < L; d += dash + gap) {
      const d2 = Math.min(L, d + dash);
      await drawLine(layer, [[ax + ux*d, ay + uy*d], [ax + ux*d2, ay + uy*d2]], wMm);
    }
  };
  await seg(x0,y0,x1,y0); await seg(x1,y0,x1,y1); await seg(x1,y1,x0,y1); await seg(x0,y1,x0,y0);
};

// Official ADX PCB Typography 4-Token Scale (docs/ja/pcb_typography_rules.md v1.0)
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
for (const [cx, cy] of [[6,6],[6,52],[82,6],[82,52]]) {
  await drawLine(3, mkCirclePts(cx, cy, 3.50, 32), 0.15);
  await drawLine(4, mkCirclePts(cx, cy, 3.50, 32), 0.15);
}

// 4. 8858 v0.2 Chiral Optical Bullseyes M1-M3 (Top L3 & Bottom L4) + M4 Solid 2D Target (Top L3 ONLY)
for (const [bx, by] of [[6.0, 44.0], [82.0, 44.0], [6.0, 14.0]]) {
  const dotPoly = toPoly(mkCirclePts(bx, by, 0.30, 20));
  const ringPoly = toPoly(mkCirclePts(bx, by, 1.75, 32));
  for (const lyr of [3, 4]) {
    await eda.pcb_PrimitivePolyline.create("", lyr, dotPoly, snap(0.60 * MM), false);
    await eda.pcb_PrimitivePolyline.create("", lyr, ringPoly, snap(0.50 * MM), false);
  }
}
const m4SolidPoly = toPoly([[79.5, 11.5], [84.5, 11.5], [84.5, 16.5], [79.5, 16.5], [79.5, 11.5]]);
await eda.pcb_PrimitiveFill.create(3, m4SolidPoly, "", 0, 1, false);

// ========================= 5. TOP SILKSCREEN (Layer 3) =========================
// 5a. Top-Left Brand Gallery (ADX v5 logo + QT Py CARRIER + ADX-BUS v5.0 v1.0)
const adxW = 11.6, adxH = snap(adxW * 188 / 452);
const adxPoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(adxBlob, adxW * MM, adxH * MM, 0.5, 0.3, 0, 0, true, false);
await eda.pcb_PrimitiveImage.create(snap(11.6 * MM), snap((51.4 + adxH) * MM), adxPoly, 3, adxW * MM, adxH * MM, 0, false, false);
await drawToken(3, 19.6, 49.0, "QT Py CARRIER",    "BODY",    true,  5, 0);
await drawToken(3, 19.0, 46.5, "ADX-BUS v5.0 v1.0", "CAPTION", false, 5, 0);

// 5b. CN0101 Pin 1 Marker (P1 + crisp vector up-triangle)
await drawToken(3, 29.0, 45.73, "P1", "BODY", true, 5, 0);
await drawLine(3, [[30.4, 45.25], [31.2, 45.25], [30.8, 46.15], [30.4, 45.25]], 0.18);

// 5c. J0401 (1x16P) 90-deg Vertical Functional Labels (Body 1.50mm, centered at Y=41.9 -> spans Y=39.9..43.9, clear of J0401 & CN0101!)
const j0401Top = ["GND","AIN","CLK","DE","TX","RX","SCL","SDA","GND","CS","MO","MI","SCK","3V3","5V","GND"];
for (let i = 0; i < 16; i++) {
  const px = 12.25 + i * 2.54;
  const lbl = j0401Top[i];
  const isPwr = (lbl === "5V" || lbl === "3V3" || lbl === "GND");
  await drawToken(3, px, 42.1, lbl, "BODY", isPwr, 5, 90);
}
for (const divX of [13.52, 31.30, 33.84, 44.00, 49.08]) {
  await drawLine(3, [[divX, 39.7], [divX, 41.3]], 0.15);
}

// 5d. Left 229-Hole Proto Area — Left-edge row ticks only (1, 5, 10, 14)
for (const [r, rlbl] of [[0,"1"], [4,"5"], [9,"10"], [13,"14"]]) {
  await drawToken(3, 10.0, 2.901 + r * 2.54, rlbl, "CAPTION", false, 5, 0);
}

// 5e. Front STEMMA QT (J0301)
await drawToken(3, 50.6, 7.8, "QT I2C", "CAPTION", false, 5, 0);

// 5f. Right QT Py Slot ("Before-Insert UI" — hidden when QT Py is mounted!)
await drawDashedRect(3, 57.1, 0.7, 74.9, 20.8, 1.3, 0.8, 0.15);
await drawToken(3, 66.0, 15.8, "QT PY",   "H2",      true,  5, 0);
await drawToken(3, 66.0, 13.0, "ONLY",    "BODY",    true,  5, 0);
await drawToken(3, 66.0, 10.6, "NO XIAO", "CAPTION", false, 5, 0);
await drawToken(3, 66.0,  2.5, "USB-C",   "BODY",    true,  5, 0);
// Crisp vector down-arrows flanking USB-C
await drawLine(3, [[62.1, 2.9], [62.9, 2.9], [62.5, 2.0], [62.1, 2.9]], 0.18);
await drawLine(3, [[69.1, 2.9], [69.9, 2.9], [69.5, 2.0], [69.1, 2.9]], 0.18);

// 5g. Finger Clearance Zone ("Always-Visible UI" — crisp power limit box)
await drawRect(3, 57.6, 22.8, 74.4, 27.2, 0.18);
await drawToken(3, 66.0, 25.0, "5V 500mA MAX", "BODY", true, 5, 0);

// 5h. Functional-only labels for LEDs, PTC, and optional DNP I2C PU
await drawToken(3, 71.0, 45.2, "5V",     "BODY",    true,  5, 0);
await drawToken(3, 75.0, 45.2, "3V3",    "BODY",    true,  5, 0);
await drawToken(3, 66.5, 29.8, "I2C PU", "CAPTION", false, 5, 0);
await drawToken(3, 58.5, 31.1, "750mA",  "CAPTION", false, 5, 0);

// ========================= 6. BOTTOM SILKSCREEN (Layer 4) =========================
// Helper: convert Back-View X (xB: 0=left when looking at back, 88=right) -> PCB-Top X (88 - xB)
const XB = xB => snap(88.0 - xB);

// 6a. Backside J0401 (1x16P) Logical Pin IDs (Body 1.50mm, 90-deg vertical!)
const j0401Bot = ["G","P1","P2","P3","P4","P5","P6","P7","G","P8","P9","P10","P11","3V","5V","G"];
for (let i = 0; i < 16; i++) {
  const px = 12.25 + i * 2.54;  // already PCB-Top X!
  const lbl = j0401Bot[i];
  const isPwr = (lbl === "5V" || lbl === "3V" || lbl === "G");
  await drawToken(4, px, 42.1, lbl, "BODY", isPwr, 5, 90);
}
// CN0101 Pin 1 back marker (at X_pcb=30.0 -> right of CN0101.1 when viewed from back!)
await drawToken(4, 29.0, 45.73, "P1", "BODY", true, 5, 0);
await drawLine(4, [[30.4, 45.25], [31.2, 45.25], [30.8, 46.15], [30.4, 45.25]], 0.18);

// 6b. Backside Test Pad Labels (TP_5V/3V/G at X_pcb=79.5 -> X_back=8.5; label at X_back=5.2 -> X_pcb=82.8!)
await drawToken(4, XB(5.2), 30.0, "5V",  "BODY", true, 5, 0);
await drawToken(4, XB(5.2), 26.0, "3V3", "BODY", true, 5, 0);
await drawToken(4, XB(5.2), 22.0, "GND", "BODY", true, 5, 0);

// 6c. ARLE.cc D3 Icon Lockup on Bottom L4 (X_back = 11.6 .. 31.2 -> width 19.6mm x height 3.96mm!)
const arleW = 19.6, arleH = snap(arleW * 182 / 900);
const arlePoly = await eda.pcb_MathPolygon.convertImageToComplexPolygon(arleBlob, arleW * MM, arleH * MM, 0.5, 0.3, 0, 0, true, false);
// Layer 4 image anchor: X = XB(11.6) = 76.4mm (right edge in Top coords = left edge in Back view!), Y = top edge (51.3 + arleH)
await eda.pcb_PrimitiveImage.create(snap(XB(11.6) * MM), snap((51.3 + arleH) * MM), arlePoly, 4, arleW * MM, arleH * MM, 0, false, false);
await drawToken(4, XB(21.4), 49.0, "QT Py CARRIER v1.0",       "BODY",    true,  5, 0);
await drawToken(4, XB(21.4), 46.6, "ADX-BUS v5.0 CC-BY-SA 4.0", "CAPTION", false, 5, 0);

// 6d. Compact QT Py <-> ADX-BUS Cheat Sheet Table (X_back = 11.6..31.6 -> X_pcb = 56.4..76.4, Y = 14.2..40.6!)
await drawRect(4, XB(31.6), 14.2, XB(11.6), 40.6, 0.16);
await drawLine(4, [[XB(31.6), 37.4], [XB(11.6), 37.4]], 0.15);
await drawLine(4, [[XB(21.1), 14.2], [XB(21.1), 37.4]], 0.15);
await drawToken(4, XB(21.6), 39.0, "QT Py <-> ADX-BUS", "BODY", true, 5, 0);

const leftCol  = ["A0 P1 AIN", "A1 P2 CLK", "A2 P3 DE", "A3 P8 CS", "SDA P7 SDA", "SCL P6 SCL", "TX P4 TX"];
const rightCol = ["5V VBUS", "GND GND", "3V LOC 3V", "MO P9 MO", "MI P10 MI", "SCK P11 CK", "RX P5 RX"];
for (let idx = 0; idx < 7; idx++) {
  const yy = snap(35.6 - idx * 3.25);
  await drawToken(4, XB(16.35), yy, leftCol[idx],  "CAPTION", false, 5, 0);
  await drawToken(4, XB(26.35), yy, rightCol[idx], "CAPTION", false, 5, 0);
}
await drawToken(4, XB(21.6), 11.4, "3V3 LOCAL ONLY (NOT BUS)", "CAPTION", false, 5, 0);

// 6e. Backside STEMMA QT Pinout cleanly inside J0301 pocket (X_pcb = 50.6)
await drawToken(4, 50.6, 6.8, "QT I2C", "CAPTION", false, 5, 0);
await drawToken(4, 50.6, 4.4, "CL DA",  "CAPTION", false, 5, 0);
await drawToken(4, 50.6, 2.4, "3V  G",  "CAPTION", false, 5, 0);

// 6f. Backside FAB ID ZONE (X_back = 14.6..28.6 -> X_pcb = 59.4..73.4, Y = 2.4..5.9): 100% BLANK per pcb_typography_rules.md §4.4!

// 6g. Compact POWER SPEC Box (X_back = 59.8..75.8 -> X_pcb = 12.2..28.2, Y = 48.2..55.8 -> 3.5mm clear of CN0101!)
await drawRect(4, XB(75.8), 48.2, XB(59.8), 55.8, 0.16);
await drawToken(4, XB(67.8), 54.0, "POWER SPEC",       "BODY",    true,  5, 0);
await drawToken(4, XB(67.8), 51.6, "USB 5V PTC 750mA", "CAPTION", false, 5, 0);
await drawToken(4, XB(67.8), 49.5, "BUS OUT <= 350mA", "CAPTION", false, 5, 0);

await eda.pcb_Document.save();
await sleep(1200);

// 7. Cryptographic copper immutability check (MUST match G7 copper_lock_sha256!)
const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
  .filter(l => [1, 2].includes(l.getState_Layer?.()))
  .map(l => [String(l.getState_Net?.()||""), l.getState_Layer(), snap(l.getState_LineWidth()*MIL), snap(l.getState_StartX()*MIL), snap(l.getState_StartY()*MIL), snap(l.getState_EndX()*MIL), snap(l.getState_EndY()*MIL)])
  .sort();
const vias = arr(await eda.pcb_PrimitiveVia.getAll())
  .map(v => [String(v.getState_Net?.()||""), snap(v.getState_X()*MIL), snap(v.getState_Y()*MIL), snap(v.getState_HoleDiameter()*MIL), snap(v.getState_Diameter()*MIL)])
  .sort();
const pours = arr(await eda.pcb_PrimitivePour.getAll())
  .map(p => [String(p.getState_Net?.()||""), p.getState_Layer(), String(p.getState_Name?.()||"")])
  .sort();

// 8. Strict Live Total PCB DRC check (target: 0!)
const drcRaw = await eda.pcb_Drc.check(true, true, true);
let totalErrors = 0;
const errors = [];
for (const cat of arr(drcRaw)) {
  for (const sub of arr(cat?.list)) {
    for (const it of arr(sub?.list)) {
      totalErrors++;
      errors.push({ cat: cat.name, sub: sub.name, rule: it?.ruleName || "", obj1: (it?.obj1?.typeName||"")+" "+(it?.obj1?.suffix||""), obj2: it?.obj2 ? ((it.obj2.typeName||"")+" "+(it.obj2.suffix||"")) : "" });
    }
  }
}

// 9. Capture Isolated Top-Only & Bottom-Only Native EasyEDA Pro PNGs!
const origLayers = await eda.pcb_Layer.getAllLayers();
const origVis = origLayers.filter(l => l.layerStatus === 1).map(l => l.id);
const origHid = origLayers.filter(l => l.layerStatus !== 1).map(l => l.id);
const allIds = origLayers.map(l => l.id);
const showOnly = async (activeId, showIds) => {
  const hideIds = allIds.filter(id => !showIds.includes(id));
  await eda.pcb_Layer.setLayerVisible(showIds);
  await eda.pcb_Layer.selectLayer(activeId);
  await eda.pcb_Layer.setLayerInvisible(hideIds);
  await sleep(500);
};
const toB64 = async fileObj => {
  const buf = await fileObj.arrayBuffer();
  const bytes = new Uint8Array(buf);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
  return btoa(bin);
};
const grab = async () => {
  await eda.dmt_EditorControl.zoomToAllPrimitives();
  await sleep(900);
  const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
  return imgFile ? await toB64(imgFile) : null;
};
let topPngB64 = null, botPngB64 = null;
try {
  await showOnly(3, [1, 3, 11, 12]);
  topPngB64 = await grab();
  await showOnly(4, [2, 4, 11, 12]);
  botPngB64 = await grab();
} finally {
  if (origVis.length) await eda.pcb_Layer.setLayerVisible(origVis);
  if (origHid.length) await eda.pcb_Layer.setLayerInvisible(origHid);
}

return {
  movedRef, textCount, totalErrors,
  errors: errors.slice(0, 15),
  canonicalCopper: { tracks, vias, pours },
  topPngB64, botPngB64
};
