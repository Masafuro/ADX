#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

Thin Ubuntu/Host CLI client for VERSO-2 Field Bridge (verso2_bridge.py).
Uses Python 3 stdlib only (no external packages required).

Examples:
  python3 verso2_remote.py --url http://192.168.68.32:8766 status
  python3 verso2_remote.py --url http://192.168.68.32:8766 flash ../build_rev1/verso2_fw.uf2
  python3 verso2_remote.py --url http://192.168.68.32:8766 cmd "DIAG"
  python3 verso2_remote.py --url http://192.168.68.32:8766 cmd "RAW"
  python3 verso2_remote.py --url http://192.168.68.32:8766 stream --ms 1500
"""

import argparse
import base64
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


def call_bridge(
    base_url: str,
    token: str,
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]] = None,
    timeout_s: float = 25.0,
) -> Dict[str, Any]:
    url = base_url.rstrip("/") + path
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout_s) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            return json.loads(body)
        except Exception:
            return {"ok": False, "status": e.code, "error": body}


def main() -> int:
    parser = argparse.ArgumentParser(description="Remote CLI for VERSO-2 Field Bridge")
    parser.add_argument("--url", default=os.environ.get("VERSO2_BRIDGE_URL", "http://192.168.68.32:8766"))
    parser.add_argument("--token", default=os.environ.get("VERSO2_BRIDGE_TOKEN", "adx-dev-token"))

    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("health")
    sub.add_parser("status")

    p_cmd = sub.add_parser("cmd")
    p_cmd.add_argument("command", help="ASCII command, e.g. 'ID?', 'DIAG', 'RAW', 'BEEP 200'")
    p_cmd.add_argument("--timeout", type=float, default=2.5)

    p_str = sub.add_parser("stream")
    p_str.add_argument("--ms", type=int, default=1200)
    p_str.add_argument("--max", type=int, default=30)
    p_str.add_argument("--send", default=None)

    p_bs = sub.add_parser("bootsel")
    p_bs.add_argument("--timeout", type=float, default=8.0)

    p_fl = sub.add_parser("flash")
    p_fl.add_argument("uf2_path", help="Path to .uf2 firmware image")
    p_fl.add_argument("--no-wait", action="store_true")
    p_fl.add_argument("--timeout", type=float, default=18.0)

    args = parser.parse_args()

    if args.action == "health":
        res = call_bridge(args.url, args.token, "GET", "/v1/health")
    elif args.action == "status":
        res = call_bridge(args.url, args.token, "GET", "/v1/status")
    elif args.action == "cmd":
        res = call_bridge(args.url, args.token, "POST", "/v1/command", {"cmd": args.command, "timeout_s": args.timeout})
    elif args.action == "stream":
        res = call_bridge(args.url, args.token, "POST", "/v1/read_lines", {
            "duration_ms": args.ms,
            "max_lines": args.max,
            "send_cmd": args.send,
        })
    elif args.action == "bootsel":
        res = call_bridge(args.url, args.token, "POST", "/v1/bootsel", {"timeout_s": args.timeout})
    elif args.action == "flash":
        p = pathlib.Path(args.uf2_path)
        if not p.is_file():
            print(f"ERROR: file not found: {p}", file=sys.stderr)
            return 2
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        res = call_bridge(args.url, args.token, "POST", "/v1/flash_uf2", {
            "filename": p.name,
            "uf2_b64": b64,
            "wait_cdc": not args.no_wait,
            "timeout_s": args.timeout,
        }, timeout_s=args.timeout + 15.0)
    else:
        return 2

    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
