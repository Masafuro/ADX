<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 仕様・工程凍結台帳（Freeze Ledger）

- **運用規約（正本）**: [PBP_development_rules.md](PBP_development_rules.md)（v2.0） / 上位仕様: [pbp_development_spec.md](pbp_development_spec.md)
- **Phase 2 ページ状態定義**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen`
- **Phase 3 ネット層状態定義**: `Open → Integrated → (ReworkNeeded ↔ Integrated) → NetReviewed → RulesInjected → Audited → Frozen`

---

## 1. Phase 2（`2_pages/`）Schematic Pages 凍結状況（PBP / 3M Parent）

| Page ID | ページフォルダ | 親部品（MPN / LCSC） | ピン数 (SCH/PCB) | 付随 2 端子部品数 | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| **`S01`** | [`2_pages/S01_EFUSE_TPS259470/`](../2_pages/S01_EFUSE_TPS259470/) | `TPS259470ARPWR` (`C3662799`) | 10 / 10 | 9 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_VBUS → USB_POW_VBUS`・承認書: [approval.md](../2_pages/S01_EFUSE_TPS259470/approval.md) / `masafuro`） |
| **`S02`** | [`2_pages/S02_USB_CH342K/`](../2_pages/S02_USB_CH342K/) | `CH342K` (`C2826608`) | 11 / 11 | 4 点 | **`Frozen`** | `2026-11-30` | WCH 公式デュアル電源・MCU 直結（承認書: [approval.md](../2_pages/S02_USB_CH342K/approval.md) / `masafuro`） |
| **`S03`** | [`2_pages/S03_USB_COM_16P/`](../2_pages/S03_USB_COM_16P/) | `UC09-0B16F00P11` (`C36936538`) | 20 / 20 | 2 点 | **`Frozen`** | `2026-11-30` | USB-COM 16P Type-C（THT 4足シェル・LCP・独立 CC 5.1kΩ×2・SBU1/2 意図的NC・承認書: [approval.md](../2_pages/S03_USB_COM_16P/approval.md) / `masafuro`） |
| **`S04`** | [`2_pages/S04_USB_COM_ESD/`](../2_pages/S04_USB_COM_ESD/) | `USBLC6-2SC6` (`C2827654`) | 6 / 6 | 1 点 | **`Frozen`** | `2026-11-30` | USB-COM ESD 保護（Pin 5 VBUS 直結標準トポロジ＋100nF・`±30kV`・`-55〜+125℃`・承認書: [approval.md](../2_pages/S04_USB_COM_ESD/approval.md) / `masafuro`） |
| **`S05`** | [`2_pages/S05_USB_COM_DET/`](../2_pages/S05_USB_COM_DET/) | `SN74LVC1G17DBVR(UMW)` (`C7394021`) | 5 / 5 | 3 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_COM_EN → USB_COM_DET`・承認書: [approval.md](../2_pages/S05_USB_COM_DET/approval.md) / `masafuro`） |
| **`S06`** | [`2_pages/S06_USB_POW_6P/`](../2_pages/S06_USB_POW_6P/) | `HH 6P TYPE-C (Y026X)` (`C52711237`) | 7 / 10 | 4 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_VBUS → USB_POW_VBUS`・承認書: [approval.md](../2_pages/S06_USB_POW_6P/approval.md) / `masafuro`） |
| **`S07`** | [`2_pages/S07_LDO_TPS70933/`](../2_pages/S07_LDO_TPS70933/) | `TPS70933DBVR` (`C89347`) | 5 / 5 | 3 点 | **`Frozen`** | `2026-11-30` | 3.3V 超低 Iq LDO（`VBUS_PROT`→`3V3`・`SMF12A`＋`4.7µF`×2・Pin 3 `EN`/Pin 4 `NC` 意図的NC・承認書: [approval.md](../2_pages/S07_LDO_TPS70933/approval.md) / `masafuro`） |
| **`S08`** | [`2_pages/S08_SENSE_TP181A2/`](../2_pages/S08_SENSE_TP181A2/) | `TP181A2-CR` (`C2902350`) | 6 / 6 | 5 点 | **`Frozen`** | `2026-11-30` | ハイサイド電流・電圧計測（`10mΩ 1W` シャント＋`100V/V` `ISENSE`・`10k/10k+100nF` `VSENSE`・承認書: [approval.md](../2_pages/S08_SENSE_TP181A2/approval.md) / `masafuro`） |
| **`S09`** | [`2_pages/S09_MCU_ATTINY1616/`](../2_pages/S09_MCU_ATTINY1616/) | `ATTINY1616-MNR` (`C507118`) | 21 / 21 | 5 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_COM_EN → USB_COM_DET`・承認書: [approval.md](../2_pages/S09_MCU_ATTINY1616/approval.md) / `masafuro`） |
| **`S10`** | [`2_pages/S10_BUS_IDC20P/`](../2_pages/S10_BUS_IDC20P/) | `2.54-2*10PStraight Header` (`C9039`) | 20 / 20 | 0 点 | **`Frozen`** | `2026-11-30` | ADX-BUS v5.0 20P THT エジェクトヘッダ（`P01–P11` 双方向＋`GND×5`＋`VBUS_PROT×4`・承認書: [approval.md](../2_pages/S10_BUS_IDC20P/approval.md) / `masafuro`） |
| **`S11`** | [`2_pages/S11_LED_SYS/`](../2_pages/S11_LED_SYS/) | `HVRTB-3433EPX` (`C5246356`) | 6 / 6 | 5 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_VBUS → USB_POW_VBUS`・承認書: [approval.md](../2_pages/S11_LED_SYS/approval.md) / `masafuro`） |
| **`S12`** | [`2_pages/S12_LED_DRV_Q501/`](../2_pages/S12_LED_DRV_Q501/) | `AO3400A` (`C20917`) | 3 / 3 | 1 点 | **`Frozen`** | `2026-12-01` (Rev 2) | Class-A 改名再承認済（`USB_COM_EN → USB_COM_DET`・承認書: [approval.md](../2_pages/S12_LED_DRV_Q501/approval.md) / `masafuro`） |
| **`S13`** | [`2_pages/S13_LED_MCU/`](../2_pages/S13_LED_MCU/) | `HVRTB-3433EPX` (`C5246356`) | 6 / 6 | 2 点 | **`Frozen`** | `2026-11-30` | MCU 制御アンバー PWM ステータス灯（R `1kΩ`＋G `2.2kΩ` 並列・青ダイ Pin 2/3 意図的NC・`DRC strictPass=true`・承認書: [approval.md](../2_pages/S13_LED_MCU/approval.md) / `masafuro`） |
| **`S14`** | [`2_pages/S14_LED_DRV_Q502/`](../2_pages/S14_LED_DRV_Q502/) | `AO3400A` (`C20917`) | 3 / 3 | 1 点 | **`Frozen`** | `2026-11-30` | `LED_MCU` アンバー PWM ローサイド駆動（`PB4` 駆動＋`S13` 監査 WARN-03 準拠 `1kΩ` ゲート直列抵抗・承認書: [approval.md](../2_pages/S14_LED_DRV_Q502/approval.md) / `masafuro`） |

