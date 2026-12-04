<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-4 仕様・工程凍結台帳（Freeze Ledger）

- **適用規約**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [plan/development_plan.md](development_plan.md)
- **G2 状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`
- **基本原則**: `approval.md` の作成および `Frozen` 認定は **人間ディレクターのみ** が行う（AI による自己承認禁止）。

---

## 1. Macro Gate（G0 〜 G10）凍結状態一覧

| Gate | フォルダ | スコープ | 状態 | 凍結日 | 承認者 | 備考・ハッシュ / 証跡 |
| :-: | :--- | :--- | :-: | :-: | :-: | :--- |
| **G0** | `0_concept/` | 企画・仕様・部品棚（`parts.sqlite`＋原本 PDF）・MCP プリフライト | **`Frozen`** | `2026-12-04` | `masafuro` | [0_concept/approval.md](../0_concept/approval.md)（`2026/12/04 17:40`）：初期登録＋PDF 有効・MCP `doctor` OK・`RED` 7 デバイス＆主要 22 部品解決済 |
| **G1** | `1_architecture/` | 3M Parent マニフェスト（44 頁）・v1.3 記名・NetPort 契約・`NT*`/`K_NT*` 10 点マップ | **`Frozen` (`v1.1` + G2承認差分 `v1.2`)** | `2026-12-04` | `masafuro` | [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/04 18:29`）：`v1.1` 再承認＋G2 各アンドン承認による `v1.2` 定格/安全改善（全 44 頁 `S01..S44` 不変・Active 69 品 100% 原本 PDF/UUID/ピン一致） |
| **G2** | `2_pages/` | 全 44 親頁 `Schematic Ranking`（`#01..#44`）優先 PBP 生成・毎頁独立 PDF 監査・バッチ検収 | **`Ready for Approval` (`44/44 Audited, FAIL:0`)** | — | *(人間承認待)* | 全 44 頁 `check_sheets_static.py --strict-cross-page` PASS（122/122 NetPort 完全一致）・44/44 EasyEDA Pro レンダリング & Micro-Gate PASS（実部品 278 + NT* 10, `nt_leak=0`, 非Dangling DRC=0）・**44/44 独立 Read-Only PDF 監査 `PASS (FAIL: 0)`**。`2_pages/approval.md` 待機中 |
| **G3** | `3_nets/` | 統合 SCH DRC 0・`One Net, One Rule`・`pad_width_audit.json`・3-Way BOM・横断監査 | `Open` | — | — | `GND_OTG`↔`GND_ISO` 非結合証明必須 |
| **G4** | `4_preplace/` | `82×83mm` 機構＆絶縁スリット（`>=5.0mm`）ロック・協働 Pre-Place | `Open` | — | — | — |
| **G5** | `5_route/` | 厳密 Net Ranking・小バッチ協働配線・`NT*` 同期・非 Conn DRC 0 | `Open` | — | — | — |
| **G6** | `6_finish/` | **電気的フィニッシュ**（4 層基準プレーン・専用ビア・Total DRC 0） | `Open` | — | — | — |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（`1MΩ` 抜き・スティッチ・`copper_lock_sha256`） | `Open` | — | — | `copper_lock_sha256`: *(未確定)* |
| **G8** | `8_ux_silk/` | 多角 UX レビュー・絶縁/極性シルク実装・ガイド整備・銅箔ハッシュ一致 | `Open` | — | — | — |
| **G9** | `9_release/` | 製造出図・`verify_reducer_pads.py`・独立バイナリ/DFM 監査・`release_jlcpcb/` | `Open` | — | — | — |
| **G10** | `10_bringup/` | 製造後実機受入・絶縁/OTG 電流/4 機能実測・校正・筐体組込 | `Open` | — | — | — |

---

## 2. G2（`2_pages/`）3M Parent 凍結台帳（全 44 頁・`Schematic Ranking` 付）

