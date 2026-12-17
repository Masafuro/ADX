#!/usr/bin/env python3
"""
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT

VERSO-2 Field Bridge (HTTP JSON -> USB CDC-ACM + UF2 BOOTSEL Flasher, v0.1.0)

Zero third-party web framework dependencies — requires only Python 3 stdlib + pyserial.
Runs on the field PC (Windows 11 / Linux / macOS) physically connected to VERSO-2 via USB-C,
while Ubuntu / AI agents build RP2354A .uf2 images and control VERSO-2 over LAN/VPN.

Endpoints (v1):
  GET  /v1/health
  GET  /v1/status       (detects USB CDC port & RP2350/RP2040 UF2 drive)
  POST /v1/command      {"cmd": "DIAG", "timeout_s": 2.0}
  POST /v1/read_lines   {"duration_ms": 1000, "max_lines": 50, "send_cmd": null}
  POST /v1/bootsel      {"timeout_s": 8.0}
  POST /v1/flash_uf2    {"filename": "verso2_fw.uf2", "uf2_b64": "...", "wait_cdc": true, "timeout_s": 15.0}
"""

import argparse
import base64
import ctypes
import datetime
import hmac
import http.server
import json
import os
import pathlib
import platform
import shutil
import socket
import string
import sys
import threading
import time
import urllib.parse
from typing import Any, Dict, List, Optional, Tuple

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    serial = None


BRIDGE_NAME = "verso2-bridge"
BRIDGE_VERSION = "0.1.0"
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8766
DEFAULT_BAUD = 115200
MAX_BODY_BYTES = 8 * 1024 * 1024  # 8 MiB (RP2354A UF2 is typically < 1 MiB)
RPI_VID = 0x2E8A
UF2_MAGIC_START0 = b"UF2\n"


def log_msg(msg: str) -> None:
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    sys.stderr.write(f"[{ts}][{BRIDGE_NAME}] {msg}\n")
    sys.stderr.flush()


def find_uf2_drive() -> Optional[Dict[str, Any]]:
    """Locate a mounted RP2350 / RP2040 UF2 mass-storage drive via INFO_UF2.TXT."""
    candidates: List[pathlib.Path] = []
    sys_name = platform.system()

    if sys_name == "Windows":
        try:
            bitmask = ctypes.windll.kernel32.GetLogicalDrives()
            for i, letter in enumerate(string.ascii_uppercase):
                if bitmask & (1 << i):
                    candidates.append(pathlib.Path(f"{letter}:\\"))
        except Exception:
            for letter in string.ascii_uppercase[2:]:
                candidates.append(pathlib.Path(f"{letter}:\\"))
    elif sys_name == "Darwin":
        vol = pathlib.Path("/Volumes")
        if vol.is_dir():
            candidates.extend(vol.iterdir())
    else:
        for base in (pathlib.Path("/media"), pathlib.Path("/mnt"), pathlib.Path("/run/media")):
            if not base.is_dir():
                continue
            for p in base.iterdir():
                candidates.append(p)
                if p.is_dir():
                    try:
                        candidates.extend(p.iterdir())
                    except PermissionError:
                        pass

    for root in candidates:
        try:
            info_path = root / "INFO_UF2.TXT"
            if info_path.is_file():
                text = info_path.read_text(encoding="utf-8", errors="replace").strip()
                if any(k in text.upper() for k in ("RP2350", "RP2354", "RP2040", "RPI-RP2", "PICO")):
                    return {
                        "path": str(root),
                        "info_uf2": text,
                    }
        except OSError:
            continue
    return None


