<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Phase 4（`4_preplace/`）人間 × AI 協働 Pre-Place 開発レポート

**〜「AI 仮置き → 人間が GUI で微調整＆`Lock` → AI が `Lock` 尊重で再配置・定量検証 → 人間が Approval」協働パターンの確立と実証 〜**

- **作成日**: 2026-12-01
- **対象プロジェクト**: `ADX CORE-U v2`（`Sandbox_ADX_CORE_U_v2_INTEGRATED.eprj3` / `8858` Form Factor `88.0 × 58.0 mm` / 2 層 1oz OSP / 全 59 部品・47 ネット）
- **承認・意思決定者**: `masafuro`（人間マネージャー）
- **対象工程ステータス**: Phase 4 (`4_preplace/`) **`Frozen`**（[approval.md](../4_preplace/approval.md) / `2026/12/01 12:32`）
- **関連ドキュメント**:
  - Phase 2 PBP 開発レポート: [phase2_pbp_schematic_report.md](phase2_pbp_schematic_report.md)
  - Reducer Pad R&D レポート: [reducer_pad_rd_report.md](reducer_pad_rd_report.md)
  - Phase 4 規約・アンドン原則: [4_preplace/README.md](../4_preplace/README.md)
  - 凍結台帳: [freeze_ledger.md](../plan/freeze_ledger.md)

---

## 1. 背景と設計思想：なぜ「`4_preplace/`（配線ゼロ・荒配置＋青い線）」を切り出したか

当初、Phase 3（`3_nets/` ネットレビュー＆ルール注入）の次工程は `4_pcb/` として「外形定義・配置・配線・ベタ塗り・DRC・Gerber 出力」を一括で進める予約枠であった。しかし Phase 4 着手前の検討において、人間マネージャー（`masafuro`）との対話から以下の本質的課題と解決策が導き出された。

1. **「PCB 設計の 8〜9 割は配置と青い線（ラッツネスト）で決まる」**
   - 銅箔を引き始めてからコネクタ位置や主要 IC の回転角に違和感が出ると、配線の全面やり直し（最大の手戻り）になる。
   - まず **配線ゼロ（銅箔トラック 0・ビア 0）** の状態で、外形・機構位置とラッツネスト（飛線）の流れだけを人間と AI で合意すべきである。
2. **「一般 SMD の完全座標凍結」は物理と喧嘩する → `Pre-Place` という概念の確立**
   - 配線工程（Phase 5 `5_route/`）では「抵抗を `0.8 mm` ずらせばビアが 1 個減る」といった微調整が必然的に発生する。全 59 部品を 0.1 mm 単位で硬直凍結するのは実務上無理がある。
   - そこで Phase 4 を **`4_preplace/`（Pre-Place：機構ロック＋荒配置・青い線合意）**、Phase 5 を **`5_route/`（実配線・一般 SMD 微調整・ベタ GND・DRC 0・製造データ凍結）** へ分割し、**ロックする対象を「機構・外部 I/O・全体ゾーニング」と「一般 SMD の荒配置」の 2 層** に整理した。
3. **アンドン即停止原則の事前明文化**
   - 作業着手前に [4_preplace/README.md](../4_preplace/README.md) へ Phase 4 固有のアンドン発動条件 6 項目（①8858 機構・キープアウト違反、②未配線 PCB DRC 違反・`CN301` Pin 1 反転、③R8 `[STALE]`・Phase 3 ルール消失、④配線チャネル不足、⑤`TOPO-01..07`/`AUD-12` 違反、⑥配線への無断逸脱）を明文化したうえで開始した。

---

## 2. 確立した 4 ステップ協働ワークフロー

本フェーズを通じて、EasyEDA Pro を媒介とした **人間と AI の強みを最大限に噛み合わせる 4 ステップ協働サイクル** が実証された。

