<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 3 全頁横断独立監査 ＆ BOM 3 点ロック監査レポート（`3_nets/cross_page_audit.md`）

- **監査対象プロジェクト**: `ADX CORE-U v3`（統合プロジェクト: `Sandbox_ADX_CORE_U_v3_INTEGRATED` / UUID `f095edfff0154b74bc472f7efcd987a6a8eba8256b6bc83b481318487fc17b52`）
- **監査ゲート**: **PBP v3.0 Gate 2（Phase 3 全頁横断監査 ＆ BOM 3 点ロック）**
- **監査基準**: `hardware/pbp/pbp_rules.md` (v3.0) / `hardware/pbp/pbp_audit_playbook.md` (v3.0 §1, §3 `P3-01`〜`P3-06`) / `hardware/CORE-U/rev6/spec.md` (v0.7) / `docs/spec/ADX_PINOUT.md` (`ADX-BUS-SPEC-v5.0`)
- **監査実施日**: 2026-12-01
- **監査主体**: 設計スレッドから隔離された独立 Read-Only ハードウェア監査 AI（実ディスク一次ファイル・生 JSON/CSV・`parts.sqlite`・`adx_reducer_pad.elibz`・原本メーカー PDF のみ直接検証・再計算）

---

## 1. 総合判定サマリー（Executive Verdict）

| 項目 | 結果 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **監査項目別カウント** | **`FAIL: 0` / `WARN: 3` / `PASS: 6`**（`P3-01`〜`P3-06` 全 6 項目中 `FAIL = 0`） |
| **ゲート通過可否（Gate Status）** | **`CLEARED`**（人間マネージャーが下記 `WARN` 3 件を認知のうえ `3_nets/approval.md` を作成し凍結可） |

### 全 6 項目監査マトリクス（`P3-01` 〜 `P3-06`）

| 監査 ID | 検証カテゴリ | 判定 | 主要一次エビデンス（独立再検証結果） |
| :-: | :--- | :-: | :--- |
| **`P3-01`** | **統合 SCH DRC ＆ ネットリスト完全性** | **`PASS`** | `strictPass = true`（Error/Warn/Float/`SHOWDANDLING` 全 `0`）。全 14 `sheet.json` × `sch_netlist_easyeda.json` × `net_inventory.json` で **70 フットプリント（実 60 + `NT*` 10）・58 ネット・241 ピン（接続 233 + 意図的 NC 8）が 100% 完全一致** |
| **`P3-02`** | **電源ドメイン横断 ＆ 過渡・総和 ＆ バス規格** | **`PASS`** | `3V3` 累計容量 `6.10 µF`（実効最悪 `4.39 µF` ∈ `1.5〜47 µF`）、`U101` `DVDT` `0.909 V/ms`（突入 `8.55 mA` typ）、`U102` 熱限界 `85.7 mA`・`4.5V` ドロップアウト `~123 mA` に対し負荷 `< 10–20 mA`、全 3 モード・`USB-COM` 先挿しスニークパス `0`、`CN301` 20/20 ピン `ADX-BUS-SPEC-v5.0` 100% 一致・`PA0 (UPDI)` IDC 非露出実証 |
| **`P3-03`** | **真の `One Net, One Rule` ＆ ルール注入** | **`PASS`** *(WARN×2)* | 58/58 ネット 9 NetClass 注入・読戻し 100% 一致、`POWER_2A min=1.20 mm`、`POWER_LOGIC min=0.40 mm`（全 18 パッド実測 `>= 0.400 mm` 実証）、全ビア穴径 `>= 0.30 mm`、13×13 Pad(`0.15`)/Track(`0.18–0.35`) 分離、`CLR_030MM` 個別バインド、`liveFootprintPadDrcErrorCount == 0`。*(`WARN-01`: `J101.A9/B9` 出口窓 `1.1495 mm`、`WARN-02`: `readbackNetRules` 差動ペア `"default"` 表記)* |
| **`P3-04`** | **パッケージ物理 ＆ サーマル・PCBA 制約** | **`PASS`** | `U101` HotRod VBUS バー（`0.30×2.40 mm`, 間隔 `0.198 mm`）・`U301` QFN-20 EP（`1.651 mm`, `|x|,|y|<=0.42 mm` 余白 `0.1055 mm`）・`U402` SSOP-10 EP（`3.20×2.30 mm`）・`CN301` PBT `+220℃/10s`（図面 PDF 直接視認）・`LED501/502` Pin 3 面取り＆超音波禁止・`NT*` 10 点 `-3937.008 mil` マスク/ペースト完全抑止すべて登録・整合確認 |
| **`P3-05`** | **3-Way/4-Way BOM 完全突合 ＆ 原価再計算** | **`PASS`** *(WARN×1)* | `sch_bom_easyeda.csv` × 全 14 `sheet.json` × `parts.sqlite` × `final_bom.csv` の 4 点突合で **60 実部品 / 30 品番 100% 一致（ズレ 0 件）・`NT*` BOM 混入 0 件**。5 枚 `$15.4765`・10 枚 `$10.3696` 完全一致。*(`WARN-03`: 120 枚ティア計算で `bom_lock.md` は 120 フラット `$4.9771` 計上、実総数 `120×Qty` 厳密再計算は `$4.8647` で保守的側差額 `-$0.1124`/枚)* |
| **`P3-06`** | **R9 SHA-256 鮮度チェーン完全性** | **`PASS`** | 実ディスク 14 頁 `2_pages/S*/sheet.json` の SHA-256 を独立再計算し、`project_ref.json` / `net_inventory.json` / `net_rules.json` / `pcb_rules_applied.json` 全 4 ファイルと **14/14 頁 100% 一致（`[FRESH]`）** |

