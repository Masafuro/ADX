<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-4 Gate 3（`3_nets/`）統合回路図・ネット規則・最終 BOM 検収パッケージ

- **対象プロジェクト**: `VERSO-4`（44 親頁・Screenless/Buttonless/Battery-less 絶縁 4 機能ポケット計測器）
- **適用規約**: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）＋ [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）
- **状態**: **`Ready for Human Director Approval`**（独立 Read-Only 監査 **`PASS WITH NOTES` / `FAIL: 0` / `NOTE: 3`**）
- **EasyEDA Pro 統合プロジェクト正本**:
  - `projectName`: `Sandbox_VERSO4_INTEGRATED_87021`
  - `projectUuid`: `e5c8c265fbdb4aab8196ca2b6d683cf2f2b5d1f0dda0a0642feb01595f47b175`
  - `schUuid`: `87892bc8e854a07a`
  - `pcbUuid`: `c6fee9687e67772e`
  - 全 44 頁 `sheet.json` SHA-256: **44/44 完全一致（R9 `[FRESH]`）**

---

## 1. Gate 3 成果物一覧（検収インデックス）

| ファイル | 役割 | 主要検証結果 |
| :--- | :--- | :--- |
| [cross_page_audit.md](cross_page_audit.md) | 独立 Read-Only 敵対的クロスページ ＆ BOM 監査報告書 | **`PASS WITH NOTES` (`FAIL: 0`, `NOTE: 3`)** — 初回検知 `FAIL-1` (`I_IN_RAW`) ＋ WARN 4 件を是正後デルタ再監査で完全クリア |
| [net_review.md](net_review.md) | 全 216 ネット設計規則レビュー（`One Net, One Rule`・`TOPO-01..12`・`FW-01..04`） | **16 NetClass（216/216 排他網羅）**・6 USB 90Ω 差動ペア・`Constraint Region = 0`・全ビア `>= 0.30 mm` |
| [pad_width_audit.json](pad_width_audit.json) | 全ピンパッド幅 vs NetClass `min_width_mm` 事前機械監査 | **`PASS`** — **969/969 ピン適合**・ブロッカー `0`・`Constraint Region = 0` |
| [bom_lock.md](bom_lock.md) | 3-Way BOM 整合 ＆ 調達・単価ロック報告書 | **100% 一致** — 実部品 **278 点**（67 ユニーク LCSC）・`NT*` 漏洩 **`0`**・67/67 在庫有/3D モデル有・5 枚試作 `$74.17`/枚（部品 `$45.97`＋Ext `$28.20`） |
| [final_bom.csv](final_bom.csv) | JLCPCB PCBA 確定 BOM（67 行・278 点） | Basic 18 + Preferred 2 = 20 / Extended 47（`NT*`/`K_NT*` 10 点完全除外） |
| [net_inventory.json](net_inventory.json) | 全 44 頁ネット棚卸し ＆ Graph BFS 絶縁非結合証明 | 288 PCB フットプリント（実 278 + `NT*` 10）・216 ネット・**BFS 絶縁証明 `PASS`**（`HOST_OTG` 17 ネット ↔ `ISO_MEAS` 199 ネット、横断部品 `U0401`/`PS0501` のみ、短絡 `0`） |
| [net_rules.json](net_rules.json) | 機械可読 PCB ネットクラス・差動ペア・クリアランス規則定義 | EasyEDA Pro 実 PCB へ適用済（`region_rules_phase4_5: []`） |
| [integrated/sch_drc_report.json](integrated/sch_drc_report.json) | 44 頁統合 SCH DRC 証跡 | **`strictPass: true`**, `verbose: []`（エラー 0 / 警告 0 / 浮遊ネット 0） |
| [integrated/sch_netlist_verify.json](integrated/sch_netlist_verify.json) | 44 頁統合ネットリスト照合証跡 | **`ok: true`**, **216/216 ネット完全一致**, エラー 0 |
| [integrated/pcb_rules_applied.json](integrated/pcb_rules_applied.json) | EasyEDA Pro 実 PCB 規則注入・リードバック ＆ 実機 DRC 証跡 | **`importOk: true`**, 288 部品 / 216 ネット / 16/16 NetClass / 6/6 DiffPair / 216/216 NetColor 適用済、**未配線フットプリント Live Pad DRC = `0`** |

---

## 2. Gate 3 監査で検知・解決した不具合（透明性記録）

1. **実機 PCB Pad DRC 検知（2 件 → 0 件）**:
   - `J0101`（16P USB-C）の `B1/B12`（`GND_OTG`）パッドと同一部品シェル間隙が `0.236 mm`（`9.3 mil`）のため、当初設定 `CLR_GND_OTG = 0.25 mm` で 2 件の DRC 違反を検知。ドメイン内クリアランスを `GND_ISO` と同一の `0.20 mm` に揃え（`HOST_OTG ↔ ISO_MEAS >= 5.0 mm` 絶縁隔壁は `TOPO-01` で厳格維持）、**Live Pad DRC = `0`** を達成。
2. **独立敵対的監査 `FAIL-1` 検知 ＆ 是正（`FAIL: 1 → 0`）**:
   - `I_IN_RAW`（`J3301.1 → F3301.1`、4A 定常 / 6A PTC トリップ経路）が `SHUNT_4A` の明示リストから漏れ、`CTRL_RELAY_STD`（`max_width = 0.50 mm`）へ誤分類されていたことを独立監査で検知。`SHUNT_4A`（`1.00 / 2.00 / 4.00 mm`）へ即修正し、全スクリプト再実行＋実 PCB 規則再注入＋デルタ再監査にて `PASS`（`min_margin = +0.699 mm`、Live DRC = `0`）を確認。
3. **併せて解消した監査 WARN（4 件）**:
   - `USB_ISO_VDD1` を `POWER_ISO_BUS` から `POWER_OTG_IN` へ移設し、両電源クラスをドメイン純粋化（`HOST_OTG` 100% / `ISO_MEAS` 100%）。
   - `TOPO-04` に 4A `GND_ISO` リターン銅ベタ＋ステッチビア `>= 4` 本要件、`TOPO-11` に `BZ2001` 無洗浄・`SW1301` NC ピン 2/4 Keepout、`FW-01..04` に OTG 電力ゲーティング／リレー逐次駆動／起動時保護契約を追記。

---

## 3. 下流工程への引き継ぎ事項（非ブロッキング `NOTE-1..3`）

- **`NOTE-1`（G4/G5/G6 物理絶縁ガード）**: EasyEDA Pro API の `readbackNetByNet`（ネット間クリアランス表）は空配列のため、`HOST_OTG ↔ ISO_MEAS >= 5.0 mm` の全 4 層銅抜き＋物理スリット（`TOPO-01`）は G4 事前配置・G5 配線・G6/G9 ガーバー幾何検査で物理検証する。
- **`NOTE-2`（FW-01 電力ゲーティング契約）**: 5V OTG 消費電流は Pod OFF 時 `115.5–295.2 mA`（`U0301` 最小遮断 `346.8 mA` ＆ `PS0501` 定格 `400 mA` に対し `PASS`）。Pod `3V3_POD` 最大 `100 mA` と Scope 2ch＋AWG 50Ω＋リレー駆動を同時実行すると `363.6–414.3 mA` に達するため、`FW-01`（Pod 出力 ON 時は AWG/リレーパルス排他制御・リレー逐次 1 素子ずつ駆動）をファームウェア必須仕様とする。
- **`NOTE-3`（低在庫部品 `< 1,000` pcs 監視）**: `C7465184`（`F0505S-2WR3`, `PS0501`, 在庫 `300`）および `C1509022`（`MS9708`, `U3601`, 在庫 `874`）。試作 5–10 枚には支障なし、発注直前・量産前に在庫再確認を推奨。

---

## 4. 承認手続き（Gate 3 凍結）

上記成果物をご確認のうえ、問題なければ人間ディレクターにて `hardware/SANDBOX/SPECIAL/VERSO-4/3_nets/approval.md` を作成・承認してください。承認確認後、**G4（`4_preplace/`：`82×83 mm` 機構ロック・5.0mm 絶縁スリット・協働 Pre-Place）** へ移行します。
