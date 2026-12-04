<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-4 ANDON 開発計画書 (Development Plan — ANDON v0.4 準拠)

- **文書バージョン**: `v0.1`
- **作成日**: 2026-12-04
- **開発ディレクトリ**: `hardware/SANDBOX/SPECIAL/VERSO-4/`
- **適用プロファイル**: **Full PCBA — 4-Layer Isolated Mixed-Signal Instrument**（4 層・ガルバニック絶縁・高速混載計測器）
- **上位理論・規約（SSOT）**:
  - 基礎理論: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)（v0.2）
  - 回路製品応用標準: [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（v0.5：`Schematic Ranking` 対応）
  - 記名規約正本: `[<Tag>_]<Prefix><PP><EE>`（v1.3 標準・G1 から初期適用）
- **上流コンセプト・仕様ベースライン**:
  - コンセプト: [hardware/VERSO-4/concept.md](../../../VERSO-4/concept.md)（v0.3）
  - G0 技術仕様書: [hardware/VERSO-4/spec.md](../../../VERSO-4/spec.md)（v0.1）
  - 部品選定レポート: [hardware/VERSO-4/parts_selection.md](../../../VERSO-4/parts_selection.md)（v0.1）
  - データシート精査書: [hardware/VERSO-4/datasheet_verification.md](../../../VERSO-4/datasheet_verification.md)（v0.1）
  - メカニカル構想書: [hardware/VERSO-4/mechanical_concept.md](../../../VERSO-4/mechanical_concept.md)（v0.1）
- **一元凍結台帳**: [plan/freeze_ledger.md](freeze_ledger.md)

---

## 1. 本計画の設計哲学と `VERSO-4` 固有の上流アンドン計器

`VERSO-4` は、これまでの 2 層 `8858` 基板（`CORE-U_v3`：14 親頁・62 ネット）と異なり、**4 層基板・2.5kV/3kV ガルバニック絶縁・35 MSPS 2ch 並列 ADC・125 MSPS 並列 DAC・24-bit 4ch DMM・8ch ロジアナ**を `82 × 83 mm` に凝縮する高密度混載計測器である。

ANDON 開発の第一原理（**有限区画化＝言語的集中装置**）を効かせ続けるため、着手前に **2 つの構造的アンドン計器** を明示的に組み込む。

### 1.1 原則①：3M Parent 則の例外ゼロ徹底（頁数圧縮の禁止）
ANDON v0.4 の **3M Parent 則（`pin_count >= 3` ＝ 1 親部品インスタンス ＝ 1 回路図頁）** は **例外ゼロ** で貫く。
- **頁数を減らすための部品変更・IC 統合・特例ページまとめは一切行わない**（たとえ 35〜50 頁、あるいは 100 頁になっても構わない）。
- 電気的・供給的に最適な部品（例：`DRV8837` × 4、Basic 品 `BAV99`、Basic 品 `AO3400A` 等）をそのまま採用し、**1 親部品インスタンス ＝ 1 頁** を愚直かつ機械的に守ることで、全頁の粒度を完全に均一化し、作業中の違和感アンドンの感度を最大化する。

### 1.2 原則②：4 層・絶縁・高精度アナログ固有の不変条件（全 Gate 貫通ルール）
1. **絶縁バリア不変則（Isolation Barrier Rule）**：`GND_OTG` と `GND_ISO` は **全 4 層で幅 `>= 5.0 mm` の銅箔抜きスリット** で完全分離する。バリアを跨ぐのは `ADUM3160` と `F0505S-2WR3` の 2 部品のみ。G4 で禁止帯ロックし、G5〜G7 で 1 µm でも侵入したら即アンドン停止。
2. **`OPA365` 耐圧不変則 ＆ `ADS131M04` 基準電圧不変則**：`OPA365` × 2（`U2901`/`U3001`）は `+3V3_ANA` 単電源厳守（`±4V0_ANA` 接続厳禁）、`ADS131M04`（`U3301`）は内蔵 `1.200V` 基準使用（`+2V5_REF` 接続厳禁）。G2 毎頁監査および G3 横断監査の固定チェック項目とする。
3. **`K_NT*` 4 線ケルビン義務**：`50mΩ` 3W シャントおよび `10Ω` 0.1% シャントの両端に `K_NT*` Reducer Pad を G1 から組み込み、大電流経路と計測センス配線を完全分離する。
4. **高インピーダンス `1MΩ` 入力ノード直下のベタ抜き（G7 規約）**：`CH1/CH2` の `1MΩ` 分圧ノード直下は、寄生容量による 1〜5 MHz 帯域劣化を防ぐため G7 の Top/L2 ベタ適用域から意図的に除外する。
5. **一次 PDF 閉世界化（G0 必須）**：LCSC の PDF 直リンクは自動化アクセスでブロックされるため、G0 完了前に TI / ADI / Raspberry Pi / Omron / Murata / Ruimeng 等の**原本メーカー PDF 一式**を `0_concept/parts/datasheets/` へ確実に格納し、`parts.sqlite` を構築してから G1 へ進む。

---

## 2. 標準 Gate パイプライン（G0 〜 G10 / ANDON v0.4 準拠）

| Gate | フォルダ | 有限区画（閉空間） | 主戦術 / Micro Gate | 凍結ゲート（Exit Criteria） | 独立監査 |
| :-: | :--- | :--- | :--- | :--- | :-: |
| **G0** | `0_concept/`<br>`plan/` | 企画・仕様・検証済み部品棚・環境 | 仕様確定、`parts.sqlite` 構築、**原本メーカー PDF 一式格納**、MCP `doctor`、`adx_reducer_pad` 確認 | 部品棚（全採用候補の LCSC・在庫・原本 PDF 100% 完備）＋環境プリフライト OK → `0_concept/approval.md` `Frozen` | — |
| **G1** | `1_architecture/` | 全体契約・3M 頁分割・v1.3 記名・`NT*` 設計 | **3M Parent 則（例外ゼロ）** による全親頁マニフェスト（`S01..SNN`）、**最初から `v1.3` 記名規約** (`[<Tag>_]<Prefix><PP><EE>`)、絶縁分離 NetPort 契約、初期 `NT*`（`K_NT*`/`N_NT*` 含む）マップ、起動時フェイルセーフ極性表 | 親頁マニフェスト・記名表・NetPort 契約・`NT*` マップ・絶縁バリア規約が矛盾ゼロ → `1_architecture/approval.md` `Frozen` | — |
| **G2** | `2_pages/S01..SNN/` | **1 親部品インスタンス ＝ 1 頁**（A4 静止画） | **PBP 自律連続生成**（上流電源/絶縁 → MCU/制御 → AFE/ADC/DMM/AWG/LA の順）→ オフライン静的検証 → EasyEDA 単体描画 → `schematic.png` / Netlist / DRC / BOM → **毎頁 Read-Only 独立 PDF 監査** → 全頁 `Documented` 後バッチ人間検収 | 全頁が静的検証 0・DRC 0・Netlist 一致・`NT*` BOM 0 件・独立 PDF 監査 **`FAIL: 0`** → バッチ人間検収 → `2_pages/approval.md` `Frozen` | **有（毎頁 PDF）** |
| **G3** | `3_nets/` | 統合ネットリスト・`One Net, One Rule`・BOM | 全頁統合 SCH DRC `strictPass`・**`pad_width_audit.json` 全数パッド幅監査（`NT*` 漏れ事前摘出）**・NetClass（`ISO_BARRIER`, `PWR_3A`, `USB_90OHM`, `ANA_HI_Z`, `HS_BUS_35M` 等）・電気的 Priority Tier・3-Way BOM・**独立横断監査** | Constraint Region 0・`NT*` BOM 0 件・`GND_OTG`/`GND_ISO` 完全非結合証明・独立横断監査 **`FAIL: 0`** → `3_nets/approval.md` `Frozen` | **有（横断＆BOM）** |
| **G4** | `4_preplace/` | 配線ゼロの 2D 機構・配置空間 | `82×83mm` 外形・M2.5 四隅穴・**幅 `>=5.0mm` 絶縁禁止帯ロック**・右側面 20P RA / 下辺 USB-C / 上辺バナナパッド配置ロック → G3 Tier 基準 AI 仮置き ⇄ 人間 GUI `Lock` → `N_`/`K_` 距離監査・未配線 DRC 0 | 人間 `Lock` 座標 `0.000mm` 保全・絶縁スリット跨ぎ 2 部品のみ・`N_`/`K_` 距離適合・未配線 DRC 0 → `4_preplace/approval.md` `Frozen` | — |
| **G5** | `5_route/` | 非 GND ネット × 序列順 3〜5 本小バッチ | G4 確定座標に基づく **同率なし厳密 Net Ranking（`#01→#N`）**（最優先：`USB_90OHM` → `K_NT*` ケルビン → `1MΩ` AFE → `35MHz` ADC / `125MHz` DAC 並列バス → `100MHz` LA → 電源 → 制御）・AI 小バッチ配線 ⇄ 人間 GUI 微調整・高コントラスト PNG・`NT*` 同期 | 非 GND 全ネット接続・非 Conn DRC 0・`NT*` 全点橋接同期・USB 差動等長・ケルビン対称・絶縁禁止帯侵入 0 → `5_route/approval.md` `Frozen` | — |
| **G6** | `6_finish/` | **電気的フィニッシュ**（Top/Bottom ベタなし透視検証） | 4 層スタック（`JLC04161H-7628`）：`L2` 連続 `GND_ISO` 基準プレーン（絶縁スリット＆`1MΩ` 直下除外）・`L3` 電源プレーンゾーニング・全 SMD GND 専用ビア・リターンビア・`NT*` 再同期・**Total DRC `0`** | **全ネット 100% 接続・Total DRC `0`**・コンデンサのビア共有 0・L2 高速リターン分断 0・絶縁スリット全層侵入 0 → `6_finish/approval.md` `Frozen` | — |
| **G7** | `7_total_finish/` | **トータル銅箔フィニッシュ**（物理・熱・EMC・バランス） | `L1/L4` 必要域 GND ベタ（`1MΩ` 入力＆絶縁バリア厳密除外）・外周/高速バス沿い貫通スティッチングビア配列・`±3A` シャント/PTC 経路銅補強・`LM27762`/`RP2354B` 放熱サーマルビア・孤立アイランド/細銅ヒゲ除去・`NT*` 最終同期 | **最終銅箔不変ハッシュ（`copper_lock_sha256`）確定**・Total DRC `0`・絶縁クリアランス全 4 層機械検証 PASS → `7_total_finish/approval.md` `Frozen` | — |
| **G8** | `8_ux_silk/` | 銅箔不変下の外観・組立保守 UX・ドキュメント | **密閉筐体特化 UX レビュー**（組立時バナナ 4 本の色・極性・太線ハンダ誤配線防止、**`2.5kV ISOLATION BARRIER` 明確な境界シルク**、内部 `BOOTSEL`/`SWD` 視認性、Hero/Asm 仕分け）＋ `USER_GUIDE.md` / `DEVELOPER_REFERENCE.md` ＋ Rev1 筐体（JLC3DP SLS ナイロン）データ連携 | UX 反映済みシルク・ドキュメント完備・**`copper_lock_sha256` 100% 一致**・DRC `0` → `8_ux_silk/approval.md` `Frozen` | — |
| **G9** | `9_release/` | 製造バイナリ（Gerber / Drill / BOM / CPL） | 製造データ一括出力・`verify_reducer_pads.py` 全項目 PASS・銅箔ハッシュ再照合・**独立 Read-Only バイナリ/DFM 監査**（4 層インピーダンス・絶縁スリット・`NT*` マスク/CPL 非混入・LCSC 実在庫再確認）→ `release_jlcpcb/` 凍結 | 全定量ゲート PASS・独立バイナリ監査 **`FAIL: 0`**・`SHA256SUMS.txt`＋`.epro`＋発注パッケージ確定 → `9_release/approval.md` `Frozen` | **有（バイナリ/DFM）** |
| **G10** | `10_bringup/` *(製造後)* | 実機ハードウェア・校正実測 | 受入外観・絶縁導通チェック（`GND_OTG`↔`GND_ISO` 開放確認）・OTG 起動電流実測（`<= 400mA`）・`±4.0V` / `±3.3V` 電源リップル・`RP2354B` USB-MIDI/WebUSB 認識・4 機能実測＆校正・筐体組込 | 実機 Bring-Up レポート・校正定数・Rev2 フィードバック確定 | — |

---

## 3. G2 自律連続生成 ＆ 即時アンドン停止規約

`CORE-U_v3` で実証済みの **自律連続生成 → バッチ人間検収** プロトコルを採用する。施工 AI は以下のいずれか 1 件でも検知した場合、**残頁へ進まず即座にアンドン停止し、観測事実と選択肢を添えて人間ディレクターを呼ぶ**。

### 3.1 即時アンドン停止条件（全工程共通＋G2 厳格ルール）
1. **独立監査 `FAIL >= 1`**：Read-Only `research` サブエージェントによる原本 PDF 監査で `FAIL` が 1 件でも出た。
2. **手直し 2 周目突入**：同一頁の作図・エラー修正、または同一バッチの配線修正が **2 周目** に入った。
3. **上流凍結契約からの逸脱**：部品追加/差し替え、定数変更、NetPort 追加/改名、`NT*` 追加/削除が必要になった（無断変更を禁じ、人間承認の下で正規遡及する）。
4. **不変条件違反**：`GND_OTG`↔`GND_ISO` 接触、`OPA365` の `±4V0_ANA` 接続、`ADS131M04` `REFIN` への `2.5V` 接続、`NT*` の BOM 混入、Netlist/DRC エラー `> 0`。
5. **複雑化アンドン（G4/G5）**：過剰ビア、不自然な大回り迂回、`N_`/`K_` 距離違反、狭隘すり抜け、`1MΩ` 入力へのデジタル信号接近が発生した。
6. **ツール・在庫異常**：EasyEDA Pro MCP 通信不整合、または JLCPCB 実在庫の急減・枯渇を検知した。

### 3.2 三権分立と承認ルール
- **人間ディレクター**：各 Macro Gate（G0〜G9）での最終承認（`approval.md` 作成・凍結ハンコ）、アンドン駆けつけ診断、上流解凍（Unfreeze）、根拠付き Waiver 発行。
- **施工 AI**：有限区画内での設計・自動化・決定論検証・視覚証跡生成・**違和感時の即アンドン停止**（`approval.md` の自己作成は厳禁）。
- **独立監査 AI（別コンテキスト・Read-Only）**：施工経緯を持たず、**原本メーカー PDF × 実出力データ（`schematic.png`, `netlist`, `bom.csv`, Gerber/CPL）** のみから検疫する。

---

## 4. ディレクトリ構成計画（`hardware/SANDBOX/SPECIAL/VERSO-4/`）

```text
hardware/SANDBOX/SPECIAL/VERSO-4/
├── plan/
│   ├── development_plan.md     # 本書（開発計画・Gate 定義）
│   └── freeze_ledger.md        # 一元凍結・解凍・アンドン・Waiver 台帳
├── 0_concept/                  # G0: 凍結仕様コピー・環境プリフライト・parts/（parts.sqlite + 原本PDF）
├── 1_architecture/             # G1: 3M 頁マニフェスト・v1.3 記名表・NetPort 契約・NT* マップ
├── 2_pages/                    # G2: S01..SNN（各頁 sheet.json / schematic.png / drc / bom / audit.md）
├── 3_nets/                     # G3: 統合ネット・One Net One Rule・pad_width_audit.json・3-Way BOM・横断監査
├── 4_preplace/                 # G4: 82×83mm 機構ロック・絶縁禁止帯・協働配置・Lock 座標
├── 5_route/                    # G5: 厳密 Net Ranking・小バッチ協働配線・NT* 同期
├── 6_finish/                   # G6: 電気的フィニッシュ（4層基準プレーン・専用ビア・Total DRC 0）
├── 7_total_finish/             # G7: トータル銅箔フィニッシュ・スティッチ・copper_lock_sha256
├── 8_ux_silk/                  # G8: UX レビュー・シルク実装・USER_GUIDE / DEVELOPER_REFERENCE・筐体連携
├── 9_release/                  # G9: Gerber/Drill/BOM/CPL・verify_reducer_pads・独立バイナリ監査・release_jlcpcb/
├── 10_bringup/                 # G10: 製造後実機受入・絶縁/OTG/4機能実測・校正記録
├── outputs/                    # audit_handoff_notes.md 等の工程間引継ぎ成果物
└── scripts/                    # ボード固有宣言・バッチスクリプト（共通検証ツールを呼び出す薄層）
```

---

## 5. 進捗トラッカー（Master Checklist）

- [x] **Plan-0**: 開発計画書（`plan/development_plan.md`）＆ 一元凍結台帳（`plan/freeze_ledger.md`）初期化
- [x] **G0 (`0_concept/`)**: **`Frozen`**（`0_concept/approval.md` `2026/12/04 17:40` / `masafuro`）
  - [x] G0-1: 検証済み部品棚構築（`parts.sqlite` 35/35 ＆ 原本メーカー PDF 35/35 完備）
  - [x] G0-2: EasyEDA Pro MCP 疎通プリフライト（`doctor` OK / `RED` 7 デバイス＆主要 22 部品解決確認済）
  - [x] G0-3: `0_concept/README.md` 整備 ＆ **`G0 Frozen`**（人間承認）
- [x] **G1 (`1_architecture/`)**: **`Frozen` (`v1.1`)**（`1_architecture/approval.md` `2026/12/04 18:29` / `masafuro`：`C96626`×2 / `C44880`・全 44 頁 `S01..S44`）
- [x] **G2 (`2_pages/`)**: **`Frozen`**（`2_pages/approval.md` `2026/12/04 21:46` / `masafuro`：全 44 頁 独立 PDF 監査 `PASS (FAIL: 0)`）
- [x] **G3 (`3_nets/`)**: **`Frozen`**（`3_nets/approval.md` `2026/12/04 22:47` / `masafuro`：統合 SCH DRC 0・`One Net, One Rule`・969/969 パッド幅監査・3-Way BOM・独立横断監査 `FAIL: 0`）
- [x] **G4 (`4_preplace/`)**: **`Frozen`**（`4_preplace/approval.md` `2026/12/04 23:40` / `masafuro`：案 A `92×100mm`・4 層有効化・5.0mm 絶縁帯ロック・288/288 無衝突・Live 非 Conn DRC `0`）
- [ ] **G5 (`5_route/`)**: 厳密 Net Ranking・小バッチ協働配線・`NT*` 同期・非 Conn DRC 0 ＆ **`G5 Frozen`**
- [ ] **G6 (`6_finish/`)**: 電気的フィニッシュ（4 層 L2/L3 基準プレーン・専用ビア・Total DRC 0）＆ **`G6 Frozen`**
- [ ] **G7 (`7_total_finish/`)**: トータル銅箔フィニッシュ（L1/L4 ベタ・`1MΩ` 抜き・スティッチ・`copper_lock_sha256`）＆ **`G7 Frozen`**
- [ ] **G8 (`8_ux_silk/`)**: 密閉筐体組立/保守 UX レビュー・絶縁警告＆極性シルク・ドキュメント・銅箔ハッシュ一致 ＆ **`G8 Frozen`**
- [ ] **G9 (`9_release/`)**: 製造出図・`verify_reducer_pads.py`・独立 Read-Only バイナリ/DFM 監査・`release_jlcpcb/` 確定 ＆ **`G9 Frozen`**
- [ ] **G10 (`10_bringup/`)**: 発注（PCBA ＋ Rev1 JLC3DP SLS ナイロン筐体）・絶縁/OTG/4 機能実機検証・校正
