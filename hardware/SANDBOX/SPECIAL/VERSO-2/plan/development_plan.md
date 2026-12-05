<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 ANDON 開発計画書 (Development Plan — ANDON v0.5 準拠)

- **文書バージョン**: `v0.1`
- **作成日**: 2026-12-05 (JST) / 2026-12-04 (UTC)
- **開発ディレクトリ**: `hardware/SANDBOX/SPECIAL/VERSO-2/`
- **適用プロファイル**: **Full PCBA (Streamlined) — 4-Layer Isolated 2-Terminal Smart Multimeter**（4 層・2.5kV ガルバニック絶縁・単電源・リレーレス 2 端子計測器）
- **上位理論・規約（SSOT）**:
  - 基礎理論: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用標準: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5：`Schematic Ranking` 対応）
  - 記名規約正本: `[<Tag>_]<Prefix><PP><EE>`（v1.3 標準・G1 から初期適用）
- **上流コンセプト・仕様・ソフト検証ベースライン**:
  - コンセプト構想書（v0.2）: [hardware/VERSO-2/concept.md](../../../../VERSO-2/concept.md)
  - G0 技術仕様書（v0.2・G0 アンドン反映済）: [hardware/VERSO-2/spec.md](../../../../VERSO-2/spec.md)
  - Phase 1 ソフト／OTG 疎通レポート（PASS）: [hardware/VERSO-2/report/phase1_sw_otg_bringup_report.md](../../../../VERSO-2/report/phase1_sw_otg_bringup_report.md)
- **一元凍結台帳**: [plan/freeze_ledger.md](freeze_ledger.md)

---

## 1. 本計画の設計哲学と `VERSO-2` 固有の不変条件

`VERSO-2` は、前身 `VERSO-4`（44 親頁・278 部品・4 機能混載）の複雑性を徹底的に引き算し、**「2 端子特化・完全 USB ガルバニック絶縁・単電源 `+3.3V`・リレーレス・スマホ相当の余裕サイズ」** によって、Android OTG スマートマルチメーターシステムとして確実に完走・完成させることを目的とする。

### 1.1 原則①：3M Parent 則の例外ゼロ徹底 ＆ `Schematic Ranking`（ANDON v0.5）
- `pin_count >= 3` の部品は **例外ゼロで「1 親部品インスタンス ＝ 1 回路図頁（`S01..SNN`）」** とする（頁数圧縮のための統合・特例は禁止）。
- `VERSO-2` は回路自体がシンプルであるため、例外ゼロでも **約 15〜18 親頁** 程度に収まり、G2〜G9 の全工程で極めて高い見通しと違和感アンドン感度を維持できる。
- G2 入口で同率なしの厳密優先順位 **`Schematic Ranking`（`#01 → #N`、Tier S / A / B / C）** を確定し、設計支配力・物理リスクの高い最上位 Tier（絶縁電源・USB 絶縁・`ADS131M04`・`RP2354A`・2 端子 AFE 励起/保護）から先に原本 PDF 精査・作図・独立監査を完遂する。

### 1.2 原則②：`VERSO-2` 固有の電気・安全・物理不変条件（全 Gate 貫通ルール）
1. **絶縁バリア不変則（Isolation Barrier Rule）**：
   - `GND_OTG` と `GND_ISO (= COM)` は、基板一般部において **全 4 層で幅 `>= 6.0 mm` の銅箔抜きスリット** により完全分離する（ただし定番 SIP-4 絶縁 DC-DC `B0505S-1WR3` `C512048` 直下は部品固有の `2.54 mm` ピンピッチ＝パッド間 `~1.5 mm` を SELV `±60V` 機能絶縁として正規許容）。
   - バリアを跨ぐ部品は **USB アイソレータ（`ADUM3160`）と `B0505S-1WR3` の 2 部品のみ**。G4 で禁止帯ロックし、G5〜G7 で 1 µm でも侵入したら即アンドン停止。
2. **単電源 `+3.3V` ＆ リレーレス不変則**：
   - 測定側に負電源チャージポンプおよび電圧レンジ切替用機械式リレーを持ち込まない。
   - `ADS131M04` は **内蔵 `1.200V` 基準（`REFIN` はバイパスコンデンサのみ、外部基準接続厳禁）** と内蔵負チャージポンプ入力（`-1.3V 〜 +3.3V`）を使用する。
