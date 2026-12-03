<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S03_LDO_TPS70933` — Smart Zone 高耐圧 3.3V PoL LDO（3M Parent ＋ `NT0301`）

- **親部品**: `U0301` — TI **`TPS70933DBVR`**（`C89347`, SOT-23-5, `30V` 動作 / `32V` 絶対最大, `150mA`, `1µA Iq`, `-40〜+125℃`）
- **実部品数**: 5 点（親 1 ＋ `N_C0301`/`N_C0302` `4.7µF 50V X7R 1206` ＋ `N_C0303` `100nF 50V 0603` ＋ `R0301` `0Ω 0805`）＋ **`NT0301`**（`ADX_RED_150_040`, `add_into_bom=false`）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, `CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 概要 ＆ 結線
`VBUS` 主幹線から `NT0301 (ADX_RED_150_040)` で `0.40 mm` 支線 `VBUS_LDO_IN` を分離し、`TPS70933DBVR` でオンボード 3.3V（`3V3_LDO_OUT`）を生成、`0Ω` 切離しジャンパ `R0301` 経由で `3V3` 電源レールへ供給する。Pin 3 (`EN`)・Pin 4 (`NC`) は TI SBVS186G §7.4 に従いネイティブ緑 `×` で完全孤立。

## 2. 下流申し送り（[audit.md](audit.md) §3.4 抜粋）
- **`EN` 孤立 ＆ 放熱**: `U0301.3 (EN)` スタブ/ビア禁止。`U0301.2 (GND)` は広大ベタ＋サーマルビア接続。
- **G7 `USER_GUIDE.md` 記載事項**: $5.5\,\text{V}$ 連続時の温度別上限（$50^\circ\text{C}: 150\,\text{mA}$ / $70^\circ\text{C}: \le 115\,\text{mA}$ / $85^\circ\text{C}: \le 85\,\text{mA}$）、$4.5\,\text{V}$ 最悪ドロップアウト（$\sim 120\,\text{mA}$）、出力累計容量上限 `$47\,\mu\text{F}$`（残余約 `$42\,\mu\text{F}$`）。
- **実厚・検品**: `C29823` 実厚 `1.90 mm`、`U0301` 実厚 `1.45 mm`、TI 正品 Marking `SDG` 検品。
