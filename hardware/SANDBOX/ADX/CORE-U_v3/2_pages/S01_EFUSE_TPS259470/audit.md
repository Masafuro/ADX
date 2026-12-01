<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立 PDF 監査レポート：`S01_EFUSE_TPS259470`（Rev 1.2 / PBP v3.0）

- **対象プロジェクト**: ADX CORE-U v3（`hardware/SANDBOX/ADX/CORE-U_v3`）
- **対象ページ**: `S01_EFUSE_TPS259470`（Rev 1.2：`NT101` + `NT105`/`NT106` HotRod `0.30 mm` Reducer Pad 構成）
- **親部品（3M Parent）**: `U101` TI `TPS259470ARPWR`（LCSC `C3662799` / HotRod VQFN-10 `RPW0010A`）
- **監査日**: 2026-12-01
- **監査ロール**: 独立 Read-Only 監査 AI（PBP v3.0 R3 ロール分離・クリーンコンテキスト、`conversationId: aac803e2-31cd-4711-82cb-d460cf97ef76`）
- **監査対象 `sheet.json` SHA-256**: `25f6a94bc85874b57625f683438d509333a1d29bf1ec3c0b974916d5a42631cf`

---

## 1. 総合判定（Overall Verdict）

| 項目 | 判定・件数 |
| :--- | :--- |
| **総合判定（Verdict）** | **`PASS WITH NOTES`** |
| **内訳（P2-01 〜 P2-07）** | **`FAIL: 0` / `WARN: 2` / `PASS: 7`** *(全 7 カテゴリ `FAIL = 0`)* |
| **Phase 2 ゲート通過判定** | **`CLEARED`** *(人間マネージャーによる `WARN` 認知のうえ凍結・次工程進行可)* |

### 残存 `WARN` 要約（電気的・製造的ブロッカーなし）
1. **`WARN-01`（`P2-06` 回路図軽微視覚所見）**: `schematic.png` にてネットラベル `VBUS_EFUSE_U101` の `_` 部が `EFUSE_DVDT` の垂直配線（`x=835`）を跨いでおり、また `USB_POW_VBUS_DIV` ラベル下縁が `R103` 上部のジャンクションドット（`335, 655`）にわずかに接している（いずれも完全判読可能でショート・未接続・誤読なし）。また EasyEDA 標準 A4 タイトルブロックの `Page` 欄で `S01_EFUSE_TPS2594` / `70` が枠線に近接折り返しされている。
2. **`WARN-02`（`P2-07` Phase 4/5 下流必守条件）**: `NT105`/`NT106`（`ADX_RED_150_030`）の `2.0 A` 連続通電安全性は、**① `U101.5/6` からの `0.30 mm` スタブ長を `≤ 0.40 mm` に厳守すること**、および **② Phase 5 で `sync_reducer_pads.mjs` による台形橋接銅同期と `verify_reducer_pads.py` 全項目 PASS を完了すること** が前提条件となる。長尺化や未橋接は発熱・断線リスクとなるため、Phase 4/5 へ必須引継ぎ事項として明示する。

---

## 2. 一次参照ソース（Primary Evidence Audited）

設計 AI の説明文書・旧監査ログには一切依存せず、以下の一次ファイルおよび一次メーカー仕様のみを直接検証した：

1. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01_EFUSE_TPS259470/sheet.json`（SHA-256: `25f6a94bc85874b57625f683438d509333a1d29bf1ec3c0b974916d5a42631cf`）
2. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01_EFUSE_TPS259470/schematic.png`（全部品・全ピン・全配線・ジャンクションドット・`NT101`/`NT105`/`NT106` 向き直接視覚監査）
3. `hardware/SANDBOX/ADX/CORE-U_v3/2_pages/S01_EFUSE_TPS259470/drc.json`、`bom.csv`、`netlist.json`、`netlist_verify.json`、`placed_pins.json`
4. `hardware/library/reducer_pad/spec/catalog.json` ＆ `reducer_pad_spec.md`（SSOT v1.1）
5. `hardware/SANDBOX/ADX/CORE-U_v3/1_architecture/architecture_contract.md`（v1.2）＆ `hardware/CORE-U/rev6/spec.md`（v0.7 SSOT）
6. 一次メーカーデータシート仕様照合：TI `TPS25947` / `TPS259470ARPWR`（SLVSFC9 / RPW0010A）、onsemi `MMSZ5231BT1G`（SOD-123）、UNI-ROYAL `0603WAF*`、YAGEO `CC0603KRX7R9BB104`、FH `0603B222K500NT` / `1206B475K500NT`

