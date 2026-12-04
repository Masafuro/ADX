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
| **G2** | `2_pages/` | 全 44 親頁 `Schematic Ranking`（`#01..#44`）優先 PBP 生成・毎頁独立 PDF 監査・バッチ検収 | **`Frozen`** | `2026-12-04` | `masafuro` | [2_pages/approval.md](../2_pages/approval.md)（`2026/12/04 21:46`）：44/44 静的検証・122/122 NetPort・EasyEDA Pro Micro-Gate（実部品 278 + NT* 10, `nt_leak=0`）・44/44 独立 Read-Only PDF 監査 `PASS (FAIL: 0)` にて凍結 |
| **G3** | `3_nets/` | 統合 SCH DRC 0・`One Net, One Rule`・`pad_width_audit.json`・3-Way BOM・横断監査 | **`Frozen`** | `2026-12-04` | `masafuro` | [3_nets/approval.md](../3_nets/approval.md)（`2026/12/04 22:47`）：`Sandbox_VERSO4_INTEGRATED_87021`（44/44 R9 `[FRESH]`）・統合 SCH DRC `strictPass=true`・216/216 ネット・16/16 NetClass・6/6 差動ペア・`pad_width_audit` 969/969 `PASS`（`Constraint Region=0`）・実 PCB Live Pad DRC `0`・BFS 絶縁証明 `PASS`・3-Way BOM 278 点/67 LCSC（`NT*` 漏洩 `0`）・独立監査 [cross_page_audit.md](../3_nets/cross_page_audit.md) **`PASS WITH NOTES (FAIL: 0, NOTE: 3)`** にて凍結 |
| **G4** | `4_preplace/` | `92×100mm` 機構＆絶縁スリット（`>=5.0mm`）ロック・協働 Pre-Place | **`Frozen`** | `2026-12-04` | `masafuro` | [4_preplace/approval.md](../4_preplace/approval.md)（`2026/12/04 23:40`）：案 A（`92.0×100.0mm`・JLCPCB 100×100 最安枠・片面 PCBA 維持）・4 層有効化・M2.5 NPTH `4/4`・`5.0mm` 絶縁帯＋四隅禁止帯 `5/5 locked`・288/288 無衝突（最小離隔 `0.684mm`）・`copperTracks=0 / vias=0`・Live 非 Conn DRC `0` にて凍結 |
| **G5** | `5_route/` | 厳密 Net Ranking・小バッチ協働配線・`NT*` 同期・非 Conn DRC 0 | **`In Progress`** | — | — | 同率なし厳密 `Net Ranking`（`#01→#214`）確定 → `L1/L3/L4` 3 層（`L2=15` 連続 GND 聖域厳守）小バッチ配線・実機 DRC 0 検証を実行中 |
| **G6** | `6_finish/` | **電気的フィニッシュ**（4 層基準プレーン・専用ビア・Total DRC 0） | `Open` | — | — | — |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（`1MΩ` 抜き・スティッチ・`copper_lock_sha256`） | `Open` | — | — | `copper_lock_sha256`: *(未確定)* |
| **G8** | `8_ux_silk/` | 多角 UX レビュー・絶縁/極性シルク実装・ガイド整備・銅箔ハッシュ一致 | `Open` | — | — | — |
| **G9** | `9_release/` | 製造出図・`verify_reducer_pads.py`・独立バイナリ/DFM 監査・`release_jlcpcb/` | `Open` | — | — | — |
| **G10** | `10_bringup/` | 製造後実機受入・絶縁/OTG 電流/4 機能実測・校正・筐体組込 | `Open` | — | — | — |

---

## 2. G2（`2_pages/`）3M Parent 凍結台帳（全 44 頁・`Schematic Ranking` 付）

