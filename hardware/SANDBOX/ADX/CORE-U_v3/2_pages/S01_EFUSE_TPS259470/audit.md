<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立 PDF 監査レポート：`S01_EFUSE_TPS259470`（PBP v3.0 Gate 1）

- **監査対象**: `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01_EFUSE_TPS259470/`
- **親部品**: `U101` — TI **`TPS259470ARPWR`**（LCSC: `C3662799`, HotRod VQFN-10 `RPW0010A`）
- **対象 `sheet.json` SHA-256**: `947bb05eb32c3b0ae894f243104da2fb0f1d0f8c6abb766dda90e011d4c1e36b`
- **監査基準**: `hardware/pbp/pbp_audit_playbook.md`（v3.0 §1・§2 `P2-01`〜`P2-07`）、`hardware/pbp/pbp_rules.md`（v3.0 R1・R3・R4）
- **監査ロール**: 独立 Read-Only 監査 AI（`conversationId: 22c13b8a-b0ad-4402-9ee6-5f16aa9ed609`、クリーンコンテキスト・原本メーカー PDF および実出力生データのみに基づく一次検証）
- **実施日**: 2026-12-01

### 検証に使用した一次エビデンス一覧
1. **ページ出力生データ**: `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `placed_pins.json`, `schematic.png`（直接目視）
2. **上位仕様・契約書**: `hardware/CORE-U/rev6/spec.md`（v0.7）, `1_architecture/architecture_contract.md`, `hardware/library/reducer_pad/spec/reducer_pad_spec.md`（v1.0）, `catalog.json`
3. **原本メーカー PDF データシート（`hardware/SANDBOX/ADX/CORE-U/parts_db/datasheets/`）**:
   - `C3662799_TPS259470ARPWR.pdf`（TI `ZHCSL91B` / `SLVSFC9`, Rev. Mar 2022, 72p）
   - `C14663_CC0603KRX7R9BB104.pdf`（YAGEO X7R 6.3V–250V, V.26, Nov 2024, 29p）
   - `C25819_0603WAF4702T5E.pdf`, `C4184_0603WAF2002T5E.pdf`, `C22790_0603WAF1202T5E.pdf`, `C22765_0603WAF1201T5E.pdf`（UNI-ROYAL Thick Film V.3, Feb 2019, 9p）
   - `C66198_MMSZ5231BT1G.pdf`（onsemi `MMSZ5221BT1/D` Rev. 14, Mar 2015, 7p — 画像直接読取併用）
   - `C1604_0603B222K500NT.pdf`, `C29823_1206B475K500NT.pdf`（Fenghua General Type MLCC, 30p）
   - `C178259_SMF12A.pdf`（Jingdao `SMF` Series, 2020.10, 4p — 上流/下流 TVS クランプ電圧 $V_C \le 19.9\text{ V}$ 照合用）

---

## 1. 監査サマリー（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 要旨 |
| :-: | :--- | :---: | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | **`PASS`** | `U101` 全 10 ピンおよび HotRod VQFN-10（Pin 5/6 VBUS パワーバー、GND EP なし）・`D102` SOD-123 極性が TI / onsemi 原本 PDF と 100% 一致 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | **`PASS`** | EN/UVLO・OVLO（5.5V 非誤遮断・12V 安全遮断）・ILIM・DVDT・D102 クランプ・熱収支・`-40〜+85℃` 余裕を全数式再計算し全項目適合 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | **`WARN`** | Mode 1 逆流阻止・12V OVLO・D102 ゴースト防止は適合。**`[WARN-01]`** `U101.3 (AUXOFF)` の最大シンク電流/オン抵抗が TI PDF に未規定（12V OVLO 時 `S11` から `~1.96 mA` シンクの実測確認要） |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **`PASS`** | 全 MLCC 50V X7R・抵抗定格適合。`U101.10 (ITIMER)` N.C. の PDF 根拠・緑 `×`・DRC Error/Float 0 確認（`[NOTE-01]` `C103` 実厚 `1.90 mm` vs 3D `1.30 mm` 差を記録） |
| **P2-05** | **Reducer Pad（`NT101`）適合性** | **`PASS`** | `NT101` (`ADX_RED_150_025`) Pin 1 (W)=`USB_POW_VBUS`, Pin 2 (T)=`USB_POW_VBUS_DIV`, `add_into_bom=false`、`bom.csv` 内 `NT*` **0 件**確認 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | **`PASS`** | `netlist_verify.json` `errors=0`、BOM/ネットリスト/配置 100% 一致、`schematic.png` 誤読・重大重畳なし（`[NOTE-02]` 軽微な表題枠折返しのみ） |
| **P2-07** | **下流地雷の明示抽出** | **`PASS`** | HotRod 非 GND バー・`U101_FANOUT` Region Rule・`ILM < 50 pF`・MSL-2・`C103` 実厚・`AUXOFF` Bring-Up 実測項目を網羅抽出 |

---

## 2. 項目別 敵対的検証詳細

### P2-01：ピン配列 ＆ パッケージ照合 — `PASS`
- `U101`（TI `TPS259470ARPWR`）全 10 ピンおよび HotRod VQFN-10（底面中央 2 本長尺バー = Pin 5 `IN` / Pin 6 `OUT`、GND EP なし）が原本 PDF と 100% 一致。
- `D102`（onsemi `MMSZ5231BT1G` SOD-123）Pin 1 (K) → `EFUSE_FLT_N`、Pin 2 (A) → `GND` 確認。

### P2-02：絶対最大定格 ＆ ディレーティング — `PASS`
- **EN/UVLO (`47k/20k`)**: Rising `4.020 V` typ（全温度 `±2%` 最悪 `3.849–4.219 V < 4.50 V`）、`19.9 V` サージ時 `V_EN <= 6.110 V < 6.5 V` Abs Max。
- **OVLO (`47k/12k`)**: Rising `5.900 V` typ（全温度 `±2%` 最悪 `5.630–6.213 V > 5.50 V` 非誤遮断保証）、`12.0 V` 時 `2.52 V`（確実遮断）、`19.9 V` サージ時 `4.18 V < 6.5 V` Abs Max。
- **ILIM (`1.2k`)**: `2.778 A` typ（最悪 `2.451–3.119 A > 2.0 A`、`≥ 750 Ω` UL 2367 適合）。
- **DVDT (`2.2 nF 50V`)**: `0.909 V/ms` typ（5V ランプ `~5.5 ms`）。
- **`D102` (`5.1V`)**: 最悪クランプ `<= 5.48 V < 6.5 V`、電力 `<= 16.2 mW`（85℃ 定格 `433 mW` の `3.7%`）。
- **温度・熱収支**: 全 10 実部品が Mode 1 `-40〜+85℃` に対し `+40℃` 以上余裕。2A 連続時 `U101` 損失 `180 mW max` → `T_J <= 86.2℃ << 125℃`（@ `T_A = 70℃`）。

### P2-03：多モード ＆ 過渡・逆流解析 — `WARN`（`WARN-01`）
- Mode 1 逆流阻止（`I_REVLKG ~ 4.86 µA` → 上流 `<= 0.16 V`）、`V_OUT` 絶対最大 `21 V > D103 19.9 V`、Mode 1+2 同時給電時の黄/橙警告、12V OVLO 遮断、5.5V 正常時の `S11 10 kΩ` ブリードによるゴースト防止すべて適合。
- **`[WARN-01]`**: `U101.3 (AUXOFF)` の最大シンク電流/オン抵抗が TI PDF に未規定（12V OVLO 時に下流 `S11` から約 `1.96 mA` をシンク）。Bring-Up にて `EFUSE_FLT_N` $V_{OL}$ 実測確認必須。

### P2-04：受動部品・意図的 N.C. 妥当性 — `PASS`（`NOTE-01`）
- 全 MLCC 50V X7R、全抵抗 0603WAF ±1%。`U101.10 (ITIMER)` N.C. の TI PDF Table 6-1 根拠・緑 `×`・DRC Error/Float 0 (`strictPass: true`) 確認。
- **`[NOTE-01]`**: `C103` (`1206B475K500NT`) 実厚最大 `1.90 mm`（3D モデル `1.30 mm` より `+0.60 mm` 高）。

### P2-05：Reducer Pad（`NT101`）適合性 — `PASS`
- `NT101` (`ADX_RED_150_025`): `Pin 1 (Wide)` = `USB_POW_VBUS`、`Pin 2 (Thin)` = `USB_POW_VBUS_DIV`（`R103.1`, `R105.1`）、`add_into_bom = false`、**`bom.csv` 内 `NT*` 0 件**確認。

### P2-06：BOM・ネットリスト・視覚品質 — `PASS`（`NOTE-02`）
- `netlist_verify.json`: `ok: true` (`9/9`, `errors: 0`)。BOM 9 行 10 実部品完全一致。`schematic.png` 誤読・重大重畳ゼロ（`[NOTE-02]` タイトル枠折返しのみ）。

### P2-07：下流への申し送り事項
- **PCB**: `U101` 底面 HotRod Pin 5/6 VBUS バー直下 GND ビア厳禁（Top 銅箔ベタ放熱）、`U101_FANOUT` Region Rule（パッド端 `<= 0.50 mm`）、`ILM < 50 pF` 最短配置、`C103` 実厚 `1.90 mm`、`NT101` 橋接銅同期＆JLCPCB 発注備考。
- **PCBA**: `U101` MSL-2・捺印 `2A9H`・ステンシル開口（Pin 5/6 `82%`）、`D102` 極性帯 = Pin 1 (`EFUSE_FLT_N`)・捺印 `E1`。
- **下流 `S11` / Bring-Up**: 12V OVLO 時 `AUXOFF` シンク（`~1.96 mA`）の `EFUSE_FLT_N` $V_{OL}$ 実測、5.5V 正常時の赤ゴーストゼロ確認、4.5V/5.5V 両端確認。

---

## 3. 総合判定 ＆ 独立監査サインオフ

- **総合判定**: **`PASS WITH NOTES`**（`FAIL: 0` / `WARN: 1` / `PASS: 6`）
- **ゲート通過可否**: **`CLEARED`**
