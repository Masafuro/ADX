#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 9 (9_release) — Step 9.1: Official Full-PCBA Manufacturing Export & Final Immutability Check
 *   - Opens isolated EasyEDA Pro CLI session for Sandbox_ADX_CORE_CX5_v2_91596
 *   - Verifies FINAL G7 copper_lock_sha256 === f9d7826d87ba415f... (100.00% immutable)
 *   - Runs Live EasyEDA Total PCB DRC (MUST be 0 errors) -> 9_release/pcb_drc_report.json
 *   - Exports:
 *       * Gerber+Drill ZIP       -> 9_release/manufacturing/ADX_CORE_CX5_v2_gerber.zip
 *       * Raw EasyEDA BOM (CSV)  -> 9_release/manufacturing/ADX_CORE_CX5_v2_bom_easyeda.csv
 *       * Frozen JLCPCB BOM (CSV)-> 9_release/manufacturing/ADX_CORE_CX5_v2_bom_jlcpcb.csv
 *       * Raw EasyEDA CPL (XLSX) -> 9_release/manufacturing/ADX_CORE_CX5_v2_cpl_raw.xlsx
 *       * Project Snapshot .epro -> 9_release/manufacturing/Sandbox_ADX_CORE_CX5_v2_final.epro
 *   - Copies 7_total_finish/reducer_sync_report.json -> 9_release/reducer_sync_report.json
 *   - Captures final native EasyEDA full-board render -> 9_release/release_rendered_easyeda.png
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G7 = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/total_finish_report.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "9_release");
const MFG_DIR = path.join(OUT_DIR, "manufacturing");
fs.mkdirSync(MFG_DIR, { recursive: true });

