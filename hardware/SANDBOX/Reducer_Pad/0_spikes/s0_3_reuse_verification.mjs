#!/usr/bin/env node
/**
 * Phase 0 Spike S0-3:
 * Test importing our Python-built adx_reducer_spike.elibz into a brand-new EasyEDA Pro project,
 * then step-by-step verify:
 *  - Step 1: extractLibInfo() + importLibrary("project", file) (short 30s timeout!)
 *  - Step 2: Place SYNC & EMBED devices on SCH (testing default Add into BOM = false & Designator = NT?)
 *  - Step 3: Import into PCB, place at Top 0/90 deg & Bottom 180 deg, add GND pours & NetClasses & Region Rule
 *  - Step 4: Inspect embedded FP fill vs external sync isBridgingCopper FILL, DRC, Region Rule preservation
 *  - Step 5: Export BOM, CPL (Pick & Place), Gerber ZIP & SCH/PCB PNGs!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const ELIBZ_PATH = path.join(SPIKE_DIR, "adx_reducer_spike.elibz");
const OUT_JSON = path.join(SPIKE_DIR, "s0_3_reuse_verification.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 45000) {
  console.log(`[S0-3] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_3_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-3] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const elibzB64 = fs.readFileSync(ELIBZ_PATH).toString("base64");
const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-3] Opened isolated CLI session:", session);
await sleepMs(2500);

const report = {};
try {
  // Step 1: Create fresh project + extractLibInfo + importLibrary
  report.step1 = mcpInvoke(
    session,
    "Step 1: Create Project & importLibrary(.elibz)",
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function b64ToFile(b64, name) {
      const bin = atob(b64);
      const arr = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return new File([arr], name, { type: "application/octet-stream" });
    }
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_Import_" + tag,
      "sandbox-reducerpad-import-" + tag,
      undefined, undefined,
      "Phase 0 Spike S0-3: .elibz Import & Lifecycle Proof",
      undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const fileObj = b64ToFile(INPUT.elibzB64, "adx_reducer_spike.elibz");
    const extracted = await eda.sys_FileManager.extractLibInfo(fileObj).catch(e => ({ err: JSON.stringify(e) }));
    const impRes = await eda.sys_FileManager.importLibrary(projUuid, fileObj).catch(e => ({ err: JSON.stringify(e) }));
    await sleep(2000);
    const syncUuidExpected = extracted?.devices?.[0]?.uuid;
    const embedUuidExpected = extracted?.devices?.[1]?.uuid;
    const symUuidExpected = extracted?.symbols?.[0]?.uuid;
    const fpUuidExpected = extracted?.footprints?.[0]?.uuid;

    const getSync = syncUuidExpected ? await eda.lib_Device.get(syncUuidExpected, projUuid).catch(e => ({ err: JSON.stringify(e) })) : null;
    const getSym = symUuidExpected ? await eda.lib_Symbol.get(symUuidExpected, projUuid).catch(e => ({ err: JSON.stringify(e) })) : null;
    const getFp = fpUuidExpected ? await eda.lib_Footprint.get(fpUuidExpected, projUuid).catch(e => ({ err: JSON.stringify(e) })) : null;
    const foundSync = await eda.lib_Device.search("ADX_RED_150_020_SYNC", "project", undefined, undefined, 5).catch(e => ({ err: JSON.stringify(e) }));
    const foundEmbed = await eda.lib_Device.search("ADX_RED_150_020_EMBED", "project", undefined, undefined, 5).catch(e => ({ err: JSON.stringify(e) }));
    const allProjDevs = await eda.lib_Device.search("", "project", undefined, undefined, 20).catch(e => ({ err: JSON.stringify(e) }));
    const allProjDevsByUuid = await eda.lib_Device.search("", projUuid, undefined, undefined, 20).catch(e => ({ err: JSON.stringify(e) }));

    return {
      tag, projUuid, extracted, impRes, getSync, getSym, getFp,
      foundSync, foundEmbed, allProjDevs, allProjDevsByUuid,
      syncUuidExpected, embedUuidExpected,
    };
    `,
    { elibzB64 },
    45000
  );
  fs.writeFileSync(OUT_JSON, JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log("Step 1 impRes:", report.step1.impRes);
  console.log("Step 1 getSync:", report.step1.getSync);
  console.log("Step 1 allProjDevs count:", Array.isArray(report.step1.allProjDevs) ? report.step1.allProjDevs.length : report.step1.allProjDevs);
  console.log("Step 1 allProjDevsByUuid count:", Array.isArray(report.step1.allProjDevsByUuid) ? report.step1.allProjDevsByUuid.length : report.step1.allProjDevsByUuid);
  console.log("Step 1 foundSync:", JSON.stringify(report.step1.foundSync));

  // Step 2: Place on SCH & Import to PCB
  const syncDevUuid = (Array.isArray(report.step1.foundSync) && report.step1.foundSync[0]?.uuid)
    || report.step1.getSync?.uuid
    || (Array.isArray(report.step1.allProjDevs) && report.step1.allProjDevs.find(d => /SYNC/i.test(d.name || d.title))?.uuid)
    || (Array.isArray(report.step1.allProjDevsByUuid) && report.step1.allProjDevsByUuid.find(d => /SYNC/i.test(d.name || d.title))?.uuid);
  const embedDevUuid = (Array.isArray(report.step1.foundEmbed) && report.step1.foundEmbed[0]?.uuid)
    || (Array.isArray(report.step1.allProjDevs) && report.step1.allProjDevs.find(d => /EMBED/i.test(d.name || d.title))?.uuid)
    || (Array.isArray(report.step1.allProjDevsByUuid) && report.step1.allProjDevsByUuid.find(d => /EMBED/i.test(d.name || d.title))?.uuid)
    || report.step1.embedUuidExpected;
  if (!syncDevUuid) throw new Error("Imported SYNC device not found in project library!");
  const syncDev = { uuid: syncDevUuid };
  const embedDev = { uuid: embedDevUuid };

  report.step2 = mcpInvoke(
    session,
    "Step 2: Place Imported Devices on SCH, Export SCH BOM & PNG, Import to PCB",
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

    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const resList = await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2);
    const realRes = resList[0];

    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(1500);

    const place = async (devObj, x, y, ref, bomArg, pcbArg) => {
      const c = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, 0, false, bomArg, pcbArg);
      const pid = c.getState_PrimitiveId();
      const def = {
        des: c.getState_Designator?.(),
        bom: c.getState_AddIntoBom?.(),
        pcb: c.getState_AddIntoPcb?.(),
      };
      await eda.sch_PrimitiveComponent.modify(pid, { designator: ref });
      const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const pinMap = {};
      for (const p of pins) pinMap[String(p.getState_PinNumber?.())] = { x: p.getState_X?.(), y: p.getState_Y?.() };
      return { pid, def, pins: pinMap };
    };

    const syncRef = { libraryUuid: "project", uuid: INPUT.syncUuid };
    const embedRef = { libraryUuid: "project", uuid: INPUT.embedUuid };
    const rRef = { libraryType: "3", libraryUuid: realRes.libraryUuid, uuid: realRes.uuid };

    // Place 2 real resistors (R1, R2) + 3 SYNC Reducer Pads (NT1 Top 0°, NT2 Top 90°, NT3 Bottom 180°) + 1 EMBED (NT4)
    const R1  = await place(rRef, 260, 500, "R1", true, true);
    const R2  = await place(rRef, 260, 420, "R2", true, true);
    const NT1 = await place(syncRef, 420, 520, "NT1", undefined, undefined);
    const NT2 = await place(syncRef, 420, 460, "NT2", undefined, undefined);
    const NT3 = await place(syncRef, 420, 400, "NT3", undefined, undefined);
    const NT4 = await place(embedRef, 420, 320, "NT4", undefined, undefined);

    const w = async (x1, y1, x2, y2, net) => eda.sch_PrimitiveWire.create([[x1, y1, x2, y2]], net);
    await w(R1.pins["1"].x, R1.pins["1"].y, R1.pins["1"].x - 30, R1.pins["1"].y, "NET_W1");
    await w(R1.pins["2"].x, R1.pins["2"].y, R1.pins["2"].x + 30, R1.pins["2"].y, "GND");
    await w(R2.pins["1"].x, R2.pins["1"].y, R2.pins["1"].x - 30, R2.pins["1"].y, "NET_T1");
    await w(R2.pins["2"].x, R2.pins["2"].y, R2.pins["2"].x + 30, R2.pins["2"].y, "GND");

    for (const [nt, wn, tn] of [[NT1,"NET_W1","NET_T1"], [NT2,"NET_W1","NET_T2"], [NT3,"NET_W1","NET_T3"], [NT4,"NET_W2","NET_T4"]]) {
      await w(nt.pins["1"].x, nt.pins["1"].y, nt.pins["1"].x - 30, nt.pins["1"].y, wn);
      await w(nt.pins["2"].x, nt.pins["2"].y, nt.pins["2"].x + 30, nt.pins["2"].y, tn);
    }

    await eda.sch_Document.save();
    await sleep(2000);
    const schPngB64 = await toB64(await eda.sch_ManufactureData.getPngFile("s0_3_sch", { width: 1600 }));
    const schBomCsv = await readText(await eda.sch_ManufactureData.getBomFile("s0_3_sch_bom", "csv"));
    const schDrc = await eda.sch_Drc.check(true, false, true);

    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(2000);
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Outline 40 x 25 mm
    const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2575, 1000, 2575, 1984, 1000, 1984, 1000, 1000]);
    await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

    const layout = {
      R1:  { layer: 1, x: 1180, y: 1650, rotation: 0 },
      R2:  { layer: 1, x: 1180, y: 1450, rotation: 0 },
      NT1: { layer: 1, x: 1520, y: 1650, rotation: 0 },
      NT2: { layer: 1, x: 1520, y: 1400, rotation: 90 },
      NT3: { layer: 2, x: 1520, y: 1180, rotation: 180 },
      NT4: { layer: 1, x: 2150, y: 1500, rotation: 0 },
    };
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      if (layout[ref]) await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), layout[ref]);
    }
    await sleep(1000);
    await eda.pcb_Document.save();
    await sleep(1000);

    const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
    const embedFillLines = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"FILL"'));
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };
    const drcBeforeSync = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

    return {
      placed: { R1, R2, NT1, NT2, NT3, NT4 },
      schBomCsv, schDrc, schPngB64, importOk, embedFillLines, drcBeforeSync,
    };
    `,
    { syncUuid: syncDev.uuid, embedUuid: embedDev?.uuid || syncDev.uuid },
    60000
  );

  if (report.step2.schPngB64) {
    fs.writeFileSync(path.join(SPIKE_DIR, "s0_3_sch.png"), Buffer.from(report.step2.schPngB64, "base64"));
  }
  console.log("Step 2 NT1 defaults:", report.step2.placed.NT1.def);
  console.log("Step 2 embedFillLines count:", report.step2.embedFillLines.length);
  console.log("Step 2 drcBeforeSync:", report.step2.drcBeforeSync);

  // Step 3: NetClass + Region Rule + Bridge Copper Sync (Top 0/90 + Bottom 180) + Top/Bottom GND Pours + BOM/CPL/Gerber!
  report.step3 = mcpInvoke(
    session,
    "Step 3: Sync Bridges (Top+Bottom) + Pours + RegionRule Side-Effect + BOM/CPL/Gerber",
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
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };

    // Delete NT4 (embed test) after observing it in Step 2 so we verify clean DRC=0 on NT1/NT2/NT3!
    // Wait: first try patching NT4's embedded FILL too? Let's keep NT4 and see if we can patch its FILL or if it's inside component!
    const padInfo = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      padInfo[ref] = {
        id: c.getState_PrimitiveId(),
        layer: c.getState_Layer?.(),
        x: c.getState_X?.(), y: c.getState_Y?.(), rot: c.getState_Rotation?.(),
        pads: (ps || []).map(p => ({
          num: String(p.getState_PadNumber?.()),
          net: String(p.getState_Net?.() || ""),
          layer: p.getState_Layer?.(),
          x: p.getState_X?.(), y: p.getState_Y?.(),
          pad: p.getState_Pad?.(),
        }))
      };
    }

    // Configure NetClasses + Safe Spacing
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

    // Connect R1.1 <-> NT1.1 (1.50mm), NT1.2 <-> R2.1 (0.20mm), NT2.1 <-> NT1.1 (1.50mm), and a via from NET_W1 to Bottom NT3.1 (1.50mm)
    const MM = 39.3701;
    const pOf = (ref, n) => padInfo[ref].pads.find(p => p.num === n);
    const r1_1 = pOf("R1","1"), r2_1 = pOf("R2","1");
    const nt1_1 = pOf("NT1","1"), nt1_2 = pOf("NT1","2");
    const nt2_1 = pOf("NT2","1");
    const nt3_1 = pOf("NT3","1");

    await eda.pcb_PrimitiveLine.create("NET_W1", 1, r1_1.x, r1_1.y, nt1_1.x, nt1_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, nt1_1.x, nt1_1.y, nt2_1.x, nt2_1.y, 1.50 * MM);
    // Via to Bottom Layer for NT3.1
    await eda.pcb_PrimitiveVia.create("NET_W1", nt3_1.x, nt3_1.y + 100, 0.30 * MM, 0.60 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, nt2_1.x, nt2_1.y, nt3_1.x, nt3_1.y + 100, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, nt3_1.x, nt3_1.y + 100, nt3_1.x, nt3_1.y, 1.50 * MM);
    // Thin branch NT1.2 -> R2.1
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, nt1_2.x, nt1_2.y, nt1_2.x, 1540, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, nt1_2.x, 1540, r2_1.x, 1540, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, r2_1.x, 1540, r2_1.x, r2_1.y, 0.20 * MM);

    // Create trapezoid bridge copper FILLs for NT1 (Top 0°), NT2 (Top 90°), NT3 (Bottom 180°)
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
      const p1 = pOf(ref, "1"), p2 = pOf(ref, "2");
      const poly = eda.pcb_MathPolygon.createPolygon(makeTrapezoidPoly(p1, p2, 59.055, 7.874));
      const f = await eda.pcb_PrimitiveFill.create(info.layer, poly, p1.net, 0, 1, false);
      createdFills.push({ ref, id: f.getState_PrimitiveId(), nets: [p1.net, p2.net], layer: info.layer });
    }

    // Add Top & Bottom GND pours covering all Reducer Pads!
    const gndPoly = eda.pcb_MathPolygon.createPolygon([1050, 1050, "L", 1900, 1050, 1900, 1900, 1050, 1900, 1050, 1050]);
    await eda.pcb_PrimitivePour.create("GND", 1, gndPoly);
    await eda.pcb_PrimitivePour.create("GND", 2, gndPoly);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await eda.pcb_Document.save();
    await sleep(1000);

    // Patch isBridgingCopper=true & networkList for NT1..NT3 AND also try patching NT4's embedded FILL if found!
    const idToNets = Object.fromEntries(createdFills.map(x => [x.id, x.nets]));
    const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
    let patchedExternal = 0, patchedEmbedded = 0;
    const nt4CompId = padInfo.NT4.id;
    const patchedSrc = rawBefore.split(/\\r?\\n/).map(line => {
      if (line.startsWith('{"type":"FILL"')) {
        const parts = line.split("||");
        if (parts.length === 2) {
          const head = JSON.parse(parts[0]);
          const body = JSON.parse(parts[1].replace(/\\|$/, ""));
          if (idToNets[head.id]) {
            body.isBridgingCopper = true;
            body.networkList = idToNets[head.id];
            body.netName = "";
            body.preNet = "";
            patchedExternal++;
            return parts[0] + "||" + JSON.stringify(body) + "|";
          } else if (body.groupId === nt4CompId || String(body.parentId || "") === String(nt4CompId)) {
            body.isBridgingCopper = true;
            body.networkList = ["NET_W2", "NET_T4"];
            body.netName = "";
            body.preNet = "";
            patchedEmbedded++;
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

    const drcAfterPatch = summarizeDrc(await eda.pcb_Drc.check(true, false, true));
    const netRulesAfter = await eda.pcb_Drc.getNetRules();
    const cfgAfter = await eda.pcb_Drc.getCurrentRuleConfiguration();

    // Negative control: 0.20mm stub on NET_W1 -> must trigger TRK_WIDE!
    const badStub = await eda.pcb_PrimitiveLine.create("NET_W1", 1, r1_1.x, r1_1.y, r1_1.x, r1_1.y + 100, 0.20 * MM);
    await sleep(400);
    const negDrc = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.rule === "TRK_WIDE");
    await eda.pcb_PrimitiveLine.delete(badStub.getState_PrimitiveId());
    await eda.pcb_Document.save();

    // Export BOM, CPL, Gerber
    const pcbBomCsv = await readText(await eda.pcb_ManufactureData.getBomFile("s0_3_pcb_bom", "csv")).catch(e => "ERR:"+e?.message);
    const cplBlob = await eda.pcb_ManufactureData.getPickAndPlaceFile("s0_3_cpl").catch(e => ({ err: String(e?.message || e) }));
    const cplB64 = (cplBlob && !cplBlob.err) ? await toB64(cplBlob) : null;
    const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("s0_3_gerber").catch(e => ({ err: String(e?.message || e) }));
    const gerberB64 = (gerberBlob && !gerberBlob.err) ? await toB64(gerberBlob) : null;

    return {
      padInfo,
      createdFills,
      patchedExternal,
      patchedEmbedded,
      drcAfterPatch,
      negDrc,
      rulesPreserved: {
        hasTrkWide: Boolean(cfgAfter.config.Physics.Track["TRK_WIDE"]),
        wideClass: netRulesAfter.find(x => x.name === "WIDE_CLS") || null,
      },
      pcbBomCsv,
      cplMeta: cplBlob && !cplBlob.err ? { name: cplBlob.name, size: cplBlob.size } : cplBlob,
      cplB64,
      gerberMeta: gerberBlob && !gerberBlob.err ? { name: gerberBlob.name, size: gerberBlob.size } : gerberBlob,
      gerberB64,
    };
    `,
    {},
    90000
  );

  if (report.step3.cplB64) {
    fs.writeFileSync(path.join(SPIKE_DIR, "s0_3_cpl.bin"), Buffer.from(report.step3.cplB64, "base64"));
  }
  if (report.step3.gerberB64) {
    fs.writeFileSync(path.join(SPIKE_DIR, "s0_3_gerber.zip"), Buffer.from(report.step3.gerberB64, "base64"));
  }

  const cleanReport = {
    step1: report.step1,
    step2: { ...report.step2, schPngB64: undefined },
    step3: { ...report.step3, cplB64: undefined, gerberB64: undefined },
  };
  fs.writeFileSync(OUT_JSON, JSON.stringify(cleanReport, null, 2) + "\n", "utf8");
  console.log("[S0-3] Saved:", OUT_JSON);
  console.log("patchedExternal:", report.step3.patchedExternal, "patchedEmbedded:", report.step3.patchedEmbedded);
  console.log("drcAfterPatch:", report.step3.drcAfterPatch);
  console.log("negDrc:", report.step3.negDrc);
  console.log("rulesPreserved:", report.step3.rulesPreserved);
  console.log("pcbBomCsv:\n" + report.step3.pcbBomCsv);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-3] Closed isolated CLI session.");
}
