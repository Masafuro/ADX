# Show Bible & Production Pipeline (v5: 2-Stage Dialectical-to-Direct Pipeline)
## Show Name: Off the Breadboard

> **番組メタ情報（Show Name / Description / OmniVoice・フィクション注記）**: [podcast/README.md](../README.md) を参照。  
> 各エピソードは開発ログに基づく脚色・簡略化（フィクション）および旧仕様の採用を許容するため、実際の最新仕様との乖離を気にしてドラマ性を削がないこと（概要欄の注記とGitHub誘導でカバーする）。

**v5** は、表現形式（フォーマット）の刷新ではなく、**「面白さと論理性・ストーリー構成を安定して量産するための制作パイプライン」**の定義です。

v1〜v4の検証で判明した以下の2つの事実を統合します：
1. **発想・ドラマ作りの最強エンジンは `v1`（DEV vs ECHO 掛け合い）である**
   * 最初から一人語り（v4）を書こうとすると、単なる「変更点の技術説明（Changelog）」になりがちで、どこが狂気なのか・どの比喩が刺さるのかを見落としやすい。
   * 一度 `DEV` と `ECHO` に殴り合いをさせることで、**①禁忌フック、②正論ツッコミ、③耳でわかる比喩、④数学的逆転オチ** が自動的に抽出される。
2. **英語圏での最終アウトプットの最強フォーマットは `v4`（`"I"`-to-`"You"` 直接語り）である**
   * `v1` のキャラクター劇をそのまま出さず、ECHOの役割を **「聴き手（`"You"`）」** へ溶かし込むことで、日本の照れ隠し感・AI寸劇感をゼロにし、英語ネイティブなテック講演／Podcastへと昇華させる。

---

## 1. v5 制作パイプライン（Stage 1 → Stage 2 → Stage 3 → Stage 4）

```text
  [ Git Commit / 開発メモ / memo/ の着想メモ ]
                    │
                    ▼
┌──────────────────────────────────────────────────────────┐
│  Stage 1: Adversarial Dialectic（v1 対話エンジン）       │
│  ・DEV と ECHO を戦わせて「物語の骨格」を強制抽出する     │
│  ・出力先: drafts/epXX_stage1_<slug>.md（内部用）        │
└──────────────────────────────────────────────────────────┘
                    │
         【 5つの変換ルール（Conversion Rules） 】
                    │
                    ▼
┌──────────────────────────────────────────────────────────┐
│  Stage 2: Direct "I"-to-"You" Address（v4 演説台本）     │
│  ・ECHOを消去し、ツッコミと比喩を聴き手との対話へ統合     │
│  ・出力先: episodes/epXX_<slug>.md（TTS・収録用本番台本）│
└──────────────────────────────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────────┐
│  Stage 3: Publishing Metadata（公開用タイトル・概要欄）  │
│  ・Podcast（600字以内）/ YouTube 向けのタイトル・概要を作成 │
│  ・出力先: description/epXX_<slug>.md                    │
└──────────────────────────────────────────────────────────┘
                    │
                    ▼
┌──────────────────────────────────────────────────────────┐
│  Stage 4: OmniVoice Audio Build（MP3生成・自動QA）       │
│  ・build_episode_audio.py で合成・QA・固定ゲイン正規化    │
│  ・出力先: mp3/epXX_<slug>.mp3（.gitignore で除外）      │
└──────────────────────────────────────────────────────────┘
```

---

## 2. Stage 1（v1エンジン）で必ず抽出する4要素

Stage 1 では、完成台本としてそのまま使うことを気にせず、思い切り大げさに `DEV` と `ECHO` を衝突させます。

