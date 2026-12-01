<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 独立敵対的 PDF 監査レポート — `S11_LED_SYS`（PBP v3.0 Gate 1）

- **監査対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S11_LED_SYS/`
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（設計コンテキスト隔離・一次データ／原本メーカー PDF のみから直接読取・再計算）
- **監査実施日**: 2026-12-01
- **適用規約**: `pbp_rules.md` v3.0（R1, R3, R4）、`pbp_audit_playbook.md` v3.0（§1, §2 `P2-01`〜`P2-07`）、`CORE-U/rev6/spec.md` v0.7、`1_architecture/architecture_contract.md`、`reducer_pad_spec.md` v1.0 / `catalog.json`、`outputs/audit_handoff_notes.md`
- **`sheet.json` 実測 SHA-256**:
  `347e512025cb50b6d85108fb16f2cbff918abc4905b92f342af368619a22a110`
  （`project_ref.json` 記録値と 100% 一致確認済）

---

## 0. 監査サマリー

| 項目 | 結果 |
| :--- | :--- |
| **総合判定** | **`PASS WITH NOTES`** |
| **ゲート通過可否** | **`CLEARED`**（`FAIL = 0`、`WARN` 項目を人間認知のうえ凍結可） |
| **チェック項目別カウント（`P2-01`〜`P2-07`）** | **`FAIL: 0` / `WARN: 2`（詳細所見 3 件：`WARN-01`〜`WARN-03`） / `PASS: 5`** |
| **実部品 / Reducer Pad 構成** | 親部品 `LED501` ×1 ＋ 2 端子受動部品 ×5（計 **6 点 BOM 計上**）＋ `NT501`/`NT502` ×2（**`bom.csv` 混入 0 件**） |
| **一次データ検証対象** | `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json`, `placed_pins/S11_LED_SYS.json`, `project_ref.json`, `schematic.png`（直接目視）, `parts.sqlite`（RO 照合） |
| **直接読取した原本メーカー PDF** | `C5246356_HVRTB-3433EPX.pdf`（17 頁全視覚読取）, UNI-ROYAL 厚膜抵抗共通 PDF（SHA-256 `11cd644d...ceaa5ef`、全 5 抵抗同一原本 9 頁）, `C3662799_TPS259470ARPWR.pdf`, `C66198_MMSZ5231BT1G.pdf`, `C20917_AO3400A.pdf`, `C178259_SMF12A.pdf` |

---

## 1. 項目別詳細監査結果（`P2-01` 〜 `P2-07`）

### `P2-01` ピン配列 ＆ パッケージ照合・3M Parent 適合性 — **`PASS`**

1. **3M Parent 適合性（R4.2）**:
   - 親部品 `LED501`（`C5246356`, HONGLITRONIC `HVRTB-3433EPX`）は `parts.sqlite` 上で `sch_pin_count = 6`, `pcb_pad_count = 6`（`max(6, 6) = 6 >= 3`）であり、正当な 3M Parent。
   - 同居部品は 2 端子抵抗 5 点（`R501`, `R502`, `R503`, `R504`, `R507`）および 2 端子論理 Reducer Pad 2 点（`NT501`, `NT502`）のみで、全 7 点がピン数 `== 2` を満たす。
2. **全 6 ピン原本 PDF p.13 視覚照合**:
   - `C5246356_HVRTB-3433EPX.pdf` p.13「Package Outline（Top View）」を直接視覚読取し、`netlist.json`・`placed_pins/S11_LED_SYS.json`・`parts.sqlite`（`sch`/`pcb` 双方）と 1 ピンずつ突合した結果、**全 6 ピン完全一致**：

| Pin | 原本 PDF p.13 機能・極性 | `parts.sqlite` PCB パッド中心 `(dx, dy)` [mm] | `netlist.json` 接続ネット | 回路接続先 | 判定 |
| :-: | :--- | :---: | :--- | :--- | :-: |
| **1** | `T-`（True Green カソード） | `(-1.501, +1.100)` | `GND` | `FLAG:F_GND_SYS_G` | **PASS** |
| **2** | `B+`（Blue アノード） | `(-1.501, 0.000)` | `LED_SYS_B_A` | `R503.2` (`1 kΩ`) | **PASS** |
| **3** | `B-`（Blue カソード）**【本体面取り角 / Mark】** | `(-1.501, -1.100)` | `LED_SYS_B_K` | `PORT:P_LED_SYS_B_K` → `S12 Q501.3 (D)` | **PASS** |
| **4** | `R-`（Red カソード） | `(+1.501, -1.100)` | `EFUSE_FLT_N` | `R507.2` + `PORT:P_EFUSE_FLT_N` → `S01 U101.3/4, D102.1` | **PASS** |
| **5** | `R+`（Red アノード） | `(+1.501, 0.000)` | `LED_SYS_R_A` | `R504.2` (`5.1 kΩ`) + `R507.1` (`10 kΩ`) | **PASS** |
| **6** | `T+`（True Green アノード） | `(+1.501, +1.100)` | `LED_SYS_G_A` | `R502.2` (`2.2 kΩ`) ← `R501` (`0 Ω`) | **PASS** |

3. **パッケージ寸法・推奨ランド照合（PDF p.13 vs `parts.sqlite`）**:
   - 外形：`3.40±0.05 × 3.30±0.05 × 1.90±0.05 mm`（3433 PLCC-6）、ピンピッチ `1.10±0.1 mm`。
   - EasyEDA フットプリント `LED-SMD_6P-L3.4-W3.4-P1.10_HVRTB-3433EPX` はパッド `1.199 × 0.599 mm`、外端幅 `4.201 mm`（PDF 推奨 `4.25 mm` 差 `-0.049 mm`）、内端隙間 `1.803 mm`（推奨 `1.65 mm` 差 `+0.153 mm`）、縦ピッチ `1.100 mm`（完全一致）、縦隙間 `0.501 mm`（推奨 `0.40 mm` より余裕増）。実装適合性良好。
   - **面取り位置確認**: PDF p.13 上で方向識別マーク（面取り）は左列下端 **`Pin 3 (B-)`** にあることを直接確認（`Pin 1` ではない。`P2-07` へ最重点申し送り）。

---

### `P2-02` 絶対最大定格 ＆ ディレーティング再計算 — **`WARN`**（`WARN-03`: `S01 WARN-01` 境界継続）

#### 基準定格（原本メーカー PDF 一次引用）
- **`LED501` (`HVRTB-3433EPX`, PDF p.3, p.11, p.12)**:
  - $T_{opr} = -40 \sim +110℃$（Mode 1 上限 `+85℃` に対し **`+25℃` 余裕**）、$T_{j,\max} = 125℃$、$I_{F,\max} = 50\text{ mA}$（p.12 ディレーティング曲線より $T_s = +85℃$ でも R/G/B 全 3 ダイとも **`50 mA` フル定格維持**）。
  - $V_F$（$25℃, 20\text{ mA}$）：Red `1.80 / 2.05 / 2.40 V`、Green `2.50 / 2.85 / 3.50 V`、Blue `2.70 / 2.85 / 3.40 V`。p.11 曲線より低電流（`1–2 mA`）時の代表 $V_F$ は Red `~1.80–1.90 V`、Green `~2.55 V`、Blue `~2.65 V`。温度係数は `+85℃` で約 `-0.08 ~ -0.10 V`、`-40℃` で Red `+0.13 V` / Green `+0.30 V` / Blue `+0.15 V`。
  - $R_{thJS,\text{real}}$（max）：Red `120 K/W`、Green `180 K/W`、Blue `180 K/W`。
- **UNI-ROYAL 抵抗 5 点（共通 PDF Rev V.3, p.4–6）**:
  - `0603`（`R502`, `R503`, `R504`, `R507`）：$P_{70℃} = 100\text{ mW}$、$V_{\text{work},\max} = 75\text{ V}$、$V_{\text{ovl},\max} = 150\text{ V}$、$T_{opr} = -55 \sim +155℃$、公差 `±1%`、TCR `±100 ppm/℃`（`-40〜+85℃` 総合公差 `±1.65%`）。
  - **`+85℃` 直線ディレーティング（p.5 Fig.1）**:
    $$P_{\text{derated}}(85℃) = 100\text{ mW} \times \frac{155 - 85}{155 - 70} = 100 \times \frac{70}{85} = \mathbf{82.35\text{ mW}}$$
  - **短時間過負荷（STO, p.5–6 §11 item 4.13）**: `2.5 × RCWV`（または `150 V` の小さい方）を **5 秒間**印加可能（$P_{\text{STO}} = 6.25 \times P_{\text{rated}} = 625\text{ mW}$ @ `70℃` / **`514.7 mW`** @ `+85℃` 換算）。各抵抗の `2.5 × RCWV` は `R502: 37.1 V`, `R503: 25.0 V`, `R504: 56.5 V`, `R507: 79.1 V` であり、すべて `19.9 V` サージ電圧を上回る。
  - `0805 0 Ω`（`R501`, `0805W8F0000T5E`）：$< 50\text{ m}\Omega$、定格電流 `2 A`（過負荷 `5 A`）、$V_{\max} = 150\text{ V}$、$-55 \sim +155℃$。実電流 `<= 8.1 mA`（`19.9 V` サージ最悪でも `247×` 余裕、発熱 `<= 3.3 µW`）。

#### 独立再計算結果一覧

1. **緑チャネル（G: `VBUS_PROT → NT502 → R501 (0 Ω) → R502 (2.2 kΩ) → LED501.6/1 → GND`）**:

| 条件 | 代表電流（$V_F=2.55\text{ V}$ / `[2.85V基準]`） | 最悪最大電流（$+85℃, V_F=2.30\text{ V}, R_{\min}$） | 最悪最小電流（$-40℃, V_F=3.15\text{ V}, R_{\max}$） | `R502` 電力（代表 / 最悪） | 定格比較 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `4.5 V`（下限） | `0.89 mA` `[0.75 mA]` | `1.02 mA` | `0.60 mA` | `1.73 / 2.24 mW` | `2.7%` of `82.35 mW` (**PASS**) |
| `5.0 V`（公称） | `1.11 mA` `[0.98 mA]` | `1.25 mA` | `0.83 mA` | `2.73 / 3.37 mW` | `4.1%` of `82.35 mW` (**PASS**) |
| `5.5 V`（上限） | `1.34 mA` `[1.20 mA]` | `1.48 mA` | `1.05 mA` | `3.96 / 4.73 mW` | `5.7%` of `82.35 mW` (**PASS**) |
| **`19.9 V` TVS サージ**（`D103 SMF12A`, `10/1000 µs`） | `7.82 mA` `[7.75 mA]` | **`8.09 mA`**（`<< 50 mA`, `6.2×` 余裕） | `7.33 mA` | `134.5 / 141.5 mW` | `27.5%` of `514.7 mW` 5s STO @ `85℃` (**PASS**) |

2. **青チャネル（B: `VBUS_PROT → NT502 → R503 (1.0 kΩ) → LED501.2/3 → LED_SYS_B_K → Q501 AO3400A`）**:
   - `Q501`（`AO3400A`, PDF p.1–2）：$V_{DS,\max} = 30\text{ V} > 19.9\text{ V}$、$R_{DS(\text{on})} < 48\text{ m}\Omega$ @ $V_{GS}=2.5\text{ V}$（`3.3 V` 駆動時 $V_{DS} < 0.15\text{ mV}$ で無視小）。

| 条件 | 代表電流（$V_F=2.65\text{ V}$ / `[2.85V基準]`） | 最悪最大電流（$+85℃, V_F=2.50\text{ V}, R_{\min}$） | 最悪最小電流（$-40℃, V_F=3.55\text{ V}, R_{\max}$） | `R503` 電力（代表 / 最悪） | 定格比較 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `4.5 V`（下限） | `1.85 mA` `[1.65 mA]` | `2.03 mA` | `0.93 mA` | `3.42 / 4.07 mW` | `4.9%` of `82.35 mW` (**PASS**) |
| `5.0 V`（公称） | `2.35 mA` `[2.15 mA]` | `2.54 mA` | `1.43 mA` | `5.52 / 6.35 mW` | `7.7%` of `82.35 mW` (**PASS**) |
| `5.5 V`（上限） | `2.85 mA` `[2.65 mA]` | `3.05 mA` | `1.92 mA` | `8.12 / 9.15 mW` | `11.1%` of `82.35 mW` (**PASS**) |
| **`19.9 V` TVS サージ**（`D103 SMF12A`, `10/1000 µs`） | `17.00 mA` `[17.05 mA]` | **`17.59 mA`**（`<< 50 mA`, `2.84×` 余裕） | `16.23 mA` | `289.0 / 304.3 mW` | `59.1%` of `514.7 mW` 5s STO @ `85℃`（$V_R=17.3\text{ V} < 25\text{ V}$）(**PASS**) |

3. **赤チャネル（R: `USB_POW_VBUS → NT501 → R504 (5.1 kΩ) → [LED501.5/4 || R507 (10 kΩ)] → EFUSE_FLT_N`）**:
   - **正常時（`USB_POW_VBUS = 5.5 V`, `AUXOFF`/`FLT#` Hi-Z ＋ `D102 MMSZ5231BT1G` 5.1V ツェナーリーク）**:
     - `TPS259470` リーク上限：`AUXOFF` $I_{PGLKG} \le 3\ \mu\text{A}$ ＋ `FLT#` $I_{FLTLKG} \le 1\ \mu\text{A}$ ＝ 計 `4 µA max`（PDF p.9）。
     - `D102`（`MMSZ5231BT1G`, PDF p.3, p.5–6）：$V_Z = 4.85 \sim 5.36\text{ V}$ @ $20\text{ mA}$、$I_R \le 5\ \mu\text{A}$ @ `2 V`、TC $\approx +1.5\text{ mV/℃}$。`5.5 V` 印加時はソフトニー域に入るが、`R504 (5.1 kΩ) + R507 (10 kΩ) = 15.1 kΩ` で電流制限され、仮に極端なソフトニー下限 `V(EFUSE_FLT_N) = 4.20 V`（`+85℃` 実効最悪）〜 `3.80 V`（`-40℃` 極端想定）まで垂れても、分圧された赤ダイ両端電圧は：
       $$V_{\text{LED,R}} = (5.50 - 4.20) \times \frac{10}{15.1} + 4\ \mu\text{A}\times 10\text{ k}\Omega = \mathbf{0.90\text{ V}} \quad (\text{極端 } 3.80\text{ V でも } 1.17\text{ V})$$
     - 赤ダイの高温 `+85℃` 立ち上がり電圧（`~1.50 V`）未満へ十分な余裕（`>= +0.60 V`）で抑え込まれる（`1.50 V` に達するには `EFUSE_FLT_N <= 3.26 V` かつリーク `>= 148 µA` が必要）。**ゴースト点灯ゼロを数式実証**。
   - **12V 誤挿し OVLO 時（`USB_POW_VBUS = 12.0 V`, `TPS259470` Table 8-3/8-4 より `FLT# = H (Hi-Z)`, `AUXOFF = L` が単独シンク）**:
     - 公称条件（`12.0 V`, $V_F = 1.90\text{ V}$, $R_{504} = 5.1\text{ k}\Omega$, $V_{OL} = 0 \sim 0.1\text{ V}$）：
       - 合計シンク電流 $I_{\text{sink}}(\text{AUXOFF}) = \frac{12.0 - 1.90}{5.1\text{ k}} = \mathbf{1.98\text{ mA}}$（$V_{OL}=0.1\text{ V}$ 時 **`1.96 mA`**）
       - `R507` 分流 $I_{R507} = \frac{1.90}{10\text{ k}} = \mathbf{0.19\text{ mA}}$
       - 赤 LED 電流 $I_{\text{LED,R}} = 1.98 - 0.19 = \mathbf{1.79\text{ mA}}$（$V_{OL}=0.1\text{ V}$ 時 **`1.77 mA`**）
       - `R504` 電力 $P_{R504} = \frac{(12.0 - 1.90)^2}{5.1\text{ k}} = \mathbf{20.00\text{ mW}}$（`82.35 mW` @ `+85℃` の **`24.3%`**、`4.1×` 余裕）、`R507` 電力 `0.36 mW`。
     - **敵対的最悪値（`WARN-03`）**: 高温 `+85℃`（$V_F = 1.65\text{ V}$）・$R_{504,\min} = 5.016\text{ k}\Omega$・$V_{OL}=0\text{ V}$ 条件では、`12.0 V` で $I_{\text{sink}} = \mathbf{2.06\text{ mA}}$（$P_{R504} = 21.36\text{ mW}$）、`+5%` 電源公差 `12.6 V` では $I_{\text{sink}} = \mathbf{2.18\text{ mA}}$（$P_{R504} = 23.90\text{ mW}$, `29.0%` of `82.35 mW`）となる。TI 原本 PDF に `AUXOFF` 連続シンク電流上限が未規定（`S01 WARN-01` 継続）のため、Bring-Up で `12.0–12.6 V` 時の `EFUSE_FLT_N` $V_{OL}$ 実測が必須。
   - **`5.0 V` 過電流／熱保護／RCB 異常時（`FLT# = L`, $R_{FLT} = 12.3\ \Omega$ typ）**:
     - `5.0 V`（$V_F = 1.75 \sim 1.90\text{ V}$）：$I_{\text{tot}} = 0.61 \sim 0.64\text{ mA}$、$I_{R507} = 0.18 \sim 0.19\text{ mA}$、**$I_{\text{LED,R}} = 0.42 \sim 0.46\text{ mA}$**（`4.5 V` 下限で `0.32–0.36 mA`）、$V_{OL} \approx 7.5\text{ mV}$。高輝度赤ダイ（`500–1000 mcd @ 20 mA`）のため室内視認は可能だが、12V OVLO 時より控えめな輝度となる（`12 V` シンク `<= 2 mA` 制約とのトレードオフ）。
   - **`19.9 V` TVS サージ時（`D101 SMF12A` $V_C = 19.9\text{ V}$ @ `10/1000 µs`, `AUXOFF = L`）**:
     - 最悪値（$+85℃, V_F=1.70\text{ V}, R_{504,\min}$）：$I_{\text{tot}} = \mathbf{3.63\text{ mA}}$（$I_{\text{LED,R}} = 3.46\text{ mA} \ll 50\text{ mA}$, `14.5×` 余裕）、**$P_{R504} = \mathbf{66.04\text{ mW}}$** — 過渡サージ時ですら **`+85℃` 連続定格 `82.35 mW` 未満**（5 秒 STO `514.7 mW` 比 `7.8×` 余裕）。OVLO 動作前 `1.2 µs` 間（`D102` `5.1 V` クランプ）は $I_{\text{tot}} = 2.52\text{ mA}$, $P_{R504} = 32.4\text{ mW}$ とさらに軽微。
