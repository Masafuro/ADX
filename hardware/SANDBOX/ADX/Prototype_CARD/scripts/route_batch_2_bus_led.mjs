#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 5 (5_route) Batch 2: Route #07..#18 (ADX-BUS Standard I/O Harp + Status LEDs)
 *
 * Nets:
 *   #07..#15 ADX_P11_SCK .. ADX_P03_DE (STD_SIG,      0.25 mm, Top L1 ONLY, 0 vias, symmetric 1.27->2.54mm harp)
 *   #16      VBUS_LED_5V               (POWER_BRANCH, 0.30 mm, Top L1 ONLY, 0 vias)
 *   #17      LED_5V_ANODE              (STD_SIG,      0.25 mm, Top L1 ONLY, 0 vias)
 *   #18      LED_3V3_ANODE             (STD_SIG,      0.25 mm, Top L1 ONLY, 0 vias)
 *
 * Reserves exact monotonic Top-layer L1 coplanar GND guard channels for Pins 1, 3, 5, 11, 16 (G6).
 * Runs Live PCB DRC and saves ONLY if nonConnDRC === 0 and ALL 18 non-GND nets have 0 unrouted airwires!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_b2.json");
const OUT_REPORT = path.join(ROOT, "5_route/batch2_report.json");

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmp = path.join(ROOT, `outputs/.tmp_b2_route_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 5 Batch 2 (#07..#18)...");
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

    const B2_NETS = new Set([
      "ADX_P11_SCK", "ADX_P10_MISO", "ADX_P09_MOSI", "ADX_P08_CS",
      "ADX_P07_SDA", "ADX_P06_SCL", "ADX_P05_RX", "ADX_P04_TX", "ADX_P03_DE",
      "VBUS_LED_5V", "LED_5V_ANODE", "LED_3V3_ANODE"
    ]);

    const preLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const preVias = arr(await eda.pcb_PrimitiveVia.getAll());
    const snap = {
      lineIds: preLines.map((l) => l.getState_PrimitiveId()),
      viaIds: preVias.map((v) => v.getState_PrimitiveId()),
    };

    // Idempotent cleanup of Batch 2 nets
    for (let pass = 0; pass < 3; pass++) {
      const oldLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && B2_NETS.has(String(l.getState_Net?.() || "")));
      if (!oldLines.length) break;
      for (const l of oldLines) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
      await sleep(200);
    }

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

    // === Right Wing: SPI (#07..#10) ===
    // #07 ADX_P11_SCK (dx=+5.080)
    await poly("ADX_P11_SCK", 1, 0.25, [P("CN0101.15"), [50.350, 48.621], P("J0201.30"), P("J0201.29")]);
    // #08 ADX_P10_MISO (exit X=49.080, dx=+3.810)
    await poly("ADX_P10_MISO", 1, 0.25, [P("CN0101.14"), [49.080, 51.001], [49.080, 47.351], P("J0201.28"), P("J0201.27")]);
    // #09 ADX_P09_MOSI (dx=+2.540)
    await poly("ADX_P09_MOSI", 1, 0.25, [P("CN0101.13"), [47.810, 46.081], P("J0201.26"), P("J0201.25")]);
    // #10 ADX_P08_CS (exit X=46.540, dx=+1.270; leaves Pin 11 GND straight at X=45.270!)
    await poly("ADX_P08_CS", 1, 0.25, [P("CN0101.12"), [46.540, 51.001], [46.540, 44.811], P("J0201.24"), P("J0201.23")]);

    // === Left Wing: I2C + UART + DE (#11..#15) ===
    // #11 ADX_P07_SDA (exit X=44.000, dx=-1.270 + straight drop to R0202.2)
    await poly("ADX_P07_SDA", 1, 0.25, [P("CN0101.10"), [44.000, 51.001], [44.000, 44.811], P("J0201.20"), P("J0201.19"), P("R0202.2")]);
    // #12 ADX_P06_SCL (dx=-2.540 + straight drop to R0201.2)
    await poly("ADX_P06_SCL", 1, 0.25, [P("CN0101.9"), [42.730, 46.081], P("J0201.18"), P("J0201.17"), P("R0201.2")]);
    // #13 ADX_P05_RX (exit X=41.460, dx=-3.810)
    await poly("ADX_P05_RX", 1, 0.25, [P("CN0101.8"), [41.460, 51.001], [41.460, 47.351], P("J0201.16"), P("J0201.15")]);
    // #14 ADX_P04_TX (dx=-5.080)
    await poly("ADX_P04_TX", 1, 0.25, [P("CN0101.7"), [40.190, 48.621], P("J0201.14"), P("J0201.13")]);
    // #15 ADX_P03_DE (exit X=38.920, horizontal Y=45.750 leaving Y=46.300 open for Pin 5 GND guard + straight drop to R0203.1)
    await poly("ADX_P03_DE", 1, 0.25, [P("CN0101.6"), [38.920, 51.001], [38.920, 48.550], [36.120, 45.750], [34.779, 45.750], P("J0201.12"), P("J0201.11"), P("R0203.1")]);

    // === Smart Zone LEDs (#16..#18) ===
    // #16 VBUS_LED_5V (0.30 mm)
    await poly("VBUS_LED_5V", 1, 0.30, [P("NT0201.2"), P("R0204.1")]);
    // #17 LED_5V_ANODE (0.25 mm)
    await poly("LED_5V_ANODE", 1, 0.25, [P("R0204.2"), [75.154, 38.496], P("LED0201.1")]);
    // #18 LED_3V3_ANODE (0.25 mm)
    await poly("LED_3V3_ANODE", 1, 0.25, [P("R0401.2"), [75.154, 34.704], P("LED0401.1")]);

    await sleep(1500);

    // Live DRC verification
    const liveDrcRaw = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrors = [];
    const unroutedByNet = {};
    for (const cat of (liveDrcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            const suf = String(item.obj1?.suffix || "");
            const m = suf.match(/^([^\\s(]+)/);
            const net = (item.explanation?.param?.net) || (item.obj1?.net) || (m ? m[1] : (sub.name || "UNKNOWN"));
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

    const nonGndUnrouted = Object.keys(unroutedByNet).filter((n) => n !== "GND" && unroutedByNet[n] > 0);
    let saved = false;
    if (nonConnErrors.length === 0 && nonGndUnrouted.length === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    // Export all routed tracks + EasyEDA PNG for visual review
    const allCopperLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const tracksExport = allCopperLines.map((l) => ({
      net: String(l.getState_Net?.() || ""),
      layer: l.getState_Layer?.(),
      x1_mm: r3(l.getState_StartX() * MIL),
      y1_mm: r3(l.getState_StartY() * MIL),
      x2_mm: r3(l.getState_EndX() * MIL),
      y2_mm: r3(l.getState_EndY() * MIL),
      w_mm: r3(l.getState_LineWidth() * MIL),
    }));

    return {
      snap,
      createdTracks,
      totalCopperTracks: allCopperLines.length,
      l1TrackCount: tracksExport.filter((t) => t.layer === 1).length,
      l2TrackCount: tracksExport.filter((t) => t.layer === 2).length,
      viaCount: arr(await eda.pcb_PrimitiveVia.getAll()).length,
      nonConnErrorCount: nonConnErrors.length,
      nonConnErrors,
      nonGndUnrouted,
      unroutedByNet,
      saved,
      tracksExport,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  if (!fs.existsSync(SNAP_PATH) && res.snap) {
    fs.writeFileSync(SNAP_PATH, JSON.stringify(res.snap, null, 2) + "\n", "utf8");
  }
  fs.writeFileSync(OUT_REPORT, JSON.stringify({ appliedAt: new Date().toISOString(), ...res }, null, 2) + "\n", "utf8");
  console.log(`=== GATE 5 BATCH 2 (#07..#18) SUMMARY ===`);
  console.log(`createdTracks=${res.createdTracks} | totalCopper=${res.totalCopperTracks} (L1=${res.l1TrackCount}, L2=${res.l2TrackCount}, vias=${res.viaCount})`);
  console.log(`nonConnErrors=${res.nonConnErrorCount} | nonGndUnrouted=${JSON.stringify(res.nonGndUnrouted)} | saved=${res.saved}`);
  console.log(`Remaining unroutedByNet (expect GND only)=${JSON.stringify(res.unroutedByNet)}`);
  if (res.nonConnErrorCount > 0) {
    console.error("ANDON DRC ERRORS:", JSON.stringify(res.nonConnErrors, null, 2));
    process.exit(1);
  }
  if (res.nonGndUnrouted.length > 0) {
    console.error("ANDON UNROUTED NON-GND NETS:", res.nonGndUnrouted);
    process.exit(1);
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
