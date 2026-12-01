#!/usr/bin/env node
/**
 * Phase 5 (P5-0): Empirical Verification of EasyEDA Pro U301 0.40mm QFN Fanout Region Rule
 *
 * Tests whether EasyEDA Pro's native Rule Area / Region Rules (pcb_Drc.overwriteRegionRules
 * or pcb_PrimitiveRegion) allow a tight +1.0mm fanout zone around U301 (0.40mm pitch) with
 * Track-to-Track = 0.18mm while keeping 0.35mm / 0.30mm globally enforced outside!
 *
 * Always cleans up any temporary test tracks before exiting so the PCB remains spotless.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_PATH = path.join(ROOT, "5_route/p5_0_fanout_probe.json");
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

// Find active GUI session first (to avoid file lock collision!)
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

    // 1. Discover Region / RuleArea APIs in EasyEDA Pro
    const edaKeys = Object.keys(eda).filter((k) => /region|rule|drc|area|keepout|pour|copper|via/i.test(k));
    const drcMethods = Object.getOwnPropertyNames(Object.getPrototypeOf(eda.pcb_Drc || {})).filter((k) => k !== "constructor");
    const regionRulesBefore = await eda.pcb_Drc.getRegionRules?.().catch?.(() => null) ?? null;

    let regionPrimKeys = [];
    for (const k of Object.keys(eda)) {
      if (k.startsWith("pcb_Primitive")) regionPrimKeys.push(k);
    }

    // 2. Find U301 Pin 7 (ADX_P01_AIN) and Pin 8 (VBUS_ISENSE) exact coordinates
    const comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const u301 = comps.find((c) => c.getState_Designator() === "U301");
    const u301Pins = await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(u301.getState_PrimitiveId());
    const p6 = u301Pins.find((p) => String(p.getState_PadNumber()) === "6");
    const p7 = u301Pins.find((p) => String(p.getState_PadNumber()) === "7");
    const p8 = u301Pins.find((p) => String(p.getState_PadNumber()) === "8");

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

    // 3. Test baseline: pull 45-deg fanout from P7 (0.15mm) and P8 (0.18mm) WITHOUT region rule
    const createdIds = [];
    let drcWithoutRegion = [];
    try {
      const yExit = snap(p7.getState_Y() - 0.35 * MM); // outer tip of pad
      const yFan = snap(yExit - 0.70 * MM);
      // P7 goes down-left 45deg from pad tip, P8 goes straight down then down-right 45deg
      const l7a = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), p7.getState_Y(), p7.getState_X(), yExit, snap(0.15 * MM));
      const l7b = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), yExit, snap(p7.getState_X() - 0.70 * MM), yFan, snap(0.15 * MM));
      const l8a = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), p8.getState_Y(), p8.getState_X(), yExit, snap(0.18 * MM));
      const l8b = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), yExit, snap(p8.getState_X() + 0.70 * MM), yFan, snap(0.18 * MM));
      for (const l of [l7a, l7b, l8a, l8b]) if (l) createdIds.push(l.getState_PrimitiveId());

      drcWithoutRegion = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));
    } finally {
      for (const id of createdIds) {
        try { await eda.pcb_PrimitiveLine.delete(id); } catch {}
      }
    }

    // Also test staggered exit: P7 starts at yOuterTip (y - 0.33mm) going down-left 45deg, P8 starts at yOuterTip going down-right 45deg (NO straight stub inside pad!)
    const createdIds2 = [];
    let drcStaggeredTip = [];
    try {
      const yTip = snap(p7.getState_Y() - 0.30 * MM);
      const yMid = snap(p7.getState_Y());
      // P7 goes straight down-left 45deg from (x7, yTip), P8 goes straight down-right 45deg from (x8, yTip)
      const l7 = await eda.pcb_PrimitiveLine.create("ADX_P01_AIN", 1, p7.getState_X(), yTip, snap(p7.getState_X() - 0.80 * MM), snap(yTip - 0.80 * MM), snap(0.15 * MM));
      const l8 = await eda.pcb_PrimitiveLine.create("VBUS_ISENSE", 1, p8.getState_X(), yTip, snap(p8.getState_X() + 0.80 * MM), snap(yTip - 0.80 * MM), snap(0.18 * MM));
      for (const l of [l7, l8]) if (l) createdIds2.push(l.getState_PrimitiveId());
      drcStaggeredTip = summarizeNonConn(await eda.pcb_Drc.check(true, false, true));
    } finally {
      for (const id of createdIds2) {
        try { await eda.pcb_PrimitiveLine.delete(id); } catch {}
      }
    }

    // Check pcb_Drc.createRegion / pcb_PrimitiveObject / RegionRule methods if any
    const regionObjMethods = {};
    for (const k of regionPrimKeys) {
      if (/region|rule|poly|pour|fill/i.test(k)) {
        regionObjMethods[k] = Object.getOwnPropertyNames(Object.getPrototypeOf(eda[k] || {})).filter((m) => m !== "constructor");
      }
    }

    return {
      edaKeys,
      regionPrimKeys,
      drcMethods,
      regionObjMethods,
      regionRulesBefore,
      u301Center_mm: [+(u301.getState_X()*0.0254).toFixed(3), +(u301.getState_Y()*0.0254).toFixed(3)],
      p6_mm: [+(p6.getState_X()*0.0254).toFixed(3), +(p6.getState_Y()*0.0254).toFixed(3)],
      p7_mm: [+(p7.getState_X()*0.0254).toFixed(3), +(p7.getState_Y()*0.0254).toFixed(3)],
      p8_mm: [+(p8.getState_X()*0.0254).toFixed(3), +(p8.getState_Y()*0.0254).toFixed(3)],
      drcWithoutRegion,
      drcStaggeredTip,
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  fs.writeFileSync(OUT_PATH, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("=== P5-0 U301 FANOUT PROBE SUMMARY ===");
  console.log("drcWithoutRegion (straight+45deg):", res.drcWithoutRegion.length, JSON.stringify(res.drcWithoutRegion));
  console.log("drcStaggeredTip (45deg from tip):", res.drcStaggeredTip.length, JSON.stringify(res.drcStaggeredTip));
  console.log("drcMethods:", res.drcMethods.join(", "));
  console.log("regionPrimKeys:", res.regionPrimKeys.join(", "));
  console.log("regionRulesBefore:", JSON.stringify(res.regionRulesBefore));
} finally {
  if (openedCli && targetSession) {
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