4. **`LED501` 接合温度上昇 $\Delta T_J$**:
   - 全色点灯最悪（`5.5 V` G+B+R 計 `< 17 mW`）でも $\Delta T_J < 3.0℃$ → $T_J \le 88℃ \ll 125℃$（`+37℃` 余裕）。12V OVLO 時（Red 単独 `<= 4.84 mW`）は $\Delta T_J \le 0.58℃$ → $T_J \le 85.6℃$。

---

### `P2-03` 多モード ＆ 過渡・逆流・逆バイアス解析 — **`PASS`**

| 動作モード | `USB_POW_VBUS` | `VBUS_PROT` | `USB_COM_DET` / `EFUSE_FLT_N` | 緑 (G) | 青 (B) | 赤 (R) | 逆バイアス有無 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :--- |
| **Mode 1（IDC 外部受電）** | `0 V` *(RCB 遮断・`U101` リーク `4.86µA`×`31.4kΩ` `<= 0.15V`)* | `5.0 V` | `0 V` / `0 V` | **点灯** (`~1.1 mA`) | 消灯（`Q501` OFF） | 消灯（$V_R \le +0.10\text{ V}$） | **全 3 ダイ `0 V`** |
| **Mode 2（`USB-POW` 受電）** | `5.0 V`（`4.5–5.5 V`） | `5.0 V` | `0 V` / Hi-Z（`D102` 保護） | **点灯** (`~1.1 mA`) | 消灯（`Q501` OFF） | **消灯（ゴーストゼロ）** | **全 3 ダイ `0 V`** |
| **Mode 3（`USB-COM` 接続）** | `5.0 V` | `5.0 V` | `3.3 V` / Hi-Z | **点灯** (`~1.1 mA`) | **点灯** (`~2.35 mA`) → **シアン** | **消灯（ゴーストゼロ）** | **全 3 ダイ `0 V`** |
| **12V 誤挿し OVLO** | `12.0 V` | `0 V` | `0 V` / **`LOW` (`AUXOFF`)** | 消灯 | 消灯 | **赤単独点灯** (`~1.79 mA`) | **全 3 ダイ `0 V`** |
| **Mode 1+2 同時給電（RCB）** | `5.0 V` | `5.1 V` | `0 V` / **`LOW` (`FLT#`)** | **点灯** | 消灯 | **点灯** (`~0.42 mA`) → **黄/橙** | **全 3 ダイ `0 V`** |

