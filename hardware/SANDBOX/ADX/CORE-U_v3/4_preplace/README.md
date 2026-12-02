<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 4: `4_preplace/` — 8858 機構ロック ＆ 70 フットプリント協働 Pre-Place（配線ゼロゲート）

- **状態**: **`Frozen`**（凍結日 `2026-12-01`・承認書: [approval.md](approval.md) / `masafuro` `2026/12/01 22:33`）
- **適用規約（SSOT）**: [hardware/pbp/pbp_rules.md](../../../../pbp/pbp_rules.md)（v3.0：R1 アンドン・R4 配線ゼロ独立ゲート・R9 SHA-256・R10 人間承認）
- **対象 EasyEDA プロジェクト**: `Sandbox_ADX_CORE_U_v3_INTEGRATED`（UUID: `f095edfff0154b74bc472f7efcd987a6a8eba8256b6bc83b481318487fc17b52`）
- **スコープ厳守**:
  - **銅箔トラック `0` 本・ビア `0` 個・ベタ塗り `0` 面**（一切配線を行わない）。
  - Phase 3 で凍結・注入した **9 NetClass・全 58 ネット・`DIFF_USB_COM`・13×13 Safe Spacing・全ビア穴径 `>= 0.30 mm`** を 100% 維持する。
  - **本フェーズで確定（Hard Lock）するもの**：`8858` 基板外形（`88.0 × 58.0 mm`, C0）、四隅 M3 NPTH `Φ3.30 mm`（`R = 5.0 mm` 座面禁止帯）、左右 `3.1 mm` カードガイド禁止帯、`M1〜M4` 光学マーカー予約領域、外部 I/O・機構部品（`CN1001`, `J0301`, `J0601`, `LED1101`, `LED1301`, `R1101`）、**全 10 点 `NT*` ADX Reducer Pad の入口配置**、および全 70 フットプリントのゾーニングとラッツネストの全体トポロジ。

---

## 1. アンドン即停止条件（Phase 4 / R1）

以下のいずれかを検知した場合、即座に停止して **①観測事実・②原因／違和感・③選択肢** を人間マネージャーへ報告する：
1. `8858` 機構規格・キープアウト違反（外形・M3 `R=5.0 mm`・カードガイド `3.1 mm`・`M1..M4`・`CN1001` 中心 `(44.0, 51.0) mm` ズレ）。
2. 未配線状態での非 Connection PCB DRC エラー（`liveNonConnDrcErrorCount > 0`）、フットプリント干渉（`< 0.75 mm`）、または `CN1001` Pin 1 向き不一致。
3. Phase 3 凍結ルール（9 NetClass / `DIFF_USB_COM`）消失、または R9 SHA-256 `[STALE]` 検知。
4. `TOPO-01`〜`TOPO-08` 違反（`K_NT0801/K_NT0802` 対称ケルビン、`N_NT0803`/`N_NT0901` インライン直付け、`U0401` ストレートスルー、`J0601 → N_D0601 → C0601 → N_C0101 → U0101` 直列順、`U0101` 放熱余白、`R1101` 作業余白等）。

---

## 2. 人間 × AI 協働 Pre-Place（GUI `Lock` 尊重プロトコル）

1. **AI 初期荒配置（Rev 1）**:
   - `CORE-U_v2` で人間マネージャーが GUI `Lock` 済だった 5 点の 8858 機構アンカー（`CN1001`, `J0301`, `J0601`, `LED1101`, `LED1301`）を継承し、v3 新規追加の **10 点 `NT*` Reducer Pad** と **`R0904`（`AUD-05`）** を含めた **全 70 フットプリント** を無衝突（`>= 0.75 mm`）で配置。
2. **人間 GUI 調整 ＆ `Lock`（EasyEDA Pro GUI）**:
   - EasyEDA Pro GUI で `Sandbox_ADX_CORE_U_v3_INTEGRATED` の PCB タブを開き、確定させたい部品・`NT*`・コネクタを希望位置へ移動して **`Lock`（ロック）** して保存してください。
