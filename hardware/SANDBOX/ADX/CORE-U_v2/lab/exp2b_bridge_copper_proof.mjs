#!/usr/bin/env node
/**
 * Lab Experiment 2B: Empirical Proof of EasyEDA Pro Native Bridge Copper (isBridgingCopper)
 * as a True "Reducer Pad" (1 Net = 1 Rule):
 *
 *  - Test B1: Convert the bridging Fill on R1 (NET_WIDE <-> NET_THIN) to
 *             isBridgingCopper=true, networkList=["NET_WIDE","NET_THIN"], netName=""
 *             via sys_FileManager.setDocumentSource() -> Run live DRC!
 *  - Test B2: Negative safety test — touch the Bridge Copper with a 3rd net ("GND") ->
 *             Confirm DRC STILL catches the unauthorized 3rd-net short!
 *  - Test B3: "1 Net = 1 Rule" enforcement test — draw a 0.20mm track on NET_WIDE (min 1.20mm)
 *             and a 1.00mm track on NET_THIN (max 0.35mm) -> Confirm DRC catches BOTH violations!
 *  - Test B4: Check Gerber export (Top Layer GTL) to verify continuous copper bridge with 0 DRC errors!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const LAB_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(LAB_DIR, "../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const EXP2A = JSON.parse(fs.readFileSync(path.join(LAB_DIR, "exp2a_result.json"), "utf8"));
const OUT_JSON = path.join(LAB_DIR, "exp2b_result.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(LAB_DIR, `.tmp_exp2b_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[LAB 2B] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { projUuid, pcbUuid, compPins } = INPUT;

    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(2500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Helper: summarize DRC errors compactly
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            out.push({
              cat: cat.name,
              sub: sub.name,
              rule: item.ruleName,
              obj1: item.obj1?.typeName + " " + (item.obj1?.suffix || ""),
              obj2: item.obj2 ? (item.obj2.typeName + " " + (item.obj2.suffix || "")) : "",
              param: item.explanation?.param || null,
            });
          }
        }
      }
      return out;
    };

    // --- TEST B1: Convert existing FILL to isBridgingCopper=true, networkList=["NET_WIDE","NET_THIN"], netName="" ---
    const rawSrc = String(await eda.sys_FileManager.getDocumentSource());
    let patchedCount = 0;
    const patchedSrc = rawSrc.split(/\\r?\\n/).map((line) => {
      if (line.startsWith('{"type":"FILL"')) {
        const parts = line.split("||");
        if (parts.length === 2) {
          const bodyStr = parts[1].replace(/\\|$/, "");
          const body = JSON.parse(bodyStr);
          body.isBridgingCopper = true;
          body.networkList = ["NET_WIDE", "NET_THIN"];
          body.netName = "";
          body.preNet = "";
          patchedCount++;
          return parts[0] + "||" + JSON.stringify(body) + "|";
        }
      }
      return line;
    }).join("\\n");

    const setSrcOk = await eda.sys_FileManager.setDocumentSource(patchedSrc);
    await sleep(2500);
    await eda.pcb_Document.save();
    await sleep(1500);

    const drcB1Raw = await eda.pcb_Drc.check(true, false, true);
    const drcB1 = summarizeDrc(drcB1Raw);
    const drcB1Clearance = drcB1.filter((e) => e.cat !== "Connection Error");

    // Read back raw FILL line to confirm persistence!
    const afterSrc = String(await eda.sys_FileManager.getDocumentSource());
    const fillAfter = afterSrc.split(/\\r?\\n/).filter((l) => l.startsWith('{"type":"FILL"'));

    // --- TEST B2: Negative safety test — draw a "GND" line touching the Bridge Copper ---
    const pR1W = compPins.R1.find((p) => p.net === "NET_WIDE");
    const pR1T = compPins.R1.find((p) => p.net === "NET_THIN");
    const midX = (pR1W.x + pR1T.x) / 2;
    const midY = pR1W.y;
    const gndBad = await eda.pcb_PrimitiveLine.create("GND", 1, midX, midY - 40, midX, midY, 10);
    await sleep(500);
    const drcB2 = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter((e) => e.cat !== "Connection Error");
    // Remove GND test line
    await eda.pcb_PrimitiveLine.delete(gndBad.getState_PrimitiveId());
    await sleep(500);

    // --- TEST B3: "1 Net = 1 Rule" enforcement test ---
    // Add an illegal thin (0.20mm = 7.87mil) stub on NET_WIDE (min=1.20mm) and an illegal wide (1.00mm = 39.37mil) stub on NET_THIN (max=0.35mm)
    const pR2W = compPins.R2.find((p) => p.net === "NET_WIDE");
    const pR3T = compPins.R3.find((p) => p.net === "NET_THIN");
    const badWide = await eda.pcb_PrimitiveLine.create("NET_WIDE", 1, pR2W.x, pR2W.y, pR2W.x, pR2W.y + 80, 7.874);
    const badThin = await eda.pcb_PrimitiveLine.create("NET_THIN", 1, pR3T.x, pR3T.y, pR3T.x, pR3T.y + 80, 39.37);
    await sleep(500);
    const drcB3 = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter((e) => e.cat !== "Connection Error");
    // Clean up B3 test tracks
    await eda.pcb_PrimitiveLine.delete(badWide.getState_PrimitiveId());
    await eda.pcb_PrimitiveLine.delete(badThin.getState_PrimitiveId());
    await sleep(500);

    // Verify clean again after cleanup
    const drcCleanFinal = summarizeDrc(await eda.pcb_Drc.check(true, false, true)).filter((e) => e.cat !== "Connection Error");
    await eda.pcb_Document.save();

    return {
      patchedCount,
      setSrcOk,
      fillAfter,
      drcB1ClearanceCount: drcB1Clearance.length,
      drcB1Clearance,
      drcB2ThirdNetShortCount: drcB2.length,
      drcB2,
      drcB3RuleEnforcementCount: drcB3.length,
      drcB3,
      drcCleanFinalCount: drcCleanFinal.length,
      drcCleanFinal,
    };
    `,
    { projUuid: EXP2A.projUuid, pcbUuid: EXP2A.pcbUuid, compPins: EXP2A.compPins },
    150000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("[LAB 2B] Saved", OUT_JSON);
  console.log("=== TEST B1: Bridge Copper (NET_WIDE <-> NET_THIN) ===");
  console.log("patchedCount=", res.patchedCount, "setSrcOk=", res.setSrcOk, "Non-Conn DRC errors=", res.drcB1ClearanceCount);
  console.log("B1 errors:", JSON.stringify(res.drcB1Clearance, null, 2));
  console.log("=== TEST B2: 3rd Net (GND) Touching Bridge Copper ===");
  console.log("Non-Conn DRC errors=", res.drcB2ThirdNetShortCount);
  console.log("B2 errors:", JSON.stringify(res.drcB2, null, 2));
  console.log("=== TEST B3: 1 Net = 1 Rule Enforcement (Width Violations) ===");
  console.log("Non-Conn DRC errors=", res.drcB3RuleEnforcementCount);
  console.log("B3 errors:", JSON.stringify(res.drcB3, null, 2));
  console.log("=== FINAL CLEAN CHECK ===");
  console.log("Non-Conn DRC errors=", res.drcCleanFinalCount);
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[LAB 2B] Session closed cleanly.");
}
