#!/usr/bin/env node
/**
 * Phase 0 Spike S0-5:
 * Check where the user-imported ADX_RED_150_020_SYNC / ADX_RED_150_020_EMBED live,
 * place ADX_RED_150_020_EMBED on a fresh isolated project, import to PCB, and inspect:
 *  1. Does the footprint's embedded Layer-1 copper FILL physically connect Pad 1 & Pad 2 in Gerber?
 *  2. What does Live PCB DRC report right after importChanges() (before any script)?
 *  3. How is the embedded FILL represented in raw .epcb? Can we set isBridgingCopper=true & networkList=[NetA, NetB] on it?
 *  4. Does EasyEDA .efoo v1.8 support isBridgingCopper flag directly inside a footprint FILL?
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_5_embedded_copper_test.json");

function mcpCall(cmdPath, inputObj = {}) {
  const stdout = execFileSync("node", [MCP_HELPER, cmdPath, JSON.stringify(inputObj)], {
    encoding: "utf8",
    maxBuffer: 40 * 1024 * 1024,
  });
  return JSON.parse(stdout);
}

function mcpInvoke(session, label, jsBody, inputObj = {}, timeoutMs = 60000) {
  console.log(`[S0-5] >>> ${label} ...`);
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_5_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, `const INPUT = ${JSON.stringify(inputObj)};\n${jsBody}`, "utf8");
  try {
    const stdout = execFileSync(
      "node",
      [MCP_HELPER, "invoke", "--session", session, "--file", tmpFile, "--timeout", String(timeoutMs)],
      { encoding: "utf8", maxBuffer: 40 * 1024 * 1024 }
    );
    const parsed = JSON.parse(stdout);
    if (parsed?.ok === false) throw new Error(JSON.stringify(parsed));
    console.log(`[S0-5] <<< ${label} OK`);
    return parsed?.data?.result ?? parsed?.data ?? parsed;
  } finally {
    try { fs.unlinkSync(tmpFile); } catch {}
  }
}

const sleepMs = (ms) => new Promise((r) => setTimeout(r, ms));
const openResp = mcpCall("open", {});
const session = openResp?.data?.sessionId || openResp?.data?.session || openResp?.sessionId;
if (!session) throw new Error(`open failed: ${JSON.stringify(openResp)}`);
console.log("[S0-5] Opened isolated CLI session:", session);
await sleepMs(2500);

try {
  const res = mcpInvoke(
    session,
    "Search imported ADX_RED devices & test EMBED footprint on live PCB",
    `
    const NL = String.fromCharCode(10);
    const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
    const summarizeDrc = (drc) => {
      const out = [];
      for (const cat of (drc || [])) for (const sub of (cat.list || [])) for (const item of (sub.list || [])) {
        out.push({ cat: cat.name, sub: sub.name, rule: item.ruleName, obj1: (item.obj1?.typeName||"") + " " + (item.obj1?.suffix||""), obj2: item.obj2 ? ((item.obj2.typeName||"") + " " + (item.obj2.suffix||"")) : "" });
      }
      return out;
    };

    const libs = {
      system: await eda.lib_LibrariesList.getSystemLibraryUuid().catch(e => "ERR:"+e?.message),
      personal: await eda.lib_LibrariesList.getPersonalLibraryUuid().catch(e => "ERR:"+e?.message),
      favorite: await eda.lib_LibrariesList.getFavoriteLibraryUuid().catch(e => "ERR:"+e?.message),
      all: await eda.lib_LibrariesList.getAllLibrariesList().catch(e => "ERR:"+e?.message),
    };

    // Search across all libraries (libraryUuid=undefined searches all accessible libraries!)
    const foundAll = await eda.lib_Device.search("ADX_RED_150_020", undefined, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
    const foundPersonal = libs.personal && typeof libs.personal === "string"
      ? await eda.lib_Device.search("ADX_RED_150_020", libs.personal, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e))
      : null;

    // Also try each library in libs.all
    const foundPerLib = {};
    if (Array.isArray(libs.all)) {
      for (const l of libs.all) {
        const lu = l.uuid || l.libraryUuid || l.id;
        if (lu) {
          foundPerLib[l.name || lu] = await eda.lib_Device.search("ADX_RED", lu, undefined, undefined, 10).catch(e => "ERR:"+e?.message);
        }
      }
    }

    const candidates = [
      ...(Array.isArray(foundAll) ? foundAll : []),
      ...(Array.isArray(foundPersonal) ? foundPersonal : []),
      ...Object.values(foundPerLib).flat().filter(x => x && typeof x === "object" && x.uuid),
    ];
    const embedDev = candidates.find(d => /EMBED/i.test(d.name || d.title || ""));
    const syncDev = candidates.find(d => /SYNC/i.test(d.name || d.title || ""));

    let pcbTest = null;
    if (embedDev || syncDev) {
      const tag = Date.now().toString().slice(-5);
      const projUuid = await eda.dmt_Project.createProject(
        "Sandbox_ReducerPad_EmbedTest_" + tag,
        "sandbox-reducerpad-embedtest-" + tag,
        undefined, undefined, "S0-5 Embed Copper Proof", undefined, EDMT_ProjectFileFormat.EPRJ3
      );
      await eda.dmt_Project.openProject(projUuid);
      await sleep(3000);
      if (eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady();

      const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
      await eda.dmt_EditorControl.openDocument(pages[0].uuid);
      await sleep(1500);

      const sysLib = libs.system;
      const r0 = (await eda.lib_Device.search("C17477", sysLib, undefined, undefined, 1))[0];
      const place = async (dev, x, y, ref, bom) => {
        const c = await eda.sch_PrimitiveComponent.create({ libraryUuid: dev.libraryUuid, uuid: dev.uuid }, x, y, undefined, 0, false, bom, true);
        const pid = c.getState_PrimitiveId();
        const defBom = c.getState_AddIntoBom?.();
        const defDes = c.getState_Designator?.();
        await eda.sch_PrimitiveComponent.modify(pid, { designator: ref });
        const ps = (await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(pid)) || [];
        const pins = {};
        for (const p of ps) pins[String(p.getState_PinNumber?.())] = { x: p.getState_X?.(), y: p.getState_Y?.() };
        return { pid, defDes, defBom, pins };
      };

      const R1 = await place(r0, 260, 500, "R1", true);
      const R2 = await place(r0, 260, 420, "R2", true);
      const NT_EMB = embedDev ? await place(embedDev, 440, 500, "NT1", undefined) : null;
      const NT_SYN = syncDev  ? await place(syncDev,  440, 420, "NT2", undefined) : null;

      const w = (x1,y1,x2,y2,n) => eda.sch_PrimitiveWire.create([[x1,y1,x2,y2]], n);
      await w(R1.pins["1"].x, R1.pins["1"].y, R1.pins["1"].x - 30, R1.pins["1"].y, "NET_W1");
      await w(R1.pins["2"].x, R1.pins["2"].y, R1.pins["2"].x + 30, R1.pins["2"].y, "GND");
      await w(R2.pins["1"].x, R2.pins["1"].y, R2.pins["1"].x - 30, R2.pins["1"].y, "NET_T1");
      await w(R2.pins["2"].x, R2.pins["2"].y, R2.pins["2"].x + 30, R2.pins["2"].y, "GND");
      if (NT_EMB?.pins["1"] && NT_EMB?.pins["2"]) {
        await w(NT_EMB.pins["1"].x, NT_EMB.pins["1"].y, NT_EMB.pins["1"].x - 30, NT_EMB.pins["1"].y, "NET_W1");
        await w(NT_EMB.pins["2"].x, NT_EMB.pins["2"].y, NT_EMB.pins["2"].x + 30, NT_EMB.pins["2"].y, "NET_T1");
      }
      if (NT_SYN?.pins["1"] && NT_SYN?.pins["2"]) {
        await w(NT_SYN.pins["1"].x, NT_SYN.pins["1"].y, NT_SYN.pins["1"].x - 30, NT_SYN.pins["1"].y, "NET_W1");
        await w(NT_SYN.pins["2"].x, NT_SYN.pins["2"].y, NT_SYN.pins["2"].x + 30, NT_SYN.pins["2"].y, "NET_T1");
      }
      await eda.sch_Document.save();
      await sleep(1500);

      const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
      await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
      await sleep(1800);
      await eda.pcb_Document.importChanges(undefined, true);
      await sleep(2500);

      const outline = eda.pcb_MathPolygon.createPolygon([1000, 1000, "L", 2200, 1000, 2200, 1800, 1000, 1800, 1000, 1000]);
      await eda.pcb_PrimitivePolyline.create("", 11, outline, 10, false);

      const layout = {
        R1:  { layer: 1, x: 1200, y: 1550, rotation: 0 },
        NT1: { layer: 1, x: 1550, y: 1550, rotation: 0 },
        R2:  { layer: 1, x: 1900, y: 1550, rotation: 0 },
        NT2: { layer: 1, x: 1550, y: 1250, rotation: 0 },
      };
      for (const c of (await eda.pcb_PrimitiveComponent.getAll()) || []) {
        const ref = c.getState_Designator();
        if (layout[ref]) await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(), layout[ref]);
      }
      await eda.pcb_Document.save();
      await sleep(1000);

      // Inspect raw .epcb lines for NT1 (embedded FILL) BEFORE any patch!
      const rawBefore = String(await eda.sys_FileManager.getDocumentSource() || "");
      const compLines = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"COMPONENT"'));
      const fillLinesBefore = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"FILL"'));
      const padLinesBefore = rawBefore.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"PAD"'));

      const drcBeforePatch = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

      // Now test: can we patch NT1's EMBEDDED footprint FILL in .epcb to isBridgingCopper=true & networkList=["NET_W1","NET_T1"]?!
      let patchedEmbedCount = 0;
      const patchedSrc = rawBefore.split(/\\r?\\n/).map(line => {
        if (line.startsWith('{"type":"FILL"')) {
          const parts = line.split("||");
          if (parts.length === 2) {
            const body = JSON.parse(parts[1].replace(/\\|$/, ""));
            if (body.layerId === 1) {
              body.isBridgingCopper = true;
              body.networkList = ["NET_W1", "NET_T1"];
              body.netName = "";
              body.preNet = "";
              patchedEmbedCount++;
              return parts[0] + "||" + JSON.stringify(body) + "|";
            }
          }
        }
        return line;
      }).join(NL);

      let drcAfterEmbedPatch = null;
      let fillLinesAfterMove = null;
      if (patchedEmbedCount > 0) {
        await eda.sys_FileManager.setDocumentSource(patchedSrc);
        await sleep(2000);
        await eda.pcb_Document.save();
        await sleep(1000);
        drcAfterEmbedPatch = summarizeDrc(await eda.pcb_Drc.check(true, false, true));

        // BONUS TEST: Move NT1 by +100 mil and rotate to 90°! Does the embedded bridge copper MOVE & ROTATE WITH NT1?!
        const comps = await eda.pcb_PrimitiveComponent.getAll();
        const nt1 = comps.find(c => c.getState_Designator() === "NT1");
        if (nt1) {
          await eda.pcb_PrimitiveComponent.modify(nt1.getState_PrimitiveId(), { x: 1650, y: 1550, rotation: 90 });
          await eda.pcb_Document.save();
          await sleep(1000);
          const rawAfterMove = String(await eda.sys_FileManager.getDocumentSource() || "");
          fillLinesAfterMove = rawAfterMove.split(/\\r?\\n/).filter(l => l.startsWith('{"type":"FILL"'));
          const drcAfterMove = summarizeDrc(await eda.pcb_Drc.check(true, false, true));
          pcbTest = {
            NT_EMB, NT_SYN,
            compLinesCount: compLines.length,
            fillLinesBefore,
            drcBeforePatch,
            patchedEmbedCount,
            drcAfterEmbedPatch,
            fillLinesAfterMove,
            drcAfterMove,
          };
        }
      } else {
        pcbTest = { NT_EMB, NT_SYN, fillLinesBefore, padLinesCount: padLinesBefore.length, drcBeforePatch, patchedEmbedCount };
      }
    }

    return {
      libs,
      foundAllCount: Array.isArray(foundAll) ? foundAll.length : foundAll,
      embedDev: embedDev ? { name: embedDev.name, uuid: embedDev.uuid, lib: embedDev.libraryUuid } : null,
      syncDev: syncDev ? { name: syncDev.name, uuid: syncDev.uuid, lib: syncDev.libraryUuid } : null,
      pcbTest,
    };
    `,
    {},
    75000
  );

  fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
  console.log("[S0-5] Saved:", OUT_JSON);
  console.log("libs:", JSON.stringify(res.libs));
  console.log("embedDev:", res.embedDev, "syncDev:", res.syncDev);
  if (res.pcbTest) {
    console.log("fillLinesBefore:", res.pcbTest.fillLinesBefore);
    console.log("drcBeforePatch:", res.pcbTest.drcBeforePatch);
    console.log("patchedEmbedCount:", res.pcbTest.patchedEmbedCount);
    console.log("drcAfterEmbedPatch:", res.pcbTest.drcAfterEmbedPatch);
    console.log("fillLinesAfterMove:", res.pcbTest.fillLinesAfterMove);
    console.log("drcAfterMove:", res.pcbTest.drcAfterMove);
  }
} finally {
  mcpCall("session.close", { session, destroy: true });
  console.log("[S0-5] Closed isolated CLI session.");
}
