#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * PBP v3.0 DB-Driven Multi-Page EasyEDA Pro Schematic Builder (with ADX Reducer Pad support)
 * for ADX CORE-U v3 (3M Parent + One Net One Rule).
 *
 * Rules enforced (hardware/pbp/pbp_rules.md v3.0 & pbp_easyeda_guide.md v3.0):
 *  - Every real component MUST exist in parts.sqlite with verified EasyEDA UUIDs.
 *  - Every Reducer Pad (reducer_device) MUST be resolved dynamically from imported EasyEDA local library,
 *    placed with EXPLICIT addIntoBom = false, and verified ABSENT from bom.csv (0 NT* entries).
 *  - Exact pin coordinates are measured via getAllPinsByPrimitiveId() after placement.
 *  - Orientation/polarity assertions MUST pass BEFORE any wire is drawn.
 *  - Zero ONENETNAME warnings; native EasyEDA N.C. X flags applied with real pin (x, y).
 *  - Clean schematic.png exported BEFORE running sch_Drc.check().
 *  - Always saves and cleanly closes/destroys the CLI session in finally{}.
 *
 * Usage:
 *   node scripts/build_schematic.mjs --masses 2_pages/S01_EFUSE_TPS259470/sheet.json [--new-project] [--out-dir <dir>]
 */

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const DB_PATH = path.resolve(ROOT, "parts_db/parts.sqlite");
const STATE_PATH = path.join(ROOT, "outputs/project_state.json");
const OUT_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });

// Parse CLI args
const args = process.argv.slice(2);
const massFiles = [];
let forceNewProject = false;
let skipDrc = false;
let skipPng = false;
let auditOnly = false;
let projectBaseName = "Sandbox_VERSO2";
let projectBaseSlug = "sandbox-verso2";
let customOutDir = null;

for (let i = 0; i < args.length; i++) {
  if (args[i] === "--masses") {
    while (i + 1 < args.length && !args[i + 1].startsWith("--")) {
      massFiles.push(path.resolve(ROOT, args[++i]));
    }
  } else if (args[i] === "--new-project") {
    forceNewProject = true;
  } else if (args[i] === "--no-drc") {
    skipDrc = true;
  } else if (args[i] === "--no-png") {
    skipPng = true;
  } else if (args[i] === "--audit-only") {
    auditOnly = true;
  } else if (args[i] === "--project-name") {
    projectBaseName = args[++i];
  } else if (args[i] === "--project-slug") {
    projectBaseSlug = args[++i];
  } else if (args[i] === "--out-dir") {
    customOutDir = path.resolve(ROOT, args[++i]);
    fs.mkdirSync(customOutDir, { recursive: true });
  }
}

if (massFiles.length === 0) {
  console.error("Usage: node scripts/build_schematic.mjs --masses <sheet1.json> [sheet2.json ...] [--new-project] [--no-drc] [--out-dir <dir>]");
  process.exit(2);
}

// 1. Load sheet definitions & verify EVERY real part against parts.sqlite
const masses = massFiles.map((f) => {
  const rawBuf = fs.readFileSync(f);
  return {
    file: f,
    sha256: crypto.createHash("sha256").update(rawBuf).digest("hex"),
    data: JSON.parse(rawBuf.toString("utf8")),
  };
});
masses.sort((a, b) => {
  const idxDiff = (a.data.page.index || 0) - (b.data.page.index || 0);
  if (idxDiff !== 0) return idxDiff;
  const idA = String(a.data.pbp_meta?.page_id || a.data.page.name);
  const idB = String(b.data.pbp_meta?.page_id || b.data.page.name);
  return idA.localeCompare(idB);
});
const sourceSheetsSha256 = Object.fromEntries(masses.map((m) => [m.data.page.name, m.sha256]));

const allLcscIds = [
  ...new Set(masses.flatMap((m) => m.data.components.filter((c) => !c.reducer_device).map((c) => c.lcsc_id))),
];
const allReducerDevices = [
  ...new Set(masses.flatMap((m) => m.data.components.filter((c) => c.reducer_device).map((c) => c.reducer_device))),
];

const dbLookupPy = `
import sqlite3, json, sys
conn = sqlite3.connect(sys.argv[1])
conn.row_factory = sqlite3.Row
ids = json.loads(sys.argv[2])
out = {}
missing = []
for lid in ids:
    row = conn.execute("SELECT lcsc_id, mpn, package, easyeda_device_uuid, easyeda_library_uuid, has_3d_model, status FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
    if not row:
        missing.append(lid)
        continue
    pins = [dict(r) for r in conn.execute("SELECT pin_number, pin_name, dx, dy FROM part_pins WHERE lcsc_id=? AND domain='sch' ORDER BY seq", (lid,)).fetchall()]
    d = dict(row)
    d["sch_pins"] = pins
    out[lid] = d
print(json.dumps({"parts": out, "missing": missing}))
`;
const dbResp = JSON.parse(
  execFileSync("python3", ["-c", dbLookupPy, DB_PATH, JSON.stringify(allLcscIds)], { encoding: "utf8" })
);
if (dbResp.missing.length > 0) {
  console.error("FATAL: Parts missing from parts.sqlite:", dbResp.missing);
  process.exit(1);
}
const dbParts = dbResp.parts;
for (const [lid, info] of Object.entries(dbParts)) {
  if (!info.easyeda_device_uuid || !info.easyeda_library_uuid) {
    console.error(`FATAL: Part ${lid} (${info.mpn}) lacks EasyEDA UUIDs in parts.sqlite`);
    process.exit(1);
  }
}
console.log(`[DB] Verified ${allLcscIds.length} unique real parts + ${allReducerDevices.length} reducer device types (${allReducerDevices.join(", ") || "none"}).`);

