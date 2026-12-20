<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX 8858 v1 テンプレート（Reference CARD v1）EasyEDA Pro 作成計画

- **ステータス**: **EasyEDA Pro マスターテンプレート構築 ＆ 厳格 DRC 0/0 検証完了（Phase 0〜5 PASS）**
- **策定日**: 2026-12-20
- **EasyEDA Pro プロジェクト**: `ADX_Reference_CARD_v1_1251`（UUID: `94de03bf69c6b735b07e56679da608b0aff33dd72ed4a32fc30cea5db6890399`）
- **生成スクリプト**: [scripts/build_template_v1.mjs](scripts/build_template_v1.mjs)
- **出力データ**: [data/Gerber_ADX_RefCARD_v1.zip](data/Gerber_ADX_RefCARD_v1.zip) / [data/adx_reference_card_v1_preview.png](data/adx_reference_card_v1_preview.png) / [data/drc_report.json](data/drc_report.json) / [data/project_ref.json](data/project_ref.json)
- **対象ディレクトリ**: `hardware/CARD/Reference/v1/`
- **目的**: 新世代 ADX 規格（角フィレット `R=4.0 mm` ＋ Right-Angle Eject Header 案 B ＋ シルク UX 規約 ＋ ベンダー中立 DFM）を体現する **EasyEDA Pro マスターテンプレート兼 Reference CARD v1** を構築し、`CORE-U v4` および今後の全 `CORE` / `CARD` 設計の共通ベースラインとする。
- **参照資料**:
  - [ADX PCB シルクスクリーン タイポグラフィルール (`v1.0`)](../../../../docs/ja/pcb_typography_rules.md)（`H1 2.70 / H2 2.00 / Body 1.50 / Caption 1.10 mm` 適用済）
  - [CORE-U v4 設計仕様書](../../../CORE-U/v4/spec_proposal.md)
  - [前版 Reference CARD v0 仕様書](../v0/concept.md) / [8858 検討書](../v0/8858ff_plan.md)
  - [8858 Form Factor 仕様書](../../../../docs/ja/8858_formfactor.md) / [ADX-BUS-SPEC-v5.0](../../../../docs/spec/ADX_PINOUT.md)

---

## 1. `v0` → `v1` テンプレート刷新サマリー

| 項目 | 旧 `v0`（アーカイブ済） | **新 `v1` テンプレート（本計画）** |
| :--- | :--- | :--- |
| **外形・角加工** | `88.0 × 58.0 mm` / `C0` 直角（V カット密着前提） | `88.0 × 58.0 mm` / **四隅角フィレット `R = 4.0 mm`**（直線辺 `80.0 × 50.0 mm`・深セン標準タブ・ルータ前提） |
| **20P IDC コネクタ** | Vertical `C9039` / 中心 `(44.0, 51.0) mm` | **Right-Angle Eject Header（案 B）** / 中心 **`(44.0, 47.0) mm`**・`180°` 回転（上辺 `+Y` 開口） |
| **M3 取付穴シルク** | 座面キープアウト `Φ10.0 mm` のみ | **`Φ7.0 mm` ワッシャ円シルク（表裏）** ＋ `Φ10.0 mm` 座面キープアウト |
| **シルクフォント体系** | 下限寄り（`0.82〜0.95 mm`）混在 | **UX 4 階層フォント規約**（最小 `H ≥ 1.0 mm / 線幅 ≥ 0.15 mm`） |
| **表面 IDC ピン表** | 大型ピン表（Vertical 向け） | **コネクタ背面直下（`Y = 39〜44 mm`）の表から読めるピン表**（テンプレート用標準版） |
| **前面 I/O ガイド** | なし | `DocumentLayer` に **66 mm I/O Edge ＆ `+1.0 / +1.5 mm` Type-C 突き出し基準線** を標準装備 |
| **製造番号管理** | JLC 依存または未規定 | 裏面に **`FAB ID ZONE`（`14 × 3 mm`）予約**（ベンダー中立・`JLCJLCJLCJLC` は焼き込まない） |
| **電気・光学規格** | `v4.2` → `v5.0` 移行途中 / マーカー `M1–M4` | **`ADX-BUS-SPEC-v5.0`**（`GND×5`＋`VBUS 2×2` ベタ島）＋ **光学マーカー `M1–M4` 完全継承** |

---

## 2. CAD 入力値 SSOT（EasyEDA Pro 確定座標）

