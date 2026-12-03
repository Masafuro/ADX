<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S09_LED3_BTM` — 1 列 3 段パトライト下段 RGB LED3（3M Parent）

- **親部品**: `LED0901` — **`XL-5050RGBC-2812B`**（`C2843785`）
- **構成部品**: 実部品 **2 点** / 意図的 N.C. **1 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 4 / PASS: 3`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
パトライト最下段 `LED0901 (XL-5050RGBC-2812B)` ＋ `N_C0901 (100nF 50V X7R)`。`LED2_TO_LED3 → LED0901.4 (DIN)` を受信し、終端出力 `LED0901.2 (DOU)` は意図的 N.C.（ネイティブ緑 `×`）とする（チェーン Index 2、I/O Edge `X = 26.4 mm`）。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **PCBA (`MSL-5` / `240±5℃`)**: `S07` 同一（24h フロアライフ・ピーク `240±5℃/6s`）。
- **配置 ＆ `DOU` 孤立**: **`rot = 0°`**（`X = 26.4 mm`、`SPACE` 帯 `X = 28.9–31.2 mm` 保全）、`LED0901.2 (DOU)` パッドはスタブ無し完全孤立。
- **FW**: Index 2（bits 48..71, GRB MSB-first）、送信直後 `>= 120–150µs` LOW で 3 段同時ラッチ。
