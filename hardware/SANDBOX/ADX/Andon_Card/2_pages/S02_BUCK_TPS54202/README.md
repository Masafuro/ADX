<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S02_BUCK_TPS54202` — ローカル `3.3V` 2A 同期整流 PoL Buck（3M Parent ＋ `NT0201`）

- **親部品**: `U0201` — **`TPS54202DDCR`**（`C191884`）
- **構成部品**: 実部品 **11 点** ＋ **`NT0201`**（`ADX_RED_150_040`, `add_into_bom=false`） / 意図的 N.C. **1 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
`VBUS` 主幹線から `NT0201 (ADX_RED_150_040)` で `0.40 mm` 支線 `VBUS_BUCK_IN` を分離し、TI `TPS54202DDCR`（`28V` 動作 / `30V` AMR, `500kHz`）で `3.305V`（`100kΩ / 22kΩ 1%`、TI Table 2 完全準拠：`10µH` ＋ `22µF × 2` ＋ `56pF C0G`）を生成してオンボード `3V3` へ供給。Pin 5 (`EN`) は内部プルアップ（TI §7.3.5）のため意図的 N.C.。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **高 di/dt ループ最小化**: `N_C0201/02`・`U0201`・`N_L0201`・`N_C0204/05` を最短ループ配置し直下 L2 GND プレーン無分断。
- **`FB` 保護 ＆ `EN` 孤立**: `U0201.4 (FB)`・`R0201/02`・`N_C0207` を `BUCK_SW` から離隔。`U0201.5 (EN)` はスタブ禁止。
- **`NT0201` 同期**: G5 で `sync_reducer_pads.mjs` によるブリッジ銅生成および BOM/CPL リーク `0` を検証。
