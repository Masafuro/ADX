<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S07_LED1_TOP` — 1 列 3 段パトライト上段 RGB LED1（3M Parent）

- **親部品**: `LED0701` — **`XL-5050RGBC-2812B`**（`C2843785`）
- **構成部品**: 実部品 **2 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 4 / PASS: 3`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
XINGLIGHT `XL-5050RGBC-2812B`（`VDD = 3.5〜5.5V`, `12mA/ch = 36mA max`, `4kHz` PWM, 内蔵 POR）を `VBUS_LED`（`S16` 安定化 `5.0V`）で駆動し、`N_C0701 (100nF 50V X7R)` で直近バイパス。`LED_DIN_5V → LED0701.4 (DIN)` を受信し `LED0701.2 (DOU) → LED1_TO_LED2` へ整形転送（チェーン Index 0、I/O Edge `X = 14.0 mm`）。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **PCBA 厳重管理 (`MSL-5` ＆ 低温リフロー)**: 開封後フロアライフ **24 時間**（超過時 `60±5℃ / 24h` ベーキング）、推奨リフローピーク **`240±5℃ / 6s`（最大 `260℃ / 6s`）**、片面 1 回リフロー徹底。
- **配置向き厳守 (`rot = 0°` 必須)**: `pad_bbox = 3.998 (X) × 6.500 (Y) mm` のため `6.2 mm` X ピッチ上で **`90°/270°` 回転厳禁（パッド衝突）**。コーナー面取りは **Pin 3 (`GND`)**。
- **FW タイミング**: `ATtiny1616 10MHz` で `T0H = 300ns (3clk)`, `T1H = 700ns (7clk)`, `Trst >= 120–150µs`, 72bit 送信中割込禁止、ウォームリセット時 `(0,0,0)×3` クリア＆高温時全白輝度上限管理。
