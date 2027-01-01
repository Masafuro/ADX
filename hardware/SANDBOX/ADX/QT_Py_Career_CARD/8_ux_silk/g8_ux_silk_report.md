<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate `G8` 完了報告書：銅箔不変下 UX・シルク・ドキュメント整備（`8_ux_silk/`）

- **対象ボード**: `ADX Carrier for QT Py`（EasyEDA Pro プロジェクト `ADX_Carrier_for_QT_Py`）
- **作成日**: `2027-01-01`
- **ステータス**: **`ReadyForApproval`**（EasyEDA Pro 実基板シルク・銅箔不変証明・ガイド一式の最終確認・G8 承認待ち）
- **成果物一覧**:
  - 協働確定シルク下書き（表・裏 1:1）: [8_ux_silk/silk_draft_v3.png](silk_draft_v3.png)
  - EasyEDA Pro ライブ実描画図（表 / 裏反転）: [8_ux_silk/g8_native_top_silk.png](g8_native_top_silk.png) / [8_ux_silk/g8_native_bottom_flipped.png](g8_native_bottom_flipped.png)
  - 機械可読 UX・銅箔ロック検証レポート: [8_ux_silk/ux_silk_report.json](ux_silk_report.json)
  - D3 アイコン付き `ARLE.cc` モノクロ素材: [8_ux_silk/arle_d3_cc_lockup_900bw.png](arle_d3_cc_lockup_900bw.png)
  - ユーザーガイド: [8_ux_silk/USER_GUIDE.md](USER_GUIDE.md)
  - CircuitPython ピン定義ライブラリ: [8_ux_silk/adx_qtpy.py](adx_qtpy.py)

---

## 1. 銅箔不変契約（Copper Lock）＆ ライブ DRC 検証結果

| 検証項目 | 実測結果 | 判定 |
| :--- | :--- | :-: |
| **G7 凍結 `copper_lock_sha256`** | `9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1` | — |
| **G8 完了時 `copper_lock_sha256`** | **`9cd63970688de160dbb8302e3542830e7fe471a3fc942b9582b13a15369c0fc1`**（完全一致・銅箔改変 `0`） | **PASS** |
| **厳格モード Total PCB DRC** | **`0` 件**（`eda.pcb_Drc.check(true, true, true)` — 全項目ゼロ） | **PASS** |
| **Zone D リファレンス退避** | 全 `16 / 16` 部品のデフォルト RefDes を Top Assembly（Layer 9）へ退避 | **PASS** |
| **ADX タイポグラフィ 4 トークン準拠** | `H2 (2.00mm)` / `BODY (1.50mm)` / `CAPTION (1.10mm)` のみ使用・最小線幅 `0.15mm`・向き `0°/90°` 統一 | **PASS** |
| **公式ロゴ反映** | Top L3: `ADX v5` 公式ロゴ / Bottom L4: **D3 アイコン付き `ARLE.cc` 公式ロックアップ** (`17.5mm`) | **PASS** |
| **機構・光学・工場中立仕様** | 四隅 M3 `Φ7.0mm` ワッシャ円（表裏）・`M1–M3` Bullseye・`M4` 5×5mm 2D 枠・裏面 `FAB ID ZONE` (`14×3.5mm` 完全空白) | **PASS** |

---

## 2. 協働 UX デザイン反映サマリ（Draft v1 → v2 → v3 → 実基板）

1. **表面（Top Silkscreen, Layer 3）**:
   - 左上ギャラリーへ `ADX v5` ロゴ ＋ `QT Py CARRIER` ＋ `ADX-BUS v5.0 v1.0`。
   - `J0401 (1×16P)` 真上に `Body (1.50mm)` 縦書き機能名定規（`GND, AIN..3V3, 5V, GND`）＋ グループ区切り目盛り。左プロトエリアは左縁行番号（`1, 5, 10, 14`）のみの引き算設計。
   - 右 QT Py スロット内に **挿す前 UI**（`QT PY ONLY / NO XIAO / USB-C ▼` ＋ 破線外形）、指逃げ帯に **常時可視 UI**（`[ 5V 500mA MAX ]` 枠を QT Py 枠と幅揃え `X=57.1..74.9`）。
   - 受動部品 RefDes を全廃し、`5V`/`3V3` LED、`750mA` PTC、`I2C PU`（DNP）、`QT I2C` のみ機能表記。
2. **裏面（Bottom Silkscreen, Layer 4）**:
   - D3 コーナーマーク付き **`ARLE.cc`** 公式ロックアップ ＋ `QT Py CARRIER v1.0` ＋ `ADX-BUS v5.0 CC-BY-SA 4.0`。
   - ユーザーご指摘を反映し、**`QT Py <-> ADX-BUS` チートシート表（`20.0 × 26.4 mm`）** と **`POWER SPEC` 枠（`16.0 × 7.6 mm`）** をコンパクト化して THT パッドから `2.75〜3.5 mm` の十分な離隔を確保。
   - `J0401` 裏面に論理ピン番号（`G, P1..P11, 3V, 5V, G`）、左縁にテストパッド表示（`5V / 3V3 / GND`）、`J0301` 裏面に `QT I2C` ピン順、`FAB ID ZONE`（`14.0 × 3.5 mm`）は完全空白を予約。

---

## 3. 次工程（Gate `G9`）への引継ぎ事項

- 次 Gate **`G9`（製造出図・独立 Read-Only バイナリ/DFM 監査・フロントプレート設計・発注パック）** では、EasyEDA Pro から JLCPCB 製造ファイル一式（Gerber ZIP, Drill, BOM CSV, CPL CSV, `.epro`）を `release_jlcpcb/` へ出力し、**独立 Read-Only 監査エージェント** による実バイナリ監査（`FAIL = 0`）と `build123d` フロントプレート（STEP/STL・干渉 `0.0000 mm³`）を作成して最終リリースを完成させます。
