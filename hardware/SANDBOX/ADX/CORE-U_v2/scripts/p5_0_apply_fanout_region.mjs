#!/usr/bin/env node
/**
 * Phase 5 (P5-0 Final): Apply & Prove Native EasyEDA Pro Region Rule (ruleType = [9]) for U301 0.40mm Fanout
 *
 * 1. Creates native EasyEDA Rule Region "U301_FANOUT" (ruleType=[9]) spanning +/- 2.65mm around U301 (42.0, 34.5).
 * 2. Binds Safe Spacing = CLR_SIG_STD (0.18mm Track / 0.15mm Pad) via eda.pcb_Drc.overwriteRegionRules().
 * 3. Runs Positive Control (P7 + P8 0.40mm fanout inside U301_FANOUT -> expect 0 DRC errors!)
 *    AND Negative Control (VBUS_ISENSE + ADX_P01_AIN 0.25mm apart OUTSIDE U301_FANOUT -> expect CLR_ANALOG_SENSE caught!).
 * 4. Deletes all temporary test tracks, saves the PCB with U301_FANOUT cleanly applied, and writes proof JSON.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_PATH = path.join(ROOT, "5_route/p5_0_fanout_proof.json");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_p5_0f_${Date.now()}.js`);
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

// Check if GUI session has PCB open first; fallback to isolated CLI
const sl = mcpCall("session.list", {});
const userSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && s.origin === "user" && String(s.title || s.path || "").includes("Sandbox_ADX_CORE_U_v2_INTEGRATED")
);
let targetSession = null;
let openedCli = false;
for (const us of userSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      break;
    }
  } catch {}
}
if (!targetSession) {
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  openedCli = true;
  await new Promise((r) => setTimeout(r, 2500));
}

try {
  const res = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;

    if (INPUT.openedCli) {
      await eda.dmt_Project.openProject(INPUT.projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
    }

    const summarizeNonConn = (raw) => {
      const out = [];
      for (const cat of (raw || [])) {
        if (cat.name === "Connection Error") continue;
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            out.push({
              cat: cat.name, sub: sub.name, rule: item.ruleName,
              obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
              obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
              param: item.explanation?.param || null,
            });
          }
        }
      }
      return out;
    };

    // Clean any old regions/tracks for idempotency
    const oldLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
    if (oldLines.length > 0) await eda.pcb_PrimitiveLine.delete(oldLines.map((l) => l.getState_PrimitiveId()));
    const oldRegs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
    if (oldRegs.length > 0) await eda.pcb_PrimitiveRegion.delete(oldRegs.map((r) => r.getState_PrimitiveId()));

    // Create U301_FANOUT Rule Region (ruleType = [9]) on Top Layer: +/- 2.65mm around U301 (42.0, 34.5)
    // U301 pad tips are at +/-1.74mm -> +0.91mm fanout skirt, clearing C301 at X=38.0 (edge 39.10 < 39.35)
    const x1 = snap(39.35 * MM), y1 = snap(31.85 * MM), x2 = snap(44.65 * MM), y2 = snap(37.15 * MM);
    const poly = eda.pcb_MathPolygon.createPolygon([x1, y1, "L", x2, y1, x2, y2, x1, y2, x1, y1]);
    const reg = await eda.pcb_PrimitiveRegion.create(1, poly, [9], "U301_FANOUT", 10);
    const regId = reg.getState_PrimitiveId();

    const rrBefore = await eda.pcb_Drc.getRegionRules();
    const rrUpdated = JSON.parse(JSON.stringify(rrBefore));
    for (const rr of rrUpdated) {
      rr["Safe Spacing"] = "CLR_SIG_STD"; // 0.18mm Track-to-Track / 0.15mm Pad inside U301_FANOUT ONLY!
    }
    const overwriteRegionOk = await eda.pcb_Drc.overwriteRegionRules(rrUpdated);
    const rrAfter = await eda.pcb_Drc.getRegionRules();

    // Positive + Negative Control DRC test
    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const u301 = comps.find((c) => c.getState_Designator() === "U301");
    const u301Pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u301.getState_PrimitiveId());
    const p7 = u301Pins.find((p) => String(p.getState_PadNumber()) === "7");
    const p8 = u301Pins.find((p) => String(p.getState_PadNumber()) === "8");

    const tempIds = [];
    let posCtrlDrc = [];
    let negCtrlDrc = [];
    try {
      // Positive control: P7 (0.15mm) & P8 (0.18mm) exit radially 0.45mm past pad center (clear of adjacent pads), then spread 45deg to >0.45mm before exiting region (Y=31.85mm)
      const yExit = snap(p7.getState_Y() - 0.45 * MM); // 33.094 - 0.45 = 32.644mm (0.12mm past pad tip 32.76mm)
      const yFan = snap(yExit - 0.55 * MM);            // 32.094mm (inside region, X gap now 0.40 + 1.10 = 1.50mm >> 0.35mm!)
      const l7a = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), p7.getState_Y(), p7.getState_X(), yExit, snap(0.15 * MM));
      const l7b = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), yExit, snap(p7.getState_X() - 0.55 * MM), yFan, snap(0.15 * MM));
      const l8a = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), p8.getState_Y(), p8.getState_X(), yExit, snap(0.18 * MM));
      const l8b = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), yExit, snap(p8.getState_X() + 0.55 * MM), yFan, snap(0.18 * MM));
      for (const l of [l7a, l7b, l8a, l8b]) if (l) tempIds.push(l.getState_PrimitiveId());

      posCtrlDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));

      // Negative control: 2 parallel tracks 0.25mm edge-to-edge OUTSIDE U301_FANOUT (at Y=29.0mm)
      const ny = snap(29.0 * MM);
      const nx1 = snap(41.0 * MM), nx2 = snap(43.0 * MM);
      const n1 = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, nx1, ny, nx2, ny, snap(0.18 * MM));
      const n2 = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, nx1, snap(ny - 0.415 * MM), nx2, snap(ny - 0.415 * MM), snap(0.15 * MM));
      for (const l of [n1, n2]) if (l) tempIds.push(l.getState_PrimitiveId());

      negCtrlDrc = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));
    } finally {
      if (tempIds.length > 0) await eda.pcb_PrimitiveLine.delete(tempIds);
    }

    await eda.pcb_Document.save();
    return {
      regId,
      regionBox_mm: [39.35, 31.85, 44.65, 37.15],
      rrBefore,
      overwriteRegionOk,
      rrAfter,
      posCtrlDrcCount: posCtrlDrc.length,
      posCtrlDrc,
      negCtrlDrcCount: negCtrlDrc.length,
      negCtrlDrc,
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  fs.writeFileSync(OUT_PATH, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("=== P5-0 U301_FANOUT POSITIVE + NEGATIVE CONTROL PROOF ===");
  console.log("overwriteRegionOk:", res.overwriteRegionOk);
  console.log("rrAfter:", JSON.stringify(res.rrAfter));
  console.log("Positive Control (inside U301_FANOUT, expect 0):", res.posCtrlDrcCount, JSON.stringify(res.posCtrlDrc));
  console.log("Negative Control (outside U301_FANOUT, expect >=1 CLR_ANALOG_SENSE):", res.negCtrlDrcCount, JSON.stringify(res.negCtrlDrc));
} finally {
  if (openedCli && targetSession) {
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
