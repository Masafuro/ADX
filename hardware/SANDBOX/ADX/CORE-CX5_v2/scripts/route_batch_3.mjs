#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route) Batch 3: Route #25..#39 (Remaining 15 non-GND nets -> 39/39 complete!)
 *
 *   #25 USB_COM_VBUS (Option A strictly isolated: J0501.{A4,B9,B4,A9} -> U0601.5 -> N_C0601.1)
 *   #26 ROM_BOOT_SW  (F-02: R0901.1 -> SW0901.2)
 *   #27 UF2_BOOT     (U0701.3 -> R0801.2 -> SW0801.1)
 *   #28 SW_POW_VIN   (NT0301.2 -> SW0301.1)
 *   #29 POW_SW_EN    (SW0301.2 -> R0202.1 -> U0201.4)
 *   #30 SY6280_ISET  (U0201.3 -> R0201.2)
 *   #31 USB_COM_CC1  (J0501.A5 -> R0501.2)
 *   #32 USB_COM_CC2  (J0501.B5 -> R0502.1)
 *   #33 USB_POW_CC1  (J0101.A5 -> R0101.2)
 *   #34 USB_POW_CC2  (J0101.B5 -> R0102.2)
 *   #35 MCU_LED1     (U0701.17 -> R0701.1)
 *   #36 LED_USER1_A  (R0701.2 -> LED0701.1)
 *   #37 MCU_LED2     (U0701.18 -> R0702.1)
 *   #38 LED_USER2_A  (R0702.2 -> LED0702.1)
 *   #39 LED_PWR_A    (R0401.2 -> LED0401.1)
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const OUT_REPORT = path.join(ROOT, "5_route/batch3_report.json");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_b3_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally { try { fs.unlinkSync(tmp); } catch {} }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 5 Batch 3 (#25..#39)...");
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

    const B3_NETS = new Set([
      "USB_COM_VBUS", "ROM_BOOT_SW", "UF2_BOOT",
      "SW_POW_VIN", "POW_SW_EN", "SY6280_ISET",
      "USB_COM_CC1", "USB_COM_CC2", "USB_POW_CC1", "USB_POW_CC2",
      "MCU_LED1", "LED_USER1_A", "MCU_LED2", "LED_USER2_A", "LED_PWR_A",
    ]);

    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && B3_NETS.has(String(l.getState_Net?.() || "")));
      const oldVias = arr(await eda.pcb_PrimitiveVia.getAll()).filter((v) => B3_NETS.has(String(v.getState_Net?.() || "")));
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

    // #25 USB_COM_VBUS (Option A STRICTLY ISOLATED!) — vertical runs on L2 clear of CC1/CC2!
    await poly("USB_COM_VBUS", 1, 0.20, [P("J0501.A4"), P("J0501.B9"), [35.45, 7.35]]);
    await via("USB_COM_VBUS", 35.45, 7.35);
    await poly("USB_COM_VBUS", 2, 0.20, [[35.45, 7.35], [35.45, 13.75], [38.00, 13.75], [40.55, 13.75], [40.55, 7.35]]);
    await via("USB_COM_VBUS", 40.55, 7.35);
    await poly("USB_COM_VBUS", 1, 0.20, [[40.55, 7.35], P("J0501.A9"), P("J0501.B4")]);
    await via("USB_COM_VBUS", 38.00, 13.75);
    await poly("USB_COM_VBUS", 1, 0.20, [[38.00, 13.75], P("U0601.5")]);
    await poly("USB_COM_VBUS", 1, 0.20, [P("U0601.5"), P("N_C0601.1")]);

    // #26 ROM_BOOT_SW (F-02): R0901.1(39.20,19.85) -> L1 south past 3V3(L2=19.00) -> L2 at (39.20,17.80) -> SW0901.2
    await poly("ROM_BOOT_SW", 1, 0.20, [P("R0901.1"), [39.20, 17.80]]);
    await via("ROM_BOOT_SW", 39.20, 17.80);
    await poly("ROM_BOOT_SW", 2, 0.20, [[39.20, 17.80], [14.80, 17.80], [14.80, 5.20]]);
    await via("ROM_BOOT_SW", 14.80, 5.20);
    await poly("ROM_BOOT_SW", 1, 0.20, [[14.80, 5.20], P("SW0901.2")]);

    // #27 UF2_BOOT: slip L1 between NT0701(24.20) & P01_AIN(25.12) at Y=24.65 out to open space (44.00,25.60)!
    await poly("UF2_BOOT", 1, 0.20, [P("U0701.3"), [40.80, 24.65], [43.20, 24.65], [43.75, 25.20], [43.75, 26.20], P("R0801.2")]);
    await via("UF2_BOOT", 43.75, 25.80);
    await poly("UF2_BOOT", 2, 0.20, [[43.75, 25.80], [46.00, 25.80], [46.00, 16.40], [27.70, 16.40], [27.70, 5.20]]);
    await via("UF2_BOOT", 27.70, 5.20);
    await poly("UF2_BOOT", 1, 0.20, [[27.70, 5.20], P("SW0801.1")]);

    // #28 SW_POW_VIN: NT0301.2(51.00,8.10) -> wrap left of NT0301.1(51.00,6.70) -> SW0301.1(50.25,4.35)
    await poly("SW_POW_VIN", 1, 0.20, [P("NT0301.2"), [49.40, 8.10], [49.40, 5.20], P("SW0301.1")]);

    // #29 POW_SW_EN: SW0301.2(53.25,4.35) -> R0202.1(61.75,15.80) -> U0201.4(66.55,17.85)
    // Hop L2 under USB_POW_VBUS trunk at X=53.25..59.50!
    await poly("POW_SW_EN", 1, 0.20, [P("SW0301.2"), [53.25, 5.60]]);
    await via("POW_SW_EN", 53.25, 5.60);
    await poly("POW_SW_EN", 2, 0.20, [[53.25, 5.60], [53.25, 14.00], [60.20, 14.00], [60.20, 15.80]]);
    await via("POW_SW_EN", 60.20, 15.80);
    await poly("POW_SW_EN", 1, 0.20, [[60.20, 15.80], P("R0202.1"), [61.75, 17.85], P("U0201.4")]);

    // #30 SY6280_ISET: U0201.3(66.55,20.15) -> R0201.2(63.75,21.00)
    await poly("SY6280_ISET", 1, 0.20, [P("U0201.3"), [64.60, 20.15], P("R0201.2")]);

    // #31 USB_COM_CC1: J0501.A5(36.75,6.43) -> R0501.2(34.00,9.55)
    await poly("USB_COM_CC1", 1, 0.20, [P("J0501.A5"), [36.75, 7.60], [34.80, 7.60], [34.80, 9.55], P("R0501.2")]);
    // #32 USB_COM_CC2: J0501.B5(39.75,6.43) -> R0502.1(42.00,8.05)
    await poly("USB_COM_CC2", 1, 0.20, [P("J0501.B5"), [39.75, 7.60], [41.55, 7.60], P("R0502.1")]);

    // #33 USB_POW_CC1: J0101.A5(67.00,5.52) -> R0101.2(65.50,8.75)
    await poly("USB_POW_CC1", 1, 0.20, [P("J0101.A5"), [67.00, 8.75], P("R0101.2")]);
    // #34 USB_POW_CC2: J0101.B5(68.00,5.52) -> R0102.2(69.50,8.75)
    await poly("USB_POW_CC2", 1, 0.20, [P("J0101.B5"), [68.00, 8.75], P("R0102.2")]);

    // #35 MCU_LED1: U0701.17(36.00,25.40) -> via at open (35.10,25.85) -> L2 west -> R0701.1(28.75,25.40)
    await poly("MCU_LED1", 1, 0.20, [P("U0701.17"), [35.55, 25.40], [35.10, 25.85]]);
    await via("MCU_LED1", 35.10, 25.85);
    await poly("MCU_LED1", 2, 0.20, [[35.10, 25.85], [29.65, 25.85], [29.65, 25.40]]);
    await via("MCU_LED1", 29.65, 25.40);
    await poly("MCU_LED1", 1, 0.20, [[29.65, 25.40], P("R0701.1")]);

    // #36 LED_USER1_A: R0701.2 -> LED0701.1
    await poly("LED_USER1_A", 1, 0.20, [P("R0701.2"), P("LED0701.1")]);

    // #37 MCU_LED2: U0701.18(36.00,25.00) -> via at open (35.10,24.85) -> L2 west -> R0702.1(28.75,28.40)
    await poly("MCU_LED2", 1, 0.20, [P("U0701.18"), [35.25, 25.00], [35.10, 24.85]]);
    await via("MCU_LED2", 35.10, 24.85);
    await poly("MCU_LED2", 2, 0.20, [[35.10, 24.85], [34.20, 24.85], [34.20, 28.40], [29.65, 28.40]]);
    await via("MCU_LED2", 29.65, 28.40);
    await poly("MCU_LED2", 1, 0.20, [[29.65, 28.40], P("R0702.1")]);

    // #38 LED_USER2_A: R0702.2 -> LED0702.1
    await poly("LED_USER2_A", 1, 0.20, [P("R0702.2"), P("LED0702.1")]);

    // #39 LED_PWR_A: R0401.2 -> LED0401.1
    await poly("LED_PWR_A", 1, 0.20, [P("R0401.2"), P("LED0401.1")]);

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
            cat: cat.name, sub: sub.name, rule: item.ruleName,
            obj1: (item.obj1?.typeName || "") + " " + (item.obj1?.suffix || ""),
            obj2: item.obj2 ? ((item.obj2.typeName || "") + " " + (item.obj2.suffix || "")) : "",
            param: item.explanation?.param || null,
          });
        }
      }
    }

    const nonGndUnrouted = Object.entries(unroutedByNet).filter(([k]) => k !== "GND");
    let saved = false;
    if (nonConnErrors.length === 0 && nonGndUnrouted.length === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    return {
      createdTracks, createdVias,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors: nonConnErrors.slice(0, 35),
      unroutedByNet,
      nonGndUnrouted,
      saved,
    };
  `, { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid });

  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log("=== GATE 5 BATCH 3 (#25..#39) SUMMARY ===");
  console.log(`tracks=${res.createdTracks} vias=${res.createdVias} | nonConnErrors=${res.nonConnErrorCount} | nonGndUnrouted=${JSON.stringify(res.nonGndUnrouted)} | saved=${res.saved}`);
  console.log(`unroutedByNet=${JSON.stringify(res.unroutedByNet)}`);
  if (res.nonConnErrorCount > 0) console.log("DRC ERRORS:", JSON.stringify(res.nonConnErrors.slice(0, 25), null, 2));
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