| Rank | Page ID | ページフォルダ | 親部品（v1.3 Ref / MPN / LCSC） | 搭載 `NT*` | 状態 | 独立 PDF 監査 | `sheet.json` SHA-256 (先頭 8) | 凍結日 |
| :-: | :-: | :--- | :--- | :--- | :-: | :-: | :-: | :-: |
| `#34 (B)` | **`S01`** | `S01_USB_OTG_16P` | `J0101` `UC09-0B16F00P11` (`C36936538`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S01_USB_OTG_16P/audit.md) | `75af14c3` | `2026-12-04` |
| `#40 (C)` | **`S02`** | `S02_USB_ESD` | `U0201` `USBLC6-2SC6` (`C2827654`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S02_USB_ESD/audit.md) | `dc08dafa` | `2026-12-04` |
| `#17 (A)` | **`S03`** | `S03_OTG_EFUSE` | `U0301` `TPS2553DDBVR` (`C521201`) | `N_NT0301/02` | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S03_OTG_EFUSE/audit.md) | `6124af9d` | `2026-12-04` |
| `#02 (S)` | **`S04`** | `S04_USB_ISOLATOR` | `U0401` `ADUM3160BRWZ-RL` (`C284149`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S04_USB_ISOLATOR/audit.md) | `722e7d05` | `2026-12-04` |
| `#01 (S)` | **`S05`** | `S05_ISO_DCDC_2W` | `PS0501` `F0505S-2WR3` (`C7465184`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S05_ISO_DCDC_2W/audit.md) | `ac926e3c` | `2026-12-04` |
| `#03 (S)` | **`S06`** | `S06_DUAL_LDO_ANA` | `U0601` `LM27762DSSR` (`C473398`) | `N_NT0601/02` | **`Frozen`** | [PASS (`FAIL:0, WARN:5`)](../2_pages/S06_DUAL_LDO_ANA/audit.md) | `4af01334` | `2026-12-04` |
| `#18 (A)` | **`S07`** | `S07_LDO_3V3_DIG` | `U0701` `TPS7A2033PDBVR` (`C2862740`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:1`)](../2_pages/S07_LDO_3V3_DIG/audit.md) | `ebe8e323` | `2026-12-04` |
| `#19 (A)` | **`S08`** | `S08_LDO_3V3_ANA` | `U0801` `TPS7A2033PDBVR` (`C2862740`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:1`)](../2_pages/S08_LDO_3V3_ANA/audit.md) | `dc34be49` | `2026-12-04` |
| `#13 (A)` | **`S09`** | `S09_VREF_2V5` | `U0901` `REF5025AIDGKR` (`C2156492`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S09_VREF_2V5/audit.md) | `70b86538` | `2026-12-04` |
| `#14 (A)` | **`S10`** | `S10_OPA_REF_OHM` | `U1001` `OPA2197IDR` (`C139363`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S10_OPA_REF_OHM/audit.md) | `62db4e6e` | `2026-12-04` |
| `#04 (S)` | **`S11`** | `S11_MCU_RP2354B` | `U1101` `RP2354B` (`C39843328`) | `N_NT1101/02` | **`Frozen`** | [PASS (`FAIL:0, WARN:6`)](../2_pages/S11_MCU_RP2354B/audit.md) | `b3f0a2d4` | `2026-12-04` |
| `#22 (A)` | **`S12`** | `S12_XTAL_12MHZ` | `Y1201` `X322512MSB4SI` (`C9002`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S12_XTAL_12MHZ/audit.md) | `f7786d3f` | `2026-12-04` |
| `#44 (C)` | **`S13`** | `S13_SW_BOOTSEL` | `SW1301` `TS-1187A-B-A-B` (`C318884`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S13_SW_BOOTSEL/audit.md) | `44689711` | `2026-12-04` |
| `#28 (B)` | **`S14`** | `S14_SR1_RLY_CTRL` | `U1401` `74HC595D,118` (`C5947`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S14_SR1_RLY_CTRL/audit.md) | `93f51593` | `2026-12-04` |
| `#29 (B)` | **`S15`** | `S15_SR2_SYS_CTRL` | `U1501` `74HC595D,118` (`C5947`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S15_SR2_SYS_CTRL/audit.md) | `09d21c6e` | `2026-12-04` |
| `#30 (B)` | **`S16`** | `S16_HBR_RLY1` | `U1601` `DRV8837DSGR` (`C39159`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S16_HBR_RLY1/audit.md) | `c263d5cc` | `2026-12-04` |
| `#31 (B)` | **`S17`** | `S17_HBR_RLY2` | `U1701` `DRV8837DSGR` (`C39159`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S17_HBR_RLY2/audit.md) | `fb2c36b0` | `2026-12-04` |
| `#32 (B)` | **`S18`** | `S18_HBR_RLY3` | `U1801` `DRV8837DSGR` (`C39159`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S18_HBR_RLY3/audit.md) | `82850f17` | `2026-12-04` |
| `#33 (B)` | **`S19`** | `S19_HBR_RLY4` | `U1901` `DRV8837DSGR` (`C39159`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S19_HBR_RLY4/audit.md) | `1b3a3dea` | `2026-12-04` |
| `#39 (C)` | **`S20`** | `S20_DRV_BUZZER` | `Q2001` `AO3400A` (`C20917`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S20_DRV_BUZZER/audit.md) | `87ded21d` | `2026-12-04` |
| `#23 (B)` | **`S21`** | `S21_RLY_ACDC` | `K2101` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S21_RLY_ACDC/audit.md) | `a607270a` | `2026-12-04` |
| `#24 (B)` | **`S22`** | `S22_RLY_CH1_ATT` | `K2201` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S22_RLY_CH1_ATT/audit.md) | `082cdd6c` | `2026-12-04` |
| `#25 (B)` | **`S23`** | `S23_RLY_CH2_ATT` | `K2301` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S23_RLY_CH2_ATT/audit.md) | `59a0d765` | `2026-12-04` |
| `#26 (B)` | **`S24`** | `S24_RLY_CH2_GEN` | `K2401` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:1`)](../2_pages/S24_RLY_CH2_GEN/audit.md) | `36c0289a` | `2026-12-04` |
| `#36 (C)` | **`S25`** | `S25_CLAMP_CH1` | `D2501` `BAV99,215` (`C2500`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S25_CLAMP_CH1/audit.md) | `6e5d4f5a` | `2026-12-04` |
| `#37 (C)` | **`S26`** | `S26_CLAMP_CH2` | `D2601` `BAV99,215` (`C2500`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S26_CLAMP_CH2/audit.md) | `d6bfba4e` | `2026-12-04` |
| `#27 (B)` | **`S27`** | `S27_PHOTOMOS_OHM` | `U2701` `AQY210SX` (`C126989`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S27_PHOTOMOS_OHM/audit.md) | `fa74a70f` | `2026-12-04` |
| `#12 (A)` | **`S28`** | `S28_AFE_STAGE1` | `U2801` `OPA2197IDR` (`C139363`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S28_AFE_STAGE1/audit.md) | `883fbd89` | `2026-12-04` |
| `#09 (S)` | **`S29`** | `S29_AFE_STG2_CH1` | `U2901` `OPA365AIDBVR` (`C96626`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S29_AFE_STG2_CH1/audit.md) | `1d2ae891` | `2026-12-04` |
| `#16 (A)` | **`S30`** | `S30_AFE_STG2_CH2` | `U3001` `OPA365AIDBVR` (`C96626`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S30_AFE_STG2_CH2/audit.md) | `289a686b` | `2026-12-04` |
| `#08 (S)` | **`S31`** | `S31_ADC_CH1` | `U3101` `MS9280` (`C1509021`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S31_ADC_CH1/audit.md) | `7fe740bc` | `2026-12-04` |
| `#15 (A)` | **`S32`** | `S32_ADC_CH2` | `U3201` `MS9280` (`C1509021`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S32_ADC_CH2/audit.md) | `51cf5315` | `2026-12-04` |
| `#05 (S)` | **`S33`** | `S33_DMM_ADS131M04` | `U3301` `ADS131M04IPWR` (`C2862562`) | `K_NT3301..04` | **`Frozen`** | [PASS (`FAIL:0, WARN:5`)](../2_pages/S33_DMM_ADS131M04/audit.md) | `12b0d0bf` | `2026-12-04` |
| `#06 (S)` | **`S34`** | `S34_HBR_RLY5` | `U3401` `DRV8837DSGR` (`C39159`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S34_HBR_RLY5/audit.md) | `11ebb865` | `2026-12-04` |
| `#07 (S)` | **`S35`** | `S35_RLY_SHUNT` | `K3501` `G6KU-2F-Y-TR DC5` (`C2153173`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S35_RLY_SHUNT/audit.md) | `90fbd204` | `2026-12-04` |
| `#10 (S)` | **`S36`** | `S36_DAC_MS9708` | `U3601` `MS9708` (`C1509022`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S36_DAC_MS9708/audit.md) | `57edb9e7` | `2026-12-04` |
| `#11 (A)` | **`S37`** | `S37_AWG_AMP` | `U3701` `LMH6643MAX/NOPB` (`C44880`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S37_AWG_AMP/audit.md) | `436e5f32` | `2026-12-04` |
| `#38 (C)` | **`S38`** | `S38_CLAMP_AWG` | `D3801` `BAV99,215` (`C2500`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:1`)](../2_pages/S38_CLAMP_AWG/audit.md) | `5051ba5e` | `2026-12-04` |
| `#35 (B)` | **`S39`** | `S39_EXP_IDC20P` | `CN3901` `2.54-2*10PBent Header` (`C9144`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S39_EXP_IDC20P/audit.md) | `773f46fe` | `2026-12-04` |
| `#20 (A)` | **`S40`** | `S40_LA_BUF` | `U4001` `SN74LVC8T245PWR` (`C27643`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:4`)](../2_pages/S40_LA_BUF/audit.md) | `d15c0e72` | `2026-12-04` |
| `#41 (C)` | **`S41`** | `S41_LA_ESD_LO` | `U4101` `SRV05-4` (`C558418`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S41_LA_ESD_LO/audit.md) | `da3c1de3` | `2026-12-04` |
| `#42 (C)` | **`S42`** | `S42_LA_ESD_HI` | `U4201` `SRV05-4` (`C558418`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:2`)](../2_pages/S42_LA_ESD_HI/audit.md) | `b5f5fbea` | `2026-12-04` |
| `#43 (C)` | **`S43`** | `S43_TRIG_ESD` | `U4301` `USBLC6-2SC6` (`C2827654`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S43_TRIG_ESD/audit.md) | `59fdf802` | `2026-12-04` |
| `#21 (A)` | **`S44`** | `S44_POD_PWR_SW` | `U4401` `TPS2553DDBVR` (`C521201`) | — | **`Frozen`** | [PASS (`FAIL:0, WARN:3`)](../2_pages/S44_POD_PWR_SW/audit.md) | `5674a6d6` | `2026-12-04` |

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
| `2026-12-04` | `FREEZE` | `G2` | [2_pages/approval.md](../2_pages/approval.md)（`21:46`）にて全 44 頁（実部品 278 + `NT*` 10）・44/44 独立 PDF 監査 `PASS (FAIL: 0)` を承認・凍結。G3（`3_nets/`）へ移行。 | `masafuro` |
| `2026-12-04` | `AUDIT / REMEDIATION` | `G3` | 統合 SCH（`Sandbox_VERSO4_INTEGRATED_87021`）構築・実 PCB 規則適用後、① 実 PCB Live Pad DRC にて `J0101` USB-C `B1/B12`–シェル間隙 `0.236mm` 違反 2 件を検知 → `CLR_GND_OTG=0.20mm` 調整（`TOPO-01` 5.0mm 絶縁維持）で Live DRC `0`、② 独立 Read-Only 監査にて `FAIL-1`（`I_IN_RAW` の `CTRL_RELAY_STD` 誤分類）＋ WARN 4 件を検知 → `I_IN_RAW -> SHUNT_4A`、`USB_ISO_VDD1 -> POWER_OTG_IN`、`TOPO-04/11`・`FW-01..04` 更新・実 PCB 再注入・デルタ再監査にて **`PASS WITH NOTES (FAIL: 0, NOTE: 3)`** 達成。 | `masafuro` |
| `2026-12-04` | `FREEZE` | `G3` | [3_nets/approval.md](../3_nets/approval.md)（`22:47`）にて統合 SCH DRC 0・`One Net, One Rule`・969/969 パッド幅監査・3-Way BOM・独立横断監査 `FAIL: 0` を承認・凍結。G4（`4_preplace/`）へ移行。 | `masafuro` |
| `2026-12-04` | `ANDON / MECH-UPGRADE` | `G4` | 初期 `82×83mm` 配置の密度レビューにて人間ディレクターより過密を指摘 → 定量確認で `ISO_MEAS` 領域が生ボディ `61.3%`・`+0.8mm` 余白込 `87.3%` と過密であることを確定。JLCPCB 4 層最安枠内・片面 PCBA 維持の **案 A（`92.0 × 100.0 mm`）** 拡張を承認受領（回路・ネット・BOM 変更ゼロ）。`ISO_MEAS` 生 `41.2%` / コートヤード `58.7%`・最小 3D 離隔 `0.684mm`・`AFE_AWG_ANALOG` MST `-31%`・Live 非 Conn DRC `0` で再構築完了。 | `masafuro` |
| `2026-12-04` | `FREEZE` | `G4` | [4_preplace/approval.md](../4_preplace/approval.md)（`23:40`）にて案 A（`92.0×100.0mm`・4 層有効化・5.0mm 絶縁帯ロック・288/288 無衝突・Live 非 Conn DRC `0`）を承認・凍結。G5（`5_route/`）へ移行。 | `masafuro` |
