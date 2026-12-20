<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 4 (`4_preplace/`): `8858 v0.2` 外形・禁止帯・協働 Pre-Place 成果物

- **プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`（`projectUuid`: `ca4594ac9ef735e1bac1b39ea9eafc31a3a9c2b8d5a11202be8647d77d7b0045`）
- **規格準拠**: **`8858 Form Factor v0.2`**（`88.0 × 58.0 mm`, 四隅 `R = 4.0 mm`, M3 NPTH `Φ3.30 mm` ピッチ `76.0 × 46.0 mm`, 左右 `3.0 mm` カードガイド）
- **ステータス**: **`REVIEW_READY`**（配線 `0`・ビア `0`・ベタ `0`・非接続 DRC エラー `0`）

---

## 1. 成果物一覧

| ファイル | 内容 | SHA-256（先頭 16 桁） |
| :--- | :--- | :---: |
| [`preplace_plan.json`](preplace_plan.json) | 全 41 部品配置座標・回転・ロック区分・幾何検証結果 | `e320f8673a522450` |
| [`preplace_report.json`](preplace_report.json) | EasyEDA Pro 適用結果・全 41 部品実測リードバック・DRC 結果 | `29ed3aa1e7a4999a` |
| [`footprint_metrics.json`](footprint_metrics.json) | 全 41 フットプリント（180 パッド）実測ローカル寸法 | — |
| [`preplace_full.png`](preplace_full.png) | EasyEDA Pro ネイティブ 2D PCB 画面 | — |
| [`preplace_ratsnest_sig.png`](preplace_ratsnest_sig.png) | 全幅 88×58 mm・非 GND 39 ネット Ratsnest 可視化 | `ff2adb5397a6b6ee` |
| [`preplace_ratsnest_full.png`](preplace_ratsnest_full.png) | 全幅 88×58 mm・全 40 ネット（GND 含む）Ratsnest | — |
| [`preplace_zoom_clusters.png`](preplace_zoom_clusters.png) | 2 パネル拡大（USB/MCU/F-02 ＆ 電源/SY6280/ME6211） | `e35b40466dd4df09` |
| [`../3_nets/integrated/pcb_rules_applied.json`](../3_nets/integrated/pcb_rules_applied.json) | G3 DRC ルール注入証跡（9 NetClass + `USB_FS` 差動ペア + 40 NetColor） | — |

---

## 2. 検証サマリー（実測）

| チェック項目 | 結果 | 備考 |
| :--- | :---: | :--- |
| **G3 DRC ルール注入・保持** | **PASS** | NetClass **9/9**・差動ペア **`USB_FS`** (`USB_DP`/`USB_DN`) **1/1**・NetColor **40/40**・`Constraint Region = 0` |
| **基板外形・取付穴** | **PASS** | `88.0 × 58.0 mm`, `R = 4.0 mm` 四隅フィレット / M3 NPTH `4/4` ロック済 |
| **`8858 v0.2` 標準禁止帯** | **PASS** | **8/8 作成・ロック済**（左右 `3.0 mm` ＆ 四隅 `M3 R=5.0 mm` は全禁止、上下辺 `0.508 mm` は銅箔禁止のみ） |
| **部品配置数・干渉** | **PASS** | **41/41 配置**（実部品 34 + `NT*` 7） / ボディ干渉 **0** / パッド禁止帯違反 **0** |
| **No-Routing 規約** | **PASS** | 銅箔配線 **`0` 本**・ビア **`0` 個**・未配線エアワイヤ `165` 本 |
| **Live 非接続 PCB DRC** | **PASS** | **`0` エラー** |
| **`CN1001` (`C9144`) Hard Lock** | **PASS** | `(44.0, 47.0) mm`, `rot=180°`, **Pin 1 実測 `(32.570, 45.731) mm`**（`+Y` 背面開口・`▼` 左下一致） |

---

## 3. ゾーニングと主要近接距離（監査指摘対応）

### 前面 `66.0 mm` I/O エッジ（`X = 11.0 〜 77.0 mm`, 左 → 右）
`[SW0901 ROM ISP]` → `[SW0801 UF2 BOOT]` → `[J0501 USB-COM 16P]` → `[SW0301 POW_SW/RST]` → `[J0101 USB-POW 6P]`
- ロジック／書込系を左側、電源入力系を右側に分離し、**`POWER_2A`（赤）が信号線と交差せず `CN1001` Pin 17–20 へ直上供給**される構成。
- オンボード `1×4P` SDI デバッグヘッダ `J1101`（`C2905435`）は左空き領域 `(15.5, 25.5) mm`（`M1`/`M3`/`CN1001` 非干渉）へ縦配置。

### 主要近接距離（実測値）

| 対象 | 中心間距離 (mm) | 対応制約・監査 ID |
| :--- | :---: | :--- |
| **`NT0201.2` ↔ `U0201.5`** | **`1.154`** *(エッジ間ネック ≈ `0.28 mm`)* | **F-04** (`TOPO-03`: ≤ 1.0 mm ネック) |
| **`NT0202.2` ↔ `U0201.1`** | **`1.154`** *(エッジ間ネック ≈ `0.28 mm`)* | **F-04** (`TOPO-03`: ≤ 1.0 mm ネック) |
| **`N_C0201.1` ↔ `U0201.5` / `N_C0202.1` ↔ `U0201.1`** | **`3.736 / 3.737`** | `SY6280AAAC` 入出力 `10µF` デカップリング |
| **`N_C0401.1` ↔ `U0401.1`** | **`2.534`** | **F-01** (`TOPO-04`: `ME6211` `6V` マージン強化) |
| **`N_C0402.1` / `N_C0403.1` ↔ `U0401.5`** | **`2.572 / 2.813`** | `ME6211` 出力 `1µF` + `100nF` |
| **`N_C0601.1` ↔ `U0601.5`** | **`1.603`** *(縦置きで `USB_DP/DN` 直線確保)* | `TOPO-02`（絶縁 `USB_COM_VBUS` バイパス） |
| **`NT0701.2` ↔ `U0701.2`** | **`1.299`** *(エッジ間ネック ≈ `0.77 mm`)* | `TOPO-05`（`3V3_MCU` 細幅直結） |
| **`N_C0701.1` ↔ `NT0701.2`** | **`1.972`** | `CH32X035` `100nF` 直近バイパス |
| **`R0901.2` ↔ `U0701.27` (`USB_DP`)** | **`1.695`** | **F-02** (`TOPO-01`: スタブ最短遮断) |

---

## 4. 人間 GUI レビュー ＆ 承認チェックリスト（`TOPO-06` / `F-03`）

EasyEDA Pro GUI でプロジェクト **`Sandbox_ADX_CORE_CX5_v2_91596`** を開き、以下をご確認ください：

- [ ] **3D ビュー（`View → 3D View`）での向き確認（F-03）**：
  - `CN1001` (`C9144`)：`+Y`（上辺）開口・Pin 1 `▼` が左下 `(32.57, 45.73)`・キー溝の向きが市販リボンケーブル赤線と一致すること
  - `SW0801` / `SW0901` (`C720474`) および `SW0301` (`MSK12C02`)：アクチュエータ／ノブが `-Y`（前面）を向き、基板エッジから適切に操作可能であること
  - `J0101` / `J0501`（Type-C）：前面開口が `-Y` へ約 `+0.9〜+1.1 mm` 張り出していること
- [ ] GUI 上で微調整・`Lock` を希望される部品があれば実施ください（完了後に G5 で実座標を正本同期します）。
- [ ] 問題なければ **`4_preplace/approval.md`** をご記入・承認いただければ、Gate 5（`5_route/`: 厳密 `Net Ranking` ＆ 小バッチ協働配線）へ進みます。
