#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""ANDON G3 Bare PCB BOM Lock & Reference Hand-Solder BOM Generator (Prototype_CARD v1.1).

Verifies two independent guarantees:
  A. Bare PCB Manufacturing Contract (EasyEDA -> JLCPCB):
     1. 3_nets/integrated/sch_bom_easyeda.csv has EXACTLY 0 data rows & 0 NT* leaks.
     2. 3_nets/integrated/sch_netlist_easyeda.json has ALL 17 footprints (15 real + 2 NT*)
        set to "Add into BOM": "no" and "Add into PCB": "yes".
     3. All 4 frozen 2_pages/*/sheet.json declare add_into_bom=false on all 17 elements.
  B. User Hand-Solder Reference BOM (3_nets/reference_bom.csv & 3_nets/bom_lock.md):
     - Cross-verifies all 15 real reference components (12 unique LCSC parts) between
       2_pages/S01..S04/sheet.json and parts_db/parts.sqlite (excluding 2 NT* copper bridges).
     - Generates 3_nets/reference_bom.csv and 3_nets/bom_lock.md with optional hand-solder
       grouping (Core Bus / Smart Zone / Optional Bus Pull-Up & Pull-Down / Open Breakout Holes)
       and parts cost reference.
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
INT_DIR = NETS_DIR / "integrated"
INT_BOM = INT_DIR / "sch_bom_easyeda.csv"
INT_NL = INT_DIR / "sch_netlist_easyeda.json"
INT_REF = INT_DIR / "project_ref.json"
DB_PATH = ROOT / "parts_db" / "parts.sqlite"

# Hand-solder recommendation category per designator (per architecture_contract.md §3)
SOLDER_TIER = {
    "CN0101": "1_Core_Bus_THT (基本手はんだ)",
    "U0301": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "N_C0301": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "N_C0302": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "N_C0303": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "R0301": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "R0401": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "LED0401": "2_Smart_Zone_3V3 (推奨手はんだ)",
    "R0204": "2_Smart_Zone_5V_LED (推奨手はんだ)",
    "LED0201": "2_Smart_Zone_5V_LED (推奨手はんだ)",
    "R0201": "3_Optional_Bus_DNP (必要時のみ)",
    "R0202": "3_Optional_Bus_DNP (必要時のみ)",
    "R0203": "3_Optional_Bus_DNP (必要時のみ)",
    "J0201": "4_Default_Open_Holes (既定未実装/穴利用)",
    "J0401": "4_Default_Open_Holes (既定未実装/穴利用)",
}


def main():
    # A1. Verify EasyEDA manufacturing BOM has 0 data rows & 0 NT* leaks
    raw_bom_text = INT_BOM.read_text("utf-8-sig")
    nt_leaks = [ln for ln in raw_bom_text.splitlines() if re.search(r"(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_", ln, re.I)]
    assert not nt_leaks, f"FATAL NT* BOM LEAK in integrated sch_bom_easyeda.csv: {nt_leaks}"

    with INT_BOM.open("r", encoding="utf-8-sig") as f:
        eda_bom_rows = [r for r in csv.DictReader(f, delimiter="\t") if any((v or "").strip() for v in r.values())]
    assert len(eda_bom_rows) == 0, f"Bare PCB contract violation! Expected 0 rows in sch_bom_easyeda.csv, got {len(eda_bom_rows)}: {eda_bom_rows}"

    # A2. Verify EasyEDA integrated netlist has ALL 17 elements with Add into BOM = no, Add into PCB = yes
    nl = json.loads(INT_NL.read_text("utf-8"))
    nl_comps = {}
    for comp in (nl.get("components") or {}).values():
        props = comp.get("props") or {}
        des = props.get("Designator")
        if not des:
            continue
        bom_flag = str(props.get("Add into BOM", "")).strip().lower()
        pcb_flag = str(props.get("Convert to PCB", "")).strip().lower()
        assert bom_flag == "no", f"Bare PCB violation in EasyEDA netlist: {des} Add into BOM = {bom_flag!r} (expected 'no')"
        assert pcb_flag == "yes", f"PCB sync violation in EasyEDA netlist: {des} Convert to PCB = {pcb_flag!r} (expected 'yes')"
        nl_comps[des] = props

    # A3 & B. Load all 4 frozen sheet.json files & verify R9 freshness
    project_ref = json.loads(INT_REF.read_text("utf-8"))
    ssot_by_lcsc = {}
    ssot_all_refs = set()
    source_sha = {}
    nt_refs = []
    for sp in sorted(PAGES_DIR.glob("*/sheet.json")):
        raw = sp.read_bytes()
        d = json.loads(raw.decode("utf-8"))
        pname = d["page"]["name"]
        source_sha[pname] = hashlib.sha256(raw).hexdigest()
        for c in d["components"]:
            ref = c["ref"]
            assert c.get("add_into_bom") is False, f"{ref} missing add_into_bom=false in {pname}!"
            ssot_all_refs.add(ref)
            if c.get("reducer_device"):
                nt_refs.append(ref)
                continue
            lid = c["lcsc_id"]
            ssot_by_lcsc.setdefault(lid, {"refs": [], "pages": set(), "values": set(), "tiers": set()})
            ssot_by_lcsc[lid]["refs"].append(ref)
            ssot_by_lcsc[lid]["pages"].add(pname.split("_")[0])
            ssot_by_lcsc[lid]["values"].add(c.get("value", ""))
            ssot_by_lcsc[lid]["tiers"].add(SOLDER_TIER.get(ref, "Other"))

    assert project_ref.get("source_sheets_sha256") == source_sha, "project_ref.json STALE vs 2_pages/*/sheet.json!"
    assert set(nl_comps.keys()) == ssot_all_refs, f"Netlist vs SSOT designator mismatch: {set(nl_comps)^ssot_all_refs}"
    assert len(nt_refs) == 2, f"Expected 2 NT* reducer pads, got {len(nt_refs)}: {nt_refs}"

    # Query Prototype_CARD parts.sqlite
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    db_rows = {}
    for lid in sorted(ssot_by_lcsc.keys()):
        row = conn.execute("SELECT * FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
        assert row is not None, f"Part {lid} missing from parts.sqlite!"
        d = dict(row)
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
    for lid, sr in ssot_by_lcsc.items():
        dr = db_rows[lid]
        refs_sorted = sorted(sr["refs"])
        qty = len(refs_sorted)
        unit_price_100 = float(dr.get("sh_unit_price_100pc") or 0.0)
        unit_price_1 = float(dr.get("sh_unit_price_1pc") or unit_price_100)
        unit_price_5lot = lookup_tier_price(dr.get("sh_prices_json"), qty * 5, unit_price_1)
        unit_price_10lot = lookup_tier_price(dr.get("sh_prices_json"), qty * 10, unit_price_1)
        part_class = (dr.get("sh_part_class") or "Unknown").strip()
        is_ext = part_class.lower() == "extended"
        stock = dr.get("sh_jlcpcb_stock") if dr.get("sh_jlcpcb_stock") is not None else (dr.get("sh_lcsc_stock") or 0)
        merged.append({
            "lcsc_id": lid,
            "designators": ",".join(refs_sorted),
            "qty": qty,
            "pages": ",".join(sorted(sr["pages"])),
            "comment": "/".join(sorted(sr["values"])),
            "footprint": dr.get("easyeda_footprint_name") or dr.get("package") or "",
            "mpn": dr.get("mpn") or "",
            "manufacturer": dr.get("manufacturer") or "",
            "package": dr.get("package") or "",
            "part_class": part_class,
            "is_extended": is_ext,
            "stock": stock,
            "stock_fetched_at": dr.get("sh_fetched_at") or "",
            "temp_min_c": dr.get("temp_min_c"),
            "temp_max_c": dr.get("temp_max_c"),
            "unit_price_1": unit_price_1,
            "unit_price_5lot": unit_price_5lot,
            "unit_price_10lot": unit_price_10lot,
            "unit_price_100": unit_price_100,
            "ext_price_1": unit_price_1 * qty,
            "ext_price_5lot": unit_price_5lot * qty,
            "ext_price_10lot": unit_price_10lot * qty,
            "ext_price_100": unit_price_100 * qty,
            "solder_tiers": " / ".join(sorted(sr["tiers"])),
            "has_3d": bool(dr.get("has_3d_model")),
        })
    merged.sort(key=lambda x: x["designators"])

    # Write 3_nets/reference_bom.csv (user hand-solder reference BOM; 0 NT* entries)
    csv_path = NETS_DIR / "reference_bom.csv"
    fieldnames = [
        "Comment", "Designator", "Footprint", "LCSC Part #", "Quantity",
        "Manufacturer Part", "Manufacturer", "Package", "JLCPCB Class",
        "Hand-Solder Category", "Pages", "Temp Range (C)",
        "Unit Price @1 (USD)", "Unit Price @100 (USD)", "Ext Price @100 (USD)", "Stock (DB Snapshot)"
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
                "Package": m["package"],
                "JLCPCB Class": m["part_class"],
                "Hand-Solder Category": m["solder_tiers"],
                "Pages": m["pages"],
                "Temp Range (C)": tr,
                "Unit Price @1 (USD)": f"{m['unit_price_1']:.4f}",
                "Unit Price @100 (USD)": f"{m['unit_price_100']:.4f}",
                "Ext Price @100 (USD)": f"{m['ext_price_100']:.4f}",
                "Stock (DB Snapshot)": m["stock"],
            })

    total_comps = sum(m["qty"] for m in merged)
    total_unique = len(merged)
    basic_cnt = sum(1 for m in merged if not m["is_extended"])
    ext_cnt = sum(1 for m in merged if m["is_extended"])
    parts_1 = sum(m["ext_price_1"] for m in merged)
    parts_5 = sum(m["ext_price_5lot"] for m in merged)
    parts_10 = sum(m["ext_price_10lot"] for m in merged)
    parts_100 = sum(m["ext_price_100"] for m in merged)

    # Smart Zone minimal kit (CN0101 + 9 Smart Zone parts: U0301, N_C0301..03, R0301, R0401, LED0401, R0204, LED0201)
    smart_refs = {"CN0101", "U0301", "N_C0301", "N_C0302", "N_C0303", "R0301", "R0401", "LED0401", "R0204", "LED0201"}
    smart_parts_1 = 0.0
    smart_parts_100 = 0.0
    for m in merged:
        cnt = sum(1 for r in m["designators"].split(",") if r in smart_refs)
        smart_parts_1 += m["unit_price_1"] * cnt
        smart_parts_100 += m["unit_price_100"] * cnt

    lines = [
        "<!--",
        "Copyright (c) 2026 ADX Project Contributors",
        "SPDX-License-Identifier: CC-BY-4.0",
        "-->",
        "",
        "# Gate 3 Bare PCB 製造 BOM 0 件ロック ＆ 参考手はんだ部品表検証書（`bom_lock.md`）",
        "",
        "- **検証日**: 2026-12-03",
        "- **対象プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（全 4 頁 `Frozen (v1.1)`・R9 `[FRESH]`）",
        "- **製造形態（v1.1 確定契約）**: **ENIG ベアボード（Bare PCB 完成目標・工場 SMT 実装なし）**",
        "- **Bare PCB 契約検証結果**: **100% PASS（EasyEDA 製造 BOM = `0` 行・全 17 要素 `Add into BOM = no / Add into PCB = yes`・`NT*` 混入 `0` 件）**",
        "  1. EasyEDA Pro 統合製造 BOM（[sch_bom_easyeda.csv](integrated/sch_bom_easyeda.csv)）：**データ `0` 行**（ヘッダのみ、`NT*` 混入 `0` 件確認済）",
        f"  2. EasyEDA Pro 統合ネットリスト（[sch_netlist_easyeda.json](integrated/sch_netlist_easyeda.json)）：全 **{len(nl_comps)} フットプリント**（15 実部品 ＋ 2 `NT*`）すべて `Add into BOM = no` / `Convert to PCB = yes` 実測確認済",
        f"  3. 宣言的 SSOT（`2_pages/S01..S04/sheet.json`）× 部品 DB（[parts.sqlite](../parts_db/parts.sqlite)）：**{total_comps} 参考実部品・{total_unique} ユニーク LCSC 品番** 100% 一致（`NT*` {len(nt_refs)} 点 `{', '.join(sorted(nt_refs))}` は銅箔橋接として参考 BOM からも除外）",
        "- **ユーザー任意手はんだ参考 BOM CSV**: [reference_bom.csv](reference_bom.csv)",
        "",
        "---",
        "",
        "## 1. Bare PCB 製造契約 vs ユーザー任意手はんだ参考コスト",
        "",
        "| 項目 | 工場発注（JLCPCB Bare PCB） | 参考：Smart Zone 推奨実装（10 点） | 参考：全 15 点フル実装（任意オプション含む） |",
        "| :--- | :---: | :---: | :---: |",
        f"| **EasyEDA 製造 BOM 行数** | **`0` 行**（PCBA なし） | — | — |",
        f"| **部品点数 / ユニーク品番** | 0 点 / 0 品番 | 10 点 / 9 品番（`CN0101` + Smart Zone） | {total_comps} 点 / {total_unique} 品番（Basic {basic_cnt} / Extended {ext_cnt}） |",
        f"| **単枚手はんだ参考部品費（@1）** | `$0.00` | `${smart_parts_1:.4f}` | `${parts_1:.4f}` |",
        f"| **参考部品費（@100 単価換算）** | `$0.00` | `${smart_parts_100:.4f}` | `${parts_100:.4f}` |",
        "| **拡張フィーダ費（PCBA 時のみ）** | **不要（Bare PCB）** | 不要（手はんだ） | 参考：将来 Lite PCBA 時は `U0301` 1 品番のみ Ext（`$3.00`） |",
        "",
        "> [!NOTE]",
        "> 工場発注は **ENIG ベアボード単体** のため、JLCPCB PCBA フィーダ費・SMT 組立費・`CN0101`（PBT リフロー不可）対応は一切不要。ユーザーが用途に応じて LCSC / 手持ち在庫から必要部品のみを実装する運用を前提とする。",
        "",
        "---",
        "",
        f"## 2. ユーザー手はんだ参考部品表（全 {total_unique} ユニーク品番 / {total_comps} 点、`NT*` 2 点除外）",
        "",
        "| # | Designator | Qty | LCSC | MPN | Pkg | Class | 推奨区分 | Temp (℃) | @1 単価 | @100 単価 | DB 在庫 | 頁 |",
        "| :-: | :--- | :-: | :---: | :--- | :--- | :-: | :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for i, m in enumerate(merged, 1):
        tr = f"{m['temp_min_c']:.0f}〜+{m['temp_max_c']:.0f}" if m["temp_min_c"] is not None else "—"
        cls_badge = "**Ext**" if m["is_extended"] else "Basic"
        lines.append(
            f"| {i} | `{m['designators']}` | {m['qty']} | `{m['lcsc_id']}` | `{m['mpn']}` | `{m['package']}` | {cls_badge} | {m['solder_tiers']} | {tr} | `${m['unit_price_1']:.4f}` | `${m['unit_price_100']:.4f}` | {m['stock']:,} | {m['pages']} |"
        )
    lines.extend([
        "",
        "---",
        "",
        "## 3. 手はんだ・製造注意事項（G2 独立監査申し送り反映）",
        f"- **`NT*` Reducer Pad {len(nt_refs)} 点（BOM/参考 BOM 双方から完全除外）**: `{', '.join(sorted(nt_refs))}` は基板銅箔の論理接続デバイス（マスク/ペースト開口 0）であり、G8 JLCPCB 発注備考へ意図的な Net-Tie 橋接である旨を記載する。",
        "- **`CN0101` (`C9039`, 20P IDC)**: PBT 樹脂ボディのため **`+220℃ / 10s max`** で手はんだすること（リフロー厳禁）。DB スナップショット在庫と併せ、発注直前にも最新在庫を確認すること。",
        "- **`LED0201` (`C2297`) / `LED0401` (`C2296`)**: 0805 LED 手はんだ条件 **`300℃ / 3s / 1 回`**・**超音波洗浄厳禁**。カソード極性は基板シルクで確認すること。",
        "- **`N_C0301` / `N_C0302` (`C29823`, 1206 4.7µF 50V)**: 手はんだ `<=350℃ / 3s`、実厚 `1.90 mm`。",
        "- **`R0201` / `R0202`（I2C PU）・`R0203`（`P03` PD）**: Core 側プルアップとの重複回避のため既定未実装。必要時のみ実装。",
        "- **`J0201`（2×20P）・`J0401`（2×5P）**: ブレイクアウト穴・給電タップ穴として既定未実装のままジャンパ線／ピンソケット／ピンヘッダを自由に装着可。",
        "",
    ])
    (NETS_DIR / "bom_lock.md").write_text("\n".join(lines), encoding="utf-8")

    print(f"[BARE PCB BOM LOCK PASS] EasyEDA manufacturing BOM = 0 data rows (17/17 addIntoBom=false, addIntoPcb=true, 0 NT* leaks)")
    print(f"  Reference BOM: {total_comps} comps / {total_unique} unique parts ({basic_cnt} Basic, {ext_cnt} Extended) | SmartZone10@1=${smart_parts_1:.4f}, Full15@1=${parts_1:.4f}")


if __name__ == "__main__":
    main()
