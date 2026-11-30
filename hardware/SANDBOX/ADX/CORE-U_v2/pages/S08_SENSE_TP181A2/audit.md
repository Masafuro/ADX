<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立データシート監査レポート — `S08_SENSE_TP181A2`

- **対象ページ**: `S08_SENSE_TP181A2`（High-Side Current & VBUS Voltage Sense / ADX CORE-U v2）
- **Parent IC**: `U201` — 3PEAK `TP181A2-CR` (`C2902350`, SC70-6, 100 V/V, Zero-Drift Current Sense Amplifier)
- **監査手法**: 別コンテキスト `research` サブエージェント（`175ef5ae-9363-4384-ae96-3ebae01a4959`）による一次資料のみの独立・敵対的監査
- **監査実施日**: 2026-11-30
- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0件` / `WARN: 3件` / `NOTE: 7件`）

> **判定根拠**: `U201` 全 6 ピン配列、シャント `R201` 極性（`VBUS_EFUSE → IN+`, `VBUS_PROT → IN-`, `REF = GND` による `+1.00 V/A` 正出力）、定格電力・電圧・温度マージン、ADC 信号源インピーダンス、サージ保護、BOM/Netlist/DRC/隣接ページ整合のすべてが一次データシートと完全整合しており、**回路図変更なしで Freeze 可能**。

---

## 1. Pin-by-Pin Verification Table

### 1.1 `U201` (`TP181A2-CR`, 6-Pin SC70, Marking `9A2`)
出典: 3PEAK `TP181` Rev.A.3 p.2, p.7–8 vs `netlist.json` / `netlist_verify.json` / `sheet.json`

| Pin | Datasheet Name | `netlist.json` Net | Connected Peers on S08 | Verdict | 根拠・補足 |
| :-: | :--- | :--- | :--- | :-: | :--- |
| **1** | `REF` | `GND` | `U201.2`, `C201.2`, `R203.2`, `C202.2` | **OK** | 単方向構成（$V_{REF}=0\text{V}$）。低インピーダンス GND 直結（p.8 準拠）。 |
| **2** | `GND` | `GND` | `U201.1`, `C201.2`, `R203.2`, `C202.2` | **OK** | 基準電位 GND 直結。 |
| **3** | `V+` (`2.7–30V`) | `3V3` | `C201.1` (`100nF 50V X7R`) | **OK** | `3.3V` ∈ `[2.7, 30V]`（Abs Max `42V`）。推奨バイパス `0.01–0.1µF`（p.1, p.8）適合。 |
| **4** | `IN+` | `VBUS_EFUSE` | `R201.1`, `PORT:P_VBUS_EFUSE` (IN) | **OK** | 上流（`S01` eFuse 出力）側。Mode 2/3 で正差動電圧 $V_{IN+}-V_{IN-} > 0$。 |
| **5** | `IN-` | `VBUS_PROT` | `R201.2`, `R202.1`, `FLAG:VBUS_PROT` | **OK** | 下流（システム幹線 `VBUS_PROT`）側。 |
| **6** | `OUT` | `VBUS_ISENSE` | `PORT:P_VBUS_ISENSE` (OUT) | **OK** | $+1.00\text{ V/A}$ → `ATtiny1616 PA7`（`CLOAD ≪ 1 nF` で安定）。 |

### 1.2 受動部品・シャント検証
- `R201` (`HoJLR1206-1W-10mR-1%`, `C2903499`): `Pin1 = VBUS_EFUSE`, `Pin2 = VBUS_PROT`。`2.0A` 時 `40 mW`（4%）、`S01 ILIM_max 3.09A` 時 `95.5 mW`（9.55%）、`-55~+155℃`、`TCR ±50ppm/℃`（**OK**）。
- `C201` (`C14663`, `100nF 50V X7R`): `3V3` / `GND`（**OK**）。
- `R202`/`R203` (`C25804`, `10kΩ ±1%`) + `C202` (`C14663`, `100nF 50V X7R`): `0.500 V/V`（`0–6.60 V FS`）、$R_{th} = 5.0\text{ k}\Omega \le 10\text{ k}\Omega$（`ATtiny1616` ADC 推奨範囲内）、$f_c = 318.3\text{ Hz}$、消費 `250 µA @ 5V`（**OK**）。

---

## 2. 指摘事項一覧（Findings: `FAIL = 0`, `WARN = 3`, `NOTE = 7`）

| ID | 区分 | 内容・一次根拠 | 推奨処置 |
| :-: | :-: | :--- | :--- |
| **WARN-1** | **WARN** | **Mode 2 単独待機 `6 mA` 判定 vs `TP181` 低域デッドゾーン**: `VOL = 10mV typ / 50mV max`、`VOS = ±13.25mV`（`-40~+85℃`）、`CMRR` シフトにより `0–50mA` に物理的不感帯あり。`sheet.json` 注記通り `≥ 70–100mA` が確実判定下限。 | `spec.md §6.1` の Mode 2 判定しきい値記述を `≥ 70–100 mA`（外部負荷時）へ整合させること。 |
| **WARN-2** | **WARN** | **PCB フットプリント寸法確認 ＆ 4 線ケルビン必須**: ① `SC-70-6_L2.2-W1.3-P0.65-LS2.1-TL` の外端スパンが 3PEAK p.10 `E_max = 2.45 mm` に対し十分か（推奨 `≥ 2.60 mm`）PCB 実寸確認必須。② `R201 (10mΩ)` は共通銅箔 1mm で `+10%` 誤差となるため **パッド内縁中央からの厳密 4 線ケルビン配線** が必須（HoJLR1206 p.3）。 | PCB 設計時に `U201` パッド外端スパン照合と `R201` 対称ケルビン配線を徹底。 |
| **WARN-3** | **WARN** | **過渡サージ vs 長時間 DC 過電圧境界**: `D103` `19.9V` サージは `8/20µs` で `C202` 吸収により `PA5` 上昇 `+0.32V`（`2.82V < 3.3V`）、`1ms` パルスでも `3V3` 上昇 `+0.29V`（`3.59V`）で完全安全。一方、ディープスリープ中に `>12–15V` 連続 DC が誤印加されると `PA5` 経由で `3V3` が持ち上がる境界あり。 | 連続高圧 IDC 誤印加は範囲外フォールトとして境界管理。 |
| **NOTE-1** | **NOTE** | **LCSC 属性誤記 (`Ib = 35nA` vs PDF `35µA`) ＆ Mode 1 スリープ予算**: 実 `IB ≈ 30µA/pin`（計 `~60µA`）＋ `IQ ~120µA` ＋ 分圧 `250µA` = `S08` 待機計 **`~430 µA typ`**。 | 省電力予算表へ `~430 µA` を反映。 |
| **NOTE-2** | **NOTE** | `HoJLR1206` p.2 本文「100℃」に対し同ページ Power Curve は **`70℃` 折れ点**（保守側 `70℃` でも `+85℃` 許容 `824 mW >> 95.5 mW`）。 | 保守値 `70℃` 折れ点で管理。 |
| **NOTE-3** | **NOTE** | `VOH` マージン（`3.234V - 0.05V = 3.184V` → 線形上限 `3.18A`）は `S01 ILIM_max 3.09A` と定格 `2.0A` を非飽和カバー。 | 記録のみ。 |
| **NOTE-4** | **NOTE** | `TP181A2` 無発振最大容量負荷は **`1 nF`**（p.4）。`VBUS_ISENSE (PA7)` へフィルタ容量を追加しないこと。 | MCU ページ / PCB 引き継ぎ事項。 |
| **NOTE-5** | **NOTE** | `drc.json` Error 0 / Float 0 / `SHOWDANDLING` 1 件（`$1N17` = 単独境界 NetPort `VBUS_ISENSE`、統合ビルドで自動解消）。 | 統合ビルドで確認。 |
| **NOTE-6** | **NOTE** | `PA5 (VBUS_VSENSE)` は `5.5V` 時 `2.75V` のため **FW ADC 基準は `REFSEL = VDD (3.3V)` 必須**（`INT25V` 不可）。`PA7` は `SAMPLEN` 確保＋`SAMPNUM` 平均化推奨。 | FW 引き継ぎ事項。 |
| **NOTE-7** | **NOTE** | `schematic.png` 視認性良好、文字重なり・誤ドット 0 件。 | 修正不要。 |

---

## 3. BOM / DRC / Netlist / Cross-Page 整合

- **BOM**: 6 点（4 品番: `C201/C202` `C14663`, `R201` `C2903499`, `R202/R203` `C25804`, `U201` `C2902350`）100% 一致（**OK**）。
- **Netlist / DRC**: `netlist_verify` 6/6 完全一致、DRC Error 0・Float 0・想定 `SHOWDANDLING` 1 件のみ（**OK**）。
- **跨頁整合**: `VBUS_EFUSE` (`S01 OUT` → `S08 IN`)、`VBUS_PROT` (`S08` ↔ `S07`)、`3V3` (`S07`/`S02`/`S05`)、`GND` すべて完全一致。`VBUS_ISENSE` → `ATtiny1616 PA7`、`VBUS_VSENSE` → `ATtiny1616 PA5` へ引き継ぎ（**OK**）。
