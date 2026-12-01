#!/usr/bin/env node
/**
 * Phase 0 Spike S0-1B (Step-by-step safe version):
 * Step 1: Dump exact RPC signatures & inspect sample device schema
 * Step 2: Create Symbol & Footprint via updateDocumentSource
 * Step 3: Create Device A (no fill) & Device B (embedded isBridgingCopper FILL)
 * Step 4: Place on SCH -> importChanges to PCB -> inspect raw .epcb & live DRC
 * Step 5: Export device file (.elibz) and inspect (no blind modal calls)
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_1b_step_results.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 45000) {
  console.log(`[S0-1B] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_1b_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-1B] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-1B] Opened isolated CLI session:", session);
await sleepMs(2500);

const report = {};
try {
  // Step 1: Signatures + Create Project A + Sample Device schema
  report.step1 = mcpInvoke(
    session,
    "Step 1: Signatures & Project A",
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const sigs = {
      sym_updateDoc: eda.lib_Symbol.updateDocumentSource?.toString?.().slice(0, 400),
      fp_updateDoc: eda.lib_Footprint.updateDocumentSource?.toString?.().slice(0, 400),
      fm_getDevFile: eda.sys_FileManager.getDeviceFileByDeviceUuid?.toString?.().slice(0, 400),
      fm_getSymFile: eda.sys_FileManager.getSymbolFileBySymbolUuid?.toString?.().slice(0, 400),
      fm_getFpFile: eda.sys_FileManager.getFootprintFileByFootprintUuid?.toString?.().slice(0, 400),
      fm_importLib: eda.sys_FileManager.importLibrary?.toString?.().slice(0, 400),
      fm_importLibByProj: eda.sys_FileManager.importLibraryByProjectUuid?.toString?.().slice(0, 400),
      fm_extractLib: eda.sys_FileManager.extractLibInfo?.toString?.().slice(0, 400),
      ll_registerExt: eda.lib_LibrariesList.registerExtendLibrary?.toString?.().slice(0, 400),
      sch_createComp: eda.sch_PrimitiveComponent.create?.toString?.().slice(0, 400),
    };
    const tag = Date.now().toString().slice(-5);
    const projA = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_SpikeA_" + tag,
      "sandbox-reducerpad-spikea-" + tag,
      undefined, undefined,
      "Phase 0 Spike A",
      undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projA);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    const libs = {
      system: await eda.lib_LibrariesList.getSystemLibraryUuid().catch(e => "ERR:"+e?.message),
      personal: await eda.lib_LibrariesList.getPersonalLibraryUuid().catch(e => "ERR:"+e?.message),
      project: await eda.lib_LibrariesList.getProjectLibraryUuid().catch(e => "ERR:"+e?.message),
      all: await eda.lib_LibrariesList.getAllLibrariesList().catch(e => "ERR:"+e?.message),
    };
    const sample = await eda.lib_Device.search("C17477", libs.system, undefined, undefined, 2);
    const sampleDetail = sample?.[0] ? await eda.lib_Device.get(sample[0].uuid, sample[0].libraryUuid) : null;
    return { tag, projA, libs, sigs, sampleDetail };
    `
  );
  fs.writeFileSync(OUT_JSON, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log("Sigs:", JSON.stringify(report.step1.sigs, null, 2));
  console.log("Libs:", JSON.stringify(report.step1.libs, null, 2));
  console.log("SampleDetail keys:", report.step1.sampleDetail ? Object.keys(report.step1.sampleDetail) : null);

  // Step 2: Create Symbol & 2 Footprints via updateDocumentSource
  report.step2 = mcpInvoke(
    session,
    "Step 2: Create Symbol & Footprints",
    `
    const projLib = INPUT.projLib;
    const now = Date.now();
    const symUuid = await eda.lib_Symbol.create(projLib, "ADX_SYM_REDUCER_2P", "", 2, "ADX Reducer Pad Symbol");
    const customSymSrc = [
      '{"type":"DOCHEAD"}||{"docType":"SYMBOL","client":"adx001","uuid":"' + symUuid + '","updateTime":' + now + ',"version":"' + now + '","editVersion":"4.1.105","user":{}}|',
      '{"type":"CANVAS","ticket":1,"id":"CANVAS","client":"adx001"}||{"originX":0,"originY":0}|',
      '{"type":"PART","ticket":2,"id":"ADX_SYM_REDUCER_2P.1","client":"adx001"}||{"BBOX":[-10,8,10,-8],"title":"ADX_SYM_REDUCER_2P.1"}|',
      '{"type":"ATTR","ticket":3,"id":"e1","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":1,"parentId":"","key":"Designator","value":"NT?","keyVisible":false,"valueVisible":true,"x":-10,"y":12,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":8,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":4,"id":"e2","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":2,"display":true,"x":-20,"y":0,"length":10,"rotation":0,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":5,"id":"e3","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":3,"parentId":"e2","key":"Pin Name","value":"W","keyVisible":false,"valueVisible":false,"x":-7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":6,"id":"e4","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":4,"parentId":"e2","key":"Pin Number","value":"1","keyVisible":false,"valueVisible":false,"x":-15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":7,"id":"e5","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":5,"parentId":"e2","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":-20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":8,"id":"e6","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":6,"display":true,"x":20,"y":0,"length":10,"rotation":180,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":9,"id":"e7","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":7,"parentId":"e6","key":"Pin Name","value":"T","keyVisible":false,"valueVisible":false,"x":7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":10,"id":"e8","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":8,"parentId":"e6","key":"Pin Number","value":"2","keyVisible":false,"valueVisible":false,"x":15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":11,"id":"e9","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":9,"parentId":"e6","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"POLY","ticket":12,"id":"e10","client":"adx001"}||{"partId":"ADX_SYM_REDUCER_2P.1","groupId":"","locked":false,"zIndex":10,"path":[-10,8,10,3,10,-3,-10,-8,-10,8],"strokeColor":"#8800AA","strokeStyle":0,"fillColor":"#F3E5F5","strokeWidth":1.5,"fillStyle":1}|',
    ].join("\\n");

    const symUpd = await eda.lib_Symbol.updateDocumentSource(symUuid, projLib, customSymSrc).catch(e => "ERR:" + JSON.stringify(e?.message || e));
    const symDoc = await eda.lib_Symbol.getDocumentSource(symUuid, projLib);

    const makeFpSrc = (fpUuid, includeBridgeFill) => {
      const lines = [
        '{"type":"DOCHEAD"}||{"docType":"FOOTPRINT","client":"adx001","uuid":"' + fpUuid + '","updateTime":' + now + ',"version":"' + now + '","editVersion":"4.1.105","user":{}}|',
        '{"type":"LAYER","ticket":1,"id":"[\\"LAYER\\",1]","client":"adx001"}||{"layerType":"TOP","layerName":"Top Layer","use":true,"show":true,"locked":false,"activeColor":"#FF0000","activateTransparency":1,"inactiveColor":"#7F0000","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":2,"id":"[\\"LAYER\\",2]","client":"adx001"}||{"layerType":"BOTTOM","layerName":"Bottom Layer","use":true,"show":true,"locked":false,"activeColor":"#0000FF","activateTransparency":1,"inactiveColor":"#00007F","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":3,"id":"[\\"LAYER\\",3]","client":"adx001"}||{"layerType":"TOP_SILK","layerName":"Top Silkscreen Layer","use":true,"show":true,"locked":false,"activeColor":"#FFCC00","activateTransparency":1,"inactiveColor":"#7F6600","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":4,"id":"[\\"LAYER\\",5]","client":"adx001"}||{"layerType":"TOP_SOLDER_MASK","layerName":"Top Solder Mask Layer","use":true,"show":true,"locked":false,"activeColor":"#800080","activateTransparency":1,"inactiveColor":"#400040","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":5,"id":"[\\"LAYER\\",7]","client":"adx001"}||{"layerType":"TOP_PASTE_MASK","layerName":"Top Paste Mask Layer","use":true,"show":true,"locked":false,"activeColor":"#808080","activateTransparency":1,"inactiveColor":"#404040","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":6,"id":"[\\"LAYER\\",9]","client":"adx001"}||{"layerType":"TOP_ASSEMBLY","layerName":"Top Assembly Layer","use":true,"show":true,"locked":false,"activeColor":"#33CC99","activateTransparency":1,"inactiveColor":"#19664C","inactiveTransparency":1}|',
        '{"type":"LAYER","ticket":7,"id":"[\\"LAYER\\",13]","client":"adx001"}||{"layerType":"DOCUMENT","layerName":"Document Layer","use":true,"show":true,"locked":false,"activeColor":"#FFFFFF","activateTransparency":1,"inactiveColor":"#7F7F7F","inactiveTransparency":1}|',
        '{"type":"CANVAS","ticket":8,"id":"CANVAS","client":"adx001"}||{"originX":0,"originY":0,"unit":"mm","gridXSize":10,"gridYSize":10,"snapXSize":0.03937,"snapYSize":0.03937,"gridType":"NONE","multiGridType":"NONE","highlightValue":0.5,"layerBrightness":"NORMAL"}|',
        '{"type":"PAD","ticket":9,"id":"e1","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"1","centerX":-25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":24,"height":59.055,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":1,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        '{"type":"PAD","ticket":10,"id":"e2","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"2","centerX":25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":16,"height":7.874,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":2,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        '{"type":"POLY","ticket":11,"id":"e3","client":"adx001"}||{"groupId":0,"netName":"","layerId":9,"width":4,"path":[-37,-29.528,"L",-25,-29.528,25,-3.937,33,-3.937,33,3.937,25,3.937,-25,29.528,-37,29.528,-37,-29.528],"locked":false,"zIndex":3,"polyType":"NORMAL"}|',
      ];
      if (includeBridgeFill) {
        lines.push('{"type":"FILL","ticket":12,"id":"e4","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"width":0.2,"fillStyle":"SOLID","path":[[-25,-29.528,"L",25,-3.937,25,3.937,-25,29.528,-25,-29.528]],"locked":false,"zIndex":4,"isBridgingCopper":true,"networkList":[],"refs":[]}|');
      }
      lines.push('{"type":"ATTR","ticket":13,"id":"e5","client":"adx001"}||{"groupId":0,"parentId":"","layerId":9,"x":null,"y":null,"key":"Designator","value":"NT?","keyVisible":false,"valueVisible":false,"fontFamily":"default","fontSize":35,"strokeWidth":4,"bold":false,"italic":false,"origin":"LEFT_BOTTOM","angle":0,"reverse":false,"expansion":0,"mirror":false,"locked":false,"zIndex":5}|');
      return lines.join("\\n");
    };

    const fpAUuid = await eda.lib_Footprint.create(projLib, "ADX_FP_RED_150_020_NOFILL", "", "Pads only");
    const fpAUpd = await eda.lib_Footprint.updateDocumentSource(fpAUuid, projLib, makeFpSrc(fpAUuid, false)).catch(e => "ERR:" + JSON.stringify(e?.message || e));
    const fpADoc = await eda.lib_Footprint.getDocumentSource(fpAUuid, projLib);

    const fpBUuid = await eda.lib_Footprint.create(projLib, "ADX_FP_RED_150_020_EMBED", "", "Embedded bridge fill");
    const fpBUpd = await eda.lib_Footprint.updateDocumentSource(fpBUuid, projLib, makeFpSrc(fpBUuid, true)).catch(e => "ERR:" + JSON.stringify(e?.message || e));
    const fpBDoc = await eda.lib_Footprint.getDocumentSource(fpBUuid, projLib);

    return {
      symUuid, symUpd, symHasPin: String(symDoc || "").includes("PIN"), symLen: String(symDoc || "").length,
      fpAUuid, fpAUpd, fpAHasPad: String(fpADoc || "").includes("PAD"), fpALen: String(fpADoc || "").length,
      fpBUuid, fpBUpd, fpBHasFill: String(fpBDoc || "").includes("isBridgingCopper"), fpBLen: String(fpBDoc || "").length,
    };
    `,
    { projLib: report.step1.libs.project || "project" }
  );
  fs.writeFileSync(OUT_JSON, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log("Step 2:", report.step2);

  // Step 3: Create Device A & B
  report.step3 = mcpInvoke(
    session,
    "Step 3: Create Devices A & B",
    `
    const { projLib, symUuid, fpAUuid, fpBUuid } = INPUT;
    const mkDev = async (name, fpUuid) => {
      const assoc = {
        symbolType: 2,
        symbolUuid: symUuid,
        footprintUuid: fpUuid,
        symbolLibraryUuid: projLib,
        footprintLibraryUuid: projLib,
      };
      const prop = {
        designator: "NT?",
        addIntoBom: false,
        addIntoPcb: true,
        otherProperty: { "ADX_Type": "ReducerPad", "ADX_Wide_mm": "1.50", "ADX_Thin_mm": "0.20" },
      };
      try {
        const uuid = await eda.lib_Device.create(projLib, name, "", assoc, "ADX Reducer Pad 1.50->0.20mm", prop);
        const got = uuid ? await eda.lib_Device.get(uuid, projLib).catch(e => "GET_ERR:"+e?.message) : null;
        return { ok: true, uuid, got };
      } catch (e) {
        return { ok: false, err: JSON.stringify(e) + " / " + String(e?.message || e) };
      }
    };
    const devA = await mkDev("ADX_RED_150_020_A", fpAUuid);
    const devB = await mkDev("ADX_RED_150_020_B", fpBUuid);
    return { devA, devB };
    `,
    {
      projLib: report.step1.libs.project || "project",
      symUuid: report.step2.symUuid,
      fpAUuid: report.step2.fpAUuid,
      fpBUuid: report.step2.fpBUuid,
    }
  );
  fs.writeFileSync(OUT_JSON, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log("Step 3:", JSON.stringify({ devA_ok: report.step3.devA.ok, devA_uuid: report.step3.devA.uuid, devA_err: report.step3.devA.err, devB_ok: report.step3.devB.ok, devB_uuid: report.step3.devB.uuid, devB_err: report.step3.devB.err }));
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-1B] Closed isolated CLI session.");
}