---

## 3. Gate 1 チェックリスト総括（`P2-01` 〜 `P2-07`）

| ID | 検証カテゴリ | 判定 | 実測・再計算エビデンス要約 |
| :-: | :--- | :-: | :--- |
| **P2-01** | **3M Parent・ピン配列・パッケージ照合** | **PASS** | 親部品 `U101` (`TPS259470ARPWR`, 10-pin HotRod VQFN-10 `VQFN-10_L2.0-W2.0-P0.45-TL`) 1 点＋2 端子実部品 9 点＋2 端子 `NT*` 3 点。全 10 ピンを TI 一次データシートと `netlist.json` で 1:1 突合完了。 |
| **P2-02** | **絶対最大定格・電気計算・ディレーティング** | **PASS** | EN/UVLO `4.02V` typ (`≤ 4.22V` 最悪 `< 4.5V`、`19.9V` サージ時 `≤ 6.11V < 6.5V`)、OVLO `5.90V` typ (`5.63–6.21V` 最悪、5.5V 非誤遮断、`19.9V` 時 `≤ 4.18V < 6.5V`)、ILM `2.78A` (`1.2kΩ ≥ 750Ω`)、D102 クランプ `≤ 5.4V < 6.5V` (`≤ 15.7mW ≪ 500mW`)。全実部品 `-40〜+125℃` 以上。 |
| **P2-03** | **多モード・過渡・逆流解析** | **PASS** | `AUXOFF(3) \|\| FLT#(4)` オープンドレイン Wired-OR により衝突なし。通常通電時は双方 Hi-Z、OVLO/UVLO/RCB/OC/熱遮断時は Low 駆動。Mode 1 外部受電時は True Reverse Current Blocking により上流逆流ゼロ。 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | **PASS** | `U101.10 (ITIMER)` は TI 規定通り開放（最速過電流応答）かつ緑 `×` フラグ付与・`drc.json strictPass=true`。`C106` 2.2nF 50V X7R (`SR=0.91 V/ms`, `t_R≈5.5 ms`)、`C101` 100nF 50V X7R、`C103` 4.7µF 50V X7R 1206 いずれも耐圧・温度特性十分。 |
| **P2-05** | **Reducer Pad (`NT101/105/106`) 適合性 ＆ 2A 熱検証** | **PASS** | 3 点すべて `Pin 1 (W)` = `POWER_2A` 幹線、`Pin 2 (T)` = 支線／HotRod ピン、`add_into_bom=false`、`bom.csv` 混入 **0 件**。`NT105/106` (`ADX_RED_150_030`) の `0.40 mm` スタブ＋`0.95 mm` テーパ抵抗は **`1.57–1.62 mΩ` @ 85℃**（2A 時 `3.2 mV` / `6.3–6.5 mW`、局所 `ΔT < 0.3℃`）。 |
| **P2-06** | **BOM・ネットリスト・DRC・視覚品質** | **PASS** *(WARN-01)* | `drc.json strictPass=true` (`verbose=[]`)、`netlist_verify.json ok=true` (11 ネット完全一致)、`netlist.json` × `sheet.json` × `bom.csv` (10 実部品 / 9 行 / `NT*` 0 件) 100% 一致。配線 52 セグメント中、斜め線 0・同軸重複 0・未分割 T 字 0・異ネット端接触 0。軽微なラベル接触のみ `WARN-01` 記録。 |
| **P2-07** | **下流 PCB / PCBA / クロスページ地雷抽出** | **PASS** *(WARN-02)* | ① `NT105/106` `≤ 0.40 mm` 最短配置＋橋接銅同期必須、② `U101` 底面 HotRod Pin 5/6 VBUS バー直下の GND ビア厳禁、③ `NT*` の CPL 除外、④ `S11` 側 `EFUSE_FLT_N` ツェナー軟膝リークとブリード抵抗協調を申し送り。 |