3. **負電圧クリップ回避 ＆ `±60V` 活線永久誤印加保護不変則（PTC レス・ツェナーレス）**：
   - 経路 A（`1.00 MΩ` 分圧ノード `V_DIV`）は `-60V` 時に `-0.60V` となるため、**2 連直列超低リークダイオード `BAV199,215`（`C40919`）× 2 の逆並列 `±1.3V` 対称クランプ** とし、通常 1 段ダイオードの対 GND 接続（負電圧クリップ）を厳禁とする。
   - 経路 B（抵抗/導通/ダイオード励起）は **`350V` 耐圧 PhotoMOS（`AQY210SX` `C126989`）＋ `2.0 kΩ 1W 2512`（`C150966`）× 2 直列 ＋ `BAV199,215`（`C40919`, 対 `5V_ISO/GND_ISO` クランプ）＋ `SN74LVC1G3157`（`C10426`）** で構成し、電圧モード時の `1.00 MΩ` 維持・高抵抗時の無リーク（`< 5 pA`）・`±60V` 永久連続誤印加への無破損耐量（`<= 15.2 mA`）を両立する。
4. **`VERSO-4` 監査知見 ＆ G0 定番部品方針の確定反映**：
   - **3.3V LDO**：**TI `TPS7A2033PDBVR`（`C2862740`, `COUT max 200 µF`, 超低ノイズ `7 µVrms`）** を採用。
   - **絶縁 DC-DC**：入手性・定番性を重視し **`B0505S-1WR3`（`C512048`, `1 kV / 1W / SIP-4`, 在庫 4,444）** を採用。
   - **高耐圧 PhotoMOS / 単電源オペアンプ**：**Panasonic `AQY210SX`（`C126989`, `350V`）** および **TI `OPA365AIDBVR`（`C96626`, `5/5` 単一シンボル検証済）× 2** を採用。
5. **一次 PDF 閉世界化 ＆ EasyEDA 実測プローブ（G0 必須）**：
   - `parts_db/parts.sqlite` への全主要部品登録と **原本メーカー PDF（`%PDF-` 検証済）100% 格納**、さらに EasyEDA Pro シンボル単一パート適合（ピン欠落ゼロ）確認を G0 凍結条件とする。

---

## 2. 標準 Gate パイプライン（G0 〜 G10 / ANDON v0.5 準拠）

