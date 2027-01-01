<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Carrier for QT Py 仕様・工程凍結台帳（Freeze Ledger）

- **対象ボード**: `ADX Carrier for QT Py`（PCBA 完成品・`Light CARD` プロファイル）
- **適用規約**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md) ＋ [plan/development_plan.md](development_plan.md)
- **状態遷移**: `Open → InProgress → Audited → ReadyForApproval → Frozen`（遡及時は `Unfrozen / STALE` を明記）

---

## 1. Macro Gate 状態一覧（`G0` 〜 `G10`）

| Gate | フォルダ | スコープ | 状態 | 独立監査 | 承認ファイル | 凍結日 | 主要ハッシュ / 備考 |
| :-: | :--- | :--- | :-: | :-: | :--- | :-: | :--- |
| **G0** | `0_concept/` | 確定仕様・MCP プリフライト・検証済み部品棚（実装12＋非BOM5） | **`Frozen`** | — | [0_concept/approval.md](../0_concept/approval.md) | `2027-01-01` | `parts_shelf.json`: `f01103b1...` / `concept.md` v1.2: `4ee78266...` |
| **G1** | `1_architecture/` | PBP 親頁マニフェスト・記名マップ・NetPort & 非 BOM 契約 | **`Frozen`** | — | [1_architecture/approval.md](../1_architecture/approval.md) | `2027-01-01` | `manifest`: `e2f31f4d...` / `contract`: `876c531a...`（4 頁・13 実装・`NT*=0`） |
| **G2** | `2_pages/` | `Schematic Ranking`・順位付き PBP 回路図・毎頁独立 PDF 監査 | **`Frozen`** | **PASS (`FAIL=0`)** | [2_pages/approval.md](../2_pages/approval.md) | `2027-01-01` | `netlist`: `3d3c060d...` / `bom`: `f1d168c5...` / `drc`: `0/0` |
| **G3** | `3_nets/` | 統合 ERC/DRC・`One Net, One Rule`・パッド幅監査・3-Way BOM | **`Frozen`** | **PASS (`FAIL=0`)** | [3_nets/approval.md](../3_nets/approval.md) | `2027-01-01` | `net_rules`: `8af55629...` / `pad_audit`: `0` 違反 / `3-way BOM`: PASS |
| **G4** | `4_preplace/` | 8858 機構ロック・協働 Pre-Place・未配線 DRC `0` | **`Frozen`** | — | [4_preplace/approval.md](../4_preplace/approval.md) | `2027-01-01` | `preplace_plan`: `228e4c1e...`・未配線 DRC `0` |
| **G5** | `5_route/` | 厳密 `Net Ranking`・小バッチ協働信号配線（左プロト侵入 0） | **`Frozen`** | — | [5_route/approval.md](../5_route/approval.md) | `2027-01-01` | `16/16` 非 GND 配線完・`L1=81.5%`・左プロト侵入 `0`・非接続 DRC `0` |
| **G6** | `6_finish/` | 電気的フィニッシュ（Bottom 基準 GND・専用ビア・Total DRC `0`） | **`Frozen`** | — | [6_finish/approval.md](../6_finish/approval.md) | `2027-01-01` | Total DRC `0`（17/17 ネット 100% 導通）・専用 SMD GND ビア `12` 個・左プロト内包 `0/229` |
| **G7** | `7_total_finish/` | トータル銅箔フィニッシュ（Top ベタ・貫通ビア・銅箔ロック） | **`Frozen`** | — | [7_total_finish/approval.md](../7_total_finish/approval.md) | `2027-01-01` | `copper_lock_sha256`: `9cd63970...`（Total DRC `0`・ビア `66`・L1/L2 対称ベタ） |
| **G8** | `8_ux_silk/` | 銅箔不変下 多角 UX レビュー・シルク・3D 目視・ガイド | **`Frozen`** | — | [8_ux_silk/approval.md](../8_ux_silk/approval.md) | `2027-01-01` | `copper_lock_sha256` 完全一致・Total DRC `0`・実 Gerber `GTO/GBO` 検証済 |
| **G9** | `9_release/` | 製造出図・独立バイナリ/DFM 監査・フロントプレート・発注パック | **`Frozen`** | **PASS (`FAIL=0`)** | [9_release/approval.md](../9_release/approval.md) | `2027-01-01` | 独立監査 `17/17 PASS`・`SHA256SUMS.txt` OK・フロントプレート 2 種干渉 `0.0000 mm³`・Layer B JLCPCB 確定 |
| **G10** | `10_bringup/` | 実機受入・電気/熱/無線実測・次版 FB | `Open` | — | — | — | *(製造後)* |

