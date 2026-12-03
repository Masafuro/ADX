<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S03_ETH_W5500` — `W5500` ハードワイヤード TCP/IP Ethernet コントローラ（3M Parent ＋ `N_NT0301..02`）

- **親部品**: `U0301` — **`W5500`**（`C32843`）
- **構成部品**: 実部品 **15 点** ＋ **`N_NT0302`**（`ADX_RED_040_020`, `add_into_bom=false`） / **`N_NT0301`**（`ADX_RED_040_020`, `add_into_bom=false`） / 意図的 N.C. **14 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
WIZnet `W5500`（LQFP-48）へ `FB0301 (220Ω@100MHz)`＋`C0301 (10µF)` で分離した `3V3_AVDD` と `3V3` を `N_NT0301 / N_NT0302 (ADX_RED_040_020)` 経由で `0.20 mm` 細線供給。`EXRES1 = 12.4kΩ 1%`、`TOCAP = 4.7µF`、`1V2O = 10nF`、`PMODE[2:0] = 111`、`Pin 23 = GND`、`Pin 18 (VBG) = NC` を W5500 Datasheet v1.1.0 通りに実装。SPI は `W5500` 完全専有。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **FW 必須起動リセット**: 受動 POR RC 最悪 `378–462 µs < 500 µs` のため、FW は起動時に **`P05` を `>= 1 ms`（推奨 `2 ms`）LOW 駆動**＋解除後 `T_PL >= 1 ms` 待機必須。
- **MSL-3 ＆ 仕様注意**: `W5500` は **`MSL-3`** 管理対象。Auto-MDIX 非対応（対向機器側 Auto-MDIX 依存）。
- **`N_NT0301..02` ＆ バイパス**: 各 `N_C0302..08` を対応電源ピン直近配置、L2 GND 無分断。
