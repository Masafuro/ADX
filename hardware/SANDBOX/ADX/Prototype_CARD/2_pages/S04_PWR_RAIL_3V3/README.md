<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S04_PWR_RAIL_3V3` — `3V3 / GND` 給電タップレール ＆ `3V3` 黄 LED（3M Parent）

- **親部品**: `J0401` — CJT `A2541WV-2x5P`（`C225520`, THT 2×5P, `3A/pin`, `-40〜+105℃`, 基本 DNP）
- **実部品数**: 3 点（親 1 ＋ `R0401` `1kΩ 0603 Basic` ＋ `LED0401` `KT-0805Y 黄 Basic`、`NT*` 0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`, `CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 概要 ＆ 結線
Smart Zone の `3V3` 出力をユニバーサルエリアへ引き出す 2×5P 電源タップレール（奇数 `1,3,5,7,9`＝`GND` ×5、偶数 `2,4,6,8,10`＝`3V3` ×5）および `3V3` 確認用黄色 LED（`1.20 mA` typ @ `3.3V`、`R0401` 除去で 0 µA ダークモード）。

## 2. 下流申し送り（[audit.md](audit.md) §4 抜粋）
- **G3/G8 BOM 分離**: `J0401`（THT / Extended / PBT 非リフロー）は Bare / Lite PCBA ともに DNP として SMT BOM・CPL から除外する。
- **G7 シルク ＆ G8 PCBA**: 無極性 2×5P の逆挿し防止のため表裏シルクに `3V3 (+)` / `GND (-)` 列と Pin 1 を明記。`LED0401 (KT-0805Y)` は片面 SMT 1 回リフロー（`250℃ 8s`）・超音波洗浄厳禁・CPL 回転目視必須。