| Gate | フォルダ | 有限区画（閉空間） | 主戦術 / Micro Gate | 凍結ゲート（Exit Criteria） | 独立監査 |
| :-: | :--- | :--- | :--- | :--- | :-: |
| **G0** | `0_concept/`<br>`parts_db/` | 企画・仕様・検証済み部品棚・環境 | 仕様確定、`parts_db/parts.sqlite` 構築、**原本メーカー PDF 一式格納**、EasyEDA Pro ブリッジ `doctor`、`RED` ライブラリ・全主要部品解決確認 | 部品棚（全採用候補の LCSC・在庫・原本 PDF 100% 完備）＋環境プリフライト OK → `0_concept/approval.md` `Frozen` | — |
| **G1** | `1_architecture/` | 全体契約・3M 頁分割・v1.3 記名・`NT*` 設計 | **3M Parent 則（例外ゼロ）** による全親頁マニフェスト（`S01..SNN`）、**最初から `v1.3` 記名規約** (`[<Tag>_]<Prefix><PP><EE>`)、絶縁分離 NetPort 契約、初期 `NT*` マップ、ブート時安全状態表 | 親頁マニフェスト・記名表・NetPort 契約・`NT*` マップ・絶縁バリア規約が矛盾ゼロ → `1_architecture/approval.md` `Frozen` | — |
| **G2** | `2_pages/S01..SNN/` | **1 親部品インスタンス ＝ 1 頁**（A4 静止画） | **`Schematic Ranking`（`#01→#N`・Tier S/A/B/C）確定** → 上位 Tier から原本 PDF 精査＆PBP 自律連続生成（静的検証 → 描画 → Netlist/DRC/BOM → **毎頁 Read-Only 独立 PDF 監査**）→ バッチ人間検収 | `schematic_ranking.md` 確定・全頁が静的検証 0・DRC 0・Netlist 一致・`NT*` BOM 0 件・独立 PDF 監査 **`FAIL: 0`** → バッチ人間検収 → `2_pages/approval.md` `Frozen` | **有（毎頁 PDF）** |
| **G3** | `3_nets/` | 統合ネットリスト・`One Net, One Rule`・BOM | 全頁統合 SCH DRC `strictPass`・**`pad_width_audit.json` 全数パッド幅監査**・NetClass（`ISO_BARRIER`, `PWR_OTG`, `USB_90OHM`, `ANA_HI_Z`, `SPI_ADC` 等）・電気的 Priority Tier・3-Way BOM・BFS 絶縁非結合証明・**独立横断監査** | Constraint Region 0・`NT*` BOM 0 件・`GND_OTG`/`GND_ISO` 完全非結合証明・独立横断監査 **`FAIL: 0`** → `3_nets/approval.md` `Frozen` | **有（横断＆BOM）** |
| **G4** | `4_preplace/` | 配線ゼロの 2D 機構・配置空間 | `~64×110 mm`（スマホ相当）外形・四隅取付穴・**幅 `>= 6.0 mm` 絶縁禁止帯ロック**・上辺 2 本バナナパッド（`19.05 mm` ピッチ）/ 下辺 USB-C ロック → G3 Tier 基準 AI 仮置き ⇄ 人間 GUI `Lock` → `N_` 距離監査・未配線 DRC 0 | 人間 `Lock` 座標 `0.000 mm` 保全・絶縁スリット跨ぎ 2 部品のみ・`N_` 距離適合・未配線 DRC 0 → `4_preplace/approval.md` `Frozen` | — |
| **G5** | `5_route/` | 非 GND ネット × 序列順 3〜5 本小バッチ | G4 確定座標に基づく **同率なし厳密 Net Ranking（`#01→#N`）**（最優先：`USB_90OHM` → 経路 A `1MΩ` 精密アナログ → 経路 B レシオメトリック → `SPI0` / `ADC_CLKIN` → 電源 → 制御）・AI 小バッチ配線 ⇄ 人間 GUI 微調整・高コントラスト PNG・`NT*` 同期 | 非 GND 全ネット接続・非 Conn DRC 0・`NT*` 全点橋接同期・USB 差動等長・絶縁禁止帯侵入 0 → `5_route/approval.md` `Frozen` | — |
| **G6** | `6_finish/` | **電気的フィニッシュ**（Top/Bottom ベタなし透視検証） | 4 層スタック：`L2` 連続 `GND_ISO` 基準プレーン（絶縁スリット厳密除外）・`L3` 電源ゾーニング・全 SMD GND 専用ビア・`NT*` 再同期・**Total DRC `0`** | **全ネット 100% 接続・Total DRC `0`**・コンデンサのビア共有 0・絶縁スリット全層侵入 0 → `6_finish/approval.md` `Frozen` | — |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（物理・熱・EMC・バランス） | `L1/L4` 必要域 GND ベタ（絶縁バリア ＆ `1MΩ` 高インピーダンスノード直下除外）・外周/アナログ境界スティッチングビア配列・孤立アイランド/細銅ヒゲ除去・`NT*` 最終同期 | **最終銅箔不変ハッシュ（`copper_lock_sha256`）確定**・Total DRC `0`・絶縁クリアランス全 4 層機械検証 PASS → `7_total_finish/approval.md` `Frozen` | — |
| **G8** | `8_ux_silk/` | 銅箔不変下の外観・組立保守 UX・ドキュメント | 多角 UX レビュー（赤 `V/Ω`・黒 `COM` 組立時誤配線防止、**`2.5kV ISOLATION BARRIER` 境界シルク**、大判テストパッド表記、内部 `BOOTSEL`/`SWD` 視認性、Hero/Asm 仕分け）＋ `USER_GUIDE.md` / 試作 3D プリント筐体連携 | UX 反映済みシルク・ドキュメント完備・**`copper_lock_sha256` 100% 一致**・DRC `0` → `8_ux_silk/approval.md` `Frozen` | — |
| **G9** | `9_release/` | 製造バイナリ（Gerber / Drill / BOM / CPL） | 製造データ一括出力・`verify_reducer_pads.py` 全項目 PASS・銅箔ハッシュ再照合・**独立 Read-Only バイナリ/DFM 監査** → `release_jlcpcb/` 凍結 | 全定量ゲート PASS・独立バイナリ監査 **`FAIL: 0`**・`SHA256SUMS.txt`＋`.epro`＋発注パッケージ確定 → `9_release/approval.md` `Frozen` | **有（バイナリ/DFM）** |
| **G10** | `10_bringup/` *(製造後)* | 実機ハードウェア・校正・システム統合 | 受入外観・絶縁導通確認（`GND_OTG`↔`GND_ISO` 開放）・OTG 起動電流実測（`~80 mA`）・`ADS131M04` 実測＆1 点校正・`VERSO-2` Android アプリ（Phase 1 疎通済）実機統合・筐体組込 | 実機 Bring-Up レポート・校正定数・システム完成確認 | — |

