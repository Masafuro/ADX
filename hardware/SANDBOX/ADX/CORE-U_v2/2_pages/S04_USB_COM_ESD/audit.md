<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立データシート監査レポート: `S04_USB_COM_ESD`

- **対象プロジェクト**: ADX CORE-U v2 (PBP / 3M Parent)
- **対象ページ**: `S04_USB_COM_ESD`（USB-COM ESD 保護回路）
- **Parent 部品**: `U401` — TECH PUBLIC `USBLC6-2SC6`（LCSC: `C2827654`, SOT-23-6）
- **構成部品数**: 2 点（`U401` + `C401` YAGEO `CC0603KRX7R9BB104` / `C14663`）
- **監査日**: 2026-11-30
- **監査手法**: 別コンテキスト `research` サブエージェント（`eaf67b51-2432-4085-9e99-07c57ef702e0`）による一次資料のみの独立・対立的監査
- **一次根拠資料**:
  - CAD 出力: `S04_USB_COM_ESD/{netlist.json, netlist_verify.json, bom.csv, drc.json, sheet.json, schematic.png}`
  - メーカー原本データシート:
    - `C2827654_USBLC6-2SC6.pdf`（TECH PUBLIC, 全 4 ページ）
    - `C14663_CC0603KRX7R9BB104.pdf`（YAGEO X7R MLCC Product Specification V.26, Nov. 19, 2024, 全 29 ページ）
    - `C2826608_CH342K.pdf`（WCH CH342 手冊 Ver.1E, 全 8 ページ — 下流 IC 定格照合用）
  - システム仕様・Frozen 隣接シート: `rev6/spec.md` (v0.6), `S02_USB_CH342K/sheet.json` (Frozen), `S03_USB_COM_16P/sheet.json` (Frozen)

---

## 総合判定（Overall Verdict）

> **PASS WITH NOTES（Freeze 可 — 回路図修正不要）**

- **FAIL**: **0 件**
- **WARN**: **1 件**（`USB_COM_VBUS` 直結に伴う >6V 規格外 AC アダプタ誤挿し耐性なし — PC 5V 専用設計の前提条件として明示）
- **NOTE**: **5 件**（クランプ電圧・TLP 未記載と PCB 配置依存、`CJ` 測定条件、`1↔6`/`3↔4` 単一ネットの PCB スルー配線遵守、`S05` 含めた VBUS 容量管理および `spec.md` v0.6 との記述同期、`Fig.3` 高温時パルス電力ディレーティング）
- **OK**: 全 6 ピン照合・電気/ESD 保護設計・3 Mode 熱定格（Mode 1 `+85℃` に対し **`+40℃` 動作マージン**）・BOM/DRC/Netlist/外観/フットプリント・隣接 Frozen シート（`S02`/`S03`）との整合性をすべて確認完了。

---

## 1. ピン単位照合表（Pin-by-Pin Verification）

### 1.1 `U401`: TECH PUBLIC `USBLC6-2SC6` (`C2827654`, SOT-23-6, Marking: `UL26`)

出典: `C2827654_USBLC6-2SC6.pdf` p.1「Dimensions and Pin Configuration」および p.4「Outline Drawing - SOT23-6」vs `netlist.json` / `netlist_verify.json` / `sheet.json`。

| Pin | データシート名称 (p.1) | 内部回路構造 (p.1) | `netlist.json` シンボル名 | 実配線ネット (`netlist.json`) | `sheet.json` 接続先 | 判定 |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: |
| **1** | `I/O1` | Pin 6 と内部短絡。`GND`→`I/O1`→`VBUS` ステアリングダイオード | `IO1` | `USB_COM_DP` | `PORT:P_USB_COM_DP`, `U401.6` | **OK** |
| **2** | `GND` | 基準接地（内部 TVS アノード / 下側ステアリングダイオードアノード） | `GND` | `GND` | `C401.2` (`F_GND_U401`) | **OK** |
| **3** | `I/O2` | Pin 4 と内部短絡。`GND`→`I/O2`→`VBUS` ステアリングダイオード | `IO2` | `USB_COM_DN` | `PORT:P_USB_COM_DN`, `U401.4` | **OK** |
| **4** | `I/O2` | Pin 3 と内部短絡（スルー配線用対向ピン） | `IO2` | `USB_COM_DN` | `PORT:P_USB_COM_DN`, `U401.3` | **OK** |
| **5** | `VBUS` | 内部単方向 TVS カソード / 上側ステアリングダイオードカソード | `VBUS` | `USB_COM_VBUS` | `PORT:P_USB_COM_VBUS`, `C401.1` | **OK** |
| **6** | `I/O1` | Pin 1 と内部短絡（スルー配線用対向ピン） | `IO1` | `USB_COM_DP` | `PORT:P_USB_COM_DP`, `U401.1` | **OK** |

