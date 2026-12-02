<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S12_LED_DRV_Q501` — `LED_SYS` 青色駆動 N-MOSFET（3M Parent）

- **親部品**: `Q1201` — AOS **`AO3400A`**（`C20917`, `SOT-23-3`, `-55〜+150℃`）
- **実部品数**: 2 点（親 1 ＋ `R1201 100kΩ` 1、`NT*` 不要・0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`S05` からの `USB_COM_DET`（3.3V）を受け、`S11` の `LED1101` 青ダイ（`LED_SYS_B_K`）をローサイド駆動して Mode 3 のシアン表示を実現する。`R1201 = 100 kΩ` により `3V3 = 0V` 先挿し時の `U0501` Hi-Z でもゲートを確実に GND 固定する（Mode 1/2 消費 `0 µA`、Mode 3 `33 µA`）。$V_{DS,\max} = 30\text{ V} > 19.9\text{ V}$ サージクランプで安全。

## 2. 下流への申し送り事項（PCB / Phase 3 / Bring-Up）
- Phase 3 統合で単独 `SHOWDANDLING` 1 件（`LED_SYS_B_K`）が 0 になること、Phase 4 で `SOT-23-3-...-BR` の実パッド（1=G, 2=S, 3=D）を確認。`LED1101` 近傍配置、`R1201` ゲート直近配置。
