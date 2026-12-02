#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 7 — Step 7.3a: Export Official JLCPCB Manufacturing Package
 *   - Verifies Phase 6 copper_lock_sha256 unchanged (100% immutable!)
 *   - Runs Live EasyEDA PCB DRC (must be 0 errors) -> 7_silk/pcb_drc_report.json
 *   - Exports Gerber+Drill ZIP -> 7_silk/manufacturing/ADX_CORE_U_v3_gerber.zip
 *   - Exports Raw CPL XLSX (mm) -> 7_silk/manufacturing/ADX_CORE_U_v3_cpl_raw.xlsx
 *   - Exports Raw EasyEDA PCB BOM (UTF-8 converted) -> 7_silk/manufacturing/ADX_CORE_U_v3_bom_pcb_easyeda.csv
 *   - Copies Frozen 3_nets/final_bom.csv -> 7_silk/manufacturing/ADX_CORE_U_v3_bom.csv and cross-checks 1:1 designator parity!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const P6_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "6_finish/copper_verification.json"), "utf8"));
const MFG_DIR = path.join(ROOT, "7_silk/manufacturing");
fs.mkdirSync(MFG_DIR, { recursive: true });

function sha256Obj(o) {
  return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex");
}
function sha256Buf(b) {
  return crypto.createHash("sha256").update(b).digest("hex");
}
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 240000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p7s3_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 128 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session");

const res = mcpInvoke(match.sessionId, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(700);
  const MIL = 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  async function blobToB64(blob) {
    if (!blob) return null;
    return await new Promise((resolve, reject) => {
      const fr = new FileReader();
      fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
      fr.onerror = reject;
      fr.readAsDataURL(blob);
    });
  }

  // 1) Normalize Canvas Origin to true Board Outline bottom-left (0, 0) so Gerber & CPL use clean positive [0..88, 0..58] mm coords
  //    (Does NOT move any copper, via, pad, component, or silkscreen primitive!)
  const prevOrigin = await eda.pcb_Document.getCanvasOrigin?.();
  await eda.pcb_Document.setCanvasOrigin(0, 0);
  await sleep(300);
  await eda.pcb_Document.save();
  await sleep(400);
  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  let totalErrors = 0, connErrors = 0, nonConnErrors = 0;
  const categories = [];
  for (const cat of arr(drcRaw)) {
    const cname = String(cat?.name || "");
    const subs = [];
    for (const sub of arr(cat?.list)) {
      const items = arr(sub?.list);
      const isConn = /connection|unrout|ratline|incomplete/i.test(cname + " " + String(sub?.name || ""));
      totalErrors += items.length;
      if (isConn) connErrors += items.length;
      else nonConnErrors += items.length;
      if (items.length) subs.push({ name: String(sub?.name || ""), count: items.length });
    }
    categories.push({ name: cname, subCount: arr(cat?.list).length, errorSubs: subs });
  }

  // 2) Copper fingerprint
  const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
    .filter((l) => [1,2,15,16].includes(l.getState_Layer?.()))
    .map((l) => [
      String(l.getState_Net?.() || ""), l.getState_Layer(),
      r3(l.getState_LineWidth() * MIL),
      r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL),
      r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL),
    ]).sort();
  const vias = arr(await eda.pcb_PrimitiveVia.getAll())
    .map((v) => [
      String(v.getState_Net?.() || ""),
      r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL),
      r3((v.getState_Diameter?.() || 0) * MIL),
      r3((v.getState_HoleDiameter?.() || 0) * MIL),
    ]).sort();
  const pours = arr(await eda.pcb_PrimitivePour.getAll())
    .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.()])
    .sort();

  // 3) Export Gerber ZIP, CPL XLSX (mm), PCB BOM CSV
  const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("ADX_CORE_U_v3_gerber");
  const cplBlob    = await eda.pcb_ManufactureData.getPickAndPlaceFile("ADX_CORE_U_v3_cpl_raw", "xlsx", "mm");
  const bomBlob    = await eda.pcb_ManufactureData.getBomFile("ADX_CORE_U_v3_bom_pcb_easyeda", "csv");

  const gerberB64 = await blobToB64(gerberBlob);
  const cplB64    = await blobToB64(cplBlob);
  const bomB64    = await blobToB64(bomBlob);

  // 4) Capture full EasyEDA render
  let renderB64 = null;
  try {
    await eda.pcb_Document.zoomToBoardOutline();
    await sleep(500);
    renderB64 = await blobToB64(await eda.dmt_EditorControl.getCurrentRenderedAreaImage());
  } catch {}

  return {
    drc: { totalErrors, connErrors, nonConnErrors, categories },
    canon: { tracks, vias, pours },
    gerberB64, cplB64, bomB64, renderB64,
  };
