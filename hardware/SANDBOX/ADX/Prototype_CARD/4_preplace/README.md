<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 4: 8858 機構ロック・ユニバーサル配列生成・協働 Pre-Place（`4_preplace/`）

- **状態**: **`Review Ready`**（配線ゼロ・全禁止帯 8/8 ロック・ユニバーサル 598 パッド生成済・ライブ非接続 PCB DRC **`0` 件** → 人間 GUI 確認・`Lock`・`4_preplace/approval.md` 待ち）
- **対象 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（PCB UUID: `4a0de1a7f0ae4aa8`）
- **最終更新日**: 2026-12-03

---

## 1. Gate 4 定量検証サマリ（配線ゼロ・衝突ゼロ）

| 項目 | 実測結果 | 根拠ファイル |
| :--- | :--- | :--- |
| **8858 外形 ＆ M3 取付穴** | `88.0 × 58.0 mm` C0 直角・原点 `(0,0)`・M3 NPTH `Φ3.30 mm` 4 隅（`76×46 mm`, ロック済） | [preplace_report.json](preplace_report.json) |
| **8858 §3.1 標準 Prohibited Area** | **8/8 領域**（`CARD_GUIDE_L/R`, `EDGE_B/T`, `CORNER_BL/TL/BR/TR` 全層・ロック済） | [preplace_report.json](preplace_report.json) |
| **実回路 ＆ `NT*` 配置** | **17/17 フットプリント**（実部品 15 ＋ `NT0201`/`NT0301`、`CN0101` ハードロック） | [preplace_plan.json](preplace_plan.json) |
| **ユニバーサル自由パッド生成** | **598/598 点**（ロック済）：大径 I/O Edge **52 穴**（`Φ1.25/1.95 mm`）＋メイン THT **286 穴**（`Φ0.91/1.52 mm`）＋左右 Top SMD 翼 **260 パッド**（`0.89×0.89 mm`, `M1–M4` オミット） | [preplace_plan.json](preplace_plan.json) |
| **配線ゼロ ＆ ルール保全** | トラック **`0`**・ビア **`0`**・Gate 3 NetClass **`6/6`** 保全 | [preplace_report.json](preplace_report.json) |
| **ライブ PCB DRC（未配線状態）** | **非接続エラー `0` 件**（未配線エアワイヤ `99`） | [preplace_report.json](preplace_report.json) |
| **幾何クリアランス事前検証** | 部品間最小 **`0.496 mm`** / 自由パッド↔禁止帯最小 **`0.275 mm`** / 自由パッド↔部品最小 **`0.463 mm`** / `N_C0301..03` ↔ `U0301` **`1.56〜1.60 mm`（`<= 2.0 mm`）** | [preplace_plan.json](preplace_plan.json) |
| **R9 SHA-256 鮮度** | 全 4 頁 `2_pages/S*/sheet.json` **`[FRESH]`** | [preplace_report.json](preplace_report.json) |

---

## 2. レビュー用ビジュアル ＆ データ一式

- **EasyEDA 実レンダリング**: [preplace_full.png](preplace_full.png)
- **全基板ラッツネスト ＆ ユニバーサル配列図（GND 非表示）**: [preplace_ratsnest_sig.png](preplace_ratsnest_sig.png)
- **ブレイクアウト帯 ＆ Smart Zone 拡大図**: [preplace_zoom_smartzone.png](preplace_zoom_smartzone.png)
- **配置計画 SSOT**: [preplace_plan.json](preplace_plan.json)
- **EasyEDA 実読戻しレポート**: [preplace_report.json](preplace_report.json)
- **全 17 フットプリント実寸計測**: [footprint_metrics.json](footprint_metrics.json)

---

## 3. 主要レイアウト構成

1. **統一 2.54 mm マスターグリッド（`X = 12.25 + 2.54·c`, `Y = 2.90 + 2.54·r`）**:
   - 下辺 2 列（`r = 0..1`, `Y = 2.90 / 5.44 mm`）：**Enclosure-Ready I/O Edge 兼用大径ランド帯（52 穴、`Φ1.25 / Φ1.95 mm`）** — 2.54 mm ヘッダ＆5.08 mm 端子台（1 穴飛ばし）両対応。
   - 中央メイン THT（`r = 2..16`, `286 穴`, `Φ0.91 / Φ1.52 mm`）：`J0201`（`c = 3..22, r = 15..16`）および `J0401`（`c = 20..24, r = 9..10`）と **100% 同一の 2.54 mm グリッド**に整列。
2. **ゼロ交差ブレイクアウト ＆ バスオプション帯**:
   - `CN0101` `(44.00, 51.00) mm`（Hard Lock）→ `J0201` `(44.00, 42.27) mm`：全 20 列が左→右へ交差ゼロで直結。
   - `r = 14` 帯（`Y = 38.30 mm`）に `R0203`（`P03_DE` PD）、`R0201`（`P06_SCL` PU）、`R0202`（`P07_SDA` PU）を各ブレイクアウトピンの真下へ配置。
3. **右上 Smart Zone（`c = 19..25, r = 9..16`）**:
   - `VBUS` 真下の `NT0301` → `U0301`（`rot=90°`、`EN/NC` 左側完全孤立、`N_C0301/02/03` 全点 `1.56〜1.60 mm` 直近）→ `R0301`（`0Ω` 切離し）→ `J0401`（`3V3` 上列 / `GND` 下列）。
   - 右辺（`X = 74.40 mm`）に `LED0201`（5V 緑・上）と `LED0401`（3V3 黄・下）を縦一列に整列配置。
4. **左右 Top-Only SMD 翼（`M1–M4` オミットにより最大化）**:
   - 左右各 `26 行 × 5 列 ＝ 260 パッド`（`1.27 mm` ピッチ、`0.89 × 0.89 mm`、全 8858 禁止帯から `>= 1.015 mm` 余裕）。

---

## 4. 次のアクション（人間 GUI 確認 ＆ `Lock` 協働ゲート）

1. EasyEDA Pro GUI で `Sandbox_ADX_Prototype_CARD_INTEGRATED` の PCB を開き、配置バランス・操作性をご確認ください（全 598 ユニバーサルパッド・M3・禁止帯 8 領域・`CN0101` は誤移動防止のためロック済み、他 16 部品は自由に調整・`Lock` 可能です）。
2. GUI 側で部品位置を微調整された場合は、お知らせいただければライブ座標を即座に同期・再検証します。
3. 配置確定後、`hardware/SANDBOX/ADX/Prototype_CARD/4_preplace/approval.md` を作成してください。承認を確認次第、**Gate 5（`5_route/`：実座標ベースの厳密 `Net Ranking #01→#18` 確定・小バッチ協働配線・`NT*` 同期）** へ移行します。
