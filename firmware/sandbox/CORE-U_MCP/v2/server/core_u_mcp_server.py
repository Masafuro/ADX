#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

ADX CORE-U v3 Hardware-in-the-Loop MCP Server (STDIO JSON-RPC 2.0, v2.0.0)

Zero third-party MCP SDK dependencies — requires only Python 3 stdlib + pyserial (+ pymcuprog for CH0 UPDI).
Works directly with Antigravity (Windows/Linux/macOS) via mcp_config.json.

v2.0.0 capabilities (14 tools total):
  - Pattern B (Live HIL Agent on CH1 UART):
      LED / Servo / 25 kHz Fan + FG RPM / VDD・VBUS・IBUS telemetry / Automated sweeps /
      Mini Power Oscilloscope (`core_u_capture_transient`, 1..50ms x 150 samples + CUD SVG) /
      External M5 Button Unit trigger (`core_u_wait_button`, PC3).
  - Pattern A <-> Pattern B Dual-Channel Lifecycle (CH0 SerialUPDI + CH1 UART):
      - `core_u_detect_ports`     : Auto-discover CH342K CH0 (UPDI) + CH1 (UART) pair
      - `core_u_updi_info`        : CH0 UPDI ping (`1E9421`) & fuse decode (BODCFG/OSCCFG/SYSCFG0)
      - `core_u_flash_hex`        : Flash any Pattern A `.hex` over CH0 + optional CH1 boot log capture
      - `core_u_restore_agent_fw` : 2-second zero-touch self-recovery back to bundled MCP agent FW
      - `core_u_serial_read`      : Read raw text logs from custom Pattern A firmware over CH1 UART

Usage:
  # Run as MCP STDIO server (auto-discovers CH0 UPDI + CH1 UART pair)
  python server/core_u_mcp_server.py --port auto --updi-port auto

  # Explicit Windows ports
  python server/core_u_mcp_server.py --port COM26 --updi-port COM25

  # Quick connectivity + UPDI + mini-oscilloscope self-test
  python server/core_u_mcp_server.py --port auto --updi-port auto --self-test

  # Offline mock mode (simulates Pattern B -> Pattern A -> Hang -> Self-Recovery)
  python server/core_u_mcp_server.py --mock --self-test

  # Remote field bridge mode (Ubuntu MCP server -> Windows/N100/RPi core_u_bridge.py)
  python server/core_u_mcp_server.py --remote http://192.168.1.50:8765 --self-test
