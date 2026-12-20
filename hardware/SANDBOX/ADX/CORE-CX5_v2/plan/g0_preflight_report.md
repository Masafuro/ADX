<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 0（G0）プリフライト検証レポート — ADX CORE-CX5 v2

- **実施日**: 2026-12-20
- **対象**: `hardware/SANDBOX/ADX/CORE-CX5_v2/`
- **状態**: **`APPROVED / FROZEN`（アクティブ 21/21 部品棚・原本 PDF・EasyEDA ライブ実測完了 — G0 凍結）**

---

## 1. 環境プリフライト結果

| # | プリフライト項目 | 結果 | 詳細・証跡 |
| :-: | :--- | :---: | :--- |
| **1** | 正本コンセプト書 | **PASS** | [`hardware/CORE-CX5/rev2/concept.md`](../../../../CORE-CX5/rev2/concept.md)（DRAFT 作成済） |
| **2** | ANDON v0.5 ディレクトリ ＆ 計画書 | **PASS** | `1_architecture/`〜`9_release/`、`plan/development_plan.md`、`plan/freeze_ledger.md` 作成済 |
| **3** | EasyEDA Pro MCP Bridge (`127.0.0.1:3030`) | **PASS** | `agent/easyeda/ubuntu/check_bridge.sh` **4/4 ALL PASS**（`EasyEDA Pro v4.1.105.0339a6cd`、`/mcp` 応答・3 ツール確認済） |
| **4** | 共通 `ADX Reducer Pad` ライブラリ | **PASS** | `hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz` 存在確認済 |
| **5** | 部品棚 CLI ツール群 | **PASS** | `hardware/SANDBOX/ADX/CORE-U/tools/parts_db.py`、`jlcpcb_part_fetch.py`、`probe_easyeda_part.mjs` 存在確認済 |
| **6** | プロジェクト専用部品棚（`parts_db/parts.sqlite`） | **PASS** | 全 **22 品番（アクティブ 21、`C221002` は `deprecated`）**。SHA-256 先頭 16: `fb48765cd625337a` |
| **7** | 原本メーカー PDF ＆ EasyEDA ピン/フットプリント実測 | **PASS** | PDF キャッシュ **22/22**・EasyEDA 実測 (`uuid`+`pins`+`pad_bbox`+3D) **22/22**。`export-review` 重大異常 **0**（[`review_export.yaml`](../parts_db/review_export.yaml), `87c1bb7970a2bf38`） |
| **8** | G0 主要部品・誤記検疫・全設計判断 | **PASS** | `SY6280AAAC`・`ME6211`・`C9144`・`C2905435`・`USBLC6 Pin 5` 案 A・`BOOT`×2（`RESET` 廃止）・`CH32X035` 誤記是正を全確定 |

---

## 2. 部品棚（`parts_db/parts.sqlite`）構築予定リスト

### 2.1 既存検証済み DB からそのまま流用できる候補

*(出典: `CORE-U/parts_db/parts.sqlite` / `Prototype_CARD/parts_db/parts.sqlite`)*

| 役割 | LCSC ID | 型番 / パッケージ | 備考 |
| :--- | :---: | :--- | :--- |
| 通信用 Type-C (16P) | `C36936538` | `UC09-0B16F00P11` (SMD) | `CORE-U` 検証済 |
| 電源用 Type-C (6P) | `C52711237` | `HH 6P TYPE-C (Y026X)` (SMD) | `CORE-U` 検証済 |
| USB ESD 保護 | `C2827654` | `USBLC6-2SC6` (SOT-23-6) | `CORE-U` 検証済 |
| 電源 TVS（要確認） | `C178259` | `SMF12A` (SOD-123FL) | `CORE-U` 検証済 |
| 3.3V LDO（上位案） | `C89347` | `TPS70933DBVR` (SOT-23-5) | 30V 耐圧・150mA。**爆安案（`AMS1117-3.3` 等 Basic LDO）と比較予定** |
| LED（Basic） | `C2297` / `C2296` | `KT-0805G` / `KT-0805Y` (0805) | `Prototype_CARD` 検証済・JLCPCB Basic |
| MLCC Basic 群 | `C14663`, `C28323`, `C29823` | 100nF (0603), 1uF (0805), 4.7uF (1206) | `CORE-U` 検証済・JLCPCB Basic |
| 抵抗 Basic 群 | `C23186`, `C25804`, `C21190`, `C4190` | 5.1kΩ, 10kΩ, 1kΩ, 2.2kΩ (0603) | `CORE-U` 検証済・JLCPCB Basic（`ISET` 用抵抗のみ追加要） |

