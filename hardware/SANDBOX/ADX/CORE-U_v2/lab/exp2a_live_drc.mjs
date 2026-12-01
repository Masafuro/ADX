#!/usr/bin/env node
/**
 * Lab Experiment 2A:
 * In an isolated throwaway project (Sandbox_Lab_ReducerPad_Exp):
 *  - Test 0: Does SCH Short-Symbol merge NET_S1 & NET_S2 into 1 net on PCB?
 *  - Test 1: Two distinct nets NET_WIDE (min=1.20mm, def=1.50mm) & NET_THIN (min=0.15mm, def=0.20mm)
 *            bridged by a 2-pin part (R1) + PCB copper fill/track -> inspect exact DRC errors.
 *  - Test 2: Inspect raw .epcb document source (FILL / PAD / RULE JSON lines) via sys_FileManager.getDocumentSource()
 *            to see how EasyEDA Pro stores Bridge Copper (桥接铜) & NetByNet rules!
 *  - Test 3: Also search EasyEDA library for "Solder", "Jumper", "Bridge", "Tie" footprints.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const LAB_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(LAB_DIR, "../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const DB_PATH = path.resolve(LAB_DIR, "../../CORE-U/parts_db/parts.sqlite");
const OUT_JSON = path.join(LAB_DIR, "exp2a_result.json");

// Fetch 0603 resistor UUID from parts.sqlite (never memorize UUIDs!)
const rInfo = JSON.parse(
  execFileSync(
    "python3",
    [
      "-c",
      `import sqlite3, json, sys
conn = sqlite3.connect(sys.argv[1])
conn.row_factory = sqlite3.Row
row = conn.execute("SELECT lcsc_id, mpn, easyeda_device_uuid, easyeda_library_uuid FROM parts WHERE lcsc_id='C25804'").fetchone()
print(json.dumps(dict(row)))`,
      DB_PATH,
    ],
    { encoding: "utf8" }
  )
);

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(LAB_DIR, `.tmp_exp2a_${Date.now()}.js`);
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
console.log("[LAB 2A] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { rDevUuid, rLibUuid } = INPUT;
    let step = "init";
    try {

    step = "createProject";
    // 1. Create fresh throwaway lab project
    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_Lab_ReducerPad_" + tag,
      "sandbox-lab-reducerpad-" + tag,
      undefined, undefined,
      "Throwaway lab experiment for Reducer Pad / Net-Tie / Bridge Copper",
      undefined,
      EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    step = "openSchPage";
    // 2. Build tiny schematic:
    //    - R1 (0603): Pin 1 = NET_WIDE, Pin 2 = NET_THIN (plus R2 on NET_WIDE, R3 on NET_THIN so both nets have >=2 pins)
    //    - Short Symbol (createShortCircuitFlag): Pin 1 = NET_S1, Pin 2 = NET_S2 (connected to R4/R5)
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    const pageUuid = pages[0].uuid;
    await eda.dmt_EditorControl.openDocument(pageUuid);
    await sleep(2000);

    step = "placeComps";
    const dev = { libraryType: "3", uuid: rDevUuid, libraryUuid: rLibUuid };
    const r1 = await eda.sch_PrimitiveComponent.create(dev, 300, 400, undefined, 0, false, true, true);
    const r2 = await eda.sch_PrimitiveComponent.create(dev, 200, 400, undefined, 0, false, true, true);
    const r3 = await eda.sch_PrimitiveComponent.create(dev, 400, 400, undefined, 0, false, true, true);
    const r4 = await eda.sch_PrimitiveComponent.create(dev, 200, 550, undefined, 0, false, true, true);
    const r5 = await eda.sch_PrimitiveComponent.create(dev, 400, 550, undefined, 0, false, true, true);
    let sh = null, shErr = null;
    try {
      sh = await eda.sch_PrimitiveComponent.createShortCircuitFlag(300, 550, 0, false);
    } catch (e) {
      shErr = String(e?.message || e);
      try {
        sh = await eda.sch_PrimitiveComponent.create(
          { libraryType: "3", uuid: "2638d1cf62784ae09402c03377e083d2", libraryUuid: "0819f05c4eef4c71ace90d822a990e87" },
          300, 550, undefined, 0, false, false, false
        );
      } catch (e2) {
        shErr += " | fallback: " + String(e2?.message || e2);
      }
    }
    await sleep(1000);

    step = "renameAndGetPins";
    await eda.sch_PrimitiveComponent.modify(r1.getState_PrimitiveId(), { designator: "R1" });
    await eda.sch_PrimitiveComponent.modify(r2.getState_PrimitiveId(), { designator: "R2" });
    await eda.sch_PrimitiveComponent.modify(r3.getState_PrimitiveId(), { designator: "R3" });
    await eda.sch_PrimitiveComponent.modify(r4.getState_PrimitiveId(), { designator: "R4" });
    await eda.sch_PrimitiveComponent.modify(r5.getState_PrimitiveId(), { designator: "R5" });

    const getPins = async (comp) => {
      const ps = await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(comp.getState_PrimitiveId());
      const out = {};
      for (const p of ps) out[String(p.getState_PinNumber())] = { x: p.getState_X(), y: p.getState_Y() };
      return out;
    };
    const p1 = await getPins(r1);
    const p2 = await getPins(r2);
    const p3 = await getPins(r3);
    const p4 = await getPins(r4);
    const p5 = await getPins(r5);
    const psh = sh ? await getPins(sh) : {};

    step = "wireSch";
    // Wire NET_WIDE: R2.2 -> R1.1; NET_THIN: R1.2 -> R3.1; GND: R2.1, R3.2, R4.1, R5.2
    await eda.sch_PrimitiveWire.create([[p2["2"].x, p2["2"].y, p1["1"].x, p1["1"].y]], "NET_WIDE");
    await eda.sch_PrimitiveWire.create([[p1["2"].x, p1["2"].y, p3["1"].x, p3["1"].y]], "NET_THIN");
    await eda.sch_PrimitiveWire.create([[p2["1"].x, p2["1"].y, p2["1"].x, 320, p3["2"].x, 320, p3["2"].x, p3["2"].y]], "GND");

    // Wire Short Symbol: R4.2 -> sh.1 (NET_S1), sh.2 -> R5.1 (NET_S2)
    if (psh["1"] && psh["2"]) {
      await eda.sch_PrimitiveWire.create([[p4["2"].x, p4["2"].y, psh["1"].x, psh["1"].y]], "NET_S1");
      await eda.sch_PrimitiveWire.create([[psh["2"].x, psh["2"].y, p5["1"].x, p5["1"].y]], "NET_S2");
    }
    await eda.sch_PrimitiveWire.create([[p4["1"].x, p4["1"].y, p4["1"].x, 620, p5["2"].x, 620, p5["2"].x, p5["2"].y]], "GND");

    await eda.sch_Document.save();
    await sleep(1500);

    step = "openPcbAndImport";
    // 3. Open PCB & importChanges
    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    const pcbUuid = pcbs[0].uuid;
    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(2500);
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(3500);

    step = "placePcb";
    const pcbNetsRaw = (await eda.pcb_Net.getAllNets()) || [];
    const pcbNets = pcbNetsRaw.map((n) => (typeof n === "string" ? n : (n?.name || String(n)))).sort();

    // Place R1..R5 cleanly inside a 1500x1000 mil board outline
    const BOARD_OUTLINE = 11;
    const outlinePoly = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2500, 1000, 2500, 2000, 1000, 2000, 1000, 1000]);
    await eda.pcb_PrimitivePolyline.create("", BOARD_OUTLINE, outlinePoly, 10, false);

    const comps = await eda.pcb_PrimitiveComponent.getAll();
    const pos = {
      R2: { x: 1300, y: 1600, r: 0 },
      R1: { x: 1650, y: 1600, r: 0 },
      R3: { x: 2000, y: 1600, r: 0 },
      R4: { x: 1300, y: 1300, r: 0 },
      R5: { x: 2000, y: 1300, r: 0 },
    };
    const compPins = {};
    for (const c of comps) {
      const ref = c.getState_Designator();
      const id = c.getState_PrimitiveId();
      if (pos[ref]) {
        await eda.pcb_PrimitiveComponent.modify(id, { layer: 1, x: pos[ref].x, y: pos[ref].y, rotation: pos[ref].r });
      }
    }
    await sleep(1000);
    for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
      const ref = c.getState_Designator();
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      compPins[ref] = ps.map((p) => ({
        num: String(p.getState_PadNumber?.() ?? p.padNumber ?? ""),
        net: String(p.getState_Net?.() ?? p.net ?? ""),
        x: p.getState_X?.(),
        y: p.getState_Y?.(),
      }));
    }

    step = "applyDrcRules";
    // 4. Configure NetClasses: WIDE (min=1.20mm, def=1.50mm, max=3.00mm), THIN (min=0.15mm, def=0.20mm, max=0.35mm)
    const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const cfg = JSON.parse(JSON.stringify(curCfg.config));
    cfg.Physics.Track["TRK_WIDE"] = { editName: "TRK_WIDE", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 1.20, defaultValue: 1.50, maxValue: 3.00 } } } };
    cfg.Physics.Track["TRK_THIN"] = { editName: "TRK_THIN", unit: "mm", isSetDefault: false, form: { status: 1, data: { "1": { minValue: 0.15, defaultValue: 0.20, maxValue: 0.35 } } } };
    await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
    await eda.pcb_Drc.createNetClass("NC_WIDE", ["NET_WIDE"], { r: 211, g: 47, b: 47, alpha: 1 });
    await eda.pcb_Drc.createNetClass("NC_THIN", ["NET_THIN"], { r: 25, g: 118, b: 210, alpha: 1 });
    const nrs = await eda.pcb_Drc.getNetRules();
    for (const nr of nrs) {
      if (nr.name === "NC_WIDE") { nr.Track = "TRK_WIDE"; (nr.sub || []).forEach((s) => s.Track = "TRK_WIDE"); }
      if (nr.name === "NC_THIN") { nr.Track = "TRK_THIN"; (nr.sub || []).forEach((s) => s.Track = "TRK_THIN"); }
    }
    await eda.pcb_Drc.overwriteNetRules(nrs);

    step = "routeTracks";
    // Route NET_WIDE with 1.50mm (~59.055 mil) line between R2 and R1; route NET_THIN with 0.20mm (~7.874 mil) between R1 and R3
    const pR2W = compPins.R2.find((p) => p.net === "NET_WIDE");
    const pR1W = compPins.R1.find((p) => p.net === "NET_WIDE");
    const pR1T = compPins.R1.find((p) => p.net === "NET_THIN");
    const pR3T = compPins.R3.find((p) => p.net === "NET_THIN");

    await eda.pcb_PrimitiveLine.create("NET_WIDE", 1, pR2W.x, pR2W.y, pR1W.x, pR1W.y, 59.055);
    await eda.pcb_PrimitiveLine.create("NET_THIN", 1, pR1T.x, pR1T.y, pR3T.x, pR3T.y, 7.874);

    step = "createBridgeFill";
    // Create a copper Fill bridging R1's two pads (NET_WIDE <-> NET_THIN) to test baseline DRC & inspect raw FILL line in .epcb!
    const minX = Math.min(pR1W.x, pR1T.x);
    const maxX = Math.max(pR1W.x, pR1T.x);
    const cy = pR1W.y;
    const fillPoly = eda.pcb_MathPolygon.createPolygon([minX, cy - 12, "L", maxX, cy - 12, maxX, cy + 12, minX, cy + 12, minX, cy - 12]);
    let fillErr = null;
    try {
      await eda.pcb_PrimitiveFill.create(1, fillPoly, "NET_WIDE", 0, 1, false);
    } catch (e) {
      fillErr = String(e?.message || e);
      try {
        await eda.pcb_PrimitiveLine.create("NET_WIDE", 1, pR1W.x, pR1W.y, pR1T.x, pR1T.y, 15);
      } catch (e2) {
        fillErr += " | line: " + String(e2?.message || e2);
      }
    }

    step = "saveAndDrc";
    await eda.pcb_Document.save();
    await sleep(1500);

    const drcBaseline = await eda.pcb_Drc.check(true, false, true);
    let drcDetailed = null;
    try { drcDetailed = await eda.pcb_Drc.checkDetailed?.(true, false); } catch {}

    step = "readDocSource";
    const docSrc = await eda.sys_FileManager.getDocumentSource();
    const lines = String(docSrc || "").split(/\\r?\\n/);
    const fillLines = lines.filter((l) => /"FILL"|FILL/.test(l)).slice(0, 5);
    const ruleLines = lines.filter((l) => /RULE|NET_RULE|BRIDGE|SHORT/i.test(l)).slice(0, 10);
    const padLines = lines.filter((l) => /"PAD"/.test(l)).slice(0, 4);

    return {
      ok: true,
      projUuid,
      pcbUuid,
      shErr,
      fillErr,
      shortSymbolPins: psh,
      pcbNets,
      compPins,
      drcBaseline,
      drcDetailed,
      fillLines,
      ruleLines,
      padLines,
      totalDocLines: lines.length,
    };
    } catch (e) {
      return { ok: false, failedAt: step, message: String(e?.message || e), stack: String(e?.stack || "") };
    }
    `,
    { rDevUuid: rInfo.easyeda_device_uuid, rLibUuid: rInfo.easyeda_library_uuid },
    150000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("[LAB 2A] Saved", OUT_JSON);
  console.log("PCB Nets (check Short-Symbol!):", res.pcbNets);
  console.log("R4/R5 pins (Short-Symbol result):", { R4: res.compPins.R4, R5: res.compPins.R5 });
  console.log("Baseline DRC with bridging Fill:", JSON.stringify(res.drcBaseline, null, 2));
  console.log("Raw FILL line(s):", res.fillLines);
  console.log("Raw RULE/BRIDGE line(s):", res.ruleLines);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[LAB 2A] Session closed cleanly.");
}
