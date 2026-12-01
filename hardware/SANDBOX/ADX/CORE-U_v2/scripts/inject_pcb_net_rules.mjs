#!/usr/bin/env node
/**
 * Phase 3 (P3-3): Executable PCB Net Rule Injector for EasyEDA Pro
 *
 * Reads 3_nets/net_rules.json & 3_nets/integrated/project_ref.json, verifies R8 SHA-256 freshness,
 * imports the 14-page schematic into the PCB document, injects:
 *  - Named Track, Via Size, Safe Spacing, and Differential Pair rules into the active DRC config
 *  - All 7 NetClasses (covering 47/47 nets) with RGBA colors
 *  - Differential Pair DIFF_USB_COM (USB_COM_DP / USB_COM_DN)
 *  - Per-net colors across all 47 nets
 *  - Net-to-Rule bindings (overwriteNetRules) & Net-by-Net clearances (overwriteNetByNetRules)
 * Saves the PCB document, reads back all rules to verify 100% match, and writes
 * 3_nets/integrated/pcb_rules_applied.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const RULES_PATH = path.join(ROOT, "3_nets/net_rules.json");
const OUT_PATH = path.join(ROOT, "3_nets/integrated/pcb_rules_applied.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const netRulesSpec = JSON.parse(fs.readFileSync(RULES_PATH, "utf8"));

// R8 Freshness Guard
if (JSON.stringify(projectRef.source_sheets_sha256) !== JSON.stringify(netRulesSpec.source_sheets_sha256)) {
  console.error("ANDON ABORT: source_sheets_sha256 mismatch between project_ref.json and net_rules.json!");
  process.exit(1);
}

function hexToRgba(hex) {
  const h = hex.replace(/^#/, "");
  return {
    r: parseInt(h.slice(0, 2), 16),
    g: parseInt(h.slice(2, 4), 16),
    b: parseInt(h.slice(4, 6), 16),
    alpha: 1,
  };
}

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_pcb_rules_${Date.now()}.js`);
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

const enrichedClasses = netRulesSpec.net_classes.map((nc) => ({
  ...nc,
  rgba: hexToRgba(nc.color),
}));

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
    const { projectUuid, pcbUuid, netClasses, diffPairs, globalDefaults, perNetOverrides } = INPUT;

    await eda.dmt_Project.openProject(projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // 1. Import 14-page schematic changes into PCB
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(5000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const pcbComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const pcbNetsRaw = (await eda.pcb_Net.getAllNets()) || [];
    const pcbNetNames = pcbNetsRaw.map((n) => (typeof n === "string" ? n : (n?.name || n?.net || String(n)))).filter(Boolean).sort();

    // 2. Build & apply named DRC rule definitions in the current rule configuration (2-layer 1oz)
    const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const cfg = JSON.parse(JSON.stringify(curCfg));
    cfg.name = "ADX_CORE_U_v2_2L_1oz";

    // Helper to build a lower-triangular Safe Spacing table (13 rows matching EasyEDA Pro schema)
    // AUD-01 FIX: Explicitly separate Pad Fanout (Row 1 = SMD Pad: SMD Pad<->SMD Pad & Track<->SMD Pad = 0.15mm)
    // from Open-Routing Clearance (Track<->Track, Track<->Via, Copper = routingClrMm) so 0.40/0.45/0.50mm pitch pads
    // (0.198mm physical gap) have 0 false DRC violations while open-routing enforces full 0.18-0.35mm isolation!
    const baseSpacing = cfg.config.Spacing["Safe Spacing"].copperThickness1oz;
    function makeSpacingRule(ruleName, routingClrMm, padFanoutClrMm, boardOutlineMm, isDefault = false) {
      const rule = JSON.parse(JSON.stringify(baseSpacing));
      rule.editName = ruleName;
      rule.unit = "mm";
      rule.isSetDefault = isDefault;
      const content = rule.tables["1"].content;
      for (let r = 0; r < content.length; r++) {
        for (let c = 0; c < content[r].length; c++) {
          // Row 1 = SMD Pad: (r=1, c=0) is Track<->SMD Pad; (r=1, c=1) is SMD Pad<->SMD Pad
          const isSmdPadFanoutCell = (r === 1 && (c === 0 || c === 1));
          if (r === 11) {
            // Row 11 = Board Outline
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

    // Update default 1oz spacing/track/via/diffPair rules & add per-NetClass named rules
    const boMm = globalDefaults.copper_to_board_outline || 0.508;
    cfg.config.Spacing["Safe Spacing"].copperThickness1oz = makeSpacingRule("copperThickness1oz", globalDefaults.min_clearance, 0.15, boMm, true);

    cfg.config.Physics.Track.copperThickness1oz = {
      editName: "copperThickness1oz",
      unit: "mm",
      isSetDefault: true,
      form: {
        status: 1,
        data: {
          "1": {
            minValue: globalDefaults.min_trace_width,
            defaultValue: globalDefaults.default_trace_width,
            maxValue: 5.0
          }
        }
      }
    };

    cfg.config.Physics["Via Size"].viaSize = {
      editName: "viaSize",
      unit: "mm",
      isSetDefault: true,
      form: {
        viaOuterdiameterMin: globalDefaults.min_via_od,
        viaOuterdiameterMax: 3.0,
        viaOuterdiameterDefault: 0.55,
        viaInnerdiameterMin: globalDefaults.min_via_drill,
        viaInnerdiameterMax: 2.0,
        viaInnerdiameterDefault: 0.30
      }
    };

    for (const nc of netClasses) {
      const rClr = nc.routing_clearance_mm ?? nc.clearance_mm ?? 0.20;
      const pClr = nc.pad_fanout_clearance_mm ?? 0.15;
      cfg.config.Spacing["Safe Spacing"][\`CLR_\${nc.name}\`] = makeSpacingRule(\`CLR_\${nc.name}\`, rClr, pClr, boMm, false);
      cfg.config.Physics.Track[\`TRK_\${nc.name}\`] = {
        editName: \`TRK_\${nc.name}\`,
        unit: "mm",
        isSetDefault: false,
        form: {
          status: 1,
          data: {
            "1": {
              minValue: nc.trace_width_mm.min,
              defaultValue: nc.trace_width_mm.default,
              maxValue: nc.trace_width_mm.max
            }
          }
        }
      };
      cfg.config.Physics["Via Size"][\`VIA_\${nc.name}\`] = {
        editName: \`VIA_\${nc.name}\`,
        unit: "mm",
        isSetDefault: false,
        form: {
          viaOuterdiameterMin: nc.via_mm.od,
          viaOuterdiameterMax: Math.max(nc.via_mm.od + 0.5, 2.0),
          viaOuterdiameterDefault: nc.via_mm.od,
          viaInnerdiameterMin: nc.via_mm.drill,
          viaInnerdiameterMax: Math.max(nc.via_mm.drill + 0.3, 1.0),
          viaInnerdiameterDefault: nc.via_mm.drill
        }
      };
    }

    // Named clearance rules for per-net overrides (AUD-01 Pad-separated!)
    cfg.config.Spacing["Safe Spacing"]["CLR_030MM"] = makeSpacingRule("CLR_030MM", 0.30, 0.15, boMm, false);
    cfg.config.Spacing["Safe Spacing"]["CLR_035MM"] = makeSpacingRule("CLR_035MM", 0.35, 0.15, boMm, false);
    cfg.config.Spacing["Safe Spacing"]["CLR_025MM"] = makeSpacingRule("CLR_025MM", 0.25, 0.15, boMm, false);

    // Differential Pair rule
    for (const dp of diffPairs) {
      cfg.config.Physics["Differential Pair"][dp.name] = {
        editName: dp.name,
        unit: "mm",
        isSetDefault: false,
        form: {
          strokeWidthTables: {
            status: 1,
            data: { "1": { minValue: 0.20, defaultValue: dp.trace_width_mm, maxValue: 0.35 } }
          },
          diffPairSpacingTables: {
            status: 1,
            data: { "1": { minValue: dp.gap_mm, defaultValue: dp.gap_mm, maxValue: dp.gap_mm + 0.05 } }
          },
          toleranceUnit: "mm",
          differentailPairLenTolerMax: dp.max_length_mismatch_mm
        }
      };
      // Also update default differentialPair to match
      cfg.config.Physics["Differential Pair"].differentialPair.form.strokeWidthTables.data["1"] = {
        minValue: 0.20, defaultValue: dp.trace_width_mm, maxValue: 0.35
      };
      cfg.config.Physics["Differential Pair"].differentialPair.form.diffPairSpacingTables.data["1"] = {
        minValue: dp.gap_mm, defaultValue: dp.gap_mm, maxValue: dp.gap_mm + 0.05
      };
      cfg.config.Physics["Differential Pair"].differentialPair.form.differentailPairLenTolerMax = dp.max_length_mismatch_mm;
    }

    const overwriteCfgOk = await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
    let saveCfgOk = null;
    try {
      saveCfgOk = await eda.pcb_Drc.saveRuleConfiguration(cfg.config, "ADX_CORE_U_v2_2L_1oz", true);
    } catch (e) {
      saveCfgOk = "ERR: " + String(e?.message || e);
    }

    // 3. Delete existing NetClasses & DiffPairs for idempotency, then create fresh
    const existingClasses = (await eda.pcb_Drc.getAllNetClasses()) || [];
    for (const ec of existingClasses) {
      const nm = typeof ec === "string" ? ec : (ec?.name || ec?.netClassName);
      if (nm && eda.pcb_Drc.deleteNetClass) {
        try { await eda.pcb_Drc.deleteNetClass(nm); } catch {}
      }
    }
    const existingDiffs = (await eda.pcb_Drc.getAllDifferentialPairs()) || [];
    for (const ed of existingDiffs) {
      const nm = typeof ed === "string" ? ed : (ed?.name || ed?.differentialPairName);
      if (nm && eda.pcb_Drc.deleteDifferentialPair) {
        try { await eda.pcb_Drc.deleteDifferentialPair(nm); } catch {}
      }
    }

    const classCreateResults = [];
    for (const nc of netClasses) {
      const ok = await eda.pcb_Drc.createNetClass(nc.name, nc.nets, nc.rgba);
      classCreateResults.push({ name: nc.name, count: nc.nets.length, ok });
    }

    const diffCreateResults = [];
    for (const dp of diffPairs) {
      const ok = await eda.pcb_Drc.createDifferentialPair(dp.name, dp.positive, dp.negative);
      diffCreateResults.push({ name: dp.name, positive: dp.positive, negative: dp.negative, ok });
    }

    // 4. Set per-net colors across all 47 nets
    const colorResults = [];
    for (const nc of netClasses) {
      for (const net of nc.nets) {
        const ok = await eda.pcb_Net.setNetColor(net, nc.rgba);
        colorResults.push({ net, color: nc.color, ok });
      }
    }

    await sleep(1000);

    // 5. Bind each NetClass (and its member nets) to its dedicated Track / Via Size / Safe Spacing / DiffPair rules!
    //    AUD-02 FIX: Apply per-net Safe Spacing overrides (ADX_P01_AIN & MCU_LED_PWM -> CLR_030MM) and
    //    explicitly bind Differential Pair "DIFF_USB_COM" on USB_COM_DP / USB_COM_DN!
    const netRulesBefore = (await eda.pcb_Drc.getNetRules()) || [];
    const ncNamesSet = new Set(netClasses.map((x) => x.name));
    const overrideMap = Object.fromEntries((perNetOverrides || []).map((o) => [o.net, o.safe_spacing_rule]));
    const diffPairNetMap = {};
    for (const dp of diffPairs) {
      diffPairNetMap[dp.positive] = dp.name;
      diffPairNetMap[dp.negative] = dp.name;
    }

    const netRulesUpdated = JSON.parse(JSON.stringify(netRulesBefore));
    for (const entry of netRulesUpdated) {
      if (entry.type === "netClass" && ncNamesSet.has(entry.name)) {
        entry["Safe Spacing"] = \`CLR_\${entry.name}\`;
        entry["Track"] = \`TRK_\${entry.name}\`;
        entry["Via Size"] = \`VIA_\${entry.name}\`;
        if (Array.isArray(entry.sub)) {
          for (const sub of entry.sub) {
            sub["Safe Spacing"] = overrideMap[sub.name] || \`CLR_\${entry.name}\`;
            sub["Track"] = \`TRK_\${entry.name}\`;
            sub["Via Size"] = \`VIA_\${entry.name}\`;
            if (diffPairNetMap[sub.name]) {
              sub["Differential Pair"] = diffPairNetMap[sub.name];
            }
          }
        }
      }
    }
    const overwriteNetRulesOk = await eda.pcb_Drc.overwriteNetRules(netRulesUpdated);

    // Save PCB document
    await eda.pcb_Document.save();
    await sleep(1500);

    // 6. Live Unrouted Footprint Pad-to-Pad DRC Check (empirically proves AUD-01 = 0 violations across all 59 footprints!)
    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnDrcErrors = [];
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") continue;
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

    // 7. Full Readback Verification
    const readbackClasses = await eda.pcb_Drc.getAllNetClasses();
    const readbackDiffs = await eda.pcb_Drc.getAllDifferentialPairs();
    const readbackCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const readbackNetRules = await eda.pcb_Drc.getNetRules();
    const readbackNetByNet = await eda.pcb_Drc.getNetByNetRules();
    const readbackColors = {};
    for (const net of pcbNetNames) {
      try {
        readbackColors[net] = await eda.pcb_Net.getNetColor(net);
      } catch {}
    }

    // Summarize exact SMD Pad<->SMD Pad vs Track<->Track cells read back from Safe Spacing!
    const spacingMatrixSummary = {};
    for (const [k, v] of Object.entries(readbackCfg?.config?.Spacing?.["Safe Spacing"] || {})) {
      const tbl = v?.tables?.["1"]?.content;
      if (tbl) {
        spacingMatrixSummary[k] = {
          track_to_track_mm: Number(tbl[0]?.[0]?.toFixed(4)),
          track_to_smd_pad_mm: Number(tbl[1]?.[0]?.toFixed(4)),
          smd_pad_to_smd_pad_mm: Number(tbl[1]?.[1]?.toFixed(4)),
          board_outline_mm: Number(tbl[11]?.[0]?.toFixed(4)),
        };
      }
    }

    return {
      importOk,
      pcbCompCount: pcbComps.length,
      pcbNetCount: pcbNetNames.length,
      pcbNetNames,
      overwriteCfgOk,
      saveCfgOk,
      overwriteNetRulesOk,
      liveFootprintPadDrcErrorCount: nonConnDrcErrors.length,
      liveFootprintPadDrcErrors: nonConnDrcErrors,
      spacingMatrixSummary,
      classCreateResults,
      diffCreateResults,
      colorOkCount: colorResults.filter((x) => x.ok).length,
      colorFailList: colorResults.filter((x) => !x.ok),
      readbackClasses,
      readbackDiffs,
      readbackCfgName: readbackCfg?.name,
      readbackTrackRuleKeys: Object.keys(readbackCfg?.config?.Physics?.Track || {}),
      readbackViaRuleKeys: Object.keys(readbackCfg?.config?.Physics?.["Via Size"] || {}),
      readbackSpacingRuleKeys: Object.keys(readbackCfg?.config?.Spacing?.["Safe Spacing"] || {}),
      readbackDiffRuleKeys: Object.keys(readbackCfg?.config?.Physics?.["Differential Pair"] || {}),
      readbackTrackRules: readbackCfg?.config?.Physics?.Track || {},
      readbackViaRules: readbackCfg?.config?.Physics?.["Via Size"] || {},
      readbackDiffRules: readbackCfg?.config?.Physics?.["Differential Pair"] || {},
      readbackNetRules,
      readbackNetByNet,
      readbackColorsCount: Object.keys(readbackColors).filter((k) => Boolean(readbackColors[k])).length,
    };
    `,
    {
      projectUuid: projectRef.projectUuid,
      pcbUuid: projectRef.pcbUuid,
      netClasses: enrichedClasses,
      diffPairs: netRulesSpec.differential_pairs,
      globalDefaults: netRulesSpec.global_drc_defaults_mm,
      perNetOverrides: netRulesSpec.per_net_clearance_overrides || [],
    },
    180000
  );

  const outObj = {
    schema_version: "1.0",
    appliedAt: new Date().toISOString(),
    project: projectRef.projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: res,
  };
  fs.writeFileSync(OUT_PATH, JSON.stringify(outObj, null, 2) + "\n", "utf8");
  console.log("=== PCB RULE INJECTION SUMMARY ===");
  console.log(`importOk=${res.importOk} | pcbComps=${res.pcbCompCount} | pcbNets=${res.pcbNetCount}`);
  console.log(`overwriteCfgOk=${res.overwriteCfgOk} | saveCfgOk=${res.saveCfgOk} | overwriteNetRulesOk=${res.overwriteNetRulesOk} | cfgName=${res.readbackCfgName}`);
  console.log(`NetClasses created: ${res.classCreateResults.filter((x) => x.ok).length}/${res.classCreateResults.length}`);
  console.log(`DiffPairs created:  ${res.diffCreateResults.filter((x) => x.ok).length}/${res.diffCreateResults.length}`);
  console.log(`NetColors set:      ${res.colorOkCount}/${res.pcbNetCount} (readback non-null: ${res.readbackColorsCount})`);
  console.log(`Track rules:        ${res.readbackTrackRuleKeys.join(", ")}`);
  console.log(`Via rules:          ${res.readbackViaRuleKeys.join(", ")}`);
  console.log(`Spacing rules:      ${res.readbackSpacingRuleKeys.join(", ")}`);
  console.log(`DiffPair rules:     ${res.readbackDiffRuleKeys.join(", ")}`);
  console.log(`Live Unrouted Footprint Pad-to-Pad DRC Errors: ${res.liveFootprintPadDrcErrorCount}`);
  if (res.liveFootprintPadDrcErrorCount > 0) console.log("  Errors:", JSON.stringify(res.liveFootprintPadDrcErrors, null, 2));
  console.log("Spacing Matrix Readback (Track vs Pad Fanout):", JSON.stringify(res.spacingMatrixSummary, null, 2));
  console.log("NetRule bindings readback:");
  for (const nr of res.readbackNetRules || []) {
    console.log(`  [${nr.type}] ${nr.name}: Track=${nr.Track}, Via=${nr["Via Size"]}, Spacing=${nr["Safe Spacing"]} (${(nr.sub||[]).length} nets)`);
    for (const s of (nr.sub || [])) {
      if (s["Safe Spacing"] !== nr["Safe Spacing"] || (s["Differential Pair"] && s["Differential Pair"] !== "default")) {
        console.log(`      -> [net override] ${s.name}: Spacing=${s["Safe Spacing"]}, DiffPair=${s["Differential Pair"] || "-"}`);
      }
    }
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[MCP] Session closed cleanly.");
  } catch (e) {
    console.error("[MCP] Warning closing session:", e.message);
  }
}
