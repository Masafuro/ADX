<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 — Phase 3 実行計画書 v2（`3_nets/` ネットレビュー ＆ 配線ルール自動注入）

- **版数**: **v2.0**（2026-11-30 改訂 — [PBP_development_rules.md](PBP_development_rules.md) v2.0 準拠）
- **前提**: `2_pages/S01..S14` 全 14 ページ `Frozen`
- **主語**: 部品（ノード）ではなく、**全 47 ネット（エッジ）** を主語に、命名・構造的漏れ・配線ルールを横断レビューし、EasyEDA Pro 統合プロジェクトの `pcb_Drc` / `pcb_Net` へ直接差し込む。

---

## 実行フロー（`3_nets/` ライフサイクル）

1. **`P3-1` 統合ビルド ＆ 統合 SCH DRC `strictPass = true` 実証（`Open → Integrated`）**
   - `node scripts/build_schematic.mjs --masses 2_pages/*/sheet.json --new-project --out-dir 3_nets/integrated`
   - 凍結済 `2_pages/S*` へは一切書き込まず、`3_nets/integrated/` へ統合 DRC（`strictPass = true`、エラー 0・警告 0・`SHOWDANDLING` 0）・統合ネットリスト（100% 一致）・統合 BOM・`project_ref.json`（全 14 頁 `source_sheets_sha256` 埋め込み）を出力する。
   - 統合ネットリストから全 47 ネットの棚卸し表 `3_nets/net_inventory.json` を自動生成する。
2. **`P3-2` 全 47 ネット対話レビュー（`Integrated → NetReviewed` / 問題時は `ReworkNeeded`）**
   - 機能グループ別（①電源・GND、②アナログ計測・保護、③USB・UPDI・制御、④ADX-BUS 11 本、⑤LED・ローカル）に人間と対話し、以下 3 点を確定する：
     - **A. 命名チェック**（例：`USB_VBUS` vs `USB_POW_VBUS`、`USB_COM_EN` vs `USB_COM_DET`）
     - **B. 構造的漏れチェック**（テストポイント・M3 取付穴の扱い・逆流・容量／電流／熱収支）
     - **C. 配線ルール確定**（NetClass・配線幅 min/def/max・ビア径・USB `90Ω` 差動ペア・ネット間クリアランス隔離・色分け・配置／DFM 制約）→ `3_nets/net_rules.json` ＆ `3_nets/net_review.md` へ保存。
   - **前工程への戻り（R7）**: 命名改名（Class-A）や TP/M3 ページ追加・定数変更（Class-B）を決めた場合は、`2_pages/` を正規 Unfreeze → 修正 → 再凍結し、`P3-1` を再実行して `source_sheets_sha256` を新鮮（`FRESH`）に戻す。
3. **`P3-3` EasyEDA Pro への配線ルール自動注入 ＆ 読み戻し検証（`NetReviewed → RulesInjected`）**
   - 統合 `.eprj3` にて `pcb_Document.importChanges()` 実行後、`3_nets/net_rules.json` を読み込むスクリプトで `eda.pcb_Drc`（`createNetClass`, `createDifferentialPair`, `overwriteNetRules`, `overwriteNetByNetRules`, `overwriteRegionRules`）と `eda.pcb_Net.setNetColor` を自動注入し、読み戻し一致を `3_nets/integrated/pcb_rules_applied.json` へ記録する。
4. **`P3-4` 別コンテキスト横断敵対監査 ＆ 最終 BOM 3 点ロック（`RulesInjected → Audited`）**
   - クリーンな `research` サブエージェントが「統合ネットリスト × `net_rules.json` × 原本 PDF × `ADX_PINOUT.md`」を横断敵対監査し、`3_nets/cross_page_audit.md`（`FAIL = 0` 必須）を出力。
   - ①統合 EasyEDA BOM × ②全凍結 `2_pages/*/sheet.json` × ③`parts.sqlite` を 3 点完全突合し、試作小ロット（5〜10 枚：Extended 15 品目フィー影響含む）と量産 120 枚のコスト分析を `3_nets/bom_lock.md` / `3_nets/final_bom.csv` へ確定。
5. **`P3-5` Phase 3 人間最終検収 ＆ 凍結（`Audited → Frozen`）**
   - `3_nets/approval.md` の承認をもって Phase 3 を `Frozen` とし、ルール注入済の統合 `.eprj3`・`3_nets/net_rules.json`・`3_nets/final_bom.csv` を `4_pcb/` へ正式引き渡し。
