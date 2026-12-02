<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S14_LED_DRV_Q502` — `LED_MCU` PWM 駆動 N-MOSFET（3M Parent）

- **親部品**: `Q1401` — AOS **`AO3400A`**（`C20917`, `SOT-23-3`, `-55〜+150℃`）
- **実部品数**: 2 点（親 1 ＋ `R1401 1kΩ` 1、`NT*` 不要・0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`S09` (`U0901.10 PB4` `TCA0 WO1*`) の PWM 信号 `MCU_LED_PWM` をゲート電流制限抵抗 `R1401 = 1 kΩ` 経由で受け（スパイク `<= 3.30 mA`）、`S13` `LED1301` のアンバー電流（`LED_MCU_K`）をローサイド PWM 調光する。MCU リセット時のゲート GND 固定は `S09` 側 `R0903 (100kΩ)` が担う。

## 2. 下流への申し送り事項（PCB / PCBA / FW）
- **FW 推奨**: 8-bit 全域完全単調のため PWM 周波数は **`1 kHz`** 推奨（2 kHz は最上端 254/255 のみ微小遅延伸張）。
- **PCB / PCBA**: `R1401` は `Q1401.1 (G)` 直近配置（0603 ±1% ボディマーキングは **`01B`**）、`MCU_LED_PWM` はアナログセンス線から離隔、Phase 3 で `R0903` 閉合および `SHOWDANDLING` 3 件解消を確認。
- **軽微美観 (`WARN-01`)**: `Q502_GATE` ラベルの `T` 文字が縦配線 `x=500` に軽微接触（判読可）。