---

## 2. 項目別詳細検証エビデンス

### 2.1 `P3-01`：統合 SCH DRC ＆ ネットリスト完全性 — **`PASS`**

1. **統合 SCH DRC（`3_nets/integrated/sch_drc_report.json`）**:
   - `strictPass`: **`true`**
   - `verbose`: **`[]`**（Error `0` / Warning `0` / Float `0` / `SHOWDANDLING` `0`）
2. **独立ネットリスト再構築突合（`sch_netlist_easyeda.json` × 全 14 `2_pages/S*/sheet.json` × `net_inventory.json`）**:
   - `sch_netlist_easyeda.json` の全 `components` ＆ `pinInfoMap` を自前パースし、全 14 頁の `sheet.json` から独立再構築したネットリストと全数照合した：
     - 総フットプリント数: **70 点**（実部品 **60 点** ＋ `NT*` Reducer Pad **10 点**）— 差分 `0`
     - 総ネット数: **58 ネット**（グローバル電源フラグ `3` 本 ＋ クロスページ NetPort `26` 本 ＋ 頁内ローカル `29` 本）— 差分 `0`
     - 総ピン数: **241 ピン**（接続済 **233 ピン** ＋ 未接続 **8 ピン**）— 全 58 ネットのピン帰属差分 `0`
     - 単一ピンネット（`< 2 pins`）: **0 件**、未閉合クロスページ NetPort（`< 2 pages`）: **0 件**
     - `net_inventory.json` との完全一致: **`True`**（全 58 ネット・全 233 接続ピン 100% 一致）
   - **意図的 N.C. 全 8 ピン照合**（EasyEDA 未接続ピン集合 == 全 14 頁 `intentional_nc` 集合：`True`）:
     - `U101.10` (`ITIMER`: 最速過電流応答のため Open), `J401.A8/B8` (`SBU1/2`), `U404.1` (内部 N.C.), `U102.3` (`EN`: 7V 耐圧制約・内部 300nA PU のため必須 Open), `U102.4` (内部 N.C.), `LED502.2/3` (`B+/B-`: アンバー構成のため青ダイ未使用)
   - **全 10 点 `NT*` Reducer Pad 接続・属性検証（EasyEDA 生ネットリスト直読）**:

| Ref | 配置頁 | デバイス / フットプリント | `Add into BOM` | `Convert to PCB` | Pin 1 (`W` 幹線) | Pin 2 (`T` 支線) |
| :-: | :-: | :--- | :-: | :-: | :--- | :--- |
| `NT101` | `S01` | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `no` | `yes` | `USB_POW_VBUS` | `USB_POW_VBUS_DIV` |
| `NT102` | `S07` | `ADX_RED_150_040` / `ADX_FP_RED_150_040` | `no` | `yes` | `VBUS_PROT` | `VBUS_PROT_LDO` |
| `NT201` | `S08` | `ADX_RED_150_020` / `ADX_FP_RED_150_020` | `no` | `yes` | `VBUS_EFUSE` | `VBUS_EFUSE_SNS` |
| `NT202` | `S08` | `ADX_RED_150_020` / `ADX_FP_RED_150_020` | `no` | `yes` | `VBUS_PROT` | `VBUS_PROT_SNS` |
| `NT203` | `S08` | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `no` | `yes` | `VBUS_PROT` | `VBUS_PROT_DIV` |
| `NT204` | `S08` | `ADX_RED_040_020` / `ADX_FP_RED_040_020` | `no` | `yes` | `3V3` | `3V3_SENSE_V` |
| `NT301` | `S09` | `ADX_RED_040_020` / `ADX_FP_RED_040_020` | `no` | `yes` | `3V3` | `3V3_MCU_VDD` |
| `NT501` | `S11` | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `no` | `yes` | `USB_POW_VBUS` | `USB_POW_VBUS_LED` |
| `NT502` | `S11` | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `no` | `yes` | `VBUS_PROT` | `VBUS_PROT_LED_SYS` |
| `NT503` | `S13` | `ADX_RED_150_025` / `ADX_FP_RED_150_025` | `no` | `yes` | `VBUS_PROT` | `VBUS_PROT_LED_MCU` |

