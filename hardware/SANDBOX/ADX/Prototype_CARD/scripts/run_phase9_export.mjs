#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 9 (9_release) — Step 9.1: Official Bare PCB Manufacturing Export & Final Immutability Check
 *   - Opens isolated EasyEDA Pro CLI session (never touches user GUI)
 *   - Normalizes Canvas Origin to true Board Outline bottom-left (0, 0) (zero primitive drift)
 *   - Verifies FINAL G7 copper_lock_sha256 === 25b9f2cb... (100% immutable)
 *   - Runs Live EasyEDA PCB DRC (MUST be 0 errors) -> 9_release/pcb_drc_report.json
 *   - Exports Gerber+Drill ZIP -> 9_release/manufacturing/ADX_Prototype_CARD_v1_gerber.zip
 *   - Exports Raw EasyEDA PCB BOM (UTF-8) -> 9_release/manufacturing/ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv (MUST be 0 data rows!)
 *   - Copies Frozen 3_nets/reference_bom.csv -> 9_release/manufacturing/ADX_Prototype_CARD_v1_reference_bom.csv
 *   - Exports Final .epro archive -> 9_release/manufacturing/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro
 *   - Captures final EasyEDA full-board render -> 9_release/release_rendered_easyeda.png
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G7_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/copper_verification.json"), "utf8"));
const OUT_DIR = path.join(ROOT, "9_release");
const MFG_DIR = path.join(OUT_DIR, "manufacturing");
fs.mkdirSync(MFG_DIR, { recursive: true });

