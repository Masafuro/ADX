<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ARLE.cc v1 情報設計（IA）— 二層ポータル構造

- **作成日**: 2026-12-20
- **ステータス**: Draft（基本構造合意・細部検討中）
- **前提**: [README.md](README.md)（「サードパーティ1st」・`en` / `ja` / `dev` 多言語方針）

---

## 1. 基本構造：3 つの空間（エントランス / 展示室 / 見学可能なラボ）

ARLE.cc を博物館・美術館の空間構成になぞらえ、**役割の異なる 3 つの空間** を同一リポジトリ（`site/`）内に整理する（詳細：[04_visual_gallery.md](04_visual_gallery.md)）。

```mermaid
flowchart TD
    Top["1. エントランス（前室）<br/>arle.cc ( / · /ja/ )<br/>静かな案内・大きく 2 つの扉"]

    Top --> ADX["3. 見学可能なラボ（Open Lab）<br/>/adx/ · /ja/adx/<br/>独立ヘッダー・サードパーティ1st 規格空間"]
    Top --> Projects["2. 展示室・回廊（Exhibition）<br/>/projects/ · /ja/projects/<br/>絵画・回廊：その他プロジェクト・作品"]

    ADX --> ADX_Spec["収蔵庫・仕様 (Specs)<br/>8858 v0.2 / ADX-BUS v5.0"]
    ADX --> ADX_Build["実験台・作る (Build)<br/>Board / Enclosure / Control"]
    ADX --> ADX_Legal["公開境界・準拠 (Compliance)<br/>商用可否・ライセンス境界・互換性"]
    ADX --> ADX_Ref["第0号実装・持帰 (Reference)<br/>CORE-U / Proto CARD / Enclosure"]

    Projects --> P_List["作品・プロジェクト群（要選定）<br/>余白・短いキャプション・人との関係"]
```

### この構造のメリット
1. **玄関が迷わない**: `arle.cc/` は「① OSHW の ADX」「② その他のプロジェクト」の 2 つを明快に示すだけのシンプルな顔にできる。
2. **ADX の中立性を守れる**: `/adx/` に入った瞬間からヘッダー・ロゴ・ナビゲーションを **ADX 主体（サードパーティ1st）** へ切り替え、ARLE.cc は「運営元／第0号リファレンス実装の 1 つ」として扱う。
3. **将来の独立切り出しが容易**: `/adx/` を自己完結したレイアウト＆コンテンツ構造で作っておけば、将来 `adx.arle.cc` や別ドメインへそのまま分離できる。
4. **運用は 1 つ**: Astro プロジェクト・Cloudflare Pages デプロイ・`en`/`ja`/`dev` 基盤はすべて `site/` の 1 箇所で管理できる。

---

## 2. 2 つの空間の役割・レイアウト分離

| 項目 | ARLE.cc 空間（`/`・`/projects/` 等） | ADX 空間（`/adx/` 配下） |
| :--- | :--- | :--- |
| **主語** | ARLE.cc（ブランド・開発母体） | ADX（オープンハードウェア規格） |
| **役割** | 玄関（2 本柱の案内）、その他プロジェクト、ブランド情報 | **サードパーティ1st** の規格総本山 |
| **ヘッダーロゴ** | `ARLE.cc` | `ADX`（＋小さく `by ARLE.cc` 等） |
| **ヘッダー言語切替** | `English` / `日本語` | `English` / `日本語` |
| **フッター** | ARLE.cc / Backed by 古川企画 ＋ **`dev` 切替ボタン（言語ボタンとは別枠）** | ADX Contributors / Operated by ARLE.cc ＋ **`dev` 切替ボタン（言語ボタンとは別枠）** |

> **`dev` モードの共通性**: どの空間・どのページにいても、フッターの専用ボタンから `dev`（要素名可視化）に切り替えられる設計にする。

---

## 3. URL マップ案（たたき台）

※ 英語がデフォルト（`/`）、日本語は `/ja/` プレフィックス。`dev` は方式確定後に決定（`/dev/` 静的ルート＋`noindex` またはクライアントサイド切替）。

### ARLE.cc 空間
- `/`（`/ja/`）— **ARLE.cc 玄関**（「OSHW の ADX」と「その他のプロジェクト」の 2 本柱）
- `/projects/`（`/ja/projects/`）— **その他のプロジェクト一覧**
- `/about/`（`/ja/about/`）— **About**（活動概要・オープン哲学・運営元 古川企画・連絡先／外部リンク）

### ADX 空間（サードパーティ1st）
- `/adx/`（`/ja/adx/`）— **ADX トップ**（水平分業の地図、ロール別入口、ライセンス境界、ステータス）
- `/adx/board/`（`/ja/adx/board/`）— ボード・拡張カードを作る（`ADX-BUS v5.0`、テンプレート、3層 UX、DFM/Typography）
- `/adx/enclosure/`（`/ja/adx/enclosure/`）— 筐体・機構を作る（`8858 Form Factor v0.2`、CAD、スロットイン筐体）
- `/adx/control/`（`/ja/adx/control/`）— 制御・ソフトを繋ぐ（`ADX_<BOARD>.h`、CLI / MCP 等）
- `/adx/compliance/`（`/ja/adx/compliance/`）— 権利・ライセンス・準拠・互換性（商用・クローズド参入境界）
- `/adx/specs/` — 厳密仕様 SSOT（英語正本、`docs/spec/` と同期またはリンク）
- `/adx/reference/`（`/ja/adx/reference/`）— 第0号実装 / 3点セット（`CORE-U`、プロトタイピングカード、標準筐体）

---

## 4. 次に詰めること（未確定事項）

- [ ] **ARLE.cc 玄関の細かい構成**: 「① ADX」「② その他のプロジェクト」の 2 本柱をどんなレイアウト（2 分割カード／縦 2 セクション等）で見せるか？
- [ ] **「その他のプロジェクト」に載せる具体項目**: 現状リポジトリにある候補（例：Podcast『Off the Breadboard』、WebSerial Flasher / BREAK Explorer 等のツール、Android アプリ `VERSO-2-android`、その他試作や記事など）をどう分類・掲載するか？
- [ ] **ARLE 空間と ADX 空間のトーン差**: 同じデザインシステムのままロゴ・ナビだけ切り替えるか、配色や雰囲気も少し変えるか？
- [ ] **`CORE-U` や Podcast の「住所」**:
  - `CORE-U` → ADX 空間の `Reference`（＋玄関からも見せるか？）
  - Podcast『Off the Breadboard』→ `Other Projects`（メディア枠）か、`ADX` 内の Community か、両方からリンクするか？
- [ ] **`dev` モードの実装方式・表示粒度**（論点 G）