---

### 2.2 `P3-02`：電源ドメイン横断 ＆ 過渡・容量総和 ＆ バス規格 — **`PASS`**

#### (A) `3V3` 下流累計容量 ＆ `TPS70933DBVR` 安定性（原本 PDF `C89347_TPS70933DBVR.pdf` p.15）
- 所属コンデンサ実測（生ネットリストより抽出）：`C105` (`4.7 µF`, 1206 X7R 50V) + `C302` (`1.0 µF`, 0805 X7R 50V) + `C201, C301, C404, C407` (`0.1 µF × 4`, 0603 X7R 50V) = **`6.10 µF`（公称）**。
- 全品 50V X7R（3.3V 印加＝定格の 6.6%）のため DC バイアス低下は微小。最悪許容差・温度・バイアス合算（`0.72×` 保守係数）で **`4.39 µF`**、最大（`1.10×`）で **`6.71 µF`**。
- TI 原本 PDF（`SBVS186G` p.15）安定条件 **`1.5 µF ≤ C_eff ≤ 47 µF`・ESR `0〜0.2 Ω`** に対し、下限側 `2.9×`・上限側 `7.0×` の余裕で **PASS**。

#### (B) `VBUS_EFUSE` / `VBUS_PROT` 下流容量・`U101` `DVDT` 突入電流 ＆ 保護協調（原本 PDF `C3662799_TPS259470ARPWR.pdf` p.8, 10, 29）
- **下流 VBUS 累計容量**: `C103` (`4.7 µF`, `VBUS_EFUSE`) + `C104` (`4.7 µF`, `VBUS_PROT_LDO`) = **`9.40 µF`**（`3V3` 側 `6.10 µF` を加えても基板内計 `15.50 µF`）。なお上流 `USB_POW_VBUS` 側は `C101 (0.1 µF) + C102 (4.7 µF) = 4.80 µF < 10 µF`（USB 規格適合）。
- **`DVDT` スルーレート ＆ 突入電流**: TI PDF p.29 方程式 (4) $C_{dVdt}(\text{pF}) = 2000 / \text{SR}(\text{V/ms})$ に `C106 = 2.2 nF (2200 pF)` を代入：
  - $\text{SR}_{\text{typ}} = 2000 / 2200 = \mathbf{0.909\,\text{V/ms}}$（`0→5.0 V` 立上り時間 `t_R ≈ 5.50 ms`、`C_dVdt ≤ 10 nF` のため直列 `100 Ω` 不要）。
  - 基板内 VBUS 突入電流: $I_{\text{inrush,typ}} = 9.40\,\mu\text{F} \times 0.909\,\text{V/ms} = \mathbf{8.55\,\text{mA}}$（最悪 $I_{dVdt,\max}=3.82\,\mu\text{A}$・容量 `+10%`・`3V3` 充電加算でも `< 30 mA`）。外部拡張 CARD に `100〜470 µF` 負荷が接続されても `91〜427 mA ≪ ILIM ≈ 2.78 A` で安全起動。
- **閾値 ＆ 耐圧協調再計算（TI PDF p.8: $V_{UVLO(R)}=1.183/1.20/1.223\,\text{V}$, $V_{OV(R)}=1.183/1.20/1.223\,\text{V}$）**:
  - `EN/UVLO` (`R103=47kΩ`, `R104=20kΩ` ±1%): `4.020 V` typ、最悪上限 **`4.155 V < 4.50 V`**（マージン `+345 mV`）。
  - `OVLO` (`R105=47kΩ`, `R106=12kΩ` ±1%): `5.900 V` typ、最悪下限 **`5.724 V > 5.50 V`**（`5.5 V` 非誤遮断マージン `+224 mV`）、最悪上限 `6.110 V ≪ 12 V`。
  - `ILIM` (`R107=1.2kΩ`): `~2.78 A` typ（`2.50〜3.06 A` > `2.0 A` 連続定格）。
  - TVS 協調: 上流 `D101`・下流 `D103` の単方向 `SMF12A`（PDF p.2: $V_{RWM}=12.0\,\text{V}$, $V_C \le 19.9\,\text{V}$）は、`U101 IN (23V)`・`U101 OUT (21V)`・`U102 IN (30V 動作 / 32V 絶対最大)` すべてを下回る。`EFUSE_FLT_N` は `D102 (MMSZ5231BT1G 5.1V)` により `< 6.5 V` ピン定格未満へ保護。

