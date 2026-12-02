<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 8 (`8_UX/`) シルク UX 改訂差分記録（Silk UX Delta）

- **実施日**: `2026-12-02`
- **目的**: Phase 8 UX レビューで抽出した初見ユーザーの誤接続防止・開発者ピン視認性向上を、**Phase 6 凍結銅箔を 1 µm も変更せず** にシルクスクリーン（`Layer 3` / `Layer 4`）へ反映し、製造パッケージ一式を再出力・再検証した記録。

---

## 1. 変更差分一覧（Before → After）

| 面 | 箇所 | Phase 7 Rev 1（変更前） | Phase 8 UX 改訂後（現行正本） | UX 改善効果 |
| :-: | :--- | :--- | :--- | :--- |
| **Top** | `J0301` ラベル | `USB-COM` | `USB-COM` ＋ **`DATA ONLY`** | PC 単体接続時の「電源が入らない」誤認を即防止 |
| **Top** | `J0601` ラベル | `USB-POW` / `5V 2A` | `USB-POW` / **`5V 2A IN`** | 給電入力ポートと方向を明示 |
| **Top** | `LED1301` ラベル | `MCU LED` | **`MCU LED (PB4)`** | 表面目視だけで MCU 制御ポート `PB4` が判明 |
| **Top** | `LED1101` ラベル | `SYS LED` | **`SYS LED (G/B/R)`** | ハードウェア直結 3 色表示であることを対比明示 |
| **Bot** | `POWER` 行 | `USB-POW 5V 2.0A MAX \| TPS259470 eFuse (OVLO 5.5V)` | **`USB-POW 5V 2A IN (OVLO 5.5V) \| USB-COM = DATA ONLY`** | 給電・通信の役割分離を裏面にも明記 |
| **Bot** | `SENSE` 行 | `10mOhm 4-WIRE KELVIN (TP181A2) + VBUS DIV -> ADC` | **`PA7: ISENSE 1.0V/A (10mOhm) \| PA5: VSENSE 0.5V/V`** | ADC ピン番号と換算係数を裏面だけで完結 |
| **Bot** | `MCU` 行 | `ATtiny1616 (3.3V LDO) \| CH342K (UART + UPDI)` | **`ATtiny1616 \| CH342K CH0:UPDI(PA0) CH1:UART(PB2/3)`** | 2 つの COM ポートの役割（`CH0=UPDI`, `CH1=UART`）を明示 |
| **Bot** | `SYS LED` 行 | `[G] 5V PWR  [B] USB-COM (CYAN)  [R] eFuse FAULT` | **`HW: [G] 5V  [B] COM(CYAN/PB5)  [R] eFuse FAULT`** | ハード駆動明示＋`PB5` 検知ピン番号を追記 |
| **Bot** | `MCU LED` 行 | `[AMBER] PWM STATUS INDICATOR (Q1401)` | **`PB4 (PIN10/TCA0): AMBER PWM STATUS (Q1401)`** | ポート・物理ピン番号・タイマ（`TCA0`）を明記 |
| **Bot** | `JUMPER` 行 | `R1101 (0R): REMOVE TO DISABLE SYS PWR LED` | **`R1101 (0R): REMOVE TO DISABLE [G] 5V PWR LED`** | 消灯対象が緑 LED のみであることを明確化 |
| **Bot** | 下端ポート表記 | `USB-POW 5V 2A` / `USB-COM` | **`USB-POW 5V 2A IN`** / **`USB-COM (DATA ONLY)`** | 裏面からでも給電・通信ポートを誤認しない |

---

## 2. 銅箔不変 ＆ 再検証結果（全ゲート PASS）

| 検証項目 | 結果 | 証跡 |
| :--- | :---: | :--- |
| **Phase 6 銅箔不変ロック** | **100% 一致** (`1c21f18bc605f3384975fd7e3414a36c94a94755b7bf601c729460858c5a334c`) | [../7_silk/pcb_drc_report.json](../7_silk/pcb_drc_report.json) |
| **Live EasyEDA PCB DRC** | **`0` errors** | [../7_silk/pcb_drc_report.json](../7_silk/pcb_drc_report.json) |
| **`verify_reducer_pads.py`** | **全 `7 / 7` PASS** (`CHK-01..07`) | [../7_silk/reducer_pad_audit.json](../7_silk/reducer_pad_audit.json) |
| **製造バイナリ定量ゲート** | **全 `11 / 11` PASS**（Bottom テンティング `149/149` 100%、Bottom 最小線幅 `0.150 mm`） | [../7_silk/pcb_rules_verification.json](../7_silk/pcb_rules_verification.json) |
| **更新後 Gerber ZIP SHA-256** | `72e9949570921e59f695c47a3c8a5e68235fb0653888d2125150388fd3387fe0`（`225,315 bytes`） | [../7_silk/manufacturing/ADX_CORE_U_v3_gerber.zip](../7_silk/manufacturing/ADX_CORE_U_v3_gerber.zip) |
| **実 Gerber 目視確認** | Top / Bottom ともに文字潰れ・パッド干渉・枠はみ出しゼロ、裏面正立 100% | [../7_silk/silk_top_gerber.png](../7_silk/silk_top_gerber.png) / [../7_silk/silk_bottom_gerber.png](../7_silk/silk_bottom_gerber.png) |
