<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX リポジトリ 2026 年末大掃除計画書 (`2026_YEAR_END_CLEANING_PLAN`)

- **作成日**: 2026-12-28
- **ステータス**: **完了（2026-12-28）**（Phase 1・Phase 2・`VERSO` 独立移管・`media/` / `brand/` / `memo/` 再編・データシート PDF 追跡解除 すべて実施済）
- **対象**: `ADX` リポジトリ全体（ワークツリー・`.gitignore`・ディレクトリ構造・玄関ドキュメント）
- **きっかけ**: [2026-12-28 年末カフェメモ](../99_Cafe/2026-12-28_year_end_coffee_3slot_1_7gb_memo_and_ghosts.md)（および「動画はメモじゃねぇよ（笑）」の気づき）
- **関連文書**:
  - [ADX_REORGANIZATION_MILESTONE_PLAN.md](archive/ADX_REORGANIZATION_MILESTONE_PLAN.md)
  - [ADX_DOCUMENTATION_REALIGNMENT_PLAN.md](archive/ADX_DOCUMENTATION_REALIGNMENT_PLAN.md)
  - [ADX_8858_FF_V02_DOC_REALIGNMENT_PLAN.md](archive/ADX_8858_FF_V02_DOC_REALIGNMENT_PLAN.md)
  - [hardware/LINEUP.md](../../hardware/LINEUP.md)

---

## 1. 目的と基本原則

12 月後半の猛ダッシュ（`CORE-U × MCP`、`8858 v0.2`、`v1_3slot` 3 段筐体、`AI_PCB_Design_Tutorial_2027`、`arle-cc` ブランド整備、`CORE-R1` 検討、長崎 ITC 試験構想）により、**複数の戦線・ビルド生成物・メディア素材・古い看板が同じリポジトリに混在**し、全体像が見えにくくなっている。

本計画では、**年明け（2027 年）に身軽な状態で本丸へ集中できるリポジトリ** に整えることを目的とする。

### やらないこと（安全ガード）
- **Git 履歴の書き換え（`git filter-repo` / BFG 等）は行わない。** 事故・リンク破壊・再クローン負荷が大きいため、今回は「現在のツリーとこれからの追加」を整えることに徹する。
- **ローカル動画・撮影素材・実測生データを無断削除しない。** 対象から外す場合は `.gitignore`＋`git rm --cached`（または外部退避）を原則とする。
- **綴り間違いの修正はフォルダ名・ファイル名（リネーム）までとし、ファイル本文内（テキスト・内部リンク等）は今回は修正しない。**
- **進行中の `hardware/SANDBOX/Enclosure/v1_3slot/` や `AT16-UNO` の実作業を止めない。** Phase 1〜2 の安全で効果の高い箇所から進める。

---

## 2. 現状スナップショット（2026-12-28 実測）

### 2.1 ディスク容量 vs Git 追跡容量

| ディレクトリ | ディスク実容量 | Git 追跡容量 | Git 追跡ファイル数 | 備考 |
| :--- | :---: | :---: | :---: | :--- |
| `hardware/` | `2.5 GB` | **`721.2 MB`** | `3,096` | `VERSO-2/data` の `1.8 GB` は大部分 ignore 済（追跡は 9 ファイル）。実質主犯は `SANDBOX/` |
| `memo/` | `1.7 GB` | **`131.5 MB`** | `775` | うち **`128.4 MB`（614 ファイル）が動画教材**（`AI_PCB_Design_Tutorial_2027`） |
| `docs/` | `26 MB` | `22.1 MB` | `103` | 概ね健全 |
| `site/` | `207 MB` | `10.8 MB` | `54` | `node_modules/` と `dist/` は ignore 済 |
| `firmware/` | `45 MB` | `9.2 MB` | `616` | **`VERSO-2/build_rev1/` の 199 ファイルが追跡漏れ** |
| `brand/` | `6.2 MB` | `6.1 MB` | `23` | `logo/`（`0.4 MB`）と並立 |
| `software/` | `86 MB` | `5.9 MB` | `73` | 概ね健全 |
| `agent/` | `1.8 MB` | `1.6 MB` | `51` | 健全 |
| `podcast/` | `7.9 MB` | `0.8 MB` | `81` | トップレベル独立・健全 |
| `logo/` | `396 KB` | `0.4 MB` | `12` | `brand/arle-cc/` との役割整理が必要 |
| **その他（ルート直下等）** | — | — | `7` | `.md` 合計 **`1,111 本`**（`_private` 除き `1,104 本`）、`.git/` **`552 MB`** |

