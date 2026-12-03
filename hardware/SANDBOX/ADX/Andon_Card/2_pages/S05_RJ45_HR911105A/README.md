<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S05_RJ45_HR911105A` — マグネット内蔵 RJ45 ＆ `100BASE-TX` Separate-CT 終端（3M Parent）

- **親部品**: `J0501` — **`HR911105A`**（`C12074`）
- **構成部品**: 実部品 **10 点** / 意図的 N.C. **1 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
HanRun `HR911105A`（マグネット＋Bob Smith 終端＋2色 LED 内蔵）に対し、WIZnet 公式 Separate-CT 方式（`TCT = 3V3_AVDD`、`RCT = 100nF → GND`、`49.9Ω 1% × 4`）で `ETH_TX± / ETH_RX±` を終端。`SH1/SH2` 金属シェルは `1nF 2kV` (`C0503`) で AC 結合、`P8 (CHS GND)` は `GND` へ接続。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **THT ＆ 温度律速**: `HR911105A`（PA66 GF）は後付け THT はんだ必須。動作温度 **`0〜+70℃`** が本カード全体のシステム上限律速。
- **機構位置**: 右下 M3 禁止帯（`X = 77.0 mm`）回避のため **`X <= 67.5 mm`** へ配置。
- **差動 100Ω ＆ 終端**: `ETH_TX± / ETH_RX±` は `ETH_DIFF`（`0.22 mm` / ペア内 `0.20 mm`）で等長・L2 GND 無分断配線。
