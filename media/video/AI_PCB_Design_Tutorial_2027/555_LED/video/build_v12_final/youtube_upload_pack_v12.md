# YouTube アップロード準備メモ（555_LED v12 最終公開版）

- **動画ファイル**: `555_LED_v12_final_en.mp4`（`1920×1080` / `30 fps` / **`4:07.9`** / 冒頭 Gist 案内カード入り・スポンサー枠なし・`+faststart` 対応）
- **英語字幕 SRT**: `subtitles_v12_en.srt`（YouTube Studio の字幕からアップロード・20 キュー）
- **日本語字幕 SRT**: `subtitles_v12_ja.srt`（元の `#### 解説` 表現ベースの自然な日本語字幕・20 キュー）
- **プロンプト＆応答原本（Public Gist）**: https://gist.github.com/Masafuro/57bd3bdc8f121280ea738b23f9e343b1 （ローカル控え: `prompt_transcript_en.md`）
- **おすすめ公開設定**: まず **限定公開（Unlisted）** でスマホ実機の見た目・字幕位置を確認してから公開

---

## 確定タイトル（日英）

- **英語（メイン）**: `AI Designed a 555 PCB in 26 Minutes — 7 Field Notes (Uncut)`
- **日本語（多言語設定用）**: `AI で 555 基板を 26 分で設計したノーカット記録 — 現場の 7 つの観察メモ`

---

## 概要欄（英語・メイン）

```text
Can an AI design a complete, fabrication-ready PCB without opening the EasyEDA UI?
In this uncut 26-minute session (Google Antigravity IDE + EasyEDA Pro Desktop via MCP), I designed a simple 555 timer LED blinker PCB — and wrote down 7 honest field notes about how working with frontier AI actually feels in hardware engineering.

No jump cuts: fast-forward shows the entire continuous recording (00:00 → 27:42), pausing only for verbatim excerpts, preview images, and field notes.

Full verbatim prompt & response transcript (Gist):
https://gist.github.com/Masafuro/57bd3bdc8f121280ea738b23f9e343b1

Tutorial repository:
https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027

Project site:
https://arle.cc

Chapters:
00:00 Opening & experiment setup
00:21 Full verbatim transcript on GitHub Gist
00:31 Note 01 — Start loose (over-specifying early creates contradictions)
00:53 Note 02 — AI's real "speed" skips shared context
01:34 Detour — Forgot to start the EasyEDA bridge
01:47 Note 03 — Give principles, not personal taste
02:14 Note 04 — Explicitly confirm what is right
02:39 9-minute PCB run & 2D preview
02:52 Note 05 — AI hardware work is a hyper-speed waterfall
03:14 Exported files & self-checks
03:31 Note 06 — Self-fixed warnings are a warning sign
03:50 Note 07 — The speed is undeniable. Now the craft is ours.

Note: This is a pilot video for the AI PCB Design Tutorial 2027 series. No sponsorship or paid promotion is included in this video.
Narration generated with OmniVoice.
```

---

## 概要欄（日本語・多言語設定用）

```text
EasyEDA の画面を一度も開かずに、AI だけで製造可能な基板を最後まで設計できるのか？
Google Antigravity IDE と EasyEDA Pro Desktop（MCP 連携）を使い、シンプルな 555 タイマー LED 点滅基板を約 26 分で設計したノーカット記録です。作業の裏側で感じた「フロンティア AI とハードウェア設計をするときのリアルな感覚」を、7 つの観察メモ（Field Notes）としてまとめました。

ジャンプカットなし：早送りで 00:00 → 27:42 の全録画をそのまま流し、プロンプト・応答の抜粋、プレビュー画像、解説メモの箇所でのみ一時停止する構成です。

プロンプト＆応答の完全な原本（Gist / 英語）:
https://gist.github.com/Masafuro/57bd3bdc8f121280ea738b23f9e343b1

チュートリアルリポジトリ:
https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027

プロジェクトサイト:
https://arle.cc

チャプター:
00:00 オープニングと実験の前提
00:21 プロンプト・応答全文は GitHub Gist に公開
00:31 Note 01 — 最初は仕様を細かく決めすぎない（途中で矛盾しやすい）
00:53 Note 02 — AI の「速さ」の正体は、前提理解の省略
01:34 寄り道 — EasyEDA ブリッジの起動忘れ
01:47 Note 03 — AI への指示は「趣味」ではなく「指針」にする
02:14 Note 04 — 正しかったことは明示的に言葉で伝える
02:39 9 分間の PCB 設計と 2D プレビュー
02:52 Note 05 — AI ハードウェア開発は超高速なウォーターフォール
03:14 製造ファイル一式の書き出しと自己修正
03:31 Note 06 — 警告を自動修正してくれたのは、良いサインでもあり危険信号
03:50 Note 07 — あり得ない速さ。あとは使いこなす腕前次第。

※ 本動画は「AI PCB Design Tutorial 2027」シリーズのパイロット版です。スポンサーや有料プロモーションは含まれていません。
※ 音声ナレーションは OmniVoice で生成しています。
```

---

## サムネイル案
- 背景: `../preview/pcb_3d_top.png`（または `NOTE 07` のダーク銘板デザイン）
- テキスト（短く 1 行でタイトルと補完）: **`NO EASYEDA UI`**（`#FFFFFF` × `#F2E700`）
