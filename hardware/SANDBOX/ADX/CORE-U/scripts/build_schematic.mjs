#!/usr/bin/env node
/**
 * Reusable DB-Driven Multi-Page EasyEDA Pro Schematic Builder
 * for ADX CORE-U (rev6) SANDBOX (1 Page = 1 Mass architecture).
 *
 * Rules enforced:
 *  - Every component MUST exist in Our Basic Parts DB (parts_db/parts.sqlite) with verified EasyEDA UUIDs.
 *  - Zero memorized LCSC IDs or UUIDs in scripts.
 *  - Exact pin coordinates are measured via getAllPinsByPrimitiveId() after placement.
 *  - Orientation/polarity assertions MUST pass BEFORE any wire is drawn.
 *  - Zero ONENETNAME warnings: nets with NetFlag/NetPort leave wire.net undefined; pure intra-page nets set wire.net on 1 segment only.
 *  - Always saves and cleanly closes/destroys the CLI session in finally{}.
 *
 * Usage:
 *   node scripts/build_schematic.mjs --masses design/masses/p1_power_protect.json [--new-project] [--no-drc]
 */

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const DB_PATH = path.join(ROOT, "parts_db/parts.sqlite");
const STATE_PATH = path.join(ROOT, "design/project_state.json");
const OUT_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });

// Parse CLI args
const args = process.argv.slice(2);
const massFiles = [];
let forceNewProject = false;
let skipDrc = false;
let projectBaseName = "Sandbox_ADX_CORE_U_rev6";
let projectBaseSlug = "sandbox-adx-core-u-rev6";

for (let i = 0; i < args.length; i++) {
  if (args[i] === "--masses") {
    while (i + 1 < args.length && !args[i + 1].startsWith("--")) {
      massFiles.push(path.resolve(ROOT, args[++i]));
    }
  } else if (args[i] === "--new-project") {
    forceNewProject = true;
  } else if (args[i] === "--no-drc") {
    skipDrc = true;
  } else if (args[i] === "--project-name") {
    projectBaseName = args[++i];
  } else if (args[i] === "--project-slug") {
    projectBaseSlug = args[++i];
  }
}

if (massFiles.length === 0) {
  console.error("Usage: node scripts/build_schematic.mjs --masses <mass1.json> [mass2.json ...] [--new-project] [--no-drc]");
  process.exit(2);
}

// 1. Load mass definitions & verify EVERY part against Our Basic Parts DB (SQLite SSOT)
const masses = massFiles.map((f) => ({
  file: f,
  data: JSON.parse(fs.readFileSync(f, "utf8")),
}));
masses.sort((a, b) => a.data.page.index - b.data.page.index);

const allLcscIds = [...new Set(masses.flatMap((m) => m.data.components.map((c) => c.lcsc_id)))];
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
  console.error("FATAL: Parts missing from Our Basic Parts DB:", dbResp.missing);
  process.exit(1);
}
const dbParts = dbResp.parts;
for (const [lid, info] of Object.entries(dbParts)) {
  if (!info.easyeda_device_uuid || !info.easyeda_library_uuid) {
    console.error(`FATAL: Part ${lid} (${info.mpn}) lacks EasyEDA UUIDs in parts.sqlite`);
    process.exit(1);
  }
}
console.log(`[DB] Verified ${allLcscIds.length} unique parts from Our Basic Parts DB (${DB_PATH}).`);

// Static validation of mass JSONs before touching EasyEDA
for (const { file, data } of masses) {
  const refSet = new Set(data.components.map((c) => c.ref));
  const portSet = new Set((data.net_ports || []).map((p) => p.id));
  const flagSet = new Set((data.net_flags || []).map((f) => f.id));
  const ncSet = new Set((data.intentional_nc || []).map((n) => `${n.ref}.${n.pin}`));

  // Verify every component's pins exist in DB
  for (const c of data.components) {
    const dbPinNums = new Set(dbParts[c.lcsc_id].sch_pins.map((p) => String(p.pin_number)));
    // Check connections referencing this ref
    for (const [netName, eps] of Object.entries(data.connections || {})) {
      for (const ep of eps) {
        if (ep.startsWith(`${c.ref}.`)) {
          const pnum = ep.slice(c.ref.length + 1);
          if (!dbPinNums.has(pnum)) {
            throw new Error(`Invalid pin ${ep} in connections[${netName}] of ${path.basename(file)}; valid pins for ${c.lcsc_id}: ${[...dbPinNums].join(",")}`);
          }
        }
      }
    }
    // Check all pins of c are either connected or documented intentional_nc
    const connectedPins = new Set();
    for (const eps of Object.values(data.connections || {})) {
      for (const ep of eps) {
        if (ep.startsWith(`${c.ref}.`)) connectedPins.add(ep.slice(c.ref.length + 1));
      }
    }
    for (const pnum of dbPinNums) {
      if (!connectedPins.has(pnum) && !ncSet.has(`${c.ref}.${pnum}`)) {
        throw new Error(`Unaccounted pin ${c.ref}.${pnum} (${c.lcsc_id}) in ${path.basename(file)}: neither in connections nor in intentional_nc!`);
      }
    }
  }
  // Verify wire endpoints reference valid refs/ports/flags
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
        const dbPinNums = new Set(dbParts[comp.lcsc_id].sch_pins.map((p) => String(p.pin_number)));
        if (!dbPinNums.has(pnum)) throw new Error(`Unknown pin ${pt} in wire of ${path.basename(file)}`);
      }
    }
  }
  console.log(`[SSOT] Validated ${data.page.name}: ${data.components.length} parts, ${(data.net_ports || []).length} ports, ${(data.net_flags || []).length} flags, ${(data.wires || []).length} wires, ${(data.intentional_nc || []).length} documented NC pins.`);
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

