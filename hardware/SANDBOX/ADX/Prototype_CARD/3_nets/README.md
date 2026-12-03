<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3: 統合回路図・ネット制約ロック・パッド幅事前監査・Bare PCB BOM ロック（`3_nets/`）

- **状態**: **`Review Ready`**（ANDON Gate 3 独立敵対的クロスページ監査 **`PASS WITH NOTES` / `FAIL: 0 / WARN: 2 / PASS: 4` / `CLEARED`** → 人間承認待ち：`3_nets/approval.md` 未発行）
- **統合 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（UUID: `cd61f6af4f14df52a1f1dc348ccf43990fcd16feb9dfc5ef799582ccbef78a7b` / PCB UUID: `4a0de1a7f0ae4aa8`）
- **最終更新日**: 2026-12-03

---

## 1. Gate 3 成果物インデックス（検収対象一式）

| 区分 | ファイル | 内容・検証結果 |
| :--- | :--- | :--- |
| **独立監査 (Gate 3)** | [`cross_page_audit.md`](cross_page_audit.md) | 隔離 Read-Only サブエージェントによる全 6 項目（`P3-01`〜`P3-06`）敵対的横断監査。**`PASS WITH NOTES`（`FAIL: 0 / WARN: 2 / PASS: 4`、`CLEARED`）** |
| **人間レビュー書** | [`net_review.md`](net_review.md) | 全 6 NetClass・19 ネット・2 点 `NT*`・パッド幅全数適合・`TOPO-01`〜`05` 下流契約一覧 |
| **★ パッド幅事前監査** | [`pad_width_audit.json`](pad_width_audit.json) | **ANDON G3 新設ゲート初実証**：全 19 ネット / 全 99 接続ピンを `parts.sqlite` × `catalog.json` で自動突合 → **ブロッカー `0` 件・Constraint Region `0` を事前証明** |
| **Bare PCB BOM ロック** | [`bom_lock.md`](bom_lock.md) / [`reference_bom.csv`](reference_bom.csv) | EasyEDA 製造 BOM = **`0` データ行**（`17/17` `Add into BOM=no / Convert to PCB=yes`、`NT*` 0 件）＋ ユーザー任意手はんだ参考 BOM **15 点 / 12 品番** 3 点突合 PASS（Smart Zone 10 点 `@1=$0.8247` / フル 15 点 `@1=$1.2289`、`C9039` ライブ在庫 `25,207` 確認済） |
| **ネット棚卸正本** | [`net_inventory.json`](net_inventory.json) | 全 19 ネット・17 フットプリント（実 15 + `NT*` 2）・99 接続ピン + 2 意図的 N.C.・R9 SHA-256 4 頁埋め込み |
| **ルール正本 JSON** | [`net_rules.json`](net_rules.json) | 6 NetClass・`Safe Spacing` Pad/Track 分離・全ビア `>= 0.30 mm`・`region_rules_phase4_5: []`・`TOPO-01`〜`05` |
| **統合 SCH 証拠** | [`integrated/sch_drc_report.json`](integrated/sch_drc_report.json)<br>[`integrated/sch_netlist_verify.json`](integrated/sch_netlist_verify.json)<br>[`integrated/sch_bom_easyeda.csv`](integrated/sch_bom_easyeda.csv) | 統合 SCH DRC **`strictPass = true`**（Error `0` / Warn `0` / Float `0` / `SHOWDANDLING` `0`）、ネットリスト `19/19` 一致（`errors = 0`）、製造 BOM `0` 行 |
| **PCB ルール注入証拠** | [`integrated/pcb_rules_applied.json`](integrated/pcb_rules_applied.json)<br>[`integrated/project_ref.json`](integrated/project_ref.json) | PCB インポート `17` フットプリント（実 15 + `NT*` 2）・`19` ネット・`6/6` NetClass・`19/19` NetColor 読戻し 100% 一致・**ライブ未配線パッド DRC `0` 件** |

---

## 2. Gate 3 達成ハイライト

1. **ANDON G3「全パッド幅事前監査」の初実証 (`pad_width_audit.json`)**:
   - 全 19 ネット・99 接続ピンの実測パッド幅を `parts_db/parts.sqlite` と `catalog.json` から自動照合し、**狭パッドブロッカー `0` 件・Constraint Region `0`** を G5 配線突入前に完全証明した。
2. **真の `One Net, One Rule` ＆ EasyEDA Pro 実注入**:
   - `POWER_2A`（`VBUS`: `min 1.20 / def 1.50 mm`）、`POWER_LOGIC`（`min 0.40 / def 0.50 mm`）、`COPLANAR_SIG`（離隔 `0.30 mm`）を含む全 6 NetClass・全ビア `>= 0.30 mm`・外形 `0.508 mm` を EasyEDA Pro へ実注入し、読戻し 100% 一致およびライブ未配線パッド DRC **`0` 件**を確認。
3. **v1.1 Bare PCB 製造契約の 100% 機械実証**:
   - 工場発注用の EasyEDA 統合製造 BOM は **データ `0` 行**（全 17 要素 `Add into BOM = no / Convert to PCB = yes`、`NT*` 混入 `0`）であることを確認しつつ、ユーザー任意手はんだ用の [`reference_bom.csv`](reference_bom.csv) を 3 点突合ロックした。
4. **独立横断監査 `FAIL: 0 / CLEARED`（残存 `WARN` 2 件は G4〜G8 運用・物理確認へ明示引継ぎ）**:
   - **`P3-02` (`WARN`)**: `U0301` 高温/低電圧運用上限および `R0201/R0202` 任意実装 × `3V3` 無給電時スニーク電流（`0.57–0.76 mA`）→ G7 `USER_GUIDE.md` へ明記。
   - **`P3-04` (`WARN`)**: `CN0101` PBT 耐熱・実ドリル径・キー/ラッチ、`U0301` Pin 2 GND 放熱ビア＆Pin 3 `EN` 孤立、`C29823` 実厚 `1.90 mm`、`LED` 手はんだ/超音波洗浄厳禁、`J0401` 無極性シルク → G4〜G8 で実測検証。

---

## 3. 次のアクション（人間承認ゲート）

人間マネージャーにて上記ファイルをご確認いただき、問題なければ `3_nets/approval.md` を作成してください（PBP v3.0 R10 に従い AI は作成しません）。承認・凍結を確認次第、**Gate 4（`4_preplace/`：8858 禁止帯 8/8・ユニバーサル THT/I/O Edge/SMD 配列パラメトリック生成・協働 Pre-Place）** へ進行します。
