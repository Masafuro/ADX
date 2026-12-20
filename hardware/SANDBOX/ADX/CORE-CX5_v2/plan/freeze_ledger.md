<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 v2 — 一元凍結台帳（Freeze Ledger）

- **最終更新**: 2026-12-20
- **現在フェーズ**: **G0（環境構築完了・オープン論点＆部品棚整備待ち）**
- **不変ハッシュ規約**: 各 Gate 通過時に正本ファイルの SHA-256（先頭 16 桁以上）を記録し、下流からの鮮度検証（R9）に使用する。

| Gate | ステータス | 正本 / 承認書 | SHA-256 (先頭 16 桁) | 備考 |
| :-: | :---: | :--- | :---: | :--- |
| **G0** | `IN_PROGRESS` | `plan/g0_preflight_report.md` / `plan/approval.md`（未作成） | — | Bridge 4/4 PASS、ディレクトリ・計画書構築済。オープン論点確定＋`parts.sqlite` 整備待ち |
| **G1** | `LOCKED_UPSTREAM` | `1_architecture/approval.md` | — | G0 完了後着手 |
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