- **`HVRTB-3433EPX` 逆耐圧非対応（`not designed for reverse operation`, PDF p.3）の敵対検証（`NOTE`）**:
  - 上記全 5 定常／異常モードにおいて逆バイアス印加は完全に **`0 V`**。
  - **負サージ／逆極性過渡時**: `USB_POW_VBUS`（`D101`）および `VBUS_PROT`（`D103`）ともに**単方向 `SMF12A`**（カソード＝VBUS、アノード＝GND）が実装されているため、負サージは順方向ドロップ **`-0.7 ~ -1.5 V`** でクランプされる。この瞬間、Green には `R502 (2.2 kΩ)` 越しに `-0.7 ~ -1.5 V`（逆電流 `< 0.7 mA` 制限）、Red には `R504/R507` 分圧で `-0.46 ~ -0.99 V`（`D102` 順方向クランプも協調）、Blue には `Q501` ボディダイオードがカソード側を `-0.7 V` へクランプするため `0 ~ -0.8 V` のみとなる。`J101`（Type-C）および `CN301`（キー付 IDC）は機械的に逆挿し不可であり、定常逆極性印加経路は存在しない。

---

### `P2-04` 受動部品・意図的 N.C. 妥当性 ＆ 単独 DRC — **`PASS`**

1. **`R501`（`C17477`, `0805W8F0000T5E`, `0 Ω` 0805 Basic）の妥当性**:
   - `spec.md` §6.4 OPTION ② に完全準拠。`R502 (2.2 kΩ)` と直列に配置されているため、① Mode 1 深睡眠特化時にパターン切断・防湿劣化なしで手はんだ除去可能、② 再有効化時にはんだブリッジしても `R502` が直列残存するため LED 焼損リスクゼロ、③ 0805 パッケージにより手作業リワーク性良好（JLCPCB Basic 在庫 `344万` 個）。
   - *注記*: 監査指示文中の型番表記は `0805W8J0000T5E`（5%）であったが、`bom.csv`・`netlist.json`・`parts.sqlite`・原本 PDF ファイル名はいずれも実在の LCSC `C17477`＝**`0805W8F0000T5E`** で完全統一されている（ジャンパ仕様はどちらも `< 50 mΩ`, `2 A` 定格で同一）。
