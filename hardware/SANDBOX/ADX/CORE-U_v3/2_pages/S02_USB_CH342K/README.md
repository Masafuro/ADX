<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S02_USB_CH342K` — デュアル USB-UART ＆ SerialUPDI ブリッジ（3M Parent）

- **親部品**: `U0201` — WCH **`CH342K`**（`C2826608`, `ESSOP-10+EP`, `-40〜+85℃`）
- **実部品数**: 5 点（親 1 ＋ 2 端子受動 4、`NT*` 不要・0 点）
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 2 / PASS: 5`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`USB-COM` からの USB 信号（`USB_COM_DP/DN`）および `USB_COM_VBUS`（5V）を `VDD5` に受け、`VIO = 3V3` の WCH 公式デュアル電源構成（USB + 自供双供电）で動作するデュアル UART ブリッジ。Port 0（`TXD0`/`RXD0`）はショットキーダイオード `D0201` (`BAT54WS`) を介した 1 線 SerialUPDI 書込ポート、Port 1（`TXD1`/`RXD1`）は MCU デバッグシリアルとして機能する。`VDD5` と `VIO` の独立電源設計により Mode 1/2 の逆流および先挿し回り込みを抑止する。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_COM_VBUS` | `IN` | `S03` (`OUT`) | `VDD5` 5V 電源入力 |
| `USB_COM_DP` | `BI` | `S03`, `S04` (`BI`) | USB D+（直列抵抗厳禁） |
| `USB_COM_DN` | `BI` | `S03`, `S04` (`BI`) | USB D-（直列抵抗厳禁） |
| `MCU_UPDI` | `BI` | `S09` (`BI`) | SerialUPDI 1 線書込（`D0201` アノード＋`RXD0`） |
| `MCU_USB_RX` | `OUT` | `S09` (`IN`) | `CH342K.TXD1` → MCU `PB3 (RxD)` |
| `MCU_USB_TX` | `IN` | `S09` (`OUT`) | MCU `PB2 (TxD)` → `CH342K.RXD1` |

## 3. 親部品 `U0201` 全 11 ピン根拠
- **Pin 1 (`UD+`) / Pin 2 (`UD-`)**: `USB_COM_DP`/`USB_COM_DN` 直結（WCH Ver.1E §3/§4 直列抵抗厳禁）
- **Pin 3 (`GND`) / Pin 11 (`EP`)**: 公共 GND ＆ 底面露出パッド放熱接地
- **Pin 4 (`VDD5`)**: `USB_COM_VBUS` ＋ `N_C0201 1µF 50V` (`0805` X7R) 直近バイパス
- **Pin 5 (`TXD1`) / Pin 6 (`RXD1`)**: Port 1 デバッグ UART クロス結線（`MCU_USB_RX` / `MCU_USB_TX`）
- **Pin 7 (`VIO`)**: `3V3` ＋ `N_C0203 100nF 50V` (`0603` X7R) 直近バイパス
- **Pin 8 (`TXD0`) / Pin 9 (`RXD0`)**: `D0201` (`BAT54WS`: `K=1→TXD0`, `A=2→MCU_UPDI`) による 1 線 SerialUPDI 合成
- **Pin 10 (`V3`)**: 内蔵 3.3V LDO 出力、`N_C0202 100nF 50V` (`0603` X7R) のみ GND 接地（外部無負荷）

## 4. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **温度定格（`AUD-04`）**: Mode 1 (`+85℃`) で `VIO=3V3` 印加時、`CH342K` 上限 `+85℃` に対しディレーティング `0℃`（§8 恒温槽実証必須）。
- **Bring-Up 必須実測（`AUD-06`）**: `VDD5=0V / VIO=3V3` 時の `TXD0`/`TXD1` 出力電位・`USB-COM` 先挿し非回り込み・OTG 活線挿抜過渡を初号機で実測確認。
- **PCB 配線・制約**: `UD+/UD-` 差動 90Ω 等長・直列抵抗なし、`N_C0202` を `V3` 最短配置、EP ビア 2–4 本、`D0201` CPL 極性検品、12V HV-UPDI 厳禁。