### 2.1 外形（`BoardOutlineLayer` / `R = 4.0 mm`）
原点 `(0.0, 0.0) mm` = 基板左下仮想交点。四隅に半径 `4.0 mm` の円弧を配置する（直線辺がちょうど **`80.0 × 50.0 mm`** の整数寸法：`X = 4.0〜84.0`、`Y = 4.0〜54.0`）。

| 隅 | 円弧中心 `(X, Y)` | 半径 `R` | M3 穴中心 `(X, Y)` | 角 R 外周〜M3 穴端 肉厚 | 角 R 外周〜Φ10 座面 余裕 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 左下 (BL) | `(4.0, 4.0)` | `4.0 mm` | `(6.0, 6.0)` | `5.18 mm`（直線辺 `4.35 mm`） | `+1.83 mm`（非干渉） |
| 左上 (TL) | `(4.0, 54.0)` | `4.0 mm` | `(6.0, 52.0)` | `5.18 mm` | `+1.83 mm`（非干渉） |
| 右下 (BR) | `(84.0, 4.0)` | `4.0 mm` | `(82.0, 6.0)` | `5.18 mm` | `+1.83 mm`（非干渉） |
| 右上 (TR) | `(84.0, 54.0)` | `4.0 mm` | `(82.0, 52.0)` | `5.18 mm` | `+1.83 mm`（非干渉） |

### 2.2 標準 `Prohibited Area`（全層 `Multi-Layer` / ロック設定）
テンプレート複製時に誤配線・銅箔ヒゲを防ぐため、以下の 8 領域を初期配置してロックする（禁止対象：`COMPONENT / TRACK / FILL / COPPER / PLANE`）。

| 領域 ID | 座標範囲（mm） | 禁止ルール | 設計意図 |
| :--- | :--- | :--- | :--- |
| `ADX_8858_CARD_GUIDE_L` | `X = 0.0〜3.0, Y = 4.0〜54.0` | 全禁止 `[2,5,6,7,8]` | 左スロットイン金属レール接触防止 |
| `ADX_8858_CARD_GUIDE_R` | `X = 85.0〜88.0, Y = 4.0〜54.0` | 全禁止 `[2,5,6,7,8]` | 右スロットイン金属レール接触防止 |
| `ADX_8858_EDGE_B` | `X = 4.0〜84.0, Y = 0.0〜0.508` | **銅箔禁止 `[5,6,7,8]`** | 下辺ルータ公差・銅箔露出防止（USB-C 突き出しボディ許可） |
| `ADX_8858_EDGE_T` | `X = 4.0〜84.0, Y = 57.492〜58.0` | **銅箔禁止 `[5,6,7,8]`** | 上辺ルータ公差・銅箔露出防止（Right-Angle IDC 突き出し許可） |
| `ADX_8858_CORNER_BL/TL/BR/TR` | 四隅 外角 `R=4.0` ＋ 内側 `R=5.0` 一体ポリゴン（×4） | 全禁止 `[2,5,6,7,8]` | M3 `Φ10 mm` 座面保護 ＋ 角デッドスペース銅箔ヒゲ防止 |

### 2.3 20P Right-Angle Eject Header（案 B 基準値）
- **配置座標**: 中心 **`(44.000, 47.000) mm`**、回転 **`180°`**（上辺 `+Y` 方向開口）
- **ピン範囲**: `X = 32.570 〜 55.430 mm`（ピッチ `2.540 mm`）、`Y = 45.730`（奇数下列・Pin 1 左下） / `48.270 mm`（偶数上列）、ドリル `Φ1.100 mm` PTH
- **機械エンベロープ（`C221002` 基準）**:
  - X 範囲：`21.52 〜 66.48 mm`（幅 `44.96 mm`、M3 座面まで片側 `10.52 mm` 余裕、ラッチ全開時も非干渉）
  - Y 範囲：背面端 **`44.46 mm`** / 本体前端 **`61.48 mm` (`+3.48 mm`)** / 閉ラッチ先端 **`72.40 mm` (`+14.40 mm`)** / 本体高さ `8.3 mm`（ラッチ込 `~8.9 mm`）
  - 光学マーカー `M1 (6, 44)` / `M2 (82, 44)` との水平余裕：片側 **`12.52 mm`**（干渉ゼロ・完全継承可）