2. **全 5 抵抗定格適合**: 全品 UNI-ROYAL 厚膜 `-55〜+155℃`（Mode 1 `+85℃` に対し `+70℃` 余裕）、`±1%`、耐圧 `75 V / 150 V >> 19.9 V`、全品 JLCPCB Basic 在庫潤沢（`340万〜3800万` 個）。
3. **意図的 N.C.**: `intentional_nc = []`（0 件、`LED501` 全 6 ピン使用のため妥当）。
4. **単独 SCH DRC（`drc.json` 直接読取）**:
   - **Error**: **`0`**
   - **Floating / Unconnected Pin**: **`0`**
   - **Warning**: **`4` 件**（全件 `SHOWDANDLING`：`96bc822358f957b2 ($1N16)`, `e919f3c405b06ac7 ($1N18)`, `77ed42285d7b249f ($1N19)`, `2485023b5b054abf ($1N12)`）。本単体ページ上で 1 部品ピンのみ接続される境界ネット 4 本（`VBUS_PROT`, `GND`, `LED_SYS_B_K`, `USB_POW_VBUS`；なお `EFUSE_FLT_N` は `LED501.4`＋`R507.2` の 2 ピン接続のため非対象）に対応する PBP 単体頁特有の警告であり、Phase 3 全頁統合で `0` 件（`strictPass = true`）へ解消されることを必須確認（`NOTE`）。

