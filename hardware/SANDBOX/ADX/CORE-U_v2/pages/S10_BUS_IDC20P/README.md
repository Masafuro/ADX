<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# S10_BUS_IDC20P — ページ設計説明書

- **Page ID**: `S10`
- **状態**: **`Frozen`**（2026-11-30、承認者：`masafuro` / [approval.md](approval.md)）
- **親部品（3M Parent）**: `CN301` — BOOMELE `2.54-2*10PStraight Header`（LCSC: [`C9039`](https://jlcpcb.com/parts/componentSearch?searchTxt=C9039)、SCH 20p / PCB 20p、THT 2.54mm 2×10P ラッチ付きエジェクトヘッダ、`3A/pin`、`-55〜+105℃`）
- **付随 2 端子部品**: 0 点（純粋なバックプレーンコネクタページ。`VBUS_PROT` 保護は凍結済 `S07`、`P03` プルダウン・`P06/P07` プルアップは `ADX-BUS-SPEC-v5.0` 準拠で拡張 CARD 側要件）
- **関連成果物**:
  - 回路図 PNG: [schematic.png](schematic.png)
  - 宣言的 SSOT: [sheet.json](sheet.json)
  - 独立 PDF・規格監査: [audit.md](audit.md)（判定：**`PASS WITH NOTES`**、FAIL 0 件 / WARN 4 件 / NOTE 4 件）
  - DRC / ネットリスト / BOM: [drc.json](drc.json)（エラー 0・浮きピン 0・グリッド警告 0・単独境界 NetPort 11 本由来の想定 `SHOWDANDLING` 11 件のみ） / [netlist_verify.json](netlist_verify.json)（13/13 完全一致） / [bom.csv](bom.csv)

---

## 1. 全体位置づけ・3 Mode 挙動

`S10_BUS_IDC20P` は、ADX CORE-U v2 と各種拡張 CARD（絶縁 RS-485 / 絶縁 24V 電源 / センサ / アクチュエータ等）を接続する **`ADX-BUS-SPEC-v5.0`**（[docs/spec/ADX_PINOUT.md](../../../../../docs/spec/ADX_PINOUT.md)）準拠の 20P ラッチ付き THT エジェクトヘッダ（`CN301`）ページです。

- **`ADX-BUS-SPEC-v5.0` 完全準拠（旧 `v4.x` からの破壊的改訂反映）**:
  - 旧 `S00 (UPDI)` を 20P バスから完全排除し、HV 書込み線をリボンケーブルへ一切露出しません。
  - `Pins 1, 3, 5` を連続 `GND` として `Pin 2 (P01 AIN)` と `Pin 4 (P02 EXTCLK)` を両側コプレーナガードし、`Pin 6` に RS-485 ハード方向制御専用 `P03 (UART_DE / XDIR)` を配置、`Pins 11, 16` を I2C/SPI/VBUS 間のシールド・短絡防護壁としています。
- **高信頼 4 並列電源・5 並列 GND ＆ 耐振動ラッチ**:
  - `C9039` は `3 A/pin`・`-55〜+105℃` 定格のロックラッチ付き THT コネクタであり、`VBUS_PROT` 4 ピン並列（定格計 `12 A` に対し最大 `2.0 A` 連続＝`0.50 A/pin`、`16.7%` 利用率）と `GND` 5 ピン並列により、接触抵抗往復 `≤ 9.0 mΩ`・`2 A` 時電圧降下 `≤ 18 mV`・損失 `≤ 36 mW` の極めて低い損失と高い耐振動性を実現します。

| 運用モード | `VBUS_PROT` (Pins 17–20) の向き | 信号ピン (`P01`–`P11`) 挙動 | 保護・熱マージン |
| :--- | :--- | :--- | :--- |
| **Mode 1**（フィールド・外部 CARD 給電、`+85℃`） | **受電（CARD → CORE-U）** `4.5〜5.5V` | フィールド制御（RS-485 / I2C / SPI / AIN 等） | `S07 D103 (SMF12A)` でサージ保護、`S01 U101` 逆流阻止により `VBUS_ISENSE ≈ 0 mA`。`-55〜+105℃` で **`+20℃` マージン**。 |
| **Mode 2**（ベンチ・USB-POW 単独給電） | **給電出力（CORE-U → CARD）** 最大 `2.0A` | 同上（`S01` eFuse `2.78A` 電流制限下） | `0.50 A/pin`（定格 `3 A/pin` の `16.7%`）、損失 `≤ 36 mW`。 |
| **Mode 3**（PC デバッグ・USB-COM 接続） | **給電出力（CORE-U → CARD）** 最大 `2.0A` | `AI-Firmata` / スケッチによるリアルタイム制御・検証 | 同上。`UPDI` はオンボード隔離済のためバス側と完全無干渉。 |

---

## 2. MCU・他ページ相互作用（NetPort ＆ 電源契約）

| NetPort / Flag | ネット名 | 方向 | 接続先ページ（契約相手） | 電気的仕様・注意事項 |
| :--- | :--- | :-: | :--- | :--- |
| `P_ADX_P01_AIN` | `ADX_P01_AIN` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PA6`) | `ADC0 AIN6` / `DAC0 OUT`。Pin 1 & 3 `GND` コプレーナガード。 |
| `P_ADX_P02_CLK` | `ADX_P02_CLK` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PA3`) | `EXTCLK` / `TCB1 WO`。Pin 3 & 5 `GND` ガード。 |
| `P_ADX_P03_DE` | `ADX_P03_DE` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PA4`) | `USART0 XDIR (Alt)`。**RS-485 CARD 側で `10k–100kΩ` プルダウン必須**。 |
| `P_ADX_P04_TX` | `ADX_P04_TX` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PA1`) | `USART0 TxD (Alt)`（3 線フィールド UART）。 |
| `P_ADX_P05_RX` | `ADX_P05_RX` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PA2`) | `USART0 RxD (Alt)`（LIN / Break / Wake 対応）。 |
| `P_ADX_P06_SCL` | `ADX_P06_SCL` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PB0`) | `TWI0 SCL (Def)`。I2C プルアップ抵抗は CARD / バス側実装。 |
| `P_ADX_P07_SDA` | `ADX_P07_SDA` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PB1`) | `TWI0 SDA (Def)`。同上。 |
| `P_ADX_P08_CS` | `ADX_P08_CS` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PC3`) | `SPI0 SS (Alt)`（Active LOW）。 |
| `P_ADX_P09_MOSI` | `ADX_P09_MOSI` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PC2`) | `SPI0 MOSI (Alt)`。 |
| `P_ADX_P10_MISO` | `ADX_P10_MISO` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PC1`) | `SPI0 MISO (Alt)`。 |
| `P_ADX_P11_SCK` | `ADX_P11_SCK` | **`BI`** | `S09_MCU_ATTINY1616` (`BI`, Frozen / `PC0`) | `SPI0 SCK (Alt)`。 |
| `F_VBUS_PROT_CN` | `VBUS_PROT` | Global | `S07_LDO_TPS70933` (Frozen), `S08_SENSE_TP181A2` (Frozen), `S11`/`S13` | `4.5〜5.5V` 双方向幹線（Pins 17–20 並列、`2×2` ベタ銅接続）。 |
| `F_GND_CN_*` (×3) | `GND` | Global | 全ページ共通 | 基準グラウンド・シールド（Pins 1, 3, 5, 11, 16）。 |

