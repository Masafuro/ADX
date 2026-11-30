<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立データシート監査レポート: `S03_USB_COM_16P`

- **対象プロジェクト**: ADX CORE-U v2（PBP / 3M Parent）
- **対象シート**: `S03_USB_COM_16P`（USB-COM 16P Type-C Receptacle）
- **親部品（Parent）**: `J401` — BXCONN `UC09-0B16F00P11`（LCSC: `C36936538`）
- **監査手法**: 一次資料（メーカー原本データシート・CAD出力ネットリスト/DRC/BOM/回路図画像・システム仕様書・凍結済み隣接シート）のみに基づく独立・対立的監査（別コンテキスト `research` サブエージェント `84a76723-9765-40b8-8314-1750a9e32323` 実施）
- **参照一次資料**:
  - CAD出力: `S03_USB_COM_16P/{netlist.json, netlist_verify.json, bom.csv, drc.json, sheet.json, schematic.png}`
  - 原本データシート: `C36936538_UC09-0B16F00P11.pdf`（BXCONN, p.1–2）, `C23186_0603WAF5101T5E.pdf`（UNI-ROYAL, V.3 Feb.12,2019, p.1–9）
  - システム境界条件: `hardware/CORE-U/rev6/spec.md`（v0.6）, `S02_USB_CH342K/sheet.json`（Status: `Frozen`）

---

## 総合判定（Overall Verdict）

> **判定: `PASS WITH NOTES`（条件付き合格・回路凍結可、基板設計／実装／下流シート向け要対策事項あり）**

### 判定サマリ
- **電気回路・ピン接続・USB Type-C UFP準拠性・DRC・BOM整合性・`S02`インターフェース契約はすべて欠陥ゼロ（`FAIL` なし）**。`J401` 全20ピンの結線、`R401`/`R402` 独立 `5.1kΩ ±1%` Rd プルダウン、`A6/B6`・`A7/B7` 可逆ペアリング、`A8/B8` 意図的N.C. 処理はいずれもメーカー原本図面と完全一致している。
- 一方で、**PCB製造・実装・耐環境性に関して無視できない `WARN/NOTE` が存在**する。特に **① `J401` THTシェル脚長 `1.2±0.05mm`（推奨基板厚 `T: 1.0~1.2mm`）と標準 `1.6mm` PCB との不整合リスク**、**② 動作温度表記のLCSC属性（`-45℃~+85℃`）とメーカー原本（`-40℃~+85℃`）の不一致および Mode 1（`-40〜+85℃`）での温度マージン制約**、**③ `S04`（ESD保護・VBUS総容量≤10µF）および `S05` への保護ハンドオフ条件** を明確に引き継ぐ必要がある。

| 監査カテゴリ | 結果 | 概要 |
| :--- | :---: | :--- |
| 1. `J401` 全20ピン照合 | **OK** | 20/20ピン完全一致。スワップ・短絡・欠落なし |
| 2. USB Type-C UFP準拠性 | **OK** | CC1/CC2独立 `5.1kΩ ±1%` Rd、D+/D-可逆結合、SBU1/2 N.C. 適合 |
| 3. 機械・熱・電気定格 vs システム仕様 | **WARN/NOTE** | **1.2mm THT脚 vs 1.6mm PCB問題**、温度表記不一致（`-45` vs `-40℃`）、Mode 1 +20℃マージン未達、Au G/F保護要 |
| 4. BOM / DRC / ネットリスト / 視覚監査 | **OK (NOTE)** | `strictPass: true`、BOM完全一致、回路図明瞭（図面上にLCSC由来 `-45℃~+85℃` 表示残存） |
| 5. シート間インターフェース（`S03` ↔ `S02`） | **OK** | 3 NetPort の名称・方向すべて凍結済み `S02` と完全一致 |

---

## 1. `J401` 全20ピン照合表（Pin-by-Pin Verification）

