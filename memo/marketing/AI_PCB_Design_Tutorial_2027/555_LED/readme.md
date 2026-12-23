# 555_LED（パイロット回・完了）

AI（Google Antigravity IDE + EasyEDA Pro Desktop via MCP）だけで EasyEDA UI を直接開かずに `NE555_LED_Blinker` 基板を設計した、**ノーカット実験パイロット回**です。  
本回の試行錯誤（`v1 → v12`）から、シリーズ全体の [show_bible.md](../show_bible.md) と [production_manual.md](../production_manual.md) を確立しました。

- **収録**: 2026-12-22 08:11–08:39 JST（設計約 26 分 / OBS ノーカット約 28 分）
- **基板**: `NE555_LED_Blinker`（スルーホール 9 部品・40 × 25 mm 2 層・ビア 0・strict ERC 0/0・strict DRC 0/0/0）
- **Public Gist（全プロンプト＆応答原本）**: https://gist.github.com/Masafuro/57bd3bdc8f121280ea738b23f9e343b1
- **英語タイトル（確定）**: `AI Designed a 555 PCB in 26 Minutes — 7 Field Notes (Uncut)`
- **日本語タイトル（確定）**: `AI で 555 基板を 26 分で設計したノーカット記録 — 現場の 7 つの観察メモ`

---

## 最終成果物（`video/build_v12_final/`）

| ファイル | 内容 |
| :--- | :--- |
| [555_LED_v12_final_en.mp4](./video/build_v12_final/555_LED_v12_final_en.mp4) | 最終公開版（`1920×1080` / `30 fps` / `4:07.9` / 冒頭 Gist 案内入り・スポンサー表記なし・`+faststart`） |
| [subtitles_v12_en.srt](./video/build_v12_final/subtitles_v12_en.srt) | 英語字幕（20 cues） |
| [subtitles_v12_ja.srt](./video/build_v12_final/subtitles_v12_ja.srt) | 日本語字幕（20 cues） |
| [youtube_upload_pack_v12.md](./video/build_v12_final/youtube_upload_pack_v12.md) | 日英タイトル・概要欄・同期チャプター |
| [prompt_transcript_en.md](./video/build_v12_final/prompt_transcript_en.md) | Public Gist 投稿用の原本控え（ローカルパス置換済み） |

---

## ディレクトリ構成

| パス | 内容 |
| :--- | :--- |
| [shoot_log.md](./shoot_log.md) | 撮影中のタイムライン・やりとり記録 |
| `preview/` | EasyEDA Pro / Gerber / 3D プレビュー画像 5 枚 |
| `video/2026-12-22 08-11-46.mkv` / `.mp4` | 元 OBS ノーカット録画マスター（`.mp4` は無劣化リマックス） |
| [video/2026-12-22 08-11-46_review.md](./video/2026-12-22%2008-11-46_review.md) | 全文ログ＋開発者本人の `#### 解説`（一次ソース） |
| `video/build_v12_final/` | **最終納品パッケージ**（上記） |
| `video/build_v9/`・`build_v10_uncut/`・`build_v11_final/` | `v12` 再現・無劣化差し替え用のアクティブ依存資産 |
| `_archive/` | 初期メモ（`direction.md`, `memo.md`） |
| `video/_archive/` | `v1 → v10` の旧試作ビルド・スクリプト・台本履歴 |
