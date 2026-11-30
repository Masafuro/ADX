<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 仕様・ページ凍結台帳（Freeze Ledger）

- **運用規約**: [pbp_development_spec.md](pbp_development_spec.md)
- **状態定義**:
  - `Open`: 未着手
  - `Draft`: 設計・検証中（下流へ流さない）
  - `StaticOK`: 静的グラフ検証 PASS
  - `Rendered`: EasyEDA 描画・PNG/ネットリスト出力済
  - `Audited`: 別コンテキスト独立 PDF 監査 PASS
  - `Documented`: ページ設計説明書 (`README.md`) 作成済（人間検収待ち）
  - `Frozen`: 人間マネージャー承認・凍結済（変更には明示的な解凍宣言が必要）

---

## 1. Schematic Pages 凍結状況（PBP / 3M Parent）

| Page ID | ページフォルダ | 親部品（MPN / LCSC） | ピン数 (SCH/PCB) | 付随 2 端子部品数 | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **`S01`** | [`pages/S01_EFUSE_TPS259470/`](../pages/S01_EFUSE_TPS259470/) | `TPS259470ARPWR` (`C3662799`) | 10 / 10 | 9 点 | **`Frozen`** | `2026-11-30` | **Phase 0 実証パイロット完了**（承認書: [approval.md](../pages/S01_EFUSE_TPS259470/approval.md) / `masafuro`） |
| **`S02`** | [`pages/S02_USB_CH342K/`](../pages/S02_USB_CH342K/) | `CH342K` (`C2826608`) | 11 / 11 | 4 点 | **`Frozen`** | `2026-11-30` | WCH 公式デュアル電源・MCU 直結（承認書: [approval.md](../pages/S02_USB_CH342K/approval.md) / `masafuro`） |
| **`S03`** | [`pages/S03_USB_COM_16P/`](../pages/S03_USB_COM_16P/) | `UC09-0B16F00P11` (`C36936538`) | 20 / 20 | 2 点 | **`Frozen`** | `2026-11-30` | USB-COM 16P Type-C（THT 4足シェル・LCP・独立 CC 5.1kΩ×2・SBU1/2 意図的NC・承認書: [approval.md](../pages/S03_USB_COM_16P/approval.md) / `masafuro`） |
| **`S04`** | [`pages/S04_USB_COM_ESD/`](../pages/S04_USB_COM_ESD/) | `USBLC6-2SC6` (`C2827654`) | 6 / 6 | 1 点 | **`Frozen`** | `2026-11-30` | USB-COM ESD 保護（Pin 5 VBUS 直結標準トポロジ＋100nF・`±30kV`・`-55〜+125℃`・承認書: [approval.md](../pages/S04_USB_COM_ESD/approval.md) / `masafuro`） |
| **`S05`** | [`pages/S05_USB_COM_DET/`](../pages/S05_USB_COM_DET/) | `SN74LVC1G17DBVR(UMW)` (`C7394021`) | 5 / 5 | 3 点 | **`Frozen`** | `2026-11-30` | USB-COM Mode 3 接続検知（1チップ 5V トレラント・`47k/100k`・`IOFF` 無回り込み・Pin 1 意図的NC・承認書: [approval.md](../pages/S05_USB_COM_DET/approval.md) / `masafuro`） |
| **`S06`** | [`pages/S06_USB_POW_6P/`](../pages/S06_USB_POW_6P/) | `HH 6P TYPE-C (Y026X)` (`C52711237`) | 7 / 10 | 4 点 | **`Frozen`** | `2026-11-30` | USB-POW 6P Type-C 電源入口（独立 CC 5.1kΩ×2・`SMF12A` 単方向 TVS・`4.7µF 50V` バルク・承認書: [approval.md](../pages/S06_USB_POW_6P/approval.md) / `masafuro`） |
| **`S07`** | [`pages/S07_LDO_TPS70933/`](../pages/S07_LDO_TPS70933/) | `TPS70933DBVR` (`C89347`) | 5 / 5 | 3 点 | **`Frozen`** | `2026-11-30` | 3.3V 超低 Iq LDO（`VBUS_PROT`→`3V3`・`SMF12A`＋`4.7µF`×2・Pin 3 `EN`/Pin 4 `NC` 意図的NC・承認書: [approval.md](../pages/S07_LDO_TPS70933/approval.md) / `masafuro`） |
| **`S08`** | [`pages/S08_SENSE_TP181A2/`](../pages/S08_SENSE_TP181A2/) | `TP181A2-CR` (`C2902350`) | 6 / 6 | 5 点 | **`Frozen`** | `2026-11-30` | ハイサイド電流・電圧計測（`10mΩ 1W` シャント＋`100V/V` `ISENSE`・`10k/10k+100nF` `VSENSE`・承認書: [approval.md](../pages/S08_SENSE_TP181A2/approval.md) / `masafuro`） |
| **`S09`** | [`pages/S09_MCU_ATTINY1616/`](../pages/S09_MCU_ATTINY1616/) | `ATTINY1616-MNR` (`C507118`) | 21 / 21 | 5 点 | **`Frozen`** | `2026-11-30` | メイン MCU（VQFN-20-EP・全 20 ピン割当・`47k` UPDI PU・`100k` RX PU / PWM PD・承認書: [approval.md](../pages/S09_MCU_ATTINY1616/approval.md) / `masafuro`） |
| **`S10`** | [`pages/S10_BUS_IDC20P/`](../pages/S10_BUS_IDC20P/) | `2.54-2*10PStraight Header` (`C9039`) | 20 / 20 | 0 点 | **`Frozen`** | `2026-11-30` | ADX-BUS v5.0 20P THT エジェクトヘッダ（`P01–P11` 双方向＋`GND×5`＋`VBUS_PROT×4`・承認書: [approval.md](../pages/S10_BUS_IDC20P/approval.md) / `masafuro`） |
| **`S11`** | [`pages/S11_LED_SYS/`](../pages/S11_LED_SYS/) | `HVRTB-3433EPX` (`C5246356`) | 6 / 6 | 5 点 | **`Frozen`** | `2026-11-30` | システム監視 3 色 LED（緑=PWR＋`JP_PWR_LED`・シアン=Mode 3・赤=eFuse Fault `5.1k`＋`10k` ブリード・承認書: [approval.md](../pages/S11_LED_SYS/approval.md) / `masafuro`） |
| **`S12`** | [`pages/S12_LED_DRV_Q501/`](../pages/S12_LED_DRV_Q501/) | `AO3400A` (`C20917`) | 3 / 3 | 1 点 | **`Frozen`** | `2026-11-30` | `LED_SYS` 青ローサイド N-MOS 駆動（`USB_COM_EN` 駆動＋`S05` 監査 F-03 準拠 `100kΩ` ゲート PD・承認書: [approval.md](../pages/S12_LED_DRV_Q501/approval.md) / `masafuro`） |
| **`S13`** | [`pages/S13_LED_MCU/`](../pages/S13_LED_MCU/) | `HVRTB-3433EPX` (`C5246356`) | 6 / 6 | 2 点 | **`Frozen`** | `2026-11-30` | MCU 制御アンバー PWM ステータス灯（R `1kΩ`＋G `2.2kΩ` 並列・青ダイ Pin 2/3 意図的NC・`DRC strictPass=true`・承認書: [approval.md](../pages/S13_LED_MCU/approval.md) / `masafuro`） |
| **`S14`** | [`pages/S14_LED_DRV_Q502/`](../pages/S14_LED_DRV_Q502/) | `AO3400A` (`C20917`) | 3 / 3 | 1 点 | **`Frozen`** | `2026-11-30` | `LED_MCU` アンバー PWM ローサイド駆動（`PB4` 駆動＋`S13` 監査 WARN-03 準拠 `1kΩ` ゲート直列抵抗・承認書: [approval.md](../pages/S14_LED_DRV_Q502/approval.md) / `masafuro`） |

---

## 2. 解凍（Unfreeze）履歴

| 日付 | 対象 | 理由 | 承認者 |
| :---: | :--- | :--- | :---: |
| — | *(まだ履歴なし)* | — | — |
