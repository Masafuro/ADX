<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S12_IO_EXT_SW` — 外部応答／非常停止スイッチ 2P 端子台 ＆ 保護回路（3M Parent）

- **親部品**: `J1201` — **`DB142R-5.08-2P-GN`**（`C2898709`）
- **構成部品**: 実部品 **5 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
`5.08mm` 2P スプリング端子台 `J1201 (DB142R-5.08-2P-GN, PCB 4P)` に双方向 ESD 保護 `N_D1201 (PESD3V3L1BA, ±30kV)`、`R1201 (10kΩ PU)`、`R1202 (1kΩ)`、`C1201 (100nF)` の RC フィルタ（`fc = 1.6kHz`）を接続し `ADX_P01_EXT_SW` (`P01 / AIN`) へ送出。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **ESD 直列トポロジ**: **`J1201.1 → N_D1201 (`<= 2mm`, 独立 L2 GND ビア) → R1201/R1202 → C1201`** の直列順厳守。
- **THT ＆ 離隔**: `J1201`（PA66, `Φ1.40mm` 穴×4）は後付け THT はんだ。絶縁側 `J1501` と本体間 `>= 1.8 mm`・一次/二次 `>= 2.0 mm` 離隔。
- **シルク ＆ FW**: シルクへ **`EXT SW (DRY CONTACT / NO EXT VOLTAGE)`** 明記。FW で **`>= 20–50 ms` ソフトデバウンス** 実装必須。