1. **The Taboo（DEVの禁忌）**: 一見すると「正気か？」「燃えるぞ？」と言いたくなる設計判断。
2. **The Sarcastic Attacks（ECHOの猛攻）**: データシート・規格・安全基準の観点からの容赦ない反論（2〜3個）。
3. **The Metaphor Bite（比喩翻訳）**: ECHOが叫ぶ、低レイヤ用語の鮮烈な日常比喩（例：*miniature lightning bolt*, *medieval torture device*, *bomb shelter and riot shield*）。
4. **The Math Payoff（反論不能な数字）**: 現場の現実（不良率14%、48週納期、16KBフラッシュ）と、安全マージンの実測値（3.8ns、10mA以下、1.2秒遅延）。

---

## 3. Stage 1 → Stage 2 変換の5大ルール（Conversion Matrix）

Stage 1 の対話（`@DEV` / `@ECHO`）を、Stage 2 の一人称演説（`@DEV` のみ）へ変換する機械的ルールです。

| # | Stage 1（v1 対話素材） | Stage 2（v4 直接語り）への変換ルール |
| :---: | :--- | :--- |
| **1** | `ECHO: "Session opened / Commit pulled..."`<br>（AIの起動・状況確認） | **全カット**。DEVの「1文目の自白」からいきなり始め、直後に聴き手へ振る（*"Sounds crazy, right?"*）。 |
| **2** | `ECHO` の正論・反論・怒り | **聴き手（`"You"`）の疑問** として受け止める（*"If you've read the datasheet, you're probably screaming right now..."*）。 |
| **3** | `ECHO` の現場ログ照会<br>（*"Analyzing logs... 14% failure..."*） | **聴き手を現場に立たせる描写** に変える（*"Picture yourself on the factory floor..."* / *"Here is what actually happened..."*）。 |
| **4** | `ECHO` の「比喩翻訳ツッコミ」<br>（*"So you armed every MCU with a bomb shelter?!"*） | **`DEV` 本人のまとめセリフ** としてそのまま残す（*"Think about what that means: instead of a gentle bus, I gave every chip a bomb shelter..."*）。**←これが面白さの核になる** |
| **5** | `ECHO` の「悔しい承認」<br>（*"I hate that your math checks out."*） | **普遍的な設計哲学の結び** へ昇華させる（*"It's brute force. It's ugly on paper. But brute force that works is called engineering."*）。 |

---

## 4. ディレクトリ運用と各フォルダの使い方

```text
podcast/
├── scripts/
│   └── build_episode_audio.py  # Stage 4: episodes/*.md → OmniVoice MP3 生成
└── contents/
    ├── show_bible.md     # 本ドキュメント（番組設計・制作フレームワーク）
    ├── memo/             # 雑記・ネタ帳（例: 0001_箱に入れるとはどういうことか？）
    ├── drafts/           # Stage 1: DEV vs ECHO 対話ドラフト（ネタ出し・論点抽出用）
    ├── episodes/         # Stage 2: v4形式の本番台本（@DEV: + # （日本語対訳））
    ├── description/      # Stage 3: 各話の公開タイトル・概要欄メタデータ
    ├── mp3/              # Stage 4: 生成済み MP3（.gitignore 対象）
    └── archive/          # 旧バージョンの検討アーカイブ（v1〜v4）
```

### 各フォルダの役割・命名・運用ルール

1. **`drafts/`（Stage 1：対話ドラフト置き場）**
   * **役割**: いきなり一人語りを書いて説明調になるのを防ぐため、まず `DEV` と `ECHO` を衝突させて「フック・反論・比喩・オチ」を掘り出す作業場。**外部公開はしない。**
   * **命名例**: `epXX_stage1_<slug>.md`（例：`ep01_stage1_enclosure.md`）
   * **書き方の自由度**: 完成尺を気にせず、`@DEV:` と `@ECHO:` の掛け合いで大げさにぶつけ合ってよい。対話の末尾に「Stage 2へ引き継ぐ核（4要素）」をメモしておくと変換がブレない。