```mermaid
flowchart LR
    S1["1. AI 初回仮置き\n(8858外形+M3+全59部品)\n回転総当り・TOPO反映\n青い線PNG出力"] --> S2["2. 人間がGUIで\n直感微調整 & Lock\n(メカ/対称/Vカット判断)"]
    S2 --> S3["3. AIがLockを機械読取\nLock厳守でアンロック側再配置\n全1,711ペア干渉0 & DRC 0検証"]
    S3 --> S4["4. 人間が実画面 &\n色分けラッツネスト確認\n4_preplace/approval.md 承認"]
    S3 -. "追加調整したい場合" .-> S2
```

### 人間と AI の最適な役割分担

| 担当 | 圧倒的に得意な領域（本セッションでの実例） |
| :--- | :--- |
| **AI（自動化・定量・網羅）** | ・全 59 部品・222 パッドの実寸法・原点の自動計測（`footprint_metrics.json`）<br>・`U301 (ATtiny1616)` 4 回転の交差数総当り評価（57 交差 → **20 交差**へ 65% 削減）<br>・`TOPO-01..07`（ケルビン対称、ESD 直列、eFuse 幹線順、`U101` HotRod VBUS 開放）の漏れなき初期配置<br>・全 `59×58/2 = 1,711` 部品ペアのリアルタイム干渉検査（`D101↔R102 = 0.39 mm` 即検出 → 全ペア `≥ 1.04 mm` 解消）<br>・`GND` 飛線を隠した 46 ネット色分けラッツネスト図＆3 ブロック拡大図の自動レンダリング<br>・EasyEDA ライブ未配線 PCB DRC 0 件・Phase 3 ルール 100% 保全の機械保証 |
| **人間（メカ・審美・実製造直感）** | ・`J101`/`J401` が基板端 `Y=0` から `-0.60 mm` 突出していた点に対し、**8858 2×3 ストレート V カット面付け** を見据えて基板内側（`Y=+0.88 / +1.59 mm`）へ直感的に引き込み修正<br>・`LED501 (37.50, 4.50)` / `LED502 (50.50, 4.50)` を基板中心 `X=44.0` に対し **`±6.50 mm` の完全鏡像対称** へ整列<br>・EasyEDA Pro 標準の **`Lock` ボタン** を使い、「動かしてほしくない基準部品 5 点」を直接 CAD 上で宣言 |

---

## 3. 実際の実施ログと定量推移（Rev 1 → 人間 GUI 調整＆Lock → Rev 2）

### 3.1 Step 1：AI による初回仮置き（Rev 1）
1. **`scripts/inspect_pcb_footprints.mjs`** で EasyEDA Pro 統合 PCB 上の全 59 部品・222 パッドのローカル座標とメーカー原典図面（`C9039`, `C52711237`, `C36936538`）を照合。
   - `CN301` (`rot=0`) が `8858_formfactor.md` §4.1（Pin 1 左下・`VBUS` Pins 17–20 右）と 100% 一致することを確認。
   - `U101` (`TPS259470A` HotRod VQFN-10) は `rot=0` で `Pin 5/6` の VBUS サーマルバーが上下開放になることを実測で確認（`rot=90` にすると左右信号ピンが銅箔入口を塞ぐ罠を回避）。
2. **`scripts/generate_preplace_plan.py` ＆ `scripts/apply_preplace.mjs`** で 8858 外形（`88.0 × 58.0 mm`）、四隅 M3 NPTH（`Φ3.30 mm`）、全 59 部品を配置し、未配線 PCB DRC **`0` 件** を確認。
3. **`scripts/render_ratsnest_views.py`** で EasyEDA 実画面全体図（`preplace_full.png`）に加え、蜘蛛の巣になりやすい `GND` 飛線を非表示にした **46 ネット色分けラッツネスト図（`preplace_ratsnest_sig.png`）** と **3 ブロック拡大図（`preplace_zoom_blocks.png`）** を出力。

### 3.2 Step 2：人間による EasyEDA Pro GUI 微調整 ＆ 5 点 `Lock`
`masafuro` が EasyEDA Pro GUI 上で以下を実施し、AI 側の **`scripts/sync_preplace_from_gui.mjs`** がアクティブな GUI セッションから約 2 秒で全差分・`Lock` 状態を `0.001 mm` 精度で検知した。

