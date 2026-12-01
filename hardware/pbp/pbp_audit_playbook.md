<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP 独立敵対的監査プレイブック（`pbp_audit_playbook.md` v3.0）

- **版数**: **v3.0**（2026-12-01）
- **対象読者**: 設計 AI から隔離された **別コンテキスト Read-Only 独立監査 AI**（Phase 2 / Phase 3 / Phase 5B）および事前自己点検を行う設計 AI
- **上位規約**: [pbp_rules.md](pbp_rules.md)（R1 アンドン・R3 ロール境界・R9 SHA-256 鮮度）

> [!CAUTION]
> **独立監査 AI は「設計 AI の要約・主張・言い訳」を一切信用してはならない。**  
> すべての合否判定は、**原本メーカー PDF・生 JSON・実ディスク上の `sheet.json`・実 Gerber / Drill / CPL / BOM バイナリ・実レンダリング PNG** を自らの手で直接読み取り・再計算した一次エビデンスのみに基づいて下すこと。自らファイルや回路を修正してはならない。

---

## 1. 独立監査の共通原則 ＆ 判定基準

### 1.1 コンテキスト隔離と一次情報主義
1. **クリーンコンテキスト起動**: 設計スレッドの会話履歴を引き継がず、新規の Read-Only サブエージェントとして起動する。
2. **スキャン／画像 PDF の直接視覚読取**: コネクタ・LED・TVS 等の図面 PDF はテキスト抽出（`fitz` 等）が空・文字化けになりやすい。必ずマルチモーダル画像読取でピン番号・機械寸法・面取り位置・極性を直接確認する。
3. **リグレッション（退行）ゼロ確認**: Rev 2 以降の再監査時は、前版 `FAIL` 項目の是正だけでなく、前版 `PASS` 項目に退行がないかを全量再検証し、**Remediation Closure Table（是正クローズ追跡表）** をレポート先頭に掲げる。

### 1.2 統一判定ランク（Verdict Taxonomy）

| 判定 | 意味 | ゲート通過 |
| :---: | :--- | :---: |
| **`PASS`** | 一次データ検証で欠陥ゼロ・全基準適合 | **可** |
| **`PASS WITH NOTES`** | **`FAIL = 0`**。電気・熱・機械・安全・製造歩留まりを阻害しない軽微所見（`WARN` / `NOTE`）のみ残存 | **可**（人間が `WARN` を認知して凍結可） |
| **`FAIL`** | 電気・定格・過渡・安全・規格・製造・データ整合・R9 鮮度に重大欠陥が **1 件以上** 存在 | **不可（即アンドン発動）** |

- **必須出力**: 監査レポート末尾に必ず **「総合判定（`FAIL / WARN / PASS` 件数）」「ゲート通過可否（`CLEARED` / `BLOCKED`）」「独立監査サインオフ宣言」** を明記する。

---

## 2. Gate 1：Phase 2 単体ページ独立 PDF 監査（`2_pages/SXX/audit.md`）

**入力一次データ**: 親部品＆全 2 端子部品の原本メーカー PDF、`sheet.json`、`netlist.json`、`netlist_verify.json`、`drc.json`、`bom.csv`、`schematic.png`、ターゲットハードウェア仕様書。

### チェックリスト（全項目を一次 PDF と照合）