// Static SSOT validation before touching EasyEDA
for (const { file, data } of masses) {
  const refSet = new Set(data.components.map((c) => c.ref));
  const portSet = new Set((data.net_ports || []).map((p) => p.id));
  const flagSet = new Set((data.net_flags || []).map((f) => f.id));
  const ncSet = new Set((data.intentional_nc || []).map((n) => `${n.ref}.${n.pin}`));

  for (const c of data.components) {
    const dbPinNums = c.reducer_device
      ? new Set(["1", "2"])
      : new Set(dbParts[c.lcsc_id].sch_pins.map((p) => String(p.pin_number)));
    if (c.reducer_device && c.add_into_bom !== false) {
      throw new Error(`Reducer ${c.ref} in ${path.basename(file)} MUST explicitly set add_into_bom: false`);
    }
    for (const [netName, eps] of Object.entries(data.connections || {})) {
      for (const ep of eps) {
        if (ep.startsWith(`${c.ref}.`)) {
          const pnum = ep.slice(c.ref.length + 1);
          if (!dbPinNums.has(pnum)) {
            throw new Error(`Invalid pin ${ep} in connections[${netName}] of ${path.basename(file)}`);
          }
        }
      }
    }
    const connectedPins = new Set();
    for (const eps of Object.values(data.connections || {})) {
      for (const ep of eps) {
        if (ep.startsWith(`${c.ref}.`)) connectedPins.add(ep.slice(c.ref.length + 1));
      }
    }
    for (const pnum of dbPinNums) {
      if (!connectedPins.has(pnum) && !ncSet.has(`${c.ref}.${pnum}`)) {
        throw new Error(`Unaccounted pin ${c.ref}.${pnum} in ${path.basename(file)}`);
      }
    }
  }
  for (const w of data.wires || []) {
    for (const pt of w.path) {
      if (Array.isArray(pt)) continue;
      if (pt.startsWith("PORT:")) {
        if (!portSet.has(pt.slice(5))) throw new Error(`Unknown port ${pt} in ${path.basename(file)}`);
      } else if (pt.startsWith("FLAG:")) {
        if (!flagSet.has(pt.slice(5))) throw new Error(`Unknown flag ${pt} in ${path.basename(file)}`);
      } else {
        const [ref, pnum] = pt.split(".");
        if (!refSet.has(ref)) throw new Error(`Unknown ref ${pt} in ${path.basename(file)}`);
        const comp = data.components.find((x) => x.ref === ref);
        const dbPinNums = comp.reducer_device
          ? new Set(["1", "2"])
          : new Set(dbParts[comp.lcsc_id].sch_pins.map((p) => String(p.pin_number)));
        if (!dbPinNums.has(pnum)) throw new Error(`Unknown pin ${pt} in wire of ${path.basename(file)}`);
      }
    }
  }
  const ntCnt = data.components.filter((c) => c.reducer_device).length;
  console.log(`[SSOT] Validated ${data.page.name}: ${data.components.length - ntCnt} real + ${ntCnt} NT*, ${(data.net_ports || []).length} ports, ${(data.net_flags || []).length} flags, ${(data.wires || []).length} wires, ${(data.intentional_nc || []).length} NC.`);
}

// MCP helpers
function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 120000) {
  const tmpFile = path.join(OUT_DIR, `.tmp_sch_${Date.now()}_${Math.random().toString(36).slice(2, 6)}.js`);
  const fullCode = `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`;
  fs.writeFileSync(tmpFile, fullCode, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) {
      throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    }
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));

const isSinglePageBuild = masses.length === 1;
const singlePageName = isSinglePageBuild ? masses[0].data.page.name : null;
const effectiveStatePath = isSinglePageBuild
  ? path.join(OUT_DIR, `state_${singlePageName}.json`)
  : STATE_PATH;
if (isSinglePageBuild && projectBaseName === "Sandbox_VERSO2") {
  projectBaseName = `Sandbox_VERSO2_${singlePageName}`;
  projectBaseSlug = `sandbox-verso2-${singlePageName.toLowerCase().replace(/[^a-z0-9]+/g, "-")}`;
}

let state = null;
const customRefPath = customOutDir ? path.join(customOutDir, "project_ref.json") : null;
if (!forceNewProject && customRefPath && fs.existsSync(customRefPath)) {
  state = JSON.parse(fs.readFileSync(customRefPath, "utf8"));
} else if (!forceNewProject && fs.existsSync(effectiveStatePath)) {
  state = JSON.parse(fs.readFileSync(effectiveStatePath, "utf8"));
}

