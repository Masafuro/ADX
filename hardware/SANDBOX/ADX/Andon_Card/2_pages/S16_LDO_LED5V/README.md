<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S16_LDO_LED5V` — `VBUS_LED` 専用 40V 耐圧 5.0V 保護 LDO（3M Parent ＋ `NT1601`）

- **親部品**: `U1601` — **`TPS7B6950DBVR`**（`C174327`）
- **構成部品**: 実部品 **3 点** ＋ **`NT1601`**（`ADX_RED_150_040`, `add_into_bom=false`） / 意図的 N.C. **1 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
`VBUS` 主幹線から `NT1601 (ADX_RED_150_040)` で `VBUS_LED_IN` を分離し、TI `TPS7B6950DBVR`（`40V` 動作 / `45V` AMR, `5.0V ±3% / 150mA`, `-40〜+105℃`, `EN` 無し・Pin 2 NC・Pin 3/4 GND）＋ `N_C1601 (4.7µF 50V X7R)` ＋ `N_C1602 (10µF 25V X5R)` で安定化 `VBUS_LED` を生成。`S01` `SMF12A (Vc=19.9V)` と 100% 保護協調しつつ、`VBUS=5.5V` 時も `<= 5.15V` に抑え、`VBUS=4.5V / 109mA` 最悪ドロップアウト時も `>= 3.63V >= 3.50V` を維持。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **同面直近コンデンサ ＆ 放熱ビア**: TI SLVSDI2 §10.1 準拠で `N_C1601 / N_C1602` を Top 面 `U1601` 直近（`1–3 mm`）配置。`Pin 3/4 (GND)` を広大 Top GND 銅＋サーマルビアで L2 GND へ接続（2L 1oz 最悪 `TJ ≈ 96.7℃ < 125℃`）。
- **低 IR 配線**: `VBUS=4.5V` 全白時の `+129 mV` 余裕保全のため、`VBUS → NT1601 → U1601 → VBUS_LED → LED0901` ループ抵抗 `< 0.45 Ω`（`0.50 mm` 目標幅・IR ドロップ `< 50 mV`）を維持。
- **`NT1601` ＆ PCBA**: G5 で `sync_reducer_pads.mjs`＋`verify_reducer_pads.py` 全項目 PASS、JLCPCB 備考記載。`TPS7B6950DBVR` は MSL-2（`260℃`）、Marking `ZAZT`、`Q3` 向き、`N_C1601` 実厚最大 `1.90 mm`。
