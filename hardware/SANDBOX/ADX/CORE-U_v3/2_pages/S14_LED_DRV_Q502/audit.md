<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 単体ページ独立 PDF 監査レポート：`S14_LED_DRV_Q502`

- **対象ページ**: `S14_LED_DRV_Q502`（`hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S14_LED_DRV_Q502/`）
- **親部品（3M Parent）**: `Q502` — Alpha & Omega Semiconductor `AO3400A`（LCSC: `C20917`, SOT-23-3, Basic Part）
- **付随 2 端子部品**: `R509` — UNI-ROYAL `0603WAF1001T5E`（LCSC: `C21190`, `1 kΩ ±1%`, 0603, Basic Part）
- **適用規約**: `hardware/pbp/pbp_rules.md` v3.0（R1, R3）・`hardware/pbp/pbp_audit_playbook.md` v3.0（§1, §2: P2-01〜P2-07）
- **監査実施日**: 2026-12-01
- **`sheet.json` SHA-256**: `9fbc152f57993158b1110b5b6ab1ffcff9633b4256d3d2a677e0412523eac7c5`
- **監査ロール**: 独立 Read-Only ハードウェア監査 AI（設計 AI 隔離コンテキスト・一次資料直接照合）

---

## 1. 参照一次エビデンス一覧

| 種別 | ファイルパス | 確認内容 |
| :--- | :--- | :--- |
| **設計 SSOT** | `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S14_LED_DRV_Q502/sheet.json` | 部品定義・結線・NetPort・注記・SHA-256 算出 |
| **EasyEDA 出力** | `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json` | 実出力ピン配列・ネット突合・単独 DRC・BOM・実座標 |
| **視覚資料** | `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S14_LED_DRV_Q502/schematic.png` | 回路図シンボルの極性・配線・文字重なり直接目視 |
| **仕様・契約** | `hardware/CORE-U/rev6/spec.md`（v0.7）, `1_architecture/architecture_contract.md` | 3 Mode 温度仕様・`LED_MCU` 電流・`SMF12A` クランプ・NetPort/`NT*` 契約 |
| **原本 PDF ①** | `hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/C20917_AO3400A.pdf` | AOS `AO3400A`（Rev 3: Dec 2011, 5 頁）視覚読取・全定格/曲線再計算 |
| **原本 PDF ②** | `hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/C21190_0603WAF1001T5E.pdf` | UNI-ROYAL 厚膜抵抗（Feb.12,2019 V.3, 9 頁）型番復号・ディレーティング確認 |

---

## 2. チェックリスト監査結果サマリ（P2-01〜P2-07）

| ID | 検証カテゴリ | 判定 | 要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | ピン配列 ＆ パッケージ照合 | **`PASS`** | `Q502` SOT-23（1=G, 2=S, 3=D）および `R509`（0603）原本 PDF・`netlist.json`・`placed_pins.json`・`schematic.png` 完全一致 |
| **P2-02** | 絶対最大定格 ＆ ディレーティング | **`PASS`** | $V_{DS}=30\text{ V} > 19.9\text{ V}$ サージ、$V_{GS}=\pm 12\text{ V} > 3.37\text{ V}$、$P_D < 3\text{ }\mu\text{W}$ / `R509` $\le 47\text{ }\mu\text{W}$、`-40〜+85℃` 十分な熱余裕 |
| **P2-03** | 多モード ＆ 過渡・逆流解析 | **`PASS`** | `R509 1kΩ` で `PB4` 突入 `≤ 3.30 mA`（標準）へ制限、`1–2 kHz` 8-bit PWM 成立・逆流ゼロ（`NOTE` 2 件あり） |
| **P2-04** | 受動部品・意図的 N.C. 妥当性 | **`PASS`** | `R509` 1kΩ ±1% 妥当、意図的 N.C. `0` 件、単独 DRC Error `0`・浮遊ピン `0`（単独頁 `SHOWDANDLING` `warn` 3 件のみ） |
| **P2-05** | Reducer Pad (`NT*`) 適合性 | **`PASS`** | `POWER_2A` 幹線非接続頁のため契約通り `NT* = 0` 件、`bom.csv` 混入 `0` 件 |
| **P2-06** | BOM・ネットリスト・視覚品質 | **`WARN`** | Netlist/BOM は 100% 一致。`schematic.png` で `Q502_GATE` ラベルの `T` 文字と縦配線（`x=500`）に軽微な重なりあり（判読可能） |
| **P2-07** | 下流地雷の明示抽出 | **`PASS`** | Phase 3（`R303` PD 閉合・`SHOWDANDLING=0`）、PCB（ゲート直近配置・0603 マーキング `01B`・CPL 向き）、FW（`1 kHz` 推奨）を抽出 |

