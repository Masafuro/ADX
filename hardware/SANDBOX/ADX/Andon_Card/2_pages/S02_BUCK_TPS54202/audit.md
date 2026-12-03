<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 独立ハードウェア監査報告書（Gate 1 / Phase 2 単ページPDF監査）

- **対象ページ**: `S02_BUCK_TPS54202`（`VBUS 4.5–5.5V` → `3V3 2A` 同期整流降圧DCDCコンバータ）
- **対象プロジェクト**: `/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/ADX/Andon_Card`
- **監査基準**: `/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/pbp/pbp_audit_playbook.md`（v3.0, Section 1 & Section 2: `P2-01`〜`P2-07`）
- **監査実施日**: 2026-12-03
- **対象 `sheet.json` SHA-256**: `804cd114888d8cd2eeefa82d2e15c25aebe88eb40443a666ab390aa7f969b89a`
- **参照した一次エビデンス（すべてディスクから直接読込・目視検証済）**:
  - 仕様書: `concept.md`（G0凍結）、`1_architecture/architecture_contract.md`（v1.1 Synced）、`/home/ubuntu/AgentWorkspace/Dev/github/ADX/docs/spec/ADX_PINOUT.md`（`ADX-BUS-SPEC-v5.0`）
  - 回路成果物 (`2_pages/S02_BUCK_TPS54202/`): `sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`, `schematic.png`（画像目視検査済）
  - 原典メーカーデータシート (`parts_db/datasheets/`):
    1. `C191884_TPS54202DDCR.pdf`（TI SLVSD26A Rev Jan 2017, 28p）
    2. `C98364_WPN4020H100MT.pdf`（Sunlord WPN Series Rev 2025/5/8, 14p）
    3. `C45783_CL21A226MAQNNNE.pdf`（Samsung MLCC Catalog 84p, p.21 row 39）
    4. `C15850_CL21A106KAYNNNE.pdf`（Samsung MLCC Catalog 84p, p.21 row 26）
    5. `C14663_CC0603KRX7R9BB104.pdf`（Yageo X7R V.26 Nov 19, 2024, 29p）
    6. `C25803_0603WAF1003T5E.pdf`（Uni-Royal Thick Film Chip Resistors V.3, 9p）
    7. `C31850_0603WAF2202T5E.pdf`（Uni-Royal Thick Film Chip Resistors V.3, 9p）
    8. `C1676_0603CG560J500NT.pdf`（Fenghua General Type MLCC, 30p）

---

## 1. 総合判定（Overall Verdict）

| 項目 | 判定 / 値 |
|---|---|
| **Overall Verdict** | **`PASS WITH NOTES`** |
| **Gate 1 Status** | **`CLEARED`**（Playbook §1.2 規定: `FAIL=0`、人間による `WARN` 承認で凍結可） |
| **監査項目集計 (`P2-01`〜`P2-07`)** | **`FAIL: 0` / `WARN: 1` (`P2-06`) / `PASS: 6`**（`NOTE` 複数あり） |
| **ハードDRCエラー** | **0件**（`SHOWDANDLING` 警告 1件のみ：`VBUS` 単ピン電源フラグ `$1N1`） |
| **ネットリスト照合 (`netlist_verify.json`)** | **`ok: true`**（`7 / 7` ネット完全一致、`errors: []`） |

> **判定根拠**: 電気設計は原典 TI SLVSD26A および全受動部品データシートに対して完全に成立している（ピン配置100%一致、帰還分圧 `3.3051 V`・最悪値 `3.1696〜3.4444 V` が `3.3 V ±5%` 内、定格・熱設計・インダクタ電流・最小オン時間・位相補償・`NT0201` Wide/Thin極性およびBOM除外すべて合格、`FAIL = 0`）。一方で、**`schematic.png` における `BUCK_SW` ネットラベルと `U0201` Pin 1 (`1 GND`)・Pin 2 (`2 SW`) ピン文字の直接重なり、および `N_C0203` の `X7R` 文字列への配線横断を `P2-06: WARN`** として検出した。電気結線自体は `netlist.json` / `netlist_verify.json` で100%正当性が担保されているため **`PASS WITH NOTES`（`CLEARED`）** と判定するが、レビュー視認性改善のため図面ラベル位置の修正を強く推奨する。

