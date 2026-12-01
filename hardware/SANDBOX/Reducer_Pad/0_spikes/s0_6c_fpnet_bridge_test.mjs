#!/usr/bin/env node
/**
 * Phase 0 Spike S0-6C (15s definitive check):
 * Test if patching FOOTPRINT_NET with isBridgingCopper=true & networkList=["NET_W1","NET_T1"]
 * silences "Clearance Error in the same footprint" for ADX_RED_150_020_EMBED!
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

function mcpInvoke(session, jsBody, timeoutMs = 45000) {
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_6c_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, jsBody, "utf8");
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
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const NL = String.fromCharCode(10);
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };

    const redDevs = await eda.lib_Device.search("ADX_RED_150_020_EMBED", "RED", undefined, undefined, 5);
    const embedDev = redDevs[0];
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_FPNet_" + tag, "sandbox-reducerpad-fpnet-" + tag,
      undefined, undefined, "FPNet test", undefined, EDMT_ProjectFileFormat.EPRJ3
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
    await sleep(600);

    const drcBefore = summarizeDrc(await eda.pcb_Drc.check(true, false, true));
    const raw = String(await eda.sys_FileManager.getDocumentSource() || "");
    let patched = 0;
    const nextSrc = raw.split(/\\r?\\n/).map(line => {
      if (line.startsWith('{"type":"FOOTPRINT_NET"')) {
        const parts = line.split("||");
        const body = JSON.parse(parts[1].replace(/\\|$/, ""));
        body.net = "";
        body.isBridgingCopper = true;
        body.networkList = ["NET_W1", "NET_T1"];
        patched++;
        return parts[0] + "||" + JSON.stringify(body) + "|";
      }
      return line;
    }).join(NL);
    await eda.sys_FileManager.setDocumentSource(nextSrc);
    await sleep(1500);
    await eda.pcb_Document.save();
    await sleep(800);
    const drcAfter = summarizeDrc(await eda.pcb_Drc.check(true, false, true));
    const afterLine = String(await eda.sys_FileManager.getDocumentSource() || "").split(/\\r?\\n/).find(l => l.startsWith('{"type":"FOOTPRINT_NET"'));
    return { patched, drcBefore, drcAfter, afterLine };
    `
  );
  console.log(JSON.stringify(res, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
}
