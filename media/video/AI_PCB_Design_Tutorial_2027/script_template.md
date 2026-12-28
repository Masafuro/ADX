# AI PCB Design Tutorial 2027 — 台本作りの型（Script Template・確定版）

- **制定日**: 2026-12-23
- **位置づけ**: 連載用の公式台本テンプレート。  
  **`THINK → POST → WORK → RESULT → ARTIFACT`** の再現性ループを、**`DEV` 1 声の独白型**（`v9–v12` フィールドノート様式・`ECHO` 不使用）で回す。
- **更新履歴**: 2026-12-23（`AT16-UNO No.1` `sample_v6` 基準：`Lora` 斜体引用スタイル・`No.X` 表記・2 枚タイトルカード反映）
- **関連ドキュメント**:
  - [show_bible.md](./show_bible.md)（番組バイブル・思想・NG 集）
  - [production_manual.md](./production_manual.md)（制作手順・OmniVoice 音声 QA 規定）
  - [EPISODE_RUNBOOK.md](./EPISODE_RUNBOOK.md)（`No.2` 以降の実行コマンド＆チェックリスト）
  - 参照元: [555_LED v9_beats.json](./555_LED/video/v9_beats.json) / [AT16-UNO No.1 script_v2.md](./AT16-UNO/show/00_intro/script_v2.md)

---

## 1. 確定した型：**`DEV` 1 声独白 × `THINK → POST → WORK → RESULT → ARTIFACT`**

AI の声（`ECHO`）は使わず、**すべて `DEV` 本人が 1 人で語る**。  
「何を考えて → 何を投げて → 何が起きて → Gemini からこういう応答が来て → どんな成果物が出て → **だから次はこう考えた（次の `THINK`）**」という **再現できる連鎖** を作る。

| ステップ | 話者 | 視覚ルール（**ヘッダー丸ごと色分け**で 0.05 秒判別） | 語り方（`DEV` 独白の型） |
| :--- | :---: | :--- | :--- |
| **`THINK`** | **`DEV`** | 白紙カード ＋ **GREEN ヘッダー（`#009E60`・白文字）** ＋ **薄い巨大な `“` ＋ `Lora SemiBold Italic` 見出し（62px）＋ 正体 `DejaVuSans` サブ 1 行（31px）** | 今回の目的・疑問・判断理由。一次ソースは **`show.md` の `(THINK)` / `#### 解説`**。 |
| **`POST`** | **`DEV`** | 白紙カード ＋ **YELLOW ヘッダー（`#F2E700`・黒文字）**（`FROM: DEV` 等幅原文抜粋＋黄マーカー） | *「そこで Gemini にこう投げてみました。」*（1 短文で要点） |
| **`WORK`** | — | **フル画面 OBS 早送り**（`>> FAST-FORWARD ×N  MM:SS → MM:SS`） | 無音寄り＋開始クリック。カットせず時間を縮める。 |
| **`RESULT`** | **`DEV`** | 白紙カード ＋ **BLUE ヘッダー（`#1E7EFF`・白文字）**（`FROM: GEMINI` 等幅原文抜粋＋淡青マーカー） | **AI になりすまさず、`DEV` が報告する。***「Gemini からは、こういう応答が返ってきました。」*（要点 1〜2 短文） |
| **`ARTIFACT`** | **`DEV`** | **フル画面の成果物**（MCP 結果 / ドキュメント / 回路図 / PCB / 3D） | 画面で確認する一言を添え、そのまま次の **`THINK`**（「なので次は〜」）へつなぐ。 |

### 回次表記・タイトルカード読み上げルール
- 画面表示・タイトル・概要欄・SRT は **`No.1` / `No.2`** 記法に統一する（`#1` は音声合成で誤読されやすいため使わない）。
- TTS 入力テキストでは **`"Number one"` / `"Number two"`** と綴りで渡す。
- `title_epXX`（各回タイトル）と `next_epYY`（次回予告）はともに **`DEV` 音声で読み上げる**（背後のチャイムは `0.52×` 程度に下げて声と分離）。

### 強い原則・教訓があるときの `NOTE NN`
ループの途中や直後に強い気づき（例：*「分からないことは正直に聞く」*）があれば、`THINK` と同じ白紙デザインで **`NOTE NN`**（1 行テーゼ＋サブ 1 行）として強調してよい。

### やってはいけないこと
- **事実（`POST` / `RESULT`）と意見（`THINK` / `NOTE`）を 1 枚の箇条書きカードに混ぜる**（議事録の朗読になる）。
- **`ECHO` などの別話者で Gemini の返答を読み上げる**（本編は **`DEV` 1 声** に統一。独立した提供クレジット枠など別管理パートのみ可）。
- **`DEV` の `(THINK)` / `#### 解説` に無い体験談・教訓・判断理由を AI が捏造・補完する**。