---

## 2. P2-01 〜 P2-07 監査マトリクス

| ID | 監査カテゴリ | 判定 | 主な検証結果・エビデンス要約 |
|---|---|---|---|
| **P2-01** | ピン配置・パッケージ実体照合 | **PASS** | `U0201` (`TPS54202DDCR`, DDC 6-pin SOT-23-THIN) 全6ピンを TI SLVSD26A p.3 & p.27 外形図と照合し100%一致。全10受動部品＋`NT0201` ピン結線一致。 |
| **P2-02** | 絶対最大定格・数式再計算・ディレーティング | **PASS** | $V_{OUT,nom} = 3.3051\,\text{V}$、最悪値 **`3.1696〜3.4444 V`**（`3.3V ±5%` 内）。抵抗電力 `81.1 µW` / `17.1 µW` (`< 0.1%`)。`N_L0201` 保証値 `Isat min = 2.80 A`, `Irms min = 2.00 A` に対しカード実負荷 `0.30 A` で6倍以上の余裕。`Ta=70°C` 時 `TJ ≈ 77.1°C`（上限 `125°C` に対し `47.9°C` 余裕）。（`NOTE`: `sheet.json` の `3.5A` はTyp値記載、短絡時HS電流制限域での軟飽和） |
| **P2-03** | マルチモード・過渡・逆流・起動状態 | **PASS** | Eco-mode・プリバイアス起動・`5 ms` ソフトスタート・OVP (108%)・OCPヒカップ保護完備。`EN` 浮遊は TI §5 & **§7.3.5** 準拠（`Ip = 0.7 µA` 内部プルアップ）。（`NOTE`: `sheet.json` の `Sec 7.3.4` 誤記、`VIN` UVLO立上り上限 `4.4 V` vs `VBUS min 4.5 V` の `0.1 V` マージン） |
| **P2-04** | 受動部品（MLCC DCバイアス・3D高）・意図的N.C. | **PASS** | 入力 `10µF+100nF`、ブート `100nF 50V X7R`、出力 `22µF×2+100nF`、`Cff = 56pF 50V C0G` すべて TI Table 2 / Eq. 11–16 に適合。`U0201.5 (EN)` 意図的N.C. に緑 `×` 確認済。`drc.json` 1件は `VBUS` の `SHOWDANDLING` のみ。（`NOTE`: 出力22µF X5R DCバイアス＋`±20%` 減衰、3Dモデル高さ差分） |
| **P2-05** | リデューサパッド (`NT0201`) 監査 | **PASS** | `NT0201` (`ADX_RED_150_040`): **Pin 1 (`W` = 1.50mm) → `VBUS`**、**Pin 2 (`T` = 0.40mm) → `VBUS_BUCK_IN`** と向き完全一致。`add_into_bom: false` / `Add into BOM: no`、`bom.csv` 混入 **0件**。 |
| **P2-06** | BOM / ネットリスト一致・回路図視認性 | **WARN** | BOM（8行 / 総Qty 11）と `sheet.json`・`netlist.json` は100%完全一致。**視覚欠陥あり**: `schematic.png` で青字 `BUCK_SW` が `U0201` の `1 GND` / `2 SW` ピン名に重なり視認性を阻害、さらに `N_C0203` の `X7R` 文字上を配線が横断、タイトル枠末尾 `3` が折り返し。 |
| **P2-07** | 下流地雷申し送り（PCB / PCBA / FW） | **PASS** | TI §10.1–10.2 レイアウト鉄則（Kelvin帰還/GND一点接続、`SW` 最小ループ、L2ベタGND）、TI §9 長尺ケーブル時バルク容量評価、MLCCリフロー専用・3D高さ差分、MSL1、`NT0201` Phase 5B確認項目を文書化。 |

---

## 3. 詳細一次エビデンス ＆ 独立再計算記録

### 3.1 P2-01: ピン配置・パッケージ実体照合

