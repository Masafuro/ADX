# AT16-UNO — 動画設計書（Video Plan）

- **作成日**: 2026-12-23
- **ステータス**: 設計確定・`G0` 着手待ち
- **参照ドキュメント**:
  - [PLAN/development_chart.md](./PLAN/development_chart.md)（ANDON 開発 `G0〜G9`・Light CARD 版フロー＆収録マップ）
  - [board_concept.md](./board_concept.md)（ハードウェア企画コンセプト・方向性）
  - [video_concept.md](./video_concept.md)（番組の前提・立ち位置・核心メッセージ）
  - [show_bible.md](../show_bible.md)（番組バイブル・フォーマットの鉄則）
  - [production_manual.md](../production_manual.md)（標準 9 ステップ・OmniVoice 音声 QA 規定）
  - **ANDON 開発チートシート（Public Gist・EN / JA）**: https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be（ローカル原本: [EN](../ANDON_PCB_CHEATSHEET_EN.md) / [JA](../ANDON_PCB_CHEATSHEET_JA.md)）

> **公開衛生ルール**: 本ファイルは Git 管理対象のため、先方メール原文・専用リンク・クーポン条件等の個別契約情報は `_private/` 側で管理する。**JLCPCB スポンサーシップ自体は認可済み**（`01_credit` 枠および発注パートをマニフェスト経由で合成する）。

---

## 1. シリーズ構成（2 話完結）

`AT16-UNO` は **「ANDON 開発 `G0〜G9`（設計〜発注準備）」** と **「`G10`（到着後の実物答え合わせ）」** の 2 話に分ける。

| 話数 | 対応 Gate | 仮タイトル軸 | 到達ゴール |
| :--- | :---: | :--- | :--- |
| **EP01** | **`G0〜G9`** | **AI と「仕様の揺らぎ」を収束させて、自分だけの UNO 互換機を設計・発注する** | 構想 → 回路図 → 配置 → 配線 → 銅箔ロック → シルク＆3D → ガーバー出力 → 発注画面 |
| **EP02** | **`G10`** | **届いた基板の答え合わせ：シルク線画・発色・実装・動作確認** | 外観検品 → 実装・通電 → 書き込みテスト → 次作（`ADX`）への橋渡し |

---

## 2. 撮影・編集アーキテクチャ（チャンク＋ANDON Gate 連動）

- **背骨を統一する**: 独自フローを作らず、[PLAN/development_chart.md](./PLAN/development_chart.md) の **`ANDON G0〜G9`（Light CARD 版）** をそのまま **開発ゲート＝収録チャンク／Take＝EasyEDA Pro の見せ場** として使う。
- **1 チャンク＝1 フォルダ自己完結**（`chunk.mp4` / 相対時刻 `en.srt` / `ja.srt` / `meta.json`）。
- **統一エンコード規格**: `1920×1080` / `30 fps` / `H.264 (yuv420p, time_base 1/15360)` / `AAC 48 kHz stereo 192k` / `+faststart`。
- **言語方針**: 英語音声メイン（`DEV` フィールドノート調）＋ 日本語同期 SRT 字幕・多言語概要欄。
- **撮影開始プロトコル**: 撮影側 Antigravity の `G0` 冒頭で上記 Public Gist（`ANDON_PCB_CHEATSHEET_EN.md`）を貼り、視聴者もそのまま同じ手順で再現できる状態から始める。
- **ツール間往復の局所化**: Antigravity と EasyEDA Pro の行き来は **`G2`（原本レビュー）・`G4`（仮置⇄`Lock`）・`G5`（小バッチ配線）** の 3 箇所だけに閉じる。

---

## 3. 制作順の鉄則（`02_intro` は最後に組む）

試作検証（スライド版 `chunk.mp4`／`555_LED` 流用 B-roll 版 `chunk_v2.mp4`）の結果、**`02_intro` は本編（`G0〜G9`）完成後に本物の `AT16-UNO` 映像から B-roll を抽出して最後に組む**。

