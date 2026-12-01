<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U (rev6) 技術仕様書（リビングドキュメント）

〜 **ADX フラッグシップ・3 Mode 耐環境 / 筐体フレンドリー / AI フレンドリー脊髄マイコンボード** 〜

> **One Core, From AI Bench to Harsh Field.**  
> 机上での AI 自律開発・デバッグから、絶縁 RS-485／絶縁電源拡張 CARD と組み合わせた `-40℃ 〜 +85℃` の産業・屋外・車載現場稼働までを、同一の 1 枚でシームレスに貫く ADX フラッグシップボード。

- **ドキュメント種別**: 設計仕様書（**追記型リビングドキュメント**）
- **版数**: **v0.7**（2026-12-01 更新：`CORE-U_v2` 独立監査＆`CORE-U_v3` PBP v3.0 構成へ SSOT 同期。`CH342K` WCH 公式デュアル電源直結による `SN74LV4066A`/`AO3401A` 廃止、`SN74LVC1G17` Mode 3 検知（`47k/47k` 分圧＋`PB5` `10kΩ` 直列保護）、`AO3400A` LED 駆動、および確定 LCSC 実型番・`SMF12A` 12V 誤挿し保護を反映）
- **ステータス**: **回路アーキテクチャ ＆ 主要実型番確定（`CORE-U_v3` PBP v3.0 試作フェーズ）**
- **関連文書**:
  - rev6 コンセプト原点: [concept.md](concept.md)
  - 産業用 PLC 耐熱性ベンチマーク: [plc_thermal_benchmark_report.md](plc_thermal_benchmark_report.md)
  - ディープスリープ可能性考察: [deep_sleep_potential.md](deep_sleep_potential.md)
  - USB-POW 規格外高電圧誤挿し・TVS/OVLO 検討メモ: [usb_pow_overvoltage_study.md](usb_pow_overvoltage_study.md)
  - ADX バス規格 v5.0 改訂計画書: [ADX_BUS_SPEC_V5_REVISION_PLAN.md](../../../memo/PLAN/ADX_BUS_SPEC_V5_REVISION_PLAN.md)
  - VBUS 電圧仕様改訂計画書: [ADX_VBUS_VOLTAGE_SPEC_REVISION_PLAN.md](../../../memo/PLAN/ADX_VBUS_VOLTAGE_SPEC_REVISION_PLAN.md)
  - 前世代（rev5）技術仕様案: [rev5/spec_proposal.md](../rev5/spec_proposal.md)
  - フォームファクター規格: [8858 Form Factor](../../../docs/ja/8858_formfactor.md)
  - 拡張バス規格（SSOT）: [ADX_PINOUT.md](../../../docs/spec/ADX_PINOUT.md)（`ADX-BUS-SPEC-v5.0` 準拠） / [ATtiny1616 Mapping](../../../docs/spec/mcu_mapping/attiny1616.md)

---

## 0. 本仕様書の確定状況マップ（Status Dashboard）

| セクション | テーマ | ステータス | 備考 |
| :--- | :--- | :---: | :--- |
| **§1** | プロダクト位置づけ・フラッグシップ戦略（CORE-A の再定義含む） | **確定** | CORE-U rev6 を ADX 主軸に一本化 |
| **§2** | 3 Mode 運用定義 ＆ 耐熱・耐振動仕様（理論仕様） | **確定** | Mode 1: `-40〜+85℃` 理論仕様（後日試験実証） |
| **§3** | 基本電気・観測・開発 UX 仕様 | **確定** | `PA5=VSENSE`, `PA7=ISENSE`, `PB5=USB_COM_DET` で 3 Mode 完全自己認識 |
| **§4** | 回路アーキテクチャ ＆ 電源・遮断設計 | **確定** | `VBUS 4.5〜5.5V` MUST ＋ 12V 誤挿し耐性（`SMF12A` + `TPS259470` OVLO `5.90V`）＋ `CH342K` デュアル電源直結構成 |
| **§5** | ADX Pinout (`v5.0` パターン B) ＆ ATtiny1616 全 20 ピン配分 | **確定** | UPDI オミット・`Pin 6 = UART_DE (PA4)`・UART 逆転確定（`ADX-BUS-SPEC-v5.0` 正式改訂済） |
| **§6** | LED ＆ `PB4`/`PB5` 設計（案 1 採用） | **確定** | `LED_SYS` (ハード 3 色) ＋ `PB4` (`LED_MCU` アンバー PWM) ＋ `PB5` (`USB_COM_DET`, `10kΩ` 直列保護) |
| **§7** | 主要部品構成（BOM）＆ コスト試算 | **確定** | 30 品番確定（`TPS70933DBVR`・`TPS259470ARPWR`・`SMF12A`・`AO3400A`・Type-C LCP 実型番確定、120 枚パーツ単価 `~\$4.97`） |
| **§8** | 検証・実証試験計画（耐熱・耐振・通信・電気） | **ドラフト** | 試作機完成後に実測・合否判定を実施 |

---

## 1. 概要とプロダクト位置づけ【確定】

### 1.1 ADX エコシステムにおけるフラッグシップへの統合
CORE-U rev5 において「3 Mode 運用定義」「`CH342K` 非接続時完全遮断」「全稼働部品 `-40〜+105℃` 化」「THT IDC Eject Header 採用」が成立したことで、**CORE-U 単体で産業用小型エントリー PLC を上回る耐環境性（理論仕様 `-40℃ 〜 +85℃`・耐振動）を獲得できる見通し**が立った。

これにより、ADX の製品アーキテクチャを以下の通り抜本的に再編する：

1. **CORE-U (rev6) を ADX の唯一の中核フラッグシップボードとする**:
   - 机上での AI 開発（`AI-Firmata` / `adx-cli` + UPDI 自動焼込）から、現場での組込稼働（`Full embedded mode`）までを、基板を載せ替えることなく同一の CORE-U で完結させる。
2. **絶縁 RS-485 通信・絶縁 24V / 48V 電源入力は拡張 CARD 側へ委譲する**:
   - 電源電圧の違い（5V / 12V / 24V / 48V）やフィールド通信方式の違い（絶縁 RS-485 / LIN / DMX / CAN 等）を CORE 側の SKU 増加に持ち込まず、拡張 CARD 側で吸収する。
   - 高電圧・サージ・落雷に晒される外界との絶縁境界を CARD 側に分離することで、沿面距離設計の自由度と現場保守性（故障時の CARD 交換）を高める。
3. **CORE-A 等の特化ボードの位置づけ再定義**:
   - 旧 CORE-A（ATtiny1616 ＋ 絶縁 RS-485 統合ボード等）は、Arduino エコシステムにおける **Arduino ROMEO 等の付加価値型派生ボード** と同様の分類とする。
   - 将来的な開発可能性自体は排除しない（例：常時 +85〜+105℃ 連続の密閉灯具、USB 開口部ゼロの完全ポッティング用途、1 枚完結の大量配備スレーブ等）が、**ADX の主たる中核製品とは位置づけない**。

### 1.2 設計上の優先順位（トレードオフ判断基準）
設計判断が競合した際は以下の優先順位を厳守する：
1. **第一優先：耐熱性・耐振動性**（`Full embedded mode` での `-40℃ 〜 +85℃` 理論仕様と十分な熱マージンの確保）
2. **第二優先：観測性**（AI 自律開発・現場診断のための高精度 V / I / W・温度テレメトリおよび **3 Mode 自己認識**）
3. **第三優先：視認性（LED 表示灯）**（耐熱要件を満たす車載グレード LED によるハード監視灯＋PWM 単色ステータス灯）

---

## 2. 3 Mode 運用定義 ＆ 耐熱・耐振動仕様【確定】

