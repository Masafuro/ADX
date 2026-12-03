<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S01_BUS_IDC20P` — ADX-BUS v5.0 20P IDC ヘッダ（3M Parent）

- **親部品**: `CN0101` — BOOMELE `2.54-2*10PStraight Header`（`C9039`, THT 2×10P, `3A/pin`, `-55〜+105℃`）
- **実部品数**: 1 点（親 1、`NT*` 0 点、意図的 N.C. 0 ピン）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, `CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 概要 ＆ 結線
`ADX-BUS-SPEC-v5.0` に完全準拠した 20P 拡張バス入口。`S00` を排した全 11 信号（`ADX_P01_AIN`〜`ADX_P11_SCK`）を `BI` NetPort 経由で `S02` へ送出し、Pins `1, 3, 5, 11, 16` を `GND`、Pins `17–20` を `VBUS`（`4.5〜5.5V`, 2A–3A）へ接続する。

## 2. 下流申し送り（[audit.md](audit.md) §6 抜粋）
- **耐熱・Dual-Mode BOM**: `C9039` は PBT 筐体 `+220℃ 10s max` のため、Bare Board は DNP、Lite PCBA 発注時は SMT BOM から除外して後付け手はんだとする。
- **G4/G6/G7 確認**: 中心 `(44.0, 51.0) mm`・Pin 1 向き・ドリル径（8858 標準 `Φ1.10 mm`）・ラッチ全開幅 `~58 mm`・`VBUS` `2×2` ソリッド結合・`ADX-BUS v5.0` 混挿防止シルクを確実に反映する。
