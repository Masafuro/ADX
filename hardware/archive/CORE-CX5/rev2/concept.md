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
| **書込・復旧** | ボタンレス自動復旧（`CH0` UPDI ＋ `CH1` UART） | **前面 `UF2 BOOT` (`PC0`) ＋ `ROM ISP BOOT` (`PC17`)** ＋ オンボード `1×4P` SDI ヘッダ（`POW_SW` リセット兼用） |
| **電源保護・計測** | `TPS259470` eFuse ＋ **`VBUS / IBUS` 計測** | **`SY6280AAAC`**（`5V / 2A` 過電流保護・逆流阻止・計測なし） |
| **3.3V LDO** | `TPS70933DBVR`（30V 高耐圧） | **`ME6211C33M5G-N`**（最安・超低ドロップアウト・6V 耐圧） |
| **耐熱グレード** | `-40℃〜+105℃` 志向 | **オミット（民生グレード・入手性＆最安優先）** |

> **ポイント**: かつて `CORE-CX5` がアーカイブされた最大理由（**「蓋を閉じたまま書込〜デバッグする旗艦 UX には BOOT ボタンが邪魔」**）は、旗艦の座を `CORE-U` に譲った今、**「実験機なら前面に押しやすい `BOOT` ボタンを出せば十分」** と割り切ることで完全に解消される。また QFN-28 には専用ハードウェア `RST` ピンが存在しないため、`RESET` ボタンは廃止して `POW_SW`（OFF→ON）兼用とする。

---

## 2. コア設計方針（rev2 の 5 本柱）

1. **MCU は `CH32X035G8U6`（QFN-28）— 入手性 × 水晶不要 × 最安**
   - JLCPCB / LCSC にて **`C7437027`**（実在庫 約 4,560 個、100 個時 `\$0.3094`）。
   - 外付けクリスタル・USB-UART ブリッジ IC を丸ごと全廃できるため、**1 枚あたりの BOM 点数と原価を最小化**できる。
   - Flash 62KB / SRAM 20KB / **3.3V ネイティブ動作（非 5V トレラント：`VIN` 絶対最大 `-0.3〜VDD+0.3V`）**。
   - *(データシート V2.2 検疫済事項：QFN-28 にはハードウェア `RST` ピン不在〔`PC3` の `RST` は QSOP28/TSSOP20 のみ〕、USB/PD 使用時 `VDD = 3.0〜5.3V`、48MHz 全 ON 時 `4.2mA` typ、`PB1/PB5` 内部短絡は N.C.、ロット末尾 5 桁目=`0` の `I2C`・`ADC ch3/7/11/15` 制約に留意。)*
   - *(参考比較：`CH32V203C8T6` は在庫 ~1 万個・144MHz・ハード I2C と魅力的だが外付け水晶推奨のため見送り。`CH32X035C8T6` は在庫 ~500 個規模のため入手性で見送り。)*
2. **デュアル Type-C 2 ポート構成の堅持 ＋ `5V / 2A`（10W）出力**
   - **通信専用 `USB-COM`（16P Type-C）**: `PC16 (D-)`, `PC17 (D+)` 直結。**`USB_COM_VBUS` は本体電源（`5V / 3.3V`）とは完全絶縁**し、**`USBLC6-2SC6 Pin 5`（＋直近 `100nF`）の ESD 基準レールのみに接続**することで、PC 逆流リスク物理ゼロと正規 ESD 保護を両立する（`CORE-U_v3` と同方式）。
   - **電源専用 `USB-POW`（6P Type-C）**: 大電流給電専用。高在庫・低損失のハイサイド電源スイッチ **`SY6280AAAC`**（`C207620`、SOT-23-5、在庫 約 56,810 個、100 個時 `\$0.0681`、連続 `2A`、`Rds(on) 63mΩ`、`Reverse current blocking`、Active High `EN`）を経由し、**`5V / 2A` 連続** で `VBUS`（IDC Pins 17–20）へ供給する。
   - *(旧案の `CH217K` [`C7462749`] は JLCPCB 在庫 0・製造終了のため不採用。)*
3. **耐熱要件オミット ＆ 最安構成（入手性優先）**
   - 工業用 `-40℃〜+105℃` 縛りを外し、**民生温度グレード** かつ高在庫・最安部品（3.3V LDO は **`ME6211C33M5G-N`** [`C82942`]、在庫 約 193,020 個、100 個時 `\$0.0421`）を採用する。
   - `VBUS / IBUS` 計測回路や高価な eFuse（`TPS259470`）、ハードウェア `RESET` ボタン（QFN-28 非対応のため `POW_SW` 兼用）は搭載しない。
