<!--
Copyright (c) 2027 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX Carrier for QT Py 開発計画書（ANDON 開発 v0.5 / `Light CARD` プロファイル）

- **作成日**: 2027-01-01
- **対象ボード**: **`ADX Carrier for QT Py`**（`8858 v0.2` / `ADX-BUS-SPEC-v5.0` / PCBA 完成品ホストキャリア）
- **適用プロファイル**: **`Light CARD`**（2 層・THT 1 点＋片面 SMT 14 点・左 229 穴プロトエリア併設）
- **上位規約・理論（SSOT）**:
  - マントラ: [ANDON_MANTRA.md](../../../../../memo/REPORT/development/ANDON_MANTRA.md)（*Small box. Stop on doubt. Never push through.*）
  - 基礎理論: [ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)
  - PCB 応用標準 (`v0.5`): [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)
  - 記名規約: [pbp_naming_convention.md](../../../../pbp/pbp_naming_convention.md)
  - 機構・バス規格: [8858_formfactor.md](../../../../../docs/ja/8858_formfactor.md) / [ADX_PINOUT.md](../../../../../docs/spec/ADX_PINOUT.md) / [pcb_typography_rules.md](../../../../../docs/ja/pcb_typography_rules.md)
- **確定コンセプト**: [concept.md](../concept.md)（`v1.0`）
- **マスター 4 ビュー図**: [adx_pcba_qtpy_carrier_master.png](../adx_pcba_qtpy_carrier_master.png)
- **一元凍結台帳**: [plan/freeze_ledger.md](freeze_ledger.md)

---

## 1. 開発原則（ANDON 5 大公理 × 本機固有ルール）

1. **Small box（有限区画）**: `G0` → `G9` の各 Gate を **1 Gate ＝ 1 関心事** で直列実行し、出口承認（`approval.md`）なしに次 Gate へ進まない。
2. **Stop on doubt（違和感アンドン）**: DRC/ERC エラーだけでなく、**データシート矛盾・同一箇所の 2 周目手直し・配線の急な複雑化・左プロト聖域への銅箔侵入・部品極性の曖昧さ** を検知した瞬間に即停止し、観測事実と選択肢を添えて人間を呼ぶ。
3. **Never push through（正規遡及）**: 下流の場当たりパッチを禁じ、上流原因（部品選定・ピン配置・配置角度等）が見つかったら該当 Gate へ正規遡及（Unfreeze）して根っこから直す。
4. **3 ロール三権分立**:
   - **人間（ディレクター／検収者）**: 各 Gate の最終承認（`approval.md` 発行）、アンドン診断、GUI 配置/配線微調整、Waiver 判断。
   - **施工 AI**: 有限区画内の設計・自動化・定量検証・視覚証跡生成・違和感アンドン停止（自己承認・無断上流変更は禁止）。
   - **独立監査 AI（別コンテキスト Read-Only）**: G2（回路図 PDF）、G3（横断＆BOM）、G9（生 Gerber/Drill/BOM/CPL バイナリ＆DFM）を一次資料のみから検疫。
5. **本機固有の Tailoring（明示的 N/A ＆ 重点管理項目）**:
   - **記名規約**: G1 初日から `[<Tag>_]<Prefix><PP><EE>` を全面適用（`N_` 直近タグのみ使用、`K_` ケルビンはシャント不在のため `N/A`）。
   - **`ADX Reducer Pad (NT*)`**: 2 層シンプル PCBA のため原則不要（ただし G3 の `pad_width_audit` で `VBUS` 幹線幅と細パッドの衝突が検出された場合のみ検討・安易な妥協幅は禁止）。
   - **非 BOM 基板パターン（`1×16P` 引き出し列・テストパッド・M3 穴・左 229 穴プロト・DNP 2 点）**: `add_into_bom = false` を機械検証し、BOM/CPL 混入 0 件を保証する（カットジャンパ `SJ` は G0 レビューにより全廃 = 0 個・完全直結）。
   - **左 229 穴プロト聖域**: G5（信号配線）・G6（Bottom GND ベタ）・G7（Top GND ベタ）の全工程で銅箔・配線侵入 **0 件** を維持する。

