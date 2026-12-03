#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 4 (4_preplace): Apply 8858 Outline, 4x M3 NPTH, 8x §3.1 Prohibited Areas,
 * 17 PCB Footprints, and 598 Parametric Universal Free Pads (Prototype_CARD v1.1).
 *
 * Strictly NO copper routing (0 tracks, 0 vias, 0 copper pours).
 * Preserves all Gate 3 pcb_Drc rules (6 NetClasses, 19 NetColors, Safe Spacing matrix).
 * Runs live unrouted PCB DRC (target: 0 non-Connection errors), reads back exact world coordinates,
 * exports EasyEDA native 2D PCB PNG, and writes 4_preplace/preplace_report.json.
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

    // 1. Idempotent cleanup: remove prior Board Outline, MH*, UIO_*, UTHT_*, USMD_* free pads, and PROHIBIT regions
    const existingPolys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
    for (const pl of existingPolys) {
      if (pl.getState_Layer?.() === 11) {
        try { await eda.pcb_PrimitivePolyline.delete(pl.getState_PrimitiveId()); } catch {}
      }
    }
    const existingPads = (await eda.pcb_PrimitivePad.getAll()) || [];
    const oldFreePadIds = [];
    for (const pd of existingPads) {
      const pnum = String(pd.getState_PadNumber?.() || "");
      if (pnum.startsWith("MH") || pnum.startsWith("UIO_") || pnum.startsWith("UTHT_") || pnum.startsWith("USMD_")) {
        oldFreePadIds.push(pd.getState_PrimitiveId());
      }
    }
    if (oldFreePadIds.length > 0) {
      try { await eda.pcb_PrimitivePad.delete(oldFreePadIds); } catch {
        for (const pid of oldFreePadIds) { try { await eda.pcb_PrimitivePad.delete(pid); } catch {} }
      }
    }

    const existingRegions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const oldProhibitIds = [];
    for (const rg of existingRegions) {
      const rt = rg.getState_RuleType?.() || [];
      if (!Array.isArray(rt) || !rt.includes(9)) {
        oldProhibitIds.push(rg.getState_PrimitiveId());
      }
    }
    if (oldProhibitIds.length > 0) {
      try { await eda.pcb_PrimitiveRegion.delete(oldProhibitIds); } catch {}
    }

    // 2. Draw exact 8858 Board Outline (88.0 x 58.0 mm, C0 square corners, origin (0,0))
    const W = snap(plan.mechanical.width_mm * MM);
    const H = snap(plan.mechanical.height_mm * MM);
    const outlinePoly = eda.pcb_MathPolygon.createPolygon([0, 0, "L", W, 0, W, H, 0, H, 0, 0]);
    const outlineCreated = await eda.pcb_PrimitivePolyline.create("", 11, outlinePoly, 10, false);

    // 3. Create 4x M3 NPTH Mounting Holes (Phi 3.30 mm, metallization=false, locked=true)
    const holeResults = [];
    for (const mh of plan.mechanical.m3_mounting_holes) {
      const hx = snap(mh.x_mm * MM);
      const hy = snap(mh.y_mm * MM);
      const hd = snap(mh.drill_mm * MM);
      let ok = false, err = null, padId = null;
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
      holeResults.push({ name: mh.name, x_mm: mh.x_mm, y_mm: mh.y_mm, drill_mm: mh.drill_mm, ok, padId, err });
    }

    // 4. Create 8x Canonical ADX 8858 §3.1 Multi-Layer Prohibited Areas (locked=true)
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
    const mkRectPoly = (x1, y1, x2, y2) => toPoly([[x1, y1], [x2, y1], [x2, y2], [x1, y2], [x1, y1]]);
    const mkCornerPoly = (corner, Wmm, Hmm, m = 6.0, r = 5.0, segs = 16) => {
      const pts = [];
      const addArc = (cx, cy, degStart, degEnd) => {
        for (let i = 0; i <= segs; i++) {
          const rad = ((degStart + ((degEnd - degStart) * i) / segs) * Math.PI) / 180;
          pts.push([cx + r * Math.cos(rad), cy + r * Math.sin(rad)]);
        }
      };
      const span = m + r;
      if (corner === "BL") { pts.push([0, 0], [span, 0]); addArc(m, m, 0, 90); pts.push([0, span], [0, 0]); }
      else if (corner === "BR") { pts.push([Wmm, 0], [Wmm, span]); addArc(Wmm - m, m, 90, 180); pts.push([Wmm - span, 0], [Wmm, 0]); }
      else if (corner === "TR") { pts.push([Wmm, Hmm], [Wmm - span, Hmm]); addArc(Wmm - m, Hmm - m, 180, 270); pts.push([Wmm, Hmm - span], [Wmm, Hmm]); }
      else if (corner === "TL") { pts.push([0, Hmm], [0, Hmm - span]); addArc(m, Hmm - m, 270, 360); pts.push([span, Hmm], [0, Hmm]); }
      return toPoly(pts);
    };

    const boardW = plan.mechanical.width_mm;
    const boardH = plan.mechanical.height_mm;
    const ALL_PROHIBIT = [2, 5, 6, 7, 8];
    const prohibitSpecs = [
      { name: "ADX_8858_CARD_GUIDE_L", layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, 0, 3.0, boardH) },
      { name: "ADX_8858_CARD_GUIDE_R", layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(boardW - 3.0, 0, boardW, boardH) },
      { name: "ADX_8858_EDGE_B",       layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, 0, boardW, 0.508) },
      { name: "ADX_8858_EDGE_T",       layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, boardH - 0.508, boardW, boardH) },
      { name: "ADX_8858_CORNER_BL",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("BL", boardW, boardH) },
      { name: "ADX_8858_CORNER_TL",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("TL", boardW, boardH) },
      { name: "ADX_8858_CORNER_BR",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("BR", boardW, boardH) },
      { name: "ADX_8858_CORNER_TR",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("TR", boardW, boardH) },
    ];
    const prohibitResults = [];
    for (const sp of prohibitSpecs) {
      let ok = false, id = null, locked = false, err = null;
      try {
        const rg = await eda.pcb_PrimitiveRegion.create(sp.layer, sp.poly, sp.rules, sp.name, 10);
        if (rg) {
          id = rg.getState_PrimitiveId();
          ok = true;
          try {
            await eda.pcb_PrimitiveRegion.modify(id, { primitiveLock: true });
            const rb = await eda.pcb_PrimitiveRegion.get(id);
            locked = Boolean(rb?.getState_PrimitiveLock?.());
          } catch {}
        }
      } catch (e) { err = String(e?.message || e); }
      prohibitResults.push({ name: sp.name, ok, id, locked, err });
    }

    // 5. Place all 17 PCB footprints on Top Layer (lock CN0101 hard; leave others unlocked for human GUI collaboration)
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
      const tx = snap(p.x * MM);
      const ty = snap(p.y * MM);
      const modOk = await eda.pcb_PrimitiveComponent.modify(cid, {
        x: tx,
        y: ty,
        rotation: p.rot,
        layer: 1,
        primitiveLock: p.ref === "CN0101",
      });
      placeResults.push({ ref: p.ref, ok: Boolean(modOk), x_mm: p.x, y_mm: p.y, rot: p.rot, lock: p.lock });
    }

    // 6. Generate all 598 Universal Free Pads (52 I/O Edge Large + 286 Main THT + 260 Top SMD Wings, locked=true)
    let upOkCount = 0;
    let upFailCount = 0;
    const upErrors = [];
    const upSample = {};
    for (const up of plan.universal_pads) {
      const px = snap(up.x_mm * MM);
      const py = snap(up.y_mm * MM);
      const pw = snap(up.pad_w_mm * MM);
      const ph = snap(up.pad_h_mm * MM);
      try {
        let pObj = null;
        if (up.layer === 12) {
          const pd = snap(up.drill_mm * MM);
          pObj = await eda.pcb_PrimitivePad.create(
            12, up.id, px, py, 0, ["ELLIPSE", pw, ph], "", ["ROUND", pd], 0, 0, 0, true
          );
        } else {
          // Top-only SMD pad (0.89 x 0.89 mm, subtle 3.94 mil / 0.10 mm corner radius)
          pObj = await eda.pcb_PrimitivePad.create(
            1, up.id, px, py, 0, ["RECT", pw, ph, 4], "", undefined, 0, 0, 0, true
          );
        }
        if (pObj) {
          const pid = pObj.getState_PrimitiveId();
          try { await eda.pcb_PrimitivePad.modify(pid, { primitiveLock: true }); } catch {}
          upOkCount++;
          if (!upSample[up.kind]) {
            upSample[up.kind] = {
              id: up.id,
              layer: pObj.getState_Layer?.(),
              pad: pObj.getState_Pad?.(),
              hole: pObj.getState_Hole?.(),
              x_mm: +(pObj.getState_X() * 0.0254).toFixed(3),
              y_mm: +(pObj.getState_Y() * 0.0254).toFixed(3),
            };
          }
        } else {
          upFailCount++;
          if (upErrors.length < 10) upErrors.push({ id: up.id, err: "create returned null" });
        }
      } catch (e) {
        upFailCount++;
        if (upErrors.length < 10) upErrors.push({ id: up.id, err: String(e?.message || e) });
      }
    }

    await eda.pcb_Document.save();
    await sleep(3000);

    // 7. Verify zero copper routing & Gate 3 rule preservation
    const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];

    // 8. Live Unrouted PCB DRC Check (must be 0 non-Connection errors across all 17 footprints + 598 universal pads + 8 prohibited areas!)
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

    // 9. Read back exact world positions of all 17 footprints and all pads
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
        await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -180);
      }
      await sleep(1000);
      if (eda.dmt_EditorControl?.getCurrentRenderedAreaImage) {
        const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
        if (imgFile) { pngBase64 = await toB64(imgFile); pngMethod = "dmt_EditorControl.getCurrentRenderedAreaImage"; }
      }
      if (!pngBase64 && eda.pcb_ManufactureData?.get2DImageFile) {
        const imgFile = await eda.pcb_ManufactureData.get2DImageFile("preplace_full");
        if (imgFile) { pngBase64 = await toB64(imgFile); pngMethod = "pcb_ManufactureData.get2DImageFile"; }
      }
    } catch (e) { pngMethod = "ERR: " + String(e?.message || e); }

    return {
      outlineOk: Boolean(outlineCreated),
      holeResults,
      prohibitResults,
      placedCount: placeResults.filter((x) => x.ok).length,
      placeErrors: placeResults.filter((x) => !x.ok),
      universalPadsCreated: upOkCount,
      universalPadsFailed: upFailCount,
      universalPadErrors: upErrors,
      universalPadSamples: upSample,
      copperTrackCount: copperLines.length,
      viaCount: vias.length,
      preservedNetClassCount: readbackClasses.length,
      unroutedAirwireCount: unroutedCount,
      liveNonConnDrcErrorCount: nonConnDrcErrors.length,
      liveNonConnDrcErrors: nonConnDrcErrors,
      pngMethod,
      pngBase64,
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
    schema_version: "1.1",
    appliedAt: new Date().toISOString(),
    project: projectRef.projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: res,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== GATE 4 PRE-PLACE SUMMARY (Prototype_CARD v1.1) ===");
  const prOk = (res.prohibitResults || []).filter((x) => x.ok).length;
  const prLock = (res.prohibitResults || []).filter((x) => x.locked).length;
  console.log(`outlineOk=${res.outlineOk} | M3 holes=${res.holeResults.filter((h) => h.ok).length}/4 | ProhibitedAreas=${prOk}/8 (locked=${prLock})`);
  console.log(`placed=${res.placedCount}/17 | universalPads=${res.universalPadsCreated}/${plan.universal_pads.length} (failed=${res.universalPadsFailed})`);
  console.log(`universalPadSamples=${JSON.stringify(res.universalPadSamples)}`);
  console.log(`No-Routing check: copperTracks=${res.copperTrackCount}, vias=${res.viaCount} | NetClasses=${res.preservedNetClassCount}/6`);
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
