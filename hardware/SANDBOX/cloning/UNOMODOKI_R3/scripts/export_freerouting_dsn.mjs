#!/usr/bin/env node
/**
 * Non-destructive FreeRouting Pre-Routing DSN Exporter for UNOMODOKI R3.
 *
 * Opens Sandbox_UNOMODOKI_R3 in an isolated CLI session, NEVER calls save(),
 * and destroys the session in finally{} so the completed project on disk stays 100% intact.
 *
 * Outputs in hardware/SANDBOX/cloning/UNOMODOKI_R3/outputs/freerouting_test/:
 *   1. unomodoki_r3_01_u3_unrouted.dsn   (U3 state: 0 tracks, 0 vias, 0 pours, 112 ratlines)
 *   2. unomodoki_r3_02_u4a_locked.dsn    (U4-a state: 24 critical nets / 140 tracks + 10 vias with primitiveLock=true, 0 pours, 68 ratlines)
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const BASE = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(BASE, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_DIR = path.join(BASE, "outputs/freerouting_test");
fs.mkdirSync(OUT_DIR, { recursive: true });

// Reconstruct exact U4-a critical tracks & vias from pcb_placed_pads.json
const padData = JSON.parse(fs.readFileSync(path.join(BASE, "outputs/pcb_placed_pads.json"), "utf8"));
const P = (ref, num) => {
  const p = padData.byRef[ref]?.pads[String(num)];
  if (!p) throw new Error(`Missing pad ${ref}.${num}`);
  return p;
};

const TOP = 1;
const BOT = 2;
const tracks = [];
const vias = [];

const addPath = (net, layer, width, pts) => {
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, y1] = pts[i];
    const [x2, y2] = pts[i + 1];
    if (Math.abs(x1 - x2) < 0.01 && Math.abs(y1 - y2) < 0.01) continue;
    tracks.push([net, layer, x1, y1, x2, y2, width]);
  }
};
const addVia = (net, x, y, hole = 12, dia = 22) => {
  vias.push([net, x, y, hole, dia]);
};

// 1. USB-C CRITICAL NETS
{
  const a4 = P("J_USB", "A4B9");
  const b4 = P("J_USB", "B4A9");
  const f1 = P("F1", "1");
  addPath("VBUS", TOP, 14, [[a4.x, a4.y], [1310, a4.y], [1310, f1.y], [f1.x, f1.y]]);
  addPath("VBUS", TOP, 12, [[b4.x, b4.y], [1295, b4.y], [1295, 2325]]);
  addVia("VBUS", 1295, 2325);
  addVia("VBUS", 1290, f1.y);
  addPath("VBUS", BOT, 18, [[1295, 2325], [1290, 2340], [1290, f1.y]]);
  addPath("VBUS", TOP, 16, [[1290, f1.y], [1310, f1.y]]);
}
{
  const a5 = P("J_USB", "A5"), r1 = P("R1", "1");
  addPath("USB_CC1", TOP, 7, [[a5.x, a5.y], [1295, a5.y], [1325, r1.y], [r1.x, r1.y]]);
  const b5 = P("J_USB", "B5"), r2 = P("R2", "1");
  addPath("USB_CC2", TOP, 7, [[b5.x, b5.y], [1385, b5.y], [1400, r2.y], [r2.x, r2.y]]);
}
{
  const a6 = P("J_USB", "A6"), b6 = P("J_USB", "B6"), u2dp = P("U2", "5");
  const a7 = P("J_USB", "A7"), b7 = P("J_USB", "B7"), u2dn = P("U2", "6");
  addPath("USB_DN", TOP, 6, [[b7.x, b7.y], [1300, b7.y], [1310, 2538], [1325, 2538]]);
  addVia("USB_DN", 1325, 2538);
  addPath("USB_DN", TOP, 6, [[a7.x, a7.y], [1305, a7.y], [1315, 2480], [1325, 2480]]);
  addVia("USB_DN", 1325, 2480);
  addPath("USB_DN", BOT, 9, [[1325, 2538], [1325, 2480], [1325, 1995], [1795, 1995], [1795, 2060]]);
  addVia("USB_DN", 1795, 2060);
  addPath("USB_DN", TOP, 9, [[1795, 2060], [u2dn.x, u2dn.y]]);

  addPath("USB_DP", TOP, 6, [[a6.x, a6.y], [1365, a6.y]]);
  addPath("USB_DP", TOP, 6, [[b6.x, b6.y], [1300, b6.y], [1318, 2452], [1365, 2452], [1365, a6.y]]);
  addVia("USB_DP", 1365, 2452);
  addPath("USB_DP", BOT, 9, [[1365, 2452], [1365, 2030], [1745, 2030], [1745, 2060]]);
  addVia("USB_DP", 1745, 2060);
  addPath("USB_DP", TOP, 9, [[1745, 2060], [u2dp.x, u2dp.y]]);
}

// 2. 16MHz CRYSTAL + U1 LOCAL +5V
{
  const u1x1 = P("U1", "7"), y1x1 = P("Y1", "1"), c10 = P("C10", "1");
  const u1x2 = P("U1", "8"), y1x2 = P("Y1", "3"), c11 = P("C11", "1");
  const u1v6 = P("U1", "6"), u1v4 = P("U1", "4"), c4 = P("C4", "1");
  addPath("+5V", TOP, 10, [[u1v6.x, u1v6.y], [3085, u1v6.y], [3100, c4.y], [c4.x, c4.y]]);
  addPath("+5V", TOP, 10, [[u1v4.x, u1v4.y], [3085, u1v4.y], [3085, u1v6.y]]);
  addPath("XTAL2", TOP, 9, [[u1x2.x, u1x2.y], [3065, u1x2.y], [3065, 2235], [y1x2.x, 2235], [y1x2.x, y1x2.y]]);
  addPath("XTAL2", TOP, 9, [[y1x2.x, y1x2.y], [3275, y1x2.y], [3275, c11.y], [c11.x, c11.y]]);
  addPath("XTAL1", TOP, 9, [[u1x1.x, u1x1.y], [3045, u1x1.y]]);
  addVia("XTAL1", 3045, u1x1.y);
  addVia("XTAL1", y1x1.x, 1805);
  addVia("XTAL1", c10.x, 2015);
  addPath("XTAL1", BOT, 9, [[3045, u1x1.y], [3045, 1805], [y1x1.x, 1805], [3255, 1805], [3255, 2015], [c10.x, 2015]]);
  addPath("XTAL1", TOP, 9, [[y1x1.x, 1805], [y1x1.x, y1x1.y]]);
  addPath("XTAL1", TOP, 9, [[c10.x, 2015], [c10.x, c10.y]]);
}

// 3. 3.3V LDO POWER RAIL + LOCAL +5V / AREF / RESET
{
  const u3o4 = P("U3", "4"), u3o2 = P("U3", "2"), c9 = P("C9", "1"), jp33 = P("J_POWER", "4");
  addPath("+3V3", TOP, 20, [[u3o4.x, u3o4.y], [u3o2.x, u3o2.y], [1630, u3o2.y], [1630, c9.y], [c9.x, c9.y]]);
  addPath("+3V3", TOP, 20, [[c9.x, c9.y], [c9.x, 1340], [jp33.x, 1340], [jp33.x, jp33.y]]);
  const u3in = P("U3", "3"), c8 = P("C8", "1");
  addPath("+5V", TOP, 20, [[u3in.x, u3in.y], [c8.x, u3in.y], [c8.x, c8.y]]);
  const f1o = P("F1", "2"), c7 = P("C7", "1");
  addPath("+5V", TOP, 16, [[f1o.x, f1o.y], [1565, c7.y], [c7.x, c7.y]]);
  const u2v = P("U2", "16"), c2 = P("C2", "1");
  addPath("+5V", TOP, 12, [[u2v.x, u2v.y], [u2v.x, 2410], [c2.x, 2410], [c2.x, c2.y]]);
  const u1av = P("U1", "18"), c5 = P("C5", "1");
  addPath("+5V", TOP, 12, [[u1av.x, u1av.y], [2575, u1av.y], [2575, c5.y], [c5.x, c5.y]]);
  const r9p = P("R9", "1"), d1k = P("D1", "1");
  addPath("+5V", TOP, 12, [[r9p.x, r9p.y], [d1k.x, r9p.y], [d1k.x, d1k.y]]);
  const u1aref = P("U1", "20"), c6 = P("C6", "1");
  addPath("AREF", TOP, 10, [[u1aref.x, u1aref.y], [c6.x, u1aref.y], [c6.x, c6.y]]);
  const r9r = P("R9", "2"), d1a = P("D1", "2");
  addPath("RESET", TOP, 10, [[r9r.x, r9r.y], [d1a.x, r9r.y], [d1a.x, d1a.y]]);
}

// 4. CH340C LOCAL + LED SERIES RESISTORS
{
  const u2v3 = P("U2", "4"), c1 = P("C1", "1");
  addPath("CH340_V3", TOP, 10, [[u2v3.x, u2v3.y], [u2v3.x, c1.y], [c1.x, c1.y]]);
  const u2dtr = P("U2", "13"), c3 = P("C3", "1");
  addPath("CH340_DTR", TOP, 10, [[u2dtr.x, u2dtr.y], [u2dtr.x, c3.y], [c3.x, c3.y]]);
  const ledPairs = [
    ["LED_PWR_A", "R5", "2", "LED_PWR", "2", +38],
    ["LED_L_A",   "R8", "2", "LED_L",   "1", +38],
    ["LED_TX_A",  "R6", "2", "LED_TX",  "1", +38],
    ["LED_RX_A",  "R7", "2", "LED_RX",  "2", +38]
  ];
  for (const [net, rRef, rPin, lRef, lPin, dy] of ledPairs) {
    const a = P(rRef, rPin), b = P(lRef, lPin);
    addPath(net, TOP, 10, [[a.x, a.y], [a.x, a.y + dy], [b.x, a.y + dy], [b.x, b.y]]);
  }
}

// 5. TOP DIGITAL PARALLEL BUS (D12..D5)
{
  const topBus = [
    ["D12", "U1", "16", "J_DIG_HI", "6",  2360],
    ["D11", "U1", "15", "J_DIG_HI", "7",  2395],
    ["D10", "U1", "14", "J_DIG_HI", "8",  2430],
    ["D9",  "U1", "13", "J_DIG_HI", "9",  2465],
    ["D8",  "U1", "12", "J_DIG_HI", "10", 2500],
    ["D7",  "U1", "11", "J_DIG_LO", "1",  2535],
    ["D6",  "U1", "10", "J_DIG_LO", "2",  2500],
    ["D5",  "U1", "9",  "J_DIG_LO", "3",  2465]
  ];
  for (const [net, uRef, uPin, hRef, hPin, kneeY] of topBus) {
    const a = P(uRef, uPin), b = P(hRef, hPin);
    const dx = b.x - a.x;
    const diag = Math.min(Math.abs(dx), 2900 - kneeY);
    const sx = dx >= 0 ? a.x + diag : a.x - diag;
    addPath(net, TOP, 10, [[a.x, a.y], [a.x, kneeY], [sx, kneeY + diag], [b.x, kneeY + diag], [b.x, b.y]]);
  }
}

// 6. BOTTOM ANALOG PARALLEL BUS (A0..A5)
{
  const a0u = P("U1", "23"), a0h = P("J_ANALOG", "1");
  const a1u = P("U1", "24"), a1h = P("J_ANALOG", "2");
  addPath("A0", TOP, 10, [[a0u.x, a0u.y], [2585, a0u.y], [2585, 1620], [a0h.x, 1205], [a0h.x, a0h.y]]);
  addPath("A1", TOP, 10, [[a1u.x, a1u.y], [2615, a1u.y], [2615, 1640], [a1h.x, 1155], [a1h.x, a1h.y]]);
  const botBus = [
    ["A2", "U1", "25", "J_ANALOG", "3", 1740],
    ["A3", "U1", "26", "J_ANALOG", "4", 1775],
    ["A4_SDA", "U1", "27", "J_ANALOG", "5", 1810],
    ["A5_SCL", "U1", "28", "J_ANALOG", "6", 1845]
  ];
  for (const [net, uRef, uPin, hRef, hPin, kneeY] of botBus) {
    const a = P(uRef, uPin), b = P(hRef, hPin);
    const dx = b.x - a.x;
    const diag = Math.min(Math.abs(dx), kneeY - 1220);
    const sx = a.x + diag;
    addPath(net, TOP, 10, [[a.x, a.y], [a.x, kneeY], [sx, kneeY - diag], [b.x, kneeY - diag], [b.x, b.y]]);
  }
}

function mcpCall(cmd, obj = {}) {
  return JSON.parse(execFileSync("node", [MCP_HELPER, cmd, JSON.stringify(obj)], {
    encoding: "utf8",
    maxBuffer: 50 * 1024 * 1024,
  }));
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(OUT_DIR, `.tmp_dsn_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = execFileSync("node", [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)], {
      encoding: "utf8",
      maxBuffer: 50 * 1024 * 1024,
    });
    const parsed = JSON.parse(out);
    if (parsed?.ok === false) throw new Error(`Invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));

console.log(`[PREP] U4-a geometry ready: ${tracks.length} tracks, ${vias.length} vias.`);
console.log("[MCP] Opening isolated EasyEDA CLI session (non-destructive, NO save)...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session;
if (!session) throw new Error(`Failed to open session: ${JSON.stringify(openResp)}`);
console.log(`[MCP] Session opened: ${session}`);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    async function blobToText(blob) {
      if (!blob) return null;
      if (typeof blob.text === "function") return await blob.text();
      return await new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result || ""));
        fr.onerror = rej;
        fr.readAsText(blob);
      });
    }

    // 1. Locate Sandbox_UNOMODOKI_R3 across all local/accessible teams
    const candidateTeams = [];
    try {
      const teams = (await eda.dmt_Team.getAllTeamsInfo()) || [];
      for (const t of teams) {
        if (t?.uuid) candidateTeams.push(t.uuid);
      }
    } catch {}
    for (const fallback of [
      "C:\\\\Users\\\\apa22\\\\Documents\\\\EasyEDA-Pro\\\\projects",
      "C:/Users/apa22/Documents/EasyEDA-Pro/projects",
    ]) {
      if (!candidateTeams.includes(fallback)) candidateTeams.push(fallback);
    }

    let targetProj = null;
    const seenNames = [];
    for (const t of candidateTeams) {
      let uuids = [];
      try {
        uuids = (await eda.dmt_Project.getAllProjectsUuid(t)) || [];
      } catch {}
      for (const u of uuids) {
        if (seenNames.some((s) => s.uuid === u)) continue;
        try {
          const info = await eda.dmt_Project.getProjectInfo(u);
          const nm = info?.friendlyName || info?.name || "";
          seenNames.push({ uuid: u, name: nm, team: t });
          if (nm === "Sandbox_UNOMODOKI_R3" || nm.toLowerCase().includes("unomodoki")) {
            targetProj = { uuid: u, name: nm };
          }
        } catch {}
      }
      if (targetProj) break;
    }
    if (!targetProj) {
      throw new Error("Could not find Sandbox_UNOMODOKI_R3. Projects found: " + JSON.stringify(seenNames));
    }

    await eda.dmt_Project.openProject(targetProj.uuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
    if (!pcbs.length) throw new Error("No PCB found in " + targetProj.name);
    await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Inspect existing rule config & net classes
    const ruleName = await eda.pcb_Drc.getCurrentRuleConfigurationName?.();
    const netClasses = await eda.pcb_Drc.getAllNetClasses?.();

    // 2. Strip copper pours, copper tracks (L1/L2), copper arcs (L1/L2), and vias IN MEMORY ONLY (NEVER SAVE!)
    const deleted = { pours: 0, lines: 0, arcs: 0, vias: 0 };
    try {
      const pours = (await eda.pcb_PrimitivePour.getAll()) || [];
      if (pours.length) {
        await eda.pcb_PrimitivePour.delete(pours.map((p) => p.getState_PrimitiveId()));
        deleted.pours = pours.length;
      }
    } catch {}
    for (const lyr of [1, 2]) {
      try {
        const lines = (await eda.pcb_PrimitiveLine.getAll(undefined, lyr)) || [];
        if (lines.length) {
          await eda.pcb_PrimitiveLine.delete(lines.map((l) => l.getState_PrimitiveId()));
          deleted.lines += lines.length;
        }
      } catch {}
      try {
        const arcs = (await eda.pcb_PrimitiveArc.getAll(undefined, lyr)) || [];
        if (arcs.length) {
          await eda.pcb_PrimitiveArc.delete(arcs.map((a) => a.getState_PrimitiveId()));
          deleted.arcs += arcs.length;
        }
      } catch {}
    }
    try {
      const oldVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
      if (oldVias.length) {
        await eda.pcb_PrimitiveVia.delete(oldVias.map((v) => v.getState_PrimitiveId()));
        deleted.vias = oldVias.length;
      }
    } catch {}

    await sleep(2000);
    const rlU3 = await eda.pcb_Document.getRatlines();
    const dsnU3Blob = await eda.pcb_ManufactureData.getDsnFile("unomodoki_r3_01_u3_unrouted");
    const dsnU3Text = await blobToText(dsnU3Blob);

    // 3. Re-create U4-a 10 vias + 140 critical tracks with primitiveLock = true!
    // Via-Before-Track rule!
    let vOk = 0, tOk = 0;
    const createErrs = [];
    for (const [net, x, y, hole, dia] of INPUT.vias) {
      try {
        await eda.pcb_PrimitiveVia.create(net, x, y, hole, dia, 0, null, null, true);
        vOk++;
      } catch (e) { createErrs.push("via " + net + ": " + String(e?.message || e)); }
    }
    for (const [net, lyr, x1, y1, x2, y2, w] of INPUT.tracks) {
      try {
        await eda.pcb_PrimitiveLine.create(net, lyr, x1, y1, x2, y2, w, true);
        tOk++;
      } catch (e) { createErrs.push("line " + net + ": " + String(e?.message || e)); }
    }
    await sleep(2500);

    // Verify lock states actually persisted in memory
    let lockedLines = 0, totalLines = 0, lockedVias = 0, totalVias = 0;
    for (const lyr of [1, 2]) {
      const lines = (await eda.pcb_PrimitiveLine.getAll(undefined, lyr)) || [];
      totalLines += lines.length;
      lockedLines += lines.filter((l) => l.getState_PrimitiveLock?.() === true).length;
    }
    const curVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    totalVias = curVias.length;
    lockedVias = curVias.filter((v) => v.getState_PrimitiveLock?.() === true).length;

    const rlU4a = await eda.pcb_Document.getRatlines();
    const dsnU4aBlob = await eda.pcb_ManufactureData.getDsnFile("unomodoki_r3_02_u4a_locked");
    const dsnU4aText = await blobToText(dsnU4aBlob);

    return {
      targetProj,
      pcbUuid: pcbs[0].uuid,
      ruleName,
      netClasses,
      deleted,
      u3Ratlines: rlU3?.total ?? null,
      u3DsnName: dsnU3Blob?.name ?? null,
      u3DsnLen: dsnU3Text?.length ?? 0,
      u3DsnText: dsnU3Text,
      u4aCreate: { vOk, tOk, errs: createErrs.slice(0, 10) },
      u4aVerify: { totalLines, lockedLines, totalVias, lockedVias },
      u4aRatlines: rlU4a?.total ?? null,
      u4aDsnName: dsnU4aBlob?.name ?? null,
      u4aDsnLen: dsnU4aText?.length ?? 0,
      u4aDsnText: dsnU4aText,
    };
    `,
    { tracks, vias },
    120000
  );

  const p1 = path.join(OUT_DIR, "unomodoki_r3_01_u3_unrouted.dsn");
  const p2 = path.join(OUT_DIR, "unomodoki_r3_02_u4a_locked.dsn");
  if (res.u3DsnText) fs.writeFileSync(p1, res.u3DsnText, "utf8");
  if (res.u4aDsnText) fs.writeFileSync(p2, res.u4aDsnText, "utf8");

  const summary = { ...res };
  delete summary.u3DsnText;
  delete summary.u4aDsnText;
  console.log("[RESULT]", JSON.stringify(summary, null, 2));
  console.log(`[SAVED] ${p1} (${res.u3DsnLen} chars)`);
  console.log(`[SAVED] ${p2} (${res.u4aDsnLen} chars)`);
} finally {
  console.log(`[MCP] Destroying CLI session ${session} WITHOUT saving (original Sandbox_UNOMODOKI_R3 untouched)...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[MCP] Session destroyed cleanly.");
  } catch (e) {
    console.error("[MCP] Warning closing session:", e.message);
  }
}