### 2.2 肥大化とズレの正体 トップ 4

1. **`hardware/SANDBOX/`（Git 追跡 `577.1 MB` / `2,693 ファイル`）**
   - 拡張子内訳：**`.pdf` が `374.2 MB`（240 ファイル）**、**`.png` が `139.9 MB`（369 ファイル）**、`.zip` `23.8 MB`、`.json` `17.9 MB`。
   - サブディレクトリ内訳：
     - `hardware/SANDBOX/ADX/`：`286.3 MB` / `1,515 ファイル`
       - `Andon_Card`: `93.6 MB`（324 ファイル）— 2026-12-09 アーカイブ判定済
       - `CORE-U`: `54.9 MB`（75 ファイル）
       - `CORE-U_v3`: `48.4 MB`（465 ファイル）
       - `CORE-CX5_v2`: `45.6 MB`（185 ファイル）— 2026-12-21 発注見送り
       - `Prototype_CARD`: `31.5 MB`（193 ファイル）
       - `CORE-U_v2`: `12.3 MB`（273 ファイル）
     - `hardware/SANDBOX/SPECIAL/`：`276.4 MB` / `1,047 ファイル`（**`VERSO-4`: `169.3 MB` / `VERSO-2`: `107.1 MB`**）
     - `hardware/SANDBOX/Enclosure/`: `11.1 MB`（10 ファイル）— 現役
     - `hardware/SANDBOX/cloning/`: `2.5 MB` / `Reducer_Pad/`: `0.7 MB` / `ai_pcb_survey/`: `0.1 MB`
2. **`memo/marketing/AI_PCB_Design_Tutorial_2027/`（ディスク `1.7 GB` / Git 追跡 `128.4 MB`・`614 ファイル`）**
   - 動画・音声（`.mp4`/`.wav`/`.mp3`）は `.gitignore` 済だが、**中間・生成 `.png` が `126.0 MB`（471 ファイル）Git 追跡されている**。
   - 内訳：`AT16-UNO`（ディスク `1,022 MB` / 追跡 `74.4 MB`・275 ファイル）、`555_LED`（ディスク `556 MB` / 追跡 `44.3 MB`・308 ファイル、12/23 アーカイブ済）、`assets`（追跡 `9.6 MB`・23 ファイル）、`_private`（ディスク `140 MB`・ignore 済）。
   - 台本・スクリプト・設定類（`.py`/`.md`/`.json`/`.srt`/`.txt`/`.ttf`）は全部足しても **`2.4 MB` 程度**。
3. **`firmware/VERSO-2/build_rev1/`（Git 追跡 `199 ファイル`）**
   - `.gitignore` が `**/build/` のみのため、`build_rev1/` などの接尾辞付きビルドディレクトリがすり抜けている。
4. **正面玄関の看板ズレ（12/20 で停止）**
   - ライセンス誤記 `CERN-OHL-P-v2 (Strongly Reciprocal)`（実体は Permissive）が以下に残留：
     - [README.md](../../README.md)（103 行目）
     - [docs/ja/README.md](../../docs/ja/README.md)（103 行目）
     - [site/src/content/docs/adx/standards.mdx](../../site/src/content/docs/adx/standards.mdx)（35 行目）
     - ビルド出力 `site/dist/adx/standards/index.html`、`site/dist/ja/adx/standards/index.html`（再ビルドで解消）
   - 旧ヘッダ名 `ADX_CORE_U_rev6.h` の表記が `docs/` 配下 4 ファイル（7 箇所）に残留：
     - `docs/en/ADX_pinout.md`、`docs/ja/ADX_pinout.md`、`docs/spec/ADX_PINOUT.md`、`docs/spec/mcu_mapping/attiny1616.md`
   - [hardware/LINEUP.md](../../hardware/LINEUP.md) が 12/20 更新のまま（`v1_3slot`・`CORE-CX5_v2` 見送り・`CORE-R1` 検討状況が未反映）。

