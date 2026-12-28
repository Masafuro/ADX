# 除染ブラックリスト ＆ 文体衛生ルール（Decontamination Guide）

本ファイルは [`MANUAL.md`](MANUAL.md) の Stage 3〜4 で参照する「禁止表現・直訳カルク・PR 脂肪・書き手の手癖」の駆除辞書である。  
最終英語を出力する前に、必ず本リストと突き合わせて **0 件** になるまで除染すること。

---

## 1. 日本本社カルク（Japanese HQ Translationese）— 原則 0 件

日本語の公式リリースを逐語訳した際に混入する典型的な病変。英語圏読者には「中身のない官僚文・AI 翻訳」に見える。

| NG 表現（ブラックリスト） | 元の日本語 | 問題点 | OK 代替アプローチ |
| :--- | :--- | :--- | :--- |
| **`diverse customer needs / lifestyles`** | 多様なニーズ／ライフスタイル | 「誰向けでもない（全方位ぼかし）」の象徴 | 具体的な 2〜3 ユースケースまたは役割別箇条書きへ切断 |
| **`in a wide / broad range of situations / applications`** | 幅広いシーン／さまざまな場面で | 思考停止の万能句。1 リリースに 2 回出ると致命的 | 具体的な現場名（`urban civil work`, `quarrying`, `daily commutes`） |
| **`safety and security`** / **`peace of mind`** | 安全・安心／安心感 | `security` は防犯・サイバーの意味で誤訳カルク | 具体的な安全機能名・認証（`IMO Tier II`, `Proactive Driving Assist`） |
| **`societal implementation`** | 社会実装 | 典型的な和製英語直訳 | `commercial deployment` / `real-world deployment` / `field rollout` |
| **`has been loved by customers`** | お客さまに愛されてきました | ネイティブの企業広報ではまず使わない受動態 | `has surpassed [N] sales` / `has earned its keep in [N] countries` |
| **`strive to / aim to / endeavor to / committed to contributing to`** | 〜を目指してまいります／貢献すべく | 「努力宣言」であり結果ではない（ヘッジ語） | 現在形・完了形の能動動詞で「何をするか／何を出したか」を言い切る |
| **`The adoption of [X] ensures / contributes to...`** | 〜を採用しました（連続名詞化） | 主語が死に、動詞待機距離が伸びる | `New [X] cuts [pain] while...`（技術自体または自社を主語に能動化） |
| **`being by customer's side` / `fit for a new era` / `matches in this day and era`** | 暮らしに寄り添う／新時代にふさわしい | 意味の取れないポエム直訳 | 削除し、具体的な現代化仕様（UI・アプリ・OTA・燃費等）を書く |
| **`Moving forward,` / `Going forward,`** | 今後も／今後は | 冗長な接続句 | `Next,` / `Starting [Date],` / あるいは削除して即本題へ |
| **`moving mobility experiences` / `Joy of Living`** | 移動体験の感動／生きる歓び | 抽象スローガン渋滞 | 削除（どうしても残す場合は具体説明の後に 1 回だけラベルとして添える） |

---

## 2. AI ハイプ語 ＆ 米国 PR 脂肪 — 原則 0 件（特に Gear 3 は厳禁）

LLM が好んで出力する誇大語、および米国ネイティブ広報ですらつい入れてしまう「マーケティング脂肪」。現場エンジニアや技術系読者はこれらを検知した瞬間に信用を下げる（PKM／AI スロップ反発）。