#### (C) 全負荷電流総和 vs `TPS70933DBVR` 熱限界 ＆ `4.5 V` ドロップアウト上限（原本 PDF `C89347` p.5–6, `C507118` p.554, `C2902350` p.4, `C2826608` p.5, `C7394021` p.7）
- **基板内 `3V3` 負荷総和**:
  - `U301 (ATtiny1616, 10 MHz Active)`: `~3.4–5.0 mA` typ（ペリフェラル込み）
  - `U201 (TP181A2-CR)`: `0.12 mA` typ / `0.15 mA` max
  - `U404 (SN74LVC1G17DBVR)`: `≤ 0.01 mA` IC 自己 ＋ `0.033 mA` (`R508 100kΩ` PD) ＝ `≤ 0.05 mA` 定常（FW 誤出力異常時も `R304 10kΩ` により `≤ 0.38 mA`）
  - `U402 (CH342K VIO)`: Mode 1/2 待機 `2 µA` typ (`≤ 50 µA` max)、Mode 3 通信時 `< 2 mA`（`CH342K` コア 4–15 mA は `USB_COM_VBUS` 自給であり `3V3` 非負荷）
  - **基板内合計**: **Mode 1/2 定常 `~4–6 mA`（最悪 `< 10 mA`）、Mode 3 `< 15–20 mA`**（全 11 IDC GPIO 駆動を考慮しても想定 `< 60 mA`）。
- **熱限界検証（TI PDF p.5: DBV $R_{\theta JA} = 212.1\,^\circ\text{C/W}$, $T_{J,\max}=125^\circ\text{C}$）**:
  - `T_A = +85℃`, `V_IN = 5.50 V`, `V_OUT = 3.30 V` 時:
    $$P_{\max} = \frac{125 - 85}{212.1} = 188.6\,\text{mW} \implies I_{\max(85^\circ\text{C}, 5.5\text{V})} = \frac{188.6\,\text{mW}}{2.20\,\text{V}} = \mathbf{85.7\,\text{mA}}$$
  - Mode 1 基板内負荷（`< 10 mA`）は熱限界の **`< 12%`**（自己発熱 `< 22 mW`, $\Delta T < 4.7^\circ\text{C}$）であり十分な熱マージンを確保。
- **`4.50 V` ドロップアウト上限検証（TI PDF p.6）**:
  - `V_IN = 4.50 V` 時ヘッドルーム `1.20 V`。TI PDF の最大ドロップアウト電圧（`650 mV @ 50 mA`、`1400 mV @ 150 mA`）を線形補間すると、最悪条件非ドロップアウト上限は **`123.3 mA`**（`~120 mA`）。基板内負荷 `< 20 mA` に対し **`> 6×`** の余裕。

#### (D) 全 3 モード ＆ `USB-COM` 単独先挿しドメイン間スニークパス解析
1. **`USB_POW_VBUS ↔ VBUS_PROT` 境界**: `U101 (TPS259470ARPWR)` の真の逆流阻止により Mode 1（IDC 受電・`USB-POW` 未接続）で上流逆流ゼロ。赤異常灯回路（`NT501 → R504 → LED501.R / R507 → EFUSE_FLT_N`）は上流 `USB_POW_VBUS` 完結のため、Mode 1 で下流からの回り込み経路なし。
2. **`USB_COM_VBUS` 単独先挿し（`USB_COM_VBUS = 5V`, `VBUS_PROT = 0V`, `3V3 = 0V`）**:
   - `U402 (CH342K)`: WCH PDF p.5 準拠デュアル電源構成。`VIO = 0 V` で内部 POR がハードウェアリセットを維持し、UART/UPDI ピンから `3V3` への逆流なし。
   - `U404 (SN74LVC1G17DBVR)`: UMW PDF p.7 で部分電源遮断 **`I_OFF ≤ 10 µA`（`-40〜+125℃`）** を保証。入力分圧 `R403/R404 = 47k/47k`（`AUD-07` 解消済：`12 V` クランプ時も `6.144 V < 7.0 V` 絶対最大）および出力 `R508 (100kΩ)` PD・`R304 (10kΩ)` 直列保護（`AUD-05` 解消済）により、`3V3`・`PB5`・`Q501` への回り込みゼロ。
3. **Mode 1 / Mode 2（`3V3 = 3.3V`, `USB_COM_VBUS = 0V`）**:
   - `U402` はコア非通電（`I_VIO ≈ 2 µA` typ）、`D402 (BAT54WS-7-F)` は Pin 1(K)=`CH342_UPDI_TX`・Pin 2(A)=`MCU_UPDI` で正常極性、`U404` 入力は `R404 (47kΩ)` で `0 V` 固定のため `USB_COM_DET = LOW` 確定。**全モードでドメイン間スニークパスゼロを確認。**

