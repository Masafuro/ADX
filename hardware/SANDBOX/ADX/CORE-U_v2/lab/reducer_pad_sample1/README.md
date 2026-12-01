<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Reducer Pad Sample 1 — `S08_SENSE_TP181A2`（真の `1 Net = 1 Rule` 実証サンプル）

- **ディレクトリ**: `hardware/SANDBOX/ADX/CORE-U_v2/lab/reducer_pad_sample1/`
- **EasyEDA Pro プロジェクト（GUI で直接開いて確認可能）**:
  - `C:/Users/apa22/Documents/EasyEDA-Pro/projects/Sandbox_Lab_ReducerPad_Sample1.eprj3`（[project_ref.json](project_ref.json)）
- **モデル題材**: `2_pages/S08_SENSE_TP181A2`（`R201` `10mΩ` シャント＋`U201` `TP181A2-CR`＋`R202/R203/C202` 電圧分圧）をベースに、**配管工事の異径接手（Reducer Pad）** `NT201`・`NT202`・`NT203` を組み込んだ 1 ページ完結＋PCB 実配線＋Gerber 検証サンプル。

---

## 1. 回路図（`schematic.png`）— ネットの分岐と切り替え地点を明示

![Reducer Pad Sample 1 Schematic](schematic.png)

- **`NT201`（`REDUCER 1.5->0.2mm / BOM=No`）**：`VBUS_EFUSE`（2A 幹線）→ **`VBUS_EFUSE_SNS`**（35µA ケルビン支線 → `U201.4 IN+`）
- **`NT202`（`REDUCER 1.5->0.2mm / BOM=No`）**：`VBUS_PROT`（2A 幹線）→ **`VBUS_PROT_SNS`**（35µA ケルビン支線 → `U201.5 IN-`）
- **`NT203`（`REDUCER 1.5->0.25mm / BOM=No`）**：`VBUS_PROT`（2A 幹線）→ **`VBUS_PROT_DIV`**（電圧分圧支線 → `R202.1`）

---

## 2. PCB 実配線（`pcb.png`）— 非対称レジスト被覆パッド ＋ 台形橋接銅

![Reducer Pad Sample 1 PCB](pcb.png)

- **視覚的に一目瞭然な異径接手構造**：
  - `R201`（1206 `10mΩ` シャント）から出た **`1.50 mm` 太線（`POWER_2A`）** が、`NT201`・`NT202`・`NT203` の **台形銅箔（`isBridgingCopper = true`）** を通じて滑らかに絞り込まれ、対称な **`0.20 mm` ケルビン線（`KELVIN_SNS`）** として `U201`（SC-70-6）の Pin 4/5 へ、また **`0.25 mm` 支線（`POWER_BRANCH`）** として `R202`（0603）へ入る。
  - `NT201`〜`NT203` は `Add into BOM = No` のため EasyEDA 上で自動的に **`NC ×`（非実装）** 表示され、かつパッド自体は **ソルダーマスク開口なし・ペーストマスクなし（緑レジスト完全被覆）** に変換済。

---

## 3. 全自動検証結果（SCH / BOM / PCB DRC / Negative Control / Gerber）

| 検証項目 | 結果 | 証跡ファイル |
| :--- | :---: | :--- |
| **SCH DRC** | Error 0 / Float 0 / `ATTRMATCHCODE` 0（単独頁 `VBUS_ISENSE` 境界ポート `SHOWDANDLING` 1 件のみ） | [sch_drc.json](sch_drc.json) |
| **BOM 出力** | **6 点のみ出力**（`C201, C202, R201, R202, R203, U201`）。**`NT201`/`NT202`/`NT203` は完全除外（部品費 `\$0`・Extended 費 `\$0`）** | [bom.csv](bom.csv) |
| **PCB 厳格 `1 Net = 1 Rule`** | `POWER_2A`（`VBUS_EFUSE`/`VBUS_PROT`）を **`min = 1.20 mm`（妥協ゼロ！）** に設定しつつ、**PCB DRC エラー `0 件`**（Clearance 0 / Physical 0 / Short 0 / Connection 0） | [pcb_drc.json](pcb_drc.json) |
| **負の対照テスト（規則強制の実証）** | `VBUS_EFUSE` へ違法な `0.20 mm` (`7.9 mil`) 配線を仮引き → EasyEDA DRC が即座に **`Physical Error (TRK_POWER_2A: shouldBe 47.2~118.1mil)`** を発報（その後削除済） | [pcb_drc.json](pcb_drc.json) |
| **Gerber TopLayer (`.GTL`)** | 3 箇所の台形橋接銅ポリゴン（`G36*` × 3）が連続銅箔として正常出力 | [gerber_verify.json](gerber_verify.json) / [sample1_gerber.zip](sample1_gerber.zip) |
| **Gerber TopSolderMask (`.GTS`)** | ソルダーマスク開口 **`16 箇所`＝実部品 6 点のパッド数と完全一致**（`NT201`〜`NT203` の 6 パッドは **開口ゼロ＝レジスト完全被覆**） | [gerber_verify.json](gerber_verify.json) |

---

## 4. NetClass 割当（真の `1 Net = 1 Rule`）

| NetClass | 対象ネット | 線幅 `min / def / max` | Track 離隔 / Pad 下限 |
| :--- | :--- | :---: | :---: |
| **`POWER_2A`** | `VBUS_EFUSE`, `VBUS_PROT` | **`1.20` / `1.50` / `3.00 mm`** | `0.25 mm` / `0.15 mm` |
| **`KELVIN_SNS`** | `VBUS_EFUSE_SNS`, `VBUS_PROT_SNS` | `0.15` / `0.20` / `0.30 mm` | `0.25 mm` / `0.15 mm` |
| **`POWER_BRANCH`** | `VBUS_PROT_DIV` | `0.20` / `0.25` / `0.50 mm` | `0.20 mm` / `0.15 mm` |
| **`ANALOG_SENSE`** | `VBUS_ISENSE`, `VBUS_VSENSE` | `0.18` / `0.25` / `0.50 mm` | `0.30 mm` / `0.15 mm` |
| **`POWER_LOGIC`** | `3V3` | `0.20` / `0.40` / `1.50 mm` | `0.20 mm` / `0.15 mm` |
| **`GND_PLANE`** | `GND` | `0.20` / `0.50` / `3.00 mm` | `0.20 mm` / `0.15 mm` |

---

## 5. 再現スクリプト
- [build_sample1.mjs](build_sample1.mjs)（`node build_sample1.mjs` 1 コマンドで全自動再現可能）
