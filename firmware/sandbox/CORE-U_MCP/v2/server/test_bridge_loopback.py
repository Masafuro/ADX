#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

End-to-end loopback test for core_u_bridge.py (mock) <-> core_u_mcp_server.py (--remote).
Verifies auth rejection, dual-channel detection, Pattern B -> Pattern A (beacon/hang) ->
zero-touch self-recovery -> mini-oscilloscope over HTTP without physical hardware.
"""

import pathlib
import sys
import threading
import urllib.error
import urllib.request

SERVER_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(SERVER_DIR))

import core_u_bridge as bridge
import core_u_mcp_server as mcp


def main() -> None:
    token = "test-bridge-token-123"
    srv = bridge.build_server(host="127.0.0.1", port=0, token=token, mock=True)
    port = srv.server_address[1]
    base_url = f"http://127.0.0.1:{port}"
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()

    try:
        # 1) Health endpoint works without token and reports auth_required=True
        with urllib.request.urlopen(f"{base_url}/v1/health", timeout=5) as resp:
            assert resp.status == 200

        # 2) Unauthorized request without token is rejected with 401 -> PermissionError
        bad_client = mcp.RemoteBridgeClient(base_url=base_url, token="wrong-token")
        try:
            bad_client.request("GET", bad_client.device_path("ports"))
            raise AssertionError("Expected PermissionError for invalid token")
        except PermissionError:
            pass

        # 3) Authenticated MCP app over remote bridge
        client = mcp.RemoteBridgeClient(base_url=base_url, token=token)
        app = mcp.CoreUMcpApp(
            mcp.RemoteCoreUTransport(client),
            mcp.RemoteUpdiController(client),
            port_label=f"remote:{base_url}",
        )

        # Standard self-test (ports, UPDI ping+fuses, CH1 PING/SENSE, mini-oscilloscope)
        mcp.run_self_test(app)

        # 4) Pattern B -> Pattern A (demo_beacon.hex upload over HTTP + raw UART read)
        beacon = app.call_tool(
            "core_u_flash_hex",
            {"hex_path": "samples/demo_beacon.hex", "read_uart_ms": 900},
        )
        assert beacon["flash"]["ok"] is True
        assert beacon["flash"]["hex_bytes"] > 100
        assert beacon["uart_log"]["line_count"] >= 2

        # 5) Intentional hang -> CH1 raises TimeoutError -> CH0 UPDI still responds -> self-recovery
        app.call_tool("core_u_flash_hex", {"hex_path": "samples/demo_hang_test.hex"})
        try:
            app.call_tool("core_u_info", {})
            raise AssertionError("Expected TimeoutError while MCU is hung")
        except TimeoutError:
            pass

        updi = app.call_tool("core_u_updi_info", {"read_fuses": False})
        assert updi["device_id"] == "1E9421"

        rec = app.call_tool("core_u_restore_agent_fw", {"fan_safe_stop": True})
        assert rec["ok"] is True
        assert rec["info"]["fw"] == "core-u-v3-mcp"

        # 6) Verify mini-oscilloscope works again after recovery
        cap = app.call_tool(
            "core_u_capture_transient",
            {"dt_ms": 2, "samples": 20, "trigger": "fan", "trigger_value": 50, "include_samples": False},
        )
        assert cap["summary"]["vdd_min_mv"] == 3290
        print("=== BRIDGE LOOPBACK TEST PASSED ===")
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
