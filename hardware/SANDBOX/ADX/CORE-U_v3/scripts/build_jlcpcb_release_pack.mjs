#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * Build Final JLCPCB Ordering Release Pack (release_jlcpcb/):
 *   1. 1_ADX_CORE_U_v3_gerber.zip  (byte-identical copy of 7_silk/manufacturing/ADX_CORE_U_v3_gerber.zip)
 *   2. 2_ADX_CORE_U_v3_bom.csv     (JLCPCB official 4-column UTF-8 BOM: Comment,Designator,Footprint,LCSC Part # — 60 parts / 30 rows, 0 NT*)
 *   3. 3_ADX_CORE_U_v3_cpl.csv     (JLCPCB official 5-column UTF-8 CPL: Designator,Mid X,Mid Y,Layer,Rotation, Layer=Top — 60 parts, 0 NT*)
 *   4. archive/Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final.epro (final frozen EasyEDA Pro project snapshot)
 *   5. SHA256SUMS.txt              (cryptographic manifest of all release files)
 */
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const MFG = path.join(ROOT, "7_silk/manufacturing");
const REL = path.join(ROOT, "release_jlcpcb");
const ARCH = path.join(REL, "archive");
fs.mkdirSync(ARCH, { recursive: true });

function sha256(buf) {
  return crypto.createHash("sha256").update(buf).digest("hex");
}

// 1. Copy Gerber ZIP byte-for-byte
const srcGerber = path.join(MFG, "ADX_CORE_U_v3_gerber.zip");
const dstGerber = path.join(REL, "1_ADX_CORE_U_v3_gerber.zip");
fs.copyFileSync(srcGerber, dstGerber);

// 2 & 3. Generate strict JLCPCB 4-col BOM & 5-col CPL using Python csv stdlib (exact RFC-4180 quoting)
const pyVerify = execFileSync("python3", ["-c", `
import csv, json, pathlib, re

mfg = pathlib.Path(${JSON.stringify(MFG)})
rel = pathlib.Path(${JSON.stringify(REL)})

# Parse frozen BOM (60 parts, 30 rows)
bom_rows = list(csv.DictReader((mfg / "ADX_CORE_U_v3_bom.csv").open("r", encoding="utf-8-sig")))
bom_out = []
bom_refs = set()
for r in bom_rows:
    des = r["Designator"].strip()
    for t in re.split(r"[\\s,;]+", des):
        if t: bom_refs.add(t)
    bom_out.append({
        "Comment": r["Comment"].strip(),
        "Designator": des,
        "Footprint": r["Footprint"].strip(),
        "LCSC Part #": r["LCSC Part #"].strip(),
    })

with (rel / "2_ADX_CORE_U_v3_bom.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Comment", "Designator", "Footprint", "LCSC Part #"])
    w.writeheader()
    w.writerows(bom_out)

# Parse clean CPL (60 parts, 0 NT*)
cpl_rows = list(csv.DictReader((mfg / "ADX_CORE_U_v3_cpl.csv").open("r", encoding="utf-8-sig")))
cpl_out = []
cpl_refs = set()
for r in cpl_rows:
    ref = r["Designator"].strip()
    cpl_refs.add(ref)
    lyr = r["Layer"].strip()
    if lyr.upper() in ("T", "TOP"): lyr = "Top"
    elif lyr.upper() in ("B", "BOT", "BOTTOM"): lyr = "Bottom"
    cpl_out.append({
        "Designator": ref,
        "Mid X": r["Mid X"].strip(),
        "Mid Y": r["Mid Y"].strip(),
        "Layer": lyr,
        "Rotation": r["Rotation"].strip(),
    })

# Sort CPL cleanly by Designator
cpl_out.sort(key=lambda x: x["Designator"])
with (rel / "3_ADX_CORE_U_v3_cpl.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    w.writeheader()
    w.writerows(cpl_out)

# Strict assertions
nt_bom = [x for x in bom_refs if "NT" in x]
nt_cpl = [x for x in cpl_refs if "NT" in x]
assert len(bom_refs) == 60, f"Expected 60 BOM refs, got {len(bom_refs)}"
assert bom_refs == cpl_refs, f"BOM/CPL mismatch: {bom_refs ^ cpl_refs}"
assert not nt_bom and not nt_cpl, f"NT* leaked: {nt_bom} {nt_cpl}"
assert all(x["Layer"] == "Top" for x in cpl_out), "Non-Top layer in CPL!"
print(json.dumps({"bomRows": len(bom_out), "bomParts": len(bom_refs), "cplParts": len(cpl_out), "parity": True, "ntLeaks": 0}))
`], { encoding: "utf8" });

// 4. Export final .epro archive from open EasyEDA Pro session
const sl = JSON.parse(execFileSync("node", [MCP, "session.list", "{}"], { encoding: "utf8" }));
const match = (sl?.data || []).find((s) => s.status === "alive" && (s.title || "").includes("CORE_U_v3_INTEGRATED"));
if (!match) throw new Error("No open EasyEDA session");

const tmp = path.join(ROOT, `outputs/.tmp_epro_final_${Date.now()}.js`);
fs.writeFileSync(tmp, `
  const blob = await eda.sys_FileManager.getProjectFile("Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final");
  const b64 = await new Promise((resolve, reject) => {
    const fr = new FileReader();
    fr.onload = () => resolve(String(fr.result).split(",")[1] || "");
    fr.onerror = reject;
    fr.readAsDataURL(blob);
  });
  return { size: blob.size, b64 };
`, "utf8");
let eproOut;
try {
  eproOut = JSON.parse(execFileSync("node", [MCP, "invoke", "--session", match.sessionId, "--file", tmp, "--timeout", "120000"], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
} finally {
  try { fs.unlinkSync(tmp); } catch {}
}
const eproRes = eproOut?.data?.result ?? eproOut?.data;
if (!eproRes?.b64) throw new Error("Failed to export final .epro");
const dstEpro = path.join(ARCH, "Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final.epro");
fs.writeFileSync(dstEpro, Buffer.from(eproRes.b64, "base64"));

// 5. Write SHA256SUMS.txt
const relFiles = [
  "1_ADX_CORE_U_v3_gerber.zip",
  "2_ADX_CORE_U_v3_bom.csv",
  "3_ADX_CORE_U_v3_cpl.csv",
  "archive/Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final.epro",
];
const manifest = {};
const sumLines = [];
for (const rf of relFiles) {
  const buf = fs.readFileSync(path.join(REL, rf));
  const h = sha256(buf);
  manifest[rf] = { bytes: buf.length, sha256: h };
  sumLines.push(`${h}  ${rf}`);
}
fs.writeFileSync(path.join(REL, "SHA256SUMS.txt"), sumLines.join("\n") + "\n", "utf8");

console.log(JSON.stringify({
  csvCheck: JSON.parse(pyVerify.trim()),
  gerberByteIdentical: sha256(fs.readFileSync(srcGerber)) === sha256(fs.readFileSync(dstGerber)),
  manifest,
}, null, 2));