#### `U0201` — `TPS54202DDCR`（LCSC: `C191884` / TI Package: `DDC` 6-pin SOT-23-THIN）
原典PDF (`C191884_TPS54202DDCR.pdf`, p.3 Top View / Pin Functions 表 および p.27 DDC 機械図) と `netlist.json` を全6ピン照合した。

| Pin | TI SLVSD26A 規定 | `netlist.json` 接続ネット | 接続先ピン | 照合 |
|---:|---|---|---|---|
| 1 | `GND` | `GND` | 電源GND | 一致 |
| 2 | `SW` | `BUCK_SW` | `N_L0201.1`, `N_C0203.1` | 一致 |
| 3 | `VIN` | `VBUS_BUCK_IN` | `NT0201.2`, `N_C0201.1`, `N_C0202.1` | 一致 |
| 4 | `FB` | `BUCK_FB` | `R0201.2`, `N_C0207.2`, `R0202.1` | 一致 |
| 5 | `EN` | `""` (N.C.) | 意図的浮遊（緑`×`フラグ確認済） | 一致 |
| 6 | `BOOT` | `BUCK_BOOT` | `N_C0203.2` | 一致 |

- 残り全11部品（`NT0201`, `N_L0201`, `N_C0201`〜`N_C0207`, `R0201`, `R0202`）のネット結線も `netlist.json` 上で誤結線・極性反転ゼロを確認済。

---

### 3.2 P2-02: 絶対最大定格・全数式独立再計算・ディレーティング

#### (1) 出力電圧帰還分圧再計算（TI SLVSD26A §6.5 & Eq. 3 / Eq. 7）
- 基準電圧 `Vref = 0.596 V` (typ), **`0.581 V (min) 〜 0.611 V (max)`**（`±2.5%`, `TJ = -40 〜 +125°C`）
- 上側抵抗 `R0201 = 100 kΩ ±1%`（`0603WAF1003T5E`, `C25803`, `±100 ppm/°C`）
- 下側抵抗 `R0202 = 22.0 kΩ ±1%`（`0603WAF2202T5E`, `C31850`, `±100 ppm/°C`）※TI Table 2例示 `22.1 kΩ` (E96) を JLCPCB Basic E24 `22.0 kΩ` で置換し中心精度が向上
- 計算結果:
  $$V_{OUT,nom} = 0.596 \times \left(1 + \frac{100\,\text{k}\Omega}{22\,\text{k}\Omega}\right) = \mathbf{3.3051\,\text{V}} \quad (\text{vs } 3.300\,\text{V}: +0.15\%)$$
  $$V_{OUT,\min} = 0.581 \times \left(1 + \frac{100 \times 0.99}{22 \times 1.01}\right) = \mathbf{3.1696\,\text{V}} \quad (-3.95\%)$$
  $$V_{OUT,\max} = 0.611 \times \left(1 + \frac{100 \times 1.01}{22 \times 0.99}\right) = \mathbf{3.4444\,\text{V}} \quad (+4.38\%)$$
- **評価**: 最悪値（`3.1696〜3.4444 V`）は **`3.3 V ±5%`（`3.135〜3.465 V`）および下流 W5500 / 74HC595 の `3.3 V ±10%`（`2.97〜3.63 V`）を完全に満足**。
- **分圧抵抗電力・電圧定格** (`0603WAF*` PDF: 定格電力 `100 mW @ 70°C`, 最大使用電圧 `75 V`, `-55 〜 +155°C`):
  - `R0201`: $V = 3.3051 - 0.596 = 2.709\,\text{V}$, $P = 2.709^2 / 100\,\text{k}\Omega = \mathbf{73.4\,\mu\text{W}}$（最大 `Vout=3.444V` 時 **`81.1 µW` = 定格の 0.081%**）
  - `R0202`: $V = 0.596\,\text{V}$, $P = 0.596^2 / 22\,\text{k}\Omega = \mathbf{16.1\,\mu\text{W}}$（最大 `Vref=0.611V` 時 **`17.1 µW` = 定格の 0.017%**）