---

## 4. 詳細検証結果

### 4.1 3M Parent 適合性 ＆ 部品構成（`P2-01`）
- **親部品（`max(sch_pin_count, pcb_pad_count) >= 3`）**: **`U101` のみ（1 インスタンス）**
  - `TPS259470ARPWR`（LCSC `C3662799`, `VQFN-10_L2.0-W2.0-P0.45-TL`, 10 ピン）
- **付随 2 端子実部品（9 点 / 8 品番、`add_into_bom=true`）**:
  - コンデンサ 3 点：`C101` (`C14663`), `C103` (`C29823`), `C106` (`C1604`)
  - 抵抗 5 点：`R103`, `R105` (`C25819`), `R104` (`C4184`), `R106` (`C22790`), `R107` (`C22765`)
  - ツェナーダイオード 1 点：`D102` (`C66198`, `MMSZ5231BT1G`, `SOD-123`)
- **付随 2 端子 Reducer Pad（3 点、`add_into_bom=false`）**:
  - `NT101` (`ADX_RED_150_025`), `NT105` (`ADX_RED_150_030`), `NT106` (`ADX_RED_150_030`)
- **判定**: PBP v3.0 R4.2（1 親インスタンス ＝ 1 Page、同居部品はすべて 2 端子）に **100% 適合**。

#### `U101`（`TPS259470ARPWR`）全 10 ピン一次照合（`netlist.json` × TI データシート）

| Pin | シンボル名 | `TPS259470A` 一次機能 | 接続ネット (`netlist.json`) | 接続先・照合結果 |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `EN/UVLO` | イネーブル／低電圧ロックアウト入力（abs max `6.5V`） | `EFUSE_EN` | `R103.2`, `R104.1` — **OK** |
| **2** | `OVLO/OVCSEL` | 過電圧ロックアウト入力（`470A` は `OVLO`, abs max `6.5V`） | `EFUSE_OVLO` | `R105.2`, `R106.1` — **OK** |
| **3** | `PG/AUXOFF` | 補助 MUX 制御オープンドレイン（`470A` は `AUXOFF`, abs max `6.5V`） | `EFUSE_FLT_N` | `U101.4`, `D102.1(K)`, `PORT:P_EFUSE_FLT_N` — **OK** |
| **4** | `FLT#/PGTH` | 異常通知オープンドレイン（`470A` は `FLT#`, abs max `6.5V`） | `EFUSE_FLT_N` | `U101.3`, `D102.1(K)`, `PORT:P_EFUSE_FLT_N` — **OK** |
| **5** | `IN` | 電源入力 HotRod バー（`-15V〜+28V` abs max） | `USB_POW_VBUS_U101` | `NT105.2 (T, 0.30mm)` — **OK** |
| **6** | `OUT` | 電源出力 HotRod バー（`-0.3V〜+28V` abs max） | `VBUS_EFUSE_U101` | `NT106.2 (T, 0.30mm)` — **OK** |
| **7** | `DVDT` | スルーレート設定（内部制限、コンデンサ耐圧 `> VIN+5V` 推奨） | `EFUSE_DVDT` | `C106.1` (`2.2nF 50V X7R`) — **OK** |
| **8** | `GND` | デバイス基準グラウンド | `GND` | `GND` フラグ — **OK** |
| **9** | `ILM` | 電流制限設定抵抗（内部制限、`≥ 750Ω` UL 適合） | `EFUSE_ILM` | `R107.1` (`1.2kΩ ±1%`) — **OK** |
| **10** | `ITIMER` | 過電流ブランキングタイマ（開放で最速応答） | *(未接続 / 意図的 N.C.)* | 緑 `×` フラグ確認済 — **OK** |

