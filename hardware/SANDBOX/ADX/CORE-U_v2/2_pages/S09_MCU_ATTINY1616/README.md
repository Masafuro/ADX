<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S09_MCU_ATTINY1616 — ページ設計説明書

- **Page ID**: `S09`
- **状態**: **`Frozen`**（Rev 2 再凍結：2026-12-01 08:50 JST、承認者：`masafuro` / Class-A 改名：`USB_COM_EN → USB_COM_DET` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `U301` — Microchip `ATTINY1616-MNR`（LCSC: [`C507118`](https://jlcpcb.com/parts/componentSearch?searchTxt=C507118)、SCH 21p / PCB 21p、VQFN-20-EP `3×3mm`、16KB Flash / 2KB SRAM、`-40〜+105℃`）
- **付随 2 端子部品**: 5 点（`C301` `100nF` + `C302` `1µF` `3V3` デカップリング、`R301` `47kΩ` `PA0` UPDI 弱プルアップ、`R302` `100kΩ` `PB3` RX プルアップ、`R303` `100kΩ` `PB4` LED PWM プルダウン）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF 監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 4 件 / NOTE 5 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独境界 NetPort 由来の想定 `SHOWDANDLING` 15 件のみ） / [netlist_verify.json](netlist_verify.json)（20/20 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S09_MCU_ATTINY1616` は、ADX CORE-U v2 の頭脳となるメイン MCU `U301`（`ATTINY1616-MNR`）を中心に、**全 20 ピン＋サーマルパッド（EP）のピン割当、ローカル電源デカップリング、および安全バイアス抵抗（UPDI / UART RX / LED PWM）** を集約したページです。

- **全 20 ピン＋EP の機能配分**:
  - **電源（3 ピン）**: `Pin 4 (VDD)` = `3V3`（`C301 100nF` + `C302 1µF`、ボード `3V3` 累計容量 `6.1 µF ≪ TPS70933` 上限 `47 µF`）、`Pin 3 (GND)` + `Pin 21 (EP)` = `GND`。
  - **ADX-BUS v5.0 外部バス（11 ピン）**: `ADX_P01_AIN`〜`ADX_P11_SCK` を `PORTMUX` の整合するペリフェラルピンへ無衝突で割当（`USART0 Alt` = `PA1/PA2/PA4`、`TWI0 Def` = `PB0/PB1`、`SPI0 Alt` = `PC0–PC3`、`ADC0/DAC0` = `PA6`、`EXTCLK` = `PA3`）。
  - **内部監視・制御・USB インタフェース（7 ピン）**: `PA0` (`MCU_UPDI`)、`PB2/PB3` (`MCU_USB_TX/RX`)、`PB5` (`USB_COM_DET`)、`PB4` (`MCU_LED_PWM` = `TCA0 WO1 Alt` ハードウェア PWM)、`PA5` (`VBUS_VSENSE`)、`PA7` (`VBUS_ISENSE`)。
- **`3.3V / 10 MHz` 動作と耐熱マージン**:
  - `ATTINY1616-MNR`（`-MNR` = `-40〜+105℃`）は `VDD = 3.3V` で最大 **`10 MHz`**（`OSC20M / 2`）を全温度範囲で保証します。`3.3V / 10 MHz` 動作時の消費電力 `≈ 15 mW` による自己発熱はわずか `ΔT ≈ 1.2℃` であり、Mode 1 周囲 `+85℃` に対し **`18.8℃` の接合部温度マージン**（`TJ ≈ 86.2℃ < 105℃`）を持ちます。

| 運用モード | `U301` 動作状態 | 内部インタフェース挙動 | 消費・安全バイアス |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド・IDC 給電、`+85℃`） | `3.3V` / `10 MHz`（`BODLEVEL2` 有効）、`ADX-BUS` 制御 | `USB_COM_DET (PB5) = LOW`、`VBUS_ISENSE ≈ 0V`、`PA0 (47kΩ PU)` で EMI 誤遷移防止、`PB3 (100kΩ PU)` で無給電 `CH342K` からの浮遊防止 | `PB2` はスリープ時 `HIGH` または `INPUT_DISABLE`（`CH342K` 側 `60–90 µA` リーク防止）。全 6 部品 `+105℃〜+155℃` 定格。 |
| **Mode 2**（ベンチ給電・USB-POW のみ） | `3.3V` / `10 MHz`、`VBUS_ISENSE ≥ 70–100mA` で自動判定 | `USB_COM_DET (PB5) = LOW`、`PA5/PA7` で `VBUS_PROT` 電圧・供給電流を監視、`PB4` PWM で `LED_MCU` 駆動 | リセット / Hi-Z 中は `R303 (100kΩ PD)` により `LED_MCU (Q502)` を確実に OFF。 |
| **Mode 3**（PC デバッグ・USB-COM 接続） | `USB_COM_DET (PB5) = HIGH` で自動検出（`BOTHEDGES`/`LEVEL` 復帰） | `PA0 (MCU_UPDI)` で `≤ 115.2 kbps` SerialUPDI 書込み、`PB2/PB3` (`USART0 Def`) で `CH342K` UART1 通信（`SIGROW.OSC20ERR3V` 補正適用） | `PA0` シンク電流最大 `166 µA < 250 µA` 定格（`34%` マージン）。 |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_ADX_P01_AIN`〜`P_ADX_P11_SCK`（11 本） | `ADX_P01_AIN`〜`ADX_P11_SCK` | **`BI`** | `S10_BUS_IDC20P`（`CN301`, 予定） | ADX-BUS v5.0 信号線（`P06/P07` I2C プルアップおよび `P03_DE` プルダウンは CARD / バス側要件）。 |
| `P_MCU_UPDI` | `MCU_UPDI` | **`BI`** | `S02_USB_CH342K` (`BI`, Frozen) | SerialUPDI 単線双方向（`R301 = 47kΩ` PU）。`≤ 115.2 kbps` 上限・IDC バスから完全隔離。 |
| `P_MCU_USB_TX` | `MCU_USB_TX` | **`OUT`** | `S02_USB_CH342K` (`IN`, Frozen) | `PB2` (`USART0 TxD Def`) → `U402.6 (RXD1)`。Mode 1/2 スリープ時は `HIGH` / `INPUT_DISABLE`。 |
| `P_MCU_USB_RX` | `MCU_USB_RX` | **`IN`** | `S02_USB_CH342K` (`OUT`, Frozen) | `U402.5 (TXD1)` → `PB3` (`USART0 RxD Def`, `R302 = 100kΩ` PU)。FW で `OUTPUT` 禁止。 |
| `P_USB_COM_DET` | `USB_COM_DET` | **`IN`** | `S05_USB_COM_DET` (`OUT`, Frozen), `S12_LED_DRV_Q501` (`IN`, 予定) | Mode 3 検知（`U404.4` 直結、`IOFF` により無回り込み）。FW で `OUTPUT` 禁止・復帰は `BOTHEDGES`/`LEVEL`。 |
| `P_MCU_LED_PWM` | `MCU_LED_PWM` | **`OUT`** | `S14_LED_DRV_Q502` (`IN`, 予定) | `PB4` (`TCA0 WO1 Alt`、`PORTMUX.CTRLC.TCA01=1` 必須) → `Q502` ゲート（`R303 = 100kΩ` PD）。 |
| `P_VBUS_VSENSE` | `VBUS_VSENSE` | **`IN`** | `S08_SENSE_TP181A2` (`OUT`, Frozen) | `PA5` (`ADC0 AIN5`)、`0.500 V/V`（`0–6.60V FS`）。`REFSEL = VDD` 必須、`19.9V` サージ時クランプ `1.21mA << 15mA`。 |
| `P_VBUS_ISENSE` | `VBUS_ISENSE` | **`IN`** | `S08_SENSE_TP181A2` (`OUT`, Frozen) | `PA7` (`ADC0 AIN7`)、`1.00 V/A`（`0–3.18A`）。**容量追加厳禁（`TP181A2` `< 1 nF` 制約）**。 |
| *(Global Power/GND)* | `3V3`, `GND` | Global | `S07_LDO_TPS70933` (Frozen), 全ページ共通 | `U301.4 (VDD)` + `C301/C302`、`U301.3 (GND)` + `U301.21 (EP)`。 |

---

## 3. 親部品 `U301`（`ATTINY1616-MNR`）全 21 ピンの役割と接続根拠

根拠原本：[C507118_ATTINY1616-MNR.pdf](../../../CORE-U/parts_db/datasheets/C507118_ATTINY1616-MNR.pdf)（Microchip DS40001997C, Fig.4-2 p.16, Table 5-1 p.17, §15 `PORTMUX` pp.137–141）

| Pin 番号 | 原本ピン名 | 接続ネット | 接続先 | 役割・設計根拠 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `PA2` | `ADX_P05_RX` | `PORT:P_ADX_P05_RX` | ADX-BUS `P05`（`USART0 RxD Alt` / `ADC0 AIN2` / Full Async Int）。 |
| **2** | `EXTCLK/PA3` | `ADX_P02_CLK` | `PORT:P_ADX_P02_CLK` | ADX-BUS `P02`（`EXTCLK` / `TCB1 WO` / `ADC0 AIN3`）。 |
| **3** | `GND` | `GND` | `FLAG:F_GND_U301` | 基準グラウンド。`C301`/`C302` と最短ループ形成。 |
| **4** | `VDD` | `3V3` | `FLAG:F_3V3_U301`, `C301.1`, `C302.1` | `3.3V` 電源入力（`1.8–5.5V`）。`C301 (100nF)` 直近配置＋`C302 (1µF)` バルク。 |
| **5** | `PA4` | `ADX_P03_DE` | `PORT:P_ADX_P03_DE` | ADX-BUS `P03`（`USART0 XDIR Alt` / `TCD0 WOA` / `ADC0 AIN4`）。RS-485 DE 自動制御対応。 |
| **6** | `PA5` | `VBUS_VSENSE` | `PORT:P_VBUS_VSENSE` | 幹線電圧監視（`ADC0 AIN5`）。`VREFA` 兼用のため `REFSEL=VREFA` 選択禁止。 |
| **7** | `PA6` | `ADX_P01_AIN` | `PORT:P_ADX_P01_AIN` | ADX-BUS `P01`（`ADC0 AIN6` / `DAC0 OUT` / Full Async Int）。 |
| **8** | `PA7` | `VBUS_ISENSE` | `PORT:P_VBUS_ISENSE` | ハイサイド電流監視（`ADC0 AIN7`）。`S08 TP181A2` 直結（外付け容量追加禁止）。 |
| **9** | `PB5` | `USB_COM_DET` | `PORT:P_USB_COM_DET` | Mode 3 検知入力（`S05 U404.4` 直結）。スリープ復帰は `BOTHEDGES` / `LEVEL` のみ。 |
| **10** | `PB4` | `MCU_LED_PWM` | `PORT:P_MCU_LED_PWM`, `R303.1` | `LED_MCU` 調光出力（`TCA0 WO1 Alt`、`PORTMUX.CTRLC.TCA01=1`）。`R303 (100kΩ)` PD でリセット時消灯保証。 |
| **11** | `PB3/TOSC1` | `MCU_USB_RX` | `PORT:P_MCU_USB_RX`, `R302.2` | USB デバッグ受信（`USART0 RxD Def` ← `S02 U402.5 TXD1`）。`R302 (100kΩ)` PU で Mode 1/2 浮遊防止。 |
| **12** | `PB2/TOSC2` | `MCU_USB_TX` | `PORT:P_MCU_USB_TX` | USB デバッグ送信（`USART0 TxD Def` → `S02 U402.6 RXD1`）。 |
| **13** | `PB1` | `ADX_P07_SDA` | `PORT:P_ADX_P07_SDA` | ADX-BUS `P07`（`TWI0 SDA Def` / `ADC0 AIN10`）。デフォルト `TCA0 WO1` 共用のため `PORTMUX` 設定順序厳守。 |
| **14** | `PB0` | `ADX_P06_SCL` | `PORT:P_ADX_P06_SCL` | ADX-BUS `P06`（`TWI0 SCL Def` / `ADC0 AIN11`）。デフォルト `USART0 XDIR` 共用。 |
| **15** | `PC0` | `ADX_P11_SCK` | `PORT:P_ADX_P11_SCK` | ADX-BUS `P11`（`SPI0 SCK Alt` / `ADC1 AIN6`）。 |
| **16** | `PC1` | `ADX_P10_MISO` | `PORT:P_ADX_P10_MISO` | ADX-BUS `P10`（`SPI0 MISO Alt` / `ADC1 AIN7`）。 |
| **17** | `PC2` | `ADX_P09_MOSI` | `PORT:P_ADX_P09_MOSI` | ADX-BUS `P09`（`SPI0 MOSI Alt` / `ADC1 AIN8` / Full Async Int）。 |
| **18** | `PC3` | `ADX_P08_CS` | `PORT:P_ADX_P08_CS` | ADX-BUS `P08`（`SPI0 SS Alt` / `ADC1 AIN9`）。 |
| **19** | `PA0/RESET#/UPDI` | `MCU_UPDI` | `PORT:P_MCU_UPDI`, `R301.2` | SerialUPDI 専有（`RSTPINCFG=0x1`）。`R301 (47kΩ)` 弱 PU で `PA0` `0.25mA` シンク制限を遵守しつつ EMI 耐性確保。 |
| **20** | `PA1` | `ADX_P04_TX` | `PORT:P_ADX_P04_TX` | ADX-BUS `P04`（`USART0 TxD Alt` / `ADC0 AIN1`）。 |
| **21** | `EP` | `GND` | `FLAG:F_GND_U301_EP` | 露出サーマルパッド（`1.70mm` 公称）。`GND` プレーン直結で放熱・耐振動性向上。 |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`U301`** | 1 | `ATTINY1616-MNR` (Microchip Tech) | [`C507118`](https://jlcpcb.com/parts/componentSearch?searchTxt=C507118) | Extended | VQFN-20-EP (`3×3mm`), 16KB Flash, 2KB SRAM, `1.8–5.5V`, `10MHz @ 3.3V`, `-40〜+105℃` | 2,993 | \$0.7431 | [PDF](../../../CORE-U/parts_db/datasheets/C507118_ATTINY1616-MNR.pdf) |
| **`C301`** | 1 | `CC0603KRX7R9BB104` (YAGEO) | [`C14663`](https://jlcpcb.com/parts/componentSearch?searchTxt=C14663) | Basic | 0603, `100nF ±10%`, `50V DC`, `X7R`, `-55〜+125℃` | 43,495,130 | \$0.0048 | [PDF](../../../CORE-U/parts_db/datasheets/C14663_CC0603KRX7R9BB104.pdf) |
| **`C302`** | 1 | `CL21B105KBFNNNE` (Samsung) | [`C28323`](https://jlcpcb.com/parts/componentSearch?searchTxt=C28323) | Basic | 0805, `1µF ±10%`, `50V DC`, `X7R`, `-55〜+125℃` | 3,968,635 | \$0.0207 | [PDF](../../../CORE-U/parts_db/datasheets/C28323_CL21B105KBFNNNE.pdf) |
| **`R301`** | 1 | `0603WAF4702T5E` (UNI-ROYAL) | [`C25819`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25819) | Basic | 0603, `47kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 4,611,922 | \$0.0036 | [PDF](../../../CORE-U/parts_db/datasheets/C25819_0603WAF4702T5E.pdf) |
| **`R302`, `R303`** | 2 | `0603WAF1003T5E` (UNI-ROYAL) | [`C25803`](https://jlcpcb.com/parts/componentSearch?searchTxt=C25803) | Basic | 0603, `100kΩ ±1%`, `100mW`, `75V`, `-55〜+155℃` | 13,665,697 | \$0.0026 | [PDF](../../../CORE-U/parts_db/datasheets/C25803_0603WAF1003T5E.pdf) |

- **ページ合計部品点数**: 6 点（ユニーク 5 品番、100 台時パーツ単価計 **\$0.7774/台**）。

---

## 5. 独立監査所見 ＆ 他ページ／将来 PCB・FW への申し送り

独立 PDF 監査（[audit.md](audit.md)）にて **全 21 ピン配列・`PORTMUX`・`PA0` シンク電流・`PA5` サージ耐性・耐熱・フットプリント・BOM/Netlist/DRC すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下を検収確認・引継ぎ事項として記録します。

1. **[検収時の確認事項（監査 WARN-1）] `PB5 (USB_COM_DET)` 直列保護抵抗（`R304`）省略の扱い**:
   - `S05 U404`（`SN74LVC1G17`）の `IOFF` 仕様により無電源時の回り込み電流はゼロですが、`U404.4` は `±24 mA` 駆動のプッシュプル出力のため、FW バグで `PB5` を誤って `OUTPUT` に設定した場合の衝突保護はありません。
   - **現状（案 A）**: 承認済 `S02`/`S05` 簡素化方針どおり抵抗レスとし、`AI-Firmata` / FW 側で `PB5` 出力禁止を徹底する。
   - **代替（案 B）**: ハードウェア側でも衝突保護を担保したい場合は、**凍結済 `S05` には一切触れず、`S09` 凍結前に本ページ上（`P_USB_COM_DET` ↔ `U301.9` 間）へ `10kΩ` (`C25804`) または `1kΩ` を 1 点追加**することも可能です。
2. **[FW / ツールチェーン必須事項（監査 WARN-2 / WARN-3 / NOTE-1〜4）]**:
   - **ヒューズ＆クロック**: `FUSE.BODCFG = BODLEVEL2 (2.6V typ)` 有効化＋`CLK_CPU = 10 MHz` (`PDIV = DIV2`) 厳守（`20 MHz` および `BODLEVEL7` は厳禁）。
   - **SerialUPDI 上限**: `R301 = 47kΩ` 立上り時間マージンから書込みボーレートは **`≤ 115,200 bps`** を上限とすること。
   - **USB UART 精度**: `CH342K` の `±2%` RX 許容誤差を満たすため、`SIGROW.OSC20ERR3V` によるボーレート補正を適用すること。
   - **`PORTMUX`・`ADC0`・スリープ**: `PORTMUX.CTRLC |= PORTMUX_TCA01_bm` を `TCA0` 有効化前に設定、`ADC0` は `REFSEL = VDD` / `SAMPCAP = 1` / `INPUT_DISABLE` / `SAMPLEN ≥ 4`、`PB5` スリープ復帰は `BOTHEDGES`/`LEVEL`、Mode 1/2 スリープ時の `PB2` は `HIGH` または `INPUT_DISABLE`。
3. **[将来 PCB への引継ぎ]**:
   - `C301 (100nF)` を `U301.4 (VDD)` / `U301.3 (GND)` 最短配置し、VQFN-20-EP ランドパターンを Microchip Drawing `C04-23380 Rev A`（`0.40mm` ピッチ、`1.80×1.80mm` EP、`0.30mm` サーマルビア）に整合させること。
   - `MCU_UPDI`（`U301.19` ↔ `R301` ↔ `S02 D402/U402.9`）は最短・低容量・分岐スタブなしで配線し、IDC バスや高速信号から隔離すること。`PA7 (VBUS_ISENSE)` に外付け容量を追加しないこと。
4. **[Phase 3 仕様書同期（監査 WARN-4）]**:
   - `spec.md` v0.6 の旧記述（`SN74LV4066A` / `R304`）を `CORE-U_v2` 凍結構成へ同期すること。
