<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD — Gate 4（`4_preplace/`）Pre-Place 検収・人間 Lock 協働レビュー

- **対象基板**: `ADX Andon CARD`（v2.1 / ADX 8858 規格 `88.0 × 58.0 mm`, 2 層 FR4 1.6 mm 1 oz）
- **EasyEDA Pro プロジェクト**: `Sandbox_ADX_Andon_Card_INTEGRATED`（PCB UUID: `e579b845eeee1092`）
- **適用規約**: ANDON Development v0.4（Gate 4：配線ゼロ・機械基準/禁止帯/絶縁障壁/人間 Lock 協働）＋ PBP v3.0
- **R9 鮮度整合**: G2 凍結済み全 16 頁 SHA-256 **16/16 `FRESH`**（[`preplace_plan.json`](preplace_plan.json) / [`preplace_report.json`](preplace_report.json) 一致検証済）

---

## 1. 定量ゲート検証サマリ（全項目 PASS）

| 検証項目 | 基準 | 実測結果 | 判定 |
| :--- | :--- | :--- | :-: |
| **8858 基板外形（Layer 11）** | `88.0 × 58.0 mm` C0 直角・原点左下 `(0,0)` | `outlineOk = true` | **PASS** |
| **NPTH 機械穴（Layer 12）** | M3 × 4 (`Φ3.30 mm`) ＋ パトライト光柱穴 × 2 (`Φ2.20 mm`) | **6 / 6** 作成済（`MH0001..0006`） | **PASS** |
| **8858 §3.1 多層禁止帯** | 8 領域（左右カードガイド 3.0mm・上下 V-cut 0.508mm・4 隅 R5.0mm） | **8 / 8** 作成・全 Locked | **PASS** |
| **`BMC_ISO` 絶縁障壁モート (`WARN-P3-03-B`)** | L1/L2 双方 `>= 2.0 mm` 銅箔/GND 排除（`TOPO-05`） | **3 / 3** 多層モート（上 5.4mm・左 3.2mm・右 2.1mm）作成・全 Locked / 一次-二次パッド中心最小 **`6.01 mm`** | **PASS** |
| **光学マーカー `M1〜M4`（Official Profile）** | `(6,44),(82,44),(6,14),(82,14)` 各 `6×6 mm` 部品進入ゼロ | **進入 0 件**（G8 シルク描画予定・下部 GND ベタ許容） | **PASS** |
| **全フットプリント配置** | 82 点（実部品 78 ＋ `NT*` 4）・Top 片面 SMT 実装 | **82 / 82** 配置済（Hard アンカー 7 点 Locked） | **PASS** |
| **配線ゼロ原則（Gate 4 厳守）** | 銅箔配線 `0`・ビア `0`・ベタ `0` | `copperTracks = 0`, `vias = 0`, `pours = 0` | **PASS** |
| **Gate 3 DRC ルール保全** | NetClass `11/11`・差動ペア `2/2`・NetColor `50/50` | **`11 / 11`・`2 / 2` 完全保全** | **PASS** |
| **Live Unrouted PCB DRC** | 非 Connection エラー **`0` 件** | **`0` 件**（未配線 Airwire 247 本のみ） | **PASS** |
| **非 GND Ratsnest 総配線長（MST）** | 最短・無交差配置 | **`855.8 mm`**（49 信号/電源ネット） | **PASS** |

---

## 2. ビジュアル検収資料（全 4 枚・目視検証済）

### 2.1 EasyEDA Pro ネイティブ PCB ビュー（シルク・パッド・禁止帯・モート実寸）
![EasyEDA Pro Native Pre-Place Full View](preplace_full.png)

### 2.2 全基板 Ratsnest（非 GND 49 ネット色分け・8858 禁止帯・`M1〜M4`・`BMC_ISO` モート）
![Full Board Non-GND Ratsnest Overview](preplace_ratsnest_sig.png)

### 2.3 高倍率ズーム 1 & 2（VBUS サージ入口 / Buck / 5V LDO / 25MHz 水晶 & W5500 / RJ45 100BASE-TX）
![Zoom Eth & Power](preplace_zoom_eth_pwr.png)

### 2.4 高倍率ズーム 3 & 4（1×3 パトライト / レベルシフタ / ブザー & EXT_SW / 3.75kV 絶縁 BMC モート）
![Zoom Patlite & Isolated IO](preplace_zoom_patlite_io.png)

---

## 3. 主要 Hard アンカー ＆ 機械・電気設計のハイライト

