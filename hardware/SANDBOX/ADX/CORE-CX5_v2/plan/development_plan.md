<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-CX5 v2 開発計画書（ANDON 開発 v0.5：G0〜G9 一貫段取り）

- **版数**: v1.0（初期環境構築）
- **作成日**: 2026-12-20
- **対象プロジェクト**: `hardware/SANDBOX/ADX/CORE-CX5_v2/`
- **正本コンセプト書**: [`hardware/CORE-CX5/rev2/concept.md`](../../../../CORE-CX5/rev2/concept.md)
- **上位開発フレームワーク（SSOT）**:
  - 基礎理論編：[ANDON_DEVELOPMENT_FOUNDATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_FOUNDATION.md)
  - 回路製品応用編：[ANDON_DEVELOPMENT_PCB_APPLICATION.md](../../../../../memo/REPORT/development/ANDON_DEVELOPMENT_PCB_APPLICATION.md)（**v0.5**）
- **現場実務規約・ガイド（アーカイブ正本参照）**:
  - 現場規約：[`pbp_rules.md`](../../../../archive/memo/pbp/pbp_rules.md)
  - 意味的記名規約：[`pbp_naming_convention.md`](../../../../archive/memo/pbp/pbp_naming_convention.md)（`[<Tag>_]<Prefix><PP><EE>`）
  - 独立監査プレイブック：[`pbp_audit_playbook.md`](../../../../archive/memo/pbp/pbp_audit_playbook.md)
  - EasyEDA Pro ガイド：[`pbp_easyeda_guide.md`](../../../../archive/memo/pbp/pbp_easyeda_guide.md)
- **適用プロファイル**: **`Full PCBA`（JLCPCB 経済型 SMT / Basic パーツ優先 / 民生グレード）**

---

## 1. 開発ゴール

1. **爆安・高入手性の再実証**：`CH32X035G8U6`（`C7437027`）＋水晶レス＋`SY6280AAAC`（`C207620`）＋`ME6211C33M5G-N`（`C82942`）＋民生パーツで、旧 `rev1` 試算（100 枚時 `\$2.69/枚` 送料込）と同等以下を目指す。
2. **`8858 Form Factor v0.2` × `ADX-BUS-SPEC-v5.0` 準拠**：四隅 `R = 4.0 mm`、Right-Angle Box Header `C9144`（`(44.0, 47.0) mm`, `C221002` とピン座標完全一致）、`P01`〜`P11` 全開放（`SWDIO`/`SWCLK` はオンボード `1×4P` ヘッダ `C2905435` へ分離）で標準スロットイン筐体へ適合させる。
3. **PC 逆流リスク物理ゼロ ＋ `5V / 2A` 堅持**：`USB-COM` (16P) の `VBUS` は本体電源から完全絶縁し `USBLC6 Pin 5`＋`100nF` のみ接続、`USB-POW` (6P) から `5V / 2A` を供給するデュアル Type-C 構成を完遂する。
4. **ANDON v0.5 フルパイプライン完走**：G0（部品棚）→ G1（記名＆`NT*` 契約）→ G2（**`Schematic Ranking` `#01→#N`**＋独立 PDF 監査）→ G3（パッド幅事前監査）→ G4（協働配置）→ G5（`Net Ranking` 小バッチ配線）→ G6（電気開通）→ G7（トータル銅箔ロック）→ G8（UX・シルク）→ G9（製造出図・独立バイナリ監査）を最初から 1 本のレールで完走する。

---

## 2. 標準プロジェクトディレクトリ構造

