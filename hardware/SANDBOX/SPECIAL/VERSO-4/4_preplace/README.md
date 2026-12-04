<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 4（`4_preplace/`）`92×100 mm` 4 層機構・`5.0 mm` 絶縁バリアロック ＆ 288 点協働 Pre-Place（案 A・配線ゼロゲート）

- **状態**: **`Ready for Collaborative Review / Approval`**（案 A `92.0 × 100.0 mm` 再構築完了・人間 GUI `Lock` 協働調整または直接凍結承認待ち）
- **適用規約（SSOT）**: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5）＋ [plan/development_plan.md](../plan/development_plan.md)
- **対象 EasyEDA Pro プロジェクト**: `Sandbox_VERSO4_INTEGRATED_87021`（`projectUuid`: `e5c8c265fbdb4aab8196ca2b6d683cf2f2b5d1f0dda0a0642feb01595f47b175`, `pcbUuid`: `c6fee9687e67772e`）
- **外形改訂記録（案 A 承認）**:
  - 初期 `82 × 83 mm` 試作配置の密度監査にて `ISO_MEAS` 占有率 `61.3%`（`+0.8 mm` 余白込 `87.3%`）の過密を人間ディレクターご指摘によりアンドン検知。
  - **JLCPCB 4 層標準最安枠（`<= 100 × 100 mm`）内・片面 Top PCBA 維持** の **`92.0 × 100.0 mm`（案 A）** へ拡張し、`ISO_MEAS` 有効面積を `4,750 → 7,065 mm²`（**`+48.7%`**）、占有率を **生ボディ `41.2%`／コートヤード込 `58.7%`** の最適レンジへ改善した（回路図・ネット・BOM 変更ゼロ）。

---

## 1. 案 A（`92.0 × 100.0 mm`）ライブ検証サマリー（`2026-12-04`）

| 検証項目 | 実測結果 | 判定 |
| :--- | :--- | :-: |
| **4 層スタックアップ** | `Copper layers = 4`（`Top / Inner1 / Inner2 / Bottom`、`JLC04161H-7628` 1.6mm 1oz 向け有効化済） | **PASS** |
| **基板外形・四隅 M2.5 穴** | **`92.0 × 100.0 mm`** C0 外形（`outlineOk = true`）／四隅 M2.5 NPTH `Φ2.70 mm` `(4,4), (88,4), (4,96), (88,96)`（`4/4` OK） | **PASS** |
| **禁止帯（Prohibited Areas）** | **`5 / 5` 適用 ＆ 全ロック済（`locked = 5`）**：<br>① `VERSO4_ISO_BARRIER_5MM`（`Y = 15.5..20.5 mm` 全幅 `X = 0..92 mm`, Multi-Layer 銅箔/ビア/ベタ禁止 `[5,6,7,8]`）<br>② 四隅 M2.5 スタンドオフ禁止帯 `R = 3.2 mm` × 4（Multi-Layer 全禁止 `[2,5,6,7,8]`） | **PASS** |
| **絶縁バリア跨ぎ部品 ＆ ドメイン純粋性** | 跨ぎは **`PS0501` (`rot=90°`) ＆ `U0401` (`rot=0°`) の 2 部品のみ**。全 991 パッドのバリア内侵入 **`0` 件**・ドメイン側違反 **`0` 件**（`HOST_OTG` 全パッド `Y < 15.5 mm`、`ISO_MEAS` 全パッド `Y > 20.5 mm`） | **PASS** |
| **288 点配置 ＆ 3D 離隔** | **`288 / 288`**（実部品 `278` + `NT*`/`K_NT*` `10`）、3D 実外形込み最小離隔 **`0.684 mm`**（旧 `0.450 mm` 比 **`+52%` 拡大**、`0.60/0.30mm` ビア展開余白を全領域で確保、衝突 `0`） | **PASS** |
| **LA 抵抗列・右辺整理** | `R3901..R3908`＋`R4301`（計 9 点）を `U4101..U4301` と `CN3901` の間に **専用直列カラム整列**（旧 `82×83` での溢れ 5 点を完全解消） | **PASS** |
| **配線ゼロ ＆ Gate 3 規則保全** | `copperTrackCount = 0`, `viaCount = 0`／`NetClasses = 16/16`, `DiffPairs = 6/6`, R9 SHA-256 44/44 `[FRESH]` | **PASS** |
| **未配線ライブ PCB DRC** | **非 Connection DRC エラー `0` 件**（未配線エアワイヤ `969` 本） | **PASS** |
| **重要 `TOPO` ＆ MST 指標** | `TOPO-05`: `L1101 ↔ U1101.63 = 2.59 mm`, `Y1201 ↔ U1101.30 = 3.25 mm`<br>`TOPO-09`: `R0302 ↔ U0301.5 = 1.91 mm`, `R4402 ↔ U4401.5 = 1.91 mm`<br>主要 MST: `SHUNT_4A = 18.0 mm`, `XTAL_12M = 20.2 mm`, `USB_DIFF_90R = 100.1 mm`, `KELVIN_SENSE = 107.0 mm`, **`AFE_AWG_ANALOG = 358.7 mm`（旧 `518.8 mm` から `-31%` 大幅短縮！）** | **PASS** |

