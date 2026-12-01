#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1E:
 * 1. Inspect openLibraryDocument, lib_Symbol.copy, lib_Footprint.copy, lib_Device.copy, importProjectByProjectFile
 * 2. Test openLibraryDocument + native draw + save (and check lib_Symbol.getDocumentSource after)
 * 3. Export a fresh .eprj3 via getProjectFile() to inspect how project libraries are stored inside .eprj3!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_1e_deep_lib_probe.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 45000) {
  console.log(`[S0-1E] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1e_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-1E] <<< ${label} OK`);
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
    "Probe openLibraryDocument, copy, and .eprj3 internals",
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result).split(",")[1] || "");
        fr.onerror = rej;
        fr.readAsDataURL(blob);
      });
    }

    const sigs = {
      openLibraryDocument: eda.dmt_EditorControl.openLibraryDocument?.toString?.().slice(0, 400),
      sym_copy: eda.lib_Symbol.copy?.toString?.().slice(0, 300),
      fp_copy: eda.lib_Footprint.copy?.toString?.().slice(0, 300),
      dev_copy: eda.lib_Device.copy?.toString?.().slice(0, 300),
      fm_getProjFile: eda.sys_FileManager.getProjectFile?.toString?.().slice(0, 300),
      fm_impProjFile: eda.sys_FileManager.importProjectByProjectFile?.toString?.().slice(0, 300),
      sys_env: eda.sys_Environment ? Object.getOwnPropertyNames(Object.getPrototypeOf(eda.sys_Environment)).filter(k => k !== "constructor") : [],
    };

    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_Deep_" + tag,
      "sandbox-reducerpad-deep-" + tag,
      undefined, undefined, "Deep lib probe", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Create empty sym & fp, then test openLibraryDocument
    const symUuid = await eda.lib_Symbol.create("project", "ADX_SYM_TEST", "", 2, "desc");
    const fpUuid = await eda.lib_Footprint.create("project", "ADX_FP_TEST", "", "desc");

    // Check what openLibraryDocument expects (likely (libraryUuid, docUuid, docType) or similar - inspect sigs first, try common forms)
    let openSymRes = null, openFpRes = null;
    // Also test lib_Device.copy from C17477 into "project"!
    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const c17477 = (await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 1))?.[0];
    let copyDevRes = null, copySymRes = null, copyFpRes = null;
    if (c17477) {
      const detail = await eda.lib_Device.get(c17477.uuid, c17477.libraryUuid);
      copySymRes = await eda.lib_Symbol.copy(detail.association.symbolUuid, sysLib, "project", "ADX_COPIED_SYM").catch(e => "ERR:" + JSON.stringify(e));
      copyFpRes = await eda.lib_Footprint.copy(detail.association.footprintUuid, sysLib, "project", "ADX_COPIED_FP").catch(e => "ERR:" + JSON.stringify(e));
      copyDevRes = await eda.lib_Device.copy(c17477.uuid, sysLib, "project", "ADX_COPIED_DEV").catch(e => "ERR:" + JSON.stringify(e));
    }

    // Export project file (.eprj3 or .epro)
    let projFileMeta = null, projFileB64 = null;
    try {
      const pf = await eda.sys_FileManager.getProjectFile("deep_probe");
      if (pf) {
        projFileMeta = { name: pf.name, size: pf.size, type: pf.type };
        projFileB64 = await toB64(pf);
      }
    } catch (e) {
      projFileMeta = { err: String(e?.message || JSON.stringify(e)) };
    }

    // Check isOnline / login state from sys_Environment
    const envInfo = {};
    for (const k of ["isOnlineMode", "isHalfOfflineMode", "isOfflineMode", "getUserInfo", "getEditorCurrentVersion"]) {
      if (typeof eda.sys_Environment?.[k] === "function") {
        try { envInfo[k] = await eda.sys_Environment[k](); } catch (e) { envInfo[k] = "ERR:" + e?.message; }
      }
    }

    return {
      sigs, envInfo, projUuid, symUuid, fpUuid,
      copySymRes, copyFpRes, copyDevRes,
      projFileMeta, projFileB64,
    };
    `,
    {},
    45000
  );

  if (res.projFileB64) {
    const outPath = path.join(SPIKE_DIR, "deep_probe_proj.bin");
    fs.writeFileSync(outPath, Buffer.from(res.projFileB64, "base64"));
    console.log("[S0-1E] Saved project file:", outPath, res.projFileMeta);
  }
  const clean = { ...res, projFileB64: undefined };
  fs.writeFileSync(OUT_JSON, JSON.stringify(clean, null, 2) + "\n", "utf8");
  console.log("RESULT:\n" + JSON.stringify(clean, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
}
