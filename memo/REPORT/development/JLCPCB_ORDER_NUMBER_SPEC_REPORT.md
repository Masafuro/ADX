<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB 製造管理番号（`JLCJLCJLCJLC`）仕様調査レポート

- **文書作成日**: 2026-12-20
- **調査目的**: ADX エコシステム（`8858 Form Factor v0.2` / `Prototype CARD v1` / `CORE-U v4` 等）における、**特定ベンダー非依存の `FAB ID ZONE` 運用** と **JLCPCB 実発注手順** を一次情報ベースで整理・確定するため。
- **関連レポート**: [JLCPCB_MARK_ON_PCB_REPORT.md](JLCPCB_MARK_ON_PCB_REPORT.md)（別機能：2D バーコード／連番シリアル）
- **対象範囲**: JLCPCB 現行公式仕様（`Order Number` / `Mark on PCB` / `Remove Order Number` / `Specify a location` / パネル時挙動）および他社主要深セン系ベンダー比較。
- **実画面観測メモ（2026-12-20）**: `Prototype CARD v1` 実発注時（[order_data.md](../../../hardware/CARD/Prototype/v1/order_data.md)）の JLCPCB 発注項目一覧には **`Remove Order Number` 項目が存在せず**、`Mark on PCB: 2D barcode (Serial Number)` のみ確認された（UI 更新で廃止・統合された可能性あり。実発注ごとに確認のこと）。

---

## 1. 要約（Executive Summary）

1. **デフォルト挙動**：JLCPCB は製造トラッキングのため、未指定のまま発注すると **基板表面または裏面の空きスペースへ自動的に注文番号（英数字／バーコード等）をシルク印刷** する。
2. **公式の制御手段は `Remove Order Number` 項目の 3 択**（※別項目の `Mark on PCB` ではないので注意！ §2.2 参照）：
   - **`No`（既定）**：工場側が任意の位置へ印刷（目立つ場所・UI シルク上に乗るリスクあり）。
   - **`Specify a location`（無料）**：ガーバーのシルク層へ正確な文字列 **`JLCJLCJLCJLC`** を配置し、**発注画面の `Remove Order Number` で明示的に `Specify a location` を選択** する。
   - **`Yes`（完全削除）**：注文番号印字を完全に省略する（層数・システム改定により **2 層標準で無料〜多層で約 \$1.50 前後** と変動するため、発注画面の実見積りを毎回確認する）。
3. **パネル発注時の特則**：**`Panel by JLCPCB`** を選択した場合、通常は **捨て基板（ツールストリップ／エッジレール）** 上へ印刷され、製品基板本体には印字されない。
4. **ADX の結論**：公式リポジトリの汎用ガーバーには `JLCJLCJLCJLC` を焼き込まず **`FAB ID ZONE`（推奨 `14.0 × 3.0〜3.5 mm` 空白枠）** を予約し、発注時オプション（`Remove Order Number` 優先、またはベンダー別の複製ガーバーへ `JLCJLCJLCJLC` / `WayWayWay` 挿入＋`Specify a location`）で吸収するのが最も安全で中立性が高い。

---

## 2. JLCPCB 発注画面の 2 つの別項目（重要：`Remove Order Number` vs `Mark on PCB`）

### 2.1 `Remove Order Number`（製造管理番号 `JLCJLCJLCJLC` の制御）

| 発注画面オプション | 内容 | 費用目安 | 注意点 |
| :--- | :--- | :---: | :--- |
| **`No`** *(Default)* | 工場側が空きスペースへ自動配置 | 無料 | 表面ロゴやピンアサイン付近に印字される恐れあり。試作以外は非推奨。 |
| **`Specify a location`** | ガーバー内の **`JLCJLCJLCJLC`** 位置へ置換印字 | **無料** | **発注画面の `Remove Order Number` で必ず選択すること。** 文字だけ入れて選択肢を忘れると見落とされて別位置へ印刷される。 |
| **`Yes`** *(完全削除)* | 基板本体から注文番号を完全除去 | 層数・改定依存<br>*(目安: 2層無料〜多層約 \$1.50/batch)* | 時期や層数（1〜2層 vs 4〜6層以上）で有料／無料の扱いが変わるため、実発注時のカート表示で要確認。 |
| **`Panel by JLCPCB`** *(参考)* | JLCPCB 側で面付けし、番号をエッジレールへ配置 | — | 製品基板面を汚さない最も確実な手法の一つ（エッジレール幅 `≥ 5 mm` 推奨）。 |

