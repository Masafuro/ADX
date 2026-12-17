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
| **`ADX CORE-U v3`** *(Flagship)* | **実機検証 PASS 済**<br>(`5pcs` PCBA 受領・Exp 01〜07 ＆ MCP v2 PASS) | Microchip `ATtiny1616-MNR`（`3.3V / 10MHz`）＋ Dual Type-C（`USB-POW 5V/2A` ＋ `USB-COM` 独立 `CH342K`：`CH0` UPDI / `CH1` UART）＋ `TPS259470` eFuse ＋ オンボード `VBUS/IBUS` 電力計測。`ADX-BUS-SPEC-v5.0` 準拠。 | [CORE-U v3 ハブ](CORE-U/v3/README.md) / [USER_GUIDE.md](CORE-U/v3/USER_GUIDE.md) / [DEVELOPER_REFERENCE.md](CORE-U/v3/DEVELOPER_REFERENCE.md) / [実機実験ログ](CORE-U/v3/hands_on_review/experiment_log.md) |

### 1.2 CARD シリーズ（拡張アドオン基板）

| ボード名 | ステータス | 概要 | リンク |
| :--- | :--- | :--- | :--- |
| **`ADX Prototype CARD`** | **Bare PCB 発注済** | `8858` 準拠・ENIG ベア PCB。2×20P ADX バス引き出し ＋ THT/SMD ユニバーサル試作エリア ＋ 片辺 I/O Edge。 | [構想書](SANDBOX/ADX/Prototype_CARD/concept.md) / [USER_GUIDE.md](SANDBOX/ADX/Prototype_CARD/USER_GUIDE.md) / [データ](CARD/Prototype/) |
| **`ADX 5V Drive I/O CARD`** | **次期有力候補（G0 凍結待ち）** | 3.3V マイコンから市販 NEMA モータードライバ（`TB6600` / `DM542T` 等）や 5V 現場負荷を電源隔離・片側端子台で確実に駆動する汎用 `4×4` 5V I/O カード。 | [コンセプト書](CARD/5V_Drive_I_O/concept.md) / [仕様案](CARD/5V_Drive_I_O/spec_proposal.md) |
| **`ADX Reference CARD`** | **リファレンス仕様** | `8858` キープアウト・`ADX-BUS-SPEC-v5.0`・THT Eject Header・光学マーカーの公式リファレンス。 | [コンセプト書](CARD/Reference/concept.md) / [8858 検討書](CARD/Reference/8858ff_plan.md) |

### 1.3 別ライン（ADX 外）

| 製品名 | ステータス | 概要 | リンク |
| :--- | :--- | :--- | :--- |
| **`VERSO-2`** | **Phase 1 ソフト PASS・実機到着待ち** | `RP2354A` 搭載・2 端子絶縁 Android OTG スマートマルチメーター。 | [コンセプト書](VERSO-2/concept.md) / [仕様書](VERSO-2/spec.md) / [Phase 1 レポート](VERSO-2/report/phase1_sw_otg_bringup_report.md) |

---

## 2. 規格・共通ライブラリ・作業場

### 2.1 フォームファクタ ＆ バス規格（SSOT）
- **8858 フォームファクタ仕様**: [日本語仕様書](../docs/ja/8858_formfactor.md) / [English Spec](../docs/en/8858_formfactor.md) *(旧世代: [8854](../docs/ja/8854_formfactor.md) / [8748](../docs/ja/8748_formfactor.md))*
- **ADX 20 ピンバス規格（英語 SSOT）**: [`ADX-BUS-SPEC-v5.0`](../docs/spec/ADX_PINOUT.md)
- **ADX ピン配置解説ガイド**: [日本語](../docs/ja/ADX_pinout.md) / [English](../docs/en/ADX_pinout.md)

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
