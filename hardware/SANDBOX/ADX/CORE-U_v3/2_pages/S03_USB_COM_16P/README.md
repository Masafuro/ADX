<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S03_USB_COM_16P` — USB-COM 16P Type-C コネクタ（3M Parent）

- **親部品**: `J0301` — BXCONN **`UC09-0B16F00P11`**（`C36936538`, 16P USB 2.0 + 4 THT シェル足, LCP UL94 V-0, 実定格 **`-40〜+85℃`**）
- **実部品数**: 3 点（親 1 ＋ `R0301`/`R0302` `5.1 kΩ ±1%` ×2） / `NT*`: なし
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
PC / Android GOT 専用の通信ポート（Mode 3）。`USB_COM_VBUS` は `CORE-U` 本体電源（`USB_POW_VBUS` / `VBUS_PROT`）から完全分離し、`S02 (CH342K VDD5)`・`S04 (USBLC6)`・`S05 (Mode 3 検知)` のみに供給する。CC1 (`A5`)・CC2 (`B5`) に完全独立の `5.1 kΩ ±1%` `Rd` を接続し、e-Marker C-to-C ケーブルでも確実に 5V 認識される。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_COM_VBUS` | `OUT` | `S02`, `S04`, `S05` (`IN`) | PC 側 5V（`CH342K` 自給＋検知のみ） |
| `USB_COM_DP` / `USB_COM_DN` | `BI` | `S04`, `S02` (`BI`) | USB 2.0 Full-Speed 差動対（`A6/B6`, `A7/B7` 並列合流） |

## 3. 親部品 `J0301` 全 20 ピン根拠
- **VBUS (`A4, A9, B4, B9`)**: 4 ピン並列で `USB_COM_VBUS`
- **GND (`A1, A12, B1, B12`) + シェル THT 4 足 (`17..20`)**: 共通 GND 直結
- **D+ (`A6, B6`) / D- (`A7, B7`)**: リバーシブル並列 → `USB_COM_DP` / `USB_COM_DN`
- **CC1 (`A5`) / CC2 (`B5`)**: 独立 `5.1 kΩ ±1%`（`R0301` / `R0302`）→ GND
- **SBU1 (`A8`) / SBU2 (`B8`)**: 意図的 N.C.（USB 2.0 未使用、ネイティブ緑 `×`）

## 4. 下流への申し送り事項（PCB / PCBA / 試験）
- **PiP 充填確認 (`WARN-01`)**: THT シェル足長 `1.2 / 1.1 mm`（板厚 `1.6 mm` より非貫通）のためペースト充填・Bring-Up 強度確認を実施。
- **フットプリント照合**: 樹脂ボス用 NPTH `φ0.65 mm × 2`（`5.78 mm` ピッチ）確認。無洗浄ペースト・超音波洗浄禁止。
- **実温度定格 (`WARN-02`)**: 原本 PDF 正値 **`-40〜+85℃`**（EasyEDA 表示 `-45℃` は過大記載）。§8 恒温槽試験で検証。