#### (2) IC 電圧定格・UVLO・最小オン時間チェック (`U0201` `TPS54202DDCR`)
- `VIN`: 動作推奨 `4.5〜28 V` / 絶対最大 `-0.3〜30 V`。`VBUS = 4.5〜5.5 V` および `S01` `SMF12A` クランプ `19.9 V` に対し余裕十分。
- `SW`: 絶対最大 `-0.3〜30 V`（20 ns 過渡 `-5 V`）。
- `BOOT-SW`: 絶対最大 `7 V`（内部ブートレギュレータ約 `5〜6 V` 動作、`N_C0203` 耐圧 `50 V` X7R）。
- `FB`: 絶対最大 `7 V`（動作 `0.596 V`）。
- **最小オン時間チェック**（最悪高入力 `VIN = 5.5 V`、最大周波数 `fsw max = 590 kHz`、規格 `t_MIN_ON = 110 ns` typ）:
  $$t_{on,\min} = \frac{V_{OUT}}{V_{IN,\max} \cdot f_{sw,\max}} = \frac{3.3051}{5.5 \times 590\,\text{kHz}} = \mathbf{1018.5\,\text{ns}} \gg 110\,\text{ns} \quad (\text{9.3倍の余裕})$$

#### (3) インダクタ再計算 (`N_L0201` `WPN4020H100MT`, `C98364`, PDF p.8 & p.14)
- **原典PDF仕様**: `L = 10 µH ±20%`, `DCR = 0.180 Ω typ / 0.216 Ω max`, `SRF ≥ 11 MHz`, `Vmax = 40 V DC`, 動作温度 `-40 〜 +125°C`（自己発熱込）。
- **[NOTE-1（原典仕様表記の差異）]**: Sunlord原典PDF p.8 の仕様表では **`Isat = 2.80 A (保証値/表内Max.) / 3.50 A (Typ.)`**、**`Irms = 2.00 A (保証値) / 2.35 A (Typ.)`**（`ΔT = 40°C`）となっている。`sheet.json` の注記には Typ 値の `3.5 A` のみが記載されているため、設計根拠は保証値 **`Isat = 2.80 A` / `Irms = 2.00 A`** で評価すべきである。
- **リップル・実効・ピーク電流再計算**（`VIN = 5.5 V`, `VOUT = 3.3051 V`, `fsw = 500 kHz` [390–590 kHz]）:
  $$\Delta I_{L,nom} = \frac{3.3051 \times (5.5 - 3.3051)}{5.5 \times 10\,\mu\text{H} \times 500\,\text{kHz}} = \mathbf{263.8\,\text{mA}}$$
  - 最悪条件（`L = -20% = 8 µH`, `fsw min = 390 kHz`）: $\Delta I_{L,\max} = \mathbf{422.7\,\text{mA}}$。
  - **実カード最大3.3V負荷時 (`Iout = 0.30 A`)**:
    - `IL_rms (TI Eq. 9) = 0.315 A`（保証 `2.00 A` に対し **6.3倍余裕**）
    - `IL_pk (TI Eq. 10, ワースト) = 0.30 + 0.4227/2 = 0.511 A`（ノミナル `0.432 A`、保証 `2.80 A` に対し **5.5倍以上余裕**）
    - インダクタ銅損（`DCR max = 0.216 Ω`）: $P_L = 0.315^2 \times 0.216 = \mathbf{21.4\,\text{mW}}$。
  - **IC定格フル負荷時 (`Iout = 2.00 A`)**:
    - `IL_rms = 2.002 A`（`Irms` 保証 `2.00 A` / Typ `2.35 A` の境界）、`IL_pk (nom) = 2.132 A < 2.80 A`（保証 `Isat` 内）。
  - **[NOTE-2（出力ハード短絡時）]**: 出力短絡故障時には `TPS54202` のハイサイド電流制限（`I_LIM_HS = 2.5〜3.9 A`）まで電流が上昇し、`WPN4020H100MT` の `Isat min = 2.80 A` を一時的に超えて軟飽和領域に入る可能性がある。ただし `TPS54202` のローサイドバレー電流制限（`2〜4 A`）および 512サイクル・ヒカップ保護によりIC熱暴走は防止される。

