#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1F:
 * Test opening newly created Project Library Symbol & Footprint via dmt_EditorControl.openLibraryDocument(),
 * authoring custom trapezoid Symbol & asymmetric solder-mask-covered Footprint via native API / setDocumentSource,
 * creating Device (Add into BOM = false, Designator = NT?), and checking if it persists cleanly in the project library!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_1f_author_proof.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 60000) {
  console.log(`[S0-1F] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1f_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-1F] <<< ${label} OK`);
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
    "Test openLibraryDocument + native draw/save on Symbol & Footprint",
    `
    const NL = String.fromCharCode(10);
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_OpenLib_" + tag,
      "sandbox-reducerpad-openlib-" + tag,
      undefined, undefined, "OpenLib test", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Inspect available libraryType / document enums or constants
    const enumKeys = Object.keys(globalThis).filter(k => /LIB|DOC|TYPE/i.test(k) && /^[A-Z]/.test(k)).slice(0, 40);
    const enumSample = {};
    for (const k of enumKeys) {
      if (typeof globalThis[k] === "object" && globalThis[k] !== null) enumSample[k] = globalThis[k];
    }

    const symUuid = await eda.lib_Symbol.create("project", "ADX_SYM_REDUCER_2P", "", 2, "ADX Reducer Symbol");
    const fpUuid = await eda.lib_Footprint.create("project", "ADX_FP_RED_150_020", "", "ADX Reducer FP 1.50->0.20mm");

    // Try opening Symbol via dmt_EditorControl.openLibraryDocument with candidate libraryType values!
    const symOpenTries = {};
    let symTabId = null;
    for (const [label, libU, libT] of [
      ["proj_symbol", "project", "symbol"],
      ["proj_SYMBOL", "project", "SYMBOL"],
      ["proj_2", "project", 2],
      ["uuid_symbol", projUuid, "symbol"],
      ["uuid_2", projUuid, 2],
      ["proj_ELIB_SYM", "project", globalThis.ELIB_LibraryType?.SYMBOL],
    ]) {
      if (libT === undefined) continue;
      try {
        const r = await eda.dmt_EditorControl.openLibraryDocument(libU, libT, symUuid);
        symOpenTries[label] = r;
        if (r && !symTabId) symTabId = r;
      } catch (e) {
        symOpenTries[label] = "ERR:" + JSON.stringify(e);
      }
    }

    // Also try lib_Symbol.openInEditor with projUuid instead of "project"!
    const symOpenInEdByProjUuid = await eda.lib_Symbol.openInEditor(symUuid, projUuid).catch(e => "ERR:" + JSON.stringify(e));
    await sleep(1200);

    // Check currently open tabs & active document source!
    const curDocInfo = await eda.dmt_SelectControl?.getCurrentDocumentInfo?.().catch(e => "ERR:"+e?.message);
    const curDocSrc = String(await eda.sys_FileManager.getDocumentSource().catch(e => "ERR:"+e?.message) || "");

    // If a symbol doc is open (docType SYMBOL), try drawing pins + trapezoid + saving!
    let symDrawRes = null;
    if (curDocSrc.includes('"SYMBOL"')) {
      const p1 = await eda.sch_PrimitivePin.create(-20, 0, "1", "W", 0, 10).catch(e => "P1_ERR:"+e?.message);
      const p2 = await eda.sch_PrimitivePin.create(20, 0, "2", "T", 180, 10).catch(e => "P2_ERR:"+e?.message);
      const poly = await eda.sch_PrimitivePolygon.create([-10, 7, 10, 2.5, 10, -2.5, -10, -7], "#8800AA", "#F3E5F5", 1.5, 0).catch(e => "POLY_ERR:"+e?.message);
      const saveOk = await eda.sch_Document.save().catch(e => "SAVE_ERR:"+e?.message);
      await sleep(1000);
      const symDocAfter = String(await eda.lib_Symbol.getDocumentSource(symUuid, "project") || "");
      symDrawRes = { p1: Boolean(p1), p2: Boolean(p2), poly: typeof poly === "string" ? poly : Boolean(poly), saveOk, afterLen: symDocAfter.length, hasPin: symDocAfter.includes('"PIN"') };
    }

    // Try opening Footprint with projUuid!
    const fpOpenInEdByProjUuid = await eda.lib_Footprint.openInEditor(fpUuid, projUuid).catch(e => "ERR:" + JSON.stringify(e));
    let fpOpenTries = {};
    if (typeof fpOpenInEdByProjUuid === "string" && fpOpenInEdByProjUuid.startsWith("ERR")) {
      for (const [label, libU, libT] of [
        ["proj_footprint", "project", "footprint"],
        ["proj_FOOTPRINT", "project", "FOOTPRINT"],
        ["proj_4", "project", 4],
        ["uuid_4", projUuid, 4],
      ]) {
        try { fpOpenTries[label] = await eda.dmt_EditorControl.openLibraryDocument(libU, libT, fpUuid); } catch (e) { fpOpenTries[label] = "ERR:" + JSON.stringify(e); }
      }
    }
    await sleep(1200);
    const curFpSrc = String(await eda.sys_FileManager.getDocumentSource().catch(e => "ERR:"+e?.message) || "");
    let fpDrawRes = null;
    if (curFpSrc.includes('"FOOTPRINT"')) {
      const pad1 = await eda.pcb_PrimitivePad.create(1, "1", -25, 0, 0, ["RECT", 24, 59.055, 0], undefined, undefined, undefined, undefined, undefined, undefined, { topSolderMask: -3937, bottomSolderMask: -3937, topPasteMask: -3937, bottomPasteMask: -3937 }).catch(e => "PAD1_ERR:"+e?.message);
      const pad2 = await eda.pcb_PrimitivePad.create(1, "2", 25, 0, 0, ["RECT", 16, 7.874, 0], undefined, undefined, undefined, undefined, undefined, undefined, { topSolderMask: -3937, bottomSolderMask: -3937, topPasteMask: -3937, bottomPasteMask: -3937 }).catch(e => "PAD2_ERR:"+e?.message);
      const saveOk = await eda.pcb_Document.save().catch(e => "SAVE_ERR:"+e?.message);
      await sleep(1000);
      const fpDocAfter = String(await eda.lib_Footprint.getDocumentSource(fpUuid, "project") || "");
      fpDrawRes = { pad1: typeof pad1 === "string" ? pad1 : Boolean(pad1), pad2: typeof pad2 === "string" ? pad2 : Boolean(pad2), saveOk, afterLen: fpDocAfter.length, hasPad: fpDocAfter.includes('"PAD"') };
    }

    return {
      enumSample, projUuid, symUuid, fpUuid,
      symOpenTries, symOpenInEdByProjUuid, curDocInfo, curDocSrcPreview: curDocSrc.slice(0, 300), symDrawRes,
      fpOpenInEdByProjUuid, fpOpenTries, curFpSrcPreview: curFpSrc.slice(0, 300), fpDrawRes,
    };
    `,
    {},
    60000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("RESULT:\n" + JSON.stringify(res, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
}
