<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 8 (`8_ux_silk/`): 4 段階タイポグラフィ UX シルク・`USER_GUIDE.md`・銅箔ロック検証

- **プロジェクト**: `Sandbox_ADX_CORE_CX5_v2_91596`
- **適用規格**: [`docs/ja/pcb_typography_rules.md`](../../../../../docs/ja/pcb_typography_rules.md)（v1.0: `H1=2.70 / H2=2.00 / BODY=1.50 / CAPTION=1.10 mm`）＋ [`docs/ja/8858_formfactor.md`](../../../../../docs/ja/8858_formfactor.md)（v0.2）
- **ステータス**: **`REVIEW_READY`**（**銅箔ハッシュ完全一致**・**Total PCB DRC = `0`**）

---

## 1. 成果物一覧

| ファイル | 内容 |
| :--- | :--- |
| [`ux_silk_report.json`](ux_silk_report.json) | 適用統計・ロゴ情報・`copper_lock_sha256` 一致検証・DRC 結果 |
| [`g8_native_top_silk.png`](g8_native_top_silk.png) | EasyEDA Pro ネイティブ 2D Top シルク画面（`L1+L3` 分離キャプチャ） |
| [`g8_native_bottom_flipped.png`](g8_native_bottom_flipped.png) | EasyEDA Pro ネイティブ 2D Bottom シルク画面（`L2+L4` 実体反転キャプチャ） |
| [`USER_GUIDE.md`](USER_GUIDE.md) | ユーザーガイド（`3.3V ONLY` 警告・ポート表・`SDI`・LED ピン `PB6`/`PB7`・FW 注意点 F-07） |

---

## 2. 検証結果（実測）

| チェック項目 | 結果 | 備考 |
| :--- | :---: | :--- |
| **銅箔不変検証（`copper_lock_sha256`）** | **PASS（完全一致）** | `f9d7826d87ba415f == f9d7826d87ba415f` |
| **Total PCB DRC** | **PASS (`0` 件)** | シルク追加後もゼロエラー維持 |
| **Zone D Designator 整理** | **PASS (`40` 点 → Layer 9)** | `NT*` 7 点＋受動部品 `R*`/`N_C*`・前面 `SW*`/`J*`・`LED*`・`CN1001`・`U0601`/`U0201`/`U0401`・`J1101` を Top Assembly 層へ退避（`U0701` のみシルク維持・文字被りゼロ） |
| **4 段階タイポグラフィ準拠** | **PASS (`76` テキスト ＋ `2` ロゴ)** | `H1=2.70 / H2=2.00 / BODY=1.50 / CAPTION=1.10 mm`, `W ≥ 0.15 mm` |
| **公式ブランドロゴ（ベクター化）** | **PASS (`2/2`)** | 表面: `logo/adx_v5_logo_3.png`（`10.0×4.16 mm`）／裏面: `logo/arle-cc-black-transparent.png`（`10.0×2.62 mm`, 反転読取確認済） |
| **IDC 20P ピンアウト役割分担** | **PASS（表=MCU / 裏=ADX）** | **表面**: `CH32X035` 実ピン名（`PA1`〜`PA5`, `PB8`〜`PB12`, `GND`, `5V`）／**裏面**: `ADX-BUS v5.0` 機能名（`AIN`〜`SCK`, `GND`, `5V`）を 1:1 ピッチ配置 |
| **オンボード SDI・LED ピン表記** | **PASS** | `J1101`: `3V3`/`GND`/`PC18/DIO`/`PC19/CLK`、`LED0701`: `U1 PB6`、`LED0702`: `U2 PB7`、`LED0401`: `PWR 3V3` |
| **安全警告・USB ポート識別シルク** | **PASS** | `USB-COM`＋シェル右 `90°` **`COM`**（`J0501`）・`USB-POW`/`5V/2A`＋シェル右 `90°` **`POW`**（`J0101`）・`3.3V ONLY!` / `NOT 5V TOL.` / `BUS v5.0` / `ROM` / `UF2` / `PWR SW` / `SDI` / `NO THT` |
| **機械補助・光学・ベンダー中立** | **PASS** | `Φ7.0 mm` ワッシャ円（表裏 4 箇所）、`M1`–`M3` ブルズアイ、`M4` **表面のみ `5.0×5.0 mm` ベタ正方形**（JLCPCB `Mark on PCB`: `2D Barcode only` 対応、裏面撤去済）、裏面 `FAB ID ZONE (14×3 mm)`（注文番号文字列焼込なし） |

- **SHA-256**: `ux_silk_report.json` = `3127fe446569e0fc`, `g8_native_top_silk.png` = `113b841011529392`, `g8_native_bottom_flipped.png` = `94f24bb2354ebcff`

---

## 3. ご確認・承認チェックリスト

- [ ] [`g8_native_top_silk.png`](g8_native_top_silk.png) および [`g8_native_bottom_flipped.png`](g8_native_bottom_flipped.png)（表裏ロゴ・`USB-COM`/`USB-POW`・`PC18`/`PC19`・`PB6`/`PB7`）で文字被り・誤認がないかご確認ください。
- [ ] 問題なければ **`8_ux_silk/approval.md`** にてご承認いただければ、最終 **Gate 9（`9_release/`：Gerber/Drill/BOM/CPL/`.epro` 出力・`verify_reducer_pads.py`・独立バイナリ監査・`release_jlcpcb/` 凍結・JLCPCB PCBA 原価再試算）** へ進みます。
