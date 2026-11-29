#!/usr/bin/env node
/**
 * EasyEDA Pro Part Prober (Milestone 2-2)
 *
 * Probes one or more JLCPCB/LCSC C-numbers in an isolated EasyEDA Pro CLI session
 * (reusing a dedicated local scratch project "Sandbox_PartsDB_Prober") in 4-part batches:
 *   1. Schematic probe: device_uuid, library_uuid, footprint_name, has_3d_model,
 *      exact SCH pin numbers, names, and relative (dx, dy)
 *   2. PCB probe: direct footprint placement on Top layer at (5000, 5000) mil rot=0,
 *      exact PCB pad relative coordinates (mm), pad dimensions (mm), pad_type (SMD/THT/SLOT/NPTH),
 *      and rotated pad bounding box `pad_bbox_mm`
 *   3. Always deletes temporary components and closes+destroys the CLI session in finally.
 *
 * Usage:
 *   node tools/probe_easyeda_part.mjs C21190 C89347 --out probe.json [--import-db parts_db/parts.sqlite]
 */

import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, "../../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const PARTS_DB_CLI = path.join(__dirname, "parts_db.py");
const PROBE_PROJECT_NAME = "Sandbox_PartsDB_Prober";
const PROBE_PROJECT_SLUG = "sandbox-partsdb-prober";

function parseArgs(argv) {
  const parts = [];
  let outPath = null;
  let importDb = null;
  let batchSize = 4;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--out") outPath = argv[++i];
    else if (a === "--import-db") importDb = argv[++i];
    else if (a === "--batch-size") batchSize = Math.max(1, Math.min(8, Number(argv[++i]) || 4));
    else if (a.startsWith("-")) throw new Error(`Unknown flag: ${a}`);
    else parts.push(a.trim().toUpperCase());
  }
  if (parts.length === 0) {
    throw new Error("Usage: node probe_easyeda_part.mjs <C_ID...> [--out probe.json] [--import-db parts.sqlite] [--batch-size 4]");
  }
  return { parts, outPath, importDb, batchSize };
}

