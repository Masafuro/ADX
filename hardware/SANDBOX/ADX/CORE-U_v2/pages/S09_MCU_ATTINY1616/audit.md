<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立データシート監査レポート — `S09_MCU_ATTINY1616`

- **対象ページ**: `S09_MCU_ATTINY1616`（Main MCU / ADX CORE-U v2）
- **Parent IC**: `U301` — Microchip `ATTINY1616-MNR` (`C507118`, VQFN-20-EP `3×3mm`, 8-bit AVR, 16KB Flash / 2KB SRAM, `-40〜+105℃`)
- **監査手法**: 別コンテキスト `research` サブエージェント（`f5723365-42e6-4656-b74d-db67285cc03c`）による一次資料のみの独立・敵対的監査
- **監査実施日**: 2026-11-30
- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0件` / `WARN: 4件` / `NOTE: 5件`）

> **判定根拠**: `U301` 全 21 ピン（`1..20` + `EP`）配列、`PORTMUX` 周辺機能割当（`PB4 = TCA0 WO1 Alt` ハードウェア PWM 含む）、`PA0`（UPDI）シンク電流（`166 µA max < 250 µA` 定格、`34%` マージン）、`PA5` サージクランプ電流（`1.21–1.87 mA << ±15 mA` 絶対最大定格）、`3.3V / 10 MHz` 動作定格、デカップリング容量（ボード累計 `6.1 µF ≪ 47 µF`）、VQFN-20-EP フットプリント、`-40〜+105℃` 温度マージン、ならびに BOM / Netlist / DRC / 隣接凍結ページ契約のすべてに **`FAIL` ゼロ**。`WARN` 4 件はファームウェア設計・仕様書同期・任意の保護抵抗判断に関わる注意事項であり、回路図としての電気的成立性は確認済み。

---

## 1. Pin-by-Pin Verification (`U301` — `ATTINY1616-MNR`, VQFN-20-EP)

出典: Microchip **ATtiny1616/3216 Datasheet (DS40001997C)** §4.2 Fig.4-2 (p.16), Table 5-1 (p.17), §15 `PORTMUX` (pp.137–141) vs `netlist.json` / `netlist_verify.json` / `placed_pins.json` / `sheet.json` / `spec.md` §5.3 / Frozen `S02`・`S05`・`S07`・`S08`

| Pin | Datasheet VQFN-20 Name (p.16–17) | Net (`netlist.json`) | NetPort 方向 (`S09` ↔ 隣接) | 主要機能・`PORTMUX` | 判定・補足 |
| :-: | :--- | :--- | :---: | :--- | :--- |
| **1** | `PA2` | `ADX_P05_RX` | `BI` | `USART0 RxD (Alt)` (`CTRLB.USART0=1`), `LUT0-IN2`, `ADC0 AIN2`, Full Async Int | **PASS**（`spec.md` P05 一致） |
| **2** | `EXTCLK/PA3` | `ADX_P02_CLK` | `BI` | `EXTCLK`, `TCB1 WO`, `ADC0 AIN3`, `USART0 XCK (Alt)` | **PASS**（`spec.md` P02 一致） |
| **3** | `GND` | `GND` | Flag | 基準 GND | **PASS** |
| **4** | `VDD` | `3V3` | Flag (`S07`) | `3.3V` 電源（`1.8–5.5V` 動作）、`C301 100nF` + `C302 1µF` | **PASS** |
| **5** | `PA4` | `ADX_P03_DE` | `BI` | `USART0 XDIR (Alt)` (`CTRLB.USART0=1`), `TCD0 WOA`, `LUT0-OUT`, `ADC0 AIN4` | **PASS**（`spec.md` P03 一致；RS-485 CARD 側 10k–100k PD 要） |
| **6** | `PA5` | `VBUS_VSENSE` | `IN` ← `OUT` (`S08`) | `ADC0 AIN5`（`VREFA` 兼用：`REFSEL=VREFA` 選択禁止） | **PASS**（`Rth=5kΩ`, `100nF`, サージ時 `1.21mA << 15mA`） |
| **7** | `PA6` | `ADX_P01_AIN` | `BI` | `ADC0 AIN6`, `DAC0 OUT`, Full Async Int | **PASS**（`spec.md` P01 一致） |
| **8** | `PA7` | `VBUS_ISENSE` | `IN` ← `OUT` (`S08`) | `ADC0 AIN7`（`TP181A2-CR` 直結、外付け容量なし `<1nF` 制約遵守） | **PASS**（`Cpin+SAMPCAP ≈ 11pF ≪ 1nF`） |
| **9** | `PB5` | `USB_COM_EN` | `IN` ← `OUT` (`S05`) | Mode 3 接続検知（スリープ復帰は `BOTHEDGES`/`LEVEL` 限定：`NOTE-4`） | **WARN-1**（`±24mA` `U404` 直結・直列保護抵抗なし） |
| **10** | `PB4` | `MCU_LED_PWM` | `OUT` → `S14` | `TCA0 WO1 (Alt)` (`CTRLC.TCA01=1`), `R303 100kΩ` PD to `GND` | **PASS**（`PB4` ハードウェア PWM 確認済：`NOTE-1`） |
| **11** | `PB3/TOSC1` | `MCU_USB_RX` | `IN` ← `OUT` (`S02`) | `USART0 RxD (Def)` (`CTRLB.USART0=0`), `R302 100kΩ` PU to `3V3` | **PASS**（極性確認：`S02 U402.5 TXD1` → `PB3`） |
| **12** | `PB2/TOSC2` | `MCU_USB_TX` | `OUT` → `IN` (`S02`) | `USART0 TxD (Def)` (`CTRLB.USART0=0`), Full Async Int | **PASS**（極性確認：`PB2` → `S02 U402.6 RXD1`） |
| **13** | `PB1` | `ADX_P07_SDA` | `BI` | `TWI0 SDA (Def)` (`CTRLB.TWI0=0`), `ADC0 AIN10` | **PASS**（`TCA0 WO1 Def` 共用：`NOTE-1`） |
| **14** | `PB0` | `ADX_P06_SCL` | `BI` | `TWI0 SCL (Def)` (`CTRLB.TWI0=0`), `ADC0 AIN11` | **PASS**（`USART0 XDIR Def` 共用：`NOTE-1`） |
| **15** | `PC0` | `ADX_P11_SCK` | `BI` | `SPI0 SCK (Alt)` (`CTRLB.SPI0=1`), `TCB0 WO (Alt)`, `TCD0 WOC`, `ADC1 AIN6` | **PASS**（`spec.md` P11 一致） |
| **16** | `PC1` | `ADX_P10_MISO` | `BI` | `SPI0 MISO (Alt)` (`CTRLB.SPI0=1`), `TCD0 WOD`, `ADC1 AIN7` | **PASS**（`spec.md` P10 一致） |
| **17** | `PC2` | `ADX_P09_MOSI` | `BI` | `SPI0 MOSI (Alt)` (`CTRLB.SPI0=1`), `EVOUT2`, `ADC1 AIN8`, Full Async Int | **PASS**（`spec.md` P09 一致） |
| **18** | `PC3` | `ADX_P08_CS` | `BI` | `SPI0 SS (Alt)` (`CTRLB.SPI0=1`), `TCA0 WO3 (Alt)`, `ADC1 AIN9` | **PASS**（`spec.md` P08 一致） |
| **19** | `PA0/RESET#/UPDI` | `MCU_UPDI` | `BI` ↔ `BI` (`S02`) | SerialUPDI (`RSTPINCFG=0x1`), `R301 47kΩ` PU to `3V3`（IDC 隔離） | **PASS / WARN-2**（`I_sink ≤ 166µA < 250µA`；`≤115.2kbps` 上限） |
| **20** | `PA1` | `ADX_P04_TX` | `BI` | `USART0 TxD (Alt)` (`CTRLB.USART0=1`), `LUT0-IN1`, `ADC0 AIN1` | **PASS**（`spec.md` P04 一致） |
| **21** | `EP` | `GND` | Flag | 露出サーマルパッド（公称 `1.70mm`, DS p.621–622） | **PASS**（`GND` 接続で放熱・機械強度最適） |

