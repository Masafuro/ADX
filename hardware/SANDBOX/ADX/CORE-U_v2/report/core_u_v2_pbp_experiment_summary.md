<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v2 PBP 開発手法実験 総括レポート

**〜 Page-by-Page 回路設計から EasyEDA Pro 実配線・Gerber/CPL 製造データ・独立監査まで一気通貫で完走して見えた「人間 × AI 協働ハードウェア開発の最適解」〜**

- **作成日**: 2026-12-01
- **対象プロジェクト**: `ADX CORE-U v2` サンドボックス実験（`ADX CORE-U rev6` / `ADX-BUS-SPEC-v5.0` / `8858` Form Factor `88.0 × 58.0 mm` / 2 層 `FR4-TG155` 1.6 mm 1oz OSP / 59 部品・30 品番・47 ネット）
- **プロジェクトオーナー / 意思決定者**: `masafuro`（人間マネージャー）
- **位置づけ**: 本サンドボックス実験の最終総括および次世代 PBP 開発手法（v2.1 / v3.0）への提言書
- **関連レポート（シリーズ一覧）**:
  1. Phase 2 PBP 回路図開発レポート: [phase2_pbp_schematic_report.md](phase2_pbp_schematic_report.md)
  2. Reducer Pad R&D レポート: [reducer_pad_rd_report.md](reducer_pad_rd_report.md)
  3. Phase 4 人間 × AI 協働 Pre-Place レポート: [phase4_collaborative_preplace_report.md](phase4_collaborative_preplace_report.md)
  4. 仕様・工程凍結台帳: [freeze_ledger.md](../plan/freeze_ledger.md)
  5. Phase 5 独立 PCB/DFM 監査レポート（Rev 2・`FAIL: 0`）: [pcb_audit.md](../5_route/pcb_audit.md)（Rev 1 アンドン履歴: [pcb_audit_rev1.md](../5_route/pcb_audit_rev1.md)）

---

## 1. 実験の目的と最終到達点（Executive Summary）

本プロジェクト（`hardware/SANDBOX/ADX/CORE-U_v2/`）は、**PBP（Page-by-Page）開発手法**と EasyEDA Pro MCP 自動化を用い、実製品相当のマイコン電源・保護・計測・USB ブリッジ基板（59 部品・47 ネット）を **Phase 1（アーキテクチャ）〜 Phase 5（実配線・ベタ GND・Gerber/CPL 製造データ・独立監査）まで一気通貫で実行し、AI に任せられる領域と人間が担うべき領域の境界線を実証的に見極める** ことを目的とした。

### 全 5 フェーズの実績一覧

| Phase | フォルダ | 主な成果物・到達定量値 | 状態 |
| :-: | :--- | :--- | :-: |
| **Phase 1** | [`1_architecture/`](../1_architecture/) | ブロック分割・電源/保護/計測/通信アーキテクチャ確定・14 頁分割計画 | `Frozen` |
| **Phase 2** | [`2_pages/S01..S14/`](../2_pages/) | **14 / 14 頁** 個別回路図作成・LCSC 実品番紐付け・各頁別コンテキスト独立データシート監査（全頁 `FAIL: 0`）・人間承認凍結 | **`Frozen`** |
| **Phase 3** | [`3_nets/`](../3_nets/) | 14 頁統合（SCH DRC `0`・47/47 ネット一致）・軸 A 命名レビュー（Class-A 解凍 6 頁再承認）・`net_rules.json` 定義＆EasyEDA `pcb_Drc` 注入・3-Way Final BOM 確定（120 枚単価 `\$4.9744`）・独立横断監査 Rev 2 **`PASS WITH NOTES`（`FAIL: 0`）** | **`Frozen`** |
| **Phase 4** | [`4_preplace/`](../4_preplace/) | `4_pcb/` を `4_preplace/`＋`5_route/` へ分割。AI 仮置き → 人間 GUI 微調整＆5 部品 `Lock` → AI `Lock` 尊重 Rev 2 再配置（全 1,711 ペア最小ギャップ `1.04 mm`・配線 `0`・未配線 DRC `0`）・人間承認凍結 | **`Frozen`** |
| **Phase 5** | [`5_route/`](../5_route/) | 局所ファンアウト領域ルール実証（`P5-0`）→ クリティカル 13 ネット先行配線＆人間ゲート ① 承認（`P5-1`）→ 全 47/47 ネット 45° 配線・Top VBUS 銅箔ベタ 3 領域・Bottom ベタ GND・シルク正規化（`P5-2`/`P5-3`）→ **Live EasyEDA PCB DRC `0` 件**・決定論検証 `10/10 PASS`・JLCPCB Gerber（15 種）/ Drill（4×M3 NPTH `Φ3.30 mm`, `0.25 mm` ドリル 0 件）/ CPL（59/59）/ BOM 出力 → Rev 1 独立監査 `FAIL: 3` アンドン発動＆全量是正 → Rev 2 独立再監査 **`PASS WITH NOTES`（`FAIL: 0`, `WARN: 2`）** | **`Audited`** *(実験完走・クローズ対象)* |