### 2.4 光学マーカー ＆ `FAB ID ZONE`
- **`M1`〜`M3` ブルズアイ（`Φ4.0 mm`）**: `(6.0, 44.0)`, `(82.0, 44.0)`, `(6.0, 14.0)`（表裏同一座標・手動鏡像禁止）
- **`M4` DataMatrix ECC200（`4.0 × 4.0 mm`）**: `(82.0, 14.0)`（Reference CARD 用：表 `100010` / 裏 `100011`、既存 SVG を `v0/data/` から流用）
- **`FAB ID ZONE`（裏面予約エリア）**: `BottomSilkscreen` 上の空き帯（例：`X = 37.0〜51.0, Y = 39.0〜42.0` 付近、`14 × 3 mm`）を `DocumentLayer` 枠で予約。

---

## 3. EasyEDA Pro 作成ステップ（Phase 0 〜 Phase 6）

### Phase 0：部品選定 ＆ 3D 極性検証【着手前ゲート】
1. **Right-Angle Eject Header 最終品番の決定**
   - **候補 A（実績あり）**: Nextron `Z-230011020209`（LCSC `C221002`、`Φ2.80 mm` 位置決めボス穴 × 2 あり、座標 `X = 26.73 / 61.27, Y = 46.47`）
   - **候補 B（ボス穴なし）**: BOOMELE 等 `2.54-2*10P 弯牛角`（LCSC 在庫・Extended/Basic 区分・`-40〜+105℃` 定格・外形寸法が案 B に適合する品を確認）
   - ※ 選定基準：入手性（LCSC 潤沢在庫・深セン一般流通性）、`-40〜+105℃` 耐熱、ボス穴の有無（位置決め精度を取るか、裏面・内層の配線自由度を取るか）。
2. **Pin 1 ＆ 極性キー溝の 3D 立体照合（最優先）**
   - EasyEDA Pro 上で対象部品を `(44.0, 47.0) mm`・`180°` 回転配置し、3D ビューとデータシート図面で以下を照合する：
     - `Pin 1`（角パッド）が Top View で **左下 `(32.57, 45.73)`** に来ていること。
     - 市販 20P IDC フラットケーブル（赤線＝Pin 1）をキー溝に合わせて嵌合したとき、`ADX-BUS-SPEC-v5.0` のピン番号（奇数＝下側、偶数＝上側、あるいはケーブル上下反転の有無）と **完全に 1 対 1 一致すること**。
     - ※ Right-Angle 品はメーカーにより **キー溝が上側（基板から遠い面）か下側（基板面側）か** で奇数・偶数行の定義が入れ替わるモデルが存在するため、ここで絶対に実物図面ベースで確定させる。

### Phase 1：回路図テンプレート作成（Schematic）
1. EasyEDA Pro で新規プロジェクト **`ADX_8858_v1_Template`**（兼 `Reference CARD v1`）を作成。
2. `Sheet 1: BUS_INTERFACE` に 20P Right-Angle Eject Header (`CN1001`) を配置し、`ADX-BUS-SPEC-v5.0` の全 20 ピンへ標準 Net Label を付与する：
   - `GND`: Pins `1, 3, 5, 11, 16`
   - `VBUS`: Pins `17, 18, 19, 20`（`4.5V〜5.5V`）
   - 信号線: `P01_AIN (2)`, `P02_EXTCLK (4)`, `P03_UART_DE (6)`, `P04_UART_TX (7)`, `P05_UART_RX (8)`, `P06_I2C_SCL (9)`, `P07_I2C_SDA (10)`, `P08_SPI_CS (12)`, `P09_SPI_MOSI (13)`, `P10_SPI_MISO (14)`, `P11_SPI_SCK (15)`
3. M3 取付穴（`H1`〜`H4`：`NPTH Φ3.30 mm`）を回路図シンボルまたはメカニカルパーツとして登録し、BOM 除外（`Add into BOM = No`）設定にする。