---

## 2. ディレクトリ構成

```text
QT_Py_Career_CARD/
├── concept.md                   # G0 確定仕様構想書 (v1.0)
├── plan/
│   ├── development_plan.md      # 本計画書
│   └── freeze_ledger.md         # 一元凍結台帳 (SHA-256 / 承認 / 遡及履歴)
├── 0_concept/                   # G0: 部品棚 (parts.sqlite + 一次データシートPDF) / MCP確認 / approval.md
├── 1_architecture/              # G1: PBP親頁マニフェスト / 記名マップ / NetPort & SJ契約 / approval.md
├── 2_pages/                     # G2: Schematic Ranking / S01..SNN 各頁 (sheet.json, PNG, PDF監査) / approval.md
├── 3_nets/                      # G3: 統合ネットリスト / One Net One Rule / パッド幅監査 / 3-Way BOM / approval.md
├── 4_preplace/                  # G4: 8858機構ロック / 協働Pre-Place / ラッツネストPNG / approval.md
├── 5_route/                     # G5: 厳密Net Ranking / 小バッチ協働配線 / 強調PNG / approval.md
├── 6_finish/                    # G6: 電気的フィニッシュ (Bottom基準GND・専用ビア・Total DRC 0) / approval.md
├── 7_total_finish/              # G7: トータル銅箔フィニッシュ (Topベタ・貫通ビア・copper_lock_sha256) / approval.md
├── 8_ux_silk/                   # G8: 銅箔不変下 多角UXレビュー / シルク実装 / 3D目視 / USER_GUIDE / approval.md
├── 9_release/                   # G9: 製造出図 / 独立バイナリ&DFM監査 / フロントプレートSTL / approval.md
├── 10_bringup/                  # G10: (製造後) 実機受入・電気/熱実測・次版FB
├── scripts/                     # 自動生成・検証スクリプト
├── outputs/                     # 中間レポート・視覚証跡・監査引継ぎメモ
└── release_jlcpcb/              # 最終発注パック (Gerber / BOM / CPL / .epro / SHA256SUMS.txt)
```

---

## 3. Gate 別詳細開発計画（`G0` → `G9` ＋ 製造後 `G10`）

### `G0`: コンセプト・環境プリフライト・検証済み部品棚（`0_concept/`）
- **目的**: 推測ゼロの「閉世界」を完成させる（仕様確定＋MCP 疎通＋全実装部品の LCSC 品番・在庫・一次 PDF 固定）。
- **実施タスク**:
  1. `concept.md`（`v1.0`）の確定（**完了**）。
  2. EasyEDA Pro MCP の疎通・API 動作確認（プロジェクト作成・デバイス取得・DRC 実行可否のプリフライト）。
  3. **最重要 6 部品の一次データシート PDF 収集 ＆ 機械・極性照合**（`0_concept/parts_shelf/`）：
     - `DC3-20P` Right-Angle ボックスヘッダ（Top View Pin 1 左下 `(32.57, 45.73)` 極性・幅 `33.0 mm`・上辺 `Y=58` ツライチ実寸・LCSC 在庫）
     - `1×7P` 高さ `3.5 mm` ロープロソケット ＋ 同梱ショートピンヘッダ（嵌合深さ・底突きゼロ・`Z = 10.80 mm` 確認）
     - `1812`（または `1206`）低抵抗 `750 mA〜1.0 A` 保持 SMD PTC（初期抵抗 `≤ 0.15 Ω`・60℃ ディレーティング確認）
     - `SMAJ6.0A` TVS（`V_RWM = 6.0V`・`5.5V` 漏れ電流・クランプ電圧確認）
     - ライトアングル `JST-SH 4P`（`SM04B-SRSS-TB` 互換・Qwiic/STEMMA QT ピン順 `1:GND, 2:3V3, 3:SDA, 4:SCL` の 3D 向き照合）
     - `Adafruit QT Py` 一次回路図＆外形 CAD（内蔵ショットキー確認・ピン座標・USB-C 突出実測）
  4. 汎用受動部品（`1206 22µF`, `0603 10µF`, `0603 LED/R`）の LCSC Basic/常時在庫品番確定 ＆ `parts.sqlite`（または `parts_shelf.json`）凍結。