---

## 2. Phase 3 (`3_nets/`) ＆ Phase 4 (`4_preplace/`) ＆ Phase 5 (`5_route/`) 凍結状況

| Phase | フォルダ | 対象スコープ | 状態 | 凍結日 | 備考 |
| :-: | :--- | :--- | :-: | :-: | :--- |
| **Phase 3** | [`3_nets/`](../3_nets/) | 全ネット横断レビュー（命名・漏れ・`net_rules.json` 配線ルール定義・EasyEDA `pcb_Drc` 注入・統合 DRC 0・横断監査・BOM ロック） | **`Frozen`** | `2026-12-01` | 統合 SCH DRC `strictPass=true`・47/47 ネット一致・3-Way Final BOM 確定（59 点 / 30 品番 / 120 枚 `$4.9744`/枚）・Pad/Track 分離ルール再注入＆ライブ PCB DRC 0 件実証・独立横断監査 Rev 2 **`PASS WITH NOTES` (`FAIL: 0`)** 完了（承認書: [approval.md](../3_nets/approval.md) / `masafuro` `2026/12/01 11:17`） |
| **Phase 4** | [`4_preplace/`](../4_preplace/) | 機構ロック（`8858` 外形・M3 穴・`CN301`/I/O 固定）＋ 全 59 部品荒配置（Pre-Place）＆ ラッツネスト（青い線）合意（配線ゼロ） | **`Frozen`** | `2026-12-01` | AI 仮置き→人間 GUI 微調整＆5 点 `Lock`（`CN301`/`J401`/`J101`/`LED501`/`LED502`）→AI `Lock` 尊重 Rev 2 再配置（全 1,711 ペア最小ギャップ `1.04 mm`・配線 0・未配線 PCB DRC 0 件・Phase 3 ルール 100% 維持）完了（承認書: [approval.md](../4_preplace/approval.md) / `masafuro` `2026/12/01 12:32`、記録: [phase4_collaborative_preplace_report.md](../report/phase4_collaborative_preplace_report.md)） |
| **Phase 5** | [`5_route/`](../5_route/) | 実配線・一般 SMD 微調整・Bottom ベタ GND・ビア・シルク整形・PCB DRC 0・Gerber/CPL 製造データ・独立監査 | **`Closed (Sandbox Complete)`** | `2026-12-01` | 全 47/47 ネット 45° 実配線完了（471 トラック・131 ビア・Top VBUS 銅箔ベタ 3 領域＋Bottom ベタ GND・0.25mm ドリル 0 件）・Live EasyEDA PCB DRC **`0` 件**・決定論検証 `10/10 PASS`・Rev 1 監査 3 FAIL を完全是正し Rev 2 独立再監査 **`PASS WITH NOTES` (`FAIL: 0`, `WARN: 2`)** 完了（[pcb_audit.md](../5_route/pcb_audit.md)・[manufacturing/](../5_route/manufacturing/)）。本サンドボックス実験の検証目的を完遂したため、製造出図凍結（`approval.md`）は行わず実験完了クローズ（総括: [core_u_v2_pbp_experiment_summary.md](../report/core_u_v2_pbp_experiment_summary.md) / `masafuro`） |