function sha256Obj(o) { return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex"); }
function sha256Buf(b) { return crypto.createHash("sha256").update(b).digest("hex"); }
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
    const MIL = 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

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

    // 1) Normalize Canvas Origin to true Board Outline bottom-left (0, 0)
    await eda.pcb_Document.setCanvasOrigin(0, 0);
    await sleep(400);
    await eda.pcb_Document.save();
    await sleep(1500);

    // 2) Live EasyEDA PCB DRC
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

    // 3) Recompute exact canonical G7 Copper Lock fingerprint (tracks, vias, pours, fills, comps, freePads)
    const canonTracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.() || ""), l.getState_Layer(), r3(l.getState_LineWidth() * MIL), r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL), r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL)]).sort();
    const canonVias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.() || ""), r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL), r3((v.getState_Diameter?.() || 0) * MIL), r3((v.getState_HoleDiameter?.() || 0) * MIL)]).sort();
    const canonPours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.()]).sort();
    const canonFills = arr(await eda.pcb_PrimitiveFill?.getAll?.())
      .map((f) => [String(f.getState_Net?.() || ""), f.getState_Layer?.()]).sort();
    const canonComps = arr(await eda.pcb_PrimitiveComponent.getAll())
      .map((c) => [String(c.getState_Designator?.() || "").trim(), r3(c.getState_X() * MIL), r3(c.getState_Y() * MIL), c.getState_Rotation?.() || 0]).sort();
    const canonFreePads = arr(await eda.pcb_PrimitivePad.getAll())
      .filter((p) => /^(MH|UIO_|UTHT_|USMD_)/.test(String(p.getState_PadNumber?.() || "")))
      .map((p) => [String(p.getState_PadNumber?.() || ""), p.getState_Layer?.(), r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)]).sort();

    // 4) Export Gerber+Drill ZIP, EasyEDA PCB BOM CSV, and .epro Project Snapshot
    const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("ADX_Prototype_CARD_v1_gerber");
    const bomBlob    = await eda.pcb_ManufactureData.getBomFile("ADX_Prototype_CARD_v1_bom_pcb_easyeda", "csv");
    const eproBlob   = await eda.sys_FileManager.getProjectFile("Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final");

    const gerberB64 = await blobToB64(gerberBlob);
    const bomB64    = await blobToB64(bomBlob);
    const eproB64   = await blobToB64(eproBlob);

    // 5) Capture final EasyEDA full-board render
    let renderB64 = null;
    try {
      await eda.dmt_EditorControl.zoomToRegion(-180, 3650, 2450, -180);
      await sleep(700);
      renderB64 = await blobToB64(await eda.dmt_EditorControl.getCurrentRenderedAreaImage());
    } catch {}

    return {
      drc: { totalErrors, connErrors, nonConnErrors, categories },
      copperState: { tracks: canonTracks, vias: canonVias, pours: canonPours, fills: canonFills, comps: canonComps, freePads: canonFreePads },
      gerberB64, bomB64, eproB64, renderB64,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  const curSha = sha256Obj(res.copperState);
  const copperUnchanged = curSha === G7_VER.copper_lock_sha256;
  if (!copperUnchanged) throw new Error(`ANDON: Copper lock mismatch! got ${curSha}, expected ${G7_VER.copper_lock_sha256}`);
  if (res.drc.totalErrors !== 0) throw new Error(`ANDON: Live PCB DRC has ${res.drc.totalErrors} errors!`);
  if (!res.gerberB64 || !res.bomB64 || !res.eproB64) throw new Error("ANDON: One or more exports returned null!");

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

  const gerberBuf = Buffer.from(res.gerberB64, "base64");
  const eproBuf   = Buffer.from(res.eproB64, "base64");
  const refBomSrc = path.join(ROOT, "3_nets/reference_bom.csv");
  const refBomBuf = fs.readFileSync(refBomSrc);

  const gerberPath = path.join(MFG_DIR, "ADX_Prototype_CARD_v1_gerber.zip");
  const bomPcbPath = path.join(MFG_DIR, "ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv");
  const refBomPath = path.join(MFG_DIR, "ADX_Prototype_CARD_v1_reference_bom.csv");
  const eproPath   = path.join(MFG_DIR, "Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro");

  fs.writeFileSync(gerberPath, gerberBuf);
  fs.writeFileSync(bomPcbPath, bomText, "utf8");
  fs.writeFileSync(refBomPath, refBomBuf);
  fs.writeFileSync(eproPath, eproBuf);
  if (res.renderB64) fs.writeFileSync(path.join(OUT_DIR, "release_rendered_easyeda.png"), Buffer.from(res.renderB64, "base64"));

  // Copy frozen G7 sync_report.json into 9_release/ for consolidated release audit
  fs.copyFileSync(path.join(ROOT, "7_total_finish/sync_report.json"), path.join(OUT_DIR, "sync_report.json"));

  const bomNonEmptyLines = bomText.split(/\r?\n/).filter((l) => l.trim().length > 0);
  const bomDataRows = Math.max(0, bomNonEmptyLines.length - 1);

  const drcReport = {
    schema_version: "1.0",
    gate: "ANDON_G9_RELEASE",
    generatedAt: new Date().toISOString(),
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    source_sheets_sha256: REF.source_sheets_sha256,
    expected_copper_lock_sha256: G7_VER.copper_lock_sha256,
    current_copper_lock_sha256: curSha,
    copper_lock_unchanged: copperUnchanged,
    totalErrors: res.drc.totalErrors,
    connectionDrcCount: res.drc.connErrors,
    nonConnectionDrcCount: res.drc.nonConnErrors,
    strictPass: res.drc.totalErrors === 0 && copperUnchanged && bomDataRows === 0,
    barePcbEasyedaBomDataRows: bomDataRows,
    categories: res.drc.categories,
    exports: {
      gerberZip: { file: "manufacturing/ADX_Prototype_CARD_v1_gerber.zip", bytes: gerberBuf.length, sha256: sha256Buf(gerberBuf) },
      pcbBomEasyeda: { file: "manufacturing/ADX_Prototype_CARD_v1_bom_pcb_easyeda.csv", bytes: Buffer.byteLength(bomText, "utf8"), dataRows: bomDataRows, sha256: sha256Buf(Buffer.from(bomText, "utf8")) },
      referenceBom: { file: "manufacturing/ADX_Prototype_CARD_v1_reference_bom.csv", bytes: refBomBuf.length, sha256: sha256Buf(refBomBuf) },
      eproArchive: { file: "manufacturing/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro", bytes: eproBuf.length, sha256: sha256Buf(eproBuf) },
    },
  };
  fs.writeFileSync(path.join(OUT_DIR, "pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  console.log("=== GATE 9 MANUFACTURING EXPORT SUMMARY ===");
  console.log(`COPPER LOCK UNCHANGED: ${copperUnchanged} (${curSha.slice(0, 12)} == ${G7_VER.copper_lock_sha256.slice(0, 12)})`);
  console.log(`TOTAL PCB DRC ERRORS:  ${res.drc.totalErrors}`);
  console.log(`PCB EASYEDA BOM ROWS:  ${bomDataRows} (expected 0 for v1.1 Bare PCB!)`);
  console.log(`Gerber ZIP:            ${gerberBuf.length} bytes (${sha256Buf(gerberBuf).slice(0, 16)})`);
  console.log(`.epro Archive:         ${eproBuf.length} bytes (${sha256Buf(eproBuf).slice(0, 16)})`);
  if (bomDataRows !== 0) throw new Error(`ANDON: Bare PCB EasyEDA BOM expected 0 data rows, got ${bomDataRows}!`);
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