照合元:
- **原本データシート**: `C36936538_UC09-0B16F00P11.pdf` p.1 `PIN DEFINE TABLE`（Zone B4–B5）および機械図面・推奨PCBレイアウト（Zone A2–C4）
- **CAD実体**: `netlist.json` (`components.gge1.pinInfoMap`), `netlist_verify.json`, `sheet.json`

| No. | Pin番号 | 原本PDF定義 (`PIN DEFINE TABLE` / 図面) | EasyEDAシンボル名 (`netlist.json`) | 接続ネット (`netlist.json`) | 接続先 (`netlist_verify.json` / `sheet.json`) | 判定 |
| :-: | :-: | :--- | :--- | :--- | :--- | :-: |
| 1 | `A1` | `GND` | `GND` | `GND` | 共通 `GND`（`A12, B1, B12, 17–20, R401.2, R402.2`） | **OK** |
| 2 | `A4` | `VBUS` | `VBUS` | `USB_COM_VBUS` | `A9, B4, B9, PORT:P_USB_COM_VBUS` | **OK** |
| 3 | `A5` | `CC1` | `CC1` | `USB_COM_CC1` | `R401.1`（独立 `5.1kΩ ±1%` → `GND`） | **OK** |
| 4 | `A6` | `D+` | `Dp1` | `USB_COM_DP` | `J401.B6, PORT:P_USB_COM_DP` | **OK** |
| 5 | `A7` | `D-` | `Dn1` | `USB_COM_DN` | `J401.B7, PORT:P_USB_COM_DN` | **OK** |
| 6 | `A8` | `SBU1` | `SBU1` | `""` (未接続) | 意図的 N.C.（ネイティブ N.C. フラグ付与済） | **OK** |
| 7 | `A9` | `VBUS` | `VBUS` | `USB_COM_VBUS` | `A4, B4, B9, PORT:P_USB_COM_VBUS` | **OK** |
| 8 | `A12` | `GND` | `GND` | `GND` | 共通 `GND` | **OK** |
| 9 | `B1` | `GND` | `GND` | `GND` | 共通 `GND` | **OK** |
| 10 | `B4` | `VBUS` | `VBUS` | `USB_COM_VBUS` | `A4, A9, B9, PORT:P_USB_COM_VBUS` | **OK** |
| 11 | `B5` | `CC2` | `CC2` | `USB_COM_CC2` | `R402.1`（独立 `5.1kΩ ±1%` → `GND`） | **OK** |
| 12 | `B6` | `D+` | `Dp2` | `USB_COM_DP` | `J401.A6, PORT:P_USB_COM_DP` | **OK** |
| 13 | `B7` | `D-` | `Dn2` | `USB_COM_DN` | `J401.A7, PORT:P_USB_COM_DN` | **OK** |
| 14 | `B8` | `SBU2` | `SBU2` | `""` (未接続) | 意図的 N.C.（ネイティブ N.C. フラグ付与済） | **OK** |
| 15 | `B9` | `VBUS` | `VBUS` | `USB_COM_VBUS` | `A4, A9, B4, PORT:P_USB_COM_VBUS` | **OK** |
| 16 | `B12` | `GND` | `GND` | `GND` | 共通 `GND` | **OK** |
| 17 | `17` | Shell THT Leg（4本のうち1本） | `EH` | `GND` | 共通 `GND` | **OK** |
| 18 | `18` | Shell THT Leg（4本のうち1本） | `EH` | `GND` | 共通 `GND` | **OK** |
| 19 | `19` | Shell THT Leg（4本のうち1本） | `EH` | `GND` | 共通 `GND` | **OK** |
| 20 | `20` | Shell THT Leg（4本のうち1本） | `EH` | `GND` | 共通 `GND` | **OK** |