| ID | 検証カテゴリ | 敵対的チェック観点 | `FAIL` 基準の例 |
| :-: | :--- | :--- | :--- |
| **P2-01** | **ピン配列 ＆ パッケージ照合** | 親部品の全ピン番号・ピン名・機能（EP 含む）を原本 PDF の該当パッケージ図と 1 ピンずつ照合（`netlist.json` ベース） | ピン番号違い、EP の GND/VBUS 誤認、フットプリントとシンボルのピン番号不整合 |
| **P2-02** | **絶対最大定格 ＆ ディレーティング** | 動作電圧・逆電圧・OVLO/TVS クランプ最大電圧・電流・電力損失（1/2〜1/3 余裕）・動作温度範囲（例：`-40〜+85℃` / `+105℃`）を数式で再計算 | クランプ最大電圧 > 後段 IC 絶対最大定格、定格電力超過、動作温度範囲不足 |
| **P2-03** | **多モード ＆ 過渡・逆流解析** | 電源未投入・片側給電・スリープ・起動過渡・保護動作時の回り込み、Hi-Z フローティング、ツェナー/ダイオード漏れによるゴースト点灯 | 電源遮断モードでの消費電流漏れ、ゲート浮遊、双方向/単方向 TVS 誤選定 |
| **P2-04** | **受動部品・意図的 N.C. 妥当性** | MLCC の DC バイアス実効容量・実厚（3D モデル差）、抵抗誤差・耐圧、意図的 N.C. ピンの PDF 根拠（内部プルアップ/高インピーダンス等）と緑 `×` フラグ付与 | 根拠なき N.C.、内部高耐圧非対応ピンの電源直結、SCH DRC エラーまたは浮遊ピン > 0 |
| **P2-05** | **Reducer Pad（`NT*`）適合性** | `NT*` 配置ページにて Pin 1 (Wide) / Pin 2 (Thin) の向き、幹線／支線ネット名分離、および **`bom.csv` に `NT*` が 0 件** であること | Wide/Thin 逆接続、`bom.csv` への `NT*` 混入、幹線と支線の未分離放置 |
| **P2-06** | **BOM・ネットリスト・視覚品質** | `netlist_verify.json` `errors == 0`、`bom.csv` 品番/数量と `sheet.json` 一致、`schematic.png` の文字重なり・誤読・極性欠落なし | ネットリスト不一致、LCSC 品番誤り、回路図の重大な視認不能 |
| **P2-07** | **下流地雷の明示抽出** | 原本 PDF に記載された PCB/PCBA/FW 地雷（リフロー耐熱限界、面取りピン番号、MSL、超音波洗浄禁止、4 線ケルビン、サーマルビア制約）を `NOTE`/`WARN` として下流へ申し送り | —（見落としなく記録すること） |

---

## 3. Gate 2：Phase 3 全頁横断監査 ＆ BOM 3 点ロック（`3_nets/cross_page_audit.md`）

**入力一次データ**: 全 `2_pages/S*/sheet.json`、統合 `sch_drc_report.json`、`sch_netlist_easyeda.json`、`sch_netlist_verify.json`、`sch_bom_easyeda.csv`、`net_inventory.json`、`net_rules.json`、`pcb_rules_applied.json`、`final_bom.csv`、部品 DB（`parts.sqlite`）、対象規格書（`ADX-BUS-SPEC`, `8858` 等）。

### チェックリスト

| ID | 検証カテゴリ | 敵対的チェック観点 | `FAIL` 基準の例 |
| :-: | :--- | :--- | :--- |
| **P3-01** | **統合 SCH DRC ＆ ネットリスト完全性** | 統合 SCH DRC `strictPass = true`（Error 0 / Warning 0 / Float 0 / `SHOWDANDLING` 0）、全部品・全ピン・全ネット 100% 一致 | 警告 1 件以上、未接続 NetPort、ピン数不一致 |
| **P3-02** | **電源ドメイン横断 ＆ 過渡・総和** | 全頁を跨いだ逆流・スニークパス、LDO/eFuse 下流の累計容量（突入・安定性）、全負荷電流総和・熱収支、バス規格（例：`ADX-BUS-SPEC-v5.0`）ピン対応 | 異ドメイン間回り込み、LDO 最大負荷容量超過、バスピン定義違反 |
| **P3-03** | **真の `One Net, One Rule` ＆ ルール注入** | 全ネットが過不足なく NetClass 割当済、**大電流幹線の `minWidth` に細線妥協がないこと**（分岐は `NT*` 分離）、13×13 `Safe Spacing` の Pad/Track 分離、**全 NetClass ビア穴径 `>= 0.30 mm`**、注入後の読み戻し 100% 一致・未配線パッド DRC `0` 件 | 幹線 `minWidth` の妥協、`0.25 mm` マイクロドリル定義、未配線パッド DRC > 0、注入ルール読戻し不一致 |
| **P3-04** | **パッケージ物理 ＆ サーマル制約（`AUD-12` 級）** | 主要 IC（VQFN/HotRod/SC-70/Type-C/IDC 等）のフットプリントと原本 PDF の照合（EP の電位・サーマルビア許容座標・最小パッド間隔） | VBUS HotRod バーを GND EP と誤認、EP ビアのはみ出し計画、フットプリント寸法不適合 |
| **P3-05** | **3-Way BOM 完全突合 ＆ 原価検証** | ① 統合 EasyEDA BOM × ② 全凍結 `sheet.json` 集計 × ③ 部品 DB（在庫・ティア単価）の 1 品番・1 数量ズレゼロ、**`NT*` の BOM 混入 0 件**、数量ティア計算バグなし | 1 点でも品番/数量ズレ、`NT*` 混入、在庫切れ未対処、原価計算バグ |
| **P3-06** | **R9 SHA-256 鮮度チェーン** | 実ディスク上の全 `2_pages/S*/sheet.json` SHA-256 を自前再計算し、`3_nets/` 全 JSON と 100% 一致 | 1 頁でも `[STALE]` 不一致 |

