<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 クロスページ・システムハードウェア独立監査レポート（Phase 3 統合ゲート / Rev 2）

- **Rev 1 監査実施日**: 2026-12-01（独立監査エージェント `conversationId: f3678ab3-b35c-4177-9e99-ba88e09a9292` → `FAIL: 2` により Phase 3 アンドン発動）
- **Rev 2 再監査実施日**: 2026-12-01（独立再監査エージェント `conversationId: ded7b5e6-8fd4-44ee-b058-2649df9f104a` / 別コンテキスト・Read-Only）
- **監査対象**: `hardware/SANDBOX/ADX/CORE-U_v2/`（全 14 頁 `S01`–`S14` Frozen、59 部品 / 30 品番、47 ネット、`Sandbox_ADX_CORE_U_v2_INTEGRATED`）
- **監査手法**: 一次証拠（全 14 `sheet.json` 実ディスク SHA-256、`sch_netlist_verify.json`、`sch_drc_report.json`、`sch_bom_easyeda.csv`、`net_inventory.json`、`net_rules.json`、`pcb_rules_applied.json`、`inject_pcb_net_rules.mjs`、`final_bom.csv`、`bom_lock.md`、`net_review.md`、`parts.sqlite`、原典 PDF データシート群、`ADX_PINOUT.md` / `attiny1616.md` / `rev6/spec.md` / `8858_formfactor.md`）による独立・敵対的システム横断監査

---

## 総合判定（Overall Verdict — Rev 2）

> **総合判定: `PASS WITH NOTES`（`FAIL`: 0 件 / `WARN`: 4 件 [引継] + 1 件 [Phase 4 留意] / `NOTE`: 5 件）** — **Phase 3 アンドン解除・Phase 4（`4_pcb/`）移行承認**
>
> - **回路図 14 頁の電気設計・3 Mode・12V OVLO・先挿し耐性・`ADX-BUS-SPEC-v5.0` 20 ピン・統合 SCH DRC (`strictPass=true`)・47/47 ネットリスト・3-Way Final BOM（59 部品 / 30 品番）**: **電気的 `FAIL` 0 件（14 頁凍結維持・非回帰 100% PASS）**。
> - **Rev 1 ブロッカー `AUD-01` (`FAIL`)・`AUD-02` (`FAIL`)・`AUD-03` (`WARN`)**: **全 3 件完全解消（CLOSED）**。EasyEDA Pro 実機ライブ未配線 PCB DRC で **全 59 部品パッド間違反 `0` 件**、`spacingMatrixSummary`（`Pad 0.15mm` / `Track 0.18–0.35mm` / `Board Outline 0.508mm`）・`readbackNetRules`（`ANALOG_SENSE 0.35mm`、個別上書き `ADX_P01_AIN`/`MCU_LED_PWM → CLR_030MM`）・`DIFF_USB_COM` 同期を一次データで確認済。
> - **Rev 2 敵対的深掘り検出（`AUD-12`, `AUD-13`）**:
>   - `AUD-12`（`TOPO-05` の `U101` HotRod VQFN-10 放熱記述誤記）：監査報告直後に `scripts/generate_net_rules.py` / `3_nets/net_rules.json` を訂正済（`U101` は中央 GND EP 無し・Pin 5/6 VBUS ベタ放熱、`U301.21` EP ビアは `|x|,|y| ≤ 0.42mm` 制約明記）。
>   - `AUD-13` ③（`bom_lock.md` の 5/10 枚試作単価ティア参照キー `min_qty` 修正）：`scripts/generate_final_bom.py` を訂正・再生成済（5 枚 `$15.4738`/枚、10 枚 `$10.3669`/枚、120 枚 `$4.9744`/枚 [残枠 `$1.5256`/枚]）。

---

## 0. Rev 1 → Rev 2 是正検証サマリ（Disposition Table）

