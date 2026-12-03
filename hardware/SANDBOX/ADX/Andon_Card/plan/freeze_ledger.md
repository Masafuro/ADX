<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Andon CARD 仕様・工程凍結台帳（Freeze Ledger）

- **適用フレームワーク**: **ANDON 開発（ANDON Development）**
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.4**）
- **適用規約**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0）＋ [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)（v1.0 Approved）＋ [plan/development_plan.md](development_plan.md)
- **適用プロファイル**: `Full PCBA`（2 層 FR4 1.6 mm 1 oz / JLCPCB 5 枚 PCBA 発注レディ）
- **状態定義**: `Open → In Progress → Review Ready → Frozen`（G2 頁状態：`Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`）

---

## 1. 全 Gate 進捗台帳（G0 〜 G10）

| Gate | フォルダ / 正本 | スコープ（有限区画） | 状態 | 凍結日 | 備考 / ハッシュ証跡 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **G0** | [`concept.md`](../concept.md), [`plan/`](./), [`parts_db/`](../parts_db/) | 仕様 6 項目確定・専用部品棚構築（原本 PDF ＆ EasyEDA 実測）・環境プリフライト | **`In Progress`** | — | `concept.md` 6 項目 ★A 確定・`development_plan.md` 立案完了。次は専用部品棚 `parts_db/` 構築 ＆ 環境プリフライト |
| **G1** | `1_architecture/` | 全体契約・3M 親頁マニフェスト・初期記名規約・`NT*` マップ・絶縁/EMC/光柱契約 | `Open` | — | G0 凍結後着手 |
| **G2** | `2_pages/` | PBP 回路図自律連続生成・毎頁独立 Read-Only PDF 監査・バッチ人間検収 | `Open` | — | G1 凍結後着手 |
| **G3** | `3_nets/` | 統合 SCH・`One Net, One Rule`・全パッド幅事前監査・3-Way BOM・Priority Tier・独立横断監査 | `Open` | — | G2 凍結後着手 |
| **G4** | `4_preplace/` | 8858 禁止帯 8/8・`M1〜M4`・光柱 NPTH 穴・人間 `Lock` 協働 Pre-Place（配線ゼロ） | `Open` | — | G3 凍結後着手 |
| **G5** | `5_route/` | 同率なし Net Ranking・小バッチ協働配線（差動/水晶/電源聖域保全）・`NT*` 同期 | `Open` | — | G4 凍結後着手 |
| **G6** | `6_finish/` | **電気的フィニッシュ**（Bottom 基準 GND・絶縁帯抜・専用ビア・コプレーナガード・Total DRC `0`） | `Open` | — | G5 凍結後着手 |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（Top ベタ・貫通ビア・熱/EMC/銅バランス・最終銅箔ハッシュロック） | `Open` | — | G6 凍結後着手 |
| **G8** | `8_ux_silk/` | 多角 UX レビュー・縦置き正立両面シルク・`USER_GUIDE` / `DEVELOPER_REFERENCE`（銅箔不変） | `Open` | — | G7 凍結後着手 |
| **G9** | `9_release/` / `release_jlcpcb/` | 製造出図・全定量ゲート・独立バイナリ/PCBA 監査・JLCPCB 発注パック確定 | `Open` | — | G8 凍結後着手 |
| **G10** | `10_bringup/` | 実機受入・通電/LAN/LED/SW/BMC 実測・3D 光柱フィッティング（製造後） | `Open` | — | G9 製造発注後 |

---

## 2. G0 部品棚確定リスト（`parts_db/parts.sqlite` — 構築予定）

*(※ G0 部品棚構築完了時に全品番・JLCPCB Class・原本 PDF SHA-256・EasyEDA ピン実測結果をここへ記録する)*

---

## 3. 解凍（Unfreeze）・アンドン・変更履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-12-03` | **立ち上げ** | `Andon_Card` 全体 | ADX 1st ONE 実用拡張カード ＆ ANDON 開発 v0.4（`Full PCBA` プロファイル）第 1 号プロジェクトとして立ち上げ。 | 人間ディレクター |
| `2026-12-03` | **G0 仕様確定 ＆ 計画立案** | `concept.md`, `plan/development_plan.md`, `plan/freeze_ledger.md` | [concept.md](../concept.md) §6 の 6 項目すべてについて推奨案 ★A を採用確定。ANDON v0.4（G0〜G10）に準拠した開発計画書および凍結台帳を初期作成した。 | 人間ディレクター |