function mcpCall(cmdPath, jsonObj) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(jsonObj || {})], {
    encoding: "utf8",
    maxBuffer: 20 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(sessionId, code, argsObj, timeoutMs = 90000) {
  const tmpScript = path.join(os.tmpdir(), `easyeda_probe_${process.pid}_${Date.now()}.js`);
  const fullCode = `const INPUT = ${JSON.stringify(argsObj ?? {})};\n` + code;
  fs.writeFileSync(tmpScript, fullCode, "utf8");
  try {
    const cliArgs = [
      MCP_HELPER,
      "invoke",
      "--session",
      sessionId,
      "--file",
      tmpScript,
      "--timeout",
      String(timeoutMs),
    ];
    const stdout = execFileSync("node", cliArgs, {
      encoding: "utf8",
      maxBuffer: 20 * 1024 * 1024,
    });
    return JSON.parse(stdout);
  } finally {
    try {
      fs.unlinkSync(tmpScript);
    } catch {}
  }
}

const ENSURE_PROJECT_JS = `
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const obj = INPUT || {};
const projName = obj.projectName;
const projSlug = obj.projectSlug;

let cur = null;
try { cur = await eda.dmt_Project.getCurrentProjectInfo?.(); } catch {}

let created = false;
let openProjectRet = null;
let targetUuid = cur?.uuid || null;
if (!targetUuid) {
  targetUuid = await eda.dmt_Project.createProject(
    projName,
    projSlug,
    undefined,
    undefined,
    "Reusable isolated scratch project for Our Basic Parts DB probing",
    undefined,
    EDMT_ProjectFileFormat.EPRJ3
  );
  if (!targetUuid) throw new Error("createProject returned undefined (name/slug may already exist on disk)");
  created = true;
  openProjectRet = await eda.dmt_Project.openProject(targetUuid);
  await sleep(3500);
  if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
  cur = await eda.dmt_Project.getCurrentProjectInfo?.();
}

let pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo?.()) || [];
let pcbs = (await eda.dmt_Pcb.getAllPcbsInfo?.()) || [];
let schPageUuid = pages[0]?.uuid || cur?.data?.[0]?.schematic?.page?.[0]?.uuid || null;
let pcbUuid = pcbs[0]?.uuid || cur?.data?.[0]?.pcb?.uuid || null;

if (!schPageUuid || !pcbUuid) {
  await eda.dmt_Board.createBoard?.();
  await sleep(3000);
  if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
  cur = await eda.dmt_Project.getCurrentProjectInfo?.();
  pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo?.()) || [];
  pcbs = (await eda.dmt_Pcb.getAllPcbsInfo?.()) || [];
  schPageUuid = pages[0]?.uuid || cur?.data?.[0]?.schematic?.page?.[0]?.uuid || null;
  pcbUuid = pcbs[0]?.uuid || cur?.data?.[0]?.pcb?.uuid || null;
}

if (!schPageUuid || !pcbUuid) {
  throw new Error(
    "Probe project lacks schematic page or PCB: " +
      JSON.stringify({ targetUuid, created, openProjectRet, curName: cur?.friendlyName, pagesLen: pages.length, pcbsLen: pcbs.length, boardCount: cur?.data?.length })
  );
}

const teamDir = cur?.teamUuid ? String(cur.teamUuid).replace(/\\\\/g, "/") : null;
const friendly = cur?.friendlyName || projName;
const projectFilePath = teamDir ? (teamDir.replace(/\\/$/, "") + "/" + friendly + ".eprj3") : null;

return {
  created,
  projectUuid: targetUuid,
  projectFilePath,
  schPageUuid,
  pcbUuid,
};
`;

const PROBE_BATCH_JS = `
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const MIL_TO_MM = 0.0254;
const r2 = (v) => Math.round(v * 100) / 100;
const r3 = (v) => Math.round(v * 1000) / 1000;

const obj = INPUT || {};
const cids = obj.cids || [];
const schPageUuid = obj.schPageUuid;
const pcbUuid = obj.pcbUuid;

function extractPadExtentMil(padShape, rotDeg) {
  if (!Array.isArray(padShape) || padShape.length === 0) {
    return { w: 0, h: 0, hx: 0, hy: 0 };
  }
  const kind = String(padShape[0] || "").toUpperCase();
  if (kind === "POLYGON") {
    // POLYGON format may contain nested numeric coordinate array
    const flat = [];
    const collect = (arr) => {
      for (const el of arr) {
        if (typeof el === "number" && Number.isFinite(el)) flat.push(el);
        else if (Array.isArray(el)) collect(el);
      }
    };
    collect(padShape.slice(1));
    if (flat.length >= 4) {
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      for (let i = 0; i + 1 < flat.length; i += 2) {
        if (flat[i] < minX) minX = flat[i];
        if (flat[i] > maxX) maxX = flat[i];
        if (flat[i + 1] < minY) minY = flat[i + 1];
        if (flat[i + 1] > maxY) maxY = flat[i + 1];
      }
      const w = Math.max(0, maxX - minX);
      const h = Math.max(0, maxY - minY);
      return { w, h, hx: w / 2, hy: h / 2 };
    }
    return { w: 0, h: 0, hx: 0, hy: 0 };
  }
  const w = Number(padShape[1]) || 0;
  const h = Number(padShape[2] ?? padShape[1]) || 0;
  const rad = ((Number(rotDeg) || 0) * Math.PI) / 180;
  const c = Math.abs(Math.cos(rad));
  const s = Math.abs(Math.sin(rad));
  const hx = 0.5 * (w * c + h * s);
  const hy = 0.5 * (w * s + h * c);
  return { w, h, hx, hy };
}

function classifyPadType(hole, metallization) {
  if (!hole || !Array.isArray(hole) || hole.length === 0) return "SMD";
  const hkind = String(hole[0] || "").toUpperCase();
  if (metallization === false) return hkind === "SLOT" ? "NPTH_SLOT" : "NPTH";
  if (hkind === "SLOT") return "SLOT";
  return "THT";
}

// 1. Open Schematic sheet and probe device metadata + SCH pins
await eda.dmt_EditorControl.openDocument(schPageUuid);
await sleep(1800);

const records = [];
for (const cid of cids) {
  try {
    const dev = await eda.lib_Device.getByLcscIds(cid);
    if (!dev) {
      records.push({ lcsc_id: cid, found: false, error: "getByLcscIds returned null" });
      continue;
    }
    const op = dev.otherProperty || {};
    const refObj = { libraryType: "3", libraryUuid: dev.libraryUuid, uuid: dev.uuid };
    const comp = await eda.sch_PrimitiveComponent.create(refObj, 500, 450, undefined, 0, false, true, true);
    const pid = comp.getState_PrimitiveId();
    const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
    const schPins = pins.map((p) => ({
      number: String(p.pinNumber ?? p.getState_PinNumber?.() ?? ""),
      name: String(p.pinName ?? p.getState_PinName?.() ?? ""),
      dx: r2((p.x ?? p.getState_X?.() ?? 0) - 500),
      dy: r2((p.y ?? p.getState_Y?.() ?? 0) - 450),
    }));
    await eda.sch_PrimitiveComponent.delete(pid);

    records.push({
      lcsc_id: cid,
      found: true,
      name: dev.name || null,
      device_uuid: dev.uuid || null,
      library_uuid: dev.libraryUuid || null,
      footprint_name: op["FootprintName"] || op["Footprint"] || dev.footprintName || null,
      has_3d_model: !!(dev.model3dUuid || op["3D Model"] || op["3D Model Title"]),
      jlcpcb_class_easyeda: op["JLCPCB Part Class"] || null,
      sch_pins: schPins,
      pcb_pads: [],
      pad_bbox_mm: null,
    });
  } catch (e) {
    records.push({ lcsc_id: cid, found: false, error: "SCH probe error: " + String(e?.message || e) });
  }
}
await eda.sch_Document.save();

// 2. Open PCB sheet and probe exact PCB pads & pad bounding box
await eda.dmt_EditorControl.openDocument(pcbUuid);
await sleep(1800);

for (const rec of records) {
  if (!rec.found || !rec.device_uuid || !rec.library_uuid) continue;
  try {
    const comp = await eda.pcb_PrimitiveComponent.create(
      { libraryUuid: rec.library_uuid, uuid: rec.device_uuid },
      1,
      5000,
      5000,
      0,
      false
    );
    const compId = comp.getState_PrimitiveId();
    const cx = comp.getState_X?.() ?? 5000;
    const cy = comp.getState_Y?.() ?? 5000;
    const fpInfo = comp.getState_Footprint?.();
    if (fpInfo && typeof fpInfo === "object" && fpInfo.name) {
      rec.footprint_name = fpInfo.name;
    }
    const m3d = comp.getState_Model3D?.();
    if (m3d) rec.has_3d_model = true;

    const pads = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(compId)) || [];
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    const pcbPads = [];

    for (const pd of pads) {
      const px = pd.getState_X?.() ?? pd.x ?? cx;
      const py = pd.getState_Y?.() ?? pd.y ?? cy;
      const dxMil = px - cx;
      const dyMil = py - cy;
      const pRot = pd.getState_Rotation?.() ?? 0;
      const padShape = pd.getState_Pad?.();
      const hole = pd.getState_Hole?.();
      const metal = pd.getState_Metallization?.();
      const ext = extractPadExtentMil(padShape, pRot);

      if (dxMil - ext.hx < minX) minX = dxMil - ext.hx;
      if (dxMil + ext.hx > maxX) maxX = dxMil + ext.hx;
      if (dyMil - ext.hy < minY) minY = dyMil - ext.hy;
      if (dyMil + ext.hy > maxY) maxY = dyMil + ext.hy;

      pcbPads.push({
        number: String(pd.getState_PadNumber?.() ?? pd.padNumber ?? ""),
        dx_mm: r3(dxMil * MIL_TO_MM),
        dy_mm: r3(dyMil * MIL_TO_MM),
        w_mm: r3(ext.w * MIL_TO_MM),
        h_mm: r3(ext.h * MIL_TO_MM),
        rot_deg: pRot,
        pad_type: classifyPadType(hole, metal),
        raw_shape: padShape ?? null,
        raw_hole: hole ?? null,
      });
    }

    await eda.pcb_PrimitiveComponent.delete([compId]);

    rec.pcb_pads = pcbPads;
    if (pcbPads.length > 0 && Number.isFinite(minX)) {
      rec.pad_bbox_mm = {
        min_x: r3(minX * MIL_TO_MM),
        max_x: r3(maxX * MIL_TO_MM),
        min_y: r3(minY * MIL_TO_MM),
        max_y: r3(maxY * MIL_TO_MM),
        width: r3((maxX - minX) * MIL_TO_MM),
        depth: r3((maxY - minY) * MIL_TO_MM),
      };
    }
  } catch (e) {
    rec.pcb_error = String(e?.message || e);
  }
}
await eda.pcb_Document.save();

return records;
`;

async function main() {
  const { parts, outPath, importDb, batchSize } = parseArgs(process.argv.slice(2));

  // 1. Doctor check
  const doc = mcpCall("doctor", {});
  if (!doc?.ok || !doc?.data?.connected) {
    throw new Error(`EasyEDA Pro bridge is not connected: ${JSON.stringify(doc)}`);
  }

  // 2. Open isolated CLI session (always use unique fallback name if createProject is needed)
  const openRes = mcpCall("open", {});
  const sessionId = openRes?.data?.sessionId || openRes?.data?.session;
  if (!sessionId) {
    throw new Error(`Failed to open EasyEDA CLI session: ${JSON.stringify(openRes)}`);
  }

  const allResults = [];
  try {
    // Allow newly opened EasyEDA renderer window to finish initializing before first invoke
    await new Promise((r) => setTimeout(r, 2500));

    // 3. Create isolated scratch probe project with unique hyphenated slug
    const tag = Date.now().toString().slice(-6);
    const projName = `${PROBE_PROJECT_NAME}_${tag}`;
    const projSlug = `${PROBE_PROJECT_SLUG}-${tag}`;
    const projRes = mcpInvoke(
      sessionId,
      ENSURE_PROJECT_JS,
      { projectName: projName, projectSlug: projSlug },
      90000
    );
    if (!projRes?.ok || !projRes?.data?.schPageUuid || !projRes?.data?.pcbUuid) {
      throw new Error(`Failed to prepare probe project: ${JSON.stringify(projRes)}`);
    }
    const { schPageUuid, pcbUuid } = projRes.data;

    // 4. Probe in small batches (<= 4 parts/batch per lessons_learned rule #1)
    for (let i = 0; i < parts.length; i += batchSize) {
      const batch = parts.slice(i, i + batchSize);
      const batchRes = mcpInvoke(
        sessionId,
        PROBE_BATCH_JS,
        { cids: batch, schPageUuid, pcbUuid },
        90000
      );
      if (!batchRes?.ok || !Array.isArray(batchRes.data)) {
        throw new Error(`Batch probe failed for ${batch.join(",")}: ${JSON.stringify(batchRes)}`);
      }
      allResults.push(...batchRes.data);
    }
  } finally {
    try {
      mcpCall("session.close", { session: sessionId, destroy: true });
    } catch (e) {
      console.error("Warning: failed to close CLI session:", e.message);
    }
  }

  const output = {
    probed_at: new Date().toISOString(),
    bridge_version: doc.data.bridgeVersion,
    count: allResults.length,
    results: allResults,
  };

  const jsonText = JSON.stringify(output, null, 2) + "\n";
  const finalOutPath = outPath || path.join(os.tmpdir(), `easyeda_probe_out_${Date.now()}.json`);
  if (outPath) {
    fs.mkdirSync(path.dirname(path.resolve(outPath)), { recursive: true });
  }
  fs.writeFileSync(finalOutPath, jsonText, "utf8");

  if (importDb) {
    const pyOut = execFileSync(
      "python3",
      [PARTS_DB_CLI, "--db", importDb, "import-easyeda", finalOutPath],
      { encoding: "utf8" }
    );
    process.stdout.write(pyOut);
  } else {
    process.stdout.write(jsonText);
  }
}

main().catch((err) => {
  console.error("ERROR:", err?.message || err);
  process.exit(1);
});
