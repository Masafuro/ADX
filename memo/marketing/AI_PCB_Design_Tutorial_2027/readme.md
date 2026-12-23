# AI PCB Design Tutorial 2027

Google Antigravity IDE × EasyEDA Pro（MCP 連携）で進める PCB 設計チュートリアルシリーズの **動画制作ワークスペース** です。

- **公開リポジトリ**: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- **プロジェクトサイト**: https://arle.cc
- **デザイン準拠**: [ARLE_VISUAL_TONE_AND_MANNER.md](../../ARLE_VISUAL_TONE_AND_MANNER.md)

---

## ドキュメント（3 本柱）

| ファイル | 役割 |
| :--- | :--- |
| [show_bible.md](./show_bible.md) | **番組バイブル** — コンセプト・フォーマットの鉄則・トーン・アンチパターン・公開基準（「何を作るか」） |
| [script_template.md](./script_template.md) | **台本作りの型** — `DEV` 1 声独白 × `THINK → POST → WORK → RESULT → ARTIFACT`（`FROM: DEV/GEMINI` 原文抜粋） |
| [production_manual.md](./production_manual.md) | **制作マニュアル** — 標準 9 ステップ・OmniVoice 自動音量 QA・セキュリティ・チェックリスト（「どう作るか」） |

---

## ディレクトリ構成

| パス | 内容 |
| :--- | :--- |
| [555_LED/](./555_LED/readme.md) | **パイロット回（完了）** — ノーカット 26 分設計 × 7 つの現場メモ（`v12` 最終公開版・Gist 公開済み） |
| `assets/splash/` | 全エピソード共通の `ARLE.cc` オープニング／クロージングスプラッシュ画像 |
| `assets/characters/` | 別企画用アーカイブ（`MINA` / `HANK` 立ち絵。※本シリーズの標準フォーマットでは不使用） |

---

## セキュリティメモ
- 音声参照プロファイル（`memo/Omnivoice/*.omnicast-voice.zip` / `ref_audio.wav`）は、公開リポジトリに絶対にコミットしないこと。
- 公開 Gist に載せるプロンプト＆応答原本は、ローカル絶対パス・クライアント名・未承認スポンサー表記を除去し `grep` チェックを通してから公開すること。
