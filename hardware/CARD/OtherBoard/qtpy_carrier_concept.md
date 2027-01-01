<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Carrier for QT Py + BFF 構想書

〜 **`8858 v0.2` 規格無改変・アクティブ IC ゼロ — `Adafruit QT Py`（右）と `QT Py BFF` 拡張（左・ミラー配列）を横並びフラット展開し、SMD `PTC` 1 本で 24V 自立＆PC 同時デバッグを逆流 0% で両立する Crowd Supply 戦略キャリア** 〜

- **文書バージョン**: `v0.3`（`QT Py` 右寄せ＋`QT Py BFF` 左ミラー配列のデュアルスロット化、`PTC` 最適配置・電源レビュー確定ルール反映）
- **作成日**: 2026-12-31
- **ステータス**: 構想・電源レビュー・2D 平面／高さ検証完了（Crowd Supply 初動アドオン有力候補）
- **仮称**: **`ADX Carrier for QT Py`**（商標配慮表記：`Compatible with Adafruit QT Py & BFF`）
- **2D 平面・高さ検証図**: [qtpy_carrier_2d_layout.png](qtpy_carrier_2d_layout.png) / [qtpy_carrier_2d_layout.svg](qtpy_carrier_2d_layout.svg)
- **関連比較構想**:
  - [ADX XIAO キャリアボード 構想書](xiao_carrier_concept.md)（XIAO 160 円 `CH32X035` 向け・ピッグテール割り切り案）
  - [ADX Pico キャリアボード 構想書](pico_carrier_concept.md)（純正 Pico / Pico 2 W 向け・斜め配置案）
- **準拠規格・参照ドキュメント（SSOT）**:
  - 外形・機構: [8858 Form Factor 仕様書 (`v0.2`)](../../../docs/ja/8858_formfactor.md)（`88.0 × 58.0 mm` / `C221002` Eject Header / `M1〜M4`）
  - 標準筐体: [ADX 8858 v1 標準筐体 設計構想書](../Reference/v1/enclosure/concept.md)（上面クリアランス `13.4 mm`）
  - 共通拡張バス: [`ADX-BUS-SPEC-v5.0`](../../../docs/spec/ADX_PINOUT.md)（`P01`–`P11` / `3.3V LVCMOS` / `VBUS 4.5〜5.5V`）
  - 上位戦略: [ADX ハードウェア・ラインナップ計画書](../../LINEUP.md)

---

## 1. コンセプトと戦略的位置づけ

### 1.1 技術的必然性：他ボード調査から導かれた「唯一の妥協ゼロ解」
市販の小型マイコンボードを横断調査した結果、以下の構造が明らかになった：
- **安価な超小型ボード群**（`Seeed XIAO` 新世代、`Waveshare RP2040-Zero`、`Pimoroni Tiny 2040/2350`、`ESP32-C3 SuperMini`、`UIAPduino`）：すべて **`USB-C VBUS` と `5V` ピンが内部直結** されており、外部電源（ロボット・24V 制御盤）と PC USB の同時接続で PC へ逆流する欠陥がある。
- **Raspberry Pi Pico 系**：内蔵ショットキー（`VBUS ─▶|─ VSYS`）を備え安価・入手性最強だが、全長 `51.0 mm` のため `8858 v0.2` へ真っ直ぐ入らず、斜め `48°` 配置＋専用傾斜フロントプレート（または `90°` 横置き）の妥協が必要。
- **`Adafruit QT Py` ＋ `QT Py BFF` エコシステム（`21.0 × 17.8 mm`）**：
  1. **`8858 v0.2` へ真っ直ぐ `0°` で余裕収容**（`C221002` Eject Header・`M1〜M4` 光学マーカー・標準フラットフロントプレートを 1 ミリも崩さない）。
  2. **全 `QT Py` 機種で `USB-C VBUS ──▶|── 5V ピン` の保護ショットキーダイオードを標準実装**（外部電源＋PC 同時接続時の逆流防止が子ボード側で完結している）。
  3. **右に `QT Py`（`X = 66.0`）、左に `QT Py BFF`（`X = 22.0`、ミラー 14 ピン）を左右対称フラット展開** することで、本来背中合わせスタックで分厚くなる `CAN Bus BFF`・`microSD BFF`・`Audio BFF` 等を `8858` 標準筐体（上面 `13.4 mm`）へそのまま収容できる。