---

## 3. 大掃除フェーズ計画（梅 → 竹 → 松）

### Phase 1（梅）：正面玄関の看板・誤記・鮮度修復
- **所要目安**: 30〜45 分
- **リスク**: 極低（ドキュメント修正＋サイト再ビルドのみ）

| # | 作業内容 | 対象 | 完了確認 |
| :-: | :--- | :--- | :--- |
| 1-0 | **まず [ANDON_MANTRA.md](../REPORT/development/ANDON_MANTRA.md) を読む**（`Small box. Stop on doubt. Never push through.`） | `memo/REPORT/development/ANDON_MANTRA.md` | マントラを確認して着手 |
| 1-1 | `CERN-OHL-P-v2 (Strongly Reciprocal)` → `Permissive` 修正 | `README.md`, `docs/ja/README.md`, `site/src/content/docs/adx/standards.mdx` | `grep -rn "Strongly Reciprocal"` が 0 件 |
| 1-2 | Web サイト再ビルド（同期・出力更新） | `site/` | `site/dist/` から誤記が消滅 |
| 1-3 | `ADX_CORE_U_rev6.h` の現行表記への整理・注記 | `docs/en/ADX_pinout.md`, `docs/ja/ADX_pinout.md`, `docs/spec/ADX_PINOUT.md`, `docs/spec/mcu_mapping/attiny1616.md` | 旧名が誤解を生まない状態 |
| 1-4 | `hardware/LINEUP.md` に 12/28 時点の実態を簡潔に追記 | `hardware/LINEUP.md` | `v1_3slot`・`CORE-CX5_v2` 見送り・`CORE-R1` 保留寄りが反映 |
| 1-5 | `README.md` の戦略方針・最新導線の点検（大規模改稿はせず矛盾箇所だけ解消） | `README.md`, `docs/ja/README.md` | 玄関と `What_is_ADX.md` / `hardware/LINEUP.md` の矛盾が減少 |

---

### Phase 2（竹）：これからの肥大化を止める＆「脱 `memo/`」
- **所要目安**: 1〜2 時間
- **リスク**: 低（履歴不変更。ローカルファイル保護＋`git rm --cached` 中心）

