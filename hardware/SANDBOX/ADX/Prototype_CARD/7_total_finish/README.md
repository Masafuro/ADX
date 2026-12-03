<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 7: トータル銅箔フィニッシュ ＆ 最終銅箔不変ハッシュロック（`7_total_finish/`）

- **状態**: **`Review Ready`**（ANDON v0.4 新設 **G7：物理・熱・EMC・機械銅箔仕上げ** — 全 11 ゲート PASS・**Live EasyEDA Total PCB DRC 完全 `0` 件**・**最終銅箔不変ハッシュ確定** → 人間承認／`7_total_finish/approval.md` 待ち）
- **対象 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（PCB UUID: `4a0de1a7f0ae4aa8`）
- **最終銅箔不変ハッシュ（`copper_lock_sha256`）**:
  - **`25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`**
  - *(※ 次工程 G8 `8_ux_silk/` および G9 `9_release/` で 100% 一致を機械検証する最終不変ロック)*
- **最終更新日**: 2026-12-03

---

## 1. Gate 7 定量検証サマリ（全 11 ゲート 100% PASS）

| ゲート項目 | 実測結果 | 判定 | 根拠ファイル |
| :--- | :--- | :-: | :--- |
| **Live EasyEDA Total PCB DRC** | **`0` 件**（Connection Error `0`・Non-Connection Error `0`・19/19 ネット完全接続） | **PASS** | [pcb_drc_report.json](pcb_drc_report.json) |
| **表裏 1:1 整合 GND ベタ（反り低減）** | `GND_TOP_ACTIVE`（L1）＋ `GND_BOT_ACTIVE`（L2）の **完全 1:1 同一 L 字アクティブ域ベタ**（`Keep Island = No`・**L2 信号分断 `0`**） | **PASS** | [copper_verification.json](copper_verification.json) |
| **表裏貫通スティッチング ＆ 熱ビア** | 総 **39 ビア**（G6 電気/熱 11 ＋ **G7 対称スティッチ/熱 28**、信号ビア `0`）・**最小穴径 `0.30 mm`（マイクロドリル `0`）** | **PASS** | [copper_verification.json](copper_verification.json) |
| **`U0301`（`TPS70933DBVR`）両面放熱 ＆ `EN` 保護** | Pin 2 (`GND`) へ L1＋L2 両面放熱銅＋近傍サーマル/スティッチビア **5 本**結合。Pin 3 (`EN`)・Pin 4 (`NC`) 周囲に細銅ヒゲ・スタブゼロを目視確認 | **PASS** | [total_finish_easyeda.png](total_finish_easyeda.png) |
| **ユニバーサル 598 パッド完全保護** | 338 THT 穴・260 Top SMD 翼には表裏とも一切ベタ侵入なし（細銅ヒゲ・手はんだブリッジ懸念ゼロ） | **PASS** | [total_finish_l1_l2_views.png](total_finish_l1_l2_views.png) |
| **`NT*` Reducer Pad 最終再同期** | **`2/2`（`NT0201`, `NT0301`）** 同一層テーパ橋接銅再同期済・DRC `0` | **PASS** | [sync_report.json](sync_report.json) |
| **8858 禁止帯・制約領域・自由パッド・R9** | 禁止帯 **8/8**・Constraint Region **`0`**・自由パッド **`602`**（M3 4＋ユニバーサル 598）・R9 **4/4 `[FRESH]`** | **PASS** | [copper_verification.json](copper_verification.json) |

---

## 2. G7 追加 28 スティッチングビア配列内訳（すべて `0.30 / 0.60 mm`）

1. **上辺外周（`CN0101` 上方 `Y = 55.90 mm`）**: **10 本**（`X = 20..74 mm`, `6.00 mm` 等間隔）
2. **左右上翼（`CN0101` 左右外縁）**: **6 本**（`X = 20 / 68 / 74 mm`）
3. **バスオプション帯（`Y = 38.60..39.00 mm`）**: **6 本**（上部ベタ下辺の均一縫い止め）
4. **Smart Zone 熱・外周補強**: **6 本**（うち `U0301` 西側熱補強 2 本＋右下外周 4 本、`U0301.3 (EN)` から `>= 2.3 mm` 離隔）

---

## 3. レビュー用ビジュアル ＆ 証跡一式

- **EasyEDA Pro 実レンダリング（L1+L2 両面ベタ・39 ビア・`NT*` 橋接）**: [total_finish_easyeda.png](total_finish_easyeda.png)
- **Top (L1) ＆ Bottom (L2) 対比図**: [total_finish_l1_l2_views.png](total_finish_l1_l2_views.png)
- **最終銅箔検証 ＆ ハッシュロック正本**: [copper_verification.json](copper_verification.json)
- **Total PCB DRC 0 レポート**: [pcb_drc_report.json](pcb_drc_report.json)
- **`NT*` 最終同期レポート**: [sync_report.json](sync_report.json)

---

## 4. 次のアクション（人間承認 ＆ 最終銅箔凍結）

上記表裏レンダリングおよび EasyEDA Pro GUI をご確認いただき、問題なければ `hardware/SANDBOX/ADX/Prototype_CARD/7_total_finish/approval.md` を作成してください。承認を確認次第、**最終銅箔不変ハッシュロック（`25b9f2cb...`）** の下で **Gate 8（`8_ux_silk/`：多角 UX レビュー・両面シルク実装・座標グリッド／I/O Edge ガイド／裏面メモ欄＆20P ピン配表・`USER_GUIDE.md` 作成）** へ進行します。
