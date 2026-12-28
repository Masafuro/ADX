<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX リポジトリ再編 ＆ ドキュメント刷新 マイルストーン計画書

- **文書 ID**: `PLAN-ADX-DOC-002`
- **上位マスター計画**: [ADX_DOCUMENTATION_REALIGNMENT_PLAN.md](ADX_DOCUMENTATION_REALIGNMENT_PLAN.md) (`v2.0`)
- **作成日**: 2026-12-17
- **ステータス**: **全マイルストーン実施完了（最終確認・コミット待ち）**

本ドキュメントは、上位計画書で承認された「リポジトリ区画憲法」および「新コンセプト（`Build, Mount, and Run Your Board Anywhere.` / `Open Board. Open Enclosure. Open Control.`）」を、**外部リンクを一切壊さず・Git 履歴を汚さずに安全かつ段階的に実施するためのマイルストーン計画**である。

---

## 1. 実行原則と安全ポリシー

1. **構造変更（移動・廃止）と内容刷新（文章改訂）を別マイルストーン・別コミットに分ける**
   - `git mv` による構造再編（`M1〜M2`）と、テキスト刷新（`M3〜M5`）を混ぜないことで、Git のリネーム追跡と差分レビューの明瞭さを保つ。
2. **外部ロックイン保護パスの絶対不変ガード**
   - 以下のパスは全マイルストーンを通じて **移動・削除禁止** とし、各マイルストーン完了時に存在確認コマンドを実行する：
     - `docs/spec/ADX_PINOUT.md`
     - `docs/spec/mcu_mapping/attiny1616.md`
     - `docs/spec/mcu_mapping/ch32x035.md`
     - `docs/en/8858_formfactor.md`
     - `docs/en/adx_formfactor_guidelines.md`
     - `docs/blog/images/`（ファイル数不変）
     - `docs/index.html` および `docs/flasher/`
3. **1 マイルストーン ＝ 1 原子コミット（ロールバック可能単位）**
   - 各マイルストーンの Exit Criteria（完了条件）と検証コマンドを通過してから次へ進む。
4. **Exit Criteria 未達・異常発生時の即停止（ANDON 停止原則・最優先）**
   - **すべてのマイルストーン（`M0〜M5`）において、Exit Criteria の確認・検証コマンド・ビルド・リンクチェック等が 1 つでも想定どおりに通らなかった場合、独断で無理な修正や回避策を強行せず、その場で直ちに作業を停止する。**
   - 停止後は「何が起きたか（一次ログ・エラー内容）」「現在の `git status`（変更途中かクリーンか）」「想定される原因と選択肢」をユーザーへ報告し、再開・修正・切り戻しの判断を仰ぐ。
5. **過剰設計（`B` の空転）の防止**
   - `site/` の新機能開発（Giscus / Waitlist）や `CORE-U_MCP` のコード分割、`VERSO-2` は本マイルストーンへ混ぜず、明確にスコープ外として切り離す。

---

## 2. マイルストーン全体マップ（M0〜M5）

```mermaid
flowchart LR
    M0["M0: プリフライト\n方針確定・保護基準取得"]
    M1["M1: 構造再編 A\n重複SSOT廃止・docs浄化"]
    M2["M2: 構造再編 B\nHW/FW/SW 現役・旧世代分離"]
    M3["M3: 玄関口刷新\nCORE-U v3ハブ・日英README"]
    M4["M4: 領域ガイド刷新\nLINEUP・HW/FW README・規約"]
    M5["M5: サイト同期＆監査\narle.ccビルド・最終検証"]

    M0 --> M1 --> M2 --> M3 --> M4 --> M5
```

