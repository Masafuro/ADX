# ADX Podcast / Audio Contents Workspace

`docs/` 配下の技術ドキュメント・ブログ（Hackaday.io DevLog）とは完全に独立した、音声ファースト（Podcast / YouTube）コンテンツ制作区画です。

## 位置づけ・運用方針（2026-12-31 再定義）

* **役割**: マーケティング目的の更新ノルマ・再生数 KPI は持たない。`memo/99_Cafe/` や `memo/99_BAR/` の雑談・本音から、圧が溜まったときだけ不定期で制作・放流する **安全弁（ガス抜き装置）** として運用し、製品設計・規格（`ADX` / `VERSO` / `docs/`）に自己表現が混入するのを防ぐ。
* **推進力との分離**: 外向きの発見・成長・単一コンテンツの多言語化（英語音声＋多言語字幕）は **YouTube（`@arle_dot_cc`）** に集中する。
* **Spotify**: 既存15本および番組は削除せず存続する。気が向いた回だけ同じパイプラインで放流し、数字は追わない。

## 番組情報（Show Metadata）

* **Show Name**: `Off the Breadboard`
* **Voice**: AI-generated narration via OmniVoice
* **Description**（600文字制限対応・実文字数 542文字）:

```text
Everything works on a breadboard. Then you put it inside a box—and things start breaking.
Off the Breadboard shares 3-to-5-minute hardware stories inspired by the open-source ADX project—unpacking browser limits, harsh enclosures, and BOM compromises behind electronics built to leave the workbench.
Note: Narration is AI-generated via OmniVoice. Episodes are dramatized fiction based on dev logs and may include simplified details, inaccuracies, or retired specs. Not a datasheet—see verified specs on GitHub: https://github.com/Masafuro/ADX
```

## ディレクトリ構成

```text
podcast/
├── README.md                 # 本ドキュメント（区画案内）
├── scripts/
│   └── build_episode_audio.py  # Stage 4: episodes/*.md → OmniVoice + QA → MP3 ビルド
└── contents/
    ├── show_bible.md         # 【採用版: v5】制作パイプライン設計書（Stage 1〜4）
    ├── memo/                 # ネタ出し・着想メモ（0001_... など）
    ├── drafts/               # Stage 1: v1対話によるネタ出し・反論・比喩抽出ドラフト
    ├── episodes/             # Stage 2: v4形式（"I"-to-"You" @DEV:）の本番台本
    ├── description/          # Stage 3: 各エピソードのタイトル・概要欄メタデータ
    ├── mp3/                  # Stage 4: 生成済み MP3 出力先（.gitignore で除外）
    └── archive/              # 検討過程のアーカイブ（v1〜v4）
        ├── v1/               # 2人掛け合い型（DEV vs ECHO）
        ├── v2/               # ECHO独白型
        ├── v3/               # DEV独白＋ECHO引用型
        └── v4/               # 直接語り型（単体運用版）
```

## 現行ワークフロー（v5採用）
1. **Stage 1 (`drafts/`)**: 開発トピックを `DEV vs ECHO` の対話で揉み、禁忌フック・反論・耳でわかる比喩・数値オチを抽出する。
2. **Stage 2 (`episodes/`)**: 5つの変換ルールに沿って `ECHO` を聴き手（`"You"`）へ溶かし込み、`@DEV:` の演説的モノローグ台本へ仕上げる。
3. **Stage 3 (`description/`)**: Spotify / Podcast SEO を意識したタイトル・短縮概要欄（600文字以内）・拡張概要欄・必須注記を整える。
4. **Stage 4 (`mp3/`)**: `podcast/scripts/build_episode_audio.py` で OmniVoice 音声合成＋自動 QA＋固定ゲイン正規化を行い、MP3（48 kHz / stereo / 192 kbps）を `podcast/contents/mp3/` に出力する（`.gitignore` の `*.mp3` で Git 除外）。

### 音声生成コマンド（Stage 4）
```bash
/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/.venv/bin/python \
  podcast/scripts/build_episode_audio.py \
  podcast/contents/episodes/epXX_<slug>.md
```
