#!/usr/bin/env python3
"""build123d MCP Server (Streamable/Stateless JSON-RPC 2.0 over HTTP + Local 3D Viewer).

Security model:
- Intended to run inside an unprivileged WSL2 Docker container bound to 127.0.0.1:3031.
- POST /mcp requires Bearer token authentication (MCP_TOKEN env var).
- All user/agent build123d scripts run in isolated subprocesses with hard timeouts.
- Job IDs and filenames are strictly validated against path traversal.
- Static viewer (/viewer/) and artifact download (/artifacts/...) are served on localhost
  so the user can inspect generated GLB/STL models in a local browser (RTX 4090 WebGL).
"""

from __future__ import annotations

import base64
import datetime as dt
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Route

import build123d as b3d

SERVER_NAME = "build123d-mcp"
SERVER_VERSION = "0.1.0"
PROTOCOL_VERSION = "2025-03-26"

WORK_DIR = Path(os.environ.get("BUILD123D_WORK_DIR", "/work")).resolve()
JOBS_DIR = WORK_DIR / "jobs"
INPUTS_DIR = WORK_DIR / "inputs"
VIEWER_DIR = Path(__file__).resolve().parent / "viewer"
RUNNER_PATH = Path(__file__).resolve().parent / "runner.py"

MCP_TOKEN = os.environ.get("MCP_TOKEN", "").strip()
DEFAULT_TIMEOUT_SEC = int(os.environ.get("BUILD123D_TIMEOUT_SEC", "60"))
MAX_TIMEOUT_SEC = int(os.environ.get("BUILD123D_MAX_TIMEOUT_SEC", "180"))
MAX_JOBS_KEEP = int(os.environ.get("BUILD123D_MAX_JOBS", "50"))
VIEWER_BASE_URL = os.environ.get("BUILD123D_VIEWER_BASE_URL", "http://localhost:3031")

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
ALLOWED_ARTIFACT_FILES = {
    "model.step",
    "model.stl",
    "model.3mf",
    "model.glb",
    "preview_4view.png",
    "meta.json",
    "script.py",
}

JOBS_DIR.mkdir(parents=True, exist_ok=True)
INPUTS_DIR.mkdir(parents=True, exist_ok=True)


TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "name": "build123d_health",
        "description": "Check build123d MCP server health, version, available input STEP files, and job count.",
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "build123d_run",
        "description": (
            "Execute a build123d Python script in an isolated subprocess. "
            "Assign the final Part/Compound/Solid to a variable named 'result' (or 'part'/'assembly'/'model'/'shape'). "
            "Uploaded external STEP files are available under Path variable INPUT_DIR (e.g. import_step(INPUT_DIR / 'board.step')). "
            "Exports STEP/STL/3MF/GLB, computes bounding box & volume, renders a 4-view PNG preview, and returns a local browser viewer URL."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "Complete Python script using build123d. Must assign output geometry to 'result'.",
                },
                "job_name": {
                    "type": "string",
                    "description": "Optional short alphanumeric label for the job (e.g. 'enclosure_v1').",
                },
                "timeout_sec": {
                    "type": "integer",
                    "description": f"Optional execution timeout in seconds (default {DEFAULT_TIMEOUT_SEC}, max {MAX_TIMEOUT_SEC}).",
                },
                "return_image": {
                    "type": "boolean",
                    "description": "Include the 4-view PNG preview directly as MCP image content (default true).",
                },
            },
            "required": ["code"],
            "additionalProperties": False,
        },
    },
    {
        "name": "build123d_list_jobs",
        "description": "List recent build123d jobs with status, dimensions, exported files, and viewer URLs.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of recent jobs to return (default 15, max 50).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "build123d_get_file",
        "description": (
            "Fetch a generated artifact file from a job (model.step, model.stl, model.3mf, model.glb, preview_4view.png, meta.json, script.py). "
            "Returns base64-encoded content (or UTF-8 text for .step/.json/.py when encoding='text')."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "job_id": {
                    "type": "string",
                    "description": "Job ID returned by build123d_run or build123d_list_jobs.",
                },
                "filename": {
                    "type": "string",
                    "enum": sorted(ALLOWED_ARTIFACT_FILES),
                    "description": "Artifact filename to retrieve.",
                },
                "encoding": {
                    "type": "string",
                    "enum": ["base64", "text", "image"],
                    "description": "Return format. Default 'base64' (use 'image' for preview_4view.png to view directly, 'text' for small text files).",
                },
            },
            "required": ["job_id", "filename"],
            "additionalProperties": False,
        },
    },
    {
        "name": "build123d_upload_step",
        "description": (
            "Upload an external STEP file (e.g. a PCB STEP exported from EasyEDA Pro) into INPUT_DIR "
            "so subsequent build123d_run scripts can call import_step(INPUT_DIR / filename)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "Safe filename ending in .step or .stp (e.g. 'adx_pcb_v3.step').",
                },
                "content_base64": {
                    "type": "string",
                    "description": "Base64-encoded STEP file contents.",
                },
            },
            "required": ["filename", "content_base64"],
            "additionalProperties": False,
        },
    },
]


