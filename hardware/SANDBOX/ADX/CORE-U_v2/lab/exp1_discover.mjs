#!/usr/bin/env node
/**
 * Lab Experiment 1: Discover EasyEDA Pro native Net-Tie / Short Symbol / Bridge Copper /
 * NetByNet / RegionRule capabilities in an isolated throwaway project.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const LAB_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(LAB_DIR, "../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(LAB_DIR, "exp1_discover_result.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(LAB_DIR, `.tmp_exp1_${Date.now()}.js`);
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
console.log("[LAB] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

    // 1. Search built-in/public library for Net-Tie / Short / Solder Bridge footprints & devices
    const queries = ["Net-Tie", "NetTie", "SolderBridge", "Short", "短接"];
    const deviceSearch = {};
    const fpSearch = {};
    for (const q of queries) {
      try {
        const d = await eda.lib_Device.search(q, undefined, undefined, undefined, 5);
        deviceSearch[q] = (d || []).slice(0, 5).map((x) => ({
          name: x.name, uuid: x.uuid, lib: x.libraryUuid, supplierId: x.supplierId, fp: x.footprint?.name || x.footprintName
        }));
      } catch (e) {
        deviceSearch[q] = { err: String(e?.message || e) };
      }
      try {
        const f = await eda.lib_Footprint.search(q, undefined, undefined, 5);
        fpSearch[q] = (f || []).slice(0, 5).map((x) => ({
          name: x.name, uuid: x.uuid, lib: x.libraryUuid
        }));
      } catch (e) {
        fpSearch[q] = { err: String(e?.message || e) };
      }
    }

    // 2. Inspect pcb_PrimitiveFill / pcb_PrimitiveRegion / pcb_Document / sys_FileManager methods
    const getProto = (o) => o ? Object.getOwnPropertyNames(Object.getPrototypeOf(o)).filter((k) => k !== "constructor") : [];
    const apiProbe = {
      pcb_Document: getProto(eda.pcb_Document),
      sch_Document: getProto(eda.sch_Document),
      sch_PrimitiveComponent: getProto(eda.sch_PrimitiveComponent).filter((k) => /short|net|create|tie/i.test(k)),
      sys_FileManager: getProto(eda.sys_FileManager),
      dmt_Pcb: getProto(eda.dmt_Pcb),
      createShortSig: eda.sch_PrimitiveComponent?.createShortCircuitFlag?.toString?.() || null,
      shortUuidProp: eda.sch_PrimitiveComponent?.shortCircuitFlagComponentUuid || null,
    };

    // 3. Also inspect one existing Net-Tie / Short footprint document source if found
    let sampleFpSource = null;
    for (const q of ["Net-Tie", "NetTie", "Short", "短接"]) {
      const list = fpSearch[q];
      if (Array.isArray(list) && list.length > 0 && list[0].uuid && list[0].lib) {
        try {
          const src = await eda.lib_Footprint.getDocumentSource(list[0].uuid, list[0].lib);
          sampleFpSource = { query: q, fp: list[0], sourcePreview: typeof src === "string" ? src.slice(0, 2000) : src };
          break;
        } catch (e) {
          sampleFpSource = { query: q, fp: list[0], err: String(e?.message || e) };
        }
      }
    }

    return { deviceSearch, fpSearch, apiProbe, sampleFpSource };
    `,
    {},
    120000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("[LAB] Saved", OUT_JSON);
  console.log("Devices found:", JSON.stringify(res.deviceSearch, null, 2));
  console.log("Footprints found:", JSON.stringify(res.fpSearch, null, 2));
  console.log("API probe:", JSON.stringify(res.apiProbe, null, 2));
  if (res.sampleFpSource) {
    console.log("Sample FP source:", JSON.stringify(res.sampleFpSource, null, 2).slice(0, 1500));
  }
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[LAB] Session closed cleanly.");
}
