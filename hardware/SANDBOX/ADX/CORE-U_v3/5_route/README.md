<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 5: `5_route/` — 非 GND 全 57 ネット実配線 ＆ `NT*` 橋接同期フェーズ

- **状態**: **`In Progress`**（**Step 0 完了**：3 局所ファンアウト Region Rule 仕込み＆正負対照 DRC 証明 PASS → **Step 1：Block A 骨格配線へ**）
- **参照指針**: [report/pcb_layout_and_assembly_guide.md](../report/pcb_layout_and_assembly_guide.md) / [outputs/audit_handoff_notes.md](../outputs/audit_handoff_notes.md)
- **スコープ（1 Phase = 1 関心事 — Phase 6 との明確な分離）**:
  - **Phase 5（`5_route/`）で完了すること**:
    1. 局所ファンアウト用 `CONSTRAINT` Region Rule 3 箇所（`U301_FANOUT` / `U101_FANOUT` / `J101_FANOUT`）の設置＆正負対照 DRC 証明（既存 8858 §3.1 禁止帯 8 領域と完全共存）。
    2. **GND を除く全 57 ネットの実配線完了**（Top 層優先 90%+、Bottom 層は極短ジャンパのみ・3 大聖域無傷）。
    3. 全 10 点 `NT*` Reducer Pad の台形橋接銅一括同期（`sync_reducer_pads.mjs`）および非 GND 未配線 `0`・非 Connection DRC `0` 達成。
    4. ベタ GND 投入前のクリアな状態で、AI ライブ解析によるリターンパス阻害・Bottom スリット・ケルビン対称性・配線幅レビュー → `5_route/approval.md` で **`Frozen`**。
  - **Phase 6（`6_finish/`）へ分離・委譲すること**:
    - Bottom 全面 GND ベタ・Top 放熱/必要ベタ（`Keep Island = No`, `Spoke 0.25 mm` vs `Direct`）、全 GND ビア（コンデンサ直近・層遷移リターン・`U301`/`U402`/`U102` サーマル・スティッチング）、ティアドロップ、シルク仕上げ、Live DRC 完全 `0`、`verify_reducer_pads.py` 全 7 項目 PASS、独立 PCB/DFM 監査（`FAIL: 0`）、製造出図。

---

## 配線時の実戦ルール（Phase 6 へ綺麗に繋ぐための 5 箇条）

1. **Bottom 3 大聖域を死守**: `J401→U401→U402`（`USB_COM_DP/DN`）直下、`U301` 直下、`R201↔NT201/202↔U201` 直下の Bottom 層は 1 本も横切らせない。
2. **Phase 6 用のビア余白を残す**: 各バイパスコンデンサ（`C101..C407`）の GND パッド横と `U102` Pin 2 (`GND`) 周囲は、次工程で `0.60 mm` GND ビアを打てるよう **`~1 mm` の余白** を残して配線する。
3. **グローバルルールは絶対緩和しない**: `POWER_2A (min 1.20 mm)`、`POWER_LOGIC (min 0.40 mm)`、`ANALOG_SENSE (離隔 0.35 mm)`、全ビア穴径 `>= 0.30 mm` を維持。出口のみ 3 つの局所 Region Rule（または Top ベタ銅）で逃がす。
4. **`U101` 直下 GND ビア厳禁**（中央バー Pin 5/6 は VBUS）、**`M1〜M4` 真下へのビア打設回避**。
5. **未ロック一般部品の数 mm 微調整は自由**: `NT*` を動かしても最後に `sync_reducer_pads.mjs` を 1 コマンド実行すれば全 10 点が自動追従する。

---

## 進行ステップ（ブロック別ライブ・ペア設計）

- [x] **Step 0（AI）**: 3 局所ファンアウト Region Rule（`U301_FANOUT` / `U101_FANOUT` / `J101_FANOUT`）仕込み ＆ 正負対照 DRC 証明完了（[`p5_0_fanout_proof.json`](p5_0_fanout_proof.json)：正対照 `0` / 負対照 2 種とも検知 / 8858 禁止帯 8/8 保全 / 最終配線 0・DRC 0）
- [ ] **Step 1（人間 → AI レビュー）**: **Block A 骨格配線**（`USB_DIFF_FS`・`POWER_2A` 幹線・`R201` 4 線ケルビン・`NT*` 接続）
- [ ] **Step 2（人間 → AI レビュー）**: **Block B 信号＆3V3 配線**（`3V3` 幹線・`NT204`/`NT301`・`ADX-BUS` 11 本・UART/UPDI・LED 系）
- [ ] **Step 3（AI × 人間）**: `sync_reducer_pads.mjs` 10/10 橋接同期・Bottom スリット＆全 57 ネット完了ライブ検証 → **`5_route/approval.md` (`Frozen`)** → **Phase 6 (`6_finish/`)** へ
