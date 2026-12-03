<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 6: 電気的フィニッシュ（Electrical Finish / `6_finish/`）

- **状態**: **`Review Ready`**（ANDON v0.4 体系における **G6：電気的開通 ＆ 基準リターン確定** — 全 19/19 ネット 100% 接続・**Live EasyEDA Total PCB DRC 完全 `0` 件**・`NT0201`/`NT0301` 2/2 再同期済 → 人間承認／`6_finish/approval.md` 待ち）
- **対象 EasyEDA Pro プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（PCB UUID: `4a0de1a7f0ae4aa8`）
- **G6 時点銅箔チェックポイントハッシュ（`phase6_copper_lock_sha256`）**:
  - `cfde90c7db40f456263531305d96eb9e33a554c08509ae521db9a87b722522f9`
  - *(※ 最終的な銅箔不変ロックハッシュは、次工程 **G7：`7_total_finish/`（Top GND ベタ・表裏貫通スティッチングビア・熱/EMC/銅バランス仕上げ）** の完了時に確定し、G8/G9 へ引き継ぐ)*
- **最終更新日**: 2026-12-03

---

## 1. Gate 6 定量検証サマリ（全 9 ゲート 100% PASS）

| ゲート項目 | 実測結果 | 判定 | 根拠ファイル |
| :--- | :--- | :-: | :--- |
| **Live EasyEDA Total PCB DRC** | **`0` 件**（Connection Error `0`・Non-Connection Error `0`・19/19 ネット完全接続） | **PASS** | [pcb_drc_report.json](pcb_drc_report.json) |
| **Bottom (L2) GND プレーン ＆ L2 分断数** | アクティブ域（バス＋Smart Zone）単一 L 字ソリッド GND プレーン・**L2 信号配線 `0` 本（分断ゼロ）** | **PASS** | [copper_verification.json](copper_verification.json) |
| **Top (L1) コプレーナ GND ガード** | Pins `1, 3, 5` 連続 GND コプレーナガード・Pin `11` I2C/SPI 境界・Pin `16` VBUS 防火壁・`J0401` GND バー敷設済 | **PASS** | [finish_l1_l2_views.png](finish_l1_l2_views.png) |
| **最小ビア穴径 ＆ ビア構成** | 全 **11 ビア**（`U0301` サーマルビア 3＋専用 SMD GND ビア 6＋コプレーナスティッチ 2、信号ビア `0`）・**最小穴径 `0.30 mm`（マイクロドリル `0`）** | **PASS** | [copper_verification.json](copper_verification.json) |
| **`U0301`（`TPS70933DBVR`）制約遵守** | Pin 2 (`GND`) 広幅 `0.40 mm` 放熱チムニー＋サーマルビア 3 本、Pin 3 (`EN`)・Pin 4 (`NC`) 完全孤立 | **PASS** | [finish_rendered_easyeda.png](finish_rendered_easyeda.png) |
| **ユニバーサル 598 パッド手はんだ保護** | L2 ベタをアクティブ回路域へ限定し、全 338 THT 穴・260 Top SMD 翼周囲の細銅ヒゲ／手はんだブリッジ懸念を **構造的にゼロ化** | **PASS** | [finish_l1_l2_views.png](finish_l1_l2_views.png) |
| **`NT*` Reducer Pad 再同期** | **`2/2`（`NT0201`, `NT0301`）** 同一層テーパ橋接銅再同期済・DRC `0` | **PASS** | [sync_report.json](sync_report.json) |
| **8858 禁止帯 ＆ Constraint Region** | 禁止帯 **8/8** 保全・Constraint Region **`0`**・自由パッド **`602`**（M3 4＋ユニバーサル 598）保全 | **PASS** | [copper_verification.json](copper_verification.json) |
| **R9 SHA-256 鮮度チェーン** | 全 4 頁 `2_pages/S*/sheet.json` **`[FRESH]`** | **PASS** | [copper_verification.json](copper_verification.json) |

---

## 2. レビュー用ビジュアル ＆ 証跡一式

- **EasyEDA Pro 実レンダリング（銅箔・`NT*` 橋接・L2 ベタ完成状態）**: [finish_rendered_easyeda.png](finish_rendered_easyeda.png)
- **Top (L1) ＆ Bottom (L2) 高コントラスト対比図**: [finish_l1_l2_views.png](finish_l1_l2_views.png)
- **銅箔検証 ＆ ハッシュロック正本**: [copper_verification.json](copper_verification.json)
- **Total PCB DRC 0 レポート**: [pcb_drc_report.json](pcb_drc_report.json)
- **`NT*` 再同期レポート**: [sync_report.json](sync_report.json)

---

## 3. 次のアクション（人間承認 ＆ G6 電気的フィニッシュ凍結）

上記表裏完成図（Top ベタなしの透視状態での全ネット開通・専用ビア・L2 基準 GND プレーン）および EasyEDA Pro GUI をご確認いただき、問題なければ `hardware/SANDBOX/ADX/Prototype_CARD/6_finish/approval.md` を作成してください。承認を確認次第、**Gate 7（`7_total_finish/`：物理・熱・EMC・機械フィニッシュ — アクティブ域 Top GND ベタ・表裏貫通スティッチングビア配列・`U0301` 両面放熱強化・細銅ヒゲ排除・最終 `copper_lock_sha256` 確定）** へ進行します。
