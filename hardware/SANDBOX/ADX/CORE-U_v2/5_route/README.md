<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 5: `5_route/` — 実配線・Bottom ベタ GND・PCB DRC 0・製造データ層

- **状態**: `Closed (Sandbox Experiment Complete)`（`2026-12-01` / [freeze_ledger.md](../plan/freeze_ledger.md) — EasyEDA Live PCB DRC `0` 件・決定論検証 `10/10 PASS`・独立再監査 Rev 2 [pcb_audit.md](pcb_audit.md) **`PASS WITH NOTES` (`FAIL: 0`)** 完走のうえ、本サンドボックス実験を総括クローズ：[core_u_v2_pbp_experiment_summary.md](../report/core_u_v2_pbp_experiment_summary.md)）
- **運用規約（SSOT）**: [PBP_development_rules.md](../plan/PBP_development_rules.md)（R1, R6, R7, R8, R9）
- **引き渡し前提**:
  - `4_preplace/` 凍結済統合 `.eprj3`（`8858` 外形 `88.0×58.0 mm`・四隅 M3 NPTH `Φ3.30 mm`・人間 `Lock` 5 部品 `CN301, J401, J101, LED501, LED502`・全 59 部品配置最小ギャップ `1.04 mm`・未配線 DRC `0` 件・Phase 3 全 PCB ルール維持）
  - [preplace_plan.json](../4_preplace/preplace_plan.json) / [net_rules.json](../3_nets/net_rules.json) / [final_bom.csv](../3_nets/final_bom.csv)
- **配線原則**:
  - **45° 標準ルール**（0° / 90° / ±45° のみ。鋭角・直角 90°・任意角禁止）。
  - **2 層スタックアップ**（`FR4-TG155` / 1.6 mm / 外層 1oz / OSP）：Top＝主配線＋2A 幹線銅箔ベタ、Bottom＝ほぼ無分断の全面 GND リファレンスプレーン。
  - **人間 `Lock` 厳守**：`CN301`, `J401`, `J101`, `LED501`, `LED502` は物理移動厳禁。一般 SMD は配線最適化に伴う微調整スライドのみ許容（全差分をログ記録）。

---

## アンドン即停止の原則（Phase 5 最上位規約 / R1）

> [!CAUTION]
> **Phase 5（`5_route/`）において以下のいずれかを検知した瞬間、AI は無断修正・ルール緩和・押し切りを行わず即座に作業を停止（アンドン）すること。**  
> 停止時は必ず **①観測事実（DRC ログ・ネット名・座標・画像所見）・②原因または違和感の正体・③選択肢（配線経路再設計／領域ルール調整／前工程 Unfreeze 等）** の 3 点を人間マネージャー（`masafuro`）へ報告し、合意を得てから再開する。

### Phase 5 固有のアンドン発動条件
1. **人間 `Lock` 部品（5 点）の移動要求・機構キープアウト違反**:
   - `CN301`, `J401`, `J101`, `LED501`, `LED502` を動かさないと配線できない事態、または配線・ビア・ベタが M3 座面（`R=5.0 mm`）・左右カードガイド（`3.1 mm`）・上下基板端（`0.508 mm`）へ侵入した場合。
2. **Phase 3 注入ルールの無断緩和・`U301` ファンアウト規則の破綻**:
   - `CLR_*` / `TRK_*` / `VIA_*` / `DIFF_USB_COM` を合意なく緩めることは厳禁。`P5-0` の `U301` ファンアウト領域ルール実証が効かない場合は即アンドンして代替策を協議する。
3. **クリティカル制約（`TOPO-01`〜`TOPO-07` ＆ `AUD-12`）違反**:
   - `TOPO-01`: `R201` 4 端子ケルビン引き出しが 2A 幹線と共有された場合。
   - `TOPO-02`: `USB_COM_DP/DN` に T スタブ・長さ差 `> 2.0 mm`・直下 Bottom GND 分断が発生した場合。
   - `TOPO-04`: `J101 → D101 → C102 → C101 → U101` のサージ幹線順が崩れた場合。
   - `AUD-12`: **`U101` 直下へ GND ビアが配置された場合**、または `U301.21` EP ビアが `|x|,|y| > 0.42 mm` へはみ出した場合。
   - `branch_rules`: `POWER_2A` 幹線区間が `1.50 mm` 未満（細線化）のまま残った場合。
4. **EasyEDA PCB DRC 0 未達成・`Unrouted > 0`**:
   - 最終段階で EasyEDA PCB DRC（全有効ルール）がエラー `0` 件・未配線 `0` 本に収束しない場合。
5. **独立・敵対的 PCB / DFM 監査 `FAIL` または R8 `[STALE]`**:
   - 別コンテキスト独立監査（`5_route/pcb_audit.md`）で `FAIL` が 1 件でも出た場合、または `2_pages/`・`3_nets/`・`4_preplace/` との SHA-256 鮮度不一致が検出された場合。
6. **Gerber / Drill / CPL 製造データ検証異常**:
   - 部品回転・極性・座標・基板外形・ドリル（M3 NPTH `Φ3.30 mm` 含む）に不整合が見つかった場合。

---

## 実行ステージ（6 ステップ）

1. **`P5-0`**: 本規約整備 ＆ `U301` 周囲ファンアウト領域ルール（Region Rule）実機 DRC 実証
2. **`P5-1`**: クリティカル配線先行（`USB_DIFF_FS`・`POWER_2A`＋`R201` ケルビン・`ANALOG_SENSE`・`HIGH_Z_PROT`）→ **人間確認ゲート ①**
3. **`P5-2`**: 残り全信号 45° 配線（`ADX-BUS` 11 本・UART/UPDI・`3V3`・LED）→ 信号・電源 `Unrouted = 0`
4. **`P5-3`**: Bottom 無分断 GND ベタ＋サーマル/スティッチングビア＋シルク最終整形
5. **`P5-4`**: EasyEDA PCB DRC `0` 件・`branch_rules` 自動監査・Gerber/Drill/CPL 出力・別コンテキスト独立監査（`FAIL = 0`）
6. **`P5-5`**: 人間最終検収 ＆ `5_route/approval.md` 凍結（`Frozen`）
