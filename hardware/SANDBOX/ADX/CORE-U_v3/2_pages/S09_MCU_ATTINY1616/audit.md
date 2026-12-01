<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立 PDF 監査レポート：`S09_MCU_ATTINY1616`（PBP v3.0 Gate 1 / Phase 2 — v1.1 改訂版再監査）

- **監査対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S09_MCU_ATTINY1616/`
- **監査版数 / 対象改訂**: **Rev 1.1 再監査**（`NT301` `ADX_RED_040_020` 追加 ＆ 旧 `WARN-01` `F_GND_R303` 視覚整形反映版）
- **対象 `sheet.json` 実測 SHA-256**: `b3801f66c4c7c21536b17551ab106aa277a253c6f7a8b42a5711930162778d43`（`project_ref.json` 記録ハッシュと 100% 一致・`[FRESH]`）
- **親部品（3M Parent）**: `U301` — Microchip **`ATTINY1616-MNR`**（LCSC: `C507118`、VQFN-20-EP 3.0×3.0 mm、21 ピン）＋ 2 端子受動部品 6 点（実部品計 7 点）＋ 2 端子論理 Reducer Pad **`NT301`**（`ADX_RED_040_020`, `add_into_bom = false`, BOM 非計上）
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（`pbp_rules.md` v3.0 R1/R3/R4・`pbp_audit_playbook.md` v3.0 §1/§2 準拠）
- **監査日**: 2026-12-01
- **直接読取・再計算した一次エビデンス**:
  - シート出力群: `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json`, `placed_pins/S09_MCU_ATTINY1616.json`, `project_ref.json`, `schematic.png`（画像直接目視 ＆ ピクセル実測）
  - 規格・契約・カタログ: `hardware/pbp/pbp_rules.md` (v3.0), `hardware/pbp/pbp_audit_playbook.md` (v3.0), `hardware/CORE-U/rev6/spec.md` (v0.7), `docs/spec/ADX_PINOUT.md` (`ADX-BUS-SPEC-v5.0`), `docs/spec/mcu_mapping/attiny1616.md`, `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`, `hardware/library/reducer_pad/spec/reducer_pad_spec.md`, `hardware/library/reducer_pad/spec/catalog.json`, `hardware/SANDBOX/ADX/CORE-U/parts_db/parts.sqlite`
  - 原本メーカー PDF（`hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/`）:
    - `C507118_ATTINY1616-MNR.pdf`（Microchip DS40001997C, 631p）
    - `C89347_TPS70933DBVR.pdf`（TI SBVS186G, 34p — 上流 `3V3` LDO 電流/熱/ドロップアウト境界照合）
    - `C14663_CC0603KRX7R9BB104.pdf`（YAGEO X7R V.26, 29p）
    - `C28323_CL21B105KBFNNNE.pdf`（Samsung MLCC, 84p）
    - `C25804_0603WAF1002T5E.pdf` / `C25803_0603WAF1003T5E.pdf` / `C25819_0603WAF4702T5E.pdf`（UNI-ROYAL 0603WAF V.3, 9p・3 ファイル SHA-256 `11cd644d...` 同一確認済）
    - 境界接続先一次 PDF: `C7394021_SN74LVC1G17DBVR_UMW.pdf`（UMW Jan.2025）、`C2826608_CH342K.pdf`（WCH CH342DS1）、`C124205_BAT54WS-7-F.pdf`（Diodes DS30098 Rev.14）、`C20917_AO3400A.pdf`（AOS Rev3）

---

## 0. Rev 1.0 → Rev 1.1 是正クローズ追跡表（Remediation Closure Table）

`pbp_audit_playbook.md` §1.1.3 に基づき、前版（`sheet.json` SHA-256: `e0238c57...`）からの変更点・旧所見クローズ状況およびリグレッション有無を全量追跡した。

| 追跡 ID | 区分 | 対象内容 | Rev 1.0 状態 | Rev 1.1 一次検証結果 | 状態 |
| :-: | :--- | :--- | :---: | :--- | :-: |
| **REM-01** | 旧 `WARN-01` 是正 | `schematic.png` にて `F_GND_R303` の `GND` ラベルと `MCU_USB_COM_DET` 水平ワイヤ（`y=245`）が重畳 | `WARN` | `R303.2 (325,295)` → `F_GND_R303 (325,280)` に引き上げ。実測 PNG にて `GND` 文字下端と水平ワイヤ間に **`+14 px` の明確な白余白** を確認（重畳完全解消）。 | **CLOSED** |
| **REM-02** | 仕様追加 (`NT301`) | `3V3`（`0.40 mm` 幹線）→ `3V3_MCU_VDD`（`0.20 mm` 支線）入口分離用 **`NT301` (`ADX_RED_040_020`)** 追加 | 未配置 (`NT*=0`) | `Pin 1 (W)=3V3`（`C302.1`/`C301.1` 直後）、`Pin 2 (T)=3V3_MCU_VDD`（`U301.4` 直結）、`add_into_bom=false`、`bom.csv` 混入 `0` 件、`catalog.json` 全属性 100% 一致を確認。 | **VERIFIED** |
| **NEW-01** | 新規軽微所見 (`WARN-02`) | `NT301` 追加に伴う新規ネットラベル `3V3_MCU_VDD` の表示位置 | — | `schematic.png` の `y=510` 水平ワイヤ上にて `3V3_MCU_VDD` 末尾文字 `D`（青 `x=26..141`）が `U301` ピン番号 `4`（赤 `x=133..150`）と **`8 px` 軽微接触**。判読・電気接続に支障なし（`WARN-02` 記録）。 | **OPEN (`WARN`)** |
| **REG-01** | リグレッション検証 | 既存 21 ピン結線・`AUD-05` (`R304`)・受動定数・3M Parent・BOM 7 点 | `PASS` | 全 22 ネット・全 8 コンポーネント（実 7 ＋ `NT301`）・単独 DRC Error 0 を全量再検証し、**退行（リグレッション）0 件**を確認。 | **NO REGRESSION** |

---

## 1. チェックリスト総合サマリ（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 一次データ検証要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `U301` (`ATTINY1616-MNR`, VQFN-20-EP, パッド幅 `0.201 mm`) 全 21 ピン（特に `Pin 4 VDD → 3V3_MCU_VDD`）を Microchip PDF p.16/Table 5-1・`ADX-BUS-SPEC-v5.0`・`netlist.json`・`placed_pins.json`・`schematic.png` で 1 ピンずつ照合し 100% 一致。3M Parent 適合（親 1 ＋ 2 端子 7 点）。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング ＆ LDO・`NT301` 物理整合** | **`PASS`** | `ATtiny1616` (`10 MHz @ 3.3V` + `BODLEVEL2`, 単ピン `7.5 mA`/グループ `100 mA`/全体 `200 mA @ ≤85℃, 100 mA @ 85–125℃`)、上流 `TPS70933DBVR`（連続 `150 mA`/`I_CL 200–500 mA`/`+85℃, 5.5V` 熱限界 `85.7 mA`/`4.5V` 非ドロップアウト上限 `~120 mA`）、および `NT301` ＋ `0.20 mm × 1 mm` 銅箔（`+85℃` 合計 `5.31 mΩ`、`200 mA` 時 `ΔV = 1.06 mV`、IPC-2221 許容 `0.74 A @ ΔT=10℃ >> 200 mA`）を独立再計算し全項目適合。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | `AUD-05` (`R304 10kΩ`: 最悪衝突 `0.343 mA`, `τ = 50 ns`, 回り込みゼロ)、`PA0` `47kΩ` PU（総シンク最悪 `164.9 µA <= 250 µA` HV パッド上限）、`PB3` `100kΩ` PU、`PB4` `100kΩ` PD ともに一次 PDF 定格適合。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `C301`/`C302`（50V X7R、DC バイアス残存 >90%、実厚と 3D 一致）、抵抗 4 点（±1%・±100ppm/℃・75V・100mW）、意図的 N.C. `0` 件。単独 `drc.json` Error `0` / Float `0` / `SHOWDANDLING` `15` 件はすべてシート外 1 ピン NetPort 15 本と 1:1 一致。 |
| **P2-05** | **Reducer Pad (`NT301`) 適合性** | **`PASS`** | `NT301` (`ADX_RED_040_020`): `Pin 1 (W) = 3V3`（`C302.1`/`C301.1` 直後）、`Pin 2 (T) = 3V3_MCU_VDD`（`U301.4` 直結）、`add_into_bom = false`、**`bom.csv` への `NT*` 混入 `0` 件**、`catalog.json`（`0.40->0.20mm`, `pitch 1.00 mm`）と全属性 100% 一致を実証。 |
| **P2-06** | **BOM・ネットリスト・視覚品質・鮮度** | **`WARN`** | `netlist_verify.json` `errors == 0`（22/22 ネット一致）、`bom.csv` 実部品 7 点一致、`placed_pins.json` / `project_ref.json` 鮮度一致、旧 `WARN-01`（`F_GND_R303`）は **`+14 px` 離隔で完全解消**。ただし新規ネットラベル `3V3_MCU_VDD` 末尾 `D` が `U301` ピン番号 `4` と **`8 px` 軽微接触（`WARN-02`）**（判読・電気接続に支障なし）。 |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | 物理配置順（`C302→C301→NT301→~1mm 0.20mm→U301.4`）、EP ビア座標制約（`\|x\|,\|y\| <= 0.42 mm` ＆ `>=0.30 mm` 標準ドリル ＆ Bottom テンティング）、`NT301` 橋接銅同期/CPL 除外、`TPS70933` `+85℃` 負荷上限（`<= 80 mA`）、MSL3、12V HV-UPDI 厳禁、`10 MHz / BODLEVEL2`、`PB5 BOTHEDGES/LEVEL` 等を網羅抽出。 |

---

## 2. 詳細監査結果（一次データ突合・独立再計算）

### P2-01：ピン配列 ＆ パッケージ照合 — **`PASS`**

`netlist.json` の `U301`（`gge1`, `C507118`, `ATTINY1616-MNR`）全 21 ピンを Microchip DS40001997C §4.2 (p.16)・Table 5-1 (p.17)、`ADX-BUS-SPEC-v5.0`、`docs/spec/mcu_mapping/attiny1616.md`、`spec.md` v0.7、`placed_pins.json`、および `schematic.png` と 1 ピンずつ直接照合した。

| QFN Pin | PDF ピン名 (Table 5-1) | `netlist.json` / `placed_pins.json` ピン名 | `netlist.json` 接続ネット | `ADX-BUS-SPEC-v5.0` / rev6 仕様割当 | PORTMUX / 機能整合 | 判定 |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| **1** | `PA2` | `PA2` | `ADX_P05_RX` | IDC Pin 8 (`P05`, `UART_RX`) | `USART0 RxD (Alt)` / `LUT0-IN2` / Full Async Int | **PASS** |
| **2** | `PA3` (`EXTCLK`) | `EXTCLK/PA3` | `ADX_P02_CLK` | IDC Pin 4 (`P02`, `EXTCLK`) | `EXTCLK` / `TCB1 WO (Def)` / `ADC0 AIN3` | **PASS** |
| **3** | `GND` | `GND` | `GND` | グラウンド | 基準電位 | **PASS** |
| **4** | `VDD` | `VDD` | **`3V3_MCU_VDD`** | `NT301.2 (T)` 経由 `3.3V` 給電 | `C302(1µF)`/`C301(100nF)` → `NT301` → `0.20 mm ~1 mm` 直結 | **PASS** |
| **5** | `PA4` | `PA4` | `ADX_P03_DE` | IDC Pin 6 (`P03`, `UART_DE`) | `USART0 XDIR (Alt)` / `TCD0 WOA` / `LUT0-OUT` | **PASS** |
| **6** | `PA5` | `PA5` | `VBUS_VSENSE` | 幹線電圧計測 (1/2 分圧) | `ADC0 AIN5` (`0〜6.60V`) | **PASS** |
| **7** | `PA6` | `PA6` | `ADX_P01_AIN` | IDC Pin 2 (`P01`, `AIN`) | `ADC0 AIN6` / `DAC0 OUT` / Full Async Int | **PASS** |
| **8** | `PA7` | `PA7` | `VBUS_ISENSE` | 供給電流計測 (`TP181A2-CR`) | `ADC0 AIN7` (`1.00 V/A`, `0〜3.30A`) | **PASS** |
| **9** | `PB5` | `PB5` | `MCU_USB_COM_DET` | Mode 3 検知（`R304 10kΩ` 経由 `USB_COM_DET`） | Active-HIGH 入力 / `BOTHEDGES`/`LEVEL` 復帰 | **PASS** |
| **10** | `PB4` | `PB4` | `MCU_LED_PWM` | `LED_MCU` 駆動（`R303 100kΩ` PD 付） | `TCA0 WO1 (Alt)` (`PORTMUX.CTRLC.TCA01=1`) | **PASS** |
| **11** | `PB3` (`TOSC1`) | `PB3/TOSC1` | `MCU_USB_RX` | `CH342K` Port 1 TX（`R302 100kΩ` PU 付） | `USART0 RxD (Def)` / SoftwareSerial RX | **PASS** |
| **12** | `PB2` (`TOSC2`) | `PB2/TOSC2` | `MCU_USB_TX` | `CH342K` Port 1 RX | `USART0 TxD (Def)` / SoftwareSerial TX | **PASS** |
| **13** | `PB1` | `PB1` | `ADX_P07_SDA` | IDC Pin 10 (`P07`, `I2C_SDA`) | `TWI0 SDA (Def)` / `ADC0 AIN10` | **PASS** |
| **14** | `PB0` | `PB0` | `ADX_P06_SCL` | IDC Pin 9 (`P06`, `I2C_SCL`) | `TWI0 SCL (Def)` / `ADC0 AIN11` | **PASS** |
| **15** | `PC0` | `PC0` | `ADX_P11_SCK` | IDC Pin 15 (`P11`, `SPI_SCK`) | `SPI0 SCK (Alt)` / `ADC1 AIN6` | **PASS** |
| **16** | `PC1` | `PC1` | `ADX_P10_MISO` | IDC Pin 14 (`P10`, `SPI_MISO`) | `SPI0 MISO (Alt)` / `ADC1 AIN7` | **PASS** |
| **17** | `PC2` | `PC2` | `ADX_P09_MOSI` | IDC Pin 13 (`P09`, `SPI_MOSI`) | `SPI0 MOSI (Alt)` / `ADC1 AIN8` | **PASS** |
| **18** | `PC3` | `PC3` | `ADX_P08_CS` | IDC Pin 12 (`P08`, `SPI_CS`) | `SPI0 SS (Alt)` / `ADC1 AIN9` | **PASS** |
| **19** | `PA0` (`RESET/UPDI`) | `PA0/RESET#/UPDI` | `MCU_UPDI` | オンボード専用 UPDI（`R301 47kΩ` PU、**IDC 非露出**） | `FUSE.SYSCFG0.RSTPINCFG=0x1` 固定・12V HV 厳禁 | **PASS** |
| **20** | `PA1` | `PA1` | `ADX_P04_TX` | IDC Pin 7 (`P04`, `UART_TX`) | `USART0 TxD (Alt)` / `LUT0-IN1` / `ADC0 AIN1` | **PASS** |
| **21** | `EP` (Exposed Pad) | `EP` | `GND` | サーマルパッド（GND 接続） | Package Drawing C04-21380/C04-23380 | **PASS** |

