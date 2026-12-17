#!/usr/bin/env node
/**
 * Zero-dependency MCP stdio-to-HTTP bridge for build123d (WSL2 Docker) over SSH reverse tunnel.
 *
 * Mirrors agent/easyeda/ubuntu/easyeda_mcp_stdio.mjs:
 * - Reads Bearer token dynamically from BUILD123D_MCP_TOKEN / MCP_TOKEN or ~/.config/build123d-bridge/token.
 * - If the Windows bridge is offline when Antigravity starts, serves fallback initialize & tools/list
 *   so no MCP reload is required once start_build123d_bridge.bat is launched on Windows.
 * - Forwards live JSON-RPC calls to http://127.0.0.1:3031/mcp as soon as the tunnel is up.
 */

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import readline from "node:readline";

const MCP_URL = process.env.BUILD123D_MCP_URL || "http://127.0.0.1:3031/mcp";
const TOKEN_FILE =
  process.env.BUILD123D_MCP_TOKEN_FILE ||
  path.join(os.homedir(), ".config", "build123d-bridge", "token");
const CALL_TIMEOUT_MS = Number(process.env.BUILD123D_MCP_TIMEOUT_MS || 210000);
const PROBE_TIMEOUT_MS = Number(process.env.BUILD123D_MCP_PROBE_TIMEOUT_MS || 2000);

const FALLBACK_TOOLS = [
  {
    name: "build123d_health",
    description:
      "Check build123d MCP server health, version, available input STEP files, and job count.",
    inputSchema: {
      type: "object",
      properties: {},
      additionalProperties: false,
    },
  },
  {
    name: "build123d_run",
    description:
      "Execute a build123d Python script in an isolated WSL2 Docker subprocess. Assign output geometry to 'result'. Exports STEP/STL/3MF/GLB, computes bounding box & volume, renders a 4-view PNG preview, and returns a local browser viewer URL.",
    inputSchema: {
      type: "object",
      properties: {
        code: {
          type: "string",
          description: "Complete Python script using build123d. Must assign output geometry to 'result'.",
        },
        job_name: {
          type: "string",
          description: "Optional short alphanumeric label for the job (e.g. 'enclosure_v1').",
        },
        timeout_sec: {
          type: "integer",
          description: "Optional execution timeout in seconds (default 60, max 180).",
        },
        return_image: {
          type: "boolean",
          description: "Include the 4-view PNG preview directly as MCP image content (default true).",
        },
      },
      required: ["code"],
      additionalProperties: false,
    },
  },
  {
    name: "build123d_list_jobs",
    description:
      "List recent build123d jobs with status, dimensions, exported files, and viewer URLs.",
    inputSchema: {
      type: "object",
      properties: {
        limit: {
          type: "integer",
          description: "Maximum number of recent jobs to return (default 15, max 50).",
        },
      },
      additionalProperties: false,
    },
  },
  {
    name: "build123d_get_file",
    description:
      "Fetch a generated artifact file from a job (model.step, model.stl, model.3mf, model.glb, preview_4view.png, meta.json, script.py).",
    inputSchema: {
      type: "object",
      properties: {
        job_id: { type: "string", description: "Job ID returned by build123d_run or build123d_list_jobs." },
        filename: {
          type: "string",
          enum: ["meta.json", "model.3mf", "model.glb", "model.step", "model.stl", "preview_4view.png", "script.py"],
          description: "Artifact filename to retrieve.",
        },
        encoding: {
          type: "string",
          enum: ["base64", "text", "image"],
          description: "Return format (default 'base64').",
        },
      },
      required: ["job_id", "filename"],
      additionalProperties: false,
    },
  },
  {
    name: "build123d_upload_step",
    description:
      "Upload an external STEP file (e.g. PCB STEP exported from EasyEDA Pro) into INPUT_DIR for import_step(INPUT_DIR / filename).",
    inputSchema: {
      type: "object",
      properties: {
        filename: { type: "string", description: "Safe filename ending in .step or .stp." },
        content_base64: { type: "string", description: "Base64-encoded STEP file contents." },
      },
      required: ["filename", "content_base64"],
      additionalProperties: false,
    },
  },
];