### Phase 2：外形・ドリル・Prohibited Area・補助ガイド構築（PCB Mechanical）
1. 原点を `(0.0, 0.0) mm` に設定し、`BoardOutlineLayer` に **`88.0 × 58.0 mm` ＋ 四隅 `R = 4.0 mm` フィレット** を描画。
2. M3 NPTH × 4 を `(6, 6), (6, 52), (82, 6), (82, 52)` に配置してロック。
3. §2.2 の **標準 `Prohibited Area` 8 領域** を `Multi-Layer` で配置し、ロック。
4. **`DocumentLayer`（ガーバー非出力の設計者ガイド層）** に以下を描画してロック：
   - 下辺 `I/O Edge 66 mm` 範囲（`X = 11.0〜77.0 mm`）
   - 下辺コネクタ突き出し基準線（`Y = -1.0 mm` / `Y = -1.5 mm`：USB-C 位置合わせ用）
   - 筐体内壁・ケーブル曲げ参考線（`Y = -1.0 mm` 前面内壁、`Y = 72.4 mm` 閉ラッチ端、`Y = 85.0 mm` PLC `D=90 mm` 背面内壁）
   - 表面 IDC ピン表予約帯（`Y = 39.0〜44.0 mm`）および裏面 `FAB ID ZONE`（`14 × 3 mm`）枠

### Phase 3：コネクタ配置 ＆ `ADX-BUS v5.0` 銅箔リファレンス（PCB Copper）
1. `CN1001` を `(44.000, 47.000) mm`, `180°` で配置・ロック。
2. **`VBUS` `2×2` ベタ銅箔島**: Pins `17, 18, 19, 20` を表層・裏層ともに `2×2` 連続ベタ島で結合（`GND` ベタとのクリアランス **`≥ 0.35 mm`**）。
3. **`GND` プレーン**: 表裏全面に `GND` ベタを配置し、Pins `1, 3, 5, 11, 16` をサーマル接続。
   - 外周（角 R 含む）`≥ 0.5 mm`、左右カードガイド `≥ 3.0 mm`、M3 座面抜き `R ≥ 5.0 mm`、独立 11 信号ピン絶縁 `≥ 0.35 mm` をルール設定。
   - 光学マーカー `M1〜M4` の真下はビア・切れ目のない一様 GND ベタとする。

### Phase 4：シルクスクリーン UX・ワッシャ円・光学マーカー（PCB Silkscreen）
[ADX PCB シルクスクリーン タイポグラフィルール `v1.0`](../../../../docs/ja/pcb_typography_rules.md) の固定 4 トークン規約を適用する（`H1 2.70 / H2 2.00 / Body 1.50 / Caption 1.10 mm`、絶対下限 `H ≥ 1.00 mm / W ≥ 0.15 mm`、パッド・開口から `≥ 0.15 mm` 離隔）。

1. **M3 ワッシャ円（表裏）**: 4 隅の取付穴中心に **`Φ7.0 mm`（`R = 3.5 mm`）、線幅 `0.15 mm`** の円を描画。
2. **基板中心クロスヘア**: `(44.0, 29.0) mm` に `Φ2.0 mm` 円＋十字（Reference CARD 用。一般ボードでは削除可）。
3. **表面 IDC 20P ピン表シルク**: `CN1001` 背面直下（`Y = 39.0〜44.0 mm`）に、`Body`（`H = 1.50 mm / W = 0.20 mm`）で `P1▲`・主要ピン機能（`GND`, `VBUS`, `P01..P11`）を視認配置。
   - Reference CARD v1 本体では、中央空きエリアにフル `ADX PINOUT v5.0` 表・`5VBUSx4 (4.5V~5.5V)` 枠・`ARLE.cc` / `ADX Reference CARD v1` ロゴ（`H2`：`2.00 mm` / `H1`：`2.70 mm`）を非干渉配置する。
4. **光学マーカー（`M1`〜`M4`）**:
   - `M1〜M3` ブルズアイ（`Φ4.0 mm`）＋ `M4` DataMatrix（表 `100010` / 裏 `100011`、`4.0 × 4.0 mm`）を配置（グループ化し、個別ボード設計時に任意削除／Board ID 差し替え可能にしておく）。
   - 裏面 `BottomSilkscreen` に `No protruding leads`（左右 SMD Only ゾーン注記）を継承。

### Phase 5：DRC・3D 干渉・ガーバー自動検査（Verification）
EasyEDA Pro の DRC・3D ビュー確認後、ガーバー ZIP を `hardware/CARD/Reference/v1/data/` へ出力し、以下の全項目を検査する：

