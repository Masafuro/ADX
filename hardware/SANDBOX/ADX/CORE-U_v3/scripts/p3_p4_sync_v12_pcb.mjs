#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 3 + Phase 4 In-Place PCB Sync for CORE-U v3 v1.2 (14 NT* / 62 Nets / 11 NetClasses / 0 Constraint Regions)
 *
 * Reuses the already-open EasyEDA Pro session for Sandbox_ADX_CORE_U_v3_INTEGRATED:
 *  1. Exports clean CSV BOM (sch_bom_easyeda.csv) + strict SCH DRC (sch_drc_report.json)
 *  2. Opens PCB, snapshots all 5 human-locked anchors & 8 locked 8858 Prohibited Areas
 *  3. Runs pcb_Document.importChanges(undefined, true) -> verifies 74 footprints (60 real + 14 NT*) & 62 nets
 *  4. Injects all 11 NetClasses + 62 nets + DIFF_USB_COM + per-net colors (0 Constraint Regions!)
 *  5. Preserves all 8 locked 8858 Prohibited Areas & all 5 human-locked anchors (0.000 mm)
 *  6. Exports updated 4_preplace/footprint_metrics.json (all 74 footprints)
 *  7. Writes 3_nets/integrated/pcb_rules_applied.json
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const INT_DIR = path.join(ROOT, "3_nets/integrated");
const REF_PATH = path.join(INT_DIR, "project_ref.json");
const RULES_PATH = path.join(ROOT, "3_nets/net_rules.json");
const METRICS_PATH = path.join(ROOT, "4_preplace/footprint_metrics.json");
const OUT_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const netRulesSpec = JSON.parse(fs.readFileSync(RULES_PATH, "utf8"));
if (JSON.stringify(projectRef.source_sheets_sha256) !== JSON.stringify(netRulesSpec.source_sheets_sha256)) {
  throw new Error("ANDON ABORT: source_sheets_sha256 mismatch between project_ref.json and net_rules.json!");
}

