#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Capture clean isolated Top Silkscreen, Bottom Silkscreen (physically flipped),
 * and Top Assembly views directly from EasyEDA Pro's native renderer, then restore
 * exact original layer visibility!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF = JSON.parse(fs.readFileSync(path.join(ROOT, "3_nets/integrated/project_ref.json"), "utf8"));

const outDir = process.argv[2] ? path.resolve(process.argv[2]) : path.join(ROOT, "outputs");
const prefix = process.argv[3] || "p7_s2";
fs.mkdirSync(outDir, { recursive: true });

function mcpCall(cmdPath, inputObj = {}) {
  return JSON.parse(execFileSync("node", [MCP, cmdPath, JSON.stringify(inputObj)], { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }));
}
function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmp = path.join(ROOT, `outputs/.tmp_cap_${Date.now()}.js`);
  fs.writeFileSync(tmp, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const out = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", session, "--file", tmp, "--timeout", String(timeoutMs)], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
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
  await sleep(500);

  const origLayers = await eda.pcb_Layer.getAllLayers();
  const origCur = await eda.pcb_Layer.getCurrentLayer();
  const origVis = origLayers.filter((l) => l.layerStatus === 1).map((l) => l.id);
  const origHid = origLayers.filter((l) => l.layerStatus !== 1).map((l) => l.id);
  const allIds = origLayers.map((l) => l.id);

  async function grab() {
    await eda.pcb_Document.zoomToBoardOutline();
    await sleep(500);
    const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
    if (!img) return null;
    return await new Promise((resolve, reject) => {
      const fr = new FileReader();
      fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
      fr.onerror = reject;
      fr.readAsDataURL(img);
    });
  }

  async function showOnly(activeId, showIds) {
    const hideIds = allIds.filter((id) => !showIds.includes(id));
    await eda.pcb_Layer.setLayerVisible(showIds);
    await eda.pcb_Layer.selectLayer(activeId);
    await eda.pcb_Layer.setLayerInvisible(hideIds);
    await sleep(300);
  }

  let topB64 = null, botB64 = null, asmB64 = null;
  try {
    // 1. Top Silkscreen + Top Copper + Outline + Multi-Layer (pads/vias)
    await showOnly(3, [1, 3, 11, 12]);
    topB64 = await grab();

    // 2. Bottom Silkscreen + Bottom Copper + Outline + Multi-Layer (pads/vias)
    await showOnly(4, [2, 4, 11, 12]);
    botB64 = await grab();

    // 3. Top Assembly (Layer 9) + Top Silkscreen (Layer 3) + Outline + Multi-Layer
    await showOnly(9, [3, 9, 11, 12]);
    asmB64 = await grab();
  } finally {
    // Always restore exact original visibility & active layer
    if (origVis.length) await eda.pcb_Layer.setLayerVisible(origVis);
    if (origHid.length) await eda.pcb_Layer.setLayerInvisible(origHid);
    if (origCur?.id) await eda.pcb_Layer.selectLayer(origCur.id);
    await eda.pcb_Document.zoomToBoardOutline();
  }
  return { topB64, botB64, asmB64 };
`, { pcbUuid: REF.pcbUuid });

const topPath = path.join(outDir, `${prefix}_top_only.png`);
const botRawPath = path.join(outDir, `${prefix}_bottom_raw.png`);
const botPath = path.join(outDir, `${prefix}_bottom_only.png`);
const asmPath = path.join(outDir, `${prefix}_assembly_top.png`);

if (res.topB64) fs.writeFileSync(topPath, Buffer.from(res.topB64, "base64"));
if (res.botB64) {
  fs.writeFileSync(botRawPath, Buffer.from(res.botB64, "base64"));
  execFileSync("python3", ["-c", `from PIL import Image; Image.open(${JSON.stringify(botRawPath)}).transpose(Image.FLIP_LEFT_RIGHT).save(${JSON.stringify(botPath)})`]);
  try { fs.unlinkSync(botRawPath); } catch {}
}
if (res.asmB64) fs.writeFileSync(asmPath, Buffer.from(res.asmB64, "base64"));

console.log(JSON.stringify({ topPath, botPath, asmPath, ok: !!(res.topB64 && res.botB64 && res.asmB64) }, null, 2));
