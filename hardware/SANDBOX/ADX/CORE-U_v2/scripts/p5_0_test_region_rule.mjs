#!/usr/bin/env node
/**
 * Phase 5 (P5-0d): Test EasyEDA Pro Rule Area ("regionType": "RULE" / "RULE_AREA" / "DRC")
 * and verify Pos/Neg DRC control on U301 0.40mm fanout.
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const OUT_PATH = path.join(ROOT, "5_route/p5_0_region_proof.json");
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
  const tmpFile = path.join(TMP_DIR, `.tmp_p5_0d_${Date.now()}.js`);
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

const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
await new Promise((r) => setTimeout(r, 2500));

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MM = 1 / 0.0254;
    const snap = (v) => Math.round(v * 1000) / 1000;

    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
    await sleep(3000);

    // 1. Probe ruleType enum 8..20 first
    const x1 = snap(39.4 * MM), y1 = snap(31.9 * MM), x2 = snap(44.6 * MM), y2 = snap(37.1 * MM);
    const poly = eda.pcb_MathPolygon.createPolygon([x1, y1, "L", x2, y1, x2, y2, x1, y2, x1, y1]);
    const enumHits = [];
    for (let k = 8; k <= 20; k++) {
      try {
        const r = await eda.pcb_PrimitiveRegion.create(1, poly, [k], "U301_FANOUT", 10);
        if (r) {
          const rid = r.getState_PrimitiveId();
          const rr = await eda.pcb_Drc.getRegionRules();
          const rawSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
          const rawLn = rawSrc.split(/\\r?\\n/).find((l) => l.includes(rid)) || "";
          enumHits.push({ k, rrCount: (rr||[]).length, rawLn });
          await eda.pcb_PrimitiveRegion.delete([rid]);
        }
      } catch {}
    }

    // 2. Patch regionType in .epcb source for candidate strings ("RULE", "RULE_AREA", "DRC", "ROOM", "CUSTOM")
    const origSrc = String((await eda.sys_FileManager.getDocumentSource()) || "");
    const r0 = await eda.pcb_PrimitiveRegion.create(1, poly, [], "U301_FANOUT", 10);
    const r0id = r0.getState_PrimitiveId();
    const srcWithReg = String((await eda.sys_FileManager.getDocumentSource()) || "");
    const patchHits = [];
    for (const rtype of ["RULE", "RULE_AREA", "REGION_RULE", "DRC", "ROOM", "SPECIAL"]) {
      const patched = srcWithReg
        .replace('"regionType":"PROHIBIT"', '"regionType":"' + rtype + '"')
        .replace('"name":"PROHIBIT"', '"name":"U301_FANOUT"');
      await eda.sys_FileManager.setDocumentSource(patched);
      await sleep(300);
      const rr = await eda.pcb_Drc.getRegionRules();
      const regs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
      patchHits.push({ rtype, regCount: regs.length, rrCount: (rr||[]).length, rr });
    }

    // Restore original clean document source (no save needed)
    await eda.sys_FileManager.setDocumentSource(origSrc);

    return { enumHits, patchHits };
    `,
    { projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  fs.writeFileSync(OUT_PATH, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("enumHits:", JSON.stringify(res.enumHits));
  console.log("patchHits:", JSON.stringify(res.patchHits));
} finally {
  try { mcpCall("session.close", { session, destroy: true }); } catch {}
}
