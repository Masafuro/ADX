<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立データシート・バス規格監査レポート — `S10_BUS_IDC20P`

- **対象ページ**: `S10_BUS_IDC20P`（ADX-BUS v5.0 20P IDC Eject Header / ADX CORE-U v2）
- **Parent 部品**: `CN301` — BOOMELE `2.54-2*10PStraight Header` (`C9039`, THT 2.54mm 2×10P 牛角エジェクトヘッダ, `3A/pin`, `-55〜+105℃`, PBT UL94V-0)
- **監査手法**: 別コンテキスト `research` サブエージェント（`6f524c84-06a2-41af-be47-80493283095c`）による一次資料のみの独立・敵対的監査
- **監査実施日**: 2026-11-30
- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0件` / `WARN: 4件` / `NOTE: 4件`）

> **判定根拠**: `CN301` 全 20 ピン配列は `ADX-BUS-SPEC-v5.0`（`docs/spec/ADX_PINOUT.md`）、凍結済 `S09_MCU_ATTINY1616`、`S07_LDO_TPS70933`、および `S08_SENSE_TP181A2` と **100% 整合**しており、旧 `v4.x` (`UPDI`) 混入ゼロ。電気定格（`3A/pin` × 4 並列 `VBUS_PROT` / 5 並列 `GND`）・接触抵抗・耐圧・温度マージン（`-55〜+105℃`）・BOM / Netlist / DRC / `schematic.png` すべて `FAIL` ゼロで **回路図変更なしで Freeze 可能**。4 件の `WARN` はすべて PCB / PCBA 工程への実務引継ぎ事項（PBT はんだ耐熱・スルーホール径＆キー溝方向・未嵌合時 ESD・ラッチ高さ図面差異）。

---

## 1. 全 20 ピン照合表（`CN301` vs `ADX-BUS-SPEC-v5.0` vs 凍結済 `S09`/`S07`/`S08`）

| IDC Pin | `S10 netlist.json` | `S10` Port / Flag | `ADX-BUS-SPEC-v5.0` (`ADX_PINOUT.md` §3) | 凍結済 `S09` (`U301`) / 電源幹線 | `S09` 方向 | 判定 |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: |
| **1** | `GND` | `F_GND_CN_135` | `GND`（外縁 ESD / `P01` ガード ①） | Global `GND` | — | **PASS** |
| **2** | `ADX_P01_AIN` | Port `BI` | `P01 / AIN`（Pin 1 & 3 コプレーナガード） | `U301.7` (`PA6` / `ADC0 AIN6` / `DAC0`) | `BI` | **PASS**（`UPDI` 非露出） |
| **3** | `GND` | `F_GND_CN_135` | `GND`（`P01` ガード ② / `P02` ガード ①） | Global `GND` | — | **PASS** |
| **4** | `ADX_P02_CLK` | Port `BI` | `P02 / EXTCLK`（Clock / PWM / GPIO） | `U301.2` (`PA3` / `EXTCLK` / `TCB1`) | `BI` | **PASS** |
| **5** | `GND` | `F_GND_CN_135` | `GND`（`P02` ガード ② / UART シールド） | Global `GND` | — | **PASS** |
| **6** | `ADX_P03_DE` | Port `BI` | `P03 / UART_DE`（RS-485 `XDIR`, CARD 側 PD 必須） | `U301.5` (`PA4` / `USART0 XDIR` Alt) | `BI` | **PASS** |
| **7** | `ADX_P04_TX` | Port `BI` | `P04 / UART_TX`（3 線フィールド UART） | `U301.20` (`PA1` / `USART0 TxD` Alt) | `BI` | **PASS** |
| **8** | `ADX_P05_RX` | Port `BI` | `P05 / UART_RX`（LIN / Break / Wake） | `U301.1` (`PA2` / `USART0 RxD` Alt) | `BI` | **PASS** |
| **9** | `ADX_P06_SCL` | Port `BI` | `P06 / I2C_SCL`（オープンドレイン, CARD 側 PU 要） | `U301.14` (`PB0` / `TWI0 SCL` Def) | `BI` | **PASS** |
| **10** | `ADX_P07_SDA` | Port `BI` | `P07 / I2C_SDA`（オープンドレイン, CARD 側 PU 要） | `U301.13` (`PB1` / `TWI0 SDA` Def) | `BI` | **PASS** |
| **11** | `GND` | `F_GND_CN_11` | `GND`（I2C / SPI 間シールドバリア） | Global `GND` | — | **PASS** |
| **12** | `ADX_P08_CS` | Port `BI` | `P08 / SPI_CS`（Active LOW） | `U301.18` (`PC3` / `SPI0 SS` Alt) | `BI` | **PASS** |
| **13** | `ADX_P09_MOSI` | Port `BI` | `P09 / SPI_MOSI` | `U301.17` (`PC2` / `SPI0 MOSI` Alt) | `BI` | **PASS** |
| **14** | `ADX_P10_MISO` | Port `BI` | `P10 / SPI_MISO` | `U301.16` (`PC1` / `SPI0 MISO` Alt) | `BI` | **PASS** |
| **15** | `ADX_P11_SCK` | Port `BI` | `P11 / SPI_SCK` | `U301.15` (`PC0` / `SPI0 SCK` Alt) | `BI` | **PASS** |
| **16** | `GND` | `F_GND_CN_16` | `GND`（VBUS 短絡防護バリア壁） | Global `GND` | — | **PASS** |
| **17–20** | `VBUS_PROT` | `F_VBUS_PROT_CN` | `VBUS`（`4.5–5.5V DC`, `2–3A`, `2×2` 銅面） | `S07` (`D103`/`C104`/`U102`) & `S08` (`R201`) | Power | **PASS** |

---

## 2. 電気・熱・機械定格検証（`C9039` 原本図面 PDF ＋ `parts.sqlite`）

| 項目 | `C9039` 原本 PDF (`2.54-2*NP`, 20P) | システム負荷・要件 | 判定・マージン |
| :--- | :--- | :--- | :--- |
| **定格電流** | `3A AC DC / pin` (§1-1) | 連続 `2.0A` / eFuse 上限 `3.09A`（`VBUS_PROT` 4 本・`GND` 5 本並列） | **PASS**（`0.50A/pin @ 2A` = `16.7%`、`0.77A/pin @ 3.09A` = `25.8%`） |
| **接触抵抗** | `≤ 20 mΩ / pin` (§1-2) | 往復合成 `≤ 9.0 mΩ`（`5.0 mΩ + 4.0 mΩ`） | **PASS**（`2A` 時 `ΔV ≤ 18mV`, 損失 `≤ 36mW`） |
| **絶縁抵抗 / 耐圧** | `≥ 1000 MΩ` (§1-3) / `550V AC/min` (§1-4) | `5.5V` 定格 / `19.9V` `D103` クランプ | **PASS**（耐圧 `> 27×`、漏れ `≤ 5.5nA`） |
| **動作温度** | **`-55℃〜+105℃`** (§2-1) | Mode 1 `-40℃〜+85℃` | **PASS**（低温 `-15℃` / 高温 `+20℃` マージン） |
| **はんだ耐熱 / 材質** | **`+220℃, 10s max`** (§2-2), `PBT (Black) UL94V-0` (§3-1) | 鉛フリーリフロー（`245–260℃`）不可 | **WARN-1**（ポストリフロー THT 選択/手はんだ専用） |
| **ピン配列・ピッチ** | `2.54 × 2.54 mm`, `B = 22.86 ± 0.2 mm` | `parts.sqlite`: `dx = -11.43..+11.43` (`22.86mm`), `dy = ±1.27` | **PASS**（完全一致） |
| **角ピン径 vs 穴径** | `0.64 ± 0.05 mm` 角ピン（最大対角 `0.976 mm`）、推奨穴 `Ø1.00 mm` | `8858` §3 規定 `Ø1.10 mm` (`43 mil`)、パッド `1.524 mm` | **WARN-2**（ドリル径 `1.05–1.10 mm`＆キー溝 `-Y` 要実寸確認） |
| **外形 vs `8858`** | `A = 44.46 ± 0.4 mm`, 奥行 `8.0 mm`, ラッチ開時幅 `~59.3 mm` | `8858` 中心 `(44.0, 51.0)mm`（M3 ボスまで `~3.3mm`、上端まで `~3.0mm`） | **PASS (XY)** / **WARN-4 (Z 高さ図面矛盾)** |

---

## 3. 指摘事項一覧（Findings: `FAIL = 0`, `WARN = 4`, `NOTE = 4`）

### 警告（`WARN`）

1. **`WARN-1`：`C9039` PBT 樹脂のはんだ耐熱（`+220℃, 10s max`）と鉛フリー PCBA 工程管理**
   - **根拠**: 原本 PDF §2-2 (`+220℃, 10s max`) / §3-1 (`PBT UL94V-0`)。PBT は `223–225℃` 付近で軟化するため鉛フリーリフロー（`245–260℃`）投入厳禁。鉛フリーフローや手はんだ（`320–350℃`）でも加熱過多でハウジング変形・ラッチ固着のリスクあり。
   - **対策**: PCBA 指示書に「ポストリフロー THT 後付け・短時間接触（`≤ 2–3s/pin`）または耐熱パレット使用」を明記する。量産自動化時は `260℃` 対応 PA6T/PA9T/LCP 互換品への置換も選択肢。

2. **`WARN-2`：スルーホール径公差（`Ø1.00mm` vs 角ピン最大対角 `0.976mm`）およびキー溝（Center Key）向き確認**
   - **根拠**: 角ピン `0.64 ± 0.05mm` の最大対角は `0.976mm`。JLCPCB 標準 PTH 公差（`+0.13 / -0.08mm`）下では公称 `Ø1.00mm` 穴が最小 `0.92mm` まで縮み得る。また `parts.sqlite` の `part_pins` にはドリル径とキー溝向きが含まれない。
   - **対策**: PCB 工程で EasyEDA フットプリント `IDC-TH_HORNBUCKLE-2.54MM-20` の 2D/3D を開き、①仕上り穴径 **`1.05–1.10 mm`**（`8858` §3 準拠・アニュラリング `0.212 mm` 確保）、②**シルクおよび 3D モデルのキー溝（Center Key）が Odd 列（`-Y` 下向き）** であることを必須確認（逆向きでも `180°` 回転せずフットプリント側を修正すること）。

3. **`WARN-3`：露出 20P ヘッダへの `ADX_P01..P11` 直結（未嵌合時 ESD 露出）**
   - **評価**: `spec.md` §1.1 / `ADX_PINOUT.md` の設計思想（`8858` 内部バックプレーン、外界絶縁は拡張 CARD へ委譲、`P01 AIN` 高温リーク回避、`Pin 1 GND` 外縁ガード）に沿った意図的構成であり、`FAIL` ではない。
   - **対策**: 未嵌合取扱い時の ESD 対策と、旧 `v4.x` 誤挿し防止のための **`ADX-BUS v5.0`** シルク表記（`ADX_PINOUT.md` §1, §5.5）を徹底する。

4. **`WARN-4`：原本図面の高さ寸法表記矛盾（`21.60mm` vs `28.0 ± 1.0mm`）と `parts.sqlite` 記録値（`17.5mm`）**
   - **根拠**: 原本 PDF 正面図で左右同一スパンに対し左 `28.0 ± 1.0mm`・右 `21.60mm` と矛盾表記があり、`parts.sqlite` にはシュラウド高さ `17.5mm` のみが記録されている。
   - **対策**: 筐体・スタック設計時は `17.5mm` を信用せず実物サンプルと EasyEDA 3D モデルを実測し、高さ **`≥ 22–29mm`**（メスコネクタ＋ケーブル曲げ含め）とラッチ開時幅 **`~59.3mm`** のキープアウトを確保する。

### 注記（`NOTE`）

- **`NOTE-1` (`VBUS_PROT` サージ・Mode 1 逆給電経路)**: `S10` 側の受動部品レス構成は凍結済 `S07` (`D103 SMF12A` `VC ≤ 19.9V` + `C104 4.7µF`)・`S01` (`C103 4.7µF` + `U101` 逆流阻止) と整合。Mode 1 の外部給電ホットプラグリンギング（`~9–10V`）に対しても全接続 IC が `19.9V` 以上まで耐性を持ち、`U101` 逆流阻止により `VBUS_ISENSE ≈ 0 mA` の Mode 1 自己判定が成立する（Mode 1 幹線過電流保護は給電側 CARD 要件）。
- **`NOTE-2` (成果物・DRC 整合)**: `netlist.json` / `netlist_verify.json` (`13/13` 完全一致) / `sheet.json` / `bom.csv` は完全一致。`drc.json` の 11 件の `SHOWDANDLING` 警告は単独ページ上の 11 本の単ピン境界 NetPort (`ADX_P01..P11`) に 1:1 対応し、エラー 0・浮遊ピン 0。統合ビルド時に自動解消。
- **`NOTE-3` (視覚検査・SSOT 文書注記)**: `schematic.png` は交差 0・文字重なり 0 で非常に明瞭（軽微な体裁として `S01/S07/S08/S09` にあった最上部タイトルバナー注記は省略）。なお `docs/spec/ADX_PINOUT.md` §2 の ASCII 図では `[ Center Key ]` が短辺側に描かれているが、実 PCB は MIL-DTL-83503 / `8858_formfactor.md` §4.1 通り長辺（Odd 列 `-Y`）側とすること。
- **`NOTE-4` (CARD 側必須抵抗)**: `P03 (UART_DE)` の `10k–100kΩ` プルダウンおよび `P06/P07 (I2C)` プルアップを Core 側に置かない点は `ADX_PINOUT.md` §4.3.2 / §5.3 準拠。

---

## 4. PCB レイアウト・PCBA 製造引継ぎチェックリスト

- [ ] **フットプリント検証 (`IDC-TH_HORNBUCKLE-2.54MM-20`)**: 仕上り穴径 **`1.05–1.10 mm`**、Pin 1 座標 `(32.57, 49.73) mm`（コネクタ中心 `(44.0, 51.0) mm`）、**Center Key Notch = `-Y`（Odd 列）** を 2D＋3D で確認。
- [ ] **電源銅面・TVS 近接配置**: Pins `17–20 (VBUS_PROT)` を `2×2` ベタ銅アイランド＋複数ビアで結合し、`S07 D103 (SMF12A)` を `CN301` 入口近傍へ配置。Pins `1, 3, 5, 11, 16 (GND)` を GND プレーン直結し、`P01 (AIN)` / `P02 (EXTCLK)` のコプレーナガードを維持。
- [ ] **機械キープアウト (`8858`)**: ラッチ開時スイング範囲 `X = 14.3–73.7 mm, Y = 46.1–55.9 mm` に背高部品・重要シルクを置かない。実物高さ実測後に筐体 Z 寸法を確定。
- [ ] **必須シルク (`ADX_PINOUT.md` §1, §5.5)**: **`ADX-BUS v5.0`** を大きく明記し、Pin 1 マーカ・`P01–P11`・`GND`・`VBUS (4.5V~5.5V)` を印字。
- [ ] **PCBA 製造指示**: `C9039` (`PBT UL94V-0`, `+220℃ 10s max`) は **リフロー禁止・ポストリフロー THT 選択／手はんだ（短時間接触）専用** として発注指示書へ明記。
