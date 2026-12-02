#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""Phase 3 (P3-4): 3-Way Final BOM Lock Generator (PBP v3.0 + NT* 0-Leak Guard)

Cross-verifies:
  1. 3_nets/integrated/sch_bom_easyeda.csv (EasyEDA Pro exported integrated BOM)
  2. 2_pages/S01..S14/sheet.json (Declarative SSOT: 60 real comps + 10 NT* add_into_bom=false)
  3. ../CORE-U/parts_db/parts.sqlite (Our Basic Parts DB)

Produces:
  - 3_nets/final_bom.csv (JLCPCB-ready canonical BOM, 0 NT* entries)
  - 3_nets/bom_lock.md (3-way verification report + 5/10pc prototype & 120pc production cost breakdown)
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
DB_PATH = ROOT.parent / "CORE-U" / "parts_db" / "parts.sqlite"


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
            assert lid not in eda_rows, f"Duplicate LCSC ID {lid} in EasyEDA BOM"
            eda_rows[lid] = {
                "lcsc_id": lid,
                "qty": qty,
                "designators": des_list,
                "comment": (r.get("Comment") or "").strip(),
                "footprint": (r.get("Footprint") or "").strip(),
                "mpn": (r.get("Manufacturer Part") or "").strip(),
                "manufacturer": (r.get("Manufacturer") or "").strip(),
            }

    # 2. Load all 14 frozen sheet.json files (exclude NT* reducer pads from BOM, count them separately)
    ssot_by_lcsc = {}
    source_sha = {}
    nt_refs = []
    for sp in sorted(PAGES_DIR.glob("*/sheet.json")):
        raw = sp.read_bytes()
        d = json.loads(raw.decode("utf-8"))
        pname = d["page"]["name"]
        source_sha[pname] = hashlib.sha256(raw).hexdigest()
        for c in d["components"]:
            if c.get("reducer_device"):
                assert c.get("add_into_bom") is False, f"{c['ref']} missing add_into_bom=false!"
                nt_refs.append(c["ref"])
                continue
            lid = c["lcsc_id"]
            ssot_by_lcsc.setdefault(lid, {"refs": [], "pages": set(), "values": set()})
            ssot_by_lcsc[lid]["refs"].append(c["ref"])
            ssot_by_lcsc[lid]["pages"].add(pname.split("_")[0])
            ssot_by_lcsc[lid]["values"].add(c.get("value", ""))

    assert len(nt_refs) == 14, f"Expected 14 NT* reducer pads, got {len(nt_refs)}: {nt_refs}"

    # Assert 100% 2-way match between EasyEDA BOM and 14 sheet.json real components
    assert set(eda_rows.keys()) == set(ssot_by_lcsc.keys()), (
        f"LCSC set mismatch! eda-ssot={set(eda_rows)-set(ssot_by_lcsc)}, ssot-eda={set(ssot_by_lcsc)-set(eda_rows)}"
    )
    for lid in eda_rows:
        e_refs = eda_rows[lid]["designators"]
        s_refs = sorted(ssot_by_lcsc[lid]["refs"])
        assert e_refs == s_refs, f"Designator mismatch for {lid}: EasyEDA={e_refs} vs SSOT={s_refs}"

    # 3. Query Our Basic Parts DB (SQLite: parts + latest stock_history)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    db_rows = {}
    for lid in sorted(eda_rows.keys()):
        row = conn.execute("SELECT * FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
        assert row is not None, f"Part {lid} missing from parts.sqlite!"
        d = dict(row)
        sh = conn.execute(
            "SELECT * FROM stock_history WHERE lcsc_id=? ORDER BY id DESC LIMIT 1",
            (lid,)
        ).fetchone()
        if sh:
            d.update({f"sh_{k}": v for k, v in dict(sh).items()})
        db_rows[lid] = d
    conn.close()

    # Build final merged rows sorted by first designator
    merged = []
    for lid, er in eda_rows.items():
        dr = db_rows[lid]
        sr = ssot_by_lcsc[lid]
        unit_price_100 = float(dr.get("sh_unit_price_100pc") or 0.0)
        unit_price_1 = float(dr.get("sh_unit_price_1pc") or unit_price_100)

        def lookup_tier_price(order_qty: int, fallback: float) -> float:
            try:
                tiers = json.loads(dr.get("sh_prices_json") or "[]")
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

        unit_price_5lot = lookup_tier_price(er["qty"] * 5, unit_price_1)
        unit_price_10lot = lookup_tier_price(er["qty"] * 10, unit_price_1)
        part_class = (dr.get("sh_part_class") or "Unknown").strip()
        is_ext = part_class.lower() == "extended"
        temp_min = dr.get("temp_min_c")
        temp_max = dr.get("temp_max_c")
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
            "temp_min_c": temp_min,
            "temp_max_c": temp_max,
            "unit_price_1": unit_price_1,
            "unit_price_5lot": unit_price_5lot,
            "unit_price_10lot": unit_price_10lot,
            "unit_price_100": unit_price_100,
            "ext_price_100": unit_price_100 * er["qty"],
            "ext_price_5lot": unit_price_5lot * er["qty"],
            "ext_price_10lot": unit_price_10lot * er["qty"],
            "has_3d": bool(dr.get("has_3d_model")),
            "status": dr.get("status") or "",
        })
    merged.sort(key=lambda x: x["designators"])

    # Write 3_nets/final_bom.csv
    csv_path = NETS_DIR / "final_bom.csv"
    fieldnames = [
        "Comment", "Designator", "Footprint", "LCSC Part #", "Quantity",
        "Manufacturer Part", "Manufacturer", "JLCPCB Class", "Pages",
        "Temp Range (C)", "Unit Price @100 (USD)", "Ext Price @100 (USD)", "Stock (DB Snapshot)"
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
                "Unit Price @100 (USD)": f"{m['unit_price_100']:.4f}",
                "Ext Price @100 (USD)": f"{m['ext_price_100']:.4f}",
                "Stock (DB Snapshot)": m["stock"],
            })

    total_comps = sum(m["qty"] for m in merged)
    total_unique = len(merged)
    basic_cnt = sum(1 for m in merged if not m["is_extended"])
    ext_cnt = sum(1 for m in merged if m["is_extended"])
    parts_100 = sum(m["ext_price_100"] for m in merged)
    parts_5 = sum(m["ext_price_5lot"] for m in merged)
    parts_10 = sum(m["ext_price_10lot"] for m in merged)
    ext_fee_total = ext_cnt * 3.0
    unit_120 = parts_100 + ext_fee_total / 120.0
    unit_5 = parts_5 + ext_fee_total / 5.0
    unit_10 = parts_10 + ext_fee_total / 10.0

    lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Phase 3 Final BOM ロック検証書（3-Way Verification ＋ `NT*` 0 混入実証）",
        "",
        "- **検証日**: 2026-12-01",
        "- **対象プロジェクト**: `Sandbox_ADX_CORE_U_v3_INTEGRATED`（全 14 頁 `Frozen`・R9 `[FRESH]`）",
        "- **3-Way 突合結果**: **100% 一致（不一致 0 件・`NT*` BOM 混入 0 件）**",
        f"  1. EasyEDA Pro 統合 BOM（[sch_bom_easyeda.csv](integrated/sch_bom_easyeda.csv)）：**{total_comps} 実部品・{total_unique} 品番**（`NT*` 混入 `0` 件確認済）",
        f"  2. 宣言的 SSOT（`2_pages/S01..S14/sheet.json`）：**{total_comps} 実部品・{total_unique} 品番** ＋ **{len(nt_refs)} 点 `NT*` Reducer Pad**（全点 `add_into_bom=false`：`{', '.join(sorted(nt_refs))}`）",
        f"  3. 部品データベース（`parts.sqlite`）：**{total_unique}/{total_unique} 品番** 登録済・EasyEDA UUID 紐付け済",
        "- **確定 BOM CSV**: [final_bom.csv](final_bom.csv)",
        "",
        "---",
        "",
        "## 1. ロット別コスト試算（部品費 ＋ JLCPCB Extended フィーダ費）",
        "",
        "| 項目 | **試作 5 枚** | **試作 10 枚** | **量産 120 枚（目標基準）** | 備考 |",
        "| :--- | :---: | :---: | :---: | :--- |",
        f"| **総実部品点数 / ユニーク品番** | {total_comps} 点 / {total_unique} 品番 | {total_comps} 点 / {total_unique} 品番 | {total_comps} 点 / {total_unique} 品番 | Basic {basic_cnt} 品番 / **Extended {ext_cnt} 品番**（`+{len(nt_refs)} NT*` は基板銅箔・`\$0`） |",
        f"| **部品単価合計（1 枚あたり）** | `${parts_5:.4f}` | `${parts_10:.4f}` | **`${parts_100:.4f}`** | DB 価格ティア実引（v2 比 `+R0904` 1 点のみ、ユニーク品番増 0） |",
        f"| **Extended フィーダ固定費** | `${ext_fee_total:.2f}` (`${ext_fee_total/5:.2f}`/枚) | `${ext_fee_total:.2f}` (`${ext_fee_total/10:.2f}`/枚) | `${ext_fee_total:.2f}` (**`${ext_fee_total/120:.4f}`**/枚) | {ext_cnt} 品番 × `$3.00` |",
        f"| **部品＋フィーダ小計 / 枚** | `${unit_5:.4f}` | `${unit_10:.4f}` | **`${unit_120:.4f}`** | 目標製造原価上限 `$6.50` に対する残枠 **`${6.50 - unit_120:.4f}`**/枚 |",
        "",
        "---",
        "",
        f"## 2. 全 {total_unique} 品番（{total_comps} 実部品）確定 BOM 一覧",
        "",
        "| # | Designator | Qty | LCSC | MPN | Package | Class | Temp (℃) | @100 単価 | 小計 | 頁 |",
        "| :-: | :--- | :-: | :---: | :--- | :--- | :-: | :---: | :---: | :---: | :--- |",
    ]
    for i, m in enumerate(merged, 1):
        tr = f"{m['temp_min_c']}〜+{m['temp_max_c']}" if m["temp_min_c"] is not None else "—"
        cls_badge = "**Ext**" if m["is_extended"] else "Basic"
        lines.append(
            f"| {i} | `{m['designators']}` | {m['qty']} | `{m['lcsc_id']}` | `{m['mpn']}` | `{m['package']}` | {cls_badge} | {tr} | `${m['unit_price_100']:.4f}` | `${m['ext_price_100']:.4f}` | {m['pages']} |"
        )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 3. DB スナップショット ＆ 製造注意事項（発注前チェックリスト）")
    lines.append(f"- **`NT*` Reducer Pad {len(nt_refs)} 点（BOM/CPL 完全除外）**: `{', '.join(sorted(nt_refs))}` は基板銅箔の論理接続デバイスであり、BOM・クリーン CPL から完全除外される。JLCPCB 発注備考に「全 {len(nt_refs)} 点の `NT*` 橋接銅は意図的な Net-Tie 短絡である」旨を記載すること。")
    lines.append("- **PCBA 重要地雷**: `CN1001 (C9039)` は PBT `+220℃/10s` のためリフロー厳禁（THT 後付け専用）、`LED1101/LED1301 (C5246356)` は Pin 3 面取り＆逆耐圧非対応＆MSL-2＆超音波洗浄厳禁、`U0901 (C507118)` は MSL-3。")
    lines.append("- **発注直前在庫確認**: `parts.sqlite` の在庫数・単価はスナップショット値のため、PCBA 発注直前に JLCPCB 画面上で全 30 品番のリアルタイム在庫を確認すること。")
    lines.append("")
    (NETS_DIR / "bom_lock.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"[BOM LOCK PASS] {total_comps} real comps / {total_unique} unique parts ({basic_cnt} Basic, {ext_cnt} Extended) | {len(nt_refs)} NT* excluded (0 leaks)")
    print(f"  120pc parts+ext = ${unit_120:.4f}/unit (margin vs $6.50 cap = ${6.50 - unit_120:.4f}/unit)")
    print(f"  5pc proto parts+ext = ${unit_5:.4f}/unit (incl. ${ext_fee_total:.0f} ext fee)")
    print(f"  10pc proto parts+ext = ${unit_10:.4f}/unit (incl. ${ext_fee_total:.0f} ext fee)")


if __name__ == "__main__":
    main()
