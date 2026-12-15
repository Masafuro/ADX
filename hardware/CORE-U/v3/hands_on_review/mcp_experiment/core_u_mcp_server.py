#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

ADX CORE-U v3 Hardware-in-the-Loop MCP Server (STDIO JSON-RPC 2.0, v0.2.0)

Zero third-party MCP SDK dependencies — requires only Python 3 stdlib + pyserial.
Works directly with Antigravity (Windows/Linux/macOS) via mcp_config.json.

v0.2.0 additions:
  - Mini Power Oscilloscope (`core_u_capture_transient`): 1..50 ms x up to 150 samples
    of live VBUS (mV), IBUS (mA), VDD min/max, and digital flags (BTN/FG/PWM),
    with automatic JSON + CUD-colored SVG oscilloscope chart export.
  - External Button support (`core_u_wait_button`, PC3 / CN1001 Pin 12, e.g. M5 Button Unit)
    plus physical button-triggered oscilloscope capture (`wait_for_button=true`).

Usage:
  # Run as MCP STDIO server (Windows example)
  python core_u_mcp_server.py --port COM26

  # Auto-discover CH342 UART port running core-u-v3-mcp firmware
  python core_u_mcp_server.py --port auto

  # Quick hardware connectivity self-test from PowerShell
  python core_u_mcp_server.py --port auto --self-test

  # Run in offline mock mode (for protocol & SVG testing without USB hardware)
  python core_u_mcp_server.py --mock --self-test
