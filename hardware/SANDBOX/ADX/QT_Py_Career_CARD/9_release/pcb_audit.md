<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G9` 独立 Read-Only バイナリ・DFM 監査報告書（`pcb_audit.md`）

- **対象ボード**: `ADX Carrier for QT Py`（ANDON Development v0.5 / `Light CARD` プロファイル）
- **監査エージェント**: Independent Read-Only G9 Release Auditor（`research` subagent `673ab213-4876-40c0-8096-76afb5ddd575`）
- **監査日**: `2027-01-01`
- **総合判定**: **`PASS（17 / 17 PASS, FAIL = 0）`**（製造影響ゼロの情報注記 2 件あり）

---

## 1. リリースパック完全性（`release_jlcpcb/`） — **PASS (4/4)**

| ファイル | 判定 | サイズ | SHA-256 |
| :--- | :-: | --: | :--- |
| `ADX_Carrier_for_QT_Py_v1_gerber.zip` | **PASS** | `132,801 B` | `4ed486edd751cca41d4ca905b35f3488425a2625c0804ac64be6cffe516aa0e9` |
| `ADX_Carrier_for_QT_Py_v1_bom_jlcpcb.csv` | **PASS** | `565 B` | `7182542ac124dcdb416cec238fec337d5fb3be76187f01b33703ad85e0d389ae` |
| `ADX_Carrier_for_QT_Py_v1_cpl_jlcpcb.csv` | **PASS** | `403 B` | `41be91b6af734a01d13d71dd68fa3dfbd07e60ba7d00a4782f7d520f337adcf9` |
| `ADX_Carrier_for_QT_Py_v1_final.epro` | **PASS** | `169,984 B` | `56cc719afaeb867bfccbe4c5709629ab4df7288c4d50f9da7e5e3d7743a8b1df` |

---

## 2. ガーバー外形・層整合性・`FAB ID ZONE` 監査 — **PASS (3/3)**

- **必須 11 層存在確認**: **PASS**（`GTL, GBL, GTO, GBO, GTS, GBS, GTP, GBP, GKO, Drill_PTH_Through.DRL, Drill_NPTH_Through.DRL` 全ファイル非空・存在）
- **外形寸法（`Gerber_BoardOutlineLayer.GKO`）**: **PASS**
  - `X = [0.0000, 88.0000] mm`（誤差 `0.0000 mm`）
  - `Y = [0.0000, 58.0000] mm`（誤差 `0.0000 mm`）
- **シルク層整合 ＆ `FAB ID ZONE` 空白検証**: **PASS**
  - `GTO`: `1,621` セグメント / `6` リージョン、`GBO`: `2,771` セグメント / `9` リージョン
  - 裏面 `FAB ID ZONE`（`X_pcb=[59.400, 73.400], Y=[2.400, 5.900]`）：**セグメント `0` / フラッシュ `0` / リージョン `0`**（最寄り `GBO` 頂点まで **`5.026 mm`** 離隔）

---

## 3. Excellon ドリル実バイナリ監査 — **PASS (3/3)**

- **全 335 物理穴（`Drill_PTH_Through.DRL` + `Drill_NPTH_Through.DRL`）仕様完全一致**: **PASS**
  - `Φ3.30 mm` NPTH: **`4` 穴**（`(6,6), (6,52), (82,6), (82,52)` 誤差 `≤ 0.0012 mm`）
  - `Φ1.25 mm` PTH: **`28` 穴**（左プロト手前 2 行 `r=0,1` 端子台対応）
  - `Φ1.10 mm` PTH: **`20` 穴**（`CN0101` 20P IDC）
  - `Φ1.00 mm` PTH: **`16` 穴**（`J0401` `1×16P`）
  - `Φ0.91 mm` PTH: **`201` 穴**（左プロト汎用行 `r=2..13`）
  - `Φ0.40 mm` PTH: **`2` 穴**（`VBUS` 電源ビア）
  - `Φ0.30 mm` PTH: **`64` 穴**（`3V3`・信号・GND ビア）
- **左 229 穴プロト聖域 ビア侵入監査**: **PASS** — 全 66 ビアに対し侵入 **`0` 件**（最寄りビア `(51.100, 8.700)` で離隔 `1.061 mm`）

---

## 4. BOM / CPL クロス監査 ＆ 非 BOM 混入ゼロ確認 — **PASS (4/4)**

- **BOM 対 `0_concept/parts_shelf.json`**: **PASS** — 実装 **`11` ユニーク LCSC 品番 / `13` 実装部品**が 1 対 1 完全一致。
- **CPL 対 BOM ＆ 面確認**: **PASS** — **`13 / 13`** 完全一致、全 `13` 部品が **`Layer = Top`**（片面 PCBA）。
- **DNP / 非 BOM 混入ゼロ確認**: **PASS** — BOM / CPL 双方とも **`R0301, R0302, J0401, PROTO_ARRAY, MH*, TP_*, NT*` 混入 `0` 件**。
- **CPL 座標・回転角対 `.epro` 実基板**: **PASS** — 全 `13 / 13` 部品で位置誤差 **`0.0000 mm`**・回転角誤差 **`0°`**。

---

## 5. 銅箔ロック不変性・最終 DRC・実ガーバー目視監査 — **PASS (3/3)**

- **`copper_lock_sha256` 再計算一致**: **PASS**
  - 再計算値：`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`（G7・G8・`.epro` 直接パースの全 `241` トラック・`66` ビア・`2` ベタと完全一致）
  - 厳格モード Total PCB DRC：**`0` 件**
- **実ガーバー目視検証（[g9_gerber_release_verify.png](g9_gerber_release_verify.png)）**: **PASS** — 表裏シルク完全分離・反転向き正常・`FAB ID ZONE` 空白・左プロト銅箔ゼロを目視確認。

---

## 6. 非ブロッキング情報注記（製造影響ゼロ）

1. **`4_preplace/preplace_coords_live.json` の一部トップレベル旧値**: `release_jlcpcb/` の CPL・`.epro`・Gerber・`g4_preplace_report.md` および `preplace_coords_live.json` 内の `pins` 配列は全 13 部品で `0.0000 mm` 完全一致しているが、`preplace_coords_live.json` トップレベル `x/y/rot` に G4 微調整前の旧値が 5 部品分残存（製造・PCBA 影響ゼロ）。
2. **`Gerber_BottomPasteMaskLayer.GBP` のテストパッド 3 点**: `TP_5V/3V/G` に `Φ1.50mm` 開口があるが、本基板は **Top 片面 PCBA（Bottom 実装 0 点）** のため JLCPCB で裏面ステンシルは生成・適用されない（製造・PCBA 影響ゼロ）。
