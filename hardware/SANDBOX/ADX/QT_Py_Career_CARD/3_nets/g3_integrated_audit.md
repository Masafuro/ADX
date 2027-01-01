<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G3` 統合監査報告書（`One Net, One Rule`・パッド幅監査・3-Way BOM）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **作成日**: `2027-01-01`
- **独立横断監査 AI**: Read-Only サブエージェント (`8b03a08e-710d-4403-bab9-83192a4875bc`)
- **最終判定**: **`FAIL = 0`（全 5 項目 PASS）** → **`ReadyForApproval`**（人間承認にて `3_nets/approval.md` 発行・`G3` 凍結）

---

## 1. 独立 Read-Only 横断監査サマリー（`G3-CHK-01` 〜 `G3-CHK-05`）

| Check | 検証対象 | 判定 | 独立再計算証跡 |
| :-: | :--- | :-: | :--- |
| **G3-CHK-01** | 統合 ERC / PCB DRC | **PASS** | 回路図 DRC `strictPass=true, verbose=[]` / PCB 同期 `16` 部品・`17` ネット・非接続 DRC `0` 件 |
| **G3-CHK-02** | `One Net, One Rule` 100% 網羅 | **PASS** | 全 17 ネットを 4 NetClass（`VBUS_TRUNK`:2, `PWR_3V3`:1, `GND`:1, `SIGNAL`:13）へ 1:1 割当（欠落 0・重複 0）。`3V3` は `CN0101` から完全隔離。 |
| **G3-CHK-03** | 全パッド幅実測監査 (`pad_width_audit.json`) | **PASS** | 全 78 ピン（非 GND 60 ＋ GND 18）をライブ PCB 実測で突合。**全 60 非 GND パッドで違反 `0` 件・Reducer Pad (`NT*`) 不要 (`0` 個)**。最小余裕：`VBUS_TRUNK` `0.930 ≥ 0.90 mm` (`N_D0101.1`)、`PWR_3V3` `0.599 ≥ 0.40 mm` (`J0301.2`)、`SIGNAL` `0.599 ≥ 0.25 mm` (`J0301.3/4`)。 |
| **G3-CHK-04** | 3-Way BOM 整合 ＆ リーク監視 | **PASS** | `parts_shelf.json` ＝ `sch_netlist` ＝ `bom.csv`（すべて **11 ユニーク LCSC / 13 実装部品** 完全一致）。非 BOM/DNP（`R0301`, `R0302`, `J0401`）混入 `0` 件。全 11 実装 LCSC 在庫 `≥ 8,361` 個。 |
| **G3-CHK-05** | 電流容量（IPC-2221）＆ 2 層 DFM | **PASS** | `VBUS` `0.90 mm` (1oz): **2.21 A** @ΔT=10℃（PTC トリップ `1.5 A` に対し ΔT≈4.2℃）。最小線幅 `0.20 mm`・ビア `0.30/0.60` (`VBUS` `0.40/0.80`) すべて JLCPCB 2 層標準 DFM 余裕クリア。 |

---

## 2. 成果物一覧
- **NetRules / NetClass 定義**: [3_nets/net_rules.json](net_rules.json)
- **ライブ PCB 全 60 パッド幅監査**: [3_nets/pad_width_audit.json](pad_width_audit.json)
- **3-Way BOM 突合結果**: [3_nets/bom_3way_audit.json](bom_3way_audit.json)
- **凍結 BOM 正本**: [outputs/sch_bom_easyeda.csv](../outputs/sch_bom_easyeda.csv)
