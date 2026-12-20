<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 2 `Schematic Ranking`（`CORE-CX5_v2` — ANDON v0.5）

- **作成日**: 2026-12-20
- **根拠**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5 §2.2 / G2 `Schematic Ranking`）
- **原則**: ページ番号 `S01`〜`S11` は Zone 固定住所。**精査・作図・検証・監査は下記 `#01 → #11` の同率なし厳密順（上位 Tier 先行）** で実行する。

| Rank | Tier | Page ID | フォルダ名 | 親部品 | 順位根拠（支配力・リスク・雛形先行・密度） |
| :-: | :-: | :-: | :--- | :--- | :--- |
| **`#01`** | **S** | **`S07`** | `S07_MCU_CH32X035` | `U0701` (`C7437027`, 29P) | 全バス・USB・SDI・LED・BOOT の支配核。非 5V トレラント・`RST` 不在・EPAD Pin `29`・注3制約・`NT0701` |
| **`#02`** | **S** | **`S02`** | `S02_EFUSE_SY6280` | `U0201` (`C207620`, 5P) | `5V / 2A` 電源保護＆逆流阻止の要。`RSET=3.3kΩ`・IN/OUT `10µF`・`EN` PD・`NT0201/0202` |
| **`#03`** | **S** | **`S04`** | `S04_LDO_ME6211` | `U0401` (`C82942`, 5P) | 全 3.3V ロジック源（6V 定格・`CE` Active-HIGH 要 `VIN` 接続・`NT0401`）＋ `PWR` LED |
| **`#04`** | **S** | **`S06`** | `S06_USB_COM_ESD` | `U0601` (`C2827654`, 6P) | 案 A（`USB_COM_VBUS` 絶縁クランプレール＋直近 `100nF`）・`J0501→U0601→U0701` 保護順 |
| **`#05`** | **A** | **`S05`** | `S05_USB_COM_16P` | `J0501` (`C36936538`, 20P) | 通信 16P Type-C 入口（独立 `CC1/CC2` `5.1kΩ`・`USB_COM_VBUS` 絶縁） |
| **`#06`** | **A** | **`S01`** | `S01_USB_POW_6P` | `J0101` (`C52711237`, 7P) | 電源 6P Type-C 入口（独立 `CC1/CC2` `5.1kΩ`・`2A` 幹線源） |
| **`#07`** | **A** | **`S10`** | `S10_BUS_IDC20P` | `CN1001` (`C9144`, 20P) | `ADX-BUS-SPEC-v5.0` 全 20 ピン出力口（`P01–P11`・`GND` ガード・`VBUS` 2×2） |
| **`#08`** | **B** | **`S03`** | `S03_SW_POW` | `SW0301` (`C431540`, 4P) | 前面 `POW_SW`（`SY6280 EN` 制御・`RESET` 兼用・`NT0301`） |
| **`#09`** | **B** | **`S08`** | `S08_SW_UF2_BOOT` | `SW0801` (`C720474`, 5P) | タクト SW 雛形先行（`PC0`→`GND`・`10kΩ` PU・シェル GND 固定） |
| **`#10`** | **B** | **`S09`** | `S09_SW_ROM_BOOT` | `SW0901` (`C720474`, 5P) | `S08` 複製展開（`PC17/UDP`←`1kΩ`←`3V3`・ROM ISP 復旧） |
| **`#11`** | **C** | **`S11`** | `S11_DBG_SDI_4P` | `J1101` (`C2905435`, 4P) | OSP 対応オンボード `1×4P` ストレート SDI ヘッダ（`3V3/GND/DIO/DCK`） |
