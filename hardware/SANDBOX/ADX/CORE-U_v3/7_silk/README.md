<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 7: `7_silk/` — シルク設計・製造出図・独立 PCB/DFM 監査（v1.3）

- **状態**: **`Frozen`**（[7_silk/approval.md](approval.md) 承認済：`2026/12/02 20:54` `masafuro` — 独立監査 [pcb_audit.md](pcb_audit.md) の `PCB-AUD-06` 所見を案 A 公式 Waiver として受領・凍結完了。Phase 8 [`8_UX/`](../8_UX/) の UX シルク改訂も銅箔ロック不変 `1c21f18b`・DRC `0`・7/7＆11/11 全ゲート PASS で反映済 → 最終発注パッケージ [release_jlcpcb/](../release_jlcpcb/) 完備）
- **基板外観**: クラシック緑レジスト × 白シルク（Option A：Aerospace / Instrument Minimal）
- **銅箔不変ロック（Phase 6 継承）**: `phase6_copper_lock_sha256 = 1c21f18bc605f3384975fd7e3414a36c94a94755b7bf601c729460858c5a334c`（**100% 不変**）

---

## 1. 検証・監査サマリー

| チェック項目 | 実測結果 | 判定 |
| :--- | :--- | :-: |
| **Phase 6 銅箔不変ロック** | `1c21f18b...` 100% 一致（トラック `503`・ビア `149`・ベタ `2` 無変更） | **PASS** |
| **Live EasyEDA PCB DRC** | `Total: 0` / `Conn: 0` / `NonConn: 0`（[pcb_drc_report.json](pcb_drc_report.json)） | **PASS** |
| **`verify_reducer_pads.py`** | **全 `7 / 7` PASS**（`CHK-01..07`、`.GTL` 橋接 `14/14`、マスク/ペースト開口 `0`、BOM/CPL 混入 `0`） | **PASS** |
| **製造バイナリ定量ゲート** | **全 `11 / 11` PASS**（[pcb_rules_verification.json](pcb_rules_verification.json)） | **PASS** |
| **外形・原点（`.GKO`）** | `88.000 × 58.000 mm`、原点 `(0.000, 0.000)`、M3 NPTH 4 隅 `Ø3.300 mm` | **PASS** |
| **最小ビア径 / Bottom テンティング** | `Ø0.300 mm`（`< 0.30 mm` ゼロ） / **`100.00%`（`149 / 149`）** | **PASS** |
| **人間 Lock 5 部品 3 点突合** | `CN1001, J0301, J0601, LED1101, LED1301` 最大ドリフト **`0.000 mm` / `0.0°`** | **PASS** |
| **BOM / CPL 4 点突合** | `60` 実部品・`30` 品番、`3_nets/final_bom.csv` と **SHA-256 完全一致**、`NT*` 混入 `0` | **PASS** |
| **R9 SHA-256 鮮度** | 全 `14 / 14` 頁 `[FRESH]` | **PASS** |
| **独立 Read-Only PCB/DFM 監査** | [pcb_audit.md](pcb_audit.md)：`PASS: 9 / WARN: 2 / FAIL: 1`（`PCB-AUD-06` のみ、下記 Waiver 参照） | **Waiver (案 A)** |

### `PCB-AUD-06` 公式 Waiver 要約（`approval.md` 記録用）
- **監査所見（`AUD3-F01`）**: 生 `.GBL` 連結成分解析にて、MCU (`U0901`) 周辺の低速／DC 配線 `9 / 24` 箇所で Bottom L2 連結ジャンパ長が `>= 5.00 mm`（最大 `15.821 mm` [`3V3`]・`15.787 mm` [`MCU_USB_TX`]）。
- **Waiver 技術根拠**:
  1. `.GBL` は単一連続 `G36` プレーン（孤立アイランド `0`）を維持。
  2. Bottom 3 大聖域（`U0101`・`R0801/U0801` ケルビン・`USB_COM_DP/DN` 主区間）への計画外侵入は `0` 本。
  3. 超過 9 本はすべて低速デジタル（I2C / UART / UPDI / PWM）および 3.3V DC であり、Top 全面 `GND_TOP` ベタ＋`100` 本の GND スティッチング／リターンビアで上下を密結合済。
- **残存軽微 `WARN`（製造支障なし）**:
  - `PCB-AUD-09`: L1 軽微非 45° 線分 2 本、パッド/ビア内包端数 18 本等（JLCPCB 最小線幅比 +41% 余裕）。
  - `PCB-AUD-10`: `.GTO` 部品標準フットプリント由来 `< 0.15 mm` ストローク 11 本（`U0701`, `U0201`）および標準 CAM 自動クリップ対象縁接触（Bottom `.GBO` は最小 `0.150 mm`・パッド交差 `0`・全文字正立 100%）。

---

## 2. 正本成果物一覧（`7_silk/` 完結 — `approval.md` 参照用）

### 2.1 検証・監査証跡

| ファイル | 種別 | 内容 |
| :--- | :---: | :--- |
| [pcb_audit.md](pcb_audit.md) | 独立監査 | PBP R3 独立 Read-Only PCB/DFM 監査レポート（Rev 1・全 12 項目） |
| [pcb_drc_report.json](pcb_drc_report.json) | DRC 証跡 | Live EasyEDA PCB DRC 完全 `0` 件 ＆ 銅箔不変ハッシュ一致証跡 |
| [sync_report.json](sync_report.json) | 同期証跡 | `sync_reducer_pads.mjs` 結果（`14 / 14` 永続化・Live DRC `0`） |
| [reducer_pad_audit.json](reducer_pad_audit.json) | NT 監査 | `verify_reducer_pads.py` 全 `7 / 7` PASS (`CHK-01..07`) 証跡 |
| [pcb_rules_verification.json](pcb_rules_verification.json) | 定量検証 | 製造バイナリ・外形・ドリル・テンティング・Lock 3 点・R9 全 `11 / 11` PASS |