---

## 2. 部品定格・温度・フットプリント検証

| Ref | LCSC | MPN | Footprint | データシート定格・温度範囲 | Mode 1 (`+85℃`) マージン & 判定 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `U301` | `C507118` | `ATTINY1616-MNR` | `QFN-20_L3.0-W3.0-P0.40-BL-EP1.7` | `1.8–5.5V`, `10 MHz @ ≥2.7V`, **`-40℃〜+105℃`** (DS §39.1 p.614), `θJA=79.7℃/W` (Table 41-1 p.624), VQFN-20 `3.00×3.00mm`, `e=0.40mm`, `D2/E2=1.60–1.80mm` (p.621) | **PASS**（`PD≈15mW @ 3.3V/10MHz` → `ΔT≈1.2℃`, `TJ≈86.2℃`, `18.8℃` マージン；Drawing `C04-21380 Rev A` 一致） |
| `C301` | `C14663` | `CC0603KRX7R9BB104` | `C0603` | YAGEO `100nF ±10% 50V X7R`, **`-55℃〜+125℃`** (PDF Table 12 p.14) | **PASS**（`40℃` 温度マージン、耐圧 `15×`） |
| `C302` | `C28323` | `CL21B105KBFNNNE` | `C0805` | Samsung `1µF ±10% 50V X7R` (`B=X7R`, `B=50V`, `F=1.25mm`), **`-55℃〜+125℃`** (PDF pp.4–5, 27) | **PASS**（`40℃` 温度マージン；`3V3` 累計 `6.1µF` は `TPS70933` `1.5–47µF` 範囲内） |
| `R301` | `C25819` | `0603WAF4702T5E` | `R0603` | UNI-ROYAL `47kΩ ±1% 100mW@70℃`, 最大使用電圧 `75V`, **`-55℃〜+155℃`** (PDF pp.4–5) | **PASS**（`85℃` ディレーティング `82.4mW` に対し最大 `0.23mW`, `0.28%`） |
| `R302` | `C25803` | `0603WAF1003T5E` | `R0603` | UNI-ROYAL `100kΩ ±1% 100mW@70℃`, 最大使用電圧 `75V`, **`-55℃〜+155℃`** (PDF pp.4–5) | **PASS**（`85℃` 定格比 `0.13%`） |
| `R303` | `C25803` | `0603WAF1003T5E` | `R0603` | UNI-ROYAL `100kΩ ±1% 100mW@70℃`, 最大使用電圧 `75V`, **`-55℃〜+155℃`** (PDF pp.4–5) | **PASS**（リセット / Hi-Z 中の `Q502/LED_MCU` OFF を保証） |

