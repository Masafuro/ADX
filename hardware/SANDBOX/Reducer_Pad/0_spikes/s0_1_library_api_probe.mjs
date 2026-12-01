#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1:
 * Discover EasyEDA Pro Library / Symbol / Footprint / Device creation, export, and cross-project reuse APIs.
 * Runs in an isolated throwaway CLI session and closes it cleanly in finally{}.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_1_library_api_probe.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1_${Date.now()}.js`);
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

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-1] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const getProto = (o) => o ? Object.getOwnPropertyNames(Object.getPrototypeOf(o)).filter((k) => k !== "constructor") : [];
    const libNamespaces = Object.keys(eda).filter((k) => /^lib_|^dmt_|^sys_/.test(k)).sort();
    const methods = {};
    for (const ns of [
      "lib_LibrariesList",
      "lib_Device",
      "lib_Symbol",
      "lib_Footprint",
      "lib_Classification",
      "lib_3DModel",
      "sys_FileManager",
      "dmt_Project",
      "pcb_ManufactureData",
      "sch_ManufactureData",
      "pcb_PrimitiveComponent",
      "pcb_PrimitiveFill",
      "pcb_PrimitivePour",
    ]) {
      if (eda[ns]) methods[ns] = getProto(eda[ns]);
    }

    const sigs = {
      lib_Symbol_create: eda.lib_Symbol?.create?.toString?.().slice(0, 400) || null,
      lib_Footprint_create: eda.lib_Footprint?.create?.toString?.().slice(0, 400) || null,
      lib_Device_create: eda.lib_Device?.create?.toString?.().slice(0, 600) || null,
      lib_Device_modify: eda.lib_Device?.modify?.toString?.().slice(0, 400) || null,
      lib_Device_get: eda.lib_Device?.get?.toString?.().slice(0, 300) || null,
      lib_LibrariesList_getAll: eda.lib_LibrariesList?.getAllLibrariesList?.toString?.().slice(0, 300) || null,
    };

    const libUuids = {};
    try { libUuids.system = await eda.lib_LibrariesList.getSystemLibraryUuid(); } catch (e) { libUuids.system = "ERR:" + e?.message; }
    try { libUuids.personal = await eda.lib_LibrariesList.getPersonalLibraryUuid(); } catch (e) { libUuids.personal = "ERR:" + e?.message; }
    try { libUuids.project = await eda.lib_LibrariesList.getProjectLibraryUuid(); } catch (e) { libUuids.project = "ERR:" + e?.message; }
    try { libUuids.favorite = await eda.lib_LibrariesList.getFavoriteLibraryUuid(); } catch (e) { libUuids.favorite = "ERR:" + e?.message; }
    try { libUuids.allList = await eda.lib_LibrariesList.getAllLibrariesList(); } catch (e) { libUuids.allList = "ERR:" + e?.message; }
    try { libUuids.ready = await eda.lib_LibrariesList.getLibrariesReadyState?.(); } catch (e) { libUuids.ready = "ERR:" + e?.message; }

    // Check global enums related to library / symbol / footprint / device
    const enumNames = Object.keys(globalThis).filter((k) => /^ELIB_|^ESCH_|^EPCB_|^EDMT_|^ESYS_/.test(k)).sort();
    const libEnums = {};
    for (const k of enumNames.filter((x) => /^ELIB_|^ESYS_/.test(x))) {
      libEnums[k] = globalThis[k];
    }

    return { libNamespaces, methods, sigs, libUuids, libEnums };
    `,
    {},
    120000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("[S0-1] Saved:", OUT_JSON);
  console.log("libUuids:", JSON.stringify(res.libUuids, null, 2));
  console.log("lib_Device methods:", res.methods.lib_Device);
  console.log("lib_Symbol methods:", res.methods.lib_Symbol);
  console.log("lib_Footprint methods:", res.methods.lib_Footprint);
  console.log("lib_LibrariesList methods:", res.methods.lib_LibrariesList);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-1] Closed isolated CLI session.");
}
