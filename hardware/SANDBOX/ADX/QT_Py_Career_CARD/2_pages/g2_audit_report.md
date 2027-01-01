<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G2` 完了・独立 Read-Only 監査報告書（`2_pages/`）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **監査日時**: `2027-01-01`
- **独立監査 AI**: Read-Only サブエージェント (`8d034fe6-b4cf-4c2c-82ab-3735b577a6af`)
- **最終判定**: **`FAIL = 0`（全 6 項目 PASS / WARN 0 / FAIL 0）** → **`ReadyForApproval`**（人間による EasyEDA Pro 原本レビュー ＆ G2 承認待ち）

---

## 1. 監査履歴（ANDON 三権分立サイクル）

1. **初回独立監査（`FAIL = 1`）**: 電気接続・極性・DRC・BOM は 100% PASS だったが、独立監査 AI が `CHK-06`（視認性）で `S02` の `J0201`/`J0202` ポート文字重なりと `S03` の `J0301` 向き反転によるボディ貫通配線を指摘。
2. **修正 ＆ 再エクスポート**: `J0201/J0202` 間隔拡大（`x=230 / x=650`）、`J0301` 左右ミラー反転（`rot=90, mirror=true`・全 6 ピン右出し）、`LED_VBUS_K`/`LED_3V3_K` 間隔拡大、`S04` 電源フラグ整列を実施し再エクスポート。
3. **再監査（`FAIL = 0`・全 6 項目 PASS）**: 独立監査 AI が最新 4 枚 PNG・DRC・Netlist・BOM をすべて再検疫し **`FAIL = 0`** を確定。

---

## 2. 独立監査結果サマリー（`CHK-01` 〜 `CHK-06`）

| Check | 検証対象 | 判定 | 一次証跡 |
| :-: | :--- | :-: | :--- |
| **CHK-01** | `ADX-BUS v5.0` 20P ピン配列 (`CN0101`) | **PASS** | 全 20 ピンが `ADX_PINOUT.md` §3 / `8858_formfactor.md` §4.1 と完全一致。`CN0101` 上に `3V3` ゼロ。 |
| **CHK-02** | 極性 ＆ 保護回路 (`N_D0101`, LEDs, `F0101`) | **PASS** | `N_D0101` (`1:C→VBUS, 2:A→GND`)、`LED0101` (`1:A→VBUS, 2:K→R0101`)、`LED0201` (`1:+→3V3, 2:-→R0201`)、`F0101` (`1:VBUS_QTPY, 2:VBUS`) 完全検証。 |
| **CHK-03** | `Adafruit QT Py` 14P ピン配列 (`J0201/J0202`) | **PASS** | USB-C `-Y` 設置時の `J0201` (左 7P) / `J0202` (右 7P) 全 14 ピン完全一致・文字視認性 100%。 |
| **CHK-04** | フロント `STEMMA QT` ＆ DNP (`J0301`, `R0301/02`) | **PASS** | `J0301` (`1:GND, 2:3V3, 3:SDA, 4:SCL, 5/6:GND`) 検証済。`R0301/0302` は `Add into BOM: no` で BOM 混入 0 件。 |
| **CHK-05** | 左寄せ `1×16P` 引き出し列 (`J0401`) | **PASS** | Pin 1..16 (`G, P1..P7, G, P8..P11, 3V, 5V, G`) 完全一致、`Add into BOM: no` で BOM 混入 0 件。 |
| **CHK-06** | EasyEDA DRC・BOM 整合・図面視認性 | **PASS** | **DRC**: `strictPass: true, verbose: []`。<br>**BOM**: 実装 13 点 / 11 ユニーク LCSC 品番すべて `0_concept/parts_shelf.json` と完全一致、リーク 0 件。<br>**視認性**: 全 4 頁の配線・ラベル・シンボル向きすべてクリーン。 |

---

## 3. G1 文書に対する軽微な記録メモ（非ブロッキング・トレーサビリティ用）
独立監査 AI により以下 2 点の G1 文書上の誤記が記録された（EasyEDA Pro 実体回路図・ネットリスト・BOM は 100% 正確）：
1. `LED0101` (`C2297`)・`LED0201` (`C2296`) の EasyEDA 実シンボルピン番号は **`Pin 1 = Anode (A/+)` / `Pin 2 = Cathode (K/-)`**（G1 契約書表中の仮記 `2(A)/1(K)` に対し、実体回路図は実測ピン名に基づき正しく接続済）。
2. 実装 BOM のユニーク LCSC 品番数は **`11` 品番**（Extended 5 種 ＋ Basic 6 種 ＝ 計 13 実装部品；G1 契約書サマリの誤記 `10` に対し、BOM CSV ＆ `parts_shelf.json` は正確に `11`）。

---

## 4. 成果物リンク
- `S01_BUS_BOX20P`: [2_pages/S01_BUS_BOX20P/schematic.png](S01_BUS_BOX20P/schematic.png)
- `S02_QTPY_SLOT`: [2_pages/S02_QTPY_SLOT/schematic.png](S02_QTPY_SLOT/schematic.png)
- `S03_FRONT_QT`: [2_pages/S03_FRONT_QT/schematic.png](S03_FRONT_QT/schematic.png)
- `S04_BREAKOUT_16P`: [2_pages/S04_BREAKOUT_16P/schematic.png](S04_BREAKOUT_16P/schematic.png)
- EasyEDA Pro 生出力: [outputs/sch_drc_report.json](../outputs/sch_drc_report.json) / [outputs/sch_netlist_easyeda.json](../outputs/sch_netlist_easyeda.json) / [outputs/sch_bom_easyeda.csv](../outputs/sch_bom_easyeda.csv) / [outputs/project_state.json](../outputs/project_state.json)