### 2.2 ライブ照会・データシート検疫済みの新規主要部品

| 役割 | 確定 LCSC / 型番 | 在庫 / 100個単価 | 検疫結果・注意点 |
| :--- | :--- | :---: | :--- |
| **メイン MCU** | `C7437027` (`CH32X035G8U6`, QFN-28) | **4,560** / `\$0.3094` | 非 5V トレラント (`VIN ≤ VDD+0.3V`)、**QFN-28 は `RST` 不在**、USB/PD 時 `VDD 3.0–5.3V`、48MHz 全 ON `4.2mA`、注3ロット制約 (`ADC ch3/7/11/15`・I2C) 確認済 |
| **20P Right-Angle IDC** | **`C9144` (`2.54-2*10PBent Header`)** | **9,003** / `\$0.1761` | **確定採用（Box Header）**。`min_buy=1`, `3A`, `-55〜+105℃`, `W=33.02`, `H=9.0`, リード `3.2mm`。**`C221002` と全 20 ピン座標 0.000mm 一致**（`C221002` は `deprecated`）。G4 で 3D キー溝向き最終目視 |
| **`1×4P` SDI ピンヘッダ** | **`C2905435` (`KH-2.54PH180-1X4P-L11.5`)** | **25,012** / `\$0.0311` | **確定採用（OSP 対策）**。ストレート `2.54mm 1×4P`（`3V3/GND/SWDIO/SWCLK`）、3D 有 |
| **`5V / 2A` 電源スイッチ** | **`C207620` (`SY6280AAAC`, SOT-23-5)** | **56,810** / `\$0.0681` | **確定採用**。`2.4–5.5V`, 連続 `2A`, `63mΩ`, Active High `EN`, 逆流阻止・出力放電完備（旧案 `CH217K` `C7462749` は在庫 0・ディスコンのため不採用） |
| **3.3V LDO** | **`C82942` (`ME6211C33M5G-N`, SOT-23-5)** | **193,020** / `\$0.0421` | **確定採用（最安挑戦）**。`3.3V/500mA`, `120mV@100mA`。入力定格 `6V`（スパイク留意） |
| **タクト SW × 2** | **`C720474` (`TS-1086EV-AR03526`)** | **3,026** / `\$0.0556` | 前面サイド押し（**`UF2 BOOT` (`PC0`) ＋ `ROM ISP BOOT` (`PC17`)** の 2 個）。EasyEDA 5 SCH / 7 PCB（4/5 固定タブ）、3D 有 |
| **スライド SW × 1** | **`C431540` (`MSK12C02`)** | **231,437** / `\$0.0411` | 前面サイドスライド（`POW_SW` → `SY6280AAAC EN` 制御）。EasyEDA 4 SCH / 7 PCB（4 固定タブ）、3D 有 |
| **`10µF` MLCC (Basic)** | **`C15850` (`CL21A106KAYNNNE`, 0805)** | **8.7M+** / `\$0.0220` | `SY6280AAAC` 推奨 IN/OUT 各 `10µF`（25V X5R・JLCPCB Basic） |
| **`ISET` 抵抗 (Basic)** | **`C22978` (`0603WAF3301T5E`, 0603)** | **3.5M+** / `\$0.0019` | `3.3kΩ 1%` → `SY6280AAAC I_LIM = 6800/3300 = 2.06A` typ（±25%、JLCPCB Basic） |

### 2.3 `export-review` 軽微メモ（重大異常 0 件）

- `low_jlcpcb_stock`: `C221002` (`477`), `C720474` (`3,026`), `C7437027` (`4,560`) — 試作・初期ロットには十分、量産時は監視。
- `missing_temp_range`: `C15850` — JLCPCB 属性欄未記載（X5R 一般値 `-55〜+85℃`、民生グレード適合）。
- **EasyEDA 実測ピン重要メモ**:
  - `C7437027 (CH32X035G8U6)`: **EPAD のピン番号は EasyEDA 上 `29` (`GND`)**（データシート上は `0`）。
  - `C207620 (SY6280AAAC)`: `1=OUT, 2=GND, 3=ISET, 4=EN, 5=IN`（原本一致）。
  - `C82942 (ME6211C33M5G-N)`: `1=VIN, 2=VSS, 3=CE(Active-HIGH), 4=NC, 5=VOUT`（原本一致）。
