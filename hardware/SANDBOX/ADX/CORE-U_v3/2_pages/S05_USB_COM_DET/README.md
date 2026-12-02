<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S05_USB_COM_DET` — `USB-COM` 接続検出シュミットバッファ（3M Parent・`AUD-07` 解消）

- **親部品**: `U0501` — UMW **`SN74LVC1G17DBVR(UMW)`**（`C7394021`, `SOT-23-5`, `-40〜+125℃`）
- **実部品数**: 4 点（親 1 ＋ 2 端子受動 3、`NT*` 不要・0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ v3 変更点（`AUD-07` 完全解消）
`USB_COM_VBUS`（5V）の有無をシュミットトリガ・バッファでクリーンな 3.3V ロジック信号 `USB_COM_DET` に整形し、`S09` (`U0901.9 PB5` via `R0904`) および `S12` (`Q1201` 青 LED ドライバ) へ供給する。
v3 では **`AUD-07`** 解消のため下側抵抗 `R0502` を `100 kΩ` → **`47 kΩ 1%` (`C25819`)** に変更（`47k / 47k` 分圧）：
- `VBUS = 4.50 V`（-1% / +1% 最悪）：$V_{INA,\min} = 2.182\text{ V} > V_{T+,\max}(3.366\text{ V}) = 2.120\text{ V}$（確実に HIGH）
- `VBUS = 12.0 V`（ESD クランプ時最悪）：$V_{INA,\max} = 6.144\text{ V} < 7.0\text{ V}$（絶対最大定格に対し `+0.856 V` 余裕）
- `3V3 = 0 V` 先挿し時：`I_OFF` 部分電源遮断（`<= 10 µA`）により逆流ゼロ。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_COM_VBUS` | `IN` | `S03` (`OUT`) | 検出対象の 5V VBUS |
| `USB_COM_DET` | `OUT` | `S09`, `S12` (`IN`) | 整形済 3.3V Active-HIGH 検出出力 |

## 3. 親部品 `U0501` 全 5 ピン根拠
- **Pin 1 (`NC`)**: 原本 PDF §3–§4 で内部未接続を確認済、ネイティブ緑 `×` 付与
- **Pin 2 (`INA`)**: `R0501 47k 1%` / `R0502 47k 1%` 中点 `USB_COM_DET_IN`
- **Pin 3 (`GND`)**: 公共 GND
- **Pin 4 (`OUTY`)**: プッシュプル出力 `USB_COM_DET`
- **Pin 5 (`VCC`)**: `3V3` ＋ `N_C0501 100nF 50V` (`0603` X7R) 直近バイパス

## 4. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **保護配置順**: `J0301` → `U0401` (`USBLC6-2SC6`) → `R0501` の順で配線し、`23.5 kΩ` 高インピーダンス節点 `USB_COM_DET_IN` は `U0501.2` 直近で最短配線とする。
- **PCBA / 部品検品**: マーキング `C17J`（`SN74LVC1G17`）、原本 PDF 実温度範囲 `-40〜+125℃`（LCSC `-55℃` 表記との差異留意）、CDM ESD 保護注意。
