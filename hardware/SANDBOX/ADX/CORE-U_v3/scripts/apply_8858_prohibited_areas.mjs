#!/usr/bin/env node
/**
 * Phase 4 (4_preplace): Apply Standard ADX 8858 §3.1 Prohibited Areas (8 Exact Multi-Layer Regions)
 *
 * Places the 8 canonical ADX 8858 Form Factor Multi-Layer Prohibited Areas (0.000 mm exact, locked=true):
 *   1-2. ADX_8858_CARD_GUIDE_L / _R : X=0..3.0mm & X=85.0..88.0mm, Y=0..58.0mm (3.000 mm exact)
 *   3-4. ADX_8858_EDGE_B / _T       : X=0..88.0mm, Y=0..0.508mm & Y=57.492..58.0mm (20 mil exact)
 *   5-8. ADX_8858_CORNER_BL/TL/BR/TR: 11.0x11.0mm corner blocks with inner R=5.0mm quarter-round fillet
 *        (exact geometric union of outer corner bands + M3 R=5.0mm circle, eliminating dead-end copper slivers)
 *
 * All 8 regions: Multi-Layer (layerId=12), prohibitType=[COMPONENT, TRACK, FILL, COPPER, PLANE], locked=true.
 * Optical marker zones M1..M4 ([MAY]) are intentionally NOT prohibited (GND pour underneath recommended per §5.1).
 *
 * Safe GUI Collaboration Rules:
 *   - If user has Sandbox_ADX_CORE_U_v3_INTEGRATED open with PCB tab active, operates live without changing
 *     viewport/zoom or closing session.
 *   - Strictly preserves any existing CONSTRAINT region rules (ruleType includes 9).
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const PLAN_PATH = path.join(ROOT, "4_preplace/preplace_plan.json");
const OUT_REPORT = path.join(ROOT, "4_preplace/prohibited_areas_report.json");
const OUT_PNG = path.join(ROOT, "4_preplace/preplace_full.png");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const projectName = projectRef.projectName || projectRef.project;
const plan = JSON.parse(fs.readFileSync(PLAN_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_prohibit_8858_${Date.now()}.js`);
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
const aliveUserProjectSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && s.origin === "user" && String(s.title || s.path || "").includes(projectName)
);

let targetSession = null;
let openedCli = false;
let mode = null;

for (const us of aliveUserProjectSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      mode = "live_user_gui";
      break;
    }
  } catch {}
}

if (!targetSession) {
  console.log("[MCP] Opening isolated CLI session to apply exact 8858 §3.1 Prohibited Areas...");
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  if (!targetSession) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
  openedCli = true;
  mode = "isolated_cli";
  await new Promise((r) => setTimeout(r, 2500));
} else {
  console.log(`[COLLAB] Applying exact 8858 §3.1 Prohibited Areas live on user GUI session ${targetSession}...`);
}

try {
  const res = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { openedCli, projectUuid, pcbUuid, mechanical } = INPUT;

    if (openedCli) {
      await eda.dmt_Project.openProject(projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(pcbUuid);
      await sleep(3000);
    }

    // 1. Delete all prior PROHIBIT regions (NEVER touch CONSTRAINT region rules where ruleType includes 9!)
    const existingRegions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const oldProhibitIds = [];
    let preservedConstraintCount = 0;
    for (const rg of existingRegions) {
      const rt = rg.getState_RuleType?.() || [];
      if (Array.isArray(rt) && rt.includes(9)) {
        preservedConstraintCount++;
      } else {
        oldProhibitIds.push(rg.getState_PrimitiveId());
      }
    }
    if (oldProhibitIds.length > 0) {
      await eda.pcb_PrimitiveRegion.delete(oldProhibitIds);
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

    // Unified 11.0x11.0mm corner block with inner R=5.0mm quarter-round fillet (16-segment arc, max chord err 6um)
    const mkCornerPoly = (corner, W, H, m, r, segs = 16) => {
      const pts = [];
      const addArc = (cx, cy, degStart, degEnd) => {
        for (let i = 0; i <= segs; i++) {
          const rad = ((degStart + ((degEnd - degStart) * i) / segs) * Math.PI) / 180;
          pts.push([cx + r * Math.cos(rad), cy + r * Math.sin(rad)]);
        }
      };
      const span = m + r; // 6.0 + 5.0 = 11.0 mm
      if (corner === "BL") {
        pts.push([0, 0], [span, 0]);
        addArc(m, m, 0, 90);
        pts.push([0, span], [0, 0]);
      } else if (corner === "BR") {
        pts.push([W, 0], [W, span]);
        addArc(W - m, m, 90, 180);
        pts.push([W - span, 0], [W, 0]);
      } else if (corner === "TR") {
        pts.push([W, H], [W - span, H]);
        addArc(W - m, H - m, 180, 270);
        pts.push([W, H - span], [W, H]);
      } else if (corner === "TL") {
        pts.push([0, H], [0, H - span]);
        addArc(m, H - m, 270, 360);
        pts.push([span, H], [0, H]);
      }
      return toPoly(pts);
    };

    const W = mechanical.width_mm;   // 88.0
    const H = mechanical.height_mm;  // 58.0
    const cg = 3.0;                  // 8858 §3.1 exact 3.000 mm
    const edge = 0.508;              // 8858 §3.1 exact 20 mil
    const m = 6.0;                   // M3 hole margin
    const r = 5.0;                   // M3 washer radius
    const ALL_PROHIBIT = [2, 5, 6, 7, 8]; // COMPONENT, TRACK, FILL, COPPER, PLANE

    const specs = [
      { name: "ADX_8858_CARD_GUIDE_L", layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, 0, cg, H),        desc: "Left card guide 3.000mm" },
      { name: "ADX_8858_CARD_GUIDE_R", layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(W - cg, 0, W, H),    desc: "Right card guide 3.000mm" },
      { name: "ADX_8858_EDGE_B",       layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, 0, W, edge),      desc: "Bottom V-cut 0.508mm (20mil)" },
      { name: "ADX_8858_EDGE_T",       layer: 12, rules: ALL_PROHIBIT, poly: mkRectPoly(0, H - edge, W, H),  desc: "Top V-cut 0.508mm (20mil)" },
      { name: "ADX_8858_CORNER_BL",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("BL", W, H, m, r), desc: "BL 11x11mm inner R=5.0mm corner" },
      { name: "ADX_8858_CORNER_TL",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("TL", W, H, m, r), desc: "TL 11x11mm inner R=5.0mm corner" },
      { name: "ADX_8858_CORNER_BR",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("BR", W, H, m, r), desc: "BR 11x11mm inner R=5.0mm corner" },
      { name: "ADX_8858_CORNER_TR",    layer: 12, rules: ALL_PROHIBIT, poly: mkCornerPoly("TR", W, H, m, r), desc: "TR 11x11mm inner R=5.0mm corner" },
    ];

    const created = [];
    for (const sp of specs) {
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
      created.push({ name: sp.name, layer: sp.layer, rules: sp.rules, desc: sp.desc, ok, id, locked, err });
    }

    const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
    const rawRegionLines = {};
    for (const ln of rawSrc.split(/\\r?\\n/)) {
      if (!ln.startsWith('{"type":"REGION"')) continue;
      for (const cr of created) {
        if (cr.id && ln.includes(cr.id)) {
          try {
            const parts = ln.split("||");
            const body = JSON.parse(parts[1].endsWith("|") ? parts[1].slice(0, -1) : parts[1]);
            const pts = [];
            for (const sub of (body.path || [])) {
              for (let i = 0; i < sub.length; ) {
                if (typeof sub[i] === "string") i++;
                else if (typeof sub[i] === "number" && typeof sub[i+1] === "number") {
                  pts.push([+(sub[i]*0.0254).toFixed(3), +(sub[i+1]*0.0254).toFixed(3)]);
                  i += 2;
                } else i++;
              }
            }
            rawRegionLines[cr.name] = {
              layerId: body.layerId,
              prohibitType: body.prohibitType,
              locked: body.locked,
              regionType: body.regionType,
              bbox_mm: {
                minX: Math.min(...pts.map(p=>p[0])), maxX: Math.max(...pts.map(p=>p[0])),
                minY: Math.min(...pts.map(p=>p[1])), maxY: Math.max(...pts.map(p=>p[1])),
              },
            };
          } catch {}
        }
      }
    }

    await eda.pcb_Document.save();
    await sleep(1000);

    // Live DRC verification
    const readbackClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];
    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const copperLines = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const vias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];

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
          });
        }
      }
    }

    // Only capture full PNG in isolated CLI mode (never disturb user GUI viewport!)
    let pngBase64 = null;
    if (openedCli) {
      try {
        await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -180);
        await sleep(900);
        const imgFile = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
        if (imgFile) {
          const bytes = new Uint8Array(await imgFile.arrayBuffer());
          let bin = "";
          for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
          pngBase64 = btoa(bin);
        }
      } catch {}
    }

    return {
      deletedOldProhibitCount: oldProhibitIds.length,
      preservedConstraintCount,
      createdCount: created.filter((x) => x.ok).length,
      lockedCount: created.filter((x) => x.locked).length,
      created,
      rawRegionLines,
      compCount: comps.length,
      copperTrackCount: copperLines.length,
      viaCount: vias.length,
      preservedNetClassCount: readbackClasses.length,
      preservedDiffPairCount: readbackDiffs.length,
      unroutedAirwireCount: unroutedCount,
      liveNonConnDrcErrorCount: nonConnDrcErrors.length,
      liveNonConnDrcErrors: nonConnDrcErrors,
      pngBase64,
    };
    `,
    {
      openedCli,
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
      mechanical: plan.mechanical,
    }
  );

  if (res.pngBase64) {
    fs.writeFileSync(OUT_PNG, Buffer.from(res.pngBase64, "base64"));
    delete res.pngBase64;
    console.log(`Wrote updated ${OUT_PNG}`);
  }

  const report = {
    schema_version: "2.0",
    spec: "ADX 8858 Form Factor §3.1 (8 exact Multi-Layer Prohibited Areas)",
    appliedAt: new Date().toISOString(),
    mode,
    project: projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: res,
  };
  fs.writeFileSync(OUT_REPORT, JSON.stringify(report, null, 2) + "\n", "utf8");

  console.log(`=== ADX 8858 §3.1 PROHIBITED AREAS APPLIED (mode=${mode}) ===`);
  console.log(`Replaced ${res.deletedOldProhibitCount} old PROHIBIT regions -> Created: ${res.createdCount}/8 | Locked: ${res.lockedCount}/8 | Preserved CONSTRAINT: ${res.preservedConstraintCount}`);
  console.log(`Comps: ${res.compCount}/70 | Tracks: ${res.copperTrackCount} | Vias: ${res.viaCount} | NetClasses: ${res.preservedNetClassCount}/9 | DiffPairs: ${res.preservedDiffPairCount}/1`);
  console.log(`Live Non-Connection PCB DRC Errors: ${res.liveNonConnDrcErrorCount} (Unrouted airwires: ${res.unroutedAirwireCount})`);
  for (const [k, v] of Object.entries(res.rawRegionLines || {})) {
    console.log(`  - ${k.padEnd(22)} layer=${v.layerId} locked=${v.locked} bbox=[X:${v.bbox_mm.minX}..${v.bbox_mm.maxX}, Y:${v.bbox_mm.minY}..${v.bbox_mm.maxY}]`);
  }
  if (res.liveNonConnDrcErrorCount > 0) {
    console.log("DRC ERRORS:", JSON.stringify(res.liveNonConnDrcErrors, null, 2));
  }
} finally {
  if (openedCli && targetSession) {
    console.log(`[MCP] Closing & destroying CLI session ${targetSession}...`);
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