---

### 4.2 Reducer Pad（`NT101` / `NT105` / `NT106`）向き・寸法・BOM・2.0A 熱抵抗検証（`P2-05`）

#### 4.2.1 カタログ仕様 ＆ 実測ピン向き突合（`catalog.json` × `placed_pins.json` × `netlist.json` × `schematic.png`）

| Ref | デバイス / フットプリント | カタログ寸法 (`W1/W2/L1/L2/Pitch`, 隙間) | `rot` | Pin 1 (`W` / Wide) 接続先 | Pin 2 (`T` / Thin) 接続先 | `Add into BOM` | 判定 |
| :-: | :--- | :--- | :-: | :--- | :--- | :-: | :-: |
| **`NT101`** | `ADX_RED_150_025`<br>`ADX_FP_RED_150_025` | `1.50 / 0.25 / 0.50 / 0.40 / 1.40 mm`<br>隙間 `0.95 mm` | `0°` | `USB_POW_VBUS` (`POWER_2A`)<br>座標 `(250, 655)` 左 | `USB_POW_VBUS_DIV` (`R103.1`, `R105.1`)<br>座標 `(290, 655)` 右 | `no` | **PASS** |
| **`NT105`** | `ADX_RED_150_030`<br>`ADX_FP_RED_150_030` | `1.50 / 0.30 / 0.50 / 0.40 / 1.40 mm`<br>隙間 `0.95 mm` | `0°` | `USB_POW_VBUS` (`POWER_2A`)<br>座標 `(505, 655)` 左 | `USB_POW_VBUS_U101` (`U101.5` IN)<br>座標 `(545, 655)` 右 | `no` | **PASS** |
| **`NT106`** | `ADX_RED_150_030`<br>`ADX_FP_RED_150_030` | `1.50 / 0.30 / 0.50 / 0.40 / 1.40 mm`<br>隙間 `0.95 mm` | `180°` | `VBUS_EFUSE` (`POWER_2A`)<br>座標 `(915, 500)` 右 | `VBUS_EFUSE_U101` (`U101.6` OUT)<br>座標 `(875, 500)` 左 | `no` | **PASS** |

- `NT106` は `rot=180°` により、左向きの狭い側（Pin 2 `T`）が `U101.6`（HotRod `0.30 mm` バー）、右向きの広い側（Pin 1 `W`）が `VBUS_EFUSE`（`POWER_2A` 幹線・`C103.1`・`PORT:P_VBUS_EFUSE`）へ正しく向いていることを `placed_pins.json`・`netlist.json`・`schematic.png` の 3 点で確認済。
- `bom.csv`（全 9 行・合計数量 10 点）に `NT*` プレフィックス部品は **0 件（BOM リーク完全ゼロ）**。

#### 4.2.2 `NT105` / `NT106` の 2.0 A 連続通電 熱・抵抗独立再計算（1oz 銅箔 `35 µm`）
- 1oz 銅箔シート抵抗（$\rho_{20}=1.68\times 10^{-8}\ \Omega\cdot\text{m}$, $\alpha=0.00393/\text{K}$）：
  - $R_{\square}(20^\circ\text{C}) = 0.480\ \text{m}\Omega/\square$
  - $R_{\square}(85^\circ\text{C}) = 0.603\ \text{m}\Omega/\square$（保守値 `0.62 mΩ/sq` でも検算）