- **パッケージ ＆ 実測フットプリント寸法照合**:
  - Microchip PDF §39.2 (p.614): `ATTINY1616-MNR` = `16 KB Flash / 2 KB SRAM`, `M = VQFN-20 (REB/ZCL)`, `N = -40℃〜+105℃`, `R = Tape & Reel`。
  - Package Drawing `C04-21380` (p.620–621) / Recommended Land Pattern `C04-23380` (p.622): 本体 `3.00 × 3.00 mm BSC`、ピッチ `e = 0.40 mm BSC`、端子幅 `b = 0.15–0.25 mm`（推奨ランド幅 `X1 = 0.20 mm`）、EP `D2 = E2 = 1.60–1.80 mm`（公称 `1.70 mm`）。
  - `parts.sqlite` (`part_pins`) の EasyEDA フットプリント `QFN-20_L3.0-W3.0-P0.40-BL-EP1.7` 実測値: 外周 20 パッド **`0.201 × 0.665 mm`**（パッド間隙間 `0.199 mm`）、中央 EP **`1.651 × 1.651 mm`** — メーカー図面と完全適合。パッド幅 `0.201 mm` の実測値は、`3V3 (0.40 mm)` 幹線直結を排し `NT301 (0.40->0.20 mm)` を介する物理的必要性を直接裏付ける。