"""

import argparse
import datetime
import html
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None


SERVER_NAME = "adx-core-u-v3"
SERVER_VERSION = "2.0.0"
DEFAULT_BAUD = 115200
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
V2_ROOT = SCRIPT_DIR.parent
RESULTS_DIR = V2_ROOT / "results"
DEFAULT_AGENT_HEX = V2_ROOT / "fw" / "core_u_mcp_fw.hex"


def log_err(msg: str) -> None:
    sys.stderr.write(f"[{SERVER_NAME}] {msg}\n")
    sys.stderr.flush()


def _safe_stem(save_name: str) -> str:
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in save_name).strip("_")
    return safe or "experiment"


def resolve_hex_path(hex_path: str) -> pathlib.Path:
    p = pathlib.Path(hex_path)
    if p.is_file():
        return p.resolve()
    rel = V2_ROOT / hex_path
    if rel.is_file():
        return rel.resolve()
    raise FileNotFoundError(f"HEX file not found: '{hex_path}' (also checked '{rel}')")


def decode_attiny1616_fuses(fuse_bytes: List[int]) -> Dict[str, Any]:
    """Decode standard ATtiny1616 fuse table starting at 0x001280."""
    def b(idx: int) -> Optional[int]:
        return fuse_bytes[idx] if idx < len(fuse_bytes) else None

    wdt = b(0)
    bod = b(1)
    osc = b(2)
    tcd = b(4)
    sys0 = b(5)
    sys1 = b(6)
    append = b(7)
    bootend = b(8)

    bod_lvl_map = {0: 1.8, 2: 2.6, 7: 4.2}
    bod_mode_map = {0: "DIS", 1: "ENABLED", 2: "SAMPLED", 3: "ENWAKE"}
    out: Dict[str, Any] = {
        "raw_hex": [f"0x{x:02X}" for x in fuse_bytes],
    }
    if wdt is not None:
        out["WDTCFG"] = {"hex": f"0x{wdt:02X}", "enabled": wdt != 0}
    if bod is not None:
        sleep_m = bod & 0x03
        active_m = (bod >> 2) & 0x03
        lvl = (bod >> 5) & 0x07
        out["BODCFG"] = {
            "hex": f"0x{bod:02X}",
            "sleep": bod_mode_map.get(sleep_m, str(sleep_m)),
            "active": bod_mode_map.get(active_m, str(active_m)),
            "level_code": lvl,
            "level_v": bod_lvl_map.get(lvl),
            "bod_enabled": (sleep_m != 0) or (active_m != 0),
        }
    if osc is not None:
        freqsel = osc & 0x03
        out["OSCCFG"] = {
            "hex": f"0x{osc:02X}",
            "base_osc_mhz": 20 if freqsel == 2 else (16 if freqsel == 1 else None),
        }
    if tcd is not None:
        out["TCD0CFG"] = {"hex": f"0x{tcd:02X}"}
    if sys0 is not None:
        rstpincfg = (sys0 >> 2) & 0x03
        out["SYSCFG0"] = {
            "hex": f"0x{sys0:02X}",
            "rstpincfg": rstpincfg,
            "updi_pin_safe": rstpincfg == 1,
            "eesave": bool(sys0 & 0x01),
        }
    if sys1 is not None:
        out["SYSCFG1"] = {"hex": f"0x{sys1:02X}", "sut_code": sys1 & 0x07}
    if append is not None:
        out["APPEND"] = f"0x{append:02X}"
    if bootend is not None:
        out["BOOTEND"] = f"0x{bootend:02X}"
    return out


def detect_ch342_ports() -> Dict[str, Any]:
    """Scan serial ports and classify CH342K CH0 (UPDI) & CH1 (UART) pair."""
    if serial is None:
        raise RuntimeError("pyserial is not installed. Run: python -m pip install pyserial")

    all_ports = list(serial.tools.list_ports.comports())
    port_list: List[Dict[str, Any]] = []
    ch342_candidates: List[Any] = []

    for p in all_ports:
        desc = p.description or ""
        hwid = p.hwid or ""
        is_ch342 = (
            "CH342" in desc.upper()
            or ("1A86" in hwid.upper() and "55D2" in hwid.upper())
        )
        role_hint = None
        if is_ch342:
            if "MI_00" in hwid.upper() or "SERIAL-A" in desc.upper() or (getattr(p, "interface", "") or "").endswith("0"):
                role_hint = "CH0_UPDI"
            elif "MI_02" in hwid.upper() or "SERIAL-B" in desc.upper() or (getattr(p, "interface", "") or "").endswith("2"):
                role_hint = "CH1_UART"
            ch342_candidates.append(p)
        port_list.append(
            {
                "device": p.device,
                "description": desc,
                "hwid": hwid,
                "is_ch342": is_ch342,
                "role_hint": role_hint,
            }
        )

    updi_port: Optional[str] = None
    uart_port: Optional[str] = None

    for item in port_list:
        if item["role_hint"] == "CH0_UPDI" and updi_port is None:
            updi_port = item["device"]
        elif item["role_hint"] == "CH1_UART" and uart_port is None:
            uart_port = item["device"]

    # Fallback: if two CH342 ports exist without MI_00/MI_02 labels (e.g. Linux ttyACM0/ttyACM1)
    if (updi_port is None or uart_port is None) and len(ch342_candidates) >= 2:
        sorted_ch = sorted(ch342_candidates, key=lambda p: p.device)
        if updi_port is None:
            updi_port = sorted_ch[0].device
        if uart_port is None:
            uart_port = sorted_ch[1].device

    return {
        "ok": True,
        "updi_port": updi_port,
        "uart_port": uart_port,
        "ports": port_list,
    }


class MockHardwareState:
    """Shared offline state between MockCoreUTransport (CH1) and MockUpdiController (CH0)."""

    def __init__(self) -> None:
        self.t0 = time.monotonic()
        self.fw_kind = "agent"  # "agent" | "beacon" | "hang"
        self.led = 16
        self.mode = "idle"
        self.servo_en = False
        self.servo_deg = 90
        self.fan_pct = 0
        self.btn_count = 0
        self.flash_count = 0


class MockUpdiController:
    """Offline mock CH0 SerialUPDI controller simulating pymcuprog."""

    def __init__(self, state: MockHardwareState) -> None:
        self.state = state
        self.configured_port = "MOCK_UPDI"
        self.resolved_port = "MOCK_UPDI"

    def detect_ports(self) -> Dict[str, Any]:
        return {
            "ok": True,
            "updi_port": "MOCK_UPDI",
            "uart_port": "MOCK_UART",
            "ports": [
                {"device": "MOCK_UPDI", "description": "Mock CH342 CH0 (UPDI)", "hwid": "MOCK:MI_00", "is_ch342": True, "role_hint": "CH0_UPDI"},
                {"device": "MOCK_UART", "description": "Mock CH342 CH1 (UART)", "hwid": "MOCK:MI_02", "is_ch342": True, "role_hint": "CH1_UART"},
            ],
        }

    def ping(self) -> Dict[str, Any]:
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "device": "attiny1616",
            "device_id": "1E9421",
            "elapsed_ms": 180,
        }

    def read_fuses(self) -> Dict[str, Any]:
        raw = [0x00, 0x00, 0x02, 0xFF, 0x00, 0xF6, 0x07, 0x00, 0x00]
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "fuses": decode_attiny1616_fuses(raw),
        }

    def flash_hex(self, hex_path: str, erase: bool = True, verify: bool = True) -> Dict[str, Any]:
        resolved = resolve_hex_path(hex_path)
        name_lo = resolved.name.lower()
        if "hang" in name_lo:
            self.state.fw_kind = "hang"
        elif "beacon" in name_lo:
            self.state.fw_kind = "beacon"
        else:
            self.state.fw_kind = "agent"
            self.state.mode = "idle"
            self.state.fan_pct = 0
        self.state.flash_count += 1
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "hex_path": str(resolved),
            "erase": erase,
            "verify": verify,
            "flash_elapsed_ms": 1150,
            "simulated_fw_kind": self.state.fw_kind,
        }


class SerialUpdiController:
    """Real CH0 SerialUPDI controller wrapping pymcuprog."""

    def __init__(self, port: str = "auto") -> None:
        self.configured_port = port
        self.resolved_port: Optional[str] = None if port.lower() == "auto" else port

    def detect_ports(self) -> Dict[str, Any]:
        info = detect_ch342_ports()
        if self.configured_port.lower() == "auto" and info.get("updi_port"):
            self.resolved_port = info["updi_port"]
        return info

    def _get_port(self) -> str:
        if self.resolved_port:
            return self.resolved_port
        info = self.detect_ports()
        if not info.get("updi_port"):
            raise RuntimeError(
                f"Could not auto-discover CH342 CH0 (UPDI) port. Detected ports: {info.get('ports')}"
            )
        self.resolved_port = info["updi_port"]
        return self.resolved_port

    def _pymcuprog_cmd(self) -> List[str]:
        exe = shutil.which("pymcuprog")
        if exe:
            return [exe]
        return [sys.executable, "-m", "pymcuprog.pymcuprog"]

    def _run(self, sub_args: List[str], timeout_s: float = 30.0) -> Tuple[int, str, str, int]:
        port = self._get_port()
        cmd = self._pymcuprog_cmd() + sub_args + ["-t", "uart", "-u", port, "-d", "attiny1616"]
        t0 = time.monotonic()
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip(), elapsed_ms

    def ping(self) -> Dict[str, Any]:
        rc, out, err, ms = self._run(["ping"], timeout_s=15.0)
        combined = "\n".join(x for x in (out, err) if x)
        m = re.search(r"Ping response:\s*([0-9A-Fa-f]+)", combined)
        if rc != 0 or not m:
            if self.configured_port.lower() == "auto":
                self.resolved_port = None
            raise RuntimeError(f"UPDI ping failed (rc={rc}): {combined}")
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "device": "attiny1616",
            "device_id": m.group(1).upper(),
            "elapsed_ms": ms,
        }

    def read_fuses(self) -> Dict[str, Any]:
        rc, out, err, ms = self._run(["read", "-m", "fuses"], timeout_s=20.0)
        combined = "\n".join(x for x in (out, err) if x)
        if rc != 0:
            raise RuntimeError(f"UPDI read fuses failed (rc={rc}): {combined}")
        m = re.search(r"0x001280:\s*([0-9A-Fa-f ]+)", combined)
        if not m:
            raise RuntimeError(f"Could not parse fuse table from output: {combined}")
        fuse_bytes = [int(tok, 16) for tok in m.group(1).strip().split()]
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "elapsed_ms": ms,
            "fuses": decode_attiny1616_fuses(fuse_bytes),
        }

    def flash_hex(self, hex_path: str, erase: bool = True, verify: bool = True) -> Dict[str, Any]:
        resolved = resolve_hex_path(hex_path)
        if resolved.suffix.lower() != ".hex":
            raise ValueError(f"Expected a .hex file, got: {resolved.name}")
        args = ["write", "-f", str(resolved)]
        if erase:
            args.append("--erase")
        if verify:
            args.append("--verify")
        rc, out, err, ms = self._run(args, timeout_s=45.0)
        combined = "\n".join(x for x in (out, err) if x)
        if rc != 0:
            raise RuntimeError(f"UPDI flash failed (rc={rc}): {combined}")
        return {
            "ok": True,
            "updi_port": self.resolved_port,
            "hex_path": str(resolved),
            "erase": erase,
            "verify": verify,
            "flash_elapsed_ms": ms,
            "log": combined,
        }


class MockCoreUTransport:
    """Offline mock CH1 UART transport reacting to shared MockHardwareState."""

    def __init__(self, state: MockHardwareState) -> None:
        self.state = state
        self.resolved_port = "MOCK_UART"

    def close(self) -> None:
        pass

    def flush_input(self) -> None:
        pass

    def read_raw_lines(
        self, duration_ms: int = 1500, send_text: Optional[str] = None, max_lines: int = 50
    ) -> Dict[str, Any]:
        del send_text, max_lines
        if self.state.fw_kind == "hang":
            return {
                "ok": True,
                "port": self.resolved_port,
                "duration_ms": duration_ms,
                "line_count": 0,
                "lines": [],
            }
        if self.state.fw_kind == "beacon":
            n_lines = max(1, min(5, duration_ms // 400))
            lines = [
                {"t_ms": 10, "text": "[DEMO_BEACON] Pattern A firmware booted (ATtiny1616 @ 10MHz, PA4=LOW silent)"}
            ]
            for seq in range(n_lines):
                lines.append(
                    {
                        "t_ms": 500 * (seq + 1),
                        "text": f"[DEMO_BEACON] seq={seq} vdd_mv=3290 vbus_mv=5115 ibus_ma=12 btn=0",
                    }
                )
            return {
                "ok": True,
                "port": self.resolved_port,
                "duration_ms": duration_ms,
                "line_count": len(lines),
                "lines": lines,
            }
        return {
            "ok": True,
            "port": self.resolved_port,
            "duration_ms": duration_ms,
            "line_count": 0,
            "lines": [],
        }

    def command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        del timeout_s
        if self.state.fw_kind == "hang":
            raise TimeoutError("Mock MCU is intentionally hung (CH1 UART unresponsive)")
        if self.state.fw_kind != "agent":
            raise TimeoutError(f"Mock MCU is running Pattern A firmware '{self.state.fw_kind}', not MCP agent FW")

        c = cmd.strip().upper()
        if c == "PING":
            return {
                "ok": True,
                "fw": "core-u-v3-mcp",
                "ver": "2.0.0-mock",
                "mcu": "attiny1616",
                "mhz": 10,
                "cap_max": 150,
            }
        if c == "BTN_RESET":
            self.state.btn_count = 0
            return {"ok": True, "btn_count": 0}
        if c == "WAITBTN" or c.startswith("WAITBTN "):
            self.state.btn_count += 1
            return {
                "ok": True,
                "pressed": True,
                "already_down": False,
                "wait_ms": 250,
                "btn_count": self.state.btn_count,
            }
        if c.startswith("CAP "):
            parts = c.split()
            dt_ms = int(parts[1])
            n = int(parts[2])
            trig = parts[3].lower() if len(parts) > 3 else "none"
            trig_val = int(parts[4]) if len(parts) > 4 else 0
            pre = 0 if trig == "none" else min(5, n - 1)
            if trig == "fan":
                self.state.mode = "fan"
                self.state.fan_pct = trig_val
            elif trig == "idle":
                self.state.mode = "idle"
            elif trig == "servo":
                self.state.mode = "servo"
                self.state.servo_en = True
                self.state.servo_deg = trig_val
            elif trig == "led":
                self.state.led = trig_val

            vbus: List[int] = []
            ibus: List[int] = []
            flags: List[int] = []
            for i in range(n):
                if i < pre:
                    ib = 12
                    vb = 5115
                else:
                    t_post = (i - pre) * dt_ms
                    if trig in ("fan", "idle") and (trig == "idle" or trig_val > 0):
                        target_pct = 100 if trig == "idle" else trig_val
                        steady_i = 12 + int(target_pct * 2.1)
                        inrush = int(460 * math.exp(-t_post / 25.0))
                        ib = steady_i + inrush
                        vb = max(4950, 5115 - int(ib * 0.12))
                    elif trig == "servo":
                        inrush = int(140 * math.exp(-t_post / 45.0))
                        ib = 18 + inrush
                        vb = 5115 - int(ib * 0.12)
                    else:
                        ib = 12 + (self.state.led * 4) // 255
                        vb = 5115 - int(ib * 0.12)
                vbus.append(vb)
                ibus.append(ib)
                fl = (1 if (pre <= i < pre + 8) else 0) | ((i % 4 < 2) << 1)
                flags.append(fl)

            vbus_min = min(vbus)
            ibus_peak = max(ibus)
            return {
                "ok": True,
                "dt_ms": dt_ms,
                "n": n,
                "pre": pre,
                "elapsed_ms": dt_ms * (n - 1),
                "trigger": trig,
                "trig_val": trig_val,
                "vdd_min_mv": 3288,
                "vdd_max_mv": 3290,
                "vbus_min_mv": vbus_min,
                "vbus_max_mv": max(vbus),
                "vbus_min_idx": vbus.index(vbus_min),
                "ibus_min_ma": min(ibus),
                "ibus_peak_ma": ibus_peak,
                "ibus_peak_idx": ibus.index(ibus_peak),
                "vbus": vbus,
                "ibus": ibus,
                "flags": flags,
            }
        if c.startswith("LED "):
            v = int(c.split()[1])
            if not (0 <= v <= 255):
                return {"ok": False, "err": "led_range_0_255"}
            self.state.led = v
            return {"ok": True, "led": v}
        if c == "MODE IDLE":
            self.state.mode = "idle"
            self.state.servo_en = False
            self.state.fan_pct = 0
            return {"ok": True, "mode": "idle"}
        if c == "MODE SERVO":
            self.state.mode = "servo"
            self.state.fan_pct = 0
            return {"ok": True, "mode": "servo"}
        if c == "MODE FAN":
            self.state.mode = "fan"
            self.state.servo_en = False
            return {"ok": True, "mode": "fan"}
        if c == "SERVO OFF":
            self.state.mode = "servo"
            self.state.servo_en = False
            return {"ok": True, "mode": "servo", "servo_en": False}
        if c.startswith("SERVO "):
            deg = int(c.split()[1])
            if not (0 <= deg <= 180):
                return {"ok": False, "err": "servo_range_0_180"}
            self.state.mode = "servo"
            self.state.servo_en = True
            self.state.servo_deg = deg
            return {"ok": True, "mode": "servo", "servo_en": True, "servo_deg": deg, "pulse_us": 600 + deg * 10}
        if c.startswith("FAN "):
            pct = int(c.split()[1])
            if not (0 <= pct <= 100):
                return {"ok": False, "err": "fan_range_0_100"}
            self.state.mode = "fan"
            self.state.fan_pct = pct
            return {"ok": True, "mode": "fan", "fan_pct": pct}
        if c == "SENSE":
            up_ms = int((time.monotonic() - self.state.t0) * 1000)
            ibus = 12 + (self.state.led * 4) // 255
            fg_hz = 0
            if self.state.mode == "fan" and self.state.fan_pct > 0:
                fg_hz = int(self.state.fan_pct * 2.85)
                ibus += int(self.state.fan_pct * 2.1)
            elif self.state.mode == "servo" and self.state.servo_en:
                ibus += 45
            vbus = 5115 - int(ibus * 0.07)
            return {
                "ok": True,
                "uptime_ms": up_ms,
                "vdd_mv": 3290,
                "vbus_mv": vbus,
                "ibus_ma": ibus,
                "usb_com": 1,
                "led": self.state.led,
                "mode": self.state.mode,
                "servo_en": self.state.servo_en,
                "servo_deg": self.state.servo_deg,
                "fan_pct": self.state.fan_pct,
                "fg_hz": fg_hz,
                "rpm": fg_hz * 30,
                "pa3": 1,
                "pa4": 0,
                "btn_pressed": False,
                "btn_count": self.state.btn_count,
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

    def flush_input(self) -> None:
        if self._ser is not None and self._ser.is_open:
            try:
                self._ser.reset_input_buffer()
            except Exception:
                pass

    def _discover_port(self, allow_hwid_fallback: bool = False) -> str:
        if serial is None:
            raise RuntimeError("pyserial is not installed. Run: python -m pip install pyserial")
        info = detect_ch342_ports()
        ch1_hint = info.get("uart_port")

        ports = list(serial.tools.list_ports.comports())
        ports.sort(
            key=lambda p: (
                0 if p.device == ch1_hint else 1,
                0 if ("CH342" in (p.description or "").upper() or "1A86" in (p.hwid or "").upper()) else 1,
                p.device,
            )
        )
        for p in ports:
            # Never probe the CH0 UPDI port with UART PING if we know it's CH0
            if info.get("updi_port") and p.device == info["updi_port"]:
                continue
            try:
                with serial.Serial(p.device, self.baud, timeout=0.6, write_timeout=0.6) as s:
                    s.reset_input_buffer()
                    s.write(b"PING\n")
                    s.flush()
                    raw = s.readline().decode("utf-8", errors="replace").strip()
                    if raw.startswith("{"):
                        data = json.loads(raw)
                        if data.get("ok") and data.get("fw") == "core-u-v3-mcp":
                            log_err(f"Auto-discovered CORE-U v3 CH1 on {p.device} ({p.description})")
                            return p.device
            except Exception:
                continue

        if allow_hwid_fallback and ch1_hint:
            log_err(f"Using CH342 CH1 HWID hint {ch1_hint} (Pattern A / non-MCP firmware active)")
            return ch1_hint

        found = [f"{p.device} ({p.description})" for p in ports]
        raise RuntimeError(
            f"Could not auto-discover CORE-U v3 MCP firmware on CH1 UART. Checked ports: {found}"
        )

    def _ensure_open(self, allow_hwid_fallback: bool = False) -> Any:
        if serial is None:
            raise RuntimeError("pyserial is not installed. Run: python -m pip install pyserial")
        if self._ser is not None and self._ser.is_open:
            return self._ser
        if not self.resolved_port:
            self.resolved_port = self._discover_port(allow_hwid_fallback=allow_hwid_fallback)
        self._ser = serial.Serial(
            self.resolved_port,
            self.baud,
            timeout=self.timeout,
            write_timeout=self.timeout,
        )
        time.sleep(0.05)
        self._ser.reset_input_buffer()
        return self._ser

    def read_raw_lines(
        self, duration_ms: int = 1500, send_text: Optional[str] = None, max_lines: int = 50
    ) -> Dict[str, Any]:
        s = self._ensure_open(allow_hwid_fallback=True)
        prev_timeout = s.timeout
        lines: List[Dict[str, Any]] = []
        t0 = time.monotonic()
        deadline = t0 + (duration_ms / 1000.0)
        try:
            if send_text is not None:
                s.reset_input_buffer()
                s.write(send_text.encode("utf-8"))
                s.flush()
            while time.monotonic() < deadline and len(lines) < max_lines:
                rem = max(0.02, min(0.2, deadline - time.monotonic()))
                s.timeout = rem
                raw = s.readline()
                if raw:
                    txt = raw.decode("utf-8", errors="replace").rstrip("\r\n")
                    lines.append({"t_ms": int((time.monotonic() - t0) * 1000), "text": txt})
        finally:
            s.timeout = prev_timeout
        return {
            "ok": True,
            "port": self.resolved_port,
            "duration_ms": int((time.monotonic() - t0) * 1000),
            "line_count": len(lines),
            "lines": lines,
        }

    def command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        effective_timeout = timeout_s if timeout_s is not None else self.timeout
        for attempt in range(2):
            try:
                s = self._ensure_open(allow_hwid_fallback=False)
                s.timeout = effective_timeout
                s.reset_input_buffer()
                s.write((cmd.strip() + "\n").encode("ascii"))
                s.flush()
                raw = s.readline().decode("utf-8", errors="replace").strip()
                s.timeout = self.timeout
                if not raw:
                    raise TimeoutError(
                        f"Timeout ({effective_timeout:.1f}s) waiting for reply to '{cmd}' on {self.resolved_port}"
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


class RemoteBridgeClient:
    """Thin HTTP JSON client for ADX CORE-U Field Edge Bridge (core_u_bridge.py)."""

    def __init__(
        self,
        base_url: str,
        token: Optional[str] = None,
        device_id: str = "default",
    ) -> None:
        url = base_url.strip().rstrip("/")
        if not (url.startswith("http://") or url.startswith("https://")):
            url = "http://" + url
        self.base_url = url
        self.token = token or None
        self.device_id = device_id or "default"
        self.last_uart_port: Optional[str] = None
        self.last_updi_port: Optional[str] = None

    def request(
        self,
        method: str,
        path: str,
        payload: Optional[Dict[str, Any]] = None,
        timeout_s: float = 15.0,
    ) -> Dict[str, Any]:
        full_url = f"{self.base_url}{path}"
        headers = {"Accept": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        body_bytes: Optional[bytes] = None
        if payload is not None:
            body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"

        req = urllib.request.Request(full_url, data=body_bytes, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                env = json.loads(raw)
        except urllib.error.HTTPError as e:
            raw_err = e.read().decode("utf-8", errors="replace") if e.fp else ""
            err_msg = raw_err or str(e)
            err_type = ""
            try:
                err_obj = json.loads(raw_err)
                err_msg = err_obj.get("error", err_msg)
                err_type = err_obj.get("error_type", "")
            except Exception:
                pass
            if e.code == 504 or err_type == "TimeoutError":
                raise TimeoutError(f"Remote bridge timeout ({self.base_url}): {err_msg}") from e
            if err_type == "PermissionError" or e.code in (401, 409):
                raise PermissionError(f"Remote bridge error ({self.base_url}, HTTP {e.code}): {err_msg}") from e
            if err_type == "ValueError" or e.code == 400:
                raise ValueError(f"Remote bridge bad request ({self.base_url}): {err_msg}") from e
            raise RuntimeError(f"Remote bridge error ({self.base_url}, HTTP {e.code}): {err_msg}") from e
        except urllib.error.URLError as e:
            raise RuntimeError(f"Cannot reach remote CORE-U bridge at {self.base_url}: {e.reason}") from e

        if not env.get("ok"):
            err_msg = env.get("error", "Unknown bridge error")
            if env.get("error_type") == "TimeoutError":
                raise TimeoutError(err_msg)
            raise RuntimeError(f"Remote bridge error: {err_msg}")

        if env.get("uart_port"):
            self.last_uart_port = str(env["uart_port"])
        if env.get("updi_port"):
            self.last_updi_port = str(env["updi_port"])
        return env.get("data", env)

    def device_path(self, suffix: str) -> str:
        dev = urllib.parse.quote(self.device_id, safe="")
        return f"/v1/devices/{dev}/{suffix.lstrip('/')}"


class RemoteCoreUTransport:
    """CH1 UART transport delegating to a remote core_u_bridge.py over HTTP."""

    def __init__(self, client: RemoteBridgeClient, timeout: float = 2.0) -> None:
        self.client = client
        self.timeout = timeout

    @property
    def resolved_port(self) -> Optional[str]:
        if self.client.last_uart_port:
            return f"{self.client.last_uart_port}@{self.client.base_url}"
        return None

    def close(self) -> None:
        pass

    def flush_input(self) -> None:
        self.client.request("POST", self.client.device_path("uart/flush"), {}, timeout_s=10.0)

    def read_raw_lines(
        self, duration_ms: int = 1500, send_text: Optional[str] = None, max_lines: int = 50
    ) -> Dict[str, Any]:
        http_timeout = max(10.0, (duration_ms / 1000.0) + 8.0)
        return self.client.request(
            "POST",
            self.client.device_path("uart/read_raw"),
            {"duration_ms": duration_ms, "send_text": send_text, "max_lines": max_lines},
            timeout_s=http_timeout,
        )

    def command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        eff = float(timeout_s) if timeout_s is not None else self.timeout
        http_timeout = max(10.0, eff + 8.0)
        return self.client.request(
            "POST",
            self.client.device_path("uart/command"),
            {"cmd": cmd, "timeout_s": eff},
            timeout_s=http_timeout,
        )


class RemoteUpdiController:
    """CH0 SerialUPDI controller delegating pymcuprog execution to a remote core_u_bridge.py."""

    def __init__(self, client: RemoteBridgeClient) -> None:
        self.client = client
        self.configured_port = f"remote:{client.base_url}"

    @property
    def resolved_port(self) -> Optional[str]:
        if self.client.last_updi_port:
            return f"{self.client.last_updi_port}@{self.client.base_url}"
        return None

    def detect_ports(self) -> Dict[str, Any]:
        res = self.client.request("GET", self.client.device_path("ports"), timeout_s=15.0)
        res["remote_bridge"] = self.client.base_url
        res["device_id"] = self.client.device_id
        return res

    def ping(self) -> Dict[str, Any]:
        res = self.client.request("POST", self.client.device_path("updi/ping"), {}, timeout_s=25.0)
        res["remote_bridge"] = self.client.base_url
        return res

    def read_fuses(self) -> Dict[str, Any]:
        res = self.client.request("POST", self.client.device_path("updi/fuses"), {}, timeout_s=30.0)
        res["remote_bridge"] = self.client.base_url
        return res

    def flash_hex(self, hex_path: str, erase: bool = True, verify: bool = True) -> Dict[str, Any]:
        resolved = resolve_hex_path(hex_path)
        if resolved.suffix.lower() != ".hex":
            raise ValueError(f"Expected a .hex file, got: {resolved.name}")
        hex_content = resolved.read_text(encoding="utf-8")
        res = self.client.request(
            "POST",
            self.client.device_path("updi/flash"),
            {
                "filename": resolved.name,
                "hex_content": hex_content,
                "erase": erase,
                "verify": verify,
            },
            timeout_s=60.0,
        )
        res["hex_path"] = str(resolved)
        res["remote_bridge"] = self.client.base_url
        return res


def save_result_json(save_name: str, payload: Dict[str, Any]) -> str:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"{_safe_stem(save_name)}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return str(path)


def save_oscilloscope_svg(save_name: str, payload: Dict[str, Any]) -> str:
    """Render a clean dual-axis industrial SVG oscilloscope trace (zero external deps)."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"{_safe_stem(save_name)}.svg"

    cap = payload.get("capture", payload)
    vbus: List[int] = cap.get("vbus", [])
    ibus: List[int] = cap.get("ibus", [])
    flags: List[int] = cap.get("flags", [])
    dt_ms = int(cap.get("dt_ms", 2))
    pre = int(cap.get("pre", 0))
    n = len(vbus)
    if n < 2:
        raise ValueError("Need at least 2 samples to render SVG")

    w, h = 920, 440
    ml, mr, mt, mb = 78, 78, 72, 60
    pw = w - ml - mr
    ph = h - mt - mb

    t_vals = [(i - pre) * dt_ms for i in range(n)]
    t_min, t_max = t_vals[0], t_vals[-1]
    t_span = max(1, t_max - t_min)

    v_lo = min(min(vbus), 3600)
    v_hi = max(max(vbus), 5500)
    v_lo = int((v_lo // 200) * 200)
    v_hi = int(((v_hi + 199) // 200) * 200)
    v_span = max(200, v_hi - v_lo)

    i_lo = 0
    i_hi = max(max(ibus), 100)
    i_hi = int(((i_hi + 49) // 50) * 50)
    i_span = max(50, i_hi - i_lo)

    def sx(t: float) -> float:
        return ml + (t - t_min) / t_span * pw

    def sy_v(v: float) -> float:
        return mt + ph - (v - v_lo) / v_span * ph

    def sy_i(cur: float) -> float:
        return mt + ph - (cur - i_lo) / i_span * ph

    v_pts = " ".join(f"{sx(t_vals[k]):.1f},{sy_v(vbus[k]):.1f}" for k in range(n))
    i_pts = " ".join(f"{sx(t_vals[k]):.1f},{sy_i(ibus[k]):.1f}" for k in range(n))

    trig_desc = f"{cap.get('trigger', 'none')}"
    if cap.get("trigger") in ("fan", "servo", "led"):
        trig_desc += f"={cap.get('trig_val')}"
    if payload.get("button_trigger"):
        trig_desc = "BTN -> " + trig_desc

    vbus_min = cap.get("vbus_min_mv", min(vbus))
    ibus_peak = cap.get("ibus_peak_ma", max(ibus))
    vdd_min = cap.get("vdd_min_mv", 0)
    uvlo_warn = vbus_min < 4020

    lines: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
        "<style>",
        '  text { font-family: "Segoe UI", system-ui, -apple-system, sans-serif; fill: #1F2837; }',
        '  .mono { font-family: "JetBrains Mono", "Cascadia Mono", Consolas, monospace; }',
        "  .grid { stroke: #E5E7EB; stroke-width: 1; }",
        "</style>",
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#FFFFFF"/>',
        f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>',
    ]

    title = f"ADX CORE-U v3 Mini Power Oscilloscope — {html.escape(trig_desc)}"
    subtitle = (
        f"dt={dt_ms}ms x {n} ({t_vals[0]}..{t_vals[-1]}ms) | "
        f"VBUS min={vbus_min}mV | IBUS peak={ibus_peak}mA | VDD min={vdd_min}mV"
        + (" | [UVLO MARGIN LOW]" if uvlo_warn else "")
    )
    lines.append(f'<text x="{ml}" y="28" font-size="16" font-weight="700">{title}</text>')
    sub_fill = "#B91C1C" if uvlo_warn else "#4B5563"
    lines.append(
        f'<text x="{ml}" y="50" font-size="12" class="mono" fill="{sub_fill}">{html.escape(subtitle)}</text>'
    )

    for k in range(6):
        frac = k / 5.0
        y = mt + ph - frac * ph
        v_tick = int(round(v_lo + frac * v_span))
        i_tick = int(round(i_lo + frac * i_span))
        lines.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{ml + pw}" y2="{y:.1f}" class="grid"/>')
        lines.append(
            f'<text x="{ml - 8}" y="{y + 4:.1f}" text-anchor="end" font-size="11" class="mono" fill="#0072B2">{v_tick}</text>'
        )
        lines.append(
            f'<text x="{ml + pw + 8}" y="{y + 4:.1f}" text-anchor="start" font-size="11" class="mono" fill="#D55E00">{i_tick}</text>'
        )

    for k in range(7):
        frac = k / 6.0
        t_tick = t_min + frac * t_span
        x = sx(t_tick)
        lines.append(f'<line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{mt + ph}" class="grid"/>')
        lines.append(
            f'<text x="{x:.1f}" y="{mt + ph + 18}" text-anchor="middle" font-size="11" class="mono">{int(round(t_tick))}</text>'
        )

    if v_lo <= 5000 <= v_hi:
        y5 = sy_v(5000)
        lines.append(
            f'<line x1="{ml}" y1="{y5:.1f}" x2="{ml + pw}" y2="{y5:.1f}" stroke="#0072B2" stroke-width="1" stroke-dasharray="4,4" opacity="0.5"/>'
        )
        lines.append(
            f'<text x="{ml + 6}" y="{y5 - 4:.1f}" font-size="10" class="mono" fill="#0072B2" opacity="0.8">5.0V nom</text>'
        )
    if v_lo <= 3700 <= v_hi:
        yu = sy_v(3700)
        lines.append(
            f'<line x1="{ml}" y1="{yu:.1f}" x2="{ml + pw}" y2="{yu:.1f}" stroke="#DC2626" stroke-width="1" stroke-dasharray="5,3" opacity="0.7"/>'
        )
        lines.append(
            f'<text x="{ml + 6}" y="{yu - 4:.1f}" font-size="10" class="mono" fill="#DC2626">3.7V UVLO</text>'
        )

    if pre > 0:
        x0 = sx(0)
        lines.append(
            f'<line x1="{x0:.1f}" y1="{mt}" x2="{x0:.1f}" y2="{mt + ph}" stroke="#111827" stroke-width="1.3" stroke-dasharray="4,3"/>'
        )
        lines.append(
            f'<text x="{x0 + 4:.1f}" y="{mt + 14}" font-size="10" class="mono" font-weight="700">TRIG t=0</text>'
        )

    if flags:
        step_w = max(2.0, pw / max(1, n - 1))
        for k, fl in enumerate(flags):
            if fl & 0x01:
                bx = sx(t_vals[k])
                lines.append(
                    f'<rect x="{bx:.1f}" y="{mt + ph - 8}" width="{step_w:.1f}" height="8" fill="#009E73" opacity="0.55"/>'
                )

    lines.append(f'<polyline fill="none" stroke="#0072B2" stroke-width="2.2" points="{v_pts}"/>')
    lines.append(f'<polyline fill="none" stroke="#D55E00" stroke-width="2.0" points="{i_pts}"/>')

    vmin_idx = int(cap.get("vbus_min_idx", vbus.index(min(vbus))))
    ipk_idx = int(cap.get("ibus_peak_idx", ibus.index(max(ibus))))
    lines.append(
        f'<circle cx="{sx(t_vals[vmin_idx]):.1f}" cy="{sy_v(vbus[vmin_idx]):.1f}" r="4" fill="#0072B2" stroke="#FFFFFF" stroke-width="1.5"/>'
    )
    lines.append(
        f'<circle cx="{sx(t_vals[ipk_idx]):.1f}" cy="{sy_i(ibus[ipk_idx]):.1f}" r="4" fill="#D55E00" stroke="#FFFFFF" stroke-width="1.5"/>'
    )

    lines.append(
        f'<text x="20" y="{mt + ph / 2:.1f}" transform="rotate(-90 20 {mt + ph / 2:.1f})" text-anchor="middle" font-size="12" font-weight="600" fill="#0072B2">VBUS (mV)</text>'
    )
    lines.append(
        f'<text x="{w - 18}" y="{mt + ph / 2:.1f}" transform="rotate(90 {w - 18} {mt + ph / 2:.1f})" text-anchor="middle" font-size="12" font-weight="600" fill="#D55E00">IBUS (mA)</text>'
    )
    lines.append(
        f'<text x="{ml + pw / 2:.1f}" y="{h - 14}" text-anchor="middle" font-size="12" font-weight="600">Time relative to trigger (ms)</text>'
    )

    lx = w - mr - 235
    ly = 24
    lines.append(f'<line x1="{lx}" y1="{ly}" x2="{lx + 18}" y2="{ly}" stroke="#0072B2" stroke-width="2.5"/>')
    lines.append(f'<text x="{lx + 24}" y="{ly + 4}" font-size="11">VBUS</text>')
    lines.append(f'<line x1="{lx + 72}" y1="{ly}" x2="{lx + 90}" y2="{ly}" stroke="#D55E00" stroke-width="2.5"/>')
    lines.append(f'<text x="{lx + 96}" y="{ly + 4}" font-size="11">IBUS</text>')
    lines.append(f'<rect x="{lx + 146}" y="{ly - 5}" width="14" height="8" fill="#009E73" opacity="0.6"/>')
    lines.append(f'<text x="{lx + 166}" y="{ly + 4}" font-size="11">BTN (PC3)</text>')

    lines.append("</svg>\n")
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


TOOLS: List[Dict[str, Any]] = [
    # ---- Pattern B: Live HIL Control & Telemetry (CH1 UART) ----
    {
        "name": "core_u_info",
        "description": (
            "Ping ADX CORE-U v3 MCP agent firmware over CH1 UART to verify live connectivity, "
            "firmware version, MCU clock, mini-oscilloscope capacity, and active serial ports."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "core_u_sense",
        "description": (
            "Read live telemetry from ADX CORE-U v3: VDD (3V3) in mV, VBUS (PA5) in mV, "
            "IBUS (PA7) in mA, USB-COM detect (PB5), MCU LED duty, active actuator mode, "
            "tachometer RPM & Hz (PA3), raw PA3/PA4 pin states, and M5 Button state/count on PC3 (Pin 12)."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "core_u_set_led",
        "description": "Set the onboard amber MCU LED (LED1301 on PB4) PWM brightness from 0 (off) to 255 (max).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "brightness": {"type": "integer", "minimum": 0, "maximum": 255, "description": "PWM duty 0..255"}
            },
            "required": ["brightness"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_servo",
        "description": (
            "Control an RC servo (e.g. MG90S) on CN1001 Pin 6 (PA4) at 50 Hz (600..2400 us). "
            "Pass 'angle' (0..180) or 'detach': true."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "angle": {"type": "integer", "minimum": 0, "maximum": 180},
                "detach": {"type": "boolean"},
                "wait_ms": {"type": "integer", "minimum": 0, "maximum": 5000, "default": 300},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_fan",
        "description": (
            "Control a 4-pin 5V PWM fan on CN1001 Pin 6 (PA4, 25 kHz) and Pin 4 (PA3, FG tachometer). "
            "Use pwm_pct=0 to safely stop a 4-pin PWM fan."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "pwm_pct": {"type": "integer", "minimum": 0, "maximum": 100},
                "spinup_kick": {"type": "boolean", "default": True},
                "wait_ms": {"type": "integer", "minimum": 0, "maximum": 5000, "default": 1500},
            },
            "required": ["pwm_pct"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_set_idle",
        "description": (
            "Put CN1001 Pin 6 (PA4) into Hi-Z IDLE mode. Note: Intel 4-pin PWM fans run at 100% when Hi-Z; "
            "use core_u_set_fan(pwm_pct=0) to stop a 4-pin fan."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "core_u_run_sweep",
        "description": (
            "Run an automated fan or servo characterization sweep recording VBUS, IBUS, VDD, and RPM. "
            "Optionally saves JSON under v2/results/<save_name>.json."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string", "enum": ["fan", "servo"]},
                "values": {"type": "array", "items": {"type": "integer"}, "minItems": 1, "maxItems": 25},
                "settle_ms": {"type": "integer", "minimum": 100, "maximum": 5000, "default": 2000},
                "spinup_kick": {"type": "boolean", "default": True},
                "return_to_idle": {"type": "boolean", "default": True},
                "save_name": {"type": "string"},
            },
            "required": ["target", "values"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_wait_button",
        "description": (
            "Wait for a physical press on M5 Button Unit (U027: Black->Pin 11 GND, Red->5V, Yellow->Pin 12 PC3)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeout_ms": {"type": "integer", "minimum": 100, "maximum": 30000, "default": 10000},
                "reset_count": {"type": "boolean", "default": False},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_capture_transient",
        "description": (
            "Mini Power Oscilloscope: capture 10..150 samples at 1..50 ms/sample of VBUS (mV), IBUS (mA), "
            "VDD min/max, and digital flags (BTN/FG/PWM). Supports 5 pre-trigger samples, physical M5 Button arming, "
            "and automatic JSON + SVG chart export to v2/results/<save_name>.{json,svg}."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "dt_ms": {"type": "integer", "minimum": 1, "maximum": 50, "default": 2},
                "samples": {"type": "integer", "minimum": 10, "maximum": 150, "default": 150},
                "trigger": {"type": "string", "enum": ["none", "fan", "servo", "led", "idle"], "default": "none"},
                "trigger_value": {"type": "integer"},
                "wait_for_button": {"type": "boolean", "default": False},
                "button_timeout_ms": {"type": "integer", "minimum": 100, "maximum": 30000, "default": 15000},
                "save_name": {"type": "string"},
                "include_samples": {"type": "boolean", "default": True},
            },
            "additionalProperties": False,
        },
    },
    # ---- Pattern A <-> Pattern B Dual-Channel Lifecycle (CH0 UPDI + CH1 UART) ----
    {
        "name": "core_u_detect_ports",
        "description": (
            "List all serial ports and auto-identify the CH342K dual-channel pair: "
            "CH0 (SerialUPDI, MI_00/SERIAL-A) and CH1 (UART, MI_02/SERIAL-B). Works even if MCU firmware is hung."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "core_u_updi_info",
        "description": (
            "Query ATtiny1616 over hardware CH0 SerialUPDI (pymcuprog ping -> device ID 1E9421) and optionally "
            "read & decode fuse bytes (WDTCFG, BODCFG, OSCCFG, SYSCFG0). Succeeds even if MCU firmware is completely frozen."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "read_fuses": {
                    "type": "boolean",
                    "default": False,
                    "description": "If true, also read and decode ATtiny1616 fuse bytes (read-only, safe)",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_flash_hex",
        "description": (
            "Pattern A deployment: flash any compiled ATtiny1616 .hex file over CH0 SerialUPDI (pymcuprog --erase --verify) "
            "without touching physical buttons. Accepts absolute paths or paths relative to v2/ (e.g. 'samples/demo_beacon.hex', "
            "'samples/demo_hang_test.hex'). Optionally captures immediate CH1 UART boot logs after flashing."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "hex_path": {"type": "string", "description": "Path to .hex file (absolute or relative to v2/)"},
                "erase": {"type": "boolean", "default": True},
                "verify": {"type": "boolean", "default": True},
                "read_uart_ms": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 10000,
                    "default": 0,
                    "description": "If > 0, immediately capture raw CH1 UART output for this many ms right after flashing",
                },
            },
            "required": ["hex_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_restore_agent_fw",
        "description": (
            "Zero-touch 2-second self-recovery ('Pattern A -> Pattern B'): force-flash the bundled official MCP agent "
            "firmware (v2/fw/core_u_mcp_fw.hex) over CH0 SerialUPDI, wait for boot, and verify PING + SENSE on CH1 UART. "
            "Recovers the board even from completely hung/frozen firmware without touching any button."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "fan_safe_stop": {
                    "type": "boolean",
                    "default": True,
                    "description": "After recovery, immediately send FAN 0 (PA4 active-LOW) so a connected 4-pin PWM fan stays silent",
                }
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_serial_read",
        "description": (
            "Read raw text lines from CH1 UART (115200 8N1) for observing custom Pattern A firmwares "
            "(such as samples/demo_beacon.hex). Optionally sends a prompt string first."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "duration_ms": {"type": "integer", "minimum": 100, "maximum": 15000, "default": 2000},
                "send_text": {"type": "string", "description": "Optional text to write to CH1 UART before reading"},
                "max_lines": {"type": "integer", "minimum": 1, "maximum": 200, "default": 50},
            },
            "additionalProperties": False,
        },
    },
]


class CoreUMcpApp:
    def __init__(self, transport: Any, updi: Any, port_label: str) -> None:
        self.tx = transport
        self.updi = updi
        self.port_label = port_label

    def call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        # ---- Dual-Channel CH0 UPDI & Pattern A Lifecycle ----
        if name == "core_u_detect_ports":
            return self.updi.detect_ports()

        if name == "core_u_updi_info":
            res = self.updi.ping()
            if args.get("read_fuses"):
                fuse_res = self.updi.read_fuses()
                res["fuses"] = fuse_res["fuses"]
            return res

        if name == "core_u_flash_hex":
            hex_path = str(args["hex_path"])
            erase = bool(args.get("erase", True))
            verify = bool(args.get("verify", True))
            read_uart_ms = int(args.get("read_uart_ms", 0))

            # Clear any stale CH1 bytes before flashing so boot log is clean
            self.tx.flush_input()
            flash_res = self.updi.flash_hex(hex_path, erase=erase, verify=verify)
            out: Dict[str, Any] = {"flash": flash_res}
            if read_uart_ms > 0:
                time.sleep(0.10)
                out["uart_log"] = self.tx.read_raw_lines(duration_ms=read_uart_ms)
            return out

        if name == "core_u_restore_agent_fw":
            fan_safe_stop = bool(args.get("fan_safe_stop", True))
            t0 = time.monotonic()
            self.tx.flush_input()
            flash_res = self.updi.flash_hex(str(DEFAULT_AGENT_HEX), erase=True, verify=True)
            # Wait for ATtiny1616 64ms SUT + 120ms boot blink + margin
            time.sleep(0.32)
            self.tx.flush_input()
            ping_res = self.tx.command("PING")
            if fan_safe_stop:
                self.tx.command("FAN 0")
            sense_res = self.tx.command("SENSE")
            return {
                "ok": True,
                "total_recovery_ms": int((time.monotonic() - t0) * 1000),
                "flash": flash_res,
                "info": ping_res,
                "telemetry": sense_res,
            }

        if name == "core_u_serial_read":
            duration_ms = int(args.get("duration_ms", 2000))
            send_text = args.get("send_text")
            max_lines = int(args.get("max_lines", 50))
            return self.tx.read_raw_lines(
                duration_ms=duration_ms,
                send_text=str(send_text) if send_text is not None else None,
                max_lines=max_lines,
            )

        # ---- Pattern B: Live HIL Agent on CH1 UART ----
        if name == "core_u_info":
            res = self.tx.command("PING")
            res["uart_port"] = getattr(self.tx, "resolved_port", None) or self.port_label
            res["updi_port"] = getattr(self.updi, "resolved_port", None) or getattr(self.updi, "configured_port", "auto")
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
                        {"set_pwm_pct": v, "spinup_kicked": step_res["spinup_kicked"], **step_res["telemetry"]}
                    )
                else:
                    step_res = self.call_tool("core_u_set_servo", {"angle": v, "wait_ms": settle_ms})
                    points.append({"set_angle": v, **step_res["telemetry"]})

            if return_idle:
                if target == "fan":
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

        if name == "core_u_wait_button":
            timeout_ms = int(args.get("timeout_ms", 10000))
            if not (100 <= timeout_ms <= 30000):
                raise ValueError("timeout_ms must be 100..30000")
            if args.get("reset_count"):
                self.tx.command("BTN_RESET")
            res = self.tx.command(f"WAITBTN {timeout_ms}", timeout_s=(timeout_ms / 1000.0) + 3.0)
            sense = self.tx.command("SENSE")
            return {"button": res, "telemetry": sense}

        if name == "core_u_capture_transient":
            dt_ms = int(args.get("dt_ms", 2))
            samples = int(args.get("samples", 150))
            trigger = str(args.get("trigger", "none")).lower()
            wait_btn = bool(args.get("wait_for_button", False))
            btn_timeout_ms = int(args.get("button_timeout_ms", 15000))
            save_name = args.get("save_name")
            include_samples = bool(args.get("include_samples", True))

            if not (1 <= dt_ms <= 50):
                raise ValueError("dt_ms must be 1..50")
            if not (10 <= samples <= 150):
                raise ValueError("samples must be 10..150")

            if trigger in ("none", "idle"):
                trig_cmd = trigger.upper()
            elif trigger in ("fan", "servo", "led"):
                if "trigger_value" not in args:
                    raise ValueError(f"trigger_value is required when trigger='{trigger}'")
                tv = int(args["trigger_value"])
                trig_cmd = f"{trigger.upper()} {tv}"
            else:
                raise ValueError(f"Unsupported trigger: {trigger}")

            info = self.tx.command("PING")
            btn_res: Optional[Dict[str, Any]] = None
            if wait_btn:
                btn_res = self.tx.command(
                    f"WAITBTN {btn_timeout_ms}", timeout_s=(btn_timeout_ms / 1000.0) + 3.0
                )
                if not btn_res.get("pressed"):
                    return {"ok": False, "reason": "button_timeout", "button_trigger": btn_res}

            cap_timeout = (dt_ms * samples) / 1000.0 + 4.0
            cap = self.tx.command(f"CAP {dt_ms} {samples} {trig_cmd}", timeout_s=cap_timeout)
            if not cap.get("ok"):
                raise RuntimeError(f"Firmware CAP failed: {cap}")

            pre = int(cap.get("pre", 0))
            vbus = cap.get("vbus", [])
            ibus = cap.get("ibus", [])
            flags = cap.get("flags", [])
            vbus_min = int(cap.get("vbus_min_mv", 0))
            vbus_max = int(cap.get("vbus_max_mv", 0))
            vbus_min_idx = int(cap.get("vbus_min_idx", 0))
            ibus_peak = int(cap.get("ibus_peak_ma", 0))
            ibus_peak_idx = int(cap.get("ibus_peak_idx", 0))
            pre_vbus_avg = round(sum(vbus[:pre]) / pre, 1) if pre > 0 else (vbus[0] if vbus else 0)
            pre_ibus_avg = round(sum(ibus[:pre]) / pre, 1) if pre > 0 else (ibus[0] if ibus else 0)

            summary = {
                "window_ms": dt_ms * samples,
                "pre_trigger_vbus_mv": pre_vbus_avg,
                "pre_trigger_ibus_ma": pre_ibus_avg,
                "vbus_min_mv": vbus_min,
                "vbus_sag_mv": round(pre_vbus_avg - vbus_min, 1),
                "vbus_min_time_ms": (vbus_min_idx - pre) * dt_ms,
                "vbus_max_mv": vbus_max,
                "ibus_peak_ma": ibus_peak,
                "ibus_peak_time_ms": (ibus_peak_idx - pre) * dt_ms,
                "vdd_min_mv": int(cap.get("vdd_min_mv", 0)),
                "vdd_max_mv": int(cap.get("vdd_max_mv", 0)),
                "uvlo_margin_low": vbus_min < 4020,
                "btn_active_samples": sum(1 for f in flags if f & 0x01),
            }

            full_payload: Dict[str, Any] = {
                "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "board": info,
                "button_trigger": btn_res,
                "summary": summary,
                "capture": cap,
            }

            if save_name:
                full_payload["saved_json"] = save_result_json(str(save_name), full_payload)
                full_payload["saved_svg"] = save_oscilloscope_svg(str(save_name), full_payload)

            if not include_samples:
                trimmed = dict(full_payload)
                trimmed["capture"] = {k: v for k, v in cap.items() if k not in ("vbus", "ibus", "flags")}
                return trimmed

            return full_payload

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
                            "content": [{"type": "text", "text": json.dumps(out, indent=2, ensure_ascii=False)}],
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
    print(f"=== CORE-U v3 MCP Server Self-Test (v{SERVER_VERSION}) ===")
    ports = app.call_tool("core_u_detect_ports", {})
    print("1) core_u_detect_ports:", json.dumps({"updi_port": ports["updi_port"], "uart_port": ports["uart_port"]}))
    updi = app.call_tool("core_u_updi_info", {"read_fuses": True})
    print("2) core_u_updi_info   :", json.dumps({"device_id": updi["device_id"], "BODCFG": updi["fuses"].get("BODCFG")}))
    info = app.call_tool("core_u_info", {})
    print("3) core_u_info (CH1)  :", json.dumps(info, ensure_ascii=False))
    sense = app.call_tool("core_u_sense", {})
    print("4) core_u_sense (CH1) :", json.dumps(sense, ensure_ascii=False))
    cap = app.call_tool(
        "core_u_capture_transient",
        {"dt_ms": 2, "samples": 30, "trigger": "none", "include_samples": False},
    )
    print("5) mini-oscilloscope  :", json.dumps(cap["summary"], ensure_ascii=False))
    print("=== SELF-TEST PASSED ===")


def main() -> None:
    parser = argparse.ArgumentParser(description="ADX CORE-U v3 Dual-Channel STDIO MCP Server (v2)")
    parser.add_argument(
        "--port",
        default=os.environ.get("CORE_U_PORT", "auto"),
        help="CH1 UART port (e.g. COM26, /dev/ttyACM1, or 'auto')",
    )
    parser.add_argument(
        "--updi-port",
        default=os.environ.get("CORE_U_UPDI_PORT", "auto"),
        help="CH0 SerialUPDI port (e.g. COM25, /dev/ttyACM0, or 'auto')",
    )
    parser.add_argument("--baud", type=int, default=DEFAULT_BAUD)
    parser.add_argument(
        "--remote",
        default=os.environ.get("CORE_U_REMOTE", ""),
        help="Remote core_u_bridge.py base URL (e.g. http://192.168.1.50:8765)",
    )
    parser.add_argument(
        "--remote-token",
        default=os.environ.get("CORE_U_BRIDGE_TOKEN", ""),
        help="Optional Bearer token for --remote bridge",
    )
    parser.add_argument(
        "--device-id",
        default=os.environ.get("CORE_U_DEVICE_ID", "default"),
        help="Target device_id on --remote bridge (default: 'default')",
    )
    parser.add_argument("--mock", action="store_true", help="Run offline mock hardware (both CH0 and CH1)")
    parser.add_argument("--self-test", action="store_true", help="Run quick dual-channel self-test and exit")
    args = parser.parse_args()

    if args.mock:
        state = MockHardwareState()
        tx: Any = MockCoreUTransport(state)
        updi: Any = MockUpdiController(state)
        port_label = "MOCK_UART"
    elif args.remote:
        client = RemoteBridgeClient(
            base_url=args.remote,
            token=args.remote_token or None,
            device_id=args.device_id,
        )
        tx = RemoteCoreUTransport(client)
        updi = RemoteUpdiController(client)
        port_label = f"remote:{client.base_url}"
    else:
        tx = SerialCoreUTransport(args.port, baud=args.baud)
        updi = SerialUpdiController(args.updi_port)
        port_label = args.port

    app = CoreUMcpApp(tx, updi, port_label)
    try:
        if args.self_test:
            run_self_test(app)
        else:
            run_stdio_server(app)
    finally:
        tx.close()


if __name__ == "__main__":
    main()