| # | 作業内容 | 対象 | 期待効果・完了確認 |
| :-: | :--- | :--- | :--- |
| 2-0 | **まず [ANDON_MANTRA.md](../REPORT/development/ANDON_MANTRA.md) を読む**（`Small box. Stop on doubt. Never push through.`） | `memo/REPORT/development/ANDON_MANTRA.md` | マントラを確認して着手 |
| 2-1 | `.gitignore` の穴埋め：`**/build_*/`（ビルド生成ディレクトリ）および動画中間出力の整理ルール追記 | `.gitignore` | `build_rev1/` 等の再混入を防止 |
| 2-2 | `firmware/VERSO-2/build_rev1/` の追跡解除（ローカル残置） | `git rm -r --cached firmware/VERSO-2/build_rev1` | 199 ファイル削減・`git status` クリーン |
| 2-3 | **動画制作ラインの脱 `memo/`** | `memo/marketing/AI_PCB_Design_Tutorial_2027/` → `media/video/AI_PCB_Design_Tutorial_2027/`（`podcast/` も `media/podcast/` へ統合） | **完了（2026-12-28）**：`media/` 区画へ統合し `memo/` を軽量化 |
| 2-4 | 動画中間 `.png`（442 枚 / `109.4 MB`）の追跡解除・`.gitignore` 化（ローカル残置） | `555_LED/video/_archive/`, `build_v*`, `AT16-UNO/show/*/build_*/`, `ep01/chunks/` | **完了（2026-12-28）**：共通アセット・preview の 29 枚のみ保持 |
| 2-5 | `logo/` を `brand/` へ統合しブランド別に区画化（`adx/`, `arle-cc/`, `furukawakikaku/`） | `logo/` → `brand/{adx,arle-cc,furukawakikaku}/` | **完了（2026-12-28）**：`brand/README.md` 作成・`logo/` 除去・現役参照更新済 |
| 2-6 | **フォルダ名・ファイル名の綴り修正**（`git mv` でリネームのみ・**ファイル内は修正しない**） | 下記「2-6 対象一覧」の 4 件 | 検出した綴り間違いパスが `0 件` |
| 2-7 | `memo/99_Cafe/` 整理（12/15〜16 分を `archive/` へ移動） | `memo/99_Cafe/` | 直近の雑談だけが見渡せる状態 |
| 2-8 | `memo/PLAN/` 棚卸し（完了済の `ADX_8858_FF_V02_DOC_REALIGNMENT_PLAN.md` 等 3 本を `archive/` へ移動） | `memo/PLAN/` | **完了（2026-12-28）**：現役計画 3 本のみ残存 |

#### 2-6 対象一覧：フォルダ名・ファイル名の綴り修正（2026-12-28 スキャン確定）

※ **確定ルール**：リネーム（`git mv`）のみ実施し、**ファイル内の本文・リンク記述は今回修正しない。**

| 種別 | 現在のパス | 修正後のパス |
| :-: | :--- | :--- |
| DIR | `memo/99_Cafe/archieve/` | `memo/99_Cafe/archive/` |
| DIR | `podcast/contents/description/archieve/` | `podcast/contents/description/archive/` |
| DIR | `podcast/contents/episodes/archieve/` | `podcast/contents/episodes/archive/` |
| FILE | `memo/02_text_sandbox/04_adx_concpet_logical_base.md` | `memo/02_text_sandbox/04_adx_concept_logical_base.md` |

※ 実行時に他の綴り間違いパスが追加で見つかった場合も、同様にフォルダ名・ファイル名のみ遠慮なくリネーム対象へ加える。

#### 補足：動画制作ライン（`AI_PCB_Design_Tutorial_2027`）の 2 つの移設案
- **案 A（同一リポ内昇格）**：`podcast/` と並べてトップレベル **`video/`**（または `content/video/`）へ移動。`memo/marketing/` には企画メモとリンクだけ残す。ビルド中間 PNG は `.gitignore` 化する。
- **案 B（別リポ / ローカル専用倉庫へ分離）**：台本・動画パイプライン・`555_LED` / `AT16-UNO` の制作一式を別リポジトリ（またはローカルメディア倉庫）へ移し、ADX 本体は「規格・基板・筐体・FW」の軽量リポジトリに戻す。

---

### Phase 3（松）：`hardware/SANDBOX/` の棚卸し＆倉庫分離判断
- **所要目安**: 半日（年明け実施も可）
- **リスク**: 中（参照リンク・証跡保存の考慮が必要）

