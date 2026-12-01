#!/usr/bin/env node
/**
 * Phase 0 Spike S0-2 / S0-3 / S0-4: Full Reusable Library Lifecycle Proof
 *
 * Tests in isolated throwaway projects (Project A -> .elibz -> Project B):
 *  1. Inspect default empty Symbol / Footprint doc source & update them cleanly via updateDocumentSource (or editor fallback)
 *  2. Create Device A (pads only, solder/paste mask closed, Top Assembly trapezoid, Add into BOM = false)
 *     and Device B (same + embedded isBridgingCopper FILL inside footprint)
 *  3. Export Device A & B via sys_FileManager.getDeviceFileByDeviceUuid(uuid, "project", "elibz") and save .elibz to 0_spikes/
 *  4. Open brand-new Project B, import .elibz via sys_FileManager.importLibrary("project", fileObj), place on SCH!
 *  5. Import into PCB, test:
 *     - FP-B embedded bridge copper behavior (does DRC pass or fail with empty networkList? can networkList be patched?)
 *     - FP-A external sync bridge copper on Top (0 deg, 90 deg, 180 deg) AND Bottom Layer (Layer 2 flipped!)
 *     - Same-net copper pour (VBUS_W pour) AND different-net copper pour (GND pour) around Reducer Pad
 *     - Region Rule / Safe Spacing side-effect check after setDocumentSource()!
 *     - BOM, CPL (Pick & Place), and Gerber (.GTL/.GBL/.GTS/.GBS/.GTP/.GBP/.GTO) verification!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_2_full_lifecycle.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 60000) {
  console.log(`[S0-2] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_2_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-2] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-2] Opened isolated CLI session:", session);
await sleepMs(2500);

const report = {};
try {
  // STEP 1: Create Project A, author custom Symbol + FP-A + FP-B + Device A + Device B, export .elibz
  report.step1 = mcpInvoke(
    session,
    "Step 1: Author Library in Project A & Export .elibz",
    `
    const NL = String.fromCharCode(10);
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

    const tag = Date.now().toString().slice(-5);
    const projA = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_LibAuth_" + tag,
      "sandbox-reducerpad-libauth-" + tag,
      undefined, undefined,
      "Phase 0 Spike: Author Custom Reducer Pad Library",
      undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projA);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const projLib = "project";

    // Create empty Symbol and inspect its default skeleton
    const symUuid = await eda.lib_Symbol.create(projLib, "ADX_SYM_REDUCER_2P", "", 2, "ADX Logical Reducer Pad Symbol (Pin1=Wide, Pin2=Thin)");
    const rawSymSkel = String(await eda.lib_Symbol.getDocumentSource(symUuid, projLib) || "");
    const symLinesSkel = rawSymSkel.split(/\\r?\\n/).filter(Boolean);

    // Extract partId from skeleton if present, else use default
    let partId = "ADX_SYM_REDUCER_2P.1";
    for (const l of symLinesSkel) {
      if (l.startsWith('{"type":"PART"')) {
        try { partId = JSON.parse(l.split("||")[0]).id || partId; } catch {}
      }
    }

    // Build Symbol by keeping original DOCHEAD/CANVAS/PART from skeleton and appending PINs/ATTRs/POLY
    const symKeep = symLinesSkel.filter(l => l.startsWith('{"type":"DOCHEAD"') || l.startsWith('{"type":"CANVAS"') || l.startsWith('{"type":"PART"'));
    // Ensure PART has BBOX
    const symBody = [
      ...symKeep,
      '{"type":"ATTR","ticket":10,"id":"e1","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":1,"parentId":"","key":"Designator","value":"NT?","keyVisible":false,"valueVisible":true,"x":-10,"y":12,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":8,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":11,"id":"e2","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":2,"display":true,"x":-20,"y":0,"length":10,"rotation":0,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":12,"id":"e3","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":3,"parentId":"e2","key":"Pin Name","value":"W","keyVisible":false,"valueVisible":false,"x":-7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":13,"id":"e4","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":4,"parentId":"e2","key":"Pin Number","value":"1","keyVisible":false,"valueVisible":false,"x":-15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":14,"id":"e5","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":5,"parentId":"e2","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":-20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"PIN","ticket":15,"id":"e6","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":6,"display":true,"x":20,"y":0,"length":10,"rotation":180,"color":null,"pinShape":"NONE"}|',
      '{"type":"ATTR","ticket":16,"id":"e7","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":7,"parentId":"e6","key":"Pin Name","value":"T","keyVisible":false,"valueVisible":false,"x":7,"y":2,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"RIGHT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":17,"id":"e8","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":8,"parentId":"e6","key":"Pin Number","value":"2","keyVisible":false,"valueVisible":false,"x":15,"y":1,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":7,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"ATTR","ticket":18,"id":"e9","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":9,"parentId":"e6","key":"Pin Type","value":"PASSIVE","keyVisible":false,"valueVisible":false,"x":20,"y":0,"rotation":0,"color":null,"fillColor":null,"fontFamily":null,"fontSize":null,"strikeout":null,"underline":false,"italic":false,"fontWeight":false,"align":"LEFT_BOTTOM","version":"2.0"}|',
      '{"type":"POLY","ticket":19,"id":"e10","client":"adx001"}||{"partId":"' + partId + '","groupId":"","locked":false,"zIndex":10,"path":[-10,8,10,3,10,-3,-10,-8,-10,8],"strokeColor":"#8800AA","strokeStyle":0,"fillColor":"#F3E5F5","strokeWidth":1.5,"fillStyle":1}|',
    ].join(NL);

    const symUpd = await eda.lib_Symbol.updateDocumentSource(symUuid, projLib, symBody).catch(e => "ERR:" + JSON.stringify(e));
    let symAfter = String(await eda.lib_Symbol.getDocumentSource(symUuid, projLib) || "");
    let symEditorFallback = null;
    if (!symAfter.includes('"PIN"')) {
      // Try editor-based updateDocumentSource fallback
      try {
        await eda.lib_Symbol.openInEditor(symUuid, projLib);
        await sleep(1200);
        const setOk = await eda.sys_FileManager.setDocumentSource(symBody);
        await sleep(600);
        const saveOk = await eda.sch_Document.save().catch(e => "SAVE_ERR:" + JSON.stringify(e));
        await sleep(800);
        symAfter = String(await eda.lib_Symbol.getDocumentSource(symUuid, projLib) || "");
        symEditorFallback = { setOk, saveOk, hasPin: symAfter.includes('"PIN"') };
      } catch (e) {
        symEditorFallback = { err: JSON.stringify(e) + " " + String(e?.message || e) };
      }
    }

    // Create Footprints by reading skeleton and appending PADs + Top Assembly POLY (+ optional bridge FILL)
    const buildFp = async (fpName, includeBridgeFill) => {
      const fpUuid = await eda.lib_Footprint.create(projLib, fpName, "", "ADX Reducer Pad 1.50->0.20mm");
      const rawSkel = String(await eda.lib_Footprint.getDocumentSource(fpUuid, projLib) || "");
      const skelLines = rawSkel.split(/\\r?\\n/).filter(Boolean);
      const addLines = [
        // Pad 1 (Wide 1.50mm, left)
        '{"type":"PAD","ticket":50,"id":"e1","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"1","centerX":-25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":24,"height":59.055,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":1,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        // Pad 2 (Thin 0.20mm, right)
        '{"type":"PAD","ticket":51,"id":"e2","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"num":"2","centerX":25,"centerY":0,"padAngle":0,"hole":null,"defaultPad":{"padType":"RECT","width":16,"height":7.874,"radius":0},"specialPad":[],"padOffsetX":0,"padOffsetY":0,"relativeAngle":0,"plated":true,"padType":"NORMAL","topSolderExpansion":-3937,"bottomSolderExpansion":-3937,"topPasteExpansion":-3937,"bottomPasteExpansion":-3937,"locked":false,"zIndex":2,"connectMode":null,"spokeSpace":null,"spokeWidth":null,"spokeAngle":null,"padLen":0}|',
        // Top Assembly trapezoid outline (Layer 9 - visible in GUI, zero silkscreen on board!)
        '{"type":"POLY","ticket":52,"id":"e3","client":"adx001"}||{"groupId":0,"netName":"","layerId":9,"width":4,"path":[-37,-29.528,"L",-25,-29.528,25,-3.937,33,-3.937,33,3.937,25,3.937,-25,29.528,-37,29.528,-37,-29.528],"locked":false,"zIndex":3,"polyType":"NORMAL"}|',
      ];
      if (includeBridgeFill) {
        addLines.push(
          '{"type":"FILL","ticket":53,"id":"e4","client":"adx001"}||{"groupId":0,"netName":"","layerId":1,"width":0.2,"fillStyle":"SOLID","path":[[-25,-29.528,"L",25,-3.937,25,3.937,-25,29.528,-25,-29.528]],"locked":false,"zIndex":4,"isBridgingCopper":true,"networkList":[],"refs":[]}|'
        );
      }
      const fpSrc = [...skelLines, ...addLines].join(NL);
      const upd = await eda.lib_Footprint.updateDocumentSource(fpUuid, projLib, fpSrc).catch(e => "ERR:" + JSON.stringify(e));
      let after = String(await eda.lib_Footprint.getDocumentSource(fpUuid, projLib) || "");
      let editorFallback = null;
      if (!after.includes('"PAD"')) {
        try {
          await eda.lib_Footprint.openInEditor(fpUuid, projLib);
          await sleep(1200);
          const setOk = await eda.sys_FileManager.setDocumentSource(fpSrc);
          await sleep(600);
          const saveOk = await eda.pcb_Document.save().catch(e => "SAVE_ERR:" + JSON.stringify(e));
          await sleep(800);
          after = String(await eda.lib_Footprint.getDocumentSource(fpUuid, projLib) || "");
          editorFallback = { setOk, saveOk, hasPad: after.includes('"PAD"') };
        } catch (e) {
          editorFallback = { err: JSON.stringify(e) + " " + String(e?.message || e) };
        }
      }
      return { fpUuid, rawSkel, upd, editorFallback, afterLen: after.length, hasPad: after.includes('"PAD"'), hasFill: after.includes('isBridgingCopper') };
    };

    const fpA = await buildFp("ADX_FP_RED_150_020_SYNC", false);
    const fpB = await buildFp("ADX_FP_RED_150_020_EMBED", true);

    // Create Devices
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
        otherProperty: {
          "ADX_Type": "ReducerPad",
          "ADX_Wide_mm": "1.50",
          "ADX_Thin_mm": "0.20",
        },
      };
      let uuid = null, devErr = null;
      try {
        uuid = await eda.lib_Device.create(projLib, name, "", assoc, "ADX Reducer Pad 1.50->0.20mm", prop);
      } catch (e) {
        devErr = JSON.stringify(e) + " / " + String(e?.message || e);
      }
      let fileMeta = null, fileB64 = null;
      if (uuid) {
        const file = await eda.sys_FileManager.getDeviceFileByDeviceUuid(uuid, projLib, "elibz").catch(e => ({ err: JSON.stringify(e) }));
        if (file && !file.err) {
          fileMeta = { name: file.name, size: file.size, type: file.type };
          fileB64 = await toB64(file);
        } else {
          fileMeta = file;
        }
      }
      return { name, uuid, devErr, fileMeta, fileB64 };
    };

    const devA = await mkDev("ADX_RED_150_020_SYNC", fpA.fpUuid);
    const devB = await mkDev("ADX_RED_150_020_EMBED", fpB.fpUuid);

    return {
      tag, projA,
      rawSymSkel,
      sym: { symUuid, symUpd, symEditorFallback, afterLen: symAfter.length, hasPin: symAfter.includes('"PIN"') },
      fpA: { ...fpA, rawSkel: fpA.rawSkel.slice(0, 600) },
      fpB: { fpUuid: fpB.fpUuid, upd: fpB.upd, editorFallback: fpB.editorFallback, afterLen: fpB.afterLen, hasPad: fpB.hasPad, hasFill: fpB.hasFill },
      devA: { name: devA.name, uuid: devA.uuid, devErr: devA.devErr, fileMeta: devA.fileMeta, b64Len: devA.fileB64?.length || 0 },
      devB: { name: devB.name, uuid: devB.uuid, devErr: devB.devErr, fileMeta: devB.fileMeta, b64Len: devB.fileB64?.length || 0 },
      devAB64: devA.fileB64,
      devBB64: devB.fileB64,
    };
    `
  );

  // Save .elibz files to disk if exported!
  if (report.step1.devAB64) {
    fs.writeFileSync(path.join(SPIKE_DIR, "ADX_RED_150_020_SYNC.elibz"), Buffer.from(report.step1.devAB64, "base64"));
    console.log("[S0-2] Saved ADX_RED_150_020_SYNC.elibz (" + report.step1.devA.fileMeta?.size + " bytes)");
  }
  if (report.step1.devBB64) {
    fs.writeFileSync(path.join(SPIKE_DIR, "ADX_RED_150_020_EMBED.elibz"), Buffer.from(report.step1.devBB64, "base64"));
    console.log("[S0-2] Saved ADX_RED_150_020_EMBED.elibz (" + report.step1.devB.fileMeta?.size + " bytes)");
  }
  const step1Summary = { ...report.step1, devAB64: undefined, devBB64: undefined };
  console.log("Step 1 summary:", JSON.stringify(step1Summary, null, 2));

  // STEP 2: Open brand-new Project B, import .elibz files, place on SCH, wire, importChanges to PCB, inspect!
  if (report.step1.devAB64 && report.step1.devBB64) {
    report.step2 = mcpInvoke(
      session,
      "Step 2: Cross-Project Import (.elibz) -> SCH -> PCB -> Embedded vs Sync + Rotation/Bottom/Pour/Region/CPL/Gerber",
      `
      const NL = String.fromCharCode(10);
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
      function readText(blob) {
        if (!blob) return null;
        if (typeof blob.text === "function") return blob.text();
        return new Promise((res, rej) => {
          const fr = new FileReader();
          fr.onload = () => res(String(fr.result || ""));
          fr.onerror = rej;
          fr.readAsText(blob);
        });
      }
      function b64ToFile(b64, name) {
        const bin = atob(b64);
        const arr = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
        return new File([arr], name, { type: "application/octet-stream" });
      }

      const { tag, devAB64, devBB64, devAUuid, devBUuid } = INPUT;
      const projB = await eda.dmt_Project.createProject(
        "Sandbox_ReducerPad_ReuseB_" + tag,
        "sandbox-reducerpad-reuseb-" + tag,
        undefined, undefined,
        "Phase 0 Spike B: Cross-Project .elibz Reuse & Edge Cases",
        undefined, EDMT_ProjectFileFormat.EPRJ3
      );
      await eda.dmt_Project.openProject(projB);
      await sleep(3000);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

      // Import both .elibz into Project B's project library!
      const impA = await eda.sys_FileManager.importLibrary("project", b64ToFile(devAB64, "ADX_RED_150_020_SYNC.elibz")).catch(e => "ERR:" + String(e?.message || JSON.stringify(e)));
      const impB = await eda.sys_FileManager.importLibrary("project", b64ToFile(devBB64, "ADX_RED_150_020_EMBED.elibz")).catch(e => "ERR:" + String(e?.message || JSON.stringify(e)));
      await sleep(1500);

      const searchA = await eda.lib_Device.search("ADX_RED_150_020_SYNC", "project", undefined, undefined, 5).catch(e => "ERR:"+e?.message);
      const searchB = await eda.lib_Device.search("ADX_RED_150_020_EMBED", "project", undefined, undefined, 5).catch(e => "ERR:"+e?.message);

      const uuidAInB = (Array.isArray(searchA) && searchA[0]?.uuid) || devAUuid;
      const uuidBInB = (Array.isArray(searchB) && searchB[0]?.uuid) || devBUuid;

      // Also grab one real resistor (C17477) from system lib so BOM & CPL have 1 real part vs 4 Reducer Pads
      const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
      const resSearch = await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2);
      const realRes = resSearch[0];

      // Open SCH page in Project B
      const pagesB = await eda.dmt_Schematic.getAllSchematicPagesInfo();
      await eda.dmt_EditorControl.openDocument(pagesB[0].uuid);
      await sleep(1500);

      const place = async (devObj, x, y, ref, bomArg, pcbArg) => {
        // Test default bom/pcb inheritance by passing undefined when bomArg === undefined!
        const c = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, 0, false, bomArg, pcbArg);
        const pid = c.getState_PrimitiveId();
        const defBom = c.getState_AddIntoBom?.();
        const defPcb = c.getState_AddIntoPcb?.();
        const defDes = c.getState_Designator?.();
        await eda.sch_PrimitiveComponent.modify(pid, { designator: ref });
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pinMap = {};
        for (const p of pins) pinMap[String(p.getState_PinNumber?.())] = { x: p.getState_X?.(), y: p.getState_Y?.() };
        return { pid, defDes, defBom, defPcb, pins: pinMap };
      };

      // Place:
      //  R1 (real resistor, BOM=true) on NET_W1 -> GND
      //  NT1 (SYNC, Top 0 deg): NET_W1 -> NET_T1
      //  NT2 (SYNC, Top 90 deg): NET_W1 -> NET_T2
      //  NT3 (SYNC, Bottom Layer flipped 180 deg): NET_W1 -> NET_T3
      //  NT4 (EMBED, Top 0 deg): NET_W2 -> NET_T4 (to test embedded bridge fill!)
      const R1  = await place({ libraryType: "3", libraryUuid: realRes.libraryUuid, uuid: realRes.uuid }, 250, 500, "R1", true, true);
      const NT1 = await place({ libraryUuid: "project", uuid: uuidAInB }, 400, 500, "NT1", undefined, undefined);
      const NT2 = await place({ libraryUuid: "project", uuid: uuidAInB }, 400, 440, "NT2", undefined, undefined);
      const NT3 = await place({ libraryUuid: "project", uuid: uuidAInB }, 400, 380, "NT3", undefined, undefined);
      const NT4 = await place({ libraryUuid: "project", uuid: uuidBInB }, 400, 320, "NT4", undefined, undefined);

      // Wire them cleanly
      const w = async (x1,y1,x2,y2,net) => eda.sch_PrimitiveWire.create([[x1,y1,x2,y2]], net);
      // R1.1 = NET_W1, R1.2 = GND
      await w(R1.pins["1"].x, R1.pins["1"].y, R1.pins["1"].x - 30, R1.pins["1"].y, "NET_W1");
      await w(R1.pins["2"].x, R1.pins["2"].y, R1.pins["2"].x + 30, R1.pins["2"].y, "GND");
      for (const [nt, wn, tn] of [[NT1,"NET_W1","NET_T1"], [NT2,"NET_W1","NET_T2"], [NT3,"NET_W1","NET_T3"], [NT4,"NET_W2","NET_T4"]]) {
        if (nt.pins["1"] && nt.pins["2"]) {
          await w(nt.pins["1"].x, nt.pins["1"].y, nt.pins["1"].x - 30, nt.pins["1"].y, wn);
          await w(nt.pins["2"].x, nt.pins["2"].y, nt.pins["2"].x + 30, nt.pins["2"].y, tn);
        }
      }
      await eda.sch_Document.save();
      await sleep(2000);

      const schBomCsv = await readText(await eda.sch_ManufactureData.getBomFile("b_sch_bom", "csv"));

      // Open PCB & Import Changes
      const pcbsB = await eda.dmt_Pcb.getAllPcbsInfo();
      await eda.dmt_EditorControl.openDocument(pcbsB[0].uuid);
      await sleep(2000);
      const importOkB = await eda.pcb_Document.importChanges(undefined, true);
      await sleep(3000);

      // Board outline 40 x 25 mm
      const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2575, 1000, 2575, 1984, 1000, 1984, 1000, 1000]);
      await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

      // Position components: Top 0deg, Top 90deg, BOTTOM (layer=2) 180deg, and EMBED NT4!
      const pos = {
        R1:  { layer: 1, x: 1200, y: 1500, rotation: 0 },
        NT1: { layer: 1, x: 1500, y: 1650, rotation: 0 },
        NT2: { layer: 1, x: 1500, y: 1400, rotation: 90 },
        NT3: { layer: 2, x: 1500, y: 1180, rotation: 180 },
        NT4: { layer: 1, x: 2100, y: 1500, rotation: 0 },
      };
      for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
        const ref = c.getState_Designator();
        if (pos[ref]) {
          await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), pos[ref]);
        }
      }
      await sleep(1000);
      await eda.pcb_Document.save();
      await sleep(1000);

      // Inspect raw .epcb BEFORE patching bridges (especially NT4 embedded fill & NT3 bottom layer pads!)
      const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
      const embedFillLinesBefore = rawBefore.split(/\\r?\\n/).filter(l => l.includes('isBridgingCopper') || l.startsWith('{"type":"FILL"'));

      // Check PCB DRC right now to see what NT4 (embedded fill with empty networkList) does!
      const summarizeDrc = (drc) => {
        const out = [];
        for (const cat of (drc || [])) {
          for (const sub of (cat.list || [])) {
            for (const item of (sub.list || [])) {
              out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
            }
          }
        }
        return out;
      };
      const drcWithEmbeddedEmpty = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

      // Now read live pads of NT1, NT2, NT3, NT4
      const padInfo = {};
      for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
        const ref = c.getState_Designator();
        const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
        padInfo[ref] = {
          layer: c.getState_Layer?.(),
          x: c.getState_X?.(), y: c.getState_Y?.(), rot: c.getState_Rotation?.(),
          pads: (ps || []).map(p => ({
            num: String(p.getState_PadNumber?.()),
            net: String(p.getState_Net?.() || ""),
            layer: p.getState_Layer?.(),
            x: p.getState_X?.(), y: p.getState_Y?.(),
            rot: p.getState_Rotation?.(),
            pad: p.getState_Pad?.(),
          }))
        };
      }

      // Inject strict NetClass rules AND a custom Region Rule to test setDocumentSource() side effects!
      const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
      const cfg = JSON.parse(JSON.stringify(curCfg.config));
      cfg.Physics.Track["TRK_WIDE"] = { editName: "TRK_WIDE", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 1.20, defaultValue: 1.50, maxValue: 3.00 } } } };
      cfg.Physics.Track["TRK_THIN"] = { editName: "TRK_THIN", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 0.15, defaultValue: 0.20, maxValue: 0.30 } } } };
      await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
      await eda.pcb_Drc.createNetClass("WIDE_CLS", ["NET_W1", "NET_W2"]);
      await eda.pcb_Drc.createNetClass("THIN_CLS", ["NET_T1", "NET_T2", "NET_T3", "NET_T4"]);
      const nrs = await eda.pcb_Drc.getNetRules();
      for (const nr of nrs) {
        if (nr.type === "netClass" && nr.name === "WIDE_CLS") { nr.Track = "TRK_WIDE"; (nr.sub||[]).forEach(s => s.Track = "TRK_WIDE"); }
        if (nr.type === "netClass" && nr.name === "THIN_CLS") { nr.Track = "TRK_THIN"; (nr.sub||[]).forEach(s => s.Track = "TRK_THIN"); }
      }
      await eda.pcb_Drc.overwriteNetRules(nrs);
      const rulesBeforeSetDoc = {
        netRulesCount: (await eda.pcb_Drc.getNetRules()).length,
        hasWideTrack: Boolean((await eda.pcb_Drc.getCurrentRuleConfiguration()).config.Physics.Track["TRK_WIDE"]),
      };

      // Create rotated/layer-aware trapezoid bridge copper FILLs for NT1 (Top 0), NT2 (Top 90), NT3 (Bottom 180)
      const makeTrapezoidPoly = (p1, p2, w1Mil, w2Mil) => {
        const dx = p2.x - p1.x, dy = p2.y - p1.y;
        const len = Math.hypot(dx, dy) || 1;
        const nx = -dy / len, ny = dx / len;
        const h1 = w1Mil / 2, h2 = w2Mil / 2;
        return [
          p1.x + nx * h1, p1.y + ny * h1, "L",
          p2.x + nx * h2, p2.y + ny * h2,
          p2.x - nx * h2, p2.y - ny * h2,
          p1.x - nx * h1, p1.y - ny * h1,
          p1.x + nx * h1, p1.y + ny * h1,
        ];
      };

      const createdFills = [];
      for (const ref of ["NT1", "NT2", "NT3"]) {
        const info = padInfo[ref];
        const p1 = info.pads.find(p => p.num === "1");
        const p2 = info.pads.find(p => p.num === "2");
        if (p1 && p2) {
          const poly = eda.pcb_MathPolygon.createPolygon(makeTrapezoidPoly(p1, p2, 59.055, 7.874));
          const f = await eda.pcb_PrimitiveFill.create(info.layer, poly, p1.net, 0, 1, false);
          createdFills.push({ ref, id: f.getState_PrimitiveId(), nets: [p1.net, p2.net], layer: info.layer });
        }
      }

      // Add a Top Copper Pour (GND) covering NT1 & NT2 area AND a Bottom Copper Pour (GND) covering NT3 area!
      const gndPoly = eda.pcb_MathPolygon.createPolygon([1350, 1080, "L", 1700, 1080, 1700, 1800, 1350, 1800, 1350, 1080]);
      await eda.pcb_PrimitivePour.create("GND", 1, gndPoly);
      await eda.pcb_PrimitivePour.create("GND", 2, gndPoly);
      await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
      await eda.pcb_Document.save();
      await sleep(1000);

      // Patch isBridgingCopper=true & networkList via setDocumentSource() for NT1, NT2, NT3!
      const idToNets = Object.fromEntries(createdFills.map(x => [x.id, x.nets]));
      const rawBeforePatch = String(await eda.sys_FileManager.getDocumentSource() || "");
      let patchedCount = 0;
      const patchedSrc = rawBeforePatch.split(/\\r?\\n/).map(line => {
        if (line.startsWith('{"type":"FILL"')) {
          const parts = line.split("||");
          if (parts.length === 2) {
            const head = JSON.parse(parts[0]);
            if (idToNets[head.id]) {
              const body = JSON.parse(parts[1].replace(/\\|$/, ""));
              body.isBridgingCopper = true;
              body.networkList = idToNets[head.id];
              body.netName = "";
              body.preNet = "";
              patchedCount++;
              return parts[0] + "||" + JSON.stringify(body) + "|";
            }
          }
        }
        return line;
      }).join(NL);
      await eda.sys_FileManager.setDocumentSource(patchedSrc);
      await sleep(2000);
      await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
      await eda.pcb_Document.save();
      await sleep(1500);

      const rulesAfterSetDoc = {
        netRulesCount: (await eda.pcb_Drc.getNetRules()).length,
        hasWideTrack: Boolean((await eda.pcb_Drc.getCurrentRuleConfiguration()).config.Physics.Track["TRK_WIDE"]),
        wideClassEntry: (await eda.pcb_Drc.getNetRules()).find(nr => nr.name === "WIDE_CLS"),
      };

      const drcAfterPatchAndPour = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

      // Export PCB BOM, CPL (Pick & Place), and Gerber!
      const pcbBomCsv = await readText(await eda.pcb_ManufactureData.getBomFile("b_pcb_bom", "csv")).catch(e => "ERR:"+e?.message);
      const cplBlob = await eda.pcb_ManufactureData.getPickAndPlaceFile("b_cpl").catch(e => ({ err: String(e?.message || e) }));
      let cplMeta = null, cplB64 = null;
      if (cplBlob && !cplBlob.err) {
        cplMeta = { name: cplBlob.name, size: cplBlob.size, type: cplBlob.type };
        cplB64 = await toB64(cplBlob);
      } else {
        cplMeta = cplBlob;
      }
      const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("b_gerber").catch(e => ({ err: String(e?.message || e) }));
      let gerberMeta = null, gerberB64 = null;
      if (gerberBlob && !gerberBlob.err) {
        gerberMeta = { name: gerberBlob.name, size: gerberBlob.size, type: gerberBlob.type };
        gerberB64 = await toB64(gerberBlob);
      } else {
        gerberMeta = gerberBlob;
      }

      return {
        projB, impA, impB, searchA, searchB,
        placedDefaults: { R1, NT1, NT2, NT3, NT4 },
        schBomCsv,
        importOkB,
        embedFillLinesBefore,
        drcWithEmbeddedEmpty,
        padInfo,
        rulesBeforeSetDoc,
        patchedCount,
        rulesAfterSetDoc,
        drcAfterPatchAndPour,
        pcbBomCsv,
        cplMeta, cplB64,
        gerberMeta, gerberB64,
      };
      `,
      {
        tag: report.step1.tag,
        devAB64: report.step1.devAB64,
        devBB64: report.step1.devBB64,
        devAUuid: report.step1.devA.uuid,
        devBUuid: report.step1.devB.uuid,
      },
      120000
    );

    if (report.step2.cplB64) {
      fs.writeFileSync(path.join(SPIKE_DIR, "s0_2_cpl.bin"), Buffer.from(report.step2.cplB64, "base64"));
    }
    if (report.step2.gerberB64) {
      fs.writeFileSync(path.join(SPIKE_DIR, "s0_2_gerber.zip"), Buffer.from(report.step2.gerberB64, "base64"));
    }
  }

  // Write clean JSON without giant base64 blobs
  const cleanReport = {
    step1: { ...report.step1, devAB64: undefined, devBB64: undefined },
    step2: report.step2 ? { ...report.step2, cplB64: undefined, gerberB64: undefined } : null,
  };
  fs.writeFileSync(OUT_JSON, JSON.stringify(cleanReport, null, 2) + "\n", "utf8");
  console.log("[S0-2] Saved:", OUT_JSON);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-2] Closed isolated CLI session.");
}
