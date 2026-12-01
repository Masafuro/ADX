#!/usr/bin/env node
/**
 * Phase 0 Spike S0-5B (STRICTLY READ-ONLY):
 * Inspect the user's EasyEDA session (without modifying or closing it) to see:
 *  - Current project info & library list (personal / project / all)
 *  - Where ADX_RED_150_020_SYNC and ADX_RED_150_020_EMBED were imported
 *  - Exact libraryUuid, deviceUuid, symbolUuid, footprintUuid
 */
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const SPIKE_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname));
const REPO_ROOT = path.resolve(SPIKE_DIR, "../../../..");
const MCP_HELPER = path.join(REPO_ROOT, "agent/easyeda/ubuntu/mcp_call.mjs");
const OUT_JSON = path.join(SPIKE_DIR, "s0_5b_imported_readonly.json");

const USER_SESSION = "ca1bdd0d-2b3c-4f3e-bee9-4354c49a2bd8";

function mcpInvoke(session, jsBody, timeoutMs = 30000) {
  const tmpFile = path.join(SPIKE_DIR, `.tmp_s0_5b_${Date.now()}.js`);
  fs.writeFileSync(tmpFile, jsBody, "utf8");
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

const res = mcpInvoke(
  USER_SESSION,
  `
  const curProj = await eda.dmt_Project.getCurrentProjectInfo().catch(e => "ERR:" + e?.message);
  const allProjs = await eda.dmt_Project.getAllProjectsUuid?.().catch(e => "ERR:" + e?.message);
  const libs = {
    system: await eda.lib_LibrariesList.getSystemLibraryUuid().catch(e => "ERR:"+e?.message),
    personal: await eda.lib_LibrariesList.getPersonalLibraryUuid().catch(e => "ERR:"+e?.message),
    project: await eda.lib_LibrariesList.getProjectLibraryUuid().catch(e => "ERR:"+e?.message),
    favorite: await eda.lib_LibrariesList.getFavoriteLibraryUuid().catch(e => "ERR:"+e?.message),
    all: await eda.lib_LibrariesList.getAllLibrariesList().catch(e => "ERR:"+e?.message),
  };

  const searches = {};
  searches.undefined_ADX = await eda.lib_Device.search("ADX_RED", undefined, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
  if (typeof libs.personal === "string" && libs.personal) {
    searches.personal_ADX = await eda.lib_Device.search("ADX_RED", libs.personal, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
    searches.personal_all = await eda.lib_Device.search("", libs.personal, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
  }
  if (typeof libs.project === "string" && libs.project) {
    searches.project_ADX = await eda.lib_Device.search("ADX_RED", libs.project, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
    searches.project_all = await eda.lib_Device.search("", libs.project, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
  }
  if (Array.isArray(libs.all)) {
    for (const l of libs.all) {
      const lu = l.uuid || l.libraryUuid || l.id;
      if (lu) {
        searches["lib_" + (l.name || lu)] = await eda.lib_Device.search("ADX", lu, undefined, undefined, 20).catch(e => "ERR:"+JSON.stringify(e));
      }
    }
  }

  // Also check if symbol / footprint search finds them!
  const fpSearch = await eda.lib_Footprint.search("ADX_FP", libs.personal || undefined, undefined, 10).catch(e => "ERR:"+JSON.stringify(e));
  const symSearch = await eda.lib_Symbol.search("ADX_SYM", libs.personal || undefined, undefined, 10).catch(e => "ERR:"+JSON.stringify(e));

  return { curProj, allProjsCount: Array.isArray(allProjs) ? allProjs.length : allProjs, libs, searches, fpSearch, symSearch };
  `
);

fs.writeFileSync(OUT_JSON, JSON.stringify(res, null, 2) + "\n", "utf8");
console.log(JSON.stringify(res, null, 2));