---

## 3. 指摘事項一覧（Findings: `FAIL = 0`, `WARN = 4`, `NOTE = 5`）

### 警告（`WARN`）

1. **`WARN-1`：`PB5` (`USB_COM_EN`) と `U404` (`SN74LVC1G17DBVR`) の直列保護抵抗なし直結**
   - **回り込み電流（PASS）**: `U404` は `3V3` 給電かつ `IOFF`（部分パワーダウン、`≤ 1 µA @ 25℃` / `≤ 10 µA @ -40〜+125℃`, UMW §8 p.7）を備えるため、`3V3=0V` 時に `USB-COM` のみ挿抜されても `PB5` への逆流は実質ゼロ。
   - **出力衝突リスク（WARN）**: `U404.4` は `±24 mA` 駆動のプッシュプル出力（絶対最大 `IO = ±50 mA`）、`ATtiny1616` のピン絶対最大は `±40 mA`（Table 37-1 p.552）。AI 生成ファームウェア等のバグで `PB5` を誤って逆論理の `OUTPUT` に設定した場合、`30–60 mA` 級のバス衝突が生じる（`spec.md` §3.1/§4/§5.3 では `R304 = 10kΩ` を記載していたが、`S02`/`S05` 設計簡素化時に省略）。
   - **対策**: ソフトウェア / `AI-Firmata` HAL 側で `PB5` 出力禁止を強制するか、あるいは **S09 凍結前に `R304 = 1kΩ〜10kΩ` を `S09` 上の `P_USB_COM_EN` ↔ `U301.9` 間に復活配置**することで、凍結済 `S05` に触れずにハードウェア衝突保護を回復可能（人間検収時の選択事項）。

