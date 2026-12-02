<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3: 統合回路図・ネット制約ロック・BOM 3 点確定（`3_nets/`）

- **状態**: **`Documented`**（PBP v3.0 Gate 2 独立監査 **`PASS WITH NOTES` / `FAIL: 0` / `CLEARED`** → 人間承認待ち：`3_nets/approval.md` 未発行）
- **統合 EasyEDA Pro プロジェクト**: `Sandbox_ADX_CORE_U_v3_INTEGRATED`（UUID: `f095edfff0154b74bc472f7efcd987a6a8eba8256b6bc83b481318487fc17b52`）
- **最終更新日**: 2026-12-01

---

## 1. Phase 3 成果物インデックス（検収対象一式）

| 区分 | ファイル | 内容・検証結果 |
| :--- | :--- | :--- |
| **独立監査 (Gate 2)** | [`cross_page_audit.md`](cross_page_audit.md) | 隔離 Read-Only サブエージェントによる全 6 項目（`P3-01`〜`P3-06`）横断監査。**`PASS WITH NOTES`（`FAIL: 0 / WARN: 3 / PASS: 6`、`CLEARED`）** |
| **人間レビュー書** | [`net_review.md`](net_review.md) | 9 NetClass・全 58 ネット設計根拠、全 10 点 `NT*` 役割一覧、13×13 離隔・ビア `>= 0.30 mm`・`TOPO-01`〜`08` 申し送り一覧 |
| **BOM ロック書** | [`bom_lock.md`](bom_lock.md) / [`final_bom.csv`](final_bom.csv) | 4 点完全突合 PASS（**実部品 60 点 / 30 品番**・Basic 15 / Extended 15・**`NT*` BOM 混入 0 件**）。120 枚単価 `\$4.8647`（厳密）〜`\$4.9771`（保守）vs 上限 `\$6.50` |
| **ネット棚卸正本** | [`net_inventory.json`](net_inventory.json) | 全 58 ネット・全 70 フットプリント（実 60 + `NT*` 10）・全 233 接続ピン + 意図的 NC 8 ピン・R9 SHA-256 14 頁埋め込み |
| **ルール正本 JSON** | [`net_rules.json`](net_rules.json) | 9 NetClass・1 差動ペア（`DIFF_USB_COM`）・`CLR_030MM` 個別バインド・`U101_FANOUT` Region Rule・10 点 `NT*` 規則・`TOPO-01`〜`08` |
| **統合 SCH 証拠** | [`integrated/sch_drc_report.json`](integrated/sch_drc_report.json)<br>[`integrated/sch_netlist_verify.json`](integrated/sch_netlist_verify.json)<br>[`integrated/sch_bom_easyeda.csv`](integrated/sch_bom_easyeda.csv) | 統合 SCH DRC **`strictPass = true`**（Error `0` / Warn `0` / Float `0` / `SHOWDANDLING` `0`）、ネットリスト `58/58` 一致（`errors = 0`）、`NT*` BOM 0 件 |
| **PCB ルール注入証拠** | [`integrated/pcb_rules_applied.json`](integrated/pcb_rules_applied.json)<br>[`integrated/project_ref.json`](integrated/project_ref.json) | PCB インポート `70` フットプリント・`58` ネット・9/9 NetClass・58/58 NetColor 読戻し 100% 一致・**未配線パッド DRC エラー `0` 件** |

---

## 2. Phase 3 達成ハイライト（v2 → v3 進化点）

1. **真の `One Net, One Rule`（細線妥協ゼロ）を達成**:
   - `POWER_2A`（`USB_POW_VBUS`, `VBUS_EFUSE`, `VBUS_PROT`）を **`minWidth = 1.20 mm` / `default = 1.50 mm`** に厳格ロック（8 点 `NT*` で全細線分岐を隔離）。
   - `POWER_LOGIC`（`3V3`, `VBUS_PROT_LDO`, `CH342_V3`）を **`minWidth = 0.40 mm` / `default = 0.40 mm`** に厳格ロック（v1.1 追加の `N_NT0803`/`N_NT0901` により全 18 接続パッドの実測幅 `>= 0.400 mm` を直接実証）。
   - 全 9 NetClass のビア穴径を **`>= 0.30 mm`** に統一（`0.25 mm` 微小穴 0 件・JLCPCB 経済仕様完全適合）。
2. **統合 SCH DRC ＆ PCB 未配線パッド DRC 完全ゼロ**:
   - 14 頁統合により単頁時のクロスページ `SHOWDANDLING` 警告も完全解消し `strictPass = true`（`verbose = []`）。
   - 全 70 フットプリント（`NT*` 10 点含む）を PCB インポートしルール注入後、ライブ未配線パッド DRC **`0` 件**を確認。
3. **Gate 2 独立監査での有益な先行キャッチ（`WARN` 3 件・`FAIL` 0 件）**:
   - **`WARN-01`（`J0601.A9/B9` 出口窓 `1.1495 mm`）**: Phase 5A で Top 層ベタ銅（Solid Region）接続または局所 `J101_FANOUT` Region Rule（`min=0.70 mm, <= 0.50 mm`）で対処予定（グローバル `POWER_2A min=1.20 mm` は一切緩和しない）。
   - **`WARN-02`（差動ペア `"default"` 表記）**: `default` 値自体が `DIFF_USB_COM` と 100% 同一値で実効等価。Phase 5A 着手時に GUI で目視確認。
   - **`WARN-03`（120 枚ティア計算）**: `bom_lock.md` の `\$4.9771` は保守的見積であり、`120×Qty` 厳密ティアではさらに安価な **`\$4.8647`/枚**（残枠 `\$1.6353`/枚）。

---

## 3. 次のアクション（人間承認ゲート）

人間マネージャーにて上記ファイルをご確認いただき、問題なければ [`3_nets/approval.md`](approval.md) を作成してください（PBP v3.0 R10 に従い AI は作成しません）。承認・凍結を確認次第、**Phase 4（`4_preplace/`：配線ゼロ 8858 協働 Pre-Place）**へ進行します。