def _check_auth(request: Request) -> bool:
    if not MCP_TOKEN:
        # Fail closed if token is unset
        return False
    auth = request.headers.get("authorization", "")
    if not auth.startswith("Bearer "):
        return False
    provided = auth[7:].strip()
    return hmac.compare_digest(provided, MCP_TOKEN)


def _sanitize_label(label: str | None) -> str:
    if not label:
        return ""
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", label.strip())[:32].strip("_")
    return cleaned


def _resolve_job_dir(job_id: str) -> Path:
    if not job_id or not SAFE_ID_RE.match(job_id) or ".." in job_id:
        raise ValueError("Invalid job_id")
    path = (JOBS_DIR / job_id).resolve()
    if path.parent != JOBS_DIR:
        raise ValueError("Invalid job_id path")
    return path


def _prune_old_jobs() -> None:
    try:
        entries = sorted(
            [p for p in JOBS_DIR.iterdir() if p.is_dir()],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        for old in entries[MAX_JOBS_KEEP:]:
            shutil.rmtree(old, ignore_errors=True)
    except Exception:
        pass


def _list_input_files() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    if INPUTS_DIR.exists():
        for p in sorted(INPUTS_DIR.iterdir()):
            if p.is_file():
                items.append({"name": p.name, "size_bytes": p.stat().st_size})
    return items


def _read_job_summary(job_dir: Path) -> dict[str, Any]:
    meta_path = job_dir / "meta.json"
    summary: dict[str, Any] = {
        "job_id": job_dir.name,
        "viewer_url": f"{VIEWER_BASE_URL}/viewer/?job={job_dir.name}",
    }
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            summary.update(
                {
                    "ok": meta.get("ok"),
                    "elapsed_sec": meta.get("elapsed_sec"),
                    "metrics": meta.get("metrics"),
                    "exported_files": meta.get("exported_files", []),
                    "error": meta.get("error"),
                }
            )
        except Exception as e:
            summary["meta_error"] = str(e)
    return summary


def _tool_health(_args: dict[str, Any]) -> dict[str, Any]:
    jobs = [p for p in JOBS_DIR.iterdir() if p.is_dir()] if JOBS_DIR.exists() else []
    payload = {
        "ok": True,
        "server": SERVER_NAME,
        "version": SERVER_VERSION,
        "python_version": sys.version.split()[0],
        "build123d_version": getattr(b3d, "__version__", "unknown"),
        "job_count": len(jobs),
        "input_files": _list_input_files(),
        "viewer_url": f"{VIEWER_BASE_URL}/viewer/",
    }
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}]}


