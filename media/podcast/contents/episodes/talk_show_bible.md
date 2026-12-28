# Episode Production Bible & Scriptwriting Framework (Stage 2)
## Show Name: Off the Breadboard — Direct `"I"`-to-`"You"` Monologue (`@DEV:`)

本ドキュメントは、`podcast/contents/episodes/` に配置する **Stage 2 本番台本（TTS・収録用スクリプト）** の専用設計書です。  
親設計書 [../show_bible.md](../show_bible.md)（v5 パイプライン）および Stage 1 対話設計書 [../drafts/talk_show_bible.md](../drafts/talk_show_bible.md)（`DEV vs ECHO`）と対になり、**「Stage 1 の対話の面白さ・毒・スピード感を 1 ミリも薄めずに、英語ネイティブな一人語り演説台本へ昇華させるルール」** を定義します。

---

## 1. コア・コンセプト（なぜ `"I"`-to-`"You"` なのか）

> **「架空の AI（ECHO）を画面から消し、その容赦ないツッコミ魂をそっくり『聴き手（`"You"`）』へ憑依させる。」**

Stage 1 では `DEV` と `ECHO` に殴り合いをさせることで面白さの核を抽出しますが、Stage 2 の本番台本では `ECHO` を登場させません。  
代わりに、英語圏の優れたテック音声コンテンツ（*Technology Connections*, *Ben Eater*, *Stuff Made Here*, カンファレンス LT 等）と同じ **語り手（`"I"` = DEV）と聴き手（`"You"`）の 1 対 1 の直接対話** へ変換します。

* **DEV（`"I"`）の立ち位置**: 賢い先生・思想家・評論家 **ではない**。現場でやらかし、偏執的なこだわりで自爆し、物理法則に追い詰められる **「犯人・現場の偏執狂」** として喋る。
* **聴き手（`"You"`）の立ち位置**: 黙ってうなずく生徒 **ではない**。Stage 1 の ECHO の魂を引き継いだ **「常識とデータシートを背負って DEV に叫び返す検察官」** として扱う。
* **フィクション・エンタメ原則**: 開発ログはあくまで SF・コメディの燃料（土台）であり、正確な仕様変更履歴（Changelog）を書く必要はない。ドラマ性・面白さ・耳でのわかりやすさを最優先する（事実との差異は概要欄の注記と GitHub リンクで担保する）。

---

## 2. 脱・説教の 5 大鉄則（Anti-Preaching Rules）★最重要

過去の検証（Ep.03〜04 の好調回 vs Ep.06〜07 の説教寄り回）から判明した、**「番組がつまらなく・説教くさくなるのを防ぐための禁止事項と鉄則」** です。

| # | 鉄則 | NG 例（説教・講義モード） | OK 例（Off the Breadboard 基準） |
| :-: | :--- | :--- | :--- |
| **1** | **DEV が「やらかした犯人」でい続ける** | 最初から「正しい気づき」を語る先生・評論家として登場する。AI や世間を上から目線で裁く。 | 「たった 1mm 動かして規格を爆破した」「昼に設計して晩飯前に墓場へ埋めた」「5 時間で DRC 0 を出して緊急停止した」と **自分の狂気・自爆から入る**。 |
| **2** | **聴き手への命令形で締めない** | *"Stop asking X! Start asking Y!"* / *"Every morning, plant the banner..."*（自己啓発・説教のトーン） | **自虐・皮肉・未解決の笑い** で締める（例：Ep.03「変な気を起こす前に CAD を閉じよう」、Ep.04「人類って本当に進歩してるのかね？」）。 |
| **3** | **偉人の名言を結論にしない** | 名言を主役や最終結論にして話を着地させる。 | 名言は原則不要。引用する場合も、物理・コストの具体論を補強する **1 段落のスパイス止まり** にする。 |
| **4** | **具体の物理・金額・数値で殴る** | 抽象的な概念論や「心構え」だけで 3 分間を埋める。 | 耳だけで映像が浮かぶ **逃げ場のない実測値・金額・割合を最低 3 つ** 入れる（例：`1 mm`, `2 cents`, `36%`, `94%`, `17 pages`）。 |
| **5** | **Stage 1 の「比喩ツッコミ」を殺さない** | Stage 2 変換時に過激な比喩を削って、無難で礼儀正しい技術解説にしてしまう。 | ECHO が叫んだ最も強烈な日常比喩（*open-heart surgery on solder joints*, *Rube Goldberg machine*, *1970s Toyota factory* 等）を **台本の心臓部として必ず残す**。 |

---

## 3. Stage 1 → Stage 2 変換マトリクス（5 大変換ルール）

`drafts/epXX_stage1_*.md` から `episodes/epXX_*.md` へ変換する際の機械的ルールです。

