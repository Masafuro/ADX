#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 4 (4_preplace): Apply 8858 v0.2 Outline (R=4.0mm), 4x M3 NPTH, 8x Locked Prohibited Areas,
 * DocumentLayer Guides, and 41 PCB Footprints (CORE-CX5_v2).
 *
 * Strictly NO copper routing (0 tracks, 0 vias, 0 copper pours).
 * Preserves all Gate 3 pcb_Drc rules (9 NetClasses, USB_FS diff pair, 40 NetColors, Safe Spacing).
 * Runs live unrouted PCB DRC, reads back exact world coordinates, exports EasyEDA native 2D PNG,
 * and attempts a 3D orientation preview check (for F-03: CN1001/SW0801/SW0901).
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const PLAN_PATH = path.join(ROOT, "4_preplace/preplace_plan.json");
const OUT_REPORT = path.join(ROOT, "4_preplace/preplace_report.json");
const OUT_PNG = path.join(ROOT, "4_preplace/preplace_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const plan = JSON.parse(fs.readFileSync(PLAN_PATH, "utf8"));

// R9 Freshness Guard
if (JSON.stringify(projectRef.source_sheets_sha256) !== JSON.stringify(plan.source_sheets_sha256)) {
  console.error("ANDON ABORT: source_sheets_sha256 mismatch between project_ref.json and preplace_plan.json!");
  process.exit(1);
}

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 240000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_preplace_${Date.now()}.js`);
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

console.log("[MCP] Opening isolated EasyEDA CLI session...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
console.log(`[MCP] Session opened: ${session}`);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { projectUuid, pcbUuid, plan } = INPUT;

    await eda.dmt_Project.openProject(projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);

    // 1. Idempotent cleanup: prior Board Outline (L11), DocumentLayer guides (L13), MH* pads, PROHIBIT regions
    const existingPolys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
    const delPolyIds = existingPolys.filter((pl) => [11, 13].includes(pl.getState_Layer?.())).map((pl) => pl.getState_PrimitiveId());
    if (delPolyIds.length) {
      try { await eda.pcb_PrimitivePolyline.delete(delPolyIds); } catch {}
    }
    const existingStrings = (await eda.pcb_PrimitiveString?.getAll?.()) || [];
    const delStrIds = existingStrings.filter((s) => s.getState_Layer?.() === 13).map((s) => s.getState_PrimitiveId());
    if (delStrIds.length) {
      try { await eda.pcb_PrimitiveString.delete(delStrIds); } catch {}
    }
    const existingPads = (await eda.pcb_PrimitivePad.getAll()) || [];
    const oldMhIds = existingPads.filter((pd) => String(pd.getState_PadNumber?.() || "").startsWith("MH")).map((pd) => pd.getState_PrimitiveId());
    if (oldMhIds.length) {
      try { await eda.pcb_PrimitivePad.delete(oldMhIds); } catch {}
    }
    const existingRegions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const oldProhibitIds = existingRegions.map((rg) => rg.getState_PrimitiveId());
    if (oldProhibitIds.length) {
      try { await eda.pcb_PrimitiveRegion.delete(oldProhibitIds); } catch {}
    }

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

    // 2. Draw exact 8858 v0.2 Board Outline (88.0 x 58.0 mm, R=4.0 mm corners)
    const W = plan.mechanical.width_mm;
    const H = plan.mechanical.height_mm;
    const R = plan.mechanical.corner_radius_mm || 4.0;
    const SEG = 20;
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
    const outlineObj = await eda.pcb_PrimitivePolyline.create("", 11, toPoly(outlinePts), 10, false);

    // 3. Create 4x M3 NPTH Mounting Holes (Phi 3.30 mm, metallization=false, locked=true)
    const holeResults = [];
    for (const mh of plan.mechanical.m3_mounting_holes) {
      const hx = snap(mh.x_mm * MM);
      const hy = snap(mh.y_mm * MM);
      const hd = snap(mh.drill_mm * MM);
      let ok = false, padId = null, err = null;
      try {
        const hObj = await eda.pcb_PrimitivePad.create(
          12, mh.name, hx, hy, 0, ["ELLIPSE", hd, hd], "", ["ROUND", hd], 0, 0, 0, false
        );
        if (hObj) {
          padId = hObj.getState_PrimitiveId();
          try { await eda.pcb_PrimitivePad.modify(padId, { metallization: false, plated: false, primitiveLock: true }); } catch {}
          ok = true;
        }
      } catch (e) { err = String(e?.message || e); }
      holeResults.push({ name: mh.name, ok, padId, err });
    }

    // 4. Create 8x Standard 8858 v0.2 Multi-Layer Prohibited Areas (locked=true)
    const ALL_PROHIBIT = [2, 5, 6, 7, 8];
    const COPPER_PROHIBIT = [5, 6, 7, 8];
    const mkCornerProhibit = (corner) => {
      const pts = [];
      const N = 20;
      if (corner === "BL") {
        for (let i = 0; i <= N; i++) { const a = Math.PI + (Math.PI / 2) * (i / N); pts.push([R + R * Math.cos(a), R + R * Math.sin(a)]); }
        pts.push([11, 0], [11, 6]);
        for (let i = 0; i <= N; i++) { const a = (Math.PI / 2) * (i / N); pts.push([6 + 5 * Math.cos(a), 6 + 5 * Math.sin(a)]); }
        pts.push([0, 11], pts[0]);
      } else if (corner === "BR") {
        for (let i = 0; i <= N; i++) { const a = -Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([W - R + R * Math.cos(a), R + R * Math.sin(a)]); }
        pts.push([W, 11], [W - 6, 11]);
        for (let i = 0; i <= N; i++) { const a = Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([W - 6 + 5 * Math.cos(a), 6 + 5 * Math.sin(a)]); }
        pts.push([W - 11, 0], pts[0]);
      } else if (corner === "TR") {
        for (let i = 0; i <= N; i++) { const a = (Math.PI / 2) * (i / N); pts.push([W - R + R * Math.cos(a), H - R + R * Math.sin(a)]); }
        pts.push([W - 11, H], [W - 11, H - 6]);
        for (let i = 0; i <= N; i++) { const a = Math.PI + (Math.PI / 2) * (i / N); pts.push([W - 6 + 5 * Math.cos(a), H - 6 + 5 * Math.sin(a)]); }
        pts.push([W, H - 11], pts[0]);
      } else if (corner === "TL") {
        for (let i = 0; i <= N; i++) { const a = Math.PI / 2 + (Math.PI / 2) * (i / N); pts.push([R + R * Math.cos(a), H - R + R * Math.sin(a)]); }
        pts.push([0, H - 11], [6, H - 11]);
        for (let i = 0; i <= N; i++) { const a = 1.5 * Math.PI + (Math.PI / 2) * (i / N); pts.push([6 + 5 * Math.cos(a), H - 6 + 5 * Math.sin(a)]); }
        pts.push([11, H], pts[0]);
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
    const prohibitResults = [];
    for (const sp of prohibitSpecs) {
      let ok = false, locked = false, err = null;
      try {
        const rg = await eda.pcb_PrimitiveRegion.create(12, sp.poly, sp.rules, sp.name, 10);
        if (rg) {
          const rid = rg.getState_PrimitiveId();
          ok = true;
          try {
            await eda.pcb_PrimitiveRegion.modify(rid, { primitiveLock: true });
            const rb = await eda.pcb_PrimitiveRegion.get(rid);
            locked = Boolean(rb?.getState_PrimitiveLock?.());
          } catch {}
        }
      } catch (e) { err = String(e?.message || e); }
      prohibitResults.push({ name: sp.name, ok, locked, err });
    }

    // 5. DocumentLayer (L13) non-Gerber designer guides
    const docLine = async (pts, wMm = 0.15) => {
      await eda.pcb_PrimitivePolyline.create("", 13, toPoly(pts), snap(wMm * MM), false);
    };
    const docTxt = async (x, y, text, hMm = 1.1) => {
      await eda.pcb_PrimitiveString.create(13, snap(x * MM), snap(y * MM), text, "default", snap(hMm * MM), snap(0.15 * MM), 5, 0, false, 0, false, false);
    };
    await docLine([[11.0, -1.0], [77.0, -1.0]], 0.15);
    await docLine([[11.0, -1.5], [77.0, -1.5]], 0.12);
    await docTxt(44.0, -3.2, "I/O EDGE 66mm | USB-C PROTRUSION +1.0..+1.5mm", 1.1);
    await docLine([[31.0, 35.5], [57.0, 35.5], [57.0, 44.0], [31.0, 44.0], [31.0, 35.5]], 0.12);
    await docTxt(44.0, 34.4, "RESERVE: 90-deg IDC PINOUT STRIP", 0.9);
    await docLine([[37.0, 14.0], [51.0, 14.0], [51.0, 17.0], [37.0, 17.0], [37.0, 14.0]], 0.10);

    // 6. Place all 41 PCB footprints on Top Layer (lock CN1001 hard)
    const allComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const compByDes = {};
    for (const c of allComps) compByDes[c.getState_Designator()] = c;

    const placeResults = [];
    for (const p of plan.placements) {
      const c = compByDes[p.ref];
      if (!c) {
        placeResults.push({ ref: p.ref, ok: false, err: "Component not found on PCB" });
        continue;
      }
      const cid = c.getState_PrimitiveId();
      const modOk = await eda.pcb_PrimitiveComponent.modify(cid, {
        x: snap(p.x * MM),
        y: snap(p.y * MM),
        rotation: p.rot,
        layer: 1,
        primitiveLock: p.lock === "hard",
      });
      placeResults.push({ ref: p.ref, ok: Boolean(modOk), x_mm: p.x, y_mm: p.y, rot: p.rot, lock: p.lock });
    }

    await eda.pcb_Document.save();
    await sleep(3000);

    // 7. Verify zero copper routing & Gate 3 rule preservation
    const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];

    // 8. Live Unrouted PCB DRC Check
    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnDrcErrors = [];
    let unroutedCount = 0;
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) unroutedCount += (sub.list || []).length;
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnDrcErrors.push({
            cat: cat.name,
            sub: sub.name,
            rule: item.ruleName,
            obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
            obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            param: item.explanation?.param || null,
          });
        }
      }
    }

    // 9. Read back exact world positions of all 41 footprints & pads
    const placedReadback = [];
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const cid = c.getState_PrimitiveId();
      const des = c.getState_Designator();
      const cx = +(c.getState_X() * 0.0254).toFixed(3);
      const cy = +(c.getState_Y() * 0.0254).toFixed(3);
      const crot = c.getState_Rotation();
      const locked = Boolean(c.getState_PrimitiveLock?.());
      const pins = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
      const padList = pins.map((pin) => ({
        num: String(pin.getState_PadNumber()),
        net: pin.getState_Net?.() || "",
        x_mm: +(pin.getState_X() * 0.0254).toFixed(3),
        y_mm: +(pin.getState_Y() * 0.0254).toFixed(3),
        layer: pin.getState_Layer?.(),
      }));
      placedReadback.push({ ref: des, x_mm: cx, y_mm: cy, rot: crot, layer: c.getState_Layer(), locked, pads: padList });
    }
    placedReadback.sort((a, b) => a.ref.localeCompare(b.ref, undefined, { numeric: true }));

    // 10. Export EasyEDA native 2D PCB view PNG
    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    };
    let pngBase64 = null, pngMethod = null;
    try {
      if (eda.dmt_EditorControl?.zoomToRegion) {
        await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -220);
      }
      await sleep(1200);
      if (eda.dmt_EditorControl?.getCurrentRenderedAreaImage) {
        const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
        if (imgFile) { pngBase64 = await toB64(imgFile); pngMethod = "dmt_EditorControl.getCurrentRenderedAreaImage"; }
      }
    } catch (e) { pngMethod = "ERR: " + String(e?.message || e); }

    // 11. Check available 3D / manufacture export methods
    const mfgMethods = Object.keys(eda.pcb_ManufactureData || {});
    const editorMethods = Object.keys(eda.dmt_EditorControl || {});

    return {
      outlineOk: Boolean(outlineObj),
      holeResults,
      prohibitResults,
      placedCount: placeResults.filter((x) => x.ok).length,
      placeErrors: placeResults.filter((x) => !x.ok),
      copperTrackCount: copperLines.length,
      viaCount: vias.length,
      preservedNetClassCount: Array.isArray(readbackClasses) ? readbackClasses.length : Object.keys(readbackClasses || {}).length,
      preservedDiffPairCount: Array.isArray(readbackDiffs) ? readbackDiffs.length : Object.keys(readbackDiffs || {}).length,
      unroutedAirwireCount: unroutedCount,
      liveNonConnDrcErrorCount: nonConnDrcErrors.length,
      liveNonConnDrcErrors: nonConnDrcErrors.slice(0, 40),
      pngMethod,
      pngBase64,
      mfgMethods,
      editorMethods,
      placedReadback,
    };
    `,
    {
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
      plan,
    }
  );

  if (res.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(res.pngBase64, "base64"));
    delete res.pngBase64;
    console.log(`Wrote ${OUT_PNG} (via ${res.pngMethod})`);
  } else {
    console.log(`Warning: PNG export returned none (${res.pngMethod})`);
  }

  const report = {
    schema_version: "2.0",
    appliedAt: new Date().toISOString(),
    project: projectRef.projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: res,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== GATE 4 PRE-PLACE SUMMARY (CORE-CX5_v2) ===");
  const prOk = (res.prohibitResults || []).filter((x) => x.ok).length;
  const prLock = (res.prohibitResults || []).filter((x) => x.locked).length;
  console.log(`outlineOk=${res.outlineOk} | M3 holes=${res.holeResults.filter((h) => h.ok).length}/4 | ProhibitedAreas=${prOk}/8 (locked=${prLock})`);
  console.log(`placed=${res.placedCount}/41 | placeErrors=${res.placeErrors.length}`);
  console.log(`No-Routing check: copperTracks=${res.copperTrackCount}, vias=${res.viaCount} | NetClasses=${res.preservedNetClassCount}/9 | DiffPairs=${res.preservedDiffPairCount}/1`);
  console.log(`Unrouted airwires: ${res.unroutedAirwireCount} | Live Non-Connection PCB DRC Errors: ${res.liveNonConnDrcErrorCount}`);
  if (res.liveNonConnDrcErrorCount > 0) {
    console.log("DRC ERRORS:", JSON.stringify(res.liveNonConnDrcErrors.slice(0, 20), null, 2));
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[MCP] Session closed cleanly.");
  } catch (e) {
    console.error("[MCP] Warning: session.close failed:", e.message);
  }
}
