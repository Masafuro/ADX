<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 単体ページ独立敵対的監査レポート：`S01_BUS_IDC20P`（`ADX Prototype CARD`）

- **監査対象ページ**: `2_pages/S01_BUS_IDC20P`（3M 親部品：`CN0101` / `C9039`）
- **監査実施日**: 2026-12-03
- **監査ロール**: 独立 Read-Only 敵対的ハードウェア監査 AI（PBP R3 / ANDON Development Gate 1）
- **適用基準**:
  - `hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§2：`P2-01`〜`P2-07`）
  - `hardware/pbp/pbp_naming_convention.md`（v1.0 / PBP v3.1）
  - `docs/spec/ADX_PINOUT.md`（**ADX-BUS-SPEC-v5.0** SSOT）
  - `docs/ja/8858_formfactor.md`（8858 Form Factor 規格）
  - `hardware/SANDBOX/ADX/Prototype_CARD/concept.md`（G0 コンセプト仕様書）
- **検証済み一次エビデンス ＆ R9 SHA-256 鮮度確認**:
  - 原本メーカー PDF: `parts_db/datasheets/C9039_2.54-2_10PStraight_Header.pdf`（直接視覚読取実施）
    - SHA-256: `73cac96a053d75a5bfcb6badcee168a10714c92bff686af80a78cc87c206447f`（`parts_db/review_export.yaml` 登録値と完全一致）
  - 生回路定義: `2_pages/S01_BUS_IDC20P/sheet.json`
    - SHA-256: `17b8850a20d3131de4b7fadb0a994a974f9e219f56dcd270150cb5e7a8a81b85`（`project_ref.json` `source_sheets_sha256.S01_BUS_IDC20P` と完全一致 — **FRESH**）
  - 生出力一式: `netlist.json` / `netlist_verify.json` / `drc.json` / `bom.csv` / `placed_pins/S01_BUS_IDC20P.json` / `schematic.png`（直接目視監査実施、SHA-256 `12477412a0fed1d22c4cf261d78cb7d3d757a6674f95d7069d1f8f3e0b78f7c8`）

---

## 1. 総合判定サマリー（Executive Verdict）

| 項目 | 判定・結果 |
| :--- | :--- |
| **総合判定（Overall Verdict）** | **`PASS WITH NOTES`** |
| **チェック項目集計（`P2-01`〜`P2-07`）** | **`FAIL: 0 / WARN: 1 / PASS: 6`** |
| **ゲート通過可否（Gate 1 Status）** | **`CLEARED`**（下流 Phase 3/4/5・製造工程での `WARN` 申し送り事項の遵守を条件に凍結可） |

### 判定要旨
- **`CN0101`（BOOMELE `C9039` / `2.54-2*10P直牛角`）の全 20 ピン**は、`netlist.json` 生出力ベースで `ADX-BUS-SPEC-v5.0` SSOT および原本 PDF（`2.54-2*NP` 20P）と **100% 完全一致**（旧 `v4.x` 混入ゼロ、ピン入れ違い・欠落ゼロ）。
- 記名規約（`S01_BUS_IDC20P` / `CN0101` / `ADX_P01_AIN`〜`ADX_P11_SCK`）、電気・熱定格余裕、ネットリスト照合（`errors == 0`）、単体 DRC（`0` Error / `SHOWDANDLING` 11 件は全件クロスページ NetPort 11 本に厳密一致）、BOM 整合、`schematic.png` 視覚品質はいずれも **`PASS`**。
- **`P2-07` を `WARN`** とする理由：原本 PDF 一次データから、下流工程で必ず踏む可能性のある重要地雷（特に **PBT 筐体のはんだ耐熱限界 `+220℃, 10s max`（鉛フリー SMT リフロー／標準ウェーブ不可）と Dual-Mode BOM 分離管理**、**PDF 図面上の Pin 1 番号無記載 ＆ 推奨穴径 `Φ1.00 mm` と角ピン最大対角 `0.976 mm` の極小クリアランス**、**イジェクトラッチ開脚幅 `~58 mm`**、`ADX-BUS v5.0` 混挿防止シルク必須）を抽出したため。回路・電気設計上の欠陥（`FAIL`）は 0 件であり、人間承認のもと凍結・Phase 3 進行可能。

---

## 2. Phase 2 独立監査チェックリスト（`P2-01`〜`P2-07`）

| ID | 検証カテゴリ | 判定 | 一次エビデンスに基づく独立検証結果 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合（＋記名規約）** | **`PASS`** | `netlist.json` `components.gge1.pinInfoMap` 全 20 ピンが `ADX-BUS-SPEC-v5.0` §3（`GND`×5 / `VBUS`×4 / `P01`〜`P11`×11）と 1:1 完全一致。`placed_pins` 座標（奇数左・偶数右・Pin 1 上端）と `C9039` 2×10P 交互配列整合。`CN0101`・`S01_BUS_IDC20P`・全ネット名は `pbp_naming_convention.md` v1.0 に完全準拠。 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | 原本 PDF：`3A/pin`（`VBUS` 4 ピン並列 `12A` 容量に対し最大 `3A` 使用で 25% 負荷・4×余裕、極端偏流でも 2×余裕）、接触抵抗 `≤20mΩ`（往復最大 `27.0mV` / 総損失 `81.0mW` @ 3A）、耐圧 `550V AC/min`（対 `5.5V DC` で 100×余裕）、絶縁抵抗 `≥1000MΩ`（漏れ `≤5.5nA`）、動作温度 `-55℃〜+105℃`、UL94V-0。 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`PASS`** | 純パッシブ接続ページとして妥当。Pin 16 `GND` 防火壁（VBUS 短絡保護）、Pins 1/3/5 コプレーナ GND ガード、Pin 11 I2C/SPI 境界を厳守。ホットプラグ過渡リンギング耐性（下流 PoL LDO `≥10V` 要件）、`P03` PD / `P06–P07` I2C PU 土地、ユニバーサル領域からの `VBUS` 逆給電防止は下流ページ・Phase 3（`P3-02`）へ適切に分離。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性 ＆ 単体 DRC** | **`PASS`** | 受動部品 `0` 点・意図的 N.C. `0` ピン（全 20 ピン接続済）。`drc.json` は **Error `0` 件**・浮遊部品ピン `0` 件・`SHOWDANDLING` 以外の Warning `0` 件。残存 `SHOWDANDLING` 11 件（`$1N4, $1N5, $1N7..$1N15`）はクロスページ `BI` NetPort 11 本（`ADX_P01_AIN`〜`ADX_P11_SCK`）に 1:1 対応する単体 1 頁レンダリング固有の期待挙動（Phase 3 統合 DRC `P3-01` で `strictPass: true` / 0 件化を必須確認）。 |
| **P2-05** | **Reducer Pad（`NT*`）適合性** | **`PASS`** | 本頁は `VBUS` `2×2` 主幹線および `GND` 入口であり細線分岐が存在しないため `NT* = 0` が正当（LDO 分岐 `NT*` は Smart Zone 頁担当）。`bom.csv` に対する `NT*` リーク検査（`/(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_/i`）は **0 件**。 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json`: `ok: true`, `expectedNetCount == actualNetCount == 13`, `errors: []`。`bom.csv`（1 行：`CN0101`, `Qty=1`, `C9039`, `IDC-TH_HORNBUCKLE-2.54MM-20`, `BOOMELE(博穆精密)`）と `sheet.json`/`netlist.json` が完全整合。`schematic.png` 目視監査で配線交差 0・文字重なり 0・極性/Pin 1 視認良好。（※Lite PCBA 時の BOM 除外管理および EN/ZH MPN 表記差は §5・§6 に記録） |
| **P2-07** | **下流地雷の明示抽出** | **`WARN`** | 原本 PDF・規格書から **7 件の下流 PCB/PCBA/メカ/UX 地雷** を抽出（§6 参照）。特に **① PBT 筐体 `+220℃, 10s max`（SMT リフロー／標準ウェーブ不可）× `Add into BOM=yes` 混入防止**、**② PDF Pin 1 番号無記載 ＆ 推奨穴径 `Φ1.00mm` vs 角ピン最大対角 `0.976mm`**、**③ ラッチ開脚幅 `~58mm`** を Phase 3/4/5 で必ず検証すること。 |

---

## 3. `CN0101` 全 20 ピン 1:1 突合表（`netlist.json` × `ADX-BUS-SPEC-v5.0` × `C9039` PDF）

- **対象部品**: `CN0101` / LCSC `C9039` / MPN `2.54-2*10P直牛角`（英名 `2.54-2*10PStraight Header`）/ Footprint `IDC-TH_HORNBUCKLE-2.54MM-20`
- **物理配列（PDF `2.54-2*NP` 20P ＆ `ADX-BUS-SPEC-v5.0` §2）**: 2 列×10 ピン、ピッチ `2.54 mm`、列間隔 `2.54 mm`、ピン端間距離 `B = 22.86 ± 0.2 mm`、標準ジグザグ交互採番（奇数 Row 1 / 偶数 Row 2）。

| Pin # | 列（物理） | `netlist.json` 実出力ネット | `ADX-BUS-SPEC-v5.0` (§3) 正本定義 | `sheet.json` ポート / フラグ | `schematic.png` 目視確認 | 判定 |
| :-: | :-: | :--- | :--- | :--- | :--- | :-: |
| **1** | Odd (Row 1) | `GND` | **GND** — Edge ESD / `P01` Guard ① | `FLAG:F_GND_CN_135` | 左上 Pin 1（赤角印あり）→ Pin 3/5 共通 `GND` | **PASS** |
| **2** | Even (Row 2) | `ADX_P01_AIN` | **P01 / AIN** — 0–3.3V Analog / GPIO | `PORT:P_ADX_P01_AIN` (`BI`) | 右上 Pin 2 → `ADX_P01_AIN` | **PASS** |
| **3** | Odd (Row 1) | `GND` | **GND** — `P01` Guard ② / `P02` Guard ① | `FLAG:F_GND_CN_135` | 左 Pin 3 → 赤ジャンクション結合 → `GND` | **PASS** |
| **4** | Even (Row 2) | `ADX_P02_EXTCLK` | **P02 / EXTCLK** — 3.3V Clock / PWM / GPIO | `PORT:P_ADX_P02_EXTCLK` (`BI`) | 右 Pin 4 → `ADX_P02_EXTCLK` | **PASS** |
| **5** | Odd (Row 1) | `GND` | **GND** — `P02` Guard ② / UART Guard | `FLAG:F_GND_CN_135` | 左 Pin 5 → Pin 1/3 共通線結合 → `GND` | **PASS** |
| **6** | Even (Row 2) | `ADX_P03_DE` | **P03 / UART_DE** — RS-485 DE (`XDIR`) / GPIO | `PORT:P_ADX_P03_DE` (`BI`) | 右 Pin 6 → `ADX_P03_DE` | **PASS** |
| **7** | Odd (Row 1) | `ADX_P04_TX` | **P04 / UART_TX** — Async TXD / GPIO | `PORT:P_ADX_P04_TX` (`BI`) | 左 Pin 7 → `ADX_P04_TX` | **PASS** |
| **8** | Even (Row 2) | `ADX_P05_RX` | **P05 / UART_RX** — Async RXD / LIN / GPIO | `PORT:P_ADX_P05_RX` (`BI`) | 右 Pin 8 → `ADX_P05_RX` | **PASS** |
| **9** | Odd (Row 1) | `ADX_P06_SCL` | **P06 / I2C_SCL** — 3.3V Open-Drain / GPIO | `PORT:P_ADX_P06_SCL` (`BI`) | 左 Pin 9 → 直線接続 → `ADX_P06_SCL` | **PASS** |
| **10** | Even (Row 2) | `ADX_P07_SDA` | **P07 / I2C_SDA** — 3.3V Open-Drain / GPIO | `PORT:P_ADX_P07_SDA` (`BI`) | 右 Pin 10 → 直線接続 → `ADX_P07_SDA` | **PASS** |
| **11** | Odd (Row 1) | `GND` | **GND** — Mid-bus Shield (I2C / SPI Boundary) | `FLAG:F_GND_CN_11` | 左 Pin 11 → `GND` | **PASS** |
| **12** | Even (Row 2) | `ADX_P08_CS` | **P08 / SPI_CS** — Active-LOW CS / GPIO | `PORT:P_ADX_P08_CS` (`BI`) | 右 Pin 12 → `ADX_P08_CS` | **PASS** |
| **13** | Odd (Row 1) | `ADX_P09_MOSI` | **P09 / SPI_MOSI** — SPI MOSI / GPIO | `PORT:P_ADX_P09_MOSI` (`BI`) | 左 Pin 13 → `ADX_P09_MOSI` | **PASS** |
| **14** | Even (Row 2) | `ADX_P10_MISO` | **P10 / SPI_MISO** — SPI MISO / GPIO | `PORT:P_ADX_P10_MISO` (`BI`) | 右 Pin 14 → `ADX_P10_MISO` | **PASS** |
| **15** | Odd (Row 1) | `ADX_P11_SCK` | **P11 / SPI_SCK** — SPI SCK / GPIO | `PORT:P_ADX_P11_SCK` (`BI`) | 左 Pin 15 → `ADX_P11_SCK` | **PASS** |
| **16** | Even (Row 2) | `GND` | **GND** — VBUS Short-Circuit Barrier Wall | `FLAG:F_GND_CN_16` | 右 Pin 16 → `GND` | **PASS** |
| **17** | Odd (Row 1) | `VBUS` | **VBUS** — 4.5–5.5V DC (2×2 Power Cluster) | `FLAG:F_VBUS_CN` | 左 Pin 17 → Pin 19 と結合 → `VBUS` | **PASS** |
| **18** | Even (Row 2) | `VBUS` | **VBUS** — 4.5–5.5V DC (2×2 Power Cluster) | `FLAG:F_VBUS_CN` | 右 Pin 18 → Pin 20 と結合 → `VBUS` | **PASS** |
| **19** | Odd (Row 1) | `VBUS` | **VBUS** — 4.5–5.5V DC (2×2 Power Cluster) | `FLAG:F_VBUS_CN` | 左 Pin 19 → 赤ジャンクション → `VBUS` | **PASS** |
| **20** | Even (Row 2) | `VBUS` | **VBUS** — 4.5–5.5V DC (2×2 Power Cluster) | `FLAG:F_VBUS_CN` | 右 Pin 20 → 赤ジャンクション → 下部経由 `VBUS` | **PASS** |

- **旧 `v4.x` 混入検査**: Pin 2 が旧 `S00 (OWD)` でなく `P01 (AIN)`、Pins 3・5 が `GND`、Pin 6 が `P03 (UART_DE)` であることを独立確認。**`v5.0` 100% 適合**。

---

## 4. 記名規約・電気定格・ディレーティング独立再計算

### 4.1 記名規約適合性（`pbp_naming_convention.md` v1.0）
- **ページフォルダ名**: `S01_BUS_IDC20P` — `S<PP>_<機能名>` 形式（部品リファレンス非混入、§5.1 **PASS**）。
- **親部品リファレンス**: `CN0101` — 正規表現 `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$` に完全一致。タグなし、`Prefix = CN`（§4 標準：`ADX-BUS IDC 20P` 例示一致）、`PP = 01`（`S01` 一致）、`EE = 01`（3M 親規約 §2.3 準拠、**PASS**）。
- **ネット名**: `GND`, `VBUS`, `ADX_P01_AIN`〜`ADX_P11_SCK` — 機能信号名主体・ページ番号/リファレンス非混入（§5.2 **PASS**）、`ADX-BUS-SPEC-v5.0` §5.4 の `ADX_P01`〜`ADX_P11` 接頭辞体系と整合。

### 4.2 一次 PDF（`C9039`）定格 ＆ 独立再計算結果

| パラメータ | 原本 PDF 記載値（`C9039`） | 本設計・規格条件（`ADX-BUS v5.0`） | 独立計算値・ディレーティング余裕 | 判定 |
| :--- | :--- | :--- | :--- | :-: |
| **定格電流** | `3 A AC/DC` / ピン | `VBUS`: `2.0〜3.0 A` 連続（4 ピン並列）<br>`GND`: 最大 `3.0 A` 帰還（5 ピン並列）<br>信号線: 3.3V LVCMOS（`< 20 mA`） | `VBUS`: 合計許容 `12.0 A` → 均等分担時 `0.75 A/pin`（**25% 負荷・4×余裕**）。2 倍偏流（1 ピンに 50% 集中）でも `1.5 A/pin`（**50%・2×余裕**）。<br>`GND`: 合計許容 `15.0 A` → 均等時 `0.60 A/pin`（**20%・5×余裕**）。 | **PASS** |
| **接触抵抗 ＆ 発熱** | `≤ 20 mΩ` / コンタクト | 最大連続電流 `I = 3.0 A` | `VBUS` 並列抵抗 $R_{\text{VBUS}} = 20/4 = 5.0\,\text{m}\Omega$ → $\Delta V = 15.0\,\text{mV}$、$P = 45.0\,\text{mW}$（$11.25\,\text{mW/pin}$）。<br>`GND` 並列抵抗 $R_{\text{GND}} = 20/5 = 4.0\,\text{m}\Omega$ → $\Delta V = 12.0\,\text{mV}$、$P = 36.0\,\text{mW}$（$7.20\,\text{mW/pin}$）。<br>**往復合計**: $\Delta V = 27.0\,\text{mV}$（5V の 0.54%）、総発熱 $81.0\,\text{mW}$（温度上昇無視可）。 | **PASS** |
| **耐電圧** | `550 V AC / Minute` | `VBUS` 最大 `5.5 V DC`（信号 `3.3 V`） | $550\,\text{V}_{\text{AC}} / 5.5\,\text{V}_{\text{DC}} = 100\times$（ピーク換算 $141\times$）。 | **PASS** |
| **絶縁抵抗** | `≥ 1000 MΩ` | `VBUS` 最大 `5.5 V DC` | 最大漏れ電流 $I_{\text{leak}} \le 5.5\,\text{V} / 1000\,\text{M}\Omega = 5.5\,\text{nA}$。 | **PASS** |
| **動作温度範囲** | `-55℃ 〜 +105℃` | 産業標準 `-40℃ 〜 +85℃` 目標 | 低温側 +15℃・高温側 +20℃ の余裕。筐体材 `PBT (Black) UL94V-0`、接点 `Brass / Gold plated`。 | **PASS** |
| **はんだ耐熱** | **`+220℃, 10s max`** | Bare=DNP / Lite PCBA=後付手はんだ | **鉛フリー SMT リフロー（245〜260℃）および標準ウェーブ不可**。製造工程分離必須（§6 申し送り①）。 | **NOTE** |

---

## 5. DRC・BOM・ネットリスト・`schematic.png` 視覚品質検証

1. **単体 SCH DRC（`drc.json`）**:
   - `strictPass`: `false`（合計 `11` 件、**すべて `type: "warn"` / `rule: "SHOWDANDLING"`**）。
   - `type: "error"`: **`0` 件**。`SHOWDANDLING` 以外の Warning: **`0` 件**。
   - 検出された 11 ネット（`$1N4, $1N5, $1N7, $1N8, $1N9, $1N10, $1N11, $1N12, $1N13, $1N14, $1N15`）は、`CN0101` の 11 本のクロスページ信号 NetPort（`ADX_P01_AIN`〜`ADX_P11_SCK`）に厳密 1:1 一致（多ピンネットである `GND` 5 ピンおよび `VBUS` 4 ピンには警告なし）。
   - Phase 3 全頁統合 DRC（`P3-01`）にて `strictPass: true`（`SHOWDANDLING == 0`）へ収束することを必須確認とする。
2. **ネットリスト照合（`netlist_verify.json` × `netlist.json`）**:
   - `ok: true`, `expectedNetCount: 13`, `actualNetCount: 13`, `errors: []`。全 20 ピンの帰属ネットは §3 の通り 100% 一致。
3. **BOM 整合（`bom.csv` × `sheet.json` × `netlist.json`）**:
   - `bom.csv` は `CN0101`（`Quantity = 1`, `Supplier Part = C9039`, `Footprint = IDC-TH_HORNBUCKLE-2.54MM-20`, `Manufacturer = BOOMELE(博穆精密)`, `Manufacturer Part = 2.54-2*10P直牛角`, `Supplier = LCSC`）の 1 行のみ。`NT*` 混入 0 件。
   - **軽微 NOTE**: `sheet.json` `pbp_meta.parent_mpn` は英訳 `"2.54-2*10PStraight Header"`、EasyEDA/LCSC 生成 `bom.csv` は `"2.54-2*10P直牛角"`（かつ `Value` 列空欄・`Comment` 列に MPN 出力）。同一 LCSC 品番 `C9039` であり発注支障なし。
4. **`schematic.png` 直接目視監査所見**:
   - **視認性・レイアウト**: `CN0101` を中央に配し、左側奇数ピン（`GND`, `ADX_P04_TX`, `ADX_P06_SCL`, `GND`, `ADX_P09_MOSI`, `ADX_P11_SCK`, `VBUS`）と右側偶数ピン（`ADX_P01_AIN`, `ADX_P02_EXTCLK`, `ADX_P03_DE`, `ADX_P05_RX`, `ADX_P07_SDA`, `ADX_P08_CS`, `ADX_P10_MISO`, `GND`, `VBUS`）が左右へ整然と扇状展開されている。
   - **配線品質**: **配線交差 0 箇所**、T 字接続点（Pins 1/3/5 共通 GND、Pins 17/19・18/20・下部 VBUS 幹線の計 5 箇所）に明瞭な赤ジャンクションドットあり。
   - **文字・極性**: `CN0101` リファレンス、Pin 1 赤角印、ピン番号 `1`〜`20`、下部属性（`2.54-2*10P直牛角` / `-55℃~+105℃` / `C9039` / `Extended Part`）、全 NetPort/NetFlag ラベル、設計注記 3 ブロック、右下のタイトルブロック（`Page: S01_BUS_IDC20P`, `2026-12-03`）のいずれにも**文字重なり・見切れ・誤読なし**。

---

## 6. 下流工程（Phase 3 / 4 / 5 / PCBA）への申し送り地雷（`P2-07`: `WARN`）

1. **[PCBA 耐熱・BOM 分離 — 最重要]** **PBT ハウジングはんだ耐熱限界 `+220℃, 10s max`**（PDF §2-2 / §3-1）:
   - 鉛フリー SMT リフロー（ピーク 245〜260℃）および標準ウェーブはんだ（250〜260℃）に投入すると熱変形する。
   - 現時点で `netlist.json` は `"Add into BOM": "yes"` であり `bom.csv` に含まれる。Bare Board は未実装（DNP）、**Lite PCBA（片面 SMT）発注時は製造用 SMT BOM から `CN0101` を確実に除外（DNP / Post-SMT Hand Solder）** し、SMT 後に温度管理された手はんだで後付けすること。
2. **[PCB フットプリント検証 — 重要]** **PDF 図面上の Pin 1 番号無記載 ＆ センターキー向き照合**:
   - 原本 PDF（`2.54-2*NP`）の `P.C.B Layout` にはピン番号が印字されていない（上面図の中央極性キー溝と「16PIN 以上のみ内側カ扣 2 箇所あり」注記のみ）。
   - Phase 3/4（`P3-04` / Pre-Place）にて `IDC-TH_HORNBUCKLE-2.54MM-20` の実パッド座標・Pin 1 角パッド・極性キー溝が `8858_formfactor.md` §3/§4.1（中心 `(44.0, 51.0) mm`、Pin 1 `(32.57, 49.73) mm`、奇数ピン下列、センターキー下向き `-Y`）と 100% 一致することを実パッド＆3D で検証すること。
3. **[PCB ドリル径クリアランス]** **角ピン `□0.64 ± 0.05 mm` 対 PDF 穴径 `Φ1.00 mm` vs 8858 規格 `Φ1.10 mm`**:
   - 角ピン最大対角寸法は $0.69\sqrt{2} = 0.976\,\text{mm}$ であり、PDF 推奨 `Φ1.00 mm` では JLCPCB PTH 公差（$\pm 0.08\,\text{mm}$）下限側で挿入干渉リスクがある。`8858_formfactor.md` §3 は `43 mil`（`1.10 mm`）を標準とするため、Phase 3/4/5 で実フットプリントのドリル径および環状リング幅を確認すること。
4. **[メカ干渉]** **イジェクトラッチ全開占有幅 `~58 mm` ＆ ピン足突出 `~1.9 mm`**:
   - 20P 本体長 `A = 44.46 ± 0.4 mm`、奥行 `8.0 mm`（底面 `7.4 mm`）、高さ `17.0 / 21.60 / 28.0 ± 1.0 mm`、リード足長 `3.50 ± 0.2 mm`（1.6 mm 基板で裏面へ約 `1.9 mm` 突出）。
   - ラッチ開脚時は幅約 `58 mm`（中心 `44.0 mm` に対し `X = 15.0〜73.0 mm`、`Y = 46.1〜55.9 mm`）へ張り出す。M3 コーナー禁止帯（`X = 11.0 / 77.0 mm`）とは `4.0 mm` クリアするが、開閉軌跡内へ背高部品・重要シルクを置かないこと。
5. **[PCB 電源・SI トポロジ]** **`VBUS` `2×2` 銅箔アイランド ＆ `GND` 連続ガード**:
   - `ADX-BUS-SPEC-v5.0` §4.1 必須要件として Pins 17–20（`VBUS`）を表裏層で連続ソリッド銅箔結合すること。Pins 1, 3, 5（`GND`）も連続 GND ベタで結び、Pin 16 `GND` 防火壁を維持すること。
   - 下流 Smart Zone への `VBUS` 細線分岐は必ず `NT*` Reducer Pad で分離すること（`One Net, One Rule`）。
6. **[UX シルク・安全]** **`ADX-BUS v5.0` 混挿防止シルク ＆ ユーザー逆給電注意**:
   - `v4.x` と物理嵌合可能だが Pins 3–6 で電気的非互換（短絡故障リスク）。G7 シルクにて **`ADX-BUS v5.0`**、`GPIO 3.3V / VBUS 5V (4.5~5.5V)`、Pin 1 識別を必ず印字すること。
   - また Prototype CARD のユニバーサル領域から外部 5V を `VBUS` へ無保護逆給電しない旨をドキュメント／シルクで注意喚起すること。
7. **[調達・信頼性 NOTE]** **Extended Part・金めっき厚未記載・在庫鮮度**:
   - `C9039` は JLCPCB `Extended Part`。PDF に金めっき厚・挿抜耐久回数の記載なし。また `parts_db/review_export.yaml` の `C9039` 在庫取得日時は `2026-11-29`（`jlcpcb_stock: 25943`）のため、Phase 3 BOM 3 点ロック（`P3-05`）時に最新在庫を再照合すること。

---

## 7. 独立監査サインオフ宣言（Independent Audit Sign-Off）

- **総合判定**: **`PASS WITH NOTES`**
- **項目集計**: **`FAIL: 0 / WARN: 1 / PASS: 6`**
- **ゲート判定**: **`CLEARED`**（Gate 1 通過許可）
- **サインオフ宣言**:
  本独立 Read-Only 監査 AI は、設計側の要約に一切依存せず、原本メーカー PDF（`C9039_2.54-2_10PStraight_Header.pdf`）、SSOT 規格（`ADX-BUS-SPEC-v5.0` / `8858_formfactor.md` / `pbp_naming_convention.md`）、実ディスク上の `sheet.json`・`netlist.json`・`netlist_verify.json`・`drc.json`・`bom.csv`・`placed_pins/S01_BUS_IDC20P.json`・`schematic.png` および SHA-256 ハッシュを直接検証した。その結果、ページ `S01_BUS_IDC20P` には電気・ピン配列・定格・記名・ネットリスト・視覚品質上の重大欠陥（`FAIL`）は **0 件** であることを確認した。§6 に明記した `P2-07`（`WARN`）の下流 PCB/PCBA 申し送り事項（特に `C9039` の `+220℃ 10s max` PBT 非リフロー耐性に伴う Lite PCBA BOM 分離管理、および Phase 3/4 でのフットプリント Pin 1・穴径・ラッチ開脚領域検証）を人間マネージャーが認知し下流ゲートへ引き継ぐことを条件として、本ページの凍結および Phase 3 進行を **`CLEARED`** と判定する。
