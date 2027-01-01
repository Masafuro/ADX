<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G9` 完了報告書：製造出図・独立監査・フロントプレート・発注パック（`9_release/` & `release_jlcpcb/`）

- **対象ボード**: `ADX Carrier for QT Py`（v1.0 / `8858 Form Factor v0.2` / `ADX-BUS v5.0`）
- **作成日**: `2027-01-01`
- **ステータス**: **`Frozen`**（独立 Read-Only 監査 **`PASS (17/17, FAIL=0)`** 完了・`2027-01-01 15:24 JST` 人間承認凍結済 → [9_release/approval.md](approval.md)）
- **独立監査報告書**: [9_release/pcb_audit.md](pcb_audit.md)（**`PASS 17/17, FAIL = 0`**）
- **最終実ガーバー＋335 穴検証図**: [9_release/g9_gerber_release_verify.png](g9_gerber_release_verify.png)

---

## 1. JLCPCB 発注パック（`release_jlcpcb/` — `8858 v0.2 §7.2` Layer B・JLCPCB 専用）

| ファイル | 用途 | SHA-256（先頭 12 桁） |
| :--- | :--- | :---: |
| [ADX_Carrier_for_QT_Py_v1_gerber.zip](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_gerber.zip) | 製造用 Gerber ＋ Excellon ドリル一式（`88×58 mm, 2L, 335 holes`） | `4ed486edd751...` |
| [ADX_Carrier_for_QT_Py_v1_bom_jlcpcb.csv](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_bom_jlcpcb.csv) | JLCPCB PCBA 用 BOM（11 LCSC 品番 / 13 実装部品 / DNP 混入 `0`） | `7182542ac124...` |
| [ADX_Carrier_for_QT_Py_v1_cpl_jlcpcb.csv](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_cpl_jlcpcb.csv) | JLCPCB PCBA 用 CPL（Top 片面 13 部品限定 / `J0401, R0301, R0302` 除外済） | `41be91b6af73...` |
| [ADX_Carrier_for_QT_Py_v1_final.epro](../release_jlcpcb/ADX_Carrier_for_QT_Py_v1_final.epro) | EasyEDA Pro プロジェクト完全スナップショット | `56cc719afaeb...` |
| [SHA256SUMS.txt](../release_jlcpcb/SHA256SUMS.txt) | 上記 4 ファイル完全整合性チェックサム | — |

### 光学マーカー `M1〜M4` ＆ `FAB ID ZONE` 実装仕様（実 Gerber 検証済）
- **`M1 (6, 44)` / `M2 (82, 44)` / `M3 (6, 14)`**: 表裏（`GTO` / `GBO`）とも `8858 v0.2 §5.2` 準拠ブルズアイ（中心白ドット `Φ1.20 mm`・外周白リング `Φ3.00 / 4.00 mm`・表裏同一 CAD 座標によるキラル対称）。
- **`M4 (82, 14)`**: **Top（`GTO`）のみ** JLCPCB `Mark on PCB` 用の **`5.0 × 5.0 mm` 白ベタ予約枠**（`X = 79.5〜84.5, Y = 11.5〜16.5 mm`）を配置（Bottom `GBO` は空白）。
- **裏面 `FAB ID ZONE`**: `X_pcb = [59.4, 73.4], Y = [2.4, 5.9] mm` は完全空白（`JLCJLCJLCJLC` 等の注文番号文字列は未焼き込み）。

### JLCPCB 発注設定チェックリスト（必須確認）
- **対象工場区分**: **JLCPCB 専用発注パック（Layer B）**。他社工場へ転用する場合は、`8858 v0.2 §7.2` に従い Top `M4` の `5.0 × 5.0 mm` 白ベタ予約枠を除去（または相手工場仕様／公式 DataMatrix へ差し替え）すること。
- **PCB 仕様**: 2 層 FR-4 / 板厚 `1.6 mm` / 銅厚 `1 oz` / 推奨レジスト色：**マットブラック（白シルク）** / 表面処理：LeadFree HASL または ENIG
- **トレーサビリティ印字（`Mark on PCB` — 必須設定）**:
  - **`Mark on PCB` = `2D Barcode only`** / コード種別 **`Data Matrix`** / サイズ **`5×5 mm`** / 配置 **`Specify Position`**（Top `M4 (82.0, 14.0)` の `5.0 × 5.0 mm` 白ベタ枠へレーザー印字置換）
  - **印字内容（`8858 v0.2 §5.2 / §7.2` 標準 10 桁数字・`12×12` ECC200）**:
    - **`Prefix`**: **`433738`**（`board_key = ADX_Carrier_for_QT_Py_v1` の `uint32_be(SHA-256[0:4]) % 1_000_000`）
    - **`Unique Code`**: **`Remove`**（10 桁・`12×12` セルサイズ維持のため必須）
    - **`Incremental Number`**: **`0001`**（4 桁・実データ例：`4337380001`, `4337380002`, ...）
  - **`Confirm Production File` = `Yes`** を必ず有効化し、JLCPCB 提示の生産確認ファイル（`qrt` 層）で `M4` 位置への正確な置換を確認すること。
  - ※ **`Both`（2D Barcode + 下部シリアル文字）は不可**（下部シリアル文字が M3 座面クリアランスと干渉するため、`2D Barcode only` 限定）。また `Mark on PCB` をオフのまま発注すると `M4` に白ベタ四角がそのまま残るため注意。
- **注文番号印字（`Remove Order Number` — `Mark on PCB` とは別機能）**:
  - 発注画面に `Remove Order Number` が表示される場合は **`Yes`** を選択（`JLCJLCJLCJLC` は焼き込んでいないため `Specify a location` は不要）。
  - ※ 実画面観測（2026-12-20）の通り、JLCPCB 発注画面では `Remove Order Number` が非表示で `Mark on PCB` のみ表示される場合があるため、実発注時の最新 UI を確認すること。
- **PCBA 仕様**: **Assembly Side = Top Side Only**（経済型 / Economic PCBA 適合・全 13 部品中 SMD 12 点＋THT 1 点 `CN0101`）
- **※ 別途同梱部材（基板非実装）**: QT Py 側へはんだ付けする短足オスヘッダ（2.54mm 1×7P × 2 本・樹脂高 `1.5 mm` 推奨）

---

## 2. `8858 v1` 標準筐体対応 フロントプレート（`build123d` STEP / STL）

公式 [ADX 8858 v1 標準筐体](../../../CARD/Reference/v1/enclosure/concept.md)（`96.0 × 90.0 × H24.0 mm`）の前面スロットへそのまま無加工で嵌合する **2 種類の交換式フロントプレート** を `build123d` で設計・干渉検証しました（化粧面を下にして **サポート材ゼロ** で FDM 造形可能）。

| バリアント | 開口仕様 | 干渉検証 | 成果物 |
| :--- | :--- | :---: | :--- |
| **標準 2 穴プレート** | 2 階 **QT Py USB-C**（`X=+22.0, Z=18.3, 12.2×6.2 R2`）＋ 1 階 **STEMMA QT**（`X=+6.6, Z=10.2, 8.4×5.2 R1`） | **`0.000000 mm³`** (`is_valid=True, solids=1`) | [adx_qtpy_front_standard.step](enclosure/adx_qtpy_front_standard.step) / [.stl](enclosure/adx_qtpy_front_standard.stl) / [4view.png](enclosure/adx_qtpy_front_standard_4view.png) |
| **端子台拡張 3 穴プレート** | 上記 2 穴 ＋ 左プロト `r=0,1` 用 **7 極 5.08mm / 10 極 3.5mm 端子台窓**（`X=-16.8, Z=14.6, 34.6×11.6 R1.2`） | **`0.000000 mm³`** (`is_valid=True, solids=1`) | [adx_qtpy_front_terminal.step](enclosure/adx_qtpy_front_terminal.step) / [.stl](enclosure/adx_qtpy_front_terminal.stl) / [4view.png](enclosure/adx_qtpy_front_terminal_4view.png) |

---

## 3. 全工程 Gate `G0`〜`G9` 完走サマリ

- **`G0–G8` 全承認凍結済**・**`copper_lock_sha256` (`9cd63970...`) 100% 不変**・**Total PCB DRC = `0`**・**独立監査 3 回（G2 / G3 / G9）すべて `FAIL = 0`**。
- 本 Gate `G9` は `2027-01-01 15:24 JST` に人間承認・凍結（[9_release/approval.md](approval.md)）を完了しました。JLCPCB 製造発注および到着後の **`G10` 実機受入試験**（`10_bringup/`）へ移行可能です。