3. **AI `Lock` 尊重再整列（任意回数）**:
   - 「ロックした／調整した」とお伝えいただければ、AI が [sync_preplace_from_gui.mjs](../scripts/sync_preplace_from_gui.mjs) で GUI ライブ座標と `locked` フラグを読み取り、**ロック済部品には一切触れず** 周囲の未ロック部品だけを再整列（[apply_preplace_respect_locks.mjs](../scripts/apply_preplace_respect_locks.mjs)）・未配線 DRC 0 再確認・ラッツネスト図再生成を行います。
4. **Phase 4 凍結**:
   - 納得いただけた段階で人間マネージャーが `4_preplace/approval.md` を作成し **`Frozen`** とします（その後 Phase 5A 実配線へ移行）。

---

## 3. 成果物一覧

| ファイル | 役割 |
| :--- | :--- |
| [`preplace_plan.json`](preplace_plan.json) | 全 70 フットプリント宣言的配置正本（座標・回転・ゾーン・Hard/Soft 区分・R9 SHA-256） |
| [`footprint_metrics.json`](footprint_metrics.json) | EasyEDA 実 PCB から抽出した全 70 フットプリント・244 パッド幾何データ |
| [`preplace_report.json`](preplace_report.json) | EasyEDA 実配置リードバック・配線ゼロ確認・Phase 3 ルール保全・未配線 DRC 0 証跡 |
| [`prohibited_areas_report.json`](prohibited_areas_report.json) | ADX `8858` §3.1 標準 `Prohibited Area` 8 領域（`0.000 mm` 厳密座標・全ロック済）適用＆DRC 0 証跡 |
| [`preplace_full.png`](preplace_full.png) | EasyEDA Pro ネイティブ PCB 全体画像 |
| [`preplace_ratsnest_sig.png`](preplace_ratsnest_sig.png) | 57 本（GND 非表示）NetClass 色分けラッツネスト ＆ 10 点 `NT*` ハイライト全体図 |
| [`preplace_zoom_blocks.png`](preplace_zoom_blocks.png) | クリティカル 3 ブロック拡大図（USB-COM / MCU+`N_NT0901`+IDC / `POWER_2A`+7×`NT*`+Kelvin+LDO） |

---

## 4. Rev 2 協働再整列 ライブ検証サマリー（`2026-12-01`）

| 検証項目 | 実測結果 | 判定 |
| :--- | :--- | :-: |
| **人間ロック 5 点保全** | **`CN1001 (44, 51)`・`J0301 (31, 6.57)`・`LED1301 (43.5, 4.5)`・`LED1101 (58.5, 4.5)`・`J0601 (71, 5.5)` — 移動ドリフト `0.000 mm / 0.0°`**（62 点再整列・3 点維持） | **PASS** |
| **基板外形・M3 NPTH** | `88.0 × 58.0 mm` C0 外形 OK / 四隅 M3 NPTH `Φ3.30 mm` (`4/4` OK) | **PASS** |
| **8858 §3.1 Prohibited Areas** | **8 / 8 領域保全・8 / 8 `locked = true`**（左右カードガイド `3.000 mm` ×2・上下 V カット `0.508 mm` ×2・四隅 `11×11 mm` 内側 `R=5.0 mm` 丸角一体ポリゴン ×4） | **PASS** |
| **フットプリント配置数** | **`70 / 70`**（実部品 `60` + `NT*` Reducer Pad `10`）、最小パッド外枠間隔 **`0.80 mm`**（全ペア `>= 0.75 mm`）、全キープアウト違反 `0` 件 | **PASS** |
| **配線ゼロ厳守（R4）** | `copperTracks = 0`, `vias = 0` | **PASS** |
| **Phase 3 ルール保全** | `NetClasses = 9/9`, `DiffPairs = 1/1`（`DIFF_USB_COM`） | **PASS** |
| **未配線ライブ PCB DRC** | **非 Connection DRC エラー `0` 件**（未配線ラッツネスト `234` 本） | **PASS** |
| **主要 MST トポロジ指標** | `USB_COM_DP/DN` 平均 **`12.6 mm`**（一直線）、`POWER_2A` 幹線総延長 **`73 mm`**、非 GND 57 ネット総 MST **`744 mm`**（Rev 1 比 **`-11 mm` 短縮**、`LED1101/LED1301` 入替＋`NT1102/NT1301` 入替により交差大幅減少） | **PASS** |
