<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 (rev2) コンセプト書
(ADX CORE-CX5 rev2 Hardware Concept & Revival Proposal)

- **ステータス**: DRAFT（コンセプト策定・設計要件整理）
- **対象ボード**: **`ADX CORE-CX5` (rev2)** — *Ultra-Low-Cost 32-bit RISC-V Experimental Core*
- **最終更新**: 2026-12-20
- **グレード分類**: **Standard Grade（無印・民生温度グレード）**（[命名規則](../../../docs/ja/hardware_naming_rules.md)）
- **準拠規格（SSOT）**:
  - 外形・機構: [8858 Form Factor 仕様書 (`v0.2`)](../../../docs/ja/8858_formfactor.md)
  - 共通拡張バス: [`ADX-BUS-SPEC-v5.0`](../../../docs/spec/ADX_PINOUT.md)
  - MCU マッピング: [`docs/spec/mcu_mapping/ch32x035.md`](../../../docs/spec/mcu_mapping/ch32x035.md)
  - シルク・タイポグラフィ: [PCB タイポグラフィルール (`v1.0`)](../../../docs/ja/pcb_typography_rules.md)
- **前身・参照資産**:
  - 旧構想書: [`hardware/CORE-CX5/concept.md`](../concept.md)（`8748` / `v4.1` 時代）
  - 旧ピン検討書: [`hardware/CORE-CX5/rev1/pinout_study.md`](../rev1/pinout_study.md)

---

## 1. 背景と復活の狙い

当初、新しい実験用 CORE として「生基板＋手はんだ（びんぼうでいいのスタイル）」も検討したが、旗艦機 **`CORE-U`** がすでにある現在、**「USB ブリッジを外付け・手はんだ化して安っぽくする」のではなく、「PCBA で水晶レス・1チップ化の極限まで原価を下げた 32-bit RISC-V 実験・バラ撒き機」** を復活させる方が合理的かつ ADX 全体と美しく噛み合うという結論に至った。

そこで、旧 `CORE-CX5`（2026-11 構想）をベースに、最新の **`8858 Form Factor v0.2`** と **`ADX-BUS-SPEC-v5.0`** へ刷新し、**`CORE-CX5 rev2`** として再起動する。

### 1.1 `CORE-U`（旗艦）との明確な役割分担

| 観点 | **`ADX CORE-U` (v3 / v4)** — 旗艦 | **`ADX CORE-CX5` (rev2)** — 爆安実験機 |
| :--- | :--- | :--- |
| **役割** | 蓋を閉じて運用する Open Control 実証機（MCP / 自己復旧 / 計測） | **数を並べる・気兼ねなく試す爆安 32-bit 実験機** |
| **MCU** | `ATtiny1616`（16KB / 2KB, 8-bit AVR） | **`CH32X035G8U6`**（62KB / 20KB, 32-bit RISC-V 48MHz） |
| **USB 構成** | デュアル Type-C（`CH342K` 物理分離 2ch） | **デュアル Type-C**（**MCU 内蔵 USB PHY 直結**、`CH342K` 全廃） |
| **水晶発振子** | 不要 | **不要**（内蔵 48MHz HSI・自動トリミング） |
| **書込・復旧** | ボタンレス自動復旧（`CH0` UPDI ＋ `CH1` UART） | **前面 `BOOT` / `RESET` ボタン** ＋ UF2 / ROM ISP ＋ オンボード SDI パッド |
| **電源保護・計測** | `TPS259470` eFuse ＋ **`VBUS / IBUS` 計測** | **`CH217K` クラス**（`5V / 2A` 過電流保護・計測なし） |
| **耐熱グレード** | `-40℃〜+105℃` 志向 | **オミット（民生グレード・JLCPCB Basic 優先）** |

> **ポイント**: かつて `CORE-CX5` がアーカイブされた最大理由（**「蓋を閉じたまま書込〜デバッグする旗艦 UX には BOOT ボタンが邪魔」**）は、旗艦の座を `CORE-U` に譲った今、**「実験機なら前面に押しやすい `BOOT` / `RESET` ボタンを出せば十分」** と割り切ることで完全に解消される。

