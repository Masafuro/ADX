# 555_LED 動画 v2 設計・台本（DEV × Gemini/ECHO 対話ループ型）

- **作成日**: 2026-12-22
- **狙い**: v1 の反省点（「右のチャットが読めない」「最初から結果カードが出て過程が分からない」）を解消し、**AI 開発の「因果とテンポ」が音なしでも 1 秒で伝わるフォーマット** を確立する。
- **断り書き（冒頭＋ヘッダ常時小さく表示）**: *Prompts & replies are summarized — full verbatim logs are in the repo.*
- **音声構成**: OmniVoice 直接呼び出し（2 役）
  - **`DEV`**（`DEV.omnicast-voice.zip` / `lang="English"`）: 人間ディレクター（依頼・判断・リアクション）
  - **`ECHO`**（`ECHO.omnicast-voice.zip` / `lang="English"` 上書き指定※）: Gemini 役（着手応答・エラー・完了報告）
    - *※ `ECHO` の `profile.json` は `lang: "Japanese"` のため、英語動画では `lang="English"`（または必要に応じて `Auto` 比較）を指定してクローン生成する。*

---

## 1. 基本ループ構造（1 工程 ＝ 6 ビート）

1. **`DEV` コメント**（こうしたい／頼む）
2. **`ECHO`（Gemini）着手応答**（了解、やります — 短くスパッと）
3. **間（作業中）**（1.5〜2.4 秒：プログレス演出 ＋ 実録画 OBS 早送り ＋ 経過時計カウント）
4. **`ECHO`（Gemini）完成応答**（できたよ！＋ポイントや自己修正）
5. **アクション（成果物）**（回路図・PCB・3D・出力一覧を中央ステージにドーン！）
6. **`DEV` リアクション**（確認・ツッコミ・次の指示へ接続）

---