"""

import argparse
import datetime
import html
import json
import math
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
SERVER_VERSION = "0.2.0"
DEFAULT_BAUD = 115200
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
RESULTS_DIR = SCRIPT_DIR / "results"


def log_err(msg: str) -> None:
    sys.stderr.write(f"[{SERVER_NAME}] {msg}\n")
    sys.stderr.flush()


class MockCoreUTransport:
    """Offline mock transport for end-to-end MCP & mini-oscilloscope testing."""

    def __init__(self) -> None:
        self.t0 = time.monotonic()
        self.led = 16
        self.mode = "idle"
        self.servo_en = False
        self.servo_deg = 90
        self.fan_pct = 0
        self.btn_count = 0

    def close(self) -> None:
        pass

    def command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        del timeout_s
        c = cmd.strip().upper()
        if c == "PING":
            return {
                "ok": True,
                "fw": "core-u-v3-mcp",
                "ver": "0.2.0-mock",
                "mcu": "attiny1616",
                "mhz": 10,
                "cap_max": 150,
            }
        if c == "BTN_RESET":
            self.btn_count = 0
            return {"ok": True, "btn_count": 0}
        if c == "WAITBTN" or c.startswith("WAITBTN "):
            self.btn_count += 1
            return {
                "ok": True,
                "pressed": True,
                "already_down": False,
                "wait_ms": 250,
                "btn_count": self.btn_count,
            }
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

            vbus: List[int] = []
            ibus: List[int] = []
            flags: List[int] = []
            for i in range(n):
                if i < pre:
                    ib = 13
                    vb = 5435
                else:
                    t_post = (i - pre) * dt_ms
                    if trig in ("fan", "idle") and (trig == "idle" or trig_val > 0):
                        target_pct = 100 if trig == "idle" else trig_val
                        steady_i = 13 + int(target_pct * 2.55)
                        # Synthetic inrush spike decaying over ~60 ms
                        inrush = int(target_pct * 1.9 * math.exp(-t_post / 35.0))
                        ib = steady_i + inrush
                        vb = max(3050, 5435 - int(ib * 4.2))
                    elif trig == "servo":
                        inrush = int(140 * math.exp(-t_post / 45.0))
                        ib = 18 + inrush
                        vb = max(4600, 5435 - int(ib * 4.2))
                    else:
                        ib = 13 + (self.led * 4) // 255
                        vb = 5435 - int(ib * 4.2)
                vbus.append(vb)
                ibus.append(ib)
                fl = (1 if (pre <= i < pre + 8) else 0) | ((i % 4 < 2) << 1)
                flags.append(fl)

            vbus_min = min(vbus)
            ibus_peak = max(ibus)
            vdd_min = 3150 if vbus_min < 3400 else 3288
            return {
                "ok": True,
                "dt_ms": dt_ms,
                "n": n,
                "pre": pre,
                "elapsed_ms": dt_ms * n,
                "trigger": trig,
                "trig_val": trig_val,
                "vdd_min_mv": vdd_min,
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
            ibus = 13 + (self.led * 4) // 255
            fg_hz = 0
            if self.mode == "fan" and self.fan_pct > 0:
                fg_hz = int(self.fan_pct * 2.25)
                ibus += int(self.fan_pct * 2.6)
            elif self.mode == "servo" and self.servo_en:
                ibus += 45
            vbus = max(4200, 5435 - int(ibus * 4.2))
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
                "btn_pressed": False,
                "btn_count": self.btn_count,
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

    def command(self, cmd: str, timeout_s: Optional[float] = None) -> Dict[str, Any]:
        last_err: Optional[Exception] = None
        effective_timeout = timeout_s if timeout_s is not None else self.timeout
        for attempt in range(2):
            try:
                s = self._ensure_open()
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


def _safe_stem(save_name: str) -> str:
    safe = "".join(c if (c.isalnum() or c in "-_") else "_" for c in save_name).strip("_")
    return safe or "experiment"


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

    # Y1: VBUS (mV) — keep 5000 mV and min value nicely framed
    v_lo = min(min(vbus), 3600)
    v_hi = max(max(vbus), 5500)
    v_lo = int((v_lo // 200) * 200)
    v_hi = int(((v_hi + 199) // 200) * 200)
    v_span = max(200, v_hi - v_lo)

    # Y2: IBUS (mA)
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
        "  .axis { stroke: #9CA3AF; stroke-width: 1.2; }",
        "</style>",
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#FFFFFF"/>',
        f'<rect x="{ml}" y="{mt}" width="{pw}" height="{ph}" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1"/>',
    ]

    # Header title & metrics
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

    # Horizontal grid + Y1/Y2 ticks (5 divisions)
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

    # Vertical grid + X ticks (6 divisions)
    for k in range(7):
        frac = k / 6.0
        t_tick = t_min + frac * t_span
        x = sx(t_tick)
        lines.append(f'<line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{mt + ph}" class="grid"/>')
        lines.append(
            f'<text x="{x:.1f}" y="{mt + ph + 18}" text-anchor="middle" font-size="11" class="mono">{int(round(t_tick))}</text>'
        )

    # Reference lines: 5000 mV nominal & 3700 mV TPS259470 UVLO fall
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

    # Trigger line at t = 0 ms
    if pre > 0:
        x0 = sx(0)
        lines.append(
            f'<line x1="{x0:.1f}" y1="{mt}" x2="{x0:.1f}" y2="{mt + ph}" stroke="#111827" stroke-width="1.3" stroke-dasharray="4,3"/>'
        )
        lines.append(
            f'<text x="{x0 + 4:.1f}" y="{mt + 14}" font-size="10" class="mono" font-weight="700">TRIG t=0</text>'
        )

    # Button pressed indicator strip along bottom of plot
    if flags:
        step_w = max(2.0, pw / max(1, n - 1))
        for k, fl in enumerate(flags):
            if fl & 0x01:
                bx = sx(t_vals[k])
                lines.append(
                    f'<rect x="{bx:.1f}" y="{mt + ph - 8}" width="{step_w:.1f}" height="8" fill="#009E73" opacity="0.55"/>'
                )

    # Data traces (Okabe-Ito CUD palette: Blue for VBUS, Vermilion for IBUS)
    lines.append(
        f'<polyline fill="none" stroke="#0072B2" stroke-width="2.2" points="{v_pts}"/>'
    )
    lines.append(
        f'<polyline fill="none" stroke="#D55E00" stroke-width="2.0" points="{i_pts}"/>'
    )

    # Highlight VBUS min & IBUS peak markers
    vmin_idx = int(cap.get("vbus_min_idx", vbus.index(min(vbus))))
    ipk_idx = int(cap.get("ibus_peak_idx", ibus.index(max(ibus))))
    lines.append(
        f'<circle cx="{sx(t_vals[vmin_idx]):.1f}" cy="{sy_v(vbus[vmin_idx]):.1f}" r="4" fill="#0072B2" stroke="#FFFFFF" stroke-width="1.5"/>'
    )
    lines.append(
        f'<circle cx="{sx(t_vals[ipk_idx]):.1f}" cy="{sy_i(ibus[ipk_idx]):.1f}" r="4" fill="#D55E00" stroke="#FFFFFF" stroke-width="1.5"/>'
    )

    # Axis titles & legend
    lines.append(
        f'<text x="20" y="{mt + ph / 2:.1f}" transform="rotate(-90 20 {mt + ph / 2:.1f})" text-anchor="middle" font-size="12" font-weight="600" fill="#0072B2">VBUS (mV)</text>'
    )
    lines.append(
        f'<text x="{w - 18}" y="{mt + ph / 2:.1f}" transform="rotate(90 {w - 18} {mt + ph / 2:.1f})" text-anchor="middle" font-size="12" font-weight="600" fill="#D55E00">IBUS (mA)</text>'
    )
    lines.append(
        f'<text x="{ml + pw / 2:.1f}" y="{h - 14}" text-anchor="middle" font-size="12" font-weight="600">Time relative to trigger (ms)</text>'
    )

    # Compact legend top-right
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
    {
        "name": "core_u_info",
        "description": (
            "Ping ADX CORE-U v3 over CH1 UART to verify connectivity, firmware version, "
            "MCU clock, mini-oscilloscope capacity, and active serial port. Call this first."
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
            "(idle/servo/fan), tachometer RPM & Hz (PA3), raw PA3/PA4 pin states, and "
            "external button state/count on PC3 (CN1001 Pin 12, e.g. M5 Button Unit)."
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
            "Stop active servo/fan PWM and put CN1001 Pin 6 (PA4) into Hi-Z IDLE mode. "
            "Note: Intel 4-pin PWM fans interpret Hi-Z as fail-safe 100% full speed; use core_u_set_fan(pwm_pct=0) to stop a 4-pin fan."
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
                    "description": "Return actuator to safe stopped state (FAN 0% or servo IDLE) after sweep finishes",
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
    {
        "name": "core_u_wait_button",
        "description": (
            "Wait for a physical press on the external button wired to CN1001 Pin 12 (PC3, active-LOW with "
            "internal 3.3V pull-up, e.g. M5 Button Unit: Black->Pin 11 GND, White->Pin 12 PC3, Red 5V unconnected). "
            "Returns press status, wait duration, press counter, and current telemetry."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "timeout_ms": {
                    "type": "integer",
                    "minimum": 100,
                    "maximum": 30000,
                    "default": 10000,
                    "description": "Maximum milliseconds to wait for button press (100..30000)",
                },
                "reset_count": {
                    "type": "boolean",
                    "default": False,
                    "description": "If true, reset btn_count to 0 before waiting",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "core_u_capture_transient",
        "description": (
            "Mini Power Oscilloscope: capture high-speed VBUS (mV), IBUS (mA), VDD min/max, and digital flags "
            "(bit0=BTN PC3, bit1=FG PA3, bit2=PWM PA4) across 10..150 samples at 1..50 ms/sample. "
            "Supports 5 pre-trigger samples before firing a trigger ('fan', 'servo', 'led', 'idle', or 'none'), "
            "and optional physical M5 Button arming ('wait_for_button': true). "
            "When 'save_name' is given, saves BOTH results/<save_name>.json AND results/<save_name>.svg oscilloscope chart."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "dt_ms": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 50,
                    "default": 2,
                    "description": "Sampling period in ms (e.g. 2ms x 150 = 300ms inrush, 10ms x 150 = 1.5s spin-up)",
                },
                "samples": {
                    "type": "integer",
                    "minimum": 10,
                    "maximum": 150,
                    "default": 150,
                    "description": "Number of samples to capture (10..150)",
                },
                "trigger": {
                    "type": "string",
                    "enum": ["none", "fan", "servo", "led", "idle"],
                    "default": "none",
                    "description": "Actuator trigger fired at sample index 5 (after 5 pre-trigger samples)",
                },
                "trigger_value": {
                    "type": "integer",
                    "description": "Target value for trigger: fan 0..100, servo 0..180, led 0..255",
                },
                "wait_for_button": {
                    "type": "boolean",
                    "default": False,
                    "description": "If true, arm capture and wait for physical M5 Button (PC3) press before triggering",
                },
                "button_timeout_ms": {
                    "type": "integer",
                    "minimum": 100,
                    "maximum": 30000,
                    "default": 15000,
                    "description": "Max wait time in ms when wait_for_button=true",
                },
                "save_name": {
                    "type": "string",
                    "description": "Optional filename stem (saves results/<save_name>.json and results/<save_name>.svg)",
                },
                "include_samples": {
                    "type": "boolean",
                    "default": True,
                    "description": "Include full vbus/ibus/flags arrays in tool output (always saved to JSON if save_name set)",
                },
            },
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
                    return {
                        "ok": False,
                        "reason": "button_timeout",
                        "button_trigger": btn_res,
                    }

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
                trimmed_cap = {k: v for k, v in cap.items() if k not in ("vbus", "ibus", "flags")}
                trimmed["capture"] = trimmed_cap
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
    print(f"=== CORE-U v3 MCP Server Self-Test (v{SERVER_VERSION}) ===")
    info = app.call_tool("core_u_info", {})
    print("1) core_u_info :", json.dumps(info, ensure_ascii=False))
    sense = app.call_tool("core_u_sense", {})
    print("2) core_u_sense:", json.dumps(sense, ensure_ascii=False))
    print("3) Blinking amber MCU LED (255 -> 16)...")
    led_hi = app.call_tool("core_u_set_led", {"brightness": 255})
    print("   LED=255 telemetry:", json.dumps(led_hi["telemetry"], ensure_ascii=False))
    time.sleep(0.25)
    led_lo = app.call_tool("core_u_set_led", {"brightness": 16})
    print("   LED=16  telemetry:", json.dumps(led_lo["telemetry"], ensure_ascii=False))
    print("4) Mini Power Oscilloscope quick test (CAP 2ms x 30, trigger=none)...")
    cap = app.call_tool(
        "core_u_capture_transient",
        {"dt_ms": 2, "samples": 30, "trigger": "none", "include_samples": False},
    )
    print("   capture summary:", json.dumps(cap["summary"], ensure_ascii=False))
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
