<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 6: `6_finish/` — 電気的フィニッシュ（GND ベタ・全ビア・銅箔凍結 / v1.3）

- **状態**: **`Frozen`**（[6_finish/approval.md](approval.md) 承認済：`2026/12/02 19:17` — 全 **62 / 62 ネット 100% 接続**・Bottom＋Top 全面 GND ベタ（案 A）・全 **14 / 14 点 `NT*` 橋接同期済**・Live PCB DRC **完全 `0` 件**・定量検証全 **13 ゲート PASS**・R9 SHA-256 **`[FRESH]`**・銅箔不変ハッシュ `1c21f18b` 確定 → Phase 7 `7_silk/` へ引継ぎ済）
- **工程境界（1 Phase = 1 関心事）**:
  - **Phase 6（`6_finish/`）**：銅箔・ベタ・ビア・DRC 完全 `0` による **電気的フィニッシュ＆銅箔凍結** に 100% 専念（Phase 7 へ引き継ぐ銅箔不変ハッシュ `phase6_copper_lock_sha256` を確定）。
  - **Phase 7（`7_silk/`）**：凍結した銅箔を 1 µm も動かさずに、シルク整理・3D 外観・製造データ出力・`verify_reducer_pads.py` 全 7 項目 PASS・別コンテキスト独立 PCB/DFM 敵対監査（`FAIL: 0`）・最終出図凍結を実施。

---

## 完了検証サマリー（全 13 ゲート **PASS**）

| 項目 | 実測値 | 判定 |
| :--- | :---: | :-: |
| **Live PCB DRC（Total / 非Conn / 未接続）** | **`0` / `0` / `0`**（全 62 / 62 ネット接続） | **PASS** |
| **GND 全面ベタ（案 A）** | **`GND_BOT`（L2）＋ `GND_TOP`（L1）**（`Keep Island = No`・8858 禁止帯自動回避） | **PASS** |
| **14 点 `NT*` Reducer Pad 橋接同期** | **`14 / 14`**（ベタリビルド込 DRC `0`） | **PASS** |
| **総トラック数** | **`503` 本**（信号 `450` 本＋GND ドッグボーン `53` 本） | **PASS** |
| **総ビア数 / 最小ドリル穴径** | **`149` 本**（信号 `49`＋GND `100`） / **`0.300 mm`**（JLCPCB 無料枠 100%） | **PASS** |
| **人間 Lock 5 部品ドリフト** | **`0.000 mm`**（`CN1001, J0301, J0601, LED1101, LED1301`） | **PASS** |
| **8858 禁止帯 / Constraint Region** | **`8 / 8` 保全 / `0` 個** | **PASS** |
| **禁止領域ビア（`U0101` VBUS バー / `M1〜M4` 四隅）** | **`0` 本 / `0` 本** | **PASS** |
| **Bottom 3 大聖域（計画外侵入）** | **`0` 本**（`U0401.5` 承認済 90°直交 `USB_COM_VBUS` 橋 `3.25 mm` 除く） | **PASS** |
| **USB 差動等長差 / 4 線ケルビン差** | **`0.595 mm`** (`<= 2.0 mm`) / **`0.018 mm`** (`<= 0.5 mm`) | **PASS** |
| **R9 SHA-256 鮮度** | **`[FRESH]`**（14 / 14 頁 `sheet.json` 一致） | **PASS** |
| **Phase 6 銅箔不変ロック SHA-256** | `1c21f18bc605f3384975fd7e3414a36c94a94755b7bf601c729460858c5a334c` | **LOCKED** |

---

## 正本成果物一覧（`6_finish/` 完結 — `approval.md` 参照用）

| ファイル | 種別 | 内容 |
| :--- | :---: | :--- |
| [plan.md](plan.md) | 計画書 | Phase 6（Rev 2：電気的フィニッシュ専念・`7_silk/` 分離）実施計画 |
| [sync_report.json](sync_report.json) | 同期証跡 | `sync_reducer_pads.mjs` 実行結果（`14 / 14` 永続化・Live DRC `0`） |
| [pcb_drc_report.json](pcb_drc_report.json) | DRC 証跡 | Live EasyEDA PCB DRC 完全 `0` 件レポート |
| [copper_verification.json](copper_verification.json) | 定量検証 | 全 13 ゲート PASS・R9 `[FRESH]`・`phase6_copper_lock_sha256` 埋込 |
| [finish_rendered_easyeda.png](finish_rendered_easyeda.png) | 実画面図 | EasyEDA Pro 実レンダリング画像（Top＋Bottom GND ベタ・8858 禁止帯） |
| [finish_overview.png](finish_overview.png) | 正本図 | 全 62 ネット・全 149 ビア（信号/パッドGND/スティッチング色分け）俯瞰図 |
| [finish_top.png](finish_top.png) | 正本図 | Top 層専用図（L1＋`GND_TOP`＋14 点 `NT*`） |
| [finish_bottom.png](finish_bottom.png) | 正本図 | Bottom 層専用図（L2＋`GND_BOT`＋3 大聖域確認） |

---

## 進行チェックリスト

- [x] **Step 6.1**：Bottom 全面 GND ベタ ＆ 全 61 `GND` パッド接続（EP 対角2/横2・LDO サーマル3・TVS 並列2・パスコン15専用・`Total DRC = 0`）
- [x] **Step 6.2**：Top 全面 GND ベタ（案 A）＋ 4 方向対称スティッチング／リターンビア ＋ `sync_reducer_pads.mjs` `14 / 14` 再同期（`Total DRC = 0`）
- [x] **Step 6.3**：定量検証全 13 ゲート PASS・銅箔不変ハッシュ確定・正本画像 4 点 ＆ `6_finish/` パッケージ完備
- [x] **Step 6.4（人間マネージャー）**：[6_finish/approval.md](approval.md) 作成（**`Frozen`** / `2026-12-02`） → **Phase 7（`7_silk/`）** へ移行
