<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 単体ページ独立 PDF 監査レポート：`S02_BUS_BREAKOUT_40P`

- **対象プロジェクト**: `ADX Prototype CARD`（`hardware/SANDBOX/ADX/Prototype_CARD`）
- **対象ページ**: `2_pages/S02_BUS_BREAKOUT_40P`（Rev 1.0 / 3M 親部品：`J0201` `C50980` ＋ Reducer Pad：`NT0201`）
- **監査ロール**: 設計コンテキスト隔離・Read-Only 独立敵対的監査 AI（PBP R3 / ANDON G2）
- **監査実施日**: 2026-12-03
- **適用監査基準**: `hardware/pbp/pbp_audit_playbook.md` v3.0（§1・§2 `P2-01`〜`P2-07`）、`hardware/pbp/pbp_naming_convention.md` v1.0、`docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0`）、`concept.md`、`1_architecture/architecture_contract.md`
- **監査対象一次データ（すべて直接読取・再計算済）**:
  - 原本メーカー PDF 4 点：
    - `parts_db/datasheets/C50980_2.54mm_2_20PStraight_Pin_Header.pdf`（BOOMELE `2.54-2*NP H2.54 L11.2`, 2026.1.16）
    - `parts_db/datasheets/C4190_0603WAF2201T5E.pdf`（UNI-ROYAL Thick Film Chip Resistors V.3, Feb.12,2019）
    - `parts_db/datasheets/C25804_0603WAF1002T5E.pdf`（UNI-ROYAL Thick Film Chip Resistors V.3, Feb.12,2019）
    - `parts_db/datasheets/C2297_KT-0805G.pdf`（KENTO 湖北匡通電子 `0805 翠绿` Rev A.0, 2018-12-06）
  - 生出力ファイル：`sheet.json`（実測 SHA-256: `816a424fa65256fd0bf856a69ed38e4346e406cda4ffb512a59e91ebca172de9` — `project_ref.json` と `[FRESH]` 一致）、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`placed_pins/S02_BUS_BREAKOUT_40P.json`、`schematic.png`（視覚検査済）

---

## 1. 総合判定サマリ

| 項目 | 結果 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **チェック項目集計** | **`FAIL: 0 / WARN: 1 / PASS: 6`** |
| **ゲート通過可否** | **`CLEARED`**（`FAIL = 0`。人間マネージャーが下流 `WARN` 1 件＝DNP フィルタ管理および軽微な図面ラベル重畳を認知のうえ凍結可） |
| **主要検証結果** | `J0201` 全 40 ピン（`ADX-BUS-SPEC-v5.0` 芯線順 2 穴ペア）40/40 一致、I2C PU（`R0201/R0202`）・`P03` PD（`R0203`）・`NT0201`（Wide/Thin 向き＆BOM リーク 0 件）・`R0204+LED0201`（Pin 1=A / Pin 2=K 極性＆4.5〜5.5V 電流/電力ディレーティング）・記名規約 7/7・SCH DRC `strictPass: true` すべて適合。 |

---

## 2. Gate 1（Phase 2）チェックリスト判定一覧（`P2-01`〜`P2-07`）

