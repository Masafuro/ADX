<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 v2 — 一元凍結台帳（Freeze Ledger）

- **最終更新**: 2026-12-20
- **現在フェーズ**: **G3 `REVIEW_READY`（100% One Net One Rule / `pad_width_audit PASS` 0 blockers / R9 `[FRESH]` — `3_nets/approval.md` 承認待ち）**
- **不変ハッシュ規約**: 各 Gate 通過時に正本ファイルの SHA-256（先頭 16 桁以上）を記録し、下流からの鮮度検証（R9）に使用する。

| Gate | ステータス | 正本 / 承認書 | SHA-256 (先頭 16 桁) | 備考 |
| :-: | :---: | :--- | :---: | :--- |
| **G0** | `FROZEN` | [`plan/approval.md`](approval.md) / [`parts_db/parts.sqlite`](../parts_db/parts.sqlite) | `fb48765cd625337a` | Bridge 4/4 PASS、部品棚 **21 active / 22 total**（PDF＋EasyEDA 実測＋3D 完備）。全 G0 仕様確定・承認済 |
| **G1** | `FROZEN` | [`1_architecture/approval.md`](../1_architecture/approval.md) / [`architecture_contract.md`](../1_architecture/architecture_contract.md) | `v1.1` (`NT*` 7点) | 2026-12-20 `masafuro` 承認済。G3 遡及で `S01 NT0101/0102` 追加（実部品 34 不変） |
| **G2** | `FROZEN` | [`2_pages/approval.md`](../2_pages/approval.md) / [`2_pages/audit_summary.md`](../2_pages/audit_summary.md) | — | `Sandbox_ADX_CORE_CX5_v2_91596`（`S01 NT0101/0102` 反映済・`strictPass=true`・`Netlist 40/40`・`NT* leak=0`） |
| **G3** | `REVIEW_READY` | [`3_nets/net_rules.json`](../3_nets/net_rules.json) / [`pad_width_audit.json`](../3_nets/pad_width_audit.json) / [`final_bom.csv`](../3_nets/final_bom.csv) | `86de31086356c4ad` / `6353640e3b7a34d2` / `067f0af6ed29166c` | **40 ネット / 158 ピン `PASS (0 blockers)`**・R9 全 3 件 `[FRESH]`・BOM 20 行/34 点 |
| **G2** | `LOCKED_UPSTREAM` | `2_pages/approval.md` | — | G1 完了後着手 |
| **G3** | `LOCKED_UPSTREAM` | `3_nets/approval.md` | — | G2 完了後着手 |
| **G4** | `LOCKED_UPSTREAM` | `4_preplace/approval.md` | — | G3 完了後着手 |
| **G5** | `LOCKED_UPSTREAM` | `5_route/approval.md` | — | G4 完了後着手 |
| **G6** | `LOCKED_UPSTREAM` | `6_finish/approval.md` | — | G5 完了後着手 |
| **G7** | `LOCKED_UPSTREAM` | `7_total_finish/approval.md` | — | `copper_lock_sha256` 確定予定 |
| **G8** | `LOCKED_UPSTREAM` | `8_ux_silk/approval.md` | — | G7 完了後着手 |
| **G9** | `LOCKED_UPSTREAM` | `9_release/approval.md` | — | 最終製造バイナリ監査 |

## 公式 Waiver ログ

*(現時点なし)*

## 改訂・遡及ログ

| 日付 | 内容 |
| :---: | :--- |
| 2026-12-20 | `CORE-CX5_v2` SANDBOX 開発環境初期構築（ANDON v0.5 G0〜G9 標準レール） |
