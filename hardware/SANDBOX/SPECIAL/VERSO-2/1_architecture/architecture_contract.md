<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 アーキテクチャ契約書（`VERSO-2` / ANDON 開発 v0.5）

- **文書バージョン**: `v1.1`（G1 凍結ベースライン ＋ G2 Tier S 独立監査 ANDON 同期版）
- **作成日**: 2026-12-05 (JST) / 2026-12-04 (UTC)
- **ステータス**: `Frozen (G1) + G2 Tier S ANDON Sync Approved (masafuro)`
- **適用フレームワーク**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.5**）
- **適用規約**: **3M Parent 則・例外ゼロ**（1 親部品インスタンス ＝ 1 頁）＋ **意味的記名規約 v1.3** (`[<Tag>_]<Prefix><PP><EE>`) ＋ **One Net, One Rule**（Constraint Region `0`）
- **G0 凍結ベースライン**: [0_concept/approval.md](../0_concept/approval.md)（`2026/12/05 09:03` / `masafuro`）・[parts_db/parts.sqlite](../parts_db/parts.sqlite)（**45 品番有効：旧 41 から 2 置換・4 追加〔`C474881` 2P PTH 端子台含む〕、全件 EasyEDA 単一シンボル実測一致・原本 PDF 完備**）・[hardware/VERSO-2/spec.md](../../../../VERSO-2/spec.md)（`v0.3`）
- **親頁マニフェスト（JSON 正本）**: [parent_pages_manifest.json](parent_pages_manifest.json)

---

## 1. 基板基本仕様 ＆ 4 層・絶縁製造契約

| 項目 | 確定仕様 | 根拠・安全契約 |
| :--- | :--- | :--- |
| **PCB 外形 ＆ 筐体** | **PCB `~64.0 × 110.0 mm` (`1.6 mm`厚)** / 筐体 `~72 × 130 × 20 mm`（スマホ相当サイズ） | 過度な小型化を避け、上辺 4mm 安全バナナ×2（パネル固定・`19.05 mm` ピッチ）・下辺 USB-C の 2 箇所開口のみ（スイッチ穴ゼロ）。四隅 M2.5/M3 取付穴 (`MH0001..04`)。 |
| **スタックアップ** | **4 層 `FR4-TG155` `JLC04161H-7628` `1.6 mm` `1 oz`** | `L1: Signal / L2: GND_ISO 基準プレーン（絶縁スリット抜き） / L3: 電源ゾーニング / L4: Signal`（最小ビア穴径 `>= 0.30 mm`）。 |
| **ガルバニック絶縁** | **2.5 kVrms (`ADUM3160`) ＋ 1 kV (`B0505S-1WR3`)** | ホスト側 (`GND_OTG`) と測定側 (`GND_ISO = COM`) を **基板一般部で全 4 層幅 `>= 6.0 mm` の銅箔抜きスリット** で完全分離（`B0505S-1WR3` SIP-4 ピン直下のみ部品固有の `2.54 mm` ピッチ＝SELV `±60V` 機能絶縁として正規許容）。バリア跨ぎは `U0401`・`PS0501` の **2 部品のみ**。 |
| **回路構成規模** | **18 親頁（`S01` 〜 `S18`・例外ゼロ 3M Parent 則） / 初期 `NT*` 3 点** | `VERSO-4`（44 頁・10 `NT*`）比で **頁数 59% 削減**。全 18 頁が A4 静止画サイズへ綺麗に収まる。 |
| **公式記名規約** | **`[<Tag>_]<Prefix><PP><EE>`**（v1.3 初期適用） | 公式プレフィックス：`U, J, CN, Q, D, LED, R, C, L, FB, SW, TP, MH, FID, NT, PS, BZ, Y`。各頁の 3M 親部品は常に無タグ・`EE=01`。 |
| **重要アンドン不変則** | ① `OPA365` × 2（`U1601`/`U1701`）は **`+3V3_ANA` 単電源厳守**（5.5V max）<br>② `ADS131M04`（`U1101`）は **内蔵 `1.200V` 基準使用**（Pin 18 `CAP`＝1.8V LDO 出力へ `220 nF` バイパスのみ・3.3V 接続厳禁）<br>③ `B0505S-1WR3`（`PS0501`）は **出力容量合計 `<= 10 µF` セラミック厳守（`4.7 µF` 採用で全体 `6.8 µF`・タンタル禁止）** ＋ **`5.6 V 1W` SMA ツェナー (`C110526`)**<br>④ `RP2354A`（`U0801`）内蔵 SMPS は **`COUT = 4.7 µF ±20%`（＋Pin 23 `4.7 µF`）** ＆ **`VREG_AVDD` `33Ω + 4.7µF` RC フィルタ** 厳守<br>⑤ `V_DIV` クランプ（`D1201`/`D1301`）は **`BAV199` 2 連直列の逆並列 `±1.3V`**（1 段対 GND クランプ厳禁＝負電圧 `-0.6V` クリップ防止）<br>⑥ `GND_OTG` と `GND_ISO` の完全非結合（G3 BFS 証明 100% 必須） | 全件が G0 原本 PDF 精査・`VERSO-4` 監査知見・G2 Tier S 独立監査に基づく物理的不変条件。 |

