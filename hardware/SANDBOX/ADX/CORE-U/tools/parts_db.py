#!/usr/bin/env python3
"""
Our Basic Parts DB CLI (Milestones 2-1, 2-2, 2-3)

Project-independent SQLite Single Source of Truth for verified JLCPCB/LCSC parts:
  - Strict schema with PRIMARY KEY / FOREIGN KEY / CHECK constraints and ACID transactions
  - Static master (`parts`, `part_specs`, `part_geometry`, `part_pins`)
  - Dynamic time-series supply snapshots (`stock_history`) and mutation log (`audit_log`)
  - On-demand Review-Time YAML exporter (`export-review`) with automated anomaly checks
  - Live stock checker (`check-stock`) supporting both DB-wide health checks and project BOM lot checks

Pure Python 3 standard library only (sqlite3, json, pathlib, argparse).
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from jlcpcb_part_fetch import (  # noqa: E402
    compute_unit_price,
    fetch_part,
    normalize_cid,
    utc_now_iso,
)

DEFAULT_DB_DIR = TOOLS_DIR.parent / "parts_db"
DEFAULT_DB_PATH = DEFAULT_DB_DIR / "parts.sqlite"
DEFAULT_PDF_DIR = DEFAULT_DB_DIR / "datasheets"
DEFAULT_YAML_PATH = DEFAULT_DB_DIR / "review_export.yaml"

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS parts (
    lcsc_id                TEXT PRIMARY KEY CHECK (lcsc_id GLOB 'C[0-9]*'),
    mpn                    TEXT NOT NULL,
    manufacturer           TEXT,
    package                TEXT,
    category_major         TEXT,
    category_minor         TEXT,
    part_role_category     TEXT,
    primary_use            TEXT,
    notes                  TEXT,
    description            TEXT,
    operating_temp_raw     TEXT,
    temp_min_c             REAL,
    temp_max_c             REAL,
    voltage_max_v          REAL,
    rohs                   INTEGER CHECK (rohs IN (0, 1) OR rohs IS NULL),
    datasheet_url          TEXT,
    datasheet_official_url TEXT,
    datasheet_local_path   TEXT,
    datasheet_sha256       TEXT,
    lcsc_product_url       TEXT,
    easyeda_device_uuid    TEXT,
    easyeda_library_uuid   TEXT,
    easyeda_footprint_name TEXT,
    has_3d_model           INTEGER CHECK (has_3d_model IN (0, 1) OR has_3d_model IS NULL),
    status                 TEXT NOT NULL DEFAULT 'active'
                           CHECK (status IN ('active', 'watch', 'deprecated')),
    created_at             TEXT NOT NULL,
    updated_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS part_specs (
    lcsc_id    TEXT NOT NULL REFERENCES parts(lcsc_id) ON DELETE CASCADE,
    attr_name  TEXT NOT NULL,
    attr_value TEXT NOT NULL,
    PRIMARY KEY (lcsc_id, attr_name)
);

CREATE TABLE IF NOT EXISTS part_geometry (
    lcsc_id              TEXT PRIMARY KEY REFERENCES parts(lcsc_id) ON DELETE CASCADE,
    units                TEXT NOT NULL DEFAULT 'mm' CHECK (units = 'mm'),
    pad_bbox_min_x       REAL,
    pad_bbox_max_x       REAL,
    pad_bbox_min_y       REAL,
    pad_bbox_max_y       REAL,
    body_width_mm        REAL,
    body_depth_mm        REAL,
    body_height_mm       REAL,
    courtyard_min_x      REAL,
    courtyard_max_x      REAL,
    courtyard_min_y      REAL,
    courtyard_max_y      REAL,
    special_keepouts_json TEXT,
    geometry_source      TEXT NOT NULL DEFAULT 'unmeasured'
                         CHECK (geometry_source IN ('unmeasured', 'easyeda_pad_probe', 'datasheet_verified')),
    updated_at           TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS part_pins (
    lcsc_id          TEXT NOT NULL REFERENCES parts(lcsc_id) ON DELETE CASCADE,
    domain           TEXT NOT NULL CHECK (domain IN ('sch', 'pcb')),
    seq              INTEGER NOT NULL,
    pin_number       TEXT NOT NULL,
    pin_name         TEXT,
    dx               REAL NOT NULL,
    dy               REAL NOT NULL,
    pad_width        REAL,
    pad_height       REAL,
    pad_type         TEXT,
    polarity_or_role TEXT,
    PRIMARY KEY (lcsc_id, domain, seq)
);

CREATE TABLE IF NOT EXISTS stock_history (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    lcsc_id             TEXT NOT NULL REFERENCES parts(lcsc_id) ON DELETE CASCADE,
    fetched_at          TEXT NOT NULL,
    jlcpcb_stock        INTEGER,
    lcsc_stock          INTEGER,
    part_class          TEXT CHECK (part_class IN ('Basic', 'Preferred', 'Extended') OR part_class IS NULL),
    is_buyable          INTEGER CHECK (is_buyable IN (0, 1) OR is_buyable IS NULL),
    unit_price_1pc      REAL,
    unit_price_100pc    REAL,
    prices_json         TEXT,
    fetch_status        TEXT NOT NULL,
    missing_fields_json TEXT
);

CREATE INDEX IF NOT EXISTS idx_stock_history_cid_time
    ON stock_history(lcsc_id, fetched_at DESC, id DESC);

CREATE TABLE IF NOT EXISTS audit_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    changed_at TEXT NOT NULL,
    action     TEXT NOT NULL,
    lcsc_id    TEXT,
    summary    TEXT NOT NULL
);
"""