| ID | マイルストーン名 | 区分 | 主な作業内容 | コミット単位 |
| :-: | :--- | :---: | :--- | :--- |
| **M0** | プリフライト ＆ 3 点確認 | 準備ゲート | 保護パス基準値取得、細部 3 点の方針確定 | （コミットなし） |
| **M1** | 構造再編 A：重複 SSOT 廃止 ＆ `docs/` 浄化 | 構造再編 | `Project_Snapshot.md`・`docs/en/README.md` 廃止、`docs/memo`・`docs/project` 移管、`docs/README.md` 新設、`memo/` 整理 | `chore: reorganize docs boundary and retire duplicate SSOTs` |
| **M2** | 構造再編 B：`hardware` / `firmware` / `software` 仕分け | 構造再編 | `hardware/OLD` 統合、`Formfactor` 整理、`firmware/`・`software/` 旧 MR32 / Core-D 系を各 `archive/` へ退避 | `chore: archive legacy hardware, firmware, and software assets` |
| **M3** | 玄関口 SSOT 刷新（`CORE-U v3` ＆ 日英 `README`） | 内容刷新 | `hardware/CORE-U/v3/README.md` 新設、ルート `README.md`・`docs/ja/README.md` を新コンセプト＆実機ベースへ全面更新 | `docs: realign root READMEs and add CORE-U v3 hub` |
| **M4** | 領域ガイド・ロードマップ・トーン規約刷新 | 内容刷新 | `hardware/LINEUP.md`・`hardware/README.md`・`firmware/README.md`・`memo/ADX_TONE_AND_MANNER.md` 更新 | `docs: update hardware lineup, directory READMEs, and tone guidelines` |
| **M5** | `arle.cc` (`site/`) 同期 ＆ 最終総合監査・クローズ | 公開同期＆完了 | `site/` 5 `.mdx` 更新、Astro ビルド検証、全リンク監査、計画書アーカイブ | `docs(site): align arle.cc portal with new ADX tagline and CORE-U v3` |

---

## 3. 各マイルストーン詳細手順 ＆ 完了条件（Exit Criteria）

> [!IMPORTANT]
> **全マイルストーン共通停止ルール**: 各マイルストーンの Exit Criteria または検証コマンドが 1 項目でも失敗した場合は、無理に修正・続行せず**その場で作業を停止してユーザーへ報告する**こと（§1 原則 4）。

### M0：プリフライト ＆ 細部方針の確定（実行前ゲート）

- **狙い**: 作業開始前に「手戻りしやすい 3 つの小決定」と「外部保護資産の基準状態」を確定する。
- **確認する 3 点（M3〜M4 開始前までに確定すれば M1〜M2 は先行可能）**:
  1. **`CORE-U v3` UX 資料（`USER_GUIDE.md` / `DEVELOPER_REFERENCE.md`）の配置**
     - 案 A：`hardware/SANDBOX/ADX/CORE-U_v3/8_UX/` に置いたまま `hardware/CORE-U/v3/README.md` からリンクする（最小移動）
     - 案 B：`hardware/CORE-U/v3/` 配下へコピー／昇格して公式正本にする
  2. **`hardware/LINEUP.md` の Wave 1 構成**
     - 案 A：確定済みの `CORE-U v3` ＋ `Prototype CARD` の 2 枚を Wave 1 とし、`5V Drive I/O CARD` は「次の有力候補（G0 凍結待ち）」として一段分ける
     - 案 B：`5V Drive I/O CARD` を Wave 1 の 3 枚目として明記する
  3. **日本語ページ（`docs/ja/README.md` / `site/` 日本語版）でのタグライン表記**
     - 案 A：英語 **`Build, Mount, and Run Your Board Anywhere.`** をそのまま見出しにし、直下に自然な日本語補足文を添える
     - 案 B：日本語定型訳も決定して併記する
- **事前チェック**:
  - `git status` がクリーンであること
  - 外部保護対象（特に `docs/blog/images/` 配下のファイル数）を記録すること
- **Exit Criteria**:
  - [ ] 作業ツリーがクリーンである
  - [ ] 保護パスの基準リストを確認済みである

---

### M1：構造再編 A — 重複 SSOT 廃止 ＆ `docs/` 浄化・境界宣言