---

### `P2-05` Reducer Pad（`NT501`, `NT502`）適合性 — **`PASS`**

`sheet.json`・`netlist.json`・`netlist_verify.json`・`bom.csv`・`catalog.json`・`architecture_contract.md` §3 を直接突合し、全基準 100% 適合を実証：

| Ref | デバイス / フットプリント | `Pin 1 (W)` 幹線ネット | `Pin 2 (T)` 支線ネット（接続先） | `Add into BOM` (`netlist.json` / `sheet.json`) | `bom.csv` 混入 | 幾何属性（`catalog.json` 突合） |
| :-: | :--- | :--- | :--- | :-: | :-: | :--- |
| **`NT501`** | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `USB_POW_VBUS`（`POWER_2A` 1.50mm） | `USB_POW_VBUS_LED`（`R504.1`, 0.25mm） | `"no"` / `false` | **0 件** | `1.50 -> 0.25mm`, `Pitch 1.40mm`, `Convert to PCB = yes` (**完全一致**) |
| **`NT502`** | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `VBUS_PROT`（`POWER_2A` 1.50mm） | `VBUS_PROT_LED_SYS`（`R501.1`, `R503.1`, 0.25mm） | `"no"` / `false` | **0 件** | `1.50 -> 0.25mm`, `Pitch 1.40mm`, `Convert to PCB = yes` (**完全一致**) |