CORE-U (rev6) の物理端子は **`USB-COM`・`USB-POW`・`IDC 20P (Eject Header)` の 3 つのみ** とする。接続状態に応じた 3 Mode に対して、**産業機器流のディレーティング（部品定格から 20℃ 以上の熱マージン確保）** を織り込んだ以下の温度仕様を規定する。

### 2.1 3 Mode 動作環境・耐環境マトリクス（理論仕様）

> [!NOTE]
> 本節の温度仕様は部品定格・自己発熱・ディレーティングに基づく **理論仕様（Design Target）** として規定し、試作機完成後に恒温槽を用いた実機試験によって実証・保証範囲を確定する（§8 参照）。

| 運用モード | `USB-COM` | `USB-POW` | `IDC 20P` | 給電経路 | `CH342K` 状態 | **動作周囲温度（理論仕様）** | 耐振動・構造プロファイル |
| :--- | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| **Mode 1:<br>Full embedded mode** | 非接続 | 非接続 | **接続**<br>*(ラッチ固定)* | **IDC 20P 経由で外部受電**<br>*(絶縁電源 CARD 等)* | **コア非通電 (`VDD5=0V`)**<br>`VIO=3V3` 待機 (~2µA, 定格 `-40〜+85℃`) | **`-40℃ 〜 +85℃`**<br>*(結露・氷結なきこと。`+85℃` 連続は §8 恒温槽実証)* | **◎ 最高水準**<br>THT ラッチ固定＋8858 四隅 M3 固定＋短尺/スタック配線で高耐振動を確立 |
| **Mode 2:<br>Semi embedded mode** | 非接続 | **接続 (6P)** | **接続**<br>*(ラッチ固定)* | **`USB-POW` より 5V 2A 給電**<br>*(IDC へ出力)* | **コア非通電 (`VDD5=0V`)**<br>`VIO=3V3` 待機 (~2µA) | **`-20℃ 〜 +70℃`**<br>*(2A 連続時はディレーティング)* | **○ 準高耐環境（耐振に構造限界）**<br>USB-POW 挿抜構造ゆえ耐振は Mode 1 に劣る。市販ケーブル耐熱 (~80℃) を考慮 |
| **Mode 3:<br>Debug mode** | **接続 (16P)** | **接続 (6P)** | 任意 / 接続 | **`USB-POW` より 5V 2A 給電**<br>*(PC 本体非給電・`CH342K` のみ `USB-COM` 自給)* | **自動起動 (`VDD5=5V, VIO=3V3`)**<br>UPDI + UART 同時稼働 | **`0℃ 〜 +55℃`** *(推奨)*<br>*(最大目安 `-20℃ 〜 +70℃`)* | **△ 開発・保守用**<br>`CH342K` 動作上限 `+85℃` に対し自己発熱マージンを確保 |

- **保存周囲温度（非通電）**: **`-40℃ 〜 +85℃`**（結露・氷結なきこと。105℃ 定格 Type-C コネクタ採用時は `-40℃ 〜 +100℃` まで拡張余地あり）
- **使用・保存周囲湿度（目安）**: `10 〜 90% RH`（結露なきこと）

### 2.2 理論仕様の根拠と産業用 PLC に対する位置づけ
詳細は [plc_thermal_benchmark_report.md](plc_thermal_benchmark_report.md) を参照。

- **熱マージン設計（20℃ ディレーティング ＆ 実部品定格注記）**:
  - Mode 1 稼働時の主要電源・アナログ・MCU・受動部品を **`-40℃ 〜 +105℃` 以上**（電源・保護・アナログ・MOSFET は `+125〜+150℃`、車載 LED は `+110℃`）で統一。
  - なお、`CH342K` は WCH 公式デュアル電源構成（`VDD5=0V` 非通電・`VIO=3V3` 待機 `~2µA`）のため `VIO` 待機時の定格上限は `+85℃`、および未接続 Type-C コネクタ 2 点（`C52711237` / `C36936538`）の公称上限は `+85℃`（ディレーティング `0℃`）である。自己発熱が極小のため `+85℃` 動作成立を見込むが、§8 の恒温槽試験にて `CH342K VIO` リークと復帰動作を必須実証する（`AUD-04`）。
  - アルミ電解コンデンサ・バックアップ電池・メカ式リレー・液晶・無線モジュールを一切持たず、待機時自己発熱は **約 35 mW（6〜7mA @ 5V）** と極小であるため、密閉 8858 筐体・縦横設置方向を問わず基板温度上昇 $\Delta T$ を 2℃ 程度以内に抑制できる。
- **市場ベンチマークとの対比**:
  - 国内外の主要小型エントリー PLC（KEYENCE KV Nano / 三菱 FX5S・FX5U / OMRON CP1E・CP2E / パナソニック FP0H / IDEC FC6A Plus / Siemens LOGO! 8・S7-1200 / Allen-Bradley Micro820）の動作上限 **`+55℃ 〜 +65℃`**、および Arduino Opta / M5Stack StamPLC の **`+50℃`** を大幅に上回る。
  - 極限環境 PLC（Siemens SIPLUS S7-1200 / WAGO 750 XTR: **`-40〜+70℃`**）を超え、建機・農機・車載モバイル PLC（ifm ecomatMobile: **`-40〜+85℃`**）と同等の温度帯を狙う。
- **適用範囲の明確な線引き**:
  - **対象**: 産業用制御盤、舞台・照明・農業ハウス、屋外防水ボックス（直射日光下含む）、車載・農機・建機キャビン内（アフターマーケット／特装用途）。
  - **対象外**: 自動車エンジンルーム（+125℃〜）、純正自動車 OEM 規格（AEC-Q100 / ISO 7637 認証必須領域）、防爆・安全計装（SIL）領域。
- **屋外・車載運用時の付帯要件**:
  - 未接続となる `USB-COM` / `USB-POW` コネクタは、振動疲労防止のため **THT シェル固定（DIP 足付き）かつ高耐熱 LCP ハウジング（`-40〜+85℃` 以上、望ましくは `+105℃`）品** を選定する。
  - 粉塵・湿気・塩害環境での Mode 1 運用時は、**シリコン製 Type-C 防塵キャップ装着または 8858 筐体パネル側でのポート密閉** を推奨構成とする。
  - 拡張 CARD とスタックした**システム全体**の動作温度範囲は、CORE-U と接続される各 CARD の定格のうち低い方（および CARD 側の自己発熱ディレーティング）に従う。CORE-U が `-40〜+85℃` を担保することで、CORE 側がシステムの熱ボトルネックになることを防ぐ。

---

## 3. 基本電気・観測・開発 UX 仕様【確定】

### 3.1 基本電気仕様