---

## 3. 親部品 `CN301`（`C9039`）全 20 ピンの役割と接続根拠

根拠原本：[C9039_2.54-2_10PStraight_Header.pdf](../../../CORE-U/parts_db/datasheets/C9039_2.54-2_10PStraight_Header.pdf) および [ADX_PINOUT.md](../../../../../docs/spec/ADX_PINOUT.md) (`ADX-BUS-SPEC-v5.0`)

| IDC Pin | 接続ネット | `ADX-BUS v5.0` 論理 ID | 役割・シールド構造 |
| :-: | :--- | :--- | :--- |
| **1** | `GND` | `GND` | ケーブル外縁 ESD ガード ＆ `P01` ガード ① |
| **2** | `ADX_P01_AIN` | `P01 (AIN)` | アナログ入力 / DAC 出力（Pin 1 & 3 GND で両側ガード、`UPDI` 非露出） |
| **3** | `GND` | `GND` | `P01` ガード ② ＆ `P02` ガード ① |
| **4** | `ADX_P02_CLK` | `P02 (EXTCLK)` | 外部クロック / PWM / 汎用 I/O（Pin 3 & 5 GND で両側ガード） |
| **5** | `GND` | `GND` | `P02` ガード ② ＆ UART 側シールド |
| **6** | `ADX_P03_DE` | `P03 (UART_DE)` | RS-485 方向制御 (`USART0 XDIR`) / 汎用 I/O（CARD 側 `10k–100kΩ` PD 必須） |
| **7** | `ADX_P04_TX` | `P04 (UART_TX)` | フィールド UART 送信 (`PA1`) |
| **8** | `ADX_P05_RX` | `P05 (UART_RX)` | フィールド UART 受信 (`PA2`, 非同期ウェイク対応) |
| **9** | `ADX_P06_SCL` | `P06 (I2C_SCL)` | I2C クロック (`PB0`) |
| **10** | `ADX_P07_SDA` | `P07 (I2C_SDA)` | I2C データ (`PB1`) |
| **11** | `GND` | `GND` | バス中央 I2C / SPI シールドバリア |
| **12** | `ADX_P08_CS` | `P08 (SPI_CS)` | SPI チップセレクト (`PC3`) |
| **13** | `ADX_P09_MOSI` | `P09 (SPI_MOSI)` | SPI MOSI (`PC2`) |
| **14** | `ADX_P10_MISO` | `P10 (SPI_MISO)` | SPI MISO (`PC1`) |
| **15** | `ADX_P11_SCK` | `P11 (SPI_SCK)` | SPI SCK (`PC0`) |
| **16** | `GND` | `GND` | `VBUS_PROT` 隣接短絡防護バリア壁 |
| **17** | `VBUS_PROT` | `VBUS` | 双方向システム幹線 `4.5〜5.5V`（4 ピン並列 ①） |
| **18** | `VBUS_PROT` | `VBUS` | 双方向システム幹線 `4.5〜5.5V`（4 ピン並列 ②） |
| **19** | `VBUS_PROT` | `VBUS` | 双方向システム幹線 `4.5〜5.5V`（4 ピン並列 ③） |
| **20** | `VBUS_PROT` | `VBUS` | 双方向システム幹線 `4.5〜5.5V`（4 ピン並列 ④） |

