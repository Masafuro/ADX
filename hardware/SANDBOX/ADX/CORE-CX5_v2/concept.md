<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 v2 — SANDBOX 開発ハブ（G0 参照）

- **正本コンセプト書**: [`hardware/CORE-CX5/rev2/concept.md`](../../../CORE-CX5/rev2/concept.md)
- **開発計画書（ANDON v0.5）**: [`plan/development_plan.md`](plan/development_plan.md)
- **一元凍結台帳**: [`plan/freeze_ledger.md`](plan/freeze_ledger.md)
- **G0 プリフライトレポート**: [`plan/g0_preflight_report.md`](plan/g0_preflight_report.md)
- **適用プロファイル**: **`Full PCBA`（民生温度グレード・コスト最優先・JLCPCB Basic 優先）**
- **適用規格（SSOT）**:
  - 外形・機構: [8858 Form Factor (`v0.2`)](../../../../docs/ja/8858_formfactor.md)
  - 共通拡張バス: [`ADX-BUS-SPEC-v5.0`](../../../../docs/spec/ADX_PINOUT.md)
  - MCU マッピング: [`docs/spec/mcu_mapping/ch32x035.md`](../../../../docs/spec/mcu_mapping/ch32x035.md)
  - シルク・タイポグラフィ: [PCB タイポグラフィルール (`v1.0`)](../../../../docs/ja/pcb_typography_rules.md)

## 要旨

本ディレクトリは **`ADX CORE-CX5` (rev2)**（`CH32X035G8U6` / 水晶レス / デュアル Type-C / `5V 2A` / `8858 v0.2` / `ADX-BUS v5.0`）を **ANDON 開発フレームワーク（v0.5：G0〜G9＋G10）** に沿って設計・検証・出図するための専用 SANDBOX 環境である。

製品コンセプトの単一ソース（SSOT）は [`hardware/CORE-CX5/rev2/concept.md`](../../../CORE-CX5/rev2/concept.md) を参照し、本ファイルには重複転記しない。