- **3M Parent 適合性（`pbp_rules.md` R4.2）**: 親部品 `U301`（`max(21, 21) = 21 >= 3`）1 インスタンスのみ。同居は 2 端子受動 6 点（`C301, C302, R301..R304`）と 2 端子論理 Reducer Pad `NT301` のみであり 100% 適合。

---

### P2-02：絶対最大定格 ＆ ディレーティング ＆ 最大引き込み電流・LDO・`NT301` 物理整合 — **`PASS`**

#### (1) `U301`（`ATTINY1616-MNR`）全定格・SOA・熱収支（Microchip DS40001997C §37, §41）
- **動作電圧・クロック・BOD 整合**:
  - `VDD`: 動作 `3.3 V ± 2%`（`3.234〜3.366 V`）に対し推奨 `1.8〜5.5 V`、絶対最大 `-0.5〜+6.0 V`。
  - **10 MHz SOA（Table 37-3 p.553 / Fig. 37-1 p.554）**: `T = [-40, +105]℃` で `VDD = [2.7, 5.5] V` にて **`0〜10 MHz`** 保証（線形補間上限は `3.234 V` で `12.97 MHz`）。
  - **`BODLEVEL2` 整合（Table 37-3 Note 2 / Table 37-12 p.559）**: `10 MHz` 稼働は **`BODLEVEL2`** を規定（`V_BOD = 2.4 V min / 2.6 V typ / 2.9 V max`, ヒステリシス `40 mV`）。`3V3` 下限 `3.234 V` に対し `+334 mV` 余裕があり、通常時誤リセットなしで電圧低下時のクロック逸脱を確実に遮断可能。
