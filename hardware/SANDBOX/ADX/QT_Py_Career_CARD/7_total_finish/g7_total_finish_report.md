<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G7` 完了報告書：トータル銅箔フィニッシュ ＆ 銅箔ロック（`7_total_finish/`）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **作成日**: `2027-01-01`
- **ステータス**: **`ReadyForApproval`**（EasyEDA Pro PCB 原本 ＆ **`copper_lock_sha256`** の最終確認・G7 承認待ち）
- **EasyEDA Pro ライブ実描画図（Top + Bottom 全銅箔）**: [7_total_finish/g7_native_easyeda.png](g7_native_easyeda.png)
- **機械可読レポート / 銅箔スナップショット**:
  - [7_total_finish/total_finish_report.json](total_finish_report.json)
  - [7_total_finish/copper_lock_snapshot.json](copper_lock_snapshot.json)
  - [7_total_finish/g7_stitch_vias.json](g7_stitch_vias.json)

---

## 1. 銅箔ロック（Copper Lock）ハッシュ値

> [!IMPORTANT]
> 本 Gate `G7` の人間承認をもって、以下の **`copper_lock_sha256`** を **銅箔不変契約（G8 シルク・UX 工程および G9 製造出図工程での銅箔改変 0 保証）** として凍結します。

- **`copper_lock_sha256`**: **`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`**

---

## 2. Gate G7 総合検証結果（EasyEDA Pro ライブ実測）

| 検証項目 | 実測結果 | 判定 |
| :--- | :--- | :-: |
| **厳格モード Total PCB DRC** | **`0` 件**（`eda.pcb_Drc.check(true, true, true)` — 接続・クリアランス・禁止帯・全項目 0） | **PASS** |
| **G5 / G6 銅箔の不変性** | 非 GND トラック `228 / 228`・非 GND ビア `28 / 28`・専用 SMD GND ビア `12 / 12`（改変 `0`） | **PASS** |
| **Top 層 GND ベタ（`GND_TOP_REF`）** | `GND_BOT_REF` と 1:1 対称ポリゴンで右 QT Py・上 `CN0101`/`1×16P`・`J0301` へ流し込み（孤立島自動除去済） | **PASS** |
| **左 229 穴プロト聖域の無傷性** | **Top 層・Bottom 層とも `0 / 229` 穴内包**・侵入トラック/ビア `0` 件 | **PASS** |
| **GND ステッチングビア追加** | 外周・信号脇・`J0201/J0202` 周囲へ **`26` 個**（`Φ0.30/0.60mm`、最小離隔 `≥0.45mm`・M1–M4 光学枠回避） | **PASS** |
| **銅箔総数サマリ** | 全トラック `241`（非 GND `228`＋GND `13`）、全ビア `66`（非 GND `28`＋専用 GND `12`＋ステッチ `26`）、全ベタ `2`（L1/L2） | **PASS** |

---

## 3. SMD ピンソケット（`J0201 / J0202`）補強 ＆ 銅箔バランス所見

- EasyEDA Pro V4.1.105 API にはティアドロッププリミティブが存在しないため、実効的な機械・熱・EMC 強度を以下の通り確保しました：
  1. `J0201 / J0202`（`C42379199`）は 1 パッドあたり `1.02 × 3.00 mm = 3.06 mm²`（2 本計 **`42.8 mm²`** の広面積 SMD はんだ面）を持ち、さらに **`J0201.1 (VBUS)` は `0.90 mm` 太線**・**`J0201.2 (GND)` は 2 本並列 GND アンカービア**で基板表裏を強固に締結。
  2. ソケット外周および基板全周へ **26 個の GND ステッチングビア** と **Top/Bottom 1:1 対称ベタ GND** を配し、リフロー反り低減・挿抜剛性向上・EMI シールド性を両立。
  3. 左 229 穴プロトエリアは表裏とも完全銅箔フリーのため、ユーザーのはんだ付け・ジャンパ配線時に意図しない GND 短絡が一切起きません。

---

## 4. 次工程（Gate `G8`）への引継ぎ事項

- 次 Gate **`G8`（銅箔不変下 多角 UX レビュー・シルク・3D 目視・ユーザーガイド）** では、**銅箔プリミティブには一切触れず（`copper_lock_sha256` 厳密一致を検証）**、以下を実施します：
  1. [pcb_typography_rules.md](../../../../docs/ja/pcb_typography_rules.md) 準拠のシルク整備（`ADAFRUIT QT PY ONLY / NO XIAO w/ EXT 24V` 警告、`1×16P` ピン名 `G, P1..P11, 3V, 5V, G`、`Φ7.0` M3 座面円、`M1–M4` 光学マーク、`5V`/`3V3` LED ラベル、`J0301` Qwiic 極性、裏面 `FAB ID ZONE`＋基板名/リビジョン/日付）
  2. EasyEDA Pro 3D ビュー目視確認 ＆ Total DRC = `0` ＋ `copper_lock_sha256` 一致確認
  3. `8_ux_silk/USER_GUIDE.md` および `8_ux_silk/adx_qtpy.py`（CircuitPython ピン定義モジュール）作成