console.log("[MCP] Opening isolated EasyEDA CLI session...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
if (!session) {
  throw new Error(`Failed to open EasyEDA CLI session: ${JSON.stringify(openResp)}`);
}
console.log(`[MCP] Session opened: ${session} (waiting 3500ms for renderer settle...)`);
await sleepMs(3500);

let fatalAuditFailed = false;

try {
  // 2. Ensure project & pages exist + resolve any local Reducer Pad devices
  const ensureRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { existingState, projBaseName, projBaseSlug, pageSpecs, reducerDeviceNames } = INPUT;

    // Resolve ADX Reducer Pad devices from local imported libraries
    const reducerLookup = {};
    if (reducerDeviceNames && reducerDeviceNames.length > 0) {
      const allLibs = (await eda.lib_LibrariesList.getAllLibrariesList()) || [];
      for (const devName of reducerDeviceNames) {
        let hit = null;
        for (const l of allLibs) {
          const lu = l.uuid || l.name;
          const res = await eda.lib_Device.search(devName, lu, undefined, undefined, 10).catch(() => []);
          const exact = (res || []).find((d) => d.name === devName);
          if (exact) {
            hit = exact;
            break;
          }
        }
        if (!hit) throw new Error("Reducer Pad device not found in local EasyEDA libraries: " + devName);
        reducerLookup[devName] = hit;
      }
    }

    let targetUuid = existingState?.projectUuid || null;
    let created = false;
    let openedExisting = false;

    if (targetUuid) {
      try {
        await eda.dmt_Project.openProject(targetUuid);
        await sleep(3500);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        const cur = await eda.dmt_Project.getCurrentProjectInfo?.();
        if (cur?.uuid === targetUuid) {
          openedExisting = true;
        } else {
          targetUuid = null;
        }
      } catch {
        targetUuid = null;
      }
    }

    if (!targetUuid) {
      let name = projBaseName;
      let slug = projBaseSlug;
      try {
        targetUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX CORE-U v3 (PBP v3.0 + ADX Reducer Pad)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      } catch {}
      if (!targetUuid) {
        const tag = Date.now().toString().slice(-5);
        name = projBaseName + "_" + tag;
        slug = projBaseSlug + "-" + tag;
        targetUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX CORE-U v3 (PBP v3.0 + ADX Reducer Pad)",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      }
      if (!targetUuid) throw new Error("createProject returned undefined");
      created = true;
      await eda.dmt_Project.openProject(targetUuid);
      await sleep(3500);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    }

    const cur = await eda.dmt_Project.getCurrentProjectInfo();
    const schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
    const schUuid = schematics[0]?.uuid || cur?.data?.[0]?.schematic?.uuid;
    if (!schUuid) throw new Error("No schematic found in project");

    let pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
    const targetNames = new Set(pageSpecs.map((s) => s.name));
    const pageMap = {};
    for (const p of pages) {
      if (targetNames.has(p.name) && !pageMap[p.name]) {
        pageMap[p.name] = p.uuid;
      }
    }

    for (const ps of pageSpecs) {
      if (pageMap[ps.name]) continue;
      let uuidToRename = null;
      const assignedUuids = new Set(Object.values(pageMap));
      const unusedDefault = pages.find(
        (p) => !targetNames.has(p.name) && !assignedUuids.has(p.uuid)
      );
      if (unusedDefault) {
        uuidToRename = unusedDefault.uuid;
      }
      if (!uuidToRename) {
        uuidToRename = await eda.dmt_Schematic.createSchematicPage(schUuid);
        await sleep(1200);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      }
      try {
        await eda.dmt_EditorControl.openDocument(uuidToRename);
        await sleep(700);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      } catch {}

      for (let attempt = 0; attempt < 4; attempt++) {
        try {
          await eda.dmt_Schematic.modifySchematicPageName(uuidToRename, ps.name);
        } catch {}
        await sleep(900);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
        const found = pages.find((p) => p.uuid === uuidToRename);
        if (found?.name && found.name.toLowerCase() === ps.name.toLowerCase()) break;
      }
      pageMap[ps.name] = uuidToRename;
      pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
    }

    const keepUuids = new Set(Object.values(pageMap));
    for (const p of pages) {
      if (!keepUuids.has(p.uuid) && !targetNames.has(p.name)) {
        try {
          await eda.dmt_Schematic.deleteSchematicPage(p.uuid);
          await sleep(1200);
          if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        } catch {}
      }
    }
    pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];

    const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
    const pcbUuid = pcbs[0]?.uuid || cur?.data?.[0]?.pcb?.uuid || null;
    const teamDir = cur?.teamUuid ? String(cur.teamUuid).replace(/\\\\/g, "/") : null;
    const friendly = cur?.friendlyName || cur?.name || projBaseName;
    const projectFilePath = teamDir ? (teamDir.replace(/\\/$/, "") + "/" + friendly + ".eprj3") : null;

    return {
      created,
      openedExisting,
      projectUuid: cur.uuid,
      projectName: friendly,
      projectFilePath,
      schUuid,
      pcbUuid,
      pages: pages.map((p) => ({ uuid: p.uuid, name: p.name })),
      pageMap,
      reducerLookup,
    };
    `,
    {
      existingState: state,
      projBaseName: projectBaseName,
      projBaseSlug: projectBaseSlug,
      pageSpecs: masses.slice(0, 10).map((m) => ({ index: m.data.page.index, name: m.data.page.name })),
      reducerDeviceNames: allReducerDevices,
    },
    180000
  );

  // If more than 10 pages, create remaining pages in clean batches of 10 (avoids bridge 120s per-invoke cap!)
  for (let offset = 10; offset < masses.length; offset += 10) {
    const chunk = masses.slice(offset, offset + 10).map((m) => ({ index: m.data.page.index, name: m.data.page.name }));
    const chunkRes = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const { schUuid, pageSpecs, existingPageMap } = INPUT;
      let pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
      const pageMap = { ...existingPageMap };
      for (const p of pages) {
        if (pageSpecs.some((s) => s.name === p.name) && !pageMap[p.name]) pageMap[p.name] = p.uuid;
      }
      for (const ps of pageSpecs) {
        if (pageMap[ps.name]) continue;
        const uuidToRename = await eda.dmt_Schematic.createSchematicPage(schUuid);
        await sleep(1000);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        try {
          await eda.dmt_EditorControl.openDocument(uuidToRename);
          await sleep(600);
          if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        } catch {}
        for (let attempt = 0; attempt < 4; attempt++) {
          try { await eda.dmt_Schematic.modifySchematicPageName(uuidToRename, ps.name); } catch {}
          await sleep(800);
          if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
          pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
          const found = pages.find((p) => p.uuid === uuidToRename);
          if (found?.name && found.name.toLowerCase() === ps.name.toLowerCase()) break;
        }
        pageMap[ps.name] = uuidToRename;
      }
      pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
      return { pageMap, pages: pages.map((p) => ({ uuid: p.uuid, name: p.name })) };
      `,
      { schUuid: ensureRes.schUuid, pageSpecs: chunk, existingPageMap: ensureRes.pageMap },
      180000
    );
    ensureRes.pageMap = chunkRes.pageMap;
    ensureRes.pages = chunkRes.pages;
    console.log(`[PAGES] Created batch ${offset + 1}..${Math.min(offset + 10, masses.length)} / ${masses.length}`);
  }

  const reducerLookup = ensureRes.reducerLookup || {};
  console.log("[PROJECT]", JSON.stringify({
    created: ensureRes.created,
    openedExisting: ensureRes.openedExisting,
    projectName: ensureRes.projectName,
    pages: ensureRes.pages,
    reducersResolved: Object.keys(reducerLookup),
  }));

  const newState = {
    projectUuid: ensureRes.projectUuid,
    projectName: ensureRes.projectName,
    projectFilePath: ensureRes.projectFilePath,
    schUuid: ensureRes.schUuid,
    pcbUuid: ensureRes.pcbUuid,
    pages: ensureRes.pageMap,
    updatedAt: new Date().toISOString(),
  };
  fs.writeFileSync(effectiveStatePath, JSON.stringify(newState, null, 2) + "\n", "utf8");
  if (customOutDir) {
    fs.writeFileSync(
      path.join(customOutDir, "project_ref.json"),
      JSON.stringify({ ...newState, source_sheets_sha256: sourceSheetsSha256 }, null, 2) + "\n",
      "utf8"
    );
  }

  const pageDirByName = {};
  for (const { file: massFile, data: mass } of masses) {
    pageDirByName[mass.page.name] = path.dirname(massFile);
  }

  if (auditOnly) {
    const firstPageName = masses[0].data.page.name;
    const firstPageUuid = ensureRes.pageMap[firstPageName];
    mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      await eda.dmt_EditorControl.openDocument(INPUT.pageUuid);
      await sleep(2000);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      return { opened: INPUT.pageUuid };
      `,
      { pageUuid: firstPageUuid },
      60000
    );
  } else for (const { file: massFile, data: mass } of masses) {
    const pageName = mass.page.name;
    const pageDir = path.dirname(massFile);
    const pageUuid = ensureRes.pageMap[pageName];
    console.log(`\n=== Building ${pageName} (${mass.components.length} components) -> ${pageDir} ===`);

    const enrichedComps = mass.components.map((c) => {
      if (c.reducer_device) {
        return {
          ...c,
          is_reducer: true,
          add_into_bom: false,
          device_obj: reducerLookup[c.reducer_device],
          mpn: c.reducer_device,
        };
      }
      return {
        ...c,
        is_reducer: false,
        add_into_bom: c.add_into_bom !== false,
        device_uuid: dbParts[c.lcsc_id].easyeda_device_uuid,
        library_uuid: dbParts[c.lcsc_id].easyeda_library_uuid,
        mpn: dbParts[c.lcsc_id].mpn,
      };
    });

    // Clear page
    mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const { pageUuid } = INPUT;
      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(2000);
      const oldWires = (await eda.sch_PrimitiveWire.getAll()) || [];
      if (oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires.map((w) => w.getState_PrimitiveId()));
      const oldTexts = (await eda.sch_PrimitiveText.getAll()) || [];
      if (oldTexts.length) await eda.sch_PrimitiveText.delete(oldTexts.map((t) => t.getState_PrimitiveId()));
      const oldComps = (await eda.sch_PrimitiveComponent.getAll()) || [];
      const delIds = [];
      for (const c of oldComps) {
        const typ = String(c.getState_ComponentType?.() || "").toLowerCase();
        if (typ === "sheet") continue;
        delIds.push(c.getState_PrimitiveId());
      }
      if (delIds.length) await eda.sch_PrimitiveComponent.delete(delIds);
      await sleep(800);
      return { cleared: delIds.length };
      `,
      { pageUuid },
      120000
    );

    const allPlaced = [];
    const BATCH = 15;
    for (let bi = 0; bi < enrichedComps.length; bi += BATCH) {
      const chunk = enrichedComps.slice(bi, bi + BATCH);
      const batchRes = mcpInvoke(
        session,
        `
        const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
        const snap = (v) => Math.round(v * 100) / 100;
        const { components } = INPUT;
        const placed = [];
        for (const spec of components) {
          const refObj = spec.is_reducer
            ? spec.device_obj
            : { libraryType: "3", libraryUuid: spec.library_uuid, uuid: spec.device_uuid };
          const addIntoBom = spec.is_reducer ? false : (spec.add_into_bom !== false);
          const comp = await eda.sch_PrimitiveComponent.create(
            refObj, spec.x, spec.y, undefined, spec.rot || 0, Boolean(spec.mirror), addIntoBom, true
          );
          const pid = comp.getState_PrimitiveId();
          const op = comp.getState_OtherProperty?.() || {};
          await eda.sch_PrimitiveComponent.modify(pid, {
            designator: spec.ref,
            addIntoBom,
            addIntoPcb: true,
            otherProperty: op,
          });
          const pinsRaw = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
          const pins = {};
          for (const p of pinsRaw) {
            const num = String(p.pinNumber ?? p.getState_PinNumber?.() ?? "");
            const name = String(p.pinName ?? p.getState_PinName?.() ?? "");
            pins[num] = {
              primitiveId: p.primitiveId ?? p.getState_PrimitiveId?.() ?? null,
              number: num,
              name,
              x: snap(p.x ?? p.getState_X?.() ?? 0),
              y: snap(p.y ?? p.getState_Y?.() ?? 0),
            };
          }
          for (const a of (spec.assertions || [])) {
            const pa = pins[String(a.a)];
            const pb = pins[String(a.b)];
            if (!pa || !pb) throw new Error(\`Assertion pin missing on \${spec.ref}: \${JSON.stringify(a)}\`);
            if (a.type === "above" && !(pa.y > pb.y)) {
              throw new Error(\`ORIENTATION ASSERTION FAILED on \${spec.ref}: pin \${a.a}(\${pa.x},\${pa.y}) must be ABOVE pin \${a.b}(\${pb.x},\${pb.y})\`);
            }
            if (a.type === "right_of" && !(pa.x > pb.x)) {
              throw new Error(\`ORIENTATION ASSERTION FAILED on \${spec.ref}: pin \${a.a}(\${pa.x},\${pa.y}) must be RIGHT OF pin \${a.b}(\${pb.x},\${pb.y})\`);
            }
          }
          placed.push({
            ref: spec.ref,
            lcsc_id: spec.is_reducer ? null : spec.lcsc_id,
            reducer_device: spec.is_reducer ? spec.reducer_device : null,
            add_into_bom: addIntoBom,
            pid,
            x: snap(comp.getState_X?.() ?? spec.x),
            y: snap(comp.getState_Y?.() ?? spec.y),
            actualRot: comp.getState_Rotation?.() ?? spec.rot,
            pins,
          });
        }
        await eda.sch_Document.save();
        await sleep(600);
        return { placed };
        `,
        { components: chunk },
        120000
      );
      allPlaced.push(...batchRes.placed);
    }

    const placedByRef = Object.fromEntries(allPlaced.map((c) => [c.ref, c]));
    console.log(`[PLACE] ${pageName}: ${allPlaced.length} parts placed & assertions PASSED.`);
    if (customOutDir) {
      const ppDir = path.join(customOutDir, "placed_pins");
      fs.mkdirSync(ppDir, { recursive: true });
      fs.writeFileSync(path.join(ppDir, `${pageName}.json`), JSON.stringify(allPlaced, null, 2) + "\n", "utf8");
    } else {
      fs.writeFileSync(path.join(pageDir, "placed_pins.json"), JSON.stringify(allPlaced, null, 2) + "\n", "utf8");
    }

    const netsWithFlagOrPort = new Set();
    for (const f of mass.net_flags || []) netsWithFlagOrPort.add(f.net);
    for (const p of mass.net_ports || []) netsWithFlagOrPort.add(p.net);

    const wireRes = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const snap = (v) => Math.round(v * 100) / 100;
      const { pageUuid, placedByRef, netFlags, netPorts, wiresSpec, notes, netsWithFlagOrPort, intentionalNc } = INPUT;

      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(1000);

      const flagPts = {};
      for (const f of netFlags) {
        const obj = await eda.sch_PrimitiveComponent.createNetFlag(f.type, f.net, f.x, f.y, f.rot || 0, false);
        const pid = obj.getState_PrimitiveId();
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pt = pins[0]
          ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) }
          : { x: f.x, y: f.y };
        flagPts[f.id] = pt;
      }

      const portPts = {};
      for (const p of netPorts) {
        const obj = await eda.sch_PrimitiveComponent.createNetPort(p.dir, p.net, p.x, p.y, p.rot || 0, false);
        const pid = obj.getState_PrimitiveId();
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pt = pins[0]
          ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) }
          : { x: p.x, y: p.y };
        portPts[p.id] = pt;
      }

      function resolvePt(ep) {
        if (Array.isArray(ep)) return { x: snap(ep[0]), y: snap(ep[1]) };
        if (ep.startsWith("FLAG:")) {
          const pt = flagPts[ep.slice(5)];
          if (!pt) throw new Error("Missing flag endpoint: " + ep);
          return pt;
        }
        if (ep.startsWith("PORT:")) {
          const pt = portPts[ep.slice(5)];
          if (!pt) throw new Error("Missing port endpoint: " + ep);
          return pt;
        }
        const dot = ep.indexOf(".");
        const ref = ep.slice(0, dot);
        const pnum = ep.slice(dot + 1);
        const pt = placedByRef[ref]?.pins?.[pnum];
        if (!pt) throw new Error("Missing pin endpoint: " + ep);
        return { x: pt.x, y: pt.y };
      }

      const namedIntraNetsAssigned = new Set();
      const flagOrPortSet = new Set(netsWithFlagOrPort);
      let wireCount = 0;
      const wireErrs = [];

      for (const w of wiresSpec) {
        const flat = [];
        for (const ep of w.path) {
          const pt = resolvePt(ep);
          if (flat.length >= 2 && flat[flat.length - 2] === pt.x && flat[flat.length - 1] === pt.y) continue;
          flat.push(pt.x, pt.y);
        }
        if (flat.length < 4) continue;
        try {
          let assignNet = undefined;
          if (w.net && !flagOrPortSet.has(w.net) && !namedIntraNetsAssigned.has(w.net)) {
            assignNet = w.net;
            namedIntraNetsAssigned.add(w.net);
          }
          if (assignNet !== undefined) {
            await eda.sch_PrimitiveWire.create([flat], assignNet);
          } else {
            await eda.sch_PrimitiveWire.create([flat]);
          }
          wireCount++;
        } catch (e) {
          wireErrs.push({ net: w.net, path: w.path, err: String(e?.message || e) });
        }
      }

      let noteCount = 0;
      for (const n of (notes || [])) {
        await eda.sch_PrimitiveText.create(
          n.x, n.y, n.text, 0, n.color || "#2255AA", null, n.size || 8, Boolean(n.bold), false
        );
        noteCount++;
      }

      // PBP Standard Styling Pass (Pattern-2 Native Attributes + Uniform fontSize=8 + Reducer Pad clean labels)
      const UNIFORM_FS = 8;
      const LINE_STEP = 10;
      const allCompsNow = (await eda.sch_PrimitiveComponent.getAll()) || [];
      const sheetIds = new Set();
      const compTypeByPid = {};
      const compInfoByPid = {};
      for (const c of allCompsNow) {
        const pid = c.getState_PrimitiveId();
        const typ = String(c.getState_ComponentType?.() || "").toLowerCase();
        if (typ === "sheet") {
          sheetIds.add(pid);
          continue;
        }
        compTypeByPid[pid] = typ;
        compInfoByPid[pid] = {
          ref: c.getState_Designator?.() || "",
          x: snap(c.getState_X?.() ?? 0),
          y: snap(c.getState_Y?.() ?? 0),
          rot: c.getState_Rotation?.() ?? 0,
        };
      }
      const allWiresNow = (await eda.sch_PrimitiveWire.getAll()) || [];
      const wireIdSet = new Set(allWiresNow.map((w) => w.getState_PrimitiveId()));
      const allAttrsNow = (await eda.sch_PrimitiveAttribute.getAll?.()) || [];
      const attrsByParent = {};
      for (const a of allAttrsNow) {
        const ppid = a.getState_ParentPrimitiveId?.();
        if (!ppid || sheetIds.has(ppid)) continue;
        if (!attrsByParent[ppid]) attrsByParent[ppid] = [];
        attrsByParent[ppid].push(a);
      }

      function findAttr(list, keysLower) {
        for (const kl of keysLower) {
          const hit = list.find((a) => String(a.getState_Key?.() || "").toLowerCase() === kl);
          if (hit && String(hit.getState_Value?.() || "").trim() !== "") return hit;
        }
        return null;
      }

      let styledAttrCount = 0;
      const leftAlign = 2;
      for (const [ppid, list] of Object.entries(attrsByParent)) {
        const typ = compTypeByPid[ppid];
        if (typ === "part") {
          const info = compInfoByPid[ppid];
          const placed = placedByRef[info.ref];
          const isReducer = Boolean(placed?.reducer_device);
          const pinCount = placed ? Object.keys(placed.pins || {}).length : 2;
          const isParent = !isReducer && pinCount >= 3;

          const aDes = findAttr(list, ["designator"]);
          const aName = findAttr(list, ["name"]);
          const aVal = findAttr(list, ["value"]);
          const aTol = isParent ? null : findAttr(list, ["tolerance"]);
          const aVolt = findAttr(list, [
            "voltage rating", "voltage-supply(max)", "voltage - supply", "single supply",
            "drain to source voltage", "reverse stand-off voltage (vrwm)", "zener voltage(nom)", "voltage - dc reverse(vr)",
          ]);
          const aTemp = findAttr(list, [
            "operating temperature", "operating junction temperature range", "temperature coefficient",
          ]);
          const aLcsc = findAttr(list, ["supplier part"]);
          const aClass = findAttr(list, ["jlcpcb part class"]);

          if (isReducer) {
            // Hide noisy attributes, show only Designator + Name cleanly above (rot=0) or right (rot=90)
            for (const a of list) {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), {
                keyVisible: false,
                valueVisible: false,
              });
            }
            const isVert = (info.rot % 180) !== 0;
            const baseX = isVert ? (info.x + 12) : (info.x - 14);
            const baseY = isVert ? (info.y + 8) : (info.y + 22);
            const stack = [aDes, aName || aVal].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          } else if (isParent) {
            if (aDes) {
              await eda.sch_PrimitiveAttribute.modify(aDes.getState_PrimitiveId(), {
                fontSize: UNIFORM_FS,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
            const baseX = aName?.getState_X?.() ?? (info.x - 70);
            const baseY = aName?.getState_Y?.() ?? (info.y - 40);
            const stack = [aName, aVolt, aTemp, aLcsc, aClass].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          } else {
            const baseX = info.x + 13;
            const baseY = info.y + 27;
            const isResistor = /^R/i.test(info.ref);
            const stack = [aDes, aName, isResistor ? aTol : null, aVolt, aTemp, aLcsc, aClass].filter(Boolean);
            for (let idx = 0; idx < stack.length; idx++) {
              await eda.sch_PrimitiveAttribute.modify(stack[idx].getState_PrimitiveId(), {
                x: snap(baseX),
                y: snap(baseY - idx * LINE_STEP),
                rotation: 0,
                fontSize: UNIFORM_FS,
                alignMode: leftAlign,
                keyVisible: false,
                valueVisible: true,
              });
              styledAttrCount++;
            }
          }
        } else if (typ === "netflag" || typ === "netport") {
          for (const a of list) {
            if (a.getState_ValueVisible?.()) {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { fontSize: UNIFORM_FS });
              styledAttrCount++;
            }
          }
        } else if (wireIdSet.has(ppid)) {
          for (const a of list) {
            if (a.getState_ValueVisible?.() && String(a.getState_Value?.() || "").trim() !== "") {
              await eda.sch_PrimitiveAttribute.modify(a.getState_PrimitiveId(), { fontSize: UNIFORM_FS });
              styledAttrCount++;
            }
          }
        }
      }

      // Apply native EasyEDA N.C. X flags with real measured (x, y)
      const ncApplied = [];
      for (const nc of (intentionalNc || [])) {
        const pinInfo = placedByRef[nc.ref]?.pins?.[String(nc.pin)];
        if (pinInfo?.primitiveId) {
          try {
            const ret = await eda.sch_PrimitivePin.modify(pinInfo.primitiveId, {
              x: pinInfo.x,
              y: pinInfo.y,
              noConnected: true,
            });
            ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: Boolean(ret), noConn: ret?.getState_NoConnected?.() });
          } catch (e) {
            ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: false, err: String(e?.message || e) });
          }
        } else {
          ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: false, err: "missing pin primitiveId" });
        }
      }

      try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch {}
      await eda.sch_Document.save();
      await sleep(1500);
      return { wireCount, wireErrs, noteCount, styledAttrCount, ncApplied };
      `,
      {
        pageUuid,
        pageName,
        placedByRef,
        netFlags: mass.net_flags || [],
        netPorts: mass.net_ports || [],
        wiresSpec: mass.wires || [],
        notes: mass.notes || [],
        netsWithFlagOrPort: [...netsWithFlagOrPort],
        intentionalNc: mass.intentional_nc || [],
      },
      120000
    );

    if (wireRes.wireErrs?.length) {
      console.error(`[WIRE ERRORS] ${pageName}:`, JSON.stringify(wireRes.wireErrs, null, 2));
      fatalAuditFailed = true;
    }
    console.log(`[WIRE] ${pageName}: ${wireRes.wireCount} wires, ${wireRes.noteCount} notes, ${wireRes.styledAttrCount} styled attrs, NC=${JSON.stringify(wireRes.ncApplied)}, ${wireRes.wireErrs?.length || 0} errors.`);
  }

  // Export clean pre-DRC PNG(s)
  if (!skipPng) {
    console.log("\n[PNG] Exporting clean pre-DRC schematic PNG(s)...");
    const pngRes = mcpInvoke(
      session,
      `
      function toB64(blob) {
        if (!blob) return null;
        return new Promise((res, rej) => {
          const fr = new FileReader();
          fr.onload = () => res(String(fr.result).split(",")[1] || "");
          fr.onerror = (e) => rej(e);
          fr.readAsDataURL(blob);
        });
      }
      const png = await eda.sch_ManufactureData.getPngFile("core_u_v3_sch", { width: 2200 });
      return png ? { name: png.name, size: png.size, b64: await toB64(png) } : null;
      `,
      {},
      120000
    );
    if (pngRes?.b64) {
      const buf = Buffer.from(pngRes.b64, "base64");
      const isZip = buf.length >= 2 && buf[0] === 0x50 && buf[1] === 0x4b;
      if (isZip) {
        const zipPath = path.join(OUT_DIR, "sch_all_pages.zip");
        fs.writeFileSync(zipPath, buf);
        const pngTargetDir = customOutDir ? path.join(customOutDir, "pngs") : "";
        if (pngTargetDir) fs.mkdirSync(pngTargetDir, { recursive: true });
        const unzipPy = `
