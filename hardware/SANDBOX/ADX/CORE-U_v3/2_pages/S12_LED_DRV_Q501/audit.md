<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立 PDF 敵対的監査レポート：`S12_LED_DRV_Q501`（PBP v3.0 Gate 1）

- **監査対象**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S12_LED_DRV_Q501/`
- **親部品（3M Parent）**: `Q501` — Alpha & Omega Semiconductor **`AO3400A`**（LCSC `C20917`, SOT-23, Basic Part）
- **付随 2 端子部品**: `R508` — UNI-ROYAL **`0603WAF1003T5E`**（LCSC `C25803`, 0603 100kΩ ±1% 100mW, Basic Part）
- **監査基準**: `hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§2 `P2-01`〜`P2-07`）、`hardware/pbp/pbp_rules.md`（v3.0 R1・R3・R4）
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（設計コンテキスト隔離・一次情報直接読取・再計算のみ）
- **`sheet.json` SHA-256**: `a5d9f56e362c9c3979f78e6b01d89dba3f32f1e5e6cfae0232a4f5a2daa33a64`
- **監査日**: 2026-12-01

### 検証済み一次エビデンス一覧
1. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S12_LED_DRV_Q501/{sheet.json, netlist.json, netlist_verify.json, drc.json, bom.csv, placed_pins.json, schematic.png}`
2. `hardware/CORE-U/rev6/spec.md`（v0.7）
3. `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`（PBP v3.0 Phase 1 契約）
4. 原本メーカー PDF：
   - `hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/C20917_AO3400A.pdf`（AOS `AO3400A`, Rev 3: Dec 2011, 全 5 頁直接視覚読取）
   - `hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/C25803_0603WAF1003T5E.pdf`（UNI-ROYAL Thick Film Chip Resistors, V.3 Feb.12,2019, 全 9 頁直接視覚読取）

---

## 1. 全 7 項目監査結果サマリー（`P2-01` 〜 `P2-07`）

| 監査 ID | 検証カテゴリ | 判定 | 主な一次エビデンス・所見要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `Q501`（1=G:`USB_COM_DET` / 2=S:`GND` / 3=D:`LED_SYS_B_K`）は原本 PDF Page 1 Top/Bottom View（ドット=G・右下=S・上=D）および `netlist.json` / `placed_pins.json` / `schematic.png` と 100% 一致。*（`NOTE`: 原本 PDF に数値ピン番号・外形図未記載のため、Phase 3/4 で `-BR` フットプリント物理座標を最終確認）* |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | $V_{DS,\max}=30\text{ V} > 19.9\text{ V}$（`SMF12A` クランプ最悪、余裕 `+10.1 V`）、$V_{GS}=3.3\text{ V} \ll \pm 12\text{ V}$、$R_{DS(\text{on})}<48\text{ m}\Omega$ @2.5V（3.3V 駆動・$-40^\circ\text{C}$ でも十分飽和）、$P_D < 1\ \mu\text{W} \ll 520\text{ mW}$（@85℃）、`R508` 75V/82.4mW（@85℃）に対し 3.37V/0.114mW、温度定格 `-55〜+150℃`/`+155℃` 適合 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | Mode 1/2 消費電流 `0 µA`、Mode 3 `33.0 µA`、`3V3=0V / U404 I_OFF Hi-Z` 時も `R508 (100kΩ)` によりゲート浮遊防止。ミラー結合 $\Delta V_{GS} \le 0.437\text{ V} < V_{GS(\text{th}),\min}=0.65\text{ V}$、ゲート直結駆動の減衰比 $\zeta \approx 3.0$（過減衰・発振なし）を確認 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | `R508`（`0603WAF1003T5E` 100kΩ ±1% 75V）は型番デコード・耐圧・温度係数すべて適合。意図的 N.C. = 0 ピン（契約一致）。SCH DRC エラー `0`・浮遊ピン `0` |
| **P2-05** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | `S12` は `POWER_2A` 幹線非流入頁（`NT*` 契約 `0` 点）。`bom.csv`・`netlist.json` とも `NT*` 混入 `0` 件 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`WARN`** | `netlist_verify.json` `errors=0`・`bom.csv` 100% 一致・`schematic.png` 視認性良好。ただし単独 `drc.json` で `strictPass: false`（`SHOWDANDLING` 警告 1 件：`$1N1` = 単一ピン＋NetPort ネット `LED_SYS_B_K`）。電気欠陥ではないが Phase 3 統合で `0` 件解消を必須確認 |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | Phase 3 `SHOWDANDLING` 解消確認、`-BR` フットプリント物理照合、`AO3400A` コンシューマ向け免責、厚膜抵抗リフロー／硫化リスク、Bring-Up 確認項目を抽出完了 |

---

## 2. 項目別 敵対的検証詳細

### P2-01：ピン配列 ＆ パッケージ照合 — **`PASS`**

1. **3M Parent 適合確認（R4.2）**:
   - 親部品 `Q501`（`AO3400A`, SOT-23）は 3 ピン（`max(sch_pin_count=3, pcb_pad_count=3) >= 3`）。同頁内の親部品は `Q501` の 1 インスタンスのみ、付随部品は 2 端子抵抗 `R508` のみであり、PBP R4.2 を厳密に満たす。
2. **`Q501`（`AO3400A`, `C20917`）ピン配列 1 ピン照合**:
   - 原本 PDF（`C20917_AO3400A.pdf` Rev 3, Page 1/5）SOT23 Top View / Bottom View を直接視覚読取：
     - Top View：下辺左（白ドット印）= **G**、下辺右 = **S**、上辺中央（単独端子）= **D**。JEDEC TO-236AB / SOT-23 標準番号付け（ドット起点の反時計回り）により **Pin 1 = G, Pin 2 = S, Pin 3 = D**。
     - 内部等価回路図：N チャネルエンハンスメント MOSFET、ボディダイオードは **S（アノード）→ D（カソード）**。
   - `netlist.json` / `placed_pins.json` / `sheet.json` / `schematic.png` との照合結果：

| Pin | PDF 機能 | `netlist.json` Pin Name | 接続ネット | `placed_pins.json` 座標 | 幾何アサーション / 回路図目視 | 判定 |
| :-: | :--- | :-: | :--- | :---: | :--- | :-: |
| **1** | **G (Gate)**（ドット側） | `G` | `USB_COM_DET` | `(540, 480)` | 左側ゲート端子、`R508.1`・`P_USB_COM_DET` へ接続 | **OK** |
| **2** | **S (Source)** | `S` | `GND` | `(570, 460)` | 下側ソース端子、`F_GND_Q501` へ直結 | **OK** |
| **3** | **D (Drain)**（単独側） | `D` | `LED_SYS_B_K` | `(570, 500)` | 上側ドレイン端子（`y=500 > 460`, `x=570 > 540`）、ボディダイオード S→D 正向き | **OK** |

3. **`R508`（`0603WAF1003T5E`, `C25803`）**:
   - 無極性 0603 チップ抵抗。Pin 1 `(420, 455)` = `USB_COM_DET`、Pin 2 `(420, 415)` = `GND`（`above(1, 2)` 成立）。
4. **`NOTE`（PDF 記載範囲とフットプリント確認）**:
   - `C20917_AO3400A.pdf`（Rev 3, 5 頁）には数値ピン番号（1/2/3）および SOT-23 機械外形図・推奨ランド図の記載がない（AOS はパッケージ図面を別紙提供）。EasyEDA デバイス `AO3400A_C20917` の公式フットプリントは `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`（3D 変換に 180° 回転あり）のため、Phase 3/4 にて実パッド 1/2/3 の物理配置（Top View 反時計回り `1=G, 2=S, 3=D`）を念のため機械確認すること（`P2-07` 申し送り）。

---

### P2-02：絶対最大定格 ＆ ディレーティング（数式再計算） — **`PASS`**

#### A. `Q501`（AOS `AO3400A`, 原本 PDF Page 1〜3）
1. **ドレイン−ソース電圧 $V_{DS}$**:
   - PDF 絶対最大定格：$V_{DS} = 30\text{ V}$（$BV_{DSS} \ge 30\text{ V}$ @ $I_D=250\ \mu\text{A}, V_{GS}=0\text{ V}$）。
   - 定常 OFF 時（Mode 1/2、`VBUS_PROT = 4.5〜5.5 V`）：最大 $V_{DS} \le 5.5\text{ V}$（定格比 **18.3%**、余裕 `+24.5 V`）。
   - 12 V 誤挿し・サージクランプ最悪時（下流 `D103 = SMF12A`, $V_{C,\max} = 19.9\text{ V}$）：青 LED の $V_F$・`1 kΩ` 抵抗降下を無視した最悪値でも $V_{DS,\text{surge}} \le 19.9\text{ V} < 30.0\text{ V}$（定格比 **66.3%**、余裕 **`+10.1 V`**）。
2. **ゲート−ソース電圧 $V_{GS}$**:
   - PDF 絶対最大定格：$V_{GS} = \pm 12\text{ V}$。
   - 動作時：`S05 U404 (SN74LVC1G17)` の `3V3` 出力（`3.3 V ± 2%` → 最大 `3.366 V`）。定格比 **28.1%**（余裕 `+8.63 V`）。
3. **3.3 V 駆動時のゲート余裕 ＆ オン抵抗 $R_{DS(\text{on})}$**:
   - PDF 電気特性（Page 2, $T_J=25^\circ\text{C}$）：
     - $V_{GS(\text{th})}$：Min `0.65 V` / Typ `1.05 V` / Max **`1.45 V`**（$I_D=250\ \mu\text{A}$）。
     - 低温最悪（$-40^\circ\text{C}$, 温度係数 $-4\text{ mV/}^\circ\text{C}$ 保守見積）：$V_{GS(\text{th}),\max}(-40^\circ\text{C}) \approx 1.45 + 0.004 \times 65 = 1.71\text{ V}$。
     - 最小駆動電圧（`3V3` 下限 `3.234 V` − `U404` 33µA 出力降下 `<0.01 V`）：$V_{GS,\min} \approx 3.22\text{ V} \gg 1.71\text{ V}$（低温最悪でもオーバードライブ **`+1.51 V` 以上**）。
     - $R_{DS(\text{on})}$：
       - @$V_{GS}=2.5\text{ V}, I_D=3\text{ A}$：Typ `24 mΩ` / Max **`48 mΩ`**
       - @$V_{GS}=4.5\text{ V}, I_D=5\text{ A}$：Typ `19 mΩ` / Max **`32 mΩ`**
       - PDF Page 3 Fig.4 より $T_J=125^\circ\text{C}$ での正規化係数は $\approx 1.50\text{–}1.55\times$。
     - したがって $V_{GS}=3.22\text{–}3.30\text{ V}$ 駆動時は、$25^\circ\text{C}$ で確実に **`< 48 mΩ`**（実力 Typ `~21 mΩ`）、$125^\circ\text{C}$ 最悪でも **`< 74.4 mΩ`**。
4. **ドレイン電流 $I_D$・電力損失 $P_D$・熱ディレーティング**:
   - PDF 定格：$I_D = 5.7\text{ A}$ (@$25^\circ\text{C}$), `4.7 A` (@$70^\circ\text{C}$)、$I_{DM}=30\text{ A}$、定常 $R_{\theta JA,\max} = 125^\circ\text{C/W}$（Typ `100 °C/W`）。
   - $T_A = 85^\circ\text{C}$ 定常許容損失：$P_{D,\text{allow}}(85^\circ\text{C}) = (150 - 85) / 125 = \mathbf{520\text{ mW}}$。
   - 実負荷電流（`LED_SYS` 青＋`1 kΩ` 制限抵抗）：
     - 公称（`5.0 V`, $V_F \approx 2.7\text{ V}$）：$I_D = (5.0 - 2.7)/1000 = \mathbf{2.30\text{ mA}}$。
     - 定常最悪（`5.5 V`, $V_F = 2.5\text{ V}$, `-1%` 抵抗 `990 Ω`）：$I_{D,\max} = (5.5 - 2.5)/990 = \mathbf{3.03\text{ mA}}$（定格比 **0.064%**）。
     - `19.9 V` サージ中 ON 最悪：$I_{D,\text{surge}} = (19.9 - 2.5)/990 = \mathbf{17.6\text{ mA}} \ll 4.7\text{ A}$。
   - 電力損失・温度上昇：
     - 定常最悪：$V_{DS(\text{on})} = 3.03\text{ mA} \times 0.0744\ \Omega = 0.225\text{ mV}$、$P_D = I_D^2 R_{DS(\text{on})} = (3.03\times 10^{-3})^2 \times 0.0744 = \mathbf{0.683\ \mu\text{W}}$。
     - 許容損失 `520 mW` に対し **76 万倍以上の余裕**（$\Delta T_J < 0.0001^\circ\text{C}$）。
5. **動作温度範囲**:
   - PDF 定格：$T_J, T_{STG} = \mathbf{-55^\circ\text{C} \sim +150^\circ\text{C}}$。Mode 1 仕様（`-40〜+85℃`）に対し高温側 **`+65℃`**・低温側 **`15℃`** の熱マージンを確保。

#### B. `R508`（UNI-ROYAL `0603WAF1003T5E`, 原本 PDF Page 2・4・5・6）
- 型番デコード検証（PDF Page 2 §2〜3）：`0603`（`1.60×0.80×0.45 mm`）／`WA`（`1/10 W = 100 mW` @70℃）／`F`（`±1%`）／`1003`（$100\times 10^3 = 100\text{ k}\Omega$）／`T5E`（Tape/Reel 5000pcs Lead-Free）→ 仕様と完全一致。
- 電圧定格（Page 5 §7・§9）：$RCWV = \sqrt{0.1 \times 10^5} = 100\text{ V}$ だが 0603 上限 **`75 V`**（過負荷 `150 V`）。最大印加 `3.366 V` に対し定格比 **4.49%**（余裕 **22.3×**）。
- 電力ディレーティング（Page 5 Fig.1, `70℃→155℃` 直線低減）：
  - $T_A = 85^\circ\text{C}$ 許容電力：$P_{\text{derated}}(85^\circ\text{C}) = 100\text{ mW} \times \frac{155 - 85}{155 - 70} = \mathbf{82.35\text{ mW}}$。
  - 実消費電力（最悪 `3.366 V`, `99 kΩ`）：$P = 3.366^2 / 99000 = \mathbf{0.114\text{ mW}}$（定格比 **0.139%**、余裕 **720×**）。
- 動作温度・TCR（Page 5 §7・Page 6 §11）：**`-55℃ 〜 +155℃`**（Mode 1 上限 `+85℃` に対し **`+70℃`** 余裕）、TCR `±100 ppm/℃`（`>10Ω`）。

---

### P2-03：多モード ＆ 過渡・逆流解析 — **`PASS`**

| 動作モード／過渡条件 | `USB_COM_DET` 状態 | `Q501` 状態 | `S12` 消費電流 | 敵対的安全性検証 |
| :--- | :--- | :--- | :---: | :--- |
| **Mode 1**（IDC 5V 受電、`USB-COM` 未接続） | `U404` 駆動 `LOW` (`~0 V`) | **完全 OFF** | **`0 µA`**（$I_{DSS}$ 極小） | `R508` 電流 `0 µA`。$I_{DSS} \le 1\ \mu\text{A}$ (@30V, 25℃) / 5µA (@30V, 55℃)、実 $V_{DS} \approx 2.5\text{ V}$ ではサブ µA かつ同パッケージ内緑 LED (`~1 mA`) が点灯中のためゴースト点灯リスクなし |
| **Mode 2**（`USB-POW` 受電、`USB-COM` 未接続） | `U404` 駆動 `LOW` (`~0 V`) | **完全 OFF** | **`0 µA`** | Mode 1 と同等。Mode 1/2 とも `S12` 起因の待機電流増加ゼロ |
| **Mode 3**（`USB-COM` 接続＋主電源 ON） | `U404` 駆動 `HIGH` (`3.3 V`) | **完全 ON** | **`33.0 µA`**（`R508`）+ LED `~2.3 mA` | `R508` 負荷 `33 µA` は `U404` 駆動能力 `24 mA` の `0.14%` であり論理電圧低下なし。`LED_SYS` 青点灯（緑と合成でシアン） |
| **`3V3 = 0 V` / `USB-COM` 単独先挿し・起動過渡** | `U404` **`I_OFF` Hi-Z** | **確実 OFF** | **`0 µA`** | `U404` は `I_OFF` 保証で出力 Hi-Z（電源非供給のため駆動源なし）。`R508 (100kΩ)` が `Q501` ゲートを GND 固定し、浮遊ゲート誤点灯を完全防止（放電時定数 $\tau = 100\text{ k}\Omega \times 630\text{ pF} = 63\ \mu\text{s}$） |
| **`VBUS_PROT` 投入ステップ（$dV/dt$ ミラー結合）** | `LOW` または Hi-Z | **OFF 維持** | — | $C_{rss}=50\text{ pF}, C_{iss}=630\text{ pF}$ より $\Delta V_{GS} \le 5.5\text{ V} \times (50/630) = \mathbf{0.437\text{ V}} < V_{GS(\text{th}),\min}=0.65\text{ V}$。誤ターンオンなし |
| **ゲート直列抵抗なし直結駆動（`U404` → `Q501.1`）** | 静的 DC 切替（非 PWM） | 正常スイッチ | 単発 `24 ns` 充電 | $Q_g \approx 2.1\text{ nC}$ (@3.3V), `U404` 出力抵抗 `~35 Ω` + `Q501` 内部 $R_g = 3\ \Omega$ typ (`1.5–4.5 Ω`) = `~38 Ω`。30mm 配線（$L \approx 25\text{ nH}$）の臨界制動抵抗 $2\sqrt{L/C}=12.6\ \Omega < 38\ \Omega$ より**過減衰（$\zeta \approx 3.0$、発振なし）**。単発充電エネルギー `3.4 nJ` で `U404` への熱影響ゼロ |
| **FW 誤出力衝突（`PB5` 誤って OUTPUT 駆動）** | `S09 R304 (10kΩ)` 保護済 | 正常動作維持 | 最大 `0.33 mA` | `R304` により衝突電流 `≤ 0.33 mA` に制限されるため `USB_COM_DET` 電位変動 `< 15 mV`、`Q501` の誤動作なし |
| **負サージ／逆流** | — | ボディダイオード保護 | — | 下流 `D103 (SMF12A)` が負側を `-1 V` 付近にクランプし、青 LED も逆阻止するため破壊経路なし |

---

### P2-04：受動部品・意図的 N.C. 妥当性 — **`PASS`**

- **受動部品 `R508`**: 0603 厚膜抵抗 `100 kΩ ±1% 100 mW 75 V -55〜+155℃`（`C25803`, Basic Part）。ゲートプルダウンとして抵抗値・公差・耐圧・温度範囲すべて妥当。MLCC は本頁に存在しない。
- **意図的 N.C. ピン**: `sheet.json` `intentional_nc: []`（0 ピン）。`architecture_contract.md` §2（`S12`: 意図的 NC = `なし`）と完全一致。全部品の全ピンが有効ネットへ接続済。
- **SCH DRC 確認（`drc.json`）**:
  - `error`: **`0` 件**
  - 浮遊ピン（`UNCONNECTED` / `FLOAT`）: **`0` 件**
  - *（注：`SHOWDANDLING` 警告 1 件の詳細は `P2-06` にて評価・記録）*

---

### P2-05：Reducer Pad（`NT*`）適合性 — **`PASS`**

- `architecture_contract.md` §2・§3 において、`S12_LED_DRV_Q501` の `NT*` 配置数は **`0` 点**（`LED_SYS_B_K` はすでに `S11_LED_SYS` 側 `NT502` の下流細線支線であり、本頁に `POWER_2A` 幹線は流入しない）。
- `bom.csv`・`netlist.json`・`placed_pins.json` すべてにおいて **`NT*` 部品は `0` 件** であり、BOM 混入なし。

---

### P2-06：BOM・ネットリスト・視覚品質 — **`WARN`**

1. **ネットリスト 3 点完全突合（`sheet.json` × `netlist.json` × `netlist_verify.json`）**:
   - `netlist_verify.json`: `"ok": true`, `"expectedNetCount": 3`, `"actualNetCount": 3`, `"errors": []`。
   - 全 3 ネット（`USB_COM_DET`: `Q501.1, R508.1` / `GND`: `Q501.2, R508.2` / `LED_SYS_B_K`: `Q501.3`）が `sheet.json` および `architecture_contract.md` §5 のクロスページ NetPort 契約（`P_USB_COM_DET`=`IN`, `P_LED_SYS_B_K`=`IN`）と **100% 一致**。
2. **BOM 完全突合（`bom.csv` × `sheet.json` × `netlist.json`）**:

| Ref | Qty | MPN | Manufacturer | LCSC | Footprint | Class | 突合 |
| :-: | :-: | :--- | :--- | :-: | :--- | :-: | :-: |
| `Q501` | 1 | `AO3400A` | `AOS` | `C20917` | `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR` | Basic | **一致** |
| `R508` | 1 | `0603WAF1003T5E` | `UNI-ROYAL(厚声)` | `C25803` | `R0603` | Basic | **一致** |

   - 総部品点数 `2` 点（`architecture_contract.md` §2 と一致）。*（補足：`bom.csv` の `Q501` `Value` 列は空欄だが `Comment`・`Manufacturer Part` に `AO3400A` が明記されており、EasyEDA Pro 標準仕様どおりで実害なし）*
3. **単独 SCH DRC 所見（`WARN` 根拠）**:
   - `drc.json` は `"strictPass": false` であり、以下の警告 1 件が出力されている：
     - `type: "warn"`, `rule: "SHOWDANDLING"`, `primitiveId: "5a577ca9182d2b81"`, `name: "$1N1"`。
   - **原因の一次検証**：`sheet.json` 全 6 ワイヤセグメントと `placed_pins.json` 座標（`P_LED_SYS_B_K (470,550) → (570,550) → Q501.3 (570,500)`、T 字分岐 `(420,480)` 3 セグメント分割、`GND` 2 本直結）を突合した結果、未接続端やスタブは一切存在せず、`netlist.json` にも `$1N1` のような未命名ネットは存在しない。これは `S12` 単独シート上で `LED_SYS_B_K` が **1 部品ピン（`Q501.3`）＋1 外部 NetPort（`P_LED_SYS_B_K`）のみ** で構成されるため（相手側 `R503`/`LED501` は `S11_LED_SYS` に存在）、EasyEDA Pro 単頁 DRC が構造上発報する `SHOWDANDLING` 警告である。
   - 電気的欠陥・浮遊ピン・エラーはいずれも `0` 件であるため `FAIL` ではないが、Phase 3 全頁統合時に必ず `SHOWDANDLING = 0` / `strictPass = true` となることを追跡するため **`WARN`** として明記する。
4. **`schematic.png` 直接目視品質検証**:
   - タイトル・サブタイトル・緑注記 2 行・タイトルブロック（`S12_LED_DRV_Q501`, `2026-12-01`）のすべてが鮮明で文字重なり `0` 件。
   - 全配線が 0°/90° 直交、T 字点 `(420, 480)` に赤ジャンクションドット明示、`Q501` N-MOSFET シンボル極性（矢印・ボディダイオード）明瞭、`R508` 縦配置（`rot=90`）・属性ブロック判読良好。
   - 注記中の数値（`~2.3mA @ 5V`、`0uA IN MODE 1/2, 33uA IN MODE 3`、`VDS_MAX=30V > 19.9V SURGE`）はすべて再計算結果と整合。
   - *（軽微 `NOTE`：回路図シンボル上にピン番号 `1/2/3` は非表示だが、離散 MOSFET 標準図記号であり `netlist.json`/`placed_pins.json` でピン番号は一意確定済）*

---

### P2-07：下流地雷の明示抽出 — **`PASS`**

原本メーカー PDF および本監査結果から、下流工程（Phase 3〜5 / PCBA / FW・Bring-Up）へ申し送るべき地雷・制約をすべて以下に抽出する。

---

## 3. 下流への申し送り事項（Phase 3〜5 / PCBA / FW・Bring-Up）

1. **【Phase 3 / `P3-01` 必須確認】`S12` 単独 `SHOWDANDLING` 警告の完全解消確認**:
   - `S11_LED_SYS`（`P_LED_SYS_B_K` `OUT`）と統合後、`S12` の `$1N1`（`LED_SYS_B_K`）に対する `SHOWDANDLING` 警告が **`0` 件** となり、統合 SCH DRC が **`strictPass = true`** となることを必ず実証すること。
2. **【Phase 3 `P3-04` / Phase 4 必須確認】`Q501` フットプリント物理ピン配置（`-BR`）確認**:
   - `C20917_AO3400A.pdf`（Rev 3）に数値ピン番号と SOT-23 機械外形図が含まれないため、Phase 3/4 のフットプリントメトリクス採取時に `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR` の実パッド座標を検査し、Top View で **Pin 1 (G) → Pin 2 (S) → Pin 3 (D) が反時計回り（Pin 3 が単独側）** であること・3D モデル向き（180° 回転設定）に不整合がないことを確認すること。
3. **【Phase 4 / Phase 5A PCB 配置・配線指針】**:
   - `Q501` は `LED501`（`S11`）近傍に配置して `LED_SYS_B_K` を短尺化する。
   - `R508`（`100 kΩ`）は `Q501.1 (G)` 直近へ配置し、`Q501.2 (S)` と最短の低インピーダンス GND リターンを形成する。
   - `Q501` ゲート直列抵抗なしの直結構成であるため、`U404`（`S05`）→ `Q501.1` 間の `USB_COM_DET` 配線は過大な引き回しを避けること（通常長では過減衰 $\zeta \approx 3.0$ で安全）。
   - `Q501` の定常発熱は `< 1 µW` であり、特別な放熱ベタやサーマルビアは不要。
4. **【PCBA / 環境信頼性・コンプライアンス注記（原本 PDF 出典）】**:
   - `AO3400A`（PDF Page 2）：コンシューマ市場向け設計品であり、生命維持装置・安全重要システム（SIL 等）への使用不可（`spec.md` §2.2 の適用対象外規定と整合）。
   - `0603WAF1003T5E`（PDF Page 5・6・9）：標準鉛フリーリフロー適合（ピーク `245–250℃`）、推奨ランド `A=0.9, B=0.65, C=0.8, D=2.1 mm`、基板厚 `1.6 mm` 適合（CORE-U v3 は `1.6 mm`）。厚膜チップ抵抗のため `H2S`/`SO2`/`Cl2` 等の腐食性ガス環境での硫化劣化に留意し、Mode 1 屋外・産業現場では密閉筐体／防塵キャップ運用（`spec.md` §2.2）を維持すること。
5. **【Bring-Up / 試験計画（`spec.md` §8.4）】**:
   - `USB-COM` 単独先挿し（`3V3 = 0 V`）時に `Q501.1` が `0 V` 維持・青 LED 無点灯・回り込みゼロであること、および Mode 2 ↔ Mode 3 遷移で `LED_SYS` が緑 ↔ シアンへ遅延なく切り替わることを初号機で実測確認すること。

---

## 4. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定**: **`PASS WITH NOTES`**
- **項目別集計**: **`FAIL: 0` / `WARN: 1` / `PASS: 6`**
  - `FAIL (0)`: なし
  - `WARN (1)`: `P2-06`（単独シート `drc.json` における `SHOWDANDLING` 警告 1 件 `$1N1` = `LED_SYS_B_K`。3M Parent 単頁分離に伴う構造的警告であり Error 0・浮遊ピン 0。Phase 3 統合で解消確認必須）
  - `PASS (6)`: `P2-01`, `P2-02`, `P2-03`, `P2-04`, `P2-05`, `P2-07`
- **ゲート通過可否**: **`CLEARED`**（`FAIL = 0` のため PBP v3.0 Gate 1 通過可。人間マネージャーが上記 `WARN` 1 件および下流申し送り事項を認知のうえ凍結可能）

> **独立監査サインオフ宣言（Explicit Sign-Off Statement）**:  
> 本監査は、設計スレッドから完全に隔離された Read-Only 独立コンテキストにおいて、原本メーカー PDF 2 点（`C20917_AO3400A.pdf`, `C25803_0603WAF1003T5E.pdf`）、実ディスク上の `sheet.json`（SHA-256: `a5d9f56e362c9c3979f78e6b01d89dba3f32f1e5e6cfae0232a4f5a2daa33a64`）、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`placed_pins.json`、および実レンダリング `schematic.png` を直接読取・再計算した一次エビデンスのみに基づいて実施した。電気的定格・過渡安全性・ピン配列・BOM/ネットリスト整合・3M Parent 規約に重大欠陥は認められない（`FAIL = 0`）。よって `S12_LED_DRV_Q501` の PBP v3.0 Gate 1 監査を **`PASS WITH NOTES`（`CLEARED`）** と宣言する。