| ID | 検証カテゴリ | 判定 | 一次エビデンスに基づく独立検証所見 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合・記名規約** | **`PASS`** | `netlist.json` ベースで `J0201` 全 40 ピン（Wire 1〜20 の 2 穴ペア）が `ADX-BUS-SPEC-v5.0` および `S01` ネット名と **40/40 完全一致**。`LED0201`（`C2297`）は原本 PDF p.2 視覚図の **Pin ①=`+`(A) / Pin ②=`-`(K)** とネットリスト（`1:A→LED_5V_ANODE`, `2:K→GND`）が完全一致。`R0201/02/03/04` 全ピン適合。記名規約 v1.0 全 7 要素 100% 適合。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | 全 4 品番の原本 PDF 定格・温度ディレーティング（上限 `+85℃`：`LED0201` 律速）で再計算。`VBUS = 4.5〜5.5 V` 全域で `LED0201` $I_F = 0.630 \sim 1.331\,\text{mA}$（低電流 $V_F \approx 2.4\,\text{V}$ 時最大 $1.423\,\text{mA}$ vs $+85^\circ\text{C}$ 許容 $\approx 7\,\text{mA}$、電力最大 $3.47\,\text{mW} / 100\,\text{mW}$）、`R0204` 最大 $4.41\,\text{mW}$（LED 短絡故障時でも $13.89\,\text{mW} / 82.35\,\text{mW}@85^\circ\text{C}$）、`R0201/02` 最大 $5.51\,\text{mW}$、`R0203` 最大 $1.21\,\text{mW}$、`J0201` $3\,\text{A/pin}$（8 穴並列 $0.375\,\text{A/pin}$）。全項目ディレーティング余裕大。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | `VBUS = 0 V` 時は消費電流 $0\,\mu\text{A}$、ダークモード試作時は `R0204` 未実装/除去で $0\,\mu\text{A}$ 化可能。`R0201/R0202` のマルチ PU 競合（$2.2\,\text{k}\Omega \parallel 2.2\,\text{k}\Omega = 1.1\,\text{k}\Omega \rightarrow 3\,\text{mA}$）および `3V3` 未給電時の I2C 経由回り込みは既定 DNP 運用で回避（運用注意を `P2-07` に明記）。`LED0201` 逆耐圧 $V_R \le 5\,\text{V}$ は通常順バイアスかつ上流 VBUS 保護前提で適合。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `R0201/R0202`（$2.2\,\text{k}\Omega\pm 1\%$, $75\,\text{V}$, 0603 Basic）は 3.3V I2C 400 kHz 適合（$I_{OL}=1.50\,\text{mA} < 3\,\text{mA}$）。`R0203`（$10\,\text{k}\Omega\pm 1\%$）は `ADX-BUS-SPEC-v5.0` §4.3.2 の必須範囲 $10\sim 100\,\text{k}\Omega$ に適合。意図的 N.C. は 0 件、全 7 部品計 52 ピンすべて明示接続済。`drc.json` は `strictPass: true`, `verbose: []`。 |
| **P2-05** | **Reducer Pad（`NT0201`）適合性** | **`PASS`** | `NT0201`（`ADX_RED_150_025`, `ADX_FP_RED_150_025`）は **Pin 1 (`W`, $1.50\,\text{mm}$) → `VBUS`**、**Pin 2 (`T`, $0.25\,\text{mm}$) → `VBUS_LED_5V`** と幹線／支線分離および向きが 100% 適合。`Add into BOM = no`、公式正規表現検査で **`bom.csv` への `NT*` リーク 0 件**。 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`WARN`** | `netlist_verify.json` `ok: true` / `errors: []`（16/16 ネット一致）、`drc.json` `strictPass: true`、`bom.csv` 数量・LCSC 品番は `sheet.json` 実部品 6 点と完全一致。**【WARN ①】** 既定 DNP の 4 点（`J0201`, `R0201`, `R0202`, `R0203`）が単頁 `bom.csv` に含まれており `schematic.png` 個別 Value 欄にも `(DNP)` 表記がないため、G3/G8 Lite PCBA 用 BOM/CPL 生成時の DNP 除外徹底が必須。**【WARN ②】** `schematic.png` で `VBUS_LED_5V` ラベルと `R0204` 本体、`R0204` 属性 `75V` と `LED_5V_ANODE` 配線、`F_GND_J02_L/R` の `GND` 文字と `ADX_P01_AIN` 配線に軽微な視覚重畳あり（電気ショートなし・可読性維持）。 |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | 原本メーカー PDF 4 点から PCB/PCBA/手はんだ/運用地雷（`KT-0805G` 超音波洗浄禁止・手はんだ $300^\circ\text{C}/3\,\text{s}/1$ 回限・リフロー 2 回限・MSL 開封 7 日・逆耐圧 $5\,\text{V}$・テープ極性、`C50980` 実測ピン長差＆$\Phi 1.0\,\text{mm}$ 穴径、`NT0201` 橋接同期・マスク/ペースト開口 0、Dual-Mode DNP フィルタ）を漏れなく抽出し §4 へ申し送り済。 |

---

## 3. 詳細検証エビデンス

### 3.1 `P2-01`: `J0201` 全 40 ピン照合表（`netlist.json` × `ADX-BUS-SPEC-v5.0`）