| 項目 | 仕様 | 温度定格・備考 |
| :--- | :--- | :--- |
| **主 MCU** | **Microchip `ATtiny1616-MNR`** | `-40〜+105℃`、QFN-20-EP (3×3mm)、3.3V / 10MHz 内蔵発振（水晶なし）、Flash 16KB / SRAM 2KB / EEPROM 256B |
| **主電源入力 (`USB-POW`)** | **5.0V DC（定格 2.0A / 10W、12V 誤挿し耐性）** | 6P Power-Only Type-C **`HH 6P TYPE-C (Y026X)` (`C52711237`)**（THT 4 足シェル・LCP・`-40〜+85℃`、CC 独立 5.1kΩ×2）。TVS は単方向 **`SMF12A` (`C178259`)**（$V_{RWM}=12\text{V}$・$V_C \le 19.9\text{V}$・`-55〜+150℃`） |
| **通信ポート (`USB-COM`)** | **USB 2.0（本体非給電・`CH342K` 約 15mA のみ自給）** | 16P Type-C **`UC09-0B16F00P11` (`C36936538`)**（THT 4 足シェル・LCP・`-40〜+85℃`、独立 CC 5.1kΩ×2）、`USBLC6-2SC6` (`C2827654`, `-55〜+125℃`) ESD 保護。`VDD5` は `CH342K` 局所自給＋`47k/47k` 分圧 (~53µA) で `SN74LVC1G17` 接続検知 |
| **電源保護 eFuse** | **TI `TPS259470ARPWR` (`C3662799`)** | `-40〜+125℃`、$R_{ON}=28.3\text{m}\Omega$、**真の逆流阻止**、OVLO **`5.90V` typ** (`47k/12k`、`5.5V` 非誤遮断)、UVLO `≤ 4.16V` (`47k/20k`)、ILIM **`~2.78A`** (`1.2kΩ`)、`AUXOFF\|\|FLT#` + 5.1V ツェナー (`MMSZ5231BT1G`) |
| **システム幹線 (`VBUS_PROT`)** | **4.5V 〜 5.5V DC（`5.0V ±10%` 双方向・MUST）** | `ADX-BUS-SPEC-v5.0` 準拠（供給推奨 `4.75〜5.25V`）。下流側にも **`SMF12A` (`D103`)** を配置。Mode 2/3 で最大 2A 給電出力、Mode 1 で外部 CARD より受電 |
| **内部ロジック電源 (`3V3`)** | **3.3V DC（高耐圧 LDO・`VBUS_PROT` より生成）** | **TI `TPS70933DBVR` (`C89347`)**（30V 動作 / 32V 絶対最大、150mA、`1µA` $I_Q$、逆流防止内蔵、`-40〜+125℃`、SOT-23-5、**`EN` ピン意図的 N.C.**） |
| **幹線電圧計測 (`VBUS_VSENSE`)** | **0.00V 〜 6.60V（分圧比 1/2）** | `10kΩ + 10kΩ` ±1% (`-55〜+155℃`) ＋ `0.1µF X7R` → **`PA5` (`ADC0 AIN5`)** |
| **供給電流計測 (`VBUS_ISENSE`)** | **0.00A 〜 3.30A（1.00 V/A）** | `10mΩ` ±1% 1W 1206 シャント (`C2903499`, `-55〜+155℃`) ＋ **3PEAK `TP181A2-CR` (`C2902350`)** (`-40〜+125℃`, 100V/V) → **`PA7` (`ADC0 AIN7`)** |
| **USB 接続検知 (`USB_COM_DET`)** | **3.3V デジタル入力（割込＆深睡眠復帰対応）** | **`SN74LVC1G17DBVR(UMW)` (`C7394021`)**（`VCC=3V3`, `I_OFF` 保証, `-40〜+125℃`, `47k/47k` 入力分圧）出力 `USB_COM_DET` を **`10kΩ` 直列保護抵抗 (`R304`)** 経由で **`PB5`** へ入力（Mode 3 検知・3 Mode 完全自己認識） |
| **USB ブリッジ IC** | **WCH `CH342K` (`C2826608`)** | 動作 `-40〜+85℃` / 保存 `-55〜+125℃`、**WCH 公式デュアル電源（`VDD5=USB_COM_VBUS` / `VIO=3V3`）**。Port 0: SerialUPDI（`BAT54WS-7-F` 経由 `PA0` 直結）/ Port 1: UART（`PB2`/`PB3` 直結）。旧 `SN74LV4066A`・`AO3401A` は不要化により廃止 |
| **オンボード LED（2 個構成）** | **車載 110℃ LED `HVRTB-3433EPX` (`C5246356`) ×2** | `-40〜+110℃`、5V 駆動＋ローサイド **`AO3400A` (`C20917`, 30V 5.7A, `-55〜+150℃`)**。<br>① **`LED_SYS`**（ハード直結 3 色：緑 `2.2k + 0805 0Ω` / シアン `1k` / 赤 `5.1k + 10k` ブリード）＋ ② **`LED_MCU`**（アンバー `R 1k + G 2.2k` 並列、**`PB4`** `TCA0 WO1*` ハード PWM ＋ `1kΩ` ゲート直列抵抗、§6 参照） |
| **受動部品** | **MLCC 全 `X7R 50V` / 抵抗 `0603WAF`** | MLCC `-55〜+125℃`（全品 **50V X7R** 統一、`X5R`・電解全廃）、抵抗 `-55〜+155℃` |
| **拡張コネクタ (`CN1`)** | **20P THT Eject Header (`C9039`)** | `-55〜+105℃`、2.54mm 2×10P ラッチ付きバーティカル牛角、**`ADX-BUS-SPEC-v5.0` 準拠** |
| **基板材・外形** | **`FR4-TG155` / `8858` 規格** | `88.0 × 58.0 mm`、四隅 M3 (`76.0 × 46.0 mm`)、キラル光学マーカー M1〜M4 対応 |
| **コスト・価格目標** | **製造原価上限 `$6.50` / 許容売価上限 `$26.00`** | 120 pcs PCBA ロット想定、4 倍算ベース |

### 3.2 開発ツールチェーン ＆ UX（A / B パターン両立 ＆ 3 Mode 自律適応）
- **B パターン（工場出荷 `AI-Firmata` / MCP）**: 箱出し 0 秒で Antigravity / VS Code から `Port 1` 経由の直接操作（`LED_MCU` PWM 点滅・V/I/W/温度/現在モードのリアルタイム観測・GPIO/PWM/ADC/I2C/SPI）。リセット初期値 `PORTMUX.CTRLB.USART0 = 0` がそのまま USB (`PB2`/`PB3`) であるため、`Serial.begin()` のみで即通信できる。
- **A パターン（`adx-cli` による自律ビルド ＆ UPDI 強制焼込）**: Arduino IDE 不要。`Port 0 (SerialUPDI)` がオンボード専用で `PA0` へ直結（Mode 3 時）されているため、スケッチ書込だけでなく **ブートローダー書込・ヒューズ管理・メモリダンプ・暴走時の 2 秒強制復旧** まで物理操作ゼロで完結する。
- **フィールド通信 × USB デバッグの自動切替**: `PB5 (USB_COM_DET)` により、平時（Mode 1/2）は `Serial.swap(1)` で RS-485 / LIN フィールド制御（またはディープスリープ）に専念し、保守員が PC / Android GOT を `USB-COM` へ挿した瞬間だけ `PB5` 割込で自動検知して USB SoftwareSerial（`PB2`/`PB3`）コンソールを起動するスマート運用が可能。
- **Android GOT 親和性**: `USB-POW` / `USB-COM` 電源分離と Dual CDC により、余剰 Android 端末を操作盤（GOT）として安全に接続可能（※`CH342K` ホットプラグ安定性は §4 で最終検証）。

---

## 4. 回路アーキテクチャ ＆ 電源・隔離設計【確定】