---

## 3. 詳細監査記録（P2-01〜P2-07）

### P2-01：ピン配列 ＆ パッケージ照合 — `PASS`

1. **`Q502`（`AO3400A` / `C20917`）ピン配列照合**
   - **原本 PDF（`C20917_AO3400A.pdf` Page 1, SOT23 Top View / Bottom View）直接視覚確認**:
     - Top View（パッケージ左下に Pin 1 マーカ点）：左下 = **`G`（Pin 1）**、右下 = **`S`（Pin 2）**、上中央 = **`D`（Pin 3）**。Bottom View とも整合。
   - **EasyEDA 実出力（`netlist.json` `gge1` / `placed_pins.json`）照合**:

| Pin | PDF 機能 | `netlist.json` (`name` / `number`) | 接続ネット | `placed_pins.json` 座標 | 照合 |
| :-: | :-: | :-: | :--- | :-: | :-: |
| **1** | **G** (Gate) | `G` / `1` | `Q502_GATE` | `(540, 480)` | **OK** |
| **2** | **S** (Source) | `S` / `2` | `GND` | `(570, 460)` | **OK** |
| **3** | **D** (Drain) | `D` / `3` | `LED_MCU_K` | `(570, 500)` | **OK** |

   - `schematic.png` 上の MOSFET シンボルも N チャネル・エンハンスメント型（チャネル矢印内向き、ボディダイオードは S → D 方向）で `1=G / 2=S / 3=D` と完全一致。
   - 3M Parent 要件：`max(sch_pin_count=3, pcb_pad_count=3) = 3 >= 3`（親 1 インスタンス＋2 端子部品 1 点のみ、R4.2 適合）。
   - フットプリント：`SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`（標準 JEDEC SOT-23-3）。*注：AOS 5 頁版データシート本文にはパッケージ外形寸法表が未収録のため、PCB 側フットプリント・CPL 向き確認を P2-07 に申し送り。*

2. **`R509`（`0603WAF1001T5E` / `C21190`）型番復号 ＆ ピン照合**
   - **原本 PDF（`C21190_0603WAF1001T5E.pdf` §2–§3, Page 2）復号**:
     - `0603`（`1.60±0.10 × 0.80±0.10 × 0.45±0.10 mm`, Page 4） / `WA`（`1/10 W = 100 mW`） / `F`（`±1%`） / `1001`（`100 × 10^1 = 1 kΩ`） / `T5E`（Tape & Reel, 5000 pcs, Lead-Free）。
   - `netlist.json`（`gge2`）：Pin 1 = `MCU_LED_PWM`（`(380, 500)`）、Pin 2 = `Q502_GATE`（`(380, 460)`）、フットプリント `R0603`、無極性。完全一致。

---

### P2-02：絶対最大定格 ＆ ディレーティング — `PASS`

原本メーカー PDF の規定値に基づき全項目を独立再計算した結果を以下に示す。

#### 1. `Q502`（`AO3400A`, PDF Page 1–3）