// Check existing state
let state = null;
if (!forceNewProject && fs.existsSync(STATE_PATH)) {
  state = JSON.parse(fs.readFileSync(STATE_PATH, "utf8"));
}

// Open fresh isolated CLI session
console.log("[MCP] Opening isolated EasyEDA CLI session...");
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId || openResp?.session;
if (!session) {
  throw new Error(`Failed to open EasyEDA CLI session: ${JSON.stringify(openResp)}`);
}
console.log(`[MCP] Session opened: ${session} (waiting 2500ms for renderer settle...)`);
await sleepMs(2500);

try {
  // 2. Ensure project & all requested schematic pages exist and are named properly
  const ensureRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const { existingState, projBaseName, projBaseSlug, pageSpecs } = INPUT;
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
          "ADX CORE-U (rev6) SANDBOX — 1 Page = 1 Mass schematic & Grid-Stage PCB",
          undefined, EDMT_ProjectFileFormat.EPRJ3
        );
      } catch {}
      if (!targetUuid) {
        const tag = Date.now().toString().slice(-5);
        name = projBaseName + "_" + tag;
        slug = projBaseSlug + "-" + tag;
        targetUuid = await eda.dmt_Project.createProject(
          name, slug, undefined, undefined,
          "ADX CORE-U (rev6) SANDBOX — 1 Page = 1 Mass schematic & Grid-Stage PCB",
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
    // Map ONLY existing pages whose names already match target pageSpecs
    for (const p of pages) {
      if (targetNames.has(p.name) && !pageMap[p.name]) {
        pageMap[p.name] = p.uuid;
      }
    }

    const renameDiagnostics = [];
    // Ensure each requested page exists and has exact target name
    for (const ps of pageSpecs) {
      if (pageMap[ps.name]) continue;
      // Reuse existing unnamed/default page (e.g. "P1" or "P2") not yet assigned in pageMap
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
        await sleep(2000);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      }
      // Open page tab before renaming so EasyEDA document tree & editor state are bound
      try {
        await eda.dmt_EditorControl.openDocument(uuidToRename);
        await sleep(1200);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
      } catch {}

      let finalName = null;
      for (let attempt = 0; attempt < 4; attempt++) {
        let renamedRet = null;
        let renameErr = null;
        try {
          renamedRet = await eda.dmt_Schematic.modifySchematicPageName(uuidToRename, ps.name);
        } catch (e) {
          renameErr = String(e?.message || e);
        }
        await sleep(1500);
        if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
        const singleInfo = await eda.dmt_Schematic.getSchematicPageInfo?.(uuidToRename);
        pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
        const found = pages.find((p) => p.uuid === uuidToRename);
        finalName = found?.name || singleInfo?.name || null;
        renameDiagnostics.push({
          target: ps.name,
          uuid: uuidToRename,
          attempt,
          renamedRet,
          renameErr,
          observedName: finalName,
        });
        if (finalName && finalName.toLowerCase() === ps.name.toLowerCase()) break;
      }
      pageMap[ps.name] = uuidToRename;
      pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
    }

    // Delete any orphaned/duplicate extra pages not in pageMap (when building full multi-page set or cleaning leftovers)
    const keepUuids = new Set(Object.values(pageMap));
    const deletedPages = [];
    for (const p of pages) {
      if (!keepUuids.has(p.uuid) && !targetNames.has(p.name)) {
        try {
          const delOk = await eda.dmt_Schematic.deleteSchematicPage(p.uuid);
          await sleep(1500);
          if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
          deletedPages.push({ uuid: p.uuid, name: p.name, deleted: delOk });
        } catch (e) {
          deletedPages.push({ uuid: p.uuid, name: p.name, error: String(e?.message || e) });
        }
      }
    }
    pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];

    const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
    const pcbUuid = pcbs[0]?.uuid || cur?.data?.[0]?.pcb?.uuid || null;
    const teamDir = cur?.teamUuid ? String(cur.teamUuid).replace(/\\\\/g, "/") : null;
    const friendly = cur?.friendlyName || cur?.name || projBaseName;
    const projectFilePath = teamDir ? (teamDir.replace(/\\/$/, "") + "/" + friendly + ".eprj3") : null;

    // Also inspect available NoConnect / NetPort methods on sch_PrimitiveComponent
    const schCompMethods = Object.keys(eda.sch_PrimitiveComponent || {}).filter((k) => /no|nc|port|flag|connect/i.test(k));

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
      renameDiagnostics,
      deletedPages,
      schCompMethods,
    };
    `,
    {
      existingState: state,
      projBaseName: projectBaseName,
      projBaseSlug: projectBaseSlug,
      pageSpecs: masses.map((m) => ({ index: m.data.page.index, name: m.data.page.name })),
    },
    120000
  );

  console.log("[PROJECT]", JSON.stringify({
    created: ensureRes.created,
    openedExisting: ensureRes.openedExisting,
    projectName: ensureRes.projectName,
    projectFilePath: ensureRes.projectFilePath,
    pages: ensureRes.pages,
    renameDiagnostics: ensureRes.renameDiagnostics,
    deletedPages: ensureRes.deletedPages,
    schCompMethods: ensureRes.schCompMethods,
  }, null, 2));

  // Persist project state
  const newState = {
    projectUuid: ensureRes.projectUuid,
    projectName: ensureRes.projectName,
    projectFilePath: ensureRes.projectFilePath,
    schUuid: ensureRes.schUuid,
    pcbUuid: ensureRes.pcbUuid,
    pages: ensureRes.pageMap,
    updatedAt: new Date().toISOString(),
  };
  fs.writeFileSync(STATE_PATH, JSON.stringify(newState, null, 2) + "\n", "utf8");

  // 3. Build each requested schematic mass page cleanly
  const pageReports = [];
  for (const { data: mass } of masses) {
    const pageName = mass.page.name;
    const pageUuid = ensureRes.pageMap[pageName];
    console.log(`\n=== Building ${pageName} (${mass.components.length} components) ===`);

    // Enrich components with DB UUIDs
    const enrichedComps = mass.components.map((c) => ({
      ...c,
      device_uuid: dbParts[c.lcsc_id].easyeda_device_uuid,
      library_uuid: dbParts[c.lcsc_id].easyeda_library_uuid,
      mpn: dbParts[c.lcsc_id].mpn,
    }));

    // Step A: Open page, clear non-sheet items, then place components in batches <= 15 (per agent_rules.md), measure pins, assert polarity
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
          const refObj = { libraryType: "3", libraryUuid: spec.library_uuid, uuid: spec.device_uuid };
          const comp = await eda.sch_PrimitiveComponent.create(
            refObj, spec.x, spec.y, undefined, spec.rot || 0, Boolean(spec.mirror), true, true
          );
          const pid = comp.getState_PrimitiveId();
          const op = comp.getState_OtherProperty?.() || {};
          await eda.sch_PrimitiveComponent.modify(pid, {
            designator: spec.ref,
            otherProperty: op,
          });
          const pinsRaw = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
          const pins = {};
          for (const p of pinsRaw) {
            const num = String(p.pinNumber ?? p.getState_PinNumber?.() ?? "");
            const name = String(p.pinName ?? p.getState_PinName?.() ?? "");
            pins[num] = {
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
            lcsc_id: spec.lcsc_id,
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
    const placeRes = { placedCount: allPlaced.length, placed: allPlaced };

    console.log(`[PLACE] ${pageName}: ${placeRes.placedCount} parts placed & all orientation/polarity assertions PASSED.`);

    // Build pin lookup table from actual measured EasyEDA coordinates
    const placedByRef = Object.fromEntries(placeRes.placed.map((c) => [c.ref, c]));
    fs.writeFileSync(
      path.join(OUT_DIR, `sch_${pageName}_placed_pins.json`),
      JSON.stringify(placeRes.placed, null, 2) + "\n",
      "utf8"
    );

    // Step B: Place NetFlags, NetPorts, Notes, and Wires (with ZERO ONENETNAME rule)
    // Determine which nets have a Flag or Port
    const netsWithFlagOrPort = new Set();
    for (const f of mass.net_flags || []) netsWithFlagOrPort.add(f.net);
    for (const p of mass.net_ports || []) netsWithFlagOrPort.add(p.net);

    const wireRes = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const snap = (v) => Math.round(v * 100) / 100;
      const { pageUuid, placedByRef, netFlags, netPorts, wiresSpec, notes, netsWithFlagOrPort } = INPUT;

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
          // Skip consecutive duplicate vertices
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
          n.x, n.y, n.text, 0, n.color || "#2255AA", null, n.size || 10, Boolean(n.bold), false
        );
        noteCount++;
      }

      try { await eda.dmt_EditorControl.zoomToAllPrimitives(); } catch {}
      await eda.sch_Document.save();
      await sleep(1500);

      return { wireCount, wireErrs, noteCount, flagPts, portPts };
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
      },
      120000
    );

    if (wireRes.wireErrs?.length) {
      console.error(`[WIRE ERRORS] ${pageName}:`, JSON.stringify(wireRes.wireErrs, null, 2));
    }
    console.log(`[WIRE] ${pageName}: ${wireRes.wireCount} wires, ${wireRes.noteCount} notes, ${wireRes.wireErrs?.length || 0} errors.`);
    pageReports.push({ pageName, placed: placeRes.placedCount, wires: wireRes.wireCount, wireErrs: wireRes.wireErrs || [] });
  }

  // 3b. Export clean PNG(s) ONCE BEFORE running SCH DRC (auto-handles single PNG or multi-page ZIP!)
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
    const png = await eda.sch_ManufactureData.getPngFile("core_u_rev6_sch", { width: 2200 });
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
      const unzipPy = `