### 2.2 実基板・実 Gerber 視覚証跡

| ファイル | 内容 |
| :--- | :--- |
| [silk_top_gerber.png](silk_top_gerber.png) | 実製造 `.GTO/.GTL/.GTS/.GKO/.DRL` バイナリ直描画（Top：Hero 16 点＋`ADX` ロゴ＋技術銘板） |
| [silk_bottom_gerber.png](silk_bottom_gerber.png) | 実製造 `.GBO/.GBL/.GBS/.GKO/.DRL` バイナリ直描画（Bottom 正像：20P ピン表・`ADX`・仕様表・クレジット・俳句・`ARLE.cc`・`JLCJLCJLCJLC`） |
| [silk_top_only.png](silk_top_only.png) | EasyEDA Pro ネイティブ Top 単層ビュー（シルク＋銅箔＋外形） |
| [silk_bottom_only.png](silk_bottom_only.png) | EasyEDA Pro ネイティブ Bottom 単層ビュー（裏面正像反転済） |
| [silk_assembly_top.png](silk_assembly_top.png) | Top Assembly 図（`Layer 9` 退避 58 点＋`Layer 3` Hero 16 点＝全 74 リファレンス網羅） |
| [silk_rendered_easyeda.png](silk_rendered_easyeda.png) | EasyEDA Pro 全体実レンダリング（8858 禁止帯 8 領域保全確認） |

### 2.3 JLCPCB 製造・SMT 実装データ一式（`manufacturing/`）

| ファイル | 用途 | SHA-256（先頭 16 桁） |
| :--- | :--- | :---: |
| [manufacturing/ADX_CORE_U_v3_gerber.zip](manufacturing/ADX_CORE_U_v3_gerber.zip) | **JLCPCB PCB 発注用 Gerber + Drill ZIP**（全 16 ファイル・原点 `(0,0)`・Phase 8 UX シルク反映済） | `72e9949570921e59` |
| [manufacturing/ADX_CORE_U_v3_bom.csv](manufacturing/ADX_CORE_U_v3_bom.csv) | **JLCPCB PCBA 用 凍結 BOM CSV**（`60` 部品・`30` 品番・`3_nets/final_bom.csv` と完全一致） | `d8a3667e94f209a6` |
| [manufacturing/ADX_CORE_U_v3_cpl.csv](manufacturing/ADX_CORE_U_v3_cpl.csv) | **JLCPCB PCBA 用 クリーン UTF-8 CPL CSV**（`60` 部品・`NT*` 14 点除外済） | `5b0229c5b13613fb` |
| [manufacturing/ADX_CORE_U_v3_bom_pcb_easyeda.csv](manufacturing/ADX_CORE_U_v3_bom_pcb_easyeda.csv) | EasyEDA Pro PCB 生出力 BOM（UTF-8 変換済・突合証跡用） | `253ee4c23cc02c89` |
| [manufacturing/ADX_CORE_U_v3_cpl_raw.xlsx](manufacturing/ADX_CORE_U_v3_cpl_raw.xlsx) | EasyEDA Pro 生出力 CPL（`74` 行＝実部品 `60`＋`NT*` `14`・監査原票） | `6fc15481cbbff16e` |

---

## 3. JLCPCB 発注・PCBA 実装チェックリスト

1. **PCB 仕様**:
   - Base Material: `FR-4` (`TG155`) / Layers: `2` / Dimensions: `88 × 58 mm` / Thickness: `1.6 mm` / Copper: `1 oz`
   - PCB Color: **`Green`** / Silkscreen: **`White`** / Surface Finish: **`OSP`**（または `LeadFree HASL` / `ENIG`）
   - **Via Covering**: **`Tented`**（Bottom 149/149 100% テンティング）
   - **Mark on PCB / Order Number**: **`Specify a location`**（Bottom 中央下部の枠付き `JLCJLCJLCJLC` を認識）
   - **CAM Remark（備考欄推奨文）**: `14 small copper bridge fills (NT* Reducer Pads) on Top layer are intentional net-tie bridges under soldermask; please do not open or remove them.`
2. **PCBA（片面 Top SMT）仕様**:
   - アップロードファイル: `ADX_CORE_U_v3_bom.csv` + `ADX_CORE_U_v3_cpl.csv`（**`cpl_raw.xlsx` ではなく必ずクリーン `cpl.csv` を使用**）
   - **`CN1001`（20P IDC ヘッダ）**: 純 THT のため SMT 実装対象から **チェックを外す**（手はんだ後付け）
   - **`J0301` / `J0601`（USB-C コネクタ）**: CPL 上 `SMD=No` タグだが信号ピンは SMT 実装対象のため、PCBA 対象に含まれていることと位置を確認
   - **3D 実装プレビュー最終目視**: `LED1101` / `LED1301`（Pin-3 面取り角が左下・`.GTO` 三角と一致）、`U0101`・`U0201`・`U0401`・`U0501`・`U0701`・`U0801`・`U0901`・`D0101`・`D0201`・`D0701`・`N_D0601` の 1 番ピン・カソード向きを確認
