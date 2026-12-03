<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S08_LED2_MID` — 1 列 3 段パトライト中段 RGB LED2（3M Parent）

- **親部品**: `LED0801` — **`XL-5050RGBC-2812B`**（`C2843785`）
- **構成部品**: 実部品 **2 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 4 / PASS: 3`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
パトライト中央段 `LED0801 (XL-5050RGBC-2812B)` ＋ `N_C0801 (100nF 50V X7R)`。`LED1_TO_LED2 → LED0801.4 (DIN)` を受信し `LED0801.2 (DOU) → LED2_TO_LED3` へ転送（チェーン Index 1、I/O Edge `X = 20.2 mm`、左右に `1.2 mm` 遮光リブ）。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **PCBA (`MSL-5` / `240±5℃`)**: `S07` 同一（24h フロアライフ・`60±5℃/24h` ベーキング・ピーク `240±5℃/6s`）。
- **中央段の熱結合対策**: 両側を `LED0701/0901` に挟まれるため `GND / VBUS_LED` 銅箔放熱を十分確保し、高温時の 3 段連続全白を FW 輝度制限でガード。
- **配置向き厳守**: **`rot = 0°`**（`6.2 mm` ピッチ両側クリアランス `2.20 mm` 確保）、Pin 3 (`GND`) 面取り確認。