### 1.2 Crowd Supply × Adafruit マーケティング戦略（GTM の 4 つの追い風）
1. **Crowd Supply（Mouser 圏）では入手性ネックが完全消滅する**
   - Crowd Supply の親会社は **Mouser Electronics** であり、Mouser は **Adafruit の正規ディストリビュータ（QT Py・BFF 全種を常時在庫）**。欧米バッカーにとっては超定番品。
2. **Adafruit コミュニティに刺さる「一次技術根拠に基づくストーリー」**
   - *「ロボットや 24V 制御盤で PC を壊さない安全設計を突き詰めたら、`21 × 17.8 mm` 規格で真面目に逆流防止ショットキーを守り続けていたのは `Adafruit QT Py` だけだった。さらに `BFF` をフラット展開して産業用 8858 筐体と 20P バスへ繋げるキャリアにした」*
   - **QT Py ＋ BFF ＋ STEMMA QT ＋ CircuitPython ＋ CERN-OHL** の組み合わせは、Adafruit の **Show and Tell / Adafruit Blog** での取り上げやオープンハードウェア層への自然拡散と極めて相性が良い。
3. **無線認証（FCC / CE / 技適）＆ PCBA 在庫リスクゼロで初動から「Wi-Fi / RP2040 / CAN / SD / CircuitPython 対応」を謳える**
   - 認証コスト・マイコン在庫リスクをすべて Adafruit 側へ委譲したまま、安価な完成品アドオン（`$12〜$15` 想定）として初動ラインナップに置ける。
4. **現実的な距離感と商標の礼儀**
   - 公式コラボはアップサイドとして捉え、単体で成立させる。商標を尊重し **`ADX Carrier for QT Py`**（`Compatible with Adafruit QT Py & BFF`）表記とする。
   - キャンペーンの主役はあくまで **`ADX CORE-U`**（5V 2A eFuse・電力計測・Dual Type-C・24/7 基準機）とし、本ボードは既存コミュニティを迎え入れる **エコシステム・ブリッジ** として位置づける。

---

## 2. 電源アーキテクチャと安全運用ルール（レビュー確定版）

### 2.1 最適トポロジー：`BFF 5V` を `PTC` の向こう側（`ADX VBUS` 側）へ配置
`QT Py` 内部の保護ショットキーを活かし、キャリア基板上の **`PTC (500 mA)` を `QT Py 5V` と `ADX VBUS / BFF 5V` の間に配置** する。

```text
           ┌──────── (Adafruit QT Py 内部) ────────┐
[ PC USB-C ] ──▶|── (内蔵ショットキー MBR120 相当) ─┬── [ QT Py 5V ] ── [ SMD PTC (500mA) ] ──┬── [ ADX-BUS VBUS (Pins 17–20) ]
                                                   └── [ 3.3V LDO ]                          └── [ BFF 5V ピン ]
                                                            │                                       (＋ 3V / GND / 11信号)
                                                            └──── (3V 出力は BFF スロット専用：ADX-BUS へは非配電)
```

