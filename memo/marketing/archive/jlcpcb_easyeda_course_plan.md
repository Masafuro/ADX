<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# JLCPCB × EasyEDA Pro × Antigravity 開発講座企画（状況と交渉メモ）

- **作成日**: 2026-12-21（同日：即返信受領に伴うピボット反映）
- **ステータス**: JLCPCB より「進めてほしい」旨の即返信あり → **早期着手へピボット**
- **番組コンセプト（正本）**: [AI PCB Design Tutorial 2027 — concept.md](AI_PCB_Design_Tutorial_2027/concept.md)
- **#4 思想と哲学 メモ**: [04_philosophy.md](AI_PCB_Design_Tutorial_2027/04_philosophy.md)
- **流用元の検証済み回路**: [CORE-U v3 README](../../hardware/CORE-U/v3/README.md)

---

## 1. 経緯とピボット判断（2026-12-21）

### 経緯
1. JLCPCB から「クーポンを提供するので、SNS にポストしてほしい」との打診を受領。
2. こちらから「Antigravity × EasyEDA の開発講座コーナーなら動画を作ってもいい」と返答。
3. 当初は「年末年始（日本）＋春節（中国：`2027-02-06`）を挟み、3 月開始で `CORE-U v4` × `Andon CARD` を揃える」案を想定していた。
4. **ところが即座に「進めてほしい」旨の返信が到着。** 熱量の高さ・スピード感から、3 月まで引っ張るのは得策ではないと判断。

### ピボット後の結論
- **`ADX` 本体（`CORE-U v4` × `Andon CARD` × 工業技術センター）は今回は切り離し、将来の第 2 弾候補へ温存する。**
- 今回は純粋なチュートリアルに特化し、**`AT16 UNO`（AI-Ready Arduino UNO-Compatible：`ATtiny1616` + `CH342K` + `CORE-U v3` の保護/計測回路 + ミニ試作エリア）** を作例とする。
- **JLCPCB には全 4 話のミニシリーズとして説明**し、番組コンセプト・言語戦略・制作フォーマットは [concept.md](AI_PCB_Design_Tutorial_2027/concept.md) を正本とする。
- 裏の目的（**英語圏の JLCPCB 公式 X からの紹介チャンス → 最後に軽く `ARLE.cc` / `ADX` へ導線を置く**）は維持する。

---

## 2. JLCPCB への確認必須事項（認識ズレ防止）

1. **ゴールラインの合意**
   - **製造前（Gerber / BOM / CPL 生成 ＋ 発注画面確認）まで**で公開 OK か？
   - それとも **発注した実基板の到着・動作確認まで** 必要か？
     - *※実基板まで必要な場合は、**2027-02-06 の春節** に被る前（1 月上旬〜中旬）に `AT16 UNO` を発注する。*
2. **想定言語**
   - こちらからは **英語ベース（日本語は字幕・音声トラック差し込み）** を希望として打ち出しつつ、JP 担当の意向を踏まえて最終確定する。
3. **クーポンの内容と有効期限**（適用条件・PCBA 送料含むか・発行タイミング）
4. **投稿条件・レギュレーション**
   - 4 話ミニシリーズでの扱い（どの回を SNS 投稿・提出対象とするか）
   - PR 表記（日本の景品表示法／ステマ規制対応：`#PR`、YouTube「プロモーションを含みます」設定等）
   - 指定ハッシュタグ・トラッキングリンク・事前レビュー（チェック）の有無

---

## 3. 返信ドラフト（確認用）

### 英語返信ドラフト（英語ベースを打ち出す場合）
> Thanks for the quick reply! I’m excited to move forward.
>
> To make this clean, practical, and fast to deliver, I plan to run it as a **4-part mini-series (`AI PCB Design Tutorial 2027`)** where we design an **AI-ready Arduino UNO-compatible board (`AT16 UNO`: ATtiny1616 + CH342K separated UPDI/UART + eFuse & current sensing + prototyping area)** using Antigravity IDE and EasyEDA Pro MCP:
> 1. Final result & demo / Dev environment setup
> 2. Hands-on design to PCBA manufacturing files (Gerber / BOM / CPL)
> 3. Testing & review
> 4. Behind-the-scenes philosophy (ANDON development & working with AI)
>
> Before I kick off, could you confirm a few details?
> 1. **Deliverable scope**: Is covering up to **PCBA file generation & ordering** enough for the initial release, or do you also want **received hardware photos / bring-up demo** included? (If hardware delivery is required, I’ll order before Chinese New Year in early Feb.)
> 2. **Language**: I’d prefer **English as the primary language** (with Japanese subtitles/audio added as needed), but let me know if your team prefers Japanese.
> 3. **Coupon & guidelines**: Coupon value/expiration, required hashtags/links, PR disclosure wording, and whether you need a preview before posting.
>
> Looking forward to getting started!

