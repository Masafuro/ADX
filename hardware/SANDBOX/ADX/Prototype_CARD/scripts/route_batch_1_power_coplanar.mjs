#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route) Batch 1: Route #01..#06 (Power Trunks, Coplanar Shielded Bus & 3.3V LDO Core)
 *
 * Nets:
 *   #01 VBUS           (POWER_2A,     1.50 mm, Top L1 ONLY, 0 vias)
 *   #02 ADX_P01_AIN    (COPLANAR_SIG, 0.30 mm, Top L1 ONLY, 0 vias, reserves Pin 1 & 3 GND guard slots)
 *   #03 ADX_P02_EXTCLK (COPLANAR_SIG, 0.30 mm, Top L1 ONLY, 0 vias, reserves Pin 3 & 5 GND guard slots)
 *   #04 VBUS_LDO_IN    (POWER_LOGIC,  0.50 mm, Top L1 ONLY, 0 vias)
 *   #05 3V3_LDO_OUT    (POWER_LOGIC,  0.50 mm, Top L1 ONLY, 0 vias)
 *   #06 3V3            (POWER_LOGIC,  0.50 mm, Top L1 ONLY, 0 vias)
 *
 * Strict Safety:
 *   - 100% pure 45/90-degree Top Layer routing (0 vias, 0 Bottom L2 cuts!)
 *   - Idempotent deletion of only Batch 1 nets before redrawing
 *   - Saves pre-batch rollback snapshot to outputs/snap_pre_b1.json
 *   - Runs Live PCB DRC and saves ONLY if nonConnDRC === 0 and all 6 nets have 0 unrouted airwires!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_b1.json");