---

## 3. 即時アンドン停止規約 ＆ 三権分立

### 3.1 即時アンドン停止条件
施工 AI は以下のいずれか 1 件でも検知した場合、**先へ進まず即座にアンドン停止し、観測事実と選択肢を添えて人間ディレクターを呼ぶ**。

1. **独立監査 `FAIL >= 1`**：Read-Only 独立監査による原本 PDF／横断／バイナリ監査で `FAIL` が 1 件でも出た。
2. **手直し 2 周目突入**：同一頁の作図・エラー修正、または同一バッチの配線修正が **2 周目** に入った。
3. **上流凍結契約からの逸脱**：部品追加/差し替え、定数変更、NetPort 追加/改名、`NT*` 追加/削除が必要になった（無断変更を禁じ、人間承認の下で正規遡及する）。
4. **不変条件違反**：`GND_OTG`↔`GND_ISO` 接触・`6.0 mm` スリット侵入、`ADS131M04` `REFIN` への外部基準接続、`V_DIV` への 1 段対 GND ダイオード接続、`NT*` の BOM 混入、Netlist/DRC エラー `> 0`。
5. **複雑化アンドン（G4/G5）**：過剰ビア、不自然な迂回、`N_` 距離違反、`1MΩ` 入力へのデジタル線接近が発生した。
6. **ツール・在庫異常**：EasyEDA Pro MCP 通信不整合、シンボル欠落、または JLCPCB 実在庫の枯渇を検知した。

### 3.2 三権分立と承認ルール
- **人間ディレクター**：各 Macro Gate（G0〜G9）での最終承認（`approval.md` 作成・凍結ハンコ）、アンドン駆けつけ診断、上流解凍（Unfreeze）、根拠付き Waiver 発行。
- **施工 AI**：有限区画内での設計・自動化・決定論検証・視覚証跡生成・**違和感時の即アンドン停止**（`approval.md` の自己作成は厳禁）。
- **独立監査 AI（別コンテキスト・Read-Only）**：施工経緯を持たず、**原本メーカー PDF × 実出力データ** のみから検疫する。

---

## 4. ディレクトリ構成（`hardware/SANDBOX/SPECIAL/VERSO-2/`）

```text
hardware/SANDBOX/SPECIAL/VERSO-2/
├── plan/
│   ├── development_plan.md     # 本書（開発計画・Gate 定義・不変条件）
│   └── freeze_ledger.md        # 一元凍結・解凍・アンドン・Waiver 台帳
├── 0_concept/                  # G0: サマリ・環境プリフライト・(人間承認 approval.md)
├── parts_db/                   # G0: 検証済み部品棚（parts.sqlite + datasheets/ 原本 PDF + review_export.yaml）
├── 1_architecture/             # G1: 3M 頁マニフェスト・v1.3 記名表・NetPort 契約・NT* マップ
├── 2_pages/                    # G2: schematic_ranking.md・S01..SNN（各頁 sheet.json / png / drc / bom / audit.md）
├── 3_nets/                     # G3: 統合ネット・One Net One Rule・pad_width_audit.json・3-Way BOM・横断監査
├── 4_preplace/                 # G4: スマホ相当機構ロック・絶縁禁止帯 (>=6.0mm)・協働配置・Lock 座標
├── 5_route/                    # G5: 厳密 Net Ranking・小バッチ協働配線・NT* 同期
├── 6_finish/                   # G6: 電気的フィニッシュ（4 層基準プレーン・専用ビア・Total DRC 0）
├── 7_total_finish/             # G7: トータル銅箔フィニッシュ・スティッチ・copper_lock_sha256
├── 8_ux_silk/                  # G8: 多角 UX レビュー・シルク実装・ガイド・筐体連携
├── 9_release/                  # G9: Gerber/Drill/BOM/CPL・verify_reducer_pads・独立バイナリ監査・release_jlcpcb/
├── 10_bringup/                 # G10: 製造後実機受入・絶縁/OTG/計測実測・Android 実機統合
├── outputs/                    # 工程間引継ぎ成果物（audit_handoff_notes.md 等）
└── scripts/                    # ボード固有宣言・バッチスクリプト
```

