<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 0（G0）プリフライト検証レポート — ADX Prototype CARD

- **実施日**: 2026-12-03
- **対象**: `hardware/SANDBOX/ADX/Prototype_CARD/`
- **状態**: **`Review Ready`（条件付き 1 件：EasyEDA Pro Bridge は非・常駐停止中のため G2 着手前に `doctor` ＆ 3 品番ピン実測を実施）**

---

## 1. チェック項目サマリー

| # | プリフライト項目 | 結果 | 詳細・証跡 |
| :-: | :--- | :-: | :--- |
| **1** | コンセプト仕様書 ＆ G0 確定判断（5 項目＋大径ランド案） | **PASS** | [concept.md](../concept.md)（SHA-256 先頭 16: `0434a6d5d28a6b08`） |
| **2** | 開発計画書（ANDON 開発 G0〜G8） | **PASS** | [plan/development_plan.md](development_plan.md)（SHA-256 先頭 16: `12198b3199e7fd57`） |
| **3** | プロジェクト専用部品棚（`parts_db/parts.sqlite`） | **PASS** | 全 12 品番（`CORE-U` 棚から 9 品番抽出 ＋ 新規 3 品番ライブ取得登録）。SHA-256 先頭 16: `43e2db6ab49c90f9` |
| **4** | 原本メーカー PDF ＆ SHA-256 完全性 | **PASS** | **`12 / 12` PDF ローカルキャッシュ済・全件 SHA-256 一致**（`parts_db/datasheets/`） |
| **5** | `parts_db.py export-review` 自動異常チェック | **PASS (NOTE)** | [parts_db/review_export.yaml](../parts_db/review_export.yaml) 生成済。新規 3 品番（`C50980`, `C2297`, `C2296`）のみ EasyEDA 未接続のため `unmeasured_footprint_geometry` / `unmeasured_sch_pins`（G2 描画前に実測予定）。`C50980` の `low_jlcpcb_stock(2130)` は基本 DNP 部品のため問題なし。 |
| **6** | 共通 `ADX Reducer Pad` ライブラリ | **PASS** | `hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz` v1.1.0（7 デバイス・SHA-256 `76cc94e4...`）確認済 |
| **7** | EasyEDA Pro MCP Bridge (`127.0.0.1:3030`) | **DEFERRED** | 非・常駐運用により現在停止中（`ECONNREFUSED`）。G1（アーキテクチャ契約・オフライン設計）までは Bridge 不要で進行可能。G2 着手前（または任意のタイミング）に Windows 側 `start_easyeda_bridge.bat` 起動後、`doctor` 疎通＋新規 3 品番 `import-easyeda` ピン実測を実行する。 |

---

## 2. 設計上の確認メモ（LED パッケージ選定）

- 当初コンセプト案で `0603` としていた Smart Zone 電源 LED について、JLCPCB ライブ在庫・Basic 区分を照会した結果、`0603` の緑・黄系は Basic 在庫なし（Extended または在庫 0）であった。
- 一方、**`0805` の `C2297`（`KT-0805G` 緑・Basic・在庫 267 万個）と `C2296`（`KT-0805Y` 黄・Basic・在庫 34 万個）** はいずれも JLCPCB Basic（追加フィーダ費 `\$0`）・`-40℃〜+85℃`・原本 PDF 完備であり、しかも **Bare Board ユーザーの手はんだ適性も `0603` より圧倒的に高い**。
- このため部品棚および [concept.md](../concept.md) を `0805` Basic LED（`C2297` / `C2296`）へ統一反映した。
