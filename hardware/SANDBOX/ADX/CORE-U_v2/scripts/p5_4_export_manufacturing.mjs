#!/usr/bin/env node
/**
 * Phase 5 (P5-4): Official Final Live PCB DRC Report + JLCPCB Gerber/Drill/CPL Export + Native Preview PNG
 *
 * Exports:
 *   - 5_route/pcb_drc_report.json
 *   - 5_route/manufacturing/core_u_v2_gerber.zip
 *   - 5_route/manufacturing/core_u_v2_cpl.csv
 *   - 5_route/manufacturing/core_u_v2_bom.csv (exact SHA-256 copy of frozen 3_nets/final_bom.csv)
 *   - 5_route/pcb_rendered_easyeda.png (native EasyEDA canvas render; NEVER zooms user GUI session!)
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const REF_PATH = path.join(ROOT, "3_nets/integrated/project_ref.json");
const BOM_SRC = path.join(ROOT, "3_nets/final_bom.csv");
const MFG_DIR = path.join(ROOT, "5_route/manufacturing");
const TMP_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(MFG_DIR, { recursive: true });
fs.mkdirSync(TMP_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 80 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(TMP_DIR, `.tmp_p5_4_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 80 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

// Find active GUI session first, fallback to isolated CLI
const sl = mcpCall("session.list", {});
const userSessions = (sl?.data || []).filter(
  (s) => s.status === "alive" && s.origin === "user" && String(s.title || s.path || "").includes("Sandbox_ADX_CORE_U_v2_INTEGRATED")
);
let targetSession = null;
let openedCli = false;
for (const us of userSessions.reverse()) {
  try {
    const doc = mcpInvoke(us.sessionId, `return (await eda.dmt_SelectControl?.getCurrentDocumentInfo?.()) || null;`, {}, 15000);
    if (doc && doc.documentType === 3 && doc.uuid === projectRef.pcbUuid) {
      targetSession = us.sessionId;
      break;
    }
  } catch {}
}
if (!targetSession) {
  const openResp = mcpCall("open", {});
  targetSession = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
  openedCli = true;
  await new Promise((r) => setTimeout(r, 2500));
}

try {
  const res = mcpInvoke(
    targetSession,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    function toB64(blob) {
      if (!blob) return null;
      return new Promise((resolve, reject) => {
        const fr = new FileReader();
        fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
        fr.onerror = (e) => reject(e);
        fr.readAsDataURL(blob);
      });
    }

    if (INPUT.openedCli) {
      await eda.dmt_Project.openProject(INPUT.projectUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      await eda.dmt_EditorControl.openDocument(INPUT.pcbUuid);
      await sleep(3000);
    }

    // Ensure Region Rules + Copper Pours are freshly synced and saved
    await eda.pcb_PrimitivePour.rebuildAllCopperRegions();
    await sleep(800);
    const rrs = (await eda.pcb_Drc.getRegionRules()) || [];
    for (const rr of rrs) rr["Safe Spacing"] = "CLR_SIG_STD";
    await eda.pcb_Drc.overwriteRegionRules(rrs);
    await sleep(300);
    await eda.pcb_Document.save();
    await sleep(600);

    // 1. Live PCB DRC (strict + verbose)
    const drcStrictPass = await eda.pcb_Drc.check(true, false, false);
    const drcRaw = await eda.pcb_Drc.check(true, false, true);
    const connErrors = [];
    const nonConnErrors = [];
    for (const cat of (drcRaw || [])) {
      if (cat.name === "Connection Error") {
        for (const sub of (cat.list || [])) {
          for (const item of (sub.list || [])) {
            connErrors.push({ sub: sub.name, obj1: (item.obj1?.typeName||"")+" "+(item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"")+" "+(item.obj2.suffix||"")) : "" });
          }
        }
        continue;
      }
      for (const sub of (cat.list || [])) {
        for (const item of (sub.list || [])) {
          nonConnErrors.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"")+" "+(item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"")+" "+(item.obj2.suffix||"")) : "", param: item.explanation?.param || null });
        }
      }
    }

    // 2. Native EasyEDA Rendered Preview (zoom ONLY if isolated CLI session, NEVER zoom user GUI!)
    let pcbPng = null;
    try {
      if (INPUT.openedCli) {
        try { await eda.pcb_Document.zoomToBoardOutline(); await sleep(1500); } catch {}
      }
      const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage();
      if (img) pcbPng = { name: img.name || "pcb_rendered_easyeda.png", size: img.size, b64: await toB64(img) };
    } catch (e) {
      pcbPng = { error: String(e?.message || e) };
    }

    // 3. Official Gerber + Drill ZIP export
    let gerber = null;
    try {
      const g = await eda.pcb_ManufactureData.getGerberFile("core_u_v2_gerber");
      if (g) gerber = { name: g.name, size: g.size, b64: await toB64(g) };
    } catch (e) {
      gerber = { error: String(e?.message || e) };
    }

    // 4. Official Pick-and-Place CPL CSV export
    let cpl = null;
    try {
      const c = await eda.pcb_ManufactureData.getPickAndPlaceFile("core_u_v2_cpl");
      if (c) cpl = { name: c.name, size: c.size, b64: await toB64(c) };
    } catch (e) {
      cpl = { error: String(e?.message || e) };
    }

    return {
      drcStrictPass,
      connErrorCount: connErrors.length,
      nonConnErrorCount: nonConnErrors.length,
      connErrors,
      nonConnErrors,
      regionRules: rrs.map((r) => ({ name: r.constraintName, safeSpacing: r["Safe Spacing"] })),
      pcbPng,
      gerber,
      cpl,
    };
    `,
    { openedCli, projectUuid: projectRef.projectUuid, pcbUuid: projectRef.pcbUuid }
  );

  // Save exported binaries
  const savedFiles = {};
  if (res.gerber?.b64) {
    const outPath = path.join(MFG_DIR, "core_u_v2_gerber.zip");
    const buf = Buffer.from(res.gerber.b64, "base64");
    fs.writeFileSync(outPath, buf);
    savedFiles.gerber = { path: "5_route/manufacturing/core_u_v2_gerber.zip", bytes: buf.length, sha256: crypto.createHash("sha256").update(buf).digest("hex") };
  } else {
    savedFiles.gerber = res.gerber;
  }

  if (res.cpl?.b64) {
    const xlsxPath = path.join(MFG_DIR, "core_u_v2_cpl.xlsx");
    const csvPath = path.join(MFG_DIR, "core_u_v2_cpl.csv");
    const buf = Buffer.from(res.cpl.b64, "base64");
    fs.writeFileSync(xlsxPath, buf);
    savedFiles.cpl_xlsx = { path: "5_route/manufacturing/core_u_v2_cpl.xlsx", bytes: buf.length, sha256: crypto.createHash("sha256").update(buf).digest("hex") };
    // Convert native EasyEDA XLSX export cleanly to JLCPCB UTF-8 CSV
    execFileSync("python3", ["-c", `
import csv, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
xp, cp = Path(${JSON.stringify(xlsxPath)}), Path(${JSON.stringify(csvPath)})
with zipfile.ZipFile(xp) as zf:
    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ss = ["".join(t.text or "" for t in si.findall(".//s:t", ns)) for si in ET.fromstring(zf.read("xl/sharedStrings.xml")).findall("s:si", ns)] if "xl/sharedStrings.xml" in zf.namelist() else []
    rows = []
    for row in ET.fromstring(zf.read("xl/worksheets/sheet1.xml")).findall(".//s:row", ns):
        vals = []
        for c in row.findall("s:c", ns):
            v = c.find("s:v", ns)
            vals.append("" if v is None else (ss[int(v.text)] if c.attrib.get("t","") == "s" else (v.text or "")))
        rows.append(vals)
idx = {h: i for i, h in enumerate(rows[0])}
with cp.open("w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Designator","Mid X","Mid Y","Layer","Rotation","Footprint","Comment"])
    for r in rows[1:]:
        g = lambda k: r[idx[k]] if idx[k] < len(r) else ""
        ly = "Top" if g("Layer")=="T" else ("Bottom" if g("Layer")=="B" else g("Layer"))
        w.writerow([g("Designator"), g("Mid X"), g("Mid Y"), ly, g("Rotation"), g("Footprint"), g("Comment")])
`]);
    const csvBuf = fs.readFileSync(csvPath);
    savedFiles.cpl = { path: "5_route/manufacturing/core_u_v2_cpl.csv", bytes: csvBuf.length, sha256: crypto.createHash("sha256").update(csvBuf).digest("hex") };
  } else {
    savedFiles.cpl = res.cpl;
  }

  if (res.pcbPng?.b64) {
    const outPath = path.join(ROOT, "5_route/pcb_rendered_easyeda.png");
    const buf = Buffer.from(res.pcbPng.b64, "base64");
    fs.writeFileSync(outPath, buf);
    savedFiles.pcbPng = { path: "5_route/pcb_rendered_easyeda.png", bytes: buf.length };
  } else {
    savedFiles.pcbPng = res.pcbPng;
  }

  // Copy frozen 3_nets/final_bom.csv into 5_route/manufacturing/core_u_v2_bom.csv (exact match)
  const bomBuf = fs.readFileSync(BOM_SRC);
  fs.writeFileSync(path.join(MFG_DIR, "core_u_v2_bom.csv"), bomBuf);
  savedFiles.bom = { path: "5_route/manufacturing/core_u_v2_bom.csv", bytes: bomBuf.length, sha256: crypto.createHash("sha256").update(bomBuf).digest("hex") };

  // Write official 5_route/pcb_drc_report.json
  const drcReport = {
    schema_version: "1.0",
    stage: "P5-4_final_drc_and_manufacturing",
    verifiedAt: new Date().toISOString(),
    projectUuid: projectRef.projectUuid,
    pcbUuid: projectRef.pcbUuid,
    source_sheets_sha256: projectRef.source_sheets_sha256,
    regionRules: res.regionRules,
    drcStrictPass: res.drcStrictPass,
    totalErrors: res.connErrorCount + res.nonConnErrorCount,
    connErrorCount: res.connErrorCount,
    nonConnErrorCount: res.nonConnErrorCount,
    connErrors: res.connErrors,
    nonConnErrors: res.nonConnErrors,
    exports: savedFiles,
  };
  fs.writeFileSync(path.join(ROOT, "5_route/pcb_drc_report.json"), JSON.stringify(drcReport, null, 2) + "\n", "utf8");

  console.log("=== P5-4 OFFICIAL PCB DRC & MANUFACTURING EXPORT ===");
  console.log(`drcStrictPass: ${res.drcStrictPass} | Total Errors: ${res.connErrorCount + res.nonConnErrorCount} (Conn: ${res.connErrorCount}, Non-Conn: ${res.nonConnErrorCount})`);
  console.log("Exports:", JSON.stringify(savedFiles, null, 2));
} finally {
  if (openedCli && targetSession) {
    try { mcpCall("session.close", { session: targetSession, destroy: true }); } catch {}
  }
}
