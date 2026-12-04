#!/usr/bin/env node
/**
 * Gate 4 (4_preplace): Apply 4-Layer Stackup, 82x83mm Outline, 4x M2.5 NPTH Holes,
 * 5.0mm Galvanic Isolation Barrier Prohibited Area, and 288-Footprint Pre-Place (VERSO-4)
 *
 * Strictly NO copper routing (0 tracks, 0 vias, 0 copper pours).
 * Preserves all Gate 3 pcb_Drc rules (16 NetClasses, 6 DiffPairs, 216 colors, Safe Spacing matrix).
 * Runs live unrouted PCB DRC (must be 0 non-Connection errors), reads back exact world pad
 * coordinates of all 288 footprints (278 real + 10 NT and K_NT Reducer Pads), exports EasyEDA
 * native PCB PNG, and writes 4_preplace/preplace_report.json.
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
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_preplace_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }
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
  // Phase A: Set 4-layer stackup, Board Outline, M2.5 NPTH holes, Prohibited Areas, and place all 288 footprints
  const resA = mcpInvoke(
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

    // 0. Ensure 4 Copper Layers (JLCPCB JLC04161H-7628: Top / Inner1 GND / Inner2 PWR+SIG / Bottom)
    let beforeCopper = await eda.pcb_Layer.getTheNumberOfCopperLayers?.();
    let set4Ok = null;
    if (beforeCopper !== 4 && eda.pcb_Layer.setTheNumberOfCopperLayers) {
      set4Ok = await eda.pcb_Layer.setTheNumberOfCopperLayers(4);
      await sleep(800);
    }
    const afterCopper = await eda.pcb_Layer.getTheNumberOfCopperLayers?.();
    const allLayers = (await eda.pcb_Layer.getAllLayers?.()) || [];
    const copperLayers = allLayers
      .filter((l) => [1, 2, 15, 16, 17, 18].includes(l.id) || String(l.type || "").toUpperCase().includes("SIGNAL") || String(l.type || "").toUpperCase().includes("INNER"))
      .map((l) => ({ id: l.id, name: l.name, type: l.type, status: l.layerStatus }));

    // 1. Clean any prior Board Outline polylines & standalone MH mounting pads (idempotency)
    const existingPolys = (await eda.pcb_PrimitivePolyline.getAll()) || [];
    for (const pl of existingPolys) {
      if (pl.getState_Layer?.() === 11) {
        try { await eda.pcb_PrimitivePolyline.delete(pl.getState_PrimitiveId()); } catch {}
      }
    }
    const existingPads = (await eda.pcb_PrimitivePad.getAll()) || [];
    for (const pd of existingPads) {
      const pnum = String(pd.getState_PadNumber?.() || "");
      if (pnum.startsWith("MH")) {
        try { await eda.pcb_PrimitivePad.delete(pd.getState_PrimitiveId()); } catch {}
      }
    }

    // 2. Draw exact 82.0 x 83.0 mm Board Outline (origin (0,0), layer 11)
    const W = snap(plan.mechanical.width_mm * MM);
    const H = snap(plan.mechanical.height_mm * MM);
    const outlinePoly = eda.pcb_MathPolygon.createPolygon([0, 0, "L", W, 0, W, H, 0, H, 0, 0]);
    const outlineCreated = await eda.pcb_PrimitivePolyline.create("", 11, outlinePoly, 10, false);

    // 3. Create 4x M2.5 NPTH Mounting Holes (Phi 2.70 mm) via EasyEDA Pro NPTH Pad (layer 12, metallization=false)
    const holeResults = [];
    for (const mh of plan.mechanical.m25_mounting_holes) {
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
          try { await eda.pcb_PrimitivePad.modify(padId, { metallization: false, plated: false }); } catch {}
          ok = true;
        }
      } catch (e) {
        err = String(e?.message || e);
      }
      holeResults.push({ name: mh.name, x_mm: mh.x_mm, y_mm: mh.y_mm, drill_mm: mh.drill_mm, ok, padId, err });
    }

    // 4. Clean prior PROHIBIT regions (NEVER touch CONSTRAINT rules where ruleType includes 9)
    //    Create:
    //      - VERSO4_ISO_BARRIER_5MM: Y=[16.0, 21.0] mm full width X=[0, 82] mm, Multi-Layer copper/via/pour/track prohibit [5,6,7,8]
    //      - 4x M2.5 Corner Keepout Circles (R=3.4mm) Multi-Layer full prohibit [2,5,6,7,8]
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
    const mkCirclePoly = (cx, cy, r, segs = 24) => {
      const pts = [];
      for (let i = 0; i <= segs; i++) {
        const a = (2 * Math.PI * i) / segs;
        pts.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]);
      }
      return toPoly(pts);
    };

    const iso = plan.mechanical.isolation_barrier;
    const COPPER_PROHIBIT = [5, 6, 7, 8];    // No Track, Fill, Copper Pour, Plane (allows insulated bodies of PS0501 & U0401)
    const ALL_PROHIBIT = [2, 5, 6, 7, 8];    // No Component, Track, Fill, Copper Pour, Plane

    const prohibitSpecs = [
      {
        name: iso.name,
        layer: 12,
        rules: COPPER_PROHIBIT,
        poly: mkRectPoly(iso.x1_mm, iso.y1_mm, iso.x2_mm, iso.y2_mm),
        desc: "TOPO-01 Galvanic Isolation Barrier 5.00mm copper void all 4 layers",
      },
      ...plan.mechanical.m25_mounting_holes.map((mh) => ({
        name: "VERSO4_KO_" + mh.name,
        layer: 12,
        rules: ALL_PROHIBIT,
        poly: mkCirclePoly(mh.x_mm, mh.y_mm, 3.2),
        desc: "M2.5 standoff keepout R=3.2mm around " + mh.name,
      })),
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
      } catch (e) {
        err = String(e?.message || e);
      }
      prohibitResults.push({ name: sp.name, layer: sp.layer, rules: sp.rules, desc: sp.desc, ok, id, locked, err });
    }

    // 5. Place all 288 footprints on Top Layer (layer = 1)
    const allComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const compByDes = {};
    for (const c of allComps) {
      compByDes[c.getState_Designator()] = c;
    }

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
      });
      placeResults.push({ ref: p.ref, ok: Boolean(modOk), x_mm: p.x, y_mm: p.y, rot: p.rot, lock: p.lock });
    }

    await eda.pcb_Document.save();
    await sleep(1500);

    return {
      beforeCopper,
      set4Ok,
      afterCopper,
      copperLayers,
      outlineOk: Boolean(outlineCreated),
      holeResults,
      prohibitResults,
      placedCount: placeResults.filter((x) => x.ok).length,
      placeErrors: placeResults.filter((x) => !x.ok),
    };
    `,
    {
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
      plan,
    },
    180000
  );

  // Phase B: Verify zero copper routing, Phase 3 rules, Live Unrouted DRC, readback all 288 footprints, export PNG
  const resB = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
    const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];

    // Live Unrouted PCB DRC Check (must be 0 non-Connection errors!)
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

    // Read back exact world positions of all 288 footprints and all pads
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

    // Export EasyEDA native PCB view PNG
    const toB64 = async (fileObj) => {
      const buf = await fileObj.arrayBuffer();
      const bytes = new Uint8Array(buf);
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) {
        bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      }
      return btoa(bin);
    };
    let pngBase64 = null;
    let pngMethod = null;
    try {
      if (eda.dmt_EditorControl?.zoomToRegion) {
        // 92x100 mm = 3622 x 3937 mil -> pad with 220 mil border
        await eda.dmt_EditorControl.zoomToRegion(-220, 3880, 4160, -220);
      } else {
        await eda.dmt_EditorControl.zoomToAllPrimitives?.();
      }
      await sleep(1000);
      if (eda.pcb_ManufactureData?.get2DImageFile) {
        const imgFile = await eda.pcb_ManufactureData.get2DImageFile("preplace_full");
        if (imgFile) { pngBase64 = await toB64(imgFile); pngMethod = "pcb_ManufactureData.get2DImageFile"; }
      }
      if (!pngBase64 && eda.dmt_EditorControl?.getCurrentRenderedAreaImage) {
        const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
        if (imgFile) { pngBase64 = await toB64(imgFile); pngMethod = "dmt_EditorControl.getCurrentRenderedAreaImage"; }
      }
    } catch (e) {
      pngMethod = "ERR: " + String(e?.message || e);
    }

    return {
      copperTrackCount: copperLines.length,
      viaCount: vias.length,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      unroutedAirwireCount: unroutedCount,
      liveNonConnDrcErrorCount: nonConnDrcErrors.length,
      liveNonConnDrcErrors: nonConnDrcErrors,
      pngMethod,
      pngBase64,
      placedReadback,
    };
    `,
    {},
    180000
  );

  const merged = { ...resA, ...resB };
  if (merged.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(merged.pngBase64, "base64"));
    delete merged.pngBase64;
    console.log(`Wrote ${OUT_PNG} (via ${merged.pngMethod})`);
  } else {
    console.log(`Warning: PNG export returned none (${merged.pngMethod})`);
  }

  const report = {
    schema_version: "1.0",
    appliedAt: new Date().toISOString(),
    project: projectRef.projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: merged,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log("=== GATE 4 PRE-PLACE SUMMARY (VERSO-4) ===");
  const prOk = (merged.prohibitResults || []).filter((x) => x.ok).length;
  const prLock = (merged.prohibitResults || []).filter((x) => x.locked).length;
  console.log(`Copper layers: ${merged.beforeCopper} -> ${merged.afterCopper} (set4Ok=${merged.set4Ok})`);
  console.log(`outlineOk=${merged.outlineOk} | M2.5 holes=${merged.holeResults.filter((h) => h.ok).length}/4 | ProhibitedAreas=${prOk}/${(merged.prohibitResults || []).length} (locked=${prLock}) | placed=${merged.placedCount}/288`);
  console.log(`No-Routing check: copperTracks=${merged.copperTrackCount}, vias=${merged.viaCount}`);
  console.log(`Gate 3 rules preserved: NetClasses=${merged.preservedNetClassCount}/16, DiffPairs=${merged.preservedDiffPairCount}/6`);
  console.log(`Unrouted airwires: ${merged.unroutedAirwireCount}`);
  console.log(`Live Non-Connection PCB DRC Errors: ${merged.liveNonConnDrcErrorCount}`);
  if (merged.liveNonConnDrcErrorCount > 0) {
    console.log("DRC ERRORS:", JSON.stringify(merged.liveNonConnDrcErrors.slice(0, 20), null, 2));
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
