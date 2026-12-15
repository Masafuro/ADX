#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

ADX CORE-U v3 Hardware-in-the-Loop MCP Server (STDIO JSON-RPC 2.0)

Zero third-party MCP SDK dependencies — requires only Python 3 stdlib + pyserial.
Works directly with Antigravity (Windows/Linux/macOS) via mcp_config.json.

Usage:
  # Run as MCP STDIO server (Windows example)
  python core_u_mcp_server.py --port COM26

  # Auto-discover CH342 UART port running core-u-v3-mcp firmware
  python core_u_mcp_server.py --port auto

  # Quick hardware connectivity self-test from PowerShell
  python core_u_mcp_server.py --port COM26 --self-test

  # Run in offline mock mode (for protocol testing without USB hardware)
  python core_u_mcp_server.py --mock
"""

import argparse
import datetime
import json
import os
import pathlib
import sys
import time
from typing import Any, Dict, List, Optional

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None


SERVER_NAME = "adx-core-u-v3"
SERVER_VERSION = "0.1.0"
DEFAULT_BAUD = 115200
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR / "results"


def log_err(msg: str) -> None:
    sys.stderr.write(f"[{SERVER_NAME}] {msg}\n")
    sys.stderr.flush()


class MockCoreUTransport:
    """Offline mock transport for end-to-end MCP testing without physical USB."""

    def __init__(self) -> None:
        self.t0 = time.monotonic()
        self.led = 16
        self.mode = "idle"
        self.servo_en = False
        self.servo_deg = 90
        self.fan_pct = 0

    def close(self) -> None:
        pass

    def command(self, cmd: str) -> Dict[str, Any]:
        c = cmd.strip().upper()
        if c == "PING":
            return {
                "ok": True,
                "fw": "core-u-v3-mcp",
                "ver": "0.1.0-mock",
                "mcu": "attiny1616",
                "mhz": 10,
            }
        if c.startswith("LED "):
            v = int(c.split()[1])
            if not (0 <= v <= 255):
                return {"ok": False, "err": "led_range_0_255"}
            self.led = v
            return {"ok": True, "led": v}
        if c == "MODE IDLE":
            self.mode = "idle"
            self.servo_en = False
            self.fan_pct = 0
            return {"ok": True, "mode": "idle"}
        if c == "MODE SERVO":
            self.mode = "servo"
            self.fan_pct = 0
            return {"ok": True, "mode": "servo"}
        if c == "MODE FAN":
            self.mode = "fan"
            self.servo_en = False
            return {"ok": True, "mode": "fan"}
        if c == "SERVO OFF":
            self.mode = "servo"
            self.servo_en = False
            return {"ok": True, "mode": "servo", "servo_en": False}
        if c.startswith("SERVO "):
            deg = int(c.split()[1])
            if not (0 <= deg <= 180):
                return {"ok": False, "err": "servo_range_0_180"}
            self.mode = "servo"
            self.servo_en = True
            self.servo_deg = deg
            return {
                "ok": True,
                "mode": "servo",
                "servo_en": True,
                "servo_deg": deg,
                "pulse_us": 600 + deg * 10,
            }
        if c.startswith("FAN "):
            pct = int(c.split()[1])
            if not (0 <= pct <= 100):
                return {"ok": False, "err": "fan_range_0_100"}
            self.mode = "fan"
            self.fan_pct = pct
            return {"ok": True, "mode": "fan", "fan_pct": pct}
        if c == "SENSE":
            up_ms = int((time.monotonic() - self.t0) * 1000)
            ibus = 7 + (self.led * 6) // 255
            fg_hz = 0
            if self.mode == "fan" and self.fan_pct > 0:
                fg_hz = int(self.fan_pct * 2.25)
                ibus += int(self.fan_pct * 2.6)
            elif self.mode == "servo" and self.servo_en:
                ibus += 45
            vbus = max(4200, 5420 - int(ibus * 3.8))
            return {
                "ok": True,
                "uptime_ms": up_ms,
                "vdd_mv": 3290,
                "vbus_mv": vbus,
                "ibus_ma": ibus,
                "usb_com": 1,
                "led": self.led,
                "mode": self.mode,
                "servo_en": self.servo_en,
                "servo_deg": self.servo_deg,
                "fan_pct": self.fan_pct,
                "fg_hz": fg_hz,
                "rpm": fg_hz * 30,
                "pa3": 1,
                "pa4": 0,
            }
        return {"ok": False, "err": "unknown_cmd"}


class SerialCoreUTransport:
    """Lazy-opening, auto-reconnecting pyserial transport for CORE-U v3 CH1 UART."""

    def __init__(self, port: str, baud: int = DEFAULT_BAUD, timeout: float = 2.0) -> None:
        self.configured_port = port
        self.resolved_port: Optional[str] = None if port.lower() == "auto" else port
        self.baud = baud
        self.timeout = timeout
        self._ser: Optional[Any] = None

    def close(self) -> None:
        if self._ser is not None:
            try:
                self._ser.close()
            except Exception:
                pass
            self._ser = None

    def _discover_port(self) -> str:
        if serial is None:
            raise RuntimeError("pyserial is not installed. Run: python -m pip install pyserial")
        ports = list(serial.tools.list_ports.comports())
        # Prefer CH342 / WCH ports first, then all others
        ports.sort(
            key=lambda p: (
                0 if ("CH342" in (p.description or "").upper() or "1A86" in (p.hwid or "").upper()) else 1,
                p.device,
            )
        )
        for p in ports:
            try:
                with serial.Serial(p.device, self.baud, timeout=0.6, write_timeout=0.6) as s:
                    s.reset_input_buffer()
                    s.write(b"PING\n")
                    s.flush()
                    raw = s.readline().decode("utf-8", errors="replace").strip()
                    if raw.startswith("{"):
                        data = json.loads(raw)
                        if data.get("ok") and data.get("fw") == "core-u-v3-mcp":
                            log_err(f"Auto-discovered CORE-U v3 on {p.device} ({p.description})")
                            return p.device
            except Exception:
                continue
        found = [f"{p.device} ({p.description})" for p in ports]
        raise RuntimeError(
            f"Could not auto-discover CORE-U v3 MCP firmware. Checked ports: {found}"
        )

    def _ensure_open(self) -> Any:
        if serial is None:
            raise RuntimeError("pyserial is not installed. Run: python -m pip install pyserial")
        if self._ser is not None and self._ser.is_open:
            return self._ser
        if not self.resolved_port:
            self.resolved_port = self._discover_port()
        self._ser = serial.Serial(
            self.resolved_port,
            self.baud,
            timeout=self.timeout,
            write_timeout=self.timeout,
        )
        time.sleep(0.05)
        self._ser.reset_input_buffer()
        return self._ser

    def command(self, cmd: str) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        for attempt in range(2):
            try:
                s = self._ensure_open()
                s.reset_input_buffer()
                s.write((cmd.strip() + "\n").encode("ascii"))
                s.flush()
                raw = s.readline().decode("utf-8", errors="replace").strip()
                if not raw:
                    raise TimeoutError(
                        f"Timeout waiting for reply to '{cmd}' on {self.resolved_port}"
                    )
                return json.loads(raw)
            except Exception as e:
                last_err = e
                self.close()
                if self.configured_port.lower() == "auto":
                    self.resolved_port = None
                if attempt == 0:
                    time.sleep(0.15)
        raise RuntimeError(f"Serial command '{cmd}' failed: {last_err}")


def save_result_json(save_name: str, payload: Dict[str, Any]) -> str:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in save_name).strip("_")
    if not safe:
        safe = "experiment"
    path = RESULTS_DIR / f"{safe}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return str(path)


TOOLS: List[Dict[str, Any]] = [
    {
        "name": "core_u_info",
        "description": (
            "Ping ADX CORE-U v3 over CH1 UART to verify connectivity, firmware version, "
            "MCU clock, and active serial port. Call this first to confirm hardware is ready."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_sense",
        "description": (
            "Read live telemetry from ADX CORE-U v3: VDD (3V3) in mV, VBUS (PA5) in mV, "
            "IBUS (PA7) in mA, USB-COM detect (PB5), MCU LED duty, active actuator mode "
            "(idle/servo/fan), tachometer RPM & Hz (PA3), and raw PA3/PA4 pin states."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_led",
        "description": (
            "Set the onboard amber MCU LED (LED1301 on PB4) PWM brightness from 0 (off) to 255 (max)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "brightness": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 255,
                    "description": "PWM duty cycle 0..255",
                }
            },
            "required": ["brightness"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_servo",
        "description": (
            "Control an RC servo (e.g. MG90S) wired to CN1001 Pin 6 (DE/PA4) at 50 Hz (600..2400 us). "
            "Pass either 'angle' (0..180 deg) or 'detach': true to stop pulses. Optionally wait and return telemetry."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "angle": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 180,
                    "description": "Target servo angle in degrees (0..180)",
                },
                "detach": {
                    "type": "boolean",
                    "description": "If true, stops servo PWM pulses (free-wheel / low idle current)",
                },
                "wait_ms": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 5000,
                    "default": 300,
                    "description": "Milliseconds to wait before reading back VBUS/IBUS telemetry",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_fan",
        "description": (
            "Control a 4-pin 5V PWM fan (e.g. Waveshare FAN-4020-PWM-5V) wired to CN1001 Pin 6 (PA4, 25 kHz PWM) "
            "and Pin 4 (PA3, FG tachometer). Optionally performs a short spin-up kick when starting from 0 RPM."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "pwm_pct": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 100,
                    "description": "Fan PWM duty cycle 0..100%",
                },
                "spinup_kick": {
                    "type": "boolean",
                    "default": True,
                    "description": "If starting from 0 RPM with low duty (1..30%), briefly kick at 50% for 350ms",
                },
                "wait_ms": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 5000,
                    "default": 1500,
                    "description": "Milliseconds to wait for RPM & current to settle before sensing (recommend >= 1500)",
                },
            },
            "required": ["pwm_pct"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_idle",
        "description": (
            "Safely stop any active servo or fan PWM output and put CN1001 Pin 6 (PA4) into neutral Hi-Z IDLE mode."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_run_sweep",
        "description": (
            "Run an automated hardware characterization sweep on CORE-U v3 (either 'fan' PWM duties 0..100 "
            "or 'servo' angles 0..180), recording VBUS, IBUS, VDD, and RPM at each point. "
            "Optionally saves the structured JSON dataset under mcp_experiment/results/<save_name>.json."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "enum": ["fan", "servo"],
                    "description": "Actuator type connected to CN1001",
                },
                "values": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "minItems": 1,
                    "maxItems": 25,
                    "description": "List of PWM percentages (0..100) for fan, or angles (0..180) for servo",
                },
                "settle_ms": {
                    "type": "integer",
                    "minimum": 100,
                    "maximum": 5000,
                    "default": 2000,
                    "description": "Settle time per step in ms (use >= 2000 for fan RPM, 400..800 for servo)",
                },
                "spinup_kick": {
                    "type": "boolean",
                    "default": True,
                    "description": "For fan target: apply 50% 350ms spin-up kick when transitioning from 0 RPM to low duty",
                },
                "return_to_idle": {
                    "type": "boolean",
                    "default": True,
                    "description": "Return actuator to safe IDLE / 0% after sweep finishes",
                },
                "save_name": {
                    "type": "string",
                    "description": "Optional filename stem (saved to results/<save_name>.json)",
                },
            },
            "required": ["target", "values"],
            "additionalProperties": False,
        },
    },
]


class CoreUMcpApp:
    def __init__(self, transport: Any, port_label: str) -> None:
        self.tx = transport
        self.port_label = port_label

    def call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "core_u_info":
            res = self.tx.command("PING")
            res["port"] = getattr(self.tx, "resolved_port", None) or self.port_label
            return res

        if name == "core_u_sense":
            return self.tx.command("SENSE")

        if name == "core_u_set_led":
            b = int(args["brightness"])
            res = self.tx.command(f"LED {b}")
            sense = self.tx.command("SENSE")
            return {"command": res, "telemetry": sense}

        if name == "core_u_set_idle":
            res = self.tx.command("MODE IDLE")
            sense = self.tx.command("SENSE")
            return {"command": res, "telemetry": sense}

        if name == "core_u_set_servo":
            wait_ms = int(args.get("wait_ms", 300))
            if args.get("detach"):
                res = self.tx.command("SERVO OFF")
            else:
                if "angle" not in args:
                    raise ValueError("Provide either 'angle' (0..180) or 'detach': true")
                angle = int(args["angle"])
                res = self.tx.command(f"SERVO {angle}")
            if wait_ms > 0:
                time.sleep(wait_ms / 1000.0)
            sense = self.tx.command("SENSE")
            return {"command": res, "telemetry": sense}

        if name == "core_u_set_fan":
            pct = int(args["pwm_pct"])
            kick = bool(args.get("spinup_kick", True))
            wait_ms = int(args.get("wait_ms", 1500))
            kicked = False
            if kick and 1 <= pct <= 30:
                cur = self.tx.command("SENSE")
                if cur.get("rpm", 0) == 0:
                    self.tx.command("FAN 50")
                    time.sleep(0.35)
                    kicked = True
            res = self.tx.command(f"FAN {pct}")
            if wait_ms > 0:
                time.sleep(wait_ms / 1000.0)
            sense = self.tx.command("SENSE")
            return {"command": res, "spinup_kicked": kicked, "telemetry": sense}

        if name == "core_u_run_sweep":
            target = str(args["target"])
            values = [int(v) for v in args["values"]]
            settle_ms = int(args.get("settle_ms", 2000 if target == "fan" else 600))
            kick = bool(args.get("spinup_kick", True))
            return_idle = bool(args.get("return_to_idle", True))
            save_name = args.get("save_name")

            info = self.tx.command("PING")
            points: List[Dict[str, Any]] = []
            for v in values:
                if target == "fan":
                    step_res = self.call_tool(
                        "core_u_set_fan",
                        {"pwm_pct": v, "spinup_kick": kick, "wait_ms": settle_ms},
                    )
                    points.append(
                        {
                            "set_pwm_pct": v,
                            "spinup_kicked": step_res["spinup_kicked"],
                            **step_res["telemetry"],
                        }
                    )
                else:
                    step_res = self.call_tool(
                        "core_u_set_servo",
                        {"angle": v, "wait_ms": settle_ms},
                    )
                    points.append({"set_angle": v, **step_res["telemetry"]})

            if return_idle:
                if target == "fan":
                    # Intel 4-pin PWM fans pull PWM high when Hi-Z (fail-safe 100%);
                    # hold active-LOW 0% PWM to keep the fan safely stopped at 0 RPM.
                    self.tx.command("FAN 0")
                else:
                    self.tx.command("SERVO OFF")
                    self.tx.command("MODE IDLE")

            result: Dict[str, Any] = {
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "board": info,
                "target": target,
                "settle_ms": settle_ms,
                "points": points,
            }
            if save_name:
                result["saved_path"] = save_result_json(str(save_name), result)
            return result

        raise ValueError(f"Unknown tool: {name}")


def send_json(obj: Dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_stdio_server(app: CoreUMcpApp) -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as e:
            send_json(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {e}"},
                }
            )
            continue

        method = msg.get("method")
        msg_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no id -> never reply
        if msg_id is None:
            continue

        if method == "initialize":
            proto = params.get("protocolVersion") or "2024-11-05"
            send_json(
                {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "protocolVersion": proto,
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                    },
                }
            )
        elif method == "ping":
            send_json({"jsonrpc": "2.0", "id": msg_id, "result": {}})
        elif method == "tools/list":
            send_json({"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            tname = params.get("name", "")
            targs = params.get("arguments") or {}
            try:
                out = app.call_tool(tname, targs)
                send_json(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps(out, indent=2, ensure_ascii=False),
                                }
                            ],
                            "isError": False,
                        },
                    }
                )
            except Exception as e:
                send_json(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "content": [{"type": "text", "text": f"ERROR: {e}"}],
                            "isError": True,
                        },
                    }
                )
        else:
            send_json(
                {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Method not found: {method}"},
                }
            )


def run_self_test(app: CoreUMcpApp) -> None:
    print("=== CORE-U v3 MCP Server Self-Test ===")
    info = app.call_tool("core_u_info", {})
    print("1) core_u_info :", json.dumps(info, ensure_ascii=False))
    sense = app.call_tool("core_u_sense", {})
    print("2) core_u_sense:", json.dumps(sense, ensure_ascii=False))
    print("3) Blinking amber MCU LED (255 -> 16)...")
    led_hi = app.call_tool("core_u_set_led", {"brightness": 255})
    print("   LED=255 telemetry:", json.dumps(led_hi["telemetry"], ensure_ascii=False))
    time.sleep(0.4)
    led_lo = app.call_tool("core_u_set_led", {"brightness": 16})
    print("   LED=16  telemetry:", json.dumps(led_lo["telemetry"], ensure_ascii=False))
    print("=== SELF-TEST PASSED ===")


def main() -> None:
    parser = argparse.ArgumentParser(description="ADX CORE-U v3 STDIO MCP Server")
    parser.add_argument(
        "--port",
        default=os.environ.get("CORE_U_PORT", "COM26"),
        help="Serial port (e.g. COM26, /dev/ttyACM1, or 'auto')",
    )
    parser.add_argument("--baud", type=int, default=DEFAULT_BAUD)
    parser.add_argument("--mock", action="store_true", help="Run offline mock hardware")
    parser.add_argument("--self-test", action="store_true", help="Run quick connectivity self-test and exit")
    args = parser.parse_args()

    if args.mock:
        tx: Any = MockCoreUTransport()
        port_label = "MOCK"
    else:
        tx = SerialCoreUTransport(args.port, baud=args.baud)
        port_label = args.port

    app = CoreUMcpApp(tx, port_label)
    try:
        if args.self_test:
            run_self_test(app)
        else:
            run_stdio_server(app)
    finally:
        tx.close()


if __name__ == "__main__":
    main()