| ID | Rev 1 判定 | Rev 2 判定 | 一次証拠に基づく検証結果 |
| :-: | :-: | :-: | :--- |
| **AUD-01** | **FAIL** | **CLOSED** | `inject_pcb_net_rules.mjs` (`makeSpacingRule`) にて 13×12 下三角行列の `(r=1,c=0)` (`Track↔SMD Pad`)・`(r=1,c=1)` (`SMD Pad↔SMD Pad`) を **`0.15 mm`** へ分離、`(r=0,c=0)` (`Track↔Track`) は `0.18–0.35 mm`、`r=11` (`Board Outline`) は `0.508 mm` に設定。`pcb_rules_applied.json` にて **`liveFootprintPadDrcErrorCount: 0`**（全 59 部品）を実証。`parts.sqlite` で THT/SLOT 保持 3 部品（`J401` 最小 `1.071 mm`, `J101` `1.969 mm`, `CN301` `1.016 mm`）も交差確認済。 |
| **AUD-02** | **FAIL** | **CLOSED** | `overwriteNetByNetRules()`（Beta API 空配列仕様）の代替として、EasyEDA ネイティブ `overwriteNetRules()` の `max(ruleA, ruleB)` 強制により重要離隔 4 ルールをすべて包含的強制：`USB_DIFF_FS → CLR_USB_DIFF_FS (0.30/0.15mm)`、`ANALOG_SENSE → CLR_ANALOG_SENSE (0.35/0.15mm)`、`POWER_2A → CLR_POWER_2A (0.25/0.15mm)`、個別ネット上書き `ADX_P01_AIN` / `MCU_LED_PWM → CLR_030MM (0.30/0.15mm)`（リードバック確認済）。`DIFF_USB_COM` も `differentialPair` (`isSetDefault: true`) と 1:1 同期済。 |
| **AUD-03** | **WARN** | **CLOSED** | `net_rules.json` `TOPO-01` を **`U201.4 (IN+) and U201.5 (IN-)`** へ訂正、`sch_netlist_verify.json`（`VBUS_EFUSE→U201.4`, `VBUS_PROT→U201.5`, `3V3→U201.3`）と完全一致を確認。 |
| **AUD-12** | *(Rev 2 新規)* | **WARN** *(文言訂正済・Phase 4 留意)* | `TOPO-05` が `U101 (HotRod VQFN-10)` へ「GND サーマルビア直下配置」と記載していた誤記を検出（`U101` の中央バーは `Pin 5 USB_POW_VBUS` / `Pin 6 VBUS_EFUSE` であり GND EP 無し）。`net_rules.json` の `TOPO-05` / `GND_PLANE` rationale は即座に訂正済。Phase 4 では **`U101` 直下 GND ビア厳禁**、および `U301.21` EP サーマルビア（`0.60mm OD`）は `CLR_ANALOG_SENSE` (`Via↔SMD Pad=0.35mm`) 準拠のため **`|x|,|y| ≤ 0.42 mm`** に収めること。 |
| **AUD-13** | *(Rev 2 新規)* | **NOTE** *(BOM 計算修正済)* | ① EasyEDA `overwriteNetRules()` は個別ネット行 `"Differential Pair"` を `"default"` 維持（本基板は差動 1 組のみで `default` 同期済・実害ゼロ）。② `makeSpacingRule()` `(r=12,c=11)` (`Hole↔Board Outline`) は次期改訂で `r===11 \|\| c===11` 化推奨（M3 穴は基板端 `6.0mm` のため実害ゼロ）、また Phase 4 で 0.40mm QFN パッドへの過剰ティアドロップ回避に留意。③ `generate_final_bom.py` の `min_qty` キー誤記（試作 5/10 枚単価過小表示）を修正・再生成済。 |

---

## 1. 全指摘事項一覧（Rev 1 + Rev 2 統合トラッカー）