```text
                        【 ADX CORE-U rev6 (v0.7) 回路ブロック図（3 Mode・v5.0 準拠版） 】

  [ USB-POW (6P Type-C: J101) ] ──▶ [ D101: SMF12A ] ──▶ (USB_POW_VBUS: 上流 5V / 12V耐性)
  (THT4足 / CC 5.1kΩ×2)                                  │
                                 ┌───────────────────────┴─────────────────────────┐
                                 │                                                 ▼
                                 │                      [ U101: TI TPS259470ARPWR (-40~125℃) ]
                                 ▼                       ・UVLO≤4.16V / OVLO≈5.90V / ILIM≈2.78A
                   [ LED_SYS 赤 (5.1k+10k) ] ◀───────────・AUXOFF||FLT# + 5.1V Zener (D102)
                   ※上流給電のため遮断中も赤点灯!        ・真の逆流阻止 (Mode 1 で上流へ逆流ゼロ)
                                                           │ Pin 6 (VBUS_EFUSE)
                                                           ▼
                                                [ R201: 10mΩ 1% 1W 1206 ]
                                                  ├──▶ [ U201: TP181A2-CR (100V/V) ] ──▶ PA7 (VBUS_ISENSE)
                                                  ▼    (4線ケルビン / NT201・NT202 分離)
                                        ═══════════════════════════════════
                                           (VBUS_PROT : ADX 双方向 4.5〜5.5V 幹線)
                                        ═══════════════════════════════════
                                          │         │          │          │
       ┌──────────────────────────────────┘         │          │          └──────────────────────────┐
       ▼                                            ▼          ▼                                     ▼
  [ CN301: 20P THT Eject Header ]   [ 10kΩ/10kΩ 分圧 ]  [ D103: SMF12A + U102: TPS70933 ]  [ 車載110℃ LED ×2 (VBUS駆動) ]
  (C9039: -55〜+105℃ / v5.0)           ──▶ PA5          (30V/125℃/1µA Iq, EN=NC)            ├─ LED501 (LED_SYS / 0ピン):
   ・Mode 2/3: 外部CARDへ 5V 2A給電      (VSENSE)           │ (3V3)                         │   G = VBUS_PROT (2.2k + 0805 0Ω)
   ・Mode 1  : 外部CARDから 5V受電!                         ├──▶ U301 (ATtiny1616 VDD)      │   R = EFUSE_FLT_N (上流5.1k+10k)
   ・Pins 6,7,8: PA4(DE), PA1(TX), PA2(RX/LUT0-IN2)         ├──▶ U201 (TP181A2-CR)          │   B = Q501 AO3400A ◀── USB_COM_DET
   ・※PA0(UPDI) は IDC 非露出!                              ├──▶ U404 (SN74LVC1G17 VCC)     └─ LED502 (LED_MCU / 1ピン):
                                                            └──▶ U402 (CH342K VIO: 待機~2µA)    アンバー (R 1k + G 2.2k)
  [ USB-COM (16P Type-C: J401) ] ──▶ [ U401: USBLC6-2SC6 ] ──▶ D+/D- ──▶ [ U402: WCH CH342K ]  ◀── Q502 (AO3400A) ◀── 1kΩ ◀── PB4
   (THT4足 / CC 5.1kΩ×2)                                                 (VDD5=USB_COM_VBUS / VIO=3V3)
         │ USB_COM_VBUS (5V: CH342K自給のみ・本体非給電)                  ├─ Port 0: D402 (BAT54WS) ──▶ PA0 (UPDI: 47kΩ PU)
         ├──▶ U402 VDD5 (1µF バイパス)                                   └─ Port 1: UART 直結 ───────▶ PB2 (TX), PB3 (RX: 100kΩ PU)
         └──▶ [ 47kΩ/47kΩ 分圧 (~53µA) ] ──▶ [ U404: SN74LVC1G17 (Ioff保証) ] ──▶ (USB_COM_DET)
                                                                                    ├──▶ [ R304: 10kΩ ] ──▶ PB5 (ADX_USB_COM_DET) ★
                                                                                    └──▶ Q501 ゲート (100kΩ PD) → LED_SYS 青
```

### 回路設計・レイアウト時の必須チェックポイント
1. **`PA0 (UPDI)` のオンボード専用化 ＆ プルアップ（12V HV-UPDI 厳禁）**:
   - `PA0` は IDC 20P コネクタへ一切引き出さない（HV ノイズ・誤リセット経路の物理遮断）。
   - `U402 (CH342K)` Port 0（`BAT54WS-7-F` 経由）へ基板上最短配線で直結し、`47kΩ` の弱プルアップ（PA0 0.25mA シンク上限適合）を配置する。なお `U402.9 (RXD0)` 直結のため **12V HV-UPDI 印加厳禁**（`FUSE.SYSCFG0.RSTPINCFG = 0x1` 固定）。
2. **`PB5 (USB_COM_DET)` の非回り込み保証 ＆ 誤出力保護**:
   - `U404 (SN74LVC1G17DBVR)` は `VCC = 3V3` かつ `I_OFF ≤ 10 µA` 部分電源遮断保証品であるため、`3V3 = 0V`（本体無通電）で `USB-COM` だけ先挿ししても `USB_COM_DET` への回り込み電流はゼロ。さらに `R304 (10kΩ)` 直列保護抵抗を挟んで `PB5` へ入力し、FW 誤出力時のプッシュプル衝突も物理防止する（`AUD-05` 対策）。また入力分圧 `47k/47k` により `U401` サージクランプ（`12V`）時も `U404.2 ≤ 6.144V < 7.0V` 絶対最大定格未満に収める（`AUD-07` 対策）。
3. **`CH342K` デュアル電源構成とホットプラグ・非接続挙動**:
   - WCH 公式デュアル電源（`VDD5 = USB_COM_VBUS` / `VIO = 3V3`）により、未接続時はコア非通電（`VIO→VDD5` 逆流ゼロ、`~2µA` typ）、`USB-COM` 接続時は本体 `3V3` 負荷変動 `0 mA` で即起動する。初号機 Bring-Up にて未接続・挿抜過渡時の `PA0/PB3` 電位安定性と Android OTG ホットプラグを実測確認する（`AUD-06`）。
4. **`VBUS 4.5〜5.5V`（`5V ±10%`）MUST 耐性・12V 誤挿し保護・保護協調**:
   - **3.3V LDO (`U102`)**：**TI `TPS70933DBVR`** (`C89347`: 30V 動作 / 32V 絶対最大・`1µA` $I_Q$・`-40〜+125℃`、`EN` ピン意図的 N.C.) を採用。
   - **OVLO ＆ `FLT` 保護**：`U101 (TPS259470ARPWR)` の OVLO は `5.90V` typ（`47k/12k`、`5.5V` 非誤遮断保証）、`AUXOFF||FLT#` は `D102 (MMSZ5231BT1G 5.1V)` で `< 6.5V` 保護。底面中央バーは **Pin 5/6 (`VBUS`) HotRod パッドであり GND ビア直下配置厳禁**（Top 銅箔ベタ放熱）。
   - **TVS 選定**：上流 `D101`・下流 `D103` ともに単方向 **`SMF12A`**（$V_{RWM}=12\text{V}$, $V_C \le 19.9\text{V} < 21\text{V}$ `U101 OUT` / `< 30V` `U102 IN`）を採用し、12V 誤挿し無傷保護と負電圧保護を両立。
   - **受動部品・`One Net, One Rule`**：全 MLCC は **50V X7R** で統一。2A 幹線（`USB_POW_VBUS` / `VBUS_EFUSE` / `VBUS_PROT`）からの細線分岐（ケルビン・分圧・LDO・LED）は `ADX Reducer Pad (NT*)` でネット分離し、`POWER_2A` の細線化を CAD DRC で 100% 防止する。
5. **シャント抵抗のケルビン配線**:
   - `R201` (`10mΩ` 1W 1206) の両パッド内縁から `NT201`/`NT202`（`ADX_RED_150_020`）経由で専用 `0.20mm` センス配線を `U201 (TP181A2-CR)` Pin 4/5 へ直結し、`PA7` へ入力する。

---

## 5. ADX Pinout (`v5.0` パターン B) ＆ ATtiny1616 全 20 ピン配分【確定】

> [!IMPORTANT]
> 本節の 20P バス配列は **`ADX-BUS-SPEC-v5.0`**（[docs/spec/ADX_PINOUT.md](../../../docs/spec/ADX_PINOUT.md)）として正式改訂済みである（改訂履歴: [ADX_BUS_SPEC_V5_REVISION_PLAN.md](../../../memo/PLAN/ADX_BUS_SPEC_V5_REVISION_PLAN.md)）。