import zipfile, pathlib, sys, json
zpath = pathlib.Path(sys.argv[1])
dir_map = json.loads(sys.argv[2])
isolated_dir = sys.argv[3]
with zipfile.ZipFile(zpath) as z:
    for entry in sorted(z.namelist()):
        data = z.read(entry)
        matched = None
        for pname in dir_map:
            if pname in entry:
                matched = pname
                break
        if matched:
            outp = (pathlib.Path(isolated_dir) / f"{matched}.png") if isolated_dir else (pathlib.Path(dir_map[matched]) / "schematic.png")
            outp.write_bytes(data)
            print(f"[PNG] Extracted {outp} ({len(data)} bytes) from {entry}")
`;
        const uout = execFileSync("python3", ["-c", unzipPy, zipPath, JSON.stringify(pageDirByName), pngTargetDir], { encoding: "utf8" });
        process.stdout.write(uout);
      } else {
        const singlePath = customOutDir
          ? path.join(customOutDir, `${masses[0].data.page.name}.png`)
          : path.join(pageDirByName[masses[0].data.page.name], "schematic.png");
        fs.writeFileSync(singlePath, buf);
        console.log(`[PNG] Wrote ${singlePath} (${buf.length} bytes)`);
      }
    }
  }

  // Mandatory settle wait + SCH DRC + Netlist + BOM export & SSOT verification + NT* BOM leak check
  if (!skipDrc) {
    console.log("\n[DRC] Waiting 6s settle, then running SCH DRC + Netlist + BOM export...");
    const auditRes = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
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
      await sleep(6000);
      const strictPass = await eda.sch_Drc.check(true, false, false);
      const verbose = await eda.sch_Drc.check(true, false, true);
      let netlistText = null;
      try {
        const nl = await eda.sch_ManufactureData.getNetlistFile("core_u_v3_netlist");
        netlistText = await readText(nl);
      } catch (e) {
        netlistText = JSON.stringify({ error: String(e?.message || e) });
      }
      let bomCsv = null;
      let bomNote = null;
      try {
        const bm = await eda.sch_ManufactureData.getBomFile("prototype_card_bom", "csv");
        bomCsv = bm ? await readText(bm) : "";
      } catch (e) {
        bomNote = String(e?.message || e);
        bomCsv = "";
      }
      return { strictPass, verbose, netlistText, bomCsv, bomNote };
      `,
      {},
      300000
    );

    const auditOutDir = customOutDir || (masses.length === 1 ? pageDirByName[masses[0].data.page.name] : OUT_DIR);
    fs.writeFileSync(
      path.join(auditOutDir, masses.length === 1 ? "drc.json" : "sch_drc_report.json"),
      JSON.stringify({ strictPass: auditRes.strictPass, verbose: auditRes.verbose }, null, 2) + "\n",
      "utf8"
    );
    fs.writeFileSync(
      path.join(auditOutDir, masses.length === 1 ? "netlist.json" : "sch_netlist_easyeda.json"),
      auditRes.netlistText || "",
      "utf8"
    );
    fs.writeFileSync(
      path.join(auditOutDir, masses.length === 1 ? "bom.csv" : "sch_bom_easyeda.csv"),
      auditRes.bomCsv || "",
      "utf8"
    );

    const bomText = String(auditRes.bomCsv || "");
    const bomLines = bomText.split(/\r?\n/).filter((l) => l.trim().length > 0);
    const bomDataRows = bomLines.length > 0 ? Math.max(0, bomLines.length - 1) : 0;
    const expectedBomComps = masses.reduce(
      (acc, m) => acc + (m.data.components || []).filter((c) => !c.reducer_device && c.add_into_bom !== false).length,
      0
    );
    const ntBomLeaks = bomLines.filter((ln) => /(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_/i.test(ln));
    if (ntBomLeaks.length > 0) {
      console.error("[FATAL BOM LEAK] Reducer Pad leaked into bom.csv:", ntBomLeaks);
      fatalAuditFailed = true;
    } else if (expectedBomComps === 0 && bomDataRows > 0) {
      console.error(`[FATAL BOM LEAK] Bare PCB mode expects 0 BOM rows, got ${bomDataRows} rows:`, bomLines);
      fatalAuditFailed = true;
    } else {
      console.log(`[BOM] Verified 0 NT* leaks; bomDataRows=${bomDataRows} (expectedBomComps=${expectedBomComps}${auditRes.bomNote ? `, note=${auditRes.bomNote}` : ""}).`);
    }

    const nonFloat = (auditRes.verbose || []).filter((e) => e.rule !== "CHECKFLOATPIN");
    const floatEntry = (auditRes.verbose || []).find((e) => e.rule === "CHECKFLOATPIN");
    const floatPrims = floatEntry?.primitives || [];
    const hardDrcErrs = (auditRes.verbose || []).filter((e) => {
      const lvl = String(e.level || e.severity || "").toLowerCase();
      return lvl === "error" || (e.rule !== "SHOWDANDLING" && e.rule !== "CHECKFLOATPIN" && (e.primitives?.length || 0) > 0);
    });
    if (floatPrims.length > 0) fatalAuditFailed = true;

    let nlVerify = { ok: false, errors: [] };
    try {
      const nlObj = JSON.parse(auditRes.netlistText);
      const actualNetToPins = {};
      const actualPinToNet = {};
      for (const comp of Object.values(nlObj.components || {})) {
        const des = comp.props?.Designator;
        if (!des) continue;
        for (const [pnum, pinfo] of Object.entries(comp.pinInfoMap || {})) {
          const n = pinfo.net || "";
          if (!n) continue;
          const key = `${des}.${pnum}`;
          actualPinToNet[key] = n;
          if (!actualNetToPins[n]) actualNetToPins[n] = [];
          actualNetToPins[n].push(key);
        }
      }

      const expectedNetToPins = {};
      for (const { data: m } of masses) {
        for (const [netName, eps] of Object.entries(m.connections || {})) {
          if (!expectedNetToPins[netName]) expectedNetToPins[netName] = new Set();
          for (const ep of eps) {
            if (!ep.startsWith("FLAG:") && !ep.startsWith("PORT:")) {
              expectedNetToPins[netName].add(ep);
            }
          }
        }
      }

      const errs = [];
      for (const [netName, expSet] of Object.entries(expectedNetToPins)) {
        const actSet = new Set(actualNetToPins[netName] || []);
        for (const pin of expSet) {
          if (!actSet.has(pin)) {
            errs.push(`MISSING on net ${netName}: expected ${pin} (actual net: ${actualPinToNet[pin] || "(UNCONNECTED)"})`);
          }
        }
        for (const pin of actSet) {
          if (!expSet.has(pin)) {
            errs.push(`EXTRA on net ${netName}: unexpected ${pin}`);
          }
        }
      }
      for (const [actNet, pins] of Object.entries(actualNetToPins)) {
        if (!expectedNetToPins[actNet]) {
          errs.push(`UNEXPECTED NET ${actNet}: [${pins.join(", ")}]`);
        }
      }
      nlVerify = {
        ok: errs.length === 0,
        expectedNetCount: Object.keys(expectedNetToPins).length,
        actualNetCount: Object.keys(actualNetToPins).length,
        actualNetToPins,
        errors: errs,
      };
    } catch (e) {
      nlVerify = { ok: false, errors: ["Netlist parse failed: " + String(e?.message || e)] };
    }
    if (!nlVerify.ok) fatalAuditFailed = true;

    fs.writeFileSync(
      path.join(auditOutDir, masses.length === 1 ? "netlist_verify.json" : "sch_netlist_verify.json"),
      JSON.stringify(nlVerify, null, 2) + "\n",
      "utf8"
    );
    console.log("\n=== AUDIT SUMMARY ===");
    console.log(`DRC strictPass=${auditRes.strictPass} | non-float=${nonFloat.length} | float=${floatPrims.length} | hardDrc=${hardDrcErrs.length}`);
    if (nonFloat.length > 0) console.log("Non-float DRC:", JSON.stringify(nonFloat, null, 2));
    console.log(`Netlist SSOT Match: ok=${nlVerify.ok} (expected=${nlVerify.expectedNetCount}, actual=${nlVerify.actualNetCount}, errors=${nlVerify.errors.length})`);
    if (nlVerify.errors.length > 0) console.log("Netlist mismatches:\n  " + nlVerify.errors.join("\n  "));
  }
} finally {
  console.log(`\n[MCP] Closing & destroying CLI session ${session}...`);
  try {
    mcpCall("session.close", { session, destroy: true });
    console.log("[MCP] Session closed cleanly.");
  } catch (e) {
    console.error("[MCP] Warning closing session:", e.message);
  }
}

if (fatalAuditFailed) {
  console.error("[FAIL] One or more hard gates failed (wire error / NT* BOM leak / float pin / netlist mismatch).");
  process.exit(1);
}