### 1.2 `C401`: YAGEO `CC0603KRX7R9BB104` (`C14663`, 0603, 100nF ±10% 50V X7R)

| Pin | 部品極性 | 実配線ネット (`netlist.json`) | `sheet.json` 接続先 | 判定 |
| :---: | :--- | :--- | :--- | :---: |
| **1** | 無極性 (MLCC) | `USB_COM_VBUS` | `PORT:P_USB_COM_VBUS`, `U401.5` | **OK** |
| **2** | 無極性 (MLCC) | `GND` | `U401.2` (`F_GND_C401`) | **OK** |

---

## 2. 監査所見（Findings: 一次資料引用付き）

| ID | 区分 | 領域 | 概要および技術的評価（一次根拠） |
| :--- | :---: | :--- | :--- |
| **F-01** | **WARN** | 電気・過電圧境界 | **`U401` Pin 5 (`VBUS`) の `USB_COM_VBUS` 直結と `VRWM = 5 V` / `VBR = 6 V min` マージン**: `USBLC6-2SC6` p.2 (`VRWM = 5 V max`, `VBR = 6 V min @ 1mA`, `IR = 0.08 µA max @ 5V`)。PC 5V USB（`4.75–5.25V`、最悪 `5.5V`）では `-20℃` 低温時の `VBR` 低下を考慮してもアバランシェ導通せず安全。一方、6V 超の規格外 AC アダプタ誤挿し時は連続クランプで熱破壊する（PC 5V 専用・12V 保護対象外の設計境界のため FAIL ではないが、**`USB-COM (PC 5V ONLY)` シルク表記**を推奨）。 |
| **F-02** | **NOTE** | ESD クランプ協調 | **クランプ電圧 `VC` と下流 `CH342K` (`S02`) / `C401` 耐圧の協調**: IEC 61000-4-2 `±30 kV` (Air/Contact)、EFT `40 A`、Surge `Ppk = 150 W / Ipp = 6 A`、`VC = 11 V max @ 1A` / `12 V typ @ 6A`（`6A` Max および TLP 曲線は非公開）。下流 `CH342K` は `UD+`/`UD-` 外付け抵抗禁止だが内部 `5 kV min / 6 kV typ` (HBM) ESD セルを内蔵しており、`U401` + `C401` を `J401` 直近へ配置することで実用的保護が成立する。`C401` (`50 V DC`, Voltage Proof `125 V`) は 4 倍以上の耐圧マージンあり。 |
| **F-03** | **NOTE** | 信号品質 (`CJ`) | **接合容量 `CJ` 測定条件**: p.2 の `CJ = 0.35 pF typ / 0.5 pF max` は `IO to IO` 条件のため、対 GND 単線容量は `~0.7 pF typ / ~1.0 pF max` 相当。USB 2.0 Full-Speed (12 Mbps) に対しては事実上無影響。 |
| **F-04** | **OK** | `C401` 定格・VBUS 総容量 | `CC0603KRX7R9BB104`（`50 V X7R ±10%`, `125℃/1000h/100V` 耐久）を `5V`（定格比 10%）で使用するため DC バイアス低下は `< 5%`。VBUS 総容量は `S02 (1 µF)` + `S04 (100 nF)` = **`1.1 µF << 10 µF`**（USB 2.0 突入電流規格完全適合）。 |
| **F-05** | **OK** | 3 Mode 熱定格 | `U401` (`TJ = -55~+125℃`, `Tstg = -55~+150℃`)・`C401` (`-55~+125℃`) ともに Mode 1 (`-40~+85℃`) に対し **`+40℃` 動作マージン**（必須 `+20℃` ディレーティング大幅クリア）。補足(`NOTE`): p.3 Fig.3 より `TA > 25℃` で `Ppk` は直線ディレーティング（`55℃: ~76%`, `85℃: ~52%`, `125℃: 20%`）。 |
| **F-06** | **NOTE** | PCB 配線制約 | `U401.1`/`6` (`USB_COM_DP`) および `U401.3`/`4` (`USB_COM_DN`) は単一ネット表現のため、PCB CAD が自動的にスルー配線を強制しない。レイアウト時に必ず手動で `J401 → Pin 1 → Pin 6 → U402`（および `3 → 4`）の貫通ルーティングを徹底すること。 |
| **F-07** | **NOTE** | 仕様書同期・下流 `S05` | Frozen `S02`/`S03` と 100% 整合。`rev6/spec.md` v0.6 の旧ブロック図記述との同期更新を推奨。下流 `S05` 側で VBUS へ大容量コンデンサを追加しないこと。 |

