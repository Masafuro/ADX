#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Gate 6 (6_finish): Electrical / Copper Finish (Prototype_CARD v1.1)
 *
 * - Auto-saves pre-G6 snapshot (outputs/snap_pre_g6.json)
 * - ZERO edits to any existing non-GND tracks, components, or 598 universal pads
 * - Routes all 5 Top L1 Coplanar GND Guard / Barrier / Firewall lines (CN0101 Pins 1, 3, 5, 11, 16 -> J0201)
 * - Routes J0401 Top L1 GND rail + connects all 7 SMD GND pads with dedicated >=0.30/0.60mm vias:
 *     * U0301.2 (TPS70933DBVR thermal GND): wide 0.40mm chimney + 3 thermal vias (0.30/0.60mm)
 *     * N_C0301.2, N_C0302.2, N_C0303.2: dedicated closest GND vias (NO sharing!)
 *     * LED0201.2, LED0401.2, R0203.2: dedicated closest GND vias
 *     * Plus 2 L1<->L2 stitching vias on Pin 1 & Pin 11 coplanar guards
 * - Pours single contiguous Bottom Layer (L2) Active-Zone GND Reference Plane (clean L-polygon covering
 *   100% of Bus + Smart Zone while keeping all 338 universal THT holes & 260 SMD wing pads solder-clean!)
 * - Rebuilds copper pours, verifies Total Live EasyEDA PCB DRC === 0 (19/19 nets 100% connected!), and saves!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const SNAP_PATH = path.join(ROOT, "outputs/snap_pre_g6.json");