def detect_cdc_ports(explicit_port: str = "auto") -> Dict[str, Any]:
    """Scan serial ports and select VERSO-2 (Raspberry Pi VID 0x2E8A) CDC port."""
    if serial is None:
        raise RuntimeError("pyserial is not installed on bridge host. Run: python -m pip install pyserial")

    all_ports = list(serial.tools.list_ports.comports())
    port_list: List[Dict[str, Any]] = []
    rpi_matches: List[str] = []

    for p in all_ports:
        vid = getattr(p, "vid", None)
        pid = getattr(p, "pid", None)
        hwid = p.hwid or ""
        desc = p.description or ""
        is_rpi = (vid == RPI_VID) or ("2E8A" in hwid.upper())
        if is_rpi:
            rpi_matches.append(p.device)
        port_list.append({
            "device": p.device,
            "description": desc,
            "hwid": hwid,
            "vid": f"0x{vid:04X}" if vid is not None else None,
            "pid": f"0x{pid:04X}" if pid is not None else None,
            "is_rpi": is_rpi,
        })

    selected: Optional[str] = None
    if explicit_port and explicit_port.lower() != "auto":
        selected = explicit_port
    elif rpi_matches:
        selected = rpi_matches[0]

    return {
        "cdc_port": selected,
        "rpi_ports": rpi_matches,
        "all_ports": port_list,
    }


def open_cdc(port_name: str, baud: int = DEFAULT_BAUD, timeout_s: float = 0.25):
    ser = serial.Serial()
    ser.port = port_name
    ser.baudrate = baud
    ser.timeout = timeout_s
    ser.write_timeout = 1.0
    ser.dtr = True
    ser.rts = True
    ser.open()
    # Explicitly assert DTR/RTS for Pico SDK stdio_usb_connected()
    try:
        ser.dtr = True
        ser.rts = True
    except Exception:
        pass
    return ser


def touch_1200bps(port_name: str) -> None:
    """Trigger Pico SDK PICO_STDIO_USB_ENABLE_RESET_VIA_BAUD_RATE (1200 bps touch)."""
    ser = serial.Serial(port=port_name, baudrate=1200, timeout=0.2)
    try:
        ser.dtr = False
        time.sleep(0.05)
    finally:
        ser.close()


