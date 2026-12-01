#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1D:
 * Deterministically test 3 library ingestion mechanisms in 1 isolated session:
 *  Test 1: sys_FileManager.importLibrary("project", ref_C17477.elibz) -> does importLibrary support "project" lib at all?
 *  Test 2: lib_Symbol.updateDocumentSource / lib_Footprint.updateDocumentSource with 1.1/1.8 array format (.esym/.efoo)!
 *  Test 3: lib_Symbol.openInEditor + sch_PrimitivePin.create / lib_Footprint.openInEditor + pcb_PrimitivePad.create + save!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_ELIBZ = path.join(SPIKE_DIR, "ref_C17477.elibz");
const OUR_ELIBZ = path.join(SPIKE_DIR, "adx_reducer_spike.elibz");
const OUT_JSON = path.join(SPIKE_DIR, "s0_1d_three_mechanisms.json");

// Extract .esym and .efoo from adx_reducer_spike.elibz via python
const { esymTxt, efooTxt } = JSON.parse(
  execFileSync("python3", [
    "-c",
    `import zipfile, json, sys
with zipfile.ZipFile(sys.argv[1]) as z:
    sym = [n for n in z.namelist() if n.endswith(".esym")][0]
    fp  = [n for n in z.namelist() if n.endswith(".efoo")][0]
    print(json.dumps({"esymTxt": z.read(sym).decode(), "efooTxt": z.read(fp).decode()}))`,
    OUR_ELIBZ,
  ], { encoding: "utf8" })
);
const refB64 = fs.readFileSync(REF_ELIBZ).toString("base64");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 45000) {
  console.log(`[S0-1D] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1d_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-1D] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    "Test 1, 2, 3",
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function b64ToFile(b64, name) {
      const bin = atob(b64);
      const arr = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return new File([arr], name, { type: "application/octet-stream" });
    }
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_Mech_" + tag,
      "sandbox-reducerpad-mech-" + tag,
      undefined, undefined, "Mechanism test", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Test 1: importLibrary("project", ref_C17477.elibz)
    const refFile = b64ToFile(INPUT.refB64, "ref_C17477.elibz");
    const t1Imp = await eda.sys_FileManager.importLibrary("project", refFile).catch(e => "ERR:" + JSON.stringify(e));
    await sleep(1200);
    const t1Devs = await eda.lib_Device.search("", "project", undefined, undefined, 20);

    // Test 2: updateDocumentSource with 1.1/1.8 .esym/.efoo array format
    const sym2 = await eda.lib_Symbol.create("project", "T2_SYM", "", 2, "t2");
    const t2SymUpd = await eda.lib_Symbol.updateDocumentSource(sym2, "project", INPUT.esymTxt).catch(e => "ERR:" + JSON.stringify(e));
    const t2SymDoc = String(await eda.lib_Symbol.getDocumentSource(sym2, "project") || "");

    const fp2 = await eda.lib_Footprint.create("project", "T2_FP", "", "t2");
    const t2FpUpd = await eda.lib_Footprint.updateDocumentSource(fp2, "project", INPUT.efooTxt).catch(e => "ERR:" + JSON.stringify(e));
    const t2FpDoc = String(await eda.lib_Footprint.getDocumentSource(fp2, "project") || "");

    // Test 3: openInEditor + native primitive creation (sch_PrimitivePin / pcb_PrimitivePad) + save!
    const sym3 = await eda.lib_Symbol.create("project", "T3_SYM", "", 2, "t3");
    const sym3Open = await eda.lib_Symbol.openInEditor(sym3, "project").catch(e => "OPEN_ERR:" + JSON.stringify(e));
    await sleep(1500);
    let t3SymOps = {};
    try {
      const p1 = await eda.sch_PrimitivePin.create(-20, 0, "1", "W", 0, 10);
      const p2 = await eda.sch_PrimitivePin.create(20, 0, "2", "T", 180, 10);
      const poly = await eda.sch_PrimitivePolygon.create([-10, 7, 10, 2.5, 10, -2.5, -10, -7], "#8800AA", "#F3E5F5", 1.5, 0).catch(e => "POLY_ERR:" + String(e?.message || e));
      const saveRes = await eda.sch_Document.save().catch(e => "SAVE_ERR:" + String(e?.message || e));
      await sleep(1000);
      const docAfter = String(await eda.lib_Symbol.getDocumentSource(sym3, "project") || "");
      t3SymOps = { p1: Boolean(p1), p2: Boolean(p2), poly: typeof poly === "string" ? poly : Boolean(poly), saveRes, docLen: docAfter.length, hasPin: docAfter.includes("PIN") };
    } catch (e) {
      t3SymOps = { err: String(e?.message || JSON.stringify(e)) };
    }

    const fp3 = await eda.lib_Footprint.create("project", "T3_FP", "", "t3");
    const fp3Open = await eda.lib_Footprint.openInEditor(fp3, "project").catch(e => "OPEN_ERR:" + JSON.stringify(e));
    await sleep(1500);
    let t3FpOps = {};
    try {
      const pad1 = await eda.pcb_PrimitivePad.create(1, "1", -25, 0, 0, ["RECT", 24, 59.055, 0], undefined, undefined, undefined, undefined, undefined, undefined, { topSolderMask: -3937, bottomSolderMask: -3937, topPasteMask: -3937, bottomPasteMask: -3937 });
      const pad2 = await eda.pcb_PrimitivePad.create(1, "2", 25, 0, 0, ["RECT", 16, 7.874, 0], undefined, undefined, undefined, undefined, undefined, undefined, { topSolderMask: -3937, bottomSolderMask: -3937, topPasteMask: -3937, bottomPasteMask: -3937 });
      const saveRes = await eda.pcb_Document.save().catch(e => "SAVE_ERR:" + String(e?.message || e));
      await sleep(1000);
      const docAfter = String(await eda.lib_Footprint.getDocumentSource(fp3, "project") || "");
      t3FpOps = { pad1: Boolean(pad1), pad2: Boolean(pad2), saveRes, docLen: docAfter.length, hasPad: docAfter.includes("PAD") };
    } catch (e) {
      t3FpOps = { err: String(e?.message || JSON.stringify(e)) };
    }

    // Also inspect lib_Symbol.openInEditor & pcb_PrimitivePad.create signatures
    const extraSigs = {
      sym_open: eda.lib_Symbol.openInEditor?.toString?.().slice(0, 250),
      fp_open: eda.lib_Footprint.openInEditor?.toString?.().slice(0, 250),
      pad_create: eda.pcb_PrimitivePad.create?.toString?.().slice(0, 400),
      pin_create: eda.sch_PrimitivePin.create?.toString?.().slice(0, 400),
      dmt_saveAll: eda.dmt_EditorControl ? Object.getOwnPropertyNames(Object.getPrototypeOf(eda.dmt_EditorControl)).filter(k => /save|doc|tab|close/i.test(k)) : [],
    };

    return {
      t1: { t1Imp, devNames: (t1Devs || []).map(d => d.name) },
      t2: { t2SymUpd, t2SymLen: t2SymDoc.length, t2SymHasPin: t2SymDoc.includes("PIN"), t2FpUpd, t2FpLen: t2FpDoc.length, t2FpHasPad: t2FpDoc.includes("PAD") },
      t3: { sym3Open, t3SymOps, fp3Open, t3FpOps },
      extraSigs,
    };
    `,
    { refB64, esymTxt, efooTxt },
    60000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("RESULT:\n" + JSON.stringify(res, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
}