def _tool_run(args: dict[str, Any]) -> dict[str, Any]:
    code = args.get("code")
    if not isinstance(code, str) or not code.strip():
        return {"isError": True, "content": [{"type": "text", "text": "Parameter 'code' must be a non-empty string."}]}

    timeout_sec = args.get("timeout_sec", DEFAULT_TIMEOUT_SEC)
    try:
        timeout_sec = max(5, min(int(timeout_sec), MAX_TIMEOUT_SEC))
    except Exception:
        timeout_sec = DEFAULT_TIMEOUT_SEC

    return_image = args.get("return_image", True)
    if not isinstance(return_image, bool):
        return_image = True

    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d_%H%M%S")
    label = _sanitize_label(args.get("job_name"))
    short_uid = uuid.uuid4().hex[:6]
    job_id = f"{ts}_{label}_{short_uid}" if label else f"{ts}_{short_uid}"

    job_dir = _resolve_job_dir(job_id)
    job_dir.mkdir(parents=True, exist_ok=False)
    script_path = job_dir / "script.py"
    script_path.write_text(code, encoding="utf-8")

    # Minimal clean environment for subprocess (explicitly exclude MCP_TOKEN)
    child_env = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": "/tmp",
        "MPLBACKEND": "Agg",
        "MPLCONFIGDIR": "/tmp/matplotlib",
        "PYTHONUNBUFFERED": "1",
        "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
    }

    timed_out = False
    proc_stderr = ""
    try:
        proc = subprocess.run(
            [sys.executable, "-I", str(RUNNER_PATH), str(script_path), str(job_dir), str(INPUTS_DIR)],
            cwd=str(job_dir),
            env=child_env,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
        proc_stderr = (proc.stderr or "")[:4000]
    except subprocess.TimeoutExpired:
        timed_out = True

    _prune_old_jobs()

    meta_path = job_dir / "meta.json"
    if timed_out:
        err_meta = {
            "ok": False,
            "job_id": job_id,
            "error": f"Execution timed out after {timeout_sec}s.",
            "viewer_url": f"{VIEWER_BASE_URL}/viewer/?job={job_id}",
        }
        meta_path.write_text(json.dumps(err_meta, ensure_ascii=False, indent=2), encoding="utf-8")
        return {
            "isError": True,
            "content": [{"type": "text", "text": json.dumps(err_meta, ensure_ascii=False, indent=2)}],
        }

    if not meta_path.exists():
        err_payload = {
            "ok": False,
            "job_id": job_id,
            "error": "Runner exited without producing meta.json.",
            "stderr": proc_stderr,
        }
        return {
            "isError": True,
            "content": [{"type": "text", "text": json.dumps(err_payload, ensure_ascii=False, indent=2)}],
        }

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta["viewer_url"] = f"{VIEWER_BASE_URL}/viewer/?job={job_id}"
    if proc_stderr:
        meta["runner_stderr"] = proc_stderr

    contents: list[dict[str, Any]] = [
        {"type": "text", "text": json.dumps(meta, ensure_ascii=False, indent=2)}
    ]

    png_path = job_dir / "preview_4view.png"
    if meta.get("ok") and return_image and png_path.exists():
        b64 = base64.b64encode(png_path.read_bytes()).decode("ascii")
        contents.append({"type": "image", "data": b64, "mimeType": "image/png"})

    return {
        "isError": not bool(meta.get("ok")),
        "content": contents,
    }


def _tool_list_jobs(args: dict[str, Any]) -> dict[str, Any]:
    limit = args.get("limit", 15)
    try:
        limit = max(1, min(int(limit), MAX_JOBS_KEEP))
    except Exception:
        limit = 15

    dirs = sorted(
        [p for p in JOBS_DIR.iterdir() if p.is_dir()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:limit]
    jobs = [_read_job_summary(d) for d in dirs]
    return {
        "content": [
            {
                "type": "text",
                "text": json.dumps(
                    {
                        "count": len(jobs),
                        "viewer_url": f"{VIEWER_BASE_URL}/viewer/",
                        "jobs": jobs,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
            }
        ]
    }


def _tool_get_file(args: dict[str, Any]) -> dict[str, Any]:
    job_id = str(args.get("job_id", ""))
    filename = str(args.get("filename", ""))
    encoding = str(args.get("encoding", "base64"))

    if filename not in ALLOWED_ARTIFACT_FILES:
        return {"isError": True, "content": [{"type": "text", "text": f"Unsupported filename: {filename}"}]}

    try:
        job_dir = _resolve_job_dir(job_id)
    except ValueError as e:
        return {"isError": True, "content": [{"type": "text", "text": str(e)}]}

    fpath = (job_dir / filename).resolve()
    if fpath.parent != job_dir or not fpath.exists():
        return {"isError": True, "content": [{"type": "text", "text": f"File not found: {job_id}/{filename}"}]}

    raw = fpath.read_bytes()
    if encoding == "image" and filename.endswith(".png"):
        return {
            "content": [
                {"type": "image", "data": base64.b64encode(raw).decode("ascii"), "mimeType": "image/png"}
            ]
        }

    if encoding == "text":
        if filename.endswith((".step", ".json", ".py")):
            return {"content": [{"type": "text", "text": raw.decode("utf-8", errors="replace")}]}
        return {"isError": True, "content": [{"type": "text", "text": f"encoding='text' is only supported for text files (.step/.json/.py), not {filename}"}]}

    payload = {
        "job_id": job_id,
        "filename": filename,
        "size_bytes": len(raw),
        "encoding": "base64",
        "content_base64": base64.b64encode(raw).decode("ascii"),
    }
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}


def _tool_upload_step(args: dict[str, Any]) -> dict[str, Any]:
    filename = str(args.get("filename", "")).strip()
    content_b64 = args.get("content_base64")
    if not filename or not SAFE_ID_RE.match(filename) or not filename.lower().endswith((".step", ".stp")):
        return {
            "isError": True,
            "content": [{"type": "text", "text": "filename must be alphanumeric/._- and end with .step or .stp"}],
        }
    if not isinstance(content_b64, str) or not content_b64.strip():
        return {"isError": True, "content": [{"type": "text", "text": "content_base64 is required"}]}

    try:
        data = base64.b64decode(content_b64, validate=True)
    except Exception as e:
        return {"isError": True, "content": [{"type": "text", "text": f"Invalid base64: {e}"}]}

    if len(data) > 50 * 1024 * 1024:
        return {"isError": True, "content": [{"type": "text", "text": "STEP file exceeds 50 MB limit"}]}

    dest = (INPUTS_DIR / filename).resolve()
    if dest.parent != INPUTS_DIR:
        return {"isError": True, "content": [{"type": "text", "text": "Invalid destination path"}]}

    dest.write_bytes(data)
    payload = {
        "ok": True,
        "filename": filename,
        "size_bytes": len(data),
        "usage_hint": f"import_step(INPUT_DIR / '{filename}')",
    }
    return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}]}


