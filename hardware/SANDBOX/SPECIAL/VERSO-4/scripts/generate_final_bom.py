#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Gate 3 (P3-05): 3-Way Final BOM Lock Generator for VERSO-4 (Full PCBA + NT* 0-Leak Guard)

Cross-verifies:
  1. 3_nets/integrated/sch_bom_easyeda.csv (EasyEDA Pro exported integrated 44-page BOM)
  2. 2_pages/S01..S44/sheet.json (Frozen SSOT: 278 real comps + 10 NT*/K_NT* add_into_bom=false)
  3. parts_db/parts.sqlite (VERSO-4 Parts DB)

Produces:
  - 3_nets/final_bom.csv (JLCPCB-ready canonical BOM, 0 NT* leaks)
  - 3_nets/bom_lock.md (3-way verification report + 5pc / 10pc / 100pc cost breakdown)
"""
import csv
import hashlib
import json
import pathlib
import re
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES_DIR = ROOT / "2_pages"
NETS_DIR = ROOT / "3_nets"
INT_BOM = NETS_DIR / "integrated" / "sch_bom_easyeda.csv"
INT_NL = NETS_DIR / "integrated" / "sch_netlist_easyeda.json"
INT_REF = NETS_DIR / "integrated" / "project_ref.json"
DB_PATH = ROOT / "parts_db" / "parts.sqlite"


def main():
    # 0. Strict NT* 0-leak check on raw integrated EasyEDA BOM
    raw_bom_text = INT_BOM.read_text("utf-8-sig")
    nt_leaks = [ln for ln in raw_bom_text.splitlines() if re.search(r"(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_", ln, re.I)]
    assert not nt_leaks, f"FATAL NT* BOM LEAK in integrated sch_bom_easyeda.csv: {nt_leaks}"

    # 1. Load EasyEDA integrated BOM (TSV)
    eda_rows = {}
    with INT_BOM.open("r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for r in reader:
            lid = (r.get("Supplier Part") or "").strip()
            assert lid, f"Missing Supplier Part in EasyEDA BOM row: {r}"
            des_list = sorted(x.strip() for x in (r.get("Designator") or "").split(",") if x.strip())
            qty = int(r["Quantity"])
            assert qty == len(des_list), f"Qty mismatch in EasyEDA BOM for {lid}: qty={qty} vs {des_list}"
            if lid in eda_rows:
                # Merge if EasyEDA split same LCSC across different values/comments
                eda_rows[lid]["qty"] += qty
                eda_rows[lid]["designators"] = sorted(eda_rows[lid]["designators"] + des_list)
            else:
                eda_rows[lid] = {
                    "lcsc_id": lid,
                    "qty": qty,
                    "designators": des_list,
                    "comment": (r.get("Comment") or "").strip(),
                    "footprint": (r.get("Footprint") or "").strip(),
                    "mpn": (r.get("Manufacturer Part") or "").strip(),
                    "manufacturer": (r.get("Manufacturer") or "").strip(),
                }

    # 2. Load all 44 frozen sheet.json files & verify R9 freshness + netlist flags
    project_ref = json.loads(INT_REF.read_text("utf-8"))
    nl = json.loads(INT_NL.read_text("utf-8"))
    nl_flags = {}
    for comp in (nl.get("components") or {}).values():
        props = comp.get("props") or {}
        des = props.get("Designator")
        if des:
            nl_flags[des] = (
                str(props.get("Add into BOM", "")).strip().lower(),
                str(props.get("Convert to PCB", "")).strip().lower(),
            )

    ssot_by_lcsc = {}
    source_sha = {}
    nt_refs = []
    for sp in sorted(PAGES_DIR.glob("S*/sheet.json")):
        raw = sp.read_bytes()
        d = json.loads(raw.decode("utf-8"))
        pname = d["page"]["name"]
        source_sha[pname] = hashlib.sha256(raw).hexdigest()
        for c in d["components"]:
            ref = c["ref"]
            assert ref in nl_flags, f"{ref} missing from integrated netlist!"
            bom_f, pcb_f = nl_flags[ref]
            assert pcb_f == "yes", f"{ref} Convert to PCB != yes ({pcb_f})"
            if c.get("reducer_device"):
                assert c.get("add_into_bom") is False, f"{ref} missing add_into_bom=false!"
                assert bom_f == "no", f"NT* {ref} Add into BOM != no ({bom_f})!"
                nt_refs.append(ref)
                continue
            assert c.get("add_into_bom", True) is True, f"Real comp {ref} has add_into_bom=false!"
            assert bom_f == "yes", f"Real comp {ref} Add into BOM != yes ({bom_f})!"
            lid = c["lcsc_id"]
            ssot_by_lcsc.setdefault(lid, {"refs": [], "pages": set(), "values": set()})
            ssot_by_lcsc[lid]["refs"].append(ref)
            ssot_by_lcsc[lid]["pages"].add(pname.split("_")[0])
            ssot_by_lcsc[lid]["values"].add(c.get("value", ""))

    assert project_ref.get("source_sheets_sha256") == source_sha, "project_ref.json STALE vs 2_pages/S*/sheet.json!"
    assert len(nt_refs) == 10, f"Expected 10 NT*/K_NT* reducer pads, got {len(nt_refs)}: {nt_refs}"
    assert set(eda_rows.keys()) == set(ssot_by_lcsc.keys()), (
        f"LCSC set mismatch! eda-ssot={set(eda_rows)-set(ssot_by_lcsc)}, ssot-eda={set(ssot_by_lcsc)-set(eda_rows)}"
    )
    for lid in eda_rows:
        e_refs = eda_rows[lid]["designators"]
        s_refs = sorted(ssot_by_lcsc[lid]["refs"])
        assert e_refs == s_refs, f"Designator mismatch for {lid}: EasyEDA={e_refs} vs SSOT={s_refs}"

    # 3. Query VERSO-4 parts.sqlite
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    db_rows = {}
    for lid in sorted(eda_rows.keys()):
        row = conn.execute("SELECT * FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
        assert row is not None, f"Part {lid} missing from parts.sqlite!"
        d = dict(row)
        assert d.get("status") == "active", f"Part {lid} is NOT active in parts.sqlite (status={d.get('status')})!"
        sh = conn.execute("SELECT * FROM stock_history WHERE lcsc_id=? ORDER BY id DESC LIMIT 1", (lid,)).fetchone()
        if sh:
            d.update({f"sh_{k}": v for k, v in dict(sh).items()})
        db_rows[lid] = d
    conn.close()

    def lookup_tier_price(prices_json: str, order_qty: int, fallback: float) -> float:
        try:
            tiers = json.loads(prices_json or "[]")
            matched = None
            for t in sorted(tiers, key=lambda x: int(x.get("min_qty") or x.get("start") or 0)):
                qfrom = int(t.get("min_qty") or t.get("start") or 0)
                price = float(t.get("unit_price") or t.get("price") or 0)
                if qfrom > 0 and qfrom <= order_qty and price > 0:
                    matched = price
            if matched is not None:
                return matched
        except Exception:
            pass
        return fallback

    merged = []
    for lid, er in eda_rows.items():
        dr = db_rows[lid]
        sr = ssot_by_lcsc[lid]
        unit_price_100 = float(dr.get("sh_unit_price_100pc") or 0.0)
        unit_price_1 = float(dr.get("sh_unit_price_1pc") or unit_price_100)
        unit_price_5lot = lookup_tier_price(dr.get("sh_prices_json"), er["qty"] * 5, unit_price_1)
        unit_price_10lot = lookup_tier_price(dr.get("sh_prices_json"), er["qty"] * 10, unit_price_1)
        unit_price_100lot = lookup_tier_price(dr.get("sh_prices_json"), er["qty"] * 100, unit_price_100)
        part_class = (dr.get("sh_part_class") or "Unknown").strip()
        is_ext = part_class.lower() == "extended"
        stock = dr.get("sh_jlcpcb_stock") if dr.get("sh_jlcpcb_stock") is not None else (dr.get("sh_lcsc_stock") or 0)
        merged.append({
            "lcsc_id": lid,
            "designators": ",".join(er["designators"]),
            "qty": er["qty"],
            "pages": ",".join(sorted(sr["pages"])),
            "comment": er["comment"],
            "footprint": er["footprint"],
            "mpn": dr.get("mpn") or er["mpn"],
            "manufacturer": dr.get("manufacturer") or er["manufacturer"],
            "package": dr.get("package") or "",
            "part_class": part_class,
            "is_extended": is_ext,
            "stock": stock,
            "temp_min_c": dr.get("temp_min_c"),
            "temp_max_c": dr.get("temp_max_c"),
            "unit_price_1": unit_price_1,
            "unit_price_5lot": unit_price_5lot,
            "unit_price_10lot": unit_price_10lot,
            "unit_price_100lot": unit_price_100lot,
            "ext_price_5lot": unit_price_5lot * er["qty"],
            "ext_price_10lot": unit_price_10lot * er["qty"],
            "ext_price_100lot": unit_price_100lot * er["qty"],
            "has_3d": bool(dr.get("has_3d_model")),
        })
    merged.sort(key=lambda x: x["designators"])

    # Write 3_nets/final_bom.csv (JLCPCB-compatible canonical BOM)
    csv_path = NETS_DIR / "final_bom.csv"
    fieldnames = [
        "Comment", "Designator", "Footprint", "LCSC Part #", "Quantity",
        "Manufacturer Part", "Manufacturer", "JLCPCB Class", "Pages",
        "Temp Range (C)", "Unit Price @100lot (USD)", "Ext Price @100lot (USD)", "Stock (DB Snapshot)"
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for m in merged:
            tr = f"{m['temp_min_c']}~+{m['temp_max_c']}" if m["temp_min_c"] is not None else "N/A"
            w.writerow({
                "Comment": m["comment"],
                "Designator": m["designators"],
                "Footprint": m["footprint"],
                "LCSC Part #": m["lcsc_id"],
                "Quantity": m["qty"],
                "Manufacturer Part": m["mpn"],
                "Manufacturer": m["manufacturer"],
                "JLCPCB Class": m["part_class"],
                "Pages": m["pages"],
                "Temp Range (C)": tr,
                "Unit Price @100lot (USD)": f"{m['unit_price_100lot']:.4f}",
                "Ext Price @100lot (USD)": f"{m['ext_price_100lot']:.4f}",
                "Stock (DB Snapshot)": m["stock"],
            })

    total_comps = sum(m["qty"] for m in merged)
    total_unique = len(merged)
    basic_cnt = sum(1 for m in merged if not m["is_extended"])
    ext_cnt = sum(1 for m in merged if m["is_extended"])
    parts_5 = sum(m["ext_price_5lot"] for m in merged)
    parts_10 = sum(m["ext_price_10lot"] for m in merged)
    parts_100 = sum(m["ext_price_100lot"] for m in merged)
    ext_fee_total = ext_cnt * 3.0
    min_stock_part = min(merged, key=lambda x: x["stock"])

    lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 3 3-Way Final BOM ロック検証書（`bom_lock.md`）",
        "",
        f"- **対象プロジェクト**: `{project_ref['projectName']}`（全 **44 頁** `Frozen`・R9 `[FRESH]`）",
        f"- **3-Way 突合結果**: **100% PASS（実部品 {total_comps} 点 / {total_unique} ユニーク LCSC 品番、`NT*`/`K_NT*` {len(nt_refs)} 点 `{', '.join(sorted(nt_refs))}` BOM 混入 `0` 件）**",
        "  1. EasyEDA Pro 統合製造 BOM（[sch_bom_easyeda.csv](integrated/sch_bom_easyeda.csv)）",
        "  2. 凍結済 44 頁 SSOT（`2_pages/S01..S44/sheet.json`）",
        "  3. 専用部品棚 DB（[parts.sqlite](../parts_db/parts.sqlite)、全使用品番 `status='active'` 確認済）",
        "- **JLCPCB 提出用正本 BOM**: [final_bom.csv](final_bom.csv)",
        "",
        "## 1. 部品クラス ＆ 原価サマリー（USD、実ロットティア積算）",
        "",
        "| 項目 | 5 枚試作ロット | 10 枚ロット | 100 枚量産ロット |",
        "| :--- | --: | --: | --: |",
        f"| **パーツ単価計（1 枚あたり）** | `${parts_5:.4f}` | `${parts_10:.4f}` | `${parts_100:.4f}` |",
        f"| **JLCPCB Extended フィーダ費（`{ext_cnt}` 品番 × `$3.00` / ロット）** | `${ext_fee_total/5:.2f}` / 枚 (`${ext_fee_total:.0f}`計) | `${ext_fee_total/10:.2f}` / 枚 | `${ext_fee_total/100:.2f}` / 枚 |",
        f"| **パーツ＋フィーダ小計（1 枚あたり、PCB/SMT費別）** | **`${parts_5 + ext_fee_total/5:.2f}`** | **`${parts_10 + ext_fee_total/10:.2f}`** | **`${parts_100 + ext_fee_total/100:.2f}`** |",
        "",
        f"- **内訳**: Basic/Preferred **{basic_cnt} 品番** / Extended **{ext_cnt} 品番**（計 **{total_unique} 品番・{total_comps} 点**、3D モデル適合率 **{sum(1 for m in merged if m['has_3d'])}/{total_unique}**、最低在庫 `{min_stock_part['lcsc_id']}` `{min_stock_part['mpn']}` = **{min_stock_part['stock']:,}** 個）",
        "",
        f"## 2. 全 {total_unique} 品番 BOM テーブル（`0` `NT*` 混入確認済）",
        "",
        "| Designator | Qty | LCSC | MPN | Class | Pages | Temp (℃) | @100lot | Ext@100lot | Stock |",
        "| :--- | :-: | :---: | :--- | :-: | :--- | :---: | --: | --: | --: |",
    ]
    for m in merged:
        tr = f"{m['temp_min_c']}..+{m['temp_max_c']}" if m["temp_min_c"] is not None else "N/A"
        lines.append(
            f"| `{m['designators']}` | {m['qty']} | `{m['lcsc_id']}` | `{m['mpn']}` | {m['part_class']} | {m['pages']} | "
            f"`{tr}` | `${m['unit_price_100lot']:.4f}` | `${m['ext_price_100lot']:.4f}` | {m['stock']:,} |"
        )

    md_path = NETS_DIR / "bom_lock.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path} & {md_path} ({total_comps} comps / {total_unique} unique LCSC, Basic={basic_cnt}, Ext={ext_cnt}, 5lot=${parts_5:.2f}, 100lot=${parts_100:.2f}, NT* leaks=0)")


if __name__ == "__main__":
    main()
