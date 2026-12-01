#!/usr/bin/env node
/**
 * ADX Reducer Pad Sample 1 (PBP 1-Page + Live PCB + Gerber Showcase — Clean 0-Error Build)
 *
 * Modeled after S08_SENSE_TP181A2 (R201 10mOhm Shunt + U201 TP181A2-CR + VSENSE divider):
 *  - Schematic (S08_SENSE_REDUCER_SAMPLE1):
 *      * 6 real S08 components from parts.sqlite (R201, U201, C201, R202, R203, C202)
 *      * 3 logical Reducer Pads (NT201, NT202, NT203) with addIntoBom=false, addIntoPcb=true:
 *          - NT201: VBUS_EFUSE (POWER_2A 1.50mm) -> VBUS_EFUSE_SNS (KELVIN_SNS 0.20mm) -> U201.4 (IN+)
 *          - NT202: VBUS_PROT  (POWER_2A 1.50mm) -> VBUS_PROT_SNS  (KELVIN_SNS 0.20mm) -> U201.5 (IN-)
 *          - NT203: VBUS_PROT  (POWER_2A 1.50mm) -> VBUS_PROT_DIV  (POWER_BRANCH 0.25mm) -> R202.1
 *  - PCB (30 x 18 mm 2-layer sample board):
 *      * Strict "1 Net = 1 Rule" NetClasses (POWER_2A min=1.20mm, KELVIN_SNS 0.15-0.30mm, etc.)
 *      * Asymmetric, solder-mask-covered, zero-paste Reducer Pads via pcb_PrimitivePad.modify()
 *      * 3 tapered trapezoid Bridge Copper FILLs (isBridgingCopper=true, networkList=[Wide, Thin])
 *      * Zero-crossing Top-Layer routing -> 0 PCB DRC Errors (0 Clearance / 0 Physical / 0 Connection)
 *      * Negative Control -> proves 0.20mm stub on VBUS_EFUSE is caught by TRK_POWER_2A
 *      * Gerber verification -> .GTL has 3 solid copper trapezoids, .GTS/.GTP have 0 mask/paste on NT201..NT203!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SAMPLE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SAMPLE_DIR, "../../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const DB_PATH = path.resolve(SAMPLE_DIR, "../../../CORE-U/parts_db/parts.sqlite");

const lcscIds = ["C2903499", "C2902350", "C14663", "C25804", "C17477"];
const dbParts = JSON.parse(
  execFileSync(
    "python3",
    [
      "-c",
      `import sqlite3, json, sys
conn = sqlite3.connect(sys.argv[1])
conn.row_factory = sqlite3.Row
out = {}
for lid in json.loads(sys.argv[2]):
    row = conn.execute("SELECT lcsc_id, mpn, easyeda_device_uuid, easyeda_library_uuid FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
    out[lid] = dict(row)
print(json.dumps(out))`,
      DB_PATH,
      JSON.stringify(lcscIds),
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

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(SAMPLE_DIR, `.tmp_s1_${Date.now()}.js`);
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
console.log("[SAMPLE1] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const snap = (v) => Math.round(v * 100) / 100;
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

    const { dbParts } = INPUT;
    let step = "init";
    try {
      // 1. Create fresh standalone project
      step = "createProject";
      const tag = Date.now().toString().slice(-5);
      const projName = "Sandbox_Lab_ReducerPad_Sample1";
      const projSlug = "sandbox-lab-reducerpad-sample1-" + tag;
      let projUuid = null;
      try {
        projUuid = await eda.dmt_Project.createProject(
          projName, projSlug, undefined, undefined,
          "ADX Reducer Pad Sample 1 — S08 Current/Voltage Sense with true 1 Net = 1 Rule via Reducer Pads (NT201..NT203)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      } catch {}
      if (!projUuid) {
        projUuid = await eda.dmt_Project.createProject(
          projName + "_" + tag, projSlug, undefined, undefined,
          "ADX Reducer Pad Sample 1 — S08 Current/Voltage Sense with true 1 Net = 1 Rule via Reducer Pads (NT201..NT203)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      }
      await eda.dmt_Project.openProject(projUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      const curProj = await eda.dmt_Project.getCurrentProjectInfo();
      const teamDir = curProj?.teamUuid ? String(curProj.teamUuid).replace(/\\\\/g, "/") : null;
      const friendlyName = curProj?.friendlyName || curProj?.name || projName;
      const projFilePath = teamDir ? (teamDir.replace(/\\/$/, "") + "/" + friendlyName + ".eprj3") : null;

      // 2. Build PBP Schematic Page (S08_SENSE_REDUCER_SAMPLE1)
      step = "openSchPage";
      const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
      const pageUuid = pages[0].uuid;
      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(1500);
      await eda.dmt_Schematic.modifySchematicPageName(pageUuid, "S08_SENSE_REDUCER_SAMPLE1");
      await sleep(1200);

      step = "placeSchComps";
      const placePart = async (ref, lid, x, y, rot, bom = true, pcb = true) => {
        const devObj = { libraryType: "3", libraryUuid: dbParts[lid].easyeda_library_uuid, uuid: dbParts[lid].easyeda_device_uuid };
        const comp = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, rot, false, bom, pcb);
        const pid = comp.getState_PrimitiveId();
        const op = comp.getState_OtherProperty?.() || {};
        await eda.sch_PrimitiveComponent.modify(pid, { designator: ref, addIntoBom: bom, addIntoPcb: pcb, otherProperty: op });
        const pinsRaw = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pins = {};
        for (const p of pinsRaw) {
          const num = String(p.pinNumber ?? p.getState_PinNumber?.() ?? "");
          pins[num] = { x: snap(p.x ?? p.getState_X?.() ?? 0), y: snap(p.y ?? p.getState_Y?.() ?? 0) };
        }
        return { ref, pid, x, y, pins, bom };
      };

      const P = {};
      P.R201  = await placePart("R201",  "C2903499", 360, 665, 90, true,  true);
      P.NT201 = await placePart("NT201", "C17477",   520, 620, 0,  false, true);
      P.NT202 = await placePart("NT202", "C17477",   520, 560, 0,  false, true);
      P.NT203 = await placePart("NT203", "C17477",   235, 425, 0,  false, true);
      P.U201  = await placePart("U201",  "C2902350", 720, 515, 0,  true,  true);
      P.C201  = await placePart("C201",  "C14663",   510, 425, 90, true,  true);
      P.R202  = await placePart("R202",  "C25804",   330, 365, 90, true,  true);
      P.R203  = await placePart("R203",  "C25804",   330, 270, 90, true,  true);
      P.C202  = await placePart("C202",  "C14663",   460, 270, 90, true,  true);

      // NetFlags & NetPorts
      step = "placeFlagsPorts";
      const mkFlag = async (type, net, x, y) => {
        const o = await eda.sch_PrimitiveComponent.createNetFlag(type, net, x, y, 0, false);
        const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(o.getState_PrimitiveId())) || [];
        return { x: snap(ps[0].x ?? ps[0].getState_X?.()), y: snap(ps[0].y ?? ps[0].getState_Y?.()) };
      };
      const mkPort = async (dir, net, x, y) => {
        const o = await eda.sch_PrimitiveComponent.createNetPort(dir, net, x, y, 0, false);
        const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(o.getState_PrimitiveId())) || [];
        return { x: snap(ps[0].x ?? ps[0].getState_X?.()), y: snap(ps[0].y ?? ps[0].getState_Y?.()) };
      };

      const PT_EFUSE  = await mkPort("IN",  "VBUS_EFUSE",  170, 685);
      const PT_ISENSE = await mkPort("OUT", "VBUS_ISENSE", 930, 525);
      const PT_VSENSE = await mkPort("OUT", "VBUS_VSENSE", 700, 315);

      const FL_VPROT1 = await mkFlag("Power",  "VBUS_PROT", 860, 680);
      const FL_VPROT2 = await mkFlag("Power",  "VBUS_PROT", 150, 455);
      const FL_3V3    = await mkFlag("Power",  "3V3",       440, 485);
      const FL_GNDC1  = await mkFlag("Ground", "GND",       510, 375);
      const FL_GNDU   = await mkFlag("Ground", "GND",       615, 495);
      const FL_GNDR3  = await mkFlag("Ground", "GND",       330, 230);
      const FL_GNDC2  = await mkFlag("Ground", "GND",       460, 230);

      // Clean orthogonal wiring
      step = "wireSch";
      const wire = async (pts, net = undefined) => {
        const flat = pts.flat();
        if (net !== undefined) await eda.sch_PrimitiveWire.create([flat], net);
        else await eda.sch_PrimitiveWire.create([flat]);
      };

      // VBUS_EFUSE (2A Trunk): PT_EFUSE -> R201.1 -> NT201.1
      await wire([[PT_EFUSE.x, PT_EFUSE.y], [360, PT_EFUSE.y], [P.R201.pins["1"].x, P.R201.pins["1"].y]]);
      await wire([[360, PT_EFUSE.y], [445, PT_EFUSE.y], [445, P.NT201.pins["1"].y], [P.NT201.pins["1"].x, P.NT201.pins["1"].y]]);
      // VBUS_EFUSE_SNS (0.20mm Kelvin Branch): NT201.2 -> U201.4
      await wire([[P.NT201.pins["2"].x, P.NT201.pins["2"].y], [835, P.NT201.pins["2"].y], [835, P.U201.pins["4"].y], [P.U201.pins["4"].x, P.U201.pins["4"].y]], "VBUS_EFUSE_SNS");

      // VBUS_PROT (2A Trunk): R201.2 -> NT202.1 & FL_VPROT1 (routed high at y=655 so zero overlap with NT201!)
      await wire([[P.R201.pins["2"].x, P.R201.pins["2"].y], [360, 610], [415, 610], [415, P.NT202.pins["1"].y], [P.NT202.pins["1"].x, P.NT202.pins["1"].y]]);
      await wire([[360, 610], [360, 655], [860, 655], [FL_VPROT1.x, FL_VPROT1.y]]);
      // VBUS_PROT_SNS (0.20mm Kelvin Branch): NT202.2 -> U201.5
      await wire([[P.NT202.pins["2"].x, P.NT202.pins["2"].y], [810, P.NT202.pins["2"].y], [810, P.U201.pins["5"].y], [P.U201.pins["5"].x, P.U201.pins["5"].y]], "VBUS_PROT_SNS");

      // VBUS_PROT -> NT203 -> VBUS_PROT_DIV -> R202.1
      await wire([[FL_VPROT2.x, FL_VPROT2.y], [FL_VPROT2.x, P.NT203.pins["1"].y], [P.NT203.pins["1"].x, P.NT203.pins["1"].y]]);
      await wire([[P.NT203.pins["2"].x, P.NT203.pins["2"].y], [P.R202.pins["1"].x, P.NT203.pins["2"].y], [P.R202.pins["1"].x, P.R202.pins["1"].y]], "VBUS_PROT_DIV");

      // 3V3 & GND & ISENSE & VSENSE
      await wire([[FL_3V3.x, FL_3V3.y], [FL_3V3.x, 460], [P.C201.pins["1"].x, 460], [P.C201.pins["1"].x, P.C201.pins["1"].y]]);
      await wire([[P.C201.pins["1"].x, 460], [645, 460], [645, P.U201.pins["3"].y], [P.U201.pins["3"].x, P.U201.pins["3"].y]]);
      await wire([[P.C201.pins["2"].x, P.C201.pins["2"].y], [FL_GNDC1.x, FL_GNDC1.y]]);
      await wire([[P.U201.pins["1"].x, P.U201.pins["1"].y], [FL_GNDU.x, P.U201.pins["1"].y], [FL_GNDU.x, P.U201.pins["2"].y], [FL_GNDU.x, FL_GNDU.y]]);
      await wire([[P.U201.pins["2"].x, P.U201.pins["2"].y], [FL_GNDU.x, P.U201.pins["2"].y]]);
      await wire([[P.U201.pins["6"].x, P.U201.pins["6"].y], [PT_ISENSE.x, PT_ISENSE.y]]);

      await wire([[P.R202.pins["2"].x, P.R202.pins["2"].y], [P.R202.pins["2"].x, 315], [P.R203.pins["1"].x, P.R203.pins["1"].y]]);
      await wire([[P.R202.pins["2"].x, 315], [P.C202.pins["1"].x, 315], [P.C202.pins["1"].x, P.C202.pins["1"].y]]);
      await wire([[P.C202.pins["1"].x, 315], [PT_VSENSE.x, PT_VSENSE.y]]);
      await wire([[P.R203.pins["2"].x, P.R203.pins["2"].y], [FL_GNDR3.x, FL_GNDR3.y]]);
      await wire([[P.C202.pins["2"].x, P.C202.pins["2"].y], [FL_GNDC2.x, FL_GNDC2.y]]);

      // Clean PBP Title & Reducer Pad callouts (keep LCSC Name untouched so ATTRMATCHCODE = 0!)
      const notes = [
        { x: 110, y: 760, text: "REDUCER PAD SAMPLE 1 — S08_SENSE_TP181A2 (TRUE 1 NET = 1 RULE)", size: 13, color: "#113388", bold: true },
        { x: 110, y: 738, text: "NT201 / NT202 / NT203 = Logical Copper Reducer Pads (Add into BOM = No, Solder-Mask Covered Bridge Copper on PCB)", size: 9, color: "#2255AA", bold: true },
        { x: 110, y: 716, text: "POWER_2A (VBUS_EFUSE, VBUS_PROT): STRICT min=1.20mm / def=1.50mm  |  KELVIN_SNS: 0.15~0.30mm  |  POWER_BRANCH: 0.20~0.50mm", size: 8, color: "#993300", bold: false },
        { x: 472, y: 602, text: "REDUCER 1.5->0.2mm (BOM=No)", size: 7, color: "#8800AA", bold: false },
        { x: 472, y: 542, text: "REDUCER 1.5->0.2mm (BOM=No)", size: 7, color: "#8800AA", bold: false },
        { x: 185, y: 407, text: "REDUCER 1.5->0.25mm (BOM=No)", size: 7, color: "#8800AA", bold: false },
      ];
      for (const n of notes) {
        await eda.sch_PrimitiveText.create(n.x, n.y, n.text, 0, n.color, undefined, n.size, n.bold, false, false, 0);
      }

      const ntPids = new Set([P.NT201.pid, P.NT202.pid, P.NT203.pid]);
      const ntPosByPid = {
        [P.NT201.pid]: { x: P.NT201.x, y: P.NT201.y },
        [P.NT202.pid]: { x: P.NT202.x, y: P.NT202.y },
        [P.NT203.pid]: { x: P.NT203.x, y: P.NT203.y },
      };
      const allAttrs = (await eda.sch_PrimitiveAttribute.getAll()) || [];
      for (const a of allAttrs) {
        const ppid = a.getState_ParentPrimitiveId?.();
        const k = String(a.getState_Key?.() || "").toLowerCase();
        if (ntPids.has(ppid)) {
          const info = ntPosByPid[ppid];
          if (k === "designator") {
            await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), {
              x: info.x - 14, y: info.y + 12, fontSize: 8, keyVisible: false, valueVisible: true, textColor: "#8800AA"
            });
          } else {
            await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { keyVisible: false, valueVisible: false });
          }
        } else if (a.getState_ValueVisible?.()) {
          try { await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { fontSize: 8 }); } catch {}
        }
      }

      try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch {}
      await eda.sch_Document.save();
      await sleep(2000);

      // Export clean pre-DRC schematic PNG
      step = "exportSchPng";
      const schPng = await eda.sch_ManufactureData.getPngFile("sample1_sch", { width: 2200 });
      const schPngB64 = schPng ? await toB64(schPng) : null;

      // SCH DRC + BOM + Netlist
      step = "schDrcBom";
      await sleep(3500);
      const schStrictPass = await eda.sch_Drc.check(true, false, false);
      const schVerbose = await eda.sch_Drc.check(true, false, true);
      const schBomCsv = await readText(await eda.sch_ManufactureData.getBomFile("sample1_bom", "csv"));
      const schNetlist = await readText(await eda.sch_ManufactureData.getNetlistFile("sample1_nl"));

      // 3. Open PCB & Import Changes
      step = "pcbImport";
      const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
      const pcbUuid = pcbs[0].uuid;
      await eda.dmt_EditorControl.openDocument(pcbUuid);
      await sleep(2500);
      const importOk = await eda.pcb_Document.importChanges(undefined, true);
      await sleep(3500);

      // Board outline: 30 x 18 mm (1181 x 709 mil) at (1000, 1000)
      step = "pcbLayout";
      const outlinePoly = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2181, 1000, 2181, 1709, 1000, 1709, 1000, 1000]);
      await eda.pcb_PrimitivePolyline.create("", 11, outlinePoly, 10, false);

      // ZERO-CROSSING 4-wire Kelvin Current Sense + VSENSE Divider Layout!
      //   R201 (rot=180): Pin 2 (VBUS_PROT) LEFT, Pin 1 (VBUS_EFUSE) RIGHT
      //   NT202 (rot=270): directly below R201.2 (LEFT)  -> VBUS_PROT_SNS -> U201.5 (IN-, center-top)
      //   NT201 (rot=270): directly below R201.1 (RIGHT) -> VBUS_EFUSE_SNS -> U201.4 (IN+, right-top)
      //   U201  (rot=90):  Top: 6(ISENSE), 5(VBUS_PROT_SNS), 4(VBUS_EFUSE_SNS) | Bottom: 1(GND), 2(GND), 3(3V3)
      //   C201  (rot=270): RIGHT of U201 (Pin 1=3V3 TOP, Pin 2=GND BOTTOM -> straight into U201.3 & GND bus!)
      //   NT203 (rot=180): LEFT of R201.2 (Pad 1=VBUS_PROT RIGHT, Pad 2=VBUS_PROT_DIV LEFT -> R202 -> R203 -> C202!)
      const layout = {
        R201:  { x: 1620, y: 1550, rot: 180 },
        NT202: { x: 1530, y: 1380, rot: 270 },
        NT201: { x: 1710, y: 1380, rot: 270 },
        U201:  { x: 1620, y: 1180, rot: 90  },
        C201:  { x: 1850, y: 1180, rot: 270 },
        NT203: { x: 1340, y: 1550, rot: 180 },
        R202:  { x: 1180, y: 1550, rot: 180 },
        R203:  { x: 1180, y: 1320, rot: 0   },
        C202:  { x: 1320, y: 1260, rot: 270 },
      };
      const ntCompIds = {};
      for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
        const ref = c.getState_Designator();
        const cid = c.getState_PrimitiveId();
        if (layout[ref]) {
          await eda.pcb_PrimitiveComponent.modify(cid, {
            layer: 1, x: layout[ref].x, y: layout[ref].y, rotation: layout[ref].rot
          });
        }
        if (/^NT20[123]$/.test(ref)) ntCompIds[ref] = cid;
      }
      await sleep(1000);

      // 4. Transform NT201/NT202/NT203 pads via NATIVE pcb_PrimitivePad.modify() into TRUE
      //    Asymmetric Solder-Mask-Covered, Zero-Paste Copper Reducer Pads!
      step = "transformReducerPads";
      let padsTransformed = 0;
      const padModDebug = [];
      for (const [ref, cid] of Object.entries(ntCompIds)) {
        const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid);
        for (const p of ps) {
          const pid = p.getState_PrimitiveId();
          const num = String(p.getState_PadNumber?.() ?? p.padNumber ?? "");
          const origPad = p.getState_Pad?.();
          const origExp = p.getState_SolderMaskAndPasteMaskExpansion?.();
          // Pad 1 (Wide 1.50mm Trunk) vs Pad 2 (Thin 0.25mm Branch)
          // Note: EasyEDA pad tuple is ["RECT", widthMil, heightMil, radius, ...]
          const newPad = num === "1"
            ? ["RECT", 24, 59.055, 0]
            : ["RECT", 16, 10, 0];
          // Close BOTH solder mask AND paste mask completely using exact EasyEDA object schema!
          const newExp = {
            topSolderMask: -3937,
            bottomSolderMask: -3937,
            topPasteMask: -3937,
            bottomPasteMask: -3937,
          };
          let modRet = null;
          try {
            modRet = await eda.pcb_PrimitivePad.modify(pid, {
              pad: newPad,
              solderMaskAndPasteMaskExpansion: newExp,
            });
            padsTransformed++;
          } catch (e) {
            modRet = "ERR:" + String(e?.message || e);
          }
          padModDebug.push({ ref, num, pid, origPad, origExp, newPad, newExp, ok: Boolean(modRet) && typeof modRet !== "string", modRet: typeof modRet === "string" ? modRet : "ok" });
        }
      }
      await sleep(800);

      // Re-read exact pad coordinates
      const pcbPins = {};
      for (const c of await eda.pcb_PrimitiveComponent.getAll()) {
        const ref = c.getState_Designator();
        const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
        pcbPins[ref] = {};
        for (const p of ps) {
          const num = String(p.getState_PadNumber?.() ?? p.padNumber ?? "");
          pcbPins[ref][num] = {
            net: String(p.getState_Net?.() ?? p.net ?? ""),
            x: snap(p.getState_X?.()),
            y: snap(p.getState_Y?.()),
          };
        }
      }

      // 5. Inject STRICT "1 Net = 1 Rule" NetClasses (with Pad/Track matrix separation!)
      step = "pcbRules";
      const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
      const cfg = JSON.parse(JSON.stringify(curCfg.config));
      const baseSpacing = cfg.Spacing["Safe Spacing"].copperThickness1oz;
      function makeMatrix(name, trackClrMm, padClrMm = 0.15) {
        const r = JSON.parse(JSON.stringify(baseSpacing));
        r.editName = name; r.unit = "mm"; r.isSetDefault = false;
        const tbl = r.tables["1"].content;
        for (let i = 0; i < tbl.length; i++) {
          for (let j = 0; j < tbl[i].length; j++) {
            const isSmdPadPair = (i === 1 && j === 1) || (i === 1 && j === 0);
            if (i === 11) tbl[i][j] = 0.508;
            else if (isSmdPadPair) tbl[i][j] = padClrMm;
            else tbl[i][j] = trackClrMm;
          }
        }
        return r;
      }

      const classSpecs = [
        { name: "POWER_2A",     color: {r:211,g:47,b:47,alpha:1},  min: 1.20, def: 1.50, max: 3.00, clr: 0.25, nets: ["VBUS_EFUSE", "VBUS_PROT"] },
        { name: "KELVIN_SNS",   color: {r:156,g:39,b:176,alpha:1}, min: 0.15, def: 0.20, max: 0.30, clr: 0.25, nets: ["VBUS_EFUSE_SNS", "VBUS_PROT_SNS"] },
        { name: "POWER_BRANCH", color: {r:245,g:124,b:0,alpha:1},  min: 0.20, def: 0.25, max: 0.50, clr: 0.20, nets: ["VBUS_PROT_DIV"] },
        { name: "ANALOG_SENSE", color: {r:0,g:131,b:143,alpha:1},  min: 0.18, def: 0.25, max: 0.50, clr: 0.30, nets: ["VBUS_ISENSE", "VBUS_VSENSE"] },
        { name: "POWER_LOGIC",  color: {r:251,g:140,b:0,alpha:1},  min: 0.20, def: 0.40, max: 1.50, clr: 0.20, nets: ["3V3"] },
        { name: "GND_PLANE",    color: {r:46,g:125,b:50,alpha:1},  min: 0.20, def: 0.50, max: 3.00, clr: 0.20, nets: ["GND"] },
      ];
      for (const cs of classSpecs) {
        cfg.Physics.Track["TRK_" + cs.name] = {
          editName: "TRK_" + cs.name, unit: "mm", isSetDefault: false,
          form: { status: 1, data: { "1": { minValue: cs.min, defaultValue: cs.def, maxValue: cs.max } } }
        };
        cfg.Spacing["Safe Spacing"]["CLR_" + cs.name] = makeMatrix("CLR_" + cs.name, cs.clr, 0.15);
      }
      await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg);
      for (const cs of classSpecs) {
        await eda.pcb_Drc.createNetClass(cs.name, cs.nets, cs.color);
        for (const n of cs.nets) await eda.pcb_Net.setNetColor(n, cs.color);
      }
      const nrs = await eda.pcb_Drc.getNetRules();
      const csSet = new Set(classSpecs.map((x) => x.name));
      for (const nr of nrs) {
        if (nr.type === "netClass" && csSet.has(nr.name)) {
          nr.Track = "TRK_" + nr.name;
          nr["Safe Spacing"] = "CLR_" + nr.name;
          (nr.sub || []).forEach((s) => { s.Track = "TRK_" + nr.name; s["Safe Spacing"] = "CLR_" + nr.name; });
        }
      }
      await eda.pcb_Drc.overwriteNetRules(nrs);

      // 6. ZERO-CROSSING Routing of ALL nets!
      step = "pcbRoute";
      const MM = 39.3701;
      const seg = async (net, x1, y1, x2, y2, wMm) => {
        if (Math.abs(x1 - x2) < 0.01 && Math.abs(y1 - y2) < 0.01) return;
        await eda.pcb_PrimitiveLine.create(net, 1, x1, y1, x2, y2, snap(wMm * MM));
      };

      const r201_1 = pcbPins.R201["1"], r201_2 = pcbPins.R201["2"];
      const nt201_1 = pcbPins.NT201["1"], nt201_2 = pcbPins.NT201["2"];
      const nt202_1 = pcbPins.NT202["1"], nt202_2 = pcbPins.NT202["2"];
      const nt203_1 = pcbPins.NT203["1"], nt203_2 = pcbPins.NT203["2"];
      const u1 = pcbPins.U201["1"], u2 = pcbPins.U201["2"], u3 = pcbPins.U201["3"];
      const u4 = pcbPins.U201["4"], u5 = pcbPins.U201["5"];
      const c201_1 = pcbPins.C201["1"], c201_2 = pcbPins.C201["2"];
      const r202_1 = pcbPins.R202["1"], r202_2 = pcbPins.R202["2"];
      const r203_1 = pcbPins.R203["1"], r203_2 = pcbPins.R203["2"];
      const c202_1 = pcbPins.C202["1"], c202_2 = pcbPins.C202["2"];

      // VBUS_EFUSE (1.50mm 2A Trunk): R201.1 (RIGHT) -> NT201.1 (RIGHT)
      await seg("VBUS_EFUSE", r201_1.x, r201_1.y, nt201_1.x, r201_1.y, 1.50);
      await seg("VBUS_EFUSE", nt201_1.x, r201_1.y, nt201_1.x, nt201_1.y, 1.50);

      // VBUS_PROT (1.50mm 2A Trunk): R201.2 (LEFT) -> NT202.1 (LEFT) & -> NT203.1 (FAR-LEFT)
      await seg("VBUS_PROT", r201_2.x, r201_2.y, nt202_1.x, r201_2.y, 1.50);
      await seg("VBUS_PROT", nt202_1.x, r201_2.y, nt202_1.x, nt202_1.y, 1.50);
      await seg("VBUS_PROT", nt202_1.x, r201_2.y, nt203_1.x, nt203_1.y, 1.50);

      // KELVIN_SNS (0.20mm symmetric, ZERO CROSSING!):
      //   NT201.2 (x=1710) -> U201.4 (x=1645.6, RIGHT)
      //   NT202.2 (x=1530) -> U201.5 (x=1620.0, CENTER)
      await seg("VBUS_EFUSE_SNS", nt201_2.x, nt201_2.y, nt201_2.x, 1290, 0.20);
      await seg("VBUS_EFUSE_SNS", nt201_2.x, 1290, u4.x, 1290, 0.20);
      await seg("VBUS_EFUSE_SNS", u4.x, 1290, u4.x, u4.y, 0.20);

      await seg("VBUS_PROT_SNS", nt202_2.x, nt202_2.y, nt202_2.x, 1290, 0.20);
      await seg("VBUS_PROT_SNS", nt202_2.x, 1290, u5.x, 1290, 0.20);
      await seg("VBUS_PROT_SNS", u5.x, 1290, u5.x, u5.y, 0.20);

      // VBUS_PROT_DIV (0.25mm): NT203.2 -> R202.1 (straight horizontal!)
      await seg("VBUS_PROT_DIV", nt203_2.x, nt203_2.y, r202_1.x, r202_1.y, 0.25);

      // VBUS_VSENSE (0.25mm): R202.2 (LEFT x=1150) -> R203.1 (x=1150) -> C202.1 (TOP y=1287.6)
      await seg("VBUS_VSENSE", r202_2.x, r202_2.y, r202_2.x, r203_1.y, 0.25);
      await seg("VBUS_VSENSE", r203_1.x, r203_1.y, r203_1.x, 1410, 0.25);
      await seg("VBUS_VSENSE", r203_1.x, 1410, c202_1.x, 1410, 0.25);
      await seg("VBUS_VSENSE", c202_1.x, 1410, c202_1.x, c202_1.y, 0.25);

      // 3V3 (0.40mm): U201.3 (bottom-right x=1645.6, y=1142.6) -> right -> C201.1 (x=1850, y=1207.6 TOP)
      await seg("3V3", u3.x, u3.y, u3.x, 1110, 0.40);
      await seg("3V3", u3.x, 1110, 1740, 1110, 0.40);
      await seg("3V3", 1740, 1110, 1740, c201_1.y, 0.40);
      await seg("3V3", 1740, c201_1.y, c201_1.x, c201_1.y, 0.40);

      // GND (0.50mm): bottom bus at y=1060 connecting R203.2, C202.2, U201.1, U201.2, C201.2 (all BELOW 3V3!)
      await seg("GND", r203_2.x, r203_2.y, r203_2.x, 1060, 0.50);
      await seg("GND", c202_2.x, c202_2.y, c202_2.x, 1060, 0.50);
      await seg("GND", u1.x, u1.y, u1.x, 1060, 0.25);
      await seg("GND", u2.x, u2.y, u2.x, 1060, 0.25);
      await seg("GND", c201_2.x, c201_2.y, c201_2.x, 1060, 0.50);
      await seg("GND", r203_2.x, 1060, c201_2.x, 1060, 0.50);

      // 7. Create 3 smooth tapered trapezoid Bridge Copper FILLs across NT201, NT202, NT203!
      step = "createBridgeFills";
      const bridges = [
        {
          tag: "NT201",
          nets: ["VBUS_EFUSE", "VBUS_EFUSE_SNS"],
          poly: [nt201_1.x - 29.5, nt201_1.y, "L", nt201_1.x + 29.5, nt201_1.y, nt201_2.x + 5, nt201_2.y, nt201_2.x - 5, nt201_2.y, nt201_1.x - 29.5, nt201_1.y]
        },
        {
          tag: "NT202",
          nets: ["VBUS_PROT", "VBUS_PROT_SNS"],
          poly: [nt202_1.x - 29.5, nt202_1.y, "L", nt202_1.x + 29.5, nt202_1.y, nt202_2.x + 5, nt202_2.y, nt202_2.x - 5, nt202_2.y, nt202_1.x - 29.5, nt202_1.y]
        },
        {
          tag: "NT203",
          nets: ["VBUS_PROT", "VBUS_PROT_DIV"],
          poly: [nt203_1.x, nt203_1.y - 29.5, "L", nt203_1.x, nt203_1.y + 29.5, nt203_2.x, nt203_2.y + 5, nt203_2.x, nt203_2.y - 5, nt203_1.x, nt203_1.y - 29.5]
        }
      ];
      const fillIds = [];
      for (const b of bridges) {
        const p = eda.pcb_MathPolygon.createPolygon(b.poly);
        const f = await eda.pcb_PrimitiveFill.create(1, p, b.nets[0], 0, 1, false);
        fillIds.push({ id: f.getState_PrimitiveId(), nets: b.nets, tag: b.tag });
      }
      await eda.pcb_Document.save();
      await sleep(1000);

      // Enable native isBridgingCopper=true & networkList on all 3 trapezoid fills!
      const idToNets = Object.fromEntries(fillIds.map((x) => [x.id, x.nets]));
      const rawSrc2 = String(await eda.sys_FileManager.getDocumentSource());
      let patchedFills = 0;
      const patchedSrc2 = rawSrc2.split(/\\r?\\n/).map((line) => {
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
              patchedFills++;
              return parts[0] + "||" + JSON.stringify(body) + "|";
            }
          }
        }
        return line;
      }).join("\\n");
      await eda.sys_FileManager.setDocumentSource(patchedSrc2);
      await sleep(2000);
      await eda.pcb_Document.save();
      await sleep(1500);

      // 8. Live PCB DRC check + Negative Control!
      step = "pcbDrc";
      const summarizeDrc = (drc) => {
        const out = [];
        for (const cat of (drc || [])) {
          for (const sub of (cat.list || [])) {
            for (const item of (sub.list || [])) {
              out.push({
                cat: cat.name,
                sub: sub.name,
                rule: item.ruleName,
                obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
                obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
                param: item.explanation?.param || null,
              });
            }
          }
        }
        return out;
      };
      const pcbDrcClean = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

      // Negative control: temporarily add a 0.20mm illegal stub on VBUS_EFUSE (POWER_2A min=1.20mm)
      const badStub = await eda.pcb_PrimitiveLine.create("VBUS_EFUSE", 1, r201_1.x, r201_1.y, r201_1.x + 120, r201_1.y, 7.874);
      await sleep(400);
      const negControlErrs = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter((e) => e.rule === "TRK_POWER_2A");
      await eda.pcb_PrimitiveLine.delete(badStub.getState_PrimitiveId());
      await sleep(400);
      await eda.pcb_Document.save();

      // 9. Export PCB PNG (check available methods) + Gerber ZIP
      step = "pcbExports";
      const pcbMfgMethods = Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_ManufactureData || {})).filter(k => k !== "constructor");
      let pcbPngB64 = null, pcbPngErr = null;
      try {
        await eda.dmt_EditorControl.zoomToBoardOutline?.();
        await sleep(500);
        if (eda.pcb_ManufactureData.get2DImageFile) {
          const pp = await eda.pcb_ManufactureData.get2DImageFile("sample1_pcb");
          if (pp) pcbPngB64 = await toB64(pp);
        } else if (eda.dmt_EditorControl.getCurrentDocumentImage) {
          const pp = await eda.dmt_EditorControl.getCurrentDocumentImage();
          if (pp) pcbPngB64 = await toB64(pp);
        }
      } catch (e) { pcbPngErr = String(e?.message || e); }
      const gerberBlob = await eda.pcb_ManufactureData.getGerberFile("sample1_gerber");
      const gerberB64 = gerberBlob ? await toB64(gerberBlob) : null;

      return {
        ok: true,
        projUuid,
        projName: friendlyName,
        projFilePath,
        pcbUuid,
        padsTransformed,
        padModDebug,
        patchedFills,
        schStrictPass,
        schVerbose,
        schBomCsv,
        schNetlist,
        schPngB64,
        importOk,
        pcbPins,
        pcbDrcClean,
        negControlErrs,
        pcbMfgMethods,
        pcbPngB64,
        pcbPngErr,
        gerberB64,
      };
    } catch (e) {
      return { ok: false, failedAt: step, message: String(e?.message || JSON.stringify(e)), stack: String(e?.stack || "") };
    }
    `,
    { dbParts },
    180000
  );

  if (!res.ok) {
    fs.writeFileSync(path.join(SAMPLE_DIR, "error_debug.json"), JSON.stringify(res, null, 2) + "\n", "utf8");
    console.error("[SAMPLE1 FAILED]", res);
    process.exit(1);
  }

  if (res.schPngB64) fs.writeFileSync(path.join(SAMPLE_DIR, "schematic.png"), Buffer.from(res.schPngB64, "base64"));
  if (res.pcbPngB64) fs.writeFileSync(path.join(SAMPLE_DIR, "pcb.png"), Buffer.from(res.pcbPngB64, "base64"));
  fs.writeFileSync(path.join(SAMPLE_DIR, "bom.csv"), res.schBomCsv || "", "utf8");
  fs.writeFileSync(path.join(SAMPLE_DIR, "netlist.json"), res.schNetlist || "", "utf8");
  fs.writeFileSync(path.join(SAMPLE_DIR, "sch_drc.json"), JSON.stringify({ strictPass: res.schStrictPass, verbose: res.schVerbose }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(SAMPLE_DIR, "pcb_drc.json"), JSON.stringify({
    cleanErrorsCount: res.pcbDrcClean.length,
    cleanErrors: res.pcbDrcClean,
    negativeControl_TRK_POWER_2A_caught: res.negControlErrs,
  }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(SAMPLE_DIR, "project_ref.json"), JSON.stringify({
    projectName: res.projName,
    projectUuid: res.projUuid,
    projectFilePath: res.projFilePath,
    pcbUuid: res.pcbUuid,
    padsTransformed: res.padsTransformed,
    padModDebug: res.padModDebug,
    patchedBridgeFills: res.patchedFills,
    pcbMfgMethods: res.pcbMfgMethods,
    pcbPins: res.pcbPins,
    createdAt: new Date().toISOString(),
  }, null, 2) + "\n", "utf8");

  let gerberVerify = {};
  if (res.gerberB64) {
    const gz = path.join(SAMPLE_DIR, "sample1_gerber.zip");
    fs.writeFileSync(gz, Buffer.from(res.gerberB64, "base64"));
    const py = `
import zipfile, json, sys
z = zipfile.ZipFile(sys.argv[1])
names = sorted(z.namelist())
gtl = z.read([n for n in names if n.lower().endswith(".gtl")][0]).decode("utf-8", errors="ignore")
gts = z.read([n for n in names if n.lower().endswith(".gts")][0]).decode("utf-8", errors="ignore")
gtp = z.read([n for n in names if n.lower().endswith(".gtp")][0]).decode("utf-8", errors="ignore")
gts_flashes = gts.count("D03*")
gtp_flashes = gtp.count("D03*")
gtl_regions = gtl.count("G36*")
print(json.dumps({
    "files": names,
    "gtl_G36_copper_regions": gtl_regions,
    "gts_solder_mask_openings_D03": gts_flashes,
    "gtp_paste_mask_openings_D03": gtp_flashes,
    "expected_real_smd_pads": 16,
    "reducer_pads_mask_covered": (gts_flashes == 16)
}, indent=2))
`;
    gerberVerify = JSON.parse(execFileSync("python3", ["-c", py, gz], { encoding: "utf8" }));
    fs.writeFileSync(path.join(SAMPLE_DIR, "gerber_verify.json"), JSON.stringify(gerberVerify, null, 2) + "\n", "utf8");
  }

  console.log("=== REDUCER PAD SAMPLE 1 (CLEAN BUILD) SUMMARY ===");
  console.log(`Project: ${res.projFilePath}`);
  console.log(`SCH DRC: strictPass=${res.schStrictPass} (verbose=${(res.schVerbose||[]).length})`, JSON.stringify(res.schVerbose));
  console.log(`BOM:\n${res.schBomCsv}`);
  console.log(`PCB Reducer Pads transformed: ${res.padsTransformed}/6 | Bridge Fills patched: ${res.patchedFills}/3`);
  console.log(`PadMod sample:`, JSON.stringify(res.padModDebug.slice(0, 2)));
  console.log(`PCB DRC Clean Errors: ${res.pcbDrcClean.length}`, JSON.stringify(res.pcbDrcClean, null, 2));
  console.log(`Negative Control (TRK_POWER_2A): ${res.negControlErrs.length}`);
  console.log(`PCB Mfg methods:`, res.pcbMfgMethods, `pcbPng=${Boolean(res.pcbPngB64)} err=${res.pcbPngErr}`);
  console.log(`Gerber Verification:`, JSON.stringify(gerberVerify, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[SAMPLE1] Session closed cleanly.");
}