1. **温存資産（作成済み）**:
   - [00_splash_open](../assets/splash/common/00_splash_open/chunk.mp4)（黒 `#12151C × #F2E700`・`2.80s`）
   - [07_splash_close](../assets/splash/common/07_splash_close/chunk.mp4)（黒 `#12151C × #F2E700`・`3.40s`）
   - [uno_silhouette_question.png](./assets/uno_silhouette_question.png) / 透過 PNG / SVG
   - `02_intro` 用 **`DEV` 音声**（`ep01/chunks/02_intro/audio/mix_02_intro.wav`・`71.56s`）＆ 相対 SRT（`en.srt` / `ja.srt`）
2. **本丸（先に進める・撮る）**: `G0 → G9` の各 Gate 画面・Take を確保
   - B-roll 保険として **`G2` 回路図 / `G4` 配置 / `G5` 配線 / `G6` DRC `0/0/0` / `G8` シルク線画＆3D 回転** を各 3〜10 秒ずつ静かに押さえる
3. **仕上げ（最後に組む）**: 本物の `AT16-UNO` ハイライト B-roll ＋ 温存 `DEV` 音声 ＋ `UNO ?` ＋ 最小限テロップ（2〜4 語）で `02_intro` を本組み → 全チャンクを `-c copy` 連結

---

## 4. EP01 チャンク構成（`G0〜G9`）

| # | チャンク ID | 対応 Gate | 区分 / 主ツール | 尺目安 | 見どころ・ねらい | 状態 |
| :---: | :--- | :---: | :--- | :---: | :--- | :---: |
| `00` | `splash_open` | — | 共通資産（黒） | `2.80s` | `ARLE.cc` オープニング（シリーズ汎用） | ✅ 作成済 |
| `01` | `sponsor_credit` | — | JLCPCB 認可済み／`_private/` 差替枠（`01_credit_v2_en.mp4`） | `7.36s` | 提供クレジット枠（白背景・`ECHO` 英語 2 文・マニフェスト合成） | ✅ 作成済 |
| `02` | `intro_gist` | — | EP 固有（最後に B-roll 本組み） | `~71.6s` | `video_concept.md` の前提＋ **抜粋＆Public Gist 案内** | 🟡 音声済・映像後日 |
| `03` | `g0_g1_design` | `G0–G1` | Antigravity | 本編 | 仕様の揺らぎ整理・意思決定・部品棚・頁分割・記名規約・`Reducer Pad`（`easyeda-reducer-pad`）導入契約 | ⬜ 未収録 |
| `04` | `g2_schematic` | `G2` | Antigravity → **EasyEDA Pro** | 本編 | **EasyEDA 見せ場①**：PBP 回路図作成・原本レビュー | ⬜ 未収録 |
| `05` | `g3_rules_bom` | `G3` | Antigravity | 短め | 配線幅・クリアランス・Tier・BOM 凍結（`Reducer Pad` / `One Net, One Rule` 検証・要点カード） | ⬜ 未収録 |
| `06` | `g4_preplace` | `G4` | Antigravity ⇄ **EasyEDA Pro** | 本編 | **EasyEDA 見せ場②**：外形・M3 穴・LED 位置 仮置⇄`Lock` | ⬜ 未収録 |
| `07` | `g5_route` | `G5` | Antigravity ⇄ **EasyEDA Pro** | 本編 | **EasyEDA 見せ場③**：小バッチ協働配線 | ⬜ 未収録 |
| `08` | `g6_g7_copper` | `G6–G7` | Antigravity → **EasyEDA Pro** | 短め | 透視 GND・Total DRC `0`・Top ベタ・銅箔ハッシュロック | ⬜ 未収録 |
| `09` | `g8_ux_silk` | `G8` | **EasyEDA Pro**（＋AI） | 本編 | **EasyEDA 見せ場④**：シルク線画＋LED・ピン表記・**3D 回転** | ⬜ 未収録 |
| `10` | `g9_order_flow` | `G9` | **EasyEDA Pro → ブラウザ** | `33s+` | ガーバー出力 → 発注サイト（ゆっくり人間スピード操作） | ⬜ 未収録 |
| `11` | `closing` | — | 白紙カード（`DEV` 1 声） | `15–25s` | `G0〜G9` の振り返り総括 ＋ EP02（`G10`）予告 | ⬜ 未制作 |
| `12` | `splash_close` | — | 共通資産（黒） | `3.40s` | `ARLE.cc` クロージング（シリーズ汎用） | ✅ 作成済 |