| ID | 重要度 | 状態 | ドメイン / 対象頁 | 指摘内容（Finding） | 根拠（Evidence） | 推奨対策 / Phase 4 引継事項 |
| :-: | :-: | :-: | :--- | :--- | :--- | :--- |
| **AUD-01** | ~~FAIL~~ | **CLOSED** | PCB DRC ルール / `U301`, `U101`, `J401`, `U201` | `Safe Spacing` が `SMD Pad ↔ SMD Pad` へ一律適用され微細ピッチと衝突。 | Rev 1 `inject_pcb_net_rules.mjs` → Rev 2 で `0.15mm` 分離＆ライブ DRC **0 件** 実証。 | **解消済**（`pcb_rules_applied.json` 証拠凍結）。 |
| **AUD-02** | ~~FAIL~~ | **CLOSED** | PCB DRC ルール / `pcb_rules_applied.json` | `net_by_net_clearances` 4 ルール未注入・`DIFF_USB_COM` 未バインド。 | Rev 2 で `overwriteNetRules()` 経由により全 4 件厳格強制・リードバック確認済。 | **解消済**（`net_review.md` §3 に API 仕様明記）。 |
| **AUD-03** | ~~WARN~~ | **CLOSED** | Phase 4 トポロジ / `net_rules.json` (`S08`) | `TOPO-01` に `U201.3 (IN-)` の誤記。 | Rev 2 で `U201.4 (IN+) / U201.5 (IN-)` へ訂正・ネットリスト一致確認。 | **解消済**。 |
| **AUD-04** | **WARN** | **OPEN** *(Bring-Up)* | 耐熱・ディレーティング / `S02` (`U402`), `S03` (`J401`), `S06` (`J101`) | **Mode 1 (`-40〜+85℃`) における `CH342K` の `VIO` 常時通電による 20℃ ディレーティング前提の乖離**（および Type-C コネクタ 2 点の `+85℃` 上限）。 | `U402.7 (VIO)` が `3V3` 常時給電（`TA = -40〜+85℃`、`+85℃` 稼働時マージン `0℃`）。`J101`/`J401` 公称 `-40〜+85℃`。 | `spec.md` §2.2 の熱根拠更新、および恒温槽 `+85℃` 実証試験で `CH342K VIO` リークと復帰動作を必須確認。 |
| **AUD-05** | **WARN** | **OPEN** *(FW 規約)* | クロスページ I/F / `S05` (`U404`) ↔ `S09` (`U301`) ↔ `S12` (`Q501`) | **`USB_COM_DET` → `ATtiny1616 PB5` (`U301.9`) 直結による FW 誤設定時バス衝突リスク**。 | `USB_COM_DET = [U404.4, U301.9, Q501.1, R508.1]`（`U404 ±24mA` 対 `PB5` 誤出力時 `30–50mA` 衝突）。 | `ADX_CORE_U_rev6.h`・FW ガイドで `PB5` 出力駆動厳禁を明記。次期改訂で `10kΩ` 直列抵抗推奨。 |
| **AUD-06** | **WARN** | **OPEN** *(Bring-Up)* | クロスページ動作 / `S02` (`U402`, `D402`) ↔ `S09` (`U301`) | **`CH342K` 非接続時 (`VDD5=0V, VIO=3.3V`) の `TXD0`/`TXD1` ピン状態がデータシート上未明記**。 | WCH `CH342` Ver.1E §5.2/§5.4 はハードウェアリセット・`VIO` 逆流ゼロと記載するが個別出力インピーダンス表なし。 | 初号機 Bring-Up 最優先項目として `USB-COM` 非接続・挿抜過渡時に `MCU_UPDI (PA0)` と `MCU_USB_RX (PB3)` の `3.3V` 安定維持をオシロ実測。 |
| **AUD-07** | **WARN** | **OPEN** *(受容記録)* | サージ保護 / `S04` (`U401`) ↔ `S05` (`U404`) | **`U401 (USBLC6-2SC6)` `8/20µs` サージクランプ時 (`11–12V`) に `U404.2 (USB_COM_DET_IN)` が `7.5–8.2V` となり絶対最大 `7.0V` を過渡超過**。 | `R403=47kΩ / R404=100kΩ` 分圧で流入電流は `≤ 106µA`（ラッチアップ耐量 `±100mA` に対し約 1000 倍余裕）。 | PC 5V 専用前提としてリスク受容を記録維持（将来厳密化時は `R403=82kΩ` 化で `6.59V < 7.0V`）。 |
| **AUD-12** | **WARN** | **OPEN** *(Phase 4)* | Phase 4 熱・ビア配置 / `U101` (`S01`), `U301` (`S09`) | **`U101` 直下 GND ビア厳禁（HotRod VBUS バーのため）**、および **`U301.21` EP サーマルビア座標制約**（`net_rules.json` `TOPO-05` 文言は訂正済）。 | `U101` 中央バーは `Pin 5/6` (`VBUS`)。`U301` 外周パッド内端 `±1.0745mm` のため `0.60mm OD` ビアは `CLR_ANALOG_SENSE (0.35mm)` 下で `\|x\|,\|y\| ≤ 0.42mm`。 | Phase 4 で `U101` は Pin 5/6 Top ベタ放熱、`U301.21` ビアは `\|x\|,\|y\| ≤ 0.42mm`、`U402.11` へ GND サーマルビアを配置。 |
| **AUD-08** | **NOTE** | **OPEN** *(Doc 同期)* | 仕様書同期 / `rev6/spec.md`, `attiny1616.md` | 上位仕様書に旧アーキテクチャ記述（`SN74LV4066A`, `AO3401A`, `2N7002` 等）が残存。 | CORE-U v2 実回路構成へ確定済。 | Phase 4 完了前に `rev6/spec.md` / `attiny1616.md` §3 を v2 実回路へ同期改訂。 |
| **AUD-09** | **NOTE** | **OPEN** *(Bring-Up)* | LED 視認性 / `S01` (`U101`) ↔ `S11` (`LED501`) | 5V 時過電流 / 逆流阻止（RCB）時の `LED501` 赤電流が `0.34–0.43 mA` と控えめ。Dual-Power 同時接続時は赤＋緑（黄/橙）点灯。 | `R504=5.1kΩ` + `R507=10kΩ`、TI `TPS25947` 表 8-3。 | 試作機で視認性確認し、Dual-Power 時黄/橙点灯をユーザー仕様へ明記。 |
| **AUD-10** | **NOTE** | **OPEN** *(DFM/仕様)* | 実装 DFM・電源余裕 / `S06` (`J101`), `S07` (`U102`) | ① `J101` THT シェル足長 `0.95 mm`（板厚 `1.6 mm` 非貫通）。② `TPS70933` `150mA` 時 `VDO_max = 1.40V`。 | `C52711237` 図面・`TPS70933` `SBVS186G` p.6（本体定常負荷は `~6–10 mA`）。 | ① JLCPCB Paste-in-Hole 強度確認。② 拡張バス GPIO 3.3V 引抜合計 `≤ 50–80 mA` 目安。 |
| **AUD-11** | **NOTE** | **OPEN** *(保守制約)* | 工場書込・保守 / `S02` (`U402`) ↔ `S09` (`U301`) | **12V HV-UPDI 印加厳禁**（`U402.9 RXD0` 直結・Abs Max `3.8V`）。 | `MCU_UPDI = [U402.9, D402.2, U301.19, R301.2]`。 | `FUSE.SYSCFG0.RSTPINCFG = 0x1` 固定・12V HV 禁止を資料明記。 |
| **AUD-13** | **NOTE** | **OPEN** *(ツール注記)* | EasyEDA API・スクリプト細部 / `inject_pcb_net_rules.mjs` | ① `USB_COM_DP/DN` の `"Differential Pair": "default"` 維持仕様（`default` 同期済）。② `(r=12,c=11)` 次期修正＆0.40mm QFN ティアドロップ回避留意。（③ BOM 試作ティア計算は修正済） | `pcb_rules_applied.json` L899/918, `pcb_drc_probe.json` L39–40。 | 将来 2 組目の差動ペア追加時は UI バインド確認。Phase 4 で 0.40mm QFN への過剰ティアドロップ回避。 |