#### (4) 熱計算・動作温度範囲
- `U0201` 熱抵抗（TI SLVSD26A §6.4）: `RθJA = 89.2 °C/W`、`RθJB = 14.7 °C/W`、`TJ max = 125°C`、サーマルシャットダウン `155°C`。
- 実カード最大負荷 (`Iout = 0.30 A`, `Pout ≈ 1.0 W`, 効率 `η ≈ 90%`, 全損失 `~0.11 W` のうちインダクタ除き `P_IC ≈ 0.08 W`):
  $$\Delta T_{IC} \approx 0.08\,\text{W} \times 89.2\,^\circ\text{C/W} = \mathbf{7.1\,^\circ\text{C}}, \qquad T_J(T_a = 70^\circ\text{C}) \approx \mathbf{77.1\,^\circ\text{C}} \ll 125\,^\circ\text{C} \quad (\text{47.9°C余裕})$$
- **全11部品の動作温度範囲**: `U0201` (`-40〜+125°C`), `N_L0201` (`-40〜+125°C`), `C15850`/`C45783` X5R (`-55〜+85°C`), `C14663` X7R & `C1676` C0G (`-55〜+125°C`), `R0201`/`R0202` (`-55〜+155°C`) — 全品システム要求 `0〜+70°C` を超過達成。

---

### 3.3 P2-03: マルチモード・過渡・逆流・起動状態

1. **ENピン浮遊設計**: TI SLVSD26A §5 (p.3: *"Float the EN pin to enable"*) および **§7.3.5 (p.9)** の内部プルアップ電流源 (`Ip = 0.7 µA`) により、外付け部品なしで自動イネーブルとなる。
   - **[NOTE-3（ドキュメント誤記）]**: `sheet.json` 注記には `Sec 7.3.4` と記載されているが、原典 TI SLVSD26A において `7.3.4` は *Slope Compensation* であり、**EN/UVLO の正確な節番号は `Sec 7.3.5`** である。
2. **VIN UVLO と `VBUS = 4.5 V` 下限マージン**:
   - TI §6.5 より `VIN` UVLO 立上りしきい値は `3.9 V (min) / 4.2 V (typ) / 4.4 V (max)`、立下りは `3.4〜3.9 V`（ヒステリシス `480 mV`）。
   - **[NOTE-4]**: `VBUS` 仕様下限 `4.5 V` に対し UVLO立上り上限 `4.4 V` の余裕は **`0.1 V`** である。起動突入や長尺20PリボンケーブルのIRドロップで一時的に `4.4 V` 未満へ低下した場合、立上がりが遅延する可能性がある（ただし一旦起動すれば立下りUVLOは `3.9 V max` のため `0.6 V` 以上の瞬断耐性がある）。定常最大デューティ比は `3.305 / 4.5 = 73.4%` で正常レギュレーション可能。
3. **Eco-mode™ 軽負荷遷移**: TI §7.3.2 よりインダクタピーク電流 `< 300 mA` でパルススキップ動作（Eco-mode）へ移行する。W5500稼働時（`~130–180 mA`）＋リップル（`~264 mA` pp）はピーク `260–310 mA` 付近となり CCM/DCM 境界近傍に位置するが、Fig. 21–23 より出力リップルは `< 20 mVpp` に抑えられ、かつ W5500 AVDD は `S03` の `FB0301` で追加フィルタされるため問題ない。
4. **プリバイアス起動・OVP/OCP**: 内部プリバイアス保護（§7.3.6）により既充電 `3V3` ラインをLS FETが引き抜く逆流事故を防止。`5 ms` 内部ソフトスタート、出力OVP (`108% = 3.57 V` マスク / `104% = 3.44 V` 復帰)、ヒカップOCP完備。

---

### 3.4 P2-04: 受動部品（DCバイアス・安定性・3D高さ）・意図的N.C.・DRC