---

## 2. 本実験で実証された 4 つの大きな成果（うまくいったこと）

### 2.1 PBP（Page-by-Page）＋ R7 独立監査 ＋ R8 SHA-256 鮮度管理の圧倒的信頼性
- 回路図を「親 IC 1 点＋付随受動部品」の 14 頁に分解し、**作成 AI とは別コンテキストの Read-Only 監査サブエージェントがデータシート一次情報と生 JSON/Gerber を敵対的に照合する仕組み（R7）** が極めて有効に機能した。
- 実際、Phase 3 では `AUD-12`（`U101` HotRod VQFN-10 に中央 GND EP は存在せず VBUS バーである事実、および `U301.21` EP ビアの `±0.42 mm` 制約）と `AUD-13`（BOM 数量ティア計算バグ）を事前検出し、Phase 5 でも Rev 1 監査が作成者側の見落とし 3 件（`U101.5/6` 細線ネック、USB 差動実 P2P スキュー `3.32 mm`、L2 `12.73 mm` 長尺ジャンパ）を正確に炙り出した。
- 全 14 頁 `sheet.json` の SHA-256 を Phase 2 → 3 → 4 → 5 まで機械照合（R8）したことで、工程間のサイレント不整合（`[STALE]`）を完全に排除できた。

### 2.2 Phase 4（`4_preplace/`）における「人間 × AI 協働 Pre-Place」の確立
- 配線工程に入る前に「銅箔ゼロ・機構ロック＋荒配置＋青い線（ラッツネスト）」を独立ゲートとして切り出した判断が大成功だった。
- **「AI が全 59 部品の寸法・回転交差数（57→20 交差）・全 1,711 ペア干渉を定量処理 → 人間が GUI 上で V カット面付け安全・鏡像対称を直感調整して 5 部品を `Lock` → AI が `Lock` を機械読取して非ロック部品のみ再配置＆DRC 0 検証 → 人間が承認」** という協働ループは、手戻りの少なさと納得感の両面で非常に完成度が高かった。

### 2.3 Phase 3 の課題から浮上した「One Net, One Rule」と「Reducer Pad」の必要性
- 今回 `VBUS_EFUSE` が「`1.50 mm` の 2A 主幹線」と「`U201.4`（SC-70-6）へ入る `0.20 mm` の 4 端子ケルビン計測線」を同一ネット名で共有していたため、`net_rules.json` 上で `POWER_2A` の `min_width` を `0.20 mm` まで下げざるを得ず、**CAD の DRC だけでは「2A 幹線が誤って細線化される事故」を自動防止できない** 構造的弱点が露呈した（実際 Phase 5 Rev 1 で `U101.5/6` の `0.30 mm` 細線ネックとして顕在化し、別スクリプト＋独立監査で初めて検出された）。
- これを解決する **「One Net, One Rule（1 ネットには 1 つの物理ルールのみを割り当て、太線と細線の境界には Reducer Pad / Net-Tie を置いてネットを分離する）」** の方針と、その実装検証（[reducer_pad_rd_report.md](reducer_pad_rd_report.md)）は、次世代 PBP における最重要の技術課題として明確化された。