---

## 2. コア設計方針（rev2 の 5 本柱）

1. **MCU は `CH32X035G8U6`（QFN-28）— 入手性 × 水晶不要 × 最安**
   - JLCPCB / LCSC にて **`C7437027`**（実在庫 約 4,600 個規模、100 個時 `~$0.31` 目安）。
   - 外付けクリスタル・USB-UART ブリッジ IC を丸ごと全廃できるため、**1 枚あたりの BOM 点数と原価を最小化**できる。
   - Flash 62KB / SRAM 20KB / 全 GPIO 5V トレラント / 3.3V ネイティブ動作。
   - *(参考比較：`CH32V203C8T6` は在庫 ~1 万個・144MHz・ハード I2C と魅力的だが外付け水晶推奨のため見送り。`CH32X035C8T6` は在庫 ~500 個規模のため入手性で見送り。)*
2. **デュアル Type-C 2 ポート構成の堅持 ＋ `5V / 2A`（10W）出力**
   - **通信専用 `USB-COM`（16P Type-C）**: `PC16 (D-)`, `PC17 (D+)` 直結。**`VBUS` は完全未接続（N.C.）** とし、PC ポートへの逆流破損リスクを物理的にゼロにする（旧 `CORE-CX5` の思想を継承）。
   - **電源専用 `USB-POW`（6P Type-C）**: 大電流給電専用。低コスト電流制限スイッチ（第一候補：**WCH `CH217K`**、SOT-23-6、`0.4A〜2.7A` 可変、`Rds(on) ~70mΩ`）を経由し、**`5V / 2A` 連続** で `VBUS`（IDC Pins 17–20）へ供給する。
3. **耐熱要件のオミット（徹底したコストダウン）**
   - 工業用 `-40℃〜+105℃` 縛りを外し、**民生温度グレード** の **JLCPCB Basic パーツ** を最優先で採用する。
   - `VBUS / IBUS` 計測回路や高価な eFuse（`TPS259470`）は搭載しない。
4. **`8858 Form Factor v0.2` ＆ `ADX-BUS-SPEC-v5.0` 完全準拠**
   - 外形 `88.0 × 58.0 mm`、四隅 **`R = 4.0 mm` フィレット**、M3 ピッチ `76.0 × 46.0 mm`（`Φ7.0 mm` ワッシャ円シルク）。
   - 20P **Right-Angle ラッチ付き Eject Header**（基準品 `C221002`、`(44.0, 47.0) mm`, `180°`）。
   - 標準スロットイン筐体（`96 × 90 × H24 mm`）へそのまま収容可能（前面 Type-C 突き出し `+1.0〜+1.5 mm` 基準）。
   - [PCB タイポグラフィルール (`v1.0`)](../../../docs/ja/pcb_typography_rules.md)（4 段階フォント・90° 縦書きピン表・`FAB ID ZONE`・ベンダー中立 DFM）を適用。
5. **書込・デバッグ線のバス非露出（Core 側自己完結）**
   - 旧 `rev1` では 20P IDC の Pins 2 & 5 に出していた `SWDIO (PC18)` / `SWCLK (PC19)` を、`ADX-BUS-SPEC-v5.0` に従い **バスから完全に切り離す**。
   - 基板上に **オンボード 2-wire SDI テストパッド / デバッグヘッダ** を配置し、WCH-LinkE を直接当てて製造検査・生書き換え・ハードウェアデバッグを行う。
   - これにより、20P バスの **`P01`〜`P11` 全 11 ピン** が制約ゼロで開放され、Card 側の `0Ω` DNP 制約も消滅する。

---

## 3. ベースライン仕様案

