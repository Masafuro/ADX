#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Phase 7 — Step 7.1: Designator Layer Triage (Layer 3 Hero 16 vs Layer 9 Top Assembly 58)
 *
 * - ZERO modifications to component data, pads, BOM, CPL, tracks, vias, or pours!
 * - Keeps 16 Hero Designators upright (0 deg) on Layer 3 (Top Silkscreen) cleanly off all pads/vias.
 * - Moves remaining 44 small passive Designators (+ keeps 14 NT* Designators) on Layer 9 (Top Assembly Layer)
 *   with valueVisible=true so Assembly Drawings & EasyEDA inspection retain 100% of all 74 refs while
 *   Gerber .GTO stays aerospace-minimal!
 * - Verifies Phase 6 copper_lock_sha256 is 100% unchanged + Live PCB DRC === 0!
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));
const P6_VER = JSON.parse(fs.readFileSync(path.join(ROOT, "6_finish/copper_verification.json"), "utf8"));

// 16 Hero Designators kept on Layer 3 (Top Silkscreen): [x_mm, y_mm, fontSize_mil, strokeWidth_mil, angle_deg]
// Coordinates are LEFT_BOTTOM origin in mm (checked clean of pads & vias!)
const HERO_POS = {
  CN1001:  [24.2, 55.9, 44, 6.5, 0],
  U0901:   [41.5, 37.9, 40, 6.5, 0],
  U0701:   [47.7, 32.3, 40, 6.5, 0],
  U0801:   [57.5, 38.6, 40, 6.5, 0],
  R0801:   [63.7, 38.6, 40, 6.5, 0],
  U0101:   [72.8, 32.4, 40, 6.5, 0],
  U0201:   [25.6, 25.8, 40, 6.5, 0],
  U0401:   [24.6, 13.8, 40, 6.5, 0],
  U0501:   [45.7, 19.6, 40, 6.5, 0],
  Q1401:   [40.6, 12.7, 40, 6.5, 0],
  Q1201:   [50.6,  0.9, 38, 6.0, 0],
  R1101:   [57.3, 15.1, 40, 6.5, 0],
  J0301:   [20.2,  3.8, 40, 6.5, 0],
  J0601:   [78.0,  8.7, 40, 6.5, 0],
  LED1301: [40.8,  7.5, 38, 6.0, 0],
  LED1101: [56.0,  7.65, 38, 6.0, 0],
};

function sha256Obj(o) {
  return crypto.createHash("sha256").update(JSON.stringify(o)).digest("hex");
}
function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_p7s1_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
    if (out?.ok === false) throw new Error("Invoke failed: " + JSON.stringify(out));
    return out?.data?.result ?? out?.data ?? out;
  } finally {
    try { fs.unlinkSync(tmp); } catch {}
  }
}

const sl = mcpCall("session.list", {});
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session");

const res = mcpInvoke(match.sessionId, `
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
  await sleep(600);
  const MIL = 0.0254, MM_TO_MIL = 1 / 0.0254, r3 = (v) => Math.round(v*1000)/1000, arr = (x) => Array.isArray(x)?x:[];

  const attrs = arr(await eda.pcb_PrimitiveAttribute.getAll());
  let heroUpdated = 0, movedToAsm = 0, keptOnAsm = 0;
  const heroSeen = [];

  for (const a of attrs) {
    if (String(a.getState_Key?.() || "") !== "Designator") continue;
    const val = String(a.getState_Value?.() || "").trim();
    const id = a.getState_PrimitiveId();
    if (INPUT.heroPos[val]) {
      const [xmm, ymm, fsz, sw, ang] = INPUT.heroPos[val];
      await eda.pcb_PrimitiveAttribute.modify(id, {
        layer: 3,
        x: xmm * MM_TO_MIL,
        y: ymm * MM_TO_MIL,
        fontSize: fsz,
        lineWidth: sw,
        rotation: ang,
        valueVisible: true,
        keyVisible: false,
      });
      heroUpdated++;
      heroSeen.push(val);
    } else {
      const curL = a.getState_Layer?.();
      if (curL !== 9) {
        await eda.pcb_PrimitiveAttribute.modify(id, {
          layer: 9,
          valueVisible: true,
          keyVisible: false,
        });
        movedToAsm++;
      } else {
        keptOnAsm++;
      }
    }
  }

  await sleep(300);
  // Check DRC & verify copper fingerprint
  const drcRaw = await eda.pcb_Drc.check(false, false, true);
  let totalErrors = 0;
  for (const cat of arr(drcRaw)) {
    for (const sub of arr(cat?.list)) totalErrors += arr(sub?.list).length;
  }

  const tracks = arr(await eda.pcb_PrimitiveLine.getAll())
    .filter((l) => [1,2,15,16].includes(l.getState_Layer?.()))
    .map((l) => [
      String(l.getState_Net?.() || ""), l.getState_Layer(),
      r3(l.getState_LineWidth() * MIL),
      r3(l.getState_StartX() * MIL), r3(l.getState_StartY() * MIL),
      r3(l.getState_EndX() * MIL), r3(l.getState_EndY() * MIL),
    ]).sort();
  const vias = arr(await eda.pcb_PrimitiveVia.getAll())
    .map((v) => [
      String(v.getState_Net?.() || ""),
      r3(v.getState_X() * MIL), r3(v.getState_Y() * MIL),
      r3((v.getState_Diameter?.() || 0) * MIL),
      r3((v.getState_HoleDiameter?.() || 0) * MIL),
    ]).sort();
  const pours = arr(await eda.pcb_PrimitivePour.getAll())
    .map((p) => [String(p.getState_Net?.() || ""), p.getState_Layer?.()])
    .sort();

  if (totalErrors === 0) await eda.pcb_Document.save();
  return { heroUpdated, heroSeen: heroSeen.sort(), movedToAsm, keptOnAsm, totalErrors, canon: { tracks, vias, pours } };
`, { pcbUuid: REF.pcbUuid, heroPos: HERO_POS });

const curSha = sha256Obj(res.canon);
const copperUnchanged = curSha === P6_VER.phase6_copper_lock_sha256;
console.log(JSON.stringify({
  heroUpdated: res.heroUpdated,
  heroSeen: res.heroSeen,
  movedToAsm: res.movedToAsm,
  keptOnAsm: res.keptOnAsm,
  totalErrors: res.totalErrors,
  copperUnchanged,
  curSha,
  expectedSha: P6_VER.phase6_copper_lock_sha256,
}, null, 2));
if (!copperUnchanged) {
  console.error("ERROR: Copper fingerprint changed!");
  process.exit(1);
}