```text
hardware/SANDBOX/ADX/CORE-CX5_v2/
├── concept.md               # [G0] 正本コンセプト参照ハブ
├── plan/                    # [G0〜全工程] 開発計画・freeze_ledger.md・G0 プリフライトレポート
├── parts_db/                # [G0] 検証済み部品棚（parts.sqlite ＋ datasheets/ 一次 PDF）
├── 1_architecture/          # [G1] 全体契約・3M 親頁マニフェスト・記名・NT* マップ・approval.md
├── 2_pages/                 # [G2] Schematic Ranking・PBP 回路図（S01_*/..）・独立 PDF 監査・approval.md
├── 3_nets/                  # [G3] 統合 SCH・One Net One Rule・パッド幅監査・BOM・横断監査・approval.md
├── 4_preplace/              # [G4] 8858 v0.2 禁止帯・協働 Pre-Place・approval.md
├── 5_route/                 # [G5] 厳密 Net Ranking・小バッチ協働配線・NT* 同期・approval.md
├── 6_finish/                # [G6] 電気的フィニッシュ（Bottom基準GND・専用ビア・Total DRC 0）・approval.md
├── 7_total_finish/          # [G7] トータル銅箔フィニッシュ（Topベタ・貫通ビア・熱/EMC・ハッシュロック）・approval.md
├── 8_ux_silk/               # [G8] 多角 UX レビュー・4 段階タイポグラフィ シルク実装・ガイド・approval.md
├── 9_release/               # [G9] 製造出図・verify_reducer_pads・定量ゲート・独立バイナリ監査・approval.md
├── release_jlcpcb/          # [G9 最終成果] JLCPCB PCBA 発注パッケージ（Gerber+BOM+CPL+.epro+SHA256SUMS）
├── scripts/                 # ボード固有宣言・作図/検証スクリプト
├── report/                  # 振り返り・コスト試算・総括レポート
└── outputs/                 # 作業中キャッシュ専用（approval.md からは参照しない）
```

---

## 3. Gate 別実行計画（G0 〜 G9 ＋ 製造後 G10）

| Gate | フォルダ | 主な成果物・実施内容 | 主なアンドン / 確認事項 |
| :-: | :--- | :--- | :--- |
| **G0** | `plan/`, `parts_db/` | 正本コンセプト確定、部品棚 **21+ 品番**（`C9144`・`C2905435`・`SY6280AAAC`・`ME6211`・`C720474`×2 等）＋原本 PDF＋EasyEDA 実測完備、`plan/approval.md` 凍結 | 部品在庫不足、データシート定格不備 |
| **G1** | `1_architecture/` | 3M 親頁マニフェスト（`CH32X035`, `USB-COM 16P`, `USB-POW 6P`, `SY6280AAAC`, `ME6211`, `C9144`, `USBLC6`, `SDI 1×4P`, `SW`/`LED` 等）、記名規約 `[<Tag>_]<Prefix><PP><EE>`、初期 `NT*` マップ | 親頁肥大、`VBUS` 2A 幹線と支線の未分離、記名重複 |
| **G2** | `2_pages/` | **`Schematic Ranking`（同率なし `#01→#N`・Tier S/A/B/C）確定** → Tier S（MCU / 電源スイッチ / USB-COM / LDO）から原本 PDF 精査＆PBP 生成 → 毎頁独立 PDF 監査 → バッチ人間検収 | 極性/ピン矛盾、上位 Tier でのトポロジ破綻、同一頁 2 周目手直し、`NT*` BOM 混入 |
| **G3** | `3_nets/` | 統合 SCH DRC `0`、`One Net, One Rule`、`pad_width_audit.json`（`NT*` 漏れ事前摘出）、電気的 Priority Tier、3-Way BOM、独立横断監査 | 妥協幅要求、細幅パッドへの太線直結、v5.0 ピンずれ |
| **G4** | `4_preplace/` | `8858 v0.2` 外形（`R=4.0`, `C221002` at `(44.0, 47.0)`, 前面 Type-C `+1.0〜+1.5 mm`）・禁止帯ロック・AI 仮置き ⇄ 人間 GUI `Lock` | 前面 `66.0 mm` 干渉、M3 座面侵入、`N_` 直近距離違反、QFN EPAD 放熱不足 |
| **G5** | `5_route/` | 同率なし Net Ranking（`#01→#N`）・小バッチ協働配線（高コントラスト PNG）・`NT*` 同期 | 複雑化アンドン（過剰ビア・大回り・リターン分断・USB 差動不整合） |
| **G6** | `6_finish/` | 電気的フィニッシュ：Bottom 基準 GND ベタ・全 SMD GND 専用ビア・`SY6280AAAC` 放熱＆QFN EPAD サーマルビア・`NT*` 再同期・Total DRC `0` | 未接続、ビア共有、EPAD 接続不足 |
| **G7** | `7_total_finish/` | トータル銅箔フィニッシュ：Top GND ベタ適用/除外域・スティッチングビア・表裏銅バランス・`copper_lock_sha256` 確定 | 細銅ヒゲ、アンテナ化、貫通ビア不足、DRC `> 0` |
| **G8** | `8_ux_silk/` | 多角 UX レビュー（`BOOT`/`POW_SW`/`USB-POW`/`USB-COM` 誤認防止・`3.3V ONLY` 警告・`ADX-BUS v5.0` 表記・90° ピン表）・4 段階タイポグラフィシルク・`USER_GUIDE.md` | 銅箔ハッシュ変化、シルク被り、誤挿リスク |
| **G9** | `9_release/` | Gerber / Drill / BOM / CPL / `.epro` 出力、定量製造ゲート、Read-Only 独立バイナリ/DFM 監査、`release_jlcpcb/` 凍結、**JLCPCB PCBA 原価再試算** | `NT*` 混入/未橋接、銅箔ハッシュ不一致、監査 `FAIL` |
| **G10** | `report/`（製造後） | 実基板受入・`5V/2A` 連続熱試験・USB/UF2/ROM ISP/SDI・`ADX-BUS v5.0` CARD 結合検証・次版フィードバック | 実測乖離、USB 認識不良、温度上昇過大 |