| パラメータ | PDF 絶対最大 / 規定値 | 本回路ワーストケース動作値 | 使用率 / 余裕 | 判定 |
| :--- | :--- | :--- | :--- | :-: |
| **$V_{DS}$**（定常） | `30 V`（$BV_{DSS} \ge 30\text{ V}$） | $\le 5.50\text{ V}$（`VBUS_PROT` 上限、LED $V_F$ 無視） | `18.3%`（**`+24.5 V`**） | **PASS** |
| **$V_{DS}$**（サージ） | `30 V` | $\le 19.9\text{ V}$（`D103 SMF12A` クランプ最大、LED $V_F$ 無視） | `66.3%`（**`+10.1 V`**） | **PASS** |
| **$V_{GS}$** | `±12 V` | `3.366 V`（`3V3 +2%` 上限） | `28.1%`（**`+8.63 V`**） | **PASS** |
| **$V_{GS(th)}$ / 駆動余裕** | `0.65` min / `1.05` typ / **`1.45 V` max** | `3.234 V`（`3V3 -2%` 下限、`I_GSS` 降下 `< 0.1 mV`） | $V_{GS(th),\max}$ 比 **`+1.78 V`**（$2.5\text{ V}$ 保証点超過） | **PASS** |
| **$I_D$**（定常） | `5.7 A` @ 25℃ / `4.7 A` @ 70℃ | `4.27 mA` typ（5.0V） / **`5.73 mA`** 最悪（5.5V, $V_F=1.6\text{ V}$, R -1%） | `< 0.13%`（**`> 800×`** 余裕） | **PASS** |
| **$I_D$**（サージ ON 時） | `30 A`（$I_{DM}$ パルス） | `< 28.9 mA`（`19.9 V / (1k || 2.2k)`、$V_F$ 無視） | `< 0.10%` | **PASS** |
| **$P_D$**（電力損失） | `1.4 W` @ 25℃ / `0.9 W` @ 70℃<br>（保守的 $R_{\theta JA}=250^\circ\text{C/W}$ でも 85℃ で `260 mW` 可） | 導通損：$I_D^2 R_{DS(on)} = (5.73\text{ mA})^2 \times 75\text{ m}\Omega = 2.46\text{ }\mu\text{W}$<br>スイッチ損（2 kHz）：$\approx 0.13\text{ }\mu\text{W}$<br>**合計 `< 3 µW`**（$\Delta T < 0.001^\circ\text{C}$） | `< 0.002%` | **PASS** |
| **温度範囲 ($T_J, T_{STG}$)** | **`-55℃ 〜 +150℃`** | Mode 1 理論仕様 **`-40℃ 〜 +85℃`** | 高温 **`+65℃`** / 低温 **`-15℃`** | **PASS** |

*補足：$R_{DS(on)}$ は PDF Page 2 にて `VGS=2.5 V, ID=3 A, 25℃` で `< 48 mΩ` max（typ `24 mΩ`）。Page 3 Figure 4 より `125℃` 時の正規化係数 $\approx 1.55$ を乗じても `~75 mΩ` 以下であり、`5.73 mA` 通電時の $V_{DS(on)}$ は `0.43 mV` 未満で LED 輝度への影響は皆無。*

#### 2. `R509`（`0603WAF1001T5E`, PDF Page 4–6）

| パラメータ | PDF 規定値 | 本回路ワーストケース動作値 | 使用率 / 余裕 | 判定 |
| :--- | :--- | :--- | :--- | :-: |
| **定格電力 ($+85^\circ\text{C}$)** | `100 mW` @ $\le 70^\circ\text{C}$<br>PDF §9 Fig.1 線形低減：$100 \times \frac{155-85}{155-70} = \mathbf{82.35\text{ mW}}$ | 動的平均損失（2 kHz, $Q_g=7\text{ nC}$ 最大仮定）：<br>$Q_g \cdot V_{DD} \cdot f = 7\text{ nC} \times 3.366\text{ V} \times 2\text{ kHz} = \mathbf{47.1\text{ }\mu\text{W}}$<br>（$C_{\text{iss}} V^2 f$ 換算：`17.0 µW`、瞬時ピーク `11.4 mW`） | 平均 **`0.057%`**（`> 1700×`）<br>瞬時ピークでも `13.9%` | **PASS** |
| **定格電圧 / RCWV** | Max Working **`75 V`** / Overload `150 V`<br>$RCWV = \sqrt{0.1 \times 1000} = \mathbf{10.0\text{ V}}$ | 過渡ピーク `3.366 V`、定常 DC `≈ 0 V` | RCWV 比 `33.7%`（`+6.63 V`） | **PASS** |
| **動作温度範囲** | **`-55℃ 〜 +155℃`** | Mode 1 **`-40℃ 〜 +85℃`** | 高温 **`+70℃`** / 低温 **`-15℃`** | **PASS** |
| **精度 / TCR** | `±1%`, `±100 ppm/℃`（0603, $>10\text{ }\Omega$, Page 6） | `-40〜+85℃` 最悪変動 `±1.65%`（`983.5〜1016.5 Ω`） | 回路要件に完全適合 | **PASS** |

---

### P2-03：多モード ＆ 過渡・逆流解析 — `PASS`（`NOTE` 2 件）