#### (E) 統合ネットリスト × `ADX-BUS-SPEC-v5.0` 全 20 ピン ＆ `PA0 (UPDI)` 非露出実証
生ネットリスト `sch_netlist_easyeda.json` より `CN301` 全 20 ピンと `U301` 接続を直接抽出し、`docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0`）と照合した結果、**20/20 ピン 100% 一致**：
- `CN301.1, 3, 5, 11, 16` = `GND` / `CN301.17, 18, 19, 20` = `VBUS_PROT`
- `CN301.2` = `ADX_P01_AIN` (`U301.7 PA6`) / `CN301.4` = `ADX_P02_CLK` (`U301.2 PA3`) / `CN301.6` = `ADX_P03_DE` (`U301.5 PA4`)
- `CN301.7` = `ADX_P04_TX` (`U301.20 PA1`) / `CN301.8` = `ADX_P05_RX` (`U301.1 PA2`)
- `CN301.9` = `ADX_P06_SCL` (`U301.14 PB0`) / `CN301.10` = `ADX_P07_SDA` (`U301.13 PB1`)
- `CN301.12` = `ADX_P08_CS` (`U301.18 PC3`) / `CN301.13` = `ADX_P09_MOSI` (`U301.17 PC2`) / `CN301.14` = `ADX_P10_MISO` (`U301.16 PC1`) / `CN301.15` = `ADX_P11_SCK` (`U301.15 PC0`)
- **`U301.19 (PA0 / UPDI)`**: 所属ネット `MCU_UPDI` = `['D402.2', 'R301.2', 'U301.19', 'U402.9']` — **`CN301` ピン 0 件（完全非露出を直接実証）**。

---

### 2.3 `P3-03`：真の `One Net, One Rule` ＆ ルール注入読戻し検証 — **`PASS`（`WARN` 2 件）**

1. **9 NetClass × 58 ネット 注入＆読戻し完全突合（`net_rules.json` × `pcb_rules_applied.json`）**:

| NetClass | ネット数 | Track min/def/max (mm) | Via OD/Drill (mm) | Safe Spacing Track/Pad (mm) | 読戻し一致 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| `GND_PLANE` | 1 | `0.250 / 0.500 / 3.000` | `0.600 / 0.300` | `0.20 / 0.15` | **PASS** |
| **`POWER_2A`** | **3** | **`1.200 / 1.500 / 5.000`** | **`0.700 / 0.350`** | **`0.25 / 0.15`** | **PASS** |
| **`POWER_LOGIC`** | **3** | **`0.400 / 0.400 / 1.500`** | **`0.600 / 0.300`** | **`0.20 / 0.15`** | **PASS** |
| `POWER_BRANCH` | 6 | `0.200 / 0.250 / 1.000` | `0.600 / 0.300` | `0.20 / 0.15` | **PASS** |
| `POWER_3V3_PIN` | 2 | `0.180 / 0.200 / 0.350` | `0.600 / 0.300` | `0.18 / 0.15` | **PASS** |
| `USB_DIFF_FS` | 2 | `0.200 / 0.250 / 0.350` | `0.600 / 0.300` | `0.30 / 0.15` | **PASS** |
| `ANALOG_SENSE` | 4 | `0.180 / 0.200 / 0.500` | `0.600 / 0.300` | `0.35 / 0.15` | **PASS** |
| `HIGH_Z_PROT` | 7 | `0.150 / 0.200 / 0.400` | `0.600 / 0.300` | `0.20 / 0.15` | **PASS** |
| `SIG_STD` | 30 | `0.150 / 0.200 / 0.500` | `0.600 / 0.300` | `0.18 / 0.15` | **PASS** |
| **合計** | **58/58** | 細線妥協ゼロ | **全ビア穴径 `>= 0.30 mm`** (`0.25 mm` 0 件) | 13×13 Pad/Track 分離・基板端 `0.508 mm` | **100% 一致** |

- 個別離隔オーバーライド: `ADX_P01_AIN` → **`CLR_030MM`** (`0.30 / 0.15 mm`)、`MCU_LED_PWM` → **`CLR_030MM`** (`0.30 / 0.15 mm`) 読戻し一致。
- 差動ペア定義: `readbackDiffs` に `DIFF_USB_COM` (`USB_COM_DP` / `USB_COM_DN`) 登録確認。
- 色設定: `colorOkCount = 58`, `readbackColorsCount = 58`, `colorFailList = []`。
- 未配線パッド DRC: **`liveFootprintPadDrcErrorCount == 0`**（全 70 フットプリント）。

2. **`POWER_LOGIC`（`3V3`, `VBUS_PROT_LDO`, `CH342_V3`）全 18 パッド実測幅照合（`parts.sqlite` × `adx_reducer_pad.elibz`）**:
   - `3V3`（13 パッド）: `C105.1` (`1.486 mm`), `C302.1` (`1.349 mm`), `R301.1/R302.1` (`0.808 mm`), `C201.1/C301.1/C404.1/C407.1` (`0.800 mm`), `U102.5` (`0.599 mm`), `U404.5` (`0.599 mm`), `U402.7` (`0.559 mm`), `NT204.1/NT301.1` (`.efoo`: `15.748×15.748 mil` = **`0.400 mm`**)。
   - `VBUS_PROT_LDO`（3 パッド）: `C104.1` (`1.486 mm`), `U102.1` (`0.599 mm`), `NT102.2` (`.efoo`: `15.748×15.748 mil` = **`0.400 mm`**)。
   - `CH342_V3`（2 パッド）: `C403.1` (`0.800 mm`), `U402.10` (`0.559 mm`)。
   - **全 18/18 パッドで実測幅 `>= 0.400 mm` を直接実証**（細線 IC ピン `U301.4` `0.201 mm`・`U201.3` `0.351 mm` は `NT301`/`NT204` 経由で `POWER_3V3_PIN` へ完全分離済）。