- **狙い**: 外部パーマリンク起点である `docs/` から社内メモを排除し、重複する玄関口ファイルを廃止して「どこが SSOT か」を 1 秒で分かる状態にする。
- **実施タスク**:
  1. `git mv Project_Snapshot.md memo/archive/Project_Snapshot_legacy_202610.md`
  2. `git rm docs/en/README.md`（英語玄関口をルート `README.md` へ一本化）
  3. `git mv docs/memo memo/archive/docs_memo_legacy`
  4. `mkdir -p memo/strategy memo/archive/docs_project_legacy` のうえ：
     - `git mv "docs/project/product_four quadrants.md" memo/strategy/product_four_quadrants.md`（現役思想として保全・スペース除去）
     - `git mv docs/project/launch_concept.md memo/archive/docs_project_legacy/launch_concept.md`
     - 空になった `docs/project/` を削除
  5. `git mv memo/architecture memo/archive/architecture_legacy`
  6. `git mv memo/merketing memo/marketing`
  7. **`docs/README.md` を新設**：
     - `docs/` が「外部パーマリンク・公開インターフェース起点」であることを宣言
     - `spec/`・`en/`・`ja/`・`datasheet/`・`images/` ＝ **`[SSOT]`**
     - `blog/` ＝ **`[Media / CDN 保護：非データシート]`**
     - `index.html`・`flasher/` ＝ **`[Web / PWA 公開枠（GitHub Pages）]`**
     - ルール：「社内メモ・計画書を `docs/` に置かない」「保護パスを移動・削除しない」を明記
- **検証コマンド**:
  - 外部保護パス 7 点の存在確認（`docs/spec/`, `docs/en/8858_formfactor.md`, `docs/blog/images/`, `docs/index.html`, `docs/flasher/` 等）
  - `ls docs/` に `memo`・`project` が存在しないこと、`docs/en/README.md` とルート `Project_Snapshot.md` が存在しないこと
- **Exit Criteria**:
  - [ ] 外部保護パスすべてが無傷で存在する
  - [ ] `docs/README.md` に 3 区分境界ルールが明記されている
  - [ ] M1 単体でクリーンにコミットされている

---

### M2：構造再編 B — `hardware/`・`firmware/`・`software/` の現役／旧世代分離

- **狙い**: 製品実装ディレクトリから旧世代（`OLD/`, `MR32`, `Core-D`, `optiboot_x`, `Break Probe`）を各ドメインの `archive/` へ退避し、現役資産だけが視界に入る構造にする。
- **実施タスク**:
  1. **Hardware**:
     - `git mv hardware/OLD hardware/archive/OLD`（二重アーカイブを一本化）
     - `git mv hardware/Formfactor/memo.md memo/archive/formfactor_memo_legacy.md`（空の `hardware/Formfactor/` を削除）
  2. **Firmware**:
     - `mkdir -p firmware/archive/sandbox_mr32_legacy`
     - `git mv firmware/bootloader firmware/archive/bootloader`
     - `git mv firmware/sample firmware/archive/sample`
     - `git mv firmware/tests firmware/archive/tests`（`ADX_Core-D` 等）
     - `firmware/sandbox/` 内の旧 MR32 / WU 資産（`MR32_RD_PLAN.md`, `M_firmware`, `M_milestones`, `README.md`, `WU`, `records`, `tools`）を `firmware/archive/sandbox_mr32_legacy/` へ `git mv`
     - **現役維持**：`firmware/sandbox/CORE-U_MCP/` および `firmware/VERSO-2/` は一切移動しない
  3. **Software**:
     - `mkdir -p software/archive`
     - `git mv software/sandbox software/archive/sandbox_legacy`
     - **現役維持**：`software/tools/` および `software/VERSO-2-android/` は一切移動しない
- **検証コマンド**:
  - `make -C firmware/sandbox/CORE-U_MCP/v2 test`（既存 MCP / Field Bridge テストが引き続き PASS することを確認）
  - `ls hardware/ firmware/ firmware/sandbox/ software/` で現役資産のみが並ぶことを確認
- **Exit Criteria**:
  - [ ] `hardware/OLD/` が消え、`hardware/archive/` に一本化されている
  - [ ] `firmware/sandbox/` に現行主力 `CORE-U_MCP/` のみが残っている
  - [ ] `make -C firmware/sandbox/CORE-U_MCP/v2 test` が PASS する
  - [ ] M2 単体でクリーンにコミットされている

---

