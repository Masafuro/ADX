<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 v2 — 一元凍結台帳（Freeze Ledger）

- **最終更新**: 2026-12-21
- **現在フェーズ**: **完了（G0〜G9 全ゲート `FROZEN` / `release_jlcpcb/` 凍結済 — 次は発注・G10 実機 Bring-Up）**
- **不変ハッシュ規約**: 各 Gate 通過時に正本ファイルの SHA-256（先頭 16 桁以上）を記録し、下流からの鮮度検証（R9）に使用する。

| Gate | ステータス | 正本 / 承認書 | SHA-256 (先頭 16 桁) | 備考 |
| :-: | :---: | :--- | :---: | :--- |
| **G0** | `FROZEN` | [`plan/approval.md`](approval.md) / [`parts_db/parts.sqlite`](../parts_db/parts.sqlite) | `fb48765cd625337a` | Bridge 4/4 PASS、部品棚 **21 active / 22 total**（PDF＋EasyEDA 実測＋3D 完備）。全 G0 仕様確定・承認済 |
| **G1** | `FROZEN` | [`1_architecture/approval.md`](../1_architecture/approval.md) / [`architecture_contract.md`](../1_architecture/architecture_contract.md) | `v1.1` (`NT*` 7点) | 2026-12-20 `masafuro` 承認済。G3 遡及で `S01 NT0101/0102` 追加（実部品 34 不変） |
| **G2** | `FROZEN` | [`2_pages/approval.md`](../2_pages/approval.md) / [`2_pages/audit_summary.md`](../2_pages/audit_summary.md) | — | `Sandbox_ADX_CORE_CX5_v2_91596`（`S01 NT0101/0102` 反映済・`strictPass=true`・`Netlist 40/40`・`NT* leak=0`） |
| **G3** | `FROZEN` | [`3_nets/approval.md`](../3_nets/approval.md) / [`net_rules.json`](../3_nets/net_rules.json) / [`pad_width_audit.json`](../3_nets/pad_width_audit.json) / [`final_bom.csv`](../3_nets/final_bom.csv) | `86de31086356c4ad` / `6353640e3b7a34d2` / `067f0af6ed29166c` | 2026-12-20 23:34 `masafuro` 承認済。**40 ネット / 158 ピン `PASS (0 blockers)`**・R9 全 3 件 `[FRESH]`・BOM 20 行/34 点 |
| **G4** | `FROZEN` | [`4_preplace/approval.md`](../4_preplace/approval.md) / [`preplace_plan.json`](../4_preplace/preplace_plan.json) / [`preplace_report.json`](../4_preplace/preplace_report.json) | `e320f8673a522450` / `29ed3aa1e7a4999a` | 2026-12-20 23:59 `masafuro` 承認済。`8858 v0.2` (`R=4.0`), 禁止帯 8/8, 41/41 配置, `U0701` `rot=90°` 確定, 非接続 DRC `0` |
| **G5** | `FROZEN` | [`5_route/approval.md`](../5_route/approval.md) / [`net_ranking.md`](../5_route/net_ranking.md) / [`all_routed_report.json`](../5_route/all_routed_report.json) | `43185b097256c4ad` / `b44520932e6b3557` | 2026-12-21 00:16 `masafuro` 承認済。**39/39 非 GND 開通** (`238` tracks / `42` vias)・`nonConnErrors=0`・`NT*` 7/7 同期済 |
| **G6** | `FROZEN` | [`6_finish/approval.md`](../6_finish/approval.md) / [`finish_report.json`](../6_finish/finish_report.json) / [`reducer_sync_report.json`](../6_finish/reducer_sync_report.json) | `2d60ec720e4c126e` / `24b35ba3c3dee9b3` | 2026-12-21 00:21 `masafuro` 承認済。**40/40 完全開通・Total PCB DRC = `0`** |
| **G7** | `FROZEN` | [`7_total_finish/approval.md`](../7_total_finish/approval.md) / [`total_finish_report.json`](../7_total_finish/total_finish_report.json) | **`f9d7826d87ba415f`** (`copper_lock`) | 2026-12-21 00:24 `masafuro` 承認済。表裏 GND 対称ベタ・ビア `106`・`NT*` 7/7・Total DRC `0` |
| **G8** | `FROZEN` | [`8_ux_silk/approval.md`](../8_ux_silk/approval.md) / [`ux_silk_report.json`](../8_ux_silk/ux_silk_report.json) / [`USER_GUIDE.md`](../8_ux_silk/USER_GUIDE.md) | `3127fe446569e0fc` | 2026-12-21 00:45 承認＋G9 前 `M4` 表面 `5×5` ベタ正方形化・裏面撤去済・**`copper_lock` 不変・Total DRC = `0`** |
| **G9** | `FROZEN` | [`9_release/approval.md`](../9_release/approval.md) / [`pcb_rules_verification.json`](../9_release/pcb_rules_verification.json) / [`independent_audit.md`](../9_release/independent_audit.md) / [`release_jlcpcb/SHA256SUMS.txt`](../release_jlcpcb/SHA256SUMS.txt) | `cc3bbb46a52f8637` (Gerber) | 2026-12-21 01:00 `masafuro` 承認済。`verify_reducer_pads.py` **7/7**・`verify_phase9_release.py` **10/10**・独立監査 **PASS WITH ADVISORIES**・`M4` 表 `5×5` ベタ / 裏撤去・**100 枚原価 `~$2.28`（TH 込 `~$2.68`）達成** |

## 公式 Waiver ログ

*(現時点なし)*

## 改訂・遡及ログ

| 日付 | 内容 |
| :---: | :--- |
| 2026-12-20 | `CORE-CX5_v2` SANDBOX 開発環境初期構築（ANDON v0.5 G0〜G9 標準レール） |