| Ref | 部品名 | 座標 `(X, Y) mm` | 回転 | Lock | 設計意図・実測確認結果 |
| :--- | :--- | :---: | :-: | :-: | :--- |
| **`CN0101`** | `20P IDC Header` (`C9039`) | `(44.0, 51.0)` | `0°` | **Hard** | ADX 8858 §4.1 厳密固定。エジェクタ開ラッチ領域（`Y >= 46.5 mm`）へ他部品の干渉ゼロ。 |
| **`LED0701` / `0801` / `0901`** | `XL-5050RGBC-2812B` × 3 | `(14.0 / 20.2 / 26.4, 5.5)` | **`0°`** | **Hard** | **`rot = 0°` 必須遵守**（`6.2 mm` 等ピッチ・1.2mm 遮光リブ確保）。光柱取付 NPTH `MH0005(12.4, 13.8)` / `MH0006(28.0, 13.8)` を対称配置。 |
| **`J1201`** | `DB142R-5.08-2P-GN` (`EXT_SW`) | `(37.5, 6.5)` | **`180°`** | **Hard** | EasyEDA シルク実寸検証により `rot=180°` でワイヤー挿入口を前面 `Y=0` 向き・`Y=+0.92 mm` へ最適化（V-cut 回避・DRC 0）。`J1201.1 → N_D1201 → R1201/R1202 → C1201` 直列 ESD 順。 |
| **`J1501`** | `DB142R-5.08-2P-GN` (`BMC_OUT`) | `(52.2, 6.5)` | **`180°`** | **Hard** | `J1201` との筐体隙間 **`2.00 mm >= 1.8 mm`**、`J0501` との筐体隙間 **`2.14 mm`**。`rot=180°` により **`J1501 → N_D1501 → U1301.3/4` が完全平行・交差ゼロ**！ |
| **`J0501`** | `HR911105A` (`RJ45`) | `(67.5, 14.0)` | `0°` | **Hard** | RJ45 挿入口が前面 `Y = +1.10 mm`（`> 0.508 mm` V-cut・DRC 0）、`SH2` は右下 M3 隅および `M4` から完全退避。 |
| **`U0301` & `Y0401`** | `W5500` ＋ `25MHz XTAL` | `(70.6, 31.0)` / `(74.8, 38.6)` | `0°` | Soft | `ETH_TX/RX` 下向き直結（終端 49.9Ω 4 本を中間整列）、`SPI` 上向き 4 車線直結、`Y0401` 距離 **`5.37 mm <= 10 mm`**。 |
| **`U0201` & `U1601`** | `TPS54202` Buck ＋ `TPS7B6950` 5V LDO | `(64.4, 43.8)` / `(54.5, 37.5)` | `180°` / `90°` | Soft | `CN0101.17-20 → N_D0101 → C0101 → NT0201/NT1601` の厳密サージ順（`TOPO-01`）。`U1601` 入出力コンデンサ近接配置。 |
| **`BZ1001`** | `MLT-8530` パッシブブザー | `(17.5, 36.8)` | `0°` | Soft | V-cut・`M1`・`CN0101` ラッチから十分離隔。音孔（`+Y` 上向き）開放、`N_D1001`/`C1001`/`Q1101` を直近集約。 |

---

## 4. 人間 Lock 協働・承認手順（Gate 4 凍結）

1. 上記 4 枚の画像（および必要に応じて EasyEDA Pro GUI 上の `Sandbox_ADX_Andon_Card_INTEGRATED` PCB）をご確認ください。
2. コネクタ・LED・光柱穴・ブザー等の配置や向きに微調整をご希望の場合は、EasyEDA Pro GUI 上で動かして **Lock** するか、チャットにて調整指示をお知らせください（即座に座標を同期・再検証します）。
3. 本 Pre-Place 配置でよろしければ、[`4_preplace/approval.md`](approval.md) に承認記録をご記入ください（承認確認後、Gate 5 `5_route/` へ進みます）。

---

## 5. 証跡ファイル一覧

- [`4_preplace/footprint_metrics.json`](footprint_metrics.json) — 全 82 フットプリント・269 パッド実測値
- [`4_preplace/preplace_plan.json`](preplace_plan.json) — 82 部品配置・機械穴・8858 禁止帯・BMC モート正本計画
- [`4_preplace/preplace_report.json`](preplace_report.json) — EasyEDA Pro 適用結果・Live DRC `0`・全 82 部品ワールド座標リードバック
- [`scripts/generate_preplace_plan.py`](../scripts/generate_preplace_plan.py) / [`scripts/apply_preplace.mjs`](../scripts/apply_preplace.mjs) / [`scripts/render_ratsnest_views.py`](../scripts/render_ratsnest_views.py)