---

## 4. Gate 3：Phase 5B 独立 PCB / DFM / 製造バイナリ監査（`5_route/pcb_audit.md`）

**入力一次データ**: `3_nets/net_rules.json`、`3_nets/final_bom.csv`、`4_preplace/preplace_report.json`、`5_route/pcb_drc_report.json`、`5_route/sync_report.json`、`5_route/reducer_pad_audit.json`、`5_route/pcb_rules_verification.json`、実ディスク全 `2_pages/S*/sheet.json`、**製造データ生ファイル一式**（`gerber.zip` 内全 Gerber/Drill、`cpl.csv`、`cpl_raw.xlsx`、`bom.csv`）、実レンダリング PNG 群。

### 標準 12 項目監査マトリクス（`PCB-AUD-01` 〜 `PCB-AUD-12`）

| 監査 ID | 検証カテゴリ | 一次バイナリ・生データからの独立検証手法 | `FAIL` 基準 |
| :--- | :--- | :--- | :--- |
| **`PCB-AUD-01`** | **Live EasyEDA PCB DRC ＆ 領域ルール** | `pcb_drc_report.json` で `totalErrors == 0` (`conn == 0`, `nonConn == 0`)、局所ファンアウト Region Rule の適用範囲と正/負対照確認 | エラー 1 件以上、未配線 1 本以上、領域ルール逸脱 |
| **`PCB-AUD-02`** | **人間 `Lock` 部品不動保証 ＆ 配置整合** | `4_preplace/preplace_report.json` × ライブ最終座標 × `cpl.csv` の 3 点突合で全 `Lock` 部品のドリフトを算出 | `Lock` 部品の座標ドリフト `> 0.001 mm` または回転ドリフト `> 0.0°` |
| **`PCB-AUD-03`** | **Reducer Pad ＆ `One Net, One Rule` 完全性** | `verify_reducer_pads.py` 全 7 項目（`CHK-01`〜`CHK-07`）と Gerber 直接照合：①全 `NT*` の同一層橋接銅存在、②`.GTL`/`.GBL` の連続銅箔ポリゴン確認、③`.GTS`/`.GBS`/`.GTP`/`.GBP` に `NT*` 開口 `0`、④BOM/クリーン CPL への `NT*` 混入 `0`、⑤大電流幹線・放熱ベタ幅適合 | 未橋接 `NT*` が 1 件以上、マスク/ペースト開口 > 0、BOM/CPL への `NT*` 混入、幹線細線化 |
| **`PCB-AUD-04`** | **電源幹線・4 線ケルビン・サージ配列（`TOPO`）** | `.GTL` / 生トラック座標から 4 線ケルビンの内縁独立引き出し（幹線共有ゼロ）、サージ保護直列順（コネクタ→TVS→コンデンサ→保護 IC）、大電流幹線の不要ビア 0 を確認 | ケルビン幹線共有、TVS 配置順逆転、2A 幹線への過小ビア直列 |
| **`PCB-AUD-05`** | **差動ペア ＆ マイクロドリル排除** | 生トラック・ビアグラフから独立に Dijkstra 最短経路長を算出し、P2P 長さ差・総長・スタブ長・直下 GND 連続性を検査。`.DRL` を直接パースし `< 0.30 mm` ドリル件数を算出 | 長さ差/総長/スタブ規格超過、直下 GND 分断、`.DRL` に `< 0.30 mm` ドリルが 1 穴以上 |
| **`PCB-AUD-06`** | **リファレンス GND プレーン連続性** | 2 層基板の場合、Bottom L2 全トラックを連結成分解析して全ジャンパ長（`< 5.00 mm`）を算出。保護 IC・アナログ計測・シャント直下の L2 侵入を検査。`.GBL` の単一連続 `G36` 銅箔を確認 | L2 連結ジャンパ `>= 5.00 mm`、保護 IC/シャント直下 L2 侵入、GND ベタ分断 |
| **`PCB-AUD-07`** | **サーマルビア規定 ＆ Bottom テンティング** | 原本 PDF / `AUD-12` 準拠（例：HotRod 直下ビア 0、QFN EP ビア座標範囲）。`.GBS`（Bottom Solder Mask）を直接パースし、全ビアの Bottom テンティング率を算出 | 禁止箇所へのビア配置、EP ビア許容外はみ出し、EP 直下等の未テンティング開口 |
| **`PCB-AUD-08`** | **機械規格・外形・M3・キープアウト・V カット** | `.GKO` 外形寸法、`.DRL` (NPTH) の M3 穴座標＆径、カードガイド帯・基板端・M3 座面・光学マーカー予約帯への銅箔/ビア/部品侵入、V カット辺オーバーハング（`Y > 0`）を解析 | 外形/M3 誤差、キープアウト侵入、V カット辺への銅箔/部品突出 |
| **`PCB-AUD-09`** | **配線幾何品質（45° / 鋭角 / 端数スタブ）** | 全トラックの角度（0°/45°/90° 許容誤差内）、`< 0.05 mm` 微小スタブ、鋭角アシッドトラップ・無面取り 90° ベントを全数解析 | 非 45° 配線・微小スタブ（`FAIL` または軽微な角のみ `WARN` 記録） |
| **`PCB-AUD-10`** | **シルク品質（`.GTO` vs `.GTS`・正立・極性）** | `.GTO` ストロークと `.GTS` マスク開口の幾何交差解析、および PNG 目視による 180° 逆転文字・極性/Pin 1/基板名・版数表示の確認 | 極性/Pin 1 誤表示・欠落（`FAIL`）。軽微な CAM クリップ対象重畳は件数明示で `WARN` |
| **`PCB-AUD-11`** | **製造データ完全性 ＆ JLCPCB 能力適合** | Gerber ファイル一式完整性、`.GTP` ステンシル開口、クリーン UTF-8 `cpl.csv` と凍結 `final_bom.csv` の 1:1 完全一致、`manufacturing/*_bom.csv` との SHA-256 一致、JLCPCB 標準能力表の突合 | ファイル欠落、CPL/BOM 部品数・品番・回転不一致、BOM SHA-256 不一致 |
| **`PCB-AUD-12`** | **R9 SHA-256 鮮度チェーン完全性** | 実ディスクの全 `2_pages/S*/sheet.json` SHA-256 をライブ再計算し、Phase 3 / 4 / 5 全階層ログと突合 | 1 頁でも `[STALE]` 不一致 |

### 監査レポート必須構成（`pcb_audit.md`）
1. **総合判定（Overall Verdict）**: `PASS` / `PASS WITH NOTES` / `FAIL` と `FAIL / WARN / PASS` 件数・残存 `WARN` 要約
2. **Rev N-1 → Rev N 是正クローズ追跡表**（再監査時必須）
3. **全 12 項目監査結果一覧（`PCB-AUD-01`〜`12`）**: 各項目に実測数値エビデンスを明記
4. **目視検証所見（PNG 4 種）**: 実レンダリング・Top・Bottom・オーバーレイの視覚所見
5. **JLCPCB 製造・SMT 実装レディネスチェックリスト**（層数・外形・最小幅/間隔・最小ビア径・NPTH/PTH・テンティング・片面 SMT・CAM 備考）
6. **独立監査サインオフ宣言（Explicit Sign-Off Statement）**: `CLEARED` / `BLOCKED` 判定と根拠
