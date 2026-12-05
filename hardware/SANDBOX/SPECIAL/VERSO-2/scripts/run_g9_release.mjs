#!/usr/bin/env node
/**
 * VERSO-2 Gate 9 (9_release): Official JLCPCB Manufacturing Release Export & Immutability Verification
 *
 * Exports into 9_release/release_jlcpcb/:
 *   1. VERSO2_Rev1_gerber.zip                       (4-Layer Gerber + Excellon Drill)
 *   2. VERSO2_Rev1_bom_jlcpcb.csv                   (UTF-8 JLCPCB BOM — verified 45 LCSC parts / 124 real comps / 0 NT*)
 *   3. VERSO2_Rev1_cpl_jlcpcb.csv                   (Clean JLCPCB CPL filtered by verify_reducer_pads.py — 0 NT* leaks!)
 *   4. Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro  (Complete EasyEDA Pro SSOT project archive)
 *   5. SHA256SUMS.txt                               (Cryptographic manifest of all release_jlcpcb/ deliverables)
 *
 * Also writes into 9_release/:
 *   - pcb_drc_report.json                           (Final Live Total PCB DRC === 0 + copper_lock_sha256 match)
 *   - reducer_pad_audit.json                        (Output of verify_reducer_pads.py — Gerber bridge + BOM + CPL audit)
 *   - sync_report.json                              (Frozen G7 sync report copy)
 *   - raw/VERSO2_Rev1_cpl_raw.xlsx                  (Raw pre-filter EasyEDA Pro Pick-and-Place)
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const VERIFY_REDUCER = path.join(REPO_ROOT, "hardware/library/reducer_pad/tools/verify_reducer_pads.py");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const G7_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "7_total_finish/copper_verification.json"), "utf8"));

const OUT_DIR = path.join(ROOT, "9_release");
const REL_DIR = path.join(OUT_DIR, "release_jlcpcb");
const RAW_DIR = path.join(OUT_DIR, "raw");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(REL_DIR, { recursive: true });
fs.mkdirSync(RAW_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

function sha256Obj(o) { return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex"); }
function sha256Buf(b) { return crypto.createHash("sha256").update(b).digest("hex"); }
function sha256File(p) { return sha256Buf(fs.readFileSync(p)); }
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 240000) {
  const tmp = path.join(TMP_DIR, `.tmp_g9_export_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 128 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

// Compute live R9 freshness directly from disk
const pagesDir = path.join(ROOT, "2_pages");
const diskSha = {};
for (const dir of fs.readdirSync(pagesDir).sort()) {
  const sp = path.join(pagesDir, dir, "sheet.json");
  if (fs.existsSync(sp)) diskSha[dir] = sha256File(sp);
}

console.log("[G9 Release] Opening isolated EasyEDA Pro session...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.sessionId;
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
    await sleep(4000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    let compsInit = null;
    for (let attempt = 0; attempt < 6; attempt++) {
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
      try {
        const c = await eda.pcb_PrimitiveComponent.getAll();
        if (Array.isArray(c) && c.length > 0) { compsInit = c; break; }
      } catch {}
    }
    if (!compsInit) throw new Error("PCB document did not become active");

    // 1) Normalize Canvas Origin to true Board Outline bottom-left (0, 0) & Save
    await eda.pcb_Document.setCanvasOrigin(0, 0);
    await sleep(400);
    await eda.pcb_Document.save();
    await sleep(1500);

    // 2) Live EasyEDA Total PCB DRC
    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    let totalErrors = 0, connErrors = 0, nonConnErrors = 0;
    const errorDetails = [];
    for (const cat of arr(drcRaw)) {
      const cname = String(cat?.name || "");
      for (const sub of arr(cat?.list)) {
        const items = arr(sub?.list);
        const isConn = cname === "Connection Error";
        totalErrors += items.length;
        if (isConn) connErrors += items.length;
        else nonConnErrors += items.length;
        for (const it of items) errorDetails.push({ cat: cname, sub: String(sub?.name || ""), rule: it?.ruleName || "" });
      }
    }

    // 3) Recompute exact canonical G7 Copper Lock fingerprint
    const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
      .filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()))
      .map((l) => [String(l.getState_Net?.() || ""), l.getState_Layer(), r3(l.getState_LineWidth() * MIL), r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL), r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL)]);
    const vias = arr(await eda.pcb_PrimitiveVia.getAll())
      .map((v) => [String(v.getState_Net?.() || ""), r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL), r3((v.getState_Diameter?.() || 0) * MIL), r3((v.getState_HoleDiameter?.() || 0) * MIL)]);
    const pours = arr(await eda.pcb_PrimitivePour.getAll())
      .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.(), String(p.getState_Name?.() || "")]);
    const fills = arr(await eda.pcb_PrimitiveFill?.getAll?.())
      .map((f) => [String(f.getState_Net?.() || ""), f.getState_Layer?.()]);
    const regions = arr(await eda.pcb_PrimitiveRegion?.getAll?.())
      .map((rg) => [String(rg.getState_RuleName?.() || ""), rg.getState_Layer?.(), rg.getState_RuleType?.() || []]);
    const comps = arr(await eda.pcb_PrimitiveComponent.getAll())
      .map((c) => [String(c.getState_Designator?.() || "").trim(), r3(c.getState_X() * MIL), r3(c.getState_Y() * MIL), c.getState_Rotation?.() || 0]);
    const freePads = arr(await eda.pcb_PrimitivePad.getAll())
      .filter((p) => /^MH/.test(String(p.getState_PadNumber?.() || "")))
      .map((p) => [String(p.getState_PadNumber?.() || ""), p.getState_Layer?.(), r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)]);

    // 4) Export Gerber+Drill ZIP, BOM CSV, Raw Pick-and-Place (CPL), and .epro Archive
    const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("VERSO2_Rev1_gerber");
    const bomBlob    = await eda.pcb_ManufactureData.getBomFile("VERSO2_Rev1_bom_jlcpcb", "csv");
    const cplBlob    = await eda.pcb_ManufactureData.getPickAndPlaceFile("VERSO2_Rev1_cpl_raw", "xlsx", "mm");
    const eproBlob   = await eda.sys_FileManager.getProjectFile("Sandbox_VERSO2_INTEGRATED_Rev1.0_final");

    return {
      drc: { totalErrors, connErrors, nonConnErrors, errorDetails },
      copperRaw: { tracks, vias, pours, fills, regions, comps, freePads },
      gerberB64: await blobToB64(gerberBlob),
      bomB64: await blobToB64(bomBlob),
      cplB64: await blobToB64(cplBlob),
      cplName: cplBlob?.name || "VERSO2_Rev1_cpl_raw.xlsx",
      eproB64: await blobToB64(eproBlob),
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid },
    240000
  );

  const sortJson = (a) => a.sort((x, y) => JSON.stringify(x).localeCompare(JSON.stringify(y)));
  const copperSnapshot = {
    tracks: sortJson(res.copperRaw.tracks),
    vias: sortJson(res.copperRaw.vias),
    pours: sortJson(res.copperRaw.pours),
    fills: sortJson(res.copperRaw.fills),
    regions: sortJson(res.copperRaw.regions),
    comps: sortJson(res.copperRaw.comps),
    freePads: sortJson(res.copperRaw.freePads),
  };
  const curSha = sha256Obj(copperSnapshot);
  const copperUnchanged = curSha === G7_VER.copper_lock_sha256;
  if (!copperUnchanged) throw new Error(`ANDON: Copper lock mismatch! got ${curSha}, expected ${G7_VER.copper_lock_sha256}`);
  if (res.drc.totalErrors !== 0) throw new Error(`ANDON: Live PCB DRC has ${res.drc.totalErrors} errors!`);
  if (!res.gerberB64 || !res.bomB64 || !res.cplB64 || !res.eproB64) throw new Error("ANDON: One or more manufacturing exports returned null!");

  // Decode BOM cleanly to UTF-8 (handling UTF-16LE BOM if EasyEDA emits 0xFF 0xFE)
  const rawBomBuf = Buffer.from(res.bomB64, "base64");
  let bomText;
  if (rawBomBuf.length >= 2 && rawBomBuf[0] === 0xff && rawBomBuf[1] === 0xfe) {
    bomText = rawBomBuf.subarray(2).toString("utf16le");
  } else if (rawBomBuf.length >= 2 && rawBomBuf[0] === 0xfe && rawBomBuf[1] === 0xff) {
    const sw = Buffer.alloc(rawBomBuf.length - 2);
    for (let i = 2; i + 1 < rawBomBuf.length; i += 2) { sw[i - 2] = rawBomBuf[i + 1]; sw[i - 1] = rawBomBuf[i]; }
    bomText = sw.toString("utf16le");
  } else {
    bomText = rawBomBuf.toString("utf8").replace(/^\uFEFF/, "");
  }

  const gerberBuf = Buffer.from(res.gerberB64, "base64");
  const cplRawBuf = Buffer.from(res.cplB64, "base64");
  const eproBuf   = Buffer.from(res.eproB64, "base64");

  const gerberPath = path.join(REL_DIR, "VERSO2_Rev1_gerber.zip");
  const bomPath    = path.join(REL_DIR, "VERSO2_Rev1_bom_jlcpcb.csv");
  const cplRawExt  = cplRawBuf[0] === 0x50 && cplRawBuf[1] === 0x4b ? ".xlsx" : ".csv";
  const cplRawPath = path.join(RAW_DIR, `VERSO2_Rev1_cpl_raw${cplRawExt}`);
  const cplCleanPath = path.join(REL_DIR, "VERSO2_Rev1_cpl_jlcpcb.csv");
  const eproPath   = path.join(REL_DIR, "Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro");
  const syncPath   = path.join(OUT_DIR, "sync_report.json");
  const reducerAuditPath = path.join(OUT_DIR, "reducer_pad_audit.json");

  fs.writeFileSync(gerberPath, gerberBuf);
  fs.writeFileSync(bomPath, bomText, "utf8");
  fs.writeFileSync(cplRawPath, cplRawBuf);
  fs.writeFileSync(eproPath, eproBuf);
  fs.copyFileSync(path.join(ROOT, "7_total_finish/reducer_pad_sync_report.json"), syncPath);

  // 5) Run official ADX verify_reducer_pads.py (Gerber bridge geometry + 0 NT* BOM leaks + 0 NT* CPL leaks + Clean CPL!)
  console.log("[G9 Release] Running verify_reducer_pads.py...");
  const verOut = execFileSync(
    "python3",
    [
      VERIFY_REDUCER,
      "--sync-report", syncPath,
      "--bom", bomPath,
      "--cpl", cplRawPath,
      "--out-clean-cpl", cplCleanPath,
      "--gerber", gerberPath,
      "--out-json", reducerAuditPath,
    ],
    { encoding: "utf8", maxBuffer: 20 * 1024 * 1024 }
  );
  console.log(verOut.trim());

  // 6) Generate SHA256SUMS.txt inside release_jlcpcb/
  const relFiles = [
    "VERSO2_Rev1_gerber.zip",
    "VERSO2_Rev1_bom_jlcpcb.csv",
    "VERSO2_Rev1_cpl_jlcpcb.csv",
    "Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro",
  ];
  const shaLines = relFiles.map((fn) => `${sha256File(path.join(REL_DIR, fn))}  ${fn}`);
  fs.writeFileSync(path.join(REL_DIR, "SHA256SUMS.txt"), shaLines.join("\n") + "\n", "utf8");

  const drcReport = {
    schema_version: "1.0",
    gate: "G9_MANUFACTURING_RELEASE",
    generatedAt: new Date().toISOString(),
    project: REF.projectName,
    projectUuid: REF.projectUuid,
    pcbUuid: REF.pcbUuid,
    source_sheets_sha256: diskSha,
    expected_copper_lock_sha256: G7_VER.copper_lock_sha256,
    current_copper_lock_sha256: curSha,
    copper_lock_unchanged: copperUnchanged,
    totalDrcCount: res.drc.totalErrors,
    connDrcCount: res.drc.connErrors,
    nonConnDrcCount: res.drc.nonConnErrors,
    exports: Object.fromEntries(relFiles.map((fn) => {
      const fp = path.join(REL_DIR, fn);
      return [fn, { bytes: fs.statSync(fp).size, sha256: sha256File(fp) }];
    })),
  };
  fs.writeFileSync(path.join(OUT_DIR, "pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  console.log("=== GATE 9 MANUFACTURING RELEASE EXPORT SUMMARY ===");
  console.log(`COPPER LOCK UNCHANGED: ${copperUnchanged} (${curSha.slice(0, 12)} == ${G7_VER.copper_lock_sha256.slice(0, 12)})`);
  console.log(`LIVE TOTAL PCB DRC   : ${res.drc.totalErrors}`);
  for (const fn of relFiles) {
    const fp = path.join(REL_DIR, fn);
    console.log(`  - ${fn} (${fs.statSync(fp).size} bytes, sha256=${sha256File(fp).slice(0, 16)})`);
  }
} finally {
  console.log(`[MCP] Closing session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