---

## 2. クロスページ電気・回り込み / 異常モード監査結果（全 5 チェック）

### 2.1 Mode 1（Full Embedded: IDC 20P `VBUS_PROT = 4.5–5.5V`、`USB-POW`/`USB-COM` 未接続）
- **`U101 (TPS259470ARPWR)` 真の逆流阻止**: **PASS**。`IREVLKG(OFF)` は `4.86 µA typ @ 12V`（`5.5V` で `< 5µA`）。上流 `USB_POW_VBUS` は `(R103+R104) || (R105+R106) = 31.4 kΩ` で `< 0.16 V` に保持され、逆給電・赤 LED 誤点灯ゼロ。
- **`U201 (TP181A2-CR)` 逆流検知**: **PASS**。`VBUS_ISENSE ≈ 0V`（`< 15mV`）で Mode 1 自己認識成立。
- **`U402 (CH342K)` / `D402` / `R301`・`R302`**: **PASS WITH NOTES（`AUD-04`, `AUD-06`）**。
- **`U404 (SN74LVC1G17)` / `Q501` / `PB5`**: **PASS**。`USB_COM_DET = 0V`、`Q501` 完全 OFF、`PB5 = LOW`。

### 2.2 Mode 2（`USB-POW = 5V 2A`）＆ 12V 誤挿し（OVLO 遮断）
- **通常 `4.5–5.5V` 窓**: **PASS**（UVLO `≤ 4.16V < 4.50V`, OVLO `≥ 5.725V > 5.50V`, `ILIM ≈ 2.78A`, `DVDT ~0.9V/ms`）。
- **12V 誤挿し露出部品の全数耐圧・電力確認**: `J101`, `D101`, `C102`, `C101`, `R103–R106`, `U101.5`, `R504`, `LED501`, `R507`, `U101.3/4`, `D102` **すべて PASS**。

