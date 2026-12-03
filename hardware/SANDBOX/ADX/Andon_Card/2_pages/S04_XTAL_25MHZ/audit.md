<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 1 単体ページ独立 PDF 監査レポート：`S04_XTAL_25MHZ`

- **監査対象ページ**: `2_pages/S04_XTAL_25MHZ`（親部品：`Y0401` `X322525MOB4SI` / LCSC `C9006` / SMD3225-4P）
- **適用規約**: `hardware/pbp/pbp_audit_playbook.md` v3.0（Section 1 ＆ Section 2：`P2-01`〜`P2-07`）
- **監査実施日**: 2026-12-03（Read-Only クリーンコンテキスト独立監査）
- **照合済一次エビデンス**:
  - 仕様書：`concept.md`、`1_architecture/architecture_contract.md`（v1.1）
  - 設計データ：`sheet.json`（SHA-256: `12ff2d55625ddf9cbb2ec37d76438a3498dd885b31de2232f72ee068e16be4ce`、`project_ref.json` と 100% 一致）、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png`
  - 原本メーカー PDF（全 4 品番＋親側 W5500）：`C9006_X322525MOB4SI.pdf`（YXC YSX321SL）、`C22935_0603WAF1004T5E.pdf`（UNI-ROYAL）、`C17477_0805W8F0000T5E.pdf`（UNI-ROYAL）、`C1647_CL10C180JB8NNNC.pdf`（Samsung）、`C32843_W5500.pdf`（WIZnet v1.1.0 p11 Fig.3 ＆ p60 §5.5.3）

---

## 1. 監査サマリ（`P2-01` 〜 `P2-07`）

| 監査 ID | 検証カテゴリ | 判定 | 一次データ検証根拠（要約） |
| :-: | :--- | :-: | :--- |
| **`P2-01`** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `Y0401` 全 4 ピン（`#1, #3 = Crystal`, `#2, #4 = GND`）を `netlist.json` と `C9006_X322525MOB4SI.pdf` Top View Crystal Connection で完全照合。`W5500` Datasheet Fig.3（p11）の結線トポロジ（`R16=1MΩ` 並列、`R17=0Ω` XO 直列、`C19/C20=18pF`）と 100% 一致。 |
| **`P2-02`** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | `CL = 12pF` 負荷容量整合（`18pF×2` 直列 `9.0pF` + 寄生 `~3.0pF` = `12.0pF`）、励振電力 `59.12µW < 200µW Max`（`100µW typ`）、周波数精度 `±10ppm (@25℃)`＋温度 `±20ppm (-40~+85℃)`＋経年 `±3ppm/yr` 合計 `±33ppm < ±50ppm`（100BASE-TX 適合）、`C0 <= 3pF < 7pF`、`ESR <= 50Ω` すべて W5500 §5.5.3 に完全適合。 |
| **`P2-03`** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | 並列帰還 `N_R0401 (1MΩ)` による発振起動安定性、直列 `R0402 (0Ω)` による励振・高調波チューニング余地確保、Power Down 時の回り込み・異常電流なし。 |
| **`P2-04`** | **受動部品・意図的 N.C. 妥当性** | **`WARN`** | `N_C0401/N_C0402` は温度補償 Class I `C0G`（`0±30ppm/℃`, 50V, DC バイアス影響ゼロ）、`drc.json` は **`strictPass: true`（0 Error / 0 Warning / 0 SHOWDANDLING）**、未接続ピン 0。ただしローカル添付 PDF `C9006_X322525MOB4SI.pdf` が `YSX321SL` ファミリ 1 頁シートであり、`X322525MOB4SI` 個別サフィックス（`CL=12pF`, `±10ppm`）の型番デコード表を未掲載（`parts.sqlite`/LCSC 仕様依存）のため `WARN` 記録。 |
| **`P2-05`** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | `NT*` 非配置ページ（N/A）。`bom.csv` への `NT*` 混入 **0 件**。 |
| **`P2-06`** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `ok=true` / `errors=[]`、`sheet.json` vs `netlist.json` 4/4 ネット完全一致、`bom.csv` 5 実部品 100% 一致、R9 SHA-256 一致。`schematic.png` は極めて明瞭で誤読箇所なし（属性の微小な配線接触 2 箇所と `F_GND_Y4` 上向き配置は軽微 `NOTE`）。 |
| **`P2-07`** | **下流地雷の明示抽出** | **`PASS`** | 水晶の超音波洗浄禁止、L2 基準 GND プレーン聖域連続性、`R0402`（0805）パッド寄生容量・近接配置、SMD3225 面取り（Pin 1 識別）およびランド寸法照合を下流へ明示申し送り。 |

---

## 2. 一次エビデンス詳細検証

