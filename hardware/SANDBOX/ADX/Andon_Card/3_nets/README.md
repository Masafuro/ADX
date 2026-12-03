<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3: 統合回路図・ネット制約ロック・パッド幅事前監査・3-Way BOM ロック（`3_nets/`）

- **状態**: **`Review Ready`**（ANDON Gate 3 独立敵対的クロスページ監査 **`PASS WITH NOTES` / `FAIL: 0 / WARN: 3 / PASS: 4 clean + 2 with notes` / `CLEARED`** → 人間承認待ち：`3_nets/approval.md` 未発行）
- **統合 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Andon_Card_INTEGRATED`（UUID: `0be5d8f9940ea0185b08cf008bcf32df6f70cb871bbc783a45a5720d74cc27b3` / PCB UUID: `e579b845eeee1092`）
- **最終更新日**: 2026-12-03

---

## 1. Gate 3 成果物インデックス（検収対象一式）

| 区分 | ファイル | 内容・検証結果 |
| :--- | :--- | :--- |
| **独立監査 (Gate 3)** | [`cross_page_audit.md`](cross_page_audit.md) | 隔離 Read-Only サブエージェントによる全 6 項目（`P3-01`〜`P3-06`）敵対的横断監査。**`PASS WITH NOTES`（`FAIL: 0 / WARN: 3`、`CLEARED`）** |
| **人間レビュー書** | [`net_review.md`](net_review.md) | 全 11 NetClass・2 差動ペア（`ETH_TX`/`ETH_RX`）・50 ネット・4 点 `NT*`・`TOPO-01`〜`08` 下流契約一覧 |
| **★ パッド幅事前監査** | [`pad_width_audit.json`](pad_width_audit.json) | 全 50 ネット / 全 **243 接続ピン** を `parts.sqlite` × `catalog.json` で自動突合 → **ブロッカー `0` 件・Constraint Region `0` を事前証明** |
| **3-Way BOM ロック** | [`bom_lock.md`](bom_lock.md) / [`final_bom.csv`](final_bom.csv) | EasyEDA 統合製造 BOM × 16 頁 `sheet.json` × `parts.sqlite` **100% 一致**：実部品 **78 点 / 36 ユニーク LCSC 品番**（Basic 17 / Extended 19・`NT*` 混入 **`0` 件**・3D モデル **36/36**・最低在庫 `7,284` 個・5 枚試作時パーツ `\$8.6605`/枚、100 枚目安 `\$6.1112`［実ティア `\$5.9420`］） |
| **ネット棚卸正本** | [`net_inventory.json`](net_inventory.json) | 全 50 ネット・82 PCB フットプリント（実 78 + `NT*` 4）・243 接続ピン + 22 意図的 N.C.・R9 SHA-256 16 頁埋め込み |
| **ルール正本 JSON** | [`net_rules.json`](net_rules.json) | 11 NetClass・2 差動ペア・`Safe Spacing` Pad/Track 分離・全ビア `>= 0.30 mm`・`region_rules_phase4_5: []`・`TOPO-01`〜`08` |
| **統合 SCH 証拠** | [`integrated/sch_drc_report.json`](integrated/sch_drc_report.json)<br>[`integrated/sch_netlist_verify.json`](integrated/sch_netlist_verify.json)<br>[`integrated/sch_bom_easyeda.csv`](integrated/sch_bom_easyeda.csv) | 統合 SCH DRC **`strictPass = true`**（Error `0` / Warn `0` / Float `0` / `SHOWDANDLING` `0`）、ネットリスト `50/50` 一致（`errors = 0`）、製造 BOM 36 行（78 点、`NT*` 0 件） |
| **PCB ルール注入証拠** | [`integrated/pcb_rules_applied.json`](integrated/pcb_rules_applied.json)<br>[`integrated/project_ref.json`](integrated/project_ref.json) | PCB インポート **82** フットプリント（実 78 + `NT*` 4）・**50** ネット・**11/11** NetClass・**2/2** 差動ペア・**50/50** NetColor 読戻し 100% 一致・**ライブ未配線パッド DRC `0` 件** |

---

## 2. Gate 3 達成ハイライト ＆ 残存 `WARN` 引継ぎ（3 件）

1. **統合 SCH `strictPass = true` ＆ 100% ガルバニック絶縁のグラフ証明**:
   - 全 16 頁統合で Error `0` / Warning `0` / Float `0` / `SHOWDANDLING` `0` を達成。全 82 部品ネットリストの BFS 探索により、`BMC_ISO_A / BMC_ISO_B` が一次側（`GND` / `3V3` / `VBUS`）と完全に絶縁されていることを機械証明した。
2. **全 243 ピン パッド幅事前監査 ＆ EasyEDA Pro 実ルール注入 (`Live DRC = 0`)**:
   - 全 50 ネット・243 接続ピンでブロッカー `0` 件・Constraint Region `0` を事前実証し、EasyEDA Pro 統合 PCB へ 11 NetClass・2 差動ペア・50 色を実注入してライブ未配線パッド DRC **`0` 件**を確認した。
3. **残存 `WARN` 3 件（すべて非ブロッキング・G4/G5 引継ぎ明記済）**:
   - **`WARN-P3-03-A`**: `POWER_2A` の `minWidth` を `N_D0101` (`SMF12A`, `1.001 mm` パッド) に適合させるため `1.00 mm`（`default = 1.50 mm`）へ設定（1oz `> 2.5A` 許容 vs 0.40A 最大負荷で電気的安全）。G4/G5 では `VBUS` 主幹線を **`>= 1.50 mm` ＋ `CN0101.17–20` `2×2` ベタ** で配線する。
   - **`WARN-P3-03-B`**: EasyEDA ライブ `readbackNetByNet` が空のため、`BMC_ISO` 対一次側 **`>= 2.0 mm`** 絶縁障壁を G4 で明示的 L1/L2 Keepout Void ポリゴン（および可能なら Net-by-Net 2.0 mm ルール）として CAD 強制する。
   - **`WARN-P3-05-A`**: `bom_lock.md` の 100 枚時パーツ原価 `\$6.1112` は各品番 100 個単価で保守積算した値であり、実 100 枚発注ティア（`qty × 100`）では **`\$5.9420`/枚**（`-\$0.1692` 割安）。5 枚試作（`\$8.6605`）・10 枚（`\$7.7362`）は実ティア完全一致。

---

## 3. 次のアクション（人間承認ゲート）

上記ファイルをご確認いただき、問題なければ `3_nets/approval.md` を作成・ご署名ください（PBP v3.0 R10 に従い AI は作成しません）。承認・凍結を確認次第、**Gate 4（`4_preplace/`：`8858` 禁止帯 8/8・`M1〜M4`・1 列 3 段パトライト光柱 NPTH 穴・`BMC` 絶縁障壁・人間 `Lock` 協働 Pre-Place）** へ移行します。