### 2.3 Mode 3（`USB-POW` + `USB-COM`）＆ 無通電先挿し（`3V3 = 0V`, `USB-COM = 5V`）
- **無通電先挿し**: **PASS**（`CH342K` は `VIO=0V < VRVIO` でハードウェアリセット・逆流ゼロ、`U404` は `IOFF ≤ 10µA`・`R508=100kΩ` で `0V` 固定）。

### 2.4 3V3 電源バジェット ＆ 5V→3.3V インターフェース整合
- `TPS70933` (`150 mA` max) に対し本体定常負荷 `~5–10 mA`（`< 7%`）、出力容量実効 `~4.5–5.5µF`（安定領域中央）。全 5V↔3.3V 境界正常（`AUD-05`, `AUD-07` 注記あり）。

### 2.5 統合 DRC・ネットリスト・命名・SHA-256 鮮度・温度定格（全 59 部品）
- `sch_drc_report.json`: `strictPass = true` (0 件) / `sch_netlist_verify.json`: `ok = true` (47/47 一致) / 全 14 頁 SHA-256 一致 / 旧ネット名残存 0 件。
- 56/59 部品が `-40〜+105℃` 以上（残り 3 点 `U402`/`J101`/`J401` は `-40〜+85℃`、詳細は `AUD-04`）。

---

## 3. `ADX-BUS-SPEC-v5.0` 20 ピン End-to-End 導通検証マトリクス

**20 / 20 ピン完全一致（スワップ 0 件、`PA0` 非露出確認済）**：