- **欠番ピン確認**: 16ピン仕様のため、原本 `PIN DEFINE TABLE` 上で `A2, A3, A10, A11, B2, B3, B10, B11`（高速TX/RX差動レーン8本）は空欄・省略されており、実部品・シンボルともに16電気ピン＋4シェル脚＝計20ピンで過不足なし。
- **物理パッド構成の補足**: 原本p.1 `RECOMMENDED P.C.B. LAYOUT` 上、SMTパッドは計12個（幅広 `4*0.6mm` パッド4個＝内部統合された `A1/B12`, `A4/B9`, `B4/A9`, `B1/A12` ＋ 細幅 `8*0.3mm` 信号パッド8個＝左から `B8, A5, B7, A6, A7, B6, A8, B5`）。回路上も `A1/B12/A12/B1` は同一 `GND`、`A4/B9/B4/A9` は同一 `USB_COM_VBUS` のため整合している（フットプリント照合は後述のレイアウト引き継ぎ項目参照）。

---

## 2. 電気・熱・機械監査所見（Electrical / Thermal / Mechanical Findings）

### 2.1 USB Type-C UFP 準拠性・抵抗定格（`R401`, `R402`）

- **[OK] CC1/CC2 独立 `5.1kΩ` Rd プルダウン実装**:
  - `J401.A5 (CC1) → R401 (0603WAF5101T5E) → GND`、`J401.B5 (CC2) → R402 (0603WAF5101T5E) → GND` の2系統が完全に分離（`USB_COM_CC1`, `USB_COM_CC2`）。
  - e-Marked Type-C ケーブル（非使用側CC線に $R_a \approx 1\text{k}\Omega$ 付加）使用時も正常に UFP 認識・VBUS供給が行われる（1本共有バグなし）。
- **[OK] `0603WAF5101T5E`（UNI-ROYAL）の型番解読・公差・電力・耐圧マージン**:
  - 原本PDF（`C23186_0603WAF5101T5E.pdf`）照合結果:
    - 型番規則（p.2 §2–3）: `0603`（サイズ）, `WA`（`1/10W = 100mW @ 70℃`）, `F`（`±1%`）, `5101`（`510 × 10¹ = 5.1kΩ`）, `T5E`（Tape/Reel 5000pcs, Lead-Free）。
    - 動作温度範囲（p.5 §7）: **`-55℃ ~ +155℃`**（全3 Modeに対して十分）。
    - 最大使用電圧 / 最大過負荷電圧 / 耐電圧（p.5 §7）: **`75V` / `150V` / `300V`**。なお定格電圧 $RCWV = \sqrt{P \times R} = \sqrt{0.1 \times 5100} = 22.58\text{V}$。
    - 電力ディレーティング（p.5 §9 Fig.1）: `70℃` 超で `155℃` に向け線形低減。`+85℃` 時点でも $(155-85)/(155-70) = 82.4\%$（**`82.4mW`**）を確保。
    - 実ストレス計算:
      - 通常USB-C動作（最大3A広告時 $V_{CC} \approx 1.86\text{V}$）: $P \approx 0.68\text{mW}$（定格の `0.68%`、マージン >140倍）。
      - `5.5V` VBUS→CC 短絡異常時: $P = 5.5^2 / 5100 \approx 5.93\text{mW}$（`+85℃` 時でもマージン >13倍）。
      - 誤印加 `20V` 短絡時でも $V=20\text{V} < RCWV(22.58\text{V}) < 75\text{V}$、$P = 78.4\text{mW} < 82.4\text{mW}(@85℃)$。
    - 温度係数 TCR（p.6 §11）: `0603, >10Ω` に対し **`±100ppm/℃`**。`-40〜+85℃` の温度変動（最大 $\Delta T = 65℃$）によるドリフトは `±0.65%` 以下。初期公差 `±1%` および寿命変動 `±1%`（p.7）を含めても最悪 `< ±3%` に収まり、USB Type-C 規格の `Rd = 5.1kΩ ±10%`（電流検出対応）/ `±20%`（基本接続）を大幅クリア。
- **[OK] USB 2.0 差動ペア可逆結合 ＆ SBU1/SBU2 処理**:
  - `A6/B6 (D+)` → `USB_COM_DP`、`A7/B7 (D-)` → `USB_COM_DN` の表裏可逆結合が正しく構成されている。
  - `A8 (SBU1)`、`B8 (SBU2)` は USB 2.0 通信モードで不使用のため意図的 N.C. とされ、`sheet.json`・`schematic.png` ともにネイティブ N.C. フラグで明示されている。