def connect_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_db(db_path: Path) -> None:
    with connect_db(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.execute(
            "INSERT INTO audit_log(changed_at, action, lcsc_id, summary) VALUES (?, ?, ?, ?)",
            (utc_now_iso(), "init", None, f"Initialized schema at {db_path.name}"),
        )


def _log_audit(conn: sqlite3.Connection, action: str, lcsc_id: str | None, summary: str) -> None:
    conn.execute(
        "INSERT INTO audit_log(changed_at, action, lcsc_id, summary) VALUES (?, ?, ?, ?)",
        (utc_now_iso(), action, lcsc_id, summary),
    )


def _rel_pdf_path(pdf_local_path: str | None, db_dir: Path) -> str | None:
    if not pdf_local_path:
        return None
    p = Path(pdf_local_path).resolve()
    try:
        return str(p.relative_to(db_dir.resolve()))
    except ValueError:
        return str(p)


def record_stock_snapshot(conn: sqlite3.Connection, data: dict[str, Any]) -> None:
    supply = data.get("supply") or {}
    conn.execute(
        """
        INSERT INTO stock_history (
            lcsc_id, fetched_at, jlcpcb_stock, lcsc_stock, part_class,
            is_buyable, unit_price_1pc, unit_price_100pc, prices_json,
            fetch_status, missing_fields_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            data["lcsc_id"],
            data["fetched_at"],
            supply.get("jlcpcb_stock"),
            supply.get("lcsc_stock"),
            supply.get("part_class"),
            None if supply.get("is_buyable") is None else int(bool(supply["is_buyable"])),
            supply.get("unit_price_1pc"),
            supply.get("unit_price_100pc"),
            json.dumps(supply.get("prices_usd") or [], ensure_ascii=False),
            data["status"],
            json.dumps(data.get("missing_fields") or [], ensure_ascii=False),
        ),
    )


def register_part_from_fetch(
    conn: sqlite3.Connection,
    data: dict[str, Any],
    *,
    db_dir: Path,
    role_category: str | None = None,
    primary_use: str | None = None,
    notes: str | None = None,
    voltage_max_v: float | None = None,
) -> dict[str, Any]:
    cid = data["lcsc_id"]
    if data["status"] in ("not_found", "error") or not data.get("basic_info"):
        raise ValueError(f"Cannot register {cid}: status={data['status']} errors={data.get('errors')}")

    bi = data["basic_info"]
    sc = data.get("specs") or {}
    ds = data.get("datasheet") or {}
    now = utc_now_iso()

    existing = conn.execute("SELECT * FROM parts WHERE lcsc_id = ?", (cid,)).fetchone()
    rel_pdf = _rel_pdf_path(ds.get("local_path"), db_dir)

    if existing is None:
        conn.execute(
            """
            INSERT INTO parts (
                lcsc_id, mpn, manufacturer, package, category_major, category_minor,
                part_role_category, primary_use, notes, description,
                operating_temp_raw, temp_min_c, temp_max_c, voltage_max_v, rohs,
                datasheet_url, datasheet_official_url, datasheet_local_path, datasheet_sha256,
                lcsc_product_url, status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?)
            """,
            (
                cid,
                bi.get("mpn") or cid,
                bi.get("manufacturer"),
                bi.get("package"),
                bi.get("category_major"),
                bi.get("category_minor"),
                role_category,
                primary_use,
                notes,
                bi.get("description"),
                sc.get("operating_temp_raw"),
                sc.get("temp_min_c"),
                sc.get("temp_max_c"),
                voltage_max_v,
                None if bi.get("rohs") is None else int(bool(bi["rohs"])),
                ds.get("canonical_url"),
                ds.get("official_url"),
                rel_pdf,
                ds.get("sha256"),
                bi.get("lcsc_product_url"),
                now,
                now,
            ),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO part_geometry (lcsc_id, units, geometry_source, updated_at)
            VALUES (?, 'mm', 'unmeasured', ?)
            """,
            (cid, now),
        )
        action = "register"
    else:
        conn.execute(
            """
            UPDATE parts SET
                mpn = COALESCE(?, mpn),
                manufacturer = COALESCE(?, manufacturer),
                package = COALESCE(?, package),
                category_major = COALESCE(?, category_major),
                category_minor = COALESCE(?, category_minor),
                part_role_category = COALESCE(?, part_role_category),
                primary_use = COALESCE(?, primary_use),
                notes = COALESCE(?, notes),
                description = COALESCE(?, description),
                operating_temp_raw = COALESCE(?, operating_temp_raw),
                temp_min_c = COALESCE(?, temp_min_c),
                temp_max_c = COALESCE(?, temp_max_c),
                voltage_max_v = COALESCE(?, voltage_max_v),
                rohs = COALESCE(?, rohs),
                datasheet_url = COALESCE(?, datasheet_url),
                datasheet_official_url = COALESCE(?, datasheet_official_url),
                datasheet_local_path = COALESCE(?, datasheet_local_path),
                datasheet_sha256 = COALESCE(?, datasheet_sha256),
                lcsc_product_url = COALESCE(?, lcsc_product_url),
                updated_at = ?
            WHERE lcsc_id = ?
            """,
            (
                bi.get("mpn"),
                bi.get("manufacturer"),
                bi.get("package"),
                bi.get("category_major"),
                bi.get("category_minor"),
                role_category,
                primary_use,
                notes,
                bi.get("description"),
                sc.get("operating_temp_raw"),
                sc.get("temp_min_c"),
                sc.get("temp_max_c"),
                voltage_max_v,
                None if bi.get("rohs") is None else int(bool(bi["rohs"])),
                ds.get("canonical_url"),
                ds.get("official_url"),
                rel_pdf,
                ds.get("sha256"),
                bi.get("lcsc_product_url"),
                now,
                cid,
            ),
        )
        action = "refresh_register"

    # Replace part_specs cleanly with fetched attributes
    attrs = sc.get("attributes") or {}
    if attrs:
        conn.execute("DELETE FROM part_specs WHERE lcsc_id = ?", (cid,))
        conn.executemany(
            "INSERT INTO part_specs(lcsc_id, attr_name, attr_value) VALUES (?, ?, ?)",
            [(cid, k, v) for k, v in sorted(attrs.items())],
        )

    record_stock_snapshot(conn, data)
    _log_audit(
        conn,
        action,
        cid,
        f"{action} {bi.get('mpn')} (jlc_stock={(data.get('supply') or {}).get('jlcpcb_stock')}, pdf={ds.get('download_status')})",
    )
    return {"lcsc_id": cid, "action": action, "mpn": bi.get("mpn"), "status": data["status"]}


def import_easyeda_probe(conn: sqlite3.Connection, probe_data: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Import EasyEDA SCH pins + PCB pads + pad bounding box + UUID + 3D flag
    produced by tools/probe_easyeda_part.mjs.
    """
    items = probe_data.get("results") if isinstance(probe_data, dict) else probe_data
    if not isinstance(items, list):
        raise ValueError("Invalid EasyEDA probe JSON format: expected list or {results: [...]}")

    now = utc_now_iso()
    summary = []
    for item in items:
        cid = normalize_cid(item["lcsc_id"])
        row = conn.execute("SELECT lcsc_id, mpn FROM parts WHERE lcsc_id = ?", (cid,)).fetchone()
        if row is None:
            raise ValueError(f"Part {cid} not found in DB; register it before importing EasyEDA probe.")
        if not item.get("found"):
            summary.append({"lcsc_id": cid, "imported": False, "error": item.get("error") or "not found in EasyEDA"})
            continue

        conn.execute(
            """
            UPDATE parts SET
                easyeda_device_uuid = COALESCE(?, easyeda_device_uuid),
                easyeda_library_uuid = COALESCE(?, easyeda_library_uuid),
                easyeda_footprint_name = COALESCE(?, easyeda_footprint_name),
                has_3d_model = ?,
                updated_at = ?
            WHERE lcsc_id = ?
            """,
            (
                item.get("device_uuid"),
                item.get("library_uuid"),
                item.get("footprint_name"),
                None if item.get("has_3d_model") is None else int(bool(item["has_3d_model"])),
                now,
                cid,
            ),
        )

        # SCH pins
        sch_pins = item.get("sch_pins") or []
        if sch_pins:
            conn.execute("DELETE FROM part_pins WHERE lcsc_id = ? AND domain = 'sch'", (cid,))
            conn.executemany(
                """
                INSERT INTO part_pins(lcsc_id, domain, seq, pin_number, pin_name, dx, dy, polarity_or_role)
                VALUES (?, 'sch', ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        cid,
                        idx + 1,
                        str(p.get("number", "")),
                        p.get("name"),
                        float(p["dx"]),
                        float(p["dy"]),
                        p.get("role"),
                    )
                    for idx, p in enumerate(sch_pins)
                ],
            )

        # PCB pads (mm relative to component origin)
        pcb_pads = item.get("pcb_pads") or []
        if pcb_pads:
            conn.execute("DELETE FROM part_pins WHERE lcsc_id = ? AND domain = 'pcb'", (cid,))
            conn.executemany(
                """
                INSERT INTO part_pins(lcsc_id, domain, seq, pin_number, pin_name, dx, dy, pad_width, pad_height, pad_type)
                VALUES (?, 'pcb', ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        cid,
                        idx + 1,
                        str(p.get("number", "")),
                        p.get("name"),
                        float(p["dx_mm"]),
                        float(p["dy_mm"]),
                        None if p.get("w_mm") is None else float(p["w_mm"]),
                        None if p.get("h_mm") is None else float(p["h_mm"]),
                        p.get("pad_type"),
                    )
                    for idx, p in enumerate(pcb_pads)
                ],
            )

        # Pad bounding box + provisional courtyard (preserve datasheet_verified courtyard if already set!)
        bbox = item.get("pad_bbox_mm")
        if bbox:
            cur_geom = conn.execute("SELECT * FROM part_geometry WHERE lcsc_id = ?", (cid,)).fetchone()
            margin = float(item.get("default_courtyard_margin_mm", 0.25))
            if cur_geom is None:
                conn.execute(
                    """
                    INSERT INTO part_geometry (
                        lcsc_id, units,
                        pad_bbox_min_x, pad_bbox_max_x, pad_bbox_min_y, pad_bbox_max_y,
                        courtyard_min_x, courtyard_max_x, courtyard_min_y, courtyard_max_y,
                        geometry_source, updated_at
                    ) VALUES (?, 'mm', ?, ?, ?, ?, ?, ?, ?, ?, 'easyeda_pad_probe', ?)
                    """,
                    (
                        cid,
                        bbox["min_x"], bbox["max_x"], bbox["min_y"], bbox["max_y"],
                        round(bbox["min_x"] - margin, 3), round(bbox["max_x"] + margin, 3),
                        round(bbox["min_y"] - margin, 3), round(bbox["max_y"] + margin, 3),
                        now,
                    ),
                )
            elif cur_geom["geometry_source"] == "datasheet_verified":
                # Keep human/datasheet verified courtyard & body; update only pad_bbox
                conn.execute(
                    """
                    UPDATE part_geometry SET
                        pad_bbox_min_x = ?, pad_bbox_max_x = ?, pad_bbox_min_y = ?, pad_bbox_max_y = ?,
                        updated_at = ?
                    WHERE lcsc_id = ?
                    """,
                    (bbox["min_x"], bbox["max_x"], bbox["min_y"], bbox["max_y"], now, cid),
                )
            else:
                conn.execute(
                    """
                    UPDATE part_geometry SET
                        pad_bbox_min_x = ?, pad_bbox_max_x = ?, pad_bbox_min_y = ?, pad_bbox_max_y = ?,
                        courtyard_min_x = ?, courtyard_max_x = ?, courtyard_min_y = ?, courtyard_max_y = ?,
                        geometry_source = 'easyeda_pad_probe',
                        updated_at = ?
                    WHERE lcsc_id = ?
                    """,
                    (
                        bbox["min_x"], bbox["max_x"], bbox["min_y"], bbox["max_y"],
                        round(bbox["min_x"] - margin, 3), round(bbox["max_x"] + margin, 3),
                        round(bbox["min_y"] - margin, 3), round(bbox["max_y"] + margin, 3),
                        now, cid,
                    ),
                )

        _log_audit(
            conn,
            "import_easyeda",
            cid,
            f"EasyEDA probe: sch_pins={len(sch_pins)}, pcb_pads={len(pcb_pads)}, 3d={item.get('has_3d_model')}",
        )
        summary.append(
            {
                "lcsc_id": cid,
                "imported": True,
                "sch_pins": len(sch_pins),
                "pcb_pads": len(pcb_pads),
                "pad_bbox_mm": bbox,
                "has_3d_model": item.get("has_3d_model"),
            }
        )
    return summary


def get_latest_stock(conn: sqlite3.Connection, lcsc_id: str) -> sqlite3.Row | None:
    return conn.execute(
        """
        SELECT * FROM stock_history
        WHERE lcsc_id = ?
        ORDER BY fetched_at DESC, id DESC
        LIMIT 1
        """,
        (lcsc_id,),
    ).fetchone()


# --- Deterministic Zero-Dependency YAML Emitter (for clean git diffs on review) ---

_YAML_PLAIN_OK = re.compile(r"^[A-Za-z0-9._/@%+-][A-Za-z0-9 ._/@%+-]*$")
_YAML_RESERVED = {"true", "false", "null", "yes", "no", "on", "off", "~"}


def _yaml_scalar(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    s = str(val)
    if "\n" in s:
        return json.dumps(s, ensure_ascii=False)
    if s == "" or s.lower() in _YAML_RESERVED or s[0] in ("-", "?", ":", "#", "[", "]", "{", "}", ",", "&", "*", "!", "|", ">", "'", '"', "%", "@", "`") or s[-1] == ":" or ": " in s or " #" in s:
        return json.dumps(s, ensure_ascii=False)
    if _YAML_PLAIN_OK.match(s) and not re.match(r"^[+-]?\d+(\.\d+)?$", s):
        return s
    return json.dumps(s, ensure_ascii=False)


def dump_yaml(obj: Any, indent: int = 0) -> str:
    prefix = " " * indent
    if isinstance(obj, dict):
        if not obj:
            return "{}"
        lines: list[str] = []
        for k, v in obj.items():
            key_str = _yaml_scalar(k)
            if isinstance(v, str) and "\n" in v:
                lines.append(f"{prefix}{key_str}: |")
                for line in v.splitlines():
                    lines.append(f"{prefix}  {line}")
            elif isinstance(v, dict) and v:
                lines.append(f"{prefix}{key_str}:")
                lines.append(dump_yaml(v, indent + 2))
            elif isinstance(v, list) and v:
                lines.append(f"{prefix}{key_str}:")
                lines.append(dump_yaml(v, indent + 2))
            else:
                lines.append(f"{prefix}{key_str}: {_yaml_scalar(v) if not isinstance(v, (dict, list)) else ('{}' if isinstance(v, dict) else '[]')}")
        return "\n".join(lines)
    if isinstance(obj, list):
        if not obj:
            return "[]"
        lines = []
        for item in obj:
            if isinstance(item, dict) and item:
                first = True
                for k, v in item.items():
                    key_str = _yaml_scalar(k)
                    lead = f"{prefix}- " if first else f"{prefix}  "
                    first = False
                    if isinstance(v, str) and "\n" in v:
                        lines.append(f"{lead}{key_str}: |")
                        for line in v.splitlines():
                            lines.append(f"{prefix}    {line}")
                    elif isinstance(v, (dict, list)) and v:
                        lines.append(f"{lead}{key_str}:")
                        lines.append(dump_yaml(v, indent + 4))
                    else:
                        val_str = "{}" if isinstance(v, dict) else ("[]" if isinstance(v, list) else _yaml_scalar(v))
                        lines.append(f"{lead}{key_str}: {val_str}")
            elif isinstance(item, list) and item:
                lines.append(f"{prefix}-")
                lines.append(dump_yaml(item, indent + 2))
            else:
                lines.append(f"{prefix}- {_yaml_scalar(item)}")
        return "\n".join(lines)
    return f"{prefix}{_yaml_scalar(obj)}"


def build_review_export(conn: sqlite3.Connection) -> dict[str, Any]:
    parts_rows = conn.execute(
        """
        SELECT * FROM parts
        ORDER BY COALESCE(part_role_category, category_major, 'ZZZ'), lcsc_id
        """
    ).fetchall()

    anomalies: list[dict[str, Any]] = []
    part_entries: list[dict[str, Any]] = []

    for p in parts_rows:
        cid = p["lcsc_id"]
        geom = conn.execute("SELECT * FROM part_geometry WHERE lcsc_id = ?", (cid,)).fetchone()
        specs_rows = conn.execute(
            "SELECT attr_name, attr_value FROM part_specs WHERE lcsc_id = ? ORDER BY attr_name", (cid,)
        ).fetchall()
        sch_pins = conn.execute(
            "SELECT seq, pin_number, pin_name, dx, dy, polarity_or_role FROM part_pins WHERE lcsc_id = ? AND domain = 'sch' ORDER BY seq",
            (cid,),
        ).fetchall()
        pcb_pads = conn.execute(
            "SELECT seq, pin_number, dx, dy, pad_width, pad_height, pad_type FROM part_pins WHERE lcsc_id = ? AND domain = 'pcb' ORDER BY seq",
            (cid,),
        ).fetchall()
        latest_stock = get_latest_stock(conn, cid)
        stock_count = latest_stock["jlcpcb_stock"] if latest_stock else None

        # Automated integrity checks for human review
        part_issues: list[str] = []
        if not p["datasheet_url"] and not p["datasheet_local_path"]:
            part_issues.append("missing_datasheet")
        if p["temp_min_c"] is None or p["temp_max_c"] is None:
            part_issues.append("missing_temp_range")
        if not geom or geom["geometry_source"] == "unmeasured":
            part_issues.append("unmeasured_footprint_geometry")
        if not sch_pins:
            part_issues.append("unmeasured_sch_pins")
        if stock_count is None:
            part_issues.append("no_stock_snapshot")
        elif stock_count == 0:
            part_issues.append("zero_jlcpcb_stock")
        elif stock_count < 5000:
            part_issues.append(f"low_jlcpcb_stock({stock_count})")

        if part_issues:
            anomalies.append({"lcsc_id": cid, "mpn": p["mpn"], "issues": part_issues})

        geom_dict = None
        if geom:
            keepouts = json.loads(geom["special_keepouts_json"]) if geom["special_keepouts_json"] else []
            pad_w = None
            pad_h = None
            if geom["pad_bbox_min_x"] is not None and geom["pad_bbox_max_x"] is not None:
                pad_w = round(geom["pad_bbox_max_x"] - geom["pad_bbox_min_x"], 3)
            if geom["pad_bbox_min_y"] is not None and geom["pad_bbox_max_y"] is not None:
                pad_h = round(geom["pad_bbox_max_y"] - geom["pad_bbox_min_y"], 3)
            cy_w = None
            cy_h = None
            if geom["courtyard_min_x"] is not None and geom["courtyard_max_x"] is not None:
                cy_w = round(geom["courtyard_max_x"] - geom["courtyard_min_x"], 3)
            if geom["courtyard_min_y"] is not None and geom["courtyard_max_y"] is not None:
                cy_h = round(geom["courtyard_max_y"] - geom["courtyard_min_y"], 3)
            geom_dict = {
                "source": geom["geometry_source"],
                "units": geom["units"],
                "pad_bbox_mm": (
                    {
                        "min_x": geom["pad_bbox_min_x"],
                        "max_x": geom["pad_bbox_max_x"],
                        "min_y": geom["pad_bbox_min_y"],
                        "max_y": geom["pad_bbox_max_y"],
                        "width": pad_w,
                        "depth": pad_h,
                    }
                    if pad_w is not None
                    else None
                ),
                "body_mm": (
                    {
                        "width": geom["body_width_mm"],
                        "depth": geom["body_depth_mm"],
                        "height": geom["body_height_mm"],
                    }
                    if any(geom[k] is not None for k in ("body_width_mm", "body_depth_mm", "body_height_mm"))
                    else None
                ),
                "courtyard_mm": (
                    {
                        "min_x": geom["courtyard_min_x"],
                        "max_x": geom["courtyard_max_x"],
                        "min_y": geom["courtyard_min_y"],
                        "max_y": geom["courtyard_max_y"],
                        "width": cy_w,
                        "depth": cy_h,
                    }
                    if cy_w is not None
                    else None
                ),
                "special_keepouts": keepouts,
            }

        supply_dict = None
        if latest_stock:
            supply_dict = {
                "fetched_at": latest_stock["fetched_at"],
                "jlcpcb_stock": latest_stock["jlcpcb_stock"],
                "lcsc_stock": latest_stock["lcsc_stock"],
                "part_class": latest_stock["part_class"],
                "is_buyable": None if latest_stock["is_buyable"] is None else bool(latest_stock["is_buyable"]),
                "unit_price_1pc_usd": latest_stock["unit_price_1pc"],
                "unit_price_100pc_usd": latest_stock["unit_price_100pc"],
                "fetch_status": latest_stock["fetch_status"],
            }

        part_entries.append(
            {
                "lcsc_id": cid,
                "mpn": p["mpn"],
                "manufacturer": p["manufacturer"],
                "status": p["status"],
                "role_category": p["part_role_category"],
                "jlcpcb_category": f"{p['category_major'] or ''} / {p['category_minor'] or ''}".strip(" /"),
                "package": p["package"],
                "primary_use": p["primary_use"],
                "notes": p["notes"],
                "operating_temp_c": {
                    "min": p["temp_min_c"],
                    "max": p["temp_max_c"],
                    "raw": p["operating_temp_raw"],
                },
                "voltage_max_v": p["voltage_max_v"],
                "rohs": None if p["rohs"] is None else bool(p["rohs"]),
                "latest_supply": supply_dict,
                "datasheet": {
                    "url": p["datasheet_url"],
                    "official_url": p["datasheet_official_url"],
                    "local_path": p["datasheet_local_path"],
                    "sha256": p["datasheet_sha256"],
                },
                "easyeda": {
                    "device_uuid": p["easyeda_device_uuid"],
                    "library_uuid": p["easyeda_library_uuid"],
                    "footprint_name": p["easyeda_footprint_name"],
                    "has_3d_model": None if p["has_3d_model"] is None else bool(p["has_3d_model"]),
                    "sch_pin_count": len(sch_pins),
                    "pcb_pad_count": len(pcb_pads),
                    "sch_pins_summary": [
                        f"{sp['pin_number']}:{sp['pin_name'] or ''}" + (f"({sp['polarity_or_role']})" if sp["polarity_or_role"] else "")
                        for sp in sch_pins
                    ],
                },
                "footprint_geometry": geom_dict,
                "specs": {r["attr_name"]: r["attr_value"] for r in specs_rows},
            }
        )

    recent_audit = conn.execute(
        "SELECT id, changed_at, action, lcsc_id, summary FROM audit_log ORDER BY id DESC LIMIT 20"
    ).fetchall()

    return {
        "review_export_meta": {
            "generated_at": utc_now_iso(),
            "schema_version": "1.0",
            "total_parts": len(part_entries),
            "anomaly_part_count": len(anomalies),
        },
        "integrity_anomalies": anomalies,
        "parts": part_entries,
        "recent_audit_log": [dict(r) for r in recent_audit],
    }


def cmd_init(args: argparse.Namespace) -> int:
    init_db(args.db)
    print(json.dumps({"ok": True, "db": str(args.db), "action": "init"}, ensure_ascii=False))
    return 0


def cmd_register(args: argparse.Namespace) -> int:
    db_dir = args.db.parent
    pdf_dir = args.pdf_dir or (db_dir / "datasheets")
    results = []
    with connect_db(args.db) as conn:
        for idx, cid in enumerate(args.parts):
            if idx > 0 and args.delay > 0:
                time.sleep(args.delay)
            data = fetch_part(
                cid,
                download_pdf=args.download_pdf,
                pdf_dir=pdf_dir,
                with_lcsc=args.with_lcsc,
            )
            if data["status"] in ("not_found", "error"):
                results.append({"lcsc_id": data["lcsc_id"], "registered": False, "status": data["status"], "errors": data["errors"]})
                continue
            res = register_part_from_fetch(
                conn,
                data,
                db_dir=db_dir,
                role_category=args.category,
                primary_use=args.use,
                notes=args.notes,
                voltage_max_v=args.voltage_max,
            )
            results.append({"registered": True, **res})
    print(json.dumps({"ok": all(r.get("registered") for r in results), "results": results}, ensure_ascii=False, indent=2))
    return 0 if all(r.get("registered") for r in results) else 1


def cmd_update_meta(args: argparse.Namespace) -> int:
    cid = normalize_cid(args.part)
    now = utc_now_iso()
    with connect_db(args.db) as conn:
        row = conn.execute("SELECT lcsc_id, mpn FROM parts WHERE lcsc_id = ?", (cid,)).fetchone()
        if row is None:
            print(json.dumps({"ok": False, "error": f"{cid} not found in DB"}, ensure_ascii=False))
            return 1
        fields = []
        vals: list[Any] = []
        mapping = {
            "part_role_category": args.category,
            "primary_use": args.use,
            "notes": args.notes,
            "voltage_max_v": args.voltage_max,
            "temp_min_c": args.temp_min,
            "temp_max_c": args.temp_max,
            "status": args.status,
        }
        for col, val in mapping.items():
            if val is not None:
                fields.append(f"{col} = ?")
                vals.append(val)
        if not fields:
            print(json.dumps({"ok": False, "error": "No fields specified to update"}, ensure_ascii=False))
            return 1
        fields.append("updated_at = ?")
        vals.append(now)
        vals.append(cid)
        conn.execute(f"UPDATE parts SET {', '.join(fields)} WHERE lcsc_id = ?", vals)
        _log_audit(conn, "update_meta", cid, f"Updated fields: {[k for k, v in mapping.items() if v is not None]}")
    print(json.dumps({"ok": True, "lcsc_id": cid, "updated": [k for k, v in mapping.items() if v is not None]}, ensure_ascii=False))
    return 0


def cmd_set_geometry(args: argparse.Namespace) -> int:
    cid = normalize_cid(args.part)
    now = utc_now_iso()
    keepouts = None
    if args.keepouts_json:
        keepouts = json.dumps(json.loads(args.keepouts_json), ensure_ascii=False)
    with connect_db(args.db) as conn:
        row = conn.execute("SELECT lcsc_id FROM parts WHERE lcsc_id = ?", (cid,)).fetchone()
        if row is None:
            print(json.dumps({"ok": False, "error": f"{cid} not found in DB"}, ensure_ascii=False))
            return 1
        conn.execute(
            "INSERT OR IGNORE INTO part_geometry(lcsc_id, units, geometry_source, updated_at) VALUES (?, 'mm', 'unmeasured', ?)",
            (cid, now),
        )
        updates = []
        vals: list[Any] = []
        if args.body:
            bw, bd, bh = args.body
            updates.extend(["body_width_mm = ?", "body_depth_mm = ?", "body_height_mm = ?"])
            vals.extend([bw, bd, bh])
        if args.courtyard:
            cx0, cx1, cy0, cy1 = args.courtyard
            updates.extend(["courtyard_min_x = ?", "courtyard_max_x = ?", "courtyard_min_y = ?", "courtyard_max_y = ?"])
            vals.extend([cx0, cx1, cy0, cy1])
        if keepouts is not None:
            updates.append("special_keepouts_json = ?")
            vals.append(keepouts)
        updates.extend(["geometry_source = 'datasheet_verified'", "updated_at = ?"])
        vals.extend([now, cid])
        conn.execute(f"UPDATE part_geometry SET {', '.join(updates)} WHERE lcsc_id = ?", vals)
        _log_audit(conn, "set_geometry", cid, f"Verified geometry: body={args.body}, courtyard={args.courtyard}, keepouts={bool(keepouts)}")
    print(json.dumps({"ok": True, "lcsc_id": cid, "geometry_source": "datasheet_verified"}, ensure_ascii=False))
    return 0


def cmd_import_easyeda(args: argparse.Namespace) -> int:
    probe_data = json.loads(args.probe_json.read_text(encoding="utf-8"))
    with connect_db(args.db) as conn:
        summary = import_easyeda_probe(conn, probe_data)
    print(json.dumps({"ok": True, "results": summary}, ensure_ascii=False, indent=2))
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    with connect_db(args.db) as conn:
        rows = conn.execute(
            """
            SELECT p.lcsc_id, p.mpn, p.part_role_category, p.package, p.temp_min_c, p.temp_max_c,
                   p.status, p.has_3d_model, g.geometry_source,
                   (SELECT COUNT(*) FROM part_pins pp WHERE pp.lcsc_id = p.lcsc_id AND pp.domain = 'sch') AS sch_pins,
                   (SELECT COUNT(*) FROM part_pins pp WHERE pp.lcsc_id = p.lcsc_id AND pp.domain = 'pcb') AS pcb_pads
            FROM parts p
            LEFT JOIN part_geometry g ON g.lcsc_id = p.lcsc_id
            ORDER BY COALESCE(p.part_role_category, 'ZZZ'), p.lcsc_id
            """
        ).fetchall()
        out = []
        for r in rows:
            st = get_latest_stock(conn, r["lcsc_id"])
            out.append(
                {
                    **dict(r),
                    "jlcpcb_stock": st["jlcpcb_stock"] if st else None,
                    "part_class": st["part_class"] if st else None,
                    "unit_price_100pc": st["unit_price_100pc"] if st else None,
                    "stock_fetched_at": st["fetched_at"] if st else None,
                }
            )
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(f"{'LCSC':10s} {'Cat':10s} {'MPN':20s} {'Class':9s} {'JLC_Stock':10s} {'Temp(C)':12s} {'Geom':18s} {'Pins(S/P)':9s}")
        print("-" * 105)
        for r in out:
            temp = f"{r['temp_min_c']}..{r['temp_max_c']}" if r["temp_min_c"] is not None else "MISSING"
            print(
                f"{r['lcsc_id']:10s} {str(r['part_role_category'] or '-'):10s} "
                f"{str(r['mpn'])[:20]:20s} {str(r['part_class'] or '-'):9s} "
                f"{str(r['jlcpcb_stock']):10s} {temp:12s} "
                f"{str(r['geometry_source'] or '-'):18s} {r['sch_pins']}/{r['pcb_pads']}"
            )
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    cid = normalize_cid(args.part)
    with connect_db(args.db) as conn:
        p = conn.execute("SELECT * FROM parts WHERE lcsc_id = ?", (cid,)).fetchone()
        if not p:
            print(json.dumps({"ok": False, "error": f"{cid} not found"}, ensure_ascii=False))
            return 1
        g = conn.execute("SELECT * FROM part_geometry WHERE lcsc_id = ?", (cid,)).fetchone()
        specs = conn.execute("SELECT attr_name, attr_value FROM part_specs WHERE lcsc_id = ? ORDER BY attr_name", (cid,)).fetchall()
        pins = conn.execute("SELECT * FROM part_pins WHERE lcsc_id = ? ORDER BY domain, seq", (cid,)).fetchall()
        stocks = conn.execute("SELECT * FROM stock_history WHERE lcsc_id = ? ORDER BY fetched_at DESC, id DESC LIMIT 5", (cid,)).fetchall()
        out = {
            "part": dict(p),
            "geometry": dict(g) if g else None,
            "specs": {r["attr_name"]: r["attr_value"] for r in specs},
            "pins": [dict(r) for r in pins],
            "stock_history_recent": [dict(r) for r in stocks],
        }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_check_stock(args: argparse.Namespace) -> int:
    """
    Live stock checker supporting two decoupled modes:
      1) DB-wide health check (default or --parts C1 C2): thresholds min_ok / min_warn
      2) Project BOM lot check (--bom bom.json --lot 120 --safety 5): compares JLCPCB stock
         against (qty_per_board * lot) and estimates per-board component cost at that lot.
    """
    bom_qty_map: dict[str, int] = {}
    target_cids: list[str] = []

    with connect_db(args.db) as conn:
        if args.bom:
            bom_data = json.loads(args.bom.read_text(encoding="utf-8"))
            bom_items = bom_data.get("items") if isinstance(bom_data, dict) else bom_data
            for item in bom_items:
                cid = normalize_cid(item["lcsc_id"])
                qty = int(item.get("qty_per_board") or item.get("qty") or 1)
                bom_qty_map[cid] = bom_qty_map.get(cid, 0) + qty
            target_cids = list(bom_qty_map.keys())
        elif args.parts:
            target_cids = [normalize_cid(c) for c in args.parts]
        else:
            rows = conn.execute("SELECT lcsc_id FROM parts WHERE status != 'deprecated' ORDER BY lcsc_id").fetchall()
            target_cids = [r["lcsc_id"] for r in rows]

        db_cids = {r["lcsc_id"] for r in conn.execute("SELECT lcsc_id FROM parts").fetchall()}
        report_items = []
        total_board_cost_usd = 0.0
        missing_from_db = []

        for idx, cid in enumerate(target_cids):
            if idx > 0 and args.delay > 0:
                time.sleep(args.delay)
            in_db = cid in db_cids
            if not in_db:
                missing_from_db.append(cid)

            data = fetch_part(cid, download_pdf=False, with_lcsc=args.with_lcsc)
            if in_db and data["status"] not in ("error",):
                record_stock_snapshot(conn, data)

            sp = data.get("supply") or {}
            bi = data.get("basic_info") or {}
            stock = sp.get("jlcpcb_stock")
            prices = sp.get("prices_usd") or []

            qty_per_board = bom_qty_map.get(cid)
            required_qty = (qty_per_board * args.lot) if (qty_per_board is not None and args.lot) else None
            margin_ratio = (round(stock / required_qty, 2) if (stock is not None and required_qty and required_qty > 0) else None)
            unit_price_at_lot = compute_unit_price(prices, required_qty) if required_qty else sp.get("unit_price_100pc")
            ext_cost_per_board = round(unit_price_at_lot * qty_per_board, 4) if (unit_price_at_lot is not None and qty_per_board) else None
            if ext_cost_per_board is not None:
                total_board_cost_usd += ext_cost_per_board

            # Verdict
            if stock is None or data["status"] in ("not_found", "error"):
                verdict = "ERROR"
            elif stock == 0:
                verdict = "NG_ZERO"
            elif required_qty is not None and stock < required_qty:
                verdict = "NG_SHORTAGE"
            elif required_qty is not None and margin_ratio is not None and margin_ratio < args.safety:
                verdict = "WARN_LOW_MARGIN"
            elif stock < args.min_warn:
                verdict = "NG_BELOW_POLICY" if not args.bom else "WARN_BELOW_5000"
            elif stock < args.min_ok:
                verdict = "WARN_WATCH"
            else:
                verdict = "OK"

            report_items.append(
                {
                    "lcsc_id": cid,
                    "in_db": in_db,
                    "mpn": bi.get("mpn"),
                    "part_class": sp.get("part_class"),
                    "jlcpcb_stock": stock,
                    "qty_per_board": qty_per_board,
                    "required_for_lot": required_qty,
                    "margin_ratio": margin_ratio,
                    "unit_price_usd": unit_price_at_lot,
                    "cost_per_board_usd": ext_cost_per_board,
                    "verdict": verdict,
                    "fetched_at": data["fetched_at"],
                }
            )

        _log_audit(
            conn,
            "stock_check",
            None,
            f"Checked {len(report_items)} parts (mode={'bom_lot_' + str(args.lot) if args.bom else 'db_health'})",
        )

    summary = {
        "checked_at": utc_now_iso(),
        "mode": "project_bom_lot" if args.bom else "db_health",
        "lot_size": args.lot if args.bom else None,
        "policy": {"min_ok": args.min_ok, "min_warn": args.min_warn, "lot_safety_ratio": args.safety if args.bom else None},
        "total_parts_checked": len(report_items),
        "missing_from_db": missing_from_db,
        "verdict_counts": {
            v: sum(1 for r in report_items if r["verdict"] == v)
            for v in sorted({r["verdict"] for r in report_items})
        },
        "estimated_parts_cost_per_board_usd": round(total_board_cost_usd, 4) if args.bom else None,
        "items": report_items,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    has_ng = any(r["verdict"].startswith("NG") or r["verdict"] == "ERROR" for r in report_items) or bool(missing_from_db)
    return 1 if has_ng else 0


def cmd_export_review(args: argparse.Namespace) -> int:
    with connect_db(args.db) as conn:
        payload = build_review_export(conn)
    header = (
        "# Our Basic Parts DB — Review-Time YAML Export\n"
        f"# Generated from: {args.db.name}\n"
        "# Note: Read-only review artifact generated explicitly at review checkpoints.\n"
        "#       Do NOT edit this YAML directly; mutate via tools/parts_db.py and re-export.\n\n"
    )
    yaml_text = header + dump_yaml(payload) + "\n"
    out_path: Path = args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(out_path.suffix + ".tmp")
    tmp.write_text(yaml_text, encoding="utf-8")
    tmp.replace(out_path)
    print(
        json.dumps(
            {
                "ok": True,
                "out": str(out_path),
                "total_parts": payload["review_export_meta"]["total_parts"],
                "anomaly_part_count": payload["review_export_meta"]["anomaly_part_count"],
                "anomalies": payload["integrity_anomalies"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Our Basic Parts DB (SQLite SSOT + Review-Time YAML Export)")
    p.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help=f"Path to SQLite DB (default: {DEFAULT_DB_PATH})")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("init", help="Initialize SQLite schema")
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("register", help="Fetch from JLCPCB/LCSC and register/update part(s) in DB")
    sp.add_argument("parts", nargs="+", help="One or more JLCPCB/LCSC C-numbers")
    sp.add_argument("--category", help="Role category (e.g. MCU, LDO, eFuse, Resistor, MLCC, LED, Connector)")
    sp.add_argument("--use", help="Primary use description")
    sp.add_argument("--notes", help="Engineering notes / datasheet gotchas")
    sp.add_argument("--voltage-max", type=float, help="Key max voltage rating (V)")
    sp.add_argument("--download-pdf", action="store_true", help="Download and cache verified original datasheet PDF")
    sp.add_argument("--pdf-dir", type=Path, help="Override PDF cache directory")
    sp.add_argument("--with-lcsc", action="store_true", help="Also query LCSC API for retail stock")
    sp.add_argument("--delay", type=float, default=0.35, help="Polite delay between API requests")
    sp.set_defaults(func=cmd_register)

    sp = sub.add_parser("update-meta", help="Update curated static metadata for an existing part")
    sp.add_argument("part", help="JLCPCB/LCSC C-number")
    sp.add_argument("--category", help="Role category")
    sp.add_argument("--use", help="Primary use description")
    sp.add_argument("--notes", help="Engineering notes / gotchas")
    sp.add_argument("--voltage-max", type=float, help="Max voltage rating (V)")
    sp.add_argument("--temp-min", type=float, help="Override operating temp min (C)")
    sp.add_argument("--temp-max", type=float, help="Override operating temp max (C)")
    sp.add_argument("--status", choices=["active", "watch", "deprecated"], help="Lifecycle status")
    sp.set_defaults(func=cmd_update_meta)

    sp = sub.add_parser("set-geometry", help="Set datasheet-verified body/courtyard/special keepouts (mm)")
    sp.add_argument("part", help="JLCPCB/LCSC C-number")
    sp.add_argument("--body", nargs=3, type=float, metavar=("W", "D", "H"), help="Body width, depth, height (mm)")
    sp.add_argument("--courtyard", nargs=4, type=float, metavar=("MIN_X", "MAX_X", "MIN_Y", "MAX_Y"), help="Courtyard bounds relative to origin (mm)")
    sp.add_argument("--keepouts-json", help="JSON array of special keepout zones (e.g. latch swing, USB edge offset)")
    sp.set_defaults(func=cmd_set_geometry)

    sp = sub.add_parser("import-easyeda", help="Import EasyEDA SCH pins & PCB footprint probe JSON")
    sp.add_argument("probe_json", type=Path, help="Path to JSON produced by probe_easyeda_part.mjs")
    sp.set_defaults(func=cmd_import_easyeda)

    sp = sub.add_parser("list", help="List parts in DB")
    sp.add_argument("--json", action="store_true", help="Output as JSON")
    sp.set_defaults(func=cmd_list)

    sp = sub.add_parser("show", help="Show full DB record for one part")
    sp.add_argument("part", help="JLCPCB/LCSC C-number")
    sp.set_defaults(func=cmd_show)

    sp = sub.add_parser("check-stock", help="Run live JLCPCB stock check (DB-wide or project BOM + lot)")
    sp.add_argument("--parts", nargs="+", help="Check only specific C-numbers")
    sp.add_argument("--bom", type=Path, help="Project BOM JSON ({items:[{lcsc_id, qty_per_board}]}) for decoupled lot check")
    sp.add_argument("--lot", type=int, default=120, help="Target production lot size for --bom check (default: 120)")
    sp.add_argument("--safety", type=float, default=5.0, help="Minimum stock/required safety multiplier for --bom (default: 5.0)")
    sp.add_argument("--min-ok", type=int, default=10000, help="DB policy OK threshold (default: 10000)")
    sp.add_argument("--min-warn", type=int, default=5000, help="DB policy warning/NG threshold (default: 5000)")
    sp.add_argument("--with-lcsc", action="store_true", help="Also query LCSC stock")
    sp.add_argument("--delay", type=float, default=0.35, help="Polite delay between API requests")
    sp.set_defaults(func=cmd_check_stock)

    sp = sub.add_parser("export-review", help="Generate Review-Time YAML export with integrity anomaly checks")
    sp.add_argument("--out", type=Path, default=DEFAULT_YAML_PATH, help=f"Output YAML path (default: {DEFAULT_YAML_PATH})")
    sp.set_defaults(func=cmd_export_review)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