2. **`WARN-2`：`MCU_UPDI` (`PA0`) シンク電流検証と立上り時間によるボーレート上限（`≤ 115.2 kbps`）**
   - **シンク電流（PASS）**: `PA0` は高耐圧（`13V` Abs Max）パッドゆえ駆動能力が低く、Table 37-18 (p.562) 規定は **`VOL2 ≤ 0.6 V @ IOL = 0.25 mA` (`250 µA`)**。`U301.19` が LOW 駆動する際の最悪シンク電流は、`R301` (`70.9 µA`) + `CH342K RXD0` 内部プルアップ (`90 µA max`, Ver.1E §6.2 p.6) + `D402` 逆漏れ (`~5 µA`) = **`166 µA` (`0.166 mA`) < `250 µA`（`66%` 利用・`34%` マージン）**。双方向ノイズマージンも `≥ 0.30 V`（`MCU→CH342K`）/ `≥ 0.33 V`（`CH342K→MCU`）を確保。
   - **立上り時間・ボーレート上限（WARN）**: `D402`（`BAT54WS`）がダイオード OR のため `0→1` 遷移はパッシブプルアップ依存。合成抵抗 `R_eff ≈ 23.6 kΩ`（最悪、`R301 || CH342K_PUP || ATtiny_RRST`）× ノード容量 `25–50 pF` → `t_rise(0→80%) ≈ 0.83 µs` typ / **`1.90 µs` worst**。`115.2 kbps`（`8.68 µs/bit`）では十分安全だが、`230.4 kbps`（`4.34 µs/bit`）以上ではビットエラーの恐れあり。
   - **対策**: 書込みツールの SerialUPDI ボーレート上限を **`≤ 115,200 bps`** に固定し（`R301` を `47kΩ` 未満に下げない）、PCB で `MCU_UPDI` 配線を最短・低容量にする。

3. **`WARN-3`：`OSC20M` 発振精度（`±3–4%`）と `CH342K` UART 受信許容誤差（`±2%`）**
   - **根拠**: Microchip Table 37-14 (p.560) で `OSC20M` 未補正精度は `±3.0%` (`25℃`) / `±4.0%` (`0–70℃`) / `±5.0%`（全温度）。一方 `CH342K` §5.3 (p.4) の UART 受信許容誤差は **`±2%` 以内**。UPDI（`SYNCH 0x55` オートボーレート）は影響なしだが、Mode 3 の `USART0 TX`（`PB2 → CH342K RXD1`）は出荷時校正値 `SIGROW.OSC20ERR3V` を使わないとコーナー個体で通信エラーを起こし得る（校正後 `±2.0%` 以内）。
   - **対策**: ブートローダおよびファームウェアで `SIGROW.OSC20ERR3V` による `USART0.BAUD` 補正を適用する（`megaTinyCore` 標準対応）。

