<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S13_LED_MCU — ページ設計説明書

- **Page ID**: `S13`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `LED502` — HONGLITRONIC `HVRTB-3433EPX`（LCSC: [`C5246356`](https://jlcpcb.com/parts/componentSearch?searchTxt=C5246356)、SCH 6p / PCB 6p、PLCC-6 `3.4×3.3mm`、AEC-Q102 車載 LED、`-40〜+110℃`、`IF_max = 50 mA`）
- **付随 2 端子部品**: 2 点（`R505` `1kΩ ±1%` 赤制限抵抗、`R506` `2.2kΩ ±1%` 緑制限抵抗）＋ 意図的 NC 2 ピン（青ダイ Pin 2 `B+`・Pin 3 `B-` に EasyEDA ネイティブ緑 `×` 配置）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 3 件 / NOTE 5 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（**`strictPass = true`**：エラー 0・警告 0・浮きピン 0） / [netlist_verify.json](netlist_verify.json)（4/4 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S13_LED_MCU` は、Arduino UNO の `D13` ステータス灯の思想を継承し、`ATtiny1616` の **`PB4` (`TCA0 WO1 Alt` ハードウェア PWM)** 1 ピンのみで 5 段階のシステムセベリティ（`OFF` / `INFO` 呼吸点滅 / `WARNING` 間欠点滅 / `ERROR` 高速点滅 / `CRITICAL` 全灯）を表現するユーザー／AI 制御ステータス灯ページです。

- **アンバー（赤＋緑 並列混色）による視認分離 ＆ 部品共通化**:
  - `S11_LED_SYS` と同一の車載 `-40〜+110℃` パッケージ（`HVRTB-3433EPX`）を採用することで、8858 筐体ライトパイプの光学高さを完全統一しつつ Extended 品番増をゼロに抑えています。
  - 赤（`R505 = 1kΩ`, `3.23 mA @ 5V`）と緑（`R506 = 2.2kΩ`, `1.17 mA @ 5V`）を並列点灯させることで CIE 1931 **`(0.561, 0.411)` / `λ_dom = 591.3 nm`（SAE/ECE 標準アンバー）** を生成し、`LED_SYS` の 3 色（緑・シアン・赤）と一目で区別できる配色としています。
  - 使わない青ダイ（Pin 2 `B+`・Pin 3 `B-`）には EasyEDA ネイティブ N.C. フラグ `×` を明示配置し、`DRC strictPass = true`（警告 0 件）を達成しています。
- **サージ・耐熱マージン**:
  - 両制限抵抗とも `≥ 1kΩ`（`S07` 監査 `NOTE-04` の `≥ 470Ω` 基準を大幅クリア）のため、`19.9 V` サージ時でも赤 `18.4 mA` (`36.8%`)・緑 `8.1 mA` (`16.3%`) と `50 mA` 定格に対し十分な余裕を持ちます。

| 運用モード / PWM Duty | `I_R` (`R505 1kΩ`) | `I_G` (`R506 2.2kΩ`) | 合計 `LED_MCU_K` | 発光色・マージン |
| :--- | :-: | :-: | :-: | :--- |
| **`OFF`（Duty 0% / リセット・深睡眠）** | `0 mA` | `0 mA` | `0 mA` | 消灯（`S09 R303 100kΩ` PD によりリセット中も確実消灯） |
| **`INFO`〜`ERROR`（`1–2 kHz` PWM 調光）** | 平均 Duty 比例 | 平均 Duty 比例 | 平均 `0〜4.4 mA` | CPU 負荷ゼロの呼吸点滅／点滅（アンバー色調安定） |
| **`CRITICAL`（Duty 100% @ `5.0 V / 25℃`）** | `3.23 mA` | `1.17 mA` | **`4.40 mA`** | **純アンバー (`591.3 nm`)**、`R505/R506` 損失 `10.5 / 3.0 mW` |
| **Mode 1 高温（`5.0 V / +85℃` Duty 100%）** | `3.31 mA` | `1.21 mA` | `4.52 mA` | **ウォームイエロー／アンバー (`583.1 nm`)**、`+25℃` 動作温度余裕 |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_LED_MCU_K` | `LED_MCU_K` | **`OUT`** | `S14_LED_DRV_Q502` (`IN`, 予定 / `Q502` Drain) | 赤＋緑カソード合流出力（`4.40 mA @ 5V`、最悪 DC `5.68 mA`、`19.9V` サージ `26.5 mA`）。 |
| `F_VBUS_MCU_G`, `F_VBUS_MCU_R` | `VBUS_PROT` | Global | `S07`/`S08`/`S10`/`S11` (Frozen) | 保護済システム幹線 `4.5〜5.5V`。赤・緑アノード給電。 |

---

## 3. 親部品 `LED502`（`HVRTB-3433EPX`）全 6 ピンの役割と接続根拠

根拠原本：[C5246356_HVRTB-3433EPX.pdf](../../../CORE-U/parts_db/datasheets/C5246356_HVRTB-3433EPX.pdf)（HONGLITRONIC Rev.B1, p.3, p.11–14）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `T-` | `LED_MCU_K` | `LED502.4`, `PORT:P_LED_MCU_K` | True Green (`528 nm`) カソード。赤カソードと合流し `S14 Q502` で一括 PWM 駆動。 |
| **2** | `B+` | *(意図的 NC)* | ネイティブ緑 `×` | Blue アノード未使用（アンバー構成のため意図的未接続）。 |
| **3** | `B-` | *(意図的 NC)* | ネイティブ緑 `×` | Blue カソード未使用（**パッケージ物理面取りマーカ位置**、意図的未接続）。 |
| **4** | `R-` | `LED_MCU_K` | `LED502.1`, `PORT:P_LED_MCU_K` | Red (`625 nm`) カソード。独立アノード抵抗により電流偏り・DC 逆バイアスなし。 |
| **5** | `R+` | `LED_MCU_R_A` | `R505.2` (`1kΩ` ← `VBUS_PROT`) | Red アノード（`3.23 mA @ 5V`）。 |
| **6** | `T+` | `LED_MCU_G_A` | `R506.2` (`2.2kΩ` ← `VBUS_PROT`) | True Green アノード（`1.17 mA @ 5V`）。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。すべて既存ページと共通の品番（新規品番 0）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`LED502`** | 1 | `HVRTB-3433EPX` (HONGLITRONIC) | [`C5246356`](https://jlcpcb.com/parts/componentSearch?searchTxt=C5246356) | Extended | PLCC-6 `3.4×3.3×1.9mm`, AEC-Q102, R/G/B `IF=50mA`, `-40〜+110℃`, `Tj=125℃`, MSL-2 | 8,328 | \$0.2486 | [PDF](../../../CORE-U/parts_db/datasheets/C5246356_HVRTB-3433EPX.pdf) |
| **`R505`** | 1 | `0603WAF1001T5E` (UNI-ROYAL) | [`C21190`](https://jlcpcb.com/parts/componentSearch?searchTxt=C21190) | Basic | 0603, `1kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 35,991,507 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C21190_0603WAF1001T5E.pdf) |
| **`R506`** | 1 | `0603WAF2201T5E` (UNI-ROYAL) | [`C4190`](https://jlcpcb.com/parts/componentSearch?searchTxt=C4190) | Basic | 0603, `2.2kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 3,646,810 | \$0.0018 | [PDF](../../../CORE-U/parts_db/datasheets/C4190_0603WAF2201T5E.pdf) |

- **ページ合計部品点数**: 3 点（ユニーク 3 品番、100 台時パーツ単価計 **\$0.2519/台**）。

---

## 5. 独立監査所見 ＆ 次ページ `S14`・将来 PCB / PCBA / FW への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 6 ピン配列・並列カソード安全証明・CIE 1931 アンバー色度・サージ／耐熱マージン・BOM/Netlist/`DRC strictPass=true` すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下を引き継ぎます。

1. **[次ページ `S14_LED_DRV_Q502` ＆ FW への引継ぎ（監査 WARN-03）]**:
   - `Q502` (`AO3400A`) の `C_oss` ターンオフ尾による低 Duty 時の赤寄り色ずれを避けるため、`ATtiny1616 PB4 (TCA0)` の PWM 周波数は **`1–2 kHz`**（`≥ 20 kHz` 禁止）とすること。
   - `S14` では `PB4` からの PWM 切替時の容量性スパイク抑制（ADC ノイズ低減）としてゲート直列抵抗（例：`1kΩ` `C21190`）の追加を評価・実装する。
2. **[PCB / PCBA への引継ぎ（監査 NOTE-01 / NOTE-03 / NOTE-04）]**:
   - `LED502` は `S11 LED501` と 8858 ライトパイプ（すりガラス拡散）軸上に整列配置し、Pin 2/3 パッドは完全孤立維持。
   - `S11` 同様、**MSL-2・超音波洗浄禁止・リフロー `≤ 260℃`・JLCPCB CPL 極性確認（物理面取り = Pin 3 `B-`）** を徹底すること。
3. **[試作確認（監査 WARN-01 / WARN-03）]**:
   - ディフューザ越しに `+25℃ / +85℃` でのアンバー色調（黄緑寄りなら `R506` を `3.3k–3.9kΩ` へ交換で即調整可能）および `+85℃` 暗所での OFF 状態を確認すること。