- **人間が `Lock` した基準部品（5 点）**：
  - **`CN301`**: `(44.00, 51.00) mm, rot=0`（8858 規格中央）
  - **`J401`** (`USB-COM`): `(24.00, 6.57) mm, rot=0`（`44.0 - 20.0 mm` / 前面 `Y = +1.59 mm` V カット内側収容）
  - **`J101`** (`USB-POW`): `(64.00, 5.50) mm, rot=0`（`44.0 + 20.0 mm` / 前面 `Y = +0.88 mm` V カット内側収容）
  - **`LED501`** (`LED_SYS`): `(37.50, 4.50) mm, rot=0`（`44.0 - 6.50 mm`）
  - **`LED502`** (`LED_MCU`): `(50.50, 4.50) mm, rot=0`（`44.0 + 6.50 mm`、完全鏡像対称・`13.0 mm` ピッチ）
- **AI が即時検出した要整理ポイント**：
  - `J101`/`R102` が `+2 mm` 上へ動いた影響で **`D101 ↔ R102` のパッド間ギャップが `0.39 mm`（`TIGHT`）** へ接近。
  - `U401` の `+2 mm` 移動に伴い、`U401 Pin 5` デカップリング `C401` および `U402`・`C402` の追従整列が必要。

### 3.3 Step 3：AI による `Lock` 尊重 Rev 2 再配置 ＆ 定量検証
**`scripts/apply_preplace_respect_locks.mjs`** により、EasyEDA Pro 側の `locked === true` 属性をリアルタイム確認したうえで **5 点のロック部品を厳密スキップ（移動 `0.000 mm`）** し、アンロック側 54 部品のみを GUI 上へ直接反映・保存した。

| 指標 | Rev 1（AI 初回） | 人間 GUI 微調整直後 | **Rev 2（Lock 尊重再配置・凍結版）** |
| :--- | :---: | :---: | :---: |
| **人間 `Lock` 部品（不動保証）** | 0 点 | 5 点 | **5 点 100% 維持（移動 `0.000 mm`）** |
| **Type-C 前面端 vs `Y=0`（V カット）** | `-0.60 mm`（突出） | `+0.88 / +1.59 mm`（内側） | **`+0.88 / +1.59 mm`（V カット完全安全）** |
| **LED 対称性（中心 `X=44.0` 基準）** | `40.5 / 50.5`（非対称） | `37.5 / 50.5`（`±6.5` 対称） | **`37.5 / 50.5`（完全鏡像対称・`Y=4.50`）** |
| **全 1,711 ペア最小パッド外形ギャップ** | `0.69 mm` (`U402↔C404`) | `0.39 mm` (`D101↔R102`) | **`1.04 mm` (`R404↔R508`) — 余裕大幅改善** |
| **`USB_COM D+/D-` 平均ラッツネスト長** | `13.5 mm` | `~12.5 mm` | **`12.5 mm`（`< 25 mm` 規格・無交差）** |
| **配線ゼロ（Tracks / Vias）** | `0 / 0` | `0 / 0` | **`0 / 0`（Phase 4 スコープ厳守）** |
| **Phase 3 ルール保全（NetClass / DiffPair）** | `7/7`, `1/1` | `7/7`, `1/1` | **`7/7`, `1/1`（100% 維持）** |
| **EasyEDA ライブ未配線 PCB DRC** | **`0` 件** | — | **`0` 件（非 Connection エラー 0）** |

### 3.4 Step 4：人間による最終確認 ＆ 凍結承認
Rev 2 反映後の EasyEDA Pro 実画面および色分けラッツネスト図（[preplace_ratsnest_sig.png](../4_preplace/preplace_ratsnest_sig.png)・[preplace_zoom_blocks.png](../4_preplace/preplace_zoom_blocks.png)）を人間が確認し、[4_preplace/approval.md](../4_preplace/approval.md)（`masafuro` / `2026/12/01 12:32`）をもって Phase 4 を **`Frozen`** へ確定した。