| # | 作業内容 | 対象 | 判断ポイント |
| :-: | :--- | :--- | :--- |
| 3-0 | **まず [ANDON_MANTRA.md](../REPORT/development/ANDON_MANTRA.md) を読む**（`Small box. Stop on doubt. Never push through.`） | `memo/REPORT/development/ANDON_MANTRA.md` | マントラを確認して着手 |
| 3-1 | `ADX` エコシステム外ライン（`VERSO-2` / `VERSO-4`：追跡 `276.4 MB` ＋ `hardware/VERSO-2/data/` `1.8 GB`）の分離検討 | `hardware/VERSO-2/`, `hardware/SANDBOX/SPECIAL/` | **完了（2026-12-28）**：`https://github.com/Masafuro/VERSO`（public）へ移管し ADX から削除済 |
| 3-2 | 役目終了案件の棚卸し（`Andon_Card` `93.6 MB`, `CORE-CX5_v2` `45.6 MB`, 旧 `CORE-U`〜`v2`） | `hardware/SANDBOX/ADX/` | そのまま保全するか、PDF/PNG を間引いた軽量アーカイブ化にするか |
| 3-3 | `datasheets/` 等の `.pdf` 整理（`hardware/` に `147 本 / 256.1 MB`、うち重複 `164.8 MB`） | `hardware/**/datasheets/*.pdf`, `hardware/**/datasheet/*.pdf` | **完了（2026-12-28）**：`.gitignore` 化＋`git rm --cached`（ローカル残置） |
| 3-4 | `docs/blog/raw_assets/` 等の未追跡ファイル整理状況確認 | `git status --ignored` | 必要なもの／外へ逃がすものの仕分け |

---

## 4. ユーザー判断が必要な決定事項（Decision Queue）

作業前に、以下の 4 点だけ方針を決めてから Phase 2 以降に進む（綴り間違いのパス修正は **「フォルダ名・ファイル名のみ遠慮なく修正、本文非変更」** で確定済）：

1. **動画制作ラインの行き先**：`案 A（トップレベル video/ へ移動）` / `案 B（別リポへ分離）` / `当面現状＋PNGのみ追跡解除`
2. **動画の生成 PNG（`555_LED` 等 `126.0 MB`）**：ローカル残置のまま `git rm --cached` するか、外部ストレージへ退避するか
3. **`VERSO-2` / `VERSO-4`（ADX 外ライン）**：2026 年末〜年明けで別リポジトリへ分離するか、基板到着まで保留するか
4. **`logo/` と `brand/arle-cc/`**：どちらを公式アセットの正本にするか

---

## 5. 実行前チェックリスト＆運用ルール

- [ ] 作業前に専用ブランチを切る（例：`chore/year-end-cleaning-2026`）、またはフェーズごとに小さくコミットを分ける
- [ ] `git rm --cached` を使うときは、事前にローカルファイルが残ることを確認する
- [ ] ディレクトリ／ファイル移動時は `git mv` を使う（綴り修正 2-6 はリネームのみとし、ファイル内は今回修正しない。それ以外の構造移動では必要に応じてリンク影響を確認）
- [ ] Phase 1 完了後に `git diff --stat` を目視確認する
- [ ] 各フェーズ完了時に `git ls-files` のファイル数・合計サイズの変化を記録する

---

## 6. 完了条件（Definition of Done）と目標値

| 指標 | 現在（2026-12-28） | Phase 1 完了時 | Phase 2 完了時（目安） | Phase 3 完了時（目安） |
| :--- | :---: | :---: | :---: | :---: |
| `Strongly Reciprocal` 残存数 | `5 箇所`（ソース 3 + dist 2） | **`0 箇所`** | `0 箇所` | `0 箇所` |
| `firmware/VERSO-2/build_rev1` 追跡 | `199 ファイル` | `199` | **`0 ファイル`** | `0` |
| `memo/` Git 追跡容量 | **`131.5 MB`** | `131.5 MB` | **`~3 MB`**（案 A/B 実施時） | `~3 MB` |
| `memo/` ディスク容量 | **`1.7 GB`** | `1.7 GB` | **動画分離で大幅減** | — |
| `hardware/SANDBOX/` Git 追跡容量 | **`577.1 MB`** | `577.1 MB` | `577.1 MB` | 方針次第で **半減以下** |
| 「いま何に体重を乗せるか」の見通し | 霧の中 | 玄関が最新 | 役割分担が明確 | リポが身軽 |

---

*急いで全部を今年中にやり切る必要はない。まずは Phase 1（梅）で玄関を気持ちよくして、年明けにどの本丸から走るかが見える状態を作るところからスタートする。*