---

## 2. 3M Parent 全 18 頁マニフェスト（`S01` 〜 `S18`・例外ゼロ）

すべての `pin_count >= 3` 実部品インスタンスを 1 頁 1 親で機械分割する。2 端子受動部品（`R, C, L, FB, 2P TVS, 2P Zener, 2P LED, 2P BZ, 1P TP`）は所属する親頁の子部品として収容する。

### Zone A：ホスト USB ＆ ガルバニック絶縁（`S01` 〜 `S05`）
| Page | フォルダ | 親部品 (`EE=01` / MPN / LCSC) | 領域 | `NT*` | 有限区画の役割 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S01`** | `S01_USB_OTG_16P` | `J0101` `UC09-0B16F00P11` (`C36936538`, 20P) | `HOST` | **1** | USB-C OTG 入口 ＋ `5.1kΩ×2` CC プルダウン ＋ `N_NT0101` (`0.50→0.30mm`) ＋ シールド `GND_OTG` |
| **`S02`** | `S02_USB_ESD` | `U0201` `USBLC6-2SC6` (`C2827654`, 6P) | `HOST` | 0 | ホスト側 USB `D+/D-/VBUS` ESD 保護 |
| **`S03`** | `S03_OTG_EFUSE` | `U0301` `TPS2553DDBVR` (`C521201`, 6P) | `HOST` | 0 | OTG `~260mA` 電流制限（`R_ILIM=100kΩ`）＋ソフトスタート＋逆流保護＋入出力 `1µF` |
| **`S04`** | `S04_USB_ISOLATOR` | `U0401` `ADUM3160BRWZ-RL` (`C284149`, 16P) | **跨ぎ** | 0 | **2.5kVrms USB FS 絶縁**（FS 固定設定・Side2 `3V3_DIG` 駆動・ADI 推奨 **`24Ω ±1% × 4`** 単段終端・バイパス） |
| **`S05`** | `S05_ISO_DCDC_1W` | `PS0501` `B0505S-1WR3` (`C512048`, 4P) | **跨ぎ** | 0 | **1kV 1W 絶縁 DC-DC**（Pin1=`GND_OTG`, Pin2=`5V_OTG_LIM`, Pin3=`GND_ISO`, Pin4=`5V_ISO`）＋入力 `10µF`＋出力 **`4.7µF`**（全体 `6.8µF <= 10µF` 厳守）＋**`5.6V 1W` SMA ツェナー (`D0501`, `C110526`)**＋フェライトビーズ (`FB0501`) → `5V_ISO_FILT` |

### Zone B：測定側単電源 `+3.3V` 電源ツリー（`S06` 〜 `S07`）
| Page | フォルダ | 親部品 (`EE=01` / MPN / LCSC) | 領域 | `NT*` | 有限区画の役割 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S06`** | `S06_LDO_3V3_DIG` | `U0601` `TPS7A2033PDBVR` (`C2862740`, 5P) | `ISO` | 0 | `5V_ISO_FILT → 3V3_DIG`（7µVrms 超低ノイズ・`COUT max 200µF`・`1µF` in / `10µF` out） |
| **`S07`** | `S07_LDO_3V3_ANA` | `U0701` `TPS7A2033PDBVR` (`C2862740`, 5P) | `ISO` | 0 | `5V_ISO_FILT → 3V3_ANA`（アナログ専用 3.3V・`1µF` in / `10µF` out） |