TOOL_DISPATCH = {
    "build123d_health": _tool_health,
    "build123d_run": _tool_run,
    "build123d_list_jobs": _tool_list_jobs,
    "build123d_get_file": _tool_get_file,
    "build123d_upload_step": _tool_upload_step,
}


def _jsonrpc_error(req_id: Any, code: int, message: str) -> JSONResponse:
    return JSONResponse({"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}})


async def mcp_endpoint(request: Request) -> Response:
    if not _check_auth(request):
        return JSONResponse(
            {"error": "Unauthorized. Provide Authorization: Bearer <MCP_TOKEN>."},
            status_code=401,
        )

    try:
        msg = await request.json()
    except Exception as e:
        return _jsonrpc_error(None, -32700, f"Parse error: {e}")

    if not isinstance(msg, dict):
        return _jsonrpc_error(None, -32600, "Invalid Request")

    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params") or {}

    # JSON-RPC notification (no id)
    if req_id is None:
        return Response(status_code=202)

    if method == "ping":
        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {}})

    if method == "initialize":
        req_ver = params.get("protocolVersion") or PROTOCOL_VERSION
        return JSONResponse(
            {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": req_ver,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                },
            }
        )

    if method == "tools/list":
        return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}})

    if method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments") or {}
        if tool_name not in TOOL_DISPATCH:
            return _jsonrpc_error(req_id, -32602, f"Unknown tool: {tool_name}")
        try:
            res = TOOL_DISPATCH[tool_name](tool_args)
            return JSONResponse({"jsonrpc": "2.0", "id": req_id, "result": res})
        except Exception as e:
            return JSONResponse(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "isError": True,
                        "content": [{"type": "text", "text": f"Internal tool error: {type(e).__name__}: {e}"}],
                    },
                }
            )

    return _jsonrpc_error(req_id, -32601, f"Method not found: {method}")


async def viewer_index(_request: Request) -> Response:
    idx = VIEWER_DIR / "index.html"
    if not idx.exists():
        return PlainTextResponse("Viewer not found", status_code=404)
    return HTMLResponse(idx.read_text(encoding="utf-8"))


async def api_jobs(_request: Request) -> Response:
    dirs = sorted(
        [p for p in JOBS_DIR.iterdir() if p.is_dir()],
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )[:MAX_JOBS_KEEP]
    return JSONResponse({"jobs": [_read_job_summary(d) for d in dirs]})


async def artifact_download(request: Request) -> Response:
    job_id = request.path_params.get("job_id", "")
    filename = request.path_params.get("filename", "")
    if filename not in ALLOWED_ARTIFACT_FILES:
        return PlainTextResponse("Not allowed", status_code=403)
    try:
        job_dir = _resolve_job_dir(job_id)
    except ValueError:
        return PlainTextResponse("Invalid job_id", status_code=400)
    fpath = (job_dir / filename).resolve()
    if fpath.parent != job_dir or not fpath.exists():
        return PlainTextResponse("Not found", status_code=404)
    return FileResponse(str(fpath), filename=f"{job_id}_{filename}" if filename.startswith("model.") else filename)


async def healthz(_request: Request) -> Response:
    return JSONResponse({"ok": True, "server": SERVER_NAME, "build123d": getattr(b3d, "__version__", "unknown")})


routes = [
    Route("/mcp", mcp_endpoint, methods=["POST"]),
    Route("/healthz", healthz, methods=["GET"]),
    Route("/", viewer_index, methods=["GET"]),
    Route("/viewer", viewer_index, methods=["GET"]),
    Route("/viewer/", viewer_index, methods=["GET"]),
    Route("/api/jobs", api_jobs, methods=["GET"]),
    Route("/artifacts/{job_id}/{filename}", artifact_download, methods=["GET"]),
]

app = Starlette(routes=routes)