`J0201`（BOOMELE `C50980`, `HDR-TH_40P-P2.54-V-M-R2-C20-S2.54`）は物理フットプリント実測（`parts.sqlite`）において奇数ピン（`dy = -1.27 mm`）と偶数ピン（`dy = +1.27 mm`）が同一 `dx`（`-24.13 mm` 〜 `+24.13 mm`、2.54 mm ピッチ×20 列、総スパン `48.26 mm`＝PDF `(20-1)*2.54 = 48.26 ± 0.1 mm` と一致）で縦ペアを構成しており、芯線順 2 穴ペア構造に完全一致する。

| 芯線 # (IDC Pin) | `ADX-BUS-SPEC-v5.0` 定義 | `J0201` ピンペア | `netlist.json` 実ネット（Odd / Even） | `S01` ネット名一致 | 判定 |
| :-: | :--- | :-: | :--- | :-: | :-: |
| **1** | `GND`（外縁シールド / `P01` ガード①） | `1 / 2` | `GND` / `GND` | 一致 | PASS |
| **2** | `P01 (AIN)`（コプレーナ保護アナログ） | `3 / 4` | `ADX_P01_AIN` / `ADX_P01_AIN` | 一致 | PASS |
| **3** | `GND`（`P01`/`P02` 分離シールド） | `5 / 6` | `GND` / `GND` | 一致 | PASS |
| **4** | `P02 (EXTCLK)`（コプレーナ保護クロック） | `7 / 8` | `ADX_P02_EXTCLK` / `ADX_P02_EXTCLK` | 一致 | PASS |
| **5** | `GND`（クロック／UART 分離シールド） | `9 / 10` | `GND` / `GND` | 一致 | PASS |
| **6** | `P03 (UART_DE / XDIR)`（RS-485 DE） | `11 / 12` | `ADX_P03_DE` / `ADX_P03_DE` | 一致 | PASS |
| **7** | `P04 (UART_TX)` | `13 / 14` | `ADX_P04_TX` / `ADX_P04_TX` | 一致 | PASS |
| **8** | `P05 (UART_RX)` | `15 / 16` | `ADX_P05_RX` / `ADX_P05_RX` | 一致 | PASS |
| **9** | `P06 (I2C_SCL)` | `17 / 18` | `ADX_P06_SCL` / `ADX_P06_SCL` | 一致 | PASS |
| **10** | `P07 (I2C_SDA)` | `19 / 20` | `ADX_P07_SDA` / `ADX_P07_SDA` | 一致 | PASS |
| **11** | `GND`（I2C / SPI 境界シールド） | `21 / 22` | `GND` / `GND` | 一致 | PASS |
| **12** | `P08 (SPI_CS)` | `23 / 24` | `ADX_P08_CS` / `ADX_P08_CS` | 一致 | PASS |
| **13** | `P09 (SPI_MOSI)` | `25 / 26` | `ADX_P09_MOSI` / `ADX_P09_MOSI` | 一致 | PASS |
| **14** | `P10 (SPI_MISO)` | `27 / 28` | `ADX_P10_MISO` / `ADX_P10_MISO` | 一致 | PASS |
| **15** | `P11 (SPI_SCK)` | `29 / 30` | `ADX_P11_SCK` / `ADX_P11_SCK` | 一致 | PASS |
| **16** | `GND`（`VBUS` 短絡防火壁） | `31 / 32` | `GND` / `GND` | 一致 | PASS |
| **17** | `VBUS`（`4.5〜5.5 V` 2A–3A 電源） | `33 / 34` | `VBUS` / `VBUS` | 一致 | PASS |
| **18** | `VBUS` | `35 / 36` | `VBUS` / `VBUS` | 一致 | PASS |
| **19** | `VBUS` | `37 / 38` | `VBUS` / `VBUS` | 一致 | PASS |
| **20** | `VBUS` | `39 / 40` | `VBUS` / `VBUS` | 一致 | PASS |