- パス幾何抵抗（片側 1 経路あたり）：
  1. `0.30 mm` 最短スタブ（$L_{\text{stub}} \approx 0.40\text{ mm}$）：$N_{\square,\text{stub}} = 0.40 / 0.30 = 1.333\ \square$
  2. 台形橋接テーパ（パッド端間 $L_{\text{taper}} = 1.40 - 0.25 - 0.20 = 0.95\text{ mm}$, $W: 0.30 \to 1.50\text{ mm}$）：
     $$N_{\square,\text{taper}} = \frac{0.95}{1.50 - 0.30}\ln\left(\frac{1.50}{0.30}\right) = 1.274\ \square$$
  3. 合計（スタブ＋テーパ隙間）：$N_{\square,\text{total}} = 2.607\ \square$
     - 85℃ 抵抗：**`1.57 mΩ`**（`0.62 mΩ/sq` 基準で **`1.62 mΩ`**）
     - `2.0 A` 連続時：電圧降下 **`3.14〜3.23 mV`**、自己発熱 **`6.29〜6.47 mW`**
  4. さらに保守的に Pad 2 全長（`0.40 mm × 0.30 mm = 1.333 □`）まで加算した場合でも、合計 `3.941 □` $\implies$ `2.38 mΩ` @ 85℃、2.0 A 時 **`4.75 mV` / `9.50 mW`**。
- **熱的評価**：`U101` 内部パス FET 損失（`28.3 mΩ × 2.0² ≈ 113 mW`）の 1/12〜1/18 であり、両端が `2.40 mm` HotRod バーおよび `1.50 mm` 以上の `POWER_2A` 幹線銅箔へ直接熱結合されるため、局所温度上昇は **`ΔT < 0.3 ℃`** と完全に無視可能。ただしこれは **`0.30 mm` スタブが `~0.40 mm` 級の極短距離であることに依存** するため、Phase 4/5 制約として `WARN-02` へ明記する。

---

### 4.3 電気定数・最悪値・保護協調の独立再計算（`P2-02` / `P2-03` / `P2-04`）

TI `TPS25947` 一次データシートの基準電圧（$V_{UVLO(R)} / V_{OVLO(R)} = 1.20\text{ V}$ typ, $1.183〜1.223\text{ V}$ min/max, 入力リーク $I_{LKG} \le 0.1\ \mu\text{A}$）および抵抗公差（初期 `±1%`、さらに全温度 TCR `±100 ppm/℃ × 100℃` を含めた最悪 `±2%`）で独立再計算した：

| 回路ブロック | 実装定数（LCSC） | 公称値（typ） | 最悪値（初期 `±1%`） | 最悪値（`±2%` TCR 込） | 仕様・絶対最大定格との照合 | 判定 |
| :--- | :--- | :---: | :---: | :---: | :--- | :-: |
| **EN/UVLO 閾値** | `R103=47k` (`C25819`)<br>`R104=20k` (`C4184`) | **`4.020 V`** | `3.903〜4.160 V` | `3.849〜4.219 V` | `VBUS_min = 4.50 V` に対し `+0.28〜+0.34 V` 余裕で確実 ON | **PASS** |
| **EN/UVLO ピン耐圧** | 同上 | `1.493 V` @ 5V | `6.024 V` @ 19.9V | `6.108 V` @ 19.9V | 絶対最大定格 **`6.5 V`** 未満（`SMF12A` 19.9V サージ時も `+0.39 V` 以上余裕） | **PASS** |
| **OVLO 閾値** | `R105=47k` (`C25819`)<br>`R106=12k` (`C22790`) | **`5.900 V`** | `5.720〜6.115 V` | `5.630〜6.213 V` | `VBUS_max = 5.50 V` で非誤遮断（`+0.13〜+0.22 V` 余裕）、12V 誤挿しを `1.2 µs` typ で即遮断 | **PASS** |
| **OVLO ピン耐圧** | 同上 | `1.017 V` @ 5V | `4.112 V` @ 19.9V | `4.178 V` @ 19.9V | 絶対最大定格 **`6.5 V`** に対し `+2.32 V` 余裕 | **PASS** |
| **分圧電流・抵抗電力** | `R103..R106` (0603, 100mW, 75V) | `159.4 µA` @ 5V | `382.5 µA` @ 12V | `634.3 µA` @ 19.9V | 各枝電流 `75〜85 µA @ 5V`（リーク `0.1 µA` の `> 740 倍` ≫ TI `20 倍` 推奨）。電力 `≤ 5.35 mW ≪ 100 mW` | **PASS** |
| **電流制限 (`ILM`)** | `R107=1.2k` (`C22765`) | **`2.778 A`** | `3334 / 1200` | — | 定格 `2.0 A` に対し `+39%` 余裕、`R_ILM = 1.2kΩ ≥ 750Ω`（UL 要件適合） | **PASS** |
| **過電流タイマ (`ITIMER`)** | `U101.10` 意図的 N.C. | 最速遮断 | — | — | TI Table 6-1 適合、緑 `×` フラグ付与・DRC 0 件 | **PASS** |
| **ソフトスタート (`DVDT`)** | `C106=2.2nF 50V X7R` (`C1604`) | **`0.909 V/ms`**<br>(`t_R ≈ 5.50 ms`) | `SR = 2000 / C_pF` | — | 50V 定格 ≫ `VIN + 5V`（12V 時 17V、23V 時 28V でも十分余裕）。`20 µF` 負荷突入電流 `~18 mA` | **PASS** |
| **`AUXOFF\|\|FLT#` クランプ** | `D102 MMSZ5231BT1G`<br>(`C66198`, 5.1V ±5%, 500mW) | `5.1 V` nom | `4.85〜5.36 V`<br>(`Z_ZT ≤ 17Ω`) | `≤ 5.4 V` @ 19.9V | 絶対最大定格 **`6.5 V`** 未満（`+1.1 V` 以上余裕）。極性 `Pin 1(K)=EFUSE_FLT_N`, `Pin 2(A)=GND` 正常。19.9V 時電力 `≤ 15.7 mW ≪ 500 mW`（ディレーティング 30 倍超） | **PASS** |
| **入出力バイパス MLCC** | `C101=100nF 50V X7R 0603`<br>`C103=4.7µF 50V X7R 1206` | `50V X7R`<br>(`-55〜+125℃`) | 19.9V サージ時でも `2.5×` 耐圧余裕 | — | 5V バイアス時の 1206 50V X7R 容量低下軽微。いずれも `POWER_2A` 幹線側へ直結 | **PASS** |

