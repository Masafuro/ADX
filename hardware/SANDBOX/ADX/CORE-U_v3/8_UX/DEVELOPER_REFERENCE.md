<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 開発者・ファームウェア Bring-Up リファレンス

- **対象 MCU**: Microchip **`ATtiny1616-MNR`**（`U0901`, `16 KB Flash / 2 KB SRAM`, `VQFN-20-EP`, 動作 `3.3 V / 10 MHz`）
- **USB ブリッジ**: WCH **`CH342K`**（`U0201`, デュアル USB-UART、`VDD5 = USB_COM_VBUS`, `VIO = 3V3`）
- **SSOT 根拠**: `2_pages/S01, S02, S08, S09, S10, S11, S13`（v1.3 凍結回路）

---

## 1. CH342K デュアル COM ポート割当 ＆ UPDI 書き込み

`USB-COM`（`J0301`）を PC に接続すると、WCH `CH342K` は **2 つの仮想シリアルポート** を列挙します（**必ず `USB-POW` に 5V を給電した状態で操作してください**）。

| チャンネル | Linux 例 | Windows 例 | 接続先（ATtiny1616） | 用途 |
| :---: | :--- | :--- | :--- | :--- |
| **`CH0` (Port 0)** | `/dev/ttyACM0` | 番号が若い COM | **`PA0`（Pin 19, `MCU_UPDI`）** | **SerialUPDI 書き込み専用**（`D0201` BAT54WS 経由・`R0901 47kΩ` PU） |
| **`CH1` (Port 1)** | `/dev/ttyACM1` | 番号が大きい COM | **`PB2`（TX, Pin 12） / `PB3`（RX, Pin 11）** | **デバッグ / ホスト通信 UART**（`USART0 Default`） |

### 必須ヒューズ ＆ クロック設定（SOA 準拠）
- **クロック**: **`10 MHz`（`20 MHz / 2` 分周）** — `3.3 V` 全温度範囲（`-40〜+105℃`）の Microchip SOA 保証上限は `10 MHz`。
- **BOD**: **`BODLEVEL2`（`2.6 V` typ）** を有効化すること（`10 MHz` 稼働条件）。
- **`SYSCFG0.RSTPINCFG`**: **`0x1`（UPDI 固定）** を維持すること。**12V HV-UPDI 厳禁**（`PA0` を GPIO や外部リセットへ切り替えないこと）。

### `pymcuprog` 書き込みコマンド例（`CH0` 使用）
```bash
# デバイス ID 疎通確認（例: CH0 = /dev/ttyACM0）
pymcuprog ping -t uart -u /dev/ttyACM0 -d attiny1616

# HEX ファイル書き込み（115200 bps）
pymcuprog write -t uart -u /dev/ttyACM0 -d attiny1616 -f firmware.hex --erase --verify
```
*(Arduino IDE / `megaTinyCore` 利用時：Board = `ATtiny1616`, Clock = `10 MHz internal`, BOD Voltage = `2.6V`, Programmer = `SerialUPDI - SLOW: 57600 baud` または `230400 baud`、Port = **`CH0`** を選択)*

---

## 2. ATtiny1616 全 21 ピン ＆ ADX-BUS v5.0 完全対応表

