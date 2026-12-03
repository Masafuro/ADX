<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S11_DRV_BUZZER` — ブザー PWM ローサイド MOSFET ドライバ（3M Parent）

- **親部品**: `Q1101` — **`AO3400A`**（`C20917`）
- **構成部品**: 実部品 **3 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
`AO3400A` (`Q1101`, `30V / 4.7A@70℃`) で `BUZZER_N` をローサイド駆動。`ADX_P02_BUZZER`（`TCB1 WO 2.7kHz`）へ前段フェイルセーフ PD `R1102 (10kΩ)` とゲート制限 `R1101 (100Ω)` を配置し、リセット・未書込時の誤鳴動／DC 焼損を防止。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **配置**: `S10` (`BZ1001 / C1001`) 直近へ配置して `2.7kHz` PWM 電流ループを最小化、`R1101` を `Q1101.1 (G)` 直近へ配置。
- **配線**: `ADX_P02_BUZZER` は `COPLANAR_SIG`（`0.25 mm`）、`BUZZER_N` は `0.30–0.40 mm` 推奨。