### 2.1 `P2-01`：`Y0401` 全 4 ピン ＆ W5500 Fig.3 トポロジ照合
- **`Y0401`（`X322525MOB4SI`, `CRYSTAL-SMD_4P-L3.2-W2.5-BL`）ピン照合（`netlist.json` vs `C9006_X322525MOB4SI.pdf` p1）**:

| Pin | PDF 機能（Top View Crystal Connection） | `netlist.json` 実接続ネット | 接続先素子 | 判定 |
| :-: | :--- | :--- | :--- | :-: |
| 1 | Crystal Terminal `#1`（`OSC1`） | `W5500_XI` | `PORT:P_W5500_XI`, `N_R0401.1`, `N_C0401.1` | **PASS** |
| 2 | Case Ground `#2`（`GND`） | `GND` | `F_GND_Y2` | **PASS** |
| 3 | Crystal Terminal `#3`（`OSC2`） | `XTAL_XO_PIN` | `R0402.1`, `N_C0402.1` | **PASS** |
| 4 | Case Ground `#4`（`GND`） | `GND` | `F_GND_Y4` | **PASS** |

- **W5500 Datasheet Fig.3（p11）とのトポロジ照合**:
  - Fig.3 では `XI (Pin 30)` 側へ `Y2.1`・`R16 (1M)`・`C19 (18pF)` を接続し、`XO (Pin 31)` 側へ `R16 (1M)`・`R17 (0R)` を接続、`R17 (0R)` の水晶側ノードへ `Y2.2`・`C20 (18pF)` を接続する構成。
  - `S04_XTAL_25MHZ` の `netlist.json` は `W5500_XI = {Y0401.1, N_R0401.1, N_C0401.1}`、`W5500_XO = {N_R0401.2, R0402.2}`、`XTAL_XO_PIN = {Y0401.3, R0402.1, N_C0402.1}` であり、**Fig.3 と 1 ノードのズレもなく完全一致**。

### 2.2 `P2-02`：負荷容量計算 ＆ W5500 §5.5.3 水晶適合性検証
- **負荷容量（$C_L$）再計算**:
  - 採用コンデンサ：`N_C0401 = N_C0402 = 18 pF ±5%`（Samsung `CL10C180JB8NNNC`, `C1647`, 0603, 50V, C0G `0±30 ppm/℃`, `-55~+125℃`, 厚みコード `8 = 0.80 ± 0.10 mm`）。
  - 外部負荷容量の直列合成：
    $$C_{\text{ext}} = \frac{C_1 \cdot C_2}{C_1 + C_2} = \frac{18 \times 18}{18 + 18} = 9.0\,\text{pF} \quad (\pm 5\%\text{ 許容差範囲：}8.55\text{–}9.45\,\text{pF})$$
  - 2 層基板の短配線＋W5500 `XI/XO` ピン寄生容量を標準値 $C_{\text{stray}} \approx 3.0\,\text{pF}$（想定範囲 `2.0–5.0 pF`）とすると：
    $$C_L = C_{\text{ext}} + C_{\text{stray}} = 9.0 + 3.0 = \mathbf{12.0\,\text{pF}} \quad (\text{寄生 } 2\text{–}5\,\text{pF}\text{ 時：}11.0\text{–}14.0\,\text{pF})$$
  - 水晶 `X322525MOB4SI` の規定 $C_L = 12\,\text{pF}$ に中央整合。（補足：W5500 Datasheet §5.5.3 p60 の表では「Load Capacitance: 18pF」と表記される一方、Fig.3 に `18pF × 2` が描かれており、実効負荷容量は `9pF + C_stray ≈ 12pF` となるため、`CL = 12pF` 水晶＋`18pF × 2` C0G の組合せが物理的に正当である。）
- **W5500 §5.5.3（p60）仕様との全項目比較**:
  - 周波数：`25 MHz` vs `25 MHz` → **PASS**
  - 常温偏差（25℃）：`±30 ppm` 要件 vs `±10 ppm` → **PASS**（温度特性 `±20 ppm` 込で `±30 ppm`、さらに経年 `±3 ppm/yr` を加えても IEEE 802.3 100BASE-TX 許容 `±50 ppm` 内）
  - 並列容量 $C_0$：`7 pF Max` 要件 vs `3 pF Max`（YSX321SL p1） → **PASS**
  - 励振レベル（Drive Level）：W5500 供給 `59.12 µW` vs YSX321SL 定格 `10~200 µW Max (100 µW typ)` → **PASS**（最大定格に対し 3.4 倍余裕）
  - ESR：YSX321SL `16~31 MHz` 帯 **`50 Ω Max`**（一般的な 3.3V CMOS 25MHz 発振器の負性抵抗余裕を十分満たす） → **PASS**
  - 経年変化：`±3 ppm/year Max` vs `±3 ppm/year Max` → **PASS**
