#!/usr/bin/env node
/**
 * Phase 0 Spike S0-6:
 * Definitive End-to-End Proof using the user's imported library ("RED"):
 *  1. Open a brand-new isolated project & search library "RED" for ADX_RED_150_020_EMBED
 *  2. Place NT1 (Top 0°), NT2 (Top 90°), NT3 (Bottom 180°) + R1, R2, R3, R4 (real resistors)
 *  3. Verify default Add into BOM = false, Designator = NT? on SCH, export SCH PNG
 *  4. Import to PCB, inspect how the EMBEDDED footprint trapezoid FILL appears in raw .epcb!
 *  5. Check Live DRC BEFORE patching (confirm fail-safe Clearance Error alarm!),
 *     then patch isBridgingCopper=true & networkList=[Wide, Thin] on the EMBEDDED FILLs!
 *  6. Verify Live DRC = 0 (strict 1 Net = 1 Rule: TRK_WIDE min=1.20mm, TRK_THIN 0.15-0.30mm) + Top/Bottom GND pours!
 *  7. Move & Rotate NT1 AFTER patching -> verify whether the embedded bridge FILL moves & rotates WITH NT1!
 *  8. Verify Safety Valve (GND short into embedded bridge) + Negative Control (0.20mm on NET_W1)
 *  9. Parse exported BOM, CPL, and Gerber (.GTL, .GBL, .GTS, .GBS, .GTP, .GBP, .GTO, .GBO)!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_6_embed_proof.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 120000) {
  console.log(`[S0-6] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_6_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-6] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-6] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    "End-to-End Proof of Library RED / ADX_RED_150_020_EMBED",
    `
    const NL = String.fromCharCode(10);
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
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };

    // 1. Check library RED from this brand-new isolated session!
    const allLibs = await eda.lib_LibrariesList.getAllLibrariesList();
    const redDevs = await eda.lib_Device.search("ADX_RED", "RED", undefined, undefined, 20);
    const embedDev = (redDevs || []).find(d => /EMBED/i.test(d.name));
    if (!embedDev) return { error: "ADX_RED_150_020_EMBED not found in RED", allLibs, redDevs };

    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_EmbedProof_" + tag,
      "sandbox-reducerpad-embedproof-" + tag,
      undefined, undefined, "S0-6 EMBED Proof", undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const c17477 = (await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2))[0];

    // 2. Build SCH using RED / ADX_RED_150_020_EMBED
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(1500);

    const place = async (devObj, x, y, ref, bomArg) => {
      const c = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, 0, false, bomArg, true);
      const pid = c.getState_PrimitiveId();
      const defaults = { des: c.getState_Designator?.(), bom: c.getState_AddIntoBom?.(), pcb: c.getState_AddIntoPcb?.() };
      await eda.sch_PrimitiveComponent.modify(pid, { designator: ref });
      const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const pins = {};
      for (const p of ps) pins[String(p.getState_PinNumber?.())] = { x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()) };
      return { pid, defaults, pins };
    };

    const rObj = { libraryType: "3", libraryUuid: c17477.libraryUuid, uuid: c17477.uuid };
    const embObj = { libraryUuid: embedDev.libraryUuid, uuid: embedDev.uuid };

    const R1  = await place(rObj,   240, 560, "R1", true);
    const R2  = await place(rObj,   240, 480, "R2", true);
    const R3  = await place(rObj,   240, 400, "R3", true);
    const R4  = await place(rObj,   240, 320, "R4", true);
    const NT1 = await place(embObj, 440, 560, "NT1", undefined);
    const NT2 = await place(embObj, 440, 480, "NT2", undefined);
    const NT3 = await place(embObj, 440, 400, "NT3", undefined);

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
    await sleep(1800);
    let schPngB64 = null;
    try { schPngB64 = await toB64(await eda.sch_ManufactureData.getPngFile("s0_6_sch", { width: 1600 })); } catch {}

    // 3. Open PCB & importChanges
    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(1800);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Board outline 50 x 35 mm
    const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2968, 1000, 2968, 2378, 1000, 2378, 1000, 1000]);
    await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

    // Clean spacious zero-collision layout:
    //  Top: R1 (left), NT1 (Top 0°), R2 (right), NT2 (Top 90°), R3 (right)
    //  Bottom: NT3 (Bottom 180°), R4 (Bottom 0°)
    const layout = {
      R1:  { layer: 1, x: 1200, y: 2050, rotation: 90 },
      NT1: { layer: 1, x: 1650, y: 2050, rotation: 0  },
      R2:  { layer: 1, x: 2150, y: 2050, rotation: 90 },
      NT2: { layer: 1, x: 1650, y: 1600, rotation: 90 },
      R3:  { layer: 1, x: 2150, y: 1600, rotation: 90 },
      NT3: { layer: 2, x: 1650, y: 1220, rotation: 180 },
      R4:  { layer: 2, x: 2150, y: 1220, rotation: 90 },
    };
    const compIdByRef = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const cid = c.getState_PrimitiveId();
      compIdByRef[ref] = cid;
      if (layout[ref]) await eda.pcb_PrimitiveComponent.modify(cid, layout[ref]);
    }
    await eda.pcb_Document.save();
    await sleep(1200);

    // Inspect raw .epcb lines for EMBEDDED FILLs!
    const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
    const fillLinesBefore = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"FILL"'));
    const compLinesSample = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"COMPONENT"')).slice(0, 7);

    // Check Live DRC BEFORE patching (fail-safe check: does EasyEDA alarm on unpatched EMBED fills?)
    const drcBeforePatch = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

    // Read live pads of all components
    const padInfo = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      padInfo[ref] = {
        id: c.getState_PrimitiveId(),
        layer: c.getState_Layer?.(),
        pads: (ps || []).map(p => ({
          num: String(p.getState_PadNumber?.()), net: String(p.getState_Net?.() || ""),
          layer: p.getState_Layer?.(), x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()),
        }))
      };
    }

    // Inject strict NetClass rules (WIDE min=1.20mm, THIN 0.15..0.30mm)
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

    // Clean routing for ALL nets (zero clearance collisions!)
    const MM = 39.3701;
    const pOf = (ref, n) => padInfo[ref].pads.find(p => p.num === n);
    const r1_1 = pOf("R1","1"), r1_2 = pOf("R1","2");
    const r2_1 = pOf("R2","1"), r2_2 = pOf("R2","2");
    const r3_1 = pOf("R3","1"), r3_2 = pOf("R3","2");
    const r4_1 = pOf("R4","1"), r4_2 = pOf("R4","2");
    const nt1_1 = pOf("NT1","1"), nt1_2 = pOf("NT1","2");
    const nt2_1 = pOf("NT2","1"), nt2_2 = pOf("NT2","2");
    const nt3_1 = pOf("NT3","1"), nt3_2 = pOf("NT3","2");

    // Wide NET_W1 (1.50mm): R1.1 (top) -> NT1.1 (left) -> down to NT2.1 (bottom of NT2) -> via -> Bottom -> NT3.1 (right of flipped NT3)
    const trunkX = 1420;
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, r1_1.x, r1_1.y, trunkX, r1_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, r1_1.y, trunkX, nt1_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, nt1_1.y, nt1_1.x, nt1_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, nt1_1.y, trunkX, nt2_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, nt2_1.y, nt2_1.x, nt2_1.y, 1.50 * MM);
    // Via to Bottom for NT3.1
    const viaX = 1420, viaY = 1220;
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, nt2_1.y, viaX, viaY, 1.50 * MM);
    await eda.pcb_PrimitiveVia.create("NET_W1", viaX, viaY, 0.30 * MM, 0.65 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, viaX, viaY, viaX, 1100, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, viaX, 1100, nt3_1.x, 1100, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, nt3_1.x, 1100, nt3_1.x, nt3_1.y, 1.50 * MM);

    // Thin branches (0.20mm):
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, nt1_2.x, nt1_2.y, r2_1.x, nt1_2.y, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, r2_1.x, nt1_2.y, r2_1.x, r2_1.y, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T2", 1, nt2_2.x, nt2_2.y, nt2_2.x, 1720, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T2", 1, nt2_2.x, 1720, r3_1.x, 1720, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T2", 1, r3_1.x, 1720, r3_1.x, r3_1.y, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, nt3_2.x, nt3_2.y, nt3_2.x, 1340, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, nt3_2.x, 1340, r4_1.x, 1340, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, r4_1.x, 1340, r4_1.x, r4_1.y, 0.20 * MM);

    // Connect GND pads via Top & Bottom GND pours + 2 GND vias!
    await eda.pcb_PrimitiveVia.create("GND", 2350, 2050, 0.30 * MM, 0.60 * MM);
    await eda.pcb_PrimitiveVia.create("GND", 2350, 1220, 0.30 * MM, 0.60 * MM);
    const gndPoly = eda.pcb_MathPolygon.createPolygon([1060, 1060, "L", 2850, 1060, 2850, 2320, 1060, 2320, 1060, 1060]);
    await eda.pcb_PrimitivePour.create("GND", 1, gndPoly);
    await eda.pcb_PrimitivePour.create("GND", 2, gndPoly);

    await eda.pcb_Document.save();
    await sleep(1000);

    // NOW: Patch ONLY the EMBEDDED footprint FILLs inside NT1, NT2, NT3!
    // Map component primitiveId -> [net1, net2]
    const netsByCompId = {};
    for (const ref of ["NT1", "NT2", "NT3"]) {
      const p1 = pOf(ref, "1"), p2 = pOf(ref, "2");
      netsByCompId[padInfo[ref].id] = [p1.net, p2.net];
    }

    const rawRouted = String(await eda.sys_FileManager.getDocumentSource() || "");
    let patchedEmbedded = 0;
    const patchedDetails = [];
    const patchedSrc = rawRouted.split(/\\r?\\n/).map(line => {
      if (line.startsWith('{"type":"FILL"')) {
        const parts = line.split("||");
        if (parts.length === 2) {
          const head = JSON.parse(parts[0]);
          const body = JSON.parse(parts[1].replace(/\\|$/, ""));
          const ownerId = body.parentId || body.groupId || head.parentId;
          const targetNets = netsByCompId[ownerId];
          if (targetNets && (body.layerId === 1 || body.layerId === 2)) {
            body.isBridgingCopper = true;
            body.networkList = targetNets;
            body.netName = "";
            body.preNet = "";
            patchedEmbedded++;
            patchedDetails.push({ fillId: head.id, ownerId, layerId: body.layerId, targetNets });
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

    const drcAfterEmbedPatch = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

    // SAFETY VALVE TEST: short GND track across NT3 (Bottom Layer 2 embedded bridge)
    const badGnd = await eda.pcb_PrimitiveLine.create("GND", 2, (nt3_1.x + nt3_2.x)/2, nt3_1.y - 30, (nt3_1.x + nt3_2.x)/2, nt3_1.y + 30, 10);
    await sleep(400);
    const drcSafetyValve = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.cat === "Clearance Error" || x.cat === "Short Circuit");
    await eda.pcb_PrimitiveLine.delete(badGnd.getState_PrimitiveId());

    // NEGATIVE CONTROL TEST: illegal 0.20mm track on NET_W1
    const badThin = await eda.pcb_PrimitiveLine.create("NET_W1", 1, trunkX, 2150, trunkX + 100, 2150, 0.20 * MM);
    await sleep(400);
    const drcNegControl = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.rule === "TRK_WIDE");
    await eda.pcb_PrimitiveLine.delete(badThin.getState_PrimitiveId());
    await eda.pcb_Document.save();
    await sleep(800);

    // Export BOM, CPL, Gerber (on the CLEAN state!)
    let pcbBomCsv = null, cplB64 = null, gerberB64 = null;
    try { pcbBomCsv = await readText(await eda.pcb_ManufactureData.getBomFile("s0_6_bom", "csv")); } catch (e) { pcbBomCsv = "ERR:"+e?.message; }
    try { const b = await eda.pcb_ManufactureData.getPickAndPlaceFile("s0_6_cpl"); if (b) cplB64 = await toB64(b); } catch {}
    try { const b = await eda.pcb_ManufactureData.getGerberFile("s0_6_gerber"); if (b) gerberB64 = await toB64(b); } catch {}

    // BONUS MOVE + ROTATE FOLLOW TEST:
    // Move NT1 by (+50, +50) and check if the embedded isBridgingCopper FILL moved WITH NT1 and kept isBridgingCopper=true!
    let moveFollowCheck = null;
    try {
      const nt1Before = String(await eda.sys_FileManager.getDocumentSource() || "").split(/\\r?\\n/).find(l => l.startsWith('{"type":"FILL"') && l.includes(padInfo.NT1.id));
      await eda.pcb_PrimitiveComponent.modify(padInfo.NT1.id, { x: 1700, y: 2100 });
      await eda.pcb_Document.save();
      await sleep(800);
      const nt1After = String(await eda.sys_FileManager.getDocumentSource() || "").split(/\\r?\\n/).find(l => l.startsWith('{"type":"FILL"') && l.includes(padInfo.NT1.id));
      moveFollowCheck = {
        moved: nt1Before !== nt1After,
        keptBridgeFlag: Boolean(nt1After && nt1After.includes('"isBridgingCopper":true')),
        keptNetList: Boolean(nt1After && nt1After.includes('"NET_W1"') && nt1After.includes('"NET_T1"')),
        nt1Before: nt1Before?.slice(0, 300),
        nt1After: nt1After?.slice(0, 300),
      };
    } catch (e) {
      moveFollowCheck = { err: String(e?.message || e) };
    }

    return {
      allLibs,
      embedDev: { name: embedDev.name, uuid: embedDev.uuid, lib: embedDev.libraryUuid },
      schDefaults: { NT1: NT1.defaults, NT2: NT2.defaults, NT3: NT3.defaults },
      fillLinesBeforeCount: fillLinesBefore.length,
      fillLinesBeforeSample: fillLinesBefore.slice(0, 5),
      drcBeforePatch,
      patchedEmbedded,
      patchedDetails,
      drcAfterEmbedPatch,
      drcSafetyValve,
      drcNegControl,
      moveFollowCheck,
      pcbBomCsv,
      schPngB64, cplB64, gerberB64,
    };
    `,
    {},
    120000
  );

  if (res.schPngB64) fs.writeFileSync(path.join(SPIKE_DIR, "s0_6_sch.png"), Buffer.from(res.schPngB64, "base64"));
  if (res.cplB64) fs.writeFileSync(path.join(SPIKE_DIR, "s0_6_cpl.xlsx"), Buffer.from(res.cplB64, "base64"));
  if (res.gerberB64) fs.writeFileSync(path.join(SPIKE_DIR, "s0_6_gerber.zip"), Buffer.from(res.gerberB64, "base64"));

  const clean = { ...res, schPngB64: undefined, cplB64: undefined, gerberB64: undefined };
  fs.writeFileSync(OUT_JSON, JSON.stringify(clean, null, 2) + "\n", "utf8");
  console.log("[S0-6] Saved:", OUT_JSON);
  console.log("schDefaults:", res.schDefaults);
  console.log("patchedEmbedded:", res.patchedEmbedded, res.patchedDetails);
  console.log("drcBeforePatch count:", res.drcBeforePatch?.length);
  console.log("drcAfterEmbedPatch:", res.drcAfterEmbedPatch);
  console.log("drcSafetyValve:", res.drcSafetyValve);
  console.log("drcNegControl:", res.drcNegControl);
  console.log("moveFollowCheck:", res.moveFollowCheck);
  console.log("pcbBomCsv:\n" + res.pcbBomCsv);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-6] Closed isolated CLI session.");
}