| 項目 | `CORE-CX5 rev2` 仕様案 | 備考 |
| :--- | :--- | :--- |
| **フォームファクタ** | **`8858 Form Factor v0.2`** | `88.0 × 58.0 mm`, `R=4.0 mm`, 板厚 `1.6 mm` |
| **拡張バス** | **`ADX-BUS-SPEC-v5.0`** | Right-Angle 20P IDC (`C221002`), シルクに `ADX-BUS v5.0` 明記 |
| **メイン MCU** | WCH **`CH32X035G8U6`** (QFN-28) | LCSC `C7437027`（在庫優先選定）, 32-bit RISC-V4C, 48MHz, 62KB / 20KB |
| **クロック源** | 内蔵 48MHz HSI（自動トリミング） | **外付け水晶なし** |
| **USB ポート** | **デュアル Type-C**（`USB-COM` 16P ＋ `USB-POW` 6P） | `USB-COM` は `VBUS` N.C.、`USB-POW` は `5V / 2A` 給電専用 |
| **電源保護** | **`CH217K`**（第一候補）or `SY6280` 系 ＋ 電源 SW (`EN#`) | `VBUS` 規格範囲 **`4.5V〜5.5V` (`5V ±10%`)**、放熱ベタ必須 |
| **3.3V 電源** | 民生グレード 3.3V LDO（`VBUS` 受電 PoL） | `≥10V` 耐圧推奨（ホットプラグリンギング対策） |
| **I2C 方式** | 高速 GPIO ソフトウェア I2C (`PB8` / `PB9`) | QFN-28 ピン制約およびシリコンエラッタ回避 |
| **書込・保守** | ① オンボード 2-wire SDI (`PC18`/`PC19`)<br>② UF2 ブートローダ（`PC0` `BOOT` ボタン）<br>③ WCH ROM ISP 復旧（`PC17` プルアップ） | バス非露出・工場検査＆開発両対応 |
| **UI / 操作** | 前面配置：`POW_SW`、`BOOT`、`RESET`、`PWR`＋`USER` LED×2 | 実験時の操作性重視 |
| **温度グレード** | 民生グレード（耐熱規定オミット） | Basic パーツ優先で BOM コスト最小化 |
| **コスト目標** | **旧 `rev1` 試算（100 枚時 `\$2.69/枚` 送料込）と同等〜以下** | 詳細 BOM 確定後に JLCPCB 再見積もり |

---

## 4. `ADX-BUS-SPEC-v5.0` ピンマッピング（`rev2` 基準）

SSOT [`docs/spec/mcu_mapping/ch32x035.md`](../../../docs/spec/mcu_mapping/ch32x035.md) に準拠する（旧 `rev1` の `v4.0` マッピングとは **Pins 3–6 が非互換**）。

| IDC Pin | 論理 ID | バス機能 | CH32X035 Pin | QFN-28 | 備考 |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **1, 3, 5, 11, 16** | **GND** | — | EPAD (GND) | Pin 0 | コプレーナシールド・VBUS 防火壁 |
| **2** | **`P01`** | `AIN` | `PA1` | Pin 6 | `ADC1_IN1`（両側 GND ガード） |
| **4** | **`P02`** | `EXTCLK` | `PA2` | Pin 7 | `TIM2_CH3` / `ADC1_IN2`（`v5.0` で SWCLK から解放） |
| **6** | **`P03`** | `UART_DE` | `PB12` | Pin 23 | GPIO `TC` 割込制御（RS-485 Card 側 PD 必須） |
| **7** | **`P04`** | `UART_TX` | `PB10` | Pin 21 | `USART1_TX` |
| **8** | **`P05`** | `UART_RX` | `PB11` | Pin 22 | `USART1_RX` |
| **9** | **`P06`** | `I2C_SCL` | `PB8` | Pin 19 | 高速ソフト Open-Drain I2C |
| **10** | **`P07`** | `I2C_SDA` | `PB9` | Pin 20 | 高速ソフト Open-Drain I2C |
| **12** | **`P08`** | `SPI_CS` | `PA4` | Pin 9 | `SPI1_NSS` / `ADC1_IN4` |
| **13** | **`P09`** | `SPI_MOSI` | `PA7` | Pin 12 | `SPI1_MOSI` / `ADC1_IN7` |
| **14** | **`P10`** | `SPI_MISO` | `PA6` | Pin 11 | `SPI1_MISO` / `ADC1_IN6` |
| **15** | **`P11`** | `SPI_SCK` | `PA5` | Pin 10 | `SPI1_SCK` / `ADC1_IN5` |
| **17–20** | **VBUS** | — | `VBUS` | — | `4.5〜5.5V`, `2A` 連続（`2×2` ベタ銅箔） |

