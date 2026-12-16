#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

ADX CORE-U v3 Field Edge Bridge (HTTP JSON -> CH0 SerialUPDI + CH1 UART, v0.1.0)

Zero third-party web framework dependencies — requires only Python 3 stdlib + pyserial (+ pymcuprog for CH0 UPDI).
Designed as a thin, stateless, OS-independent hardware bridge that runs on the field host
(Windows 11 PC / industrial N100 / Raspberry Pi) physically connected to CORE-U v3 via USB,
while AI agents, MCP server logic, and avr-gcc builds run safely on a separate machine over LAN/VPN.

Endpoints (v1, multi-device ready via {device_id}, default="default"):
  GET  /v1/health
  GET  /v1/devices
  GET  /v1/devices/{device_id}/ports
  POST /v1/devices/{device_id}/uart/command   {"cmd": "SENSE", "timeout_s": 2.0}
  POST /v1/devices/{device_id}/uart/read_raw  {"duration_ms": 1500, "send_text": null, "max_lines": 50}
  POST /v1/devices/{device_id}/uart/flush     {}
  POST /v1/devices/{device_id}/updi/ping      {}
  POST /v1/devices/{device_id}/updi/fuses     {}
  POST /v1/devices/{device_id}/updi/flash     {"filename": "fw.hex", "hex_content": "...", "erase": true, "verify": true}

Usage:
  # Run on Windows 11 / Linux / Raspberry Pi (auto-discovers CH342K CH0 + CH1)
  python core_u_bridge.py --host 0.0.0.0 --port 8765

  # With optional Bearer token authentication
  python core_u_bridge.py --host 0.0.0.0 --port 8765 --token my-secret-token

  # Explicit serial ports
  python core_u_bridge.py --uart-port COM26 --updi-port COM25

  # Offline mock mode (for loopback testing without hardware)
  python core_u_bridge.py --mock --host 127.0.0.1 --port 8765