### 2.2 全運用モードおよび異常系の検証結果
| シナリオ / ユーザー操作 | 電源経路・挙動 | 安全性 |
| :--- | :--- | :---: |
| **Mode A：PC USB 1 本で駆動**<br>(`QT Py` ＋ 一般 `BFF` ＋ 受電 CARD) | `PC USB (5.0V)` → `QT Py` 内蔵ショットキー（`~4.7V`）→ `PTC (500mA)` → `ADX VBUS` & `BFF 5V`。**`BFF` 側短絡でも `QT Py` と PC を `PTC` が保護**。 | **◎** |
| **Mode B：24V 絶縁カード 1 本で自立稼働**<br>（PC USB 抜き・現場設置） | `ADX VBUS (5.0V)` から一般 `BFF`（`Audio 3W` や `NeoPixel` 等のピーク電流も `PTC` を通さず直接供給！）および `PTC` 経由で `QT Py 5V` へ給電。USB ポート側は `0.0V`。 | **◎（自立 OK）** |
| **Mode C：24V 絶縁カード稼働中 ＋ PC USB 同時接続**<br>（`RPR4` ライブ PIO デバッグ） | `ADX VBUS (5.0V)` が `QT Py` 内蔵ショットキー出力（`~4.7V`）より高いため内蔵ショットキーは完全 OFF。PC 電源 OFF（`0V`）時も逆バイアスで完全遮断、**逆流 0.0%**。 | **◎（逆流 0%）** |
| **Mode D：`DC Power BFF` 単独給電 ＋ PC USB 同時接続**<br>（外部 Power CARD なし） | `DC Power BFF`（12〜20V→5V/1.2A）が直接 `ADX VBUS` へ最大 `1A` 供給し、`PTC` 経由で `QT Py` へ給電。`QT Py` 内蔵ショットキーにより PC への逆流 **0.0%**。 | **◎（排他時 OK）** |
| **異常系：拡張カードまたは BFF 側で `VBUS` 短絡** | `SMD PTC (500 mA)` がトリップして `QT Py` および PC USB ポートを保護。 | **◎（保護済）** |

### 2.3 確定 2 大安全ルール（シルク・ユーザーガイド明記必須）
1. **`Seeed Studio XIAO` は基本非推奨（`Adafruit QT Py` 専用設計）**
   - 物理 14 ピンは一致するが、新世代 XIAO には USB 逆流防止ショットキーが無いため外部電源併用で PC 焼損リスクがある。本ボードは **`Adafruit QT Py` 専用** と明確に規定する（XIAO 非推奨）。
2. **電源供給系 `BFF` は `ADX VBUS` 外部給電カードと排他利用**
   - **`DC Power BFF` (`ID: 5882`)**：同期整流降圧（`MPM3610`）出力に逆流防止ダイオードが無いため、**24V 絶縁 Power CARD 等の外部 `VBUS` 給電カードとは絶対に同時接続しない**（排他利用）。PC USB 同時接続のみ可。
   - **`LiIon / LiPoly Charger BFF` (`ID: 5397`)**：外部 `VBUS` 給電カードと排他。またバッテリー単独駆動時は `3.7〜4.2V` が `VBUS` へ出力され `ADX-BUS` 下限（`4.5V`）を割るため、**5V 必須カード（`5V Drive I/O` 等）との併用対象外**。

---

## 3. 対応 `QT Py` / `BFF` ラインナップとピン互換

### 3.1 SLOT A：対応 `Adafruit QT Py`（本体）
| モデル | MCU / 無線 | 主な役割 | 注意点 |
| :--- | :--- | :--- | :--- |
| **`QT Py RP2040`** | RP2040 (Dual M0+, PIO×2) | **`RPR4` 再構成の本命**（PIO で RS-485 丸裸）。STEMMA QT 独立 I2C1。 | — |
| **`QT Py ESP32-S3`** | ESP32-S3 (Wi-Fi / BLE / PSRAM) | **Wi-Fi / MQTT / MCP ゲートウェイ本命**。STEMMA QT 独立 I2C1。 | `A0` (`GPIO18`) は `ADC2` のため Wi-Fi 中は `A2/A3` (`ADC1`) 推奨。 |
| **`QT Py ESP32-C3`** | ESP32-C3 (RISC-V Wi-Fi / BLE) | 低コスト Wi-Fi ノード。`BOOT` ピン（`GPIO9`）非露出で起動地雷なし。 | STEMMA QT は `SDA/SCL` 共有。 |
| **`QT Py SAMD21`** | ATSAMD21E18 (Cortex-M0+) | クラシック互換。`A0` に 10-bit DAC 搭載。 | — |

