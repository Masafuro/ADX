<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S04_USB_COM_ESD` — USB-COM ESD 保護アレイ（3M Parent）

- **親部品**: `U0401` — TECH PUBLIC **`USBLC6-2SC6`**（`C2827654`, SOT-23-6, `±30kV`, `0.35pF`, `-55〜+125℃`）
- **実部品数**: 2 点（親 1 ＋ `N_C0401` `100nF 50V X7R`） / `NT*`: なし
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 1 / PASS: 6`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
`J0301`（`S03`）直近に配置する USB 2.0 向け低容量（`0.35 pF typ`）レールクランプ型 ESD 保護 IC。標準 VBUS 接続トポロジ（`Pin 5 = USB_COM_VBUS` ＋ `N_C0401 100nF`）により `±30 kV` ESD パルスを吸収する。`USB_COM_VBUS` 累計容量は `1.1 µF`（`N_C0401 0.1µF + S02 N_C0201 1.0µF`）で USB 2.0 規格（`1〜10 µF`）適合。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_COM_VBUS` | `IN` | `S03` (`OUT`) | ESD 電源クランプ基準（PC 5V 専用） |
| `USB_COM_DP` / `USB_COM_DN` | `BI` | `S03`, `S02` (`BI`) | ストレートスルー保護対象 90Ω 差動対 |

## 3. 下流への申し送り事項（PCB / PCBA / Bring-Up）
- **ストレートスルー配線**: `J0301 → U0401.1→6 (DP)` / `U0401.3→4 (DN) → U0201` をスタブゼロで直列配線。`N_C0401` と `U0401.2` GND ビアを極最短配置。
- **180° 誤実装厳禁**: マーキング `UL26`。180° 逆実装で VBUS-GND 短絡するため CPL 3D プレビュー必検。
- **5V 専用注記 (`WARN-01/02`)**: `V_BR >= 6.0V` であり 12V 誤挿し非対応（PC 5V 専用）。Bring-Up で `5.25/5.50V` リーク異常なしを確認。