**その他 6 部品ピン接続・極性照合（`netlist.json` × 原本 PDF）**：
- `R0201`（`C4190`, `0603WAF2201T5E`, $2.2\,\text{k}\Omega\pm 1\%$）：Pin `1` → `3V3`、Pin `2` → `ADX_P06_SCL`（`P06` I2C SCL プルアップ） — **PASS**
- `R0202`（`C4190`, `0603WAF2201T5E`, $2.2\,\text{k}\Omega\pm 1\%$）：Pin `1` → `3V3`、Pin `2` → `ADX_P07_SDA`（`P07` I2C SDA プルアップ） — **PASS**
- `R0203`（`C25804`, `0603WAF1002T5E`, $10\,\text{k}\Omega\pm 1\%$）：Pin `1` → `ADX_P03_DE`（`P03`）、Pin `2` → `GND`（RS-485 DE プルダウン） — **PASS**
- `NT0201`（`ADX_RED_150_025`, `Add into BOM = no`）：Pin `1` (`W`, $1.50\,\text{mm}$) → `VBUS`、Pin `2` (`T`, $0.25\,\text{mm}$) → `VBUS_LED_5V` — **PASS**
- `R0204`（`C4190`, `0603WAF2201T5E`, $2.2\,\text{k}\Omega\pm 1\%$）：Pin `1` → `VBUS_LED_5V`、Pin `2` → `LED_5V_ANODE` — **PASS**
- `LED0201`（`C2297`, KENTO `KT-0805G`）：原本 PDF p.2 機械図および回路記号にて **① = `+`（Anode）**、**② = `-`（Cathode、上面緑点・下面緑三角先端側）** を視覚確認。`netlist.json` にて Pin `1` (`A`) → `LED_5V_ANODE`、Pin `2` (`K`) → `GND`、EasyEDA フットプリント `LED0805-R-RD` も Pin `1` (`A`, `+1.052 mm`) / Pin `2` (`K`, `-1.049 mm`) で完全整合 — **PASS**

**記名規約適合性（`pbp_naming_convention.md` v1.0）**：
- 公式正規表現 `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$` に対し全 7 部品（`J0201`, `R0201`, `R0202`, `R0203`, `R0204`, `NT0201`, `LED0201`）が **7/7 適合**。
- 全要素 `<PP> = 02`（`S02_BUS_BREAKOUT_40P` と一致）、3M 親部品 `J0201` はタグなし かつ `EE = 01`、タグ除去ベース `<Prefix><PP><EE>` 100% 一意。プルアップ／プルダウン抵抗・LED 制限抵抗・2P LED・幹線通常分岐 `NT*` は規約 §3 にて無印（Normal）対象でありタグ運用も適正。

---

### 3.2 `P2-02`: 電気定格 ＆ ディレーティング独立再計算（一次 PDF 根拠）

