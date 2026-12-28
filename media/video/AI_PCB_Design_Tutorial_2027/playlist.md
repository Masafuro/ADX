# YouTube 再生リスト設計 — AI PCB Design Tutorial 2027

- **位置づけ**: 単話の投稿パックや特定ボード（`AT16-UNO` 等）とは分離した、**番組コーナー全体（Google Antigravity IDE × EasyEDA Pro MCP 開発チュートリアル）** の再生リスト用メタデータ。
- **PR／スポンサー方針**: 個別案件の専用リンクやクーポン条件は **ここには記載せず**、対象となる各動画の概要欄で管理する（将来の別スポンサー回とも共存できるようにするため）。

---

## 1. 再生リストのタイトル

- **EN（メイン）**: `AI PCB Design Tutorial 2027 | EasyEDA Pro & Antigravity`
- **JA（多言語設定）**: `AI PCB Design Tutorial 2027｜EasyEDA Pro × Antigravity`

---

## 2. 再生リスト概要欄（コピペ用）

### 英語（メイン）
```text
A practical PCB design tutorial series built with Google Antigravity IDE and EasyEDA Pro (Desktop) connected over MCP — from concept and datasheets to schematic, layout, ordering, and bring-up.

Instead of fast-forwarded timelapses, every episode captures real field notes following the ANDON workflow (G0–G9 + G10): what I thought, what I asked the AI, what came back, and where I stopped to push back or verify the real datasheet. Each episode includes a sanitized verbatim session transcript on GitHub Gist.

Requirements & scope:
- Tools: Google Antigravity IDE + EasyEDA Pro (Desktop edition) over MCP
- EasyEDA MCP setup is skipped in the videos (ask Gemini inside Antigravity IDE to guide you).
- Generalist engineer's AI-collaborative workflow notes — not a circuit theory textbook.

Links:
- ANDON Development Cheat Sheet (EN / JA):
  https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be
- Repository: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- Project site: https://arle.cc
```

### 日本語（多言語設定）
```text
Google Antigravity IDE と EasyEDA Pro（デスクトップ版・MCP 連携）を使った、AI 協働の基板設計チュートリアルシリーズです。構想・データシート確認から、回路図・基板レイアウト・発注・動作確認までの開発工程を扱います。

派手なタイムラプスではなく、ANDON 開発（G0〜G9＋G10 立ち上げ）に沿って「何を考えて・何を投げ・何が返り・どこで止めて確認したか」という現場メモをそのまま記録します。各回のプロンプト・応答の全文ログ（サニタイズ済み）は GitHub Gist で公開しています。

前提・対象範囲：
- 使用環境：Google Antigravity IDE ＋ EasyEDA Pro（デスクトップ版 / MCP 連携）
- EasyEDA MCP の接続手順は動画では省略しています（Antigravity IDE 内の Gemini に聞けば確認できます）。
- 回路理論の講義ではなく、ゼネラリスト寄りエンジニアによる AI 協働設計ワークフローの記録です。

リンク：
- ANDON 開発チートシート（EN / JA）:
  https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be
- リポジトリ: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- プロジェクトサイト: https://arle.cc
```

---

## 3. シリーズ統一の動画タイトルの型（メモ）

- **推奨（案 A：フック先頭 ＋ シリーズ名フル）**
  - EN: `No.X <Hook> | AI PCB Design Tutorial 2027`
    - 例: `No.1 Don't Let AI Be a Yes-Man | AI PCB Design Tutorial 2027`（60 文字）
    - 例: `No.2 Datasheets & Parts Shelf | AI PCB Design Tutorial 2027`（59 文字）
  - JA: `No.X <フック>｜AI PCB Design Tutorial 2027`
    - 例: `No.1 AIをイエスマンにしない構想設計｜AI PCB Design Tutorial 2027`
    - 例: `No.2 データシート検証と部品棚｜AI PCB Design Tutorial 2027`

---

## 4. YouTube 管理画面設定メモ

- **並び順**: `公開日（古い順）`（`No.1 → No.2 → ...` の順に表示）
- **公式シリーズ設定**: **「この再生リストの公式シリーズとして設定」を ON**（視聴後に自動で次エピソードへ遷移しやすくなる）
- **言語設定**: 英語をデフォルトにし、日本語を翻訳として追加