---

## 3. BOM / DRC / ネットリスト / 外観 / フットプリント監査結果

- **BOM 照合**: `C401` (`CC0603KRX7R9BB104` / `C14663`, `C0603`, Basic) + `U401` (`USBLC6-2SC6` / `C2827654`, `SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL`, Extended) — `bom.csv` / `sheet.json` / `netlist.json` 100% 一致（**OK**）。
- **DRC ＆ ネットリスト**: `drc.json` **`strictPass = true`**, `verbose = []`（0 エラー・0 警告・0 浮きピン）。`netlist_verify.json` **`ok = true`**（4/4 ネット完全一致）。
- **外観検査 (`schematic.png`)**: 配線交差 **0 箇所**、文字重なり **0 箇所**、NetPort・ジャンクションドット・定格属性すべて鮮明（**OK**）。
- **フットプリント照合**: `SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BL` vs データシート p.4（`D=2.90 nom`, `E1=1.60 nom`, `E=2.80 BSC`, `e=0.95 BSC`）完全一致。`C0603` vs YAGEO `DA` (`1.6×0.8×0.8mm`) 完全一致（**OK**）。

---

## 4. ページ間インターフェース整合性

| ネット名 | Frozen `S03_USB_COM_16P` | **`S04_USB_COM_ESD`** | Frozen `S02_USB_CH342K` | 整合判定 |
| :--- | :--- | :--- | :--- | :---: |
| `USB_COM_VBUS` | `P_USB_COM_VBUS` (`OUT`) | `P_USB_COM_VBUS` (`IN`) | `P_USB_COM_VBUS` (`IN`) | **OK** |
| `USB_COM_DP` | `P_USB_COM_DP` (`BI`) | `P_USB_COM_DP` (`BI`) | `P_USB_COM_DP` (`BI`) | **OK** |
| `USB_COM_DN` | `P_USB_COM_DN` (`BI`) | `P_USB_COM_DN` (`BI`) | `P_USB_COM_DN` (`BI`) | **OK** |
| `GND` | Global `GND` | Global `GND` | Global `GND` | **OK** |

---

## 5. PCB レイアウト ＆ 後続シート引継ぎ事項

1. **最優先・直近配置**: `U401` は `J401` (`S03`) 差動出口直近（`≤ 5 mm` 以内、かつ `J401`–`U402` 間）に配置。
2. **直通スルー配線（スタブ厳禁）**: `J401.A6/B6 → U401.1 → U401.6 → U402.1` および `J401.A7/B7 → U401.3 → U401.4 → U402.2` を 90Ω 差動ペアで貫通配線（直列抵抗なし）。
3. **低インダクタンス GND ＆ `C401` 局所配置**: `U401.2 (GND)` 直近へ低インダクタンス GND ビア、`C401 (100nF)` は `U401.5`–`U401.2` の最短ループ（`≤ 2–3 mm`）に配置。
4. **誤挿し防止シルク**: `J401` 近傍へ `USB-COM (PC 5V ONLY)` を明記推奨（F-01）。
5. **後続 `S05` 連携**: VBUS 総容量 `1.1 µF << 10 µF` を維持すること。