### 2.4 AI による「PCB 完了後の自動検証・独立監査・製造データ精査」の実用性
- EasyEDA Pro のライブ PCB DRC に加え、Python による決定論検証（[verify_pcb_rules.py](../scripts/verify_pcb_rules.py)）および Gerber（`.GTL`/`.GBL`/`.GTS`/`.GBS`/`.GTO`/`.GKO`）・Drill（`.DRL`）・CPL・BOM の生バイナリ直接パース監査は、人間の目視レビューでは見落としやすい以下を漏れなく検知できた：
  - `getPickAndPlaceFile` が `.csv` 拡張子名でも実体は `.xlsx` である罠の即時検知・JLCPCB UTF-8 CSV 変換
  - `0.25 mm` マイクロドリル 2 穴（JLCPCB 2 層標準無料枠外）の検知と `0.30 mm` 統一による解消
  - `.GTO` シルク vs `.GTS` レジスト開口の全ストローク交差検査・180° 逆転文字の全数抽出
  - 連結 L2 ジャンパ長（`< 5.0 mm`）および保護 IC 直下の L2 侵入検査

---

## 3. 本実験で見えた明確な限界（Phase 5 実配線における壁）

一方で、Phase 5（`5_route/`）を AI（LLM）主導で完走させたからこそ、**「現状の LLM に PCB 実配線そのものを全面委託すべきでない理由」** も鮮明になった。

1. **探索空間が広すぎる（2D 連続空間 × 多層 × 交差トポロジー × 複合 DRC の組み合わせ爆発）**
   - LLM には CAD の Push-and-Shove（既存配線を視覚的に押し退けながら最適経路を掴む）直感がなく、座標を暗算してスクリプトで投入 → DRC エラーを見て微修正、という粗いバッチ試行錯誤にならざるを得ない。
2. **「DRC 0 件」という局所最適解への逃げ込み**
   - 探索空間が広いため、制約をギリギリ満たすだけの歪な解（`U101` 細線ネック、過剰トロンボーンによる実 P2P スキュー悪化、L2 長尺スリット群）に収束しやすい。今回、独立監査 Rev 1 のアンドンによって最終品質は引き上げられたが、探索コストと手戻りが大きい。
3. **基板密度に対するスケーラビリティの壁**
   - 今回の `88 × 58 mm` / 59 部品 / 2 層は「密度に余裕があり、かつ Phase 4 で人間と配置を整えていた」ため成立した上限付近であり、高密度 4 層・BGA・150 部品超では LLM 直接座標入力方式は破綻する。
4. **CAD API 固有の非公開挙動（ノイズ）**
   - `setDocumentSource()` による Region Rule の `Safe Spacing` 初期化、`pcb_PrimitiveVia.create` 直後の接続グラフ未更新など、CAD ツール固有の癖が配線探索の難易度をさらに押し上げる。

---

## 4. 次世代 PBP 開発フロー提言（人間 × AI バトンタッチモデル）

以上の全実証結果から、今後のハードウェア開発（PBP 次世代標準）では **「AI に実配線探索を無理にやらせるのではなく、配置までを協働し、実配線は人間へバトンタッチし、配線完了後の厳格レビューと製造データ検証を再び AI へバトンタッチする」** フローを標準形とするのが最も生産性・品質・納得感が高いという結論に至った。

