#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route) Batch 1: Route #01..#11 (USB_FS Diff Pair + All Power Trunks & 3V3 Rail)
 *
 *   #01 USB_DP             (USB_DIFF,     0.20mm, Top L1 ONLY, 0 vias)
 *   #02 USB_DN             (USB_DIFF,     0.20mm, Top L1 ONLY, 0 vias)
 *   #03 USB_POW_VBUS_PINA  (POWER_1A_PIN, 0.70mm, Top L1 ONLY, 0 vias)
 *   #04 USB_POW_VBUS_PINB  (POWER_1A_PIN, 0.70mm, Top L1 ONLY, 0 vias)
 *   #05 USB_POW_VBUS       (POWER_2A,     1.20mm, Top L1 ONLY, 0 vias)
 *   #06 USB_POW_VBUS_IN_IC (POWER_IC_PIN, 0.40mm, Top L1 ONLY, 0 vias, F-04 <=1.0mm neck)
 *   #07 VBUS_OUT_IC        (POWER_IC_PIN, 0.40mm, Top L1 ONLY, 0 vias, F-04 <=1.0mm neck)
 *   #08 VBUS               (POWER_2A,     1.20mm, Top L1 ONLY, 0 vias)
 *   #09 VBUS_LDO_IN        (POWER_IC_PIN, 0.40mm, Top L1 ONLY, 0 vias, F-01)
 *   #10 3V3_MCU            (MCU_VDD_FINE, 0.20mm, Top L1 ONLY, 0 vias)
 *   #11 3V3                (POWER_LOGIC,  0.40mm, Top L1 + optional clean L2 hop)
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const OUT_REPORT = path.join(ROOT, "5_route/batch1_report.json");
fs.mkdirSync(path.join(ROOT, "5_route"), { recursive: true });
fs.mkdirSync(path.join(ROOT, "outputs"), { recursive: true });

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_b1_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 5 Batch 1 (#01..#11)...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254;
    const MM = 1 / 0.0254;
    const r3 = (v) => Math.round(v * 1000) / 1000;
    const arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    const B1_NETS = new Set([
      "USB_DP", "USB_DN",
      "USB_POW_VBUS_PINA", "USB_POW_VBUS_PINB",
      "USB_POW_VBUS", "USB_POW_VBUS_IN_IC", "VBUS_OUT_IC", "VBUS",
      "VBUS_LDO_IN", "3V3_MCU", "3V3",
    ]);

    // Idempotent cleanup of ONLY Batch 1 tracks & vias
    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && B1_NETS.has(String(l.getState_Net?.() || "")));
      const oldVias = arr(await eda.pcb_PrimitiveVia.getAll()).filter((v) => B1_NETS.has(String(v.getState_Net?.() || "")));
      if (!oldLines.length && !oldVias.length) break;
      if (oldLines.length) await eda.pcb_PrimitiveLine.delete(oldLines.map((x) => x.getState_PrimitiveId()));
      if (oldVias.length) await eda.pcb_PrimitiveVia.delete(oldVias.map((x) => x.getState_PrimitiveId()));
      await sleep(250);
    }

    const padMap = {};
    for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
      const ref = String(c.getState_Designator?.() || "").trim();
      for (const p of arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()))) {
        padMap[ref + "." + String(p.getState_PadNumber?.() ?? "")] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
      }
    }
    const P = (k) => { if (!padMap[k]) throw new Error("Missing pad " + k); return padMap[k]; };

    let createdTracks = 0, createdVias = 0;
    async function poly(net, layer, w_mm, pts) {
      for (let i = 0; i < pts.length - 1; i++) {
        const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
        if (Math.hypot(x2 - x1, y2 - y1) < 0.008) continue;
        await eda.pcb_PrimitiveLine.create(net, layer, x1 * MM, y1 * MM, x2 * MM, y2 * MM, w_mm * MM, false);
        createdTracks++;
      }
    }
    async function via(net, x, y, drill = 0.30, od = 0.60) {
      await eda.pcb_PrimitiveVia.create(net, x * MM, y * MM, drill * MM, od * MM, 0, undefined, false);
      createdVias++;
    }

    // =========================================================================
    // #01 USB_DP (0.20mm, Top L1 ONLY, 0 vias, F-02 R0901 directly beside U0701.27)
    // J0501.A6(37.75,6.43) & B6(38.75,6.43) -> bridge north at Y=7.55 -> U0601.3(38.95,10.65)
    // -> through U0601.4(38.95,12.95) -> right of N_C0601 -> R0901.2(39.20,21.35) -> U0701.27(38.80,23.00)
    // =========================================================================
    const dpA6 = P("J0501.A6"), dpB6 = P("J0501.B6");
    await poly("USB_DP", 1, 0.20, [dpA6, [dpA6[0], 7.60], [dpB6[0], 7.60], dpB6]);
    await poly("USB_DP", 1, 0.20, [[dpB6[0], 7.60], [P("U0601.3")[0], 8.20], P("U0601.3"), P("U0601.4")]);
    // Detour cleanly right of R0901.1 (39.20, 19.85) AND length-match USB_DP == USB_DN (< 10 mil!)
    await poly("USB_DP", 1, 0.20, [
      P("U0601.4"), [39.20, 13.50], [39.20, 18.90], [40.08, 18.90], [40.08, 21.35],
      P("R0901.2"), [39.20, 22.00], [P("U0701.27")[0], 22.40], P("U0701.27"),
    ]);

    // =========================================================================
    // #02 USB_DN (0.20mm, Top L1 ONLY, 0 vias)
    // J0501.B7(37.25,6.43) & A7(38.25,6.43) -> bridge south at Y=5.20 -> U0601.1(37.05,10.65)
    // -> through U0601.6(37.05,12.95) -> left of N_C0601 -> U0701.26(38.40,23.00)
    // =========================================================================
    const dnB7 = P("J0501.B7"), dnA7 = P("J0501.A7");
    await poly("USB_DN", 1, 0.20, [dnA7, [dnA7[0], 5.20], [dnB7[0], 5.20], dnB7]);
    await poly("USB_DN", 1, 0.20, [dnB7, [dnB7[0], 8.20], [P("U0601.1")[0], 8.60], P("U0601.1"), P("U0601.6")]);
    await poly("USB_DN", 1, 0.20, [P("U0601.6"), [36.85, 13.50], [36.85, 17.50], [38.40, 19.05], P("U0701.26")]);

    // =========================================================================
    // #03 USB_POW_VBUS_PINA (0.70mm, Top L1, 0 vias): exit south -> between J0101.7 slots (Y=3.38) -> NT0101.2
    // #04 USB_POW_VBUS_PINB (0.70mm, Top L1, 0 vias): exit south -> between J0101.7 slots (Y=3.38) -> NT0102.2
    // =========================================================================
    const pA9 = P("J0101.A9"), pB9 = P("J0101.B9");
    await poly("USB_POW_VBUS_PINA", 1, 0.70, [pA9, [pA9[0], 3.38], [73.50, 3.38], [73.50, 7.30], P("NT0101.2")]);
    await poly("USB_POW_VBUS_PINB", 1, 0.70, [pB9, [pB9[0], 3.38], [61.40, 3.38], [61.40, 7.30], P("NT0102.2")]);

    // =========================================================================
    // #05 USB_POW_VBUS (1.20mm, Top L1, 0 vias)
    // NT0101.1(72.50,9.70) & NT0102.1(62.50,9.70) -> trunk at Y=12.20 -> NT0201.1 -> right to N_C0201.1
    // AND leftwards to NT0301.1(51.00,6.70)
    // =========================================================================
    await poly("USB_POW_VBUS", 1, 1.20, [P("NT0102.1"), [62.50, 12.20], [72.50, 12.20], P("NT0101.1")]);
    await poly("USB_POW_VBUS", 1, 1.20, [[68.45, 12.20], P("NT0201.1")]);
    await poly("USB_POW_VBUS", 1, 1.20, [P("NT0201.1"), [70.20, 15.30], [71.10, 16.20], P("N_C0201.1")]);
    await poly("USB_POW_VBUS", 1, 1.20, [[62.50, 12.20], [58.00, 12.20], [52.50, 6.70], P("NT0301.1")]);

    // =========================================================================
    // #06 USB_POW_VBUS_IN_IC (0.40mm, Top L1, 0 vias, F-04 <=1.0mm neck!)
    // #07 VBUS_OUT_IC        (0.40mm, Top L1, 0 vias, F-04 <=1.0mm neck!)
    // =========================================================================
    await poly("USB_POW_VBUS_IN_IC", 1, 0.40, [P("NT0201.2"), P("U0201.5")]);
    await poly("VBUS_OUT_IC", 1, 0.40, [P("U0201.1"), P("NT0202.2")]);

    // =========================================================================
    // #08 VBUS (1.20mm, Top L1, 0 vias)
    // NT0202.1(68.45,22.70) -> N_C0202.1(71.80,21.80) (clear of N_C0202.2!) -> NT0401.1 -> CN1001.17-20
    // =========================================================================
    await poly("VBUS", 1, 1.20, [P("NT0202.1"), [68.45, 25.40], [66.20, 27.65], P("NT0401.1")]);
    await poly("VBUS", 1, 1.20, [P("NT0202.1"), [70.20, 22.70], [71.10, 21.80], P("N_C0202.1")]);
    await poly("VBUS", 1, 1.20, [P("NT0401.1"), [66.20, 32.80], [55.43, 43.57], P("CN1001.19")]);
    await poly("VBUS", 1, 1.20, [P("CN1001.17"), P("CN1001.19"), P("CN1001.20"), P("CN1001.18"), P("CN1001.17")]);

    // =========================================================================
    // #09 VBUS_LDO_IN (0.40mm, Top L1, 0 vias, F-01)
    // NT0401.2(64.80,31.00) -> U0401.1(62.15,31.05) -> N_C0401.1(62.80,28.60)
    //                       -> wrap right of U0401.2(62.15,32.00) -> U0401.3(62.15,32.95)
    // =========================================================================
    await poly("VBUS_LDO_IN", 1, 0.40, [P("NT0401.2"), [63.55, 31.00], [63.50, 31.05], P("U0401.1")]);
    await poly("VBUS_LDO_IN", 1, 0.40, [P("U0401.1"), [62.80, 30.40], P("N_C0401.1")]);
    await poly("VBUS_LDO_IN", 1, 0.40, [[63.55, 31.00], [63.55, 32.95], P("U0401.3")]);

    // =========================================================================
    // #10 3V3_MCU (0.20mm, Top L1, 0 vias)
    // U0701.2(40.00,24.20) -> NT0701.2(41.30,24.20) -> N_C0701.1(42.30,22.50)
    // =========================================================================
    await poly("3V3_MCU", 1, 0.20, [P("U0701.2"), P("NT0701.2"), [41.30, 23.20], [42.00, 22.50], P("N_C0701.1")]);

    // =========================================================================
    // #11 3V3 (0.40mm, Top L1 + clean L2 hop under bus for left edge J1101.1/SW0901.1)
    // Main rail: U0401.5 -> N_C0402.1 & N_C0403.1 -> N_C0702.1 -> R0801.1 -> NT0701.1
    // Branch R0401.1: up above U0401 (Y=35.50)
    // Branch R0703.1 -> J1101.1 -> SW0901.1: short L2 hop under USB/bus at Y=21.50
    // =========================================================================
    await poly("3V3", 1, 0.40, [P("U0401.5"), [58.50, 31.05], [57.50, 30.05], P("N_C0402.1")]);
    await poly("3V3", 1, 0.40, [[58.50, 31.05], [58.50, 32.60], P("N_C0403.1")]);
    // To R0401.1 via short perpendicular L2 hop crossing under VBUS trunk cleanly
    await poly("3V3", 1, 0.40, [[58.50, 32.60], [58.50, 34.40], [59.60, 35.50], [60.60, 35.50]]);
    await via("3V3", 60.60, 35.50, 0.30, 0.60);
    await poly("3V3", 2, 0.40, [[60.60, 35.50], [66.60, 35.50]]);
    await via("3V3", 66.60, 35.50, 0.30, 0.60);
    await poly("3V3", 1, 0.40, [[66.60, 35.50], P("R0401.1")]);
    // Down-left to N_C0702.1 -> R0801.1 -> NT0701.1
    await poly("3V3", 1, 0.40, [P("N_C0402.1"), [53.41, 30.00], [49.50, 26.09], P("N_C0702.1")]);
    await poly("3V3", 1, 0.40, [P("N_C0702.1"), [46.66, 26.09], [45.25, 27.50], P("R0801.1")]);
    await poly("3V3", 1, 0.40, [P("R0801.1"), [45.25, 24.20], P("NT0701.1")]);
    // Clean Bottom L2 distribution branch from NT0701.1 area -> R0703.1 -> J1101.1 -> SW0901.1
    // (Via at (44.0, 20.0) away from EPAD and USB_DP/DN — runs below U0701 at Y=18.2 on L2? Even cleaner: Y=20.2?)
    // Keep USB_DP/DN corridor X=36.5..39.8 clear! Drop down to Y=16.5 on L2 -> crosses below R0901 at Y=17.0 perpendicularly!
    await poly("3V3", 1, 0.40, [[45.25, 24.20], [45.25, 20.00], [44.25, 19.00]]);
    await via("3V3", 44.25, 19.00, 0.30, 0.60);
    await poly("3V3", 2, 0.40, [[44.25, 19.00], [34.25, 19.00]]);
    await via("3V3", 34.25, 19.00, 0.30, 0.60);
    await poly("3V3", 1, 0.40, [[34.25, 19.00], P("R0703.1")]);
    // R0703.1 -> J1101.1 (3V3) on Top L1
    await poly("3V3", 1, 0.40, [P("R0703.1"), [34.25, 19.90], [17.29, 19.90], P("J1101.1")]);
    // J1101.1 -> SW0901.1 (3V3) straight south on Top L1
    await poly("3V3", 1, 0.40, [P("J1101.1"), [15.50, 6.05], [18.20, 3.35], P("SW0901.1")]);

    await sleep(1500);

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
            param: item.explanation?.param || null,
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
      createdTracks, createdVias,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors: nonConnErrors.slice(0, 30),
      b1Unrouted,
      unroutedByNet,
      saved,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid });

  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log("=== GATE 5 BATCH 1 (#01..#11) SUMMARY ===");
  console.log(`tracks=${res.createdTracks} vias=${res.createdVias} | nonConnErrors=${res.nonConnErrorCount} | b1Unrouted=${JSON.stringify(res.b1Unrouted)} | saved=${res.saved}`);
  if (res.nonConnErrorCount > 0) console.log("DRC ERRORS:", JSON.stringify(res.nonConnErrors.slice(0, 20), null, 2));
  if (res.b1Unrouted.length > 0) console.log("UNROUTED B1:", res.b1Unrouted);
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