### Zone C：MCU コア・クロック・ローカル UX（`S08` 〜 `S10`）
| Page | フォルダ | 親部品 (`EE=01` / MPN / LCSC) | 領域 | `NT*` | 有限区画の役割 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S08`** | `S08_MCU_RP2354A` | `U0801` `RP2354A` (`C41378174`, 61P) | `ISO` | **2** | メイン MCU ＋ `3.3µH` SMPS (`L0801`, `COUT=4.7µF`×2, `VREG_AVDD` `33Ω+4.7µF`) ＋ `IOVDD` (`100nF×6+4.7µF`) ＋ `N_NT0801/02` (`0.40→0.20mm`) ＋ 圧電ブザー (`BZ0801`＋`100Ω×2`) ＋ ステータス LED (`LED0801/02`＋`470Ω×2`) ＋ 内部 `SWD`/`RUN`/`UART0` テストパッド（USB は `S04` 側 `24Ω` 単段へ直結） |
| **`S09`** | `S09_XTAL_12MHZ` | `Y0901` `X322512MSB4SI` (`C9002`, 4P) | `ISO` | 0 | `12.000 MHz` 水晶（Basic）＋ `18pF×2` 負荷容量 ＋ `1kΩ` 直列ダンピング |
| **`S10`** | `S10_SW_BOOTSEL` | `SW1001` `TS-1187A-B-A-B` (`C318884`, 4P) | `ISO` | 0 | 筐体内部専用 `BOOTSEL` タクトスイッチ（Basic）＋ `1kΩ` 直列保護抵抗 |

### Zone D：24-bit ADC ＆ 2 端子電圧入力・クランプ（経路 A）（`S11` 〜 `S13`）
| Page | フォルダ | 親部品 (`EE=01` / MPN / LCSC) | 領域 | `NT*` | 有限区画の役割 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S11`** | `S11_DMM_ADS131M04` | `U1101` `ADS131M04IPWR` (`C2862562`, 20P) | `ISO` | 0 | 24-bit 4ch 同時 ADC（内蔵 `1.200V` 基準・Pin 18 `CAP` `220nF`）＋ `CH0` `1.00kΩ×2`＆直前 `1.5nF C0G` 差動 AAF ＋ `CH1/CH2` `20.0kΩ/10.0kΩ` `1:3` 精密分圧＆直前 `1.5nF C0G` AAF ＋ `CH3` 未使用終端 (`GND_ISO`) |
| **`S12`** | `S12_CLAMP_VDIV_POS` | `D1201` `BAV199,215` (`C40919`, 3P) | `ISO` | 0 | 上辺バナナリード用 **2P 5.0mm PTH ネジ止め端子台 `J1201` (`KF301-5.0-2P` `C474881`: Pin1=`J1 [V/Ω]`, Pin2=`J2 [COM]`)** ＋ `SMBJ70CA` 70V 双方向 TVS (`D1202`) ＋ `499kΩ×2 / 10.0kΩ` `1:100.8` 精密分圧 ＋ `1.5nF C0G` AAF ＋ 正側 `+1.3V` 直列クランプ (`D1201`) |
| **`S13`** | `S13_CLAMP_VDIV_NEG` | `D1301` `BAV199,215` (`C40919`, 3P) | `ISO` | 0 | 負側 `-1.3V` 直列クランプ (`D1301`：`D1201` と逆並列・Pin 3 `N.C.`) ＋ `V_DIV` テストパッド (`TP1301`) |

### Zone E：抵抗・導通・ダイオード励起 ＆ レシオメトリック AFE（経路 B）（`S14` 〜 `S18`）
| Page | フォルダ | 親部品 (`EE=01` / MPN / LCSC) | 領域 | `NT*` | 有限区画の役割 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **`S14`** | `S14_PHOTOMOS_OHM` | `U1401` `AQY210SX` (`C126989`, 4P) | `ISO` | 0 | 350V PhotoMOS ＋ **`2.0kΩ 1W 2512`×2 直列保護抵抗 (`R1401/R1402`)** ＋ `220Ω` LED 駆動 ＋ `10kΩ` PD（電源投入時 OFF 確定） |
| **`S15`** | `S15_CLAMP_VCLAMP` | `D1501` `BAV199,215` (`C40919`, 3P) | `ISO` | 0 | `V_CLAMP` レールクランプ（Pin1=`GND_ISO`, Pin3=`V_CLAMP`, Pin2=`5V_ISO`, `< 5 pA`）＋ `10kΩ` オペアンプ保護抵抗 (`R1501`) ＋ `V_CLAMP` テストパッド (`TP1501`) |
| **`S16`** | `S16_OPA_VEX` | `U1601` `OPA365AIDBVR` (`C96626`, 5P) | `ISO` | 0 | `+3V3_ANA` 単電源 `V_EX`（`~+2.54V`, `3.00kΩ/10.0kΩ` 0.1% 分圧）ユニティゲインバッファ ＋ `100nF` ローパス＆バイパス ＋ `V_EX` テストパッド (`TP1601`) |
| **`S17`** | `S17_OPA_VCLAMP` | `U1701` `OPA365AIDBVR` (`C96626`, 5P) | `ISO` | 0 | `+3V3_ANA` 単電源 `0.2pA` バッファ（`V_CLAMP_PROT → V_CLAMP_BUF`）＋ `100nF` バイパス |
| **`S18`** | `S18_SW_OHM_RANGE` | `U1801` `SN74LVC1G3157DBVR` (`C10426`, 6P) | `ISO` | 0 | SPDT 抵抗レンジ切替（`S=L: R_REF_LO=1.00kΩ 0.1%`, `S=H: R_REF_HI=300kΩ 0.1%`）＋ `S` `10kΩ` PD ＋ `100nF` バイパス |