### 2.2 `Mark on PCB`（別機能：2D バーコード／連番シリアルの追加）

> [!CAUTION]
> **初版レポートで混同していたため訂正（2026-12-20）**：  
> JLCPCB ヘルプの [How to mark on PCB](https://jlcpcb.com/help/article/how-to-mark-on-pcb) で解説されている **`Mark on PCB`** は、**`JLCJLCJLCJLC`（注文番号）とは完全に別の機能**（既定オフ）である。

- **用途**：製品トレーサビリティ用の **2D バーコード（QR / DataMatrix）および連番シリアル番号** を追加印字するオプション。
- **位置指定方法**：発注画面で `Specify Position` を選び、シルク層へ以下サイズの **塗りつぶし図形（Solid Filled Block）** を配置する（`JLCJLCJLCJLC` 文字列ではない）。
  - **2D バーコード（＋シリアル併用時含む）**：`5 × 5 mm` / `8 × 8 mm` / `10 × 10 mm` の **塗りつぶし正方形**
  - **シリアル番号のみ**：`2 × 10 mm` の **塗りつぶし長方形**
- **確認方法**：発注時に `Confirm Production File` を選ぶと `qrt` / `qrb` 層で確認可能。

> [!WARNING]
> **もっとも頻出する失敗パターン**：  
> ガーバーに `JLCJLCJLCJLC` を入れただけで安心し、**発注画面の `Remove Order Number` で `Specify a location` を選択し忘れる** と、文字列がそのまま印字された上で別の場所に本物の注文番号が印刷される（二重印字）。発注チェックリストへの明記が必須。

---

## 3. `JLCJLCJLCJLC` 配置の技術ルール（公式ガイドライン・DPM 要件）

| 項目 | 公式要件・推奨値 | ADX 運用での安全基準 |
| :--- | :--- | :--- |
| **対象文字列** | **`JLCJLCJLCJLC`**（全大文字・12 文字・完全一致） | 余計な前後文字列・空白・引用符を一切付けない。 |
| **配置レイヤー** | `Top Silkscreen (*.GTO)` または `Bottom Silkscreen (*.GBO)` | **原則 `Bottom Silkscreen`（`FAB ID ZONE` 内）** を推奨。部品下に隠す配置（IC・コネクタ下）も可。 |
| **文字高さ (`H`)** | ヘルプ記載最小 **`≥ 0.8 mm`**（`32 mil`）<br>標準シルク製造能力推奨 **`≥ 1.0 mm`**（`40 mil`） | **`H = 1.0 mm`〜`1.1 mm`**（`40〜43 mil`）を採用すれば全工程・標準ラインで安全。 |
| **線幅 (`W`)** | 標準最小 **`≥ 0.15 mm`**（`6 mil`）<br>*(高精度オプション時のみ `0.10 mm`)* | **`W = 0.15 mm`（`6 mil`）以上** を厳守。 |
| **縦横比（線幅:高さ）** | 推奨 **`1 : 6`** | `H = 1.0 mm / W = 0.15 mm`（`1 : 6.67`）または `H = 1.1 mm / W = 0.15 mm` が整合。 |
| **パッド・開口クリアランス** | 露出銅・レジスト開口から **`≥ 0.15 mm`（`6 mil`）** | 露出銅やパッドと重なった部分は CAM 工程で **自動クリップ／削除** される。レジスト上または素の FR-4 上に配置する。 |
| **占有幅の目安** | 12 文字 × 文字送り（`H = 0.8〜1.0 mm` で約 `10〜14 mm`） | **`14.0 × 3.0〜3.5 mm`** 枠で十分な余裕を確保できる。 |
| **文字間隔** | 潰れ防止のため **`≥ 0.15 mm`** | 標準ベクターフォント（EasyEDA `default` 等）を使用。 |

> [!NOTE]
> **`0.8 mm` と `1.0 mm` の違いについて**：  
> JLCPCB の「`JLCJLCJLCJLC` 指定」ヘルプ記事では下限 `0.8 mm` と案内されている一方、一般的な PCB シルク製造能力（Capabilities）ページでは標準最小文字高 `1.0 mm`（`0.8 mm` は高精度扱い）と記載されている。また **ADX の [PCB タイポグラフィルール](../../../docs/ja/pcb_typography_rules.md)** も絶対下限を `1.00 mm` としているため、実運用では **`H = 1.0 mm`（または `CAPTION 1.10 mm`）/ `W = 0.15 mm`** に統一するのが最も堅牢である。

---

## 4. 他社主要ベンダーとの比較（ベンダー中立性の根拠）

| ベンダー | 位置指定プレースホルダ文字列 | 発注オプション | 除去オプション |
| :--- | :--- | :--- | :--- |
| **JLCPCB** | **`JLCJLCJLCJLC`** | `Specify a location`（無料） | `Yes` / `Remove Mark`（層数・改定により無料〜少額有料） |
| **PCBWay / Seeed Fusion** *(PCBWay 委託系)* | **`WayWayWay`** | `Remove product No.` → `Specify a location`（無料） | `Yes`（有料オプション） |
| **Elecrow / NextPCB / ALLPCB 等一般 EMS** | **共通標準文字列なし** | 発注備考欄・`ReadMe.txt`・パネル耳への指定が一般的 | ベンダー個別確認（小額有料またはレール対応） |

この比較から明らかな通り、`JLCJLCJLCJLC` は **JLCPCB 専用の独自規約** であり、他社工場へ汎用ガーバーとしてそのまま渡すと「謎の `JLCJLCJLCJLC` 文字」が基板に永続印字されてしまう。

---

## 5. ADX 現行基板（`Reference CARD v1` / `Prototype CARD v1` / `CORE-U v4`）への実務適用

### 5.1 推奨 2 層運用（現行方針の維持＋微修正メモ）
1. **Layer A（GitHub 公開・汎用ガーバー）**
   - `JLCJLCJLCJLC` や `WayWayWay` は **絶対に焼き込まない**。
   - 裏面（`BottomSilkscreen`）の空き帯に **`14.0 × 3.0〜3.5 mm` の `FAB ID ZONE`** を設ける。
2. **Layer B（各ベンダー発注時のみ）**
   - **第一選択（最もクリーン）**：発注画面で **`Remove Order Number` = `Yes`** が無料または許容範囲（~\$1.50）であれば、**公式ガーバー無改変のまま発注** する。
   - **第二選択（無料位置指定が必要な場合）**：発注用コピーのみ `FAB ID ZONE` 内に **`JLCJLCJLCJLC`**（JLCPCB）または **`WayWayWay`**（PCBWay）を `H = 1.0〜1.1 mm / W = 0.15 mm` で配置し、**発注画面で `Specify a location` を必ず選択** する。
   - **パネル発注時**：`Panel by JLCPCB`（または自作パネルのエッジレール上）を活用し、製品本体から管理番号を排除する。

### 5.2 `Prototype CARD v1` での小さな気付き（要確認）
- 現在の [Prototype CARD v1](../../../hardware/CARD/Prototype/v1/data/gerber_silk_bot_final.png) では、裏面左翼下部に `14.0 × 3.5 mm` の枠を確保しているものの、**枠の中央に `"FAB ID"` という文字が入っている**。
- JLCPCB へ `Specify a location` で発注するコピーを作る際は、**枠内の `"FAB ID"` 文字を消して `JLCJLCJLCJLC` のみへ置換** すること（または `"FAB ID"` ラベルを枠外へ逃がして枠内を完全空白にする）。
- なお、そのまま **`Remove Order Number = Yes`** で発注する運用や、無改変で他社工場へ出す場合も、枠内に `"FAB ID"` が残っていると「未記入の枠」に見えるため、**次回の軽微修正時には枠内完全空白（または `DocumentLayer` 枠のみにしてシルク非表示）にする** とよりスッキリする。

---

## 6. 参考ソース（一次情報・関連ドキュメント）

- **JLCPCB Help / Capabilities**:
  - [How to mark on PCB (2D Barcode / Serial Number — 別機能)](https://jlcpcb.com/help/article/how-to-mark-on-pcb)
  - [JLCPCB Help Center（`Remove Order Number` / `JLCJLCJLCJLC` / `Specify a location`）](https://jlcpcb.com/help)
  - [JLCPCB PCB Capabilities — Silkscreen](https://jlcpcb.com/capabilities/pcb-capabilities)（標準最小文字高 `1.0 mm` / 高精度 `0.8 mm` / 線幅 `0.15 mm` / 推奨比 `1:6` / パッド離隔 `0.15 mm`）
- **PCBWay Help**:
  - [Specify a location for product number (`WayWayWay`)](https://www.pcbway.com/helpcenter/)
- **ADX 内部関連規格**:
  - [8858 Form Factor 仕様書 `v0.2` §7.2](../../../docs/ja/8858_formfactor.md#72-製造番号印字-fab-id-zone-のベンダー中立運用)
  - [ADX PCB シルクスクリーン・タイポグラフィルール `v1.0`](../../../docs/ja/pcb_typography_rules.md)