3. **検出された軽微所見（`WARN`）**:
   - **`[WARN-01]` `J101.A9/B9`（`USB_POW_VBUS`）のパッド間出口窓 `1.1495 mm < POWER_2A minWidth 1.20 mm`**:
     - `parts.sqlite` の `J101`（`C52711237`）実測座標では、`B9` (`x=-1.501, w=0.701 mm`) の両隣パッド `B12`（右端 `-2.300 mm`）と `A5`（左端 `-0.8505 mm`）の間の空き幅は `1.4495 mm`（`A9` 側も対称）。`CLR_POWER_2A` の `track_to_smd_pad = 0.15 mm` を両側確保すると、**トラック単体で `B9`/`A9` から直引きできる最大幅は `1.1495 mm`** であり、`TRK_POWER_2A min = 1.20 mm` を `0.0505 mm` 下回る。
     - **対処（`FAIL` 非該当の根拠）**: Phase 5A で `J101.A9/B9 → D101.1 → C102.1` を **Top 層ベタ銅（Solid Region / Copper Pour）** で接続する（`0.701 mm × 2 = 1.402 mm` 並列で 2A 余裕、かつ Solid Region は `Safe Spacing = 0.15 mm` 準拠で自動ネッキング）、あるいは `U101_FANOUT` と並べて局所 **`J101_FANOUT` Region Rule**（`minWidth = 0.70 mm`, パッド端 `<= 0.50 mm`）を Phase 4/5 で追加すれば、グローバル `POWER_2A min = 1.20 mm` を一切妥協せず DRC 0 を維持可能。
   - **`[WARN-02]` `readbackNetRules` における `USB_COM_DP/DN` の `"Differential Pair": "default"` バインド表記**:
     - `pcb_rules_applied.json` の `readbackDiffs` には `DIFF_USB_COM` が正しく登録され、`readbackDiffRules` にも `DIFF_USB_COM` が定義されているが、`readbackNetRules` の `USB_COM_DP`/`USB_COM_DN` 行の `"Differential Pair"` フィールドは `"default"`（=`differentialPair`）を指している。
     - **対処（`FAIL` 非該当の根拠）**: デフォルト差動規則 `differentialPair` 自体が `DIFF_USB_COM` と **100% 同一値**（幅 `0.20/0.25/0.35 mm`, 間隔 `0.15/0.15/0.20 mm`, 長さ差許容 `2.00 mm`）で注入済のため実効 DRC 判定は完全等価。Phase 5A 差動配線着手時に EasyEDA GUI 上で `DIFF_USB_COM` 動作を目視確認のこと。

---

### 2.4 `P3-04`：パッケージ物理 ＆ サーマル・PCBA 制約検証 — **`PASS`**

`parts.sqlite`（`part_pins` / `part_geometry`）、`adx_reducer_pad.elibz`（全 `.efoo` 生バイナリ）、原本メーカー PDF、および `net_rules.json`（`topology_and_dfm_constraints` `TOPO-01`〜`08`・`region_rules_phase4_5`）の全数照合結果：

