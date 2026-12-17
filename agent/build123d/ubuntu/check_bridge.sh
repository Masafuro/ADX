#!/usr/bin/env bash
# Ubuntu-side step-by-step diagnostic script for build123d HTTP MCP over SSH reverse tunnel.
# Usage:
#   ./check_bridge.sh [port] [path]
#   MCP_TOKEN="<your-token>" ./check_bridge.sh 3031

set -u

PORT="${1:-3031}"
ENDPOINT_PATH="${2:-/mcp}"
BASE_URL="http://127.0.0.1:${PORT}"

if [ -z "${MCP_TOKEN:-}" ] && [ -r "${HOME}/.config/build123d-bridge/token" ]; then
  MCP_TOKEN="$(tr -d '\r\n' < "${HOME}/.config/build123d-bridge/token")"
fi

S_PORT="FAIL"
S_UNAUTH="SKIP"
S_INIT="SKIP"
S_TOOLS="SKIP"

TMP_DIR="$(mktemp -d /tmp/build123d_bridge_check.XXXXXX)"
trap 'rm -rf "${TMP_DIR}"' EXIT

echo "================================================================="
echo " build123d Bridge Diagnostic (Ubuntu / LXD side)"
echo " Target: ${BASE_URL}${ENDPOINT_PATH}"
echo "================================================================="

echo ""
echo "[1/4] Checking if SSH reverse tunnel is listening on 127.0.0.1:${PORT} ..."
if command -v ss >/dev/null 2>&1; then
  SS_OUT="$(ss -tlnH "sport = :${PORT}" 2>/dev/null || true)"
  echo "      ss -tln: ${SS_OUT:-'(no listener)'}"
fi

if (echo >/dev/tcp/127.0.0.1/"${PORT}") 2>/dev/null; then
  echo "      [OK] TCP connection to 127.0.0.1:${PORT} succeeded."
  S_PORT="PASS"
else
  echo "      [FAIL] Cannot connect to 127.0.0.1:${PORT}."
  echo "      Hint: Launch start_build123d_bridge.bat on Windows and check [5/5]."
  exit 1
fi

INIT_PAYLOAD='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"adx-b3d-check","version":"0.1.0"}}}'

echo ""
echo "[2/4] Sending POST ${ENDPOINT_PATH} WITHOUT Bearer token (expecting 401)..."
UNAUTH_CODE="$(curl -sS --max-time 5 \
  -o "${TMP_DIR}/unauth.body" \
  -w "%{http_code}" \
  -X POST "${BASE_URL}${ENDPOINT_PATH}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d "${INIT_PAYLOAD}" 2>"${TMP_DIR}/unauth.err" || true)"
echo "      HTTP status: ${UNAUTH_CODE}"
if [ "${UNAUTH_CODE}" = "401" ] || [ "${UNAUTH_CODE}" = "403" ]; then
  echo "      [OK] Unauthenticated request properly rejected (${UNAUTH_CODE})."
  S_UNAUTH="PASS"
else
  echo "      [FAIL] Expected 401/403, got ${UNAUTH_CODE}."
  S_UNAUTH="FAIL(${UNAUTH_CODE})"
fi

echo ""
if [ -z "${MCP_TOKEN:-}" ]; then
  echo "[3/4] SKIP: MCP_TOKEN not set and ~/.config/build123d-bridge/token not found."
else
  echo "[3/4] Sending authenticated MCP 'initialize'..."
  HTTP_CODE="$(curl -sS --max-time 8 \
    -o "${TMP_DIR}/init.body" \
    -w "%{http_code}" \
    -X POST "${BASE_URL}${ENDPOINT_PATH}" \
    -H "Authorization: Bearer ${MCP_TOKEN}" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d "${INIT_PAYLOAD}" 2>"${TMP_DIR}/init.err" || true)"
  echo "      HTTP status: ${HTTP_CODE}"
  echo "      body: $(head -c 300 "${TMP_DIR}/init.body" 2>/dev/null || true)"
  if [ "${HTTP_CODE}" = "200" ]; then
    echo "      [OK] MCP initialize succeeded."
    S_INIT="PASS"
  else
    echo "      [FAIL] MCP initialize failed (HTTP ${HTTP_CODE})."
    S_INIT="FAIL(${HTTP_CODE})"
  fi
fi

echo ""
if [ "${S_INIT}" = "PASS" ]; then
  echo "[4/4] Sending authenticated MCP 'tools/list'..."
  TOOLS_PAYLOAD='{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}'
  TOOLS_CODE="$(curl -sS --max-time 8 \
    -o "${TMP_DIR}/tools.body" \
    -w "%{http_code}" \
    -X POST "${BASE_URL}${ENDPOINT_PATH}" \
    -H "Authorization: Bearer ${MCP_TOKEN}" \
    -H "Content-Type: application/json" \
    -H "Accept: application/json" \
    -d "${TOOLS_PAYLOAD}" 2>"${TMP_DIR}/tools.err" || true)"
  echo "      HTTP status: ${TOOLS_CODE}"
  if [ "${TOOLS_CODE}" = "200" ]; then
    S_TOOLS="PASS"
    python3 - "${TMP_DIR}/tools.body" <<'PY' || true
import json, sys
obj = json.loads(open(sys.argv[1], encoding="utf-8").read())
tools = obj.get("result", {}).get("tools", [])
print(f"      [OK] Discovered {len(tools)} MCP tools:")
for t in tools:
    desc = (t.get("description") or "").splitlines()[0][:72]
    print(f"        - {t.get('name')}: {desc}")
PY
  else
    S_TOOLS="FAIL(${TOOLS_CODE})"
  fi
else
  echo "[4/4] SKIP: tools/list skipped."
fi

echo ""
echo "================================================================="
echo " SUMMARY"
echo "   [1/4] Tunnel port  : ${S_PORT}"
echo "   [2/4] Auth reject  : ${S_UNAUTH}"
echo "   [3/4] Initialize   : ${S_INIT}"
echo "   [4/4] tools/list   : ${S_TOOLS}"
echo "================================================================="
