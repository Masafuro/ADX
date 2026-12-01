<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S11_LED_SYS — ページ設計説明書

- **Page ID**: `S11`
- **状態**: **`Frozen`**（Rev 2 再凍結：2026-12-01 08:50 JST、承認者：`masafuro` / Class-A 改名：`USB_VBUS → USB_POW_VBUS` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `LED501` — HONGLITRONIC `HVRTB-3433EPX`（LCSC: [`C5246356`](https://jlcpcb.com/parts/componentSearch?searchTxt=C5246356)、SCH 6p / PCB 6p、PLCC-6 `3.4×3.3mm`、AEC-Q102 車載 3 色 RGB LED、`-40〜+110℃`、`IF_max = 50 mA`）
- **付随 2 端子部品**: 5 点（`R501` `0805 0Ω` 省電力ジャンパ `JP_PWR_LED`、`R502` `2.2kΩ` 緑制限、`R503` `1kΩ` 青制限、`R504` `5.1kΩ` 赤制限、`R507` `10kΩ` 赤ゴースト点灯防止ブリード）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 3 件 / NOTE 6 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独シート単ピンネット由来の想定 `SHOWDANDLING` 3 件のみ） / [netlist_verify.json](netlist_verify.json)（9/9 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S11_LED_SYS` は、**MCU ピンを一切消費せず（0 ピン）ハードウェア直結のみ** で基板の電源正常・PC デバッグ接続（Mode 3）・eFuse 保護遮断（OVLO / 過電流 / 過熱）を 1 個の車載グレード RGB LED（`LED501`）で直感表示するシステム監視灯ページです。

- **緑（Power / `VBUS_PROT` 監視）**: `R501`（着脱式 `0805 0Ω` `JP_PWR_LED`）＋ `R502`（`2.2kΩ`）経由で `VBUS_PROT` から常時点灯（`5.0 V` 時 `1.11 mA`・`~110 mcd`、`19.9 V` サージ時 `7.9 mA << 50 mA`）。Mode 1 で超低消費電力ディープスリープ（`~180 µA` 級）を狙う場合は `R501` を DNP / 取り外すだけで `~1.1 mA` をゼロ化できます。
- **シアン（Mode 3 USB-COM デバッグ表示 = 緑＋青）**: `R503`（`1kΩ`）経由で `VBUS_PROT` から青ダイを駆動し、下流 `S12_LED_DRV_Q501`（`Q501`）で Mode 3 時のみ ON します（`5.0 V` 時 `2.29 mA`・`~52 mcd` → 緑と混色し鮮明なシアン、`19.9 V` サージ時 `17.1 mA << 50 mA`）。
- **赤（eFuse 保護遮断警告 = 上流 `USB_POW_VBUS` 給電）**:
  - 意図的に **eFuse 上流の `USB_POW_VBUS`** から給電しているため、12 V 誤挿し（OVLO 遮断）や下流短絡（過電流遮断）で `VBUS_PROT` が `0 V` に落ちても **赤警告灯だけは点灯し続けます**。
  - 凍結済 `S01` 監査 Note 1 に従い `R504 = 5.1kΩ` を採用し、12 V 誤挿し連続時の `U101 AUXOFF` シンク電流を **`2.00 mA` typ / `2.08 mA` max（`≤ 2–3 mA` 要件適合）**・`R504` 損失を **`21.8 mW`**（`85℃` 定格比 `26.5%`）に抑制しました。
  - `S01` 監査 Note 2 に従い赤 LED 並列のブリード抵抗 `R507 = 10kΩ` を配置し、正常動作時（`5.5 V / +85℃`）における `D102` (5.1V ツェナー) 漏れ電流による **赤ゴースト点灯を完全ゼロ化**しています。

| 運用モード | `LED_SYS` 発光色 | 緑 (`T`) | 青 (`B`) | 赤 (`R`) | 消費電流 (`5.0 V` 時) |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Mode 1**（フィールド・IDC 給電、`+85℃`） | **緑**（`JP_PWR_LED` 抜去時は消灯） | ON (`1.11 mA`) | OFF | OFF (`USB_POW_VBUS=0V`) | `1.11 mA`（`R501` DNP で `0 mA`） |
| **Mode 2**（ベンチ・USB-POW 正常給電） | **緑** | ON (`1.11 mA`) | OFF | OFF（`R507` によりゴースト 0） | `1.11 mA`（＋微小ツェナー漏れ） |
| **Mode 3**（PC デバッグ・USB-COM 接続） | **シアン（緑＋青）** | ON (`1.11 mA`) | ON (`2.29 mA`) | OFF | `3.40 mA` |
| **保護遮断時**（12 V 誤挿し OVLO / 過電流 OC / TSD） | **赤**（緑は `VBUS_PROT=0V` で自動消灯） | OFF | OFF | **ON** (`0.46 mA @ 5V` / `1.82 mA @ 12V`) | `0.64 mA @ 5V` / `2.00 mA @ 12V` |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_USB_POW_VBUS` | `USB_POW_VBUS` | **`IN`** | `S06_USB_POW_6P` (`OUT`, Frozen), `S01_EFUSE_TPS259470` (`IN`, Frozen) | eFuse 上流電源。OVLO / OC 遮断時も赤警告灯へ給電維持（`12 V` 連続・`19.9 V` サージ耐性確認済）。 |
| `P_EFUSE_FLT_N` | `EFUSE_FLT_N` | **`IN`** | `S01_EFUSE_TPS259470` (`OUT`, Frozen) | `U101.3 (AUXOFF)` + `U101.4 (FLT#)` + `D102 (5.1V Zener)` へ接続。`12 V` 時総シンク `≤ 2.08 mA`。 |
| `P_LED_SYS_B_K` | `LED_SYS_B_K` | **`OUT`** | `S12_LED_DRV_Q501` (`IN`, 予定 / `Q501` Drain) | 青 LED カソード出力。Mode 3 時のみ `Q501` でローサイド駆動（`2.29 mA @ 5V`）。 |
| `F_VBUS_SYS_G`, `F_VBUS_SYS_B` | `VBUS_PROT` | Global | `S07`/`S08`/`S10` (Frozen), `S13` | 保護済システム幹線 `4.5〜5.5V`。緑・青アノード給電。 |
| `F_GND_SYS_G` | `GND` | Global | 全ページ共通 | 緑 LED カソード帰路。 |

---

## 3. 親部品 `LED501`（`HVRTB-3433EPX`）全 6 ピンの役割と接続根拠

根拠原本：[C5246356_HVRTB-3433EPX.pdf](../../../CORE-U/parts_db/datasheets/C5246356_HVRTB-3433EPX.pdf)（HONGLITRONIC Rev.B1, p.3, p.11–14）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `T-` | `GND` | `FLAG:F_GND_SYS_G` | True Green (`528 nm`) カソード。`GND` 直結で電源正常時常時点灯。 |
| **2** | `B+` | `LED_SYS_B_A` | `R503.2` (`1kΩ` ← `VBUS_PROT`) | Blue (`460 nm`) アノード。`1kΩ` で `2.29 mA @ 5V`、緑と合わせてシアン発色。 |
| **3** | `B-` | `LED_SYS_B_K` | `PORT:P_LED_SYS_B_K` → `S12 Q501.3` | Blue カソード（**パッケージ物理面取りマーカ位置**）。Mode 3 時のみローサイド ON。 |
| **4** | `R-` | `EFUSE_FLT_N` | `R507.2`, `PORT:P_EFUSE_FLT_N` | Red (`625 nm`) カソード。`S01 U101 FLT#/AUXOFF` によるアクティブ LOW 点灯。 |
| **5** | `R+` | `LED_SYS_R_A` | `R504.2` (`5.1kΩ` ← `USB_POW_VBUS`), `R507.1` | Red アノード。上流 `USB_POW_VBUS` 給電＋`R507 (10kΩ)` 並列ブリード。 |
| **6** | `T+` | `LED_SYS_G_A` | `R502.2` (`2.2kΩ` ← `R501 0Ω` ← `VBUS_PROT`) | True Green アノード。`R501 (JP_PWR_LED)` で省電力遮断可能。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`LED501`** | 1 | `HVRTB-3433EPX` (HONGLITRONIC) | [`C5246356`](https://jlcpcb.com/parts/componentSearch?searchTxt=C5246356) | Extended | PLCC-6 `3.4×3.3×1.9mm`, AEC-Q102, R/G/B `IF=50mA`, `-40〜+110℃`, `Tj=125℃`, MSL-2 | 8,328 | \$0.2486 | [PDF](../../../CORE-U/parts_db/datasheets/C5246356_HVRTB-3433EPX.pdf) |
| **`R501`** | 1 | `0805W8F0000T5E` (UNI-ROYAL) | [`C17477`](https://jlcpcb.com/parts/componentSearch?searchTxt=C17477) | Basic | 0805, `0Ω` (`<50mΩ`, `2A`), `150V`, `-55〜+155℃`（`JP_PWR_LED`） | 3,447,445 | \$0.0031 | [PDF](../../../CORE-U/parts_db/datasheets/C17477_0805W8F0000T5E.pdf) |
| **`R502`** | 1 | `0603WAF2201T5E` (UNI-ROYAL) | [`C4190`](https://jlcpcb.com/parts/componentSearch?searchTxt=C4190) | Basic | 0603, `2.2kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 3,646,810 | \$0.0018 | [PDF](../../../CORE-U/parts_db/datasheets/C4190_0603WAF2201T5E.pdf) |
| **`R503`** | 1 | `0603WAF1001T5E` (UNI-ROYAL) | [`C21190`](https://jlcpcb.com/parts/componentSearch?searchTxt=C21190) | Basic | 0603, `1kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 35,991,507 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C21190_0603WAF1001T5E.pdf) |
| **`R504`** | 1 | `0603WAF5101T5E` (UNI-ROYAL) | [`C23186`](https://jlcpcb.com/parts/componentSearch?searchTxt=C23186) | Basic | 0603, `5.1kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 17,190,286 | \$0.0015 | [PDF](../../../CORE-U/parts_db/datasheets/C23186_0603WAF5101T5E.pdf) |
| **`R507`** | 1 | `0603WAF1002T5E` (UNI-ROYAL) | [`C25804`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25804) | Basic | 0603, `10kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 38,783,428 | \$0.0017 | [PDF](../../../CORE-U/parts_db/datasheets/C25804_0603WAF1002T5E.pdf) |

- **ページ合計部品点数**: 6 点（ユニーク 6 品番、100 台時パーツ単価計 **\$0.2582/台**）。

---

## 5. 独立監査所見 ＆ 将来 PCB・PCBA 製造・試作への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 6 ピン配列・極性・逆バイアスゼロ・3 系統定格・`12V` OVLO 保護・ゴースト防止・BOM/Netlist/DRC すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下を引き継ぎます。

1. **[最優先・PCBA 極性（監査 WARN-03）] パッケージ面取り位置 = Pin 3 (`B-`) の確認**:
   - `HVRTB-3433EPX` の物理面取りマーカは Pin 1 (`T-`) ではなく **Pin 3 (`B-`, 左下)** にあります。JLCPCB CPL 実装プレビューで `180°` 誤実装がないことを必須確認し、PCB シルクに Pin 3 面取りマーカを印字すること。
2. **[PCBA 製造制約（監査 NOTE-05）]**:
   - **超音波洗浄禁止**（シリコーン樹脂封止保護、PDF p.13）、**MSL-2 乾燥管理**、鉛フリーリフロー最大 **`260℃` (`10s max`)**（p.14）を製造指示書に明記すること。
   - `R501` (`JP_PWR_LED`) は基板端の着脱しやすい位置に配置し **`JP_PWR_LED`** シルクを印字すること。
3. **[試作ベンチ確認（監査 WARN-01 / WARN-02 / NOTE-02）]**:
   - `USB_POW_VBUS = 5.5 V` (`-20/+25/+85℃`) で `V(EFUSE_FLT_N)` 実測および赤ゴースト点灯ゼロ確認、`4.5–5.0 V` 過電流遮断時の赤 LED (`~0.36–0.46 mA`) のライトパイプ越し視認性確認、および Mode 3 シアン色調確認を実施すること。