4. **`8858 Form Factor v0.2` ＆ `ADX-BUS-SPEC-v5.0` 完全準拠（安価 Box Header 採用）**
   - 外形 `88.0 × 58.0 mm`、四隅 **`R = 4.0 mm` フィレット**、M3 ピッチ `76.0 × 46.0 mm`（`Φ7.0 mm` ワッシャ円シルク）。
   - 20P **Right-Angle Box Header**（**`C9144`**, BOOMELE `2.54-2*10PBent Header`, ラッチなし, 在庫 9,003, `\$0.1761@100`, **`C221002` と全 20 ピン座標 0.000mm 一致**）を `(44.0, 47.0) mm`, `180°` に配置。
   - 標準スロットイン筐体（`96 × 90 × H24 mm`）へ余裕収容（高さ `9.0 mm`・リード突出 `3.2 mm`・前面 Type-C 突き出し `+1.0〜+1.5 mm` 基準）。
   - [PCB タイポグラフィルール (`v1.0`)](../../../docs/ja/pcb_typography_rules.md)（4 段階フォント・90° 縦書きピン表・`FAB ID ZONE`・ベンダー中立 DFM）を適用。
5. **書込・デバッグ線のバス非露出（OSP 対応 `1×4P` ピンヘッダ）**
   - 旧 `rev1` では 20P IDC の Pins 2 & 5 に出していた `SWDIO (PC18)` / `SWCLK (PC19)` を、`ADX-BUS-SPEC-v5.0` に従い **バスから完全に切り離す**。
   - **OSP 実装のためむき出しテストパッドは廃止**し、オンボード **`2.54mm 1×4P` ストレートピンヘッダ（`C2905435`）**（`3V3 / GND / SWDIO / SWCLK`）を搭載して WCH-LinkE を直接接続できるようにする。
   - これにより、20P バスの **`P01`〜`P11` 全 11 ピン** が制約ゼロで開放され、Card 側の `0Ω` DNP 制約も消滅する。余剰 GPIO は N.C. とする。

---

## 3. ベースライン仕様案

| 項目 | `CORE-CX5 rev2` 仕様案 | 備考 |
| :--- | :--- | :--- |
| **フォームファクタ** | **`8858 Form Factor v0.2`** | `88.0 × 58.0 mm`, `R=4.0 mm`, 板厚 `1.6 mm` |
| **拡張バス** | **`ADX-BUS-SPEC-v5.0`** | Right-Angle 20P Box Header **`C9144`**, シルクに `ADX-BUS v5.0` 明記 |
| **メイン MCU** | WCH **`CH32X035G8U6`** (QFN-28) | LCSC `C7437027`（在庫優先選定）, 32-bit RISC-V4C, 48MHz, 62KB / 20KB |
| **クロック源** | 内蔵 48MHz HSI（自動トリミング） | **外付け水晶なし** |
| **USB ポート** | **デュアル Type-C**（`USB-COM` 16P ＋ `USB-POW` 6P） | `USB_COM_VBUS` は `USBLC6 Pin 5` のみ接続、`USB-POW` は `5V / 2A` 給電専用 |
| **電源保護** | **`SY6280AAAC`** (`C207620`) ＋ 電源 SW (`EN` Active High) | `VBUS` 規格 **`4.5V〜5.5V`**, `2A` 連続, `63mΩ`, 逆流阻止, 放熱ベタ必須 |
| **3.3V 電源** | **`ME6211C33M5G-N`** (`C82942`) (`VBUS` 受電 PoL) | `3.3V/500mA`, `120mV@100mA`, 入力定格 **`6V`**（スパイク留意・最安優先） |
| **I2C 方式** | 高速 GPIO ソフトウェア I2C (`PB8` / `PB9`) | QFN-28 ピン制約およびシリコンエラッタ回避 |
| **書込・保守** | ① オンボード **`1×4P` SDI ヘッダ** (`C2905435`: `3V3/GND/DIO/DCK`)<br>② **`UF2 BOOT`** ボタン (`PC0`, `C720474`)<br>③ **`ROM ISP BOOT`** ボタン (`PC17`, `C720474` + `1kΩ`) | バス非露出・OSP 対策済・文鎮化完全防止（同一 SW × 2 で追加フィーダ費 `\$0`） |
| **UI / 操作** | 前面配置：`POW_SW`（**`RESET` 兼用**）、`UF2 BOOT`、`ROM BOOT`、`PWR`＋`USER` LED×2 | QFN-28 に `NRST` 不在のため `RESET` SW 廃止 |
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
| **13** | **`P09`** | `SPI_MOSI` | `PA7` | Pin 12 | `SPI1_MOSI`（※`ADC1_IN7` は注3ロット制約に注意） |
| **14** | **`P10`** | `SPI_MISO` | `PA6` | Pin 11 | `SPI1_MISO` / `ADC1_IN6` |
| **15** | **`P11`** | `SPI_SCK` | `PA5` | Pin 10 | `SPI1_SCK` / `ADC1_IN5` |
| **17–20** | **VBUS** | — | `VBUS` | — | `4.5〜5.5V`, `2A` 連続（`2×2` ベタ銅箔） |