| 部品（品番） | 原本 PDF 定格（温度含む） | 動作条件（最悪値含む） | 独立再計算結果 | 定格比 / 余裕 | 判定 |
| :--- | :--- | :--- | :--- | :--- | :-: |
| **`J0201`** (`C50980`) | $3\,\text{A/pin}$ AC/DC、耐圧 $550\,\text{V}$ AC/min、接触抵抗 $\le 20\,\text{m}\Omega$、**$-55\sim +105^\circ\text{C}$** *(※注1)* | `VBUS` $4.5\sim 5.5\,\text{V}$、最大 $3.0\,\text{A}$（8 穴並列） | $I/\text{pin} = 0.375\,\text{A}$（2 穴偏り時でも $1.5\,\text{A}$） | $12.5\%$（偏り時 $50\%$）、耐圧 $>100\times$ | **PASS** |
| **`R0204`** (`C4190`, $2.2\,\text{k}\Omega\pm 1\%$) | $100\,\text{mW}@70^\circ\text{C}$、**$82.35\,\text{mW}@85^\circ\text{C}$**（PDF p.5 Fig.1）、最高使用電圧 $75\,\text{V}$（$\text{RCWV}=14.83\,\text{V}$）、$-55\sim +155^\circ\text{C}$ | ① 最大通常：$V_{\text{BUS}}=5.5\,\text{V}$, $V_F=2.6\,\text{V}$, $R=2.178\,\text{k}\Omega$（$-1\%$）<br>② 低電流 $V_F$ 下振れ：$V_F\approx 2.4\,\text{V}$（PDF p.5 I-V 曲線）<br>③ LED 短絡故障：$V_F=0\,\text{V}$, $V_{\text{BUS}}=5.5\,\text{V}$ | ① $I_F = 1.331\,\text{mA}$, $P_R = 3.861\,\text{mW}$<br>② $I_F = 1.423\,\text{mA}$, $P_R = 4.412\,\text{mW}$<br>③ $I_{\text{fault}} = 2.525\,\text{mA}$, $P_R = 13.89\,\text{mW}$ | ① $4.69\%@85^\circ\text{C}$ ($>21\times$)<br>② $5.36\%@85^\circ\text{C}$ ($>18\times$)<br>③ $16.9\%@85^\circ\text{C}$（安全故障） | **PASS** |
| **`LED0201`** (`C2297`, `KT-0805G`) | $P_d=100\,\text{mW}$、$I_F=30\,\text{mA}@25^\circ\text{C}$ → **$\approx 7\,\text{mA}@85^\circ\text{C}$**（PDF p.5 曲線）、$V_R=5\,\text{V}$、$V_F=2.6\sim 3.1\,\text{V}@5\,\text{mA}$、$IV=175\sim 430\,\text{mcd}@5\,\text{mA}$、**$-40\sim +85^\circ\text{C}$** | ① 最悪最小電流：$V_{\text{BUS}}=4.5\,\text{V}$, $V_F=3.1\,\text{V}$, $R=2.222\,\text{k}\Omega$（$+1\%$）<br>② 定格代表：$V_{\text{BUS}}=5.0\,\text{V}$, $V_F=2.6\sim 2.85\,\text{V}$, $R=2.20\,\text{k}\Omega$<br>③ 最悪最大電力：$V_{\text{BUS}}=5.5\,\text{V}$, $V_F=2.75\,\text{V}$, $R=2.178\,\text{k}\Omega$ | ① $I_{F,\min} = 0.630\,\text{mA}$（実測 $V_F\approx 2.5\sim 2.8\,\text{V}$ で $0.77\sim 0.90\,\text{mA}$、視認十分）<br>② $I_{F,\text{nom}} = 0.977\sim 1.091\,\text{mA}$<br>③ $P_{\text{LED},\max} = 3.472\,\text{mW}$ | $I_F \le 20.3\%@85^\circ\text{C}$ ($\approx 5\times$)<br>$P_{\text{LED}} \le 3.47\%$ ($>28\times$) | **PASS** |
| **`R0201` / `R0202`** (`C4190`, $2.2\,\text{k}\Omega\pm 1\%$) | 同上（$82.35\,\text{mW}@85^\circ\text{C}$, $75\,\text{V}$） | 連続 LOW 保持：$3\text{V}3 = 3.465\,\text{V}$ ($+5\%$), $R = 2.178\,\text{k}\Omega$（$-1\%$） | $I_{\text{sink}} = 1.591\,\text{mA}$（公称 $1.500\,\text{mA}$）<br>$P_R = 5.512\,\text{mW}$ | $6.69\%@85^\circ\text{C}$ ($>14\times$)<br>I2C $3\,\text{mA}$ 規格に対し $53\%$ | **PASS** |
| **`R0203`** (`C25804`, $10\,\text{k}\Omega\pm 1\%$) | $100\,\text{mW}@70^\circ\text{C}$、$82.35\,\text{mW}@85^\circ\text{C}$、$75\,\text{V}$（$\text{RCWV}=31.62\,\text{V}$）、$-55\sim +155^\circ\text{C}$ | 連続 HIGH：$3.465\,\text{V}$, $R = 9.9\,\text{k}\Omega$（$5.5\,\text{V}$ 誤印加時含む） | $I = 0.350\,\text{mA}$, $P_R = 1.213\,\text{mW}$<br>（$5.5\,\text{V}$ 異常時 $3.056\,\text{mW}$） | $1.47\%@85^\circ\text{C}$ ($>67\times$) | **PASS** |

> *(※注1) 一次情報照合メモ：`C50980` 原本メーカー PDF p.1 の環境温度は `-55℃~105℃`、ピン長は `5.8±0.2 mm / 2.8±0.2 mm` だが、EasyEDA/LCSC カタログ属性は `-40℃~+105℃`・`6mm / 3mm` と表記されている。電気的・機械的に問題はないが、G4 筐体クリアランス検証は原本 PDF 実寸を正とすること。また `sheet.json` の `R0204` 注記 `If=0.75-1.32mA` に対し、PDF 表記 $V_F=2.6\sim 3.1\,\text{V}$ ＋抵抗 $\pm 1\%$ 考慮の厳密範囲は $0.630\sim 1.331\,\text{mA}$（低電流 $V_F\approx 2.4\,\text{V}$ 時は最大 $1.423\,\text{mA}$）であり、全範囲で安全かつ視認性良好である。*