2. **`episodes/`（Stage 2：収録・TTS用 本番台本置き場）**
   * **役割**: `drafts/` の対話素材を「5つの変換ルール」で `@DEV:` 単独の `"I"`-to-`"You"` 演説台本へ変換した**完成スクリプト**を置く場所。OmniVoice 等の TTS や本人収録のソースになる。
   * **命名例**: `epXX_<slug>.md`（例：`ep01_putting_it_in_a_box.md`）
   * **記述ルール**:
     * 話者タグは `@DEV:` のみ（1〜3文単位で区切る）。
     * 直下行に `# （日本語対訳）` を置き、`# [PAUSE 0.5s]` / `# [VISUAL: ...]` 等の演出メモも `#` コメント行として記載する。
     * 目安尺は **3〜5分**（直近実績 `ep11`〜`ep15`: **英語 758〜773語 ≒ 約 5 分**。キレ重視で **450〜780語程度**）。
     * **トーン原則（ネガティブ・弱気にしない）**: 失敗・迷い・勘違いを扱う回でも反省会や愚痴で終わらせず、**(1) 先に笑い飛ばす → (2) 現実（実機・カート・データシート）との対話として描く → (3) 持ち帰れる1行の設計原則・発見で前向きに締める**。
     * **製品名の表記ルール（OmniVoice 読み上げ対策）**: `@DEV:` の英語読み上げ行では、ADX 製品名に**必ず `ADX` を付け、ハイフン無し・半角スペース区切り**で記述する（例：`CORE-U` → `ADX CORE U`、`CORE-A` → `ADX CORE A`）。これは OmniVoice の音声合成でハイフン結合や単独略称が不自然に読まれるのを防ぐための台本専用処置とする（`description/` 等のテキスト概要欄や技術ドキュメント本体の正式表記とは独立）。

3. **`description/`（Stage 3：公開タイトル・概要欄置き場）**
   * **役割**: `episodes/` の台本と 1対1 で対応する、Podcast / YouTube 公開時の**タイトル案と概要文（Show Notes）**を管理する場所。
   * **命名例**: `epXX_<slug>.md`（対応する `episodes/` と同じファイル名で揃える）
   * **必ず含める内容**:
     * **Title**: メイン案（Spotify / Podcast SEO 最適化版）＋ 必要ならサブ案
     * **Target SEO Keywords**: その回で検索流入を狙う主要英語キーワード（3〜5語）
     * **Description（Podcast短縮版）**: **600文字以内**（CRLF換算でも600字未満に収める）。タイトルの主要SEOキーワードを冒頭1〜2文にも自然に織り込む。
     * **Description（YouTube拡張版）**: 箇条書きや余白を使った長文版（任意）
     * **必須注記（すべての版に含める）**:
       1. **OmniVoice による AI 生成音声**であることの開示
       2. 開発ログに基づく**フィクション（脚色・不正確な点・旧仕様を含み得る）**であり、データシートではないこと
       3. 検証済みの最新仕様リンク（`https://github.com/Masafuro/ADX`）

4. **`mp3/`（Stage 4：OmniVoice 生成 MP3 置き場）**
   * **役割**: `episodes/epXX_<slug>.md` から `podcast/scripts/build_episode_audio.py` で生成した配信用 MP3 の出力先。
   * **Git 管理方針**: ルート `.gitignore` の `*.mp3` / `*.wav` により自動除外する（台本とスクリプトのみ Git 管理）。
   * **実行コマンド**（`OmniCast/.venv/bin/python` 使用）:
     ```bash
     /home/ubuntu/AgentWorkspace/Dev/github/OmniCast/.venv/bin/python \
       podcast/scripts/build_episode_audio.py \
       podcast/contents/episodes/epXX_<slug>.md
     ```
   * **音声仕様 & 必須 QA ルール**:
     * **入力**: `@DEV:` 行と `# [PAUSE X.Xs]` コメントを自動抽出（デフォルト声データ: `memo/Omnivoice/DEV.omnicast-voice.zip`、サーバー: `http://192.168.68.5:8000`）。
     * **出力形式**: `48000 Hz` / `stereo` / `MP3 192 kbps`（`title` / `artist` / `album` の ID3 タグ自動付与）。
     * **生成時 QA**: `raw.wav` の音量（`mean >= -30.0 dB`, `max >= -14.0 dB`）と発話速度（`0.03〜0.14 s/文字`）を検査し、NG 時は最大 3 回リトライする。
     * **音量正規化**: 短尺クリップが `-17 dB` 落ちる罠を避けるため、**単パス `loudnorm` は禁止**。実測 `mean_volume` に基づく固定ゲイン正規化（target `-19.5 dB`）＋ `alimiter=limit=-1.5dB:attack=5:release=50:level=disabled` を使い、最終ゲート（`mean: -23.5〜-16.0 dB` / `max: -8.0〜-0.5 dB`）を通過させる。
     * **中間ファイル**: デフォルトは一時ディレクトリ内で処理し、出力先 `podcast/contents/mp3/` には最終 `.mp3` のみを置く（再試行・調査時のみ `--work-dir` を指定）。