---

## 5. 残りの確認・検証事項（G1〜G4 で扱う項目）

1. **`SY6280AAAC` 放熱 ＆ `ME6211`（6V 定格）過渡対策**：
   - `SY6280AAAC` は `2A` 連続時に約 `0.25W`（`63mΩ × 2²`）発熱するため、SOT-23-5 周囲へ十分な放熱銅箔とサーマルビアを確保し、IN/OUT へ `10µF`（`C15850`）を密着配置する。
   - `ME6211C33M5G-N` は最安挑戦のため入力耐圧 `6V`（`ADX-BUS` 推奨 `≥10V` 未達）を受け入れる。入力側バルクコンデンサ等でリンギングを抑制する。
2. **前面 `66.0 mm` I/O Edge の配置 ＆ `C9144` 3D 極性照合**：
   - `USB-POW` (6P) ＋ `USB-COM` (16P) ＋ `POW_SW`（`MSK12C02`）＋ `UF2 BOOT` ＋ `ROM BOOT`（`C720474`×2）の横並びクリアランス確認と、`build123d` 用フロントプレート定義。
   - `C9144` を `rot=180°` で `(44.0, 47.0) mm` に置いた際のキー溝向き・`Pin 1` 位置を EasyEDA 3D プレビューで最終目視確認する。
3. **ロードマップ上の優先度確認**：
   - [LINEUP.md](../../LINEUP.md) の SKU 統制ルールを踏まえ、`CORE-U v4` / `5V Drive I/O CARD` に対する試作タイミングを決定する。

---

## 6. 確定済みの G0 決定・訂正履歴（2026-12-20）

- 電源スイッチ：`CH217K`（`C7462749`, ディスコン）→ **`SY6280AAAC`（`C207620`）** 確定採用。
- 3.3V LDO：最安優先で **`ME6211C33M5G-N`（`C82942`）** 確定採用。
- 20P IDC：`C221002`（在庫 477, `\$0.3468@100`）→ **`C9144`（BOOMELE Box Header, 在庫 9,003, `\$0.1761@100`, ピン座標 0.000mm 一致）** 確定採用。
- `USB-COM VBUS`：**案 A** — 本体電源と完全絶縁し、**`USBLC6-2SC6 Pin 5`（＋直近 `100nF`）のみに接続**。
- `BOOT` / `RESET`：`RESET` は廃止（`POW_SW` 兼用）。**`UF2 BOOT` (`PC0`) ＋ `ROM ISP BOOT` (`PC17`) の 2 ボタン（`C720474`×2）** 確定採用。
- `SDI` / 余剰 GPIO：OSP 対策で **`2.54mm 1×4P` ストレートピンヘッダ（`C2905435`）** 実装、余剰 GPIO は N.C. 確定。
- データシート誤記是正：`5V トレラント` 表記を廃止（**非 5V トレラント / `VIN ≤ VDD+0.3V`**）、`PC3 Hardware Reset` 表記を廃止（[`docs/spec/mcu_mapping/ch32x035.md`](../../../docs/spec/mcu_mapping/ch32x035.md) へ反映済）。

---

## 7. 次のステップ

1. **G1（`1_architecture/`）**：3M 親頁マニフェスト・意味的記名規約（`[<Tag>_]<Prefix><PP><EE>`）・`NT*` マップ・NetPort 契約を確定する。
2. **G2（`2_pages/`）**：`Schematic Ranking`（`#01→#N`）策定 → PBP 回路図生成 → 独立 PDF 監査。
3. **G3〜G9**：`8858 v0.2` テンプレート上で実装・検証し、JLCPCB PCBA コストを再試算する。
