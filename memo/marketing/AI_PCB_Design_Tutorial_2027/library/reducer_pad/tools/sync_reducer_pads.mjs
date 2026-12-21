#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * ADX Reducer Pad Bridge Copper Synchronizer
 *
 * Idempotently detects all ADX Reducer Pads (ADX_RED_* / ADX_STAR_TIE_* / ADX_Type=ReducerPad)
 * on the active EasyEDA Pro PCB, removes stale tool-managed bridge fills, generates tapered
 * isBridgingCopper=true FILL polygons matching each pad's live coordinates / rotation / layer
 * (Top or Bottom) and live connected net pair, preserves DRC rules, rebuilds copper pours,
 * and runs Live PCB DRC verification.
 *
 * Usage:
 *   node sync_reducer_pads.mjs --session <sessionId> [--dry-run] [--clean-only] [--no-drc] [--report <jsonPath>]
 *   node sync_reducer_pads.mjs --project <projectUuid> [--dry-run] [--clean-only] [--no-drc] [--report <jsonPath>]
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const TOOLS_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const ROOT_DIR = path.resolve(TOOLS_DIR, "..");
const REPO_ROOT = path.resolve(ROOT_DIR, "../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const CATALOG_PATH = path.join(ROOT_DIR, "spec/catalog.json");

function parseArgs(argv) {
  const opts = {
    session: null,
    project: null,
    dryRun: false,
    cleanOnly: false,
    noDrc: false,
    reportPath: null,
    timeoutMs: 90000,
  };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--session" && argv[i + 1]) opts.session = argv[++i];
    else if (a === "--project" && argv[i + 1]) opts.project = argv[++i];
    else if (a === "--report" && argv[i + 1]) opts.reportPath = path.resolve(argv[++i]);
    else if (a === "--timeout" && argv[i + 1]) opts.timeoutMs = Number(argv[++i]);
    else if (a === "--dry-run") opts.dryRun = true;
    else if (a === "--clean-only") opts.cleanOnly = true;
    else if (a === "--no-drc") opts.noDrc = true;
    else if (a === "-h" || a === "--help") {
      console.log(`Usage:
  node sync_reducer_pads.mjs --session <sessionId> [options]
  node sync_reducer_pads.mjs --project <projectUuid> [options]

Options:
  --dry-run          Inspect Reducer Pads and planned bridges without modifying PCB
  --clean-only       Remove existing tool-managed bridge copper fills only
  --no-drc           Skip live PCB DRC check after syncing
  --report <path>    Save JSON sync report to file
  --timeout <ms>     MCP invoke timeout (default: 90000)`);
      process.exit(0);
    } else {
      throw new Error(`Unknown argument: ${a}`);
    }
  }
  return opts;
}

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 90000) {
  const tmpFile = path.join(TOOLS_DIR, `.tmp_sync_${Date.now()}_${process.pid}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

async function main() {
  const opts = parseArgs(process.argv);
  const catalog = JSON.parse(fs.readFileSync(CATALOG_PATH, "utf8"));

  // Check bridge health first (agent_rules.md)
  const doc = mcpCall("doctor", {});
  if (!doc?.data?.connected) {
    throw new Error(`EasyEDA Pro bridge not connected: ${JSON.stringify(doc)}`);
  }

  let session = opts.session;
  let ownsSession = false;

  if (!session && opts.project) {
    const openResp = mcpCall("open", {});
    session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
    if (!session) throw new Error(`Failed to open isolated session: ${JSON.stringify(openResp)}`);
    ownsSession = true;
    await new Promise((r) => setTimeout(r, 2500));
  }

  if (!session) {
    // Auto-select if exactly 1 alive user/cli session has a project open; otherwise fail safely!
    const sl = mcpCall("session.list", {});
    const alive = (sl?.data || []).filter((s) => s.status === "alive");
    const withProj = alive.filter((s) => s.path || (s.title && s.title.includes("|")));
    if (withProj.length === 1) {
      session = withProj[0].sessionId;
      console.log(`[SYNC] Auto-selected active session: ${session} (${withProj[0].title})`);
    } else {
      console.error("[SYNC] Multiple or zero active project sessions found. Please pass --session <id> or --project <uuid>.");
      for (const s of alive) {
        console.error(`  - ${s.sessionId} [${s.origin}] ${s.title || "(no title)"} ${s.path || ""}`);
      }
      process.exit(2);
    }
  }

  try {
    const result = mcpInvoke(
      session,
      `
      const NL = String.fromCharCode(10);
      const MM_TO_MIL = 39.37007874015748;
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const snap = (v) => Math.round(v * 1000) / 1000;

      // Build quick lookup from catalog by device name & footprint name
      const byName = {};
      for (const d of INPUT.catalog.devices) {
        byName[d.name.toUpperCase()] = d;
        byName[d.footprint_name.toUpperCase()] = d;
      }

      if (INPUT.opts.project) {
        await eda.dmt_Project.openProject(INPUT.opts.project);
        await sleep(3000);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      }

      // Ensure a PCB document is active
      const curSrcProbe = String(await eda.sys_FileManager.getDocumentSource().catch(() => "") || "");
      if (!curSrcProbe.includes('"docType":"PCB"')) {
        const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
        if (!pcbs || pcbs.length === 0) throw new Error("No PCB document found in project.");
        await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
        await sleep(2000);
      }

      const curProjInfo = await eda.dmt_Project.getCurrentProjectInfo().catch(() => null);

      // Helper: identify Reducer Pad component and resolve its (w1_mm, w2_mm, category)
      const resolveReducerMeta = (compObj, rawAttrMap, pad1, pad2) => {
        const ref = String(compObj.getState_Designator?.() || "");
        const other = compObj.getState_OtherProperty?.() || {};
        const merged = { ...rawAttrMap, ...other };
        let devName = "";
        let fpName = "";
        try {
          if (merged.DeviceName) {
            const parsed = typeof merged.DeviceName === "string" ? JSON.parse(merged.DeviceName) : merged.DeviceName;
            devName = String(parsed?.name || "");
          }
        } catch { devName = String(merged.DeviceName || ""); }
        try {
          if (merged.FootprintName) {
            const parsed = typeof merged.FootprintName === "string" ? JSON.parse(merged.FootprintName) : merged.FootprintName;
            fpName = String(parsed?.name || "");
          }
        } catch { fpName = String(merged.FootprintName || ""); }
        const fpState = String(compObj.getState_FootprintName?.() || merged.Footprint || fpName || "");
        const nameState = String(compObj.getState_Name?.() || devName || "");

        const adxType = String(merged.ADX_Type || "");
        const isReducer =
          adxType === "ReducerPad" ||
          /^ADX_(?:FP_)?(?:RED|STAR_TIE)/i.test(fpState) ||
          /^ADX_(?:RED|STAR_TIE)/i.test(nameState) ||
          /^ADX_(?:RED|STAR_TIE)/i.test(devName);

        if (!isReducer) return null;

        // 1) Exact catalog match
        const catHit =
          byName[nameState.toUpperCase()] ||
          byName[devName.toUpperCase()] ||
          byName[fpState.toUpperCase()] ||
          null;
        if (catHit) {
          return {
            ref,
            deviceName: nameState || devName || catHit.name,
            footprintName: fpState || catHit.footprint_name,
            category: catHit.category,
            w1Mm: catHit.geometry_mm.wide_width,
            w2Mm: catHit.geometry_mm.thin_width,
            source: "catalog",
          };
        }

        // 2) Custom attributes ADX_Wide_mm / ADX_Thin_mm
        if (merged.ADX_Wide_mm && merged.ADX_Thin_mm) {
          return {
            ref,
            deviceName: nameState || devName,
            footprintName: fpState,
            category: String(merged.ADX_Category || "reducer"),
            w1Mm: Number(merged.ADX_Wide_mm),
            w2Mm: Number(merged.ADX_Thin_mm),
            source: "attributes",
          };
        }

        // 3) Name pattern ADX_RED_150_020 or ADX_FP_RED_150_020
        const m = (nameState + " " + devName + " " + fpState).match(/RED_(\d{3})_(\d{3})/i);
        if (m) {
          return {
            ref,
            deviceName: nameState || devName,
            footprintName: fpState,
            category: "reducer",
            w1Mm: Number(m[1]) / 100,
            w2Mm: Number(m[2]) / 100,
            source: "name_pattern",
          };
        }

        // 4) Fallback from live pad dimensions (RECT [type, L_mil, W_mil, r])
        const padW = (p) => {
          const arr = p?.pad;
          if (Array.isArray(arr) && arr.length >= 3) return Number(arr[2]) / MM_TO_MIL;
          return 0.25;
        };
        return {
          ref,
          deviceName: nameState || devName,
          footprintName: fpState,
          category: /STAR/i.test(nameState + fpState) ? "star_tie" : "reducer",
          w1Mm: snap(padW(pad1)),
          w2Mm: snap(padW(pad2)),
          source: "pad_geometry",
        };
      };

      // Parse COMPONENT raw attrs from .epcb so we always see DeviceName & custom attrs
      const rawInit = String(await eda.sys_FileManager.getDocumentSource() || "");
      const compRawAttrs = {};
      for (const line of rawInit.split(/\\r?\\n/)) {
        if (line.startsWith('{"type":"COMPONENT"')) {
          const parts = line.split("||");
          if (parts.length === 2) {
            try {
              const head = JSON.parse(parts[0]);
              const body = JSON.parse(parts[1].replace(/\\|$/, ""));
              compRawAttrs[head.id] = body.attrs || {};
            } catch {}
          }
        }
      }

      // Scan all PCB components
      const allComps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
      const detected = [];
      const warnings = [];
      for (const c of allComps) {
        const cid = c.getState_PrimitiveId();
        const ref = String(c.getState_Designator?.() || "");
        const layer = c.getState_Layer?.();
        const ps = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid)) || [];
        const pads = ps.map((p) => ({
          num: String(p.getState_PadNumber?.() ?? ""),
          net: String(p.getState_Net?.() ?? ""),
          layer: p.getState_Layer?.(),
          x: snap(p.getState_X?.()),
          y: snap(p.getState_Y?.()),
          pad: p.getState_Pad?.(),
        }));
        const p1 = pads.find((p) => p.num === "1");
        const p2 = pads.find((p) => p.num === "2");
        const meta = resolveReducerMeta(c, compRawAttrs[cid] || {}, p1, p2);
        if (!meta) {
          if (/^(?:[A-Z]_)?NT\\d+$/i.test(ref)) {
            warnings.push({ ref, code: "UNRECOGNIZED_NT_DESIGNATOR", message: "Designator matches NT reducer naming but component is not tagged as ADX ReducerPad." });
          }
          continue;
        }

        if (pads.length !== 2 || !p1 || !p2) {
          warnings.push({ ref, code: "INVALID_PAD_COUNT", padCount: pads.length });
          continue;
        }
        if (layer !== 1 && layer !== 2) {
          warnings.push({ ref, code: "UNSUPPORTED_LAYER", layer });
          continue;
        }

        let status = "READY";
        if (!p1.net || !p2.net) status = "SKIPPED_UNCONNECTED";
        else if (p1.net === p2.net) status = "SKIPPED_SAME_NET";

        detected.push({
          ...meta,
          compId: cid,
          layer,
          x: snap(c.getState_X?.()),
          y: snap(c.getState_Y?.()),
          rotation: c.getState_Rotation?.(),
          p1,
          p2,
          status,
        });
      }

      // Identify existing tool-managed bridge fills by matching isBridgingCopper===true AND networkList pair belonging to any detected Reducer Pad!
      // This avoids relying on non-standard sentinel properties that EasyEDA may normalize on save, while preserving unrelated manual bridges.
      const netPairKey = (nets) => [...new Set((nets || []).filter(Boolean))].sort().join("||");
      const managedPairKeys = new Set(
        detected
          .filter((d) => d.status === "READY")
          .map((d) => netPairKey([d.p1.net, d.p2.net]))
      );

      const managedFillIds = [];
      let manualBridgeFillsPreserved = 0;
      for (const line of rawInit.split(/\\r?\\n/)) {
        if (line.startsWith('{"type":"FILL"')) {
          const parts = line.split("||");
          if (parts.length === 2) {
            try {
              const head = JSON.parse(parts[0]);
              const body = JSON.parse(parts[1].replace(/\\|$/, ""));
              if (body.isBridgingCopper === true) {
                const k = netPairKey(body.networkList);
                if (managedPairKeys.has(k)) managedFillIds.push(head.id);
                else manualBridgeFillsPreserved++;
              }
            } catch {}
          }
        }
      }

      if (INPUT.opts.dryRun) {
        return {
          mode: "dry-run",
          project: curProjInfo?.friendlyName || curProjInfo?.name || null,
          detectedCount: detected.length,
          readyCount: detected.filter((d) => d.status === "READY").length,
          existingManagedFills: managedFillIds.length,
          manualBridgeFillsPreserved,
          detected,
          warnings,
        };
      }

      // Snapshot DRC rules BEFORE any setDocumentSource() so we can preserve/restore them!
      const drcCfgBefore = await eda.pcb_Drc.getCurrentRuleConfiguration().catch(() => null);
      const netRulesBefore = await eda.pcb_Drc.getNetRules().catch(() => null);
      const regionRulesBefore = eda.pcb_Drc.getRegionRules ? await eda.pcb_Drc.getRegionRules().catch(() => null) : null;

      // Step A: Delete stale tool-managed bridge fills via native API
      let removedCount = 0;
      for (const fid of managedFillIds) {
        try {
          await eda.pcb_PrimitiveFill.delete(fid);
          removedCount++;
        } catch {}
      }

      // Step B: Create fresh trapezoid/tie fills for all READY Reducer Pads (unless --clean-only)
      const makePolygonPts = (p1, p2, w1Mm, w2Mm) => {
        const dx = p2.x - p1.x;
        const dy = p2.y - p1.y;
        const len = Math.hypot(dx, dy) || 1;
        const nx = -dy / len;
        const ny = dx / len;
        const h1 = (w1Mm * MM_TO_MIL) / 2.0;
        const h2 = (w2Mm * MM_TO_MIL) / 2.0;
        return [
          snap(p1.x + nx * h1), snap(p1.y + ny * h1), "L",
          snap(p2.x + nx * h2), snap(p2.y + ny * h2),
          snap(p2.x - nx * h2), snap(p2.y - ny * h2),
          snap(p1.x - nx * h1), snap(p1.y - ny * h1),
          snap(p1.x + nx * h1), snap(p1.y + ny * h1),
        ];
      };

      const created = [];
      if (!INPUT.opts.cleanOnly) {
        for (const item of detected) {
          if (item.status !== "READY") continue;
          const pts = makePolygonPts(item.p1, item.p2, item.w1Mm, item.w2Mm);
          const poly = eda.pcb_MathPolygon.createPolygon(pts);
          // Create on the component's current layer (1=Top, 2=Bottom) with standard 0 width
          const f = await eda.pcb_PrimitiveFill.create(item.layer, poly, item.p1.net, 0, 1, false);
          created.push({
            ref: item.ref,
            fillId: f.getState_PrimitiveId(),
            layer: item.layer,
            nets: [item.p1.net, item.p2.net],
            w1Mm: item.w1Mm,
            w2Mm: item.w2Mm,
          });
        }
      }

      await eda.pcb_Document.save();
      await sleep(800);

      // Step C: Patch created fills in .epcb to isBridgingCopper=true & networkList=[net1, net2]
      let patchedCount = 0;
      if (created.length > 0) {
        const byFillId = Object.fromEntries(created.map((x) => [x.fillId, x]));
        const rawNow = String(await eda.sys_FileManager.getDocumentSource() || "");
        const nextSrc = rawNow.split(/\\r?\\n/).map((line) => {
          if (line.startsWith('{"type":"FILL"')) {
            const parts = line.split("||");
            if (parts.length === 2) {
              const head = JSON.parse(parts[0]);
              const spec = byFillId[head.id];
              if (spec) {
                const body = JSON.parse(parts[1].replace(/\\|$/, ""));
                body.isBridgingCopper = true;
                body.networkList = spec.nets;
                body.netName = "";
                body.preNet = "";
                patchedCount++;
                return parts[0] + "||" + JSON.stringify(body) + "|";
              }
            }
          }
          return line;
        }).join(NL);

        await eda.sys_FileManager.setDocumentSource(nextSrc);
        await sleep(1800);

        // Verify & restore DRC rules if setDocumentSource() altered anything
        if (drcCfgBefore?.config) {
          const drcCfgAfter = await eda.pcb_Drc.getCurrentRuleConfiguration().catch(() => null);
          if (JSON.stringify(drcCfgAfter?.config) !== JSON.stringify(drcCfgBefore.config)) {
            await eda.pcb_Drc.overwriteCurrentRuleConfiguration(drcCfgBefore.config).catch(() => {});
          }
        }
        if (Array.isArray(netRulesBefore)) {
          const netRulesAfter = await eda.pcb_Drc.getNetRules().catch(() => null);
          if (JSON.stringify(netRulesAfter) !== JSON.stringify(netRulesBefore)) {
            await eda.pcb_Drc.overwriteNetRules(netRulesBefore).catch(() => {});
          }
        }
        if (Array.isArray(regionRulesBefore) && regionRulesBefore.length > 0 && eda.pcb_Drc.overwriteRegionRules) {
          const regionRulesAfter = await eda.pcb_Drc.getRegionRules().catch(() => null);
          if (JSON.stringify(regionRulesAfter) !== JSON.stringify(regionRulesBefore)) {
            await eda.pcb_Drc.overwriteRegionRules(regionRulesBefore).catch(() => {});
          }
        }
      }

      // Step D: Rebuild all copper pours (GND/Power pours respect updated bridge copper) & save
      try { await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); } catch {}
      await eda.pcb_Document.save();
      await sleep(1200);

      // Step E: Read back persisted bridge fills to verify isBridgingCopper & networkList survived save!
      const rawFinal = String(await eda.sys_FileManager.getDocumentSource() || "");
      const persistedManaged = [];
      for (const line of rawFinal.split(/\\r?\\n/)) {
        if (line.startsWith('{"type":"FILL"')) {
          const parts = line.split("||");
          if (parts.length === 2) {
            try {
              const head = JSON.parse(parts[0]);
              const body = JSON.parse(parts[1].replace(/\\|$/, ""));
              if (body.isBridgingCopper === true && managedPairKeys.has(netPairKey(body.networkList))) {
                persistedManaged.push({ id: head.id, layer: body.layerId, networkList: body.networkList });
              }
            } catch {}
          }
        }
      }

      // Step F: Live PCB DRC check
      let drcSummary = null;
      if (!INPUT.opts.noDrc) {
        const drcRaw = await eda.pcb_Drc.check(true, false, true);
        const items = [];
        for (const cat of (drcRaw || [])) {
          for (const sub of (cat.list || [])) {
            for (const it of (sub.list || [])) {
              items.push({
                cat: cat.name,
                sub: sub.name,
                rule: it.ruleName,
                obj1: (it.obj1?.typeName || "") + " " + (it.obj1?.suffix || ""),
                obj2: it.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
              });
            }
          }
        }
        drcSummary = { totalErrors: items.length, items };
      }

      return {
        mode: INPUT.opts.cleanOnly ? "clean-only" : "sync",
        project: curProjInfo?.friendlyName || curProjInfo?.name || null,
        detectedCount: detected.length,
        readyCount: detected.filter((d) => d.status === "READY").length,
        removedStaleCount: removedCount,
        manualBridgeFillsPreserved,
        createdCount: created.length,
        patchedCount,
        persistedManagedCount: persistedManaged.length,
        persistedManaged,
        detected,
        warnings,
        drcSummary,
      };
      `,
      { catalog, opts },
      opts.timeoutMs
    );

    if (opts.reportPath) {
      fs.mkdirSync(path.dirname(opts.reportPath), { recursive: true });
      fs.writeFileSync(opts.reportPath, JSON.stringify(result, null, 2) + "\n", "utf8");
    }

    console.log(`[SYNC OK] Project=${result.project || "(active)"} mode=${result.mode}`);
    console.log(`  Detected Reducer Pads : ${result.detectedCount} (READY=${result.readyCount})`);
    console.log(`  Removed stale bridges : ${result.removedStaleCount ?? 0} | Manual bridges preserved: ${result.manualBridgeFillsPreserved}`);
    if (result.mode === "sync") {
      console.log(`  Created / Patched / Persisted : ${result.createdCount} / ${result.patchedCount} / ${result.persistedManagedCount}`);
      if (result.drcSummary) {
        console.log(`  Live PCB DRC Errors   : ${result.drcSummary.totalErrors}`);
      }
    }
    if (result.warnings?.length) {
      console.log("  Warnings:", JSON.stringify(result.warnings));
    }
    if (result.mode === "sync" && result.persistedManagedCount !== result.readyCount) {
      console.error("[SYNC ERROR] Persisted bridge count does not match READY Reducer Pad count!");
      process.exitCode = 1;
    }
  } finally {
    if (ownsSession && session) {
      mcpCall("session.close", { session, destroy: true });
    }
  }
}

main().catch((err) => {
  console.error("[SYNC FATAL]", err?.message || err);
  process.exit(1);
});
