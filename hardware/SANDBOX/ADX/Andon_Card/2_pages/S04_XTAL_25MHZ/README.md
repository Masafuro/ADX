<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S04_XTAL_25MHZ` — `W5500` 25MHz 水晶発振回路（3M Parent）

- **親部品**: `Y0401` — **`X322525MOB4SI`**（`C9006`）
- **構成部品**: 実部品 **5 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
25MHz SMD 3225 水晶 `Y0401 (X322525MOB4SI, CL=12pF)` に W5500 Figure 3 準拠の `1MΩ` 帰還抵抗 `N_R0401`、`0Ω` 直列調整パッド `N_R0402`、および負荷容量 `18pF C0G × 2 (N_C0401/02)` を接続し、`W5500_XI / W5500_XO` 双方向 NetPort で `S03` へ直結する。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **最短配置 ＆ L2 聖域**: `Y0401`・`N_C0401/02`・`N_R0401/02` を `U0301.30/31` 直近（`<= 10 mm`）へ配置し直下 L2 GND 連続保全＋ガードリング（ビア過密禁止）。
- **浮遊容量**: `CL_eff ≈ 9pF + C_stray(2〜3pF) ≈ 11〜12pF` を維持するため配線長最小化。