- **電流定格（Table 37-1 p.552 / Table 37-18 p.561–562）**:
  - 単ピン規定ドライブ（`VDD = 3.0 V`）: **`7.5 mA`**（`V_OL <= 0.6 V`, `V_OH >= 2.4 V`；絶対最大 `I_PIN = ±40 mA`）。
  - ポートグループ合算（Pin Group A / B）: 連続 **`<= 100 mA`**（sink/source 各）。
  - チップ全体 `I_VDD` / `I_GND` 絶対最大: **`<= 200 mA`（`T = -40〜+85℃`）**、**`<= 100 mA`（`T = +85〜+125℃`）**。
- **消費電流・自己発熱（Table 37-4 p.554, Table 37-9 p.558, Table 41-1 p.624）**:
  - Active `10 MHz`（`OSC20M / 2`）: `3.1 mA @ 3.0 V` → `3.3 V` 換算 `~3.4 mA` ＋ ペリフェラル（ADC `0.34 mA`, TWI/USART/SPI/TCA `<0.1 mA`）≈ `4.0 mA`（`P_D ≈ 13.2 mW`）。全バス I/O 負荷合算 `20 mA` 想定でも `66 mW`。
  - 20-pin VQFN `θ_JA = 79.7 °C/W`（Table 41-1）より、通常 `ΔT = 0.0132 × 79.7 = 1.05 °C`（`20 mA` 時 `5.26 °C`）。Mode 1 上限 `T_A = +85℃` で **`T_J ≈ 86.1℃`**（定格 `+105℃` に対し **`18.9℃` 余裕**）。

#### (2) 上流 `U102`（TI `TPS70933DBVR`, SBVS186G）との電流・熱・ドロップアウト境界整合（独立再計算）
原本 PDF（`C89347_TPS70933DBVR.pdf` p.1, p.5 §6.3–6.4, p.6 §6.5, p.15 §8.1.1）より直接算出：
- **連続定格 ＆ 電流制限**: 連続出力定格 **`150 mA`**（ピーク `200 mA` 対応, p.1）、過電流制限 **`I_CL = 200 mA min / 320 mA typ / 500 mA max`**（p.6 §6.5）。
- **出力電圧精度**: `V_OUT >= 3.3 V` で DC 精度 `±1%`（`-40〜+85℃`）、ライン変動 `≤ 10 mV`・ロード変動 `≤ 50 mV` → 総合 `±2%`（`3.234〜3.366 V`）枠内に収束。
- **`+85℃ / V_IN = 5.5 V` 熱限界（SOT-23-5 DBV: `R_θJA = 212.1 °C/W`, `T_J,max = +125℃`）**:
  $$P_{\max}(85^\circ\text{C}) = \frac{125 - 85}{212.1} = 188.59\text{ mW}$$
  $$I_{\max,\text{therm}}(5.5\text{ V} \to 3.30\text{ V}) = \frac{188.59\text{ mW}}{2.20\text{ V}} = \mathbf{85.72\text{ mA}}$$
  （`V_OUT = 3.234 V` 最悪時は `83.23 mA`、`V_IN = 5.0 V` 公称時は `110.94 mA`）。ゆえに **`+85℃` 連続動作時は `3V3` 総負荷を `<= 80 mA` に制限する下流ガイドラインが必須**（通常本体 `3V3` 負荷は `U301 ~4 mA + U201 ~0.15 mA + U404 ~0.01 mA + U402 VIO ~0.002 mA ≈ 4.2 mA` であり 19 倍の余裕）。
- **`V_IN = 4.50 V` 非ドロップアウト上限（p.6 §6.5: `V_DO,max = 650 mV @ 50 mA`, `1400 mV @ 150 mA`）**:
  - 線形傾き `(1400 - 650) / (150 - 50) = 7.5 mV/mA`。`V_IN = 4.50 V` でのヘッドルーム `1200 mV`（`V_OUT = 3.30 V`）より：
    $$I_{\max,\text{nondrop}}(4.5\text{ V}) = 50 + \frac{1200 - 650}{7.5} = \mathbf{123.3\text{ mA}}$$
    （`V_OUT = 3.333 V (+1%)` 時 **`118.9 mA`**、`3.366 V (+2%)` 時 `114.5 mA` → 実務上限 **`~120 mA`**）。なお万一 `150 mA` ピークでドロップアウトしても `4.50 - 1.40 = 3.10 V > 2.90 V (BODLEVEL2 max) > 2.70 V (10 MHz SOA)` のため MCU は動作維持する。
- **出力容量安定性（§8.1.1 p.15）**: 安定範囲 `1.5 µF`（実効最小）〜 `47 µF`（最大）、ESR `0〜0.2 Ω`。本頁の `C302 (1 µF) + C301 (100 nF) = 1.1 µF` は全頁合算（`~10 µF` 級）でも `47 µF` 上限に対し十分余裕。