const OUT_DIR = path.join(ROOT, "6_finish");
fs.mkdirSync(OUT_DIR, { recursive: true });
fs.mkdirSync(path.join(ROOT, "outputs"), { recursive: true });

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmp = path.join(ROOT, `outputs/.tmp_g6_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

console.log("[MCP] Opening isolated EasyEDA CLI session for Gate 6 Electrical Finish...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v * 1000) / 1000, arr = (x) => (Array.isArray(x) ? x : []);

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // Pre-G6 snapshot
    const preLines = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()));
    const preVias = arr(await eda.pcb_PrimitiveVia.getAll());
    const prePours = arr(await eda.pcb_PrimitivePour.getAll());
    const snap = {
      lineIds: preLines.map((l) => l.getState_PrimitiveId()),
      viaIds: preVias.map((v) => v.getState_PrimitiveId()),
      pourIds: prePours.map((p) => p.getState_PrimitiveId()),
    };

    // Idempotent cleanup of prior GND tracks/vias/pours ONLY
    for (let pass = 0; pass < 3; pass++) {
      const oldL = arr(await eda.pcb_PrimitiveLine.getAll()).filter((l) => [1, 2].includes(l.getState_Layer?.()) && String(l.getState_Net?.() || "") === "GND");
      if (!oldL.length) break;
      for (const l of oldL) await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
      await sleep(150);
    }
    for (const v of arr(await eda.pcb_PrimitiveVia.getAll())) {
      if (String(v.getState_Net?.() || "") === "GND") await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
    }
    const oldPours = arr(await eda.pcb_PrimitivePour.getAll()).filter((p) => String(p.getState_Net?.() || "") === "GND");
    if (oldPours.length) await eda.pcb_PrimitivePour.delete(oldPours.map((p) => p.getState_PrimitiveId()));

    const padMap = {};
    for (const c of arr(await eda.pcb_PrimitiveComponent.getAll())) {
      const ref = String(c.getState_Designator?.() || "").trim();
      for (const p of arr(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId()))) {
        const k = ref + "." + String(p.getState_PadNumber?.() ?? "");
        if (!padMap[k]) padMap[k] = [r3(p.getState_X() * MIL), r3(p.getState_Y() * MIL)];
      }
    }
    const P = (k) => { if (!padMap[k]) throw new Error("Missing pad " + k); return padMap[k]; };

    let createdTracks = 0, createdVias = 0;
    async function poly(layer, w_mm, pts) {
      for (let i = 0; i < pts.length - 1; i++) {
        const [sx, sy] = pts[i], [ex, ey] = pts[i + 1];
        if (Math.hypot(ex - sx, ey - sy) < 0.005) continue;
        await eda.pcb_PrimitiveLine.create("GND", layer, sx * MM_TO_MIL, sy * MM_TO_MIL, ex * MM_TO_MIL, ey * MM_TO_MIL, w_mm * MM_TO_MIL, false);
        createdTracks++;
      }
    }
    async function via(x, y, drill = 0.30, od = 0.60) {
      await eda.pcb_PrimitiveVia.create("GND", x * MM_TO_MIL, y * MM_TO_MIL, drill * MM_TO_MIL, od * MM_TO_MIL);
      createdVias++;
    }

    // =========================================================================
    // 1) Top L1 Coplanar GND Guards, I2C/SPI Barrier & VBUS Firewall (TOPO-01)
    // =========================================================================
    // Pin 1 GND outer guard (left of P01_AIN) + stitching via
    await poly(1, 0.40, [P("CN0101.1"), [26.060, 49.731], P("J0201.2"), P("J0201.1")]);
    await via(26.060, 49.731);

    // Pin 3 GND coplanar shield (reserved Y=47.500 slot between P01_AIN & P02_EXTCLK)
    await poly(1, 0.25, [P("CN0101.3"), [35.110, 48.550], [34.060, 47.500], [28.909, 47.500], P("J0201.6"), P("J0201.5")]);

    // Pin 5 GND coplanar shield (reserved Y=46.300 slot between P02_EXTCLK & P03_DE)
    await poly(1, 0.25, [P("CN0101.5"), [37.650, 48.550], [35.400, 46.300], [32.789, 46.300], P("J0201.10"), P("J0201.9")]);

    // Pin 11 GND I2C/SPI barrier (dead straight vertical X=45.270) + stitching via
    await poly(1, 0.40, [P("CN0101.11"), P("J0201.22"), P("J0201.21")]);
    await via(45.270, 46.600);

    // Pin 16 GND VBUS firewall (exits X=51.620 between CN0101.15 & CN0101.17)
    await poly(1, 0.30, [P("CN0101.16"), [51.620, 51.001], [51.620, 48.600], [54.420, 45.800], [55.711, 45.800], P("J0201.32"), P("J0201.31")]);

    // J0401 Bottom GND rail bar (Top L1 + Bottom L2 plane)
    await poly(1, 0.50, [P("J0401.1"), P("J0401.3"), P("J0401.5"), P("J0401.7"), P("J0401.9")]);

    // =========================================================================
    // 2) U0301 (TPS70933DBVR) Thermal GND Chimney + 3 Thermal Vias (0.30/0.60mm)
    //    U0301.3 (EN) & U0301.4 (NC) remain 100% isolated!
    // =========================================================================
    await poly(1, 0.40, [P("U0301.2"), [64.501, 37.200], [63.400, 38.301], [62.200, 38.301], [61.000, 38.301]]);
    await via(63.400, 38.301);
    await via(62.200, 38.301);
    await via(61.000, 38.301);

    // =========================================================================
    // 3) Dedicated Closest GND Vias for All 6 Remaining SMD GND Pads (NO sharing!)
    // =========================================================================
    // N_C0301.2 (70.193, 35.999)
    await poly(1, 0.40, [P("N_C0301.2"), [71.500, 35.999]]);
    await via(71.500, 35.999);

    // N_C0302.2 (70.193, 33.101)
    await poly(1, 0.40, [P("N_C0302.2"), [71.500, 33.101]]);
    await via(71.500, 33.101);

    // N_C0303.2 (65.451, 30.099) -> clean East exit clear of J0401 & N_C0302
    await poly(1, 0.40, [P("N_C0303.2"), [66.800, 30.099], [67.100, 30.399]]);
    await via(67.100, 30.399);

    // LED0201.2 (73.350, 38.199)
    await poly(1, 0.30, [P("LED0201.2"), [72.000, 38.199]]);
    await via(72.000, 38.199);

    // LED0401.2 (73.350, 35.001)
    await poly(1, 0.30, [P("LED0401.2"), [72.300, 35.001]]);
    await via(72.300, 35.001);

    // R0203.2 (32.570, 37.546) -> slight 45-deg up-left into L2 pour interior
    await poly(1, 0.30, [P("R0203.2"), [31.654, 37.546], [31.200, 38.000]]);
    await via(31.200, 38.000);

    // =========================================================================
    // 4) Bottom Layer (L2) Active-Zone Solid GND Reference Plane (L-polygon)
    //    Covers 100% of Bus + Smart Zone; keeps all 338 universal THT holes & 260 SMD wings solder-clean!
    // =========================================================================
    const ptsMm = [
      [18.40, 37.05],
      [59.20, 37.05],
      [59.20, 24.45],
      [76.60, 24.45],
      [76.60, 57.40],
      [18.40, 57.40],
      [18.40, 37.05],
    ];
    const flat = [];
    for (let i = 0; i < ptsMm.length; i++) {
      const px = r3(ptsMm[i][0] * MM_TO_MIL);
      const py = r3(ptsMm[i][1] * MM_TO_MIL);
      if (i === 0) flat.push(px, py, "L");
      else flat.push(px, py);
    }
    const pourPoly = eda.pcb_MathPolygon.createPolygon(flat);
    const botPour = await eda.pcb_PrimitivePour.create("GND", 2, pourPoly, undefined, false, "GND_BOT_ACTIVE", 0, 10, false);
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(2500);

    // Live Total PCB DRC Verification (target: totalErrors === 0!)
    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    let totalErrors = 0;
    const nonConn = [];
    const connUnrouted = {};
    for (const cat of arr(drcRaw)) {
      const cname = String(cat?.name || "");
      const isConn = cname.toLowerCase().includes("connection error");
      for (const sub of arr(cat?.list)) {
        const items = arr(sub?.list);
        totalErrors += items.length;
        if (isConn) {
          connUnrouted[String(sub?.name || "")] = items.length;
        } else {
          for (const it of items) {
            nonConn.push({
              cat: cname,
              sub: String(sub?.name || ""),
              rule: it?.ruleName || "",
              obj1: (it?.obj1?.typeName || "") + " " + (it?.obj1?.suffix || ""),
              obj2: it?.obj2 ? ((it.obj2.typeName || "") + " " + (it.obj2.suffix || "")) : "",
            });
          }
        }
      }
    }

    let saved = false;
    if (totalErrors === 0) {
      await eda.pcb_Document.save();
      saved = true;
    }

    return {
      snap,
      createdTracks,
      createdVias,
      botPourId: botPour?.getState_PrimitiveId?.() || null,
      totalErrors,
      nonConnCount: nonConn.length,
      nonConn,
      connUnrouted,
      saved,
    };
    `,
    { projectUuid: REF.projectUuid, pcbUuid: REF.pcbUuid }
  );

  if (!fs.existsSync(SNAP_PATH) && res.snap) {
    fs.writeFileSync(SNAP_PATH, JSON.stringify(res.snap, null, 2) + "\n", "utf8");
  }
  console.log("=== GATE 6 ELECTRICAL FINISH SUMMARY ===");
  console.log(`createdGndTracks=${res.createdTracks} | createdGndVias=${res.createdVias} | botPourId=${res.botPourId}`);
  console.log(`TOTAL PCB DRC ERRORS: ${res.totalErrors} (nonConn=${res.nonConnCount}, connUnrouted=${JSON.stringify(res.connUnrouted)}) | saved=${res.saved}`);
  if (res.totalErrors > 0) {
    console.error("ANDON DRC ERRORS:", JSON.stringify({ nonConn: res.nonConn, connUnrouted: res.connUnrouted }, null, 2));
    process.exit(1);
  }
} finally {
  console.log(`[MCP] Closing & destroying CLI session ${session}...`);
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
