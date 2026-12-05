<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 9 (`9_release/`): VERSO-2 Rev1.0 製造出図・バイナリ凍結パッケージ

- **対象製品**: **VERSO-2 Rev1.0**（2 端子・`2.5 kVrms` USB ガルバニック絶縁・単電源 `+3.3 V`・リレーレス Android OTG スマートマルチメーター）
- **SSOT EasyEDA Pro プロジェクト**: `Sandbox_VERSO2_INTEGRATED` (`projectUuid: 7a1884297d56bfa50375fa962ca806d1ec3ea8e40f6619400dc00339d4762cc6`, `pcbUuid: 216eb9f9d47fb147`)
- **出図日時**: `2026-12-05T06:50:50Z` (JST `2026-12-05 15:50`)
- **出図スクリプト**: [run_g9_release.mjs](../scripts/run_g9_release.mjs)
- **上流承認**: [8_ux_silk/approval.md](../8_ux_silk/approval.md)（`Frozen` / `masafuro`）
- **独立バイナリ/DFM 監査**: [audit.md](audit.md) — **`VERDICT: PASS`（`PASS: 6 / WARN: 0 / FAIL: 0`）**

---

## 1. 製造・品質保証サマリ（All Gates Green）

| 検証項目 | 実測結果 | 判定 | 証跡 |
| :--- | :--- | :-: | :--- |
| **最終銅箔不変ハッシュ (`copper_lock_sha256`)** | `286f93525e6fa41958027910dfdebefb12268234435854957bdb730d4657e063`（G7 → G8 → G9 **100% 一致**） | **PASS** | [pcb_drc_report.json](pcb_drc_report.json) |
| **EasyEDA Pro 実機 Total Live PCB DRC** | `Total = 0`（`Conn = 0`, `Non-Conn = 0`） | **PASS** | [pcb_drc_report.json](pcb_drc_report.json) |
| **18 頁回路図ソース鮮度 (R9 Freshness)** | `18/18` `sheet.json` SHA-256 三者完全一致（`2_pages/` == `3_nets/` == `9_release/`） | **PASS** | [audit.md](audit.md) |
| **Reducer Pad (`NT*`) 6 項目監査 (`verify_reducer_pads.py`)** | `PASS = 6 / FAIL = 0`（BOM 混入 0・Clean CPL 124/124 一致・GTS/GTP 開口 0・GTL 3/3 橋接銅実在） | **PASS** | [reducer_pad_audit.json](reducer_pad_audit.json) |
| **4 層絶縁バリア (`Y=[22,28]`) & HV 保護 (`Y>80.5 mm`)** | 生 Gerber 全 4 層（`GTL, G1, G2, GBL`・未解析行 `0`）で `LEFT`/`RIGHT`/`PS_SLOT` 侵入 **`0/0/0`**、表裏外層ベタ `Y_max = 80.398 mm`（`Y > 80.5 mm` 領域 **`0`**） | **PASS** | [audit.md](audit.md) |
| **基板外形 (`GKO`) & ドリル (`PTH`/`NPTH`)** | 外形 **`64.00000 × 110.00001 mm`**、PTH `298` 穴（最小 `Ø0.30000 mm` JLCPCB 4 層無料帯・`288` ビア＋`10` THT）、NPTH `6` 穴（四隅 M2.5 `Ø2.70 mm` 4/4＋USB-C 位置決め 2） | **PASS** | [audit.md](audit.md) |
| **独立 Read-Only バイナリ/DFM 監査** | `PASS: 6 / WARN: 0 / FAIL: 0`（ZIP CRC 正常・`SHA256SUMS.txt` 4/4 一致・BOM/CPL 1:1 一致） | **PASS** | [audit.md](audit.md) |

---

## 2. JLCPCB 発注パッケージ一覧（`release_jlcpcb/`）

全 4 ファイルの暗号ハッシュは [SHA256SUMS.txt](release_jlcpcb/SHA256SUMS.txt) にて封印済みです。

| ファイル名 | 用途 | サイズ (Bytes) | SHA-256 |
| :--- | :--- | ---: | :--- |
| [VERSO2_Rev1_gerber.zip](release_jlcpcb/VERSO2_Rev1_gerber.zip) | JLCPCB 4 層 Gerber & Excellon Drill 一式（18 ファイル） | `302,305` | `e1ba57768ff582f817eab4e32a595a4a401f604a19d9d7c666ce2f2a4380031e` |
| [VERSO2_Rev1_bom_jlcpcb.csv](release_jlcpcb/VERSO2_Rev1_bom_jlcpcb.csv) | JLCPCB PCBA BOM（45 品番 / 124 実部品 / `NT*` 0 件） | `4,467` | `dea38c4433995f9175a0add2b3f1d230091b3c95daa3783e861f7da07b5d3d7a` |
| [VERSO2_Rev1_cpl_jlcpcb.csv](release_jlcpcb/VERSO2_Rev1_cpl_jlcpcb.csv) | JLCPCB PCBA Clean CPL（`NT*` 3 点除外済・124 行 1:1 一致・Top 面のみ） | `21,320` | `4ec7dc99f63bf0c27bad0b03590e3086e98686b5fa5763ce91faac8550447f38` |
| [Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro](release_jlcpcb/Sandbox_VERSO2_INTEGRATED_Rev1.0_final.epro) | EasyEDA Pro 完全プロジェクトアーカイブ（SCH 18 頁＋PCB 最終版） | `522,054` | `2d379c97e8539aa6413b6b40e6012bae3c640d75e73298fadac7bf118378a404` |