### `THINK` が不足しているときの必須ルール（台本作成時のアンドン）
AI が `show.md` から台本を起こす際、`THINK`（判断理由・違和感・次の一手の動機）が **空・薄すぎる・推測しないと書けない箇所** を見つけたら：
1. **勝手に埋めず `[[NEED_THINK: ここで聞きたいこと]]` を置く**。
2. **ビルドに進まず一度止まり、ユーザーに記入を求める**。
3. ユーザーから生の言葉を受け取ってから、`DEV` の独白へ整えて台本を確定する。

---

## 2. 収録ログ（`show.md`）との 1:1 対応

```text
show.md                         →  script (DEV 1 声独白)
------------------------------------------------------------------
(THINK) / #### 解説              →  THINK (DEV) / 次の THINK への接続 / NOTE NN
(POST/EN) / (POST/JA)           →  POST (DEV・FROM: DEV 原文抜粋＋黄マーカー)
  (待ち時間の録画区間)            →  WORK (OBS >> FAST-FORWARD ×N)
(RETURN) / (RETURN/JA)          →  RESULT (DEV が要約報告・FROM: GEMINI 原文抜粋＋黄マーカー)
  (できたファイル・実画面)        →  ARTIFACT (フル画面確認)
```

---

## 3. 話者・音声ルール（OmniVoice）

- **本編話者**: **`DEV` 1 声のみ**（`DEV.omnicast-voice.zip` / `lang="English"`）。
- 短尺 1 文への単パス `loudnorm` は禁止（[production_manual.md](./production_manual.md) §2 の `raw` QA＋固定ゲイン正規化＋最終ゲート必須）。
- 1 ステップは **1〜2 短文（目安 3〜10 秒）** に割るとリズムが出る。

---

## 4. コピペ用・台本スケルトン（`script_vN.md`）

```markdown
# <EPISODE / PART> 台本（DEV 1声 · THINK → POST → WORK → RESULT → ARTIFACT）

- **元録画**: `<filename.mkv>`（`00:00 → MM:SS`）
- **一次ソース**: `<show.md / review.md>`（`(THINK)` / `#### 解説` ベース）
- **話者**: `DEV`（1 声のみ・`ECHO` 不使用）

---

## Loop 1｜<章タイトル>（`MM:SS → MM:SS`）

1. **`THINK`**（`@ MM:SS` / 一次ソース: `(THINK)`）
   - Title: "<1 行の意図・疑問>"
   - Sub: "<補足 1 行>"
   - `DEV` EN: ""
   - JA: ""
2. **`POST`**（`@ MM:SS` / `FROM: DEV` 原文抜粋）
   - Excerpt: "<送った原文 1〜4 行>"
   - Highlight: "<蛍光黄で塗る箇所>"
   - `DEV` EN: ""
   - JA: ""
3. **`WORK`**（OBS `MM:SS → MM:SS` / `×N` / `X.Xs`）
   - Label: ""
4. **`RESULT`**（`@ MM:SS` / `FROM: GEMINI` 原文抜粋）
   - Excerpt: "<返ってきた原文 1〜5 行>"
   - Highlight: "<蛍光黄で塗る箇所>"
   - `DEV` EN: "Gemini came back with ..."
   - JA: "Gemini からは……という応答がありました。"
5. **`ARTIFACT`**（`@ MM:SS` / 任意・画面確認）
   - Visual: "<成果物・プライバシーマスク有無>"
   - `DEV` EN: ""
   - JA: ""
   - Next → 「なので次は……」で Loop 2 の `THINK` へつなぐ
```

---

## 5. レンダリング前チェック

- [ ] 本編が **`DEV` 1 声の独白** になっている（`ECHO` を混ぜていない）
- [ ] **`THINK → POST → WORK → RESULT → ARTIFACT`** の順で追い、次ループの `THINK` へ因果がつながっている
- [ ] `POST` / `RESULT` のカードが本物の原文抜粋（等幅＋黄／淡青マーカー）になっている（議事録箇条書きでない）
- [ ] `THINK` / `TAKEAWAY` のカードが `Lora SemiBold Italic` ＋ 薄い `“` ＋ 正体サブ行の引用デザインになっている
- [ ] 回次表記が **`No.X`** に統一され、TTS 入力テキストでは **`"Number one/two..."`** になっている
- [ ] すべての `THINK` / `NOTE` が開発者本人の言葉で埋まっており、`[[NEED_THINK]]` が **0 件** である
- [ ] カード本文に生の Markdown 記号（`` ` `` や `**`）が残っていない
- [ ] ローカル絶対パス（`/home/ubuntu/...`）・クライアント名がぼかし／被覆されている
- [ ] 全 `DEV` クリップが QA 合格（`mean -23.5..-16.0 dB` / `max -8.0..-0.5 dB`）
- [ ] 動画画面は抜粋、**全文のやり取りは Public Gist** にリンクされている