#### (3) `NT301` (`ADX_RED_040_020`) ＋ 下流 `3V3_MCU_VDD`（`0.20 mm × ~1 mm`）独立物理再計算
1 oz 外層銅箔（`t = 34.8 µm`、`ρ_20 = 1.724×10⁻⁸ Ω·m`、`α = 0.00393 /K`）において：
- シート抵抗: `R_sq(20℃) = 0.495 mΩ/□`、**`R_sq(85℃) = 0.622 mΩ/□`**、`R_sq(105℃) = 0.661 mΩ/□`。
- **`0.20 mm × 1.0 mm` 支線トラック（`5.0 □`）**: `R(25℃) = 2.53 mΩ`、**`R(85℃) = 3.11 mΩ`**、`R(105℃) = 3.30 mΩ`。
- **`NT301` 本体（Pad 1 中心〜Pad 2 中心 `1.00 mm`：`0.20/0.40 + (0.625/0.20)·ln(2) + 0.175/0.20 = 3.54 □`）**: `R(25℃) = 1.79 mΩ`、**`R(85℃) = 2.20 mΩ`**。
- **合算抵抗（`NT301 + 1.0 mm 0.20 mm`）**: **`5.31 mΩ @ +85℃`**（`5.64 mΩ @ +105℃`）。

| 負荷条件 (`I_VDD`) | `0.20 mm × 1 mm` 電圧降下 (`85℃`) | `NT301 + 1 mm` 合算電圧降下 (`85℃`) | 導体損失 (`85℃`) | 備考 |
| :--- | :-: | :-: | :-: | :--- |
| 通常 MCU 稼働 (`4 mA`) | `0.012 mV` | `0.021 mV` | `0.0001 mW` | 誤差ゼロ同然 |
| I/O 高負荷想定 (`20 mA`) | `0.062 mV` | `0.106 mV` | `0.0021 mW` | `3.3 V` 比 `0.003%` |
| `TPS70933` `+85℃` ガイドライン (`80 mA`) | `0.249 mV` | `0.425 mV` | `0.0340 mW` | `3.3 V` 比 `0.013%` |
| `TPS70933` 連続定格 (`150 mA`) | `0.466 mV` | `0.797 mV` | `0.1195 mW` | `3.3 V` 比 `0.024%` |
| `ATtiny1616` 絶対最大 / LDO ピーク (`200 mA`) | `0.622 mV` | **`1.062 mV`** | `0.2125 mW` | `3.3 V` 比 **`0.032%`（無視可）** |

- **許容電流（1 oz 外層 `0.20 mm`, 断面積 `10.79 mil²`）**:
  - IPC-2221 外部導体式 $I = 0.048 \cdot \Delta T^{0.44} \cdot A^{0.725}$ より **`0.741 A @ ΔT=10℃`**（`1.006 A @ ΔT=20℃`）。IPC-2152（底面 GND ベタ放熱あり）ではさらに大きく、保守的に見積もっても **`~0.6–0.74 A >> 200 mA`**（絶対最大 `200 mA` 比 `> 3.5 倍`、`80 mA` 比 `> 9 倍`の電流余裕）。
- **`C301`/`C302` バイパスループ妥当性**:
  - `C302` (1 µF) → `C301` (100 nF) は太い `3V3 (0.40 mm)` 幹線上に配置し、直後の `NT301`（全長 `1.375 mm`、パッド中心間 `1.00 mm`）＋ 最短 `~1.0 mm` の `0.20 mm` 支線で `U301.4` へ直結する構造。`C301` パッドから `U301.4` パッドまでの電源経路は約 `2.4 mm`、総ループインダクタンス概算 `L_loop ≈ 3.0–4.0 nH`（0603 ESL `~0.6 nH` 含む）となり、自己共振周波数 `f_res ≈ 8.5 MHz`、`10 MHz` におけるリアクタンス `X_L ≈ 0.22 Ω` と十分低い。`10 MHz` 8-bit AVR（`t_RISE ≈ 2.5 ns`）のデカップリング要件を完全に満たす（**物理配置順 `C302 → C301 → NT301 → ~1 mm → U301.4` の厳守が前提**）。

#### (4) 受動部品ディレーティング（全 6 点）
- **抵抗 4 点（`R301 47kΩ`, `R302/R303 100kΩ`, `R304 10kΩ` — UNI-ROYAL `0603WAF` PDF p.4–6）**:
  - 定格: `100 mW @ 70℃`、`-55〜+155℃`、最高使用電圧 `75 V`、`±1%`、`±100 ppm/℃`。
  - 高温ディレーティング（70→155℃ 直線低下）: `+85℃` で **`82.35 mW`**、`+105℃` で **`58.82 mW`**。
  - 最悪損失（`3.366 V`、抵抗 `-1.8%`）：`R304` 連続衝突時 **`1.154 mW`**（`+105℃` 定格比 **`2.0%`、51 倍余裕**）、`R301` `0.245 mW`、`R302`/`R303` `0.115 mW`。耐圧余裕 `> 22 倍`。
- **MLCC 2 点（`C301 100nF 50V X7R 0603`, `C302 1µF 50V X7R 0805`）**:
  - 印加 `3.366 V / 50 V = 6.7%`（14.9 倍耐圧余裕）、温度定格 `-55〜+125℃`（`+85℃` 比 `+40℃` 余裕）。

---

### P2-03：多モード ＆ 過渡・逆流解析 — **`PASS`**

1. **`AUD-05`（`R304 10kΩ`, `USB_COM_DET → MCU_USB_COM_DET → U301.9 PB5`）**:
   - **衝突保護**: FW が誤って `PB5` を `OUTPUT` 駆動し `U404.4 (SN74LVC1G17, ±24 mA)` と逆極性衝突しても、電流は公称 **`0.330 mA`**・最悪（`3.366 V`, `9.82 kΩ`）**`0.343 mA`** に物理制限される（`PB5` 規定 `7.5 mA` の `4.6%`、`U404` 定格 `24 mA` の `1.4%`）。`U404` 出力降下も `<= 10.3 mV` で `Q501` ゲート電圧（`V_GS(th) max = 1.45 V`）への影響ゼロ。
   - **過渡応答 ＆ 深睡眠復帰**: `PB5` 端子容量 `3 pF`（Table 37-18）＋寄生 `~2 pF` ≈ `5 pF` に対し **`τ = 50.0 ns`**（`t_r ≈ 110 ns`）。Power-Down 復帰は `OSC20M T_start ≈ 8.6 µs` までレベル保持が必要（DS40001997C Table 16-4 p.147）であり 78 倍高速かつ DC 信号のため 100% 適合（**`BOTHEDGES`/`LEVEL` 限定**）。
   - **非通電回り込みゼロ**: `3V3 = 0 V` で `USB-COM` 先挿し時、`U404` は `I_OFF <= 10 µA` 保証（Hi-Z）、`S12 R508 (100 kΩ)` が GND 固定、`R304 (10 kΩ)` 直列により保護ダイオード注入・ゴースト給電ゼロ。
