<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CERN-OHL-P-2.0
-->

# ADX ハードウェアリポジトリ (Hardware Repository)

本ディレクトリは、ADX エコシステム（**`Build, Mount, and Run Your Board Anywhere.`**）におけるハードウェア設計データ（回路図、PCB アートワーク、BOM、製造データ、実機検証ログ等）を管理・公開するリポジトリです。

現行の全体戦略・Wave ロードマップについては **[LINEUP.md](LINEUP.md)** を参照してください。

---

## 1. 現行アクティブ・ハードウェア

ADX のハードウェアは、**8858 Form Factor**（`88.0 × 58.0 mm`）および共通の **20 ピン IDC 拡張バス（`ADX-BUS-SPEC-v5.0`）** を共有する「Core シリーズ（メインボード）」と「CARD シリーズ（機能拡張基板）」で構成されます。

### 1.1 Core シリーズ（メイン MCU ボード）

| ボード名 | ステータス | 主な特徴 | 公式ハブ・リンク |
| :--- | :--- | :--- | :--- |
| **`ADX CORE-U v3`** *(Flagship / `8858 v0.1-alpha`)* | **実機検証 PASS 済**<br>(`5pcs` PCBA 受領・Exp 01〜07 ＆ MCP v2 PASS) | Microchip `ATtiny1616-MNR`（`3.3V / 10MHz`）＋ Dual Type-C（`USB-POW 5V/2A` ＋ `USB-COM` 独立 `CH342K`：`CH0` UPDI / `CH1` UART）＋ `TPS259470` eFuse ＋ オンボード `VBUS/IBUS` 電力計測。`ADX-BUS-SPEC-v5.0` 準拠。 | [CORE-U v3 ハブ](CORE-U/v3/README.md) / [USER_GUIDE.md](CORE-U/v3/USER_GUIDE.md) / [DEVELOPER_REFERENCE.md](CORE-U/v3/DEVELOPER_REFERENCE.md) / [実機実験ログ](CORE-U/v3/hands_on_review/experiment_log.md) |
| **`ADX CORE-U v4`** *(Next Rev / `8858 v0.2`)* | **仕様確定・CAD 移行中** | `v3` の電気設計を完全継承しつつ、**`8858 v0.2`**（角 `R = 4.0 mm`・Right-Angle Eject Header `C221002`・標準スロットイン筐体・4 段階タイポグラフィ）へ刷新する次期リビジョン。 | [コンセプト](CORE-U/v4/concept.md) / [設計仕様書](CORE-U/v4/spec_proposal.md) |

### 1.2 CARD シリーズ（拡張アドオン基板）

| ボード名 | ステータス | 概要 | リンク |
| :--- | :--- | :--- | :--- |
| **`ADX Reference CARD v1` & 標準筐体** | **PCB DRC `0/0` PASS・筐体 Phase 1 完了** | **`8858 v0.2`** 公式マスターテンプレート（角 `R = 4.0`・Right-Angle `C221002`・`ADX-BUS-SPEC-v5.0`・光学マーカー `M1–M4`・4 段階シルク）および **`build123d` 標準スロットイン筐体**（`96 × 90 × H24 mm`・干渉 `0.0000 mm³`・STEP/STL）。 | [テンプレート計画・実績](CARD/Reference/v1/plan.md) / [標準筐体構想書](CARD/Reference/v1/enclosure/concept.md) / [旧 v0 仕様](CARD/Reference/v0/concept.md) |
| **`ADX Prototype CARD v1`** *(New / `8858 v0.2`)* | **PCB DRC `0/0` PASS・ガーバー検証済** | Smart Zone 全廃の純ユニバーサル ENIG ベア PCB。上下 2 列（`r=14 / r=5`）`1×20P` 完全直結＋大径 I/O Edge（`52 穴`）＋左右 `1.27 mm` SMD 翼（`260 パッド`）＋ `C221002` 1 点参考 BOM。 | [コンセプト・検証](CARD/Prototype/v1/concept.md) / [Gerber](CARD/Prototype/v1/data/Gerber_ADX_Prototype_CARD_v1.zip) / [旧 v0](SANDBOX/ADX/Prototype_CARD/USER_GUIDE.md) |
| **`ADX Prototype CARD v0`** *(Legacy)* | **Bare PCB 発注済** (`v0.1-alpha`) | 旧 `v0.1-alpha`（Smart Zone 付き・垂直 IDC）。 | [構想書](SANDBOX/ADX/Prototype_CARD/concept.md) / [USER_GUIDE.md](SANDBOX/ADX/Prototype_CARD/USER_GUIDE.md) / [データ](CARD/Prototype/v0/) |
| **`ADX 5V Drive I/O CARD`** | **次期有力候補（G0 凍結待ち）** | 3.3V マイコンから市販 NEMA モータードライバ（`TB6600` / `DM542T` 等）や 5V 現場負荷を電源隔離・片側端子台で確実に駆動する汎用 `4×4` 5V I/O カード。 | [コンセプト書](CARD/5V_Drive_I_O/concept.md) / [仕様案](CARD/5V_Drive_I_O/spec_proposal.md) |