import zipfile, pathlib, sys
zpath, outdir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
page_names = ${JSON.stringify(masses.map((m) => m.data.page.name))}
with zipfile.ZipFile(zpath) as z:
    for entry in sorted(z.namelist()):
        data = z.read(entry)
        matched = None
        for pname in page_names:
            if pname in entry:
                matched = pname
                break
        if matched:
            outp = outdir / f"sch_{matched}.png"
            outp.write_bytes(data)
            print(f"[PNG] Extracted {outp} ({len(data)} bytes) from {entry}")
        else:
            print(f"[PNG] Extra zip entry: {entry} ({len(data)} bytes)")
`;
      const uout = execFileSync("python3", ["-c", unzipPy, zipPath, OUT_DIR], { encoding: "utf8" });
      process.stdout.write(uout);
    } else {
      const singlePath = path.join(OUT_DIR, `sch_${masses[0].data.page.name}.png`);
      fs.writeFileSync(singlePath, buf);
      console.log(`[PNG] Wrote ${singlePath} (${buf.length} bytes)`);
    }
  } else {
    console.warn("[PNG] Warning: getPngFile returned empty");
  }

  // 4. Mandatory settle wait + Unified SCH DRC + Netlist + BOM export & SSOT verification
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
        const nl = await eda.sch_ManufactureData.getNetlistFile("core_u_rev6_netlist");
        netlistText = await readText(nl);
      } catch (e) {
        netlistText = JSON.stringify({ error: String(e?.message || e) });
      }
      let bomCsv = null;
      try {
        const bm = await eda.sch_ManufactureData.getBomFile("core_u_rev6_bom", "csv");
        bomCsv = await readText(bm);
      } catch (e) {
        bomCsv = "ERROR: " + String(e?.message || e);
      }
      return { strictPass, verbose, netlistText, bomCsv };
      `,
      {},
      120000
    );

    const drcPath = path.join(OUT_DIR, "sch_drc_report.json");
    fs.writeFileSync(drcPath, JSON.stringify({ strictPass: auditRes.strictPass, verbose: auditRes.verbose }, null, 2) + "\n", "utf8");
    const nlPath = path.join(OUT_DIR, "sch_netlist_easyeda.json");
    fs.writeFileSync(nlPath, auditRes.netlistText || "", "utf8");
    const bomPath = path.join(OUT_DIR, "sch_bom_easyeda.csv");
    fs.writeFileSync(bomPath, auditRes.bomCsv || "", "utf8");

    // Analyze DRC against documented intentional NC pins
    const nonFloat = (auditRes.verbose || []).filter((e) => e.rule !== "CHECKFLOATPIN");
    const floatEntry = (auditRes.verbose || []).find((e) => e.rule === "CHECKFLOATPIN");
    const floatPrims = floatEntry?.primitives || [];

    // Analyze Netlist vs SSOT connections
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

      // Merge expected connections across all loaded masses (component pins only)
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
      // Check for any unexpected extra nets on components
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

    fs.writeFileSync(path.join(OUT_DIR, "sch_netlist_verify.json"), JSON.stringify(nlVerify, null, 2) + "\n", "utf8");
    console.log("\n=== AUDIT SUMMARY ===");
    console.log(`DRC strictPass=${auditRes.strictPass} | non-float issues=${nonFloat.length} | float pins=${floatPrims.length}`);
    if (nonFloat.length > 0) console.log("Non-float DRC issues:", JSON.stringify(nonFloat, null, 2));
    if (floatPrims.length > 0) console.log("Float pins:", JSON.stringify(floatPrims.map((p) => p.title || p.name || p), null, 2));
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