- **Exit Criteria**: 全候補部品の一次 PDF 完備・極性/高さ照合済・EasyEDA MCP 疎通 OK → **`0_concept/approval.md`**。
- **アンドン条件**: `3.5 mm` ロープロソケットの常時在庫品番が見つからない、`DC3-20P RA` の Pin 1 極性が `8858 v0.2` と反転している、`1812` PTC が 60℃ で 500mA を保持できない。

---

### `G1`: アーキテクチャ契約・PBP 親頁分割・記名規約・SJ 契約（`1_architecture/`）
- **目的**: 回路図に入る前に、頁分割・リファレンス記名・ネット契約・非 BOM 部品（`SJ × 15` / プロト穴）を 100% 固定する。
- **想定 PBP 親頁構成案（G1 で最終確定）**:
  - `S01_BUS_BOX20P`: 20P RA ボックスヘッダ（`CN0101`）＋ `VBUS` 保護ブロック（`F0101`［PTC］, `N_D0101`［TVS］, `N_C0101/02`, `LED0101/R0101`）
  - `S02_QTPY_SLOT`: `QT Py` ソケット（`J0201`, `J0202`）＋ `N_C0201`（`3V3 10µF`）＋ `LED0201/R0201`（`3V3`）＋ `SJ × 13`（Normally-Closed）
  - `S03_FRONT_QT`: フロント `STEMMA QT / Qwiic`（`J0301`）＋ `SJ_QTSDA/SCL`（NC）＋ `R0301/R0302`（I2C PU DNP）
  - `S04_BREAKOUT_16P`: 左プロト真上 `1×16P` 引き出し列（`J0401`：`G, P1..P7, G, P8..P11, 3V, 5V, G`）
  - `S05_MECH_PROTO`: 基板共通機構（`MH0001..04`, `M1..M4`, `TP0501..03`, 左 229 穴プロト配列）
- **Exit Criteria**: PBP マニフェスト・`v1.3` 記名マップ・NetPort 契約・`SJ`/`DNP` 非 BOM 契約 → **`1_architecture/approval.md`**。
- **アンドン条件**: `J0201/J0202` 分割と 3M Parent 則の整理に迷いが生じる、`3V3` が `ADX-BUS` へ漏れうる経路が見つかる。

---

### `G2`: `Schematic Ranking` ＆ 順位付き PBP 回路図・独立 PDF 監査（`2_pages/`）
- **目的**: 高リスク頁から順に 1 頁ずつ厳密作図し、原本 PDF 照合と独立監査を完遂する。
- **着手順（`Schematic Ranking` 案）**:
  - `#01 (Tier S)` `S01_BUS_BOX20P`（20P バス極性・`VBUS` 保護定格が最上位支配力）
  - `#02 (Tier S)` `S02_QTPY_SLOT`（QT Py ピン配列・逆流境界・`SJ × 13`・`3V3` 隔離）
  - `#03 (Tier A)` `S03_FRONT_QT`（Qwiic ピン 1–4 極性・I2C 分離 `SJ`）
  - `#04 (Tier B)` `S04_BREAKOUT_16P`（`1×16P` 配列整合）
  - `#05 (Tier C)` `S05_MECH_PROTO`（機構・テストパッド）
- **Micro Gate（各頁）**: `sheet.json` 静的検証 → EasyEDA 描画 → `schematic.png` 出力 → 単体 ERC/Netlist/BOM 確認 → **Read-Only 独立 PDF 監査（`FAIL = 0`）** → 全頁揃ったところで **EasyEDA Pro 原本を人間レビュー**。
- **Exit Criteria**: 全頁 `FAIL = 0`・全頁 `sheet.json` SHA-256 記録・人間原本レビュー完了 → **`2_pages/approval.md`**。
- **アンドン条件**: 独立 PDF 監査 `FAIL ≥ 1`、同一頁の 2 周目手直し、`SJ`/`DNP` の BOM 混入、ピン番号/極性矛盾。

