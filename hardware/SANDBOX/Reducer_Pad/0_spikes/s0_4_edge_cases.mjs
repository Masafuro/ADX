#!/usr/bin/env node
/**
 * Phase 0 Spike S0-4:
 * Verify all remaining PCB/Manufacturing edge cases deterministically in an isolated project:
 *  1. CPL (Pick & Place) & PCB BOM exclusion when addIntoBom=false, addIntoPcb=true
 *  2. Rotation (0°, 90°, 180°) and BOTTOM Layer (Layer 2) flipped Reducer Pad with isBridgingCopper
 *  3. Interaction with BOTH:
 *     - Different-net Copper Pour (Top & Bottom GND pours covering the Reducer Pads)
 *     - Same-net Copper Pour (Top NET_W1 pour merging into Wide side of Reducer Pad)
 *  4. Side-effect check: Does setDocumentSource() reset NetClass / Safe Spacing / Region Rules?
 *  5. Safety valve: 3rd-net short into Bottom-layer bridge copper MUST still trigger DRC Clearance Error!
 *  6. Gerber verification: .GTL, .GBL, .GTS, .GBS, .GTP, .GBP
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_4_edge_cases.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 90000) {
  console.log(`[S0-4] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_4_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-4] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-4] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    "Full PCB Edge Cases (Rotation/Bottom/Pours/RegionRule/CPL/Gerber)",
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

    const tag = Date.now().toString().slice(-5);
    const projUuid = await eda.dmt_Project.createProject(
      "Sandbox_ReducerPad_Edge_" + tag,
      "sandbox-reducerpad-edge-" + tag,
      undefined, undefined, "Phase 0 Spike S0-4 Edge Cases",
      undefined, EDMT_ProjectFileFormat.EPRJ3
    );
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const sysLib = await eda.lib_LibrariesList.getSystemLibraryUuid();
    const c17477 = (await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 2))[0];
    const devObj = { libraryType: "3", libraryUuid: c17477.libraryUuid, uuid: c17477.uuid };

    // Build SCH: R1 (BOM=true), R2 (BOM=true), NT1 (Top 0°, BOM=false), NT2 (Top 90°, BOM=false), NT3 (Bottom 180°, BOM=false)
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(1200);

    const place = async (ref, x, y, bom) => {
      const c = await eda.sch_PrimitiveComponent.create(devObj, x, y, undefined, 0, false, bom, true);
      const pid = c.getState_PrimitiveId();
      await eda.sch_PrimitiveComponent.modify(pid, { designator: ref, addIntoBom: bom, addIntoPcb: true });
      const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const pins = {};
      for (const p of ps) pins[String(p.getState_PinNumber?.())] = { x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()) };
      return { pid, pins };
    };

    const R1  = await place("R1",  250, 520, true);
    const R2  = await place("R2",  250, 440, true);
    const R3  = await place("R3",  250, 360, true);
    const NT1 = await place("NT1", 450, 520, false);
    const NT2 = await place("NT2", 450, 440, false);
    const NT3 = await place("NT3", 450, 360, false);

    const w = (x1,y1,x2,y2,n) => eda.sch_PrimitiveWire.create([[x1,y1,x2,y2]], n);
    await w(R1.pins["1"].x, R1.pins["1"].y, R1.pins["1"].x - 30, R1.pins["1"].y, "NET_W1");
    await w(R1.pins["2"].x, R1.pins["2"].y, R1.pins["2"].x + 30, R1.pins["2"].y, "GND");
    await w(R2.pins["1"].x, R2.pins["1"].y, R2.pins["1"].x - 30, R2.pins["1"].y, "NET_T1");
    await w(R2.pins["2"].x, R2.pins["2"].y, R2.pins["2"].x + 30, R2.pins["2"].y, "GND");
    await w(R3.pins["1"].x, R3.pins["1"].y, R3.pins["1"].x - 30, R3.pins["1"].y, "NET_T3");
    await w(R3.pins["2"].x, R3.pins["2"].y, R3.pins["2"].x + 30, R3.pins["2"].y, "GND");

    for (const [nt, wn, tn] of [[NT1,"NET_W1","NET_T1"], [NT2,"NET_W1","NET_T2"], [NT3,"NET_W1","NET_T3"]]) {
      await w(nt.pins["1"].x, nt.pins["1"].y, nt.pins["1"].x - 30, nt.pins["1"].y, wn);
      await w(nt.pins["2"].x, nt.pins["2"].y, nt.pins["2"].x + 30, nt.pins["2"].y, tn);
    }
    // Terminate NET_T2 on R2? No, add a 4th resistor R4 on NET_T2 -> GND so 0 unconnected pins!
    const R4 = await place("R4", 250, 280, true);
    await w(R4.pins["1"].x, R4.pins["1"].y, R4.pins["1"].x - 30, R4.pins["1"].y, "NET_T2");
    await w(R4.pins["2"].x, R4.pins["2"].y, R4.pins["2"].x + 30, R4.pins["2"].y, "GND");

    await eda.sch_Document.save();
    await sleep(1500);

    // Open PCB & importChanges
    const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(1800);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    // Board outline 45 x 30 mm
    const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2772, 1000, 2772, 2181, 1000, 2181, 1000, 1000]);
    await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

    // Layout:
    //  NT1: Top (layer=1), 0°
    //  NT2: Top (layer=1), 90°
    //  NT3: BOTTOM (layer=2), 180° (flipped!)
    const layout = {
      R1:  { layer: 1, x: 1200, y: 1850, rotation: 0 },
      NT1: { layer: 1, x: 1550, y: 1850, rotation: 0 },
      R2:  { layer: 1, x: 1950, y: 1850, rotation: 0 },
      NT2: { layer: 1, x: 1550, y: 1520, rotation: 90 },
      R4:  { layer: 1, x: 1950, y: 1520, rotation: 0 },
      NT3: { layer: 2, x: 1550, y: 1200, rotation: 180 },
      R3:  { layer: 2, x: 1950, y: 1200, rotation: 0 },
    };
    const ntCompIds = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const cid = c.getState_PrimitiveId();
      if (layout[ref]) await eda.pcb_PrimitiveComponent.modify(cid, layout[ref]);
      if (/^NT/.test(ref)) ntCompIds[ref] = cid;
    }
    await sleep(800);

    // Modify NT1..NT3 pads into asymmetric solder-mask-covered zero-paste pads
    for (const [ref, cid] of Object.entries(ntCompIds)) {
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(cid);
      for (const p of ps) {
        const pid = p.getState_PrimitiveId();
        const num = String(p.getState_PadNumber?.());
        const newPad = num === "1" ? ["RECT", 24, 59.055, 0] : ["RECT", 16, 7.874, 0];
        await eda.pcb_PrimitivePad.modify(pid, {
          pad: newPad,
          solderMaskAndPasteMaskExpansion: {
            topSolderMask: -3937, bottomSolderMask: -3937, topPasteMask: -3937, bottomPasteMask: -3937
          }
        });
      }
    }
    await sleep(600);

    // Re-read live pads (to verify exact Bottom-layer coordinates & layers!)
    const padInfo = {};
    for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
      const ref = c.getState_Designator();
      const ps = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      padInfo[ref] = {
        layer: c.getState_Layer?.(), x: snap(c.getState_X?.()), y: snap(c.getState_Y?.()), rot: c.getState_Rotation?.(),
        pads: (ps || []).map(p => ({
          num: String(p.getState_PadNumber?.()), net: String(p.getState_Net?.() || ""),
          layer: p.getState_Layer?.(), x: snap(p.getState_X?.()), y: snap(p.getState_Y?.()),
        }))
      };
    }

    // Configure NetClasses + Safe Spacing + a Region Rule to test setDocumentSource() side-effect!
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

    // Add a Region Rule to verify if setDocumentSource() resets Region Rules!
    let regionCreated = false, regionRulesBefore = null;
    try {
      const regPoly = eda.pcb_MathPolygon.createPolygon([2200, 1200, "L", 2600, 1200, 2600, 1600, 2200, 1600, 2200, 1200]);
      if (eda.pcb_PrimitiveRegion?.create) {
        await eda.pcb_PrimitiveRegion.create(regPoly, [1], "TEST_REG_1");
        regionCreated = true;
      }
    } catch {}
    try {
      if (eda.pcb_Drc.getRegionRules) regionRulesBefore = await eda.pcb_Drc.getRegionRules();
    } catch (e) { regionRulesBefore = "ERR:" + e?.message; }

    // Route all nets cleanly (Top + Via to Bottom!)
    const MM = 39.3701;
    const pOf = (ref, n) => padInfo[ref].pads.find(p => p.num === n);
    const r1_1 = pOf("R1","1"), r1_2 = pOf("R1","2");
    const r2_1 = pOf("R2","1"), r2_2 = pOf("R2","2");
    const r3_1 = pOf("R3","1"), r3_2 = pOf("R3","2");
    const r4_1 = pOf("R4","1"), r4_2 = pOf("R4","2");
    const nt1_1 = pOf("NT1","1"), nt1_2 = pOf("NT1","2");
    const nt2_1 = pOf("NT2","1"), nt2_2 = pOf("NT2","2");
    const nt3_1 = pOf("NT3","1"), nt3_2 = pOf("NT3","2");

    // Wide NET_W1 (1.50mm): R1.1 -> NT1.1 -> NT2.1 -> Via -> Bottom -> NT3.1
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, r1_1.x, r1_1.y, nt1_1.x, nt1_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, nt1_1.x, nt1_1.y, nt1_1.x, nt2_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, nt1_1.x, nt2_1.y, nt2_1.x, nt2_1.y, 1.50 * MM);
    const viaX = 1350, viaY = 1200;
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, nt1_1.x, nt2_1.y, viaX, nt2_1.y, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 1, viaX, nt2_1.y, viaX, viaY, 1.50 * MM);
    await eda.pcb_PrimitiveVia.create("NET_W1", viaX, viaY, 0.30 * MM, 0.65 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, viaX, viaY, viaX, 1100, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, viaX, 1100, nt3_1.x, 1100, 1.50 * MM);
    await eda.pcb_PrimitiveLine.create("NET_W1", 2, nt3_1.x, 1100, nt3_1.x, nt3_1.y, 1.50 * MM);

    // Thin branches (0.20mm):
    await eda.pcb_PrimitiveLine.create("NET_T1", 1, nt1_2.x, nt1_2.y, r2_1.x, r2_1.y, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T2", 1, nt2_2.x, nt2_2.y, r4_1.x, nt2_2.y, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T2", 1, r4_1.x, nt2_2.y, r4_1.x, r4_1.y, 0.20 * MM);
    // Bottom thin branch NT3.2 -> R3.1 (on Layer 2!)
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, nt3_2.x, nt3_2.y, nt3_2.x, 1320, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, nt3_2.x, 1320, r3_1.x, 1320, 0.20 * MM);
    await eda.pcb_PrimitiveLine.create("NET_T3", 2, r3_1.x, 1320, r3_1.x, r3_1.y, 0.20 * MM);

    // Connect GND pads via Top & Bottom GND pours + 1 GND via!
    await eda.pcb_PrimitiveVia.create("GND", 2100, 1520, 0.30 * MM, 0.60 * MM);

    // Create Same-net Copper Pour (NET_W1 on Top around R1.1..NT1.1) AND Different-net Copper Pour (GND on Top & Bottom covering NT2 & NT3)!
    const w1PourPoly = eda.pcb_MathPolygon.createPolygon([1100, 1750, "L", 1545, 1750, 1545, 1980, 1100, 1980, 1100, 1750]);
    await eda.pcb_PrimitivePour.create("NET_W1", 1, w1PourPoly);
    const gndTopPoly = eda.pcb_MathPolygon.createPolygon([1050, 1050, "L", 2200, 1050, 2200, 2050, 1050, 2050, 1050, 1050]);
    await eda.pcb_PrimitivePour.create("GND", 1, gndTopPoly);
    await eda.pcb_PrimitivePour.create("GND", 2, gndTopPoly);

    // Create trapezoid bridge copper FILLs for NT1 (Top 0°), NT2 (Top 90°), NT3 (Bottom 180°)!
    const makeTrapezoidPoly = (p1, p2, w1Mil, w2Mil) => {
      const dx = p2.x - p1.x, dy = p2.y - p1.y;
      const len = Math.hypot(dx, dy) || 1;
      const nx = -dy / len, ny = dx / len;
      const h1 = w1Mil / 2, h2 = w2Mil / 2;
      return [
        snap(p1.x + nx * h1), snap(p1.y + ny * h1), "L",
        snap(p2.x + nx * h2), snap(p2.y + ny * h2),
        snap(p2.x - nx * h2), snap(p2.y - ny * h2),
        snap(p1.x - nx * h1), snap(p1.y - ny * h1),
        snap(p1.x + nx * h1), snap(p1.y + ny * h1),
      ];
    };
    const createdFills = [];
    for (const ref of ["NT1", "NT2", "NT3"]) {
      const p1 = pOf(ref, "1"), p2 = pOf(ref, "2");
      const layer = padInfo[ref].layer;
      const poly = eda.pcb_MathPolygon.createPolygon(makeTrapezoidPoly(p1, p2, 59.055, 7.874));
      const f = await eda.pcb_PrimitiveFill.create(layer, poly, p1.net, 0, 1, false);
      createdFills.push({ ref, id: f.getState_PrimitiveId(), nets: [p1.net, p2.net], layer });
    }
    await eda.pcb_Document.save();
    await sleep(800);

    // Patch isBridgingCopper=true & networkList via setDocumentSource
    const idToNets = Object.fromEntries(createdFills.map(x => [x.id, x.nets]));
    const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
    let patchedCount = 0;
    const patchedSrc = rawBefore.split(/\\r?\\n/).map(line => {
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

    // Check DRC (Top 0°, Top 90°, Bottom 180°, Top NET_W1 pour, Top/Bottom GND pours!)
    const drcClean = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

    // Check NetRules & RegionRules preservation after setDocumentSource!
    const cfgAfter = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const netRulesAfter = await eda.pcb_Drc.getNetRules();
    let regionRulesAfter = null;
    try {
      if (eda.pcb_Drc.getRegionRules) regionRulesAfter = await eda.pcb_Drc.getRegionRules();
    } catch (e) { regionRulesAfter = "ERR:" + e?.message; }

    // Safety valve test on BOTTOM layer NT3: inject GND track touching NT3 bridge center!
    const badGnd = await eda.pcb_PrimitiveLine.create("GND", 2, (nt3_1.x + nt3_2.x)/2, nt3_1.y - 40, (nt3_1.x + nt3_2.x)/2, nt3_1.y + 40, 10);
    await sleep(400);
    const drcBottomShort = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter(x => x.cat === "Clearance Error" || x.cat === "Short Circuit");
    await eda.pcb_PrimitiveLine.delete(badGnd.getState_PrimitiveId());
    await sleep(400);
    await eda.pcb_Document.save();

    // Export BOM, CPL, Gerber!
    let schBomCsv = null, pcbBomCsv = null, cplBlob = null, cplB64 = null, gerberBlob = null, gerberB64 = null;
    try { schBomCsv = await readText(await eda.sch_ManufactureData.getBomFile("s0_4_sch_bom", "csv")); } catch (e) { schBomCsv = "ERR:" + e?.message; }
    try { pcbBomCsv = await readText(await eda.pcb_ManufactureData.getBomFile("s0_4_pcb_bom", "csv")); } catch (e) { pcbBomCsv = "ERR:" + e?.message; }
    try { cplBlob = await eda.pcb_ManufactureData.getPickAndPlaceFile("s0_4_cpl"); if (cplBlob) cplB64 = await toB64(cplBlob); } catch (e) { cplBlob = { err: String(e?.message || e) }; }
    try { gerberBlob = await eda.pcb_ManufactureData.getGerberFile("s0_4_gerber"); if (gerberBlob) gerberB64 = await toB64(gerberBlob); } catch (e) { gerberBlob = { err: String(e?.message || e) }; }

    return {
      padInfo, createdFills, patchedCount,
      drcClean, drcBottomShort,
      rulesCheck: {
        hasTrkWideAfter: Boolean(cfgAfter.config.Physics.Track["TRK_WIDE"]),
        wideClassAfter: netRulesAfter.find(x => x.name === "WIDE_CLS") || null,
        regionCreated, regionRulesBefore, regionRulesAfter,
      },
      schBomCsv, pcbBomCsv,
      cplMeta: cplBlob && !cplBlob.err ? { name: cplBlob.name, size: cplBlob.size } : cplBlob,
      cplB64,
      gerberMeta: gerberBlob && !gerberBlob.err ? { name: gerberBlob.name, size: gerberBlob.size } : gerberBlob,
      gerberB64,
    };
    `,
    {},
    90000
  );

  if (res.cplB64) fs.writeFileSync(path.join(SPIKE_DIR, "s0_4_cpl.xlsx"), Buffer.from(res.cplB64, "base64"));
  if (res.gerberB64) fs.writeFileSync(path.join(SPIKE_DIR, "s0_4_gerber.zip"), Buffer.from(res.gerberB64, "base64"));

  const clean = { ...res, cplB64: undefined, gerberB64: undefined };
  fs.writeFileSync(OUT_JSON, JSON.stringify(clean, null, 2) + "\n", "utf8");
  console.log("[S0-4] Saved:", OUT_JSON);
  console.log("patchedCount:", res.patchedCount);
  console.log("drcClean:", res.drcClean);
  console.log("drcBottomShort:", res.drcBottomShort);
  console.log("rulesCheck:", JSON.stringify(res.rulesCheck, null, 2));
  console.log("pcbBomCsv:\n" + res.pcbBomCsv);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-4] Closed isolated CLI session.");
}
