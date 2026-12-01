<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 2 上流 → 下流 独立監査申し送りログ（`CORE-U_v3`）

自律連続生成（`S01 → S14`）において、各頁の別コンテキスト独立 PDF 監査で抽出された `WARN` / `NOTE` および下流への設計申し送り事項を順次追記し、後続頁の設計へ反映する。

---

## `S01_EFUSE_TPS259470` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`WARN-01`（`S11` / Bring-Up）**: `U101.3 (AUXOFF)` の連続シンク電流上限が TI PDF 未規定。`S11` の `R504 = 5.1 kΩ`（12V OVLO 時 `~1.96 mA`）＋ `R507 = 10 kΩ` ブリードを前提とし、Bring-Up で `EFUSE_FLT_N` $V_{OL}$ と赤ゴーストゼロを実測確認。
- **`NOTE-01`（PCB/筐体）**: `C103` (`1206 4.7µF 50V`) 実厚最大 `1.90 mm`（3D `1.30 mm` 差）。`U101` 底面は HotRod Pin 5/6 VBUS バーのため直下 GND ビア厳禁、`U101_FANOUT` 領域ルール（`<= 0.50 mm`）必須。

## `S03_USB_COM_16P` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 2`)
- **`WARN-01`（PCBA/機構）**: `J401` THT シェル足長 `1.2/1.1 mm` vs 板厚 `1.6 mm`（裏面非貫通）。PiP ペースト充填確認・Bring-Up 強度確認。
- **`WARN-02`（文書/試験）**: 原本 PDF 実定格は `-40〜+85℃`（EasyEDA `-45℃` は誤記）。Mode 1 ディレーティング `0℃`、§8 恒温槽検証対象。NPTH ボス `φ0.65mm × 2 (5.78mm pitch)` ＆ 無洗浄/超音波洗浄禁止。

## `S04_USB_COM_ESD` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`WARN-01/02`（仕様/Bring-Up）**: `U401` (`USBLC6-2SC6`) は `V_RWM = 5.0V max`（`V_BR >= 6.0V` 保証、PC 5V 専用・12V 誤挿し非対応）、`V_C = 12V typ`（`S05` 47k/47k 保護済、ESD は `1.1µF` 吸収）。PCB はストレートスルー（`1→6`, `3→4`）・180° 誤実装厳禁（VBUS-GND 短絡）。

## `S06_USB_POW_6P` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 3`)
- **PCB/PCBA**: `J101` THT 脚長 `0.95 mm` vs `1.6 mm` 板厚（PiP 充填確認、`Product Edge 2.60 mm`）、`C102` 実厚 `1.90 mm`（3D `1.30 mm` 差）＆ 応力回避、`J101 → D101 (BE) → C102 → U101` 直列順厳守、`J101` (`+85℃`) §8 恒温槽実証。

## `S07_LDO_TPS70933` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`WARN-01`（筐体/Phase 3）**: `C104`/`C105` 実厚最大 `1.90 mm`（3D `1.30 mm`）・`U102` 最大 `1.45 mm`。Phase 3 で `3V3` 累計容量 `<= 47 µF` 確認。`U102.3 (EN)` 完全孤立、`TPS709A/B` 代替厳禁（Marking `SDG`）、`NT102` 適合済。
- **LDO 熱・ドロップアウト申し送り（`3V3` 系統再検討）**: `TPS70933DBVR` (`R_θJA=212.1 ℃/W`) は `5.5V→3.3V` 時に `+85℃` 熱限界 `85.7 mA`・`4.5V` 非ドロップアウト上限 `~120 mA`（定格 `150 mA` / `I_CL 200–500 mA`）。`NT102` 以降 `VBUS_PROT_LDO` / `3V3` は `0.40 mm` 厳格ロックしつつ、Phase 4/5 で `U102` Pin 2 (`GND`) および IN/OUT の放熱銅箔面積を最大限広く確保すること。

## `S02_USB_CH342K` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 2`)
- **`WARN-01`（`AUD-04` / 試験）**: Mode 1 (`+85℃`) で `VIO=3V3` 印加時、`CH342K` 動作上限 `+85℃` に対するディレーティング `0℃`（§8 恒温槽実証必須）。
- **`WARN-02`（`AUD-06` / Bring-Up）**: `VDD5=0V / VIO=3V3` 時の `TXD0/TXD1` 出力状態表が PDF 非公開のため、初号機で未接続電位・先挿し非回り込み・OTG 活線挿抜過渡を必須実測。`UD+/UD-` 直列抵抗厳禁、`C403` 最短配置、12V HV-UPDI 厳禁。