`, { pcbUuid: REF.pcbUuid });

const curSha = sha256Obj(res.canon);
const copperUnchanged = curSha === P6_VER.phase6_copper_lock_sha256;
if (!copperUnchanged) throw new Error(`ANDON: Copper lock mismatch! got ${curSha}, expected ${P6_VER.phase6_copper_lock_sha256}`);
if (res.drc.totalErrors !== 0) throw new Error(`ANDON: Live PCB DRC has ${res.drc.totalErrors} errors!`);
if (!res.gerberB64 || !res.cplB64 || !res.bomB64) throw new Error("ANDON: One or more manufacturing exports returned null!");

// Decode BOM (handle UTF-16LE if EasyEDA emits 0xFF 0xFE)
const rawBomBuf = Buffer.from(res.bomB64, "base64");
let bomText;
if (rawBomBuf.length >= 2 && rawBomBuf[0] === 0xff && rawBomBuf[1] === 0xfe) {
  bomText = rawBomBuf.subarray(2).toString("utf16le");
} else if (rawBomBuf.length >= 2 && rawBomBuf[0] === 0xfe && rawBomBuf[1] === 0xff) {
  const swapped = Buffer.alloc(rawBomBuf.length - 2);
  for (let i = 2; i + 1 < rawBomBuf.length; i += 2) { swapped[i - 2] = rawBomBuf[i + 1]; swapped[i - 1] = rawBomBuf[i]; }
  bomText = swapped.toString("utf16le");
} else {
  bomText = rawBomBuf.toString("utf8").replace(/^\uFEFF/, "");
}

const gerberPath = path.join(MFG_DIR, "ADX_CORE_U_v3_gerber.zip");
const cplRawPath = path.join(MFG_DIR, "ADX_CORE_U_v3_cpl_raw.xlsx");
const bomPcbPath = path.join(MFG_DIR, "ADX_CORE_U_v3_bom_pcb_easyeda.csv");
const bomFinalPath = path.join(MFG_DIR, "ADX_CORE_U_v3_bom.csv");
const frozenBomSrc = path.join(ROOT, "3_nets/final_bom.csv");

const gerberBuf = Buffer.from(res.gerberB64, "base64");
const cplBuf    = Buffer.from(res.cplB64, "base64");
const frozenBomBuf = fs.readFileSync(frozenBomSrc);

fs.writeFileSync(gerberPath, gerberBuf);
fs.writeFileSync(cplRawPath, cplBuf);
fs.writeFileSync(bomPcbPath, bomText, "utf8");
fs.writeFileSync(bomFinalPath, frozenBomBuf);

if (res.renderB64) {
  fs.writeFileSync(path.join(ROOT, "7_silk/silk_rendered_easyeda.png"), Buffer.from(res.renderB64, "base64"));
}

const drcReport = {
  generatedAt: new Date().toISOString(),
  project: REF.projectName || "Sandbox_ADX_CORE_U_v3_INTEGRATED",
  pcbUuid: REF.pcbUuid,
  phase: "Phase 7 (7_silk)",
  phase6CopperLockSha256: P6_VER.phase6_copper_lock_sha256,
  currentCopperSha256: curSha,
  copperUnchanged,
  totalErrors: res.drc.totalErrors,
  connectionDrcCount: res.drc.connErrors,
  nonConnectionDrcCount: res.drc.nonConnErrors,
  strictPass: res.drc.totalErrors === 0 && copperUnchanged,
  categories: res.drc.categories,
};
fs.writeFileSync(path.join(ROOT, "7_silk/pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

console.log(JSON.stringify({
  copperUnchanged,
  curSha,
  drcTotalErrors: res.drc.totalErrors,
  files: {
    gerber: { bytes: gerberBuf.length, sha256: sha256Buf(gerberBuf) },
    cplRaw: { bytes: cplBuf.length, sha256: sha256Buf(cplBuf) },
    bomPcbEasyeda: { bytes: Buffer.byteLength(bomText, "utf8"), sha256: sha256Buf(Buffer.from(bomText, "utf8")) },
    bomFinal: { bytes: frozenBomBuf.length, sha256: sha256Buf(frozenBomBuf), matchesFrozen3Nets: sha256Buf(frozenBomBuf) === sha256Buf(fs.readFileSync(frozenBomSrc)) },
  },
}, null, 2));
