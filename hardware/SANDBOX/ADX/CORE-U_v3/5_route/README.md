<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 5: `5_route/` — 非 GND 全 61 ネット実配線 ＆ 14 点 `NT*` 橋接同期フェーズ（v1.3）

- **状態**: **`Frozen`**（[5_route/approval.md](approval.md) 承認済：`2026/12/02 18:37` — 非 GND 全 **61 / 61 ネット配線完了**・全 **14 / 14 点 `NT*` Reducer Pad 橋接銅同期済**・Live PCB 非 Connection DRC **`0` 件**・定量検証全 9 ゲート **PASS**・R9 SHA-256 **`[FRESH]`** → Phase 6 `6_finish/` へ引継ぎ済）
- **参照指針**: [routing_instruction.md](routing_instruction.md) / [routing_log.md](routing_log.md) / [report/pcb_layout_and_assembly_guide.md](../report/pcb_layout_and_assembly_guide.md)
- **スコープ（1 Phase = 1 関心事 — Phase 6 との明確な分離）**:
  - **Phase 5（`5_route/`）で完了したこと**:
    1. 案 β 適用（Constraint Region `0` 個・8858 禁止帯 `8 / 8` 保全・`POWER_2A min=1.20 mm` / `POWER_LOGIC min=0.40 mm` / 全ビア穴径 `>= 0.30 mm` 厳格維持）。
    2. **GND を除く全 61 ネットの実配線完了**（P0〜P2＋`#55`＝人間手配線、P3〜P5＝AI バッチ配線 × 人間 GUI 微調整の協働、Top 層比率 `83.1%`、全 `450` トラック・わずか `49` ビア）。
    3. 全 **14 点 `NT*` Reducer Pad** の台形橋接銅一括同期（`sync_reducer_pads.mjs`：`Created / Patched / Persisted = 14 / 14 / 14`）および非 GND 未配線 `0`・非 Connection DRC `0` 達成。
    4. ベタ GND 投入前のクリアな状態で、ライブ定量検証（人間 Lock 5/5 ズレ `0.000 mm`・Bottom 3 大聖域保護・差動対/ケルビン実測・R9 `[FRESH]`）＆ 正本レビュー画像 3 点の出力を完備。
  - **Phase 6（`6_finish/`）へ分離・委譲すること**:
    - Bottom 全面 GND ベタ・Top 放熱/必要ベタ（`Keep Island = No`, `Spoke 0.25 mm` vs `Direct`）、全 GND ビア（残 `GND` 61 パッド直近・層遷移リターン・`U0901`/`U0201`/`U0701` サーマル・スティッチング）、ティアドロップ、シルク仕上げ、Live DRC 完全 `0`（Total `0`）、`verify_reducer_pads.py` 全 7 項目 PASS、独立 PCB/DFM 監査（`FAIL: 0`）、製造出図。

---

## 正本成果物一覧（`5_route/` 完結 — `approval.md` 参照用）

| ファイル | 種別 | 内容・検証結果 |
| :--- | :---: | :--- |
| [routing_instruction.md](routing_instruction.md) | 指針 | P0〜P5 優先順位・トポロジ・3 大聖域規約（v1.3） |
| [routing_log.md](routing_log.md) | 記録 | 全 61 非 GND ネットの実測値チェックリスト ＆ 作業履歴 |
| [sync_report.json](sync_report.json) | 同期証跡 | `sync_reducer_pads.mjs` 実行結果（`14 / 14` 橋接銅永続化） |
| [pcb_drc_report.json](pcb_drc_report.json) | DRC 証跡 | Live EasyEDA PCB DRC（非 Conn **`0` 件**・非 GND 未接続 **`0` 件**・残 `GND` 61 パッドのみ） |
| [route_verification.json](route_verification.json) | 定量検証 | 全 9 ゲート **PASS**（人間 Lock 5/5 `0.000 mm`・3 大聖域・差動差 `0.595 mm`・ケルビン差 `0.018 mm`・R9 **`[FRESH]`**） |
| [route_overview.png](route_overview.png) | 正本図 | 全 61 本完了 ＋ 14 点 `NT*` 全体俯瞰図（88×58 mm） |
| [route_top.png](route_top.png) | 正本図 | Top 層専用図（`396` トラック・`672.2 mm` = `83.1%`） |
| [route_bottom.png](route_bottom.png) | 正本図 | Bottom 層専用図（`54` トラック・`137.1 mm`・3 大聖域枠表示・Phase 6 GND プレーン開放確認） |
| [p5_0_option_beta_proof.json](p5_0_option_beta_proof.json) | 初期証明 | Step 0 案 β 適用証跡（Constraint Region `0`・8858 禁止帯 `8 / 8`） |

---

## 完了チェックサマリー

- [x] **Step 0（AI）**：案 β 適用完了（[`p5_0_option_beta_proof.json`](p5_0_option_beta_proof.json)）
- [x] **Step 1（人間）**：P0〜P2＋`#55`（24 本：2A 幹線・`USB_DIFF_FS`・4 線ケルビン・精密アナログ・高 Z 保護）完了
- [x] **Step 2（AI × 人間）**：P3〜P5（37 本：`3V3`・`ADX-BUS` 11 本・UART/UPDI・PWM・LED 系・DC 支線・USB CC 4 線）を小バッチ＋美学アンドン＋GUI 微調整で完遂
- [x] **Step 3（AI）**：`sync_reducer_pads.mjs` `14 / 14` 橋接同期・Live DRC 非 Conn `0`・定量検証全 9 ゲート PASS・正本画像 3 点完備
- [x] **Step 4（人間マネージャー）**：[5_route/approval.md](approval.md) 作成（**`Frozen`** / `2026-12-02`） → **Phase 6（`6_finish/`）** へ移行（感想戦：[report/phase5_route_retrospective.md](../report/phase5_route_retrospective.md)）