### 5.1 設計判断の要点（パターン B 採用の根拠）
1. **`UPDI (S00)` を ADX 20P バスから完全オミット**:
   - HV（12V）プログラミング兼用ピンである `PA0 (UPDI)` を長いリボンケーブルへ露出させるリスクを排除し、`0Ω` 抵抗のような妥協構造も排する。
   - 他の MCU による Core ボードにおいても、**OWD / PROG（UPDI / SWD / ISP / UF2）は各 Core ボード上に設ける**ことを仕様上のアーキテクチャ前提とし（具体的なコネクタ形態や設置義務までは強制しない）、20P IDC バスは **「純粋な拡張 I/O ＋ 給電専用」** とする。
   - これにより、v4.2 で全 CARD に課していた「`S00` 接続禁止」および「`P02` の `SWCLK` 競合回避用 `0Ω` DNP 推奨」の 2 大例外ルールが規格から完全に消滅する。
2. **`Pin 6` に RS-485 方向制御専用ピン `P03 (UART_DE / XDIR)` を新設**:
   - `Pins 1, 3, 5` を連続 `GND`、`Pin 2 = P01 (AIN)`（真の両側 GND コプレーナシールド）、`Pin 4 = P02 (EXTCLK)`（両側 GND 維持）、`Pin 6 = P03 (UART_DE)` とし、`Pins 7〜20` は v4.2 と物理位置を完全一致させる。
   - **`RS-485 (ハード XDIR)` ＋ `I2C` ＋ `SPI` ＋ `AIN` ＋ `EXTCLK` が 1 ピンの衝突もなく全同時稼働**でき、RS-485 を使わない CARD では `P03` を高機能 3.3V GPIO（`ADC0` / `TCD0 48MHz 12-bit PWM` / `CCL LUT0-OUT`）として自由に活用できる。
3. **RS-485 拡張 CARD 側のフェイルセーフ規約【MUST】**:
   - MCU リセット中・未書込時の Hi-Z 状態でフィールドバスを占有・ロックしないよう、RS-485 拡張 CARD は **`P03 (UART_DE)` に `10kΩ〜100kΩ` のプルダウン抵抗を必ず実装** し、デフォルトを受信状態（DE=LOW）に固定することを規格要件とする。

### 5.2 ADX 20-Pin Bus 配列（`ADX-BUS-SPEC-v5.0` 準拠）

```text
                  【 20-Pin Shrouded / Eject Box Header (Top View) — v5.0 】

                             ┌────────[ Center Key ]────────┐
                GND     [ 1] │  ●   ●  │ [ 2]  P01  (AIN)
                GND     [ 3] │  ●   ●  │ [ 4]  P02  (EXTCLK)
                GND     [ 5] │  ●   ●  │ [ 6]  P03  (UART_DE / XDIR)
    (UART_TX)   P04     [ 7] │  ●   ●  │ [ 8]  P05  (UART_RX)
    (I2C_SCL)   P06     [ 9] │  ●   ●  │ [10]  P07  (I2C_SDA)
                GND     [11] │  ●   ●  │ [12]  P08  (SPI_CS)
   (SPI_MOSI)   P09     [13] │  ●   ●  │ [14]  P10  (SPI_MISO)
    (SPI_SCK)   P11     [15] │  ●   ●  │ [16]  GND
                VBUS    [17] │  ●   ●  │ [18]  VBUS
                VBUS    [19] │  ●   ●  │ [20]  VBUS
                             └──────────────────────────────┘
```

### 5.3 ATtiny1616-MNR（QFN-20-EP）全 20 ピン確定配分（1 本の過不足なし）

| QFN | ポート | rev6 接続先 | ADX 論理 ID / マクロ | 役割・ペリフェラル機能 |
| :---: | :--- | :--- | :--- | :--- |
| **19** | **`PA0`** | `CH342K` Port 0 (`D402 BAT54WS`) | *(オンボード専用)* | **UPDI（IDC 非露出・47kΩ PU・12V HV 厳禁）** |
| **12** | **`PB2`** | `CH342K` Port 1 RX (`U402.6`) | `ADX_USB_TX` | `USART0 TxD (Def)` / SoftwareSerial TX（`Serial.begin()` 初期値） |
| **11** | **`PB3`** | `CH342K` Port 1 TX (`U402.5`) | `ADX_USB_RX` | `USART0 RxD (Def)` / SoftwareSerial RX（MCU 側 100kΩ PU） |
| **7** | `PA6` | `CN1` Pin 2 | **`P01`** (`ADX_AIN`) | `ADC0 AIN6` / `DAC0 OUT` / Async Int（Pin 1 & 3 GND 保護） |
| **2** | `PA3` | `CN1` Pin 4 | **`P02`** (`ADX_CLK`) | `EXTCLK` / `TCB1 WO` / `ADC0 AIN3`（Pin 3 & 5 GND 保護） |
| **5** | **`PA4`** | **`CN1` Pin 6** | **`P03`** (`ADX_DE`) | **`USART0 XDIR (Alt)`** / `TCD0 WOA` / `LUT0-OUT` / `ADC0 AIN4` |
| **20** | **`PA1`** | **`CN1` Pin 7** | **`P04`** (`ADX_TX`) | **`USART0 TxD (Alt)`** / `LUT0-IN1` / `ADC0 AIN1` |
| **1** | **`PA2`** | **`CN1` Pin 8** | **`P05`** (`ADX_RX`) | **`USART0 RxD (Alt)`** / **`LUT0-IN2`** / Async Int / `ADC0 AIN2` |
| **14** | `PB0` | `CN1` Pin 9 | **`P06`** (`ADX_SCL`) | `TWI0 SCL (Def)` / `ADC0 AIN11` |
| **13** | `PB1` | `CN1` Pin 10 | **`P07`** (`ADX_SDA`) | `TWI0 SDA (Def)` / `ADC0 AIN10` |
| **18** | `PC3` | `CN1` Pin 12 | **`P08`** (`ADX_CS`) | `SPI0 SS (Alt)` / `TCA0 WO3*` / `ADC1 AIN9` |
| **17** | `PC2` | `CN1` Pin 13 | **`P09`** (`ADX_MOSI`) | `SPI0 MOSI (Alt)` / `EVOUT2` / `ADC1 AIN8` |
| **16** | `PC1` | `CN1` Pin 14 | **`P10`** (`ADX_MISO`) | `SPI0 MISO (Alt)` / `TCD0 WOD` / `ADC1 AIN7` |
| **15** | `PC0` | `CN1` Pin 15 | **`P11`** (`ADX_SCK`) | `SPI0 SCK (Alt)` / `TCD0 WOC` / `TCB0 WO*` / `ADC1 AIN6` |
| **6** | **`PA5`** | `VBUS_PROT` 1/2 分圧 | `ADX_VBUS_VSENSE` | 幹線電圧計測 (`ADC0 AIN5` / 0〜6.60V) |
| **8** | **`PA7`** | `TP181A2-CR` OUT | `ADX_VBUS_ISENSE` | 供給電流計測 (`ADC0 AIN7` / 1.00 V/A / 0〜3.30A) |
| **10** | **`PB4`** | **`LED_MCU` (`Q502 AO3400A`, `1kΩ` 直列)** | **`ADX_LED`** | **ユーザー/AI 制御ステータス LED（Active-HIGH、`TCA0 WO1*` ハード PWM、100kΩ PD）** |
| **9** | **`PB5`** | **`USB_COM_DET` (`R304 10kΩ` 経由)** | **`ADX_USB_COM_DET`** | **Mode 3 (`USB-COM`) 接続検知入力（Active-HIGH、`BOTHEDGES`/`LEVEL` 深睡眠復帰対応）** |
| **4 / 3 / 21** | `VDD` / `GND` / `EP` | `3V3` / `GND` | — | 電源・グラウンド・サーマルパッド |