### 2.2 `J401`（`UC09-0B16F00P11`）機械・熱・電気定格監査

原本PDF（`C36936538_UC09-0B16F00P11.pdf` p.1）記載仕様:
- **材質（Spec 1）**: Housing & Molding `LCP, UL94 V-0, BLACK` / Contacts `Copper Alloy T=0.20mm` / Middle Clip `SUS301-1/2H, T=0.15mm` / Shell `SUS, T=0.30mm`
- **めっき（Spec 5）**: Contacts `Au G/F`（Gold Flash）, Shell `Ni 30~50u" under plated over all`
- **電気定格（Spec 3）**: 定格電流 `3A Max.` / 定格電圧 `20V Max.` / 耐電圧 `100Vac` / 接触抵抗 `40mΩ Max.` / 絶縁抵抗 `100MΩ Min.`
- **機械定格（Spec 2）**: 挿入力 `5~20N Max.`（原文 `Nf` 誤植）/ 抜去力 `6~20N Min.` / 挿抜寿命 **`10,000 Cycles`**
- **環境定格（Spec 4）**: 動作温度 **`-40℃~+85℃`** / 耐はんだ温度 `265±5℃, 5±0.5s`

#### 検出された懸念・リスク一覧

| ID | 重要度 | 項目 | 監査所見（一次資料根拠） |
| :-: | :-: | :--- | :--- |
| **F-01** | **WARN** | **THTシェル脚長 (`1.2mm`) vs 標準 `1.6mm` PCB の不整合（最優先確認事項）** | 原本PDF p.1（Zone C4）に **`RECOMMENDED P.C.B. LAYOUT (T:1.0~1.2mm)`** と明記されており、SECTION B-B（Zone B1）および正面図（Zone A3）のTHTシェル脚突出長は **`1.2±0.05mm`**（樹脂ボスは `0.7±0.05mm` / 正面図 `0.75mm`）である。標準の **`1.6mm` 厚PCB** に実装すると、シェル脚が基板裏面まで貫通せず **`0.35〜0.45mm` 奥まった状態（非突出）** になる。ウェーブはんだ不可、Paste-in-Hole（PIH）でも公差下限で `1.15/1.6 = 71.9%` となり **IPC-A-610 Class 2 のスルーホール充填率75%基準を割る恐れ** がある。Mode 1 の耐振動性（`spec.md` §1.2 第一優先）を支える4本THTシェル固定の強度低下に直結するため、PCB設計前に必ず対策方針を決定すること。 |
| **F-02** | **WARN** | **動作温度定格のLCSC表記不一致 (`-45℃` vs `-40℃`) と Mode 1 熱マージン制約** | ① **表記不一致**: `netlist.json`（L35）および `schematic.png`（`J401`下部）には LCSC 属性由来の **`-45℃~+85℃`** が表示されているが、BXCONN原本PDF p.1 Spec 4.1 の正式定格は **`-40℃~+85℃`** である（`sheet.json` L15/22は正しく `-40~+85C` と記載）。② **システム仕様との整合**: Mode 3（`0~+55℃`推奨 / `-20~+70℃`最大）に対しては `15〜30℃` のマージンがあり問題なし。Mode 1（`-40~+85℃`、USB-COM非接続）に対しても `spec.md` §2.2 L100 の下限要件（`-40~+85℃`以上・LCP・THT固定）は満たす。しかし原本PDFに **別途の保存温度上限（`+100℃`/`+105℃`）記載がなく**、`spec.md` §2.2 L90 の「全稼働部品 `+105℃` 以上（+20℃マージン）」および §8(1) の「`+100℃` 保存ストレス後回復試験」に対してはデータシート保証外となる（LCP自体は耐熱性が高いが、製品仕様上は保存上限 `+85℃` 扱いとすべき）。 |
| **F-03** | **NOTE** | **接点めっき `Au G/F`（Gold Flash）の耐環境性** | 原本PDF p.1 Spec 5.1 より、接点めっきは薄めっきの **Gold Flash (`Au G/F`)** である。Mode 3 開発用途には十分だが、Mode 1 の屋外・車載・湿潤・腐食ガス環境で長期間未接続放置すると接点酸化・接触抵抗増加のリスクがある。`spec.md` §2.2 L101 の通り、**Mode 1 運用時はシリコン製 Type-C 防塵キャップ装着または筐体密閉を必須推奨** とすること。 |
| **F-04** | **NOTE** | **ESD・過電圧保護のシート外委譲（`S04` 依存）と CC ピン無保護** | `S03` 上には ESD 保護素子・過電圧保護素子が一切存在しない。`USB_COM_DP`/`USB_COM_DN`/`USB_COM_VBUS` の ESD 保護は `S04`（`USBLC6-2SC6`）へ委譲されているため、`S04` との物理近接配置が必須。`USB_COM_CC1`/`USB_COM_CC2` は `S03` 内で `0603` 抵抗（`75V/150V`定格）を介して `GND` に終端されており、半導体ICには接続されないため低コストUSB 2.0 UFPとして妥当だが、直接接触ESD（±8kV等）に対する専用TVSはない。 |
| **F-05** | **NOTE** | **シェル (`17–20`) の `GND` 直結設計** | 4本のシェル脚すべてが共通 `GND` に直結されている。小型基板の EMC/ESD 帰還経路として標準的かつ有効な手法だが、Mode 3（PC接続＋外部給電同時接続時）のグラウンドループおよび、シェル印加ESD電流がアナログ計測系（`PA5 VSENSE` / `PA7 ISENSE`）を横切らない基板配置に留意すること。 |
| **F-06** | **OK** | **電流・電圧定格マージン（`J401`）** | 凍結済み `S02`（WCH Dual-Supply構成）では `USB_COM_VBUS` が `CH342K VDD5`（実消費 ~10–25mA）および `S05` 検知回路へ給電する。`J401` 定格 `3A / 20V`（原本PDF p.1 Spec 3.1–3.2）に対し負荷は `<1%` であり、電気的マージンは極めて大きい。 |
| **F-07** | **NOTE** | **`UNI-ROYAL` 抵抗データシート §13.4 の基板厚注記（F-01 とのトレードオフ）** | `C23186_0603WAF5101T5E.pdf` p.9 §13.4 には「基板厚 1.6mm 超を前提とし、それ未満の薄板ではメーカー確認推奨」との一般注記がある。F-01 対策として基板全体を `1.2mm` 薄板化する場合は、8858筐体剛性および薄板たわみストレスへの影響も併せて評価すること。 |