---

## 3. JLCPCB 発注時の推奨チェックアウト設定

### 3.1 PCB 製造設定（PCB Fabrication）

| パラメータ | 指定値 | 備考 |
| :--- | :--- | :--- |
| **Gerber File** | `VERSO2_Rev1_gerber.zip` | 外形 `64.0 × 110.0 mm` 自動認識 |
| **Base Material** | FR-4 | 標準 TG155（4 層標準） |
| **Layers** | **4** | `L1: Top / L2: GND / L3: Power+Sig / L4: Bottom` |
| **PCB Thickness** | **1.6 mm** | — |
| **Layer Stackup / Impedance** | **`JLC04161H-7628`** | USB `90Ω` 差動ペア設計基準スタックアップ（必要に応じ Impedance Control 指定可） |
| **Outer / Inner Copper Weight** | `1 oz` / `0.5 oz` | JLCPCB 4 層標準 |
| **Surface Finish** | **ENIG-RoHS**（推奨）または **LeadFree HASL** | `QFN-60` (`RP2354A`)・`TSSOP-20` (`ADS131M04`)・USB-C の実装平坦性重視なら ENIG 推奨 |
| **PCB Color / Silkscreen** | Green / White（または任意色・白シルク） | 絶縁バリア帯・極性表記の視認性重視 |
| **Remove Order Number** | **Specify a location**（推奨・無料） | Bottom シルク左下の白枠 **`JLCJLCJLCJLC`** 内にオーダー番号を隔離配置 |
| **Via Covering** | **Tented**（または **Epoxy Filled & Capped**） | 最小ドリル `0.30 mm` につき無料標準帯で製造可能 |

### 3.2 PCBA 実装設定（PCB Assembly）

| パラメータ | 指定値 | 備考 |
| :--- | :--- | :--- |
| **PCBA Type** | **Standard**（THT 2 部品含む場合）または **Economic**（SMD のみ依頼＋THT 手実装） | 全 `124` 部品中 **`122` 点が Top SMD**、**`2` 点が Top THT**（`PS0501` `B0505S-1WR3`、`J1201` `KF301-5.0-2P`） |
| **Assembly Side** | **Top Side Only** | CPL 全 124/124 行が `Layer = T`（Bottom 実装部品なし） |
| **BOM File** | `VERSO2_Rev1_bom_jlcpcb.csv` | 全 45/45 品番に検証済み LCSC 品番 (`C...`) 付与済み |
| **CPL File** | `VERSO2_Rev1_cpl_jlcpcb.csv` | 必ず `raw/` ではなく `release_jlcpcb/` 内の Clean CPL をアップロードすること |
| **3D 実装プレビュー確認** | 発注前に JLCPCB PCBA Viewer で回転角目視確認 | 特に `U0801` (`RP2354A`), `U1101` (`ADS131M04`), `U0401` (`ADUM3160`), `J0101` (USB-C), `J1201` (外向き端子口), `PS0501` (Pin 1 南側) |

---

## 4. 次工程（Gate 10：`10_bringup/`）実機受入クイック指針

基板到着後の初回火入れ前に、以下の順序で安全受入検証を行ってください（詳細は [8_ux_silk/USER_GUIDE.md](../8_ux_silk/USER_GUIDE.md) 参照）：

1. **無通電・絶縁導通確認**：`GND_OTG` (`TP01`) ↔ `GND_ISO` (`TP02` / `J1201 COM`) 間が完全開放（`OL` / `> 20 MΩ`）であることをテスター確認。
2. **OTG 初回通電・消費電流確認**：電流制限付き 5V 電源または USB 電流計経由で `J0101` に給電し、無負荷時 `~80 mA` 前後、`TP03` (`5V_OTG ≈ 5.0V`)、`TP04` (`5V_ISO ≈ 5.0V`)、`TP05` (`3V3_DIG ≈ 3.30V`)、`TP06` (`3V3_ANA ≈ 3.30V`) を確認。
3. **SWD / BOOTSEL 書き込み確認**：`SW1001` (`BOOTSEL`) 押下起動または `TP09/TP10/TP11` (`SWD`) 経由で `RP2354A` へ `VERSO-2` ファームウェアを書き込み、Android OTG アプリ（Phase 1 疎通済）との通信を確認。
4. **計測 AFE ＆ 1 点校正**：`J1201` (`BLK COM(-)` / `RED V/OHM(+)`) に基準電圧（`±10V`, `±60V` SELV 範囲内）および基準抵抗を印加し、DCV / ACV / Ω / 導通 / ダイオード測定と 1 点校正を実施。

---

## 5. 補助証跡ファイル一覧（`9_release/`）

- [audit.md](audit.md) — 独立 Read-Only バイナリ/DFM 監査報告書（`VERDICT: PASS`, `PASS: 6 / WARN: 0 / FAIL: 0`）
- [pcb_drc_report.json](pcb_drc_report.json) — 18 頁鮮度・銅箔ロック・Live DRC 0・出力ハッシュ記録
- [reducer_pad_audit.json](reducer_pad_audit.json) — `verify_reducer_pads.py` 全 6 項目 PASS 機械監査結果
- [sync_report.json](sync_report.json) — `sync_reducer_pads.mjs` 最終同期レポート（3/3 橋接銅永続化）
- [release_jlcpcb/SHA256SUMS.txt](release_jlcpcb/SHA256SUMS.txt) — 製造パッケージ 4 ファイル SHA-256 マニフェスト