---

## 4. 利用する共通ツール・ライブラリ

- **部品棚 CLI**: [`../CORE-U/tools/parts_db.py`](../../CORE-U/tools/parts_db.py)（`jlcpcb_part_fetch.py`, `probe_easyeda_part.mjs` 同梱）
- **Reducer Pad ライブラリ**: [`hardware/library/reducer_pad/easyeda/adx_reducer_pad.elibz`](../../../../library/reducer_pad/easyeda/adx_reducer_pad.elibz)
- **8858 v0.2 リファレンス**: [`hardware/CARD/Reference/v1/`](../../../../CARD/Reference/v1/plan.md)
- **EasyEDA Pro MCP Bridge**: `http://127.0.0.1:3030/mcp`（診断: `bash agent/easyeda/ubuntu/check_bridge.sh`）

---

## 5. 進捗トラッカー（G0 → G9）

- [x] **G0**：環境プリフライト・仕様全項目確定・`parts.sqlite` 構築＆原本 PDF・EasyEDA 実測完備 → `plan/approval.md` 凍結
- [ ] **G1**：`1_architecture/` 全体契約・3M 親頁マニフェスト・初期記名規約・`NT*` マップ → `1_architecture/approval.md`
- [ ] **G2**：`2_pages/` `Schematic Ranking`・PBP 生成・毎頁独立 PDF 監査・バッチ検収 → `2_pages/approval.md`
- [ ] **G3**：`3_nets/` 統合・`One Net, One Rule`・パッド幅事前監査・BOM ロック・横断監査 → `3_nets/approval.md`
- [ ] **G4**：`4_preplace/` `8858 v0.2` 禁止帯・協働 Pre-Place → `4_preplace/approval.md`
- [ ] **G5**：`5_route/` 厳密 Net Ranking・小バッチ協働配線・`NT*` 同期 → `5_route/approval.md`
- [ ] **G6**：`6_finish/` 電気的フィニッシュ・Total DRC `0` → `6_finish/approval.md`
- [ ] **G7**：`7_total_finish/` トータル銅箔フィニッシュ・`copper_lock_sha256` 確定 → `7_total_finish/approval.md`
- [ ] **G8**：`8_ux_silk/` 多角 UX レビュー・シルク実装・ガイド作成 → `8_ux_silk/approval.md`
- [ ] **G9**：`9_release/` 製造出図・独立バイナリ監査・`release_jlcpcb/` 確定 → `9_release/approval.md`
- [ ] **Post (G10)**：実機 Bring-Up・`5V/2A` 実測・総括レポート
