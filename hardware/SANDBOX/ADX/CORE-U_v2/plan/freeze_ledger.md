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
| **`S05`** | [`pages/S05_USB_COM_DET/`](../pages/S05_USB_COM_DET/) | `SN74LVC1G17DBVR(UMW)` (`C7394021`) | 5 / 5 | 3 点 | `Documented` | — | USB-COM Mode 3 接続検知（1チップ 5V トレラント・`47k/100k`・`IOFF` 無回り込み・Pin 1 意図的NC・監査 PASS WITH NOTES） |

---

## 2. 解凍（Unfreeze）履歴

| 日付 | 対象 | 理由 | 承認者 |
| :---: | :--- | :--- | :---: |
| — | *(まだ履歴なし)* | — | — |