### 5.4 `PORTMUX` 運用ルール（rev6 確定版）

| レジスタ / ビット | 設定値 | Arduino (`megaTinyCore`) | 動作・用途 |
| :--- | :---: | :--- | :--- |
| `PORTMUX.CTRLB.USART0` | **`0` (Default / リセット初期値)** | `Serial.swap(0)` *(既定)* | **オンボード USB (`PB2`/`PB3` → `CH342K` Port 1)**。`Serial.begin()` のみで即動作 |
| `PORTMUX.CTRLB.USART0` | **`1` (Alternate)** | `Serial.swap(1)` | **IDC 拡張バス (`PA1`/`PA2` + `PA4 XDIR` + `PA2 LUT0-IN2`)**。RS-485 / LIN 稼働時。同時に `PB2`/`PB3` を **SoftwareSerial** として再利用可能 |
| `PORTMUX.CTRLB.TWI0` | `0` (Default 必須) | `Wire.swap(0)` *(既定)* | IDC バス I2C (`P06`/`P07`: `PB0`/`PB1`) |
| `PORTMUX.CTRLB.SPI0` | `1` (Alternate 必須) | `SPI.swap(1)` | IDC バス SPI (`P08`〜`P11`: `PC3`〜`PC0`) |
| `PORTMUX.CTRLC.TCA01` | `1` (Alternate / シングルモード) | `analogWrite(ADX_LED, v)` | `PB4` (`ADX_LED`) の 16-bit ハード PWM 出力（I2C / UART と無干渉） |

### 5.5 標準ヘッダ定義（`ADX_CORE_U_rev6.h`）

```cpp
#pragma once
#include <Arduino.h>

// ADX 20-Pin Bus (v5.0) Logical Pin IDs (P01-P11, S00 omitted)
#define ADX_P01          PIN_PA6  // AIN / DAC0
#define ADX_P02          PIN_PA3  // EXTCLK / TCB1 PWM
#define ADX_P03          PIN_PA4  // UART_DE (USART0 Alt XDIR) / TCD0 WOA / LUT0-OUT
#define ADX_P04          PIN_PA1  // UART_TX (USART0 Alt TxD)
#define ADX_P05          PIN_PA2  // UART_RX (USART0 Alt RxD / LUT0-IN2)
#define ADX_P06          PIN_PB0  // I2C_SCL
#define ADX_P07          PIN_PB1  // I2C_SDA
#define ADX_P08          PIN_PC3  // SPI_CS
#define ADX_P09          PIN_PC2  // SPI_MOSI
#define ADX_P10          PIN_PC1  // SPI_MISO
#define ADX_P11          PIN_PC0  // SPI_SCK

// Standard Bus Function Aliases
#define ADX_AIN          ADX_P01
#define ADX_CLK          ADX_P02
#define ADX_DE           ADX_P03
#define ADX_TX           ADX_P04
#define ADX_RX           ADX_P05
#define ADX_SCL          ADX_P06
#define ADX_SDA          ADX_P07
#define ADX_CS           ADX_P08
#define ADX_MOSI         ADX_P09
#define ADX_MISO         ADX_P10
#define ADX_SCK          ADX_P11

// CORE-U rev6 Onboard USB Serial (SoftwareSerial pins when Serial.swap(1) is active)
#define ADX_USB_TX       PIN_PB2  // USART0 Def TxD
#define ADX_USB_RX       PIN_PB3  // USART0 Def RxD

// CORE-U rev6 Onboard AI Observability, 3-Mode Detection & Status LED
#define ADX_VBUS_VSENSE  PIN_PA5  // ADC0 AIN5 (0.50 V/V, 0.0-6.6V)
#define ADX_VBUS_ISENSE  PIN_PA7  // ADC0 AIN7 (1.00 V/A, 0.0-3.3A, TP181A2-CR)
#define ADX_LED          PIN_PB4  // Active-HIGH (TCA0 WO1* Hardware PWM, 100k PD)
#define ADX_USB_COM_DET  PIN_PB5  // Active-HIGH (USB-COM Connected / Mode 3 Detect, Sleep Wake)
```

---

## 6. LED ＆ 3 Mode 自己認識設計（案 1 採用）【確定】

設計優先順位（**① 耐熱性 → ② 観測性 → ③ 視認性**）に基づき、余剰 2 ピンを **`PB4 = LED_MCU`（単色ハード PWM）** と **`PB5 = USB_COM_DET`（Mode 3 検知）** へ割り当てる「案 1」を採用する。

### 6.1 3 Mode 完全自己認識ロジック（`PB5` × `PA7`）
`PB5 (ADX_USB_COM_DET)` の導入により、ファームウェアは追加コストほぼゼロ（`10kΩ` 抵抗 1 本）で **現在の運用モードを 3 状態すべて 100% 自己認識** できる。

| `ADX_USB_COM_DET` (`PB5`) | `ADX_VBUS_ISENSE` (`PA7`) | 判定される運用モード | 推奨ファームウェア振る舞い例 |
| :---: | :---: | :--- | :--- |
| **`LOW`** | **`≈ 0 mA`** *(逆流阻止中)* | **Mode 1: Full embedded mode** | IDC 外部受電中。USB 関連処理・SoftwareSerial を完全停止し、RS-485/LIN 制御や省電力へ専念 |
| **`LOW`** | **`> 0 mA`** *(本体消費 ≥ 6mA)* | **Mode 2: Semi embedded mode** | `USB-POW` 受電中。V/I/W 監視・負荷保護を行いつつスタンドアロン稼働 |
| **`HIGH`** | 任意 *(通常 > 0 mA)* | **Mode 3: Debug mode** | PC / AI / Android GOT 接続中。`PB5` 割込（Power-Down 深睡眠からも `BOTHEDGES`/`LEVEL` で直接復帰可）を契機に USB コンソール／テレメトリ配信を自動起動 |

### 6.2 2 系統オンボード LED 仕様（同一パッケージ `HVRTB-3433EPX` ×2）
3D プリント筐体（8858 ライトパイプ・覗き穴）の光学位置・高さを揃え、かつ Extended 部品種を増やさないため、`LED_SYS`・`LED_MCU` ともに車載 `-40℃〜+110℃` 品 **`HVRTB-3433EPX` (`C5246356`)** を 5V 駆動＋ローサイド **`AO3400A` (`C20917`)** で用いる。

| 系統 | リファレンス | 制御元 | 点灯仕様・役割 |
| :--- | :--- | :--- | :--- |
| **System LED**<br>*(ハード直結 / 0 ピン)* | **`LED_SYS`**<br>(`LED501`) | ・G: `VBUS_PROT` (`2.2k + 0805 0Ω`)<br>・B: `USB_COM_DET` → `Q501 AO3400A` (`1k`)<br>・R: 上流 `USB_POW_VBUS` + `EFUSE_FLT_N` (`5.1k + 10k` ブリード) | ・**緑**：通常通電（Mode 1 / Mode 2 正常）<br>・**シアン（G+B）**：Mode 3 Debug / PC・GOT 接続中<br>・**赤単独**：eFuse 遮断異常（短絡・過熱・OVLO）<br>・*(注：Mode 1/2 同時給電の逆流阻止中は黄/橙点灯)* |
| **User / AI LED**<br>*(MCU 制御 / 1 ピン)* | **`LED_MCU`**<br>(`LED502`) | **`PB4` (`ADX_LED`)**<br>→ `1kΩ` 直列 → `Q502 AO3400A`<br>`TCA0 WO1*` ハード PWM (1–2kHz) | **Arduino UNO `D13` の思想を継承した単色・ハード PWM ステータス灯**。<br>発光色は **アンバー（R `1kΩ` + G `2.2kΩ` 並列、計 `~4.26 mA @ 5V`、青ダイ Pin 2/3 は意図的 N.C.）** で確定 |

