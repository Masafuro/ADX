<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 G2（`2_pages/`）バッチ検収サマリ — 全 18 親頁 独立 PDF 監査完了

- **ステータス**: **`Ready for Human G2 Batch Freeze`**（人間ディレクターによる `2_pages/approval.md` 凍結承認待ち）
- **適用規約**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [plan/freeze_ledger.md](../plan/freeze_ledger.md)
- **ベースライン**: [hardware/VERSO-2/spec.md](../../../../VERSO-2/spec.md)（`v0.3`）＋ [1_architecture/architecture_contract.md](../1_architecture/architecture_contract.md)（`v1.1`）＋ [parts_db/parts.sqlite](../parts_db/parts.sqlite)（有効 **45 品番**・全件原本 PDF＆EasyEDA `4.1.105` 実測一致）

---

## 1. 全体機械検証 ＆ 独立 PDF 監査サマリ

| 検証ゲート | 結果 | 証跡 |
| :--- | :---: | :--- |
| **厳密クロスページ静的チェック** (`check_sheets_static.py --strict-cross-page`) | **18/18 PASS** | `diag=0, t_miss=0, short=0, collin=0, split=0, red_err=0`、全 **28/28 NetPort `[OK]`** |
| **EasyEDA Pro `4.1.105` 描画 ＆ Micro-Gate** | **18/18 PASS** | 全頁 `netlist_verify.json ok=true (errors=0)`、非 `SHOWDANDLING` DRC `0` |
| **`NT*` Reducer Pad BOM 非混入チェック** | **18/18 PASS** | `N_NT0101`・`N_NT0801`・`N_NT0802` の全 3 点が全頁 `bom.csv` 混入 **0 件** |
| **総部品点数（3M Parent 全 18 頁合算）** | **124 実部品＋3 `NT*`** | 全頁 v1.3 記名準拠・`27` 意図的 NC 明示 |
| **独立 Read-Only サブエージェント原本 PDF 監査** | **18/18 `FAIL: 0`** | Tier S 5 頁は G2 ANDON 修正後の Round 2/3 再監査を含め **全 18 頁 `FAIL: 0`** |

---

## 2. G2 Tier S ANDON で解消された実バグ（試作前の重大予防）

1. **`S05_ISO_DCDC_1W`**: `5.1V` ツェナーの常時導通・過熱（`> 150℃`）→ **`5.6V 1W` SMA (`SMAZ5V6-13-F`, `C110526`)** へ置換、`Cout` 合計 `12.1µF > 10µF` → **`4.7µF` Basic (`C1779`)** で合計 **`6.8µF <= 10µF`** へ適合。
2. **`S08_MCU_RP2354A`**: `RP2354A` 内蔵 SMPS `COUT 10µF` 違反 → 必須 **`4.7µF ±20%`×2 (`C1779`)** へ修正、`VREG_AVDD` 欠落フィルタ → **`33Ω` (`C23140`)＋`4.7µF` (`C1779`)** 追加、USB `27Ω×2=54Ω` 二重終端 → `S04` 側 **`24Ω ±1%` (`C4198`) 単段** へ統一、緑 LED `1kΩ → 470Ω` (`C23179`)、`IOVDD` `6×100nF+4.7µF` 強化、A4 タイトル枠干渉解消。
3. **`S11_DMM_ADS131M04`**: `CH0/CH1/CH2` 直前へ共通 **`1.5nF` C0G (`C107039`)** AAF / ΔΣ チャージリザーバ追加。
4. **`S12_CLAMP_VDIV_POS`**: `S12 WARN-2`（バナナリード接続の小型 SMD パッド剥離リスク）を G2 凍結前に解消。`TP1201`/`TP1202` を **2P 5.0mm PTH ネジ止め端子台 `J1201`（`KF301-5.0-2P`, `C474881`, `2.2×2.2mm` THT）** へ換装し Round 2 独立再監査 `FAIL: 0, WARN: 1` 達成。

---

## 3. G3 / G4 / FW への重要申し送り事項（全件 Non-Blocking `WARN`）

独立監査で抽出された「電気的 `FAIL: 0` だが次工程で確実に活かす知見」を一覧化します：

1. **【G3 3D / 統合 DRC】**:
   - 全単頁で出た `SHOWDANDLING`（頁跨ぎ単ピン NetPort 警告）が G3 統合回路図で **0 件（`strictPass: true`）** になること、および `KT-0603G`（`C12624`）の緑カソード T マーク極性を JLCPCB 3D プレビューで最終確認すること。
2. **【G4/G5 PCB レイアウト不変条件】**:
   - `S08`: `VREG_LX` 直下 L2 銅箔抜き、`L0801` 極性ドット→`VREG_LX`、`VREG_FB` ケルビン配線、`CFILT` 専用 GND ビア（EP 直結・PGND 非共有）。
   - `S02`: `USBLC6-2SC6` は `J0101 → U0201 → U0401` のゼロスタブ通過配線、`N_C0201` を Pin 5–2 直近配置。
   - `S04`: `ADUM3160` バイパスループ `<= 10 mm`、`R0401..04` を IC ピン直近配置。
   - `S11`: `C1106..08`（`1.5nF` C0G）を `U1101` Pin 3–7 直近配置。
   - `S01`: `UC09-0B16F00P11` シェル足（`0.7/1.2mm`）対 `1.6mm` 基板のペーストインホール確認。
4. **【FW 申し送り】**:
   - `GPIO11`（`OHM_EN`）はドライブ強度 **`12 mA`** 設定（デフォルト 4 mA 不可、`S14`）。
   - 圧電ブザー `BUZZ_P`/`BUZZ_N` は待機時必ず同電位（DC バイアス 0V 厳守、`S08`）。
   - 低抵抗レンジは `R_REF_LO_eff = 1000 Ω + r_on (~8–12 Ω)` を 1 点校正で吸収（`S18`）。

---

全 18 頁のハッシュ・監査リンクは [plan/freeze_ledger.md](../plan/freeze_ledger.md) Section 2 へ記録済みです。内容をご確認いただき、問題なければ **`hardware/SANDBOX/SPECIAL/VERSO-2/2_pages/approval.md`** にて G2 凍結承認をお願いいたします（承認後、直ちに **G3 `3_nets/`** 統合回路図・BFS 絶縁証明・3-Way BOM 監査へ進みます）。
