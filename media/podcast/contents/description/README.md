# Publishing Metadata Guide (Stage 3: Title, SEO & Description)
## Show Name: Off the Breadboard

本ディレクトリ（`podcast/contents/description/`）は、`episodes/` の本番台本（Stage 2）と 1 対 1 で対応する **公開用メタデータ（タイトル案・SEO キーワード・Podcast 短縮概要欄・YouTube 拡張概要欄）** を管理する場所です。  
親設計書 [../show_bible.md](../show_bible.md) の Stage 3 運用ルールおよび過去エピソード（Ep.01〜07）の確定フォーマットを標準化しています。

---

## 1. ファイル命名・対応ルール

* **命名規則**: `epXX_<slug>.md`
* **1 対 1 整合**: 対応する本番台本（`../episodes/epXX_<slug>.md`）と完全に同じファイル名にする。
* **表記の使い分け（Stage 2 との違い）**:
  * `episodes/` の `@DEV:` 行では OmniVoice 読み上げ対策としてハイフン無し（`ADX CORE U`）を使うが、**`description/` のテキスト概要欄では正式表記（`ADX CORE-U`, `ADX CHR-4`, `8858` 等）を使用してよい**。

---

## 2. タイトル設計 ＆ Spotify / Podcast SEO ルール

Spotify や Apple Podcasts では、概要欄以上に **エピソードタイトル内の語句** が検索流入および関連レコメンドと強く結びつきます。

1. **「クリックしたくなるフック」＋「検索される具体 SEO キーワード」を両立させる**
   * 抽象的・詩的なタイトルだけにせず、潜在リスナーが実際に検索する具体的な技術・ハードウェア名詞を **1〜3 語** 自然に含める。
   * **主要キーワード例**: `PCB Design`, `AI PCB Design`, `Schematic`, `DRC`, `Hardware Design`, `Microcontroller` / `MCU Board`, `Arduino`, `ESP32`, `Raspberry Pi Pico`, `USB-C`, `DFM`, `SMD`, `3D Printing`, `RS-485`, `Web MIDI`, `PLC`, `BOM`, `Toyota` 等。
2. **独自固有名詞をタイトルの主役にしない**
   * `ADX`, `CORE-U`, `8858`, `LN-485` といったプロジェクト固有の型番・規格名は検索ボリュームがまだないため、原則タイトルには入れず **概要欄（Description）へ逃がす**。
3. **文字数バランスと前半重視**
   * スマホ一覧で見切れにくい **前半 50〜65 文字** に「刺さるフック＋最重要キーワード」を配置する。
   * タイトル全体は **60〜90 文字以内** に収める。
4. **案のバリエーション**:
   * **メイン案**（Podcast / YouTube 共通の採用候補）に加え、切り口の異なる **サブ案 1〜2 本** とそれぞれの文字数を併記する。

---

## 3. 概要欄（Description）の 2 フォーマット規則

### 3-1. Podcast 向け短縮版（最重要制約：CRLF 換算 600 文字未満）
Podcast 配信プラットフォーム（Spotify / RSS 等）の文字数上限に確実に対応するため、以下を厳守する：

* **文字数上限**: **実文字数および CRLF（`\r\n`）換算の双方で 600 文字未満**（目安：**520〜575 文字**）。
* **SEO 整合**: タイトルに採用した主要 SEO キーワードを、冒頭 1〜2 文にも自然な英語で反復させる。
* **構成**: 本文 1 段落（3〜4 文）＋ 空行 ＋ 必須注記 1 段落。
* **日本語訳の併記**: 確認・編集用に直下へ `### 日本語訳（内容確認用）` を引用ブロックで添える。