---

## 5. 設計着手前に詰めるべきオープン論点（Open Issues）

1. **`USB-COM` 給電仕様の SSOT 整合**：
   - 本 `rev2` 構想および旧 [`concept.md`](../concept.md) は **`USB-COM` 16P の `VBUS` 完全未接続（N.C.）** 方針。
   - 一方、[`docs/spec/mcu_mapping/ch32x035.md`](../../../docs/spec/mcu_mapping/ch32x035.md) Section 5 には「500mA PTC + SBD 経由で 3.3V LDO へ接続」の記述が残っているため、設計凍結時に `ch32x035.md` 側を `rev2` 方針へ整合させる。
2. **`CH217K` の逆流阻止・熱設計検証**：
   - 電源制限スイッチ `CH217K` はシャットダウン時逆流阻止を持つが、**`EN# = LOW`（オン）状態で Power CARD 等から `VBUS` 側電圧が上昇した際の逆流挙動**をデータシートで確認する（必要に応じて保護方式を調整）。
   - `2A` 連続通電時の損失は約 `0.28W`（`Rds(on) 70mΩ × 2²`）となるため、SOT-23-6 周囲の銅箔放熱面積・熱上昇を検証する。
3. **予備 GPIO / オンボード SDI の引き出し形式**：
   - 余剰ピン（`PA0`, `PA3`, `PB0`, `PB3`, `PB4`, `PC14`, `PC15`）を **実験用の 2.54mm 予備ピン列（テストパッド含む）** として出すか、シンプルに最小構成（シルク＆余白重視）に留めるか決定する。
   - オンボード SDI（`PC18`, `PC19`, `3V3`, `GND`）を **ポゴピン用パッド** にするか、**2.54mm 3〜4P ヘッダ（DNP/スルーホール）** にするか決定する。
4. **前面 `66.0 mm` I/O Edge の配置と標準筐体フロントプレート**：
   - `USB-POW` (6P) ＋ `USB-COM` (16P) ＋ `POW_SW` ＋ `BOOT` / `RESET` ボタンの横並びクリアランス確認と、`build123d` 用フロントプレート定義。
5. **`USB-COM` `CC1/CC2` と `ROM BOOT` (`PC17`) の細部**：
   - `USB-COM` の `VBUS` が N.C. でもホスト（PC/スマホ）に正しく接続認識されるよう、`CC1/CC2` の `5.1kΩ Rd` と `D+` プルアップ条件（`CH32X035` 内蔵プルアップ＋ROM ISP 進入時の `PC17` 強制プルアップ回路）をデータシート V2.2 で最終確認する。
   - 既存 `CORE-CX5` の `rev1` 回路・ネットリストからの差分流用可否を確認する。
6. **ロードマップ上の優先度確認**：
   - [LINEUP.md](../../LINEUP.md) の SKU 統制ルールを踏まえ、`CORE-U v4` / `5V Drive I/O CARD` に対する試作タイミングを決定する。

---

## 6. 次のステップ

1. 上記オープン論点（特に `予備 GPIO` と `SDI 引き出し形式`・`CH217K` データシート確認）を確定し、`spec_proposal.md` へ落とす。
2. 必要なら [`docs/spec/mcu_mapping/ch32x035.md`](../../../docs/spec/mcu_mapping/ch32x035.md) Section 5 と [`hardware/CORE-CX5/concept.md`](../concept.md) を `rev2` 方針へ更新する。
3. EasyEDA Pro の `ADX Reference CARD v1`（`8858 v0.2` テンプレート）をベースに回路図・PCB レイアウトを起こし、JLCPCB PCBA コストを再試算する。