```mermaid
flowchart TD
    P1["Phase 1: アーキテクチャ & 頁分割\n(人間 × AI 合意)"]
    P2["Phase 2: PBP 回路図設計\n(AI 作成 + 独立データシート監査 + 1頁ごと人間凍結)"]
    P3["Phase 3: 統合・ネットレビュー・ルール設計\n★ One Net, One Rule + Reducer Pad 実用化\n(AI ルール注入・BOM ロック + 独立横断監査 + 人間凍結)"]
    P4["Phase 4: Pre-Place (配線ゼロ)\n★ 人間 × AI 協働配置\n(AI 仮置き → 人間 GUI 調整 & Lock → AI Lock 尊重再配置 → 人間凍結)"]
    P5H["Phase 5A: PCB 実配線・ビア・ベタ GND・シルク仕上げ\n★ 【人間へバトンタッチ】\n(Push-and-Shove・空間直感・審美判断で高品質配線)"]
    P5A["Phase 5B: PCB 完了レビュー・独立監査・製造データ検証\n★ 【AI へバトンタッチ】\n(Live DRC 0 / 決定論チェック / Gerber・Drill・CPL バイナリ解析 / 独立敵対的監査)"]
    P6["最終人間検収 & 製造発注\n(approval.md 凍結 → JLCPCB 出図)"]

    P1 --> P2 --> P3 --> P4 --> P5H --> P5A --> P6
    P5A -. "FAIL 検出時 (アンドン)" .-> P5H
```

### 各工程の責任分界（次世代 PBP 標準）

| 工程 | 主担当 | 補助 / ゲート | 狙い・必須要件 |
| :--- | :---: | :---: | :--- |
| **Phase 1〜2（回路図）** | **AI** | 人間（各頁承認）＋ 別 AI（独立監査） | データシート一次情報への厳格準拠と R8 SHA-256 凍結 |
| **Phase 3（ネット・ルール）** | **AI** | 人間（承認）＋ 別 AI（横断監査） | **One Net, One Rule** ＋ **Reducer Pad 実用化** により、CAD の DRC だけで幹線細線化を 100% 機械防止できる基盤を構築 |
| **Phase 4（`4_preplace`）** | **人間 × AI 協働** | EasyEDA `Lock` 機構・未配線 DRC `0` | 機械寸法・対称性・V カットは人間、全ペア干渉・交差最小化・`TOPO` 準拠は AI が担い、配線前の最適土台を確定 |
| **Phase 5A（実配線・ベタ・ビア）** | **人間** | Phase 3 注入済み CAD ルール（リアルタイム DRC） | 探索空間の広い 2D 連続空間配線・ビア・GND ベタ・シルク配置を人間の直感と Push-and-Shove で一気に仕上げる |
| **Phase 5B（PCB 監査・出図検証）** | **AI** | 別コンテキスト独立監査 → 人間最終承認 | 人間の作業完了後に AI が Live DRC・`TOPO`/`AUD-12`/`8858`・Gerber/Drill/CPL/BOM バイナリを徹底監査し、見落としゼロで製造承認へ渡す |

---

## 5. 次回プロジェクトに向けた具体アクションアイテム（宿題リスト）

1. **Reducer Pad（Net-Tie）の EasyEDA Pro 実用化完了**
   - [reducer_pad_rd_report.md](reducer_pad_rd_report.md) の知見をベースに、EasyEDA Pro で DRC エラー `0` かつ BOM 非計上（または仮想部品扱い）で使える標準 Reducer Pad ライブラリを確立し、**One Net, One Rule** をルールブック（`PBP_development_rules.md`）へ昇格する。
2. **「人間配線 → AI レビュー」用ユニバーサル監査スクリプトの汎用化**
   - 今回作成した [verify_pcb_rules.py](../scripts/verify_pcb_rules.py) および独立監査プロンプト（Gerber `.GTL`/`.GBL`/`.GTS`/`.GBS`/`.GTO`/`.GKO`/`.DRL` 直接パース、L2 ジャンパ長・保護 IC 直下侵入・ビアテンティング・ドリル径・シルク重畳・CPL/BOM 突合）を、任意基板で即座に実行できる共通監査ツールへ整備する。
3. **Phase 5 の 2 分割（`5a_route_human` / `5b_pcb_audit` または 5 工程内ゲート化）の規約反映**
   - 次期 `PBP_development_rules.md`（v3.0 候補）にて、Phase 4 凍結後に人間へバトンタッチし、完了後に AI 独立レビューへバトンを戻すハンドオフ手順（入出力チェックリスト・アンドン条件）を正式定義する。

---

*本レポートをもって、`ADX CORE-U v2` サンドボックス実験（Phase 1〜5）の技術総括とする。*