### M3：玄関口 SSOT 刷新 — `CORE-U v3` ハブ新設 ＆ 日英 `README.md` 全面更新

- **狙い**: 初めてリポジトリを訪れた人・AI が最初に読む玄関口 3 点を、新コンセプトと `CORE-U v3` 実機ベースへ完全同期する。
- **実施タスク**:
  1. **`hardware/CORE-U/v3/README.md` 新設**：
     - 概要（ATtiny1616 / 3.3V 10MHz / `CH342K` 物理 2ch 分離 / `TPS259470` eFuse / `VBUS/IBUS` 計測 / 想定 \$27・原価 \$6.8）
     - 実機検証サマリー（Exp 01〜07 PASS・Gate 1 実効抵抗 `0.070 Ω`・600B オシロ・ゼロタッチ自己修復 `7.47 s`）
     - 関連ドキュメント一覧（`price.md`, `manufacturing/`, `hands_on_review/experiment_log.md`, UX 資料［M0 決定に従う］, `firmware/sandbox/CORE-U_MCP/`）
  2. **ルート `README.md`（英語 SSOT 玄関口）刷新**：
     - タイトル下に **`Build, Mount, and Run Your Board Anywhere.`** と **`Open Board. Open Enclosure. Open Control.`** を配置
     - Quick Navigation の死リンク（`rev6`）を `hardware/CORE-U/v3/README.md` へ更新し、`Open Control (CORE-U × MCP)` および `Repository Map (docs/README.md)` を追加
     - ADX（規格）と `CORE-U v3`（最初の実装）と MCP（Open Control の実証）を明確に切り分けて記述
  3. **`docs/ja/README.md`（日本語玄関口）刷新**：
     - ルート `README.md` と 100% 同期（M0 決定に従い日本語タグライン表記を適用）
     - `docs/en/README.md` への旧リンクがないことを確認（英語切替は `../../README.md` のみ）
- **検証コマンド**:
  - `README.md`・`docs/ja/README.md`・`hardware/CORE-U/v3/README.md` 内の全相対リンクの実在を Python ワンライナー等で機械検証
  - `grep -n "rev6\|The Working Arduino\|はたらくArduino" README.md docs/ja/README.md` が 0 件であること
- **Exit Criteria**:
  - [ ] 新設 `hardware/CORE-U/v3/README.md` が機能している
  - [ ] 日英 README の相対リンク切れが 0 件である
  - [ ] M3 単体でクリーンにコミットされている

---

### M4：領域ガイド・ロードマップ・トーン規約刷新

- **狙い**: 各開発領域（ハード・ファーム・トーン規約）の案内を、M2 の構造再編と M3 の新コンセプトへ完全に整合させる。
- **実施タスク**:
  1. **`hardware/LINEUP.md` 更新**：
     - `CORE-U v3` を「5pcs 受領・Bring-Up / MCP v2 検証 PASS 済」へ更新
     - `Andon CARD` を Wave 1 から §4（見送り・アーカイブログ）へ移動し、リンクを `CARD/archive/Andon/` へ修正
     - `5V Drive I/O CARD` を M0 決定（Wave 1 枠 or 次期有力候補枠）に従って追記
     - 存在しない `pbp/README.md` への死リンクを解消
  2. **`hardware/README.md` 更新**：
     - Core 表の先頭を `ADX CORE-U v3`（実機検証済）へ更新、`rev0〜rev6` は `CORE-U/archive/` 参照へ整理
     - CARD 表に `Prototype CARD`（正パス）・`5V Drive I/O CARD`・`Reference CARD` を正確に反映
     - `OLD/` → `archive/OLD/` 統合および `pbp/` 死リンクを解消
  3. **`firmware/README.md` 更新**：
     - M2 後のディレクトリ構造（`sandbox/CORE-U_MCP/`, `VERSO-2/`, `archive/`）へ刷新
     - Open Control の実例として `CORE-U_MCP`（`v1` 600B オシロ / `v2` 自己修復 / `Field Bridge`）を明快に案内
  4. **`memo/ADX_TONE_AND_MANNER.md` 更新**：
     - 正式名称を `ADX (Advanced Devices eXtended)` に統一
     - 新タグライン・3 つの Open・`M₂ ≥ M₁` 原則を反映し、旧 `docs/memo/` 表記を修正