### タイトル設計ルール（Spotify / Podcast SEO 最適化）

Spotify をはじめとする Podcast プラットフォームでは、概要欄以上に**エピソードタイトルに含まれる語句が検索（SEO）および関連レコメンドと強く結びつく**ため、タイトルは以下のルールで設計します。

1. **「クリックしたくなるフック」＋「検索される具体SEOキーワード」を必ず両立させる**
   * 抽象的・詩的な表現（例：*The War of One Millimeter*、*The Art of Subtraction*）だけで完結させず、潜在リスナーが実際に検索する**具体的な技術・ハードウェア名詞を必ず 1〜3 語**含める。
   * **狙うキーワード例**: `PCB Design`, `PCB Layout`, `DFM`, `Hardware Design`, `Microcontroller` / `MCU Board`, `3D Printing` / `3D-Printed Enclosure`, `Embedded`, `Arduino`, `Raspberry Pi Pico`, `USB-C`, `SMD`, `RS-485`, `Web MIDI` 等。
2. **独自固有名詞をタイトルの主役にしない**
   * `ADX`, `CORE-U`, `8854`, `LN-485` のようなプロジェクト固有の型番・規格名は、まだ検索ボリュームがないためタイトル枠を消費させない（固有名詞は原則として概要欄へ逃がす）。
3. **基本構文と文字数バランス（スパム化を避けつつ前半重視）**
   * **推奨フォーマット**:
     * `Ep. XX: <Hook with Main Keyword>`
     * `Ep. XX: <Curiosity Hook> (<Concrete SEO Keywords>)`
   * Spotify のスマホ一覧で見切れにくい**前半 50〜65 文字**に「刺さるフック＋最重要キーワード」を配置し、全体は**およそ 60〜90 文字以内**に収める。キーワードの機械的な羅列は避け、人間が自然に読んで興味を引かれる英語にする。
4. **タイトルと概要欄冒頭のキーワード整合**
   * タイトルに採用した主要 SEO キーワードは、Podcast 短縮版 Description の**最初の 1〜2 文**にも自然な文脈で反復させる。

### 台本フォーマット（Stage 2 `episodes/`）
`v4` と完全同一の `@DEV:` ＋ `# （日本語対訳）` 形式を使用します。

```python
import re

def parse_v5_episode(script_text: str):
    """Extract @DEV blocks and their Japanese translation comments."""
    pattern = r'^@DEV:\s*(.+?)\r?\n#\s*（(.+?)）'
    matches = re.findall(pattern, script_text, re.MULTILINE)
    return [{"speaker": "DEV", "en": m[0].strip(), "ja": m[1].strip()} for m in matches]

def to_tts_lines(script_text: str):
    """Return clean English lines for TTS or teleprompter."""
    return [
        line.lstrip()[len("@DEV:"):].strip()
        for line in script_text.splitlines()
        if line.lstrip().startswith("@DEV:")
    ]
```