| QFN Pin | MCU ポート | ネット名 | 接続先 / ADX-BUS ピン | PORTMUX / ペリフェラル機能 | 備考 |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | `PA2` | `ADX_P05_RX` | `CN1001` Pin 8 (`P05`) | `USART0 RxD (Alt)` | バス UART RX |
| **2** | `PA3` | `ADX_P02_CLK` | `CN1001` Pin 4 (`P02`) | `EXTCLK` / `TCB1 WO` | クロック / 汎用 |
| **3** | `GND` | `GND` | グラウンド | — | — |
| **4** | `VDD` | `3V3_MCU_VDD` | `3V3`（`N_NT0901` 経由） | 3.3V 電源入力 | `TPS70933`（`<= 80 mA` 目安） |
| **5** | `PA4` | `ADX_P03_DE` | `CN1001` Pin 6 (`P03`) | `USART0 XDIR (Alt)` | RS-485 DE / 汎用 |
| **6** | **`PA5`** | **`VBUS_VSENSE`** | `S08` 1/2 分圧出力 | **`ADC0 AIN5`** | **VBUS 電圧計測 (`0.50 V/V`)** |
| **7** | `PA6` | `ADX_P01_AIN` | `CN1001` Pin 2 (`P01`) | `ADC0 AIN6` / `DAC0 OUT` | バスアナログ I/O |
| **8** | **`PA7`** | **`VBUS_ISENSE`** | `U0801` `TP181A2-CR` 出力 | **`ADC0 AIN7`** | **VBUS 電流計測 (`1.00 V/A`)** |
| **9** | **`PB5`** | **`MCU_USB_COM_DET`** | `U0501`（`R0904 10kΩ` 経由） | 入力（Active-HIGH） | **USB-COM 接続検知**（`BOTHEDGES`/`LEVEL` 復帰） |
| **10** | **`PB4`** | **`MCU_LED_PWM`** | `Q1401` → `LED1301`（アンバー） | **`TCA0 WO1 (Alt)`** | **MCU ステータス LED**（`R0903 100kΩ` PD） |
| **11** | `PB3` | `MCU_USB_RX` | `U0201` CH1 TX | `USART0 RxD (Def)` | PC UART RX（`R0902 100kΩ` PU） |
| **12** | `PB2` | `MCU_USB_TX` | `U0201` CH1 RX | `USART0 TxD (Def)` | PC UART TX |
| **13** | `PB1` | `ADX_P07_SDA` | `CN1001` Pin 10 (`P07`) | `TWI0 SDA (Def)` | バス I2C SDA |
| **14** | `PB0` | `ADX_P06_SCL` | `CN1001` Pin 9 (`P06`) | `TWI0 SCL (Def)` | バス I2C SCL |
| **15** | `PC0` | `ADX_P11_SCK` | `CN1001` Pin 15 (`P11`) | `SPI0 SCK (Alt)` | バス SPI SCK |
| **16** | `PC1` | `ADX_P10_MISO` | `CN1001` Pin 14 (`P10`) | `SPI0 MISO (Alt)` | バス SPI MISO |
| **17** | `PC2` | `ADX_P09_MOSI` | `CN1001` Pin 13 (`P09`) | `SPI0 MOSI (Alt)` | バス SPI MOSI |
| **18** | `PC3` | `ADX_P08_CS` | `CN1001` Pin 12 (`P08`) | `SPI0 SS (Alt)` | バス SPI CS |
| **19** | `PA0` | `MCU_UPDI` | `U0201` CH0（`D0201` 経由） | `UPDI`（固定） | **IDC 非露出**・`R0901 47kΩ` PU |
| **20** | `PA1` | `ADX_P04_TX` | `CN1001` Pin 7 (`P04`) | `USART0 TxD (Alt)` | バス UART TX |
| **21** | `EP` | `GND` | サーマルパッド | — | 対角 2 ビア GND 結合済 |

### `ADX-BUS v5.0` 20 ピンヘッダ（`CN1001`）ピン対応
- **電源 / GND**: Pin `1, 3, 5, 11, 16` = `GND` / Pin `17, 18, 19, 20` = `5V`（`VBUS_PROT`、最大 2A 合計）
- **信号（11 本）**: Pin `2`=`AIN(PA6)`, `4`=`CLK(PA3)`, `6`=`DE(PA4)`, `7`=`TX(PA1)`, `8`=`RX(PA2)`, `9`=`SCL(PB0)`, `10`=`SDA(PB1)`, `12`=`CS(PC3)`, `13`=`MOSI(PC2)`, `14`=`MISO(PC1)`, `15`=`SCK(PC0)`

---

## 3. ADC 計測換算式（`VBUS_VSENSE` / `VBUS_ISENSE`）

ADC 基準電圧を $V_{\text{REF}} = 3.30\text{ V}$（`VDD` 基準、10-bit = `1023`）とした場合の換算式です（高精度測定時は内部基準 `VREF = 2.5V` や実測 `VDD` 校正を推奨）。

