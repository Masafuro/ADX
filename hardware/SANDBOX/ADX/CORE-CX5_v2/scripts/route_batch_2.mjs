#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route) Batch 2: Load verified zero-crossing switchbox plan outputs/batch2_plan.json (#12..#24)
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const PLAN = JSON.parse(fs.readFileSync(path.join(ROOT, "outputs/batch2_plan.json"), "utf8"));
const OUT_REPORT = path.join(ROOT, "5_route/batch2_report.json");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_b2_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 5 Batch 2 (#12..#24)...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    const B2_NETS = new Set([
      "ADX_P01_AIN", "ADX_P02_EXTCLK",
      "ADX_P08_CS", "ADX_P11_SCK", "ADX_P10_MISO", "ADX_P09_MOSI",
      "ADX_P06_SCL", "ADX_P07_SDA", "ADX_P04_TX", "ADX_P05_RX", "ADX_P03_DE",
      "SDI_SWCLK", "SDI_SWDIO",
    ]);

    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && B2_NETS.has(String(l.getState_Net?.() || "")));
      const oldVias = arr(await eda.pcb_PrimitiveVia.getAll()).filter((v) => B2_NETS.has(String(v.getState_Net?.() || "")));
      if (!oldLines.length && !oldVias.length) break;
      if (oldLines.length) await eda.pcb_PrimitiveLine.delete(oldLines.map((x) => x.getState_PrimitiveId()));
      if (oldVias.length) await eda.pcb_PrimitiveVia.delete(oldVias.map((x) => x.getState_PrimitiveId()));
      await sleep(250);
    }

    for (const [net, layer, w, x1, y1, x2, y2] of INPUT.segs) {
      await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM, y1 * MM, x2 * MM, y2 * MM, w * MM, false);
    }
    for (const [net, x, y, drill, od] of INPUT.vias) {
      await eda.pcb_PrimitiveVia.create(net, x * MM, y * MM, drill * MM, od * MM, 0, undefined, false);
    }

    await sleep(1500);

    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrors = [];
    const unroutedByNet = {};
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            const net = item.explanation?.param?.net || item.obj1?.net || "UNKNOWN";
            unroutedByNet[net] = (unroutedByNet[net] || 0) + 1;
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrors.push({
            cat: cat.name, sub: sub.name, rule: item.ruleName,
            obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
            obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            param: item.explanation?.param || null,
          });
        }
      }
    }

    const b2Unrouted = [...B2_NETS].filter((n) => (unroutedByNet[n] || 0) > 0);
    let saved = false;
    if (nonConnErrors.length === 0 && b2Unrouted.length === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    return {
      createdTracks: INPUT.segs.length,
      createdVias: INPUT.vias.length,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors: nonConnErrors.slice(0, 30),
      b2Unrouted,
      unroutedByNet,
      saved,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid, segs: PLAN.segs, vias: PLAN.vias });

  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log("=== GATE 5 BATCH 2 (#12..#24) SUMMARY ===");
  console.log(`tracks=${res.createdTracks} vias=${res.createdVias} | nonConnErrors=${res.nonConnErrorCount} | b2Unrouted=${JSON.stringify(res.b2Unrouted)} | saved=${res.saved}`);
  if (res.nonConnErrorCount > 0) console.log("DRC ERRORS:", JSON.stringify(res.nonConnErrors.slice(0, 20), null, 2));
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
