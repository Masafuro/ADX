#!/usr/bin/env node
/**
 * Phase 5 (Step 0 / P5-0): Apply & Prove 3 Local Fanout Region Rules (CONSTRAINT, ruleType=[9])
 *
 * Strictly preserves all 8 locked ADX 8858 §3.1 Prohibited Areas, all 5 locked mechanical anchors,
 * all 70 component placements, and all Phase 3 global rules (9 NetClasses, DIFF_USB_COM, Via >= 0.30mm).
 *
 * Creates 3 surgical Top-Layer CONSTRAINT Region Rules:
 *   1. U301_FANOUT : [41.00..46.00] x [32.35..37.65] -> Safe Spacing = CLR_SIG_STD (0.40mm QFN fanout)
 *   2. U101_FANOUT : [68.90..72.10] x [21.10..24.50] -> Track = TRK_U101_FANOUT (min 0.30mm) + CLR_SIG_STD (<=0.50mm past U101 pads)
 *   3. J101_FANOUT : [68.80..73.20] x [ 6.90.. 8.63] -> Track = TRK_J101_FANOUT (min 0.70mm) + CLR_POWER_2A (<=0.50mm past J101.A9/B9 pads)
 *
 * Runs Positive Control (all 3 exits -> 0 DRC errors) + Negative Control (outside regions -> global
 * CLR_ANALOG_SENSE and TRK_POWER_2A violations caught), removes all test tracks, saves PCB cleanly,
 * and writes 5_route/p5_0_fanout_proof.json.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_DIR = path.join(ROOT, "5_route");
const OUT_PATH = path.join(OUT_DIR, "p5_0_fanout_proof.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const projectName = projectRef.projectName || projectRef.project;

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_p5_0_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const candSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && String(s.title || s.path || "").includes(projectName)
);

let targetSession = null;
let openedCli = false;
let mode = null;

for (const us of candSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      mode = "live_user_gui";
      break;
    }
  } catch {}
}

if (!targetSession) {
  console.log(`[MCP] Opening isolated CLI session for ${projectName}...`);
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  if (!targetSession) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
  openedCli = true;
  mode = "isolated_cli";
  await new Promise((r) => setTimeout(r, 2500));
} else {
  console.log(`[COLLAB] Applying 3 local fanout Region Rules live on session ${targetSession} (preserving viewport, 8858 Prohibited Areas & locked parts)...`);
}

try {
  const res = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;
    const { openedCli, projectUuid, pcbUuid } = INPUT;

    if (openedCli) {
      await eda.dmt_Project.openProject(projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(pcbUuid);
      await sleep(3000);
    }

    const summarizeNonConn = (raw) => {
      const out = [];
      for (const cat of (raw || [])) {
        if (cat.name === "Connection Error") continue;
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

    // 1. Add TRK_U101_FANOUT (min=0.30mm) & TRK_J101_FANOUT (min=0.70mm) to current DRC rule configuration
    const curCfg = await eda.pcb_Drc.getCurrentRuleConfiguration();
    const cfg = JSON.parse(JSON.stringify(curCfg));
    cfg.config.Physics.Track["TRK_U101_FANOUT"] = {
      editName: "TRK_U101_FANOUT",
      unit: "mm",
      isSetDefault: false,
      form: { status: 1, data: { "1": { minValue: 0.30, defaultValue: 0.30, maxValue: 5.0 } } },
    };
    cfg.config.Physics.Track["TRK_J101_FANOUT"] = {
      editName: "TRK_J101_FANOUT",
      unit: "mm",
      isSetDefault: false,
      form: { status: 1, data: { "1": { minValue: 0.70, defaultValue: 1.00, maxValue: 5.0 } } },
    };
    const overwriteCfgOk = await eda.pcb_Drc.overwriteCurrentRuleConfiguration(cfg.config);
    try { await eda.pcb_Drc.saveRuleConfiguration(cfg.config, "ADX_CORE_U_v3_2L_1oz", true); } catch {}

    // 2. Delete ONLY prior CONSTRAINT regions (ruleType includes 9) — STRICTLY PRESERVE ALL 8 PROHIBIT REGIONS!
    const existingRegs = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const oldConstraintIds = [];
    let preservedProhibitCount = 0;
    for (const rg of existingRegs) {
      const rt = rg.getState_RuleType?.() || [];
      if (Array.isArray(rt) && rt.includes(9)) {
        oldConstraintIds.push(rg.getState_PrimitiveId());
      } else {
        preservedProhibitCount++;
      }
    }
    if (oldConstraintIds.length > 0) {
      await eda.pcb_PrimitiveRegion.delete(oldConstraintIds);
    }

    const mkRect = (x1mm, y1mm, x2mm, y2mm) => {
      const x1 = snap(x1mm * MM), y1 = snap(y1mm * MM), x2 = snap(x2mm * MM), y2 = snap(y2mm * MM);
      return eda.pcb_MathPolygon.createPolygon([x1, y1, "L", x2, y1, x2, y2, x1, y2, x1, y1]);
    };

    const regionSpecs = [
      { name: "U301_FANOUT", box: [41.00, 32.35, 46.00, 37.65], spacing: "CLR_SIG_STD",  track: null },
      { name: "U101_FANOUT", box: [68.90, 21.10, 72.10, 24.50], spacing: "CLR_SIG_STD",  track: "TRK_U101_FANOUT" },
      { name: "J101_FANOUT", box: [68.80,  6.90, 73.20,  8.63], spacing: "CLR_POWER_2A", track: "TRK_J101_FANOUT" },
    ];

    const createdRegions = [];
    for (const sp of regionSpecs) {
      const poly = mkRect(...sp.box);
      const rg = await eda.pcb_PrimitiveRegion.create(1, poly, [9], sp.name, 10);
      const rid = rg.getState_PrimitiveId();
      let locked = false;
      try {
        await eda.pcb_PrimitiveRegion.modify(rid, { primitiveLock: true });
        const rb = await eda.pcb_PrimitiveRegion.get(rid);
        locked = Boolean(rb?.getState_PrimitiveLock?.());
      } catch {}
      createdRegions.push({ name: sp.name, id: rid, box_mm: sp.box, locked });
    }

    // 3. Bind Safe Spacing & Track rules to each CONSTRAINT region
    const rrBefore = await eda.pcb_Drc.getRegionRules();
    const rrUpdated = JSON.parse(JSON.stringify(rrBefore));
    const specByName = Object.fromEntries(regionSpecs.map((s) => [s.name, s]));
    for (const rr of rrUpdated) {
      const sp = specByName[rr.constraintName] || specByName[rr.name] || specByName[rr.regionName];
      if (!sp) continue;
      if (sp.spacing && ("Safe Spacing" in rr)) rr["Safe Spacing"] = sp.spacing;
      if (sp.track) {
        if ("Track" in rr) rr["Track"] = sp.track;
        else if ("Line Width" in rr) rr["Line Width"] = sp.track;
        else rr["Track"] = sp.track;
      }
    }
    const overwriteRegionOk = await eda.pcb_Drc.overwriteRegionRules(rrUpdated);
    const rrAfter = await eda.pcb_Drc.getRegionRules();

    // 4. Positive + Negative Control Live DRC Tests (all test tracks deleted in finally{}!)
    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const getPins = async (ref) => {
      const c = comps.find((x) => x.getState_Designator() === ref);
      return (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId())) || [];
    };
    const u301Pins = await getPins("U301");
    const u101Pins = await getPins("U101");
    const j101Pins = await getPins("J101");

    const p7 = u301Pins.find((p) => String(p.getState_PadNumber()) === "7");
    const p8 = u301Pins.find((p) => String(p.getState_PadNumber()) === "8");
    const u101p5 = u101Pins.find((p) => String(p.getState_PadNumber()) === "5");
    const j101b9 = j101Pins.find((p) => String(p.getState_PadNumber()) === "B9");

    const tempIds = [];
    let posCtrlDrc = [];
    let negCtrlAnalogDrc = [];
    let negCtrlPower2aDrc = [];
    try {
      // Positive Control 1: U301 P7 (0.15mm) & P8 (0.18mm) 45deg fanout inside U301_FANOUT
      const yExit = snap(p7.getState_Y() - 0.45 * MM);
      const yFan  = snap(yExit - 0.55 * MM);
      const l7a = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), p7.getState_Y(), p7.getState_X(), yExit, snap(0.15 * MM));
      const l7b = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), yExit, snap(p7.getState_X() - 0.55 * MM), yFan, snap(0.15 * MM));
      const l8a = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), p8.getState_Y(), p8.getState_X(), yExit, snap(0.18 * MM));
      const l8b = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), yExit, snap(p8.getState_X() + 0.55 * MM), yFan, snap(0.18 * MM));

      // Positive Control 2: U101 P5 (USB_POW_VBUS) 0.30mm exit inside U101_FANOUT (Y=22.80 -> 21.30mm)
      const lu101 = await eda.pcb_PrimitiveLine.create("USB_POW_VBUS", 1, u101p5.getState_X(), u101p5.getState_Y(), u101p5.getState_X(), snap(21.30 * MM), snap(0.30 * MM));

      // Positive Control 3: J101 B9 (USB_POW_VBUS) 0.70mm exit inside J101_FANOUT (Y=7.526 -> 8.50mm)
      const lj101 = await eda.pcb_PrimitiveLine.create("USB_POW_VBUS", 1, j101b9.getState_X(), j101b9.getState_Y(), j101b9.getState_X(), snap(8.50 * MM), snap(0.70 * MM));

      for (const l of [l7a, l7b, l8a, l8b, lu101, lj101]) if (l) tempIds.push(l.getState_PrimitiveId());
      posCtrlDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));

      // Negative Control 1: Analog spacing 0.25mm OUTSIDE U301_FANOUT (at Y=29.5mm)
      const ny = snap(29.5 * MM);
      const n1 = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, snap(45.5 * MM), ny, snap(47.5 * MM), ny, snap(0.18 * MM));
      const n2 = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, snap(45.5 * MM), snap(ny - 0.415 * MM), snap(47.5 * MM), snap(ny - 0.415 * MM), snap(0.15 * MM));
      const neg1Ids = [n1, n2].filter(Boolean).map((x) => x.getState_PrimitiveId());
      tempIds.push(...neg1Ids);
      negCtrlAnalogDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));
      await eda.pcb_PrimitiveLine.delete(neg1Ids);

      // Negative Control 2: USB_POW_VBUS 0.80mm (< 1.20mm!) OUTSIDE U101_FANOUT & J101_FANOUT (at Y=11.5mm)
      const n3 = await eda.pcb_PrimitiveLine.create("USB_POW_VBUS", 1, snap(70.0 * MM), snap(11.5 * MM), snap(72.0 * MM), snap(11.5 * MM), snap(0.80 * MM));
      const neg2Ids = [n3].filter(Boolean).map((x) => x.getState_PrimitiveId());
      tempIds.push(...neg2Ids);
      negCtrlPower2aDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));
    } finally {
      const remaining = (await eda.pcb_PrimitiveLine?.getAll?.()) || [];
      const toDel = remaining.filter((l) => tempIds.includes(l.getState_PrimitiveId())).map((l) => l.getState_PrimitiveId());
      if (toDel.length > 0) await eda.pcb_PrimitiveLine.delete(toDel);
    }

    await eda.pcb_Document.save();
    await sleep(1000);

    // Final clean state verification
    const finalRegions = (await eda.pcb_PrimitiveRegion?.getAll?.()) || [];
    const finalTracks = ((await eda.pcb_PrimitiveLine?.getAll?.()) || []).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const finalVias = (await eda.pcb_PrimitiveVia?.getAll?.()) || [];
    const finalDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));

    return {
      overwriteCfgOk,
      preservedProhibitCount,
      createdRegions,
      rrBefore,
      overwriteRegionOk,
      rrAfter,
      posCtrlDrcCount: posCtrlDrc.length,
      posCtrlDrc,
      negCtrlAnalogDrcCount: negCtrlAnalogDrc.length,
      negCtrlAnalogDrc,
      negCtrlPower2aDrcCount: negCtrlPower2aDrc.length,
      negCtrlPower2aDrc,
      finalState: {
        totalRegions: finalRegions.length,
        copperTrackCount: finalTracks.length,
        viaCount: finalVias.length,
        liveNonConnDrcErrorCount: finalDrc.length,
        finalDrc,
      },
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  const proof = {
    schema_version: "1.0",
    appliedAt: new Date().toISOString(),
    mode,
    project: projectName,
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    result: res,
  };
  fs.writeFileSync(OUT_PATH, JSON.stringify(proof, null, 2) + "\n", "utf8");

  console.log(`=== P5-0 LOCAL FANOUT REGION RULES PROOF (mode=${mode}) ===`);
  console.log(`overwriteCfgOk=${res.overwriteCfgOk} | overwriteRegionOk=${res.overwriteRegionOk} | preservedProhibit=${res.preservedProhibitCount}/8 | totalRegions=${res.finalState.totalRegions}/11`);
  console.log("rrAfter:", JSON.stringify(res.rrAfter));
  console.log(`Positive Control (U301+U101+J101 inside fanout regions, expect 0): ${res.posCtrlDrcCount}`);
  if (res.posCtrlDrcCount > 0) console.log("  POS ERR:", JSON.stringify(res.posCtrlDrc));
  console.log(`Negative Control 1 (Analog 0.25mm outside U301_FANOUT, expect >=1): ${res.negCtrlAnalogDrcCount}`, JSON.stringify(res.negCtrlAnalogDrc));
  console.log(`Negative Control 2 (POWER_2A 0.80mm outside U101/J101_FANOUT, expect >=1): ${res.negCtrlPower2aDrcCount}`, JSON.stringify(res.negCtrlPower2aDrc));
  console.log(`Final clean PCB state: tracks=${res.finalState.copperTrackCount}, vias=${res.finalState.viaCount}, nonConnDRC=${res.finalState.liveNonConnDrcErrorCount}`);
} finally {
  if (openedCli && targetSession) {
    console.log(`[MCP] Closing & destroying CLI session ${targetSession}...`);
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