1. **入力コンデンサ (`N_C0201` `10µF 25V X5R 0805` + `N_C0202` `100nF 50V X7R 0603`)**:
   - TI §8.2.3.1 推奨（`> 10 µF` セラミック＋任意 `0.1 µF`）に合致。`5.5 V` バイアス時実効 `~6.5〜7.5 µF` にて入力リップル $\Delta V_{IN} \approx 24.4\,\text{mV}$ @ `0.3 A`（`163 mV` @ `2 A`、TI基準 `400 mV` 以下を余裕クリア）。`S01` `C0101` と合算で `20 µF`（実効 `~14 µF`）。
2. **ブートストラップコンデンサ (`N_C0203` `CC0603KRX7R9BB104`, `100 nF ±10% 50V X7R 0603`)**:
   - TI §7.3.10 & §8.2.3.2（`0.1 µF X7R/X5R`）に完全合致。`50 V` 耐圧品のため `5〜6 V` 印加時のDCバイアス減衰は無視小。
3. **出力コンデンサ (`N_C0204`, `N_C0205` `CL21A226MAQNNNE` `22µF ±20% 25V X5R 0805 × 2` + `N_C0206` `100nF 50V X7R`)**:
   - 公称 `44 µF` は TI Table 2（`3.3 V → 44 µF`）と完全一致。
   - **[NOTE-5（DCバイアス＆交差周波数評価）]**: 0805 `22 µF ±20% 25 V X5R` は `3.3 V` DCバイアスで約 `25〜35%` 容量低下し、実効 `Cout_eff ≈ 28〜33 µF` となる（公差 `-20%`・温度 `-15%` 重畳ワースト時は `~20〜25 µF`）。
     - TI Eq. (11) 負荷ステップ (`0.5 A` 急変): `Co_min = 12.1 µF` → 十分クリア。
     - TI Eq. (12) 出力リップル (`30 mVpp`): `Co_min = 2.2 µF` → 十分クリア。
     - TI Eq. (14) クロスオーバ周波数 $f_o = 3.95 / (V_{out} \cdot C_{out}) < 40\,\text{kHz}$: `Cout_eff = 30 µF` 単独で $f_o = \mathbf{39.8\,\text{kHz}}$（上限近傍だが、下流 `S03`/`S06`/`S17` 等の `3V3` デカップリングが `+15〜20 µF` 以上並列接続されるためシステム実効 `Cout_eff > 45 µF`、$f_o < 27\,\text{kHz}$ となり位相余裕は十分確保される）。
4. **フィードフォワードコンデンサ (`N_C0207` `0603CG560J500NT`, `56 pF ±5% 50V C0G 0603`)**:
   - TI Table 2 規定値 `56 pF` および Eq. (16) 計算値 `58.6 pF` に合致。温度係数 `0±30 ppm/°C`・DCバイアス変動ゼロの Class I `C0G` 採用で最適。
5. **[NOTE-6（3Dモデル高さ vs 原典最大高さ差分）]**:
   - `N_C0201` (`CL21A106KAYNNNE`): 原典 max **`1.45 mm`** vs 3D `1.3 mm`
   - `N_C0204` / `N_C0205` (`CL21A226MAQNNNE`): 原典 max **`1.40 mm`** vs 3D `1.3 mm`
   - `N_L0201` (`WPN4020H100MT`): 原典 max **`2.00 mm`** vs 3D `1.9 mm`
   - `U0201` (`TPS54202DDCR`): 原典 max **`1.10 mm`** vs 3D `1.5 mm`（安全側）
6. **意図的N.C. ＆ `drc.json` 全件精査**:
   - `U0201.5 (EN)` に緑 `×` フラグ確認済。
   - `drc.json` は **`strictPass: false`・警告1件・ハードエラー0件**。唯一の警告は `$1N1` (`VBUS` 電源フラグの単ページ未結合による `SHOWDANDLING`) のみであり、意図しない浮遊ピン・ショートは **0件**。

---

### 3.5 P2-05: リデューサパッド (`NT0201`) 監査

