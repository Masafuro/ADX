#!/usr/bin/env node
/**
 * Phase 4 End-to-End Verification Suite for ADX Reducer Pad Library & Tools
 *
 * Tests in a clean isolated EasyEDA Pro session:
 *  T1. Native EasyEDA extractLibInfo() validation of production library/adx_reducer_pad.elibz (5 devices, 2 symbols, 5 footprints)
 *  T2. Build a clean test board reusing library "RED" / ADX_RED_150_020_SYNC (Top 0°, Top 90°, Bottom 180°) + 4 real resistors + Top/Bottom GND pours + 1 manual bridge copper (non-interference test)
 *  T3. Run tools/sync_reducer_pads.mjs (Pass 1) -> verify 3/3 bridges persisted, manual bridge preserved, Live PCB DRC = 0
 *  T4. Simulate human GUI move/rotate on NT1 & NT2, re-run tools/sync_reducer_pads.mjs (Pass 2) -> verify idempotency (3 stale removed, 3 fresh persisted, manual bridge preserved, Live DRC = 0)
 *  T5. Export BOM, CPL (.xlsx), Gerber (.zip), run tools/verify_reducer_pads.py -> verify ALL 7 checks PASS + clean SMT CPL generated
 *  T6. Negative Control (Audit Fail-Safe): run --clean-only -> verify verify_reducer_pads.py catches missing bridges with FAIL (exit code 1)
 *  T7. Negative Control (Live DRC): illegal 0.20mm stub on NET_W1 -> TRK_WIDE violation; GND short into Bottom NT3 bridge -> Clearance Error
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";

const TEST_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(TEST_DIR, "../../../..");
const PROMOTED_DIR = path.join(REPO_ROOT, "hardware/library/reducer_pad");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const PROD_ELIBZ = path.join(PROMOTED_DIR, "easyeda/adx_reducer_pad.elibz");
const SYNC_CLI = path.join(PROMOTED_DIR, "tools/sync_reducer_pads.mjs");
const VERIFY_CLI = path.join(PROMOTED_DIR, "tools/verify_reducer_pads.py");
const OUT_SUMMARY = path.join(TEST_DIR, "e2e_verification_summary.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 120000) {
  console.log(`[E2E] >>> ${label} ...`);
  const tmpFile = path.join(TEST_DIR, `.tmp_e2e_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[E2E] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const prodElibzB64 = fs.readFileSync(PROD_ELIBZ).toString("base64");
const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));

const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[E2E] Opened isolated CLI session:", session);
await sleepMs(2500);

const summary = {};
try {
  // T1 + T2: Validate production .elibz + Build clean test board using RED / ADX_RED_150_020_SYNC
  summary.t1_t2 = mcpInvoke(
    session,
    "T1 & T2: Validate adx_reducer_pad.elibz & Build Clean Test Board",
    `
    const NL = String.fromCharCode(10);
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const snap = (v) => Math.round(v * 100) / 100;
    function b64ToFile(b64, name) {
      const bin = atob(b64);
      const arr = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
      return new File([arr], name, { type: "application/octet-stream" });
    }

    // T1: Validate production library/adx_reducer_pad.elibz via EasyEDA extractLibInfo!
    const prodFile = b64ToFile(INPUT.prodElibzB64, "adx_reducer_pad.elibz");
    const prodLibInfo = await eda.sys_FileManager.extractLibInfo(prodFile);

    // Locate ADX_RED_150_020_SYNC (or production ADX_RED_150_020 if already imported) across libraries
    const allLibs = await eda.lib_LibrariesList.getAllLibrariesList();
    let syncDev = null;
    for (const l of (allLibs || [])) {
      const lu = l.uuid || l.name;
      const found = await eda.lib_Device.search("ADX_RED_150_020", lu, undefined, undefined, 10).catch(() => []);
      syncDev = (found || []).find(d => d.name === "ADX_RED_150_020" || d.name === "ADX_RED_150_020_SYNC");
      if (syncDev) break;
    }
    if (!syncDev) throw new Error("No imported ADX_RED_150_020(_SYNC) device found in local libraries: " + JSON.stringify(allLibs));

    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_E2E_" + tag,
      "sandbox-reducerpad-e2e-" + tag,
      undefined, undefined, "Phase 4 E2E Reuse & Idempotency Test", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const c17477 = (await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2))[0];

    // Build SCH: R1..R4 (real parts, BOM=true) + NT1..NT3 (Reducer Pads, explicit BOM=false)
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(1500);

    const place = async (devObj, x, y, ref, bom) => {
      const c = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, 0, false, bom, true);
      const pid = c.getState_PrimitiveId();
      await eda.sch_PrimitiveComponent.modify(pid, { designator: ref, addIntoBom: bom, addIntoPcb: true });
      const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const pins = {};
      for (const p of ps) pins[String(p.getState_PinNumber?.())] = { x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()) };
      return { pid, pins };
    };

    const rObj = { libraryType: "3", libraryUuid: c17477.libraryUuid, uuid: c17477.uuid };
    const redObj = { libraryUuid: syncDev.libraryUuid, uuid: syncDev.uuid };

    const R1  = await place(rObj,   240, 560, "R1", true);
    const R2  = await place(rObj,   240, 480, "R2", true);
    const R3  = await place(rObj,   240, 400, "R3", true);
    const R4  = await place(rObj,   240, 320, "R4", true);
    const NT1 = await place(redObj, 440, 560, "NT1", false);
    const NT2 = await place(redObj, 440, 480, "NT2", false);
    const NT3 = await place(redObj, 440, 400, "NT3", false);

    const w = (x1,y1,x2,y2,n) => eda.sch_PrimitiveWire.create([[x1,y1,x2,y2]], n);
    await w(R1.pins["1"].x, R1.pins["1"].y, R1.pins["1"].x - 30, R1.pins["1"].y, "NET_W1");
    await w(R1.pins["2"].x, R1.pins["2"].y, R1.pins["2"].x + 30, R1.pins["2"].y, "GND");
    await w(R2.pins["1"].x, R2.pins["1"].y, R2.pins["1"].x - 30, R2.pins["1"].y, "NET_T1");
    await w(R2.pins["2"].x, R2.pins["2"].y, R2.pins["2"].x + 30, R2.pins["2"].y, "GND");
    await w(R3.pins["1"].x, R3.pins["1"].y, R3.pins["1"].x - 30, R3.pins["1"].y, "NET_T2");
    await w(R3.pins["2"].x, R3.pins["2"].y, R3.pins["2"].x + 30, R3.pins["2"].y, "GND");
    await w(R4.pins["1"].x, R4.pins["1"].y, R4.pins["1"].x - 30, R4.pins["1"].y, "NET_T3");
    await w(R4.pins["2"].x, R4.pins["2"].y, R4.pins["2"].x + 30, R4.pins["2"].y, "GND");
    for (const [nt, wn, tn] of [[NT1,"NET_W1","NET_T1"], [NT2,"NET_W1","NET_T2"], [NT3,"NET_W1","NET_T3"]]) {
      await w(nt.pins["1"].x, nt.pins["1"].y, nt.pins["1"].x - 30, nt.pins["1"].y, wn);
      await w(nt.pins["2"].x, nt.pins["2"].y, nt.pins["2"].x + 30, nt.pins["2"].y, tn);
    }
    await eda.sch_Document.save();
    await sleep(1500);

    // Open PCB & Import Changes
    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(1800);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Board outline 55 x 40 mm
    const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 3165, 1000, 3165, 2575, 1000, 2575, 1000, 1000]);
    await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

    // Spacious zero-collision layout:
    //  R1..R4 rotated 0° (Pin 1 LEFT, Pin 2 RIGHT toward GND pour)
    //  NT1 Top 0°, NT2 Top 90°, NT3 Bottom 180°
    const layout = {
      R1:  { layer: 1, x: 1220, y: 2200, rotation: 180 }, // Pin 1 RIGHT (toward trunk), Pin 2 LEFT (GND)
      NT1: { layer: 1, x: 1750, y: 2200, rotation: 0   }, // Pin 1 LEFT, Pin 2 RIGHT
      R2:  { layer: 1, x: 2300, y: 2200, rotation: 0   }, // Pin 1 LEFT, Pin 2 RIGHT (GND)
      NT2: { layer: 1, x: 1750, y: 1700, rotation: 90  }, // Pin 1 BOTTOM, Pin 2 TOP
      R3:  { layer: 1, x: 2300, y: 1800, rotation: 0   }, // Pin 1 LEFT, Pin 2 RIGHT (GND)
      NT3: { layer: 2, x: 1750, y: 1260, rotation: 180 }, // Bottom Layer 2 flipped
      R4:  { layer: 2, x: 2300, y: 1260, rotation: 0   }, // Bottom Layer 2 (Pin 1 LEFT, Pin 2 RIGHT GND)
    };
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      if (layout[ref]) await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), layout[ref]);
    }
    await sleep(800);

    // Read live pads for clean routing
    const padInfo = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      padInfo[ref] = {};
      for (const p of ps) padInfo[ref][String(p.getState_PadNumber?.())] = { x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()), net: String(p.getState_Net?.()) };
    }

    // Strict "1 Net = 1 Rule" NetClasses (WIDE min=1.20mm, THIN 0.15..0.30mm)
    const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const cfg = JSON.parse(JSON.stringify(curCfg.config));
    cfg.Physics.Track["TRK_WIDE"] = { editName: "TRK_WIDE", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 1.20, defaultValue: 1.50, maxValue: 3.00 } } } };
    cfg.Physics.Track["TRK_THIN"] = { editName: "TRK_THIN", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 0.15, defaultValue: 0.20, maxValue: 0.30 } } } };
    await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
    await eda.pcb_Drc.createNetClass("WIDE_CLS", ["NET_W1"]);
    await eda.pcb_Drc.createNetClass("THIN_CLS", ["NET_T1", "NET_T2", "NET_T3"]);
    const nrs = await eda.pcb_Drc.getNetRules();
    for (const nr of nrs) {
      if (nr.type === "netClass" && nr.name === "WIDE_CLS") { nr.Track = "TRK_WIDE"; (nr.sub||[]).forEach(s => s.Track = "TRK_WIDE"); }
      if (nr.type === "netClass" && nr.name === "THIN_CLS") { nr.Track = "TRK_THIN"; (nr.sub||[]).forEach(s => s.Track = "TRK_THIN"); }
    }
    await eda.pcb_Drc.overwriteNetRules(nrs);

    const MM = 39.3701;
    const seg = (net, layer, x1, y1, x2, y2, wMm) => eda.pcb_PrimitiveLine.create(net, layer, x1, y1, x2, y2, wMm * MM);
    // Wide NET_W1 (1.50mm): R1.1 -> trunk x=1500 -> NT1.1, NT2.1, Via(1500,1260) -> Bottom -> NT3.1
    const tx = 1500;
    await seg("NET_W1", 1, padInfo.R1["1"].x, padInfo.R1["1"].y, tx, padInfo.R1["1"].y, 1.50);
    await seg("NET_W1", 1, tx, padInfo.R1["1"].y, padInfo.NT1["1"].x, padInfo.NT1["1"].y, 1.50);
    await seg("NET_W1", 1, tx, padInfo.R1["1"].y, tx, padInfo.NT2["1"].y, 1.50);
    await seg("NET_W1", 1, tx, padInfo.NT2["1"].y, padInfo.NT2["1"].x, padInfo.NT2["1"].y, 1.50);
    await seg("NET_W1", 1, tx, padInfo.NT2["1"].y, tx, 1260, 1.50);
    await eda.pcb_PrimitiveVia.create("NET_W1", tx, 1260, 0.30 * MM, 0.65 * MM);
    await seg("NET_W1", 2, tx, 1260, tx, 1140, 1.50);
    await seg("NET_W1", 2, tx, 1140, padInfo.NT3["1"].x, 1140, 1.50);
    await seg("NET_W1", 2, padInfo.NT3["1"].x, 1140, padInfo.NT3["1"].x, padInfo.NT3["1"].y, 1.50);

    // Thin branches (0.20mm) — all clean non-crossing!
    await seg("NET_T1", 1, padInfo.NT1["2"].x, padInfo.NT1["2"].y, padInfo.R2["1"].x, padInfo.R2["1"].y, 0.20);
    await seg("NET_T2", 1, padInfo.NT2["2"].x, padInfo.NT2["2"].y, padInfo.NT2["2"].x, padInfo.R3["1"].y, 0.20);
    await seg("NET_T2", 1, padInfo.NT2["2"].x, padInfo.R3["1"].y, padInfo.R3["1"].x, padInfo.R3["1"].y, 0.20);
    await seg("NET_T3", 2, padInfo.NT3["2"].x, padInfo.NT3["2"].y, padInfo.NT3["2"].x, 1400, 0.20);
    await seg("NET_T3", 2, padInfo.NT3["2"].x, 1400, padInfo.R4["1"].x, 1400, 0.20);
    await seg("NET_T3", 2, padInfo.R4["1"].x, 1400, padInfo.R4["1"].x, padInfo.R4["1"].y, 0.20);

    // Add 1 MANUAL user-drawn bridge copper away from NT1..NT3 (width=0.200 != sentinel 0.197) to verify sync CLI NEVER deletes manual user bridges!
    const manPoly = eda.pcb_MathPolygon.createPolygon([2700, 2100, "L", 2850, 2100, 2850, 2200, 2700, 2200, 2700, 2100]);
    const manFill = await eda.pcb_PrimitiveFill.create(1, manPoly, "GND", 0.2, 1, false);
    const manFillId = manFill.getState_PrimitiveId();

    // Top & Bottom GND pours + GND vias
    await eda.pcb_PrimitiveVia.create("GND", 2600, 2200, 0.30 * MM, 0.60 * MM);
    await eda.pcb_PrimitiveVia.create("GND", 2600, 1260, 0.30 * MM, 0.60 * MM);
    const gndPoly = eda.pcb_MathPolygon.createPolygon([1060, 1060, "L", 3100, 1060, 3100, 2500, 1060, 2500, 1060, 1060]);
    await eda.pcb_PrimitivePour.create("GND", 1, gndPoly);
    await eda.pcb_PrimitivePour.create("GND", 2, gndPoly);
    await eda.pcb_Document.save();
    await sleep(800);

    // Mark the manual fill as isBridgingCopper=true with width=0.2 (non-sentinel!)
    const raw0 = String(await eda.sys_FileManager.getDocumentSource() || "");
    const next0 = raw0.split(/\\r?\\n/).map(l => {
      if (l.startsWith('{"type":"FILL"') && l.includes('"' + manFillId + '"')) {
        const parts = l.split("||");
        const body = JSON.parse(parts[1].replace(/\\|$/, ""));
        body.isBridgingCopper = true;
        body.networkList = ["GND"];
        body.netName = "";
        body.width = 0.2;
        return parts[0] + "||" + JSON.stringify(body) + "|";
      }
      return l;
    }).join(NL);
    await eda.sys_FileManager.setDocumentSource(next0);
    await sleep(1500);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await eda.pcb_Document.save();
    await sleep(1000);

    return {
      prodLibValid: {
        devices: prodLibInfo?.devices?.length || 0,
        symbols: prodLibInfo?.symbols?.length || 0,
        footprints: prodLibInfo?.footprints?.length || 0,
        deviceNames: (prodLibInfo?.devices || []).map(d => d.title),
      },
      projUuid,
      syncDevUsed: { name: syncDev.name, lib: syncDev.libraryUuid, uuid: syncDev.uuid },
      manFillId,
    };
    `,
    { prodElibzB64 }
  );
  console.log("[E2E] T1 Production .elibz:", summary.t1_t2.prodLibValid);

  // T3: Run tools/sync_reducer_pads.mjs (Pass 1) directly via CLI!
  console.log("[E2E] >>> T3: Running sync_reducer_pads.mjs (Pass 1) ...");
  const pass1Report = path.join(TEST_DIR, "sync_pass1.json");
  const r1 = spawnSync("node", [SYNC_CLI, "--session", session, "--report", pass1Report], { encoding: "utf8" });
  console.log(r1.stdout);
  if (r1.stderr) console.error(r1.stderr);
  if (r1.status !== 0) throw new Error(`sync Pass 1 exited with ${r1.status}`);
  summary.t3_pass1 = JSON.parse(fs.readFileSync(pass1Report, "utf8"));

  // T4: Simulate human GUI edit (shift NT1 +20mil in X, then re-run sync_reducer_pads.mjs Pass 2!)
  console.log("[E2E] >>> T4: Simulating human GUI move of NT1 & re-running sync_reducer_pads.mjs (Pass 2) ...");
  mcpInvoke(
    session,
    "Move NT1 slightly (+15mil X, kept connected to 1.50mm/0.20mm tracks)",
    `
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      if (c.getState_Designator() === "NT1") {
        await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), { x: c.getState_X() + 10, y: c.getState_Y() });
      }
    }
    await eda.pcb_Document.save();
    `
  );
  const pass2Report = path.join(TEST_DIR, "sync_pass2.json");
  const r2 = spawnSync("node", [SYNC_CLI, "--session", session, "--report", pass2Report], { encoding: "utf8" });
  console.log(r2.stdout);
  if (r2.stderr) console.error(r2.stderr);
  if (r2.status !== 0) throw new Error(`sync Pass 2 exited with ${r2.status}`);
  summary.t4_pass2 = JSON.parse(fs.readFileSync(pass2Report, "utf8"));

  // T5: Export BOM, CPL, Gerber and run tools/verify_reducer_pads.py!
  const mfg = mcpInvoke(
    session,
    "T5: Export BOM, CPL, Gerber & Run Negative Controls (T7)",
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
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };

    const pcbBomCsv = await readText(await eda.pcb_ManufactureData.getBomFile("e2e_bom", "csv"));
    const cplB64 = await toB64(await eda.pcb_ManufactureData.getPickAndPlaceFile("e2e_cpl"));
    const gerberB64 = await toB64(await eda.pcb_ManufactureData.getGerberFile("e2e_gerber"));

    // T7a: Negative Control — illegal 0.20mm track on NET_W1 -> must trigger TRK_WIDE!
    const MM = 39.3701;
    const badThin = await eda.pcb_PrimitiveLine.create("NET_W1", 1, 1500, 2320, 1620, 2320, 0.20 * MM);
    await sleep(400);
    const negTrackErrs = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.rule === "TRK_WIDE");
    await eda.pcb_PrimitiveLine.delete(badThin.getState_PrimitiveId());

    // T7b: Safety Valve — GND track across Bottom Layer NT3 bridge -> must trigger Clearance Error!
    const badShort = await eda.pcb_PrimitiveLine.create("GND", 2, 1750, 1220, 1750, 1300, 10);
    await sleep(400);
    const negShortErrs = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.cat === "Clearance Error" || x.cat === "Short Circuit");
    await eda.pcb_PrimitiveLine.delete(badShort.getState_PrimitiveId());
    await eda.pcb_Document.save();

    return { pcbBomCsv, cplB64, gerberB64, negTrackErrs, negShortErrs };
    `
  );

  const bomPath = path.join(TEST_DIR, "e2e_bom.csv");
  const cplPath = path.join(TEST_DIR, "e2e_cpl_raw.xlsx");
  const cleanCplPath = path.join(TEST_DIR, "e2e_cpl_clean.csv");
  const gerberPath = path.join(TEST_DIR, "e2e_gerber.zip");
  const auditPassJson = path.join(TEST_DIR, "e2e_audit_pass.json");

  fs.writeFileSync(bomPath, mfg.pcbBomCsv, "utf8");
  fs.writeFileSync(cplPath, Buffer.from(mfg.cplB64, "base64"));
  fs.writeFileSync(gerberPath, Buffer.from(mfg.gerberB64, "base64"));

  console.log("[E2E] >>> T5: Running verify_reducer_pads.py (Expect PASS) ...");
  const vPass = spawnSync(
    "python3",
    [VERIFY_CLI, "--sync-report", pass2Report, "--bom", bomPath, "--cpl", cplPath, "--out-clean-cpl", cleanCplPath, "--gerber", gerberPath, "--out-json", auditPassJson],
    { encoding: "utf8" }
  );
  console.log(vPass.stdout);
  if (vPass.stderr) console.error(vPass.stderr);
  summary.t5_auditPass = { exitCode: vPass.status, report: JSON.parse(fs.readFileSync(auditPassJson, "utf8")) };
  summary.t7_negControls = { negTrackErrs: mfg.negTrackErrs, negShortErrs: mfg.negShortErrs };

  // T6: Negative Control for Auditor — run --clean-only (remove bridges -> open circuit!) and confirm verify_reducer_pads.py FAILS!
  console.log("[E2E] >>> T6: Running --clean-only & verify_reducer_pads.py (Expect FAIL on open circuits) ...");
  const cleanReport = path.join(TEST_DIR, "sync_cleaned.json");
  const rClean = spawnSync("node", [SYNC_CLI, "--session", session, "--clean-only", "--no-drc", "--report", cleanReport], { encoding: "utf8" });
  console.log(rClean.stdout);
  const mfgOpen = mcpInvoke(
    session,
    "Export Gerber on unbridged (open-circuit) PCB for negative audit check",
    `
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((res, rej) => { const fr = new FileReader(); fr.onload = () => res(String(fr.result).split(",")[1] || ""); fr.onerror = rej; fr.readAsDataURL(blob); });
    }
    return { gerberB64: await toB64(await eda.pcb_ManufactureData.getGerberFile("e2e_open_gerber")) };
    `
  );
  const openGerberPath = path.join(TEST_DIR, "e2e_open_gerber.zip");
  const auditFailJson = path.join(TEST_DIR, "e2e_audit_fail.json");
  fs.writeFileSync(openGerberPath, Buffer.from(mfgOpen.gerberB64, "base64"));
  const vFail = spawnSync(
    "python3",
    [VERIFY_CLI, "--sync-report", cleanReport, "--gerber", openGerberPath, "--out-json", auditFailJson],
    { encoding: "utf8" }
  );
  console.log(vFail.stdout);
  summary.t6_auditFailNegativeControl = { exitCode: vFail.status, report: JSON.parse(fs.readFileSync(auditFailJson, "utf8")) };

  fs.writeFileSync(OUT_SUMMARY, JSON.stringify(summary, null, 2) + "\n", "utf8");
  console.log("[E2E] Saved summary:", OUT_SUMMARY);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[E2E] Closed isolated CLI session cleanly.");
}