class Verso2BridgeController:
    def __init__(self, explicit_port: str = "auto", mock: bool = False):
        self.explicit_port = explicit_port
        self.mock = mock
        self.lock = threading.Lock()
        self.started_at = time.time()
        self.mock_mode = "CDC"
        self.mock_fw = "FW0.2"
        self.mock_meas_mode = "DCV"

    def get_status(self) -> Dict[str, Any]:
        if self.mock:
            return {
                "mode": self.mock_mode,
                "cdc_port": "MOCK_COM1" if self.mock_mode == "CDC" else None,
                "uf2_drive": {"path": "MOCK:\\", "info_uf2": "UF2 Bootloader RP2350 (MOCK)"}
                if self.mock_mode == "BOOTSEL"
                else None,
                "ports": [],
            }
        uf2 = find_uf2_drive()
        ports = detect_cdc_ports(self.explicit_port)
        cdc = ports["cdc_port"]
        if uf2:
            mode = "BOOTSEL"
        elif cdc:
            mode = "CDC"
        else:
            mode = "DISCONNECTED"
        return {
            "mode": mode,
            "cdc_port": cdc,
            "uf2_drive": uf2,
            "ports": ports["all_ports"],
        }

    def send_command(self, cmd: str, timeout_s: float = 2.0) -> Dict[str, Any]:
        cmd = cmd.strip()
        if not cmd:
            raise ValueError("cmd must not be empty")

        if self.mock:
            up = cmd.upper()
            if up == "ID?":
                resp = f"OK,ID,VERSO-2,HW1,{self.mock_fw},MOCK"
            elif up == "DIAG":
                resp = "OK,DIAG,ADC_OK=1,ID=0x2400,STATUS=0x0500,CLOCK=0x0F0E,GAIN=0x0001,CLKIN_HZ=2054794,DRDY_HZ=1000,OHM_EN=0,OHM_HI=0,WDT_RST=0,WDT_CNT=0"
            elif up == "RAW":
                resp = "OK,RAW,CH0=0,CH1=5880000,CH2=5880000,CH3=0,V0_MV=0.0000,V1_MV=840.0000,V2_MV=840.0000,VJ1=0.00000,VCLMP=2.52000,VEX=2.52000,G0=2"
            elif up == "BOOTSEL":
                self.mock_mode = "BOOTSEL"
                resp = "OK,BOOTSEL"
            elif up.startswith("MODE "):
                self.mock_meas_mode = up.split(None, 1)[1]
                resp = f"OK,MODE,{self.mock_meas_mode}"
            else:
                resp = f"OK,{up}"
            return {"port": "MOCK_COM1", "cmd": cmd, "response": resp, "skipped_stream_lines": 0}

        with self.lock:
            ports = detect_cdc_ports(self.explicit_port)
            port_name = ports["cdc_port"]
            if not port_name:
                raise RuntimeError("No VERSO-2 USB CDC port detected (is board in BOOTSEL or disconnected?)")

            with open_cdc(port_name, timeout_s=0.15) as ser:
                time.sleep(0.05)
                ser.reset_input_buffer()
                ser.write((cmd + "\n").encode("ascii", errors="replace"))
                ser.flush()

                deadline = time.time() + max(0.3, float(timeout_s))
                skipped = 0
                raw_seen: List[str] = []
                while time.time() < deadline:
                    raw = ser.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="replace").strip()
                    if not line:
                        continue
                    if line.startswith("D,"):
                        skipped += 1
                        continue
                    if line.startswith("OK,") or line.startswith("ERR,"):
                        return {
                            "port": port_name,
                            "cmd": cmd,
                            "response": line,
                            "skipped_stream_lines": skipped,
                        }
                    raw_seen.append(line)

                raise TimeoutError(
                    f"Timeout ({timeout_s}s) waiting for OK/ERR reply to '{cmd}' on {port_name} "
                    f"(skipped {skipped} stream lines, other={raw_seen[:3]})"
                )

    def read_lines(self, duration_ms: int = 1000, max_lines: int = 50, send_cmd: Optional[str] = None) -> Dict[str, Any]:
        duration_ms = max(50, min(15000, int(duration_ms)))
        max_lines = max(1, min(500, int(max_lines)))

        if self.mock:
            return {
                "port": "MOCK_COM1",
                "lines": [
                    f"D,1000,{self.mock_meas_mode},0.0005,V,0,0",
                    f"D,1050,{self.mock_meas_mode},0.0004,V,0,0",
                ],
                "count": 2,
            }

        with self.lock:
            ports = detect_cdc_ports(self.explicit_port)
            port_name = ports["cdc_port"]
            if not port_name:
                raise RuntimeError("No VERSO-2 USB CDC port detected")

            lines: List[str] = []
            with open_cdc(port_name, timeout_s=0.1) as ser:
                time.sleep(0.05)
                ser.reset_input_buffer()
                if send_cmd:
                    ser.write((send_cmd.strip() + "\n").encode("ascii", errors="replace"))
                    ser.flush()
                deadline = time.time() + (duration_ms / 1000.0)
                while time.time() < deadline and len(lines) < max_lines:
                    raw = ser.readline()
                    if not raw:
                        continue
                    line = raw.decode("utf-8", errors="replace").strip()
                    if line:
                        lines.append(line)
            return {"port": port_name, "lines": lines, "count": len(lines)}

    def enter_bootsel(self, timeout_s: float = 8.0) -> Dict[str, Any]:
        if self.mock:
            self.mock_mode = "BOOTSEL"
            return {"method": "mock", "uf2_drive": {"path": "MOCK:\\", "info_uf2": "RP2350 MOCK"}}

        with self.lock:
            existing = find_uf2_drive()
            if existing:
                return {"method": "already_bootsel", "uf2_drive": existing}

            ports = detect_cdc_ports(self.explicit_port)
            port_name = ports["cdc_port"]
            if not port_name:
                raise RuntimeError("Neither RP2350 UF2 drive nor USB CDC port found. Hold SW1001 (BOOTSEL) and plug in USB-C.")

            method = "cdc_command"
            # Step 1: Try clean ASCII BOOTSEL command
            try:
                with open_cdc(port_name, timeout_s=0.2) as ser:
                    ser.reset_input_buffer()
                    ser.write(b"BOOTSEL\n")
                    ser.flush()
                    time.sleep(0.15)
            except Exception as exc:
                log_msg(f"ASCII BOOTSEL command failed ({exc}); trying 1200bps touch")
                method = "1200bps_touch"
                touch_1200bps(port_name)

            # Wait up to half the timeout; if not mounted yet, try 1200bps touch fallback
            t0 = time.time()
            tried_1200 = (method == "1200bps_touch")
            deadline = t0 + max(2.0, float(timeout_s))
            while time.time() < deadline:
                uf2 = find_uf2_drive()
                if uf2:
                    return {"method": method, "uf2_drive": uf2}
                if not tried_1200 and (time.time() - t0) > 2.5:
                    ports_now = detect_cdc_ports(self.explicit_port)
                    if ports_now["cdc_port"]:
                        log_msg("BOOTSEL drive not seen yet; sending 1200bps touch fallback")
                        try:
                            touch_1200bps(ports_now["cdc_port"])
                            method = "1200bps_fallback"
                        except Exception:
                            pass
                    tried_1200 = True
                time.sleep(0.25)

            raise TimeoutError(
                f"Timed out ({timeout_s}s) waiting for RP2350 UF2 drive after {method}. "
                "If FW is hung, hold SW1001 (BOOTSEL) and reconnect USB-C."
            )

    def flash_uf2(self, filename: str, uf2_bytes: bytes, wait_cdc: bool = True, timeout_s: float = 15.0) -> Dict[str, Any]:
        if len(uf2_bytes) < 512 or len(uf2_bytes) % 512 != 0:
            raise ValueError(f"Invalid UF2 size: {len(uf2_bytes)} bytes (must be non-empty multiple of 512)")
        if uf2_bytes[:4] != UF2_MAGIC_START0:
            raise ValueError("Invalid UF2 header magic (expected 'UF2\\n')")

        safe_name = pathlib.Path(filename or "verso2_fw.uf2").name
        if not safe_name.lower().endswith(".uf2"):
            safe_name += ".uf2"

        if self.mock:
            self.mock_mode = "CDC"
            return {
                "filename": safe_name,
                "bytes": len(uf2_bytes),
                "bootsel_method": "mock",
                "uf2_drive": "MOCK:\\",
                "cdc_port": "MOCK_COM1",
                "id_response": f"OK,ID,VERSO-2,HW1,{self.mock_fw},MOCK",
            }

        # Ensure board is in BOOTSEL (reuses enter_bootsel outside lock, then acquires lock for write)
        bootsel_info = self.enter_bootsel(timeout_s=min(10.0, timeout_s))
        drive_path = pathlib.Path(bootsel_info["uf2_drive"]["path"])
        dest_path = drive_path / safe_name

        with self.lock:
            log_msg(f"Flashing {safe_name} ({len(uf2_bytes)} bytes) -> {dest_path}")
            t_flash = time.time()
            write_note = "ok"
            try:
                with open(dest_path, "wb") as f:
                    f.write(uf2_bytes)
                    f.flush()
                    try:
                        os.fsync(f.fileno())
                    except OSError:
                        # Expected on Windows/Linux when RP2350 reboots immediately on last block
                        write_note = "rebooted_on_fsync"
            except OSError as exc:
                # RP2350 drops mass-storage device immediately when the final UF2 block lands
                log_msg(f"Post-write OSError (usually normal reboot): {exc}")
                write_note = f"rebooted_during_close: {exc}"

            flash_ms = int((time.time() - t_flash) * 1000)

        result: Dict[str, Any] = {
            "filename": safe_name,
            "bytes": len(uf2_bytes),
            "bootsel_method": bootsel_info["method"],
            "uf2_drive": str(drive_path),
            "write_note": write_note,
            "flash_ms": flash_ms,
            "cdc_port": None,
            "id_response": None,
        }

        if not wait_cdc:
            return result

        # Wait for UF2 drive to disappear and USB CDC COM port to appear
        time.sleep(0.8)
        deadline = time.time() + max(4.0, float(timeout_s))
        last_err = None
        while time.time() < deadline:
            ports = detect_cdc_ports(self.explicit_port)
            if ports["cdc_port"]:
                result["cdc_port"] = ports["cdc_port"]
                try:
                    # Wait briefly for TinyUSB CDC enumeration on Windows
                    time.sleep(0.35)
                    reply = self.send_command("ID?", timeout_s=2.0)
                    result["id_response"] = reply["response"]
                    return result
                except Exception as exc:
                    last_err = str(exc)
            time.sleep(0.3)

        result["cdc_warning"] = f"Flashed UF2, but CDC ID? did not respond within {timeout_s}s (last_err={last_err})"
        return result