### 1.3 別ライン（ADX 外）

| 製品名 | ステータス | 概要 | リンク |
| :--- | :--- | :--- | :--- |
| **`VERSO-2`** | **Phase 1 ソフト PASS・実機到着待ち** | `RP2354A` 搭載・2 端子絶縁 Android OTG スマートマルチメーター。 | [コンセプト書](VERSO-2/concept.md) / [仕様書](VERSO-2/spec.md) / [Phase 1 レポート](VERSO-2/report/phase1_sw_otg_bringup_report.md) |

---

## 2. 規格・共通ライブラリ・作業場

### 2.1 フォームファクタ ＆ バス規格（SSOT）
- **8858 フォームファクタ仕様（`v0.2`）**: [日本語仕様書](../docs/ja/8858_formfactor.md) / [English Spec](../docs/en/8858_formfactor.md) *(旧世代: [8854](../docs/ja/8854_formfactor.md) / [8748](../docs/ja/8748_formfactor.md))*
- **ADX 20 ピンバス規格（英語 SSOT）**: [`ADX-BUS-SPEC-v5.0`](../docs/spec/ADX_PINOUT.md)
- **ADX ピン配置解説ガイド**: [日本語](../docs/ja/ADX_pinout.md) / [English](../docs/en/ADX_pinout.md)
- **PCB シルクスクリーン・タイポグラフィルール（`v1.0`）**: [日本語](../docs/ja/pcb_typography_rules.md) / [English](../docs/en/pcb_typography_rules.md)

### 2.2 共通 CAD ライブラリ（[`library/`](library/README.md)）
- **ADX Reducer Pad**: EasyEDA Pro で `One Net, One Rule` を実現する標準異径接手（`.elibz`）および監査 CLI（[README](library/reducer_pad/README.md) / [仕様書](library/reducer_pad/spec/reducer_pad_spec.md)）

### 2.3 設計作業場 ＆ 過去世代アーカイブ
- **[`SANDBOX/`](SANDBOX/)**: 基板設計プロセス（回路図生成・配線・監査・中間成果物）の作業場。
- **[`CORE-U/archive/`](CORE-U/archive/)**: `CORE-U` 進化過程の旧リビジョン（`rev0`〜`rev6`）および検討資料（[comparison.md](CORE-U/comparison.md)）。
- **[`CARD/archive/`](CARD/archive/)**: 見送り・保留となった CARD 検討記録（`Andon` / `SO101`）。
- **[`archive/`](archive/)**: 過去世代の Core ボード・試作群（旧 `CORE-A` / `CORE-A5` / `CORE-B` / `CORE-D` / `CORE-G` / `RPR4` および統合済み旧 [`OLD/`](archive/OLD/) 配下の `CORE-CX5` 等）。

---

## 3. 命名規則・グレード分類（無印 vs `PRO`）

```text
ADX [FAMILY]-[TYPE] [GRADE]
```

1. **Standard Grade（無印）**: USB Type-C 等を活用し、机上開発から現場実装まで手軽に扱う標準グレード（例：`ADX CORE-U`, `ADX CARD-DIO5V`）。
2. **PRO Grade（`PRO` 付与型）**: 民生 USB ボトルネックを排し、スプリング端子台・絶縁 I/O・全 BOM 定格試験保証を前提とする業務用上位グレード（例：`ADX CORE-A PRO`）。

※ 詳細基準は [ハードウェア命名規則・グレード分類基準](../docs/ja/hardware_naming_rules.md) を参照してください。

---

## 4. ライセンス

本ディレクトリ内のすべてのハードウェア設計データは、**CERN-OHL-P-v2（CERN Open Hardware Licence Version 2 - Strongly Reciprocal）** のもとで公開されています。
詳細は [LICENSE.md](../LICENSE.md) および [LICENSES/CERN-OHL-P-2.0.txt](../LICENSES/CERN-OHL-P-2.0.txt) を参照してください。
