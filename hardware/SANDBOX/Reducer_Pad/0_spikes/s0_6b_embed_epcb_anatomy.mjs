#!/usr/bin/env node
/**
 * Phase 0 Spike S0-6B (15s surgical probe):
 * Inspect the exact raw .epcb & getDocumentFootprintSources() representation of ADX_RED_150_020_EMBED
 * to determine definitively whether footprint-embedded FILL can receive per-instance isBridgingCopper & networkList!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_6b_embed_epcb_anatomy.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 60000) {
  console.log(`[S0-6B] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_6b_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-6B] <<< ${label} OK`);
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
    "Inspect .epcb & footprint sources for ADX_RED_150_020_EMBED",
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const redDevs = await eda.lib_Device.search("ADX_RED_150_020_EMBED", "RED", undefined, undefined, 5);
    const embedDev = redDevs[0];
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_Anat_" + tag, "sandbox-reducerpad-anat-" + tag,
      undefined, undefined, "Anatomy", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(1200);
    const c = await eda.sch_PrimitiveComponent.create({ libraryUuid: "RED", uuid: embedDev.uuid }, 400, 400, undefined, 0, false, false, true);
    const pid = c.getState_PrimitiveId();
    await eda.sch_PrimitiveComponent.modify(pid, { designator: "NT1", addIntoBom: false, addIntoPcb: true });
    const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid);
    for (const p of ps) {
      const n = String(p.getState_PinNumber?.());
      await eda.sch_PrimitiveWire.create([[p.getState_X(), p.getState_Y(), p.getState_X() + (n === "1" ? -30 : 30), p.getState_Y()]], n === "1" ? "NET_W1" : "NET_T1");
    }
    await eda.sch_Document.save();
    await sleep(1200);

    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(1500);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2000);
    await eda.pcb_Document.save();
    await sleep(800);

    const rawPcb = String(await eda.sys_FileManager.getDocumentSource() || "");
    const fpSources = await eda.sys_FileManager.getDocumentFootprintSources().catch(e => "ERR:" + JSON.stringify(e));
    const pcbLines = rawPcb.split(/\\r?\\n/).filter(l => l.includes("NT1") || l.includes("COMPONENT") || l.includes("e5") || l.includes("FILL") || l.includes("isBridgingCopper") || l.includes("NET_W1"));
    const allFillsApi = (await eda.pcb_PrimitiveFill.getAll()) || [];
    const fpDocInRed = await eda.lib_Footprint.getDocumentSource(embedDev.footprintUuid, "RED").catch(e => "ERR:" + JSON.stringify(e));

    return {
      pcbLinesCount: rawPcb.split(/\\r?\\n/).length,
      pcbLines,
      allFillsApiCount: allFillsApi.length,
      fpSourcesKeys: fpSources && typeof fpSources === "object" ? Object.keys(fpSources) : fpSources,
      fpSourcesSample: fpSources && typeof fpSources === "object" ? Object.fromEntries(Object.entries(fpSources).map(([k, v]) => [k, String(v).slice(0, 1800)])) : null,
      fpDocInRedPreview: String(fpDocInRed || "").slice(0, 1800),
    };
    `,
    {},
    60000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("pcbLines:", res.pcbLines);
  console.log("allFillsApiCount:", res.allFillsApiCount);
  console.log("fpSourcesKeys:", res.fpSourcesKeys);
  if (res.fpSourcesSample) {
    for (const [k, v] of Object.entries(res.fpSourcesSample)) {
      console.log("--- fpSource", k, "---");
      for (const l of v.split(/\r?\n/)) {
        if (l.includes("FILL") || l.includes("PAD") || l.includes("isBridgingCopper")) console.log(" ", l);
      }
    }
  }
} finally {
  mcpCall("session.close", { session, destroy: true });
}
