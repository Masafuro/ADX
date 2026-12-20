<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 9 (`9_release/`): 最終製造バイナリ検証・独立監査・リリース凍結

- **プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`
- **ステータス**: **`FROZEN`**（2026-12-21 01:00 `masafuro` 承認済：[`approval.md`](approval.md)）
- **独立監査判定**: **`PASS WITH ADVISORIES`（ブロッキング問題 `0` 件）**

---

## 1. 自動検証サマリ

| チェック項目 | 結果 | 備考 |
| :--- | :---: | :--- |
| **`copper_lock_sha256`** | **PASS（完全一致）** | `f9d7826d87ba415f00a5d3b9451f06e0ad7dc27abd6db66406e6438ef6d04a53` |
| **Live Total PCB DRC** | **PASS (`0` 件)** | `tracks=282, vias=106, pours=2` |
| **`verify_reducer_pads.py`** | **PASS (`7/7`)** | `NT*` 連続銅箔 `7/7`、マスク・ペースト開口 `0`、BOM 混入 `0`、CPL 除外一致 |
| **`verify_phase9_release.py`** | **PASS (`10/10`)** | `88×58 mm` `(0,0)`、M3 `Φ3.30×4`、マイクロドリル `0`、裏面ビア `106/106` テンティング、R9 `11/11` 鮮度一致、ユーザーシルク最小線幅 `≥ 0.15 mm` |
| **独立バイナリ・DFM 監査** | **PASS WITH ADVISORIES** | [`independent_audit.md`](independent_audit.md)（ブロッカー `0`、JLCPCB 発注時確認事項 `8` 点記録済） |
| **100 枚時原価再試算** | **達成（目標 `$2.69` 以下）** | [`report/jlcpcb_cost_estimate.md`](../report/jlcpcb_cost_estimate.md)：部品代 `$1.096` / 送料込概算 `$2.28`（TH 手はんだ込 `~$2.68`） |

---

## 2. 成果物

- **製造アーカイブ凍結先**: [`../release_jlcpcb/`](../release_jlcpcb/)（`ADX_CORE_CX5_v2_gerber.zip`, `ADX_CORE_CX5_v2_bom_jlcpcb.csv`, `ADX_CORE_CX5_v2_cpl_jlcpcb.csv`, `Sandbox_ADX_CORE_CX5_v2_final.epro`, `ORDER_NOTES.md`, `SHA256SUMS.txt`）
- **ガーバー実バイナリレンダリング**:
  - [`gerber_top_render.png`](gerber_top_render.png)（Top：緑レジスト × OSP パッド × 白シルク）
  - [`gerber_bottom_render.png`](gerber_bottom_render.png)（Bottom：物理反転）
- **レポート・エビデンス**:
  - [`pcb_drc_report.json`](pcb_drc_report.json) / [`reducer_pad_audit.json`](reducer_pad_audit.json) / [`pcb_rules_verification.json`](pcb_rules_verification.json) / [`independent_audit.md`](independent_audit.md)
  - [`../report/jlcpcb_cost_estimate.md`](../report/jlcpcb_cost_estimate.md) / [`../report/g10_bringup_checklist.md`](../report/g10_bringup_checklist.md)

---

## 3. 最終承認チェックリスト

- [ ] [`gerber_top_render.png`](gerber_top_render.png) / [`gerber_bottom_render.png`](gerber_bottom_render.png) の最終外観確認
- [ ] [`independent_audit.md`](independent_audit.md) および [`../release_jlcpcb/ORDER_NOTES.md`](../release_jlcpcb/ORDER_NOTES.md) の発注時確認事項（OSP 選択・TH 区分・部品向きプレビュー）の確認
- [ ] 問題なければ **`9_release/approval.md`** にてご承認をお願いいたします（これをもって `CORE-CX5_v2` の ANDON v0.5 全 10 ゲート G0〜G9 完了となります）。
