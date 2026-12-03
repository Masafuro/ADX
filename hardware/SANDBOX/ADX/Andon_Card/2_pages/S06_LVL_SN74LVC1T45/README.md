<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S06_LVL_SN74LVC1T45` — `3.3V → 5.0V` デュアル電源 `I_off` レベルシフタ（3M Parent）

- **親部品**: `U0601` — **`SN74LVC1T45DBVR`**（`C7843`）
- **構成部品**: 実部品 **7 点**
- **独立監査**: [audit.md](audit.md) — **`PASS`**（`FAIL: 0 / WARN: 0 / PASS: 7`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
TI `SN74LVC1T45DBVR`（`VCCA = 3V3`, `VCCB = VBUS_LED`［`S16` `TPS7B6950` 安定化 `5.0V`］, `DIR = 3V3` 固定 `A→B`）で `ADX_P03_LED_DATA` を `LED_DIN_5V` へレベル変換。両側 `I_off <= ±2µA` で逆流ゼロ、`R0601 (10kΩ PD)` で `P03` 必須 PD、`R0603 (10kΩ PD)` で Buck 起動中も `LED_DIN_5V = LOW` 固定、`R0602 (150Ω)` で短絡保護（`34.3mA < 50mA`）＋ダンピング（`τ = 2.25ns`）。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **直近配置**: `N_C0601` (`VCCA`)・`N_C0602` (`VCCB`) を `U0601` から `1–3 mm`、`R0602` を `U0601.4 (B)` 直近へ配置。
- **LDO 容量合算**: `C0603 (10µF)` ＋ `N_C0602` は `S16` `TPS7B6950` 出力負荷容量（計 `~12.4–14.4µF` 実効 ∈ `[2.2, 100]µF`）の一部。
- **PCBA**: `SN74LVC1T45DBVR` は MSL-1（`260℃`）、Marking `CT15/CT1F/CT1R`。
