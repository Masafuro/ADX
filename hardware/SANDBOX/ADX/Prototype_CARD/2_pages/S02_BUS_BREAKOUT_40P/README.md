<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S02_BUS_BREAKOUT_40P` — 2×20P 芯線順ブレイクアウト ＋ バスオプション土地 ＆ 5V LED（3M Parent ＋ `NT0201`）

- **親部品**: `J0201` — BOOMELE `2.54mm 2*20PStraight Pin Header`（`C50980`, THT 2×20P, `3A/pin`, 基本 DNP）
- **実部品数**: 6 点（親 1 ＋ `R0201/R0202` `2.2kΩ` I2C PU DNP ＋ `R0203` `10kΩ` `P03` PD DNP ＋ `R0204` `2.2kΩ` ＋ `LED0201` `KT-0805G` 緑）＋ **`NT0201`**（`ADX_RED_150_025`, `add_into_bom=false`）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, `CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 概要 ＆ 結線
`ADX-BUS-SPEC-v5.0` の全 20 線をリボンケーブル芯線順に 1 信号 2 穴ペア（計 40 穴）で引き出す。あわせて、試作時に頻用される I2C プルアップ土地（`R0201/R0202`, 既定 DNP）、RS-485 `P03 (UART_DE)` プルダウン土地（`R0203`, 既定 DNP）、および `NT0201` で `VBUS` 主幹線から安全分離した 5V 緑色電源確認 LED（`R0204/LED0201`, `~1.0 mA @ 5V`）を搭載する。

## 2. 下流申し送り（[audit.md](audit.md) §4 抜粋）
- **G3/G8 Dual-Mode BOM 分離**: `J0201`・`R0201`・`R0202`・`R0203` の 4 点は Bare / Lite PCBA とも既定 DNP として SMT BOM・CPL から除外必須。
- **G5/G6/G8**: `NT0201` 橋接銅同期（マスク/ペースト開口 0）。`LED0201 (KT-0805G)` は超音波洗浄厳禁・手はんだ `300℃ 3s 1回`・CPL 回転確認必須。