---

### 3.3 `P2-05` / `P2-06`: Reducer Pad・ネットリスト・DRC・BOM・視覚品質検証

1. **SCH DRC (`drc.json`)**: `{"strictPass": true, "verbose": []}` — Error 0 / Warning 0 / Float 0。
2. **ネットリスト突合 (`netlist_verify.json`)**: `ok: true`, `expectedNetCount: 16`, `actualNetCount: 16`, `errors: []`。全 7 部品・全 52 ピンが 100% 意図通りに結線。
3. **Reducer Pad (`NT0201`) ＆ BOM リーク検証 (`bom.csv`)**:
   - `NT0201` は `netlist.json` で `"Add into BOM": "no"`, `"ADX_Type": "ReducerPad"`, `"DeviceName": "ADX_RED_150_025"`。
   - `bom.csv`（4 行・計 6 部品：`J0201`×1, `LED0201`×1, `R0201,R0202,R0204`×3, `R0203`×1）に対し公式リーク監視正規表現 `(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_` を実行した結果、**一致 0 件（BOM リーク完全ゼロ）**。
4. **`WARN` 所見詳細（2 項目、総合 `P2-06 = WARN`）**:
   - **WARN-1（Dual-Mode DNP フィルタ管理）**: `1_architecture/architecture_contract.md` §3 で Lite PCBA 時も既定 DNP 指定の **`J0201` (`C50980` Extended THT)・`R0201`・`R0202`・`R0203`** が、単頁 EasyEDA `bom.csv` には `Add into BOM = yes` で計上されている。このまま無加工で PCBA 発注すると、① `J0201` の不要な Extended＋THT 手実装費発生、② `R0201/R0202` 実装による Core 側 I2C プルアップとの並列過負荷（$2.2\,\text{k}\Omega \parallel 2.2\,\text{k}\Omega = 1.1\,\text{k}\Omega$）、③ `R0203` 実装による `P03` GPIO への不要な $10\,\text{k}\Omega$ 負荷が生じる。また `schematic.png` 上の個別部品 Value 文字列には `(DNP)` が表示されておらず緑注記頼みとなっている。**G3 `final_bom.csv` および G8 Lite PCBA BOM/CPL 生成スクリプトにてこれら 4 点を確実に除外すること**。
   - **WARN-2（`schematic.png` 軽微な文字・配線重畳）**: 直接目視により以下を確認（いずれも電気接続欠陥なし・判読可能のため `WARN` 扱い）：
     - 右下 5V LED 部：ネットラベル `VBUS_LED_5V` の末尾が `R0204` 抵抗シンボル左端に重畳、および `R0204` 属性テキスト `75V` が `LED_5V_ANODE` 水平配線上に重畳。
     - 左上 `J0201` 部：上部左右の `GND` フラグ文字（`F_GND_J02_L` / `F_GND_J02_R`）を `ADX_P01_AIN` 水平配線が横断（ネットリスト上ショートなし）。
     - 右下タイトルブロック `Page` 枠：`S02_BUS_BREAKOUT_40P` の折り返し上端が枠線に軽微接触（EasyEDA 既定 A4 枠由来）。

---

## 4. `P2-07`: 下流工程（G3〜G8・製造・ユーザーガイド）への地雷申し送りリスト

原本メーカー PDF 4 点および回路解析から抽出した下流必須注意事項：