### 3.2 SLOT B：対応 `Adafruit QT Py BFF`（左ミラー 14 ピンスロット）
| 区分 | BFF 製品名（Adafruit ID / 定価目安） | 主な機能・ADX との組み合わせ例 |
| :---: | :--- | :--- |
| **一般拡張**<br>*(制約なし・24V 同時 OK)* | **`CAN Bus BFF`** (`5877` / `$7.50`) | `MCP25625` CAN（SPI・JST-PH）→ CAN＋RS-485 ゲートウェイ |
| 同上 | **`microSD Card BFF`** (`5683` / `$5.95`) | SPI microSD スロット → 現場データロガー |
| 同上 | **`Audio BFF`** (`5769` / `$5.95`) / **`I2S Amp BFF`** (`5770` / `$4.95`) | microSD＋3W I2S アンプ → 音声アンドン・現場アラート |
| 同上 | **`EYESPI BFF`** (`5772` / `$3.95`) | 18P FPC 液晶直結 → 小型モニター付き ADX |
| 同上 | **`NeoPixel Driver BFF`** (`5645` / `$4.95`) / **`5x5 Grid`** (`5646`) / **`NeoKey`** (`5695`) | 5V LED テープ駆動・表示灯・操作キー |
| **電源供給系**<br>*(外部 VBUS と排他)* | **`DC Power BFF`** (`5882` / `$7.95`) | 最大 20V DC → 5V/1.2A 降圧（外部 Power CARD 非併用時） |
| 同上 | **`LiIon / LiPoly Charger BFF`** (`5397` / `$5.95`) | 200mA LiPo 充電＋電池駆動（5V 必須カード非併用） |

※`SLOT B` と `20P ADX-BUS` は 11 信号線を共有するため、SPI 系 BFF（`CAN` / `microSD` 等）装着時は CS ピンを分けるか、BFF が占有するピンを `ADX-BUS` 側で空けて運用する。

### 3.3 外周 14 ピン × `ADX-BUS-SPEC-v5.0` 1 対 1 マトリクス
| ADX-BUS v5.0 | バス契約機能 | QT Py / BFF ピン | QT Py RP2040 | QT Py ESP32-S3 | QT Py ESP32-C3 |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **`P01`** (Pin 2) | `AIN` (ADC) | **`A0`** | `GP29` (ADC3) | `GPIO18` (ADC2*) | `GPIO4` (ADC1) |
| **`P02`** (Pin 4) | `EXTCLK` / PWM | **`A1`** | `GP28` (ADC2/PWM) | `GPIO17` (PWM) | `GPIO3` (ADC1/PWM) |
| **`P03`** (Pin 6) | `UART_DE` (`XDIR`) | **`A2`** | `GP27` (PIO/GPIO) | `GPIO9` (GPIO) | `GPIO1` (GPIO) |
| **`P04`** (Pin 7) | `UART_TX` | **`TX`** | `GP20` (UART1/PIO) | `GPIO5` (UART) | `GPIO21` (UART0) |
| **`P05`** (Pin 8) | `UART_RX` | **`RX`** | `GP5` (UART1/PIO) | `GPIO16` (UART) | `GPIO20` (UART0) |
| **`P06`** (Pin 9) | `I2C_SCL` | **`SCL`** | `GP25` (I2C0) | `GPIO6` (I2C0) | `GPIO6` (I2C0) |
| **`P07`** (Pin 10) | `I2C_SDA` | **`SDA`** | `GP24` (I2C0) | `GPIO7` (I2C0) | `GPIO5` (I2C0) |
| **`P08`** (Pin 12) | `SPI_CS` | **`A3`** | `GP26` (GPIO) | `GPIO8` (GPIO) | `GPIO0` (GPIO) |
| **`P09`** (Pin 13) | `SPI_MOSI` | **`MO`** | `GP3` (SPI0) | `GPIO35` (FSPI) | `GPIO7` (SPI) |
| **`P10`** (Pin 14) | `SPI_MISO` | **`MI`** | `GP4` (SPI0) | `GPIO37` (FSPI) | `GPIO8` (SPI) |
| **`P11`** (Pin 15) | `SPI_SCK` | **`SCK`** | `GP6` (SPI0) | `GPIO36` (FSPI) | `GPIO10` (SPI) |
| **`VBUS`** (Pin 17–20) | `5V` (`4.5〜5.5V`) | **`5V`** | `PTC` 経由接続 | `PTC` 経由接続 | `PTC` 経由接続 |
| **`GND`** (Pin 1,3,5,11,16) | `GND` | **`GND`** | ベタ GND | ベタ GND | ベタ GND |
| *(非配電)* | *(BFF スロットのみ)* | **`3V`** | BFF へ直結 | BFF へ直結 | BFF へ直結 |

