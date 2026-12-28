# AI PCB Design Tutorial 2027 — エピソード制作ランブック（`No.2` 以降コピペ用）

- **基準バージョン**: `AT16-UNO No.1`（`sample_v6`）確定標準
- **関連**:
  - 思想・基準: [show_bible.md](./show_bible.md)
  - 台本の型: [script_template.md](./script_template.md)
  - 音声 QA・仕様詳細: [production_manual.md](./production_manual.md)

---

## 0. 再利用できる共通資産（毎回作り直さないもの）

| チャンク | パス（`memo/marketing/AI_PCB_Design_Tutorial_2027/` 起点） | 備考 |
| :--- | :--- | :--- |
| Opening | `assets/splash/common/00_splash_open/chunk.mp4` | `2.80s`・共通 |
| Series Title & Prerequisites | `assets/splash/common/01_series_title/chunk.mp4` | `14.97s`・Antigravity / EasyEDA Pro Desktop / MCP は Gemini へ |
| Closing | `assets/splash/common/07_splash_close/chunk.mp4` | `3.40s`・共通 |
| `THINK` フォント | `assets/fonts/lora/Lora-Italic.ttf` | Google Fonts `Lora`（SIL OFL・`Weight=600` 使用） |
| 承認済みスポンサー枠 | `_private/sponsor_slots/...`（Git 除外） | 案件承認がある場合のみ挿入 |

---

## 1. 各回のディレクトリ構成

```text
AT16-UNO/show/<NN_slug>/
├── <OBS録画>.mkv                   # ノーカット原本（Git 除外）
├── show.md                         # 収録中の (THINK) / (POST/EN) / (RETURN) ログ
├── script_v1.md                    # DEV 1声台本（[[NEED_THINK]] = 0 件を確認）
├── transcript_en_sanitized.md      # Public Gist 用・サニタイズ済み英語原本
├── title_epXX/                     # 2枚目：各回タイトルカード（chunk.mp4, en/ja.srt）
├── next_epYY/                      # 次回予告カード（chunk.mp4, en/ja.srt）
└── build_v1/                       # 本編チャンク構築（audio/, frames/, cards/, segments/）
```

> 結合済み完成 MP4・サムネイル・YouTube 投稿パックは **`_private/samples/<ep_slug>/`**（`.gitignore` の `**/_private/` で除外）へ出力する。

---

## 2. 制作コマンド（そのままコピペして置換）

### Step A｜Python 環境の使い分け（重要）
- **TTS 合成（OmniVoice / `gradio_client`）**: `/home/ubuntu/AgentWorkspace/Dev/github/OmniCast/.venv/bin/python`
- **カード・本編描画（`numpy` / `PIL`）**: システム `python3`

### Step B｜台本作成（`script_template.md` 準拠）
- `THINK` / `TAKEAWAY`（**GREEN `#009E60`**）: `Lora SemiBold Italic` ＋ 薄い巨大な `“` ＋ 正体 `DejaVuSans` サブ行
- `POST`（**YELLOW `#F2E700`**）: `FROM: DEV` 等幅原文抜粋＋黄マーカー
- `RESULT`（**BLUE `#1E7EFF`**）: `FROM: GEMINI` 等幅原文抜粋＋淡青マーカー
- **`[[NEED_THINK]]` ルール**: `(THINK)` が薄い箇所は AI が勝手に埋めず必ずユーザーへ記入確認する。
- **回次ルール**: 画面・タイトル・SRT は **`No.2` / `No.3`**、TTS 入力テキストは **`"Number two"` / `"Number three"`**。

### Step C｜`title_epXX` と `next_epYY` を生成
1. `DEV` 音声を OmniCast `.venv` で合成（参照音声は一時 scratch ディレクトリへ展開し、**単パス `loudnorm` は使わず** `raw` QA → 固定ゲイン `-19.5 dB` + `alimiter=-1.5dB` → 最終ゲート `-23.5..-16.0 dB` / `-8.0..-0.5 dB`）。
2. システム `python3` で 2 枚を出力（`--series ""` でシンプル版 2 枚目になる）：

```bash
COMMON="/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/marketing/AI_PCB_Design_Tutorial_2027/assets/splash/common"
EP="/home/ubuntu/AgentWorkspace/Dev/github/ADX/memo/marketing/AI_PCB_Design_Tutorial_2027/AT16-UNO/show/<NN_slug>"

# 各回タイトルカード（2枚目）
python3 "$COMMON/build_episode_cards.py" \
  --kind title --series "" \
  --ep-num "No.2" --ep-title "<Episode Title>" \
  --foot "AT16-UNO  ·  <GATE / SUBTITLE>" \
  --voice-wav "$EP/title_ep02/audio/voice.wav" \
  --en-sub "No.2: <Episode Title>." \
  --ja-sub "No.2 <日本語タイトル>。" \
  --duration 3.6 --out-dir "$EP/title_ep02"

# 次回予告カード
python3 "$COMMON/build_episode_cards.py" \
  --kind next \
  --ep-num "No.3" --ep-title "<Next Title>" \
  --foot "<SUBTITLE>" \
  --voice-wav "$EP/next_ep03/audio/voice.wav" \
  --en-sub "Next episode. No.3: <Next Title>." \
  --ja-sub "次回、No.3 <次回日本語タイトル>。" \
  --out-dir "$EP/next_ep03"
```

