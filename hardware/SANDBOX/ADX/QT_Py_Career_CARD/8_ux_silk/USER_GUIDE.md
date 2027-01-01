<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-SA-4.0
-->

# ADX Carrier for QT Py v1.0 — ユーザーガイド（USER GUIDE）

`ADX Carrier for QT Py` は、**Adafruit QT Py シリーズ** を `8858 Form Factor v0.2`（`88.0 × 58.0 mm`）および **`ADX-BUS v5.0`** のホスト MCU として運用しながら、左側の **229 穴ユニバーサル・プロトエリア** と前面 **STEMMA QT (Qwiic)** で自在にハードウェア拡張できる PCBA 完成品キャリアボードです。

---

## 1. 対応ボード ＆ 重要な安全注意

> [!WARNING]
> - **対応 MCU**: **Adafruit QT Py シリーズ専用**（RP2040 / ESP32-S3 / ESP32-S2 / SAMD21 等、2.54mm 1×7P × 2・幅 17.8mm）。
> - **挿入向き**: QT Py の **USB-C コネクタを前面（`▼ USB-C ▼` 側）** に向けて装着してください。逆挿しすると電源極性が反転します。
> - **XIAO 非推奨**: Seeed Studio XIAO シリーズは裏面バッテリー充電パッド位置・給電仕様が異なるため使用しないでください（`QT PY ONLY / NO XIAO`）。
> - **I/O 電圧**: 全信号ピン（`P01..P11`・`STEMMA QT`）は **3.3 V ロジック専用** です（5 V 印加禁止）。

---

## 2. 電源仕様 ＆ 保護回路（Mode A: USB 給電）

| 項目 | 仕様 | 備考 |
| :--- | :--- | :--- |
| **入力電源** | QT Py USB-C `5V`（`VBUS_QTPY`） | PC / USB ホストからの給電上限 **`500 mA`**（システム全体） |
| **ADX-BUS 出力上限** | **`5V ≤ 350 mA`**（推奨） | QT Py 本体＋プロト側で約 `150 mA` のマージンを確保 |
| **過電流保護** | `F0101`: `1812` PTC (`750 mA` hold / `1.5 A` trip) | QT Py オンボード 1A ショットキー保護 |
| **過電圧 / ESD 保護** | `N_D0101`: `SMF6.0A` TVS (`6.0 V / 200 W`) ＋ `22 µF × 2` | `VBUS` バス側サージ吸収・バルク平滑 |
| **3.3 V 電源** | QT Py 内蔵 LDO 出力（**ローカル専用**） | `J0301 (STEMMA QT)`・`J0401.14`・`LED0201` のみ。**`CN0101`（20P IDC）には非接続** |
| **ステータス LED** | 緑 LED (`5V`): `VBUS` 正常 / 黄 LED (`3V3`): `3V3` 正常 | 基板右上に並列配置 |

---

## 3. 完全ピンアウト対照表（QT Py ⇔ ADX-BUS v5.0 ⇔ `1×16P`）

| QT Py ピン | ADX 論理 ID | 機能 | `CN0101` (20P IDC) | `J0401` (`1×16P`) | `J0301` (STEMMA QT) |
| :---: | :---: | :--- | :---: | :---: | :---: |
| **`A0`** | `P01` | `AIN` (Analog / GPIO) | Pin 2 | Pin 2 (`AIN`) | — |
| **`A1`** | `P02` | `CLK` (Clock / GPIO) | Pin 4 | Pin 3 (`CLK`) | — |
| **`A2`** | `P03` | `DE` (RS-485 DE / GPIO) | Pin 6 | Pin 4 (`DE`) | — |
| **`TX`** | `P04` | `TX` (UART TX) | Pin 7 | Pin 5 (`TX`) | — |
| **`RX`** | `P05` | `RX` (UART RX) | Pin 8 | Pin 6 (`RX`) | — |
| **`SCL`** | `P06` | `SCL` (I2C Clock) | Pin 9 | Pin 7 (`SCL`) | Pin 4 (`SCL`) |
| **`SDA`** | `P07` | `SDA` (I2C Data) | Pin 10 | Pin 8 (`SDA`) | Pin 3 (`SDA`) |
| **`A3`** | `P08` | `CS` (SPI CS) | Pin 12 | Pin 10 (`CS`) | — |
| **`MO`** | `P09` | `MOSI` (SPI MOSI) | Pin 13 | Pin 11 (`MO`) | — |
| **`MI`** | `P10` | `MISO` (SPI MISO) | Pin 14 | Pin 12 (`MI`) | — |
| **`SCK`** | `P11` | `SCK` (SPI SCK) | Pin 15 | Pin 13 (`SCK`) | — |
| **`3V`** | — | ローカル `3V3`（非バス） | *(非接続)* | Pin 14 (`3V3`) | Pin 2 (`3V3`) |
| **`5V`** | — | `VBUS`（PTC 保護後 5V） | Pin 17–20 | Pin 15 (`5V`) | — |
| **`GND`** | — | 共通 `GND` | Pin 1, 3, 5, 11, 16 | Pin 1, 9, 16 (`GND`) | Pin 1, 5, 6 (`GND`) |

---

## 4. 左 229 穴プロトエリア ＆ 拡張オプション

- **完全独立 229 PTH 穴（表裏とも GND ベタ・配線 0 本）**:
  - 手前 2 行（`r=0, 1` × 14 列 = **28 穴**）：**`Φ1.25 mm`** 大口径（3.5 / 5.08 mm 端子台や太ピン対応）
  - 残り **201 穴**：**`Φ0.91 mm`** 標準 2.54 mm ピッチユニバーサル穴
- **直上 `J0401`（未実装 `1×16P` スルーホール）**:
  - 表面シルクに **機能名（`GND, AIN..3V3, 5V, GND`）**、裏面シルクに **論理ピン番号（`G, P1..P11, 3V, 5V, G`）** を 1 対 1 印字済み。ピンヘッダを立てても、スズメッキ線で直結しても使えます。
- **任意 I2C プルアップ抵抗（`R0301 / R0302`, 0603 DNP）**:
  - 通常は STEMMA QT デバイス側のプルアップを使用しますが、プルアップ無しデバイスを直接繋ぐ場合は基板中央上の **`I2C PU`**（`0603` パッド 2 個）へ `4.7 kΩ` を手はんだできます。
- **裏面テストパッド（`TP_5V`, `TP_3V`, `TP_G`）**:
  - 基板裏面の左縁に `Φ1.50 mm` プローブ用パッドを集約。オシロやテスターで即座に電源確認できます。

---

## 5. CircuitPython クイックスタート

付属の [adx_qtpy.py](adx_qtpy.py) を QT Py の `CIRCUITPY/lib/` へコピーすると、`ADX-BUS v5.0` ピン名でそのまま開発できます：

```python
import time
import adx_qtpy

i2c = adx_qtpy.create_i2c()
while not i2c.try_lock():
    pass
print("I2C devices:", [hex(a) for a in i2c.scan()])
i2c.unlock()
```