| Rank | Page ID | ページフォルダ | 親部品（v1.3 Ref / MPN / LCSC） | 搭載 `NT*` | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| `#34 (B)` | **`S01`** | `S01_USB_OTG_16P` | `J0101` `UC09-0B16F00P11` (`C36936538`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S01_USB_OTG_16P/audit.md) | `75af14c3` | — |
| `#40 (C)` | **`S02`** | `S02_USB_ESD` | `U0201` `USBLC6-2SC6` (`C2827654`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S02_USB_ESD/audit.md) | `dc08dafa` | — |
| `#17 (A)` | **`S03`** | `S03_OTG_EFUSE` | `U0301` `TPS2553DDBVR` (`C521201`) | `N_NT0301/02` | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S03_OTG_EFUSE/audit.md) | `6124af9d` | — |
| `#02 (S)` | **`S04`** | `S04_USB_ISOLATOR` | `U0401` `ADUM3160BRWZ-RL` (`C284149`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S04_USB_ISOLATOR/audit.md) | `722e7d05` | — |
| `#01 (S)` | **`S05`** | `S05_ISO_DCDC_2W` | `PS0501` `F0505S-2WR3` (`C7465184`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S05_ISO_DCDC_2W/audit.md) | `ac926e3c` | — |
| `#03 (S)` | **`S06`** | `S06_DUAL_LDO_ANA` | `U0601` `LM27762DSSR` (`C473398`) | `N_NT0601/02` | `Audited` | [PASS (`FAIL:0, WARN:5`)](../2_pages/S06_DUAL_LDO_ANA/audit.md) | `4af01334` | — |
| `#18 (A)` | **`S07`** | `S07_LDO_3V3_DIG` | `U0701` `TPS7A2033PDBVR` (`C2862740`) | — | `Audited` | [PASS (`FAIL:0, WARN:1`)](../2_pages/S07_LDO_3V3_DIG/audit.md) | `ebe8e323` | — |
| `#19 (A)` | **`S08`** | `S08_LDO_3V3_ANA` | `U0801` `TPS7A2033PDBVR` (`C2862740`) | — | `Audited` | [PASS (`FAIL:0, WARN:1`)](../2_pages/S08_LDO_3V3_ANA/audit.md) | `dc34be49` | — |
| `#13 (A)` | **`S09`** | `S09_VREF_2V5` | `U0901` `REF5025AIDGKR` (`C2156492`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S09_VREF_2V5/audit.md) | `70b86538` | — |
| `#14 (A)` | **`S10`** | `S10_OPA_REF_OHM` | `U1001` `OPA2197IDR` (`C139363`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S10_OPA_REF_OHM/audit.md) | `62db4e6e` | — |
| `#04 (S)` | **`S11`** | `S11_MCU_RP2354B` | `U1101` `RP2354B` (`C39843328`) | `N_NT1101/02` | `Audited` | [PASS (`FAIL:0, WARN:6`)](../2_pages/S11_MCU_RP2354B/audit.md) | `b3f0a2d4` | — |
| `#22 (A)` | **`S12`** | `S12_XTAL_12MHZ` | `Y1201` `X322512MSB4SI` (`C9002`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S12_XTAL_12MHZ/audit.md) | `f7786d3f` | — |
| `#44 (C)` | **`S13`** | `S13_SW_BOOTSEL` | `SW1301` `TS-1187A-B-A-B` (`C318884`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S13_SW_BOOTSEL/audit.md) | `44689711` | — |
| `#28 (B)` | **`S14`** | `S14_SR1_RLY_CTRL` | `U1401` `74HC595D,118` (`C5947`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S14_SR1_RLY_CTRL/audit.md) | `93f51593` | — |
| `#29 (B)` | **`S15`** | `S15_SR2_SYS_CTRL` | `U1501` `74HC595D,118` (`C5947`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S15_SR2_SYS_CTRL/audit.md) | `09d21c6e` | — |
| `#30 (B)` | **`S16`** | `S16_HBR_RLY1` | `U1601` `DRV8837DSGR` (`C39159`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S16_HBR_RLY1/audit.md) | `c263d5cc` | — |
| `#31 (B)` | **`S17`** | `S17_HBR_RLY2` | `U1701` `DRV8837DSGR` (`C39159`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S17_HBR_RLY2/audit.md) | `fb2c36b0` | — |
| `#32 (B)` | **`S18`** | `S18_HBR_RLY3` | `U1801` `DRV8837DSGR` (`C39159`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S18_HBR_RLY3/audit.md) | `82850f17` | — |
| `#33 (B)` | **`S19`** | `S19_HBR_RLY4` | `U1901` `DRV8837DSGR` (`C39159`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S19_HBR_RLY4/audit.md) | `1b3a3dea` | — |
| `#39 (C)` | **`S20`** | `S20_DRV_BUZZER` | `Q2001` `AO3400A` (`C20917`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S20_DRV_BUZZER/audit.md) | `87ded21d` | — |
| `#23 (B)` | **`S21`** | `S21_RLY_ACDC` | `K2101` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S21_RLY_ACDC/audit.md) | `a607270a` | — |
| `#24 (B)` | **`S22`** | `S22_RLY_CH1_ATT` | `K2201` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S22_RLY_CH1_ATT/audit.md) | `082cdd6c` | — |
| `#25 (B)` | **`S23`** | `S23_RLY_CH2_ATT` | `K2301` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S23_RLY_CH2_ATT/audit.md) | `59a0d765` | — |
| `#26 (B)` | **`S24`** | `S24_RLY_CH2_GEN` | `K2401` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | `Audited` | [PASS (`FAIL:0, WARN:1`)](../2_pages/S24_RLY_CH2_GEN/audit.md) | `36c0289a` | — |
| `#36 (C)` | **`S25`** | `S25_CLAMP_CH1` | `D2501` `BAV99,215` (`C2500`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S25_CLAMP_CH1/audit.md) | `6e5d4f5a` | — |
| `#37 (C)` | **`S26`** | `S26_CLAMP_CH2` | `D2601` `BAV99,215` (`C2500`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S26_CLAMP_CH2/audit.md) | `d6bfba4e` | — |
| `#27 (B)` | **`S27`** | `S27_PHOTOMOS_OHM` | `U2701` `AQY210SX` (`C126989`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S27_PHOTOMOS_OHM/audit.md) | `fa74a70f` | — |
| `#12 (A)` | **`S28`** | `S28_AFE_STAGE1` | `U2801` `OPA2197IDR` (`C139363`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S28_AFE_STAGE1/audit.md) | `883fbd89` | — |
| `#09 (S)` | **`S29`** | `S29_AFE_STG2_CH1` | `U2901` `OPA365AIDBVR` (`C96626`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S29_AFE_STG2_CH1/audit.md) | `1d2ae891` | — |
| `#16 (A)` | **`S30`** | `S30_AFE_STG2_CH2` | `U3001` `OPA365AIDBVR` (`C96626`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S30_AFE_STG2_CH2/audit.md) | `289a686b` | — |
| `#08 (S)` | **`S31`** | `S31_ADC_CH1` | `U3101` `MS9280` (`C1509021`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S31_ADC_CH1/audit.md) | `7fe740bc` | — |
| `#15 (A)` | **`S32`** | `S32_ADC_CH2` | `U3201` `MS9280` (`C1509021`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S32_ADC_CH2/audit.md) | `51cf5315` | — |
| `#05 (S)` | **`S33`** | `S33_DMM_ADS131M04` | `U3301` `ADS131M04IPWR` (`C2862562`) | `K_NT3301..04` | `Audited` | [PASS (`FAIL:0, WARN:5`)](../2_pages/S33_DMM_ADS131M04/audit.md) | `12b0d0bf` | — |
| `#06 (S)` | **`S34`** | `S34_HBR_RLY5` | `U3401` `DRV8837DSGR` (`C39159`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S34_HBR_RLY5/audit.md) | `11ebb865` | — |
| `#07 (S)` | **`S35`** | `S35_RLY_SHUNT` | `K3501` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S35_RLY_SHUNT/audit.md) | `90fbd204` | — |
| `#10 (S)` | **`S36`** | `S36_DAC_MS9708` | `U3601` `MS9708` (`C1509022`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S36_DAC_MS9708/audit.md) | `57edb9e7` | — |
| `#11 (A)` | **`S37`** | `S37_AWG_AMP` | `U3701` `LMH6643MAX/NOPB` (`C44880`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S37_AWG_AMP/audit.md) | `436e5f32` | — |
| `#38 (C)` | **`S38`** | `S38_CLAMP_AWG` | `D3801` `BAV99,215` (`C2500`) | — | `Audited` | [PASS (`FAIL:0, WARN:1`)](../2_pages/S38_CLAMP_AWG/audit.md) | `5051ba5e` | — |
| `#35 (B)` | **`S39`** | `S39_EXP_IDC20P` | `CN3901` `2.54-2*10PBent Header` (`C9144`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S39_EXP_IDC20P/audit.md) | `773f46fe` | — |
| `#20 (A)` | **`S40`** | `S40_LA_BUF` | `U4001` `SN74LVC8T245PWR` (`C27643`) | — | `Audited` | [PASS (`FAIL:0, WARN:4`)](../2_pages/S40_LA_BUF/audit.md) | `d15c0e72` | — |
| `#41 (C)` | **`S41`** | `S41_LA_ESD_LO` | `U4101` `SRV05-4` (`C558418`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S41_LA_ESD_LO/audit.md) | `da3c1de3` | — |
| `#42 (C)` | **`S42`** | `S42_LA_ESD_HI` | `U4201` `SRV05-4` (`C558418`) | — | `Audited` | [PASS (`FAIL:0, WARN:2`)](../2_pages/S42_LA_ESD_HI/audit.md) | `b5f5fbea` | — |
| `#43 (C)` | **`S43`** | `S43_TRIG_ESD` | `U4301` `USBLC6-2SC6` (`C2827654`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S43_TRIG_ESD/audit.md) | `59fdf802` | — |
| `#21 (A)` | **`S44`** | `S44_POD_PWR_SW` | `U4401` `TPS2553DDBVR` (`C521201`) | — | `Audited` | [PASS (`FAIL:0, WARN:3`)](../2_pages/S44_POD_PWR_SW/audit.md) | `5674a6d6` | — |