1. **`R509 (1 kΩ)` による `PB4` ゲート充電スパイク電流制限の再計算**
   - `AO3400A` 内部ゲート抵抗 $R_{g,\text{int}} = 1.5\text{ }\Omega$ min / `3 Ω` typ / `4.5 Ω` max（PDF Page 2）。`ATtiny1616` `PB4` 出力抵抗 $R_{\text{out}} \approx 35\text{ }\Omega$。
   - **標準条件（`3.30 V`, `R509 = 1000 Ω`）**：
     - $R_{\text{out}}$ 無視時上限：$3.30\text{ V} / 1000\text{ }\Omega = \mathbf{3.30\text{ mA}}$。
     - $R_{\text{out}} + R_{g,\text{int}}$ 考慮時：$3.30\text{ V} / (1000 + 35 + 3)\text{ }\Omega = \mathbf{3.18\text{ mA}}$。
   - **最悪上限条件（`3.366 V` [+2%], `R509 = 983.5 Ω` [-1.65%], $R_{g,\text{int}}=1.5\text{ }\Omega$）**：
     - $R_{\text{out}} = 35\text{ }\Omega$ 考慮時：$3.366 / 1020 = \mathbf{3.30\text{ mA}}$（$R_{\text{out}} = 0$ 理論極限でも `3.42 mA`）。
   - 評価：直結時（数 10 mA 級の突入スパイク）と比較して `3V3` レール・GND バウンスを 1 桁以上抑制でき、`ADC0`（`PA5`/`PA7`）の低ノイズ動作に有効。

2. **`1–2 kHz` 8-bit PWM 応答速度 ＆ 単調性の再計算（`Ciss` 電圧依存性を含む）**
   - **原本 PDF（Page 2 表 ＆ Page 4 Figure 8）の容量実値**：
     - 表（$V_{DS}=15\text{ V}$）：$C_{\text{iss}} = 630\text{ pF}$、$C_{\text{oss}} = 75\text{ pF}$、$C_{\text{rss}} = 50\text{ pF}$。
     - **Figure 8（低 $V_{DS}$ 領域の重要実値）**：$V_{DS}=5\text{ V}$ で $C_{\text{iss}} \approx 680\text{ pF}, C_{\text{rss}} \approx 80\text{ pF}$；ON 状態（$V_{DS} \approx 0\text{ V}$）では **$C_{\text{iss}} \approx 850\text{–}900\text{ pF}$、$C_{\text{rss}} \approx 200\text{–}350\text{ pF}$** まで増加する。
   - **実効スイッチング時間（$R_{\text{tot}} \approx 1.04\text{ k}\Omega$、$I_D = 4.3\text{ mA}$、$Q_{gd,\text{eff}} \approx 0.7\text{ nC}$ @ $V_{DS}=3.5\text{ V}$）**：
     - **ターンオン**：$\tau_{\text{on}} \approx 1.04\text{ k}\Omega \times 700\text{ pF} = 0.73\text{ }\mu\text{s}$。
       - 遅延 $t_{d(\text{on})} = \tau_{\text{on}} \ln\frac{3.3}{3.3 - V_{GS(th)}} = 0.28\text{ }\mu\text{s}$ typ（`0.42 µs` @ $V_{GS(th),\max}=1.45\text{ V}$）。
       - ミラー区間 $t_{\text{miller,on}} \approx 0.7\text{ nC} / 1.78\text{ mA} \approx 0.39\text{ }\mu\text{s}$。
       - LED 点灯遷移合計 $t_{\text{on}} \approx \mathbf{0.7\text{–}1.4\text{ }\mu\text{s}}$（ゲート 90% 充電まで `~2.1 µs`）。
     - **ターンオフ**：ON 時 $C_{\text{iss}} \approx 900\text{ pF}$ のため $\tau_{\text{off}} \approx 0.94\text{ }\mu\text{s}$。
       - 遅延 $t_{d(\text{off})} = \tau_{\text{off}} \ln\frac{3.3}{V_{GS(th)}} = 1.08\text{ }\mu\text{s}$ typ（**`1.53 µs`** @ $V_{GS(th),\min}=0.65\text{ V}$）。
       - ミラー区間 $t_{\text{miller,off}} \approx 0.69\text{ }\mu\text{s}$ typ（**`1.12 µs`** @ $V_{GS(th),\min}=0.65\text{ V}$）。
       - 消灯遷移合計 $t_{\text{off}} \approx \mathbf{1.8\text{ }\mu\text{s}}$ typ（**`2.65 µs`** 最悪値）。
   - **8-bit PWM 単調性判定**：
     - **`1 kHz`（$T = 1000\text{ }\mu\text{s}$, 1 LSB = `3.92 µs`）**：$t_{\text{on}} (\le 1.4\text{ }\mu\text{s}) \ll 3.92\text{ }\mu\text{s}$ かつ $t_{\text{off}} (\le 2.65\text{ }\mu\text{s}) < 3.92\text{ }\mu\text{s}$。**全 256 ステップ（`0..255`）で完全単調。**
     - **`2 kHz`（$T = 500\text{ }\mu\text{s}$, 1 LSB = `1.96 µs`）**：視覚上クリティカルな低輝度側（`0 → 1 → 2`）は $t_{\text{on}} < 1.4\text{ }\mu\text{s} < 1.96\text{ }\mu\text{s}$ で完全単調。**[`NOTE-1`]** 最上端 `254/255`（OFF 幅 `1.96 µs`）のみ、$V_{GS(th),\min}=0.65\text{ V}$ ワースト個体の $t_{\text{off}} \approx 2.65\text{ }\mu\text{s}$ により完全消灯前に次パルスが到来し、微小なパルス伸張が生じる（輝度差 `< 0.4%` で実害なし）。完全線形性を得るなら FW 側は **`1 kHz` 設定を推奨**。