| 対象部品 | 一次データ実測・原本 PDF 根拠 | `net_rules.json` 登録状況 | 判定 |
| :--- | :--- | :--- | :-: |
| **`U101`** (`TPS259470ARPWR`) | Pin 5 (`x=-0.234`)・Pin 6 (`x=+0.264`) は `0.30×2.40 mm` HotRod VBUS バー（間隔 `0.198 mm >= 0.15 mm`）。GND EP ではない | `TOPO-05`（直下 GND ビア厳禁・Top VBUS 銅箔放熱）・`U101_FANOUT`（`min=0.30 mm`, `<= 0.50 mm`）登録済 | **PASS** |
| **`U301`** (`ATTINY1616-MNR`) | QFN-20-EP `U301.21`=`1.651×1.651 mm`（半幅 `0.8255 mm`, 周辺パッド内縁 `1.0745 mm`, 間隔 `0.249 mm`）。`0.60 mm` OD ビアを `|x|,|y|<=0.42 mm` 配置時、EP 内側余白 `0.1055 mm`・2×2 配列時銅箔間隔 `0.24 mm` | `TOPO-05`（`>=0.30 mm` 穴 / `0.60 mm` OD, `|x|,|y|<=0.42 mm`, Bottom 100% テンティング）・`TOPO-07`（MSL-3）登録済 | **PASS** |
| **`U402`** (`CH342K`) | SSOP-10-EP `U402.11`=`3.200×2.301 mm`（WCH PDF p.2 にて GND 接続推奨） | `TOPO-05`（GND サーマルビア対象）登録済 | **PASS** |
| **`CN301`** (`C9039`) | 原本図面 PDF 直接視覚読取：**PBT (Black) UL94V-0**・はんだ耐熱 **`+220℃ / 10s max`**・ピン `□0.64±0.05 mm`（対角最大 `0.976 mm`）・推奨穴 `Ø1.00 mm` | `TOPO-07`（リフロー厳禁・THT 後付け専用、PTH `1.05〜1.10 mm` 確認、`-Y` Center Key 確認）登録済 | **PASS** |
| **`LED501/502`** (`HVRTB-3433EPX`) | 原本 PDF（p.1, 3, 13）：**Pin 3 (`B-`) 面取り**・逆耐圧非対応・**MSL-2**・**超音波洗浄不可** | `TOPO-07` に全 4 項目漏れなく登録済 | **PASS** |
| **`NT101..NT503`**（10 点） | `adx_reducer_pad.elibz` 全 4 種 `.efoo` 生パース：全パッドで Solder/Paste Mask Expansion = **`-3937.008 mil`**（`-100 mm` 完全抑止）、寸法は `catalog.json` と `<= 0.0001 mm` 一致 | `reducer_pad_rules`（10 点全登録）・`TOPO-01/06/08`（`sync_reducer_pads.mjs` / `verify_reducer_pads.py` / CAM 備考）登録済 | **PASS** |

---

### 2.5 `P3-05`：3-Way/4-Way BOM 完全突合 ＆ `NT*` 0 混入 ＆ 原価再計算 — **`PASS`（`WARN` 1 件）**

1. **4 点完全突合結果（`sch_bom_easyeda.csv` × 全 14 `sheet.json` × `parts.sqlite` × `final_bom.csv`）**:
   - **総実部品点数 / ユニーク品番**: **60 点 / 30 品番**（Basic 15 品番 / Extended 15 品番）— 4 点間での品番・数量・リファレンス・ページ帰属・JLCPCB Class・`@100` 単価・小計の不一致 **`0` 件**。
   - **`NT*` BOM 混入**: **`0` 件**（`sch_bom_easyeda.csv` = `0`、`final_bom.csv` = `0`、全 14 `sheet.json` `add_into_bom = false`、EasyEDA ネットリスト `Add into BOM = no`）。
   - **在庫・購入可否（DB スナップショット）**: 全 30 品番 `is_buyable == 1`、最小在庫 `1,361` 個（`C2902350 TP181A2-CR`）。
2. **ロット別原価の独立再計算（`parts.sqlite` `stock_history.prices_json` より直接算出）**:

| ロット区分 | `bom_lock.md` 記載（部品 / フィーダ / 計） | **独立厳密再計算（`lot × Qty` ティア）** | 差額 | 判定 |
| :--- | :---: | :---: | :-: | :-: |
| **試作 5 枚** | `$6.4765` / `$9.0000` / **`$15.4765`** | `$6.4765` / `$9.0000` / **`$15.4765`** | `$0.0000` | **完全一致** |
| **試作 10 枚** | `$5.8696` / `$4.5000` / **`$10.3696`** | `$5.8696` / `$4.5000` / **`$10.3696`** | `$0.0000` | **完全一致** |
| **量産 120 枚** | `$4.6021` / `$0.3750` / **`$4.9771`** | **`$4.4897`** / `$0.3750` / **`$4.8647`** | **`-$0.1124`** | **`WARN-03`** *(保守的側)* |

- **`[WARN-03]` 120 枚ティア計算における `lot × Qty` 未乗算（保守的過大見積）**:
  - `bom_lock.md` は 120 枚試算時に各品番を `120` 個フラット（`@100` 相当）で参照しているため `$4.6021`（フィーダ込 `$4.9771`）となっている。実購入総数（`120 × Qty`）では以下 4 品番が上位割引ティアに到達し、真の 120 枚単価は **`$4.8647`/枚**（目標上限 `$6.50` に対する実残枠 **`$1.6353`/枚**）となる：
    - `C29823` (`4.7µF`, `Qty=4 → 480個`): `$0.0443 → $0.0383` (`-$0.0240`/枚)
    - `C178259` (`SMF12A`, `Qty=2 → 240個`): `$0.0260 → $0.0204` (`-$0.0112`/枚)
    - `C5246356` (`HVRTB-3433EPX`, `Qty=2 → 240個`): `$0.2486 → $0.2185` (`-$0.0602`/枚)
    - `C20917` (`AO3400A`, `Qty=2 → 240個`): `$0.0614 → $0.0529` (`-$0.0170`/枚)
  - 過小見積ではなく安全側の差異（`$0.1124`/枚）であるため `FAIL` とはせず、`WARN-03` として記録する（原価レポート改版時に `qty × boards` 参照へ統一推奨）。

---