- `schematic.png` 上でも紫台形シンボルが左太（`Pin 1 W`）→右細（`Pin 2 T`）の正しい向きで配置され、`bom.csv`（全 6 行）に `NT*` の混入は **0 件**であることを直接確認。

---

### `P2-06` BOM・ネットリスト・視覚品質・成果物整合 — **`WARN`**（`WARN-01`, `WARN-02`）

1. **ネットリスト突合（`netlist_verify.json`）**: `"ok": true`, `expectedNetCount = 11`, `actualNetCount = 11`, **`"errors": []`**（0 件）。`sheet.json` `connections` 全 11 ネットおよび `architecture_contract.md` §5 クロスページ NetPort 契約（`P_USB_POW_VBUS` IN, `P_LED_SYS_B_K` OUT, `P_EFUSE_FLT_N` IN）と 100% 一致。
2. **BOM 突合（`bom.csv` × `sheet.json` × `netlist.json` × `parts.sqlite`）**:

| No. | Ref | Qty | Value | MPN | LCSC | Footprint | Class (`parts.sqlite`) | 突合 |
| :-: | :-: | :-: | :--- | :--- | :-: | :--- | :-: | :-: |
| 1 | `LED501` | 1 | `HVRTB-3433EPX` | `HVRTB-3433EPX` | `C5246356` | `LED-SMD_6P-L3.4-W3.4-P1.10_HVRTB-3433EPX` | Extended (`8,328`) | **PASS** |
| 2 | `R501` | 1 | `0Ω` | `0805W8F0000T5E` | `C17477` | `R0805` | Basic (`3.45M`) | **PASS** |
| 3 | `R502` | 1 | `2.2kΩ` | `0603WAF2201T5E` | `C4190` | `R0603` | Basic (`3.65M`) | **PASS** |
| 4 | `R503` | 1 | `1kΩ` | `0603WAF1001T5E` | `C21190` | `R0603` | Basic (`35.99M`) | **PASS** |
| 5 | `R504` | 1 | `5.1kΩ` | `0603WAF5101T5E` | `C23186` | `R0603` | Basic (`17.19M`) | **PASS** |
| 6 | `R507` | 1 | `10kΩ` | `0603WAF1002T5E` | `C25804` | `R0603` | Basic (`38.78M`) | **PASS** |

