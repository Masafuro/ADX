<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 0（G0）プリフライト検証レポート — ADX Andon CARD

- **実施日**: 2026-12-03
- **対象**: `hardware/SANDBOX/ADX/Andon_Card/`
- **状態**: **`Review Ready`（全 7 項目 PASS・異常 0 件・人間ディレクター G0 ハンコ承認待ち）**

---

## 1. プリフライト チェック項目サマリー

| # | プリフライト項目 | 結果 | 詳細・証跡 |
| :-: | :--- | :-: | :--- |
| **1** | コンセプト仕様書 ＆ G0 確定判断（6 項目すべて ★A ＋ 部品アンドン 4 項目確定） | **PASS** | [concept.md](../concept.md)（SHA-256 先頭 16: `3c61958f9a6b1a16`） |
| **2** | 開発計画書（ANDON 開発 v0.4 `Full PCBA` G0〜G10） | **PASS** | [plan/development_plan.md](development_plan.md)（SHA-256 先頭 16: `87620b5c8531ad62`） |
| **3** | プロジェクト専用部品棚（`parts_db/parts.sqlite`） | **PASS** | **全 39 品番**（`CORE-U` 棚から 15 品番抽出 ＋ 本案件新規 24 品番ライブ登録）。Basic 22 品番 / Extended 17 品番（最小在庫 `7,284` 個）。SHA-256 先頭 16: `1698c4b5ed8d2d29` |
| **4** | 原本メーカー PDF ＆ SHA-256 完全性 | **PASS** | **`39 / 39` 原本 PDF ローカルキャッシュ済・全件 SHA-256 一致**（`parts_db/datasheets/`） |
| **5** | EasyEDA Pro ピン / フットプリント / 3D 実測 | **PASS** | **`39 / 39` 全品番実測完了**（`has_3d_model = true` 全件確認、SCH ピン・PCB パッド座標 DB 格納済） |
| **6** | `parts_db.py export-review` 自動異常チェック | **PASS** | [parts_db/review_export.yaml](../parts_db/review_export.yaml) 生成済（SHA-256 先頭 16: `cec273e6769c9aea`）。**`total_parts = 39`, `anomaly_part_count = 0`, `anomalies = []`** |
| **7** | EasyEDA Pro MCP Bridge ＆ 共通 `ADX Reducer Pad` ライブラリ | **PASS** | Bridge `doctor`: `connected = true`, `bridgeVersion = 4.1.105.0339a6cd`, `versionMatch = true`, `resultChannel = true`。<br>`adx_reducer_pad.elibz` v1.1.0（SHA-256 先頭 16: `76cc94e4f9761972`）確認済 |

---

## 2. G0 原本 PDF 精査 ＆ EasyEDA 実測で判明した重要設計知見（G1 / G4 への引継事項）

部品棚構築と並行して主要部品の原本 PDF および EasyEDA フットプリントを全数実測したことで、下流の手戻りを未然に防ぐ以下の重要事実を確定した：

1. **`HR911105A` (`C12074`, RJ45)**:
   - 原本回路図に **4×75 Ω ＋ `1000 pF 2 kV` ボブスミス終端が内蔵済み**（`P8 = CHS GND` → PCB GND 接続推奨）。
   - 本体幅は `16.04 mm` だが、**EasyEDA 実測 `pad_bbox_mm` 幅は `17.988 mm`（`SH1/SH2` が `±7.74 mm`、`y = +1.05 mm`）**。右下 M3 コーナー禁止帯（`X = 77.0 mm`）を完全回避するため、G4 では `RJ45` 中心を **`X <= 67.5 mm`** に配置する（`max_x <= 76.494 mm`）。
   - 内蔵 LED 極性：`P9 = Green Anode`, `P10 = Green Cathode`, `P12 = Yellow Anode`, `P11 = Yellow Cathode`。
2. **`DB142R-5.08-2P-GN` (`C2898709`, 5.08 mm 2P 端子台)**:
   - 原本図面実寸は **`12.70 × 14.20 × H 13.60 mm`**（旧ドラフト仮定 `11.7 mm` より `+1.0 mm` 広いため、`concept.md` §3.2 荒置き座標へ反映済）。EasyEDA 実測は `2 SCH ピン / 4 THT パッド`（1 極あたり 2 ピン支持、`pad_bbox = 7.381 × 9.921 mm`）。
3. **`W5500` (`C32843`)**:
   - 原本ピン表確定事項：**Pin 23 (`RSVD`) は必ず GND 直結**、Pin 18 (`VBG`) は必ずオープン、Pin 20 (`TOCAP`) に `4.7 µF` (`C29823`)、Pin 22 (`1V2O`) に `10 nF` (`C57112`)、Pin 10 (`EXRES1`) に `12.4 kΩ 1%` (`C22865`)。
   - Figure 3 水晶リファレンス回路に従い **`1 MΩ` 並列帰還抵抗（`C22935`, Basic）＋ `0 Ω` 直列抵抗（`C17477`, Basic）＋ `18 pF` × 2（`C1647`, Basic）** を棚へ完備した。
4. **`TPS54202DDCR` (`C191884`, 28V 2A Buck)**:
   - `EN` ピンは内部プルアップ付き（フロートで自動 ON、外部 UVLO 分圧不要）。
   - 原本 Table 2（`3.3 V` 推奨値）に完全準拠：`L = 10 µH`（`C98364` `WPN4020H100MT` 2A rms / 3.5A sat）、`COUT = 44 µF`（`C45783` `22 µF 25V` Basic × 2）、`Rtop = 100 kΩ`（`C25803` Basic）、`Rbot = 22 kΩ`（`C31850` Basic → `Vout = 3.305 V`, `+0.15%`）、`Cff = 56 pF`（`C1676`）、`Cboot = 100 nF`（`C14663` Basic）。
5. **`KAQY212A` (`C194713`, フォトMOS)**:
   - `3750 VACrms` 絶縁（UL1577）、`±60 V / 400 mA`（`70℃` 熱ディレーティング考慮でシルク表記 `MAX DC 30V / 300 mA`）。
   - EasyEDA 実測パッドスパンが **`9.76 mm`（`±4.88 mm`）** と極めて広く、一次側／二次側の絶縁クリアランス境界を明瞭に確保できる。出力側保護に `SMF33CA`（`C353287`, `Vc = 53.3 V < 60 V`）を協調選定済。
6. **`MLT-8530` (`C94599`, SMD パッシブブザー)**:
   - 定格 `2.5〜4.5 Vo-p`（推奨 `3.6 V`）のため Card ローカル `3.3 V` から駆動し、`BAT54WS`（`C124205`, `IF=200mA`）を並列フライバック配置する。
   - EasyEDA 実測は **4 パッド（`+Lead`, `-Lead`, `Dummy` × 2）** のため 3M Parent 則上は親部品扱いとし、G2 描画時に EasyEDA シンボルの `-Lead` ピン番号（Pin 4 か Pin 2 か）を原本図面と視覚突合する。