- **対象部品**: `NT0201`（Symbol: `ADX_RED_150_040`, Footprint: `ADX_FP_RED_150_040`, `ADX_Wide_mm = 1.50`, `ADX_Thin_mm = 0.40`）
- **極性・向き照合 (`netlist.json`)**:
  - **Pin 1 (`W` / Wide = 1.50 mm)** → **`VBUS`**（幹線 `POWER_2A` `1.20 / 1.50 mm`）→ **正常**
  - **Pin 2 (`T` / Thin = 0.40 mm)** → **`VBUS_BUCK_IN`**（枝線 `POWER_3V3` `0.40 / 0.50 mm`、ICパッド `0.531 mm`）→ **正常**
- **BOM除外チェック**:
  - `sheet.json`: `"add_into_bom": false`
  - `netlist.json`: `"Add into BOM": "no"`, `"Convert to PCB": "yes"`
  - `bom.csv`: **`NT0201` の記載 0件（BOMリークなし）** → **PASS**

---

### 3.6 P2-06: BOM / ネットリスト一致・回路図視認性（`WARN` 検出）

- **3点照合 (`bom.csv` vs `sheet.json` vs `netlist.json`)**:
  - `bom.csv` 全8行・合計 **Qty = 11** が `sheet.json`（`add_into_bom: true` = 11部品）および `netlist.json`（`Add into BOM: yes` = 11部品）と Designator / MPN / LCSC ID / Footprint の全てにおいて **100%完全一致**。
  - 一覧: `U0201` (`C191884`), `N_L0201` (`C98364`), `N_C0201` (`C15850`), `N_C0202`/`N_C0203`/`N_C0206` (`C14663` ×3), `N_C0204`/`N_C0205` (`C45783` ×2), `N_C0207` (`C1676`), `R0201` (`C25803`), `R0202` (`C31850`)。
- **`schematic.png` 目視検査結果（`WARN` 該当項目）**:
  1. **【WARN-1（重なり欠陥）】`U0201` 左側ピン文字への `BUCK_SW` ラベル直接重畳**: 青色のネットラベル `BUCK_SW` が `U0201` シンボル枠内の **Pin 1 (`1 GND`) および Pin 2 (`2 SW`) のテキストに完全に重なって描画**されており、ピン名称が著しく読みづらくなっている。
  2. **【WARN-2（配線横断）】`N_C0203` 付近のラベル/配線干渉**: `N_C0203.2` (`BUCK_BOOT`) から出る緑色の水平配線が `N_C0203` の青字 `X7R` テキストを貫通しており、さらに `BUCK_BOOT` ラベルが垂直配線を横断している。
  3. **【軽微注記】タイトルブロック折り返し**: 右下表題 `Sandbox_ADX_Andon_Card_S02_BUCK_TPS54202_69763` の末尾1文字 `3` が次行へ折り返されている。
  - **判定区分**: 電気的接続は `netlist.json` / `netlist_verify.json` で100%検証済みかつ読解可能（重大な視認不能＝FAILには至らず）のため **`P2-06: WARN`** とする。ただしドキュメント品質向上のため、Phase 2凍結前または次回改版で `BUCK_SW`・`BUCK_BOOT` ラベル位置をオフセット修正することを推奨する。

---

## 4. 下流地雷申し送りリスト（P2-07: PCB / PCBA / FW）

1. **【CRITICAL / PCB 2層レイアウト鉄則】TI SLVSD26A §10.1–10.2 準拠**
   - **高周波入力ループ最小化**: `N_C0201` / `N_C0202` の `VIN` 側と `GND` 側を `U0201.3 (VIN)`・`U0201.1 (GND)` に極最短・太パターンで接続すること。**`U0201` 真下にスイッチング電流を通さないこと**。
   - **`BUCK_SW` ノード最小化＆L2ベタGND**: `U0201.2 (SW)` – `N_L0201.1` – `N_C0203.1` の `BUCK_SW` 島は電流容量を満たす範囲で物理面積を最小化しEMI放射を抑制すること。`U0201` および `N_L0201` 直下の L2 は**分断のない連続ベタGNDプレーン**を厳守すること。
   - **Kelvin 帰還配線＆一点GND接続**: `R0201` 上端の `3V3` 帰還センス線は出力コンデンサ `N_C0204`/`N_C0205` 端子から専用に引き出し、`R0202` 下端GNDはパワー電流ループと分離して **`U0201.1 (GND)` へ直接一点接続（Kelvin GND）** すること。高インピーダンスの `BUCK_FB` ノード（`U0201.4`, `R0201.2`, `R0202.1`, `N_C0207.2`）は極小面積に保ち、`BUCK_SW`・`N_L0201` から最大限離隔すること。
   - **放熱/GNDビア**: `U0201.1` および入出力コンデンサGNDパッド近傍に十分な数のGNDビアを配置（ADX規定: ドリル径 **`≥ 0.30 mm`**）。
