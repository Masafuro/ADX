<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 G2 `Schematic Ranking`（同率なし厳密施工順 `#01 → #18`）

- **適用規約**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）
- **G1 凍結ベースライン**: [1_architecture/approval.md](../1_architecture/approval.md)（`2026/12/05 09:15` / `masafuro`）
- **方針**: 固定住所（`S01..S18`）とは独立に、下流への設計支配力・安全/絶縁/リークリスク・対称雛形先行・インタフェース密度に基づき、**同率なしの厳密優先順位 `#01 → #18`（Tier S / A / B / C）** で精査・作図・EasyEDA 描画・独立 PDF 監査を実行する。

| Rank | Tier | Page ID | ページフォルダ | 親部品 (`EE=01` / MPN / LCSC) | 優先順位の根拠 |
| :-: | :-: | :-: | :--- | :--- | :--- |
| **`#01`** | **S** | `S05` | `S05_ISO_DCDC_1W` | `PS0501` `B0505S-1WR3` (`C512048`) | 絶縁電源マスタ・Pin1-4 極性・`COUT <= 10µF` 規約が全測定側を支配 |
| **`#02`** | **S** | `S04` | `S04_USB_ISOLATOR` | `U0401` `ADUM3160BRWZ-RL` (`C284149`) | 2.5kV 絶縁境界・USB FS ストラッピング・Side2 `3V3_DIG` 電源設計 |
| **`#03`** | **S** | `S08` | `S08_MCU_RP2354A` | `U0801` `RP2354A` (`C41378174`) | 全デジタル制御・SMPS 1.1V・`N_NT0801/02`・全 SPI/PWM/UX ピン支配 |
| **`#04`** | **S** | `S11` | `S11_DMM_ADS131M04` | `U1101` `ADS131M04IPWR` (`C2862562`) | 24-bit ADC・内蔵 1.200V 基準厳守・4ch 入力スケーリング中核 |
| **`#05`** | **S** | `S14` | `S14_PHOTOMOS_OHM` | `U1401` `AQY210SX` (`C126989`) | `±60V` 連続保護 (`2×2.0kΩ 1W`)・350V 遮断・起動時 OFF フェイルセーフ |
| **`#06`** | **A** | `S06` | `S06_LDO_3V3_DIG` | `U0601` `TPS7A2033PDBVR` (`C2862740`) | 測定側デジタル 3.3V 主電源（`S07` 対称ペアの雛形） |
| **`#07`** | **A** | `S07` | `S07_LDO_3V3_ANA` | `U0701` `TPS7A2033PDBVR` (`C2862740`) | 測定側アナログ 3.3V 主電源（`S06` 対称展開） |
| **`#08`** | **A** | `S12` | `S12_CLAMP_VDIV_POS` | `D1201` `BAV199,215` (`C40919`) | バナナ入力・TVS・`1:100.8` 精密分圧・`+1.3V` クランプ（`S13` 雛形） |
| **`#09`** | **A** | `S15` | `S15_CLAMP_VCLAMP` | `D1501` `BAV199,215` (`C40919`) | `V_CLAMP` `< 5pA` レールクランプ・`5V_ISO` 還流保護 |
| **`#10`** | **A** | `S16` | `S16_OPA_VEX` | `U1601` `OPA365AIDBVR` (`C96626`) | `+3V3_ANA` 単電源 `V_EX (+2.54V)` バッファ（`S17` 対称雛形） |
| **`#11`** | **A** | `S17` | `S17_OPA_VCLAMP` | `U1701` `OPA365AIDBVR` (`C96626`) | `+3V3_ANA` 単電源 `0.2pA` `V_CLAMP` バッファ（`S16` 対称展開） |
| **`#12`** | **A** | `S18` | `S18_SW_OHM_RANGE` | `U1801` `SN74LVC1G3157DBVR` (`C10426`) | SPDT 抵抗レンジ切替（`1.00kΩ / 300kΩ`）＋ 起動時 PD |
| **`#13`** | **B** | `S03` | `S03_OTG_EFUSE` | `U0301` `TPS2553DDBVR` (`C521201`) | ホスト OTG `~260mA` 電流制限・ソフトスタート |
| **`#14`** | **B** | `S01` | `S01_USB_OTG_16P` | `J0101` `UC09-0B16F00P11` (`C36936538`) | USB-C 入口・`5.1kΩ×2` CC・`N_NT0101` |
| **`#15`** | **B** | `S09` | `S09_XTAL_12MHZ` | `Y0901` `X322512MSB4SI` (`C9002`) | 12 MHz 水晶・負荷容量・ダンピング |
| **`#16`** | **B** | `S13` | `S13_CLAMP_VDIV_NEG` | `D1301` `BAV199,215` (`C40919`) | 負側 `-1.3V` クランプ（`S12` 対称展開） |
| **`#17`** | **C** | `S02` | `S02_USB_ESD` | `U0201` `USBLC6-2SC6` (`C2827654`) | ホスト USB ESD 保護 |
| **`#18`** | **C** | `S10` | `S10_SW_BOOTSEL` | `SW1001` `TS-1187A-B-A-B` (`C318884`) | 内部 `BOOTSEL` タクトスイッチ |