---

## 2. 成果物一覧

| ファイル | 役割 |
| :--- | :--- |
| [preplace_plan.json](preplace_plan.json) | 全 288 フットプリント宣言的配置正本（`92.0 × 100.0 mm` 座標・回転・ゾーン・Hard/Soft 区分・R9 SHA-256・TOPO/`N_` 監査） |
| [footprint_metrics.json](footprint_metrics.json) | EasyEDA 実 PCB から抽出した全 288 フットプリント・991 パッド幾何データ |
| [preplace_report.json](preplace_report.json) | 4 層有効化・`92×100` 外形・M2.5 穴・禁止帯・全 288 点実リードバック・配線ゼロ・G3 規則保全・**Live 非 Conn DRC `0`** 証跡 |
| [preplace_full.png](preplace_full.png) | EasyEDA Pro ネイティブ 2D PCB 全体画像（シルク外形・5.0mm 紫クロスハッチ絶縁帯・コネクタ向き・配線ストリート確認用） |
| [preplace_ratsnest_sig.png](preplace_ratsnest_sig.png) | 非 GND 214 ネット NetClass 色分け MST ラッツネスト全体図（`NT*`/`K_NT*` 10 点ティール強調・5mm 絶縁帯赤帯表示） |
| [preplace_zoom_blocks.png](preplace_zoom_blocks.png) | クリティカル 4 ブロック拡大図（①上辺バナナ＋HV AFE ②4A シャント＋ケルビン＋ADS131＋AWG ③HOST＋5mm 絶縁＋電源 ④RP2354B＋Dual ADC＋LA＋R3901..08＋20P RA） |

---

## 3. 主要機構アンカー配置（`92.0 × 100.0 mm`）

- **下辺開口③（USB-C OTG）**: `J0101` @ `(46.0, 4.5) mm`, `rot = 0°`（下辺中央ツラ、金属シェルは `HOST_OTG` 領域に完結）
- **上辺開口①（4mm 安全バナナ用太線パッド・`19.05 mm` ピッチ、`X = 46.0` 中央基準）**:
  - `J2101 [CH1]` @ `(17.4, 96.5) mm`
  - `J2102 [COM]` @ `(36.5, 96.5) mm`
  - `J2401 [CH2/GEN]` @ `(55.5, 96.5) mm`
  - `J3301 [mA/A]` @ `(74.6, 96.5) mm`
- **右側面開口②（20P RA ボックスヘッダ）**: `CN3901` @ `(83.5, 44.0) mm`, `rot = 90°`（開口部右向き・`R3901..08`+`R4301` 直列カラムと整列）
- **5.0 mm ガルバニック絶縁バリア（`Y = 15.5 .. 20.5 mm`）**:
  - `PS0501`（`F0505S-2WR3`）@ `(22.0, 19.3) mm`, `rot = 90°`
  - `U0401`（`ADUM3160`）@ `(48.0, 18.0) mm`, `rot = 0°`

---

## 4. 人間 × AI 協働 Pre-Place ＆ 凍結手続き

1. EasyEDA Pro GUI で `Sandbox_VERSO4_INTEGRATED_87021` の PCB タブを開き、ゆとりのある配線ストリート・コネクタ位置・絶縁バリアをご確認ください。
2. 移動・固定したい部品があれば GUI 上で動かして **`Lock`（ロック）** して保存のうえお知らせください。[sync_preplace_from_gui.mjs](../scripts/sync_preplace_from_gui.mjs) でロック座標を `0.000 mm` 保全したまま周囲だけ再整列いたします。
3. この配置で納得いただけましたら、`hardware/SANDBOX/SPECIAL/VERSO-4/4_preplace/approval.md` を作成・承認してください。承認確認後、**G5（`5_route/`：同率なし厳密 `Net Ranking` `#01→#N` ＆ 小バッチ協働配線）** へ移行します。
