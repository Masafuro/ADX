#!/usr/bin/env node
/**
 * Opens an existing EasyEDA Pro scratch project UUID, then runs the proven
 * CORE-U/tools/probe_easyeda_part.mjs probing logic to capture SCH pins & PCB pads.
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const PROBE_SRC = path.resolve("hardware/SANDBOX/ADX/CORE-U/tools/probe_easyeda_part.mjs");
const MCP_HELPER = path.resolve("agent/easyeda/ubuntu/mcp_call.mjs");
const PARTS_DB_CLI = path.resolve("hardware/SANDBOX/ADX/CORE-U/tools/parts_db.py");

const PROJECT_UUID = process.argv[2];
const OUT_PATH = process.argv[3];
const IMPORT_DB = process.argv[4];
const PARTS = process.argv.slice(5);

if (!PROJECT_UUID || !OUT_PATH || !IMPORT_DB || PARTS.length === 0) {
  console.error("Usage: node probe_parts_with_uuid.mjs <projUuid> <outJson> <importDb> <C_ID...>");
  process.exit(1);
}

// Extract PROBE_BATCH_JS from CORE-U/tools/probe_easyeda_part.mjs so logic stays identical.
const src = fs.readFileSync(PROBE_SRC, "utf8");
const m = src.match(/const PROBE_BATCH_JS = `([\s\S]*?)`;\s*\n\s*async function main/);
if (!m) throw new Error("Could not extract PROBE_BATCH_JS");
const PROBE_BATCH_JS = m[1];

function mcpCall(cmdPath, jsonObj) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(jsonObj || {})], {
    encoding: "utf8",
    maxBuffer: 20 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(sessionId, code, argsObj, timeoutMs = 90000) {
  const tmpScript = path.join(os.tmpdir(), `cx5_probe_${process.pid}_${Date.now()}.js`);
  fs.writeFileSync(tmpScript, `const INPUT = ${JSON.stringify(argsObj ?? {})};\n` + code, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", sessionId, "--file", tmpScript, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 20 * 1024 * 1024 }
    );
    return JSON.parse(stdout);
  } finally {
    try { fs.unlinkSync(tmpScript); } catch {}
  }
}

const doc = mcpCall("doctor", {});
if (!doc?.ok || !doc?.data?.connected) throw new Error("Bridge not connected");

const openRes = mcpCall("open", {});
const sessionId = openRes?.data?.sessionId || openRes?.data?.session;
if (!sessionId) throw new Error("Failed to open session");

const allResults = [];
try {
  await new Promise((r) => setTimeout(r, 2000));
  const prep = mcpInvoke(
    sessionId,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const ok = await eda.dmt_Project.openProject(INPUT.uuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    const cur = await eda.dmt_Project.getCurrentProjectInfo();
    const pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo?.()) || [];
    const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo?.()) || [];
    return {
      ok,
      name: cur?.friendlyName || cur?.name,
      schPageUuid: pages[0]?.uuid || cur?.data?.[0]?.schematic?.page?.[0]?.uuid || null,
      pcbUuid: pcbs[0]?.uuid || cur?.data?.[0]?.pcb?.uuid || null,
    };
    `,
    { uuid: PROJECT_UUID },
    60000
  );
  if (!prep?.ok || !prep?.data?.schPageUuid || !prep?.data?.pcbUuid) {
    throw new Error("Project prep failed: " + JSON.stringify(prep));
  }
  const { schPageUuid, pcbUuid } = prep.data;
  console.log("Opened:", prep.data.name, { schPageUuid, pcbUuid });

  for (let i = 0; i < PARTS.length; i += 4) {
    const batch = PARTS.slice(i, i + 4);
    console.log("Probing batch:", batch);
    const res = mcpInvoke(sessionId, PROBE_BATCH_JS, { cids: batch, schPageUuid, pcbUuid }, 90000);
    if (!res?.ok || !Array.isArray(res.data)) {
      throw new Error("Batch failed: " + JSON.stringify(res));
    }
    allResults.push(...res.data);
  }
} finally {
  try { mcpCall("session.close", { session: sessionId, destroy: true }); } catch {}
}

fs.mkdirSync(path.dirname(path.resolve(OUT_PATH)), { recursive: true });
fs.writeFileSync(
  OUT_PATH,
  JSON.stringify(
    { probed_at: new Date().toISOString(), bridge_version: doc.data.bridgeVersion, count: allResults.length, results: allResults },
    null,
    2
  ) + "\n",
  "utf8"
);

const pyOut = execFileSync("python3", [PARTS_DB_CLI, "--db", IMPORT_DB, "import-easyeda", OUT_PATH], { encoding: "utf8" });
process.stdout.write(pyOut);
