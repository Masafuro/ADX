<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 G0 サマリ ＆ プリフライト報告 (`0_concept/`)

- **作成日**: 2026-12-05 (JST) / 2026-12-04 (UTC)
- **ステータス**: **`ALL PREFLIGHT PASS — Ready for Human G0 Freeze`**（人間ディレクターによる `0_concept/approval.md` 凍結承認待ち）
- **適用規約**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [plan/development_plan.md](../plan/development_plan.md)

---

## 1. 上流コンセプト・仕様・ソフト縦貫通ベースライン

| 文書 | パス | 状態 |
| :--- | :--- | :---: |
| コンセプト構想書（v0.2） | [hardware/VERSO-2/concept.md](../../../../VERSO-2/concept.md) | 確定済（2 端子特化・USB 絶縁維持・Android ネイティブ・スマホ相当サイズ） |
| G0 技術仕様書（v0.2） | [hardware/VERSO-2/spec.md](../../../../VERSO-2/spec.md) | 承認済（G0 アンドン反映：`B0505S-1WR3`・`TPS7A2033`・`2×2.0kΩ 1W`＋`BAV199`・`SN74LVC1G3157`・`OPA365`×2） |
| Phase 1 ソフト／OTG 疎通レポート | [hardware/VERSO-2/report/phase1_sw_otg_bringup_report.md](../../../../VERSO-2/report/phase1_sw_otg_bringup_report.md) | **PASS**（Pico ⇔ OTG ⇔ Android：274 サンプル / 50 ms 厳密・欠損 0） |

---

## 2. G0-1 検証済み部品棚（`parts_db/`）構築結果

`CORE-U/tools/parts_db.py` により、**主要 IC から全受動部品（0603/0805/2512 抵抗・MLCC・水晶・LED・テストパッド）まで全 41 品目を JLCPCB リアルタイム在庫照合のうえ登録し、41/41 件の原本メーカー PDF（合計 74 MB）をローカルキャッシュ＆ `%PDF-` 検証完了**した。

* **SQLite SSOT**: [parts_db/parts.sqlite](../parts_db/parts.sqlite)（**41/41 品目登録済**、最小在庫 `1,642` 個＝全件潤沢）
* **レビュー用エクスポート**: [parts_db/review_export.yaml](../parts_db/review_export.yaml)
* **原本データシート PDF**: `parts_db/datasheets/`（**41/41 件 `%PDF-` 検証済、`invalid = 0`**）

### 新規採用 4 キー部品の原本 PDF 先行精査結果（G0-1 確認済）
1. **`B0505S-1WR3`（`C512048`, rlt, SIP-4, stk=4,444）**：
   * Pin 1=`-Vin`, Pin 2=`+Vin`, Pin 3=`0V`, Pin 4=`+Vo`（図・表の極性矛盾ゼロ）。
   * 最小負荷 `20 mA`（本機通常消費 `~62 mA` で適合）、出力コンデンサ推奨 **`<= 10 µF` セラミック（タンタル禁止）**、1000 VDC 絶縁。
2. **`BAV199,215`（`C40919`, Nexperia, SOT-23, stk=45,143）**：
   * Pin 1=`A1`, Pin 2=`K2`, Pin 3=`K1, A2`（直列中点）。
   * 逆リーク `3 pA` typ（`5 nA` max @ 75V）、連続順電流 `160 mA`、接合容量 `2 pF`、`±0.60V`（直列 2 段）動作域で完全非導通を確認。
3. **`SN74LVC1G3157DBVR`（`C10426`, TI, SOT-23-6, stk=13,882）**：
   * Pin 1=`B2` (`S=H` → `300 kΩ`), Pin 2=`GND`, Pin 3=`B1` (`S=L` → `1.00 kΩ`), Pin 4=`A` (`V_EX`), Pin 5=`VCC` (`+3.3V_ANA`), Pin 6=`S` (`OHM_RANGE_HI`)。
   * `I_off = ±50 nA` typ、`I_OK = ±50 mA`（`±60V` 故障時逆流 `<= 3.3 mA` で十分余裕）。
4. **`SMBJ70CA`（`C224026`, Littelfuse, DO-214AA, stk=2,010）**：
   * 双方向 `V_R = 70.0 V`, `V_BR = 77.8–86.0 V`, `V_C = 113.0 V @ 5.3 A`, `600 W`, `I_R <= 1 µA @ 70 V`, `IEC 61000-4-2 30 kV ESD`。

---

## 3. 環境プリフライト結果（G0-2）

| チェック項目 | 結果 | 詳細・備考 |
| :--- | :---: | :--- |
| **`parts.sqlite` ＆ 原本 PDF 41 件** | **PASS** | 41/41 登録・全 PDF 有効（74 MB, `invalid=0`）・最小在庫 `1,642` 個・`review_export.yaml` 出力済 |
| **EasyEDA Pro ブリッジ（`127.0.0.1:3030`）** | **PASS** | `check_bridge.sh` **4/4 PASS**、`doctor` **`connected: true` / `versionMatch: true` / `resultChannel: true`**（EasyEDA Pro `4.1.105.0339a6cd`） |
| **Reducer Pad ライブラリ（`RED`）認識** | **PASS** | 全 7 デバイス認識確認済（`ADX_RED_150_020`, `040_020`, `150_040`, `150_025`, `150_030`, `150_070`, `ADX_STAR_TIE_2P`） |
| **全 41 部品の EasyEDA シンボル／フットプリント実測** | **PASS** | **41/41 件 `easyeda_pad_probe` 完了・全件 `SCH ピン数 == PCB パッド数`（欠落 0 件・単一シンボル適合 100%）**。新規 11 部品は実機新規プローブ（[probe_new11.json](probe_new11.json)、11/11 3D モデル有・原本 PDF ピン番号 100% 一致）、流用 30 部品は同日 `EasyEDA Pro 4.1.105` 実測値を照合同期。 |

---

## 4. G0 凍結に向けた人間ディレクター確認事項

すべての G0 プリフライト項目（G0-1 部品棚＆原本 PDF 41/41 ＋ G0-2 EasyEDA Pro ブリッジ・`RED` 7 デバイス・41/41 実測プローブ）が **PASS** しました。ANDON 原則に従い、人間ディレクターによる G0 凍結承認（`0_concept/approval.md`）をもって **G1（`1_architecture/`：例外ゼロ 3M Parent 全 18 頁マニフェスト・v1.3 記名規約・NetPort 契約・初期 `NT*` マップ）** へ移行します。