2. **【PCB / 実機評価地雷】TI §9 長尺給電ケーブル時の入力バルク評価**
   - 20P IDCリボンケーブル経由で `VBUS` が給電されるため、ホットプラグ時のケーブル寄生インダクタンスとセラミック容量（`C0101 + N_C0201 = 20 µF`）によるリンギング過電圧が発生し得る。TI §9 は数インチ以上の配線時に減衰用バルク（電解 `47 µF` 相当）検討を推奨しており、`SMF12A` 保護と併せて **G5実機立上げ時に `VBUS` ホットプラグ過渡波形（オーバーシュート）をオシロスコープで必ず実測確認すること**。
3. **【PCBA 実装・パッケージ制約】**
   - `U0201` (`TPS54202DDCR`): `SOT-23-THIN` (`DDC`), **MSL Level 1（`260°C` ピーク、無期限フロアライフ）**, Pin 1象限 `Q3`, 捺印 **`4202`**。
   - `N_L0201` (`WPN4020H100MT`): 閉磁路、実最大高さ **`2.00 mm`**（3Dモデル `1.9 mm`）、Sunlord推奨ランド `a = 1.9 mm, b = 1.1 mm, c = 3.7 mm`（PDF p.14）。
   - `N_C0201` (`CL21A106KAYNNNE`) / `N_C0204`, `N_C0205` (`CL21A226MAQNNNE`): Samsung PDF p.56 規定により **Reflowはんだ専用（ウェーブ禁止）**。実最大高さ **`1.45 mm` / `1.40 mm`**（3D `1.3 mm` より大）。
   - `NT0201` (`ADX_FP_RED_150_040`): Phase 5B（Gerber/CPL監査）にて **Top層銅箔ブリッジ存在・レジスト/ペースト開口ゼロ・BOM/CPL混入ゼロ** を必ず確認すること。
4. **【ドキュメント保守】**
   - 次回 `sheet.json` 更新時に、`EN` 内部プルアップ参照先を `Sec 7.3.4` → **`Sec 7.3.5`**、インダクタ `Isat` 注記を `2.80 A min / 3.50 A typ` へ修正し、`schematic.png` の `BUCK_SW` / `BUCK_BOOT` ラベル重なりを解消すること。

---

## 5. 独立監査サインオフ宣言（Independent Audit Sign-Off Statement）

> 本監査は、設計実施者から完全に独立したクリーンコンテキストの Read-Only 監査AIにより、原典メーカーデータシート8種（PDF）・仕様書（`ADX-BUS-SPEC-v5.0`, `concept.md`, `architecture_contract.md`）・機械出力成果物（`sheet.json`, `netlist.json`, `netlist_verify.json`, `drc.json`, `bom.csv`）および回路図画像（`schematic.png`）を直接検証し、全数式・定格・ディレーティングをゼロから再計算して実施したものである。監査過程においてワークスペース内のファイル作成・変更・削除は一切行っていない。
>
> 以上に基づき、`S02_BUCK_TPS54202`（`sheet.json` SHA-256: `804cd114888d8cd2eeefa82d2e15c25aebe88eb40443a666ab390aa7f969b89a`）は **Overall Verdict: `PASS WITH NOTES`（`FAIL: 0 / WARN: 1 / PASS: 6`）**、**Gate 1 Status: `CLEARED`** と認定し、`P2-06` 視認性 `WARN` および下流申し送り事項（`P2-07`）を後工程（PCB/PCBA/実機評価）へ正式に引き継ぐ。
>
> — Independent Adversarial Hardware Audit AI (Gate 1 / Playbook v3.0), 2026-12-03