2. **`PA0`（`R301 47kΩ PU` → `MCU_UPDI`）**:
   - **HV パッド `0.25 mA` シンク上限適合（Table 37-18 p.562: `VDD = 3.0 V, I_OL = 0.25 mA, V_OL2 <= 0.6 V`）**:
     - `R301` 最悪（`3.366 V / 46.15 kΩ`）= `72.93 µA`
     - `CH342K` `RXD0` 内部プルアップ電流 `I_PUP`（`C2826608_CH342K.pdf` p.6: `VIO = 3.3 V` で `15 µA min / 60 µA typ / 90 µA max`）= `90.0 µA`
     - `D402 (BAT54WS)` 逆漏れ `I_RM`（`C124205_BAT54WS-7-F.pdf` p.2: `<= 2.0 µA`）= `2.0 µA`
     - **合計最悪シンク電流 = `164.9 µA`（公称 `~130 µA`）`<= 250 µA`（余裕 `+85 µA`、PASS）**。
   - **ロジックレベル余裕**: `PA0` LOW 時 `V_OL2 <= 0.6 V < CH342K V_IL,max = 0.9 V`（p.5）。`CH342K TXD0` LOW 時 `BAT54WS V_FM <= 0.26 V (@ 0.165 mA)` + `CH342K V_OL < 0.05 V` → `V_PA0 <= 0.31 V << V_IL2 = 0.97 V`（および `< V_RST_VIL = 0.65 V`）。
   - **非通電時逆流ゼロ**: `CH342K` デュアル電源仕様（PDF p.3–4）より `VDD5 = 0 V` 時は `VIO` 待機 `~2 µA`・逆流ゼロ。
3. **`PB3`（`R302 100kΩ PU` → `MCU_USB_RX`）**: 最悪電流 `34.3 µA`（公称 `33.0 µA`）。Mode 1/2 で `CH342K` 非通電時の UART RX 浮遊・誤 BREAK 割込を確実に防止。
4. **`PB4`（`R303 100kΩ PD` → `MCU_LED_PWM`）**: 最悪電流 `34.3 µA`。リセット/Hi-Z 時の `PB4` リーク（`< 0.05 µA`）＋ `Q502 (AO3400A)` ゲートリーク（`<= 100 nA`）によるゲート浮上は `<= 15 mV << V_GS(th) min = 0.65 V`（`C20917_AO3400A.pdf` p.2）であり `LED_MCU` 確実消灯。

---

### P2-04：受動部品・意図的 N.C. 妥当性 — **`PASS`**