---

## 4. ページ内パーツ一覧（BOM 根拠・JLCPCB / 原本 PDF リンク）

在庫・単価スナップショット出典：`parts.sqlite`（`stock_history`, 2026-11-29 取得）。

| Ref | Qty | MPN（メーカー） | LCSC / JLCPCB | クラス | 主要定格（原本 PDF 根拠） | 在庫 | 単価 (100pc) | 原本 PDF |
| :--- | :-: | :--- | :--- | :-: | :--- | --: | --: | :--- |
| **`CN301`** | 1 | `2.54-2*10PStraight Header` (BOOMELE) | [`C9039`](https://jlcpcb.com/parts/componentSearch?searchTxt=C9039) | Extended | 2.54mm 2×10P THT 牛角エジェクトヘッダ, `3A/pin`, `≤20mΩ`, `550V AC`, `-55〜+105℃`, PBT UL94V-0 (`+220℃ 10s max`) | 25,943 | \$0.2981 | [PDF](../../../CORE-U/parts_db/datasheets/C9039_2.54-2_10PStraight_Header.pdf) |

- **ページ合計部品点数**: 1 点（ユニーク 1 品番、100 台時パーツ単価計 **\$0.2981/台**）。

---

## 5. 独立監査所見 ＆ 将来 PCB・PCBA 製造への申し送り

独立 PDF・規格監査（[audit.md](audit.md)）にて **全 20 ピン配列・`ADX-BUS-SPEC-v5.0` 準拠・電気／温度マージン・BOM/Netlist/DRC すべて `FAIL 0 件`**（総合判定 **`PASS WITH NOTES`**）となりました。以下の重要事項を PCB / PCBA フェーズへ引き継ぎます。

1. **[最優先・PCBA 工程（監査 WARN-1）] `PBT UL94V-0`（`+220℃, 10s max`）の鉛フリーはんだ管理**:
   - `C9039` はリフロー投入厳禁。**ポストリフロー THT 選択／手はんだ専用（短時間接触 `≤ 2–3s/pin`）** として PCBA 指示書に明記すること。
2. **[最優先・PCB フットプリント（監査 WARN-2）] ドリル径 `1.05–1.10 mm` ＆ キー溝（`-Y`）確認**:
   - `0.64 ± 0.05 mm` 角ピン（最大対角 `0.976 mm`）が JLCPCB 穴径公差（`-0.08 mm`）で干渉しないよう、EasyEDA フットプリント `IDC-TH_HORNBUCKLE-2.54MM-20` の仕上り穴径を **`1.05–1.10 mm`**（`8858` §3 準拠）へ確認・調整すること。
   - 2D/3D ビューで Pin 1 = `(32.57, 49.73) mm`、**Center Key Notch が `-Y`（Odd ピン列側）** を向いていることを必ず実視確認すること。
3. **[PCB 銅面・シルク・機械クリアランス（監査 WARN-3 / WARN-4）]**:
   - Pins `17–20 (VBUS_PROT)` は `2×2` ベタ銅面＋複数ビアで結合し、`S07 D103 (SMF12A)` を `CN301` 近傍へ配置。
   - 旧 `v4.x` 誤挿し防止のため **`ADX-BUS v5.0`** シルクを大きく印字すること（未嵌合時は ESD 対策順守）。
   - 原本図面のラッチ高さ表記に矛盾（`21.60mm` vs `28.0 ± 1.0mm`）があるため、筐体・スタック設計時は実物サンプルを実測し、ラッチ開時スイング幅 `~59.3 mm`（`X = 14.3–73.7 mm`）をキープアウトとすること。
