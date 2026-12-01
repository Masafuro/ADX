<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 独立 PDF 敵対的監査レポート：`S10_BUS_IDC20P`（`CN301` / `C9039`）

- **監査対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S10_BUS_IDC20P/`
- **親部品（3M Parent）**: `CN301` — BOOMELE（博穆精密）`2.54-2*10P直牛角`（LCSC: **`C9039`**, Footprint: `IDC-TH_HORNBUCKLE-2.54MM-20`）
- **監査ロール**: 設計コンテキスト隔離・Read-Only 独立ハードウェア監査 AI（`pbp_rules.md` v3.0 R1/R3・`pbp_audit_playbook.md` v3.0 §1–§2 準拠）
- **監査日**: 2026-12-01
- **対象 `sheet.json` SHA-256（R9 証跡）**: `064386a1f6214aa1e1320c5a40f54b4f6452a516c1e79bc8178fb278bf937436`

## 0. 参照一次エビデンス一覧（設計 AI 要約・非一次情報不使用）

| 種別 | 一次資料パス | 検証手法 |
| :--- | :--- | :--- |
| 原本メーカー PDF | `hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/C9039_2.54-2_10PStraight_Header.pdf` | マルチモーダル視覚直接読取（1/1 頁・寸法表・機械図面・電気／耐熱／材質仕様） |
| 回路図 SSOT / 出力 | `2_pages/S10_BUS_IDC20P/{sheet.json, netlist.json, netlist_verify.json, drc.json, bom.csv, placed_pins.json}` | 生 JSON / CSV 直接照合・独立再計算 |
| 実レンダリング回路図 | `2_pages/S10_BUS_IDC20P/schematic.png` | マルチモーダル視覚直接読取 |
| バス規格 SSOT | `docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0`） | 全 20 ピン・電気／機械／保護規約照合 |
| 基板仕様・契約書 | `hardware/CORE-U/rev6/spec.md`（v0.7）, `1_architecture/architecture_contract.md` | 3 Mode 温度仕様・MCU 割当・NetPort／`NT*` 契約照合 |

---

## 1. 監査結果サマリー（P2-01 〜 P2-07）

| ID | 検証カテゴリ | 判定 | 要点（一次エビデンス実測根拠） |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | 全 20 ピンが `ADX-BUS-SPEC-v5.0` に 100% 一致（GND×5：`1,3,5,11,16`、VBUS×4：`17–20`、Pin 6 = `ADX_P03_DE`、`PA0`/`UPDI` 完全不在）。3M Parent 適合。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | `3A/pin`（VBUS 4 本並列 `12A` 定格 vs 最大 `2.0A` → 6 倍余裕、接触抵抗損失 `≤ 36 mW`）、耐圧 `550V AC/min`、動作温度 `-55〜+105℃`（Mode 1 `+85℃` に対し `+20℃` 余裕）。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | Mode 1 受電／Mode 2・3 給電の双方向性、Pin 16 GND 短絡障壁、`PA0/UPDI` 物理隔離を確認。CARD 側 `P03` PD・I2C PU・非通電逆給電回避を明記。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | 受動部品 0 点・意図的 N.C. 0 本（20/20 ピン全結線）。`drc.json` Error `0`・浮遊ピン `0`。単独 `SHOWDANDLING` 警告 11 件はクロスページ NetPort 11 本と 1:1 一致。 |
| **P2-05** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | 2A 幹線直結ページのため `NT*` 配置対象外（`architecture_contract.md` 一致）。`bom.csv` / `netlist.json` とも `NT*` 混入 `0` 件。 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `ok=true` / `errors=0`（13/13 ネット）。`bom.csv` 品番・数量・フットプリント完全一致。`schematic.png` 交差 0・文字重なり 0。 |
| **P2-07** | **下流地雷の明示抽出** | **`WARN`** | 原本 PDF・規格由来の重大下流地雷 **`WARN` 3 件**（①PBT 220℃ 10s リフロー禁止、②角ピン対角 `0.976mm` vs 穴径 `1.00mm` → `1.05–1.10mm` 要確認、③PDF ピン番号未記載 → Center Key `-Y` 奇数側/Pin 1 実フットプリント照合必須）および **`NOTE` 5 件** を抽出。 |

---

## 2. 項目別 敵対的詳細検証

### P2-01：ピン配列 ＆ パッケージ照合 — **`PASS`**

`netlist.json`（`components.gge1.pinInfoMap`）・`sheet.json`・`placed_pins.json`・`schematic.png` を `ADX-BUS-SPEC-v5.0`（`docs/spec/ADX_PINOUT.md`）および `rev6/spec.md` §5.2–5.3 と全 20 ピン 1 本ずつ照合した。

| IDC Pin | `ADX-BUS-SPEC-v5.0` 規格定義 | `rev6/spec.md` MCU 割当 | `netlist.json` 実ネット | `placed_pins.json` (x, y) | 照合 |
| :-: | :--- | :--- | :--- | :---: | :-: |
| **1** | **GND**（外縁シールド / `P01` ガード ①） | GND | `GND` | (540, 520) | PASS |
| **2** | **P01** (`AIN` / 0–3.3V Analog/GPIO) | PA6 (QFN 7) | `ADX_P01_AIN` | (620, 520) | PASS |
| **3** | **GND**（`P01` ガード ② / `P02` ガード ①） | GND | `GND` | (540, 510) | PASS |
| **4** | **P02** (`EXTCLK` / Clock/PWM/GPIO) | PA3 (QFN 2) | `ADX_P02_CLK` | (620, 510) | PASS |
| **5** | **GND**（`P02` ガード ② / UART 隔離） | GND | `GND` | (540, 500) | PASS |
| **6** | **P03** (`UART_DE` / RS-485 `XDIR`) | PA4 (QFN 5) | `ADX_P03_DE` | (620, 500) | PASS |
| **7** | **P04** (`UART_TX`) | PA1 (QFN 20) | `ADX_P04_TX` | (540, 490) | PASS |
| **8** | **P05** (`UART_RX` / LIN Break) | PA2 (QFN 1) | `ADX_P05_RX` | (620, 490) | PASS |
| **9** | **P06** (`I2C_SCL` Open-Drain) | PB0 (QFN 14) | `ADX_P06_SCL` | (540, 480) | PASS |
| **10** | **P07** (`I2C_SDA` Open-Drain) | PB1 (QFN 13) | `ADX_P07_SDA` | (620, 480) | PASS |
| **11** | **GND**（I2C / SPI 境界シールド） | GND | `GND` | (540, 470) | PASS |
| **12** | **P08** (`SPI_CS`) | PC3 (QFN 18) | `ADX_P08_CS` | (620, 470) | PASS |
| **13** | **P09** (`SPI_MOSI`) | PC2 (QFN 17) | `ADX_P09_MOSI` | (540, 460) | PASS |
| **14** | **P10** (`SPI_MISO`) | PC1 (QFN 16) | `ADX_P10_MISO` | (620, 460) | PASS |
| **15** | **P11** (`SPI_SCK`) | PC0 (QFN 15) | `ADX_P11_SCK` | (540, 450) | PASS |
| **16** | **GND**（`VBUS` 短絡障壁 / SPI リターン） | GND | `GND` | (620, 450) | PASS |
| **17** | **VBUS**（4.5–5.5V 双方向電源） | `VBUS_PROT` | `VBUS_PROT` | (540, 440) | PASS |
| **18** | **VBUS**（4.5–5.5V 双方向電源） | `VBUS_PROT` | `VBUS_PROT` | (620, 440) | PASS |
| **19** | **VBUS**（4.5–5.5V 双方向電源） | `VBUS_PROT` | `VBUS_PROT` | (540, 430) | PASS |
| **20** | **VBUS**（4.5–5.5V 双方向電源） | `VBUS_PROT` | `VBUS_PROT` | (620, 430) | PASS |

- **重要規格チェック**:
  - **GND 5 本（Pins 1, 3, 5, 11, 16）**: 完全一致。`P01 (Pin 2)`・`P02 (Pin 4)` の真の両側 GND コプレーナシールド、および Pin 16 短絡障壁を満足。
  - **VBUS 4 本（Pins 17–20）**: `VBUS_PROT` へ 4 本並列接続。完全一致。
  - **Pin 6 = `P03 (UART_DE)`**: `ADX_P03_DE` 接続を確認（`v4.x` からの破壊的改訂が正確に反映済）。
  - **`PA0 (UPDI)` / 旧 `S00` の完全不在**: 全 20 ピン中に `MCU_UPDI` / `PA0` / `S00` の露出は一切なし。
  - **シンボル配置アサーション**: `placed_pins.json` にて Pin 2 (`x=620`) > Pin 1 (`x=540`)（`right_of` 成立）、Pin 1 (`y=520`) > Pin 19 (`y=430`)（`above` 成立）。
  - **3M Parent 適合（R4.2）**: 親部品 `CN301`（20 ピン ≥ 3）単独 1 インスタンス構成。
  - **注記（PDF 物理ピン番号）**: 原本 PDF 図面には Pin 1 番号表示が存在しないため、実フットプリント `IDC-TH_HORNBUCKLE-2.54MM-20` の Center Key（`-Y` 奇数ピン列側）および Pin 1 角パッド照合は Phase 4 必須ゲートとして P2-07 へ申し送る。
  - **補足（参照符号）**: `rev6/spec.md` §3.1/§5.3 本文は `CN1` と記すが、同 §4 ブロック図および `architecture_contract.md` と一致する `CN301` を採用しており実害なし。

---

### P2-02：絶対最大定格 ＆ ディレーティング — **`PASS`**

原本 PDF（`C9039_2.54-2_10PStraight_Header.pdf`）視覚読取値に基づく独立再計算：

| パラメータ | 原本 PDF 定格値 | 動作条件（`CORE-U rev6`） | 再計算・マージン判定 |
| :--- | :--- | :--- | :--- |
| **定格電流（1-1）** | **`3A AC DC`** / pin | `VBUS_PROT`: 最大 `2.0A` 連続（eFuse ILIM `~2.78A`）<br>`GND`: 同左 | ・VBUS 4 本並列：`12.0A` 定格 → `0.50 A/pin`（定格比 **16.7%、6 倍余裕**）。仮に 2 本断線／極端不均衡でも `1.0 A/pin`（33.3%）。<br>・GND 5 本並列：`15.0A` 定格 → `0.40 A/pin`（**13.3%、7.5 倍余裕**）。仮に Pin 16 単独 2.0A 集中でも `66.7% < 100%`。**PASS** |
| **接触抵抗 ＆ 自己発熱（1-2）** | **`≤ 20 mΩ`** / pin | 2.0A 連続（ILIM 2.78A） | ・VBUS 4 並列：$R \le 5.0\text{ m}\Omega$、$\Delta V \le 10.0\text{ mV}$、$P \le \mathbf{20.0\text{ mW}}$（2.78A 時 `38.6 mW`）。<br>・GND 5 並列：$R \le 4.0\text{ m}\Omega$、$\Delta V \le 8.0\text{ mV}$、$P \le \mathbf{16.0\text{ mW}}$。<br>・合計発熱 `≤ 36.0 mW`（自己発熱は無視小）。**PASS** |
| **絶縁抵抗（1-3）** | **`≥ 1000 MΩ`** | 最大 5.5V（12V 誤挿しクランプ ≤19.9V） | リーク電流 `≤ 20 nA`（無視小）。**PASS** |
| **耐電圧（1-4）** | **`550V AC / Minute`** | 5.5V 定常 / 19.9V サージクランプ | 19.9V 過渡時でも **> 27 倍余裕**（定常 100 倍）。**PASS** |
| **動作温度範囲（2-1）** | **`-55℃ ~ +105℃`** | Mode 1: `-40 ~ +85℃`<br>Mode 2: `-20 ~ +70℃`<br>Mode 3: `0 ~ +55℃` | Mode 1 上限に対し **`+20℃`**、下限に対し **`+15℃`** の産業ディレーティング余裕を達成。**PASS** |
| **材質（3-1 / 3-2）** | **PBT (Black) UL94V-0** / **Brass, Gold plated** | 産業・耐環境用途 | 難燃 UL94V-0 適合・金めっき接触子。相手側ソケットも金めっき推奨（異種金属フレッティング防止）。**PASS** |
| **はんだ耐熱（2-2）** | **`+220℃, 10s max`** | JLCPCB PCBA | **鉛フリーリフロー（245–260℃）不可！** THT ウェーブ／手はんだ後付け専用（P2-07 にて `WARN` 抽出）。 |

---

### P2-03：多モード ＆ 過渡・逆流解析 — **`PASS`**

1. **Mode 1（外部 CARD → `CN301` 5V 受電）**:
   - Pins 17–20 (`VBUS_PROT`, 4.5–5.5V) より受電し、上流 `USB-POW` への逆流は `S01` `U101 (TPS259470ARPWR)` の真の逆流阻止で遮断される。12V 誤挿し・活線リンギングは `S07` `D103 (SMF12A, V_C ≤ 19.9V)` および 30V 耐圧 LDO `U102 (TPS70933DBVR)` で保護される。
2. **Mode 2 / Mode 3（`USB-POW` → `CN301` 5V 2A 給電）**:
   - リボンケーブル圧接ズレ等で `VBUS_PROT`（Pin 17）が隣接側へ短絡しても、保護障壁 `Pin 16 (GND)` へ落ちることで `U101` eFuse 過電流遮断が確実に作動し、3.3V ロジック線（Pins 1–15）への 5V 印加を防ぐ。
3. **リセット／未書込／未接続・逆給電チェック**:
   - `PA0 (UPDI)` は `CN301` に非露出のため、長尺ケーブル由来の ESD / EMI による意図しない HV-UPDI 誤遷移・リセット経路は物理遮断済。
   - `P03 (UART_DE)` は MCU リセット時に Hi-Z となるが、`ADX-BUS-SPEC-v5.0` §4.3.2 規約通り RS-485 拡張 CARD 側での `10kΩ〜100kΩ` プルダウン実装が MUST であり、CORE-U 側無実装は規格適合。
   - `P06/P07 (I2C)` プルアップ抵抗も同様に CARD 側委譲（汎用 GPIO/ADC 兼用性維持）。
   - **留意点（非通電時スニークパス ＆ ESD）**: `P01`–`P11` は `CN301` から `S09` `U301` へ保護抵抗・TVS なしで直結される構成である（筐体内バックプレーン前提）。`ADX-BUS-SPEC-v5.0` §4.5 の PoL 規約に従い、外部独自電源を持つ CARD は `VBUS_PROT = 0V` 時に `P01`–`P11` へ 3.3V を駆動（MCU クランプダイオード経由の `3V3` 逆給電）してはならない。

---

### P2-04：受動部品・意図的 N.C. 妥当性 — **`PASS`**

- **受動部品**: 0 点（`architecture_contract.md` §2 仕様通り）。
- **意図的 N.C.**: `intentional_nc: []`（0 本）。`CN301` 全 20 ピンが結線済（`GND` ×5 + `VBUS_PROT` ×4 + `ADX_P01_AIN`〜`ADX_P11_SCK` ×11 = 20 ピン）。
- **単独 SCH DRC（`drc.json`）解析**:
  - `strictPass`: `false`
  - `error` 件数: **`0` 件**
  - 浮遊ピン（未接続部品ピン）: **`0` 件**
  - `warn` 件数: **`11` 件**（全件 `rule: "SHOWDANDLING"`、対象ワイヤ ID: `$1N4, $1N5, $1N7, $1N8, $1N9, $1N10, $1N11, $1N12, $1N13, $1N14, $1N15`）。
  - **敵対的検証結果**: 11 件の `SHOWDANDLING` 警告は、単一シート上では部品ピン 1 本＋クロスページ `BI` NetPort 1 個のみで構成される 11 本のバス信号線（`ADX_P01_AIN`〜`ADX_P11_SCK`）と数量が厳密一致している（`GND` 5 ピン・`VBUS_PROT` 4 ピンは複数ピン接続のため警告ゼロ）。よって本頁単独での電気的欠陥はなく、Phase 3 統合ビルド（`S09` との結合）で全 11 件が `0` 件（`strictPass = true`）へ解消されることを Phase 3 ゲートで確認すればよい。

---

### P2-05：Reducer Pad（`NT*`）適合性 — **`PASS`**

- `architecture_contract.md` §2–§3 において、`S10_BUS_IDC20P` は `NT*` 配置対象外（`CN301.17–20` は `POWER_2A` 幹線 `VBUS_PROT` そのものであり、細線分岐を持たない）。
- `bom.csv` および `netlist.json` の双方において `NT*` 部品の混入は **`0` 件** であることを直接確認済。

---

### P2-06：BOM・ネットリスト・視覚品質 — **`PASS`**

1. **ネットリスト突合（`netlist_verify.json` × `netlist.json` × `sheet.json`）**:
   - `netlist_verify.json`: `ok = true`, `expectedNetCount = 13`, `actualNetCount = 13`, `errors = []`。
   - `netlist.json` の全 20 ピン割当および 13 ネット名と `sheet.json` の `connections` が 100% 一致。
   - 全 11 本のクロスページ NetPort 方向（すべて `BI`）およびグローバルフラグ 2 種（`GND`, `VBUS_PROT`）が `architecture_contract.md` §5 契約表と完全一致。
2. **BOM 突合（`bom.csv` × `sheet.json` × `netlist.json`）**:
   - `bom.csv`（全 1 行）：`Designator = CN301`, `Quantity = 1`, `Manufacturer = BOOMELE(博穆精密)`, `Manufacturer Part = 2.54-2*10P直牛角`, `Supplier Part = C9039`, `Supplier = LCSC`, `Footprint = IDC-TH_HORNBUCKLE-2.54MM-20`（`JLCPCB Part Class: Extended Part`）。`sheet.json` / `netlist.json` と 100% 一致（`Value` 列空欄は `Name = ={Manufacturer Part}` に伴う EasyEDA 標準出力であり実害なし）。
3. **回路図 PNG 視覚監査（`schematic.png` 直接目視）**:
   - タイトル・仕様注記（緑 2 行）・CARD 必須要件＆PBT はんだ制限注記（茶 1 行）がいずれも明瞭かつ重畳ゼロ。
   - `CN301` シンボルは左列奇数（1..19）・右列偶数（2..20）、Pin 1 四角マーク明瞭、下部属性 4 行の重なりなし。
   - 全配線が 0°/90° 直交、**配線交差ゼロ**、T 字接続点（Pins 1/3/5・Pins 17/19・Pins 18/20・`VBUS_PROT` 下部合流点）すべてに赤ドット明示。全 11 NetPort ラベルおよび `GND`×3 / `VBUS_PROT`×1 フラグの誤読・切れ・重なりなし。

---

### P2-07：下流地雷の明示抽出 — **`WARN`**

原本メーカー PDF および規格書から、Phase 3 / 4 / 5 / PCBA / Bring-Up へ必ず引き継ぐべき下流地雷を以下の通り抽出する。

#### 重大下流地雷（`WARN`：3 件 — 下流ゲート必須検証対象）

1. **`[WARN-01 / PCBA]` PBT ハウジング耐熱限界 `+220℃, 10s max`（リフロー実装厳禁）**
   - 原本 PDF §2-2 / §3-1：`PBT (Black) UL94V-0`、溶接温度 **`+220℃, 10s max`**。
   - 標準鉛フリー SMT リフロー（ピーク 245–260℃）を通過させると樹脂溶融・ラッチ固着が発生する。
   - **必須アクション**: **THT ウェーブはんだまたは手はんだ（リフロー後工程）専用** とし、PCBA 発注指示書・`net_rules.json` の `topology_and_dfm_constraints` へ明記すること。
2. **`[WARN-02 / PCB-DFM]` PDF 推奨穴径 `Ø1.00 mm` と角ピン最大対角長 `0.976 mm` の過小クリアランス（`Ø1.05〜1.10 mm` 要確認）**
   - 原本 PDF：角ピン寸法 **`□ 0.64 ± 0.05 mm`** → 公称対角長 `0.905 mm`、**最大対角長 `0.976 mm`**（$0.69 \times \sqrt{2}$）。
   - 原本 PDF `P.C.B Layout` の `Ø1.00 mm` では、JLCPCB 標準 PTH 仕上がり公差（`-0.08 mm` 下限で `0.92 mm`）時に角ピンが物理干渉し、挿入不能・めっき損傷を招く恐れがある。
   - **必須アクション**: Phase 4（`footprint_metrics.json`）および Phase 5（`.DRL` 監査）にて `IDC-TH_HORNBUCKLE-2.54MM-20` の実ドリル穴径を必ず実測確認し、**`1.05〜1.10 mm`**（公差下限でも `≥ 0.97〜1.02 mm` 確保）であることを検証／必要に応じ補正すること。
3. **`[WARN-03 / PCB-PIN1]` 原本 PDF にピン番号記載なし — Center Key（`-Y` 奇数ピン列側）＆ Pin 1 実フットプリント照合必須**
   - 原本 PDF には 2×10 ピンの Pin 1 位置・番号表記が存在しない（Top View に `-Y` 側長辺中央の Center Key スロットと 16P 以上用両脇リブのみ図示）。
   - **必須アクション**: Phase 4 Pre-Place にて EasyEDA フットプリント `IDC-TH_HORNBUCKLE-2.54MM-20` の Center Key 切欠きが **`-Y` 側（奇数ピン列：Pins 1, 3, 5, 7, 9, 11, 13, 15, 17, 19 側、Pin 9–11 中央）** にあること、および Pin 1 角パッド位置が MIL-DTL-83503 標準＆相手側 IDC ケーブルと 180° 反転しないことを 3D モデル・パッド座標で 100% 実証すること。

#### 下流設計・運用申し送り（`NOTE`：5 件）

4. **`[NOTE-01 / 機構クリアランス]`** 原本 PDF 20P 寸法：本体幅 `A1 = 34.66 ± 0.3 mm`、ラッチ閉全幅 `A = 44.46 ± 0.4 mm`、奥行 `8.0 mm`、高さ `17.0 mm`（シュラウド）/ `21.60 mm`（ラッチ閉）/ **`28.0 ± 1.0 mm`（ラッチ開）**、リード長 `3.50 ± 0.2 mm`（1.6 mm 基板裏面へ約 `1.9 mm` 突出）。Phase 4 でイジェクタ開方向（左右）の操作クリアランスと 8858 筐体高さ・底面絶縁距離を確保すること。
5. **`[NOTE-02 / PCB 銅箔トポロジ]`** `ADX-BUS-SPEC-v5.0` §4.1/§4.4 準拠：① Pins 17–20 (`VBUS_PROT`) は `2×2` 連続ベタ銅結合＋`POWER_2A` 幹線直結、② Pins 1, 3, 5, 11, 16 (`GND`) はベタ GND プレーンへ低インピーダンス直結し、`P01 (AIN)` / `P02 (EXTCLK)` コプレーナシールドと Pin 16 障壁を維持すること。
6. **`[NOTE-03 / シルク表示]`** `ADX-BUS-SPEC-v5.0` §1/§5.5 準拠：`v4.x` 基板との誤挿し防止のため、PCB シルクに **`ADX-BUS v5.0`**、Pin 1 マーク、`P01`–`P11` / `GND` / `VBUS (4.5~5.5V)` 表記を印字すること。
7. **`[NOTE-04 / Phase 3 DRC 閉合]`** 本頁単独 `drc.json` の `SHOWDANDLING` 警告 11 件が、Phase 3 統合ビルド（`S09` 結合）で **`0` 件（`strictPass = true`）** になることを必須確認すること。
8. **`[NOTE-05 / CARD・コンタクト運用]`** ① RS-485 CARD 側 `P03 (DE)` の `10kΩ〜100kΩ` プルダウン必須、② I2C プルアップは CARD 側実装、③ `P01`–`P11` は MCU 3.3V 直結のため CARD 側からの非通電逆給電禁止＆ESD 配慮、④ コネクタ接触子は金めっきのため相手側 IDC ソケットも金めっき品を使用すること。

---

## 3. 総合判定 ＆ ゲート通過可否

- **総合判定**: **`PASS WITH NOTES`**
- **項目別カウント（P2-01 〜 P2-07）**: **`FAIL: 0 / WARN: 1 / PASS: 6`**（下流申し送り `WARN` 事項：3 件、`NOTE` 事項：5 件）
- **ゲート通過可否**: **`CLEARED`**
  - 根拠：一次エビデンス検証において電気・定格・規格（`ADX-BUS-SPEC-v5.0` 全 20 ピン）・BOM・ネットリスト・回路図視覚品質の欠陥は **0 件（`FAIL = 0`）**。残存する `WARN` はすべて Phase 3 / 4 / 5 / PCBA へ確実に引き継ぐべき下流プロセス・フットプリント検証項目（`P2-07`）であり、人間マネージャーが下記申し送り事項を認知したうえで本ページを `Frozen` へ移行可能と判定する。

### 下流への申し送り事項（要追跡リスト）
1. **[PCBA / Phase 3 `net_rules.json`]** `CN301 (C9039)` は PBT UL94V-0・耐熱 `+220℃, 10s max` のため **リフロー禁止（THT ウェーブ／手はんだ後付け専用）** を製造制約へ登録。
2. **[Phase 4 / Phase 5 `.DRL`]** `IDC-TH_HORNBUCKLE-2.54MM-20` の実 PTH 穴径を確認し、角ピン最大対角 `0.976 mm` に対し **`1.05〜1.10 mm`** を確保すること。
3. **[Phase 4 Pre-Place]** `IDC-TH_HORNBUCKLE-2.54MM-20` の **Center Key（`-Y` 奇数ピン列側）** および **Pin 1 位置**、ならびにイジェクタ開閉空間（幅 `44.46 mm`＋開余裕・開高さ `28.0 mm`）・`ADX-BUS v5.0` シルク表記を実測検証すること。
4. **[Phase 3 統合 DRC]** 本頁の 11 本のクロスページ NetPort による `SHOWDANDLING` 警告 11 件が `S09` 統合後に **`0` 件（`strictPass = true`）** となることを確認すること。

### 独立監査サインオフ宣言
本独立 Read-Only 監査 AI は、設計経緯から隔離されたクリーンコンテキストにおいて、原本メーカー PDF（`C9039_2.54-2_10PStraight_Header.pdf`）・生ネットリスト／DRC／BOM／座標 JSON・実レンダリング PNG・規格正本（`ADX-BUS-SPEC-v5.0`・`rev6/spec.md` v0.7・`architecture_contract.md`）のみを直接検証した。本ページ `S10_BUS_IDC20P`（`sheet.json` SHA-256: `064386a1f6214aa1e1320c5a40f54b4f6452a516c1e79bc8178fb278bf937436`）は **`FAIL: 0`** につき **Phase 2 Gate 1 `CLEARED`（`PASS WITH NOTES`）** と宣言する。