- **MLCC 2 点**:
  - `C301`: `CC0603KRX7R9BB104` (`C14663`, `100 nF ±10% 50V X7R 0603`, 実厚 `0.8 ± 0.1 mm` ＝ 3D モデル `0.8 mm` 一致、`3.3 V` DC バイアス残存 >90%、`-55〜+125℃`）。
  - `C302`: `CL21B105KBFNNNE` (`C28323`, `1 µF ±10% 50V X7R 0805`, 実厚 `1.25 ± 0.1 mm` ≈ 3D モデル `1.3 mm`、`3.3 V` DC バイアス残存 >90%、`-55〜+125℃`）。
- **抵抗 4 点**: `R301 (47kΩ, C25819)`, `R302`/`R303 (100kΩ, C25803)`, `R304 (10kΩ, C25804)` — 全点 `UNI-ROYAL 0603WAF`（±1%, ±100 ppm/℃, 75 V, 100 mW, `-55〜+155℃`, JLCPCB Basic Part）。
- **意図的 N.C.**: **`0` ピン**（`sheet.json` `intentional_nc: []`、`U301` 全 21 ピン完全使用）。
- **単独 SCH DRC（`drc.json`）**:
  - **Error: `0` 件** / **Floating Pin: `0` 件** / Warning (`SHOWDANDLING`): **`15` 件**。
  - `SHOWDANDLING` 15 件の完全内訳は、本ページ単独で 1 ピンのみ接続されるシート外 NetPort 15 本（`ADX_P01_AIN`〜`ADX_P11_SCK` [11 本], `VBUS_VSENSE`, `VBUS_ISENSE`, `MCU_USB_TX`, `USB_COM_DET`）と 1:1 完全一致しており異常なし（Phase 3 全頁統合時に `0` 件へ解消予定）。※`MCU_UPDI`, `MCU_USB_RX`, `MCU_LED_PWM` は本頁内にプルアップ/ダウン抵抗があるため 2 ピン以上となり `SHOWDANDLING` 対象外。

---

### P2-05：Reducer Pad `NT301`（`ADX_RED_040_020`）適合性 — **`PASS`**

`sheet.json`・`netlist.json`・`placed_pins.json`・`bom.csv`・`schematic.png`・`catalog.json`・`architecture_contract.md` を直接突合し、全要件の完全適合を実証した。

| 検証項目 | `catalog.json` / 契約基準 | `S09` 実データ（`netlist.json` / `sheet.json` / `bom.csv`） | 判定 |
| :--- | :--- | :--- | :-: |
| デバイス / フットプリント名 | `ADX_RED_040_020` / `ADX_FP_RED_040_020` | `ADX_RED_040_020` / `ADX_FP_RED_040_020` | **PASS** |
| 表示値 / 種別属性 | `0.40->0.20mm`, `ReducerPad`, `reducer` | `0.40->0.20mm`, `ReducerPad`, `reducer` | **PASS** |
| ジオメトリ属性 | `wide=0.40`, `thin=0.20`, `pitch=1.00 mm` | `ADX_Wide_mm=0.40`, `ADX_Thin_mm=0.20`, `ADX_Pitch_mm=1.00` | **PASS** |
| **Pin 1 (W: Wide 側) 接続** | `3V3`（`C302.1`/`C301.1` 直後） | `Pin 1 (W) → 3V3`（ワイヤ順 `F_3V3_MCU → C302.1 → C301.1 → NT301.1`） | **PASS** |
| **Pin 2 (T: Thin 側) 接続** | `3V3_MCU_VDD`（`U301.4 VDD` 直結） | `Pin 2 (T) → 3V3_MCU_VDD`（接続先 `U301.4` のみ） | **PASS** |
| **BOM 除外属性** | `add_into_bom = false` / `Add into BOM = no` | `sheet.json`: `false`, `placed_pins.json`: `false`, `netlist.json`: `"no"` | **PASS** |
| PCB 変換属性 | `Convert to PCB = yes` | `netlist.json`: `"yes"` | **PASS** |
| **`bom.csv` への `NT*` 混入** | **`0` 件（厳守）** | **`0` 件**（全 6 行・計 7 点中に `NT301` 一切なし） | **PASS** |

---

### P2-06：BOM・ネットリスト・視覚品質・鮮度 — **`WARN`**（`WARN-02` 1 件のみ・電気欠陥 0）

- **ネットリスト突合（`netlist_verify.json` × 独立再集計）**: `ok: true`, **`errors: []`**, **`22 / 22` ネット 100% 一致**（`sheet.json` × `netlist.json` × `netlist_verify.json` 間でピンズレ `0` 件）。
- **BOM 整合（`bom.csv`）**: 6 ユニーク LCSC 品番 / 実部品合計 **7 点**（`C301`, `C302`, `R301`, `R302`, `R303`, `R304`, `U301`）が `sheet.json` と 100% 一致。`NT301` 非混入確認済。
- **鮮度 ＆ ジオメトリ検査**:
  - `sheet.json` SHA-256 = `b3801f66c4c7c21536b17551ab106aa277a253c6f7a8b42a5711930162778d43`（`project_ref.json` と完全一致、`[FRESH]`）。
  - `placed_pins.json` と `placed_pins/S09_MCU_ATTINY1616.json` はバイト単位で完全一致。タイムスタンプ整合（`sheet.json` `11:45:05Z` → `schematic.png` `11:47:29Z` → `bom/drc/netlist/verify/placed_pins` `11:47:38Z`）。
  - 非直交（斜め）ワイヤ `0` 本、ワイヤ最小 `Y = 245 >= 225`（注記最小 `Y = 225`）。
- **`schematic.png` 直接目視 ＆ ピクセル実測所見**:
  - **旧 `WARN-01`（`F_GND_R303` × `MCU_USB_COM_DET`）完全解消**: `R303.2` 下の `GND` シンボルと底部水平ワイヤ（`y=245`）の間に **`+14 px` の明瞭な余白**を確認。
  - **`NT301` 描画品質**: 紫台形シンボル（左太→右細）が明瞭に表示され、`U301.3 (GND)` が上方に迂回して `3V3_MCU_VDD` と非交差で美しく整列。
  - **`WARN-02`（新規・軽微視覚所見）**: `U301.4 (VDD)` へ入る `y=510` 水平ワイヤ上の青文字ネットラベル **`3V3_MCU_VDD`** 末尾の `D`（青 `x=26..141`）が、`U301` 赤文字ピン番号 **`4`**（赤 `x=133..150`）の左縁と **`8 px` 重畳（接触）** している。ただし `3V3_MCU_VDD`・`4` ともに判読可能であり、電気接続も `netlist.json` で 100% 実証済みのため機能・製造影響はゼロ（`WARN` 留め）。
  - **`NOTE`（テンプレート仕様）**: EasyEDA A4 タイトルブロック右下 `Page` 欄で `S09_MCU_ATTINY1616` の末尾 `6` が自動折返しされている（CAD 標準枠仕様、実害なし）。

---

### P2-07：下流地雷の明示抽出 — **`PASS`**

原本メーカー PDF・`parts.sqlite`・`reducer_pad_spec.md`・`pbp_rules.md` v3.0 より抽出した Phase 3〜5・PCBA・FW への必須申し送り事項（全 9 件）：

1. **【PCB Phase 4/5 必須】電源物理配置順の厳守**: `3V3`（`0.40 mm` 幹線）→ **`C302 (1µF)` → `C301 (100nF)` → `NT301 (ADX_RED_040_020)` → 最短 `~1 mm` (`0.20 mm` 幅, `3V3_MCU_VDD`) → `U301.4 (VDD)`** の直列物理順を厳守し、高周波バイパスループ（`C301.2` ↔ `U301.3/EP`）を最小化すること。
2. **【PCB Phase 4/5 必須】`U301` EP サーマルビア座標 ＆ Bottom テンティング**:
   - EasyEDA EP パッド実寸 `1.651 × 1.651 mm`（半幅 `0.8255 mm`）に対し、PBP v3.0 R5.1 準拠の **JLCPCB 標準無料ビア（ドリル `>= 0.30 mm` / パッド `0.60 mm`）** を使用すること（`parts.sqlite` 旧メモの `0.20–0.25 mm` マイクロドリル記載は禁止）。
   - ビア中心座標は **`|x|, |y| <= 0.42 mm`** に厳格限定すること（2×2 配置時：外縁 `0.72 mm < 0.8255 mm`、パッド内余裕 `0.105 mm`、ビア間クリアランス `0.24 mm`）。
   - Microchip Drawing `C04-23380` Note 2 に従い、リフロー時はんだ吸い込み防止のため **Bottom 100% テンティング（または樹脂埋め）** を徹底すること。
3. **【PCB Phase 5A/5B 必須】`NT301` 橋接銅同期 ＆ 製造データ除外**:
   - Stage 5A 完了時に **`sync_reducer_pads.mjs`** を実行し、`NT301` Pad 1–2 間の台形橋接銅（`isBridgingCopper: true`, `networkList: ["3V3", "3V3_MCU_VDD"]`）を生成すること。
   - Stage 5B で **`verify_reducer_pads.py`** 全 7 項目 PASS（マスク/ペースト開口 `0`、BOM/クリーン CPL 除外）を確認し、JLCPCB 発注備考に「`NT*` は意図的銅箔短絡（Net-Tie）」を明記すること。
4. **【システム熱設計】上流 `TPS70933DBVR` (`U102`) `+85℃` 連続負荷ガイドライン**:
   - `T_A = +85℃, V_IN = 5.5 V` における `U102` 熱限界は **`85.7 mA`**（`R_θJA = 212.1 °C/W`）、`V_IN = 4.5 V` 非ドロップアウト上限は **`~120 mA`**。よって `+85℃` 連続運用時の `3V3` 合計負荷（MCU＋I/O ソース）は **`<= 80 mA` 連続**に抑え、`U102` Pin 2 (`GND`) および `IN`/`OUT` は広銅箔で放熱強化すること。
5. **【PCBA 実装】`ATTINY1616-MNR`（QFN-20）MSL 3 管理**:
   - 吸湿感受性レベル **MSL 3**（フロアライフ 168 時間 @ `≤30℃ / 60% RH`）。開封後の管理および必要時のベーキングを PCBA 工場へ指示すること。
6. **【FW / 運用 厳禁】12V HV-UPDI 印加厳禁**:
   - `MCU_UPDI (PA0)` は `U402 (CH342K)` `RXD0`（絶対最大 `VIO + 0.5 V = 3.8 V`）へ直結されているため、**12V HV-UPDI は絶対禁止**。`FUSE.SYSCFG0.RSTPINCFG = 0x1`（UPDI 専用）に固定し、DS40001997C p.553 `VRSTMAX = 13V` ラッチアップ警告も順守すること。
7. **【FW クロック / BOD】`10 MHz` ＋ `BODLEVEL2` 固定 ＆ `OSC20M ±5%` 温度ドリフト**:
   - `3.3 V` SOA 適合のため **`CLK_CPU = 10 MHz`（`OSC20M / 2`）＋ `BODLEVEL2`（`2.6 V typ / 2.9 V max`）** をヒューズ固定すること。
   - 内蔵 `OSC20M` は全温度範囲（`-40〜+105℃`）で最大 **`±5.0%`** ドリフトする（Table 37-14 p.560）。広温度 UART 通信は `LINAUTO` 自動ボーレートまたは低温/高温マージン評価を推奨。
8. **【FW スリープ】`PB5 (USB_COM_DET)` Power-Down 復帰制約**:
   - `PB5` は Full-Async ピンではないため、Power-Down からの復帰割込は必ず **`BOTHEDGES`** または **`LEVEL`** を設定すること（`RISING`/`FALLING` は復帰不可, Table 16-4 p.147）。
9. **【FW / バス規格】`ADC1` アクセス ＆ `P03` Card 側 PD ＆ 軽微視覚注記**:
   - `P08〜P11`（`PC0〜PC3`）のアナログ読取は `ADC1` レジスタ直アクセスが必要（`megaTinyCore` 標準 `analogRead()` は `ADC0` のみ）。RS-485 拡張 CARD 側には `P03 (PA4/DE)` へ `10〜100 kΩ` プルダウンが必須。なお今後 Class-A 修正機会があれば `WARN-02`（`3V3_MCU_VDD` ラベル左寄せ）を併せて調整可能。

---

## 3. 総合判定 ＆ 独立監査サインオフ宣言

| 項目 | 判定・実績 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **項目別カウント（`P2-01`〜`P2-07`）** | **`FAIL: 0` / `WARN: 1`（`P2-06`: `WARN-02` 軽微ラベル接触のみ） / `PASS: 6`** |
| **ゲート通過可否（Gate 1 Status）** | **`CLEARED`**（`pbp_audit_playbook.md` §1.2 規定：`FAIL = 0` によりゲート通過可。人間マネージャーが `WARN-02` を認知のうえ `approval.md` 作成・凍結可） |
| **監査対象 `sheet.json` SHA-256** | `b3801f66c4c7c21536b17551ab106aa277a253c6f7a8b42a5711930162778d43` |

### 独立監査サインオフ宣言（Explicit Sign-Off Statement）
独立 Read-Only ハードウェア監査 AI として、`S09_MCU_ATTINY1616`（v1.1 改訂版：`sheet.json` SHA-256 `b3801f66c4c7c21536b17551ab106aa277a253c6f7a8b42a5711930162778d43`）の全一次出力ファイル・実レンダリング画像・および原本メーカー PDF 9 文書を設計要約に一切依存せず直接突合・独立再計算した。その結果、電気定格・ピン配列・上流 `TPS70933DBVR` 境界整合・`NT301 (ADX_RED_040_020)` 物理/BOM 除外適合・`AUD-05 (R304)` 保護・旧 `WARN-01 (F_GND_R303)` 解消のすべてにおいて重大欠陥 **`FAIL = 0`** であることを実証した。残存所見は機能・製造影響ゼロの軽微表示接触（`WARN-02`: `3V3_MCU_VDD` 末尾と `U301` ピン `4` の `8 px` 接触）1 件のみであり、本ページは PBP v3.0 Gate 1 を **`CLEARED`（`PASS WITH NOTES`）** と判定しサインオフする。

- **署名**: Independent Read-Only Hardware Audit AI（PBP v3.0 Gate 1）
- **日時**: 2026-12-01