"""

import argparse
import datetime
import hmac
import http.server
import json
import os
import pathlib
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from typing import Any, Dict, List, Optional, Tuple

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None


BRIDGE_NAME = "adx-core-u-bridge"
BRIDGE_VERSION = "0.1.0"
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8765
DEFAULT_BAUD = 115200
MAX_BODY_BYTES = 1024 * 1024  # 1 MiB (Intel HEX for ATtiny1616 is typically < 50 KiB)


def log_msg(msg: str) -> None:
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    sys.stderr.write(f"[{ts}][{BRIDGE_NAME}] {msg}\n")
    sys.stderr.flush()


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
        raise RuntimeError("pyserial is not installed on bridge host. Run: python -m pip install pyserial")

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


def validate_intel_hex(hex_content: str) -> None:
    """Basic sanity check that payload is non-empty Intel HEX text."""
    lines = [ln.strip() for ln in hex_content.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("hex_content is empty")
    if len(hex_content.encode("utf-8")) > 512 * 1024:
        raise ValueError("hex_content exceeds 512 KiB safety limit")
    for idx, ln in enumerate(lines[:50], start=1):
        if not ln.startswith(":") or not re.fullmatch(r":[0-9A-Fa-f]+", ln):
            raise ValueError(f"Invalid Intel HEX syntax at line {idx}")


class HardwareDeviceAdapter:
    """Local USB-attached CORE-U v3 adapter (CH0 UPDI + CH1 UART) with thread-safe lock."""

    def __init__(
        self,
        device_id: str = "default",
        uart_port: str = "auto",
        updi_port: str = "auto",
        baud: int = DEFAULT_BAUD,
        timeout: float = 2.0,
    ) -> None:
        self.device_id = device_id
        self.uart_configured = uart_port
        self.updi_configured = updi_port
        self.uart_resolved: Optional[str] = None if uart_port.lower() == "auto" else uart_port
        self.updi_resolved: Optional[str] = None if updi_port.lower() == "auto" else updi_port
        self.baud = baud
        self.timeout = timeout
        self._ser: Optional[Any] = None
        self.lock = threading.Lock()

    def close(self) -> None:
        with self.lock:
            self._close_uart_unlocked()

    def _close_uart_unlocked(self) -> None:
        if self._ser is not None:
            try:
                self._ser.close()
            except Exception:
                pass
            self._ser = None

    def summary(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "uart_configured": self.uart_configured,
            "uart_port": self.uart_resolved,
            "updi_configured": self.updi_configured,
            "updi_port": self.updi_resolved,
            "mock": False,
        }

    def detect_ports(self) -> Dict[str, Any]:
        with self.lock:
            info = detect_ch342_ports()
            if self.updi_configured.lower() == "auto" and info.get("updi_port"):
                self.updi_resolved = info["updi_port"]
            if self.uart_configured.lower() == "auto" and info.get("uart_port"):
                self.uart_resolved = info["uart_port"]
            return info

    def _discover_uart_unlocked(self, allow_hwid_fallback: bool = False) -> str:
        if serial is None:
            raise RuntimeError("pyserial is not installed on bridge host. Run: python -m pip install pyserial")
        info = detect_ch342_ports()
        ch1_hint = info.get("uart_port")
        ch0_hint = info.get("updi_port")

        ports = list(serial.tools.list_ports.comports())
        ports.sort(
            key=lambda p: (
                0 if p.device == ch1_hint else 1,
                0 if ("CH342" in (p.description or "").upper() or "1A86" in (p.hwid or "").upper()) else 1,
                p.device,
            )
        )
        for p in ports:
            if ch0_hint and p.device == ch0_hint:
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
                            log_msg(f"[{self.device_id}] Auto-discovered CH1 UART on {p.device} ({p.description})")
                            return p.device
            except Exception:
                continue

        if allow_hwid_fallback and ch1_hint:
            log_msg(f"[{self.device_id}] Using CH342 CH1 HWID hint {ch1_hint} (Pattern A / non-MCP firmware active)")
            return ch1_hint

        found = [f"{p.device} ({p.description})" for p in ports]
        raise RuntimeError(
            f"Could not auto-discover CORE-U v3 MCP firmware on CH1 UART. Checked ports: {found}"
        )

    def _ensure_uart_open_unlocked(self, allow_hwid_fallback: bool = False) -> Any:
        if serial is None:
            raise RuntimeError("pyserial is not installed on bridge host. Run: python -m pip install pyserial")
        if self._ser is not None and self._ser.is_open:
            return self._ser
        if not self.uart_resolved:
            self.uart_resolved = self._discover_uart_unlocked(allow_hwid_fallback=allow_hwid_fallback)
        try:
            self._ser = serial.Serial(
                self.uart_resolved,
                self.baud,
                timeout=self.timeout,
                write_timeout=self.timeout,
            )
        except PermissionError as e:
            raise PermissionError(
                f"Cannot open CH1 UART port '{self.uart_resolved}': port is busy or in use by another application ({e})"
            ) from e
        time.sleep(0.05)
        self._ser.reset_input_buffer()
        return self._ser

    def uart_flush(self) -> Dict[str, Any]:
        with self.lock:
            if self._ser is not None and self._ser.is_open:
                try:
                    self._ser.reset_input_buffer()
                except Exception:
                    pass
            return {"ok": True, "port": self.uart_resolved}

    def uart_command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        with self.lock:
            last_err: Optional[Exception] = None
            effective_timeout = float(timeout_s) if timeout_s is not None else self.timeout
            for attempt in range(2):
                try:
                    s = self._ensure_uart_open_unlocked(allow_hwid_fallback=False)
                    s.timeout = effective_timeout
                    s.reset_input_buffer()
                    s.write((cmd.strip() + "\n").encode("ascii"))
                    s.flush()
                    raw = s.readline().decode("utf-8", errors="replace").strip()
                    s.timeout = self.timeout
                    if not raw:
                        raise TimeoutError(
                            f"Timeout ({effective_timeout:.1f}s) waiting for reply to '{cmd}' on {self.uart_resolved}"
                        )
                    return json.loads(raw)
                except PermissionError:
                    raise
                except Exception as e:
                    last_err = e
                    self._close_uart_unlocked()
                    if self.uart_configured.lower() == "auto":
                        self.uart_resolved = None
                    if attempt == 0:
                        time.sleep(0.15)
            if isinstance(last_err, TimeoutError):
                raise TimeoutError(f"Serial command '{cmd}' timed out: {last_err}") from last_err
            raise RuntimeError(f"Serial command '{cmd}' failed: {last_err}")

    def uart_read_raw(
        self, duration_ms: int = 1500, send_text: Optional[str] = None, max_lines: int = 50
    ) -> Dict[str, Any]:
        with self.lock:
            s = self._ensure_uart_open_unlocked(allow_hwid_fallback=True)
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
                "port": self.uart_resolved,
                "duration_ms": int((time.monotonic() - t0) * 1000),
                "line_count": len(lines),
                "lines": lines,
            }

    def _get_updi_port_unlocked(self) -> str:
        if self.updi_resolved:
            return self.updi_resolved
        info = detect_ch342_ports()
        if not info.get("updi_port"):
            raise RuntimeError(
                f"Could not auto-discover CH342 CH0 (UPDI) port. Detected ports: {info.get('ports')}"
            )
        self.updi_resolved = info["updi_port"]
        return self.updi_resolved

    def _pymcuprog_cmd(self) -> List[str]:
        exe = shutil.which("pymcuprog")
        if exe:
            return [exe]
        return [sys.executable, "-m", "pymcuprog.pymcuprog"]

    def _run_pymcuprog_unlocked(self, sub_args: List[str], timeout_s: float = 30.0) -> Tuple[int, str, str, int]:
        port = self._get_updi_port_unlocked()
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

    def updi_ping(self) -> Dict[str, Any]:
        with self.lock:
            rc, out, err, ms = self._run_pymcuprog_unlocked(["ping"], timeout_s=15.0)
            combined = "\n".join(x for x in (out, err) if x)
            m = re.search(r"Ping response:\s*([0-9A-Fa-f]+)", combined)
            if rc != 0 or not m:
                if self.updi_configured.lower() == "auto":
                    self.updi_resolved = None
                raise RuntimeError(f"UPDI ping failed (rc={rc}): {combined}")
            return {
                "ok": True,
                "updi_port": self.updi_resolved,
                "device": "attiny1616",
                "device_id": m.group(1).upper(),
                "elapsed_ms": ms,
            }

    def updi_read_fuses(self) -> Dict[str, Any]:
        with self.lock:
            rc, out, err, ms = self._run_pymcuprog_unlocked(["read", "-m", "fuses"], timeout_s=20.0)
            combined = "\n".join(x for x in (out, err) if x)
            if rc != 0:
                raise RuntimeError(f"UPDI read fuses failed (rc={rc}): {combined}")
            m = re.search(r"0x001280:\s*([0-9A-Fa-f ]+)", combined)
            if not m:
                raise RuntimeError(f"Could not parse fuse table from output: {combined}")
            fuse_bytes = [int(tok, 16) for tok in m.group(1).strip().split()]
            return {
                "ok": True,
                "updi_port": self.updi_resolved,
                "elapsed_ms": ms,
                "fuses": decode_attiny1616_fuses(fuse_bytes),
            }

    def updi_flash_hex_content(
        self, filename: str, hex_content: str, erase: bool = True, verify: bool = True
    ) -> Dict[str, Any]:
        validate_intel_hex(hex_content)
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", pathlib.Path(filename or "firmware.hex").name)
        if not safe_name.lower().endswith(".hex"):
            safe_name += ".hex"

        with self.lock:
            with tempfile.TemporaryDirectory(prefix="core_u_bridge_") as tmpdir:
                tmp_hex = pathlib.Path(tmpdir) / safe_name
                tmp_hex.write_text(hex_content, encoding="utf-8")
                args = ["write", "-f", str(tmp_hex)]
                if erase:
                    args.append("--erase")
                if verify:
                    args.append("--verify")
                rc, out, err, ms = self._run_pymcuprog_unlocked(args, timeout_s=45.0)
                combined = "\n".join(x for x in (out, err) if x)
                if rc != 0:
                    raise RuntimeError(f"UPDI flash failed (rc={rc}): {combined}")
                return {
                    "ok": True,
                    "updi_port": self.updi_resolved,
                    "filename": safe_name,
                    "hex_bytes": len(hex_content.encode("utf-8")),
                    "erase": erase,
                    "verify": verify,
                    "flash_elapsed_ms": ms,
                    "log": combined,
                }


class MockDeviceAdapter:
    """Offline mock bridge adapter for loopback tests without physical CORE-U hardware."""

    def __init__(self, device_id: str = "default") -> None:
        self.device_id = device_id
        self.uart_resolved = "BRIDGE_MOCK_UART"
        self.updi_resolved = "BRIDGE_MOCK_UPDI"
        self.t0 = time.monotonic()
        self.fw_kind = "agent"
        self.led = 16
        self.mode = "idle"
        self.servo_en = False
        self.servo_deg = 90
        self.fan_pct = 0
        self.btn_count = 0
        self.flash_count = 0
        self.lock = threading.Lock()

    def close(self) -> None:
        pass

    def summary(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "uart_configured": "mock",
            "uart_port": self.uart_resolved,
            "updi_configured": "mock",
            "updi_port": self.updi_resolved,
            "mock": True,
        }

    def detect_ports(self) -> Dict[str, Any]:
        return {
            "ok": True,
            "updi_port": self.updi_resolved,
            "uart_port": self.uart_resolved,
            "ports": [
                {
                    "device": self.updi_resolved,
                    "description": "Mock Bridge CH342 CH0 (UPDI)",
                    "hwid": "MOCK:MI_00",
                    "is_ch342": True,
                    "role_hint": "CH0_UPDI",
                },
                {
                    "device": self.uart_resolved,
                    "description": "Mock Bridge CH342 CH1 (UART)",
                    "hwid": "MOCK:MI_02",
                    "is_ch342": True,
                    "role_hint": "CH1_UART",
                },
            ],
        }

    def uart_flush(self) -> Dict[str, Any]:
        return {"ok": True, "port": self.uart_resolved}

    def uart_read_raw(
        self, duration_ms: int = 1500, send_text: Optional[str] = None, max_lines: int = 50
    ) -> Dict[str, Any]:
        del send_text, max_lines
        with self.lock:
            if self.fw_kind == "hang":
                return {"ok": True, "port": self.uart_resolved, "duration_ms": duration_ms, "line_count": 0, "lines": []}
            if self.fw_kind == "beacon":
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
                    "port": self.uart_resolved,
                    "duration_ms": duration_ms,
                    "line_count": len(lines),
                    "lines": lines,
                }
            return {"ok": True, "port": self.uart_resolved, "duration_ms": duration_ms, "line_count": 0, "lines": []}

    def uart_command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        del timeout_s
        with self.lock:
            if self.fw_kind == "hang":
                raise TimeoutError("Mock MCU is intentionally hung (CH1 UART unresponsive)")
            if self.fw_kind != "agent":
                raise TimeoutError(f"Mock MCU is running Pattern A firmware '{self.fw_kind}', not MCP agent FW")

            c = cmd.strip().upper()
            if c == "PING":
                return {
                    "ok": True,
                    "fw": "core-u-v3-mcp",
                    "ver": "2.0.0-bridge-mock",
                    "mcu": "attiny1616",
                    "mhz": 10,
                    "cap_max": 150,
                }
            if c == "BTN_RESET":
                self.btn_count = 0
                return {"ok": True, "btn_count": 0}
            if c == "WAITBTN" or c.startswith("WAITBTN "):
                self.btn_count += 1
                return {"ok": True, "pressed": True, "already_down": False, "wait_ms": 120, "btn_count": self.btn_count}
            if c.startswith("CAP "):
                parts = c.split()
                dt_ms = int(parts[1])
                n = int(parts[2])
                trig = parts[3].lower() if len(parts) > 3 else "none"
                trig_val = int(parts[4]) if len(parts) > 4 else 0
                pre = 0 if trig == "none" else min(5, n - 1)
                if trig == "fan":
                    self.mode = "fan"
                    self.fan_pct = trig_val
                elif trig == "idle":
                    self.mode = "idle"
                elif trig == "servo":
                    self.mode = "servo"
                    self.servo_en = True
                    self.servo_deg = trig_val
                elif trig == "led":
                    self.led = trig_val
                vbus = [5110 if i < pre else 5060 for i in range(n)]
                ibus = [12 if i < pre else 210 for i in range(n)]
                flags = [0 for _ in range(n)]
                return {
                    "ok": True,
                    "dt_ms": dt_ms,
                    "n": n,
                    "pre": pre,
                    "trigger": trig,
                    "trig_val": trig_val,
                    "elapsed_ms": dt_ms * n,
                    "vbus_min_mv": min(vbus),
                    "vbus_max_mv": max(vbus),
                    "vbus_min_idx": pre if n > pre else 0,
                    "ibus_peak_ma": max(ibus),
                    "ibus_peak_idx": pre if n > pre else 0,
                    "vdd_min_mv": 3290,
                    "vdd_max_mv": 3290,
                    "vbus": vbus,
                    "ibus": ibus,
                    "flags": flags,
                }
            if c.startswith("LED "):
                self.led = int(c.split()[1])
                return {"ok": True, "led": self.led}
            if c == "MODE IDLE":
                self.mode = "idle"
                self.servo_en = False
                self.fan_pct = 0
                return {"ok": True, "mode": "idle"}
            if c == "SERVO OFF":
                self.servo_en = False
                if self.mode == "servo":
                    self.mode = "idle"
                return {"ok": True, "mode": self.mode, "servo_en": False}
            if c.startswith("SERVO "):
                deg = int(c.split()[1])
                self.mode = "servo"
                self.servo_en = True
                self.servo_deg = deg
                return {"ok": True, "mode": "servo", "servo_en": True, "servo_deg": deg, "pulse_us": 600 + deg * 10}
            if c.startswith("FAN "):
                pct = int(c.split()[1])
                self.mode = "fan"
                self.fan_pct = pct
                return {"ok": True, "mode": "fan", "fan_pct": pct}
            if c == "SENSE":
                up_ms = int((time.monotonic() - self.t0) * 1000)
                ibus = 12 + (self.led * 4) // 255
                fg_hz = int(self.fan_pct * 2.85) if (self.mode == "fan" and self.fan_pct > 0) else 0
                if fg_hz:
                    ibus += int(self.fan_pct * 2.1)
                return {
                    "ok": True,
                    "uptime_ms": up_ms,
                    "vdd_mv": 3290,
                    "vbus_mv": 5115 - int(ibus * 0.07),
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
                    "btn_pressed": False,
                    "btn_count": self.btn_count,
                }
            return {"ok": False, "err": "unknown_cmd"}

    def updi_ping(self) -> Dict[str, Any]:
        return {
            "ok": True,
            "updi_port": self.updi_resolved,
            "device": "attiny1616",
            "device_id": "1E9421",
            "elapsed_ms": 45,
        }

    def updi_read_fuses(self) -> Dict[str, Any]:
        raw = [0x00, 0x00, 0x02, 0xFF, 0x00, 0xF6, 0x07, 0x00, 0x00]
        return {
            "ok": True,
            "updi_port": self.updi_resolved,
            "elapsed_ms": 60,
            "fuses": decode_attiny1616_fuses(raw),
        }

    def updi_flash_hex_content(
        self, filename: str, hex_content: str, erase: bool = True, verify: bool = True
    ) -> Dict[str, Any]:
        validate_intel_hex(hex_content)
        with self.lock:
            name_lo = (filename or "").lower()
            if "hang" in name_lo:
                self.fw_kind = "hang"
            elif "beacon" in name_lo:
                self.fw_kind = "beacon"
            else:
                self.fw_kind = "agent"
                self.mode = "idle"
                self.fan_pct = 0
            self.flash_count += 1
            return {
                "ok": True,
                "updi_port": self.updi_resolved,
                "filename": filename,
                "hex_bytes": len(hex_content.encode("utf-8")),
                "erase": erase,
                "verify": verify,
                "flash_elapsed_ms": 120,
                "simulated_fw_kind": self.fw_kind,
            }


class BridgeServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(
        self,
        server_address: Tuple[str, int],
        devices: Dict[str, Any],
        token: Optional[str] = None,
    ) -> None:
        self.devices = devices
        self.token = token
        self.started_at = time.monotonic()
        super().__init__(server_address, BridgeRequestHandler)


class BridgeRequestHandler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        # Suppress default noisy BaseHTTPRequestHandler stderr logging; we emit structured audit logs.
        del format, args

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        body = (json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def _check_auth(self) -> bool:
        expected = self.server.token  # type: ignore[attr-defined]
        if not expected:
            return True
        auth = self.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            supplied = auth[7:].strip()
            if hmac.compare_digest(supplied, expected):
                return True
        x_tok = self.headers.get("X-Auth-Token", "").strip()
        if x_tok and hmac.compare_digest(x_tok, expected):
            return True
        self._send_json(401, {"ok": False, "error": "Unauthorized: invalid or missing bridge token", "error_type": "PermissionError"})
        return False

    def _read_json_body(self) -> Dict[str, Any]:
        cl = int(self.headers.get("Content-Length", "0") or "0")
        if cl < 0 or cl > MAX_BODY_BYTES:
            raise ValueError(f"Request body too large ({cl} bytes, max {MAX_BODY_BYTES})")
        if cl == 0:
            return {}
        raw = self.rfile.read(cl)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object")
        return data

    def _get_device(self, device_id: str) -> Any:
        devices: Dict[str, Any] = self.server.devices  # type: ignore[attr-defined]
        if device_id in devices:
            return devices[device_id]
        raise KeyError(f"Unknown device_id '{device_id}'. Available: {list(devices.keys())}")

    def _handle_exception(self, e: Exception, method: str, path: str, t0: float) -> None:
        elapsed_ms = int((time.monotonic() - t0) * 1000)
        client_ip = self.client_address[0]
        err_type = type(e).__name__
        if isinstance(e, KeyError):
            status = 404
        elif isinstance(e, (ValueError, json.JSONDecodeError)):
            status = 400
        elif isinstance(e, PermissionError):
            status = 409
        elif isinstance(e, TimeoutError):
            status = 504
        else:
            status = 500
        log_msg(f"{client_ip} {method} {path} -> {status} ({elapsed_ms} ms) {err_type}: {e}")
        self._send_json(status, {"ok": False, "error": str(e), "error_type": err_type})

    def do_GET(self) -> None:
        t0 = time.monotonic()
        path = urllib.parse.urlsplit(self.path).path.rstrip("/") or "/"
        client_ip = self.client_address[0]
        try:
            if path == "/v1/health":
                srv: BridgeServer = self.server  # type: ignore[assignment]
                payload = {
                    "ok": True,
                    "bridge": BRIDGE_NAME,
                    "version": BRIDGE_VERSION,
                    "hostname": socket.gethostname(),
                    "os": f"{platform.system()} {platform.release()}",
                    "auth_required": bool(srv.token),
                    "uptime_s": round(time.monotonic() - srv.started_at, 1),
                    "devices": list(srv.devices.keys()),
                }
                self._send_json(200, payload)
                return

            if not self._check_auth():
                return

            if path == "/v1/devices":
                srv = self.server  # type: ignore[assignment]
                dev_list = [dev.summary() for dev in srv.devices.values()]
                self._send_json(200, {"ok": True, "data": {"devices": dev_list}})
                return

            m = re.fullmatch(r"/v1/devices/([^/]+)/ports", path)
            if m:
                dev = self._get_device(urllib.parse.unquote(m.group(1)))
                res = dev.detect_ports()
                elapsed_ms = int((time.monotonic() - t0) * 1000)
                log_msg(f"{client_ip} GET {path} -> 200 ({elapsed_ms} ms) updi={res.get('updi_port')} uart={res.get('uart_port')}")
                self._send_json(
                    200,
                    {"ok": True, "data": res, "uart_port": dev.uart_resolved, "updi_port": dev.updi_resolved},
                )
                return

            self._send_json(404, {"ok": False, "error": f"Not found: {path}", "error_type": "NotFound"})
        except Exception as e:
            self._handle_exception(e, "GET", path, t0)

    def do_POST(self) -> None:
        t0 = time.monotonic()
        path = urllib.parse.urlsplit(self.path).path.rstrip("/") or "/"
        client_ip = self.client_address[0]
        try:
            if not self._check_auth():
                return

            m = re.fullmatch(r"/v1/devices/([^/]+)/(uart|updi)/([a-z_]+)", path)
            if not m:
                self._send_json(404, {"ok": False, "error": f"Not found: {path}", "error_type": "NotFound"})
                return

            dev_id = urllib.parse.unquote(m.group(1))
            channel = m.group(2)
            action = m.group(3)
            dev = self._get_device(dev_id)
            body = self._read_json_body()

            audit_detail = ""
            if channel == "uart" and action == "command":
                cmd = str(body.get("cmd", "")).strip()
                if not cmd:
                    raise ValueError("'cmd' is required")
                timeout_s = body.get("timeout_s")
                audit_detail = f"cmd={cmd!r}"
                res = dev.uart_command(cmd, timeout_s=float(timeout_s) if timeout_s is not None else None)
            elif channel == "uart" and action == "read_raw":
                duration_ms = int(body.get("duration_ms", 1500))
                send_text = body.get("send_text")
                max_lines = int(body.get("max_lines", 50))
                audit_detail = f"duration_ms={duration_ms}"
                res = dev.uart_read_raw(
                    duration_ms=duration_ms,
                    send_text=str(send_text) if send_text is not None else None,
                    max_lines=max_lines,
                )
            elif channel == "uart" and action == "flush":
                res = dev.uart_flush()
            elif channel == "updi" and action == "ping":
                res = dev.updi_ping()
            elif channel == "updi" and action == "fuses":
                res = dev.updi_read_fuses()
            elif channel == "updi" and action == "flash":
                hex_content = body.get("hex_content")
                if not isinstance(hex_content, str):
                    raise ValueError("'hex_content' (string) is required")
                filename = str(body.get("filename", "firmware.hex"))
                erase = bool(body.get("erase", True))
                verify = bool(body.get("verify", True))
                audit_detail = f"file={filename} bytes={len(hex_content)}"
                res = dev.updi_flash_hex_content(filename, hex_content, erase=erase, verify=verify)
            else:
                self._send_json(404, {"ok": False, "error": f"Unknown action: {channel}/{action}", "error_type": "NotFound"})
                return

            elapsed_ms = int((time.monotonic() - t0) * 1000)
            log_msg(f"{client_ip} POST {path} ({audit_detail}) -> 200 ({elapsed_ms} ms)")
            self._send_json(
                200,
                {"ok": True, "data": res, "uart_port": dev.uart_resolved, "updi_port": dev.updi_resolved},
            )
        except Exception as e:
            self._handle_exception(e, "POST", path, t0)


def build_server(
    host: str = DEFAULT_HOST,
    port: int = DEFAULT_PORT,
    uart_port: str = "auto",
    updi_port: str = "auto",
    baud: int = DEFAULT_BAUD,
    device_id: str = "default",
    token: Optional[str] = None,
    mock: bool = False,
) -> BridgeServer:
    adapter: Any
    if mock:
        adapter = MockDeviceAdapter(device_id=device_id)
    else:
        adapter = HardwareDeviceAdapter(
            device_id=device_id,
            uart_port=uart_port,
            updi_port=updi_port,
            baud=baud,
        )
    return BridgeServer((host, port), devices={device_id: adapter}, token=token or None)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="ADX CORE-U v3 Field Edge Bridge (HTTP JSON -> CH0 SerialUPDI + CH1 UART)"
    )
    parser.add_argument("--host", default=os.environ.get("CORE_U_BRIDGE_HOST", DEFAULT_HOST), help="Bind host (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("CORE_U_BRIDGE_PORT", str(DEFAULT_PORT))), help="Listen TCP port (default: 8765)")
    parser.add_argument("--uart-port", default=os.environ.get("CORE_U_PORT", "auto"), help="CH1 UART port (e.g. COM26, /dev/ttyACM1, or 'auto')")
    parser.add_argument("--updi-port", default=os.environ.get("CORE_U_UPDI_PORT", "auto"), help="CH0 SerialUPDI port (e.g. COM25, /dev/ttyACM0, or 'auto')")
    parser.add_argument("--baud", type=int, default=DEFAULT_BAUD)
    parser.add_argument("--device-id", default=os.environ.get("CORE_U_DEVICE_ID", "default"), help="Logical device ID (default: 'default')")
    parser.add_argument("--token", default=os.environ.get("CORE_U_BRIDGE_TOKEN", ""), help="Optional Bearer token for API authentication")
    parser.add_argument("--mock", action="store_true", help="Run with mock hardware adapter (for testing)")
    args = parser.parse_args()

    srv = build_server(
        host=args.host,
        port=args.port,
        uart_port=args.uart_port,
        updi_port=args.updi_port,
        baud=args.baud,
        device_id=args.device_id,
        token=args.token or None,
        mock=args.mock,
    )
    bind_host, bind_port = srv.server_address[:2]
    log_msg(
        f"Listening on http://{bind_host}:{bind_port} "
        f"(device_id={args.device_id}, uart={args.uart_port}, updi={args.updi_port}, "
        f"auth={'enabled' if args.token else 'disabled'}, mock={args.mock})"
    )
    if not args.mock:
        try:
            info = srv.devices[args.device_id].detect_ports()
            log_msg(f"Initial port scan: CH0(UPDI)={info.get('updi_port')} CH1(UART)={info.get('uart_port')}")
        except Exception as e:
            log_msg(f"Initial port scan warning: {e}")

    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        log_msg("Shutting down...")
    finally:
        srv.server_close()
        for dev in srv.devices.values():
            dev.close()


if __name__ == "__main__":
    main()