1. **[PCBA / 手はんだ / 洗浄 — `LED0201` `C2297` `KT-0805G` PDF p.2, 3, 6–10]**:
   - **超音波洗浄厳禁（§11.2.1）**: IPA / 純アルコール拭取または 1 分以内浸漬＋室温 15 分乾燥のみ許容。アセトン・トリクロロエチレン・シンナー接触禁止（§11.2.2）。
   - **手はんだ厳格制限（§11.1.3 / p.3）**: ベアボード利用者が手はんだ実装する際は **最大 $300^\circ\text{C}$・$3\,\text{s}$ 以内・1 回限り・こて最大 $25\,\text{W}$**（高温時に軟質樹脂レンズへ触れないこと）。G7 `USER_GUIDE.md` に明記推奨。
   - **リフロー・吸湿管理（p.2, 7, 8, 9）**: リフロー最大 $260^\circ\text{C}/10\,\text{s}$（信頼性試験 $255^\circ\text{C}/10\,\text{s}$ **最大 2 回まで**）。**吸湿敏感部品（§11.4.2）**：開封後フロアライフ 7 日（$\le 30^\circ\text{C}/60\%\text{RH}$）、超過時はベーキング必須（リール $60^\circ\text{C}\pm 5^\circ\text{C}/24\,\text{h}$）。
   - **極性・CPL 回転確認（p.2, 6）**: Pin 1 = Anode (`+`)、Pin 2 = Cathode (`-`, 上面緑点・下面緑矢印先端、リール送り穴側）。G7 シルクに明瞭なカソード極性マークを配置し、G8 JLCPCB 実装プレビューで 180° 反転ゼロを目視確認すること。
   - **動作温度上限・逆耐圧（p.3, 10）**: `Topr = -40~+85℃`（S02 ページの上限温度を $+85^\circ\text{C}$ に規定）、逆耐圧 $V_R \le 5\,\text{V}$ のため逆極性印加禁止。
2. **[PCB / 機構 / BOM — `J0201` `C50980` PDF p.1]**:
   - **推奨穴径 $\Phi 1.0\,\text{mm}$ 確認**: `□0.64 mm` 角ピン（対角 $0.905\,\text{mm}$）対応のため、G4/G8 で `HDR-TH_40P-P2.54-V-M-R2-C20-S2.54` の実ドリル径が $\ge 1.00\,\text{mm}$ であることを `.DRL` で確認すること。
   - **実寸採用**: ピン長は原本 PDF 値（嵌合 $5.8\pm 0.2\,\text{mm}$、テール $2.8\pm 0.2\,\text{mm}$、全長 $11.2\,\text{mm}$、絶縁体高さ $2.54\,\text{mm}$、幅 $5.0\pm 0.1\,\text{mm}$）を使用すること。
   - **DNP 除外**: `J0201`（Extended THT）は Lite PCBA BOM/CPL から必ず除外すること。
3. **[PCB / 運用 — `R0201/R0202/R0203`（`C4190` / `C25804` PDF p.9 & 回路解析）]**:
   - **Dual-Mode DNP 除外 ＆ ユーザー注意喚起**: Lite PCBA BOM/CPL から `R0201`, `R0202`, `R0203` を除外し、G7 シルクおよび `USER_GUIDE.md` にて「Core 側 I2C PU との重複回避」「`3V3` LDO 切離し・未実装時に `R0201/R0202` を実装すると外部 I2C バスから `3V3` へ回り込む点」を明記すること。
   - **基板厚条件（PDF §13.4）**: `1.6 mm` 以上推奨（本基板は `1.6 mm` FR4 のため適合）。
4. **[PCB / DFM — `NT0201` (`ADX_RED_150_025`)]**:
   - G5/G6 で `sync_reducer_pads.mjs` により Pin 1 (`VBUS`) ↔ Pin 2 (`VBUS_LED_5V`) の同一層橋接銅を生成し、G8 `verify_reducer_pads.py` でマスク／ペースト開口 0 および BOM/CPL 混入 0 を確認すること。

---

## 5. 独立監査サインオフ宣言（Independent Audit Sign-Off）

- **総合判定**: **`PASS WITH NOTES`**
- **チェック結果集計**: **`FAIL: 0 / WARN: 1 / PASS: 6`**
- **ゲート通過判定**: **`CLEARED`**
- **サインオフ宣言**:  
  独立 Read-Only 監査 AI として、設計側の要約に一切依拠せず、原本メーカー PDF 4 点・`ADX-BUS-SPEC-v5.0`・実ディスク上の `sheet.json`（SHA-256 `[FRESH]`）・`netlist.json`・`netlist_verify.json`・`drc.json`・`bom.csv`・`schematic.png` を直接検証・再計算した結果、電気的・規格的・定格的・データ整合上の重大欠陥（`FAIL`）は **0 件** であることを確認した。残存する軽微所見 `WARN` 1 件（`P2-06`: G3/G8 での DNP 4 点フィルタ管理および `schematic.png` の軽微な文字重畳）および §4 の下流地雷申し送り事項を人間マネージャーが認知することを条件に、ページ **`S02_BUS_BREAKOUT_40P`** の Phase 2 ゲート通過を **`CLEARED`** と宣言する。
