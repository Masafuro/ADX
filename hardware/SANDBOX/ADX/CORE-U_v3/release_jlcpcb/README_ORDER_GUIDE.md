<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3（Rev 1.3）JLCPCB 発注用パッケージ ＆ 発注手順書

- **承認状態**: **`Frozen / Release Ready`**（[7_silk/approval.md](../7_silk/approval.md) `masafuro` 承認済 `2026/12/02 20:54` ＋ Phase 8 UX 承認済）
- **銅箔ロック SHA-256**: `1c21f18bc605f3384975fd7e3414a36c94a94755b7bf601c729460858c5a334c`

---

## 1. そのまま JLCPCB にアップロードする発注用 3 点セット

| 順番 | ファイル | 用途 | 部品・仕様 | SHA-256（先頭 16 桁） |
| :-: | :--- | :--- | :--- | :---: |
| **①** | [1_ADX_CORE_U_v3_gerber.zip](1_ADX_CORE_U_v3_gerber.zip) | **Add Gerber file** | 2 層 `88.0 × 58.0 mm`、原点 `(0,0)`、16 ファイル完備、Phase 8 UX シルク反映済 | `72e9949570921e59` |
| **②** | [2_ADX_CORE_U_v3_bom.csv](2_ADX_CORE_U_v3_bom.csv) | **Add BOM File** | JLCPCB 公式 4 列（`Comment,Designator,Footprint,LCSC Part #`）、`30` 品番 / `60` 点、`NT*` 0 件 | `7bd6c4ba1ebcccaf` |
| **③** | [3_ADX_CORE_U_v3_cpl.csv](3_ADX_CORE_U_v3_cpl.csv) | **Add CPL File** | JLCPCB 公式 5 列（`Designator,Mid X,Mid Y,Layer,Rotation`）、`Layer=Top`、`60` 点、`NT*` 0 件 | `e80cda2cb0d251bc` |

- **プロジェクト最終アーカイブ（保管用・発注時アップロード不要）**:
  - [archive/Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final.epro](archive/Sandbox_ADX_CORE_U_v3_INTEGRATED_v1.3_final.epro)（`388,189 bytes`, SHA-256: `c876f645ca523f3d`）
- **整合性検証**: `sha256sum -c SHA256SUMS.txt` で全 4 ファイル `OK` 検証済（[SHA256SUMS.txt](SHA256SUMS.txt)）

---

## 2. JLCPCB 発注画面の設定値チェックリスト

### A. PCB 製造設定（Step 1）
| 項目 | 推奨設定値 | 補足 |
| :--- | :--- | :--- |
| **Base Material / Layers** | `FR-4` (`TG155`) / **`2 Layers`** | 自動認識：`88 × 58 mm` |
| **PCB Thickness / Copper** | **`1.6 mm`** / **`1 oz`** | 標準仕様 |
| **PCB Color / Silkscreen** | **`Green`** / **`White`** | クラシック緑 × 白シルク |
| **Surface Finish** | **`OSP`**（または `LeadFree HASL` / `ENIG`） | 設計基準は OSP（ENIG なら平らで QFN 実装性最良） |
| **Via Covering** | **`Tented`** | Bottom 149/149 100% テンティング設計 |
| **Mark on PCB / Order Number** | **`Specify a location`** | Bottom 下端中央の枠付き `JLCJLCJLCJLC` を自動認識 |
| **Confirm Production file** | `Yes`（初回試作推奨） | 製造前 CAM 確認可 |

**PCB Remark（備考欄コピペ用）**:
```text
14 small copper bridge fills (NT* Reducer Pads) on Top layer are intentional net-tie bridges under soldermask; please do not open or remove them. Order number location is marked by JLCJLCJLCJLC on Bottom silkscreen.
```

### B. PCBA 実装設定（Step 2：片面 Top SMT）
| 項目 | 設定・確認ポイント |
| :--- | :--- |
| **Assembly Side** | **`Top Side`**（片面実装） |
| **Tooling Holes** | `Added by JLCPCB`（デフォルト） |
| **`CN1001`（20P IDC ヘッダ, `C9039`）** | 純 THT 部品のため、PCBA 画面の部品リストで **チェックを外す（手はんだ後付け）** ことで Economic PCBA のまま THT 追加費用を回避可能（一括実装したい場合はチェック維持） |
| **`J0301` (`C36936538`) / `J0601` (`C52711237`)** | ハイブリッド USB-C コネクタ。PCBA 部品リストで実装対象に含まれていることと、3D プレビューで向きが基板下端方向（ケーブル挿入口が外向き）であることを確認 |
| **3D 実装プレビュー最終目視（必須）** | ・**`LED1101` / `LED1301`（`C5246356`）**: 部品の **Pin 3 面取り角が左下**（基板シルク三角マークと一致）であること！<br>・**IC / ダイオード**: `U0101`（TPS259470）・`U0201`（CH342K）・`U0401`・`U0501`・`U0701`・`U0801`・`U0901`（ATtiny1616）・`D0101`・`D0201`・`D0701`・`N_D0601` の 1 番ピン / カソード向きを目視確認 |