---

## 5. 進捗トラッカー（Master Checklist）

- [x] **Pre-Phase (SW Bring-Up)**: Pico SDK FW（`FW0.1`, `SIM`）＋ Android ネイティブアプリ（`v0.1.0`）OTG 実機縦貫通 **PASS**（274 サンプル / 50 ms 厳密・欠損 0）
- [x] **Plan-0**: `hardware/SANDBOX/SPECIAL/VERSO-2/` 構築・開発計画書（`plan/development_plan.md`）＆ 一元凍結台帳（`plan/freeze_ledger.md`）初期化
- [x] **G0 (`0_concept/` / `parts_db/`)**: **`Frozen`**（`0_concept/approval.md` `2026/12/05 09:03` / `masafuro`）
  - [x] G0-1: 検証済み部品棚構築（`parts_db/parts.sqlite` 41/41 ＆ 原本メーカー PDF 41/41 [74 MB] 完備・新規 4 キー部品原本 PDF 精査済）
  - [x] G0-2: EasyEDA Pro MCP 疎通プリフライト（`doctor` OK / `RED` 7 デバイス＆全 41 部品 `SCH==PCB` 実測完了）
  - [x] G0-3: `0_concept/README.md` 整備 ＆ **`G0 Frozen`**（人間ディレクター承認済）
- [x] **G1 (`1_architecture/`)**: **`Frozen`**（`1_architecture/approval.md` `2026/12/05 09:15` / `masafuro`：全 18 頁 `S01..S18`・初期 `NT*` 3 点）
- [x] **G2 (`2_pages/`)**: **`Frozen`**（`2_pages/approval.md` `2026/12/05 10:45` / `masafuro`：全 18 頁・毎頁独立 PDF 監査 `FAIL: 0`・`J1201` PTH 換装済）
- [x] **G3 (`3_nets/`)**: **`Frozen`**（`3_nets/approval.md` `2026/12/05 11:14` / `masafuro`：統合 SCH DRC 0・73 ネット 16 NetClass・BFS 絶縁 PASS・3-Way BOM 100%・独立横断監査 `FAIL: 0`）
- [x] **G4 (`4_preplace/`)**: **`Frozen`**（`4_preplace/approval.md` `2026/12/05 11:55` / `masafuro`：`64×110 mm` 4 層・`>= 6.0 mm` 絶縁禁止帯ロック・127/127 配置・無配線 DRC 0・独立監査 R3 `PASS`）
- [x] **G5 (`5_route/`)**: **`Frozen (G5.1)`**（`5_route/approval.md` `14:38` ＋ `6_finish/approval.md` `15:15` / `masafuro`：全 71/71 非 GND・96 SMD GND ビア予約・`3/3 NT*` 実同期・`L2=0`）
- [x] **G6 (`6_finish/`)**: **`Frozen`**（`6_finish/approval.md` `2026/12/05 15:15` / `masafuro`：L2 独立ソリッド GND 2 面・99/99 GND 専用ビア接続・Total Live DRC `0`・独立監査 `PASS 18/0/0`）
- [x] **G7 (`7_total_finish/`)**: **`Frozen`**（`7_total_finish/approval.md` `2026/12/05 15:29` / `masafuro`：L1/L4 選択的ベタ 4 面・HV 除外・89 スティッチングビア・`copper_lock_sha256` 確定・Total Live DRC `0`）
- [x] **G8 (`8_ux_silk/`)**: **`Frozen`**（`8_ux_silk/approval.md` `2026/12/05 15:48` / `masafuro`：Hero 12/Asm 115・55 ASCII・パッド干渉 0・表裏極性一致・ロゴ＆`JLCJLCJLCJLC` 枠・`USER_GUIDE.md`・`copper_lock_sha256` 一致）
- [x] **G9 (`9_release/`)**: **`Frozen`**（`9_release/approval.md` `2026/12/05 15:59` / `masafuro`：製造出図・`verify_reducer_pads` `6/6 PASS`・独立バイナリ/DFM 監査 **`PASS (6/0/0)`**・発注パッケージ凍結完了）
- [ ] **G10 (`10_bringup/`)**: 実機受入・絶縁/OTG/計測校正・Android アプリ統合・システム完成
