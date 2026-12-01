<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 独立敵対的 PDF 監査レポート：`S13_LED_MCU`（PBP v3.0 Gate 1）

- **監査対象ページ**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S13_LED_MCU/`
- **監査実施日**: 2026-12-01
- **適用規約**: `hardware/pbp/pbp_audit_playbook.md` v3.0（§1, §2: `P2-01`〜`P2-07`） / `hardware/pbp/pbp_rules.md` v3.0（R1, R3, R4）
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（設計コンテキスト隔離・一次エビデンス直接検証）
- **対象 `sheet.json` SHA-256**: `6f1327269d1e27862e67240636e542fe6f962aa18f209364c102a8b0250d3c35`

---

## 0. 検証した一次エビデンス一覧

1. **ページ成果物（実ディスク直接読取）**:
   - `2_pages/S13_LED_MCU/sheet.json`
   - `2_pages/S13_LED_MCU/netlist.json`
   - `2_pages/S13_LED_MCU/netlist_verify.json`
   - `2_pages/S13_LED_MCU/drc.json`
   - `2_pages/S13_LED_MCU/bom.csv`
   - `2_pages/S13_LED_MCU/placed_pins.json`
   - `2_pages/S13_LED_MCU/schematic.png`（画像直接目視検証）
2. **上位仕様書・契約書**:
   - `hardware/CORE-U/rev6/spec.md`（v0.7）
   - `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`
   - `hardware/library/reducer_pad/spec/reducer_pad_spec.md`（v1.0）および `catalog.json`
   - `hardware/SANDBOX/ADX/CORE-U/parts_db/parts.sqlite`（`part_pins` / `part_geometry` 照合用）
3. **原本メーカーデータシート PDF（画像直接視覚読取含む）**:
   - **`C5246356`**: HONGLITRONIC `HVRTB-3433EPX`（`Rev NO: B1 2021-10`, 全 17 頁。特に p.3 電気・最大定格、p.11–12 特性曲線、**p.13 外形図・ピン配列・面取り位置・超音波洗浄禁止**、p.14 リフロー条件、p.15 テープ＆リール、p.16 MSL-2 を直接目視確認）
   - **`C21190`**: UNI-ROYAL `0603WAF1001T5E`（`Feb.12,2019 V.3`, 全 9 頁。`1kΩ ±1% 1/10W 0603`）
   - **`C4190`**: UNI-ROYAL `0603WAF2201T5E`（`Feb.12,2019 V.3`, 全 9 頁。`2.2kΩ ±1% 1/10W 0603`）

---

## 1. チェックリスト総合サマリー（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 主な一次エビデンス所見 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `LED502` 全 6 ピン（G: `6→1`、B: `2→3` 意図的 NC、R: `5→4`）が PDF p.13 図面・`netlist.json`・`part_pins` と完全一致。3M Parent 規約適合（親 1＋2 端子 3） |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | `4.5/5.0/5.5V` 定常および `+85℃` 最悪値で LED 電流・抵抗電力（1/3 ディレーティング以内）・接合温度（$T_j \approx 87℃ \ll 125℃$）全適合。`19.9V` サージ時も R `18.57mA` / G `8.12mA` $\ll 50\text{mA}$ $I_{F,\max}$ |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | 逆耐圧非対応 LED に対し全モード・PWM 切替・負サージ・電源断で逆バイアス発生なし。R/G 独立制限抵抗により電流偏り・スニークパスなし |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `R505`/`R506`（0603 1% 100mW `-55〜+155℃`）妥当。青ダイ `LED502.2/3` 独立素子の意図的 NC 根拠・緑 `×`・浮遊ピン 0 確認（単体 DRC `SHOWDANDLING` 1 件は `VBUS_PROT` 単ピン起因の単頁特有警告、エラー 0） |
| **P2-05** | **Reducer Pad（`NT503`）適合性** | **`PASS`** | `NT503` (`ADX_RED_150_025`): Pin 1 (W)=`VBUS_PROT`、Pin 2 (T)=`VBUS_PROT_LED_MCU` (`R505.1`, `R506.1`)、`add_into_bom=false`、**`bom.csv` 内の `NT*` 0 件** を直接実証 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `errors == 0`（5/5 ネット一致）、`bom.csv` 3 品目完全一致、`schematic.png` 文字重なり・極性欠落・表題欄衝突なし |
| **P2-07** | **下流地雷の明示抽出** | **`WARN`** | 原本 PDF 由来の重要 PCBA/PCB 地雷（**Pin 3 面取り誤実装リスク**・MSL-2・超音波洗浄禁止・リフロー上限・`NT503` 橋接銅同期＆CPL 除外）を抽出し下流へ申し送り |

---

## 2. 詳細敵対的検証ログ

### P2-01：ピン配列 ＆ パッケージ照合 — **`PASS`**

1. **親部品 `LED502`（`HVRTB-3433EPX` / `C5246356`）原本 PDF p.13 視覚読取照合**:
   - パッケージ：3433 PLCC-6（`3.40 ± 0.05 × 3.30 ± 0.05 × 1.90 ± 0.05 mm`、Discrete Diode 3 素子独立 6 ピン）。
   - PDF p.13 Top View 左列（上→下）：`T-`（Pin 1）、`B+`（Pin 2）、`B-`（Pin 3、**本体左下コーナーに面取りマークあり**）。右列（下→上）：`R-`（Pin 4）、`R+`（Pin 5）、`T+`（Pin 6）。
   - `parts.sqlite`（`part_pins` PCB 座標）と `netlist.json` の 1 ピン単位突合：

| Pin | PDF p.13 機能 | PCB パッド座標 (`dx, dy` mm) | `netlist.json` ピン名 | `netlist.json` 接続ネット | 回路役割・整合判定 |
| :-: | :--- | :---: | :---: | :--- | :--- |
| **1** | `T-`（True Green カソード） | `(-1.501, +1.100)` | `T-` | `LED_MCU_K` | `P_LED_MCU_K` → S14 `Q502.3` (Drain) **一致** |
| **2** | `B+`（Blue アノード） | `(-1.501,  0.000)` | `B+` | `""`（未接続） | 意図的 N.C.（ネイティブ緑 `×` 済） **一致** |
| **3** | `B-`（Blue カソード / **面取り側**） | `(-1.501, -1.100)` | `B-` | `""`（未接続） | 意図的 N.C.（ネイティブ緑 `×` 済） **一致** |
| **4** | `R-`（Red カソード） | `(+1.501, -1.100)` | `R-` | `LED_MCU_K` | `P_LED_MCU_K` → S14 `Q502.3` (Drain) **一致** |
| **5** | `R+`（Red アノード） | `(+1.501,  0.000)` | `R+` | `LED_MCU_R_A` | `R505.2` (`1 kΩ`) → `VBUS_PROT_LED_MCU` **一致** |
| **6** | `T+`（True Green アノード） | `(+1.501, +1.100)` | `T+` | `LED_MCU_G_A` | `R506.2` (`2.2 kΩ`) → `VBUS_PROT_LED_MCU` **一致** |

2. **3M Parent 規約（PBP R4.2）適合**:
   - 親部品は `LED502`（6 ピン / 6 パッド `>= 3`）の 1 インスタンスのみ。同居部品は `R505`（2 ピン）、`R506`（2 ピン）、`NT503`（2 ピン Reducer Pad）の計 3 点のみであり完全適合。
3. **フットプリント寸法整合（PDF p.13 vs EasyEDA）**:
   - PDF p.13 推奨ランド：`1.30 × 0.70 mm`（外側スパン `4.25 mm`、内側間隔 `1.65 mm`、ピッチ `1.10 mm`、パッド間隙間 `0.40 mm`）。
   - EasyEDA `LED-SMD_6P-L3.4-W3.4-P1.10_HVRTB-3433EPX`：`1.199 × 0.599 mm`（外側スパン `4.201 mm`、内側間隔 `1.803 mm`、ピッチ `1.10 mm`、パッド間隙間 `0.501 mm`）。実リード寸法（幅 `0.5 ± 0.1 mm`、長 `0.80 ± 0.05 mm`）に対し適切かつブリッジ耐性も良好。

---

### P2-02：絶対最大定格 ＆ ディレーティング（独立再計算） — **`PASS`**

#### 2.1 一次 PDF 定格値（抜粋）
- **`HVRTB-3433EPX`（PDF p.3, p.11–12）**:
  - $T_{j,\max} = 125^\circ\text{C}$、$T_{\text{opr}} = T_{\text{stg}} = -40 \sim +110^\circ\text{C}$（Mode 1 上限 $+85^\circ\text{C}$ に対し $+25^\circ\text{C}$ 余裕）。
  - $I_{F,\max} = 50\text{ mA}$（$T_s = 25^\circ\text{C}$。p.12 温度ディレーティング曲線より、Red は $T_s \approx 110^\circ\text{C}$ まで `50 mA`、True Green は $T_s \approx 100^\circ\text{C}$ まで `50 mA` 許容 → $+85^\circ\text{C}$ 時も両色 `50 mA` フル定格）。
  - $V_f$（$I_f=20\text{ mA}, 25^\circ\text{C}$）：Red `1.80 / 2.05 / 2.40 V`（低電流 2–3 mA 実効約 `1.85 V`、p.11 曲線確認）、True Green `2.50 / 2.85 / 3.50 V`（低電流 1–2 mA 実効約 `2.55 V`）。温度係数 $\Delta V_f$（p.11）：$-40^\circ\text{C}$ 時 R `+0.15 V` / G `+0.30 V`、$+85^\circ\text{C}$ 時 R `-0.10 V` / G `-0.10 V`。
  - $R_{\text{th JSreal}}$（max）：Red `120 K/W`、True Green `180 K/W`。
  - 逆電圧 $V_r$：**「不能反向操作 / not designed for reverse operation」**。
- **`R505` (`0603WAF1001T5E`, `1 kΩ`) / `R506` (`0603WAF2201T5E`, `2.2 kΩ`)（PDF p.2, p.4–6）**:
  - 定格電力：`100 mW`（$T_a \le 70^\circ\text{C}$）。p.5 Figure 1 ディレーティング曲線（$70^\circ\text{C} \to 155^\circ\text{C}$ 直線低減）より、Mode 1 上限 **$T_a = 85^\circ\text{C}$ 時の許容電力は $100 \times \frac{155-85}{155-70} = 82.35\text{ mW}$**（1/2 = `41.18 mW`、1/3 = `27.45 mW`）。
  - 公差 `±1%`、TCR `±100 ppm/℃`（$-40 \sim +85^\circ\text{C}$ 全温度ドリフト含め保守的 `±2%` で評価）、動作温度 `-55 〜 +155℃`。
  - 最大使用電圧 `75 V`、RCWV = $\sqrt{P \cdot R}$（`1kΩ`: `10.0 V`、`2.2kΩ`: `14.83 V`）、**短時間過負荷（5 秒 STO = $2.5 \times \text{RCWV}$）：`1kΩ` = `25.0 V` (`625 mW`)、`2.2kΩ` = `37.08 V` (`625 mW`)**。

#### 2.2 独立再計算結果（`Q502 AO3400A` $R_{\text{DS(on)}} < 48\text{ m}\Omega \Rightarrow V_{\text{DS}} < 1.3\text{ mV}$ 含む）

| 動作条件 | $V_{\text{BUS}}$ | Red (`R505=1kΩ`) 電流 / 電力 | Green (`R506=2.2kΩ`) 電流 / 電力 | 合計アンバー電流 | 判定・余裕 |
| :--- | :-: | :---: | :---: | :-: | :--- |
| **定常下限（公称 $V_f$）** | `4.5 V` | `2.65 mA` / `7.02 mW` | `0.89 mA` / `1.73 mW` | `3.54 mA` | **PASS**（視認性十分） |
| **定常公称（公称 $V_f$）** | `5.0 V` | `3.15 mA` / `9.92 mW` | `1.11 mA` / `2.73 mW` | `4.26 mA` | **PASS**（`sheet.json` 記載値と一致） |
| **定常上限（公称 $V_f$）** | `5.5 V` | `3.65 mA` / `13.32 mW` | `1.34 mA` / `3.96 mW` | `4.99 mA` | **PASS** |
| **定常最悪高温（`+85℃`, $V_{f,\min,\text{hot}}$, $R=-2\%$）** | `5.5 V` | **`3.98 mA`** / **`15.52 mW`** | **`1.48 mA`** / **`4.75 mW`** | `5.46 mA` | **PASS**（$I_F$ `<= 8.0%`、抵抗電力 `18.8%` / `5.8%` @ `82.35 mW`、1/3 以下） |
| **定常最悪低温（`-40℃`, 典型低温 $V_f$, $R=+2\%$）** | `4.5 V` | `2.45 mA` | `0.74 mA` | `3.19 mA` | **PASS**（極端理論下限 20mA $V_{f,\max}+\Delta V_f$ でも R `1.91 mA` / G `0.31 mA` で両色点灯） |
| **`SMF12A` TVS サージクランプ公称** | `19.9 V` | `18.05 mA` / `325.8 mW` | `7.89 mA` / `136.8 mW` | `25.94 mA` | **PASS**（`<= 50 mA` $I_{F,\max}$） |
| **`SMF12A` TVS サージ最悪（`+85℃`, $R=-2\%$）** | `19.9 V` | **`18.57 mA`** (`18.2 V`) | **`8.12 mA`** (`17.5 V`) | `26.69 mA` | **PASS**（R `37.1%` / G `16.2%` of `50 mA`；両抵抗とも 5 秒 STO `25.0 V / 37.1 V` 未満で `< 1 ms` サージ完全無傷） |

- **LED 自己発熱・接合温度検証（`5.5 V` 100% Duty 連続）**:
  - Red 最大損失 `~7.6 mW` × `120 K/W` = $\Delta T_j \approx 0.91^\circ\text{C}$、Green 最大損失 `~4.9 mW` × `180 K/W` = $\Delta T_j \approx 0.88^\circ\text{C}$。
  - $T_a = 85^\circ\text{C}$ 連続全灯でも $T_j \approx 87^\circ\text{C} \ll 125^\circ\text{C}$（**$+38^\circ\text{C}$ 余裕**）。
- **参考検証（仕様外事象：IDC 20P へ連続 12.0 V 誤給電時）**:
  - `USB-POW` 側の 12 V 誤挿しは `U101` OVLO（`5.90 V` typ）で即遮断されるため `VBUS_PROT` には到達しない。仮に仕様外（`ADX-BUS-SPEC-v5.0` は `4.5〜5.5 V` MUST）で IDC 20P 側から連続 `12.0 V` が直接印加され、かつ `Q502` が Duty `100%` 連続 ON の場合、`R505` は `10.15〜10.51 mA` / `103〜108 mW` と 0603 連続定格（`85℃` 時 `82.35 mW`）をわずかに超えるが、定常設計範囲およびサージ保護仕様の逸脱ではない（下流申し送りとして記録）。

---

### P2-03：多モード ＆ 過渡・逆流解析 — **`PASS`**

1. **逆バイアス防止（`HVRTB-3433EPX` 逆耐圧非対応対策）**:
   - **通常 PWM 動作（`Q502` ON/OFF）**: Red と Green はそれぞれ独立したアノード制限抵抗（`R505=1kΩ`, `R506=2.2kΩ`）を介して同一電源 `VBUS_PROT_LED_MCU` に接続され、カソード（`LED502.1`, `LED502.4`）のみ `LED_MCU_K` で合流する。
     - `Q502` ON 時：`LED_MCU_K ≈ 0 V` となり各ダイ電流は各抵抗で独立決定（低 $V_f$ の Red による電流横取りなし）。
     - `Q502` OFF 過渡時：`LED_MCU_K` 電位上昇過程で Green が先に消灯（$V_{\text{BUS}}-2.5\text{ V}$ 付近）し、Red が $V_{\text{BUS}}-1.8\text{ V}$ 付近まで引き上げるが、Green アノードは常に $V_{\text{BUS}} \ge V(\text{LED\_MCU\_K})$ であるため逆バイアスは一切発生しない。定常 OFF 時は全ノードが `VBUS_PROT` に収束（逆電圧 `0 V`、`Q502` $V_{DS} \le 5.5\text{ V} \ll 30\text{ V}$）。
   - **負電圧サージ過渡時**: `VBUS_PROT` 側単方向 TVS `D103`（`SMF12A`）が順方向クランプ（約 `-0.7〜-1.2 V`）すると同時に、`Q502`（`AO3400A`）内蔵ボディダイオード（Source `GND` → Drain `LED_MCU_K`）も約 `-0.7 V` へクランプするため、LED 両端の逆電位差はほぼ相殺され、残留電流も `1 kΩ / 2.2 kΩ` で微小制限される。
2. **電源未投入・リセット・Mode 1 ディープスリープ・eFuse 遮断**:
   - **`USB-COM` 単独先挿し（`VBUS_PROT = 0 V`）**: 給電なし、回り込み経路ゼロ。
   - **MCU リセット中・起動過渡・Mode 1 ディープスリープ**: `S09` 側 `PB4` に `100 kΩ` プルダウン（`R303`）が存在し `Q502` が確実に OFF 固定されるため、起動時誤点灯ゼロ・待機消費電流は `AO3400A` リーク（$< 1\text{ µA}$）のみでゴースト点灯ゼロ。
   - **eFuse 遮断時**: `VBUS_PROT = 0 V` となり `LED502` は確実消灯（異常表示は上流給電の `S11 LED501` 赤が担う設計と整合）。

---

### P2-04：受動部品・意図的 N.C. 妥当性 — **`PASS`**

1. **受動部品妥当性**:
   - `R505`（`C21190`, `0603WAF1001T5E`, `1kΩ ±1%`, Basic）および `R506`（`C4190`, `0603WAF2201T5E`, `2.2kΩ ±1%`, Basic）：0603 100 mW・75 V・`±100 ppm/℃`・`-55〜+155℃` であり、全条件に十分な定格余裕を持つ。
2. **意図的 N.C.（`LED502.2` `B+` / `LED502.3` `B-`）**:
   - **PDF 根拠**: `HVRTB-3433EPX` は 3 素子完全独立（Discrete Diode）パッケージであり、Blue 素子（Pin 2 / Pin 3）は R/G 素子と電気的結合ゼロ。未使用ダイの両端開放は電気的リスク皆無（HBM ESD 耐量 `8000 V`）。
   - **回路図・DRC 実装**: `sheet.json` の `intentional_nc` に両ピンの明示理由あり、`schematic.png` にて Pin 2 / Pin 3 双方に EasyEDA ネイティブ緑 `×` フラグ付与を視覚確認、`drc.json` で浮遊ピン警告 `0` 件。
3. **単体 `drc.json` の精査（`NOTE`）**:
   - `drc.json` はエラー `0` 件・浮遊ピン `0` 件。`verbose` に `warn` 1 件（`rule: "SHOWDANDLING"`, `name: "$1N1"`）が存在するため `strictPass: false` となっている。
   - `sheet.json` / `placed_pins.json` / `netlist.json` の全 9 本のワイヤ座標および全 5 ネットのピン数を独立幾何解析した結果、斜め線 `0`・未分割 T 字 `0`・切断/スタブ `0` であり、1 ピンのみ接続のネットはグローバル電源 `VBUS_PROT`（`FLAG:F_VBUS_MCU` + `NT503.1`）の 1 本のみであることを特定した。したがって本 `SHOWDANDLING` は単体シート DRC 特有の単ピン電源フラグ警告であり、Phase 3 全頁統合時に他頁の `VBUS_PROT`（計 11 ピン）と結合されて自動解消する（Phase 3 にて `strictPass = true` / `SHOWDANDLING = 0` 解消を必須確認）。

---

### P2-05：Reducer Pad（`NT503` / `ADX_RED_150_025`）適合性 — **`PASS`**

`reducer_pad_spec.md`（v1.0）、`catalog.json`、`architecture_contract.md` §3 との全項目一次突合結果：

| 検証項目 | 一次データ実測値 | 規定要件 | 判定 |
| :--- | :--- | :--- | :-: |
| **デバイス / フットプリント** | `DeviceName: "ADX_RED_150_025"` / `FootprintName: "ADX_FP_RED_150_025"` (`netlist.json`) | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | **PASS** |
| **属性メタデータ** | `ADX_Type="ReducerPad"`, `ADX_Wide_mm="1.50"`, `ADX_Thin_mm="0.25"`, `ADX_Pitch_mm="1.40"`, `Convert to PCB="yes"` | `reducer_pad_spec.md` §3.4 | **PASS** |
| **Pin 1 (Wide `W`) 接続** | `placed_pins.json`: `(190, 590)` 左端 / `netlist.json`: `name="W"`, `net="VBUS_PROT"` | 幹線側 `VBUS_PROT` (`POWER_2A`) | **PASS** |
| **Pin 2 (Thin `T`) 接続** | `placed_pins.json`: `(230, 590)` 右端 / `netlist.json`: `name="T"`, `net="VBUS_PROT_LED_MCU"` | 支線側 `VBUS_PROT_LED_MCU` (`POWER_BRANCH`) | **PASS** |
| **支線給電先** | `netlist_verify.json`: `VBUS_PROT_LED_MCU = ["NT503.2", "R506.1", "R505.1"]` | `R505.1` および `R506.1` へ給電 | **PASS** |
| **BOM 除外属性** | `sheet.json`: `add_into_bom: false` / `placed_pins.json`: `add_into_bom: false` / `netlist.json`: `"Add into BOM": "no"` | 明示的 `addIntoBom = false` | **PASS** |
| **`bom.csv` への `NT*` 混入** | **`bom.csv` 全 3 行（`LED502`, `R505`, `R506`）中、`NT*` = `0` 件** | **`0` 件必須** | **PASS** |

---

### P2-06：BOM・ネットリスト・視覚品質 — **`PASS`**

1. **ネットリスト完全性（`netlist_verify.json`）**:
   - `ok: true`、`expectedNetCount: 5`、`actualNetCount: 5`、`errors: []`。全 12 ピン（`LED502`: 6、`NT503`: 2、`R505`: 2、`R506`: 2）が `sheet.json` と 100% 一致。
2. **BOM 突合（`bom.csv` × `sheet.json` × `netlist.json`）**:
   - `LED502`: `C5246356` / `HVRTB-3433EPX` / Qty `1` / Extended Part
   - `R505`: `C21190` / `0603WAF1001T5E` (`1kΩ`) / Qty `1` / Basic Part
   - `R506`: `C4190` / `0603WAF2201T5E` (`2.2kΩ`) / Qty `1` / Basic Part
   - 品番・メーカー・フットプリント・数量すべて 100% 一致（実部品 3 点、`NT503` 非計上）。
3. **回路図視覚品質（`schematic.png` 直接目視）**:
   - タイトル・サブタイトル・緑注記（2 行）・ネイティブ部品属性（パターン 2）・ネットラベル・`NT503` 紫台形シンボル（左広→右狭）・`LED502` 3 素子ダイオード極性矢印・青ダイ両端の緑 `×`・NetPort `LED_MCU_K` のすべてに文字重なり・誤読・表題欄干渉（全要素 `Y >= 355 >> 225`）なし。
   - `R505` / `R506` は縦配置（`rot = 90`）で属性が右側余白へ綺麗に収まっている。
   - *軽微 `NOTE`*: `LED502` の EasyEDA 標準シンボルはピン番号（1〜6）を非表示とする意匠だが、アノード側ネット名（`LED_MCU_G_A` / `LED_MCU_R_A`）・中央青ダイ緑 `×`・ダイオード矢印により機能と極性は一目瞭然であり視認上の支障なし。

---

### P2-07：下流地雷の明示抽出（PCB / PCBA / Phase 3〜5 / FW） — **`WARN`**

原本メーカー PDF および Reducer Pad 運用規約より、下流工程で絶対に踏んではならない以下 6 件の地雷を抽出する（人間マネージャー認知のうえ下流へ申し送ること）：

1. **【CRITICAL / PCBA 実装・シルク・CPL 地雷】`HVRTB-3433EPX` の本体面取り（Chamfer）は「Pin 3（`B-`）」であり「Pin 1（`T-`）」ではない**:
   - 原本 PDF p.13（Package Outline）視覚確認のとおり、本体左下角の方向識別面取りは **Pin 3（`B-`）** に位置する。
   - PCBA 実装時に面取りを Pin 1 と誤認して 180° 回転実装した場合、`R506`/`R505` が `B-`/`B+` に接続され、**逆電圧非対応（not designed for reverse operation）のダイへ逆バイアスが印加されて破損・不点灯**する。
   - **対策**: Phase 4/5 の PCB シルクに「面取り＝Pin 3（`B-`）」が誤認されない極性表示を行い、JLCPCB SMT 発注前の CPL 回転角プレビューを PDF p.15（Tape & Reel エンボス方向）と照合して人間が 100% 目視確認すること。
2. **【PCBA 工程地雷】MSL-2 防湿管理 ＆ 超音波洗浄厳禁 ＆ シリコンレンズ保護**:
   - **MSL-2**（PDF p.1, p.16）：アルミ防湿袋＋乾燥剤＋HIC 管理、開封後フロアライフ遵守（吸湿時ベーキング）。
   - **超音波洗浄禁止**（PDF p.13 NOTE: *"Package not suitable for ultrasonic cleaning"*）：PCBA は無洗浄フラックス（No-Clean）標準とし、超音波洗浄工程を禁止すること。
   - **軟質シリコン封止レンズ**（PDF p.1）：吸着ノズルやピンセットでのレンズ面押圧・機械ストレス禁止。
   - **鉛フリーリフロー上限**（PDF p.14）：ピーク温度 $T_p \le 260^\circ\text{C}$（推奨 `255℃`、`260℃` 保持最大 `10 s`、$T_p \pm 5^\circ\text{C}$ 以内 `10〜30 s`、`217℃` 以上 `80〜100 s`）。
3. **【PCB / Phase 5 地雷】Reducer Pad `NT503`（`ADX_RED_150_025`）橋接銅同期 ＆ CPL 除外 ＆ CAM 備考**:
   - Phase 3 ルール注入時、`VBUS_PROT` は `POWER_2A`（`minWidth >= 1.20 mm`、推奨 `1.50 mm`）、`VBUS_PROT_LED_MCU` は `POWER_BRANCH`（`0.25 mm`）へ厳密割当すること。
   - Phase 5A 完了時に必ず `sync_reducer_pads.mjs` で台形橋接銅（`isBridgingCopper: true`）を同期し、Phase 5B で `verify_reducer_pads.py` 全 7 項目 PASS（未橋接断線 0・マスク/ペースト開口 0・クリーン CPL からの `NT503` 除外）を確認すること。
   - JLCPCB 発注備考欄に「`NT*`（Reducer Pad）の橋接銅は意図的な銅箔短絡（Net-Tie）である」旨を必ず記載すること。
4. **【Phase 3 統合確認事項】単体 DRC `SHOWDANDLING`（`$1N1`）の解消確認**:
   - 本単体ページの `drc.json` に残る `SHOWDANDLING` 1 件（単ピン `VBUS_PROT`）が、Phase 3 全頁統合ビルドで `strictPass = true`（`SHOWDANDLING = 0`）へ解消することを必須確認すること。
5. **【PCB 機構・ESD 留意】Red ダイ ESD 耐量 `2000 V` ＆ 筐体光学整合**:
   - Green/Blue の HBM `8000 V` に対し Red のみ `2000 V`（PDF p.3）。筐体覗き穴／ライトパイプ付近の ESD 経路に配慮し、`S11 LED501` と高さ（`1.90 ± 0.05 mm`）および実装基準を揃えること。
6. **【FW / 恒温槽試験申し送り】温度によるアンバー色度シフト ＆ `PB4` `TCA0` PWM 駆動**:
   - PDF p.11–12 の温度特性により、`-40℃` ではやや赤橙寄り（Red 光度 `~1.35×`、Green $\Delta V_f = +0.30\text{ V}$）、`+85℃` ではやや黄緑寄り（Red 光度 `~0.65×`）へ色度が変化する。`spec.md` §8 の恒温槽試験で `-40℃ / +85℃` でのアンバー視認性を確認すること。FW は `PORTMUX.CTRLC.TCA01 = 1`（`PB4` `TCA0 WO1*`, 1–2 kHz PWM）で駆動すること。

---

## 3. 総合判定・ゲート通過可否・独立監査サインオフ宣言

- **総合判定**: **`PASS WITH NOTES`**
- **項目別集計**: **`FAIL: 0` / `WARN: 1` / `PASS: 6`**
  - `FAIL` (`0` 件): なし
  - `WARN` (`1` 件): `P2-07`（原本 PDF 由来の重要 PCBA/PCB 下流地雷：`HVRTB-3433EPX` Pin 3 面取り誤実装リスク・MSL-2・超音波洗浄厳禁・`NT503` 橋接銅同期＆CPL 除外）
  - `PASS` (`6` 件): `P2-01`, `P2-02`, `P2-03`, `P2-04`, `P2-05`, `P2-06`
- **ゲート通過可否**: **`CLEARED`**（`FAIL = 0`。人間マネージャーが上記 `P2-07` 下流申し送りおよび `P2-04` 単体 DRC `SHOWDANDLING` の Phase 3 解消予定を認知したうえで、Phase 2 凍結可）

### 独立監査サインオフ宣言
本独立 Read-Only ハードウェア監査 AI は、設計コンテキストから隔離された状態で、原本メーカー PDF 3 点（`C5246356`, `C21190`, `C4190`）の直接視覚読取および `2_pages/S13_LED_MCU/` 配下の全一次ファイル（`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json`, `schematic.png`）を敵対的に全量再検証した。電気的定格・サージ耐性・逆流防止・意図的 N.C.・Reducer Pad `NT503` 分離および BOM 除外（`NT*` 0 件）に欠陥は認められず（`FAIL = 0`）、PBP v3.0 Gate 1 通過条件を満たす（**`CLEARED`**）と判定する。