3. **リセット Hi-Z・多モード・逆流・ゴースト点灯解析**
   - **MCU リセット / 未書込 / 深睡眠（`PB4 = Hi-Z`）**：
     - **[`NOTE-2`]** 本頁（`S14`）内にはゲートプルダウン抵抗が存在せず、`S09` 側の `R303 (100 kΩ)`（`MCU_LED_PWM` 上）に依存する構造。`R509 (1 kΩ)` 越しに `Q502_GATE` は合計 `101 kΩ` で GND 固定される。
     - 最悪リーク合計（$I_{GSS,\max}=100\text{ nA}$ + `PB4` 高温リーク `1.0 µA` 仮定）でも $V_{GS,\text{leak}} = 1.1\text{ }\mu\text{A} \times 101\text{ k}\Omega = \mathbf{0.111\text{ V}} \ll V_{GS(th),\min} (0.65\text{ V})$（余裕 `+0.539 V`）。
     - 電源投入時の $C_{rss}/C_{iss}$ 容量結合（$\Delta V_{DS}=3.5\text{ V}$ ステップ）でも $\Delta V_{GS} \approx 3.5 \times 80/680 = 0.41\text{ V} < 0.65\text{ V}$ で誤点弧しない。
     - 正常 ON 時は `R303` が `R509` より上流（MCU 側）にあるため分圧損ゼロ（$V_{GS} \approx 3.3\text{ V}$ フル印加）。
   - **ゴースト点灯**：$I_{DSS} \le 1\text{ }\mu\text{A}$ @ 25℃ / $\le 5\text{ }\mu\text{A}$ @ 55℃（$V_{DS}=30\text{ V}$ 条件）。実動作 $V_{DS} \le 5.5\text{ V}$ ではさらに低く、ゴースト点灯の懸念なし。
   - **Mode 1 / 2 / 3 ＆ 片側給電（`USB-COM` 単独先挿し）**：`S14` には `USB_COM_VBUS` / `USB_POW_VBUS` の接続がなく、`VBUS_PROT` 側と `3V3` 側は `Q502` ゲート酸化膜で直流絶縁されるため、逆流・スニークパスはゼロ。

---

### P2-04：受動部品・意図的 N.C. 妥当性 — `PASS`