---

## 3. BOM・DRC・ネットリスト・視覚監査結果

### 3.1 BOM 照合（`bom.csv` vs `sheet.json` vs `netlist.json`）— **OK**

| No. | Designator | Qty | MPN | Manufacturer | LCSC | Footprint | JLCPCB Class | 整合判定 |
| :-: | :--- | :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| 1 | `J401` | 1 | `UC09-0B16F00P11` | BXCONN(宝讯) | `C36936538` | `USB-C_UC09-0B16F00P11` | Extended Part | **OK** |
| 2 | `R401, R402` | 2 | `0603WAF5101T5E` | UNI-ROYAL(厚声) | `C23186` | `R0603` | Basic Part | **OK** |

- 部品数・リファレンス・MPN・LCSC ID・フットプリントすべて `bom.csv` / `sheet.json` / `netlist.json` 間で 100% 一致。全3部品が `Add into BOM: yes`, `Convert to PCB: yes`。

### 3.2 DRC ＆ ネットリスト自動検証 — **OK**
- `drc.json`: **`strictPass: true`**, `verbose: []`（エラー 0 件、警告 0 件）。
- `netlist_verify.json`: **`ok: true`**, `expectedNetCount: 6`, `actualNetCount: 6`, `errors: []`。全6ネット（`GND`, `USB_COM_VBUS`, `USB_COM_CC1`, `USB_COM_CC2`, `USB_COM_DP`, `USB_COM_DN`）のピン割り当てが設計意図と 100% 一致。

