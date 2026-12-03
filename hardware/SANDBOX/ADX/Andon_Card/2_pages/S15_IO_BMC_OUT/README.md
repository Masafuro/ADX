<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# `S15_IO_BMC_OUT` — 絶縁 BMC 出力 2P 端子台 ＆ 双方向 TVS 保護（3M Parent）

- **親部品**: `J1501` — **`DB142R-5.08-2P-GN`**（`C2898709`）
- **構成部品**: 実部品 **2 点**
- **独立監査**: [audit.md](audit.md) — **`PASS`**（`FAIL: 0 / WARN: 0 / PASS: 7`, **`CLEARED`**）
- **回路図**: [schematic.png](schematic.png) / 定義 SSOT: [sheet.json](sheet.json) / BOM: [bom.csv](bom.csv)

## 1. 概要 ＆ 結線
完全絶縁ドメイン（`GND` 接続ゼロ）の `5.08mm` 2P スプリング端子台 `J1501 (DB142R-5.08-2P-GN)` へ双方向 TVS `N_D1501 (SMF33CA, Vrwm=33V > 30V DC, Vc=53.3V < 60V KAQY212A)` を並列配置し、無極性・抵抗負荷 `MAX DC 30V / 250mA @ +70℃` の乾接点出力を提供。

## 2. 下流申し送り（[audit.md](audit.md) P2-07 抜粋）
- **サージ配置 ＆ 絶縁帯**: **`J1501 → N_D1501 (`<= 1–3mm`) → U1301.3/4`** の直列配置、`BMC_ISO` NetClass（幅 `0.40–0.50 mm` / 離隔 `0.40 mm`）、一次側へ L1/L2 `>= 2.0 mm` くり抜き。
- **THT ＆ G8 シルク**: `J1501`（PA66, `Φ1.40mm` 穴×4）は後付け THT、`J1201` と `>= 1.8 mm` 離隔、`J0501` レバーと `>= 1.1 mm` 離隔。シルクへ **`BMC OUT (ISO) / MAX DC 30V / 250mA`** 明記。