- **受動部品**：`R509`（`0603WAF1001T5E`, `1 kΩ ±1%`, `100 mW`, `75 V`, `-55〜+155℃`）。MLCC 未使用のため DC バイアス・実厚課題なし。
- **意図的 N.C.**：`sheet.json` `intentional_nc = []`。`Q502` 全 3 ピン・`R509` 全 2 ピンがすべて有効結線されており妥当。
- **単独 SCH DRC（`drc.json`）確認**：
  - `strictPass: false` だが、内訳は **Error `0` 件・浮遊ピン `0` 件**、`warn`（`SHOWDANDLING`）のみ **3 件**（`$1N1`, `$1N2`, `$1N4`）。
  - 本頁の 4 ネット中、2 ピン以上接続されるのは `Q502_GATE` のみであり、残り 3 ネット（`GND`: `Q502.2`、`LED_MCU_K`: `Q502.3`、`MCU_LED_PWM`: `R509.1`）は単独シート上では部品ピン 1 点＋ポート／フラグ構成のため EasyEDA 仕様上 `SHOWDANDLING` 警告 3 件が発生する。実座標・配線パス全 4 本に未接続端や浮遊ピンはなく正常（Phase 3 全頁統合時に `SHOWDANDLING = 0` / `strictPass = true` へ解消されることを P2-07 で確認必須）。

---

### P2-05：Reducer Pad (`NT*`) 適合性 — `PASS`

- `architecture_contract.md` §2・§3 に従い、`S14_LED_DRV_Q502` には `POWER_2A` 幹線（`USB_POW_VBUS` / `VBUS_EFUSE` / `VBUS_PROT`）が一切引き込まれない（`LED_MCU` 電源分岐は上流 `S13` の `NT503` で分離済）。
- `sheet.json`, `netlist.json`, `placed_pins.json`, `bom.csv` すべてにおいて `NT*` 配置数 **`0` 件**・BOM 混入 **`0` 件** を確認。契約適合。

---

### P2-06：BOM・ネットリスト・視覚品質 — `WARN`（軽微所見 1 件）

1. **ネットリスト突合（`netlist_verify.json` × `netlist.json` × `sheet.json`）— `PASS`**
   - `netlist_verify.json`: `"ok": true`, `expectedNetCount = 4`, `actualNetCount = 4`, `errors = []`。
   - 全 4 ネット（`LED_MCU_K`, `MCU_LED_PWM`, `Q502_GATE`, `GND`）の全ピン割当が完全一致。
   - NetPort 契約照合（`architecture_contract.md` §5）：`P_LED_MCU_K`（`IN`, `S13 OUT → S14 IN`）、`P_MCU_LED_PWM`（`IN`, `S09 OUT → S14 IN`）とも完全一致。

2. **BOM 突合（`bom.csv` × `sheet.json` × `netlist.json`）— `PASS`**

| Ref | Qty | MPN | LCSC | Package | Class | 一致確認 |
| :-: | :-: | :--- | :-: | :--- | :-: | :-: |
| `Q502` | 1 | `AO3400A` | `C20917` | `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR` | Basic | **OK** |
| `R509` | 1 | `0603WAF1001T5E` | `C21190` | `R0603` | Basic | **OK** |

   - 合計 2 品番・2 点、`architecture_contract.md` §2 と完全一致。*（参考：`netlist.json` 内 LCSC カタログ属性に `Gate Charge(Qg): 7nC@10V` と記載があるが、原本 PDF Page 2 の実条件は `VGS=4.5V` である。BOM・製造・回路動作への影響なし。）*

3. **`schematic.png` 直接目視検証 — `WARN`（軽微所見 1 件）**
   - ヘッダ、タイトルブロック（`S14_LED_DRV_Q502`, `2026-12-01`）、緑注記 2 行、NetPort 向き、`R509`・`Q502` の属性テキスト、`GND` フラグはいずれも明瞭で誤読・極性欠落なし。
   - **`[WARN-01]` 軽微な文字と配線の重なり**：`R509.2 → Q502.1` 間のネットラベル **`Q502_GATE`** の **`T` 文字** が、`[500, 440] → [500, 480]` の縦方向グリーン配線と交差重畳している。判読は十分可能であり電気的・製造的欠陥ではないため `FAIL` とはしないが、視覚品質上の軽微所見（`WARN`）として記録する。

---

### P2-07：下流地雷の明示抽出 — `PASS`

原本メーカー PDF および本監査で抽出した下流工程（Phase 3 / Phase 4–5 PCB・PCBA / FW）への要注意事項を次節に集約する。

---

## 4. 下流への申し送り事項

