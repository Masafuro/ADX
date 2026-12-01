<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3: `3_nets/` — ネットレビュー ＆ 配線ルール注入層

- **状態**: **`Frozen`**（[freeze_ledger.md](../plan/freeze_ledger.md) — 凍結日 `2026-12-01`・承認書: [approval.md](approval.md) / `masafuro` `2026/12/01 11:17`・独立横断監査 Rev 2 `PASS WITH NOTES` [`FAIL: 0`]）
- **運用規約（SSOT）**: [PBP_development_rules.md](../plan/PBP_development_rules.md)（R1, R5, R7, R8）
- **実行計画**: [phase3_integration_plan.md](../plan/phase3_integration_plan.md)
- **役割**: Phase 2（`2_pages/`）で凍結した全ページを横断し、全ネット（エッジ）の **①命名一貫性、②構造的漏れ、③実行可能配線ルール（`net_rules.json` → EasyEDA `pcb_Drc`/`pcb_Net` 自動注入）** をレビュー・凍結する。

---

## アンドン即停止の原則（Phase 3 最上位規約 / R1）

> [!CAUTION]
> **Phase 3 において以下のいずれかを検知した瞬間、AI は無断修正・押し切り・試行錯誤の継続を行わず即座に作業を停止（アンドン）すること。**  
> 停止時は必ず **①観測事実（ログ・数値・ネット名）・②原因または違和感の正体・③選択肢（前工程リワーク Class-A / Class-B 等）** の 3 点を人間マネージャー（`masafuro`）へ報告し、合意を得てから再開する。

### Phase 3 固有のアンドン発動条件
1. **統合ビルド・DRC・ネットリスト不一致**:
   - 全頁統合 SCH DRC が `strictPass = true`（エラー 0・警告 0・浮遊ピン 0・`SHOWDANDLING` 0）にならない、または統合ネットリスト SSOT 突合で 1 ピンでも不一致が出た場合。
   - 同一エラーでのリトライが 2〜3 回続いた場合。
2. **凍結ページ（`2_pages/`）への変更が必要な発見（前工程への戻り）**:
   - ネットレビューで **命名改名（Class-A）** や **部品追加・定数変更・テストポイント／M3 穴新設（Class-B）** が必要と判断された場合。
   - **禁止**: 人間マネージャーの明示的 Unfreeze 宣言と `freeze_ledger.md` 記録なしに `2_pages/` 配下を編集してはならない。
3. **依存ハッシュ鮮度エラー（`[STALE]` / R8）**:
   - `2_pages/S*/sheet.json` の SHA-256 と `3_nets/` 記録ハッシュの不一致（`[STALE]`）が検出された場合（再統合なしで下流ステップ・凍結へ進むことを厳禁とする）。
4. **EasyEDA 配線ルール注入（`pcb_Drc` / `pcb_Net`）の不整合**:
   - `net_rules.json` の自動注入後に読み戻し値が一致しない、または実パッド幅等と矛盾して即座に破綻するルールが見つかった場合。
5. **別コンテキスト横断監査 `FAIL` / BOM 3 点突合不一致**:
   - `cross_page_audit.md` で `FAIL` が 1 件でも報告された場合、または EasyEDA BOM × `2_pages/` × `parts.sqlite` の 3 点突合に 1 品番・1 数量でもズレが出た場合。
6. **前提崩れ・構造的違和感**:
   - ルール内で解けない事象や、「このまま進めると Phase 4（`4_pcb/`）や試作製造で破綻する」と感じた瞬間。