---

## 4. `8858 v0.2` メカ・レイアウト構想と製造形態（完成品 PCBA 有力案）

### 4.1 なぜ「完成品 PCBA（ソケット・PTC・IDC 実装済み）」が有力か
アクティブ IC ゼロの極小回路のため、Crowd Supply 向けには **工場実装済みの Plug & Play 完成品** とする優位性が圧倒的に高い：
1. **箱出し 10 秒の Plug & Play 体験**：主役 `CORE-U` と同じく、はんだ付け不要で手持ちの `QT Py` と `BFF` をパチッと挿すだけ。
2. **ロープロファイルソケットの高さ事故を根絶**：`QT Py`（`H=5.8 mm`）および最背高クラスの `CAN Bus BFF`（`H=7.1 mm`）を標準筐体（上面 `13.40 mm`）へ収めるには **高さ `3.5〜5.0 mm` のロープロファイルソケットが必須**（標準 `8.5 mm` ソケットは `Z = 22.9 mm > 22.0 mm` で天面に衝突）。工場実装ならユーザー誤実装を防げる。
3. **低原価・検査レス（導通確認のみ）**：SMT は `PTC`＋`TVS`＋`LED` 程度、ファームウェア書き込み不要。`100 pcs` ロット原価 **`$3〜$4.5` レンジ** で **`$12〜$16` 程度の完成品アドオン** として成立。

### 4.2 実装 BOM（完成品 PCBA 構成案）
| 品目 | 実装方式 | 数量 | 仕様・選定目安 |
| :--- | :---: | :---: | :--- |
| **PCB（`8858 v0.2`）** | — | 1 | `88.0 × 58.0 mm`, 角 `R = 4.0 mm`, 2 層 1.6 mm, 2×3 背中合わせ面付け対応 |
| **20P Right-Angle Eject Header** | THT 実装 | 1 | `C221002`（`8858 v0.2` 標準そのまま） |
| **1×7P ロープロファイルピンソケット** | THT 実装 | 4 | **高さ `3.5〜5.0 mm` 必須**（SLOT A `QT Py` × 2 ＋ SLOT B `BFF` × 2） |
| **SMD ポリスイッチ (`PTC1`)** | SMT 実装 | 1 | `1206` サイズ、`500 mA` 保持 / `1.0 A` トリップ級 |
| *(推奨)* **SMD TVS ダイオード (`D_TVS`)** | SMT 実装 | 1 | `VBUS` サージ保護（`SMAJ5.0A` / `SMBJ5.0A` 相当、5.5V 動作非干渉確認） |
| *(推奨)* **電源確認 LED (`LED_VBUS` + `R`)** | SMT 実装 | 1 組 | `VBUS` 通電視認用（`0603` 緑 LED ＋ `2.2kΩ` 等） |
| *(任意 DNP)* **I2C プルアップ (`R_SDA`/`R_SCL`)** | SMT DNP | 2 | 標準 DNP（バス側カードでプルアップ前提） |

### 4.3 実寸平面・高さ検証（[qtpy_carrier_2d_layout.png](qtpy_carrier_2d_layout.png)）
- **完全左右対称デュアルスロット配置**：
  - **SLOT A（右：`X = 66.0 mm`）**：`Adafruit QT Py`（`20.8 × 17.8 mm` ＋ USB-C `+1.2 mm` 突出、右 M3 座面まで `+2.1 mm` 余裕）。
  - **SLOT B（左：`X = 22.0 mm`）**：`Adafruit QT Py BFF`（**ミラー 14 ピン配列**、左 M3 座面まで `+2.1 mm` 余裕）。
- **ミラー配列による「交差ゼロ配線」**：
  - 右 `QT Py` の内側列（`5V / GND / 3V / MO / MI / SCK / RX`）と、左 `BFF` の内側列（同じく `5V / GND / 3V / MO / MI / SCK / RX`）が **正面で完全に向かい合う** ため、高速 SPI と電源系が 1 本も交差せず最短直線で繋がる。