### 3.1 バス電圧計測（`PA5` / `ADC0 AIN5`）
- 回路定数：`R0802 = 10 kΩ (±1%)` / `R0803 = 10 kΩ (±1%)` ＋ `C0802 = 100 nF`（カットオフ $f_c \approx 318\text{ Hz}$）
- 分圧比：**`0.500 V/V`**（測定レンジ `0 〜 6.60 V`）

$$V_{\text{BUS}}\text{ [mV]} = \text{ADC}_{\text{PA5}} \times \frac{V_{\text{REF}}\text{ [mV]}}{1023} \times 2$$

### 3.2 供給電流計測（`PA7` / `ADC0 AIN7`）
- 回路定数：`R0801 = 10 mΩ (±1%, 1W)` ＋ `U0801 = TP181A2-CR`（Gain = **`100 V/V`**、4 線ケルビン結線）
- 変換係数：**`1.000 V/A`**（`1 mV = 1 mA`、測定レンジ `0 〜 3.25 A`）

$$I_{\text{BUS}}\text{ [mA]} = \text{ADC}_{\text{PA7}} \times \frac{V_{\text{REF}}\text{ [mV]}}{1023}$$

> [!NOTE]
> **極低負荷領域（`< 50 mA`）の校正留意**: `TP181A2-CR` の出力飽和電圧 $V_{OL}$・オフセット電圧 $V_{OS}$ により、無負荷（Mode 2 自消費 `6〜7 mA`）付近は `10〜50 mA` の不感帯に入ります。起動時または既知負荷時のゼロ点オフセット校正を FW に組み込むことを推奨します。

---

## 4. クイック Bring-Up コードスニペット（C / `avr-gcc`）

### 4.1 `MCU LED (PB4)` PWM 初期化（`TCA0 WO1 Alt`）
```c
#include <avr/io.h>

void mcu_led_pwm_init(void) {
    PORTB.DIRSET = PIN4_bm;                    // PB4 (Pin 10) 出力設定
    PORTMUX.CTRLC |= PORTMUX_TCA01_bm;         // TCA0 WO1 を PB4 (Alt) へルーティング
    TCA0.SINGLE.PER = 255;                     // 8-bit PWM 分解能
    TCA0.SINGLE.CMP1 = 0;                      // 初期消灯
    TCA0.SINGLE.CTRLB = TCA_SINGLE_CMP1EN_bm | TCA_SINGLE_WGMODE_SINGLESLOPE_gc;
    TCA0.SINGLE.CTRLA = TCA_SINGLE_CLKSEL_DIV64_gc | TCA_SINGLE_ENABLE_bm;
}

void mcu_led_set_brightness(uint8_t duty) {
    TCA0.SINGLE.CMP1 = duty;                   // 0 (消灯) .. 255 (最大輝度)
}
```

### 4.2 `USB-COM` 接続検知（`PB5` Active-HIGH ＆ スリープ復帰）
```c
#include <stdbool.h>

void usb_com_det_init(void) {
    PORTB.DIRCLR = PIN5_bm;                    // PB5 (Pin 9) 入力設定（R0904 10kΩ経由）
    // Power-Down 復帰には BOTHEDGES または LEVEL のみ使用可（PB5 は非フル非同期ピン）
    PORTB.PIN5CTRL = PORT_ISC_BOTHEDGES_gc;
}

bool is_usb_com_connected(void) {
    return (PORTB.IN & PIN5_bm) != 0;
}
```

### 4.3 `USART0` 切替メモ（PC UART ↔ ADX-BUS UART）
- **PC (`CH1`) と通信**: `PORTMUX.CTRLB &= ~PORTMUX_USART0_bm;` → `PB2 (TX) / PB3 (RX)`
- **ADX-BUS (`CN1001`) と通信**: `PORTMUX.CTRLB |= PORTMUX_USART0_bm;` → `PA1 (TX) / PA2 (RX)`（RS-485 方向制御 `PA4 XDIR` 利用可）

---

## 5. `3V3` LDO 熱設計ガイドライン
- `U0701`（`TPS70933DBVR`）は `+85℃`・入力 `5.5 V` 最悪条件での連続電流熱限界が `85.7 mA` です。
- MCU・CH342K VIO・外部 3.3V プルアップ合計の連続負荷は **`<= 80 mA`** を目安に設計してください。
