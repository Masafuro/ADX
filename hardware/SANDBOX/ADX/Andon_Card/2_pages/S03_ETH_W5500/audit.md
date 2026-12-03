<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 単体ページ独立 PDF 監査レポート：`S03_ETH_W5500`

- **監査対象ページ**: `2_pages/S03_ETH_W5500`（親部品：`U0301` `W5500` / LCSC `C32843` / LQFP-48）
- **適用規約**: `hardware/pbp/pbp_audit_playbook.md` v3.0（Section 1 ＆ Section 2：`P2-01`〜`P2-07`）
- **監査実施日**: 2026-12-03（Read-Only クリーンコンテキスト独立監査）
- **照合済一次エビデンス**:
  - 仕様書：`concept.md`、`1_architecture/architecture_contract.md`（v1.1）
  - 設計データ：`sheet.json`（SHA-256: `a22a6fe0bed4eb526ea9f4761faea21a91efa0d930fd19296a04cce2fc4133c4`、`project_ref.json` と 100% 一致）、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png`
  - 原本メーカー PDF（全 8 品番）：`C32843_W5500.pdf`（WIZnet v1.1.0）、`C74333_PZ1608U221-1R4TF.pdf`（Sunlord）、`C15850_CL21A106KAYNNNE.pdf`（Samsung）、`C14663_CC0603KRX7R9BB104.pdf`（YAGEO）、`C57112_0603B103K500NT.pdf`（Fenghua）、`C29823_1206B475K500NT.pdf`（Fenghua）、`C22865_0603WAF1242T5E.pdf`（UNI-ROYAL）、`C25804_0603WAF1002T5E.pdf`（UNI-ROYAL）

---

## 1. 監査サマリ（`P2-01` 〜 `P2-07`）

| 監査 ID | 検証カテゴリ | 判定 | 一次データ検証根拠（要約） |
| :-: | :--- | :-: | :--- |
| **`P2-01`** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `U0301`（`W5500`）全 48 ピンを `netlist.json` と原本 PDF Fig.1/Table 2 で 1 ピンずつ照合し 48/48 一致。LQFP-48（EP なし・7×7mm・0.50mm ピッチ）とフットプリント `LQFP-48_L7.0-W7.0-P0.50-LS9.0-BL` 整合。 |
| **`P2-02`** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | `VDD/AVDD = 3.305V`（仕様 `2.97–3.63V`, 絶対最大 `4.6V`）。`FB0301`（1.4A 定格に対し ≤200mA・利用率 ≤14%、降下 ≤20mV）、全 MLCC（25V/50V 定格・電圧比率 ≤13.2%）、全抵抗（100mW に対し ≤1.1mW）、温度（`-40~+85℃` ≧ システム `0~+70℃`）、熱収支（`Tj ≈ 98.6℃ < 125℃`）すべて適合。 |
| **`P2-03`** | **多モード ＆ 過渡・逆流解析** | **`WARN`** | 電源投入シーケンス・逆流耐性（W5500 5V トレラント入力 `VIN = -0.5~6V`・`SCSn=H` 時 `MISO` Hi-Z・`10kΩ` 制限）は健全。ただし **`RSTn` 受動 POR RC（`R0303=10kΩ` ∥ 内部 `RPU=50~112kΩ`, `C0309=100nF`）の実到達時間は typ `607µs`・最悪コーナー `462µs`（25℃）/ `378µs`（温度込）< `500µs`** であり、資料の「`~1ms` 保証」と乖離。MCU `P05` 直結による FW リセット（`>=1ms`）が必須条件となる。 |
| **`P2-04`** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `Pin 10 (EXRES1) = 12.4kΩ 1%`、`Pin 18 (VBG) = FLOAT`、`Pin 20 (TOCAP) = 4.7µF 50V X7R`、`Pin 22 (1V2O) = 10nF 50V X7R`、`Pin 23 (RSVD) = GND`、`PMODE[2:0] = 111` 完全適合。意図的 N.C. 14 ピンすべてに PDF 根拠と緑 `×` 付与。`drc.json` 11 件はすべて越境 NetPort 由来 `SHOWDANDLING` のみ（エラー 0・意図しない浮遊ピン 0）。 |
| **`P2-05`** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | `N_NT0301`（`3V3`→`3V3_W5500_VDD`）および `N_NT0302`（`3V3_AVDD`→`3V3_W5500_AVDD`）ともに `Pin 1 (W)` が幹線、`Pin 2 (T)` が支線へ正方向接続。`bom.csv` への `NT*` 混入 **0 件**。 |
| **`P2-06`** | **BOM・ネットリスト・視覚品質** | **`WARN`** | `netlist_verify.json` `ok=true` / `errors=[]`、`sheet.json` vs `netlist.json` 22/22 ネット完全一致、`bom.csv` 15 実部品 100% 一致、R9 SHA-256 一致。ただし `schematic.png` 目視にて `U0301` 周辺ラベル・`R0302..0304` 属性・`F_GND_C0309` 逆向き配置等の軽微な視認重なりあり（電気接続は正常）。 |
| **`P2-07`** | **下流地雷の明示抽出** | **`PASS`** | MSL 3（ドライパック必須）、Auto-MDIX 非対応、Jul 2021 パッケージ改訂、FW リセット/PLL ロック待機・16bit 二重読取規約、`N_C0307`（最大高 `1.90mm`）・`C0301`（最大高 `1.45mm`）実厚、`NT*` 橋接要件を下流へ明示申し送り。 |

---

## 2. 一次エビデンス詳細検証

### 2.1 `P2-01`：`U0301`（`W5500`）全 48 ピン 1-by-1 照合（`netlist.json` vs `C32843_W5500.pdf` p7–10）

| Pin | PDF 記号 | PDF 種別 / 内部バイアス | `netlist.json` 実接続ネット | PDF 必須要件との照合 | 判定 |
| :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | `TXN` | AO | `ETH_TXN` (`PORT`) | 送信差動ペア（`S05` へ） | PASS |
| 2 | `TXP` | AO | `ETH_TXP` (`PORT`) | 送信差動ペア（`S05` へ） | PASS |
| 3 | `AGND` | GND | `GND` | アナログ GND | PASS |
| 4 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| 5 | `RXN` | AI | `ETH_RXN` (`PORT`) | 受信差動ペア（`S05` より） | PASS |
| 6 | `RXP` | AI | `ETH_RXP` (`PORT`) | 受信差動ペア（`S05` より） | PASS |
| 7 | `DNC` | AI/O | *(未接続 / 緑 `×`)* | Table 2: Do Not Connect Pin | PASS |
| 8 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| 9 | `AGND` | GND | `GND` | アナログ GND | PASS |
| **10** | **`EXRES1`** | AI/O | `W5500_EXRES1` → `N_R0301` (`12.4kΩ 1%`) → `GND` | Table 2 / Fig.2: **12.4kΩ 1% to AGND** | **PASS** |
| 11 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| 12 | `NC` | - | *(未接続 / 緑 `×`)* | Table 2: NC | PASS |
| 13 | `NC` | - | *(未接続 / 緑 `×`)* | Table 2: NC | PASS |
| 14 | `AGND` | GND | `GND` | アナログ GND | PASS |
| 15 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| 16 | `AGND` | GND | `GND` | アナログ GND | PASS |
| 17 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| **18** | **`VBG`** | AO (1.2V) | *(未接続 / 緑 `×`)* | Table 2: **It must be left floating.** | **PASS** |
| 19 | `AGND` | GND | `GND` | アナログ GND | PASS |
| **20** | **`TOCAP`** | AO | `W5500_TOCAP` → `N_C0307` (`4.7µF`) → `GND` | Table 2: **must be connected to a 4.7uF cap** | **PASS** |
| 21 | `AVDD` | PWR | `3V3_W5500_AVDD` | アナログ 3.3V | PASS |
| **22** | **`1V2O`** | AO (1.2V LDO) | `W5500_1V2O` → `N_C0308` (`10nF`) → `GND` | Table 2: **must be connected to a 10nF cap** | **PASS** |
| **23** | **`RSVD`** | I (Pull-down) | **`GND`** | Table 2: **It must be tied to GND.** | **PASS** |
| 24 | `SPDLED` | O | *(未接続 / 緑 `×`)* | 未使用出力ピン（浮遊安全） | PASS |
| 25 | `LINKLED` | O (Active-L) | `W5500_LINKLED` (`PORT`) | `S05` Green LED カソード駆動 | PASS |
| 26 | `DUPLED` | O | *(未接続 / 緑 `×`)* | 未使用出力ピン（浮遊安全） | PASS |
| 27 | `ACTLED` | O (Active-L) | `W5500_ACTLED` (`PORT`) | `S05` Yellow LED カソード駆動 | PASS |
| 28 | `VDD` | PWR | `3V3_W5500_VDD` (`N_NT0301.2` + `N_C0306`) | デジタル 3.3V | PASS |
| 29 | `GND` | GND | `GND` | デジタル GND | PASS |
| 30 | `XI/CLKIN` | AI | `W5500_XI` (`PORT`) | `S04` 25MHz 水晶入力 | PASS |
| 31 | `XO` | AO | `W5500_XO` (`PORT`) | `S04` 25MHz 水晶出力 | PASS |
| 32 | `SCSn` | I (PU 50–112k) | `ADX_P08_W5500_CS` (`PORT` + `R0302` 10k PU) | SPI CS（VDM バス共有対応） | PASS |
| 33 | `SCLK` | I | `ADX_P11_SPI_SCK` (`PORT`) | SPI クロック入力 | PASS |
| 34 | `MISO` | O (Hi-Z時SCSn=H) | `ADX_P10_SPI_MISO` (`PORT`) | SPI MISO 出力 | PASS |
| 35 | `MOSI` | I | `ADX_P09_SPI_MOSI` (`PORT`) | SPI MOSI 入力 | PASS |
| 36 | `INTn` | O (Active-L) | *(未接続 / 緑 `×`)* | G0 決定 #5（ポーリング運用・出力浮遊安全） | PASS |
| **37** | **`RSTn`** | I (PU 50–112k) | `ADX_P05_W5500_RST` (`PORT` + `R0303` 10k + `C0309` 100nF) | Active-L, `T_RC >= 500µs`（※下記 `P2-03` 参照） | PASS |
| 38–42 | `RSVD` (5本) | I (PD 48–174k) | *(全5本 未接続 / 緑 `×`)* | Table 2 (Rev 1.0.2+): **NC** | **PASS** |
| **43–45** | **`PMODE2..0`** | I (PU 50–112k) | `W5500_PMODE_HI` → `R0304` (`10kΩ`) → `3V3` | **`111` = All capable, Auto-negotiation enabled** | **PASS** |
| 46–47 | `NC` (2本) | - | *(全2本 未接続 / 緑 `×`)* | Table 2: NC | PASS |
| 48 | `AGND` | GND | `GND` | アナログ GND | PASS |

- **パッケージ照合**: W5500 Datasheet Fig.26/27（p64–65）より `48LQFP`（ボディ `7.00×7.00 mm`、リードスパン `9.00×9.00 mm`、ピッチ `0.50 mm`、**EP なし**）。`netlist.json` のフットプリント `LQFP-48_L7.0-W7.0-P0.50-LS9.0-BL` と完全一致。

### 2.2 `P2-02`：定格・ディレーティング・電力・熱の再計算
- **W5500 電源＆温度**: 動作電源 `2.97–3.63 V`（絶対最大 `-0.5~4.6 V`）、デジタル入力 `VIH = 2.0–5.5 V`（絶対最大 `-0.5~6.0 V`, 5V トレラント）。供給電源は `3.305 V`（`TPS54202`）。消費電流は 100M 送信時 `IDD1 = 132 mA typ`（`~0.44 W`）。LQFP-48 の代表熱抵抗 $\theta_{JA} \approx 65\,^\circ\text{C/W}$ 仮定でシステム上限 $T_a = 70\,^\circ\text{C}$ 時の接合温度 $T_j \approx 70 + 0.44 \times 65 = 98.6\,^\circ\text{C} < T_{J\max} = 125\,^\circ\text{C}$（余裕 `26.4℃`）。動作温度 `-40~+85℃` はターゲット `0~+70℃` を十分包含。
- **`FB0301`（`PZ1608U221-1R4TF`, `C74333`）**: 原本 PDF p1–2, p4 より `220 Ω ±25% @ 100 MHz`, `DCR <= 0.10 Ω`, `Ir = 1400 mA`（`<= 85℃` 減額なし, `-55~+125℃`）。W5500 AVDD＋TX CT 合計負荷を最大 `200 mA` と見積もっても定格比 `14.3%`、直流電圧降下 $\Delta V \le 0.20 \times 0.10 = 20\,\text{mV}$（`3V3_AVDD >= 3.285 V`）、損失 $P \le 4.0\,\text{mW}$。
- **MLCC 群（DC バイアス ＆ 実厚）**:
  - `C0301`（`CL21A106KAYNNNE`, `C15850`, 0805 `10µF ±10% 25V X5R`, `-55~+85℃`）: バイアス率 `3.3/25 = 13.2%`（実効 `~8–8.5µF`）、厚みコード `Y = 1.25 ± 0.20 mm`（最大 `1.45 mm`）。
  - `N_C0307`（`1206B475K500NT`, `C29823`, 1206 `4.7µF ±10% 50V X7R`, `-55~+125℃`）: `TOCAP (~1.2V)` バイアス率 `2.4%`（実効 `~4.6µF`）、厚みコード `FC = 1.60 ± 0.30 mm`（**最大 `1.90 mm`**）。
  - `N_C0302..0304, N_C0306, C0309`（`CC0603KRX7R9BB104`, `C14663`, 0603 `100nF ±10% 50V X7R`, `-55~+125℃`）: バイアス率 `6.6%`（実効 `~97nF`）、厚み `0.8 ± 0.1 mm`。
  - `N_C0305, N_C0308`（`0603B103K500NT`, `C57112`, 0603 `10nF ±10% 50V X7R`, `-55~+125℃`）: バイアス率 `2.4–6.6%`、厚みコード `DA = 0.80 ± 0.10 mm`。
- **抵抗群**: `N_R0301`（`12.4kΩ ±1%`, `C22865`）損失 `~0.12 mW`、`R0302..0304`（`10kΩ ±1%`, `C25804`）最大連続損失 `1.09 mW`（いずれも 0603 `100 mW` / `75 V` / `-55~+155℃` 定格の `~1%` 以下）。

### 2.3 `P2-03`：多モード・過渡・逆流・`RSTn` タイミング解析（`WARN` 1 件）
- **[`WARN-S03-01`] `RSTn` 受動 POR RC 遅延の最悪条件不足（`500 µs` 基準）**:
  - `W5500` Datasheet §5.3（p59）では `RSTn` に **内部プルアップ抵抗 `R_PU = 50 kΩ (Min) / 77 kΩ (Typ) / 112 kΩ (Max)`**、シュミット立ち上がり閾値 **`V_T+ = 1.53 V (Min) / 1.64 V (Typ) / 1.73 V (Max)`**、§5.5.1（p60）では最小リセット期間 **`T_RC >= 500 µs`** が規定されている。
  - 外部 `R0303 (10 kΩ ±1%)` との合成プルアップ抵抗は $R_{\text{eff,typ}} = 10\,\text{k}\Omega \parallel 77\,\text{k}\Omega = 8.85\,\text{k}\Omega$、最小 $R_{\text{eff,min}} = 9.9\,\text{k}\Omega \parallel 50\,\text{k}\Omega = 8.26\,\text{k}\Omega$。
  - `C0309 = 100 nF ±10%` に対する到達時間 $t = -R_{\text{eff}} C \ln(1 - V_{T+}/V_{DD})$ の再計算結果：
    - **標準値（Typ）**: $t_{\text{typ}} = -8.85\,\text{k}\Omega \times 100\,\text{nF} \times \ln(1 - 1.64/3.305) = \mathbf{607\,\mu\text{s}}$（`> 500 µs` だが、設計資料記載の `~1 ms` より約 40% 短い）
    - **常温最悪コーナー**（`R_PU=50kΩ`, `C=-10%`, `V_T+=1.53V`, `VDD=3.305V`）: $t_{\text{wc,25C}} = \mathbf{462\,\mu\text{s}}$（**`< 500 µs`**）
    - **全温度最悪コーナー**（さらに X7R `-15%` 込）: $t_{\text{wc,temp}} = \mathbf{378\,\mu\text{s}}$（**`< 500 µs`**）
  - **判定根拠（`WARN` 留め）**: `RSTn` は `ADX_P05_W5500_RST`（`CORE-U` `ATtiny1616` `P05`）へ直結されており、FW 起動時に **`P05` を `>= 1 ms`（推奨 `2 ms`）LOW 駆動 → HIGH 解除後 `T_PL >= 1 ms` 待機** することで `T_RC >= 500 µs` を確定保証できるため `FAIL` とせず `WARN` とする（注：`P05` から `100 nF` へ直接 LOW 放電時の瞬間ピーク電流は `~90 mA` / `~3 µs` のため、安易な `C0309` 増量よりも FW 確定リセット運用が妥当）。
- **電源シーケンス・逆流解析（健全）**: `CORE-U` `3V3` が `Card 3V3`（`TPS54202` ソフトスタート）より先に立ち上がっても、W5500 デジタル入力は `VDD` 非依存の 5V トレラント（`-0.5~6.0 V`）のため保護ダイオード逆流なし。電源遮断時に `Core 3V3` が先行降下しても、`R0302/R0303 (10kΩ)` により `SCSn/RSTn` 側回り込みは `< 0.33 mA` に制限され、`SCSn = HIGH` により `MISO` は Hi-Z となるため安全。

### 2.4 `P2-04` ＆ `P2-05`：DRC 全量検証 ＆ Reducer Pad 確認
- **`drc.json` 全 11 件の完全精査**: `strictPass: false` の要因はすべて `type: "warn", rule: "SHOWDANDLING"` の 11 件（`$1N1, $1N2, $1N3, $1N4, $1N36, $1N37, $1N38, $1N41, $1N42, $1N47, $1N48`）。`netlist.json` の 1 ピンネット全 11 本（`ADX_P09_SPI_MOSI`, `ADX_P10_SPI_MISO`, `ADX_P11_SPI_SCK`, `ETH_RXN`, `ETH_RXP`, `ETH_TXN`, `ETH_TXP`, `W5500_ACTLED`, `W5500_LINKLED`, `W5500_XI`, `W5500_XO`）と件数・属性が完全一致し、全 11 本に越境 NetPort が存在する。**非 `SHOWDANDLING` の Error/Warning = 0 件、意図しない浮遊ピン = 0 件**。
- **意図的 N.C. 全 14 ピン**: `U0301.{7,12,13,18,24,26,36,38,39,40,41,42,46,47}` が `sheet.json` `intentional_nc`・`netlist.json` 未接続ピン・`schematic.png` 緑 `×` フラグの 3 者で 100% 一致。
- **`NT*` 適合性**:
  - `N_NT0301`（`ADX_RED_040_020`, `add_into_bom=false`）：`Pin 1 (W)` = `3V3`（0.40mm 幹線）、`Pin 2 (T)` = `3V3_W5500_VDD`（0.20mm 支線）
  - `N_NT0302`（`ADX_RED_040_020`, `add_into_bom=false`）：`Pin 1 (W)` = `3V3_AVDD`（0.40mm 幹線）、`Pin 2 (T)` = `3V3_W5500_AVDD`（0.20mm 支線）
  - `bom.csv`（8 行・15 点）に `NT*` の混入 **0 件**。

### 2.5 `P2-06`：BOM・ネットリスト整合 ＆ 視覚品質（`WARN` 1 件）
- `netlist_verify.json`: `ok = true`, `expectedNetCount = 22 == actualNetCount = 22`, `errors = []`。独自スクリプト再突合で `sheet.json` vs `netlist.json` および `bom.csv`（15 点・全 LCSC 品番/MPN/数量）100% 一致、R9 SHA-256 一致。
- **[`WARN-S03-02`] `schematic.png` の軽微な文字重なり・レイアウト乱れ**:
  - `U0301` リファレンス文字が `N_C0302` の `GND` ラベルと重畳。
  - `U0301` 左側ネットラベル（`3V3_W5500_AVDD`, `W5500_EXRES1`, `W5500_TOCAP`, `W5500_1V2O`）がピン番号/ピン名と重畳。
  - `R0304` 属性テキスト（`-55°C~+155°C`, `C25804`, `Basic Part`）が `F_3V3_R0303_1`（`3V3`）と重畳。
  - `R0303` / `R0302` の `Basic Part` が水平配線に接触し、`ADX_P05_W5500_RST` ポート名が `R0302` 縦配線に軽微に接触。
  - `F_GND_C0309`（`rot: 180`）が上向き GND 記号になっている。
  - いずれも電気的誤接続ではなくネットリストは 100% 正常なため `WARN`（将来の回路図清書時に改善推奨）。

### 2.6 `P2-07`：下流地雷の明示抽出（PCB / PCBA / FW 申し送り）
1. **【PCBA】MSL 3 ＆ ドライパック必須**: `W5500` は `MSL 3`（Dry Pack Required: Yes、鉛フリーリフローピーク `265 +0/-5℃`, `tp = 30s`, `217℃以上 60–150s`、Datasheet p63）。
2. **【FW】ハードウェアリセット ＆ SPI 運用規約**: 起動時に必ず `P05`（`ADX_P05_W5500_RST`）を `>= 1 ms`（推奨 `2 ms`）LOW 駆動し、HIGH 解除後 **`>= 1 ms`（`T_PL`）待機** してから SPI 通信を開始すること。SPI は Mode 0/3・**VDM モード（`OM[1:0]=00`）必須**（`74HC595` と `MOSI/SCK` 共有のため FDM 不可）。16 bit ポインタレジスタ（`Sn_TX_FSR`, `Sn_RX_RSR`）は同一値が返るまで 2 回以上読み出すこと（p54–55）。`VERSIONR (0x0039) == 0x04` で疎通確認可。
3. **【システム】Auto-MDIX 非対応**: W5500 は Auto-MDIX 非搭載（§5.5.6 p62）。Auto-MDIX 非対応機器との直結にはクロスケーブルが必要。
4. **【PCB】高優先アナログ配置・実厚・`NT*` 橋接**:
   - `N_C0307 (4.7µF)` は `Pin 20 (TOCAP)` へ最短直結（p8 Table 2 要件）、かつ実厚 **`1.60 ± 0.30 mm`（最大 `1.90 mm`）**。`C0301` 実厚 **`1.25 ± 0.20 mm`（最大 `1.45 mm`）**。
   - `N_C0308 (10nF)` を `Pin 22 (1V2O)` 直近、`N_R0301 (12.4kΩ 1%)` を `Pin 10 (EXRES1)` 直近、`Pin 18 (VBG)` は銅箔スタブなし完全フロート、`Pin 23 (RSVD)` は最短 GND 接続。
   - `N_NT0301`・`N_NT0302` は L1 同一層銅箔橋接・マスク/ペースト開口 0 を G7/G9 で検証すること。
   - 2021 年 7 月以降のパッケージ改訂（底面モールド穴位置変更、p64–65）に留意（EP なし）。

---

## 3. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL = 0` / `WARN = 2` / `PASS = 5`**（全 7 カテゴリ：`P2-01`〜`P2-07`）
  - 残存 `WARN` 要約：① `WARN-S03-01`（`RSTn` 受動 POR 最悪コーナー `< 500µs` — MCU `P05` からの FW リセット駆動 `>= 1 ms` 必須条件化で解消）、② `WARN-S03-02`（`schematic.png` 軽微ラベル重なり — 電気整合影響なし）。
- **ゲート通過可否**: **`CLEARED`**（Gate 1 通過可・残存 `WARN` 2 件を認知の上で Phase 3 進行可）
- **独立監査サインオフ宣言（Explicit Independent Audit Sign-Off Statement）**:  
  本独立 Read-Only 監査 AI は、設計 AI の主張を一切前提とせず、実ディスク上の原本メーカー PDF 8 点、`sheet.json`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、および実レンダリング `schematic.png` を直接検証・再計算した。その結果、`S03_ETH_W5500` に重大欠陥（`FAIL`）は 0 件であり、上記 `WARN` 2 件（FW リセット必須要件および軽微な回路図文字重なり）を下流へ明示引き継ぎすることを条件として、**`PASS WITH NOTES`（`CLEARED`）** と判定・サインオフする。