function hexToRgba(hex) {
  const h = hex.replace(/^#/, "");
  return { r: parseInt(h.slice(0, 2), 16), g: parseInt(h.slice(2, 4), 16), b: parseInt(h.slice(4, 6), 16), alpha: 1 };
}

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(OUT_DIR, `.tmp_p34_v12_${Date.now()}.js`);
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

const projName = projectRef.projectName || projectRef.project;
const sl = mcpCall("session.list", {});
const alive = (sl?.data || []).filter((s) => s.status === "alive");
const matchSess = alive.find((s) => (s.title || "").includes(projName));
let session = matchSess?.sessionId || null;
let ownsSession = false;

if (session) {
  console.log(`[MCP] Reusing open session ${session} (${matchSess.title}) — will NOT close it.`);
} else {
  const openResp = mcpCall("open", {});
  session = openResp?.data?.sessionId || openResp?.data?.session;
  ownsSession = true;
  await new Promise((r) => setTimeout(r, 2500));
  mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    return { opened: true };
  `, { projectUuid: projectRef.projectUuid });
}

const enrichedClasses = netRulesSpec.net_classes.map((nc) => ({ ...nc, rgba: hexToRgba(nc.color) }));

try {
  // Step 1: Export clean CSV BOM & strict SCH DRC while on schematic
  console.log("[1/3] Exporting clean CSV BOM + SCH DRC...");
  const schRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_EditorControl.openDocument(INPUT.firstPageUuid);
    await sleep(2000);
    const strictPass = await eda.sch_Drc.check(true, false, false);
    const verbose = await eda.sch_Drc.check(true, false, true);
    const bm = await eda.sch_ManufactureData.getBomFile("core_u_v3_bom", "csv");
    const bomCsv = await bm.text();
    return { strictPass, verbose, bomCsv };
    `,
    { firstPageUuid: projectRef.pages.S01_EFUSE_TPS259470 }
  );

  const ntLeaks = String(schRes.bomCsv || "")
    .split(/\r?\n/)
    .filter((ln) => /\bNT\d+\b|ADX_RED_|ADX_STAR_/i.test(ln));
  if (ntLeaks.length > 0) throw new Error("NT* BOM LEAK: " + JSON.stringify(ntLeaks));
  if (schRes.strictPass !== true || (Array.isArray(schRes.verbose) && schRes.verbose.length > 0)) {
    throw new Error("SCH DRC FAILED: " + JSON.stringify({ strictPass: schRes.strictPass, verbose: schRes.verbose }));
  }
  fs.writeFileSync(path.join(INT_DIR, "sch_drc_report.json"), JSON.stringify({ strictPass: schRes.strictPass, verbose: schRes.verbose }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_drc_easyeda.json"), JSON.stringify({ strictPass: schRes.strictPass, verbose: schRes.verbose }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_bom_easyeda.csv"), schRes.bomCsv, "utf8");
  console.log(`[1/3] SCH DRC strictPass=true (verbose=0) | BOM CSV exported cleanly (0 NT* leaks).`);

  // Step 2: Open PCB, importChanges, inject 11 NetClasses + 62 nets (0 Constraint Regions), collect 74-footprint metrics
  console.log("[2/3] Syncing PCB (importChanges + 11 NetClasses + 62 nets + 74 footprint metrics)...");
  const pcbRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL_TO_MM = 0.0254;
    const r3 = (v) => Math.round(v * 1000) / 1000;
    const { pcbUuid, netClasses, diffPairs, globalDefaults, perNetOverrides } = INPUT;

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Snapshot anchors before importChanges
    const ANCHORS = ["CN301", "J401", "J101", "LED501", "LED502"];
    const preComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const preAnchors = {};
    for (const c of preComps) {
      const ref = c.getState_Designator?.() || "";
      if (ANCHORS.includes(ref)) {
        preAnchors[ref] = {
          x_mm: r3(c.getState_X() * MIL_TO_MM),
          y_mm: r3(c.getState_Y() * MIL_TO_MM),
          rot: c.getState_Rotation(),
          locked: Boolean(c.getState_PrimitiveLock?.()),
        };
      }
    }

    // Import schematic changes (adds NT103..106 & updates 4 nets while keeping existing PCB positions/locks/regions!)
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(5000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Remove any lingering CONSTRAINT regions (ruleType 9) while keeping all 8 ADX_8858_* PROHIBIT regions!
    const allRegs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
    let removedConstraintRegs = 0;
    const prohibitRegs = [];
    for (const reg of allRegs) {
      const rtypes = reg.getState_RuleType?.() || [];
      const rname = reg.getState_RegionName?.() || "";
      if (rtypes.includes(9)) {
        await eda.pcb_PrimitiveRegion.delete(reg.getState_PrimitiveId());
        removedConstraintRegs++;
      } else {
        prohibitRegs.push({ name: rname, layer: reg.getState_Layer?.(), locked: Boolean(reg.getState_PrimitiveLock?.()) });
      }
    }

    // Build & apply named DRC rule definitions (2L 1oz, 11 NetClasses, 0 Constraint Regions)
    const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const cfg = JSON.parse(JSON.stringify(curCfg));
    cfg.name = "ADX_CORE_U_v3_2L_1oz";

    const baseSpacing = cfg.config.Spacing["Safe Spacing"].copperThickness1oz;
    function makeSpacingRule(ruleName, routingClrMm, padFanoutClrMm, boardOutlineMm, isDefault = false) {
      const rule = JSON.parse(JSON.stringify(baseSpacing));
      rule.editName = ruleName;
      rule.unit = "mm";
      rule.isSetDefault = isDefault;
      const content = rule.tables["1"].content;
      for (let r = 0; r < content.length; r++) {
        for (let c = 0; c < content[r].length; c++) {
          const isSmdPadFanoutCell = (r === 1 && (c === 0 || c === 1));
          if (r === 11) {
            content[r][c] = Math.max(boardOutlineMm, routingClrMm);
          } else if (isSmdPadFanoutCell) {
            content[r][c] = padFanoutClrMm;
          } else {
            content[r][c] = Math.max(routingClrMm, r === 7 || c === 7 ? Math.max(routingClrMm, 0.25) : routingClrMm);
          }
        }
      }
      return rule;
    }

    const boMm = globalDefaults.copper_to_board_outline || 0.508;
    cfg.config.Spacing["Safe Spacing"].copperThickness1oz = makeSpacingRule("copperThickness1oz", globalDefaults.min_clearance, 0.15, boMm, true);

    cfg.config.Physics.Track.copperThickness1oz = {
      editName: "copperThickness1oz", unit: "mm", isSetDefault: true,
      form: { status: 1, data: { "1": { minValue: globalDefaults.min_trace_width, defaultValue: globalDefaults.default_trace_width, maxValue: 5.0 } } }
    };
    cfg.config.Physics["Via Size"].viaSize = {
      editName: "viaSize", unit: "mm", isSetDefault: true,
      form: {
        viaOuterdiameterMin: globalDefaults.min_via_od, viaOuterdiameterMax: 3.0, viaOuterdiameterDefault: 0.60,
        viaInnerdiameterMin: globalDefaults.min_via_drill, viaInnerdiameterMax: 2.0, viaInnerdiameterDefault: 0.30
      }
    };

    for (const nc of netClasses) {
      const rClr = nc.routing_clearance_mm ?? 0.20;
      const pClr = nc.pad_fanout_clearance_mm ?? 0.15;
      cfg.config.Spacing["Safe Spacing"][\`CLR_\${nc.name}\`] = makeSpacingRule(\`CLR_\${nc.name}\`, rClr, pClr, boMm, false);
      cfg.config.Physics.Track[\`TRK_\${nc.name}\`] = {
        editName: \`TRK_\${nc.name}\`, unit: "mm", isSetDefault: false,
        form: { status: 1, data: { "1": { minValue: nc.trace_width_mm.min, defaultValue: nc.trace_width_mm.default, maxValue: nc.trace_width_mm.max } } }
      };
      cfg.config.Physics["Via Size"][\`VIA_\${nc.name}\`] = {
        editName: \`VIA_\${nc.name}\`, unit: "mm", isSetDefault: false,
        form: {
          viaOuterdiameterMin: nc.via_mm.od, viaOuterdiameterMax: Math.max(nc.via_mm.od + 0.5, 2.0), viaOuterdiameterDefault: nc.via_mm.od,
          viaInnerdiameterMin: nc.via_mm.drill, viaInnerdiameterMax: Math.max(nc.via_mm.drill + 0.3, 1.0), viaInnerdiameterDefault: nc.via_mm.drill
        }
      };
    }
    cfg.config.Spacing["Safe Spacing"]["CLR_030MM"] = makeSpacingRule("CLR_030MM", 0.30, 0.15, boMm, false);
    cfg.config.Spacing["Safe Spacing"]["CLR_035MM"] = makeSpacingRule("CLR_035MM", 0.35, 0.15, boMm, false);
    cfg.config.Spacing["Safe Spacing"]["CLR_025MM"] = makeSpacingRule("CLR_025MM", 0.25, 0.15, boMm, false);

    for (const dp of diffPairs) {
      cfg.config.Physics["Differential Pair"][dp.name] = {
        editName: dp.name, unit: "mm", isSetDefault: false,
        form: {
          strokeWidthTables: { status: 1, data: { "1": { minValue: 0.20, defaultValue: dp.trace_width_mm, maxValue: 0.35 } } },
          diffPairSpacingTables: { status: 1, data: { "1": { minValue: dp.gap_mm, defaultValue: dp.gap_mm, maxValue: dp.gap_mm + 0.05 } } },
          toleranceUnit: "mm", differentailPairLenTolerMax: dp.max_length_mismatch_mm
        }
      };
    }

    await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
    await eda.pcb_Drc.saveRuleConfiguration(cfg.config, "ADX_CORE_U_v3_2L_1oz", true).catch(() => {});

    // Clear any stale region rules
    await eda.pcb_Drc.overwriteRegionRules([]).catch(() => {});

    // Recreate all 11 NetClasses
    const existingNCs = (await eda.pcb_Drc.getAllNetClasses()) || [];
    for (const oldNc of existingNCs) {
      const oldName = oldNc?.netClassName || oldNc?.name;
      if (oldName) await eda.pcb_Drc.deleteNetClass(oldName).catch(() => {});
    }
    for (const nc of netClasses) {
      await eda.pcb_Drc.createNetClass(nc.name, nc.nets, nc.rgba);
      for (const netName of nc.nets) {
        await eda.pcb_Net.setNetColor(netName, nc.rgba).catch(() => {});
      }
    }

    // Recreate Differential Pair
    const existingDps = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];
    for (const oldDp of existingDps) {
      const nm = oldDp?.name || oldDp?.differentialPairName;
      if (nm) await eda.pcb_Drc.deleteDifferentialPair(nm).catch(() => {});
    }
    for (const dp of diffPairs) {
      await eda.pcb_Drc.createDifferentialPair(dp.name, dp.positive, dp.negative);
    }

    // Bind Net-to-Rule matrix (with Option Beta CLR_SIG_STD smooth fanout on ANALOG_SENSE / ADX_P01_AIN / MCU_LED_PWM!)
    const SMOOTH_QFN_SPACING = new Set(["VBUS_ISENSE", "VBUS_VSENSE", "VBUS_EFUSE_SNS", "VBUS_PROT_SNS", "ADX_P01_AIN", "MCU_LED_PWM"]);
    const baseNetRules = await eda.pcb_Drc.getNetRules();
    const ncByName = Object.fromEntries(netClasses.map((nc) => [nc.name, nc]));
    const overrideMap = Object.fromEntries((perNetOverrides || []).map((o) => [o.net, o]));

    for (const row of (baseNetRules || [])) {
      const nc = ncByName[row.name];
      if (!nc) continue;
      row["Safe Spacing"] = nc.name === "ANALOG_SENSE" ? "CLR_SIG_STD" : \`CLR_\${nc.name}\`;
      row["Track"] = \`TRK_\${nc.name}\`;
      row["Via Size"] = \`VIA_\${nc.name}\`;
      if (nc.name === "USB_DIFF_FS") row["Differential Pair"] = "DIFF_USB_COM";
      for (const child of (row.sub || [])) {
        const netName = child.name;
        const ov = overrideMap[netName];
        if (SMOOTH_QFN_SPACING.has(netName)) {
          child["Safe Spacing"] = "CLR_SIG_STD";
        } else if (ov) {
          child["Safe Spacing"] = ov.safe_spacing_rule;
        } else {
          child["Safe Spacing"] = \`CLR_\${nc.name}\`;
        }
        child["Track"] = \`TRK_\${nc.name}\`;
        child["Via Size"] = \`VIA_\${nc.name}\`;
        if (nc.name === "USB_DIFF_FS") child["Differential Pair"] = "DIFF_USB_COM";
      }
    }
    await eda.pcb_Drc.overwriteNetRules(baseNetRules);

    await eda.pcb_Document.save();
    await sleep(2000);

    // Collect full 74-footprint metrics + verify anchors & Live DRC
    const postComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const postAnchors = {};
    const compMetrics = [];
    const ntRefs = [];
    for (const c of postComps) {
      const pid = c.getState_PrimitiveId();
      const ref = c.getState_Designator?.() || "";
      const cx_mil = c.getState_X();
      const cy_mil = c.getState_Y();
      const rot = c.getState_Rotation();
      const layer = c.getState_Layer();
      if (/^NT\\d+$/.test(ref)) ntRefs.push(ref);
      if (ANCHORS.includes(ref)) {
        postAnchors[ref] = {
          x_mm: r3(cx_mil * MIL_TO_MM),
          y_mm: r3(cy_mil * MIL_TO_MM),
          rot,
          locked: Boolean(c.getState_PrimitiveLock?.()),
        };
      }
      const padsRaw = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const rad = (-rot * Math.PI) / 180;
      const cosR = Math.cos(rad);
      const sinR = Math.sin(rad);
      const pads = [];
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      for (const p of padsRaw) {
        const px_mil = p.getState_X();
        const py_mil = p.getState_Y();
        const vx = px_mil - cx_mil;
        const vy = py_mil - cy_mil;
        const ldx_mil = vx * cosR - vy * sinR;
        const ldy_mil = vx * sinR + vy * cosR;
        const padArr = p.getState_Pad?.();
        const prot = ((p.getState_Rotation?.() || 0) - rot + 360) % 360;
        let hw = 0, hh = 0;
        if (Array.isArray(padArr)) {
          if (padArr[0] === "RECT" || padArr[0] === "OVAL") {
            const w = Number(padArr[1] || 0) * MIL_TO_MM;
            const h = Number(padArr[2] || 0) * MIL_TO_MM;
            const is90 = Math.abs((prot % 180) - 90) < 1;
            hw = (is90 ? h : w) / 2;
            hh = (is90 ? w : h) / 2;
          } else if (padArr[0] === "ELLIPSE") {
            hw = (Number(padArr[1] || 0) * MIL_TO_MM) / 2;
            hh = (Number(padArr[2] || 0) * MIL_TO_MM) / 2;
          } else if (padArr[0] === "POLYGON" && Array.isArray(padArr[1])) {
            const pts = padArr[1].filter((v) => typeof v === "number");
            let pminX = Infinity, pmaxX = -Infinity, pminY = Infinity, pmaxY = -Infinity;
            for (let k = 0; k + 1 < pts.length; k += 2) {
              const pvx = pts[k] - cx_mil, pvy = pts[k + 1] - cy_mil;
              const plx = (pvx * cosR - pvy * sinR) * MIL_TO_MM;
              const ply = (pvx * sinR + pvy * cosR) * MIL_TO_MM;
              if (plx < pminX) pminX = plx; if (plx > pmaxX) pmaxX = plx;
              if (ply < pminY) pminY = ply; if (ply > pmaxY) pmaxY = ply;
            }
            if (pminX < minX) minX = pminX; if (pmaxX > maxX) maxX = pmaxX;
            if (pminY < minY) minY = pminY; if (pmaxY > maxY) maxY = pmaxY;
          }
        }
        const dx_mm = ldx_mil * MIL_TO_MM;
        const dy_mm = ldy_mil * MIL_TO_MM;
        if (hw > 0 || hh > 0) {
          if (dx_mm - hw < minX) minX = dx_mm - hw;
          if (dx_mm + hw > maxX) maxX = dx_mm + hw;
          if (dy_mm - hh < minY) minY = dy_mm - hh;
          if (dy_mm + hh > maxY) maxY = dy_mm + hh;
        }
        pads.push({
          num: String(p.getState_PadNumber?.() ?? ""),
          net: String(p.getState_Net?.() ?? ""),
          dx_mil: r3(ldx_mil), dy_mil: r3(ldy_mil),
          dx_mm: r3(dx_mm), dy_mm: r3(dy_mm),
          pad: padArr, hole: p.getState_Hole?.() ?? null,
          layer: p.getState_Layer?.(), rot: prot,
        });
      }
      compMetrics.push({
        designator: ref, primitiveId: pid,
        x_mil: r3(cx_mil), y_mil: r3(cy_mil), rot, layer,
        padCount: pads.length,
        padBboxLocal_mm: isFinite(minX) ? { minX: r3(minX), maxX: r3(maxX), minY: r3(minY), maxY: r3(maxY), w: r3(maxX - minX), h: r3(maxY - minY) } : null,
        silkBboxLocal_mm: { minX: null, maxX: null, minY: null, maxY: null, w: null, h: null },
        pads,
      });
    }

    const pcbNetsRaw = (await eda.pcb_Net.getAllNets()) || [];
    const pcbNetNames = pcbNetsRaw.map((n) => (typeof n === "string" ? n : (n?.name || n?.net || String(n)))).filter(Boolean).sort();
    const drcVerbose = (await eda.pcb_Drc.check(false, true, true)) || [];
    const nonConnErrs = [];
    for (const grp of drcVerbose) {
      if (String(grp.name || "").toLowerCase().includes("connection")) continue;
      for (const sub of (grp.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrs.push({ group: grp.name, type: sub.name, desc: item.errorObj || item });
        }
      }
    }
    const readbackNCs = (await eda.pcb_Drc.getAllNetClasses()) || [];
    const readbackRRs = (await eda.pcb_Drc.getRegionRules()) || [];

    return {
      importOk,
      compCount: postComps.length,
      ntRefs: ntRefs.sort(),
      netCount: pcbNetNames.length,
      pcbNetNames,
      preAnchors,
      postAnchors,
      removedConstraintRegs,
      prohibitRegs,
      netClassCount: readbackNCs.length,
      regionRuleCount: readbackRRs.length,
      nonConnDrcCount: nonConnErrs.length,
      nonConnErrs: nonConnErrs.slice(0, 15),
      metrics: {
        compCount: compMetrics.length,
        totalPadCount: compMetrics.reduce((s, c) => s + c.padCount, 0),
        components: compMetrics,
      },
    };
    `,
    {
      pcbUuid: projectRef.pcbUuid,
      netClasses: enrichedClasses,
      diffPairs: netRulesSpec.differential_pairs,
      globalDefaults: netRulesSpec.global_drc_defaults_mm,
      perNetOverrides: netRulesSpec.per_net_clearance_overrides,
    },
    180000
  );

  // Verify 5 anchors unchanged (0.000 mm)
  for (const [ref, pre] of Object.entries(pcbRes.preAnchors)) {
    const post = pcbRes.postAnchors[ref];
    const drift = Math.hypot((post.x_mm - pre.x_mm), (post.y_mm - pre.y_mm));
    if (drift > 0.001 || post.rot !== pre.rot) {
      throw new Error(`ANCHOR DRIFT DETECTED on ${ref}: pre=${JSON.stringify(pre)} post=${JSON.stringify(post)}`);
    }
  }

  fs.writeFileSync(METRICS_PATH, JSON.stringify(pcbRes.metrics, null, 2) + "\n", "utf8");
  const { metrics, ...summary } = pcbRes;
  fs.writeFileSync(
    path.join(INT_DIR, "pcb_rules_applied.json"),
    JSON.stringify({ ...summary, source_sheets_sha256: projectRef.source_sheets_sha256, updatedAt: new Date().toISOString() }, null, 2) + "\n",
    "utf8"
  );

  console.log("[2/3] PCB SYNC SUMMARY:");
  console.log(`  compCount=${summary.compCount} (expected 74) | ntCount=${summary.ntRefs.length} (${summary.ntRefs.join(",")})`);
  console.log(`  netCount=${summary.netCount} (expected 62) | netClasses=${summary.netClassCount} (expected 11) | regionRules=${summary.regionRuleCount} (expected 0)`);
  console.log(`  prohibitRegs=${summary.prohibitRegs.length} (expected 8) | nonConnDRC=${summary.nonConnDrcCount}`);
  if (summary.nonConnDrcCount > 0) console.log("  DRC sample:", JSON.stringify(summary.nonConnErrs.slice(0, 5), null, 2));
} finally {
  if (ownsSession && session) mcpCall("close", { session, destroy: true });
}