const sha256Buf = (b) => crypto.createHash("sha256").update(b).digest("hex");
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 240000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g9_export_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 128 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 9 Release Export...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, snap = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    async function blobToB64(blob) {
      if (!blob) return null;
      const bytes = new Uint8Array(await blob.arrayBuffer());
      let bin = "";
      for (let i = 0; i < bytes.length; i += 8192) bin += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return btoa(bin);
    }

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // 1) Live EasyEDA Total PCB DRC check (MUST be 0!)
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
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

    // 2) Exact canonical G7 Copper Lock fingerprint (must match G7 copper_lock_sha256!)
    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.()||""), l.getState_Layer(), snap(l.getState_LineWidth()*MIL), snap(l.getState_StartX()*MIL), snap(l.getState_StartY()*MIL), snap(l.getState_EndX()*MIL), snap(l.getState_EndY()*MIL)])
      .sort();
    const vias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.()||""), snap(v.getState_X()*MIL), snap(v.getState_Y()*MIL), snap(v.getState_HoleDiameter()*MIL), snap(v.getState_Diameter()*MIL)])
      .sort();
    const pours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.()||""), p.getState_Layer(), String(p.getState_Name?.()||"")])
      .sort();

    // 3) Export Gerber+Drill ZIP, CPL (Pick & Place), EasyEDA PCB BOM, and .epro archive
    const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("ADX_CORE_CX5_v2_gerber");
    const cplBlob    = await eda.pcb_ManufactureData.getPickAndPlaceFile("ADX_CORE_CX5_v2_cpl_raw", "xlsx", "mm");
    const bomBlob    = await eda.pcb_ManufactureData.getBomFile("ADX_CORE_CX5_v2_bom_easyeda", "csv");
    const eproBlob   = await eda.sys_FileManager.getProjectFile("Sandbox_ADX_CORE_CX5_v2_final");

    const gerberB64 = await blobToB64(gerberBlob);
    const cplB64    = await blobToB64(cplBlob);
    const bomB64    = await blobToB64(bomBlob);
    const eproB64   = await blobToB64(eproBlob);

    // 4) Capture final EasyEDA native full-board render
    let renderB64 = null;
    try {
      await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -220);
      await sleep(800);
      renderB64 = await blobToB64(await eda.dmt_EditorControl.getCurrentRenderedAreaImage());
    } catch {}

    return {
      drc: { totalErrors, connErrors, nonConnErrors, categories },
      canonicalCopper: { tracks, vias, pours },
      counts: { tracks: tracks.length, vias: vias.length, pours: pours.length },
      gerberB64, cplB64, bomB64, eproB64, renderB64,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  const curSha = crypto.createHash("sha256").update(JSON.stringify(res.canonicalCopper)).digest("hex");
  const copperUnchanged = curSha === G7.copper_lock_sha256;
  if (!copperUnchanged) throw new Error(`ANDON: Copper lock mismatch! got ${curSha}, expected ${G7.copper_lock_sha256}`);
  if (res.drc.totalErrors !== 0) throw new Error(`ANDON: Live PCB DRC has ${res.drc.totalErrors} errors!`);
  if (!res.gerberB64 || !res.cplB64 || !res.bomB64 || !res.eproB64) {
    throw new Error(`ANDON: Missing export(s): gerber=${!!res.gerberB64} cpl=${!!res.cplB64} bom=${!!res.bomB64} epro=${!!res.eproB64}`);
  }

  // Decode BOM (handle UTF-16LE if EasyEDA emits BOM)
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

  const gerberBuf = Buffer.from(res.gerberB64, "base64");
  const cplBuf    = Buffer.from(res.cplB64, "base64");
  const eproBuf   = Buffer.from(res.eproB64, "base64");
  const cplExt    = (cplBuf.length >= 2 && cplBuf[0] === 0x50 && cplBuf[1] === 0x4b) ? "xlsx" : "csv";

  const gerberPath    = path.join(MFG_DIR, "ADX_CORE_CX5_v2_gerber.zip");
  const cplRawPath    = path.join(MFG_DIR, `ADX_CORE_CX5_v2_cpl_raw.${cplExt}`);
  const bomEasyedaPath = path.join(MFG_DIR, "ADX_CORE_CX5_v2_bom_easyeda.csv");
  const bomJlcpcbPath  = path.join(MFG_DIR, "ADX_CORE_CX5_v2_bom_jlcpcb.csv");
  const eproPath      = path.join(MFG_DIR, "Sandbox_ADX_CORE_CX5_v2_final.epro");

  fs.writeFileSync(gerberPath, gerberBuf);
  fs.writeFileSync(cplRawPath, cplBuf);
  fs.writeFileSync(bomEasyedaPath, bomText, "utf8");
  fs.copyFileSync(path.join(ROOT, "3_nets/final_bom.csv"), bomJlcpcbPath);
  fs.writeFileSync(eproPath, eproBuf);
  if (res.renderB64) fs.writeFileSync(path.join(OUT_DIR, "release_rendered_easyeda.png"), Buffer.from(res.renderB64, "base64"));
  fs.copyFileSync(path.join(ROOT, "7_total_finish/reducer_sync_report.json"), path.join(OUT_DIR, "reducer_sync_report.json"));

  const bomJlcpcbBuf = fs.readFileSync(bomJlcpcbPath);
  const bomEasyLines = bomText.split(/\r?\n/).filter((l) => l.trim().length > 0);
  const bomEasyDataRows = Math.max(0, bomEasyLines.length - 1);
  const ntInEasyBom = /\bNT\d{4}\b|ADX_(?:FP_)?(?:RED|STAR_TIE)/i.test(bomText);

  const drcReport = {
    schema_version: "2.0",
    andon_gate: "G9",
    generatedAt: new Date().toISOString(),
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    expected_copper_lock_sha256: G7.copper_lock_sha256,
    current_copper_lock_sha256: curSha,
    copper_lock_unchanged: copperUnchanged,
    counts: res.counts,
    totalErrors: res.drc.totalErrors,
    connectionDrcCount: res.drc.connErrors,
    nonConnectionDrcCount: res.drc.nonConnErrors,
    strictPass: res.drc.totalErrors === 0 && copperUnchanged && !ntInEasyBom,
    easyedaBomDataRows: bomEasyDataRows,
    ntLeakInEasyedaBom: ntInEasyBom,
    categories: res.drc.categories,
    exports: {
      gerberZip: { file: "manufacturing/ADX_CORE_CX5_v2_gerber.zip", bytes: gerberBuf.length, sha256: sha256Buf(gerberBuf) },
      cplRaw: { file: `manufacturing/ADX_CORE_CX5_v2_cpl_raw.${cplExt}`, bytes: cplBuf.length, format: cplExt, sha256: sha256Buf(cplBuf) },
      bomEasyeda: { file: "manufacturing/ADX_CORE_CX5_v2_bom_easyeda.csv", bytes: Buffer.byteLength(bomText, "utf8"), dataRows: bomEasyDataRows, sha256: sha256Buf(Buffer.from(bomText, "utf8")) },
      bomJlcpcb: { file: "manufacturing/ADX_CORE_CX5_v2_bom_jlcpcb.csv", bytes: bomJlcpcbBuf.length, sha256: sha256Buf(bomJlcpcbBuf) },
      eproArchive: { file: "manufacturing/Sandbox_ADX_CORE_CX5_v2_final.epro", bytes: eproBuf.length, sha256: sha256Buf(eproBuf) },
    },
  };
  fs.writeFileSync(path.join(OUT_DIR, "pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  console.log("=== GATE 9 MANUFACTURING EXPORT SUMMARY ===");
  console.log(`COPPER LOCK UNCHANGED: ${copperUnchanged} (${curSha.slice(0, 16)} == ${G7.copper_lock_sha256.slice(0, 16)})`);
  console.log(`COUNTS:                tracks=${res.counts.tracks} vias=${res.counts.vias} pours=${res.counts.pours}`);
  console.log(`TOTAL PCB DRC ERRORS:  ${res.drc.totalErrors}`);
  console.log(`EASYEDA BOM ROWS:      ${bomEasyDataRows} | NT* leak=${ntInEasyBom}`);
  console.log(`Gerber ZIP:            ${gerberBuf.length} bytes (${sha256Buf(gerberBuf).slice(0, 16)})`);
  console.log(`CPL Raw (${cplExt}):       ${cplBuf.length} bytes (${sha256Buf(cplBuf).slice(0, 16)})`);
  console.log(`.epro Archive:         ${eproBuf.length} bytes (${sha256Buf(eproBuf).slice(0, 16)})`);
  if (ntInEasyBom) throw new Error("ANDON: NT* Reducer Pad leaked into EasyEDA BOM!");
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