| IDC Pin | 規格論理 ID / 機能 | 統合ネット名 | 接続先 `U301` QFN ピン / ポート | 判定 |
| :-: | :--- | :--- | :--- | :-: |
| **1** | `GND`（Edge Shield / P01 Guard ①） | `GND` | `U301.3 (GND)`, `U301.21 (EP)` | **PASS** |
| **2** | `P01` (`AIN` / DAC0) | `ADX_P01_AIN` | `U301.7` (`PA6`) | **PASS** |
| **3** | `GND`（P01 Guard ② / P02 Guard ①） | `GND` | `U301.3`, `U301.21` | **PASS** |
| **4** | `P02` (`EXTCLK` / TCB1) | `ADX_P02_CLK` | `U301.2` (`PA3`) | **PASS** |
| **5** | `GND`（P02 Guard ② / UART Shield） | `GND` | `U301.3`, `U301.21` | **PASS** |
| **6** | `P03` (`UART_DE` / XDIR) | `ADX_P03_DE` | `U301.5` (`PA4`) | **PASS** |
| **7** | `P04` (`UART_TX` / Alt TxD) | `ADX_P04_TX` | `U301.20` (`PA1`) | **PASS** |
| **8** | `P05` (`UART_RX` / Alt RxD / LUT0-IN2) | `ADX_P05_RX` | `U301.1` (`PA2`) | **PASS** |
| **9** | `P06` (`I2C_SCL`) | `ADX_P06_SCL` | `U301.14` (`PB0`) | **PASS** |
| **10** | `P07` (`I2C_SDA`) | `ADX_P07_SDA` | `U301.13` (`PB1`) | **PASS** |
| **11** | `GND`（I2C / SPI Boundary） | `GND` | `U301.3`, `U301.21` | **PASS** |
| **12** | `P08` (`SPI_CS`) | `ADX_P08_CS` | `U301.18` (`PC3`) | **PASS** |
| **13** | `P09` (`SPI_MOSI`) | `ADX_P09_MOSI` | `U301.17` (`PC2`) | **PASS** |
| **14** | `P10` (`SPI_MISO`) | `ADX_P10_MISO` | `U301.16` (`PC1`) | **PASS** |
| **15** | `P11` (`SPI_SCK`) | `ADX_P11_SCK` | `U301.15` (`PC0`) | **PASS** |
| **16** | `GND`（VBUS Short-Circuit Barrier） | `GND` | `U301.3`, `U301.21` | **PASS** |
| **17–20** | `VBUS`（4.5–5.5V 双方向幹線 2×2） | `VBUS_PROT` | `R201.2`, `U102.1`, `D103.1`, `C104.1`, `U201.5`, `R202.1`, LED 系 | **PASS** |
| *(非露出)* | `PA0 (UPDI)` | `MCU_UPDI` | `U301.19`, `U402.9`, `D402.2`, `R301.2`（`CN301` 接続 0） | **PASS** |

---

## 4. PCB クリアランス vs 微細ピッチパッド寸法 照合結果（Rev 2 是正後：全品 PASS・ライブ DRC 0 件）

| 部品 | パッケージ / ピッチ | 隣接異ネットパッド対 | 実測エッジ間ギャップ | Rev 2 `Pad` 離隔 | 余裕量（実測 − 規則） | ライブ DRC / 判定 |
| :--- | :--- | :--- | :---: | :---: | :---: | :-: |
| **`U301`** (`ATtiny1616`) | QFN-20-EP `0.40mm` | Pin 6/7/8/9/21/5/2/3/4 隣接 | **`0.198–0.249 mm`** | **`0.150 mm`** | **`+0.048 〜 +0.099 mm`** | **0 件 / PASS** |
| **`U101`** (`TPS259470A`) | VQFN-10 `0.45mm` | Pin 5 (`USB_POW_VBUS`) ↔ Pin 6 (`VBUS_EFUSE`) 等 | **`0.198–0.230 mm`** | **`0.150 mm`** | **`+0.048 〜 +0.080 mm`** | **0 件 / PASS** |
| **`J401`** (`USB-C 16P`) | SMD `0.50mm` + THT Shell | SMD 隣接 / Shell↔SMD (`1.071 mm`) | **`0.198–0.201 mm`** | **`0.150 mm`** | **`+0.048 〜 +0.051 mm`** | **0 件 / PASS** |
| **`U201`** (`TP181A2-CR`) | SC-70-6 `0.65mm` | Pin 6 (`VBUS_ISENSE`) ↔ Pin 5 (`VBUS_PROT`) | **`0.299 mm`** | **`0.150 mm`** | **`+0.149 mm`** | **0 件 / PASS** |
| `U401` / `U402` / `U404` / `J101` / `CN301` | `0.95–2.54mm` | 各隣接 SMD / THT パッド | `0.299–1.969 mm` | **`0.150 mm`** *(THT: `0.18–0.35mm`)* | `+0.149 mm` 以上 | **0 件 / PASS** |