---

## 2. G2（`2_pages/`）PBP 頁別台帳（G1 凍結により展開）

| Rank | Tier | Page ID | ページフォルダ | 親部品（Ref / MPN / LCSC） | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 | 凍結日 |
| :-: | :-: | :-: | :--- | :--- | :-: | :-: | :-: | :-: |
| `#01` | **S** | `S01` | `2_pages/S01_BUS_BOX20P/` | `CN0101` / `2.54-2*10PBent Header` / `C9144` | **`Frozen`** | **PASS** | `3d3c060d...` (統合) | `2027-01-01` |
| `#02` | **S** | `S02` | `2_pages/S02_QTPY_SLOT/` | `J0201`(+`J0202`) / `HX PM2.54-1x7P TP-YQ` / `C42379199` | **`Frozen`** | **PASS** | `3d3c060d...` (統合) | `2027-01-01` |
| `#03` | **A** | `S03` | `2_pages/S03_FRONT_QT/` | `J0301` / `SM04B-SRSS-TB(LF)(SN)` / `C160404` | **`Frozen`** | **PASS** | `3d3c060d...` (統合) | `2027-01-01` |
| `#04` | **B** | `S04` | `2_pages/S04_BREAKOUT_16P/` | `J0401` / `1x16P THT Pads (Unpop)` / `C56435440` | **`Frozen`** | **PASS** | `3d3c060d...` (統合) | `2027-01-01` |

---

## 3. 解凍（Unfreeze）・アンドン・Waiver 履歴

| 日付 | 区分 | 対象 Gate | 理由・内容 | 承認者 |
| :---: | :-: | :-: | :--- | :---: |
| `2027-01-01` | **立ち上げ** | `G0` | 旧 `v0.3`（BFF デュアル案）の違和感を全面レビューし、`concept.md` v1.0（PCBA 完成品・フロント `STEMMA QT`・左寄せ `1×16P`・右上 2 階建て・RA ボックスヘッダ・左 229 穴プロト）を確定。ANDON 開発（v0.5 / `Light CARD`）計画書・凍結台帳を創設。 | ユーザー承認済 |
| `2027-01-01` | **ANDON 解決** | `G0` | `H=3.5mm` ソケット不在・一部 TVS/PTC 欠品・LED EOL/青LED 3.3V リスクを検知して停止。全品在庫 `≥ 8,361` の検証済み部品棚（`C42379199` SMD `H=5.0mm`, `C208467` 750mA PTC, `C2980406` SMF6.0A, `0805 Basic` 緑/黄 LED, `C9144`, `C160404` `Xc=50.6`）確定。さらに専用キャリア再検討によりカットジャンパ `SJ` を全廃（0 個・裏面一枚岩ベタ GND 化）し、非 BOM パターン 5 種を棚登録して `concept.md` v1.2 へ同期。 | ユーザー承認済 (`12:22 JST`) |
| `2027-01-01` | **仕様整合・改訂** | `G9` | 実 Gerber 光学マーカーレビューで Top `M4 (82,14)` の `5.0×5.0 mm` 白ベタ枠（JLCPCB `Mark on PCB` 用）を確認。`8858 Form Factor v0.2 §7.2`（および関連規約 JA/EN 計 6 ファイル）を「固有記述禁止ではなく、汎用配布（Layer A）と製造業者別発注パック（Layer B）で発注先に応じて切り替える」表現へ改訂し、`9_release/g9_release_report.md` の JLCPCB 発注チェックリストへ `Mark on PCB = 2D Barcode only / 5×5 mm / Specify Position` ＋ `Confirm Production File` を明記。 | ユーザー合意済 |