3. **`schematic.png` 直接目視所見**:
   - 全配線は直交（斜め線 0）、全 T 字分岐に赤ジャンクション点あり、`NT501`/`NT502` および全 5 抵抗の主要属性・LCSC 番号・注記は明瞭。
   - **`WARN-01`（ラベル重畳）**: `R501` と `R502` の間の垂直ワイヤ上に配置された縦書きネットラベル **`LED_SYS_G_JP`** の上端（`JP` 部分）が、**`R501` の抵抗シンボル矩形ボディ下端と直接重畳**している（電気接続への影響なし）。また `NOTE` として、`LED501` シンボル上にピン番号 `1..6` およびダイ色表示（`T/B/R`）が非表示となっている（アノード側ネット名で判別可能だが、視認性向上余地あり）。
4. **成果物ファイル鮮度チェック**:
   - **`WARN-02`（`placed_pins.json` 鮮度不一致）**: ページ直下の `placed_pins.json`（更新時刻 `10:56`）は、`sheet.json`（`11:01` 更新）および `placed_pins/S11_LED_SYS.json`（`11:05` 更新）より古いドラフト状態のまま残存しており、`NT502`（`y=690` vs `700`）・`R501`（`y=650` vs `670`）・`R502`（`y=545` vs `540`）の座標が不一致である。一方、最新の電気・製造成果物（`sheet.json`, `placed_pins/S11_LED_SYS.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`, `project_ref.json`）間は 100% 整合している。凍結前または整理時に直下 `placed_pins.json` を `placed_pins/S11_LED_SYS.json` で同期更新することを推奨。

---

### `P2-07` 下流地雷の明示抽出（Phase 3 / 4 / 5 / PCBA / Bring-Up 申し送り） — **`PASS`**

| # | 区分 | 下流地雷・必須確認事項 | 原本一次根拠 |
| :-: | :--- | :--- | :--- |
| **1** | **PCBA / Phase 4-5（最重要）** | **`LED501` 本体面取りは `Pin 3 (B-)`**（Pin 1 ではない）。`HVRTB-3433EPX` は**逆耐圧非対応**のため、180° 回転誤実装すると通電瞬時に逆バイアス破損する。シルク極性マークは `Pin 3 (B-)` 側に明示し、Phase 5B の JLCPCB CPL 回転プレビューで 100% 目視照合すること（`S13` `LED502` と同一地雷）。 | `HVRTB-3433EPX` PDF p.3, p.13 |
| **2** | **PCBA（MSL・リフロー・洗浄）** | **MSL-2**（ドライパック管理）、**超音波洗浄厳禁**（`Package not suitable for ultrasonic cleaning` — シリコン封止剥離・ボンディング断線防止）、鉛フリーリフロー $T_p = 255℃$ 推奨 / `260℃ max`（`t_p <= 30 s`）。 | `HVRTB-3433EPX` PDF p.1, p.13, p.14, p.16 |
| **3** | **Phase 4 / シルク** | **`R501`（`0805 0 Ω`）の作業アクセス性確保**: 周辺背高部品（`LED501` `1.9 mm`・コネクタ等）から離し、基板端寄りのこて先が入りやすい位置へ配置。シルクに **`JP_PWR_LED`** を明瞭印字すること。 | `spec.md` §6.4 OPTION ② |
| **4** | **Phase 3 / 5（Reducer Pad）** | **`NT501` / `NT502` 橋接銅同期 ＆ CPL 除外**: Phase 5A 完了時に `sync_reducer_pads.mjs` で台形橋接銅を同期し、`verify_reducer_pads.py` で未橋接 `0`・`.GTS/.GBS/.GTP/.GBP` 開口 `0`・BOM/CPL 混入 `0` を実証。JLCPCB 発注備考へ「`NT*` は意図的銅箔短絡（Net-Tie）」記載。 | `reducer_pad_spec.md` §4–5, `pbp_rules.md` R7 |
| **5** | **Phase 3（統合 DRC）** | 単体頁 `drc.json` の `SHOWDANDLING` 4 件（`VBUS_PROT`, `GND`, `LED_SYS_B_K`, `USB_POW_VBUS`）が Phase 3 全頁統合で **`strictPass = true`（0 件）** になることを確認。 | `drc.json`, `pbp_rules.md` R5 |
| **6** | **Bring-Up 実測（`S01 WARN-01` / `WARN-03`）** | ① `USB_POW_VBUS = 5.5 V`（常温および `+85℃` 恒温槽）正常動作時に **赤 LED ゴースト点灯が完全ゼロ** であること。<br>② `USB_POW_VBUS = 12.0 V`（および `12.6 V`）OVLO 遮断時に **`EFUSE_FLT_N` ($V_{OL}$) が異常上昇せず安定に赤単独点灯** すること。<br>③ `5.0 V` 過電流／Mode 1+2 RCB 時に赤（`~0.42 mA`）が十分に視認できること、Mode 3 で緑＋青が明瞭な **シアン** に合成されること。 | `audit_handoff_notes.md` `S01 WARN-01`, `TPS259470` PDF p.9/36/37 |