---

## 3. 解凍（Unfreeze）・アンドン停止・公式 Waiver 履歴（追記専用）

| 日時 | 種別 | 対象 Gate | 概要・原因・判断根拠 | 承認 |
| :--- | :---: | :-: | :--- | :-: |
| `2026-12-04` | `INIT` | `Plan` | `ANDON v0.4` に基づき `hardware/SANDBOX/SPECIAL/VERSO-4/plan/` を初期化。 | — |
| `2026-12-04` | `ANDON / UNFREEZE` | `G1` | G2 前 EasyEDA 実測プローブで `C130011` (`OPA2365AIDR`, 3/8) ＆ `C478382` (`LMH6643MMX`, 5/8) のマルチパートシンボル欠落を検知し即停止。単一シンボル品 `C96626` (`OPA365AIDBVR`, 5/5)×2 ＆ `C44880` (`LMH6643MAX/NOPB`, 8/8) へ差替・Zone E 連番 `S01..S44`（全 44 頁）へ `v1.1` 改訂。 | `masafuro` |
| `2026-12-04` | `FREEZE` | `G1` | `1_architecture/approval.md` にて G1 `v1.1` 再承認・凍結（`18:29`）。`ANDON v0.5` 改訂により `Schematic Ranking`（`#01..#44`・Tier S/A/B/C）を導入。 | `masafuro` |
| `2026-12-04` | `ANDON / G2-TIER-S` | `G2` | Tier S 原本 PDF 検疫で ① YLPTEC `F0505S-2WR3` (`C19724332`) の Pin 1/2 極性自己矛盾、② `S34/S35` 負電流時 MOSFET リーク（`AO3400A` `Vgs(th)`）、③ `MS9280`/`OPA365` 基準電位整合（`1V0_MID`）、④ `ADS131M04`/`MS9708` `220nF` を検知。EVISUN `C7465184`・第 5 リレー (`DRV8837`+`G6KU-2F-Y`) 等を承認・反映し Tier S 10/10 `PASS (FAIL: 0)`。 | `masafuro` |
| `2026-12-04` | `ANDON / G2-BOOT` | `G2` | `74HC595` ブート時グリッチ対策として `GPIO46 -> SR_OE_N` (`10kΩ` PU)・`S15 Bit 7 -> LA_DIR`・`LED1501 = 3V3_DIG` 電源 LED 化を承認・反映（追加部品 0 点）。 | `masafuro` |
| `2026-12-04` | `ANDON / G2-TIER-A` | `G2` | Tier A 独立 PDF 監査で 4 頁 `FAIL` を検知：① `S37` `LMH6643` ChB CMVR 上限超過 (`+2.95V > +2.60V`) → ChA `G=1` + ChB 反転 `G=-3` (`V_CM=0V`) + `2×100Ω` (`50Ω/200mW`)、② `S07/S08` `LP5907` `COUT MAX=10µF` 超過 (`28.4/45.9µF`) → TI `TPS7A2033PDBVR` (`C2862740`, `COUT max 200µF`)、③ `S44` `SY6280AAC` `ILIM min=400mA` 違反 → 既採用 TI `TPS2553DDBVR` (`C521201`) + `232kΩ` (`C227719`, `117mA nom`) へ統合。再監査 5/5 `PASS (FAIL: 0)`。 | `masafuro` |
| `2026-12-04` | `ANDON / G2-TIER-B` | `G2` | Tier B 独立 PDF 監査で 4 頁 `FAIL` を検知：① `S22/S23` `C282071` (`50V`) が `57.01V DC` 連続印加 → Murata `GQM1875C2E4R7BB12D` (`C2294341`, `4.7pF ±0.1pF 250V C0G`)、② `S27` `GAQY212GS` (`60V` Abs Max) が `-60V` 時 `62.5V DC` 印加 → Panasonic `AQY210SX` (`C126989`, `350V SOP-4`)、③ `S15` `R1503/R1504` (`100kΩ`) が `MS9708` 内部 PD に負ける → `10kΩ 1%` (`C25804`)。再監査 5/5 `PASS (FAIL: 0)`、全 **44/44 頁 `Audited (FAIL: 0)`** 達成。 | `masafuro` |