4. **`WARN-4`：`spec.md` v0.6 と凍結済 `S02`/`S05`/`S09` の構成差分および Mode 1 時の `CH342K VIO` バイアス**
   - **根拠**: `spec.md` v0.6 には旧構成（`SN74LV4066A` アナログスイッチ＋`R304`）が残っているが、`CORE-U_v2` では `S02` WCH 公式デュアル電源直結＋`S05` `SN74LVC1G17` に合理化済。この結果、Mode 1（`+85℃` 環境）では `CH342K VIO` に `3.3V` が印加された状態（消費 `~2 µA`, 自己発熱 `0℃`, `TA = +85℃` 上限ちょうど）となる。また `CH342K` §5.2 (p.3) より、`VDD5 = 0V` 時に `VIO` を `~2 µA` に抑えるには **`PB2`（`MCU_USB_TX`）を HIGH または Hi-Z に保つ必要**がある（LOW 固定だと `60–90 µA` リーク）。
   - **対策**: `spec.md` を `CORE-U_v2` 凍結構成に合わせて更新し、Mode 1/2 スリープ中は `PB2 = HIGH` または `INPUT_DISABLE` とする。

### 注記（`NOTE`）

- **`NOTE-1` (`PORTMUX` 初期化順序)**: `PB4` は `TCA0 WO1 (Alt)`（`PORTMUX.CTRLC.TCA01 = 1`）でハードウェア PWM 可能だが、デフォルト `WO1` は `PB1`（`ADX_P07_SDA`）のため、**必ず `PORTMUX.CTRLC |= PORTMUX_TCA01_bm` を設定してから `TCA0` 出力を有効化**すること。また `USART0 XDIR` デフォルトは `PB0`（`ADX_P06_SCL`）のため、`RS485 = EXT` は必ず `PORTMUX.CTRLB.USART0 = 1`（`PA4 = ADX_P03_DE`）時のみ有効化すること。
- **`NOTE-2` (`3.3V / 10 MHz` 動作上限と必須 `BODLEVEL2` ヒューズ)**: Table 37-3 / Fig.37-1 (pp.553–554) より `3.3V` 時の保証最大周波数は **`10 MHz`**（`PDIV = DIV2`、`PEN = 0` の `20 MHz` は `VDD ≥ 4.5V` 必須のため禁止）。また `10 MHz` 動作では **`FUSE.BODCFG.LVL = BODLEVEL2` (`2.6V typ / 2.9V max`)** の有効化が必須（`BODLEVEL7 = 4.2V` を書込むと `3.3V` で永久リセットになるため厳禁）。
- **`NOTE-3` (`ADC0` 設定と `VBUS_PROT` `19.9V` サージクランプ検証)**:
  - `PA5` (`VBUS_VSENSE`) / `PA7` (`VBUS_ISENSE`) は `0–3.30V` フルスケールのため **`ADC0.CTRLC.REFSEL = VDD`**（`VREFA` 禁止）、**`SAMPCAP = 1`** (`5pF`)、`PORT_ISC_INPUT_DISABLE_gc`、`PA7` 向けに `SAMPLEN ≥ 4–15` サイクルを設定すること。
  - `S07 D103 (SMF12A)` の最悪クランプ電圧 `VC = 19.9V` 時でも、`S08 R202/R203 (10k/10k)` を介した `PA5` ESD ダイオード注入電流は通電時 **`1.21 mA`** / 非通電時 **`1.87 mA`** であり、`ATtiny1616` 絶対最大定格 `Ic2 = ±15 mA` (Table 37-1 p.552) に対し **`8〜12 倍` の安全マージン**。