## 2. 画面レイアウト（スマホでも一目で分かる 3 層）

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ ■ ARLE.cc  [STEP]    08:16 → 08:22 (6m)      [Summarized · Logs in repo]│
├──────────────────────────────────────────────────┬──────────────────────┤
│                                                  │  [REAL OBS CAPTURE]  │
│        中央ステージ（大きく・1画面1テーマ）       │    早送り証拠小窓    │
│   ・作業中：プログレス＋「何を作っているか」      │  （PiP / タイムラプス）│
│   ・成果物：schematic / pcb / 3D / files / PR    ├──────────────────────┤
│                                                  │  経過・ステータス枠  │
├──────────────────────────────────────────────────┴──────────────────────┤
│  ▌DEV     "Build the schematic and run ERC."             (#F2E700 黄)   │
│  ▌GEMINI  "Fixed duplicate label. Strict ERC passed."    (#4DC4FF 空色) │
└─────────────────────────────────────────────────────────────────────────┘
```

- 色は [ARLE_VISUAL_TONE_AND_MANNER.md](../../../../ARLE_VISUAL_TONE_AND_MANNER.md) 準拠（`#111318` 漆黒 / `#F2E700` JIS 黄 ＝ `DEV` / `#4DC4FF` CUD 空色 ＝ `Gemini` / `#00B06B` 緑 ＝ `PASS`）。
- 下部トーク欄は **話している側の 1 行がハイライト表示** され、そのまま字幕代わりにも機能する（＝長文の二重表示にならない！）。

---

## 3. シーン台本（全 5 ループ＋導入・締め）

### S0｜ARLE.cc Opening Splash（2.8 s・無言）
- `splash_open.png`（`ARLE.cc` + `AI PCB DESIGN TUTORIAL 2027`）

### S1｜Hook & ルール説明（DEV のみ）
- **中央**: `pcb_3d_top.png` 大きく ＋ バッジ `NO EASYEDA UI`
- **`DEV`**: *"Can Gemini design a 555 LED blinker PCB without me opening EasyEDA? I'll summarize our exchange here — full prompt logs are in the repo."*
- （訳：EasyEDA を開かずに 555 LED 基板を設計できるか試す。やり取りは要約して見せる。原文はリポジトリにある。）

### L1｜PLAN（`08:12 → 08:13`, 1m）
1. **`DEV`**: *"First, propose a simple plan before building anything."*
2. **`ECHO`（着手）**: *"Got it. Putting together a minimal plan."*
3. **間（作業中 `1.5s`）**: `WORKING... Proposing specs` ＋ OBS `00:01:15–00:01:35` 早送り
4. **`ECHO`（完成）**: *"Through-hole NE555P, five-volt header, one hertz blink, 40 by 25 millimeters."*
5. **成果物**: スペックカード表示（`NE555P / 5V J1 / ~0.99 Hz / 40×25 mm`）
6. **`DEV`（反応）**: *"Math checks out. Let's build the schematic."*

### L2｜BRIDGE ERROR（`08:15`, ハプニング枠）
1. **`ECHO`（異常）**: *"Hold on — I can't reach the EasyEDA bridge."*
   - **中央**: 赤枠 `ECONNREFUSED :3030`
2. **`DEV`（対応）**: *"Oops, forgot to launch it. Running now — please retry."*
3. **`ECHO`（着手）**: *"Connected. Building the schematic now."*

### L3｜SCHEMATIC & ERC（`08:16 → 08:22`, 6m）
1. **間（作業中 `2.2s`）**: `WORKING... Placing parts & wiring (6m)` ＋ OBS `00:04:30–00:11:30` 早送り
2. **`ECHO`（完成）**: *"Done with official LCSC parts. I caught a duplicate net label, fixed it, and strict ERC passed."*
3. **成果物**: `schematic.png` が中央ステージに大きく表示 ＋ `ERC: 0 / 0 PASS`
4. **`DEV`（反応）**: *"Nice catch. Now build the two-layer PCB — and export preview images so I never open the UI."*

### L4｜PCB & BLIND REVIEW（`08:24 → 08:33`, 9m）
1. **`ECHO`（着手）**: *"On it. Routing the board, ground pour, and preview renders."*
2. **間（作業中 `2.5s`）**: `WORKING... Routing PCB & rendering 5 previews (9m)` ＋ OBS `00:12:35–00:22:15` 早送り
3. **`ECHO`（完成）**: *"Zero vias, strict DRC passed. I also rotated C1 for polarity and fixed a double-mirrored bottom logo."*
4. **成果物**: `pcb_top.png` → `pcb_bottom.png` → `pcb_3d_top.png` / `pcb_3d_bottom.png`（順次切替）＋ 修正チェックバッジ
5. **`DEV`（反応）**: *"Everything reads clearly — genuinely clean, all without opening EasyEDA."*

### L5｜EXPORT & JLCPCB SAMPLE（`08:35 → 08:37`, 2m）
1. **`DEV`**: *"Export the full manufacturing package."*
2. **`ECHO`（着手）**: *"Exporting Gerber, BOM, CPL, PDF, and 3D STEP."*
3. **間（作業中 `1.6s`）**: `WORKING... Packaging & verifying files (2m)` ＋ OBS `00:25:48–00:26:40` 早送り
4. **`ECHO`（完成）**: *"All verified — including a 9.4 megabyte 3D STEP file."*
5. **成果物**: 出力ファイル一覧 ＋ **`[SAMPLE SPONSOR SLOT] JLCPCB  ·  #PR`** バナー
6. **`DEV`（反応）**: *"Ready for fabrication on JLCPCB. Note: this is a sample sponsor slot for our upcoming series."*

### S8｜Outro（DEV）
- **中央**: `26 min` / `UI Opened: 0` / `ERC & DRC: 0/0` ＋ `pcb_3d_top.png`
- **`DEV`**: *"Twenty-six minutes from prompt to verified manufacturing files. Full verbatim logs are in the repo. Next time, a real microcontroller board."*

### S9｜ARLE.cc Closing Splash（3.5 s・無言）
- `splash_close.png`（`ARLE.cc` + `THE WORKING ARDUINO` + `https://arle.cc`）

---

## 4. v1 → v2 で劇的に変わる点
- **音なしでも伝わる**: 1 吹き出し 1 行・最大 12 語前後の要約対話。
- **「今なにをしてるか」が迷子にならない**: `依頼 → 着手 → 間(作業中) → 完了 → 成果物 → 反応` のリズム固定。
- **声のコントラスト**: `DEV`（人間）と `ECHO`（Gemini）の 2 役で、耳だけでも対話構造が分かる。
- **証拠の担保**: 右上の実録画 PiP と経過時計で「本当に 26 分で作った」ことが一目で伝わる。
- **自然なリポジトリ導線**: 原文ログ（`shoot_log.md`）をそのまま GitHub で公開。