---

## 3. 解凍（Unfreeze）・構造移行・クローズ履歴

| 日付 | 区分 | 対象 | 理由・内容 | 承認者 |
| :---: | :-: | :--- | :--- | :---: |
| `2026-11-30` | **構造移行** | `architecture/ → 1_architecture/`<br>`pages/ → 2_pages/`<br>`3_nets/`, `4_pcb/` 新設 | PBP Development Rules v2.0 承認に伴うナンバリング工程ディレクトリ構造への移行。凍結済 14 頁の `approval.md`（旧パス `pages/SXX_...` 記載）および `README.md` は歴史的証跡として一切無改変のまま維持。 | `masafuro` |
| `2026-11-30` | **Class-A 解凍** | `S01_EFUSE_TPS259470`, `S06_USB_POW_6P`, `S11_LED_SYS`<br>`S05_USB_COM_DET`, `S09_MCU_ATTINY1616`, `S12_LED_DRV_Q501` | Phase 3 `P3-2`（軸 A：全ネット命名レビュー）による軽量リワーク：① `USB_VBUS → USB_POW_VBUS`（3 頁）、② `USB_COM_EN → USB_COM_DET`（3 頁）。電気的結線・部品・定数変更はゼロ。再描画・PNG 目視・Netlist 一致確認後、6 頁へ `Rev 2` 追記承認を実施。 | `masafuro` |
| `2026-12-01` | **工程分割** | `4_pcb/ → 4_preplace/ + 5_route/` | 配線前の荒配置・ラッツネスト（青い線）合意を独立ゲート化するため、空の予約枠 `4_pcb/` を Phase 4 `4_preplace/`（機構ロック＋荒配置・配線ゼロ）と Phase 5 `5_route/`（実配線・微調整・DRC 0・Gerber/CPL）へ分割。凍結済 `2_pages/`・`3_nets/` は無改変。 | `masafuro` |
| `2026-12-01` | **実験クローズ** | `ADX CORE-U v2` サンドボックス全体（Phase 1〜5） | Phase 1〜5 一気通貫実証（Live PCB DRC `0`・独立再監査 Rev 2 `FAIL: 0`・Gerber/CPL/BOM 出力）を完走し、次世代 PBP 方針（One Net, One Rule＋Reducer Pad → 協働 Pre-Place → 人間配線バトンタッチ → AI 完了レビュー）を [core_u_v2_pbp_experiment_summary.md](../report/core_u_v2_pbp_experiment_summary.md) へ総括して本プロジェクトをクローズ。 | `masafuro` |