- **`NOTE-4` (`PB5` スリープ復帰制約)**: Table 5-1 Note 2 (p.17) / §16.3.2.3 (p.146) より、完全非同期エッジ検出対応ピンは `Px2`/`Px6` のみ。`PB5` で Power-Down スリープから復帰するには **`ISC = BOTHEDGES (0x1)` または `LEVEL (0x5)`** を使うこと（`RISING`/`FALLING` では復帰しない）。
- **`NOTE-5` (成果物整合・視認性・バス側外部要件)**: `netlist.json` / `netlist_verify.json` / `sheet.json` / `bom.csv` は `20/20` ネット・`6/6` 部品で完全一致、`drc.json` はエラー 0・浮遊ピン 0・単ピン境界ポート由来の `SHOWDANDLING` 15 件のみ。`schematic.png` も交差・重なりゼロで視認性良好（タイトルブロック欄のページ名折返しのみ軽微な表示体裁）。`ADX_P06_SCL`/`ADX_P07_SDA` の I2C プルアップおよび `ADX_P03_DE` の `10k–100kΩ` プルダウンは CARD / バス側要件。

---

## 4. ファームウェア・PCB 引継ぎチェックリスト

### ファームウェア / 初期プロビジョニング
- [ ] **ヒューズ**: `FUSE.OSCCFG.FREQSEL = 0x2 (20MHz)`、`FUSE.SYSCFG0.RSTPINCFG = 0x1 (UPDI)`、**`FUSE.BODCFG = BODLEVEL2 (2.6V typ)` + `ACTIVE = Enabled`**（`BODLEVEL7` 厳禁）。
- [ ] **クロック / UART**: `CLKCTRL.MCLKCTRLB` で `PEN=1, PDIV=DIV2` (**`10 MHz`**)。Mode 3 USB UART では `SIGROW.OSC20ERR3V` でボーレート補正を適用。
- [ ] **UPDI 書込み**: SerialUPDI ボーレート上限を **`≤ 115,200 bps`** に設定。
- [ ] **`PORTMUX`**: `PORTMUX.CTRLC |= PORTMUX_TCA01_bm` を `TCA0` 有効化前に設定（`PB1` 衝突防止）。`USART0.CTRLA.RS485 = EXT` は `PORTMUX.CTRLB.USART0 = 1` 時のみ。
- [ ] **GPIO / スリープ**: `PB5`/`PB3` を決して `OUTPUT` にしない。`PB5` 復帰割込みは `BOTHEDGES`/`LEVEL`。Mode 1/2 スリープ時は `PB2` を `HIGH` または `INPUT_DISABLE`。
- [ ] **`ADC0`**: `REFSEL = VDD`、`SAMPCAP = 1`、`PA5`/`PA7` に `PORT_ISC_INPUT_DISABLE_gc`、`PA7` に `SAMPLEN ≥ 4`。

### PCB レイアウト引継ぎ
- [ ] **デカップリング**: `C301 (100nF 0603)` を `U301.4 (VDD)` / `U301.3 (GND)` 最短距離に配置し、すぐ外側に `C302 (1µF 0805)` を配置。
- [ ] **VQFN-20-EP ランドパターン**: Microchip Drawing `C04-23380 Rev A` (p.622: `0.40mm` ピッチ、`1.80×1.80mm` EP パッド、`0.30mm` サーマルビアで `GND` プレーン接続) に整合させること。
- [ ] **`MCU_UPDI` (`PA0`) 配線**: `U301.19` ↔ `R301` ↔ `S02 D402/U402.9` を最短（`< 10–15 mm`、分岐スタブ禁止、IDC ヘッダや高速信号から隔離）。
- [ ] **アナログ配線**: `PA5` (`VBUS_VSENSE`) / `PA7` (`VBUS_ISENSE`) は短く引き回し、SPI/UART/PWM から離隔。`PA7` には外付けコンデンサを一切追加しないこと（`TP181A2` `< 1 nF` 安定制約）。
- [ ] **ドキュメント同期**: Phase 3 までに `spec.md` v0.6 を `CORE-U_v2` 凍結構成（`SN74LV4066A`/`R304` 削除、`CH342K` デュアル電源）に更新すること。