- **抵抗定格**:
  - `N_R0401`（`0603WAF1004T5E`, `C22935`, 0603 `1 MΩ ±1%`, `100 mW`, `75 V`, `-55~+155℃`）：印加電圧 `< 3.3 V`、損失 `< 11 µW` → **PASS**
  - `R0402`（`0805W8F0000T5E`, `C17477`, 0805 `0 Ω` ジャンパ, `< 50 mΩ`, `2 A`, `150 V`, `-55~+155℃`）：余裕十分 → **PASS**（注：閉世界 `parts.sqlite` 流用のため 0805 サイズを採用。0603 よりパッド寄生容量が約 `0.1–0.2 pF` 増える程度であり実害なしだが `NOTE` 記録）

### 2.3 `P2-04` ＆ `P2-06`：DRC・BOM・データ整合・PDF 完全性
- **`drc.json`**: `strictPass: true`, `verbose: []`（**Error 0 / Warning 0 / SHOWDANDLING 0**。`W5500_XI`・`W5500_XO` ともに本頁内で複数ピンに接続するため単独頁でも完全無警告）。
- **`netlist_verify.json`**: `ok: true`, `expectedNetCount: 4 == actualNetCount: 4`, `errors: []`。`sheet.json` vs `netlist.json` および `bom.csv`（4 行・5 点）100% 一致、R9 SHA-256 一致。
- **[`WARN-S04-01`] `C9006_X322525MOB4SI.pdf` の個別型番サフィックス記載欠如**:
  - 原本 PDF `C9006_X322525MOB4SI.pdf` は YXC `YSX321SL` ファミリの 1 頁汎用データシートであり、`CL` 欄が `"10pF, 20pF, or specify"`、`f_tol` 欄が `"±10ppm, ±20ppm, or specify"` と記載されているのみで、`X322525MOB4SI` 個別コードが `12pF / ±10ppm / ±20ppm` であることを示す型番デコード表が含まれていない（`parts.sqlite` および LCSC `C9006` カタログ記載に依存）。JLCPCB Basic 定番品であり実用リスクは極めて低いが、一次 PDF 証跡の厳密性観点から `WARN` とし、発注 BOM 照合時に LCSC `C9006` 仕様一致を再確認すること。
- **視覚品質（`schematic.png`）**: 非常に明瞭。`N_R0401` の `-55°C~+155°C` と `R0402` の `150V` が水平緑配線に微小接触、また `F_GND_Y4` が上向き（`rot: 180`）だが、誤読の恐れはなく `NOTE` 留め。

### 2.4 `P2-07`：下流地雷の明示抽出（PCB / PCBA 申し送り）
1. **【PCBA】超音波洗浄禁止**: SMD 水晶振動子（`Y0401`）は超音波洗浄の共振で水晶片破損・特性劣化を起こすため、実装後の超音波洗浄を禁止すること。
2. **【PCB】L2 GND 聖域 ＆ 最短対称配線**: `Y0401`・`N_C0401`・`N_C0402`・`N_R0401`・`R0402` を `U0301` Pin 30/31 の極近傍へ集約し、直下 L2 GND プレーンを一切分断しないこと。`XTAL_25M` は他信号から `>= 0.30 mm` 以上離隔し、`R0402`（0805）の大パッドが余分な寄生容量・結合を持たないよう `Y0401.3` 直近に配置すること。
3. **【PCB】ランド寸法 ＆ Pin 1 面取り確認**: `C9006_X322525MOB4SI.pdf` p1 推奨ランド（`1.4 / 0.8 / 1.4 mm` × `1.2 / 0.5 / 1.2 mm`）および底面 `#1` 面取り位置が `CRYSTAL-SMD_4P-L3.2-W2.5-BL` と一致することを G4/G9 で最終確認すること。

---

## 3. 総合判定 ＆ 独立監査サインオフ宣言

- **総合判定（Overall Verdict）**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL = 0` / `WARN = 1` / `PASS = 6`**（全 7 カテゴリ：`P2-01`〜`P2-07`）
  - 残存 `WARN` 要約：① `WARN-S04-01`（`C9006_X322525MOB4SI.pdf` が汎用ファミリシートであり `X322525MOB4SI` の `12pF / ±10ppm` デコード表を欠くため LCSC `C9006` 仕様照合を要確認）。
- **ゲート通過可否**: **`CLEARED`**（Gate 1 通過可）
- **独立監査サインオフ宣言（Explicit Independent Audit Sign-Off Statement）**:  
  本独立 Read-Only 監査 AI は、設計 AI の要約に依存せず、原本メーカー PDF 5 点（W5500 含む）、`sheet.json`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png` を直接検証・再計算した。その結果、`S04_XTAL_25MHZ` はピン配列・W5500 Fig.3 トポロジ・`CL=12pF` 負荷容量整合・DRC 完全ゼロのすべてに適合しており、`FAIL = 0` につき **`PASS WITH NOTES`（`CLEARED`）** と判定・サインオフする。
