#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1C:
 * Export a known system device (C17477) as .elibz to see exact SYMBOL/ and FOOTPRINT/ format,
 * and test importLibrary() with a short 25s timeout on a fresh project.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 35000) {
  console.log(`[S0-1C] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1c_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-1C] <<< ${label} OK`);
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
    "Export reference C17477 .elibz & test extractLibInfo",
    `
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result).split(",")[1] || "");
        fr.onerror = rej;
        fr.readAsDataURL(blob);
      });
    }
    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const list = await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2);
    const dev = list[0];
    const f = await eda.sys_FileManager.getDeviceFileByDeviceUuid(dev.uuid, dev.libraryUuid, "elibz");
    const b64 = f ? await toB64(f) : null;
    const info = f ? await eda.sys_FileManager.extractLibInfo(f).catch(e => "ERR:" + JSON.stringify(e)) : null;
    return { dev: { uuid: dev.uuid, lib: dev.libraryUuid, name: dev.name }, meta: f ? { name: f.name, size: f.size, type: f.type } : null, info, b64 };
    `
  );
  if (res.b64) {
    const outPath = path.join(SPIKE_DIR, "ref_C17477.elibz");
    fs.writeFileSync(outPath, Buffer.from(res.b64, "base64"));
    console.log("[S0-1C] Saved ref_C17477.elibz:", res.meta);
  }
  console.log("extractLibInfo:", JSON.stringify(res.info, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
}