class BridgeHTTPServer(http.server.ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address, handler_cls, controller: Verso2BridgeController, token: Optional[str]):
        super().__init__(server_address, handler_cls)
        self.controller = controller
        self.token = token or ""


class BridgeHandler(http.server.BaseHTTPRequestHandler):
    server: BridgeHTTPServer

    def log_message(self, format: str, *args: Any) -> None:
        return  # custom structured audit logs below

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _check_auth(self) -> bool:
        expected = self.server.token
        if not expected:
            return True
        auth = self.headers.get("Authorization", "")
        x_tok = self.headers.get("X-Auth-Token", "")
        candidate = auth[7:].strip() if auth.lower().startswith("bearer ") else x_tok.strip()
        return hmac.compare_digest(candidate, expected)

    def _read_json_body(self) -> Dict[str, Any]:
        cl = int(self.headers.get("Content-Length", "0") or "0")
        if cl < 0 or cl > MAX_BODY_BYTES:
            raise ValueError(f"Request body too large ({cl} bytes > {MAX_BODY_BYTES})")
        if cl == 0:
            return {}
        raw = self.rfile.read(cl)
        return json.loads(raw.decode("utf-8"))

    def _handle_error(self, exc: Exception, t0: float, path: str) -> None:
        ms = int((time.time() - t0) * 1000)
        if isinstance(exc, ValueError):
            code = 400
        elif isinstance(exc, PermissionError):
            code = 409
        elif isinstance(exc, TimeoutError):
            code = 504
        else:
            code = 500
        log_msg(f"{self.client_address[0]} {self.command} {path} -> {code} ({ms} ms) {type(exc).__name__}: {exc}")
        self._send_json(code, {"ok": False, "error": str(exc), "error_type": type(exc).__name__})

    def do_GET(self) -> None:
        t0 = time.time()
        path = urllib.parse.urlparse(self.path).path

        if path == "/v1/health":
            self._send_json(200, {
                "ok": True,
                "bridge": BRIDGE_NAME,
                "version": BRIDGE_VERSION,
                "hostname": socket.gethostname(),
                "os": f"{platform.system()} {platform.release()}",
                "uptime_s": round(time.time() - self.server.controller.started_at, 1),
                "auth_required": bool(self.server.token),
                "mock": self.server.controller.mock,
            })
            return

        if not self._check_auth():
            self._send_json(401, {"ok": False, "error": "Unauthorized", "error_type": "PermissionError"})
            return

        try:
            if path == "/v1/status":
                data = self.server.controller.get_status()
                ms = int((time.time() - t0) * 1000)
                log_msg(f"{self.client_address[0]} GET {path} -> 200 ({ms} ms) mode={data['mode']} cdc={data['cdc_port']}")
                self._send_json(200, {"ok": True, "data": data})
                return
            self._send_json(404, {"ok": False, "error": f"Unknown path: {path}", "error_type": "NotFound"})
        except Exception as exc:
            self._handle_error(exc, t0, path)

    def do_POST(self) -> None:
        t0 = time.time()
        path = urllib.parse.urlparse(self.path).path

        if not self._check_auth():
            self._send_json(401, {"ok": False, "error": "Unauthorized", "error_type": "PermissionError"})
            return

        try:
            body = self._read_json_body()
            if path == "/v1/command":
                cmd = str(body.get("cmd", ""))
                timeout_s = float(body.get("timeout_s", 2.0))
                data = self.server.controller.send_command(cmd, timeout_s=timeout_s)
                ms = int((time.time() - t0) * 1000)
                log_msg(f"{self.client_address[0]} POST {path} (cmd='{cmd}') -> 200 ({ms} ms)")
                self._send_json(200, {"ok": True, "data": data})
                return

            if path == "/v1/read_lines":
                data = self.server.controller.read_lines(
                    duration_ms=int(body.get("duration_ms", 1000)),
                    max_lines=int(body.get("max_lines", 50)),
                    send_cmd=body.get("send_cmd"),
                )
                ms = int((time.time() - t0) * 1000)
                log_msg(f"{self.client_address[0]} POST {path} (lines={data['count']}) -> 200 ({ms} ms)")
                self._send_json(200, {"ok": True, "data": data})
                return

            if path == "/v1/bootsel":
                timeout_s = float(body.get("timeout_s", 8.0))
                data = self.server.controller.enter_bootsel(timeout_s=timeout_s)
                ms = int((time.time() - t0) * 1000)
                log_msg(f"{self.client_address[0]} POST {path} (method={data['method']}) -> 200 ({ms} ms)")
                self._send_json(200, {"ok": True, "data": data})
                return

            if path == "/v1/flash_uf2":
                filename = str(body.get("filename", "verso2_fw.uf2"))
                uf2_b64 = body.get("uf2_b64")
                if not isinstance(uf2_b64, str) or not uf2_b64:
                    raise ValueError("uf2_b64 (base64 encoded .uf2) is required")
                uf2_bytes = base64.b64decode(uf2_b64)
                wait_cdc = bool(body.get("wait_cdc", True))
                timeout_s = float(body.get("timeout_s", 15.0))
                data = self.server.controller.flash_uf2(filename, uf2_bytes, wait_cdc=wait_cdc, timeout_s=timeout_s)
                ms = int((time.time() - t0) * 1000)
                log_msg(f"{self.client_address[0]} POST {path} (file={filename} bytes={len(uf2_bytes)}) -> 200 ({ms} ms)")
                self._send_json(200, {"ok": True, "data": data})
                return

            self._send_json(404, {"ok": False, "error": f"Unknown path: {path}", "error_type": "NotFound"})
        except Exception as exc:
            self._handle_error(exc, t0, path)


