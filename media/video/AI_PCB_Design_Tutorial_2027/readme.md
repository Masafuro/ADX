# AI PCB Design Tutorial 2027

Google Antigravity IDE × EasyEDA Pro（MCP 連携）で進める PCB 設計チュートリアルシリーズの **動画制作ワークスペース** です。

- **公開リポジトリ**: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- **プロジェクトサイト**: https://arle.cc
- **デザイン準拠**: [ARLE_VISUAL_TONE_AND_MANNER.md](../../../memo/guidelines/ARLE_VISUAL_TONE_AND_MANNER.md)

---

## ドキュメント（3 本柱 ＋ 実行ランブック）

| ファイル | 役割 |
| :--- | :--- |
| [show_bible.md](./show_bible.md) | **番組バイブル** — コンセプト・フォーマットの鉄則・トーン・視覚言語・アンチパターン・公開基準（「何を作るか」） |
| [script_template.md](./script_template.md) | **台本作りの型** — `DEV` 1 声独白 × `THINK → POST → WORK → RESULT → ARTIFACT`（`Lora` 斜体／等幅・3 色ヘッダー） |
| [production_manual.md](./production_manual.md) | **制作マニュアル** — 標準ワークフロー・チャンク統一仕様・Python 環境分離・OmniVoice 自動音量 QA（「どう作るか」） |
| [EPISODE_RUNBOOK.md](./EPISODE_RUNBOOK.md) | **実行ランブック** — `No.2` 以降をそのままコピペして作るための手順・コマンド集・チェックリスト（「今すぐ回す手順」） |
| [playlist.md](./playlist.md) | **YouTube 再生リスト設計** — 番組全体の EN/JA 再生リストタイトル・概要欄・シリーズ統一タイトルの型 |

---

## ディレクトリ構成

| パス | 内容 |
| :--- | :--- |
| [AT16-UNO/](./AT16-UNO/video_plan.md) | **本編シリーズ（進行中）** — `No.1`（G0 構想・`sample_v6` 完成）以降の本編制作・収録ログ |
| [555_LED/](./555_LED/readme.md) | **パイロット回（完了）** — ノーカット 26 分設計 × 7 つの現場メモ（`v12` 最終公開版・Gist 公開済み） |
| `assets/splash/common/` | **全回共通チャンク生成スクリプト＆完成 MP4**（`00_splash_open`, `01_series_title`, `07_splash_close`, `build_episode_cards.py`, `assemble_episode.py`） |
| `assets/fonts/lora/` | `THINK` / `TAKEAWAY` 見出し用 Google Fonts `Lora`（Variable Italic / SIL OFL） |
| `assets/splash/` | パイロット（`555_LED`）時代の旧スプラッシュ画像（アーカイブ） |
| `assets/characters/` | 別企画用アーカイブ（`MINA` / `HANK` 立ち絵。※本シリーズの標準フォーマットでは不使用） |
| `_private/`（`.gitignore` 除外） | 承認済みスポンサー素材・専用リンク・結合済みサンプル MP4・投稿パック（絶対にコミットしない） |

---

## セキュリティメモ
- 音声参照プロファイル（`media/voice/*.omnicast-voice.zip` / `ref_audio.wav`）は、公開リポジトリに絶対にコミットしないこと。
- スポンサー契約情報・専用トラッキングリンク・クーポン条件・書き出し済みサンプル動画は必ず `_private/` 配下（`.gitignore` の `**/_private/` で除外）に閉じ込めること。
- 公開 Gist に載せるプロンプト＆応答原本は、ローカル絶対パス・クライアント名・セッション ID・未承認／非公開スポンサー表記を除去し `grep` チェックを通してから公開すること。