---

## 3. 初期 `ADX Reducer Pad`（`NT*`）マップ（3 点・Constraint Region `0`）

実測パッド幅照合の結果、`5V_OTG_RAW` / `5V_OTG_LIM` / `5V_ISO` 幹線を `0.50 mm`（`<= 0.531 mm` [`USBLC6`/`TPS2553`]、許容電流 `> 1.5A`）、`3V3_ANA` を `0.35 mm`（`<= 0.363 mm` [`ADS131M04`]）に設計することで、**`NT*` は最小 3 点のみ**で全パッド幅契約を満たす。

| Designator | 所属頁 | ライブラリデバイス (`RED`) | Pin 1（幹線側） | Pin 2（支線・パッド側） | 目的 |
| :--- | :-: | :--- | :--- | :--- | :--- |
| **`N_NT0101`** | `S01` | `ADX_RED_150_030` | `5V_OTG_RAW` (`0.50mm`) | `USB_VBUS_PIN` (`0.30mm`) | `UC09-0B16F00P11` `VBUS` パッド幅 `0.300 mm` との幅整合 |
| **`N_NT0801`** | `S08` | `ADX_RED_040_020` | `3V3_DIG` (`0.40mm`) | `MCU_IOVDD` (`0.20mm`) | `RP2354A` (`QFN-60 0.201mm` パッド) `IOVDD/ADC_AVDD/USB_OTP_VDD/QSPI_IOVDD` 入口 |
| **`N_NT0802`** | `S08` | `ADX_RED_040_020` | `3V3_DIG` (`0.40mm`) | `MCU_VREG_VIN` (`0.20mm`) | `RP2354A` 内蔵 SMPS `VREG_VIN / VREG_AVDD` 入口 |

*(すべての `NT*` は `add_into_bom = false` とし、G2/G3/G9 で BOM/CPL 非混入 `0 件` を機械検証する。)*

---

## 4. `One Net, One Rule` NetClass 契約（4 層設計）

