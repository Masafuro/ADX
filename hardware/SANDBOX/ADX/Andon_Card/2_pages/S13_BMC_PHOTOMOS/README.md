<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S13_BMC_PHOTOMOS` — `3.75kVrms` 絶縁 BMC フォトMOSリレー（3M Parent）

- **親部品**: `U1301` — **`KAQY212A`**（`C194713`）
- **構成部品**: 実部品 **2 点**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
Cosmo `KAQY212A`（`3.75kVrms UL1577`, `±60V`, `+70℃` 連続ディレーティング `~271mA` → 定格 **`MAX DC 30V / 250mA`**）の一次側 LED を Card `3V3` ＋ `R1301 (150Ω 1%, IF ≈ 14mA)` で駆動。二次側 `BMC_ISO_A / BMC_ISO_B` は一次側 `GND / 3V3` と完全ガルバニック絶縁。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **L1/L2 絶縁聖域（最重要）**: `U1301` 一次側 (`Pin 1/2`) と二次側 (`Pin 3/4`, パッド間隔 `7.95 mm`) の間および全二次側外周に **表裏（L1/L2）`>= 2.0 mm` 以上の完全銅箔・GND くり抜き** 厳守。
- **リフロー ＆ シルク**: はんだ上限 `260℃ / 10s`、G8 シルクへ **`MAX DC 30V / 250mA`**（直流抵抗負荷・無極性）明記。
