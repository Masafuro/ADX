#!/usr/bin/env node
/**
 * Lab Experiment 2C:
 * Verify manufacturing outputs for the isBridgingCopper Reducer Pad:
 *  1. Set R1 (our Reducer symbol on SCH) to Add into BOM = false, Add into PCB = true -> verify BOM omits R1 while PCB keeps R1!
 *  2. Export PCB Gerber ZIP -> verify TopLayer (.GTL) contains the Bridge Copper Fill polygon!
 *  3. Export PCB PNG -> save to lab/reducer_pad_pcb.png for visual inspection!
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const LAB_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(LAB_DIR, "../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const EXP2A = JSON.parse(fs.readFileSync(path.join(LAB_DIR, "exp2a_result.json"), "utf8"));
const OUT_JSON = path.join(LAB_DIR, "exp2c_result.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(LAB_DIR, `.tmp_exp2c_${Date.now()}.js`);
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
console.log("[LAB 2C] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result).split(",")[1] || "");
        fr.onerror = rej;
        fr.readAsDataURL(blob);
      });
    }
    function readText(blob) {
      if (!blob) return null;
      if (typeof blob.text === "function") return blob.text();
      return new Promise((res, rej) => {
        const fr = new FileReader();
        fr.onload = () => res(String(fr.result || ""));
        fr.onerror = rej;
        fr.readAsText(blob);
      });
    }

    const { projUuid, pcbUuid } = INPUT;
    await eda.dmt_Project.openProject(projUuid);
    await sleep(3000);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // 1. Open SCH, set R1 to addIntoBom = false, addIntoPcb = true, export BOM!
    const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
    await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    await sleep(2000);

    const schComps = await eda.sch_PrimitiveComponent.getAll();
    let r1Modified = false;
    for (const c of schComps) {
      if (c.getState_Designator?.() === "R1") {
        await eda.sch_PrimitiveComponent.modify(c.getState_PrimitiveId(), {
          addIntoBom: false,
          addIntoPcb: true,
        });
        r1Modified = true;
      }
    }
    await eda.sch_Document.save();
    await sleep(1500);

    const bomBlob = await eda.sch_ManufactureData.getBomFile("lab_bom", "csv");
    const bomCsv = await readText(bomBlob);

    // 2. Open PCB, importChanges, verify R1 STILL exists on PCB & isBridgingCopper STILL persists, export Gerber & PNG!
    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(2500);
    await eda.pcb_Document.importChanges(undefined, true);
    await sleep(2500);

    const pcbComps = (await eda.pcb_PrimitiveComponent.getAll()).map((c) => ({
      ref: c.getState_Designator?.(),
      addIntoBom: c.getState_AddIntoBom?.(),
    }));
    const docSrc = String(await eda.sys_FileManager.getDocumentSource());
    const fillLinesAfterImport = docSrc.split(/\\r?\\n/).filter((l) => l.startsWith('{"type":"FILL"'));

    // Run DRC after importChanges!
    const drcAfterImport = await eda.pcb_Drc.check(true, false, true);
    const nonConnErrs = [];
    for (const cat of (drcAfterImport || [])) {
      if (cat.name === "Connection Error") continue;
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) nonConnErrs.push({ cat: cat.name, sub: sub.name, rule: item.ruleName });
      }
    }

    // Export Gerber ZIP
    let gerberB64 = null, gerberErr = null;
    try {
      const gb = await eda.pcb_ManufactureData.getGerberFile("lab_reducer_gerber");
      gerberB64 = await toB64(gb);
    } catch (e) {
      gerberErr = String(e?.message || e);
    }

    // Export PCB CPL/BOM if available
    let pcbBomCsv = null;
    try {
      const pb = await eda.pcb_ManufactureData.getBomFile("lab_pcb_bom", "csv");
      pcbBomCsv = await readText(pb);
    } catch {}

    // Export PCB PNG
    let pngB64 = null;
    try {
      await eda.dmt_EditorControl.zoomToAllPrimitives?.();
      await sleep(500);
      const png = await eda.pcb_ManufactureData.getPngFile?.("lab_reducer_pcb", { width: 1600 });
      if (png) pngB64 = await toB64(png);
    } catch {}

    return {
      r1Modified,
      schBomCsv: bomCsv,
      pcbBomCsv,
      pcbComps,
      fillLinesAfterImport,
      nonConnErrs,
      gerberSize: gerberB64 ? gerberB64.length : 0,
      gerberB64,
      gerberErr,
      pngB64,
    };
    `,
    { projUuid: EXP2A.projUuid, pcbUuid: EXP2A.pcbUuid },
    150000
  );

  // Extract Gerber Top Layer & check for Bridge Copper polygon
  let gerberSummary = {};
  if (res.gerberB64) {
    const zipPath = path.join(LAB_DIR, "lab_reducer_gerber.zip");
    fs.writeFileSync(zipPath, Buffer.from(res.gerberB64, "base64"));
    const inspectPy = `
import zipfile, pathlib, json, sys
z = zipfile.ZipFile(sys.argv[1])
names = sorted(z.namelist())
gtl = [n for n in names if n.lower().endswith(".gtl") or "toplayer" in n.lower()]
gtl_text = z.read(gtl[0]).decode("utf-8", errors="ignore") if gtl else ""
# Look for G36 (region/fill start) in TopLayer GTL!
g36_count = gtl_text.count("G36*")
# Extract region blocks around our fill
regions = []
in_r = False
cur = []
for line in gtl_text.splitlines():
    if line.strip() == "G36*":
        in_r = True
        cur = [line]
    elif in_r:
        cur.append(line)
        if line.strip() == "G37*":
            regions.append("\\n".join(cur))
            in_r = False
print(json.dumps({"files": names, "gtl_file": gtl, "g36_region_count": g36_count, "region_samples": regions[:3]}))
`;
    gerberSummary = JSON.parse(execFileSync("python3", ["-c", inspectPy, zipPath], { encoding: "utf8" }));
  }
  if (res.pngB64) {
    fs.writeFileSync(path.join(LAB_DIR, "reducer_pad_pcb.png"), Buffer.from(res.pngB64, "base64"));
  }

  const saveObj = { ...res, gerberB64: undefined, pngB64: undefined, gerberSummary };
  fs.writeFileSync(OUT_JSON, JSON.stringify(saveObj, null, 2) + "\n", "utf8");
  console.log("[LAB 2C] Saved", OUT_JSON);
  console.log("SCH BOM (check R1 omitted!):\n" + res.schBomCsv);
  console.log("PCB Comps (check R1 kept!):", res.pcbComps);
  console.log("Fill after importChanges (persistence!):", res.fillLinesAfterImport);
  console.log("Non-Conn DRC errors after importChanges:", res.nonConnErrs.length);
  console.log("Gerber TopLayer G36 copper regions:", JSON.stringify(gerberSummary, null, 2));
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[LAB 2C] Session closed cleanly.");
}