### 6.3 `LED_MCU`（`ADX_LED`）標準ステータス表現規約（推奨パターン）
ハードウェア `TCA0` PWM により CPU 負荷ゼロで輝度を自在制御できるため、標準ライブラリ／`AI-Firmata` では以下の 5 段階セベリティ表現を推奨規約とする：

| レベル | 発光パターン | 意味・ユースケース |
| :--- | :--- | :--- |
| **`OFF`** | 消灯（Duty `0%`） | 待機 / 省電力 / 暗所運用 |
| **`INFO`** | **ぼんやり点滅（PWM 呼吸点滅 / Breathing）** | 正常稼働（ハートビート）・アイドル・*AI's First Blink* |
| **`WARNING`** | **間欠点滅（例：2 秒周期の短点滅）** | 注意状態・軽微なリトライ・温度/電流しきい値接近 |
| **`ERROR`** | **はやい点滅（例：5〜10 Hz 高速点滅）** | 通信断・センサー異常・要確認エラー |
| **`CRITICAL`** | **全灯（Duty `100%` 連続点灯）** | 重大異常・緊急停止・フェイルセーフロック |

### 6.4 ディープスリープ向け省電力チューニング【OPTION / MAY（MUST ではない）】
Mode 1（`Full embedded mode`）における Power-Down / Standby ディープスリープ運用（詳細は [deep_sleep_potential.md](deep_sleep_potential.md) 参照）のポテンシャルをさらに高めるため、回路図・アートワーク設計時に以下の **コスト `$0` 省電力チューニングを任意オプション（OPTION / MAY）** として検討・敷設してよい。

> [!NOTE]
> **適用原則（非必須・優先順位の厳守）**:  
> 本項のチューニングは **MUST 要件ではない**。§1.2 の設計優先順位（**① 耐熱性・耐振動性 → ② 観測性（ADC 精度・ノイズ耐性） → ③ 視認性**）や、8858 基板レイアウト制約・量産性・低温（`-40℃`）時特性と**最終的に矛盾が生じる場合は、無理に採用せず標準定数（`10kΩ` 分圧 / `0Ω` 抵抗なし・標準 LED 電流）を優先する**。

| オプション項目 | 標準チューニング案（OPTION） | 期待効果（Mode 1 睡眠時） | 矛盾・見送り判断基準（非 MUST 条件） |
| :--- | :--- | :--- | :--- |
| **① `VBUS_VSENSE` 分圧の高抵抗化** | `10kΩ + 10kΩ` → **`100kΩ + 100kΩ` ＋ `0.1µF X7R`** | 待機電流 `250µA` → **`25µA`**（約 `225µA` 削減） | `+85℃` 高温時の `PA5` リーク電流・ADC サンプリング誤差・外来ノイズ耐性への悪影響が観測・懸念される場合は `10kΩ` を維持 |
| **② `LED_SYS` 緑の低電流化 ＆ 脱着式 `0Ω` 抵抗ブリッジ** | 緑 LED 電流を **`0.5〜1.0 mA`** 級へ適正化し、制限抵抗 `R_LED_G` と直列に **大きめの `0Ω` 抵抗（`0805` Basic 推奨、最小 `0603` / デフォルト実装）** を配置。<br>・**配置指針**：周辺部品と干渉しない基板側面・端寄りの作業しやすい位置に配置し、`JP_PWR_LED` 等の明瞭なシルクを印字 | ・通常時：約 `1.5〜2.0 mA` 削減<br>・`0Ω` 取り外し（または工場 DNP）時：ボード全体待機 **`~180〜405 µA`（`0.9〜2 mW`）級** へ到達<br>・カッター傷による防湿劣化・OSP 酸化ゼロ。再有効化時はんだブリッジしても `R_LED_G` が直列に残るため LED 焼損リスクゼロ | ・`-40℃` 低温〜`+85℃` 高温での視認性が不足する場合は標準 `2〜3 mA` を優先<br>・アートワーク余白や 8858 キープアウト制約と競合する場合は `0Ω` 抵抗を不採用とする |

---

## 7. 主要部品構成（BOM）＆ コスト試算【確定】

`CORE-U_v2` / `CORE-U_v3`（PBP v3.0 構成）にて全 30 ユニーク品番（`SN74LV4066A`/`AO3401A` 廃止・`CH342K` デュアル電源・`AO3400A`・`SMF12A`・`TPS70933DBVR`・`TPS259470ARPWR`・Type-C LCP 確定品）の 3 点突合を完了。120 pcs ロット想定パーツ原価は **約 `\$4.97 / 枚`**（上限 `\$6.50` に対し `\$1.53` の余裕・想定売価 `\$26.00` 以内）で確定している。

### 確定済み主要実型番一覧（`parts.sqlite` 検証済）
1. **Type-C コネクタ**: `USB-POW` = **`HH 6P TYPE-C (Y026X)` (`C52711237`)** / `USB-COM` = **`UC09-0B16F00P11` (`C36936538`)**（いずれも THT 4 足シェル・LCP・`-40〜+85℃`）。
2. **高耐圧 3.3V LDO (`U102`)**: **TI `TPS70933DBVR` (`C89347`)**（30V 動作・150mA・1µA $I_Q$・`-40〜+125℃`）。
3. **保護 TVS (`D101`/`D103`)**: 単方向 **`SMF12A` (`C178259`)**（$V_{RWM}=12\text{V}$, $V_C \le 19.9\text{V}$, 200W, `-55〜+150℃`）。
4. **スマート eFuse (`U101`)**: **TI `TPS259470ARPWR` (`C3662799`)**（Auto-Retry・OVLO `5.90V` typ `47k/12k`・UVLO `≤ 4.16V` `47k/20k`・ILIM `~2.78A` `1.2k`・`D102 MMSZ5231BT1G` 5.1V ツェナー保護）。
5. **LED ＆ 駆動**: **`HVRTB-3433EPX` (`C5246356`)** ×2 ＋ **`AO3400A` (`C20917`)** ×2（`LED_MCU` = アンバー `R 1kΩ + G 2.2kΩ` 並列、`Q502` ゲート `1kΩ` 直列抵抗、`LED_SYS` 赤 `5.1kΩ + 10kΩ` ブリード、緑 `2.2kΩ + 0805 0Ω` 脱着ジャンパ）。

---

## 8. 検証・実証試験計画【ドラフト】

§2 で定めた 3 Mode 温度仕様（特に **Mode 1: `-40℃ 〜 +85℃` 理論仕様**）、§5 の `ADX-BUS-SPEC-v5.0` 通信、§6 の 3 Mode 自己認識を実測データで裏付け、正式仕様値へ昇格させるための試験項目を以下に定義する。

1. **恒温槽による温度実証試験（Mode 1: `-40℃` ＆ `+85℃` 連続稼働）**:
   - IDC 経由 5.0V 受電・`USB-COM`/`USB-POW` 非接続状態でのコールドスタート（`-40℃`）および高温連続稼働（`+85℃`、連続 24〜72 時間目安）。
   - ATtiny1616 内蔵温度センサ、`VBUS_VSENSE`、`LED_MCU` 輝度、および拡張バス経由通信（UART / LIN / I2C / SPI）の異常・リセット・エラー率を計測。
   - **回復試験**: `+85℃`（および保存ストレス `+100℃` 付近）曝露後に常温へ戻し、`USB-COM` を接続して `CH342K` の UPDI / UART 2 ポートが正常復帰することを確認。