---

## 4. EasyEDA Pro 協働自動化で得られた実践的技術知見

今回の往復実験を通じて、EasyEDA Pro（V4.1.105）と AI が安全に協働するための重要な技術仕様 4 点を実証した：

1. **GUI `origin: "user"` セッションのリアルタイム読み書き条件**
   - 人間が開いている GUI セッション（`origin: "user"`）上で **PCB タブ（`documentType: 3`）がアクティブ** であれば、AI は画面のズーム／パンを一切乱さずに `pcb_PrimitiveComponent.getAll()`・`modify()`・`pcb_Document.save()`・`pcb_Drc.check()` を **2〜4 秒でリアルタイム実行** できる。
   - 一方、別タブ（回路図等）がアクティブな場合は `getAll()` が空になるため、その際は保存済ディスクを隔離 CLI セッションで読み取るフォールバックが有効。
2. **同一プロジェクトの二重オープン排他ロック（要注意事項）**
   - 人間が GUI でプロジェクトを開いている最中に、AI が別 CLI セッションで同一 `projectUuid` を開こうとすると EasyEDA 内部の排他ロックと衝突し例外が出る（`Cannot destructure property 'message'`）。
   - **教訓**：GUI 協働モード中は **「同一 GUI セッション内でアンロック部品更新 → 保存 → そのまま同一セッション内で DRC ＆ リードバック完結（絶対 close しない・絶対 zoom 変更しない）」** とすることで、排他衝突ゼロ・GUI とディスクの完全同期・超高速レスポンスを両立できた。
3. **`COMPONENT.locked` フラグの確実な機械読み取り**
   - `eda.sys_FileManager.getDocumentSource()` の `.epcb` JSON 行内にある `COMPONENT` レコードの `"locked": true/false` を直接パースすることで、GUI 上で人間がロックした部品を 100% 確実に識別し、AI 側の移動ロジック先頭で `if (isLocked) continue;` による物理的ガードを掛けられる。
4. **人間レビュー向け「`GND` 非表示・色分けラッツネスト図」の絶大な効果**
   - EasyEDA の標準表示は `GND` 飛線が全部品間を覆うため信号の絡みが読みにくいが、ライブリードバック座標から **Phase 3 NetClass 色で MST（最小全域木）描画＋`GND` 非表示＋クリティカル 3 ブロック拡大** を自動生成することで、人間が一目で配置の良し悪しを判断できるレビュー体験を実現できた。

---

## 5. 今後の展開（Phase 5 `5_route/` および PBP v2.1 規約への示唆）

1. **Phase 5（`5_route/` 実配線）へのスムーズな接続**
   - `CN301`・`J401`・`J101`・`LED501`・`LED502` の 5 点は EasyEDA 上でも物理的に **`locked: true`** のまま Phase 5 へ引き渡されるため、配線工程中に誤ってメカ基準部品がズレる事故を構造的に防げる。
   - アンロック側の一般 SMD 54 点は全ペア `≥ 1.04 mm` の広いチャネル余裕を持って整列済であり、Phase 5 では必要に応じて数 mm の微調整スライド（差分ログ記録）を許容しつつ、クリティカル配線（`DIFF_USB_COM` → `POWER_2A`＋`R201` ケルビン → `ANALOG_SENSE` → バス 11 本 → Bottom 無分断 GND ベタ）へ一直線に入れる。
2. **PBP v2.1 規約への標準採用候補**
   - 今回実証された **「Phase 4 = `4_preplace/`（AI 仮置き → 人間 GUI 微調整＆`Lock` → AI `Lock` 尊重再配置＆DRC 0 → 人間承認）」** は、将来的な PBP v2.1（Reducer Pad 導入版）においても **PCB 物理設計の標準協働プロトコル** として規約化する価値が極めて高い。
   - 同様の「人間が CAD 上で `Lock`（またはガイド配線）した要素を AI が尊重して残りを最適化・検証する」パターンは、Phase 5（`5_route/`）のクリティカル配線レビューにもそのまま応用可能である。