| # | Stage 1（`DEV vs ECHO` 素材） | Stage 2（`@DEV:` 直接語り）への変換ルール |
| :-: | :--- | :--- |
| **1** | `ECHO` の起動・ログ照会導入 | **全カット**。DEV の「1 文目の禁忌自白／イキり失敗」からいきなり始め、直後に聴き手へ振る。 |
| **2** | `ECHO` の怒り・正論・ツッコミ | **聴き手（`"You"`）の心の声** として引用・先回りする（*"If you've ever built hardware, you're probably screaming at me right now: '...'"*）。 |
| **3** | `ECHO` の現場ログ・検死報告 | **聴き手を現場・机の前に立たせる描写** に変える（*"Picture this..."* / *"Let's open the autopsy report..."* / *"Watch what happens when..."*）。 |
| **4** | `ECHO` の「比喩翻訳ツッコミ」 | **`DEV` 本人のまとめセリフ**、または **`"You"` からのツッコミ引用** としてそのまま生かす（面白さの核）。 |
| **5** | `ECHO` の「悔しい承認＋ツッコミオチ」 | **現実の皮肉・自虐コメディのオチ** へ昇華し、最後は固定クロージング（*See you on the next episode of Off the Breadboard.*）で締める。 |

---

## 4. 4 幕構成と標準尺（The 4-Stage Monologue Structure）

標準尺は **3〜5 分（英語 450〜700 語）**。聴き手を置いてきぼりにしないよう、各幕で必ず `"You"` との接点を作ります。

### Act 1: The Confession / Provocation（0:00 – 0:35｜禁忌の自白）
* 自分が犯した常識破りの決断・やらかしを 2〜3 文で言い切る。
* 直後に `# [PAUSE 0.4s]` を挟み、聴き手からの最初のツッコミ（`"You"`）を受け止める。

### Act 2: The Autopsy & Concrete Chaos（0:35 – 2:00｜現場検死と物理・数字の衝突）
* 「なぜ見た目どおりにうまくいかなかったか」「どんな物理・工場・金額・回路の罠に刺されたか」を、**耳だけで映像が浮かぶ比喩＋具体の数字** で畳みかける。
* 中盤でもう 1 回 `"You"` の切り返し（*"Now I know what you're yelling next..."* / *"So you're asking..."*）を挟み、議論を一段深くする。

### Act 3: The Twist / Mad Counter-Move（2:00 – 3:30｜逆転のロジック・斜め上の解決）
* 教科書どおりの優等生解ではなく、現場の現実から追い詰められて辿り着いた **意外な仕組み・数値的帰結** を明かす。
* ここで最大の比喩パンチ（番組のハイライト）を落とす。

### Act 4: The Ironic Landing & Stinger（3:30 – 4:30｜脱・説教の皮肉オチ）
* 説教や命令形でまとめず、**「計算は合ってるが、なんだかなあ（笑）」という乾いた皮肉** または **「結局また同じ沼に足を突っ込みかけている DEV の自虐」** で落とす。
* 末尾は必ず **`See you on the next episode of Off the Breadboard.`** で締める。

---

## 5. 英語の語り口・リズム表現バンク（Spoken Cadence）

「読んで正しい文章」ではなく **「耳で聴いて気持ちいい英語」** にするための定番技法です。

* **聴き手への呼びかけ（`"You"` Hooks）**
  * *"I know what you're thinking. '...'"*
  * *"If you've ever maintained a hardware project, you're probably screaming at me right now."*
  * *"Now I know what you're yelling next."*
  * *"I can hear your last comeback already."*
  * *"Picture this."* / *"Watch what happens when..."* / *"Think about what that means."*
* **3 拍子（Rule of Three）**
  * 短い名詞や句を 3 つ並べてリズムを作る（*"No drivers. No polyfills. No updates bricking your tool."* / *"Another bare board, another SMT setup, another shipment."*）。
* **短文対比（Contrast Punch）**
  * 長い説明の直後に 3〜6 語の短文を叩き込んで切れ味を出す（*"Every extra millimeter has a body count."* / *"Two cents."* / *"DRC is just a spellchecker."*）。
* **脱・説教の締めフレーズ例**
  * 自虐オチ型: *"Better close my CAD window before I get any ideas."* / *"Ten minutes later, I caught myself opening one giant chat window again..."*
  * 皮肉オチ型: *"Makes you laugh, doesn't it? Are we sure humanity is actually moving forward?"*

---

## 6. 台本フォーマット ＆ OmniVoice TTS 最適化ルール

