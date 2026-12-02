<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S01_EFUSE_TPS259470` — スマート eFuse 保護 ＆ 逆流阻止（3M Parent ＋ `NT0103`）

- **親部品**: `U0101` — TI **`TPS259470ARPWR`**（`C3662799`, HotRod VQFN-10, `-40〜+125℃`）
- **実部品数**: 10 点（親 1 ＋ 2 端子受動 9）＋ **`NT0103` (`ADX_RED_150_025`, `add_into_bom=false`)**
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`USB-POW` 入力（`USB_POW_VBUS`）を受け、4.5〜5.5 V 正常動作を低損失（$R_{ON}=28.2\text{ m}\Omega$ typ）で下流 `VBUS_EFUSE` へ供給するスマート eFuse。Mode 1（IDC 外部受電）時は真の逆流阻止で上流漏れゼロを維持し、12 V 誤挿し時は OVLO（`5.90 V` typ）が `1.2 µs` で高速遮断しつつ `AUXOFF||FLT#` で `S11` 赤異常灯を点灯させる。v3 では **`NT0103` (`ADX_RED_150_025`)** を導入し、`R0101`/`R0103` 分圧支線（`USB_POW_VBUS_DIV`）を 2A 幹線 `USB_POW_VBUS` から分離した。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_POW_VBUS` | `IN` | `S06` (`OUT`) | 上流 5V/12V 耐性 2A 幹線 |
| `VBUS_EFUSE` | `OUT` | `S08` (`IN`) | eFuse 出力 2A 幹線（シャント `R0801` 入口） |
| `EFUSE_FLT_N` | `OUT` | `S11` (`IN`) | Active-LOW 異常出力（`AUXOFF\|\|FLT#` + 5.1V ツェナー） |

## 3. 親部品 `U0101` 全 10 ピン根拠
- **Pin 1 (`EN/UVLO`)**: `R0101 47k / R0102 20k`（UVLO Rising `4.02 V` typ / 最悪 `≤ 4.22 V < 4.50 V`、`19.9 V` サージ時 `≤ 6.11 V < 6.5 V`）
- **Pin 2 (`OVLO`)**: `R0103 47k / R0104 12k`（OVLO Rising `5.90 V` typ / 最悪 `≥ 5.63 V > 5.50 V` 非誤遮断保証）
- **Pin 3 (`AUXOFF`) / Pin 4 (`FLT#`)**: ワイヤード OR → `D0101` (`MMSZ5231BT1G` 5.1V ツェナー、`< 6.5 V` 保護) → `EFUSE_FLT_N`
- **Pin 5 (`IN`) / Pin 6 (`OUT`)**: HotRod パワーバー（`USB_POW_VBUS` / `VBUS_EFUSE`、`N_C0101 100nF` / `N_C0102 4.7µF` 直近配置）
- **Pin 7 (`DVDT`)**: `C0103 2.2nF 50V`（`0.91 V/ms`、`~5.5 ms` ソフトスタート）
- **Pin 8 (`GND`)**: 局所アナログスター GND
- **Pin 9 (`ILM`)**: `R0105 1.2k 1%`（`~2.78 A` 制限、UL 2367 適合）
- **Pin 10 (`ITIMER`)**: 意図的 N.C.（TI Table 6-1 最速過電流応答、ネイティブ緑 `×`）

## 4. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **HotRod 厳守**: `U0101` 底面中央バーは Pin 5/6 (`VBUS`) であり GND ではない（直下 GND ビア厳禁・Top VBUS 銅箔ベタ放熱）。`U101_FANOUT` Region Rule（パッド端 `<= 0.50 mm`）適用。
- **`NT0103`**: `Pin 1 (Wide) = USB_POW_VBUS`、`Pin 2 (Thin) = USB_POW_VBUS_DIV`、`bom.csv` 非計上確認済。
- **Bring-Up (`WARN-01`)**: 12V OVLO 時の `AUXOFF` シンク（`~1.96 mA`）における `EFUSE_FLT_N` $V_{OL}$ と、5.5V 正常時の赤ゴーストゼロを実測確認。`N_C0102` 実厚 `1.90 mm` 留意。