## `S05_USB_COM_DET` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 2`)
- **`AUD-07` 完全解消**: `47k/47k` 分圧（`R403`/`R404`）により `4.50V` 時 `2.182V > 2.120V`、`12V` サージクランプ時最悪 `6.144V < 7.0V`（`+0.856V` 余裕）、`I_OFF <= 10 µA` 部分電源遮断を確認。
- **`WARN`（PCB/PCBA）**: `J401 → U401 → R403` 保護配置順、`23.5 kΩ` 高インピーダンス節点最短配線、原本 PDF `-40〜+125℃`（LCSC `-55℃` 表記差）、マーキング `C17J`、`spec.md` `6.144V` 同期済。

## `S10_BUS_IDC20P` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`WARN-01`（PCBA）**: PBT UL94V-0 耐熱 `+220℃, 10s max`（鉛フリーリフロー厳禁、THT ウェーブ／手はんだ後付け専用）。
- **`WARN-02`（PCB-DFM）**: 角ピン最大対角 `0.976 mm` vs 推奨穴径 `1.00 mm`。Phase 4/5 で実ドリル `1.05〜1.10 mm` 確保を要確認。
- **`WARN-03`（Phase 4 Pin 1）**: 原本 PDF ピン番号未記載のため Center Key（`-Y` 奇数ピン列側）・Pin 1 角パッド・ラッチ開閉空間（幅 `44.46 mm` / 開高 `28.0 mm`）・`ADX-BUS v5.0` シルクを実測検証。

## `S09_MCU_ATTINY1616` — Rev 1.1 `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`NT301` (`ADX_RED_040_020`) 適合**: `3V3 (0.40 mm)` → `C302/C301` → `NT301` → `3V3_MCU_VDD (0.20 mm, ~1 mm)` → `U301.4`（`+85℃` 合算抵抗 `5.31 mΩ`, `200 mA` 降下 `1.06 mV`, `bom.csv` 0 件）。旧 `WARN-01`（`F_GND_R303`）は `+14 px` 離隔で完全解消。
- **`AUD-05` 完全解消**: `R304 (10kΩ 1%)` により `PB5` 誤出力衝突電流 `<= 0.343 mA`・`τ = 50 ns`・深睡眠復帰適合・非通電回り込みゼロを実証。
- **下流地雷**: 電源物理配置順（`C302 → C301 → NT301 → ~1 mm → U301.4`）、QFN-20 EP 標準 `>=0.30 mm` ビア（`|x|,|y| <= 0.42 mm` ＆ Bottom テンティング）、`NT301` 橋接銅同期＆CPL 除外、上流 `TPS70933` `+85℃` 連続負荷ガイドライン `<= 80 mA`、**MSL3**、12V HV-UPDI 厳禁、`10 MHz @ 3.3V + BODLEVEL2`、`PB5` 復帰は `BOTHEDGES`/`LEVEL` 限定、`OSC20M ±5%` 温度校正。

## `S12_LED_DRV_Q501` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **下流地雷**: Phase 3 統合で単独 `SHOWDANDLING` 1 件（`LED_SYS_B_K`）解消確認、Phase 4 で `SOT-23-3-...-BR` の実パッド向き（1=G, 2=S, 3=D）確認、`LED501` 近傍配置・`R508` ゲート直近配置。

## `S13_LED_MCU` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **`NT503` (`ADX_RED_150_025`) 適合**: `bom.csv` 0 件・`VBUS_PROT → VBUS_PROT_LED_MCU` 分離実証。
- **下流地雷（CRITICAL）**: `HVRTB-3433EPX` 本体面取りは **Pin 3 (`B-`)**（180° 誤実装で逆バイアス破損、CPL 目視必須）、**MSL-2**、**超音波洗浄厳禁**、`NT503` 橋接銅同期＆CPL 除外。

## `S14_LED_DRV_Q502` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 1`)
- **下流地雷**: FW PWM 周波数 **`1 kHz`** 推奨、Phase 3 で `S09 R303` 閉合と `SHOWDANDLING` 3 件解消確認、`R509`（マーキング `01B`）を `Q502` ゲート直近配置、`WARN-01`（`Q502_GATE` ラベル `T` 軽微接触）。

## `S11_LED_SYS` — `PASS WITH NOTES` (`FAIL: 0 / WARN: 2`)
- **`NT501`/`NT502` (`ADX_RED_150_025`) 適合**: `bom.csv` 0 件・幹線/支線分離実証。5.5V 赤ゴーストゼロ＆19.9V サージ耐性を数式確認。
- **下流地雷**: `HVRTB-3433EPX` 本体面取りは **Pin 3 (`B-`)**（CPL 目視必須）、**MSL-2**、**超音波洗浄厳禁**、`R501`（シルク `JP_PWR_LED`）アクセス性、`NT501`/`NT502` 橋接銅同期＆CPL 除外、`WARN-03`（`12.0–12.6V` OVLO `AUXOFF` `1.96–2.18 mA` Bring-Up 実測）、`WARN-01`（`LED_SYS_G_JP` ラベルが `R501` 下端と軽微重畳）。