- **検証コマンド**:
  - Tier 2 全 4 ファイル内の相対リンク実在チェック（死リンク 0 件）
- **Exit Criteria**:
  - [ ] Tier 2 全 4 ファイルにリンク切れ・旧世代矛盾がない
  - [ ] M4 単体でクリーンにコミットされている

---

### M5：公開サイト `arle.cc`（`site/`）同期 ＆ 最終総合監査・クローズ

- **狙い**: 外部公開ポータル `arle.cc` のテキストを新コンセプトと実機進捗へ同期し、全体の品質監査を通して計画をクローズする。
- **実施タスク**:
  1. `site/src/content/docs/index.mdx` および `site/src/content/docs/ja/index.mdx` 更新：
     - Hero へ **`Build, Mount, and Run Your Board Anywhere.`** と **`Open Board. Open Enclosure. Open Control.`** を反映
     - 4 カードを「Open Board（`CORE-U v3` 実機到達）」「Open Enclosure（`8858`）」「Open Control（CLI / MCP / Field Bridge）」「Open Standards & SSOT（`ADX-BUS v5.0`）」へ再構成
  2. `site/src/content/docs/adx/index.mdx` および `site/src/content/docs/ja/adx/index.mdx` 更新：
     - 3 つの Open 構造へ刷新、`CORE-U v3` 実機 Bring-Up 完了・`Prototype CARD` 現行化
  3. `site/src/content/docs/adx/standards.mdx` 更新：
     - `mcu_mapping/attiny1616` の表記を `Active (CORE-U v3)` へ更新
  4. **ビルド検証**：`npm --prefix site run build` を実行し、エラー・リンク警告ゼロを確認
  5. **最終総合監査（全 DoD チェック）**：
     - 外部保護パス（`docs/spec/`, `docs/en/`, `docs/blog/images/`, `docs/index.html`, `docs/flasher/`）が M0 基準と 100% 一致していること
     - アクティブ玄関口・ガイド群（M1〜M5 対象全ファイル）の相対リンク切れが 0 件であること
     - `M₂ ≥ M₁`（誇張なし）・責務境界（ADX 規格 vs CORE-U 特性 vs MCP 実証）が保たれていること
  6. **クローズ**：両計画書（`PLAN-ADX-DOC-001`, `PLAN-ADX-DOC-002`）のステータスを「完了」へ更新し、`memo/PLAN/archive/` へ移管してコミット
- **Exit Criteria**:
  - [ ] `npm --prefix site run build` がエラーゼロで通過する
  - [ ] 外部保護パス監査・リンク監査が ALL PASS である
  - [ ] 計画書 2 本が `memo/PLAN/archive/` へ移管され、リポジトリがクリーンである

---

## 4. 進捗トラッキングボード

| Milestone | 状態 | 完了日 | コミット SHA | 備考 |
| :-: | :---: | :---: | :---: | :--- |
| **M0** | **完了** | 2026-12-17 | *(未コミット)* | 保護パス基準値 (`docs/blog/images/` = 26)・細部 4 点確定 |
| **M1** | **完了** | 2026-12-17 | *(未コミット)* | 重複 SSOT 廃止・`docs/` 浄化・`docs/README.md` 新設 PASS |
| **M2** | **完了** | 2026-12-17 | *(未コミット)* | HW / FW / SW 旧世代アーカイブ分離・`CORE-U_MCP v2 test` PASS |
| **M3** | **完了** | 2026-12-17 | *(未コミット)* | `CORE-U v3` UX 資料昇格＆ハブ新設・日英 `README.md` 刷新 PASS |
| **M4** | **完了** | 2026-12-17 | *(未コミット)* | `LINEUP.md`・`hardware/README.md`・`firmware/README.md`・トーン規約刷新 PASS |
| **M5** | **完了** | 2026-12-17 | *(未コミット)* | `site/` 5 `.mdx` 同期・Astro ビルド (7 pages) ＆ 最終総合監査 ALL PASS |
