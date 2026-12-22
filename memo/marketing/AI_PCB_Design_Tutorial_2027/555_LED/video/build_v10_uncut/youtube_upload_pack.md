# YouTube アップロード準備メモ（555_LED v10 パイロット）

- **動画ファイル**: `555_LED_v10_uncut_en.mp4`（`1920×1080` / `30 fps` / `4:06` / 12 MB）
- **英語字幕 SRT**: `subtitles_v10_en.srt`（YouTube Studio の字幕メニューからアップロード）
- **日本語字幕 SRT**: `subtitles_v10_ja.srt`（同上・元の `#### 解説` 表現を反映した自然な日本語訳）
- **おすすめ公開設定**: 最初は **限定公開（Unlisted）** でスマホ実機チェック → 問題なければ公開（本番の JLCPCB サンプル枠表記・PR 設定も確認）

---

## タイトル案（英語ベース・YouTube）

1. **AI Designed a 555 PCB in 26 Minutes — 7 Field Notes from the Uncut Session** *(おすすめ)*
2. **No EasyEDA UI: 7 Honest Lessons from Designing a PCB with Gemini (Uncut)**
3. **AI PCB Design Field Notes: Why "Speed" Is Actually the Hardest Part (555 LED Test)**

*(日本語サブタイトル／多言語設定用)*:
- **AI で 555 基板を 26 分で設計したノーカット記録 — 現場で得た 7 つの観察メモ**

---

## 概要欄ドラフト（Description）

```text
Can an AI design a complete, fabrication-ready PCB without opening the EasyEDA UI?
In this uncut 26-minute session (Google Antigravity IDE + EasyEDA Pro Desktop via MCP), I designed a simple 555 timer LED blinker PCB — and wrote down 7 honest field notes about how working with frontier AI actually feels in hardware engineering.

No jump cuts: fast-forward shows the entire continuous recording (00:00 → 27:42), pausing only for verbatim excerpts, preview images, and field notes.

Full verbatim prompt logs & tutorial repo:
https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027

Project site:
https://arle.cc

Chapters:
00:00 Opening & experiment setup
00:21 Note 01 — Start loose (over-specifying early creates contradictions)
00:44 Note 02 — AI's real "speed" skips shared context
01:24 Detour — Forgot to start the EasyEDA bridge
01:38 Note 03 — Give principles, not personal taste
02:04 Note 04 — Explicitly confirm what is right
02:30 9-minute PCB run & 2D preview
02:42 Note 05 — AI hardware work is a hyper-speed waterfall
03:04 Exported files & self-checks
03:21 Note 06 — Self-fixed warnings are a warning sign
03:37 Sample sponsor slot note (JLCPCB test placeholder)
03:48 Note 07 — The speed is undeniable. Now the craft is ours.

Note: This is a pilot / test video for the upcoming AI PCB Design Tutorial 2027 series. The JLCPCB card at 03:37 is a sample placeholder testing sponsor slot placement.
Narration generated with OmniVoice.
```

---

## サムネイル案
- 背景: `../preview/pcb_3d_top.png`（または `NOTE 07` のダーク銘板デザイン）
- テキスト（短く 2 行）: **`26 MIN · NO UI`** / **`7 FIELD NOTES`**（`#FFFFFF` × `#F2E700`）

---

## 字幕アップロード時の小メモ
- 動画本体の下部 `#12151C` バーには**英語テキストがすでに焼き込まれている**ため：
  - **英語視聴者**: そのまま CC OFF で視聴しても完全に読める（英語 SRT を入れておくと **検索インデックス＆自動翻訳の元テキスト** として効く！）。
  - **日本語視聴者**: YouTube で **日本語 CC を ON** にすると、元の `#### 解説` ベースの日本語字幕が表示される。
  - *※ 次回 `AT16 UNO` 本番では、YouTube 向けに「下部バーを空にしたクリーン版」を書き出すと CC と焼き込み英語が重ならずさらに綺麗！*