- **高さクリアランス（標準筐体上面 `13.40 mm`）**：
  - `5.0 mm` ロープロファイルソケット使用時：
    - `QT Py`（`5.8 mm`）→ 合計 `10.8 mm`（天面余裕 **`+2.6 mm`**）
    - `microSD / Audio BFF`（`5.0 mm`）→ 合計 `10.0 mm`（天面余裕 **`+3.4 mm`**）
    - **`CAN Bus BFF`（`7.1 mm`・最背高クラス）** → 合計 `12.1 mm`（天面余裕 **`+1.3 mm`**、さらに `3.5 mm` ソケットなら **`+2.8 mm`**）
- **余白エリアの配置**：
  - **中央上（`X = 35.5〜57.0, Y = 22.0〜37.8 mm`）**：電源保護（`PTC 500mA`・`TVS`・`VBUS LED`）＋ テストパッド（`VBUS`/`3V3`/`GND`）＋ 安全注記シルク。
  - **左上（`X = 12.5〜33.0, Y = 23.0〜37.8 mm`）**：`20 × 15 mm` ミニユニバーサルエリア。
  - **右上（`X = 61.5〜70.5, Y = 20.8〜43.3 mm`）**：`QT Py` の STEMMA QT ケーブル用 **`23.6 mm` 開放空間**。
  - **両スロット直下**：表面銅箔・配線・ビア全面禁止（Keepout）。

---

## 5. ソフトウェア戦略（Arduino ＋ CircuitPython 両対応）

```python
# adx_qtpy.py — Universal CircuitPython pin mapping for Adafruit QT Py (ADX-BUS-SPEC-v5.0)
import board

ADX_P01 = ADX_AIN  = board.A0
ADX_P02 = ADX_CLK  = board.A1
ADX_P03 = ADX_DE   = board.A2
ADX_P04 = ADX_TX   = board.TX
ADX_P05 = ADX_RX   = board.RX
ADX_P06 = ADX_SCL  = board.SCL
ADX_P07 = ADX_SDA  = board.SDA
ADX_P08 = ADX_CS   = board.A3
ADX_P09 = ADX_MOSI = board.MOSI
ADX_P10 = ADX_MISO = board.MISO
ADX_P11 = ADX_SCK  = board.SCK
```

---

## 6. `OtherBoard` 3 構想の戦略比較と次のチェックリスト

### 6.1 3 構想の位置づけ比較
| 構想書 | 強み | 弱み・割り切り | 最適な出番 |
| :--- | :--- | :--- | :--- |
| **[`Carrier for QT Py + BFF`](qtpy_carrier_concept.md)** *(本構想)* | **`8858 v0.2` 完全無改変・`PTC` 1 本で逆流 0%・BFF フラット展開・Crowd Supply/Mouser/Adafruit 親和性最強** | XIAO 非推奨、日本国内単体入手性が細め | **Crowd Supply 初動アドオン・欧米展開・PIO / Wi-Fi / CAN / SD ブリッジ** |
| **[`XIAO Carrier`](xiao_carrier_concept.md)** | `160 円 CH32X035` 含む最多品種・真っ直ぐ `0°` | 内蔵ダイオード無し（ピッグテール物理ミューテックス割り切り） | 160 円 CH32X035 流通安定後の国内超低コスト入門枠 |
| **[`Pico Carrier`](pico_carrier_concept.md)** | 700〜1,400 円・秋月常時在庫・`Pico 2 W`・自動ダイオード OR | `51 mm` 長のため斜め `48°` or `90°` 横置き | 国内メイカー向け・秋月完結 PIO プローブ |

### 6.2 設計着手前チェックリスト
1. **LCSC 常時在庫 `1×7P` ロープロファイルピンソケット（高 `3.5〜5.0 mm`）の品番確定**
2. **Adafruit 公式 CAD（Eagle / KiCad / STEP）による `QT Py` ＋ 代表 `BFF`（`CAN Bus` / `microSD`）実寸法・ピンミラー方向の最終照合**
3. **実機検証（`QT Py RP2040` ＋ 代表 `BFF`）**：`PTC` 経由での Mode A / B / C 電圧・逆流 0 μA 実測確認
4. **前面プレート設計**：標準（`QT Py` USB-C 単穴）＋ `BFF` 併用版（左窓付き）の 2 種を `build123d` で用意