> **※ 運用上の柔軟性**: `03〜09` は必ずしも別動画ファイルで小分けにする必要はなく、収録は自然な区切りでまとめつつ、編集・チャプター上で `G0〜G9` の節目を明示する。  
> **※ `01` と `02` の順番**: マニフェストの並び順だけで `00 → 01 → 02` / `00 → 02 → 01` を即切替可能。

---

## 5. EP02 チャンク構成案（`G10`：到着〜動作確認編）

| # | チャンク ID | 対応 Gate | 画面 / 方式 | 内容 |
| :---: | :--- | :---: | :--- | :--- |
| `00` | `splash_open` | — | 共通資産（黒 `2.80s`） | `ARLE.cc` オープニング |
| `01` | `sponsor_credit` | — | 任意／差替枠 | 必要に応じて新バージョンへ差し替え |
| `02` | `intro_recap` | — | 白紙カード＋EP01 B-roll | EP01 の要点振り返り（仕様・色・線画・揺らぎ）＋ 原本 Gist 案内 |
| `03` | `g10_inspect` | `G10` | 実写俯瞰 | 届いた基板の仕上がり・発色・シルク線画の精細さ・M3 ネジ穴の収まり |
| `04` | `g10_bringup` | `G10` | 実写俯瞰 | 実装・組み立て・通電・Lチカ／スケッチ書き込み動作確認 |
| `05` | `closing` | — | 白紙カード | 設計時の仮説と実物の答え合わせ総括 ＋ 次シリーズ（`ADX`）への橋渡し |
| `06` | `splash_close` | — | 共通資産（黒 `3.40s`） | `ARLE.cc` クロージング |

---

## 6. 収録環境ルール（`555_LED` の反省反映）

- **ワークスペースパス衛生**: クライアント名や個人名を含まないクリーンなパス（例：`AT16-UNO`）で開く。
- **時計表示**: 左下はテロップ・字幕と被るため、**右上 / 上辺**（または画面外＋`shoot_log.md` 管理）。
- **UI スケール**: Antigravity / EasyEDA Pro とも **125% 前後** で文字が読める状態に揃える。
- **OBS 録画仕様**: `1920×1080` / **`30 fps`** / `mkv`（強制終了耐性）。
- **通知 OFF**: OS 通知・チャットポップアップを切る。
- **理論の扱い**: `ANDON` 開発の講義は冒頭で長々とせず、「こう区切るとレビューしやすくてやり直しが減る」という実利ベースで見せる。

---

## 7. `G0` 着手前に詰める未決事項（チェックリスト）

- [ ] **固定する前提 vs `G0` で揺らして決める項目**（電源・GPIO 電圧・D13 LED 位置など）
- [ ] **シルク線画のモチーフとレジスト色**（事前決定するか、`G0` / `G8` で決めるか）
- [ ] **実装方式（生基板のみ vs PCBA/SMT 込み）** — `G9` の発注フロー・製造コスト・`G10` 実装工程に直結
- [ ] **「注文確定画面」を EP01 に含めるか／EP02 冒頭へ回すか**
- [ ] **下部バー（焼き込み字幕）と YouTube CC の重なり対策**（クリーン版マスター併用の要否）
- [ ] **EP01 Public Gist の構成確認**（`shoot_log.md` 原本 → サニタイズ → `grep` チェック）

---

## 8. 公開前チェック（EP 共通・`show_bible.md` 準拠）

- [ ] `02_intro` で「画面は抜粋、全文は概要欄の Public Gist」を案内している
- [ ] Public Gist にローカル絶対パス・クライアント名・未承認スポンサー表記・音声参照パスが **0 件**
- [ ] 英語（メイン）／日本語（多言語設定）それぞれのタイトル・概要欄・同期 SRT・チャプター時刻を完備
- [ ] チャンク連結後の音声 QA（`mean -23.5..-16.0 dB` / `max -8.0..-0.5 dB`）および繋ぎ目目視確認
- [ ] 限定公開（Unlisted）でスマホ実機の見た目・字幕重なりを確認してから本公開