---

### `G3`: 統合ネットリスト・`One Net, One Rule`・パッド幅監査・BOM 凍結（`3_nets/`）
- **目的**: 全頁を 1 プロジェクトへ統合し、配線ルール・パッド幅整合・BOM を凍結する。
- **実施タスク**:
  1. 統合回路図 ERC/DRC `strictPass = true` 確認。
  2. NetClass 注入（案：`VBUS ≥ 1.00 mm`、`3V3 ≥ 0.40 mm`、`SIGNAL = 0.25 mm`、クリアランス `≥ 0.20 mm`）。
  3. **パッド幅 vs ネット幅の全数事前監査（`pad_width_audit.json`）** — 例外ルール・妥協幅が不要であることを確認。
  4. 電気的 Priority Tier 確定（G4 配置の指針）。
  5. 3-Way BOM 検証（回路図 BOM ＝ 部品棚 ＝ `SJ`/`DNP`/プロト穴 0 リーク）＆ **Read-Only 独立横断監査（`FAIL = 0`）**。
- **Exit Criteria**: 統合 DRC `0`・`net_rules.json`・`pad_width_audit.json`・凍結 BOM・独立監査 `FAIL = 0` → **`3_nets/approval.md`**。

---

### `G4`: 機構ロック ＆ 協働 Pre-Place（`4_preplace/`）
- **目的**: 配線ゼロの 2D 空間で、機構・禁止帯・2 階建て配置・ラッツネスト交差を確定する。
- **実施タスク**:
  1. `8858 v0.2` 外形（`88×58`, `R=4.0`）・M3 穴・標準 8 Prohibited Areas・光学マーカー `M1〜M4` をロック。
  2. 確定座標へ主要機構を配置・人間 GUI `Lock`：
     - `CN0101`（RA ボックスヘッダ `@ (44.0, 47.0)`、上辺ツライチ）
     - `J0201/J0202`（QT Py 3.5mm ソケット `@ Xc=66.0`、USB-C `-1.2 mm`）
     - `J0301`（フロント `STEMMA QT` `@ Xc=51.2, Y=-0.4..4.8`）
     - `J0401`（`1×16P` `@ c=0..15, r=14`）＋ 左 229 穴プロト（`Φ1.25` 28 穴 ＋ `Φ0.91` 201 穴）
  3. 右上 2 階建て配置（`Y=20.8〜28.5` 指逃げ帯部品ゼロ ＋ `Y=29.2〜43.0` 1 階 SMT 保護 `N_` 密着）＋ 裏面 `SJ × 15` 整列。
  4. GND 非表示ラッツネスト PNG 確認 ＆ 未配線 DRC `0`。
- **Exit Criteria**: 全機構・全部品座標 Hard Lock・干渉 0・未配線 DRC `0` → **`4_preplace/approval.md`**。

---

### `G5`: 厳密 `Net Ranking` ＆ 小バッチ協働信号配線（`5_route/`）
- **目的**: 非 GND 全ネットを、空間美観とシグナルインテグリティを保って 100% 配線する。
- **実施タスク**:
  1. G4 確定座標に基づき、同率なしの **厳密 `Net Ranking`（`#01 → #N`）** を確定（`VBUS` 幹線 → `3V3` → `SPI (SCK/MO/MI/CS)` → `I2C (SCL/SDA)` → `UART (TX/RX/DE)` → `AIN/CLK` → LED）。
  2. **3〜5 本の極小バッチ** で AI 先行配線 → 強調 PNG 確認 → 人間 GUI 微調整。
  3. **聖域ルール**：左 229 穴プロト領域への配線侵入 **0 本**。
- **Exit Criteria**: 非 GND 全ネット 100% 接続・非 Conn DRC `0`・左プロト侵入 0 → **`5_route/approval.md`**。
- **アンドン条件**: 不自然な大回り・過剰ビア・狭隘すり抜け・左プロト聖域侵入・2 周目の手直し。