### 3.3 回路図視覚監査（`schematic.png`）— **OK（軽微な注記あり）**
- 視認性・結線明瞭性・NetPort方向記号・GNDフラグ・ジャンクションドットはいずれも明瞭で、配線重複やラベル衝突ゼロ。
- `A8 (SBU1)`・`B8 (SBU2)` の双方に緑色のネイティブ EasyEDA `×` マーカーが正しく表示されている。
- 軽微な視覚注記：`J401` 下部の自動表示テキストに LCSC 属性由来の `-45℃~+85℃` が印字されている（原本定格は `-40℃~+85℃`、F-02 参照）。右端の `DP`/`DN` 1箇所交差は直交交差（ドットなし）であり誤認の恐れなし。

---

## 4. シート間インターフェース検証（`S03` ↔ 凍結済み `S02` ＆ システム整合）

| ネット名 | `S03_USB_COM_16P` (`sheet.json`) | `S02_USB_CH342K` [Frozen] (`sheet.json`) | 方向整合 | 下流接続先 |
| :--- | :--- | :--- | :-: | :--- |
| `USB_COM_VBUS` | `P_USB_COM_VBUS` (`OUT`) | `P_USB_COM_VBUS` (`IN`) | **OK** | `S02` (`U402.4 VDD5`), `S04` (`USBLC6` VBUS), `S05` (Mode 3 Detect) |
| `USB_COM_DP` | `P_USB_COM_DP` (`BI`) | `P_USB_COM_DP` (`BI`) | **OK** | `S04` (`USBLC6` I/O), `S02` (`U402.1 UD+`) |
| `USB_COM_DN` | `P_USB_COM_DN` (`BI`) | `P_USB_COM_DN` (`BI`) | **OK** | `S04` (`USBLC6` I/O), `S02` (`U402.2 UD-`) |
| `GND` | Global NetFlag (`×5`) | Global NetFlag (`×5`) | **OK** | 全シート共通 `GND` |

- `rev6/spec.md`（v0.6 §4）のブロック図には旧案（`Q2 AO3401A` / `SN74LV4066A`）の記述が残っているため、後続で v2 確定アーキテクチャへ同期推奨。

---

## 5. 下流シート（`S04`, `S05`）および PCB レイアウト向けアクション項目

1. **`S04` (`USBLC6-2SC6`)**: `USB_COM_VBUS`, `USB_COM_DP`, `USB_COM_DN` の3本すべてを保護対象として接続（直列抵抗は入れない）。`USB_COM_VBUS` 総容量は `S02` (`1µF`) と合算して USB 2.0 規格 `≤ 10µF` を厳守すること。
2. **`S05` (Mode 3 検知)**: `USB_COM_VBUS` (`5V`) → `3.3V` MCU (`PB5`) 間で本体無通電（`3V3 = 0V`）先挿し時に回り込み電流ゼロを保証すること（v2 では 5V トレラント `SN74LVC1G17DBVR` を使用予定）。
3. **将来 PCB（最優先 F-01）**: `J401` THT 脚長 `1.2mm` × `1.6mm` PCB 問題に対し、① `T=1.6mm` 対応長脚品へ換装、② Paste-in-Hole ＋ 裏面手はんだ補強、③ `1.2mm` 薄板化のいずれかを PCB フェーズ前に決定すること。また EasyEDA フットプリント `USB-C_UC09-0B16F00P11` の 12 SMT パッド・2 位置決め穴・4 シェル長穴を原本 PDF p.1 と 1:1 照合すること。
4. **差動配線・ESD・防塵**: `A6/B6`・`A7/B7` は `J401` 直近 `< 2mm` で最短結合し、`90Ω` 差動ペアで `S04` をスルー通過して `S02` へ配線。Mode 1 運用時はシリコン製 Type-C 防塵キャップ装着を推奨。
