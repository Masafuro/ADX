<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 単体ページ独立 PDF 監査レポート：`S05_RJ45_HR911105A`

- **監査対象ページ**: `2_pages/S05_RJ45_HR911105A`（親部品：`J0501` `HR911105A` / LCSC `C12074` / RJ45-TH 14P）
- **適用規約**: `hardware/pbp/pbp_audit_playbook.md` v3.0（Section 1 ＆ Section 2：`P2-01`〜`P2-07`）
- **監査実施日**: 2026-12-03（Read-Only クリーンコンテキスト独立監査）
- **照合済一次エビデンス**:
  - 仕様書：`concept.md`、`1_architecture/architecture_contract.md`（v1.1）
  - 設計データ：`sheet.json`（SHA-256: `31932075058ed94a4ac6f347512ee1402ddffc2fb324c4d1bb6c9d599d19b577`、`project_ref.json` と 100% 一致）、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png`
  - 原本メーカー PDF（全 5 品番＋親側 W5500）：`C12074_HR911105A.pdf`（HanRun Rev.A/2, 全 4 頁視覚読取）、`C269902_RMC060349.91_N.pdf`（TyoHM）、`C14663_CC0603KRX7R9BB104.pdf`（YAGEO）、`C22808_0603WAF1500T5E.pdf`（UNI-ROYAL）、`C9196_1206B102K202NT.pdf`（Fenghua）、`C32843_W5500.pdf`（WIZnet p59, p62）

---

## 1. 監査サマリ（`P2-01` 〜 `P2-07`）

| 監査 ID | 検証カテゴリ | 判定 | 一次データ検証根拠（要約） |
| :-: | :--- | :-: | :--- |
| **`P2-01`** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `J0501` 全 14 ピン（`1..12, SH1, SH2`）を `netlist.json` と `C12074_HR911105A.pdf` p1 回路図・p2/p3 機械図の直接視覚読取で 14/14 完全照合。TCT (`P4`) / RCT (`P5`) の完全分離および LED 非対称ピン配列（Green `9=A/10=K`、Yellow `12=A/11=K`）を正確に実装。 |
| **`P2-02`** | **絶対最大定格 ＆ ディレーティング** | **`WARN`** | 動作温度 `0~+70℃`（p1/p4）は G0 承認済 Standard Grade システム律速仕様と完全整合。絶縁 `1500Vrms`・OCL `350µH Min`（W5500 §5.5.5 適合）、`49.9Ω 1%` 終端電力（`~20mW << 100mW`）、LED 電流（`7.0mA typ`, `2.2–9.2mA` 範囲、`R0505/0506 <= 16mW << 100mW`, W5500 `IOL` 適合）はすべて合格。ただし **`C9196_1206B102K202NT.pdf` が Fenghua 汎用 `<=50V` カタログ（`C57112`/`C29823` と同一 SHA-256）であり、`2kV` 高耐圧品の耐電圧（DWV）・実厚仕様表が欠落** しているため `WARN` とする。 |
| **`P2-03`** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | TX CT (`3V3_AVDD` バイアス) と RX CT (`ETH_RX_CT` `100nF` AC 接地) の完全分離により直流バイアス干渉ゼロ。内蔵 `4×75Ω + 1000pF 2kV` ボブスミス終端の `P8 (CHS GND)` を PCB `GND` へ直結（PDF p1 注記準拠）。外殻 `SH1/SH2` は `C0503 (1nF 2kV)` で `GND` へ AC 結合（W5500-EVB-Pico 準拠。並列 `1MΩ` 静電ブリーダなしは `NOTE` 記録）。 |
| **`P2-04`** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | 差動終端 `49.9Ω 1% × 4`（合計 `99.8Ω ±1%`）、CT バイパス `100nF 50V X7R × 2`、LED 制限 `150Ω 1% × 2`、シールド `1nF 2kV X7R` すべて妥当。`J0501.7 (NC)` のみ意図的 N.C.（PDF p1 根拠＋緑 `×`）。`drc.json` 2 件はすべて越境 NetPort 由来 `SHOWDANDLING` のみ（エラー 0・意図しない浮遊ピン 0）。 |
| **`P2-05`** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | `NT*` 非配置ページ（N/A）。`bom.csv` への `NT*` 混入 **0 件**。 |
| **`P2-06`** | **BOM・ネットリスト・視覚品質** | **`WARN`** | `netlist_verify.json` `ok=true` / `errors=[]`、`sheet.json` vs `netlist.json` 13/13 ネット完全一致、`bom.csv` 10 実部品 100% 一致、R9 SHA-256 一致。ただし **`schematic.png` 上で `F_GND_RCT` の `GND` シンボルが `ETH_RXN` 配線を無接続交差しており一見短絡と誤認しやすい** ほか、`GND`/`3V3` フラグと LED 配線・ラベルの重なりあり（実ネットリストは 100% 正常）。 |
| **`P2-07`** | **下流地雷の明示抽出** | **`PASS`** | PA66 GF 筐体によるリフロー不可（後付け THT はんだ必須）、`Ø3.25×2` 位置決め穴/`Ø1.63×2` シールド穴/`3.05mm` ピン突出し、右下 M3 禁止帯回避（`X <= 67.5 mm`）、一次/二次・シールド島絶縁、LED 左右色対応、`0~+70℃` 温度上限を下流へ明示申し送り。 |

---

## 2. 一次エビデンス詳細検証

### 2.1 `P2-01`：`J0501`（`HR911105A`）全 14 ピン 1-by-1 照合（`netlist.json` vs `C12074_HR911105A.pdf` p1–3）

| Pin | PDF 機能（p1 Schematics / p3 PCB Layout） | `netlist.json` 実接続ネット | 接続先素子 | 照合結果 |
| :-: | :--- | :--- | :--- | :-: |
| 1 | `TD+`（TX 一次側 `+` → UTP `J1 TX+`） | `ETH_TXP` | `PORT:P_ETH_TXP`, `N_R0501.2` (`49.9Ω` → `3V3_AVDD`) | **PASS** |
| 2 | `TD-`（TX 一次側 `-` → UTP `J2 TX-`） | `ETH_TXN` | `PORT:P_ETH_TXN`, `N_R0502.1` (`49.9Ω` → `3V3_AVDD`) | **PASS** |
| 3 | `RD+`（RX 一次側 `+` → UTP `J3 RX+`） | `ETH_RXP` | `PORT:P_ETH_RXP`, `N_R0503.2` (`49.9Ω` → `ETH_RX_CT`) | **PASS** |
| **4** | **`TCT`（TX 1CT:1CT 独立センタータップ）** | **`3V3_AVDD`** | `N_R0501.1`, `N_R0502.2`, `N_C0501.1` (`100nF` → `GND`) | **PASS** |
| **5** | **`RCT`（RX 1CT:1CT 独立センタータップ）** | **`ETH_RX_CT`** | `N_R0503.1`, `N_R0504.2`, `N_C0502.2` (`100nF` → `GND`) | **PASS** |
| 6 | `RD-`（RX 一次側 `-` → UTP `J6 RX-`） | `ETH_RXN` | `PORT:P_ETH_RXN`, `N_R0504.1` (`49.9Ω` → `ETH_RX_CT`) | **PASS** |
| **7** | **`NC`（内部未接続）** | *(未接続 / 緑 `×`)* | `intentional_nc` 登録済 | **PASS** |
| **8** | **`CHS GND`（内蔵 `4×75Ω + 1000pF 2kV` ボブスミス終端）** | **`GND`** | `F_GND_CHS`（PDF p1: `"Notes: Connect CHS GND to PCB Ground"`） | **PASS** |
| **9** | **Green LED Anode（`+`、正面左 LED）** | `RJ45_LED_GRN_A` | `R0505.1` (`150Ω 1%` → `3V3`) | **PASS** |
| **10** | **Green LED Cathode（`-`、正面左 LED）** | `W5500_LINKLED` | `PORT:P_W5500_LINKLED`（`U0301.25`, Active-L） | **PASS** |
| **11** | **Yellow LED Cathode（`-`、正面右 LED）** | `W5500_ACTLED` | `PORT:P_W5500_ACTLED`（`U0301.27`, Active-L） | **PASS** |
| **12** | **Yellow LED Anode（`+`、正面右 LED）** | `RJ45_LED_YEL_A` | `R0506.1` (`150Ω 1%` → `3V3`) | **PASS** |
| **SH1** | **金属外殻シールド足 1（`Ø1.63`）** | `ETH_SHIELD` | `C0503.1` (`1nF 2kV` → `GND`) | **PASS** |
| **SH2** | **金属外殻シールド足 2（`Ø1.63`）** | `ETH_SHIELD` | `C0503.1` (`1nF 2kV` → `GND`) | **PASS** |

※ `HR911105A` は Green LED（`9=A, 10=K`）に対し Yellow LED が逆順（`12=A, 11=K`）となる典型的な誤配線トラップがあるが、本回路は 100% 正極性で接続されている。

### 2.2 `P2-02`：定格・LED 電流・電力・温度・一次 PDF 証跡の再計算
- **トランス・絶縁・温度（`C12074_HR911105A.pdf` p1, p4）**:
  - 巻数比 `1CT:1CT`・`OCL >= 350 µH @ 100kHz, 100mV, 8mADC` → `W5500` §5.5.5（`1:1`, `350 µH`）に完全適合。
  - 絶縁耐圧 `1500 Vrms / 0.5mA / 60s`（UTP–Chip 間）→ IEEE 802.3 適合。
  - 動作温度 **`0°C ~ +70°C`**（保管 `-40°C ~ +85°C`）→ `concept.md` §2.1 ＆ G0 決定 #6 の Standard Grade（`0~+70℃` 律速）に完全適合。
- **LED 駆動電流・抵抗電力・W5500 シンク能力再計算**:
  - 原本 PDF 規格：`HR911105A` p2 より Green (`568nm`) / Yellow (`585nm`) ともに `Vf = 1.8 V (Min) / 2.8 V (Max)`, `If = 20 mA`、`R0505/R0506 = 150 Ω ±1%`（`C22808`, 0603 `100 mW`, `75 V`, `-55~+155℃`）、`W5500` p59 より `VOL <= 0.4 V @ IOL = 8 mA`（`IOL = 8.6 mA Min / 13.9 mA Typ / 18.9 mA Max @ VOL = 0.4 V`）。
  - **標準値**（`3V3 = 3.305 V`, `Vf = 2.0 V`, `VOL = 0.25 V`）：
    $$I_{\text{LED,typ}} = \frac{3.305 - 2.0 - 0.25}{150} = \mathbf{7.03\,\text{mA}}, \quad P_R = 7.42\,\text{mW}\ (\ll 100\,\text{mW})$$
  - **最大電流側**（`3V3 = 3.37 V (+2%)`, `Vf = 1.8 V min`, `VOL = 0.2 V`, `R = 148.5 Ω`）：
    $$I_{\text{LED,max}} = \frac{3.37 - 1.8 - 0.2}{148.5} = \mathbf{9.23\,\text{mA}}\ (\text{LED 定格 } 20\,\text{mA}\text{ に対し 2.1x 余裕、} P_R \le 15.3\,\text{mW})$$
    （※ W5500 最小ドライブ個体 `Rds ≈ 46.5 Ω` 時も $(3.37-1.8)/(148.5+46.5) = 8.05\,\text{mA} < 8.6\,\text{mA}$ に自己制限され安全。）
  - **最小電流側**（`3V3 = 3.24 V (-2%)`, `Vf = 2.8 V max`, `VOL = 0.1 V`, `R = 151.5 Ω`）：
    $$I_{\text{LED,min}} = \frac{3.24 - 2.8 - 0.1}{151.5} = \mathbf{2.24\,\text{mA}}\ (\text{最大 } V_f \text{ 個体でも視認点灯を維持})$$
- **100BASE-TX 終端抵抗 ＆ CT バイパス**:
  - `N_R0501..0504`（TyoHM `RMC060349.91%N`, `C269902`, 0603 `49.9 Ω ±1%`, `100 mW`, `50 V`, `±100 ppm/℃`, `-55~+155℃`, `70℃` まで 100% 定格）：TX 側 100BASE-TX 送信時実効振幅 `~1.0 V` で $P \approx 20\,\text{mW}$（最悪 `1.25 Vrms` でも `31.3 mW`、定格の 1/3 以下）、RX 側 `< 1 mW`。
  - `N_C0501/0502`（YAGEO `CC0603KRX7R9BB104`, `C14663`, 0603 `100 nF ±10% 50V X7R`, `-55~+125℃`）：バイアス率 `<= 6.6%`（実効 `~97 nF`）。
- **[`WARN-S05-01`] `C9196_1206B102K202NT.pdf` の高耐圧（2 kV）仕様表欠落**:
  - 原本ファイル SHA-256 照合の結果、`C9196_1206B102K202NT.pdf` は Fenghua 汎用 MLCC（`Ur <= 50 V`）カタログ（`C57112`/`C29823` と完全同一ハッシュ `705023d3be04...`）であった。同書 p4 の型番体系自体は `1206`（3.2×1.6mm）・`B`（X7R `-55~+125℃`）・`102`（1nF）・`K`（±10%）・`202`（`20×10² = 2000 V`）と整合的に読解できるが、**2 kV 品固有の絶縁耐圧（DWV）および実厚（T）規格表がローカル PDF に含まれていない**。JLCPCB Basic 定番品のため実運用上の欠陥ではないが、一次 PDF 証跡補完のため高耐圧シリーズ規格書での実厚・DWV 確認を `WARN` 申し送りとする。

### 2.3 `P2-03`・`P2-04`・`P2-06`：DRC・BOM・視覚品質精査
- **`drc.json` 全 2 件の精査**: `strictPass: false` の要因はすべて `type: "warn", rule: "SHOWDANDLING"` の 2 件（`$1N20`, `$1N17`）。`netlist.json` 上の 1 ピンネット全 2 本（`W5500_LINKLED`, `W5500_ACTLED`）と完全一致し、いずれも `S03_ETH_W5500` へ閉じる越境 NetPort である。**非 `SHOWDANDLING` Error/Warning = 0 件、意図しない浮遊ピン = 0 件**。
- **BOM ＆ データ整合**: `netlist_verify.json` `ok=true` / `errors=[]`、`sheet.json` vs `netlist.json` 13/13 ネット完全一致、`bom.csv`（5 行・10 点）100% 一致、R9 SHA-256 一致、`NT*` 混入 0 件。
- **静電ブリーダ抵抗に関する所見（`NOTE`）**: `ETH_SHIELD` は `C0503 (1nF 2kV)` のみで `GND` へ AC 結合（WIZnet `W5500-EVB-Pico` 公式構成準拠）。非接地 STP ケーブル使用時の静電蓄積緩和用 `1 MΩ` 並列抵抗は未搭載だが、UTP 主体の Standard Grade として妥当。
- **[`WARN-S05-02`] `schematic.png` の交差・重なりによる視認性低下**:
  - `F_GND_RCT`（`GND` 記号、`(340, 690)`, `rot: 0`）が `N_C0502.1` から上向きに出て **`ETH_RXN` 水平配線（`Y = 675`）の真上を跨いで配置** されている。接合ドットは無く、`netlist.json` / `netlist_verify.json` でも `ETH_RXN` と `GND` は完全に分離（非短絡）されているが、人間の目視レビュー時に `ETH_RXN` が GND 短絡しているように誤認しやすい強い視認ハザードである。
  - 加えて、`F_GND_N_C0501_2` の `GND` 文字が `W5500_LINKLED` 配線に、`F_3V3_LGRN`/`F_3V3_LYEL`（`rot: 180` 下向き `3V3`）が `W5500_ACTLED` 配線に、`RJ45_LED_GRN_A`/`RJ45_LED_YEL_A` ラベルが `J0501` 内の `Green LED`/`Yellow LED` 文字にそれぞれ重なっている。電気的異常はゼロのため `WARN` とするが、可能な限り `F_GND_RCT` の位置修正（`N_C0502` 下側配置等）を推奨する。

### 2.4 `P2-07`：下流地雷の明示抽出（PCB / PCBA / 機構・UX 申し送り）
1. **【PCBA】リフロー不可（PA66 GF 筐体）**: `C12074_HR911105A.pdf` p4 よりハウジング材質は `PA66 GF Black UL94V-0`。鉛フリー SMT リフロー耐熱非対応のため、**リフロー後の THT ウェーブはんだまたは手はんだ（JLCPCB THT 工程）必須**。
2. **【PCB/機構】実寸・ドリル・右下 M3 干渉回避**:
   - PDF p2–3 寸法：本体 `16.04(W) × 21.30(L) × 13.50(H) mm`、リード長 `3.05 mm`（基板裏面突出し注意）。推奨ドリル：`Ø0.89 × 8`（Pin 1–8）、`Ø1.02 × 4`（LED Pin 9–12）、`Ø1.63 × 2`（シールド `SH1/SH2`, ピッチ `15.49 mm`）、`Ø3.25 × 2`（NPTH 位置決めボス, ピッチ `11.43 mm`）。EasyEDA フットプリント `RJ45-TH_HR911105A` との実寸一致を G4/G9 で必検すること。
   - 右下 M3 禁止帯（`X = 77.0 mm`）および下辺 V カット帯との干渉回避のため `architecture_contract.md` §6.3 通り **`X <= 67.5 mm`** で配置すること。
3. **【PCB/EMC】絶縁境界・差動・シールド島**:
   - `ETH_SHIELD`（`SH1/SH2`）は独立銅箔島とし、`C0503 (1nF 2kV, 1206)` のみを介して `GND` へ接続すること（1206 端電極間の沿面距離保全・下に GND ベタを潜らせない）。
   - `HR911105A` 二次側（UTP 側）領域と一次側（Chip 側）領域の絶縁クリアランスを確保し、`ETH_TX±` / `ETH_RX±` は `U0301 ↔ J0501` 間で L2 連続 GND 上を `100 Ω` 差動等長最短配線すること。
4. **【UX/仕様】動作温度上限 ＆ LED 左右色定義**: システム全体の上限温度は本部品律速の **`0℃〜+70℃`**。正面左 LED が **Green（`LINKLED`）**、正面右 LED が **Yellow（`ACTLED`）**（PDF p2 Front View 確定）。

---

## 3. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL = 0` / `WARN = 2` / `PASS = 5`**（全 7 カテゴリ：`P2-01`〜`P2-07`）
  - 残存 `WARN` 要約：① `WARN-S05-01`（`C9196_1206B102K202NT.pdf` が Fenghua 汎用 `<=50V` カタログであり `2kV` 実厚・DWV 表欠落）、② `WARN-S05-02`（`schematic.png` で `F_GND_RCT` が `ETH_RXN` 配線を無接続交差する等、視認性上の重なりあり — 実ネットリストは正常）。
- **ゲート通過可否**: **`CLEARED`**（Gate 1 通過可・残存 `WARN` 2 件を認知の上で Phase 3 進行可）
- **独立監査サインオフ宣言（Explicit Independent Audit Sign-Off Statement）**:  
  本独立 Read-Only 監査 AI は、設計 AI の主張を一切信用せず、原本メーカー PDF 6 点（`HR911105A` 全 4 頁視覚読取および `W5500` 含む）、`sheet.json`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png` を直接検証・再計算した。その結果、`S05_RJ45_HR911105A` は全 14 ピン配列・TCT/RCT 独立構成・内蔵ボブスミス終端・LED 極性/電流・絶縁/温度契約・ネットリスト/BOM/DRC のすべてで `FAIL = 0` であり、上記 `WARN` 2 件を明示記録の上、**`PASS WITH NOTES`（`CLEARED`）** と判定・サインオフする。