---

### `G6`: 電気的フィニッシュ（`6_finish/`）
- **目的**: **Top GND ベタを張らない透視状態**で、全ネット開通・基準リターン・専用ビアを裸眼検証する。
- **実施タスク**:
  1. Bottom 基準 GND ベタ配置（**右側＋上部 `1×16P`/IDC 帯のみ、左 229 穴プロト領域は厳格 Keepout**）。
  2. 全 SMD GND パッド（`SMAJ6.0A`, `C1/C2/C3`, `LED/R`, `CN_QT` 等）への専用ビア配置。
  3. **全ネット 100% 接続 ＆ Total DRC `0`** 達成・透視 PNG 確認。
- **Exit Criteria**: 全ネット接続 100%・Total DRC `0`・左プロト Keepout 違反 0 → **`6_finish/approval.md`**。

---

### `G7`: トータル銅箔フィニッシュ ＆ 銅箔ハッシュロック（`7_total_finish/`）
- **目的**: 物理・熱・EMC・機械銅バランスを仕上げ、以後の銅箔改変を機械禁止する。
- **実施タスク**:
  1. Top GND ベタ（右側＋上部帯の必要域のみ、**左 229 穴プロト Keepout・QT Py 直下 Keepout 厳守**）。
  2. 外周・信号沿いの表裏貫通スティッチングビア配列（`5〜8 mm` 間隔目安）。
  3. 孤立アイランド・細銅ヒゲ除去、`VBUS` 銅箔幅再確認、Total DRC `0`。
  4. **最終銅箔不変ハッシュ（`copper_lock_sha256`）算出・凍結**。
- **Exit Criteria**: Total DRC `0`・`copper_lock_sha256` 確定・表裏銅箔 PNG 確認 → **`7_total_finish/approval.md`**。

---

### `G8`: 銅箔不変下 UX 多角レビュー・シルク設計・3D 目視・ドキュメント（`8_ux_silk/`）
- **目的**: 銅箔を 1 µm も動かさず、エンドユーザー・FW 開発者の誤操作ゼロと美しい外観を仕上げる。
- **実施タスク**:
  1. **多角 UX レビュー先行実施**：開封初回セットアップ、ショートピン装着ガイド、`ADAFRUIT QT PY ONLY / NO XIAO w/ EXT 24V` 警告の視認性、`1×16P` ピン名（`G, P1..P11, 3V, 5V, G`＋裏面 QT Py ピン名）、`SJ × 15` ラベル、極性マーク、LED 視認性。
  2. [pcb_typography_rules.md](../../../../../docs/ja/pcb_typography_rules.md) 準拠シルク実装（Hero/Asm 仕分け・`Φ7.0` ワッシャ円・`M1〜M4`・裏面 `FAB ID ZONE`）。
  3. **EasyEDA Pro 3D ビュー目視確認**（RA ボックスヘッダ極性・フロント `STEMMA QT` 極性・2 階建てクリアランス・パッド上シルク被り 0）。
  4. `copper_lock_sha256` **完全一致**・Total DRC `0` 再確認。
  5. `8_ux_silk/USER_GUIDE.md` ＆ `adx_qtpy.py` 作成。
- **Exit Criteria**: 銅箔ハッシュ一致・3D 目視 OK・DRC `0`・ガイド完備 → **`8_ux_silk/approval.md`**。

---