### Phase 3（`3_nets/` 統合・横断監査）
1. **`S09` 側 `R303 (100 kΩ)` プルダウンのクロスページ閉合確認**：`S14` には `Q502_GATE` のプルダウン抵抗がないため、統合ネットリスト上で `MCU_LED_PWM` に `S09` の `R303 (100 kΩ)` が確実にぶら下がり、MCU リセット時のゲート浮遊がゼロであることを確認すること。
2. **単独 DRC `SHOWDANDLING` 3 件の完全解消確認**：統合後の `sch_drc_report.json` にて `GND`, `LED_MCU_K`, `MCU_LED_PWM` の `SHOWDANDLING` が `0` 件（`strictPass = true`）になることを確認すること。

### Phase 4 / Phase 5（PCB レイアウト・PCBA 製造）
3. **`R509` の `Q502` ゲート直近配置 ＆ アナログ配線離隔**：`R509` は `Q502.1 (G)` の直近へ配置し、`Q502_GATE` を最短化すること。`MCU_LED_PWM`（1–2 kHz PWM 信号）は `PA5 (VBUS_VSENSE)` / `PA7 (VBUS_ISENSE)` / `R201` ケルビン対から離隔し容量結合ノイズを防ぐこと。
4. **`Q502` SOT-23-3 外形・CPL 回転向き最終確認**：`C20917_AO3400A.pdf`（5 頁版）に外形寸法図が未収録のため、Phase 5B 監査で `SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR`（1=G 左下, 2=S 右下, 3=D 上中央）と JLCPCB CPL 回転角の整合を最終照合すること。
5. **`R509`（`0603WAF1001T5E`）実装・検査注記（PDF §4, §11, §13.4）**：
   - 0603 ±1% E-96 品のボディマーキングは `102` ではなく 3 桁コード **`01B`**（Page 3）。外観検査時に誤実装と誤認しないこと。
   - 推奨リフロー（ピーク `245–250℃`、`230℃` 以上 `20±10 s`）および対象基板厚 `1.6 mm`（Page 6, 9）は `CORE-U_v3`（`FR4-TG155 1.6 mm` / JLCPCB 鉛フリー標準）に適合。
6. **AO3400A 適用境界（PDF Page 2 末尾）**：コンシューマ市場向け認証品（生命維持・安全計装用途不可）であり、`spec.md` §2.2 の適用対象外定義と整合。安全計装（SIL）等への転用禁止を維持すること。
7. **軽微美観改善（任意）**：将来 Class-A リワーク機会があれば、`schematic.png` 上の `Q502_GATE` ラベルを左へ数グリッドずらし、`x=500` 縦配線との文字重なり（`WARN-01`）を解消すると望ましい。

### ファームウェア（FW）
8. **`LED_MCU` PWM 周波数は `1 kHz` 付近を推奨**：`2 kHz` でも低輝度側は完全単調だが、最上端 `254/255` での微小ターンオフ遅延伸張を避け 8-bit `0..255` 全域で完全線形を得るには `TCA0 WO1*`（`PORTMUX.CTRLC.TCA01 = 1`）を **`1 kHz` 付近**で運用することを推奨する。

---

## 5. 総合判定 ＆ 独立監査サインオフ

- **総合判定**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL: 0` / `WARN: 1` / `PASS: 6`**
  - `FAIL`（0 件）：なし
  - `WARN`（1 件）：`P2-06`（`WARN-01`: `schematic.png` 上の `Q502_GATE` ラベル `T` 文字と縦配線 `x=500` の軽微な重なり。判読・電気・製造に影響なし）
  - `PASS`（6 件）：`P2-01`, `P2-02`, `P2-03`, `P2-04`, `P2-05`, `P2-07`
- **ゲート通過可否**: **`CLEARED`**（`FAIL = 0`。人間マネージャーが `WARN-01` および下流申し送り事項を認知のうえ、Phase 2 凍結可）

### 独立監査サインオフ宣言
本独立 Read-Only ハードウェア監査 AI は、設計 AI の主張・要約に一切依拠せず、実ディスク上の `sheet.json`（SHA-256: `9fbc152f57993158b1110b5b6ab1ffcff9633b4256d3d2a677e0412523eac7c5`）・EasyEDA 実出力ファイル一式・`schematic.png` および原本メーカー PDF 2 点（`C20917_AO3400A.pdf`, `C21190_0603WAF1001T5E.pdf`）を直接読取・再計算した結果、`S14_LED_DRV_Q502` に重大欠陥（`FAIL`）が `0` 件であることを確認した。以上をもって Phase 2 Gate 1 監査判定を **`PASS WITH NOTES`（`CLEARED`）** とサインオフする。
