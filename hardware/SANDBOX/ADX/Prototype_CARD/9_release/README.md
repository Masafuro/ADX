<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 9 最終リリース検収パッケージ（`9_release/` ＆ `release_jlcpcb/`）

- **状態**: **`Frozen / Release Ready`**（[9_release/approval.md](approval.md) `masafuro` 最終承認済 `2026/12/03 14:00` — G0〜G9 全設計リリース工程凍結完了）
- **実施日**: `2026-12-03`
- **対象プロジェクト**: `Sandbox_ADX_Prototype_CARD_INTEGRATED`（**`v1.1` Bare PCB / ENIG / `8858` / `ADX-BUS-SPEC-v5.0`**）
- **最終銅箔不変ハッシュ（G7→G8→G9 100% 不変）**: `25b9f2cb76f6eb339d8684deab3ac0beeead06728c5cb6e2d874704faf791783`
- **独立 Read-Only バイナリ監査判定**: **`PASS WITH NOTES`（`FAIL: 0 / WARN: 2 / PASS: 10` — `CLEARED`）**

---

## 1. 全定量ゲート ＆ 独立監査結果サマリ

| 検証項目 | 結果 | 一次証跡 |
| :--- | :-: | :--- |
| **銅箔不変ロック（G7 → G8 → G9）** | **`100% 一致`** | [pcb_drc_report.json](pcb_drc_report.json)（`25b9f2cb...`） |
| **ライブ EasyEDA PCB DRC** | **`0` エラー** | [pcb_drc_report.json](pcb_drc_report.json)（接続 `0` / 非接続 `0`） |
| **Reducer Pad バイナリ監査（`NT0201`, `NT0301`）** | **`PASS (6/6)`** | [reducer_pad_audit.json](reducer_pad_audit.json)（`.GTL` 連続橋接・マスク/ペースト開口 `0`・BOM 非混入） |
| **定量バイナリリリース検証（11 ゲート）** | **`PASS (11/11)`** | [pcb_rules_verification.json](pcb_rules_verification.json) |
| **基板外形（`.GKO`）＆ M3 NPTH（`.DRL`）** | **`88.0 × 58.0 mm` / `(0,0)` / M3 4× `Φ3.30 mm`** | [pcb_rules_verification.json](pcb_rules_verification.json) |
| **ドリル全数（451 穴）＆ マイクロドリル排除** | **最小 `0.30 mm` / マイクロドリル `0`** | PTH 447（`0.30×39 / 0.91×286 / 1.00×20 / 1.10×40 / 1.20×10 / 1.25×52`）＋ NPTH 4 |
| **ビアテンティング（`.GBS`/`.GTS`）** | **`39 / 39 = 100.0%`** | [pcb_rules_verification.json](pcb_rules_verification.json) |
| **v1.1 Bare PCB BOM 0 行契約 ＆ 参考 BOM 一致** | **EasyEDA BOM `0` 行 / Ref BOM SHA 一致** | `reference_bom.csv`（15 点 / 12 LCSC / `NT*` 0） |
| **R9 SHA-256 鮮度チェーン（4 頁 × 6 JSON）** | **`24 / 24 [FRESH]`** | [pcb_audit.md](pcb_audit.md) §3.12 |
| **独立 Read-Only 敵対的 PCB バイナリ監査** | **`PASS WITH NOTES (F:0/W:2/P:10, CLEARED)`** | [pcb_audit.md](pcb_audit.md) |

---

## 2. 成果物一覧

### A. 監査・検証エビデンス ＆ 実バイナリレンダリング（`9_release/`）
- **独立 Read-Only PCB バイナリ監査レポート**: [pcb_audit.md](pcb_audit.md)
- **実 Gerber バイナリ高精細レンダリング（ENIG 金 × 緑レジスト × 白シルク）**:
  - Top 表面: [gerber_top_render.png](gerber_top_render.png)
  - Bottom 裏面（物理反転正視）: [gerber_bottom_render.png](gerber_bottom_render.png)
  - EasyEDA 統合ビュー（禁止帯 8/8 確認）: [release_rendered_easyeda.png](release_rendered_easyeda.png)
- **定量検証ログ一式**: [pcb_drc_report.json](pcb_drc_report.json), [reducer_pad_audit.json](reducer_pad_audit.json), [pcb_rules_verification.json](pcb_rules_verification.json), [sync_report.json](sync_report.json)
- **生製造出力**: `9_release/manufacturing/`（Gerber ZIP, EasyEDA 0 行 BOM, Reference BOM, `.epro`）

### B. 最終 JLCPCB Bare PCB 発注パッケージ（`release_jlcpcb/`）
- **発注手順書（必須 CAM 備考付）**: [../release_jlcpcb/3_JLCPCB_BARE_PCB_ORDER_GUIDE.md](../release_jlcpcb/3_JLCPCB_BARE_PCB_ORDER_GUIDE.md)
- **JLCPCB アップロード用 Gerber ZIP**: [../release_jlcpcb/1_ADX_Prototype_CARD_v1_gerber.zip](../release_jlcpcb/1_ADX_Prototype_CARD_v1_gerber.zip)
- **手はんだ向け参考 BOM**: [../release_jlcpcb/2_ADX_Prototype_CARD_v1_reference_bom.csv](../release_jlcpcb/2_ADX_Prototype_CARD_v1_reference_bom.csv)
- **最終プロジェクトアーカイブ**: [../release_jlcpcb/archive/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro](../release_jlcpcb/archive/Sandbox_ADX_Prototype_CARD_INTEGRATED_v1.1_final.epro)
- **SHA-256 マニフェスト（`sha256sum -c` OK）**: [../release_jlcpcb/SHA256SUMS.txt](../release_jlcpcb/SHA256SUMS.txt)

---

## 3. 人間マネージャー最終検収チェック項目（G9 凍結 ＆ 製造発注条件）

1. 実 Gerber バイナリレンダリング（[gerber_top_render.png](gerber_top_render.png)・[gerber_bottom_render.png](gerber_bottom_render.png)）の最終外観に問題がないか。
2. 独立監査 [pcb_audit.md](pcb_audit.md) の **`FAIL: 0 / WARN: 2 / CLEARED`**（① `CN0101` `Φ1.00 mm` 公差注記、② `N_C0303` マスク拡張縁 5 箇所 CAM 自動クリップ・`LED` 枠 `5V`/`3V` 軽微接触・`< 0.15 mm` シルク細線）を認知・許容できるか。
3. 問題なければ **`9_release/approval.md`** を作成・署名いただくことで **ANDON 設計〜リリース全工程（G0〜G9）を正式凍結** し、JLCPCB への Bare PCB（ENIG）製造発注および製造後の **G10（`10_bringup/`：実機受入・検証・ANDON 標準化フィードバック）** へ進むことができます。