### `G9`: 製造出図・独立 Read-Only バイナリ/DFM 監査・発注パック凍結（`9_release/`）
- **目的**: 生の製造バイナリを独立監査し、発注レディの完全パッケージとフロントプレートを凍結する。
- **実施タスク**:
  1. Gerber / Drill / BOM / CPL / `.epro` 一括出力。
  2. 定量製造ゲート検証：銅箔ハッシュ一致、`SJ`/`DNP`/プロト穴の BOM・CPL リーク **0 件**、ドリル径（`Φ3.30 / Φ1.25 / Φ1.10 / Φ1.00 / Φ0.91`）照合、Gerber レンダリング目視確認。
  3. **独立 Read-Only バイナリ/DFM 監査（`9_release/pcb_audit.md`：`FAIL = 0`）**。
  4. `build123d` による `8858` 標準 2 穴フロントプレート（`USB-C` ＋ `STEMMA QT`）＆ 左 7 極端子台開口版の STEP/STL 作成・干渉 `0.0000 mm³` 検証。
  5. `release_jlcpcb/` 確定・`SHA256SUMS.txt` 生成。
- **Exit Criteria**: 独立監査 `FAIL = 0`・全定量ゲート PASS・発注パック＆フロントプレート凍結 → **`9_release/approval.md`**。

---

### `G10`: 実機 Bring-Up・電気/熱実測・次版 FB（`10_bringup/` — 製造後）
- **目的**: 実機で設計仮説をすべて数値検証し、量産・Crowd Supply 投入可否を判定する。
- **検証項目**:
  1. 受入外観検査・無負荷通電・`VBUS` / `3V3` LED 確認。
  2. **Mode A 実測**: PC USB 給電 500 mA 負荷時の `ADX VBUS ≥ 4.5V` 確認（低抵抗 PTC ドロップ実測）。
  3. **Mode B / C 実測**: 24V 絶縁カード自立稼働 ＋ PC 電源 OFF 同時接続時の USB-C 側逆漏れ電流実測。
  4. **熱・無線実測**: 密閉 `8858` 標準筐体での `QT Py ESP32-S3` Wi-Fi 連続通信 ＋ `PTC1` 安定性確認。
  5. **機能・機構実測**: `QT Py RP2040` による `RPR4` PIO デバッグ、フロント `STEMMA QT` センサー動作、2 穴フロントプレート嵌合、内部 `I2C1` 指挿抜性確認。

---

## 4. 進捗トラッカー

- [x] **G0-1**: 仕様構想書 [concept.md](../concept.md)（`v1.2`）＆ 4 ビューマスター設計図同期完了
- [x] **G0-2**: 開発計画書（本書）＆ 一元凍結台帳 [freeze_ledger.md](freeze_ledger.md) 作成
- [x] **G0-3**: EasyEDA Pro MCP 疎通プリフライト（`JLCEDA Pro V4.1.105` 疎通 OK）
- [x] **G0-4**: 検証済み部品棚（全 12 品番在庫 `≥ 8,361`・EasyEDA フットプリント＆極性実測完了 → [g0_preflight_and_shelf.md](../0_concept/g0_preflight_and_shelf.md)）→ **`G0` 承認待ち**
- [ ] **G1**: アーキテクチャ契約・PBP マニフェスト・記名マップ・`SJ` 契約 → **`G1` 凍結**
- [ ] **G2**: `Schematic Ranking`・PBP 回路図・独立 PDF 監査・人間原本レビュー → **`G2` 凍結**
- [ ] **G3**: 統合・`One Net, One Rule`・パッド幅監査・3-Way BOM・独立横断監査 → **`G3` 凍結**
- [ ] **G4**: 8858 機構ロック・協働 Pre-Place・ラッツネスト確認 → **`G4` 凍結**
- [ ] **G5**: 厳密 `Net Ranking`・小バッチ協働信号配線 → **`G5` 凍結**
- [ ] **G6**: 電気的フィニッシュ（Bottom 基準 GND・専用ビア・Total DRC 0）→ **`G6` 凍結**
- [ ] **G7**: トータル銅箔フィニッシュ（Top ベタ・貫通ビア・`copper_lock_sha256`）→ **`G7` 凍結**
- [ ] **G8**: 銅箔不変下 多角 UX レビュー・シルク・3D 目視・ガイド → **`G8` 凍結**
- [ ] **G9**: 製造出図・独立バイナリ/DFM 監査・フロントプレート STL・発注パック凍結 → **`G9` 凍結**
- [ ] **G10**: 実機 Bring-Up・実測検証・総括