#### 必須注記テンプレート（Podcast 短縮版・実文字数 182 文字）
```text
Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 3-2. YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）
* **構成**:
  1. 導入フック（1 段落）
  2. エピソードの見どころ箇条書き（`In Episode XX, we unpack ...:` ＋ 4〜5 項目）
  3. 脱・説教の余韻・皮肉な 1 文（エピソードの結びに対応）
  4. 区切り線（`---`）＋ 必須注記（フル版）＋ GitHub リンク

#### 必須注記テンプレート（YouTube / Show Notes 拡張版）
```text
---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```

---

## 4. 標準ファイルテンプレート

新規エピソード作成時は以下のテンプレートを使用する。

```markdown
# Episode XX Metadata — Title & Description
*Target Script:* [../episodes/epXX_<slug>.md](../episodes/epXX_<slug>.md)

---

## Target SEO Keywords
* `<Keyword 1>` / `<Keyword 2>`
* `<Keyword 3>` / `<Keyword 4>`
* `<Keyword 5>` / `<Keyword 6>`

---

## Title（タイトル）

### メイン案（Podcast / YouTube 共通・採用候補・XX文字）
```text
Ep. XX: <Curiosity Hook With Concrete SEO Keywords>
```

### サブ案 1（別フック重視・XX文字）
```text
Ep. XX: <Alternative Hook 1>
```

### サブ案 2（検索キーワード重視・XX文字）
```text
Ep. XX: <Alternative Hook 2>
```

---

## Description — Podcast 向け短縮版（実文字数 XXX文字 / CRLF換算 XXX文字）

```text
<3-4 punchy English sentences echoing title SEO keywords, no preaching.>

Note: AI-narrated via OmniVoice. Dramatized fiction inspired by ADX dev logs; may include inaccuracies or retired specs. Not a datasheet—verified specs: https://github.com/Masafuro/ADX
```

### 日本語訳（内容確認用）
> <短縮版本文の日本語訳>
>
> 注記：OmniVoice による AI ナレーションでお送りします。ADX 開発ログに基づく脚色されたフィクションであり、不正確な点や旧仕様を含む場合があります。データシートではありません――検証済み仕様：https://github.com/Masafuro/ADX

---

## Description — YouTube / Show Notes 拡張版（文字数制限が緩い媒体向け）

```text
<Opening hook paragraph>

In Episode XX, we unpack ...:
- <Highlight 1>
- <Highlight 2>
- <Highlight 3>
- <Highlight 4>

<Ironic / memorable closing line>

---
Note: Narration is AI-generated via OmniVoice. Episodes of Off the Breadboard are dramatized fiction inspired by real ADX development logs and may include simplified details, technical inaccuracies, or retired specs. Please don't treat this audio as a datasheet.

Current verified schematics & specs on GitHub:
https://github.com/Masafuro/ADX
```
```

---

## 5. 公開前セルフチェックリスト ＆ 文字数計測

公開前に以下を必ず検証する：

- [ ] **ファイル名**: `../episodes/epXX_<slug>.md` と完全一致し、冒頭リンクが有効か？
- [ ] **タイトル**: 60〜90 文字以内か？ 前半 50〜65 文字にフック＋主要 SEO 語が入っているか？ 独自型番（`ADX`, `CORE-U` 等）がタイトル枠を消費していないか？
- [ ] **Podcast 短縮版文字数**: **実文字数・CRLF 換算ともに 600 文字未満** か？（下記ワンライナーで必ず実測する）
- [ ] **必須 3 要素の開示**: 短縮版・拡張版の双方に ① OmniVoice AI 音声、② 開発ログに基づくフィクション／非データシート、③ `https://github.com/Masafuro/ADX` が含まれているか？
- [ ] **トーン整合**: 概要欄自体も説教調にならず、本編の面白さ・皮肉・具体の数字が伝わる引きになっているか？

### 文字数チェック用ワンライナー（Python）
```python
text = """<Podcast短縮版の全文をここに貼る>"""
lf_len = len(text)
crlf_len = len(text.replace("\r\n", "\n").replace("\n", "\r\n"))
print(f"LF={lf_len}, CRLF={crlf_len} (OK={crlf_len < 600})")
```
