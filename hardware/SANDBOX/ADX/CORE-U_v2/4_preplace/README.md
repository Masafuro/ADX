<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 4: `4_preplace/` — 機構ロック ＆ 荒配置（Pre-Place）・ラッツネスト確認層

- **状態**: **`Frozen`**（[freeze_ledger.md](../plan/freeze_ledger.md) — 凍結日 `2026-12-01`・承認書: [approval.md](approval.md) / `masafuro` `2026/12/01 12:32`・協働記録: [phase4_collaborative_preplace_report.md](../report/phase4_collaborative_preplace_report.md)）
- **運用規約（SSOT）**: [PBP_development_rules.md](../plan/PBP_development_rules.md)（R1, R6, R7, R8, R9）
- **引き渡し前提**: `3_nets/` 凍結済の統合 `.eprj3`（SCH DRC 0＋全 47 ネット `pcb_Drc`/`pcb_Net` ルール注入済・未配線パッド DRC 0 件）・[net_rules.json](../3_nets/net_rules.json)・[final_bom.csv](../3_nets/final_bom.csv)
- **役割（スコープ厳守）**:
  - **配線（銅箔トラック・ベタ・ビア）は一切引かない**。
  - **機構・外形（`8858` 規格）** および **全 59 部品の荒配置（Pre-Place）とラッツネスト（青い線／飛線）の流れ** の確認・合意に専念する。
  - **本フェーズで確定（Hard Lock）するもの**：基板外形（`88.0 × 58.0 mm`）、四隅 M3 NPTH `Φ3.30 mm`（`R=5.0 mm` 座面禁止帯）、左右 `3.1 mm` カードガイド禁止帯、`M1〜M4` 光学マーカー予約領域、外部 I/O・機構部品の位置（`CN301`, `J101`, `J401`, `LED501`, `LED502`, `R501`）、および機能ゾーニング・主要 IC の向き・ラッツネストの全体トポロジ。
  - **Phase 5（`5_route/`）へ委ねるもの**：一般 SMD 部品（R/C/IC 等）の配線最適化に伴う数 mm 単位の微調整スライド、実配線、Bottom ベタ GND、サーマル/スティッチングビア、シルク最終整形、PCB DRC 0、Gerber/CPL 製造データ出力。

---

## アンドン即停止の原則（Phase 4 最上位規約 / R1）

> [!CAUTION]
> **Phase 4（`4_preplace/`）において以下のいずれかを検知した瞬間、AI は無断修正・押し切り・試行錯誤の継続を行わず即座に作業を停止（アンドン）すること。**  
> 停止時は必ず **①観測事実（座標・DRC ログ・PNG 所見・ネット名）・②原因または違和感の正体・③選択肢（配置再設計／機構見直し／前工程 Unfreeze 等）** の 3 点を人間マネージャー（`masafuro`）へ報告し、合意を得てから再開する。

### Phase 4（Pre-Place）固有のアンドン発動条件
1. **`8858` 機構規格・キープアウト違反**:
   - 基板外形（`88.0 × 58.0 mm`）・四隅 M3 NPTH（`(6,6), (6,52), (82,6), (82,52) mm`, `Φ3.30 mm`）および座面禁止帯（`R=5.0 mm`）・左右カードガイド禁止帯（`3.1 mm`）・`CN301` 中心 `(44.0, 51.0) mm` からのズレ、または `J101`/`J401` の基板端オーバーハング量に矛盾・干渉が見つかった場合。
2. **EasyEDA 未配線 PCB DRC 違反・部品衝突・ピン向き誤り**:
   - 部品フットプリント同士の物理干渉（重なり・シルク/ボディ衝突）、基板外飛び出し、未配線状態での非 Connection DRC エラー（`liveFootprintPadDrcErrorCount > 0`）が発生した場合。
   - **`CN301`（20P IDC）の Pin 1 向き** が [8858_formfactor.md](../../../../docs/ja/8858_formfactor.md) §4.1（Top View：Pin 1 左下、Pins 17–20 `VBUS` 右端、キー溝位置整合）と 1 ピンでも不一致・反転している疑いが出た場合。
3. **依存ハッシュ鮮度エラー（`[STALE]` / R8）または Phase 3 ルール消失**:
   - `2_pages/S*/sheet.json` や `3_nets/net_rules.json` との SHA-256 不一致（`[STALE]`）、または PCB 操作中に Phase 3 で注入した 7 NetClass・`DIFF_USB_COM`・47 色・`Safe Spacing` ルールが欠落・上書きされた場合。
   - 凍結済 `2_pages/`・`3_nets/` を無断編集することは厳禁（変更が必要な場合は必ず人間マネージャーの明示的 Unfreeze 宣言を仰ぐ）。
4. **配線チャネル不足・ラッツネスト破綻**:
   - 2A 幹線（`1.50 mm` 幅＋離隔）、`USB_DIFF_FS` 一直線スルー（`J401 → U401 → U402`）、`CN301 ↔ U301` 11 本バス、`0.40 mm` QFN ファンアウトのための物理的な通り道（チャネル）が確保できない、または 2 層基板で交差が解けない構造的無理が見えた場合。
5. **Phase 3 トポロジ制約（`TOPO-01`〜`TOPO-07`）および `AUD-12` への違反**:
   - `R201` 4 端子ケルビン配置（`TOPO-01`）、`U401` ESD 直列配置（`TOPO-02`）、`J101 → D101 → C102 → C101 → U101` 直列順（`TOPO-04`）、`U101` HotRod VBUS 放熱スペース確保（`AUD-12`）、`R501 (JP_PWR_LED)` はんだごて作業空間（`TOPO-07`）のいずれかが成立しない場合。
6. **スコープ逸脱・前提崩れ**:
   - 人間の合意なく銅箔配線・ベタ塗りへ踏み込むこと、または「このまま Phase 5（配線）へ進むと破綻する」と感じた瞬間。

---

## 成果物構成（`4_preplace/`）

```text
4_preplace/
├── README.md                  # 本ファイル（Phase 4 規約・アンドン原則）
├── preplace_plan.json         # 全 59 部品の宣言的配置（座標・回転・ゾーン・Hard/Soft 区分＋R8 SHA-256）
├── preplace_report.json       # EasyEDA 実配置リードバック・未配線 PCB DRC 0 証跡・チャネル評価
├── preplace_full.png          # EasyEDA PCB 全体図（外形・M3・部品・全ラッツネスト）
├── preplace_ratsnest_sig.png  # 信号・電源 46 ネット色分けラッツネスト図（GND 飛線非表示・絡み確認用）
├── preplace_zoom_blocks.png   # 主要クリティカルブロック拡大図（USB-COM / POWER_2A+Kelvin / MCU+IDC）
└── approval.md                # Phase 4 人間承認書（人間マネージャーのみ作成可）
```