### Step D｜本編ビルド（`AT16-UNO/show/00_intro/build_v2/build_00_intro_v2.py` をベースにコピー）
1. `--tts-only` を OmniCast `.venv/bin/python` で実行 → 全行 `[OK]` 確認
2. `--rerender-only` をシステム `python3` で実行 → `preview_*.png` を目視確認（文字切れ・個人情報ぼかし確認）

### Step E｜原本ログのサニタイズ＆ Public Gist 公開
```bash
# 機密・ローカルパス・セッション ID 漏れチェック（0 件であること）
grep -iEn '/home/|ubuntu|furukawa|client|from=|coupon|\$123|_private|@|<session_id>' \
  "$EP/transcript_en_sanitized.md" || echo "CLEAN"

# Public Gist 作成
gh gist create --public \
  --desc "AI PCB Design Tutorial 2027 — No.2 Session Transcript (AT16-UNO)" \
  "$EP/transcript_en_sanitized.md"
```

### Step F｜7 チャンク無劣化 `-c copy` 結合（`assemble_episode.py`）
`_private/samples/<ep_slug>/episode_manifest.json` を作成して実行する：

```json
{
  "out_dir": ".",
  "output_name": "AT16-UNO_EP02_en",
  "parts": [
    {
      "label_en": "Opening",
      "label_ja": "オープニング",
      "mp4": "../../../assets/splash/common/00_splash_open/chunk.mp4"
    },
    {
      "label_en": "Sponsor: <Name>",
      "label_ja": "提供: <Name>",
      "mp4": "../../sponsor_slots/<sponsor_mp4>",
      "en_srt": "../../sponsor_slots/<sponsor_en.srt>",
      "ja_srt": "../../sponsor_slots/<sponsor_ja.srt>"
    },
    {
      "label_en": "About This Series & Requirements",
      "label_ja": "シリーズ概要・前提環境",
      "mp4": "../../../assets/splash/common/01_series_title/chunk.mp4",
      "en_srt": "../../../assets/splash/common/01_series_title/en.srt",
      "ja_srt": "../../../assets/splash/common/01_series_title/ja.srt"
    },
    {
      "label_en": "No.2 <Episode Title>",
      "label_ja": "No.2 <日本語タイトル>",
      "mp4": "../../../AT16-UNO/show/<NN_slug>/title_ep02/chunk.mp4",
      "en_srt": "../../../AT16-UNO/show/<NN_slug>/title_ep02/en.srt",
      "ja_srt": "../../../AT16-UNO/show/<NN_slug>/title_ep02/ja.srt"
    },
    {
      "label_en": "<Main Walkthrough>",
      "label_ja": "<本編章タイトル>",
      "mp4": "../../../AT16-UNO/show/<NN_slug>/build_v1/main_en.mp4",
      "en_srt": "../../../AT16-UNO/show/<NN_slug>/build_v1/main_en.srt",
      "ja_srt": "../../../AT16-UNO/show/<NN_slug>/build_v1/main_ja.srt"
    },
    {
      "label_en": "Next: No.3 <Next Title>",
      "label_ja": "次回: No.3 <次回日本語タイトル>",
      "mp4": "../../../AT16-UNO/show/<NN_slug>/next_ep03/chunk.mp4",
      "en_srt": "../../../AT16-UNO/show/<NN_slug>/next_ep03/en.srt",
      "ja_srt": "../../../AT16-UNO/show/<NN_slug>/next_ep03/ja.srt"
    },
    {
      "label_en": "Closing",
      "label_ja": "エンディング",
      "mp4": "../../../assets/splash/common/07_splash_close/chunk.mp4"
    }
  ]
}
```

```bash
# まず仕様・チャプターだけ確認（出力なし）
python3 "$COMMON/assemble_episode.py" --manifest episode_manifest.json --check-only

# 問題なければ無劣化結合＋SRT/チャプター一括生成
python3 "$COMMON/assemble_episode.py" --manifest episode_manifest.json
```

---

## 3. 公開前チェックリスト

- [ ] 全チャンク仕様一致（`assemble_episode.py` が `ALL SPECS OK`）
- [ ] サムネイル（`1280×720` PNG）作成＆目視確認済み
- [ ] Public Gist 公開済み・`grep` 漏れ 0 件
- [ ] `_private/samples/<ep_slug>/youtube_upload_pack.md` の EN/JA タイトル・概要欄・チャプター時刻を最新化
- [ ] `git status --short` に `_private/` および音声参照ファイルが **0 件**
- [ ] YouTube に **限定公開（Unlisted）** でアップ（承認済み PR ありなら「有料プロモーションを含む」ON）→ スマホ実機で文字・字幕重なり確認 → 必要に応じ先方レビュー → 本公開