### 2.6 `P3-06`：R9 SHA-256 鮮度チェーン完全性 — **`PASS`**

実ディスク上の全 14 頁 `2_pages/S01..S14/sheet.json` の SHA-256 をライブ再計算し、Phase 3 正本 JSON 4 ファイル全量と突合した：

| 検証対象ファイル | 記録頁数 | 不一致頁数 | 余剰頁数 | 判定 |
| :--- | :-: | :-: | :-: | :-: |
| `3_nets/integrated/project_ref.json` | 14 | 0 | 0 | **`[FRESH]` PASS** |
| `3_nets/net_inventory.json` | 14 | 0 | 0 | **`[FRESH]` PASS** |
| `3_nets/net_rules.json` | 14 | 0 | 0 | **`[FRESH]` PASS** |
| `3_nets/integrated/pcb_rules_applied.json` | 14 | 0 | 0 | **`[FRESH]` PASS** |

---

## 3. 下流工程（Phase 4 / Phase 5 / PCBA / FW）への申し送り事項

1. **Phase 4 / 5A（`J101.A9/B9` 出口処理・`WARN-01`）**: `USB_POW_VBUS` の `J101.A9/B9`（`0.701 mm` パッド・出口窓 `1.1495 mm`）は Top 層 Solid Region / Copper Pour で `D101 → C102` へ接続するか、`U101_FANOUT` と併せて局所 `J101_FANOUT` Region Rule（`min=0.70 mm`, `<=0.50 mm`）を適用すること（グローバル `POWER_2A min=1.20 mm` は絶対緩和禁止）。
2. **Phase 5A（差動ペア規則確認・`WARN-02`）**: `USB_COM_DP/DN` 配線着手時に EasyEDA GUI 上で `DIFF_USB_COM`（`0.25 mm` 幅 / `0.15 mm` 間隔 / `≤ 2.0 mm` 長さ差 / `≤ 25 mm` 総長 / 直下連続 Bottom GND）が有効であることを目視確認すること。
3. **Phase 4 / 5A（サーマル＆トポロジ厳守）**: `U101` HotRod VBUS バー直下 GND ビア厳禁、`U301.21` EP ビアは `>= 0.30 mm` 穴 / `0.60 mm` OD・`|x|,|y| <= 0.42 mm`・Bottom 100% テンティング、`R201` 両パッド内縁から `NT201/NT202` による真の 4 線ケルビン、`U401` 180° 誤反転防止、`R501`（`JP_PWR_LED`）作業余白確保。
4. **Phase 5B / PCBA 発注**: `sync_reducer_pads.mjs` 実行＆`verify_reducer_pads.py` 全 7 項目 PASS 後、JLCPCB 発注備考に「`NT101..NT503` 橋接銅は意図的 Net-Tie 短絡」「`CN301 (C9039)` は PBT `+220℃` リフロー禁止（THT 後付け）」「`LED501/502` Pin 3 面取り CPL 目視確認・超音波洗浄禁止」を明記し、全 30 品番のリアルタイム在庫を最終確認すること。
5. **Bring-Up / 恒温槽試験（FW ＆ 実証）**: `PA0` への 12V HV-UPDI 厳禁（`RSTPINCFG=0x1` 固定）、`+85℃` 恒温槽での `CH342K VIO` リーク＆復帰、および `USB-COM` 単独先挿し・ホットプラグ動作を初号機にて実測検証すること。

---

## 4. 独立監査サインオフ宣言（Explicit Sign-Off Statement）

- **総合判定**: **`PASS WITH NOTES`**
- **項目別カウント**: **`FAIL: 0` / `WARN: 3` / `PASS: 6`**（`P3-01`〜`P3-06` 全 6 項目基準適合）
- **ゲート通過可否**: **`CLEARED`**
- **宣言**: 私は設計スレッドから隔離された独立 Read-Only ハードウェア監査 AI として、実ディスク上の全 14 頁凍結 `sheet.json`、統合 DRC・生ネットリスト・ルール注入読戻し JSON、4 点 BOM データ、`parts.sqlite`、`adx_reducer_pad.elibz`、および原本メーカー PDF を直接読取・独立再計算した。その結果、電気・定格・過渡・安全・`ADX-BUS-SPEC-v5.0` 規格・真の `One Net, One Rule`・BOM 3 点整合・`NT*` 0 混入・R9 SHA-256 鮮度チェーンのいずれにも重大欠陥（`FAIL`）は 1 件も存在しないことを確認した。残存する軽微所見 3 件（`WARN-01`〜`WARN-03`）はすべて下流での具体的対処および保守的評価が明確であり、人間マネージャーが本レポートを確認のうえ `3_nets/approval.md` を作成することで **PBP v3.0 Gate 2（Phase 3）を凍結し、Phase 4（Pre-Place）へ進行可能である** と判定する。

— *Independent Read-Only Hardware Audit AI (PBP v3.0 Gate 2)*, 2026-12-01
