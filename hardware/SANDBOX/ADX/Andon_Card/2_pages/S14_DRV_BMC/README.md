<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S14_DRV_BMC` — BMC フォトMOS 一次側ローサイド MOSFET ドライバ（3M Parent）

- **親部品**: `Q1401` — **`AO3400A`**（`C20917`）
- **構成部品**: 実部品 **3 点**
- **独立監査**: [audit.md](audit.md) — **`PASS`**（`FAIL: 0 / WARN: 0 / PASS: 7`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
`AO3400A` (`Q1401`) で `BMC_LED_K` をローサイド駆動。`ADX_P04_BMC_CTRL` へ前段 `R1402 (10kΩ PD)` と `R1401 (100Ω)` を配置し、MCU リセット・UPDI 書込中はフェイルセーフ OPEN（`CORE-U 3V3` 負荷 `0mA OFF / 0.33mA ON`）を保証。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **一次側配置厳守**: `Q1401 / R1401 / R1402` は必ず `U1301` 一次側へ配置し、絶縁領域から `>= 2.0 mm` 離隔。
- **FW 契約**: Active-HIGH（`P04=HIGH` で BMC 閉）。起動時は出力ラッチ `LOW` 設定後に `DIR=OUT` とし内部 PU 禁止。
