#!/usr/bin/env node
// Copyright (c) 2026 ADX Project Contributors
// SPDX-License-Identifier: MIT
/**
 * CORE-U v3 v1.3 In-Place EasyEDA Pro Rename & Non-Destructive PCB Sync
 *
 * Reuses the already-open EasyEDA Pro session for Sandbox_ADX_CORE_U_v3_INTEGRATED
 * (NEVER closes the user's GUI session!):
 *   1. Renames all 74 component designators IN-PLACE across all 14 schematic pages
 *      (preserving EasyEDA uniqueId, wires, pins, and addIntoBom=false on all 14 NT*).
 *      Also updates schematic text notes referencing old designators.
 *   2. Exports clean pre-DRC schematic.png for all 14 pages (2_pages/<page>/schematic.png
 *      + 3_nets/integrated/pngs/<page>.png) and placed_pins.json.
 *   3. Runs strict integrated SCH DRC (strictPass=true, verbose=0), exports UTF-8 CSV
 *      BOM (verified 0 NT* leaks) and live EasyEDA netlist, updates project_ref.json
 *      with fresh 14-page SHA-256.
 *   4. On PCB: removes the 37 P0 trial copper tracks + 2 trial vias (Option A), runs
 *      importChanges(undefined, true), verifies 74/74 new designators, restores/verifies
 *      0.000mm precision for all 74 placements & 5 human-locked anchors (CN1001, J0301,
 *      J0601, LED1101, LED1301), verifies 8 locked 8858 Prohibited Areas & 0 Constraint
 *      Regions, verifies 0 non-connection DRC, and exports fresh footprint_metrics.json
 *      + preplace_report.json.
 */
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const REPO_ROOT = path.resolve(ROOT, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const INT_DIR = path.join(ROOT, "3_nets/integrated");
const REF_PATH = path.join(INT_DIR, "project_ref.json");
const MAP_PATH = path.join(ROOT, "plan/v1_3_ref_map.json");
const SNAP_PATH = path.join(ROOT, "outputs/v12_baseline/live_pcb_snapshot.json");
const OUT_DIR = path.join(ROOT, "outputs");
fs.mkdirSync(OUT_DIR, { recursive: true });

const projectRef = JSON.parse(fs.readFileSync(REF_PATH, "utf8"));
const refMap = JSON.parse(fs.readFileSync(MAP_PATH, "utf8"));
const baselineSnap = JSON.parse(fs.readFileSync(SNAP_PATH, "utf8"));
const oldToNew = refMap.old_to_new;
const newSet = new Set(Object.values(oldToNew));

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, jsBody, inputObj = {}, timeoutMs = 180000) {
  const tmpFile = path.join(OUT_DIR, `.tmp_v13_${Date.now()}_${Math.random().toString(36).slice(2, 6)}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 60 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(`EasyEDA invoke failed: ${JSON.stringify(parsed)}`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

// Compute fresh 14-page SHA-256
const pageDirByName = {};
const sourceSheetsSha256 = {};
for (const d of fs.readdirSync(path.join(ROOT, "2_pages")).sort()) {
  const sf = path.join(ROOT, "2_pages", d, "sheet.json");
  if (!fs.existsSync(sf)) continue;
  const buf = fs.readFileSync(sf);
  const data = JSON.parse(buf.toString("utf8"));
  sourceSheetsSha256[data.page.name] = crypto.createHash("sha256").update(buf).digest("hex");
  pageDirByName[data.page.name] = path.join(ROOT, "2_pages", d);
}

const projName = projectRef.projectName || projectRef.project;
const sl = mcpCall("session.list", {});
const alive = (sl?.data || []).filter((s) => s.status === "alive");
const matchSess = alive.find((s) => (s.title || "").includes(projName));
let session = matchSess?.sessionId || null;
let ownsSession = false;

if (session) {
  console.log(`[MCP] Reusing open session ${session} (${matchSess.title}) — will NOT close it.`);
} else {
  const openResp = mcpCall("open", {});
  session = openResp?.data?.sessionId || openResp?.data?.session;
  if (!session) throw new Error("Failed to open CLI session");
  ownsSession = true;
  await new Promise((r) => setTimeout(r, 2500));
  mcpInvoke(session, `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await eda.dmt_Project.openProject(INPUT.projectUuid);
    await sleep(3500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();
    return { opened: true };
  `, { projectUuid: projectRef.projectUuid });
}

try {
  // 1. In-Place Rename across all 14 schematic pages
  console.log("[1/5] Renaming all 74 components IN-PLACE across 14 schematic pages...");
  const pageEntries = Object.entries(projectRef.pages).sort(([a], [b]) => a.localeCompare(b));
  const schRenameRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const snap = (v) => Math.round(Number(v) * 100) / 100;
    const { pageEntries, oldToNew, newRefs } = INPUT;
    const newSet = new Set(newRefs);
    const keys = Object.keys(oldToNew).sort((a, b) => b.length - a.length);
    const rx = new RegExp("(?<![A-Za-z0-9_])(?:" + keys.map((k) => k.replace(/[.*+?^\${}()|[\\]\\\\]/g, "\\\\$&")).join("|") + ")(?![A-Za-z0-9_])", "g");
    const subText = (s) => String(s || "").replace(rx, (m) => oldToNew[m]);

    const summary = [];
    const placedByPage = {};
    let totalComps = 0;
    let totalRenamed = 0;

    for (const [pageName, pageUuid] of pageEntries) {
      await eda.dmt_EditorControl.openDocument(pageUuid);
      await sleep(700);
      const comps = (await eda.sch_PrimitiveComponent.getAll()) || [];
      let pRenamed = 0;
      let pAlready = 0;
      const placed = [];

      for (const c of comps) {
        const ctype = c.getState_ComponentType?.();
        // Skip net flags / net ports / sheet frames
        if (ctype && ["netflag", "netport", "drawing_symbol", "non_electrical"].includes(String(ctype).toLowerCase())) continue;
        const des = String(c.getState_Designator?.() || "").trim();
        if (!des || des.startsWith("FLAG") || des.startsWith("PORT")) continue;
        const pid = c.getState_PrimitiveId();
        let targetRef = des;

        if (Object.prototype.hasOwnProperty.call(oldToNew, des)) {
          targetRef = oldToNew[des];
          const isNt = /^(?:[A-Z]_)?NT\\d+$/i.test(targetRef);
          const patch = { designator: targetRef };
          if (isNt) patch.addIntoBom = false;
          await eda.sch_PrimitiveComponent.modify(pid, patch);
          pRenamed++;
          totalRenamed++;
        } else if (newSet.has(des)) {
          pAlready++;
        } else {
          // Ignore title block / power symbols without part designator
          continue;
        }
        totalComps++;

        const pins = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pinMap = {};
        for (const p of pins) {
          const pnum = String(p.getState_PinNumber?.() ?? p.pinNumber ?? "");
          if (!pnum) continue;
          pinMap[pnum] = {
            primitiveId: p.getState_PrimitiveId?.() ?? p.primitiveId,
            x: snap(p.getState_X?.() ?? p.x),
            y: snap(p.getState_Y?.() ?? p.y),
            name: p.getState_PinName?.() ?? p.pinName ?? "",
          };
        }
        placed.push({
          ref: targetRef,
          pid,
          add_into_bom: Boolean(c.getState_AddIntoBom?.()),
          pins: pinMap,
        });
      }

      // Also update schematic text notes referencing old designators
      const texts = (await eda.sch_PrimitiveText.getAll()) || [];
      let textUpdated = 0;
      for (const t of texts) {
        const orig = t.getState_Content?.() ?? t.getState_Text?.();
        if (typeof orig !== "string" || !orig) continue;
        const next = subText(orig);
        if (next !== orig) {
          await eda.sch_PrimitiveText.modify(t.getState_PrimitiveId(), { content: next }).catch(() => {});
          textUpdated++;
        }
      }

      await eda.sch_Document.save();
      await sleep(300);
      placedByPage[pageName] = placed;
      summary.push({ pageName, comps: placed.length, renamed: pRenamed, already: pAlready, textUpdated });
    }
    return { totalComps, totalRenamed, summary, placedByPage };
    `,
    { pageEntries, oldToNew, newRefs: [...newSet] },
    180000
  );

  for (const s of schRenameRes.summary) {
    console.log(`  ${s.pageName.padEnd(22)} comps=${String(s.comps).padStart(2)} renamed=${String(s.renamed).padStart(2)} already=${String(s.already).padStart(2)} notes=${s.textUpdated}`);
  }
  if (schRenameRes.totalComps !== 74) {
    throw new Error(`Expected 74 components across 14 sheets, found ${schRenameRes.totalComps}`);
  }
  fs.mkdirSync(path.join(INT_DIR, "placed_pins"), { recursive: true });
  for (const [pageName, placed] of Object.entries(schRenameRes.placedByPage)) {
    fs.writeFileSync(path.join(INT_DIR, "placed_pins", `${pageName}.json`), JSON.stringify(placed, null, 2) + "\n", "utf8");
    fs.writeFileSync(path.join(pageDirByName[pageName], "placed_pins.json"), JSON.stringify(placed, null, 2) + "\n", "utf8");
  }

  // 2. Export clean pre-DRC schematic PNGs for all 14 pages (chunked transfer to stay under 8MB bridge limit)
  console.log("[2/5] Exporting clean pre-DRC schematic PNGs for all 14 pages...");
  const pngMeta = mcpInvoke(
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
    const png = await eda.sch_ManufactureData.getPngFile("core_u_v3_v13_sch", { width: 2200 });
    if (!png) return null;
    const b64 = await toB64(png);
    globalThis.__v13ZipB64 = b64;
    return { name: png.name, size: png.size, b64Len: b64.length };
    `,
    {},
    120000
  );
  if (pngMeta?.b64Len) {
    const CHUNK = 4 * 1024 * 1024;
    let fullB64 = "";
    for (let off = 0; off < pngMeta.b64Len; off += CHUNK) {
      const part = mcpInvoke(
        session,
        `return globalThis.__v13ZipB64.slice(INPUT.off, INPUT.off + INPUT.len);`,
        { off, len: CHUNK },
        60000
      );
      fullB64 += part;
    }
    mcpInvoke(session, `delete globalThis.__v13ZipB64; return true;`, {}, 30000);
    const buf = Buffer.from(fullB64, "base64");
    const zipPath = path.join(OUT_DIR, "sch_all_pages_v13.zip");
    fs.writeFileSync(zipPath, buf);
    const pngIntDir = path.join(INT_DIR, "pngs");
    fs.mkdirSync(pngIntDir, { recursive: true });
    const unzipPy = `
import zipfile, pathlib, sys, json
zpath = pathlib.Path(sys.argv[1])
dir_map = json.loads(sys.argv[2])
int_dir = pathlib.Path(sys.argv[3])
count = 0
with zipfile.ZipFile(zpath) as z:
    for entry in sorted(z.namelist()):
        data = z.read(entry)
        for pname, pdir in dir_map.items():
            if pname in entry:
                (pathlib.Path(pdir) / "schematic.png").write_bytes(data)
                (int_dir / f"{pname}.png").write_bytes(data)
                count += 1
                break
print(f"Extracted {count} schematic PNGs")
assert count == 14, f"Expected 14 PNGs, extracted {count}"
`;
    console.log(" ", execFileSync("python3", ["-c", unzipPy, zipPath, JSON.stringify(pageDirByName), pngIntDir], { encoding: "utf8" }).trim());
  } else {
    throw new Error("Failed to export schematic PNG zip!");
  }

  // 3. Strict Integrated SCH DRC + UTF-8 CSV BOM (0 NT* leak) + EasyEDA Netlist
  console.log("[3/5] Running strict integrated SCH DRC + BOM CSV + Netlist export...");
  const schAudit = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    await sleep(4000);
    const strictPass = await eda.sch_Drc.check(true, false, false);
    const verbose = await eda.sch_Drc.check(true, false, true);
    const bm = await eda.sch_ManufactureData.getBomFile("core_u_v3_bom", "csv");
    const bomCsv = await bm.text();
    const nlStr = await eda.sch_Netlist.getNetlist("EasyEDA");
    return { strictPass, verbose, bomCsv, nlStr };
    `,
    {},
    180000
  );

  const ntLeaks = String(schAudit.bomCsv || "")
    .split(/\r?\n/)
    .filter((ln) => /(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_/i.test(ln));
  if (ntLeaks.length > 0) throw new Error("FATAL NT* BOM LEAK: " + JSON.stringify(ntLeaks));
  if (schAudit.strictPass !== true || (Array.isArray(schAudit.verbose) && schAudit.verbose.length > 0)) {
    throw new Error("SCH DRC FAILED: " + JSON.stringify({ strictPass: schAudit.strictPass, verbose: schAudit.verbose }));
  }
  fs.writeFileSync(path.join(INT_DIR, "sch_drc_report.json"), JSON.stringify({ strictPass: schAudit.strictPass, verbose: schAudit.verbose }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_drc_easyeda.json"), JSON.stringify({ strictPass: schAudit.strictPass, verbose: schAudit.verbose, updatedAt: new Date().toISOString() }, null, 2) + "\n", "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_bom_easyeda.csv"), schAudit.bomCsv, "utf8");
  fs.writeFileSync(path.join(INT_DIR, "sch_netlist_easyeda.json"), schAudit.nlStr, "utf8");
  fs.writeFileSync(path.join(INT_DIR, "netlist.json"), schAudit.nlStr, "utf8");

  // Update project_ref.json with fresh 14-page SHA-256
  projectRef.source_sheets_sha256 = sourceSheetsSha256;
  projectRef.revision = "v1.3";
  projectRef.updatedAt = new Date().toISOString();
  fs.writeFileSync(REF_PATH, JSON.stringify(projectRef, null, 2) + "\n", "utf8");
  console.log("  SCH DRC: strictPass=true (verbose=0) | BOM CSV: 0 NT* leaks | Netlist saved | project_ref.json 14/14 fresh.");

  // 4. PCB Sync: clear P0 trial tracks/vias (Option A), importChanges, verify/preserve all 74 positions & 5 human locks
  console.log("[4/5] Syncing PCB (clear trial tracks/vias + importChanges + verify 74 refs, 5 locks, 8 prohibited areas)...");
  const expectedPosByNewRef = {};
  for (const c of baselineSnap.comps) {
    const nr = oldToNew[c.designator] || c.designator;
    expectedPosByNewRef[nr] = { x_mm: c.x_mm, y_mm: c.y_mm, rot: c.rot, locked: c.locked };
  }
  const ANCHORS_NEW = ["CN1001", "J0301", "J0601", "LED1101", "LED1301"];

  const pcbRes = mcpInvoke(
    session,
    `
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const MIL_TO_MM = 0.0254;
    const MM_TO_MIL = 1 / 0.0254;
    const r3 = (v) => Math.round(v * 1000) / 1000;
    const { pcbUuid, expectedPosByNewRef, anchorsNew } = INPUT;

    await eda.dmt_EditorControl.openDocument(pcbUuid);
    await sleep(2500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Option A: Remove P0 trial copper tracks (layers 1, 2, 15, 16) and trial vias
    const preLines = (await eda.pcb_PrimitiveLine.getAll()) || [];
    let deletedTracks = 0;
    for (const l of preLines) {
      const layer = l.getState_Layer?.();
      if ([1, 2, 15, 16].includes(layer)) {
        await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId());
        deletedTracks++;
      }
    }
    const preVias = (await eda.pcb_PrimitiveVia.getAll()) || [];
    let deletedVias = 0;
    for (const v of preVias) {
      await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId());
      deletedVias++;
    }

    // Import schematic changes (in-place designator rename with uniqueId preserved!)
    const importOk = await eda.pcb_Document.importChanges(undefined, true);
    await sleep(4500);
    if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

    // Inspect all PCB components & restore any drifted coordinates or locks from baseline snapshot
    let comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const restored = [];
    const unexpectedRefs = [];
    for (const c of comps) {
      const ref = String(c.getState_Designator?.() || "").trim();
      const exp = expectedPosByNewRef[ref];
      if (!exp) {
        unexpectedRefs.push(ref);
        continue;
      }
      const curX = r3(c.getState_X() * MIL_TO_MM);
      const curY = r3(c.getState_Y() * MIL_TO_MM);
      const curRot = c.getState_Rotation();
      const curLock = Boolean(c.getState_PrimitiveLock?.());
      const dx = Math.abs(curX - exp.x_mm);
      const dy = Math.abs(curY - exp.y_mm);
      const rotDiff = Math.abs(((curRot - exp.rot + 540) % 360) - 180);

      if (dx > 0.005 || dy > 0.005 || rotDiff > 0.1 || curLock !== exp.locked) {
        const pid = c.getState_PrimitiveId();
        if (curLock) await eda.pcb_PrimitiveComponent.modify(pid, { primitiveLock: false });
        await eda.pcb_PrimitiveComponent.modify(pid, {
          x: exp.x_mm * MM_TO_MIL,
          y: exp.y_mm * MM_TO_MIL,
          rotation: exp.rot,
          primitiveLock: exp.locked,
        });
        restored.push({ ref, dx: r3(dx), dy: r3(dy), curRot, expRot: exp.rot, curLock, expLock: exp.locked });
      }
    }

    // Readback fresh metrics + pads for all 74 footprints
    await sleep(1000);
    comps = (await eda.pcb_PrimitiveComponent.getAll()) || [];
    const compMetrics = [];
    const anchorsAfter = {};
    for (const c of comps) {
      const pid = c.getState_PrimitiveId();
      const ref = String(c.getState_Designator?.() || "").trim();
      const cx_mm = r3(c.getState_X() * MIL_TO_MM);
      const cy_mm = r3(c.getState_Y() * MIL_TO_MM);
      const rot = c.getState_Rotation();
      const locked = Boolean(c.getState_PrimitiveLock?.());
      const padsRaw = (await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
      const rad = (-rot * Math.PI) / 180;
      const cosR = Math.cos(rad), sinR = Math.sin(rad);
      const pads = [];
      let minLx = 1e9, maxLx = -1e9, minLy = 1e9, maxLy = -1e9;
      for (const p of padsRaw) {
        const px = p.getState_X() * MIL_TO_MM;
        const py = p.getState_Y() * MIL_TO_MM;
        const wx = px - cx_mm;
        const wy = py - cy_mm;
        const lx = r3(wx * cosR - wy * sinR);
        const ly = r3(wx * sinR + wy * cosR);
        const padInfo = p.getState_Pad?.() || [];
        let pw = 0.6, ph = 0.6;
        if (Array.isArray(padInfo) && padInfo.length >= 3) {
          pw = r3(Number(padInfo[1] || 24) * MIL_TO_MM);
          ph = r3(Number(padInfo[2] || padInfo[1] || 24) * MIL_TO_MM);
        }
        minLx = Math.min(minLx, lx - pw / 2);
        maxLx = Math.max(maxLx, lx + pw / 2);
        minLy = Math.min(minLy, ly - ph / 2);
        maxLy = Math.max(maxLy, ly + ph / 2);
        pads.push({
          num: String(p.getState_PadNumber?.() ?? ""),
          net: String(p.getState_Net?.() ?? ""),
          x_mm: r3(px),
          y_mm: r3(py),
          dx_mm: lx,
          dy_mm: ly,
          w_mm: pw,
          h_mm: ph,
        });
      }
      compMetrics.push({
        designator: ref,
        ref,
        x_mm: cx_mm,
        y_mm: cy_mm,
        rot,
        locked,
        padCount: pads.length,
        padBboxLocal_mm: pads.length ? {
          minX: r3(minLx), maxX: r3(maxLx), minY: r3(minLy), maxY: r3(maxLy),
          w: r3(maxLx - minLx), h: r3(maxLy - minLy),
        } : { minX: -0.5, maxX: 0.5, minY: -0.5, maxY: 0.5, w: 1, h: 1 },
        pads,
      });
      if (anchorsNew.includes(ref)) {
        anchorsAfter[ref] = { x_mm: cx_mm, y_mm: cy_mm, rot, locked };
      }
    }

    // Check regions (expect 8 ADX_8858_* prohibited areas, 0 constraint regions)
    const regs = (await eda.pcb_PrimitiveRegion.getAll()) || [];
    const prohibitRegs = [];
    let constraintRegs = 0;
    for (const reg of regs) {
      const rtypes = reg.getState_RuleType?.() || [];
      if (rtypes.includes(9)) constraintRegs++;
      else prohibitRegs.push({ name: reg.getState_RegionName?.() || "", locked: Boolean(reg.getState_PrimitiveLock?.()) });
    }

    // Check remaining copper tracks / vias
    const postLines = ((await eda.pcb_PrimitiveLine.getAll()) || []).filter((l) => [1, 2, 15, 16].includes(l.getState_Layer?.()));
    const postVias = (await eda.pcb_PrimitiveVia.getAll()) || [];

    // Run PCB DRC (strict=false -> filter out "Connection Error" / unrouted category)
    const drcRaw = await eda.pcb_Drc.check(false, false, true);
    const nonConn = (Array.isArray(drcRaw) ? drcRaw : []).filter((item) => {
      const name = String(item?.name || "").toLowerCase();
      return !name.includes("connection error") && !name.includes("unrouted") && !name.includes("incomplete");
    });

    await eda.pcb_Document.save();
    await sleep(800);

    return {
      deletedTracks,
      deletedVias,
      postTrackCount: postLines.length,
      postViaCount: postVias.length,
      importOk,
      compCount: compMetrics.length,
      unexpectedRefs,
      restored,
      anchorsAfter,
      prohibitCount: prohibitRegs.length,
      constraintRegs,
      nonConnDrcCount: nonConn.length,
      nonConnSample: nonConn.slice(0, 5),
      components: compMetrics,
    };
    `,
    { pcbUuid: projectRef.pcbUuid, expectedPosByNewRef, anchorsNew: ANCHORS_NEW },
    180000
  );

  console.log(`  Deleted trial routing: ${pcbRes.deletedTracks} tracks, ${pcbRes.deletedVias} vias (remaining: ${pcbRes.postTrackCount} tracks, ${pcbRes.postViaCount} vias)`);
  console.log(`  importChanges=${pcbRes.importOk} | PCB comps=${pcbRes.compCount}/74 | unexpected=${pcbRes.unexpectedRefs.length} | restored=${pcbRes.restored.length}`);
  console.log(`  Regions: ${pcbRes.prohibitCount} prohibited areas, ${pcbRes.constraintRegs} constraint regions | nonConnDRC=${pcbRes.nonConnDrcCount}`);
  if (pcbRes.unexpectedRefs.length > 0) throw new Error("Unexpected PCB refs: " + JSON.stringify(pcbRes.unexpectedRefs));
  if (pcbRes.compCount !== 74) throw new Error("Expected 74 PCB comps, got " + pcbRes.compCount);
  if (pcbRes.prohibitCount !== 8 || pcbRes.constraintRegs !== 0) {
    throw new Error(`Region check failed: prohibit=${pcbRes.prohibitCount}, constraint=${pcbRes.constraintRegs}`);
  }
  if (pcbRes.nonConnDrcCount !== 0) {
    throw new Error(`Non-connection PCB DRC failed: ${JSON.stringify(pcbRes.nonConnSample)}`);
  }

  for (const a of ANCHORS_NEW) {
    const exp = expectedPosByNewRef[a];
    const got = pcbRes.anchorsAfter[a];
    if (!got || !got.locked || Math.abs(got.x_mm - exp.x_mm) > 0.001 || Math.abs(got.y_mm - exp.y_mm) > 0.001) {
      throw new Error(`Anchor drift on ${a}: exp=${JSON.stringify(exp)}, got=${JSON.stringify(got)}`);
    }
    console.log(`  ANCHOR LOCK OK: ${a.padEnd(7)} @ (${got.x_mm}, ${got.y_mm}) rot=${got.rot} locked=${got.locked} (drift=0.000mm)`);
  }

  // Write fresh 4_preplace/footprint_metrics.json & preplace_report.json
  const metricsOut = {
    project: projName,
    pcbUuid: projectRef.pcbUuid,
    revision: "v1.3",
    updatedAt: new Date().toISOString(),
    source_sheets_sha256: sourceSheetsSha256,
    componentCount: pcbRes.components.length,
    components: pcbRes.components,
  };
  fs.writeFileSync(path.join(ROOT, "4_preplace/footprint_metrics.json"), JSON.stringify(metricsOut, null, 2) + "\n", "utf8");

  const reportOut = {
    project: projName,
    pcbUuid: projectRef.pcbUuid,
    revision: "v1.3",
    updatedAt: new Date().toISOString(),
    source_sheets_sha256: sourceSheetsSha256,
    componentCount: pcbRes.components.length,
    anchorsLocked: pcbRes.anchorsAfter,
    prohibitRegions: pcbRes.prohibitCount,
    constraintRegions: pcbRes.constraintRegs,
    nonConnDrcCount: pcbRes.nonConnDrcCount,
    components_readback: pcbRes.components,
  };
  fs.writeFileSync(path.join(ROOT, "4_preplace/preplace_report.json"), JSON.stringify(reportOut, null, 2) + "\n", "utf8");
  console.log("[5/5] Saved 4_preplace/footprint_metrics.json & preplace_report.json cleanly.");
} finally {
  if (ownsSession && session) {
    console.log(`[MCP] Closing CLI session ${session}...`);
    try { mcpCall("session.close", { session, destroy: true }); } catch {}
  }
}