function readToken() {
  const envTok = process.env.BUILD123D_MCP_TOKEN || process.env.MCP_TOKEN;
  if (envTok && envTok.trim()) return envTok.trim();
  try {
    if (fs.existsSync(TOKEN_FILE)) {
      return fs.readFileSync(TOKEN_FILE, "utf8").trim();
    }
  } catch {
    // Reported on upstream call
  }
  return "";
}

process.stdout.on("error", (err) => {
  if (err && err.code === "EPIPE") process.exit(0);
});

function send(obj) {
  process.stdout.write(JSON.stringify(obj) + "\n");
}

async function forwardHttp(msg, timeoutMs) {
  const token = readToken();
  if (!token) {
    return {
      ok: false,
      reason: `Bearer token not found. Set BUILD123D_MCP_TOKEN or create ${TOKEN_FILE}.`,
    };
  }

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(MCP_URL, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
        Accept: "application/json, text/event-stream",
      },
      body: JSON.stringify(msg),
      signal: controller.signal,
    });

    const text = await res.text();
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        reason: `build123d MCP HTTP ${res.status}: ${text.slice(0, 400)}`,
      };
    }

    let payload = text.trim();
    if (payload.startsWith("event:") || payload.startsWith("data:")) {
      const dataLines = payload
        .split(/\r?\n/)
        .filter((l) => l.startsWith("data:"))
        .map((l) => l.slice(5).trim());
      if (dataLines.length > 0) payload = dataLines[dataLines.length - 1];
    }

    const parsed = JSON.parse(payload);
    return { ok: true, data: parsed };
  } catch (err) {
    const detail =
      err?.name === "AbortError"
        ? `timeout (${timeoutMs}ms)`
        : String(err?.cause?.code || err?.message || err);
    return {
      ok: false,
      reason: `Cannot reach build123d bridge at ${MCP_URL} (${detail}). Start start_build123d_bridge.bat on Windows and retry.`,
    };
  } finally {
    clearTimeout(timer);
  }
}

async function handleMessage(msg) {
  if (msg.id === undefined || msg.id === null) {
    return;
  }

  const { id, method } = msg;

  if (method === "ping") {
    send({ jsonrpc: "2.0", id, result: {} });
    return;
  }

  if (method === "initialize") {
    const up = await forwardHttp(msg, PROBE_TIMEOUT_MS);
    if (up.ok && up.data) {
      send({ ...up.data, id });
      return;
    }
    send({
      jsonrpc: "2.0",
      id,
      result: {
        protocolVersion: msg.params?.protocolVersion || "2025-03-26",
        capabilities: { tools: {} },
        serverInfo: {
          name: "build123d-mcp (bridge standby)",
          version: "0.1.0",
        },
      },
    });
    return;
  }

  if (method === "tools/list") {
    const up = await forwardHttp(msg, PROBE_TIMEOUT_MS);
    if (up.ok && up.data) {
      send({ ...up.data, id });
      return;
    }
    send({
      jsonrpc: "2.0",
      id,
      result: { tools: FALLBACK_TOOLS },
    });
    return;
  }

  if (method === "tools/call") {
    const up = await forwardHttp(msg, CALL_TIMEOUT_MS);
    if (up.ok && up.data) {
      send({ ...up.data, id });
      return;
    }
    send({
      jsonrpc: "2.0",
      id,
      result: {
        isError: true,
        content: [{ type: "text", text: up.reason || "Unknown bridge error" }],
      },
    });
    return;
  }

  const up = await forwardHttp(msg, PROBE_TIMEOUT_MS);
  if (up.ok && up.data) {
    send({ ...up.data, id });
    return;
  }
  send({
    jsonrpc: "2.0",
    id,
    error: { code: -32601, message: up.reason || `Method not available: ${method}` },
  });
}

const rl = readline.createInterface({
  input: process.stdin,
  crlfDelay: Infinity,
});

rl.on("line", (line) => {
  const trimmed = line.trim();
  if (!trimmed) return;
  let msg;
  try {
    msg = JSON.parse(trimmed);
  } catch (err) {
    send({
      jsonrpc: "2.0",
      id: null,
      error: { code: -32700, message: `Parse error: ${err.message}` },
    });
    return;
  }
  handleMessage(msg).catch((err) => {
    if (msg && msg.id !== undefined && msg.id !== null) {
      send({
        jsonrpc: "2.0",
        id: msg.id,
        error: { code: -32603, message: `Internal proxy error: ${err?.message || err}` },
      });
    }
  });
});
