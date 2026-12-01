#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * In-Place v1.2 Updater for Sandbox_ADX_CORE_U_v3_INTEGRATED
 *
 * Updates ONLY schematic pages S01_EFUSE_TPS259470 and S06_USB_POW_6P inside the
 * ALREADY-OPEN EasyEDA Pro session (never double-opens the project, never deletes
 * the other 12 frozen pages S02..S05 / S07..S14, and preserves all PCB positions,
 * 5 human-locked anchors, and 8 locked ADX 8858 §3.1 Prohibited Areas!).
 *
 * Outputs updated Phase 3 integrated artifacts:
 *   - 3_nets/integrated/project_ref.json (fresh 14-page source_sheets_sha256)
 *   - 3_nets/integrated/sch_drc_easyeda.json
 *   - 3_nets/integrated/sch_bom_easyeda.csv (verified 0 NT* leaks)
 *   - 3_nets/integrated/sch_netlist_easyeda.json
 *   - 3_nets/integrated/placed_pins/{S01,S06}.json
 *   - 3_nets/integrated/png/{S01,S06}.png
 */
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const DB_PATH = path.resolve(ROOT, "../CORE-U/parts_db/parts.sqlite");
const INT_DIR = path.join(ROOT, "3_nets/integrated");
const REF_PATH = path.join(INT_DIR, "project_ref.json");
const OUT_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });

const TARGET_PAGES = ["S01_EFUSE_TPS259470", "S06_USB_POW_6P"];

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 150000) {
  const tmpFile = path.join(OUT_DIR, `.tmp_int_v12_${Date.now()}_${Math.random().toString(36).slice(2, 6)}.js`);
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

// 1. Compute fresh SHA-256 across all 14 sheets & load S01/S06 SSOT
const allSheetFiles = fs
  .readdirSync(path.join(ROOT, "2_pages"))
  .map((d) => path.join(ROOT, "2_pages", d, "sheet.json"))
  .filter((f) => fs.existsSync(f))
  .sort();

const sourceSheetsSha256 = {};
const targetMasses = [];
for (const sf of allSheetFiles) {
  const buf = fs.readFileSync(sf);
  const data = JSON.parse(buf.toString("utf8"));
  sourceSheetsSha256[data.page.name] = crypto.createHash("sha256").update(buf).digest("hex");
  if (TARGET_PAGES.includes(data.page.name)) {
    targetMasses.push({ file: sf, data });
  }
}
if (targetMasses.length !== TARGET_PAGES.length) {
  throw new Error(`Expected ${TARGET_PAGES.length} target sheets, found ${targetMasses.length}`);
}

const allLcscIds = [
  ...new Set(targetMasses.flatMap((m) => m.data.components.filter((c) => !c.reducer_device).map((c) => c.lcsc_id))),
];
const allReducerDevices = [
  ...new Set(targetMasses.flatMap((m) => m.data.components.filter((c) => c.reducer_device).map((c) => c.reducer_device))),
];

const dbLookupPy = `
import sqlite3, json, sys
conn = sqlite3.connect(sys.argv[1])
conn.row_factory = sqlite3.Row
ids = json.loads(sys.argv[2])
out = {}
for lid in ids:
    row = conn.execute("SELECT lcsc_id, mpn, package, easyeda_device_uuid, easyeda_library_uuid FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
    if not row: raise SystemExit("Missing LCSC " + lid)
    out[lid] = dict(row)
print(json.dumps(out))
`;
const dbParts = JSON.parse(execFileSync("python3", ["-c", dbLookupPy, DB_PATH, JSON.stringify(allLcscIds)], { encoding: "utf8" }));

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const projName = projectRef.projectName || projectRef.project;

// 2. Find ALREADY-OPEN session for Sandbox_ADX_CORE_U_v3_INTEGRATED
const sl = mcpCall("session.list", {});
const alive = (sl?.data || []).filter((s) => s.status === "alive");
const matchSess = alive.find((s) => (s.title || "").includes(projName));
let session = matchSess?.sessionId || null;
let ownsSession = false;

if (session) {
  console.log(`[MCP] Reusing open session ${session} (${matchSess.title}) — will NOT close it.`);
} else {
  console.log("[MCP] Opening isolated CLI session...");
  const openResp = mcpCall("open", {});
  session = openResp?.data?.sessionId || openResp?.data?.session;
  if (!session) throw new Error("Failed to open session");
  ownsSession = true;
  await new Promise((r) => setTimeout(r, 2500));
  mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    return { opened: true };
    `,
    { projectUuid: projectRef.projectUuid }
  );
}

try {
  // 3. Resolve Reducer Pad devices & verify project + page UUIDs
  const meta = mcpInvoke(
    session,
    `
    const cur = await eda.dmt_Project.getCurrentProjectInfo();
    if (!cur || cur.uuid !== INPUT.projectUuid) {
      throw new Error("Wrong active project: " + JSON.stringify(cur));
    }
    const pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
    const pageMap = Object.fromEntries(pages.map((p) => [p.name, p.uuid]));
    const allLibs = (await eda.lib_LibrariesList.getAllLibrariesList()) || [];
    const reducerLookup = {};
    for (const devName of INPUT.reducerDeviceNames) {
      let hit = null;
      for (const l of allLibs) {
        const lu = l.uuid || l.name;
        const res = await eda.lib_Device.search(devName, lu, undefined, undefined, 10).catch(() => []);
        const exact = (res || []).find((d) => d.name === devName);
        if (exact) { hit = exact; break; }
      }
      if (!hit) throw new Error("Missing Reducer Pad device in library: " + devName);
      reducerLookup[devName] = hit;
    }
    return { pageCount: pages.length, pageMap, reducerLookup };
    `,
    { projectUuid: projectRef.projectUuid, reducerDeviceNames: allReducerDevices }
  );

  if (meta.pageCount !== 14) {
    throw new Error(`Expected 14 schematic pages in integrated project, found ${meta.pageCount}`);
  }
  console.log(`[PROJECT] Verified 14 pages intact; resolved reducers: ${Object.keys(meta.reducerLookup).join(", ")}`);

  // 4. Redraw ONLY S01 & S06 in-place
  for (const { data: mass } of targetMasses) {
    const pageName = mass.page.name;
    const pageUuid = meta.pageMap[pageName];
    if (!pageUuid) throw new Error(`Missing page UUID for ${pageName}`);
    console.log(`\n=== Updating ${pageName} (${pageUuid}) in-place ===`);

    const enrichedComps = mass.components.map((c) => {
      if (c.reducer_device) {
        return { ...c, is_reducer: true, add_into_bom: false, device_obj: meta.reducerLookup[c.reducer_device] };
      }
      return {
        ...c,
        is_reducer: false,
        add_into_bom: true,
        device_uuid: dbParts[c.lcsc_id].easyeda_device_uuid,
        library_uuid: dbParts[c.lcsc_id].easyeda_library_uuid,
      };
    });

    const netsWithFlagOrPort = new Set();
    for (const f of mass.net_flags || []) netsWithFlagOrPort.add(f.net);
    for (const p of mass.net_ports || []) netsWithFlagOrPort.add(p.net);

    const pageRes = mcpInvoke(
      session,
      `
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const snap = (v) => Math.round(v * 100) / 100;
      const { pageUuid, components, netFlags, netPorts, wiresSpec, notes, netsWithFlagOrPort, intentionalNc } = INPUT;

      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(2000);

      // Clear page primitives (keep sheet frame)
      const oldWires = (await eda.sch_PrimitiveWire.getAll()) || [];
      if (oldWires.length) await eda.sch_PrimitiveWire.delete(oldWires.map((w) => w.getState_PrimitiveId()));
      const oldTexts = (await eda.sch_PrimitiveText.getAll()) || [];
      if (oldTexts.length) await eda.sch_PrimitiveText.delete(oldTexts.map((t) => t.getState_PrimitiveId()));
      const oldComps = (await eda.sch_PrimitiveComponent.getAll()) || [];
      const delIds = [];
      for (const c of oldComps) {
        if (String(c.getState_ComponentType?.() || "").toLowerCase() === "sheet") continue;
        delIds.push(c.getState_PrimitiveId());
      }
      if (delIds.length) await eda.sch_PrimitiveComponent.delete(delIds);
      await sleep(800);

      // Place components with explicit addIntoBom=false on NT*
      const placed = [];
      for (const spec of components) {
        const refObj = spec.is_reducer
          ? spec.device_obj
          : { libraryType: "3", libraryUuid: spec.library_uuid, uuid: spec.device_uuid };
        const addIntoBom = spec.is_reducer ? false : true;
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
          pins[num] = {
            primitiveId: p.primitiveId ?? p.getState_PrimitiveId?.() ?? null,
            number: num,
            name: String(p.pinName ?? p.getState_PinName?.() ?? ""),
            x: snap(p.x ?? p.getState_X?.() ?? 0),
            y: snap(p.y ?? p.getState_Y?.() ?? 0),
          };
        }
        for (const a of (spec.assertions || [])) {
          const pa = pins[String(a.a)];
          const pb = pins[String(a.b)];
          if (!pa || !pb) throw new Error("Assertion pin missing on " + spec.ref);
          if (a.type === "above" && !(pa.y > pb.y)) throw new Error("ABOVE failed on " + spec.ref);
          if (a.type === "right_of" && !(pa.x > pb.x)) throw new Error("RIGHT_OF failed on " + spec.ref);
        }
        placed.push({ ref: spec.ref, pid, pins, add_into_bom: addIntoBom });
      }
      const placedByRef = Object.fromEntries(placed.map((c) => [c.ref, c]));

      // Flags & Ports
      const flagPts = {};
      for (const f of netFlags) {
        const obj = await eda.sch_PrimitiveComponent.createNetFlag(f.type, f.net, f.x, f.y, f.rot || 0, false);
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(obj.getState_PrimitiveId())) || [];
        flagPts[f.id] = pins[0] ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) } : { x: f.x, y: f.y };
      }
      const portPts = {};
      for (const p of netPorts) {
        const obj = await eda.sch_PrimitiveComponent.createNetPort(p.dir, p.net, p.x, p.y, p.rot || 0, false);
        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(obj.getState_PrimitiveId())) || [];
        portPts[p.id] = pins[0] ? { x: snap(pins[0].x ?? pins[0].getState_X?.()), y: snap(pins[0].y ?? pins[0].getState_Y?.()) } : { x: p.x, y: p.y };
      }

      const resolvePt = (ep) => {
        if (Array.isArray(ep)) return { x: snap(ep[0]), y: snap(ep[1]) };
        if (ep.startsWith("FLAG:")) return flagPts[ep.slice(5)];
        if (ep.startsWith("PORT:")) return portPts[ep.slice(5)];
        const dot = ep.indexOf(".");
        return placedByRef[ep.slice(0, dot)].pins[ep.slice(dot + 1)];
      };

      const namedIntra = new Set();
      const flagOrPortSet = new Set(netsWithFlagOrPort);
      let wireCount = 0;
      for (const w of wiresSpec) {
        const flat = [];
        for (const ep of w.path) {
          const pt = resolvePt(ep);
          if (flat.length >= 2 && flat[flat.length - 2] === pt.x && flat[flat.length - 1] === pt.y) continue;
          flat.push(pt.x, pt.y);
        }
        if (flat.length < 4) continue;
        let assignNet = undefined;
        if (w.net && !flagOrPortSet.has(w.net) && !namedIntra.has(w.net)) {
          assignNet = w.net;
          namedIntra.add(w.net);
        }
        if (assignNet !== undefined) await eda.sch_PrimitiveWire.create([flat], assignNet);
        else await eda.sch_PrimitiveWire.create([flat]);
        wireCount++;
      }

      for (const n of (notes || [])) {
        await eda.sch_PrimitiveText.create(n.x, n.y, n.text, 0, n.color || "#2255AA", null, n.size || 8, Boolean(n.bold), false);
      }

      // Apply native EasyEDA N.C. X flags with real measured (x, y)
      const ncApplied = [];
      for (const nc of (intentionalNc || [])) {
        const pinInfo = placedByRef[nc.ref]?.pins?.[String(nc.pin)];
        if (pinInfo?.primitiveId) {
          const ret = await eda.sch_PrimitivePin.modify(pinInfo.primitiveId, {
            x: pinInfo.x,
            y: pinInfo.y,
            noConnected: true,
          });
          ncApplied.push({ ref: nc.ref, pin: nc.pin, ok: Boolean(ret), noConn: ret?.getState_NoConnected?.() });
        }
      }

      await eda.sch_Document.save();
      await sleep(1000);
      return { placedCount: placed.length, wireCount, ncApplied, placed };
      `,
      {
        pageUuid,
        components: enrichedComps,
        netFlags: mass.net_flags || [],
        netPorts: mass.net_ports || [],
        wiresSpec: mass.wires || [],
        notes: mass.notes || [],
        netsWithFlagOrPort: [...netsWithFlagOrPort],
        intentionalNc: mass.intentional_nc || [],
      },
      180000
    );

    console.log(`[UPDATED] ${pageName}: ${pageRes.placedCount} comps, ${pageRes.wireCount} wires.`);
    fs.mkdirSync(path.join(INT_DIR, "placed_pins"), { recursive: true });
    fs.writeFileSync(
      path.join(INT_DIR, "placed_pins", `${pageName}.json`),
      JSON.stringify(pageRes.placed, null, 2) + "\n",
      "utf8"
    );
  }

  // 5. Settle & Run Integrated SCH DRC + Netlist + BOM export
  console.log("\n[DRC] Waiting 6s settle, running integrated SCH DRC + Netlist + BOM export...");
  const auditRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await sleep(6000);

    const strictPass = await eda.sch_Drc.check(true, false, true);
    const bomFile = await eda.sch_ManufactureData.getBomFile("sch_bom_easyeda.csv", undefined, 0);
    const bomText = await bomFile.text();
    const nlStr = await eda.sch_Netlist.getNetlist("EasyEDA");

    return { strictPass, bomText, nlStr };
    `,
    {},
    180000
  );

  // Verify 0 NT* BOM leaks
  const ntLeaks = auditRes.bomText
    .split(/\r?\n/)
    .filter((ln) => /\bNT\d+\b|ADX_RED_|ADX_STAR_/i.test(ln));
  if (ntLeaks.length > 0) {
    throw new Error("ANDON ABORT: NT* LEAKED INTO INTEGRATED BOM: " + JSON.stringify(ntLeaks));
  }

  fs.writeFileSync(path.join(INT_DIR, "sch_bom_easyeda.csv"), auditRes.bomText, "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_netlist_easyeda.json"), auditRes.nlStr, "utf8");
  fs.writeFileSync(
    path.join(INT_DIR, "sch_drc_easyeda.json"),
    JSON.stringify({ strictPass: auditRes.strictPass, updatedAt: new Date().toISOString() }, null, 2) + "\n",
    "utf8"
  );

  // Update project_ref.json with fresh 14-page SHA-256
  const updatedRef = {
    ...projectRef,
    pages: meta.pageMap,
    source_sheets_sha256: sourceSheetsSha256,
    updatedAt: new Date().toISOString(),
  };
  fs.writeFileSync(REF_PATH, JSON.stringify(updatedRef, null, 2) + "\n", "utf8");

  console.log(`[INTEGRATED SCH] strictPass=${auditRes.strictPass} | NT* BOM leaks=0 | project_ref.json refreshed!`);
  if (!auditRes.strictPass) {
    throw new Error("ANDON ABORT: Integrated SCH DRC strictPass=false!");
  }
} finally {
  if (ownsSession && session) {
    console.log(`[MCP] Closing owned session ${session}...`);
    mcpCall("close", { session, destroy: true });
  }
}