---

### 4.4 DRC・ネットリスト・BOM・視覚品質監査（`P2-06`）

1. **SCH DRC（`drc.json`）**: `"strictPass": true`, `"verbose": []`（エラー 0・警告 0・浮遊ピン 0）。
2. **ネットリスト突合（`netlist_verify.json` ＆ `netlist.json` 独立照合）**:
   - `netlist_verify.json`: `"ok": true`, `expectedNetCount: 11`, `actualNetCount: 11`, `errors: []`。
   - 生 `netlist.json` から全 13 コンポーネント（実部品 10 ＋ `NT*` 3）の全ピンネットを独立抽出し、`sheet.json` `connections` の 11 ネットと **1 ピンの誤差もなく 100% 一致** することを確認済。
   - クロスページ NetPort 3 点（`USB_POW_VBUS` IN、`VBUS_EFUSE` OUT、`EFUSE_FLT_N` OUT）は `architecture_contract.md` §5 と 100% 一致。
3. **BOM 突合（`bom.csv`）**:
   - 全 9 行・実部品 10 点（`U101, C101, C103, C106, D102, R103, R104, R105, R106, R107`）が `sheet.json` および `netlist.json` の LCSC 品番・MPN・フットプリント・数量と 100% 一致。`NT101`/`NT105`/`NT106` 混入 **0 件**。
4. **配線幾何 ＆ `schematic.png` 目視監査**:
   - 全 52 配線セグメントを幾何解析：斜め線 **0**、同軸重複 **0**、未分割 T 字 **0**、異ネット端接触 **0**、クリーンな直交交差（ドットなし）**7 箇所**（すべて `schematic.png` 上で非接続交差であることを視覚確認）。
   - 全 T 字分岐（`USB_POW_VBUS` ×2、`USB_POW_VBUS_DIV` ×1、`EFUSE_EN` ×1、`EFUSE_OVLO` ×1、`EFUSE_FLT_N` ×2、`VBUS_EFUSE` ×1）に赤ジャンクションドットが漏れなく描画されている。
   - `U101.10 (ITIMER)` にネイティブ緑 `×` フラグ、`D102` ツェナー極性（上向きカソード＝`EFUSE_FLT_N`、下向きアノード＝`GND`）、`NT101`（右向き狭）・`NT105`（右向き狭）・`NT106`（左向き狭）の台形向きを目視確認済。
   - **`WARN-01`（軽微視覚所見）**: `VBUS_EFUSE_U101` ラベルが `x=835` の垂直 `EFUSE_DVDT` 配線を跨いでおり、`USB_POW_VBUS_DIV` ラベルが `(335, 655)` のジャンクションドットにわずかに接触している（判読性・電気的正確性への実害なし）。

