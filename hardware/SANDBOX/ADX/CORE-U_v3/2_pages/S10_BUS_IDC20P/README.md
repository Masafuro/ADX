<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S10_BUS_IDC20P` — ADX-BUS v5.0 20P ボックスヘッダ（3M Parent）

- **親部品**: `CN1001` — BOOMELE **`2.54-2*10P直牛角`**（`C9039`, `IDC-TH_HORNBUCKLE-2.54MM-20`, `-55〜+105℃`）
- **実部品数**: 1 点（親 1 のみ、`NT*` 不要・0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`ADX-BUS-SPEC-v5.0` 準拠の 20P 拡張バスコネクタ。Mode 1 では外部 CARD 側から `VBUS_PROT`（Pins 17–20）経由で受電し、Mode 2/3 では `USB-POW` から eFuse 保護済の `VBUS_PROT`（最大 2.0A）を拡張 CARD へ供給する。Pin 16 `GND` による短絡障壁、Pins 1/3/5 `GND` による `P01`/`P02` コプレーナシールド、および `PA0 (UPDI)` の完全非露出を 100% 満足する。

## 2. クロスページ NetPort 契約
- 双方向信号 11 本（すべて `BI` ↔ `S09`）：`ADX_P01_AIN` (Pin 2), `ADX_P02_CLK` (Pin 4), `ADX_P03_DE` (Pin 6), `ADX_P04_TX` (Pin 7), `ADX_P05_RX` (Pin 8), `ADX_P06_SCL` (Pin 9), `ADX_P07_SDA` (Pin 10), `ADX_P08_CS` (Pin 12), `ADX_P09_MOSI` (Pin 13), `ADX_P10_MISO` (Pin 14), `ADX_P11_SCK` (Pin 15)
- グローバル電源：`GND` (Pins 1, 3, 5, 11, 16), `VBUS_PROT` (Pins 17–20)

## 3. 下流への申し送り事項（PCB / PCBA / 機構）
- **リフロー厳禁（`WARN-01`）**: PBT UL94V-0 ハウジング耐熱 `+220℃ / 10s max`。THT ウェーブまたは手はんだ後付け専用。
- **PTH 穴径確認（`WARN-02`）**: 角ピン最大対角 `0.976 mm` に対し、Phase 4/5 で実ドリル穴径 **`1.05〜1.10 mm`** を検証・確保。
- **Center Key ＆ Pin 1 検証（`WARN-03`）**: 原本 PDF ピン番号未記載のため Phase 4 で `-Y` 奇数ピン列側 Center Key と Pin 1 位置、ラッチ開閉空間（幅 `44.46 mm`・開高 `28.0 mm`）・`ADX-BUS v5.0` シルク表記を確認。