## `S08_SENSE_TP181A2` — Rev 1.1 `PASS WITH NOTES` (`FAIL: 0 / WARN: 2`)
- **`NT201`/`NT202` (`150_020`)・`NT203` (`150_025`)・`NT204` (`040_020`) 全 4 点適合**: `bom.csv` 0 件、`NT204` (`3V3 → 3V3_SENSE_V`) 降下 `<= 1.20 µV`・`4,964×` 電流余裕、`19.9V` サージ時 `PA5` 注入 `1.21–1.89 mA << 15 mA` 適合、`placed_pins.json` 鮮度一致。
- **下流地雷**: `NT201`/`NT202` は `R201` パッド内縁直付け対称ケルビン、`C201 → NT204 → U201.3` 直線 `<= 3 mm` 密着、`U201` 出力 **`C_LOAD <= 1 nF`**（発振厳禁）、**`P2-03 WARN`**（Mode 2 無負荷 `6–7 mA` は `TP181A2-CR` `V_OS`/`V_OL` 不感帯→FW/Bring-Up 確認）、`R201` 実厚最大 `0.90 mm`・`70℃` 折点、`NT201..204` 橋接銅同期＆CPL 除外。

---

## Phase 3 Gate 2 独立横断監査（`3_nets/cross_page_audit.md`）— `PASS WITH NOTES` (`FAIL: 0 / WARN: 3 / PASS: 6`, `CLEARED`)
- **`WARN-01`（Phase 4 / 5A `J101.A9/B9` 出口窓）**: `J101`（`C52711237`）の `B9`/`A9`（`0.701 mm` パッド）は両隣パッドとの空き幅から `0.15 mm × 2` を引いたトラック出口窓が **`1.1495 mm`**（`POWER_2A min = 1.20 mm` より `0.0505 mm` 狭い）。グローバル `POWER_2A` は絶対緩和せず、Phase 5A で **`J101.A9/B9 → D101.1 → C102.1` を Top 層 Solid Region / Copper Pour で接続**するか、`U101_FANOUT` と併せて局所 **`J101_FANOUT` Region Rule**（`minWidth = 0.70 mm`, パッド端 `<= 0.50 mm`）を設定して対処すること。
- **`WARN-02`（Phase 5A 差動ペア GUI 確認）**: `pcb_rules_applied.json` の `readbackNetRules` で `USB_COM_DP`/`USB_COM_DN` の差動ペア欄が `"default"` を指している（`default` 自体が `DIFF_USB_COM` と 100% 同一値 `0.20/0.25/0.35 mm`, 間隔 `0.15/0.15/0.20 mm`, 長さ差 `2.00 mm` で実効等価）。Phase 5A 差動配線着手時に EasyEDA GUI 上で `DIFF_USB_COM` 動作を目視確認すること。
- **`WARN-03`（原価試算・保守的側）**: `bom_lock.md` の 120 枚試算は `120` 個フラット参照で `\$4.9771`/枚としているが、実購入総数 `120 × Qty` 厳密ティア再計算では **`\$4.8647`/枚**（`-\$0.1124`/枚、目標上限 `\$6.50` に対し実残枠 `\$1.6353`/枚）。原価レポート改版時に `lot × Qty` 統一推奨。

---

## Phase 5（`5_route/`）案 β 運用申し送り（Phase 6 `verify_pcb_rules.py` 必須チェック項目）
- EasyEDA Pro GUI の Constraint Region 全 3 枠を撤去（0 個、`8858` §3.1 禁止帯 8 領域のみ維持）し、`J101.A9/B9`・`U101.5/6` の 2A 出口は Top 層 `Solid Region` 銅箔で接続、`POWER_2A (min 1.20 mm)`・`POWER_LOGIC (min 0.40 mm)`・全ビア `>= 0.30 mm` は EasyEDA 上で完全維持。
- `U301`（`0.40 mm` ピッチ QFN）のスムーズな引き出しのため、`ANALOG_SENSE`（`VBUS_ISENSE`, `VBUS_VSENSE`, `VBUS_EFUSE_SNS`, `VBUS_PROT_SNS`）および `ADX_P01_AIN`, `MCU_LED_PWM` の EasyEDA 上の `Safe Spacing` は `CLR_SIG_STD (0.18/0.15 mm)` へ調整済。**Phase 5 ライブレビュー ＆ Phase 6 `verify_pcb_rules.py` にて、`U301` 中心 `R > 2.5 mm` 枠外での `ANALOG_SENSE >= 0.35 mm`・`ADX_P01_AIN`/`MCU_LED_PWM >= 0.30 mm` 実測離隔を必ず決定論検証すること。**