def main() -> int:
    parser = argparse.ArgumentParser(description="VERSO-2 Field Bridge (HTTP JSON -> USB CDC + UF2 Flasher)")
    parser.add_argument("--host", default=os.environ.get("VERSO2_BRIDGE_HOST", DEFAULT_HOST))
    parser.add_argument("--port", type=int, default=int(os.environ.get("VERSO2_BRIDGE_PORT", DEFAULT_PORT)))
    parser.add_argument("--token", default=os.environ.get("VERSO2_BRIDGE_TOKEN", ""))
    parser.add_argument("--cdc-port", default=os.environ.get("VERSO2_CDC_PORT", "auto"))
    parser.add_argument("--mock", action="store_true", help="Run offline mock mode for loopback testing")
    args = parser.parse_args()

    ctrl = Verso2BridgeController(explicit_port=args.cdc_port, mock=args.mock)
    server = BridgeHTTPServer((args.host, args.port), BridgeHandler, ctrl, args.token)

    st = ctrl.get_status()
    log_msg(f"Listening on http://{args.host}:{args.port} (auth={'ON' if args.token else 'OFF'}, mock={args.mock})")
    log_msg(f"Initial hardware status: mode={st['mode']} cdc={st['cdc_port']} uf2={st['uf2_drive']['path'] if st['uf2_drive'] else None}")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log_msg("Shutting down...")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
