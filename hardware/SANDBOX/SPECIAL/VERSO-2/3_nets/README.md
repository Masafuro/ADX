<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Gate 3（`3_nets/`）統合回路図・ネット規則・最終 BOM 検収パッケージ

- **対象プロジェクト**: `VERSO-2`（全 18 親頁・2 端子・完全絶縁・単電源・リレーレス Android OTG スマートマルチメーター）
- **適用規約**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）
- **ステータス**: **`Ready for Human Director G3 Freeze`**（独立 Read-Only 監査 **`PASS WITH WARNINGS` — `FAIL: 0, WARN: 2`**）
- **EasyEDA Pro 統合プロジェクト正本**:
  - `projectName`: `Sandbox_VERSO2_INTEGRATED`（[integrated/project_ref.json](integrated/project_ref.json)）
  - 全 18 頁 `sheet.json` SHA-256: **18/18 完全一致（R9 `[FRESH]`）**

---

## 1. Gate 3 成果物一覧（検収インデックス）

| ファイル | 役割 | 主要検証結果 |
| :--- | :--- | :--- |
| [cross_page_audit.md](cross_page_audit.md) | 独立 Read-Only クロスページ ＆ 3-Way BOM 敵対的監査報告 | **`PASS WITH WARNINGS` (`FAIL: 0, WARN: 2`)** — 全 7 領域検証済・ブロッカー `0` |
| [net_review.md](net_review.md) | 全 73 ネット設計規則レビュー（`One Net, One Rule`・`TOPO-01..06`） | **16 ドメイン純粋 NetClass（73/73 排他網羅）**・4 USB 90Ω 差動ペア・`Constraint Region = 0`・全ビア `>= 0.30 mm` |
| [pad_width_audit.json](pad_width_audit.json) | 全 359 ピン パッド幅 vs NetClass `min_width_mm` 機械監査 | **`PASS`** — **359/359 ピン適合**・ブロッカー `0`・`Constraint Region = 0` |
| [bom_lock.md](bom_lock.md) | 3-Way BOM 整合 ＆ 調達・単価ロック報告書 | **100% 一致** — 実部品 **124 点**（45 ユニーク LCSC）・`NT*` 漏洩 **`0`**・**45/45 3D モデル有**・最低在庫 `1,642`・5 枚試作 `$39.00`/枚（部品 `$21.60`＋Ext `$17.40`）、100 枚量産 `$16.96`/枚 |
| [final_bom.csv](final_bom.csv) | JLCPCB PCBA 提出用正本 BOM（45 行・124 点） | Basic/Preferred 16 ＋ Extended 29（`NT*` 3 点完全除外・廃止品番使用 0） |
| [net_inventory.json](net_inventory.json) | 全 18 頁ネット棚卸し ＆ Graph BFS 絶縁非結合証明 | 127 PCB フットプリント（実 124 ＋ `NT*` 3）・73 ネット・**BFS 絶縁証明 `PASS`**（`HOST_OTG` 14 ネット ⊥ `ISO_MEAS` 59 ネット、横断部品 `U0401`/`PS0501` のみ、短絡 `0`） |
| [net_rules.json](net_rules.json) | 機械可読 PCB ネットクラス・差動ペア・クリアランス規則定義 | EasyEDA Pro 実 PCB へ適用済（`region_rules_phase4_5: []`） |
| [integrated/sch_drc_report.json](integrated/sch_drc_report.json) | 18 頁統合 SCH DRC 証跡 | **`strictPass: true`**, `verbose: []`（エラー 0 / 警告 0 / `SHOWDANDLING` 0） |
| [integrated/sch_netlist_verify.json](integrated/sch_netlist_verify.json) | 18 頁統合ネットリスト照合証跡 | **`ok: true`**, **73/73 ネット完全一致**, エラー 0 |
| [integrated/pcb_rules_applied.json](integrated/pcb_rules_applied.json) | EasyEDA Pro 実 PCB インポート・規則注入 ＆ Live DRC 証跡 | **`importOk: true`**, 127 部品 / 73 ネット / 16/16 NetClass / 4/4 DiffPair / 73/73 NetColor 読戻確認、**Live Pad DRC = `0`** |

---

## 2. G4（Pre-Place）以降への引き継ぎメモ（非ブロッキング `WARN-1..2`）

1. **`WARN-2`（微細パッド出口幅）**: `U0801`（`RP2354A` QFN-60 `0.201 mm` パッド）の 5 ピン（`GND_ISO`, `USB_ISO_DP/DM`, `XTAL_XIN/XOUT`）および `U1101` `DVDD`（`0.363 mm`）等は `default_width > pad_width >= min_width` であるため、G5 配線時は各パッド出口を `min_width` で引き出してから幹線幅へ広げる（`One Net, One Rule` 完全適合、`Constraint Region = 0`）。
2. **`TOPO-01..06`（物理レイアウト不変条件）**: 基板外形 `~64×110 mm` 4 層上に、一般部 `>= 6.0 mm` 絶縁スリット（`PS0501` 直下のみ `2.54 mm`）、`VREG_LX` 直下 L2 抜き、`J0101→U0201→U0401` ゼロスタブ通過、`C1106..08` 直近配置、`KT-0603G` 3D カソード極性確認を実施する。

---

## 3. 承認手続き（Gate 3 凍結）

上記をご確認いただき、問題なければ人間ディレクターにて **`hardware/SANDBOX/SPECIAL/VERSO-2/3_nets/approval.md`** を作成・凍結承認をお願いいたします。承認をいただき次第、**G4（`4_preplace/`：`~64×110 mm` 4 層外形・`>= 6.0 mm` 絶縁スリット・協働 Pre-Place）** へ移行します。
