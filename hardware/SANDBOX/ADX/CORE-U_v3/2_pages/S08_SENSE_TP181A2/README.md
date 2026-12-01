<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S08_SENSE_TP181A2` — 電流・電圧監視（4 線ケルビン ＋ `NT201`〜`NT204`）

- **親部品**: `U201` — 3PEAK **`TP181A2-CR`**（`C2902350`, `SC-70-6`, パッド幅 `0.351 mm`, Gain=`100 V/V`, `-40〜+125℃`）
- **実部品数**: 6 点（親 1 ＋ `R201 10mΩ 1W 1206` ＋ `R202/R203 10kΩ` ＋ `C201/C202 100nF`）＋ **`NT201`/`NT202` (`150_020`) ＋ `NT203` (`150_025`) ＋ `NT204` (`040_020`)**（`add_into_bom=false`）
- **独立監査**: [audit.md](audit.md) — **Rev 1.1 `PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ v3 変更点（Reducer Pad 4 点）
`VBUS_EFUSE` → `R201 (10 mΩ)` → `VBUS_PROT` の 2A 幹線電流を `1.00 V/A`（`0–3.25A`）で計測し、同時に `VBUS_PROT` 電圧を `10k/10k + 100nF`（`0.50 V/V`, $f_c = 318\text{ Hz}$）で分圧計測する。
v3 では以下の **4 点の `NT*`（`bom.csv` 混入 0 件実証）** で全幹線を完全保護した：
- **`NT201`/`NT202` (`ADX_RED_150_020`)**: `R201` パッド内縁から `0.20 mm` 4 線ケルビン対（`VBUS_EFUSE_SNS`/`VBUS_PROT_SNS`）を分離
- **`NT203` (`ADX_RED_150_025`)**: `VBUS_PROT` から分圧支線（`VBUS_PROT_DIV`）を分離
- **`NT204` (`ADX_RED_040_020`, v1.1 追加)**: `3V3`（`0.40 mm` 幹線、`C201.1` 直後）→ `3V3_SENSE_V`（`0.20 mm`）→ `U201.3 (V+)` を分離（降下 `<= 1.20 µV`, 電流余裕 `4,964×`）

## 2. 下流への申し送り事項（PCB / PCBA / FW / Bring-Up）
- **4 線ケルビン ＆ `NT204` 最短配置**: `NT201`/`NT202` は `R201` パッド内縁へ直付け対称ペア。`C201.1 → NT204 → U201.3` は一直線・総距離 `<= 3 mm` 以内に密着配置。`U201.6` 出力容量 **`C_LOAD <= 1 nF`**（発振上限）。
- **FW / Bring-Up (`P2-03 WARN`)**: Mode 2 無負荷時（`6–7 mA`）は `TP181A2-CR` の `V_OS`/`V_OL` 不感帯（`10–50 mA`）に入るため、Mode 1/2 判別・オフセット校正を FW/実機で確認すること。
- **その他**: `R201` 実厚最大 `0.90 mm`（3D 差）・`70℃` 折点正本、`NT201..204` 全 4 点の橋接銅同期 ＆ CPL 除外。