---

### 4.5 下流工程（Phase 3 / 4 / 5）への申し送り地雷（`P2-07`）

1. **`NT105` / `NT106` の配置距離 ＆ 橋接銅同期（`WARN-02`）**:
   - `NT105`（`USB_POW_VBUS_U101`）および `NT106`（`VBUS_EFUSE_U101`）は、`U101.5/6` の `0.30 mm` パッド直近（スタブ長 **`≤ 0.40 mm`**）へ配置すること。`0.30 mm` 配線を引き回してはならない。
   - Phase 5 で `sync_reducer_pads.mjs` により `NT101`/`NT105`/`NT106` 全 3 点へ台形橋接銅を同期し、`verify_reducer_pads.py` 全 7 項目（未橋接 0・マスク/ペースト開口 0・BOM/CPL 除外）PASS を必須とする。
2. **`U101` HotRod VQFN-10（`RPW0010A`）底面バー制約**:
   - `U101` 底面の長い中央バーは **Pin 5 (`IN`) / Pin 6 (`OUT`) の VBUS 電力バー** であり、GND サーマルパッドではない。**`U101` 直下への GND ビア配置は絶対禁止**。放熱は Top 層の `1.50 mm+` `USB_POW_VBUS` / `VBUS_EFUSE` 銅箔ベタで行うこと。またフットプリントの NSMD ソルダーマスク開口が TI `RPW0010A` 推奨仕様に適合していることを Phase 4/5 で最終確認すること。
3. **`C101` / `C103` の高周波ループ配置**:
   - `C101`（`100nF`）は `NT105` Pin 1 直前、`C103`（`4.7µF`）は `NT106` Pin 1 直後へ最短配置し、HotRod 入出力のリンギングを抑制すること。
4. **クロスページ確認（`S11` 連携・Phase 3 確認事項）**:
   - `D102`（`MMSZ5231BT1G`, 5.1V）は 5.1V ツェナー特有の軟膝（`Z_ZK = 1.6 kΩ @ 0.25 mA`）を持つため、`5.0 V` 通常通電時に `S11` 側赤 LED がゴースト微点灯しないこと（`S11` の `10kΩ` 並列ブリード抵抗による電流バイパス成立）を Phase 3 横断監査および実機 Bring-Up で確認すること。

---

## 5. 独立監査サインオフ宣言（Explicit Sign-Off Statement）

本監査は、PBP v3.0 R3（ロール分離）および `pbp_audit_playbook.md`（v3.0 Gate 1）に従い、設計コンテキストから隔離された Read-Only 独立監査として、`S01_EFUSE_TPS259470`（Rev 1.2 / `sheet.json` SHA-256: `25f6a94bc85874b57625f683438d509333a1d29bf1ec3c0b974916d5a42631cf`）の一次出力ファイル・実レンダリング画像・一次メーカー仕様のみを直接突合・再計算して実施した。

- **判定結果**: **`PASS WITH NOTES`**（`FAIL: 0` / `WARN: 2` / `PASS: 7`）
- **ゲート判定**: **`CLEARED`**（Phase 2 `S01_EFUSE_TPS259470` 検収・凍結進行可。`WARN-02` は Phase 4/5 制約として確実に引き継ぐこと）
- **監査署名**: Independent Read-Only Auditor（PBP v3.0 R3 / 2026-12-01）