| 検査対象 | 合格基準 |
| :--- | :--- |
| **外形 (`GKO`)** | `88.000 × 58.000 mm`、四隅 `R = 4.000 mm` 閉ループ、原点 `(0, 0)` |
| **ドリル (`DRL`)** | M3 NPTH `Φ3.30 mm × 4`（ピッチ `76.0 × 46.0 mm`）、IDC PTH `Φ1.10 mm × 20`（中心 `44.0, 47.0`） |
| **銅箔 (`GTL / GBL`)** | `GND = {1, 3, 5, 11, 16}` 結合、`VBUS = {17, 18, 19, 20}` `2×2` ベタ島（絶縁 `≥ 0.35 mm`）、独立 11 ピン絶縁、外周 `≥ 0.5 mm`・ガイド `≥ 3.0 mm`・M3 座面 `R ≥ 5.0 mm` |
| **シルク (`GTO / GBO`)** | 最小文字高 `≥ 1.0 mm`・最小線幅 `≥ 0.15 mm`、パッド上被り 0 件、M3 `Φ7.0 mm` ワッシャ円 × 4、ラッチ開放域との干渉 0 件、`JLCJLCJLCJLC` 未混入 |
| **光学マーカー** | 表 `100010`（CW） / 裏 `100011`（CCW）のデコード成功、QZ `≥ 1.9 mm`、真下一様ベタ |
| **3D 外観・嵌合** | Right-Angle Eject Header の `Pin 1`・キー溝向き確認、ラッチ開閉と M3 座面・シルクの非干渉確認 |

### Phase 6：テンプレート配布 ＆ `CORE-U v4` への展開（Release）
1. 確定した EasyEDA Pro プロジェクト（`.epro2`）、ガーバー ZIP、3D レンダリング画像を `hardware/CARD/Reference/v1/data/` へ格納。
2. 本テンプレートを複製して **`CORE-U v4`** のベースプロジェクトを生成し、テンプレートの使いやすさ（`DocumentLayer` ガイド、Prohibited Area、シルク階層、部品配置）を実地検証する。
3. 実機検証（または `CORE-U v4` レイアウト完了）後、[docs/ja/8858_formfactor.md](../../../../docs/ja/8858_formfactor.md) および英語版仕様書を `v0.2`（角 R4・Right-Angle 案 B・PLC 奥行 90 mm 基準）へ正式改訂する（2026-12-20 改訂済）。

---

## 4. `hardware/CARD/Reference/v1/` 予定ファイル構成

```text
hardware/CARD/Reference/v1/
├── plan.md                             # 本計画書（EasyEDA Pro テンプレート作成手順）
├── concept.md                          # Reference CARD v1 確定仕様書（CAD 完了後に整理・確定）
└── data/
    ├── ProPrj_ADX_8858_v1_Template.epro2   # EasyEDA Pro マスターテンプレート
    ├── Gerber_ADX_RefCARD_v1.zip           # 検証済ガーバー（製造データ）
    ├── adx_dm_100010_4.0mm.svg             # 表面 Board ID (v0 から継承)
    ├── adx_dm_100011_4.0mm.svg             # 裏面 Board ID (v0 から継承)
    └── adx_reference_card_v1_3d.png        # 3D 外観確認レンダリング
```

---

## 5. 確定事項 ＆ 検証実績（2026-12-20 完了）

1. **Right-Angle Eject Header 確定品番**: 実績品 **`C221002`**（Nextron `Z-230011020209`, `-40〜+105℃`, 3 A, 高 `8.3 mm`, `Φ2.80 mm` 位置決めボス穴 × 2）を採用。
2. **立体極性 ＆ ネット照合 PASS**: `(44.0, 47.0) mm`・`180°` 回転で Pin 1 左下 `(32.570, 45.730)`、全 20 ピンが `ADX-BUS-SPEC-v5.0`（`GND={1,3,5,11,16}`, `VBUS={17–20}`, `P01..P11`）と完全一致。
3. **厳格 DRC PASS（0/0）**: 回路図 DRC 0 件、PCB 厳格 DRC `strictPass: true`（接続エラー 0 件・クリアランスエラー 0 件）。
4. **ガーバー実測確認 PASS**: 外形 `88.000 × 58.000 mm`（`R=4.0 mm` 閉ループ・直線辺 `80.0 × 50.0 mm`）、PTH `Φ1.10 mm × 20`、NPTH `Φ2.80 mm × 2` ＋ `Φ3.30 mm × 4`、光学マーカー `M1〜M4`（表 `100010` / 裏 `100011`）、`JLCJLCJLCJLC` 未混入を確認。
