<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ARLE.cc YouTube Mark Draft — `8858` Corner & Mounting Hole (`D3`)

- **ステータス**: ドラフト（**`brand/arle-cc/logo/` や `site/` への差し替えは未実施**）
- **検討日**: 2026-12-23
- **モチーフ元**: [8858 Form Factor Specification v0.2](../../../docs/en/8858_formfactor.md)

---

## 1. コンセプトと採用候補（`D3`）

- 基板全体や配線を描かず、**「1 隅のコーナーフィレット（`R = 4.0 mm`）＋ M3 マウントホール」** だけを等幅線（Monoline）で切り出したシンボルマーク。
- **ボードエッジ線と円リングの太さ・色を完全に統一**（`stroke-width: 1.22`、`#F1F5F9`）し、既存ワードマーク（[arle-cc-white.svg](../logo/arle-cc-white.svg) / [arle-cc-black.svg](../logo/arle-cc-black.svg)）の肉厚なストロークと調和させたバランス。
- 「ブレッドボードで終わらず、筐体へ留めて現場で動かす（Off the Breadboard）」という姿勢を、抽象度高く・白黒 1 色で成立する造形に落とし込んでいる。

### `D3` 幾何パラメータ（基準単位 mm）

| 項目 | 値 | 備考 |
| :--- | :--- | :--- |
| ビュー直径（`viewBox`） | `20.0 × 20.0`（`-10.0`〜`+10.0`） | 円形アバター内での余白バランス |
| コーナーフィレット `R` | `4.00` | `8858 v0.2` 実寸法そのまま（左上角 `tl`） |
| 穴中心インセット | `(6.00, 6.00)` | `8858 v0.2` M3 穴位置（円弧中心とのわずかな偏心を維持） |
| 光学オフセット | `(+1.10, +0.90)` | 円形トリミング内での非対称バランス |
| 統一線幅 `t` | `1.22` | ボードエッジ・円リングともに完全一致 |
| 円リング中心径 | `Ø6.00`（`r = 3.00`） | 内径 `Ø4.78` / 外径 `Ø7.22`（ワッシャー `Ø7.0` 相当） |

### カラー仕様（アバター版 `d3_bold.svg`）

| 役割 | HEX |
| :--- | :--- |
| 背景・貫通穴（Background / Hole） | `#0F1218` |
| 基板面スラブ（Board Slab） | `#1D222B` |
| 統一ストローク（Edge & Ring） | `#F1F5F9` |

---

## 2. ファイル一覧

### `D3` マーク本体

| ファイル | 用途 |
| :--- | :--- |
| [d3_bold_square_800.png](d3_bold_square_800.png) | **YouTube アップロード用**（`800×800 px`・正方形フルブリード） |
| [d3_bold_circle_800.png](d3_bold_circle_800.png) | 円形トリミング確認用（`800×800 px`・透過） |
| [d3_bold.svg](d3_bold.svg) | アバター版クリーンベクタ（濃灰スラブ入り・円形クリップ） |
| [d3_bold_flat_dark.svg](d3_bold_flat_dark.svg) | 透過・線のみ版（`#F1F5F9`・ダーク背景ロックアップ／動画用） |
| [d3_bold_flat_light.svg](d3_bold_flat_light.svg) | 透過・線のみ版（`#12151C`・ライト背景／印刷・シルク確認用） |

### 検討プロセス比較シート（アーカイブ）

| ファイル | 内容 |
| :--- | :--- |
| [sheet_01_shapes_bw.png](sheet_01_shapes_bw.png) | 初期 6 パターン（白黒造形＋反転＋小サイズ確認） |
| [sheet_02_colors_and_scale.png](sheet_02_colors_and_scale.png) | JIS 黄 / Ver.Ka / CAD 図面カラー比較 ＆ YouTube UI 模擬 |
| [sheet_06_brainstorm_12.png](sheet_06_brainstorm_12.png) | ブレスト第 1 弾（サーマルリリーフ・45°・フィデューシャル・基板色等 12 案） |
| [sheet_07_deghost_and_balance.png](sheet_07_deghost_and_balance.png) | ブレスト第 2 弾（`B3` お化け感解消テスト × `B7 / B8` 磨き込み 12 案） |
| [sheet_08_c7_monoline_studies.png](sheet_08_c7_monoline_studies.png) | `C7` 等幅線・統一色バランス検証（`D1〜D8` ＋ ワードマークロックアップ） |

---

## 3. 採用・展開時のチェック項目（未着手）

- [ ] YouTube 仮設定での実機スマホ（ライト／ダーク UI）視認性確認
- [ ] `d3_bold_flat_*.svg` の L 字終端長・`ARLE.cc` ワードマークとの間隔（ロックアップ規定）確定
- [ ] 正式採用時に `brand/arle-cc/logo/` への配置および `site/public/favicon.svg`・動画スプラッシュとの整合判断
