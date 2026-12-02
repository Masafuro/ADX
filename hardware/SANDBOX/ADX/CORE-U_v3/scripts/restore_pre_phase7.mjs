#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * 1-Command Restore of PCB to exact Pre-Phase-7 (Phase 6 Frozen) state.
 * Usage: node hardware/SANDBOX/ADX/CORE-U_v3/scripts/restore_pre_phase7.mjs
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const PCB_BAK = path.join(ROOT, "outputs/backup_pre_phase7/pcb_source_pre_phase7.epcb");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_restore_p7_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session for Sandbox_ADX_CORE_U_v3_INTEGRATED");

const pcbSrc = fs.readFileSync(PCB_BAK, "utf8");
const res = mcpInvoke(match.sessionId, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(600);
  await eda.sys_FileManager.setDocumentSource(INPUT.pcbSrc);
  await sleep(1500);
  await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
  await sleep(2000);
  await eda.pcb_Document.save();
  return { restored: true, bytes: INPUT.pcbSrc.length };
`, { pcbUuid: REF.pcbUuid, pcbSrc });

console.log("[RESTORE PRE-PHASE-7 COMPLETE]", res);
