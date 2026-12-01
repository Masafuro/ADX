<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 Phase 5 独立 PCB / DFM 監査レポート（`5_route/` — Rev 1 / ANDON 記録）

- **監査実施日**: 2026-12-01
- **監査ロール**: Independent PCB & DFM Auditor（別コンテキスト・Read-Only・敵対的検証）
- **監査対象**: `hardware/SANDBOX/ADX/CORE-U_v2/5_route/`（`Sandbox_ADX_CORE_U_v2_INTEGRATED` / `pcbUuid: 11d03759edce0686` / 2 層 `FR4-TG155` 1.6 mm 1oz OSP）
- **一次検証対象ファイル**:
  - 凍結仕様: `3_nets/net_rules.json`, `3_nets/final_bom.csv`, `3_nets/cross_page_audit.md`, `4_preplace/preplace_report.json`, `5_route/README.md`, `docs/ja/8858_formfactor.md`, 全 14 頁 `2_pages/S*/sheet.json`（実ディスク SHA-256 再計算）
  - Phase 5 成果物: `5_route/pcb_drc_report.json`, `5_route/p5_3_final_report.json`, `5_route/p5_1_critical_report.json`, `5_route/p5_0_fanout_proof.json`, `5_route/pcb_rules_verification.json`, `5_route/manufacturing/core_u_v2_cpl.csv`, `5_route/manufacturing/core_u_v2_bom.csv`, `5_route/manufacturing/core_u_v2_gerber.zip`
  - 目視検証画像: `5_route/pcb_rendered_easyeda.png`, `5_route/p5_3_final_routes.png`, `5_route/pcb_top.png`, `5_route/pcb_bottom.png`

---

## 総合判定（Overall Verdict）

> **総合判定: `FAIL`（`FAIL: 3` / `WARN: 2` / `PASS: 7`）— Phase 5 アンドン発動（要是正＆Rev 2 独立再監査）**
>
> 1. **`PCB-AUD-03`（`FAIL` / `branch_rules`・`TOPO-05`）**: `POWER_2A` 主幹線が `U101.5` 手前で `w = 0.30 mm × 2.65 mm`、`U101.6` 出口で `w = 0.30 mm × 1.40 mm` の細線ネック（計 `4.05 mm` 直列）となっており、`branch_rules`（`min_width_mm = 1.50 mm`）および `TOPO-05`（Top 広幅 VBUS 銅箔ベタ放熱）に違反。
> 2. **`PCB-AUD-05`（`FAIL` / `TOPO-02`）**: `USB_DIFF_FS` の実伝送経路長（Point-to-Point）差が正挿し `3.32 mm`・逆挿し `2.07 mm`（上限 `≤ 2.00 mm` 超過）、`J401.B6` の `6.75 mm` T スタブ、および `USB_COM_VBUS`（L2）の `DP`/`DN` 直下横断。
> 3. **`PCB-AUD-06`（`FAIL` / `TOPO-03`）**: Bottom L2 の信号／電源ジャンパ全 26 本中 11 本が `< 5.0 mm` 上限を超過（最大 `12.73 mm`）し、`U301`・`U201`・`R201`・`USB_DIFF_FS`・`VBUS_ISENSE` 直下を通過。
> 4. **`PCB-AUD-09`（`WARN`）**: `EFUSE_EN` `4 µm` 端数セグメント、オープン 90° L ベント、`VBUS_PROT` ケルビン `0.08 mm` 頂点段差。
> 5. **`PCB-AUD-10`（`WARN`）**: Top シルクのパッド重畳（8 部品・100 ストローク）および 180° 逆転リファレンス文字（20 部品）。

*(注: Rev 1 監査で検出された上記 3 件の `FAIL` および 2 件の `WARN` はすべて Phase 5 Rev 2 にて是正し、独立再監査結果を `5_route/pcb_audit.md` として確定する。)*