### 6-1. 記述形式
* ファイル名: `epXX_<slug>.md`（Stage 1 ドラフト・Stage 3 `description/` と `<slug>` を揃える）
* 話者タグは **`@DEV:` のみ**（1 ブロックあたり 1〜3 文、長すぎない呼吸単位で区切る）。
* 各 `@DEV:` 行の直下に **`# （日本語対訳）`** を必ず置く。
* 演出・間合いの指示は `# [VISUAL: ...]` および `# [PAUSE 0.4s]` 〜 `# [PAUSE 0.6s]` として `#` コメント行で記述する。

```text
# Episode XX: <Title>
# Off the Breadboard — Stage 2 Production Script (Converted from drafts/epXX_stage1_<slug>.md)

# [VISUAL: Brief scene description for B-roll / slide]
@DEV: English spoken line here.
# （日本語対訳をここに書く）

# [PAUSE 0.4s]
@DEV: Next English spoken line here.
# （次の日本語対訳をここに書く）
```

### 6-2. OmniVoice 音声合成（TTS）読み上げ最適化ルール
`@DEV:` の英語読み上げ行は、そのまま TTS へ投入されるため以下を徹底する：

1. **ADX 製品名の表記（必須）**:
   * 必ず `ADX` を頭につけ、**ハイフン無し・半角スペース区切り** で書く。
   * 例：`CORE-U` → `ADX CORE U`、`CHR4` → `ADX CHR 4`、`RPR4` → `ADX RPR 4`、`Reference Card` → `ADX Reference Card`。
   * *(※ 概要欄 `description/` や技術ドキュメント本体の正式表記とは独立した、台本専用の読み上げ処置)*
2. **数字・単位・年号・金額のスペルアウト**:
   * TTS が記号や省略単位（`mm`, `µA`, `nF`, `℃`, `$3.83`, `2026`, `1.9¢`）で不自然に詰まるのを防ぐため、話し言葉の英語スペルで書く。
   * 例：`1 mm` → `one millimeter`、`-40℃` → `minus forty degrees`、`10 nF` → `ten-nanofarad`、`1.9 cents` → `one-point-nine cents`、`2026` → `twenty twenty-six`、`1970s` → `nineteen-seventies`（または文脈上自然に読まれる `1970s`）。
3. **マークダウン装飾の禁止**:
   * `@DEV:` 行の中に `**太字**` や `` `バッククォート` `` を混ぜない（TTS が記号を読んだり不自然な間を作ったりするのを防ぐ）。強調したい語は文脈とリズム、あるいは大文字（`TWENTY-FIVE`, `ONE`, `NEVER`）でニュアンスを伝える。
4. **ダッシュと間の活用**:
   * 会話のテンポやオチの溜めには em-dash（`—`）や省略記号（`...`）を適度に使い、セクション切替には `# [PAUSE 0.4s]` 〜 `# [PAUSE 0.6s]` を置く。

---

## 7. 公開前セルフチェックリスト（Stage 2 品質ゲート）

Stage 2 台本を書き終えたら、以下 7 項目を必ずチェックする：

- [ ] **語数・尺**: `@DEV:` 合計語数が **450〜700 語（約 3〜5 分）** に収まっているか？
- [ ] **脱・説教**: 冒頭で DEV がちゃんと「やらかし／狂気」を自白しているか？ 命令形や偉人の名言で締めていないか？
- [ ] **ECHO の憑依**: Stage 1 の ECHO の反論・ツッコミが、自然な `"You"` とのやり取りとして最低 2 回入っているか？
- [ ] **比喩と数字**: 耳で映像が浮かぶ強烈な比喩が 2 つ以上、具体的な数字（寸法・金額・割合・件数）が 3 つ以上残っているか？
- [ ] **TTS クリーンさ**: `@DEV:` 行にハイフン付き ADX 型番（`CORE-U` 等）、バッククォート、`**`、`℃`、`µ` などの生記号が混入していないか？
- [ ] **フォーマット整合**: 全 `@DEV:` 行の直下に `# （日本語対訳）` があり、末尾が `See you on the next episode of Off the Breadboard.` で終わっているか？
- [ ] **パーサー通過**: 下記スクリプトで全ブロックが欠損なく抽出できるか？

```python
import re

def parse_stage2_episode(script_text: str):
    """Extract @DEV blocks and their Japanese translation comments."""
    pattern = r'^@DEV:\s*(.+?)\r?\n#\s*（(.+?)）'
    matches = re.findall(pattern, script_text, re.MULTILINE)
    return [{"speaker": "DEV", "en": m[0].strip(), "ja": m[1].strip()} for m in matches]

def to_tts_lines(script_text: str):
    """Return clean English lines for OmniVoice TTS or spoken teleprompter."""
    return [
        line.lstrip()[len("@DEV:"):].strip()
        for line in script_text.splitlines()
        if line.lstrip().startswith("@DEV:")
    ]
```
