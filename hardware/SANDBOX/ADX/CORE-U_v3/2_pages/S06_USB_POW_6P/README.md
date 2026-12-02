<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S06_USB_POW_6P` — USB-POW 6P Type-C ＆ 入力サージ保護（3M Parent）

- **親部品**: `J0601` — HH **`6P TYPE-C (Y026X)`**（`C52711237`, 6P 電源専用 + 4 THT シェル足, LCP, `-40〜+85℃`, 20V 3A）
- **実部品数**: 5 点（親 1 ＋ `R0601`/`R0602` `5.1 kΩ` ×2 ＋ `N_D0601` `SMF12A` ＋ `C0601` `4.7 µF 50V`） / `NT*`: なし
- **独立監査**: [audit.md](audit.md) — **`PASS WITH NOTES`**（`FAIL: 0 / WARN: 3 / PASS: 4`、`CLEARED`）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json)

## 1. 全体位置づけ ＆ 動作モード
Mode 2 / Mode 3 における主 5V 2A 電源入口。独立 `5.1 kΩ` CC1/CC2 プルダウンで e-Marker C-to-C ケーブル含む全 5V ソースから確実に受電し、単方向 12V TVS `N_D0601 (SMF12A)`（$V_{RWM}=12\text{V}$, $V_C \le 19.9\text{V}$）により 12V 誤挿し無傷耐性と負過渡クランプを両立する。上流累計入力容量は `4.80 µF`（`C0601 4.7µF + S01 N_C0101 0.1µF << 10µF` USB-IF 上限）。

## 2. クロスページ NetPort 契約
| Port | 方向 | 接続先 | 役割 |
| :--- | :-: | :--- | :--- |
| `USB_POW_VBUS` | `OUT` | `S01`, `S11` (`IN`) | 上流 5V/12V 耐性 2A 主幹線（`POWER_2A`） |

## 3. 下流への申し送り事項（PCB / PCBA / 筐体 / 試験）
- **サージ直列順**: `J0601 → N_D0601 (SMF12A, マーキング BE) → C0601 → S01 U0101` を最短・太線配置（`N_D0601.2` 直下マルチ GND ビア）。
- **PiP 強度確保**: `J0601` THT シェル脚長 `0.95 mm`（板厚 `1.6 mm` 非貫通）のため Pin-in-Paste 充填確認。`Product Edge = 2.60 mm` 厳守。
- **`C0601` 実厚**: 最大 `1.90 mm`（3D `1.30 mm` 差）を筐体基準とし、挿抜応力域・V カットから離隔配置。
