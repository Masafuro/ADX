<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S01_BUS_IDC20P` — ADX-BUS v5.0 20P IDC 入口 ＆ `VBUS` 保護

- **親部品**: `CN0101` — **`2.54-2*10PStraight Header`**（`C9039`）
- **構成部品**: 実部品 **3 点** / 意図的 N.C. **2 ピン**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
ADX-BUS v5.0 20P エジェクタヘッダ `CN0101` の全 20 ピンを結線し、4 本並列の `VBUS`（`4.5〜5.5V`）入口へ単方向 TVS `N_D0101 (SMF12A, Vc=19.9V)` と `C0101 (10µF 25V)` を配置。`VBUS` 直結半導体を 30V Buck (`S02`) と 45V LDO (`S16`) のみに限定することで保護協調を完全成立させている。`P06/P07 (I2C)` は意図的 N.C.。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **PCBA / リフロー厳禁**: `CN0101` PBT 筐体は **`+220℃ / 10s max`**（リフロー不可、後付け THT はんだ必須）。
- **機構 Keepout**: オープンラッチ展開幅 **`~58 mm`**（`±29 mm`）、基板ドリル `Φ1.00 mm`、`C0101` 実厚最大 `1.45 mm`。
- **PCB トポロジ ＆ シルク**: `CN0101 → N_D0101 → C0101` 直列サージ順、Pins 17–20 `2×2` 銅アイランド、シルクへ **`ADX-BUS v5.0` / `4.5V~5.5V`** 明記。
