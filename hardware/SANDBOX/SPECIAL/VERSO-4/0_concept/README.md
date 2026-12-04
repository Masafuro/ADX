<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-4 G0 サマリ ＆ プリフライト報告 (`0_concept/`)

- **作成日**: 2026-12-04
- **ステータス**: `ALL PREFLIGHT PASS — Ready for Human G0 Freeze`（人間ディレクターによる `0_concept/approval.md` 凍結承認待ち）
- **適用規約**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.4）＋ [plan/development_plan.md](../plan/development_plan.md)

---

## 1. 上流コンセプト・仕様ベースライン（確定参照先）

| 文書 | パス | 状態 |
| :--- | :--- | :---: |
| コンセプト構想書（v0.3） | [hardware/VERSO-4/concept.md](../../../VERSO-4/concept.md) | 策定済（3 種開口部・全切替ソフト完結・Hardware-First） |
| G0 技術仕様書（v0.1） | [hardware/VERSO-4/spec.md](../../../VERSO-4/spec.md) | 策定済（`±4.0V_ANA`・内蔵 1.2V 基準・2 段 AFE・16-bit 制御） |
| 部品選定レポート（v0.1） | [hardware/VERSO-4/parts_selection.md](../../../hardware/VERSO-4/parts_selection.md) | 策定済（電力 `~226mA`・48 GPIO/3 PIO・概算 BOM） |
| データシート精査書（v0.1） | [hardware/VERSO-4/datasheet_verification.md](../../../hardware/VERSO-4/datasheet_verification.md) | 策定済（主要 6 デバイス規約照合・定数確定） |
| メカニカル構想書（v0.1） | [hardware/VERSO-4/mechanical_concept.md](../../../VERSO-4/mechanical_concept.md) | 策定済（`88×112×22mm`・`82×83mm` PCB・ジャックベイ分離） |

---

## 2. 検証済み部品棚（`parts_db/`）構築結果

`CORE-U/tools/parts_db.py` により、**主要 35 部品すべてを JLCPCB リアルタイム在庫照合のうえ登録し、35/35 件の原本メーカー PDF（合計 42 MB）をローカルキャッシュ完了**した。

* **SQLite SSOT**: [parts_db/parts.sqlite](../parts_db/parts.sqlite)（35 品目登録済）
* **レビュー用エクスポート**: [parts_db/review_export.yaml](../parts_db/review_export.yaml)
* **原本データシート PDF**: `parts_db/datasheets/`（35/35 件 `%PDF-` ヘッダ検証済）
* **注記**:
  * 汎用 2 端子受動部品（0603/0805 MLCC・一般抵抗・`15k/10k/3.9k/100Ω/49.9Ω/232k/226k` 精密抵抗・保護ダイオード）は、G1 回路定数表の確定に合わせて `parts_db` へ追記登録する。
  * EasyEDA シンボルピン・フットプリント幾何情報（`unmeasured_footprint_geometry` / `unmeasured_sch_pins`）は、EasyEDA Pro ブリッジ接続後に `import-easyeda` で自動実測する。

---

## 3. 環境プリフライト結果（G0-2）

| チェック項目 | 結果 | 詳細・備考 |
| :--- | :---: | :--- |
| **`parts.sqlite` ＆ 原本 PDF 35 件** | **PASS** | 35/35 登録・全 PDF 有効（42 MB, `invalid=0`）・`review_export.yaml` 出力済 |
| **EasyEDA Pro ブリッジ（`127.0.0.1:3030`）** | **PASS** | `check_bridge.sh` **4/4 PASS**、`doctor` **`connected: true` / `versionMatch: true` / `resultChannel: true`**（EasyEDA Pro `4.1.105`） |
| **Reducer Pad ライブラリ（`RED`）認識** | **PASS** | 全 7 デバイス認識確認済（`ADX_RED_150_020`, `040_020`, `150_040`, `150_025`, `150_030`, `150_070`, `ADX_STAR_TIE_2P`） |
| **主要 22 デバイスの EasyEDA ライブラリ解決** | **PASS** | **22/22 解決（`missing: []`）** — `RP2354B`, `MS9280`, `MS9708`, `ADS131M04`, `ADUM3160`, `F0505S-2WR3`, `LM27762`, `G6KU-2F-Y-TR DC5` ほか全件フットプリント確認済 |

---

## 4. G0 凍結に向けた人間ディレクター確認事項

すべての G0 プリフライト項目が **PASS** しました。ANDON 原則に従い、人間ディレクターによる G0 凍結承認（`0_concept/approval.md`）をもって **G1（`1_architecture/`：例外ゼロ 3M Parent 全頁マニフェスト・v1.3 記名規約・NetPort 契約・`NT*`/`K_NT*` マップ）** へ移行します。