| NetClass | 最小幅 / 目標幅 | 離隔 (`Track-Track`) | 主な所属ネット | 備考 |
| :--- | :---: | :---: | :--- | :--- |
| **`PWR_OTG_ISO`** | `0.45 mm` / `0.50 mm` | `0.25 mm` | `5V_OTG_RAW`, `5V_OTG_LIM`, `5V_ISO`, `5V_ISO_FILT` | `~86 mA` 実動に対し十分な余裕・`<= 0.531 mm` パッド整合 |
| **`PWR_3V3_DIG`** | `0.35 mm` / `0.40 mm` | `0.20 mm` | `3V3_DIG` | L3 電源ゾーニング主体 |
| **`PWR_3V3_ANA`** | `0.30 mm` / `0.35 mm` | `0.25 mm` | `3V3_ANA`, `V_EX` | `ADS131M04` `0.363 mm` パッド直結適合 |
| **`PWR_MCU_FIN`** | `0.18 mm` / `0.20 mm` | `0.15 mm` | `USB_VBUS_PIN` (`0.30mm`), `MCU_IOVDD`, `MCU_VREG_VIN`, `MCU_VREG_AVDD`, `MCU_VREG_LX`, `MCU_DVDD_1V1` | `NT*` 以降の微細パッド支線 |
| **`USB_DIFF_90`** | `0.20 mm` / `0.22 mm` | 差動 `90Ω` 結合 | `USB_OTG_DP/DM`, `USB_ISO_DP/DM` | 長さ整合 `<= 1.0 mm` |
| **`ANA_HV_60V`** | `0.25 mm` / `0.30 mm` | **`0.50 mm`** *(他線離隔)* | `J1_V_OHM`（および `499kΩ` 中点、`2.0kΩ` 中点） | `±60V` 印加域・デジタル線と厳格隔離 |
| **`ANA_HI_Z`** | `0.20 mm` / `0.25 mm` | **`0.40 mm`** *(他線離隔)* | `V_DIV`, `V_CLAMP`, `V_CLAMP_PROT`, `V_CLAMP_BUF` | 高インピーダンス精密ノード・直下 L1/L2 ガードまたはベタ抜き検討 |
| **`SPI_ADC`** | `0.18 mm` / `0.20 mm` | `0.20 mm` | `ADC_MISO`, `ADC_MOSI`, `ADC_SCK`, `ADC_CS_N`, `ADC_CLKIN`, `ADC_DRDY_N`, `ADC_RST_N` | アナログ入力線と交差禁止 |
| **`STD_SIG`** | `0.18 mm` / `0.20 mm` | `0.18 mm` | `XTAL_XIN/XOUT`, `QSPI_SS_N`, `OHM_EN`, `OHM_RANGE_HI`, `BUZZ_P/N`, `LED_*`, `SWD_*` | 一般制御信号 |
| **`GND_OTG` / `GND_ISO`** | プレーン / `0.40 mm` | バリア `>= 6.0 mm` *(B0505S 直下 2.54mm)* | `GND_OTG`（`S01..S05`） / `GND_ISO`（`S04..S18`） | **完全非結合（BFS 絶対検証）** |

---

## 5. 起動時・リセット時フェイルセーフ極性表

| 信号名 | MCU 電源投入・リセット直後状態 | 外付け安全抵抗 | 回路動作（フェイルセーフ確認） |
| :--- | :---: | :--- | :--- |
| **`OHM_EN`** (`GPIO11`) | High-Z（入力） | **`10 kΩ` プルダウン (`R1404`)** | `AQY210SX` PhotoMOS = **完全 OFF**（`J1` は `1.00 MΩ` 安全高インピーダンス電圧モード既定） |
| **`OHM_RANGE_HI`** (`GPIO12`) | High-Z（入力） | **`10 kΩ` プルダウン (`R1803`)** | `SN74LVC1G3157` = **`B1` (`1.00 kΩ`) 確定**（フローティング CMOS 入力防止） |
| **`ADC_RST_N`** (`GPIO10`) | High-Z（入力） | **`10 kΩ` プルアップ (`R1108`)** | `ADS131M04` 起動安定（MCU からソフトリセット可能） |
| **`ADC_CS_N`** (`GPIO5`) | High-Z（入力） | **`10 kΩ` プルアップ (`R1107`)** | SPI バス非選択確定 |
| **`QSPI_SS_N`** (Pin 60) | 内部プルアップ | `1 kΩ` 直列 ＋ `SW1001` | 通常起動＝内蔵 2MB Flash 実行、押下時のみ BOOTSEL |
| **`TPS2553 EN`** (`S03`) | `5V_OTG_RAW` 連動 | **`10 kΩ` プルアップ (`R0302`)** | OTG 接続でソフトスタート＋`~260 mA` 制限自動起動 |

---

## 6. 人間ディレクター G1 凍結承認ポイント

1. **例外ゼロ 3M Parent 全 18 頁（`S01..S18`）**：`VERSO-4`（44 頁）の半分以下の 18 頁に収まり、各頁が極めて簡潔な有限区画になっていること。
2. **初期 `NT*` 3 点（`N_NT0101`, `N_NT0801`, `N_NT0802`）**：実測パッド幅に基づき、`Constraint Region = 0` を最小 3 点で達成する設計であること。
3. **不変条件 ＆ 起動時フェイルセーフ**：電源投入時は必ず `OHM_EN = OFF`（`1.00 MΩ` 安全入力）で起動し、絶縁バリア跨ぎは `U0401`・`PS0501` の 2 部品のみであること。

上記をご確認いただき、`1_architecture/approval.md` にて G1 凍結承認をいただければ、直ちに **G2（`schematic_ranking.md` 確定 → 上位 Tier から PBP 自律連続生成 ＆ 毎頁 Read-Only 独立 PDF 監査）** へ進みます！