| NG 表現 | 理由 | OK 代替アプローチ |
| :--- | :--- | :--- |
| **`revolutionary` / `game-changing` / `groundbreaking` / `cutting-edge`** | 根拠なき自己評価（ムック化の筆頭） | 比較数値・認証・初記録など**一次事実そのもの**を置く |
| **`seamless` / `effortless` / `frictionless`** | AI スロップ最頻出語。何がどう楽なのか不明 | `bolt-on`, `drop-in`, `stop-hold`, `direct`, `straightforward` など物理・具体語 |
| **`the innovation leader in ...`** | 自己申告のリーダー称号（米国 PR 脂肪） | 実績数字（`sold in 190+ countries since 1968`, `4.5M+ units`）に置換 |
| **`solution` / `solutions` の連打** | 何の製品かぼやける汎用バズワード | 具体的な名詞（`excavator`, `motor unit`, `enclosure`, `fleet system`） |
| **`elevate` / `empower` / `unlock` / `reimagine` / `delivers unmatched ...`** | 宣伝臭の強い AI 好み動詞 | `cuts`, `replaces`, `keeps`, `adds`, `pairs`, `fits`, `handles` 等の 1 音節動詞 |
| **`a step forward in performance and sustainability`** | 中身のない結びの定型句 | 発売日・価格・次スケジュール（`Shipping Summer 2026` 等）で締める |

---

## 3. 構文衛生ルール（Syntax & Cadence Hygiene）

単語だけでなく、以下の **5 つの構造エラー** を必ず駆除する。

1. **動詞待機距離の上限**：
   - Gear 1（Press）：主語から本動詞まで **目安 8 語以内**（前置き副詞節で 15 語も待たせない）。
   - Gear 2（Speech）：**目安 5 語以内**。
2. **文長の上限とリズム**：
   - Gear 1（Press）：平均 **15〜22 語**、最長でも 35 語以内（60 語モンスター文や 300 語壁段落は禁止）。
   - Gear 2（Speech）：平均 **9〜13 語**、5 語以下の短文を全体の 20% 以上混ぜる。
3. **前置詞チェーン・重複語・冠詞抜けの駆除**：
   - `for X for Y for Z` のような同一前置詞 3 連続を禁止。
   - `An additional 36 ... have been added` のような意味重複（Pleonasm）を禁止。
   - **近接重複チェック**：同じ文または隣接する 2 文の中で、同じ内容語（例：`floor` と `floor`、`drives` と `drives`、`natural` と `natural`、`follow` と `following`）が不用意に重複していないか必ず目視スキャンする。
   - 可算名詞の冠詞抜け（`obtain type approval certificate` → `receive Type Approval` / `obtain a type approval certificate`）と自動詞の前置詞抜け（`arrive showrooms` → `arrive in showrooms`）を厳密に検査する。
4. **名詞化（Nominalization）の解体**：
   - `weight reduction` → `cut weight`
   - `efficiency improvements` → `cut fuel use by 6%`
   - `facilitate a rapid response` → `connects automatically to an operator`
5. **Quote（肉声引用）の 2 層分離（Gear 1）**：
   - 「ご挨拶 Quote」（`We're pleased to announce...`）は禁止。
   - 地の文に書くと角が立つ**逆張り・競合との戦略差・役割分担の哲学**だけを Quote へ移す。

---

## 4. 書き手（AI）の手癖防止：冒頭・転換構文ローテーション

ロジカル語から脱色するとき、AI は **`Rather than X, [Company] Y.`** に偏りやすい。同じパターンが連続しないよう、以下の **5 つの入り方** を題材に応じて意図的にローテーションすること。

| 型 | 構文イメージ | 得意なサブタイプ |
| :--- | :--- | :--- |
| **A. 短文経済・物理公理型** | `Purchase price alone no longer drives fleet decisions.` | `T2`（B2B 建機・産業機器） |
| **B. 3 拍子アクション動詞型** | `Remove the gas engine, bolt on the motor, and tap into 170+ tools.` | `T2`（プラットフォーム・工具・開発ツール） |
| **C. 4 語比較アンカー型** | `Unlike standalone motor systems, the XGT unit runs on...` | `T1`・`T2`・`Gear 4 (LP)` |
| **D. 関門突破（So What?）直球型** | `[Company] has become the first to receive [Cert], clearing the gate to [Next].` | `T4`（規制認証・実証マイルストーン） |
| **E. 対比反転型（使いすぎ注意）** | `Body-on-frame pickups earn their reputation off-road, yet drivers pay...` / `Rather than softening...` | `T1`（特化型ハード） |