### 日本語返信ドラフト（JP 担当窓口向け）
> 早速のご返信ありがとうございます！ぜひ進めさせてください。
>
> 今回はスピードと分かりやすさを優先し、**全 4 話のミニシリーズ（`AI PCB Design Tutorial 2027`）**として、Antigravity IDE × EasyEDA Pro MCP で **`AT16 UNO`（ATtiny1616 + CH342K による UPDI/UART 分離・eFuse 保護・電流計測・ミニ試作エリアを備えた AI 向け Arduino UNO 互換ボード）**を作る構成で進めたいと考えています。
>
> 1. 結果と実演・必要な開発環境・環境構築
> 2. 実践（PCBA 発注ファイル：Gerber / BOM / CPL 生成まで）
> 3. 試験とレビュー
> 4. 思想と哲学（ANDON 開発・AI 時代の開発プロセス）
>
> 着手前に、以下 3 点だけ認識を合わせさせてください。
> 1. **納品・公開範囲**: まずは **製造前（Gerber / BOM / CPL 生成〜発注画面）まで** で進めて問題ないでしょうか？ それとも **届いた実基板の動作確認まで** 含めるのがご希望でしょうか？（実基板まで必要な場合は、2 月初旬の春節前に発注するスケジュールを組みます）
> 2. **言語**: こちらとしては **英語ベース（必要に応じて日本語字幕・音声を差し込み）** で制作したいと考えていますが、御社側のご希望は英語／日本語のどちらでしょうか？
> 3. **クーポン・レギュレーション**: クーポンの内容と有効期限、指定ハッシュタグ・リンク・PR 表記、事前確認の要否など。
>
> ご確認よろしくお願いいたします！

---

## 4. 実行ロードマップ（スピード優先）

| フェーズ | タスク | 備考 |
| :--- | :--- | :--- |
| **Step 1（今すぐ）** | JLCPCB へ上記 3 点の確認返信 | ゴールライン（製造前 vs 実基板到着）と言語を確定 |
| **Step 2（並行）** | `AT16 UNO` の最小仕様確定 & 動画専用リポジトリ作成 | `CORE-U v3` の検証済み回路を流用し、最小構成で立ち上げ |
| **Step 3（並行）** | GPU マシンで OBS 1 分テスト & ミニ練習 | スライド＋ゆっくり英語＋画面操作の「間」と可読性を確認 |
| **Step 4** | `AT16 UNO` 設計 → Gerber / BOM / CPL 生成（録画） | そのまま `#2` のメイン素材になる |
| **Step 5（条件次第）** | JLCPCB 発注（クーポン適用）→ 実基板 Bring-Up | 実基板が要件なら春節（`2027-02-06`）前に発注 |
| **Step 6** | `#1`〜`#4` 編集・公開（X 投稿・リポジトリ公開） | ラストで軽く `ARLE.cc` / `ADX` へ導線 |

---

## 5. チェックリスト

- [ ] JLCPCB へ確認返信を送信（ゴールライン／言語／クーポン・レギュレーション）
- [ ] JLCPCB 返答を受けて、言語（英語ベース vs 日本語）と実基板要否を確定
- [ ] `AT16 UNO` 仕様確定（`CORE-U v3` からの流用範囲・ポート構成・試作エリア・シルク図）
- [ ] `AT16 UNO` 動画専用リポジトリのクリーン切出し
- [ ] GPU マシンでの OBS 1 分テスト（文字サイズ・マイク・英語の「間」）
- [ ] 2〜3 分のミニ動画 1 本で制作パイプラインを 1 周練習
- [ ] `AT16 UNO` 設計〜PCBA ファイル生成の収録（`#2` 素材）
- [ ] *(必要時)* JLCPCB クーポン適用で発注 → 受領・実機 Bring-Up（`#3` 素材）
- [ ] `#1`〜`#4` 制作・字幕・公開（PR 表記・`ARLE.cc` 導線）