2. **Mode 2 / Mode 3 熱・負荷ディレーティング ＆ `VBUS 4.5〜5.5V` 両端検証**:
   - `USB-POW` から 5V 2.0A 連続出力時の `TPS259470`・`10mΩ` シャント・基板表面温度上昇をサーモグラフィ／熱電対で実測し、Mode 2 (`-20〜+70℃`) の電流ディレーティング曲線を策定。
   - 安定化電源により `VBUS = 4.50V` および `5.50V`（Mode 1 IDC 受電・Mode 2 USB-POW 受電の双方）での正常動作、`5.50V` 定常時の OVLO 非誤遮断、および活線挿抜リンギング波形（LDO 入力端）をオシロスコープで実測確認。
3. **電流・電圧計測（`VBUS_ISENSE` / `VBUS_VSENSE`）温度ドリフト検証**:
   - 常温・低温・高温での `TP181A2-CR`（`PA7`）+ `10mΩ` および `PA5` 分圧の精度検証。
4. **`CH342K` 非接続遮断・`PB5` 3 Mode 自己認識 ＆ ホットプラグ検証**:
   - Mode 1/2 での待機電流（目標 `6〜7mA`）および `USB-COM` 単独先挿し時の `PB5` / `PA0` / `PB2` / `PB3` 回り込み電流ゼロを実測。
   - `PB5 (ADX_USB_COM_DET)` による Power-Down 深睡眠からの `USB-COM` 挿入復帰、および `PA7 (ISENSE)` 併用での Mode 1 / Mode 2 / Mode 3 自動判定を実機検証。
   - PC（Windows / Linux / macOS）および Android OTG でのホットプラグ安定性を確認。
5. **拡張バス RS-485 (`XDIR` + `LINAUTO`) ＆ USB SoftwareSerial 同時運用検証**:
   - `Serial.swap(1)` でハード `USART0`（`PA1`/`PA2` + `PA4 XDIR` + `PA2 LUT0-IN2`）を絶縁 RS-485 CARD へ接続した状態で、① `-40〜+85℃` での `LINAUTO` 自動ボーレート通信、② `PA4 (XDIR)` ガードタイム波形と未起動時プルダウンによるバス非占有、③ `PB2`/`PB3` SoftwareSerial による USB デバッグ出力同時稼働のエラー率を検証。

---

## 9. 改訂・決定履歴（Decision & Revision Log）

| 版 | 日付 | 主な決定・追記内容 |
| :---: | :---: | :--- |
| **v0.1** | 2026-11-27 | 初版作成。CORE-U rev6 の ADX フラッグシップ化・CORE-A の付加価値型派生ボードへの位置づけ変更を確定。PLC 耐熱性ベンチマーク（[plc_thermal_benchmark_report.md](plc_thermal_benchmark_report.md)）に基づき 3 Mode 耐熱仕様（Mode 1: `-40〜+85℃` 理論仕様＋後日試験実証）を確定。 |
| **v0.2** | 2026-11-27 | **§5 を確定化**：`ADX-BUS-SPEC-v5.0`（パターン B）を採用し、`UPDI (S00)` を IDC バスから完全オミット（HV ノイズ対策・プログラミング責務の Core 側集約）、`Pins 1, 3, 5 = GND`、`Pin 6 = P03 (UART_DE / PA4 XDIR)` 新設、論理ピン `P01`〜`P11` 連番化、RS-485 CARD 側 `UART_DE` プルダウン必須規約を策定。ATtiny1616 の UART 逆転（USB=`PB2`/`PB3` 初期値＆SoftwareSerial、IDC=`PA1`/`PA2`+`PA4`）と観測系（`PA5`/`PA7`）を確定。規格改訂計画を [ADX_BUS_SPEC_V5_REVISION_PLAN.md](../../../memo/PLAN/ADX_BUS_SPEC_V5_REVISION_PLAN.md) として立案。 |
| **v0.3** | 2026-11-28 | **§6 を確定化（案 1 採用・アーキテクチャ仕様完成）**：`PB4 = ADX_LED`（`LED_MCU`、車載 110℃ `HVRTB-3433EPX`・`TCA0 WO1*` ハード PWM 単色ステータス灯、`INFO`/`WARNING`/`ERROR`/`CRITICAL` 表現規約定義）、`PB5 = ADX_USB_COM_DET`（`USB_COM_EN` 読込・深睡眠復帰対応・`PA7` 併用による 3 Mode 完全自己認識）を確定。§4 回路ブロック図・§5 全 20 ピン表・`ADX_CORE_U_rev6.h`・§7 BOM・§8 試験計画をすべて整合更新。 |
| **v0.4** | 2026-11-28 | **§6.4 を追記**：[deep_sleep_potential.md](deep_sleep_potential.md) に基づき、Mode 1 睡眠時の `$0` 省電力チューニング（`VBUS_VSENSE` `100k/100k` 化、`LED_SYS` 緑の低電流化＋カット可能ソルダージャンパ）を **OPTION / MAY（上位優先順位やレイアウト・精度と矛盾する場合は見送り可、MUST ではない）** として明記。 |
| **v0.5** | 2026-11-28 | **§6.4 を精査更新**：`LED_SYS` 緑の省電力オフ手段をカット可能ソルダージャンパから **大きめパッケージの脱着式 `0Ω` 抵抗ブリッジ（`0805` Basic 推奨・基板端寄りの作業しやすい位置へ明示配置）** へ変更。パターンカットによる防湿劣化・OSP 酸化を回避しつつ、工場 PCBA DNP 量産および安全な再ブリッジ復帰を両立（引き続き OPTION / 非 MUST 扱い）。 |
| **v0.6** | 2026-11-28 | **`VBUS 4.5〜5.5V` (`5V ±10%`) MUST 規格整合 ＆ 旧記述の混乱解消**：`VBUS_PROT` を `4.5〜5.5V` MUST へ更新し、6.0V 絶対最大定格 LDO（旧 `TLV75533`）および `5.0V` 逆動作 TVS（旧 `SMF5.0CA`）を廃止。LDO は動作耐圧 `≥ 10V`（第一候補 `TI TPS70933DBVR` / 30V・`1µA` $I_Q$）、TVS は $V_{RWM} \ge 6.0\text{V}$、OVLO は `5.5V` 非誤遮断、MLCC は `25V` X7R 推奨を MUST/SHOULD として明文化。旧 `rev5` 由来で矛盾していた「9V〜12V 誤印加時…」記述を削除し、規格外高電圧 USB Type-C 誤挿し方針は独立検討メモ [usb_pow_overvoltage_study.md](usb_pow_overvoltage_study.md) へ切り分け。 |
| **v0.7** | 2026-12-01 | **`CORE-U_v2` 独立監査 ＆ `CORE-U_v3` PBP v3.0 構成へ SSOT 同期（`AUD-08` 解消）**：① `CH342K` WCH 公式デュアル電源直結構成（`VDD5=USB_COM_VBUS` / `VIO=3V3`）により旧 `SN74LV4066A`/`AO3401A` 廃止、② `SN74LVC1G17DBVR` Mode 3 検知（`47k/47k` 分圧で `AUD-07` 解消、`R304 10kΩ` 直列で `AUD-05` 解消）、③ `AO3400A` LED 駆動・アンバー確定・`5.1k+10k` 赤異常灯、④ `SMF12A` 12V 誤挿し保護・全 30 品番確定、⑤ `AUD-04`（`CH342K VIO`・Type-C `+85℃` 動作の §8 恒温槽実証注記）および `ADX Reducer Pad` による `One Net, One Rule` を反映。 |