---

## 2. 残存 `WARN` 事項一覧

| ID | 該当項目 | 内容 | 電気・安全影響 | 推奨対応 |
| :-: | :-: | :--- | :--- | :--- |
| **`WARN-01`** | `P2-06` | `schematic.png` 上で縦書きネットラベル `LED_SYS_G_JP` の上端が `R501` ボディ下端と重畳。 | なし（`netlist_verify` 0 エラー） | 視認性向上のためラベル位置微調整が望ましい（電気無変更のため Class-A 相当。凍結容認も可）。 |
| **`WARN-02`** | `P2-06` | 直下 `placed_pins.json`（`10:56`）が `sheet.json`（`11:01`）および `placed_pins/S11_LED_SYS.json`（`11:05`）より古く 3 部品の Y 座標が旧値。 | なし（主要成果物は最新整合済） | `placed_pins/S11_LED_SYS.json` と同期し、フォルダ内ログ鮮度を統一すること。 |
| **`WARN-03`** | `P2-02` | `12.0–12.6 V` OVLO 時の `U101.3 (AUXOFF)` 最悪シンク電流 `2.06–2.18 mA`（公称 `1.96–1.98 mA`）。TI PDF に連続上限未規定（`S01 WARN-01` 継続）。 | 軽微（設計意図通り・実機検証対象） | Bring-Up で `12.0–12.6 V` 時の `EFUSE_FLT_N` $V_{OL}$ と赤ゴーストゼロを必須実測確認。 |

---

## 3. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定**: **`PASS WITH NOTES`**
- **項目別カウント（`P2-01` 〜 `P2-07`）**: **`FAIL: 0` / `WARN: 2`（詳細所見 3 件：`WARN-01`〜`WARN-03`） / `PASS: 5`**
- **ゲート通過可否**: **`CLEARED`**

> **独立監査サインオフ宣言（Independent Audit Sign-Off Statement）**  
> 本独立 Read-Only ハードウェア監査 AI は、設計 AI の要約に一切依存せず、`S11_LED_SYS` の実ディスク一次成果物（`sheet.json` SHA-256: `347e512025cb50b6d85108fb16f2cbff918abc4905b92f342af368619a22a110`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`placed_pins.json`、`placed_pins/S11_LED_SYS.json`、`schematic.png`）および原本メーカー PDF 群（`HVRTB-3433EPX`、UNI-ROYAL 厚膜抵抗、`TPS259470ARPWR`、`MMSZ5231BT1G`、`AO3400A`、`SMF12A`）を直接読取・独立再計算した。  
> その結果、電気定格・ディレーティング・ピン配列・多モード逆流防止・Reducer Pad（`NT501`/`NT502`）適合性・BOM 整合に重大欠陥（`FAIL`）は **0 件** であることを確認した。軽微な視覚重畳（`WARN-01`）、補助ピンログ鮮度差（`WARN-02`）、および上流 `S01 WARN-01` 境界継続事項（`WARN-03`）を明示した上で、**PBP v3.0 Gate 1（`S11_LED_SYS`）を `PASS WITH NOTES` / `CLEARED` として正式にサインオフする。**