const OUT_REPORT = path.join(ROOT, "5_route/batch1_report.json");
fs.mkdirSync(path.join(ROOT, "5_route"), { recursive: true });
fs.mkdirSync(path.join(ROOT, "outputs"), { recursive: true });

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_b1_route_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 5 Batch 1 (#01..#06)...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254;
    const MM_TO_MIL = 1 / 0.0254;
    const r3 = (v) => Math.round(v * 1000) / 1000;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    const B1_NETS = new Set(["VBUS", "ADX_P01_AIN", "ADX_P02_EXTCLK", "VBUS_LDO_IN", "3V3_LDO_OUT", "3V3"]);

    // Snapshot pre-batch IDs
    const preLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const preVias = arr(await eda.pcb_PrimitiveVia.getAll());
    const snap = {
      lineIds: preLines.map((l) => l.getState_PrimitiveId()),
      viaIds: preVias.map((v) => v.getState_PrimitiveId()),
    };

    // Idempotent cleanup of Batch 1 nets
    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && B1_NETS.has(String(l.getState_Net?.() || "")));
      if (!oldLines.length) break;
      for (const l of oldLines) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
      await sleep(200);
    }

    // Measure exact live pad centers
    const padMap = {};
    for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
      const ref = String(c.getState_Designator?.() || "").trim();
      const pads = arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()));
      for (const p of pads) {
        padMap[ref + "." + String(p.getState_PadNumber?.() ?? "")] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
      }
    }
    const P = (k) => { if (!padMap[k]) throw new Error("Missing pad " + k); return padMap[k]; };

    let createdTracks = 0;
    async function poly(net, layer, w_mm, pts) {
      for (let i = 0; i < pts.length - 1; i++) {
        const [x1, y1] = pts[i];
        const [x2, y2] = pts[i + 1];
        if (Math.hypot(x2 - x1, y2 - y1) < 0.01) continue;
        await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM_TO_MIL, y1 * MM_TO_MIL, x2 * MM_TO_MIL, y2 * MM_TO_MIL, w_mm * MM_TO_MIL, false);
        createdTracks++;
      }
    }

    // =========================================================================
    // #01 VBUS (POWER_2A, 1.50 mm, Top L1 ONLY, 0 vias)
    // Solid 2x2 CN0101 union + triple parallel 1.50mm 45-deg highway + solid 2x4 J0201 union + NT0301/NT0201 drops
    // =========================================================================
    await poly("VBUS", 1, 1.50, [P("CN0101.18"), P("CN0101.20"), P("CN0101.19"), P("CN0101.17"), P("CN0101.18")]);
    await poly("VBUS", 1, 1.50, [P("J0201.34"), P("J0201.36"), P("J0201.38"), P("J0201.40")]);
    await poly("VBUS", 1, 1.50, [P("J0201.33"), P("J0201.35"), P("J0201.37"), P("J0201.39")]);
    for (const [a, b] of [["33","34"],["35","36"],["37","38"],["39","40"]]) {
      await poly("VBUS", 1, 1.50, [P("J0201." + a), P("J0201." + b)]);
    }
    // Triple parallel 45-deg 1.50mm trunks from CN0101.19/20 to J0201.36/38/40 (far clear of Pin 16 GND firewall!)
    // dy = 49.731 - 43.541 = 6.190 mm
    await poly("VBUS", 1, 1.50, [P("CN0101.19"), [56.860, 49.731], P("J0201.36")]);
    await poly("VBUS", 1, 1.50, [[56.860, 49.731], [59.400, 49.731], P("J0201.38")]);
    await poly("VBUS", 1, 1.50, [P("CN0101.20"), [59.400, 52.271], [68.130, 43.541]]);
    // Direct 1.50mm drops to NT0301.1 & NT0201.1
    await poly("VBUS", 1, 1.50, [P("J0201.37"), P("NT0301.1")]);
    await poly("VBUS", 1, 1.50, [P("J0201.39"), P("NT0201.1")]);

    // =========================================================================
    // #02 ADX_P01_AIN (COPLANAR_SIG, 0.30 mm, Top L1 ONLY, 0 vias)
    // Exits +1.27mm right of Pin 1 (X=33.840) to reserve Pin 1 (left) & Pin 3 (right) L1 GND guard slots!
    // =========================================================================
    await poly("ADX_P01_AIN", 1, 0.30, [
      P("CN0101.2"),
      [33.840, 51.001],   // 45 deg down-right into exact center of CN0101.1/3 gap
      [33.840, 48.550],   // straight down past CN0101 bottom row
      [33.390, 48.100],   // 45 deg down-left onto Y=48.100 highway
      [26.969, 48.100],   // horizontal left (dx to 22.410 = 4.559 = 48.100 - 43.541!)
      P("J0201.4"),
      P("J0201.3"),
    ]);

    // =========================================================================
    // #03 ADX_P02_EXTCLK (COPLANAR_SIG, 0.30 mm, Top L1 ONLY, 0 vias)
    // Exits +1.27mm right of Pin 3 (X=36.380) to reserve Pin 3 (left) & Pin 5 (right) L1 GND guard slots!
    // =========================================================================
    await poly("ADX_P02_EXTCLK", 1, 0.30, [
      P("CN0101.4"),
      [36.380, 51.001],   // 45 deg down-right into exact center of CN0101.3/5 gap
      [36.380, 48.550],   // straight down past CN0101 bottom row
      [34.730, 46.900],   // 45 deg down-left onto Y=46.900 highway (leaves Y=47.500 open for Pin 3 GND guard!)
      [30.849, 46.900],   // horizontal left (dx to 27.490 = 3.359 = 46.900 - 43.541!)
      P("J0201.8"),
      P("J0201.7"),
    ]);

    // =========================================================================
    // #04 VBUS_LDO_IN (POWER_LOGIC, 0.50 mm, Top L1 ONLY, 0 vias)
    // NT0301.2 (65.590, 37.899) -> U0301.1 (65.451, 35.700) -> N_C0301.1 (67.008, 35.999)
    // =========================================================================
    await poly("VBUS_LDO_IN", 1, 0.50, [
      P("NT0301.2"),
      [65.590, 35.839],
      P("U0301.1"),
      [65.750, 35.999],
      P("N_C0301.1"),
    ]);

    // =========================================================================
    // #05 3V3_LDO_OUT (POWER_LOGIC, 0.50 mm, Top L1 ONLY, 0 vias)
    // U0301.5 (65.451, 33.099) -> N_C0302.1 (67.008, 33.101), & -> N_C0303.1 (65.451, 31.501) -> R0301.1 (63.200, 30.800)
    // =========================================================================
    await poly("3V3_LDO_OUT", 1, 0.50, [P("U0301.5"), [67.008, 33.099], P("N_C0302.1")]);
    await poly("3V3_LDO_OUT", 1, 0.50, [
      P("U0301.5"),
      P("N_C0303.1"),
      [63.901, 31.501],
      P("R0301.1"),
    ]);

    // =========================================================================
    // #06 3V3 (POWER_LOGIC, 0.50 mm, Top L1 ONLY, 0 vias)
    // Branch A: R0301.2 -> J0401.{2,4,6,8,10} -> R0401.1
    // Branch B: R0301.2 -> open corridor X=59.750 -> Y=37.546 -> R0202.1 -> R0201.1
    // =========================================================================
    await poly("3V3", 1, 0.50, [
      P("R0301.2"),
      [61.199, 30.152],
      P("J0401.2"),
      P("J0401.4"),
      P("J0401.6"),
      P("J0401.8"),
      P("J0401.10"),
      [73.210, 31.562],
      P("R0401.1"),
    ]);
    await poly("3V3", 1, 0.50, [
      P("R0301.2"),
      [60.250, 30.800],
      [59.750, 31.300],
      [59.750, 37.046],
      [59.250, 37.546],
      P("R0202.1"),
      P("R0201.1"),
    ]);

    await sleep(1500);

    // Live DRC verification
    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrors = [];
    const unroutedByNet = {};
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            const net = item.explanation?.param?.net || item.obj1?.net || "UNKNOWN";
            unroutedByNet[net] = (unroutedByNet[net] || 0) + 1;
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrors.push({
            cat: cat.name,
            sub: sub.name,
            rule: item.ruleName,
            obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
            obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
          });
        }
      }
    }

    const b1Unrouted = [...B1_NETS].filter((n) => (unroutedByNet[n] || 0) > 0);
    let saved = false;
    if (nonConnErrors.length === 0 && b1Unrouted.length === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    return {
      snap,
      createdTracks,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors,
      b1Unrouted,
      unroutedByNet,
      saved,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  if (!fs.existsSync(SNAP_PATH) && res.snap) {
    fs.writeFileSync(SNAP_PATH, JSON.stringify(res.snap, null, 2) + "\n", "utf8");
  }
  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log(`=== GATE 5 BATCH 1 (#01..#06) SUMMARY ===`);
  console.log(`createdTracks=${res.createdTracks} | nonConnErrors=${res.nonConnErrorCount} | b1Unrouted=${JSON.stringify(res.b1Unrouted)} | saved=${res.saved}`);
  console.log(`Remaining unroutedByNet=${JSON.stringify(res.unroutedByNet)}`);
  if (res.nonConnErrorCount > 0) {
    console.error("ANDON DRC ERRORS:", JSON.stringify(res.nonConnErrors, null, 2));
    process.exit(1);
  }
  if (res.b1Unrouted.length > 0) {
    console.error("ANDON UNROUTED B1 NETS:", res.b1Unrouted);
    process.exit(1);
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
