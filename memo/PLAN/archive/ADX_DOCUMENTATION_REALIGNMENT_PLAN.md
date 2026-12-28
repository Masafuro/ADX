<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX リポジトリ構造再編 ＆ ドキュメント刷新計画書

- **文書 ID**: `PLAN-ADX-DOC-001`
- **文書バージョン**: `v2.0`（構造レビュー反映・区画憲法承認版）
- **作成日**: 2026-12-16
- **最終更新**: 2026-12-17
- **ステータス**: **全マイルストーン（M0〜M5）実施完了（最終確認・コミット待ち）**
- **実行マイルストーン計画**: [ADX_REORGANIZATION_MILESTONE_PLAN.md](ADX_REORGANIZATION_MILESTONE_PLAN.md)
- **改訂スコープ**: リポジトリ全体の区画整理（重複 SSOT 廃止・現役／アーカイブ分離・`docs/` 境界宣言）および玄関口・ロードマップ・公開サイト（`site/`）の内容刷新
- **対象外（非改変）**: 基板 CAD / ガーバー / ネットリスト等の製造データ、外部参照ロックイン資産の移動・削除、検証済み実験ログ、過去アーカイブ中身、`VERSO-2` 関連（実機到着待ちのため現状維持）

---

## 1. 背景と改訂の目的（Background & Objective）

2026-12-15〜16 にかけてフラッグシップ実機 **`ADX CORE-U v3`** の初回 Bring-Up、600 バイト SRAM ミニパワーオシロ（`v1` / Gate 1 原因特定）、`CH0` UPDI 統合によるゼロタッチ自己修復（`v2` / 11/11 ALL PASS）、および 3 層 `Field Bridge`（Ubuntu ⇄ Windows ⇄ CORE-U）が一気通貫で実証された。

これを受けてリポジトリ全体（Markdown 約 975 本）を構造監査したところ、文章の鮮度ズレ以前に、**「外に見せる公式 SSOT」「エンタメ・発信メディア」「テスト／PWA ツール」「社内メモ・過去遺産」の区画境界が溶けていること**が根本原因として特定された。

本計画書では、**内容の書き換え（Phase 1〜3）に先立ち、まずリポジトリの構造と区画憲法を再編（Phase 0）する**ことで、人間・AI・外部読者のすべてが迷わない持続可能な情報アーキテクチャを確立する。

---

## 2. リポジトリ区画憲法（Directory Constitution）

### 2.1 外部リンクロックイン制約（絶対不動パス）

事前監査により、以下のパスは外部メディア・公開サイトから直リンク／CDN 参照でロックインされていることが確定している。**本再編および今後の運用において、これらのパスを移動・削除してはならない（URL 互換維持）。**

| 保護パス | 外部ロックイン元 | 役割 |
| :--- | :--- | :--- |
| `docs/spec/` | 公開済み Hackaday.io 記事・`arle.cc` (`standards.mdx`) | 厳密な技術規格 SSOT（英語正本） |
| `docs/en/`（`README.md` 除く） | `arle.cc` (`standards.mdx`) 等 | 英語公式ガイド・フォームファクタ仕様 |
| `docs/blog/images/` | 公開済み Hackaday.io 全記事（jsDelivr CDN 直リンク） | ブログ画像 CDN 互換資産 |
| `docs/index.html`, `docs/flasher/` | GitHub Pages (`main:/docs`) 公開ルート | Web ツール／将来 PWA 公開枠 |

### 2.2 承認済みゾーニング構造

`docs/` を **「外部とのパーマリンク接続点（Public Interface）」** と再定義し、リポジトリ全体を以下の区画へ整頓する：

```text
ADX/
├── README.md                 # 唯一の英語玄関口（＋全体ナビゲーション）
├── LICENSE.md / LICENSES/    # Tri-License (CERN-OHL-P-v2 / MIT / CC-BY-4.0)
│   ※ Project_Snapshot.md → 廃止（memo/archive/ へ退避）
│
├── docs/                     # 【外部公開・パーマリンク起点】URL 互換維持ゾーン
│   ├── README.md *(新設)*    #   docs 内の [SSOT] / [Media] / [Web/PWA] 境界宣言
│   ├── spec/                 #   [SSOT] 厳密な技術規格（英語正本・不変URL）
│   ├── en/  ja/              #   [SSOT] 公式ガイド・解説（docs/en/README.md 廃止）
│   ├── datasheet/  images/   #   [SSOT] 公式データシート・図版
│   ├── blog/                 #   [Media / CDN保護] Hackaday.io 公開記事＆CDN画像（非SSOT）
│   └── index.html, flasher/  #   [Web / PWA枠] GitHub Pages 公開領域（現状保護・将来PWA枠）
│   ※ docs/memo/, docs/project/ → 外部参照ゼロのため memo/ 側へ完全移管
│
├── hardware/                 # 【ハードウェア本体】
│   ├── LINEUP.md / README.md #   現行ロードマップ ＆ 案内
│   ├── CORE-U/v3/            #   現行フラッグシップ（公式玄関口 README.md 新設）
│   ├── CARD/                 #   拡張カード（Prototype / 5V_Drive_I_O / Reference）
│   ├── VERSO-2/              #   別ライン（実機到着待ち・現状維持）
│   ├── library/              #   共通 CAD ライブラリ（Reducer Pad 等）
│   ├── SANDBOX/              #   設計作業場（ANDON 中間成果物）
│   └── archive/              #   過去世代アーカイブ（hardware/OLD/ をここへ一本化）
│
├── firmware/                 # 【ファームウェア ＆ Open Control】
│   ├── README.md             #   案内
│   ├── sandbox/CORE-U_MCP/   #   現行主力（v1/v2/Field Bridge）
│   ├── VERSO-2/              #   別ライン（現状維持）
│   └── archive/              #   旧世代（bootloader, sample/optiboot_x, Core-D, 旧MR32/WU）
│
├── software/                 # 【ホスト側アプリ・ツール】
│   ├── tools/                #   現役ツール（gen_adx_datamatrix.py 等）
│   ├── VERSO-2-android/      #   別ライン（現状維持）
│   └── archive/              #   旧世代（sandbox/ の Break Probe / MR32 Flasher 一式）
│
├── site/                     # 【公式 Web サイト】ARLE.cc (Astro Starlight)
├── podcast/                  # 【エンタメ・音声メディア】Off the Breadboard（非データシート）
├── agent/                    # 【開発基盤】EasyEDA Pro 自動設計エージェント
└── memo/                     # 【社内脳・企画・記録】PLAN / REPORT / marketing / 哲学 / Cafe / archive
```

### 2.3 構造ルール（再発防止のための 4 原則）

1. **SSOT 一本化**：重複するプロジェクト概要ファイル（`Project_Snapshot.md`、`docs/en/README.md`）を持たない。英語玄関口はルート `README.md`、日本語玄関口は `docs/ja/README.md`、ロードマップは `hardware/LINEUP.md` に一元化する。
2. **SSOT と非 SSOT（エンタメ／PWA）の明示的分離**：`docs/README.md` にて、`spec/`・`en/`・`ja/` だけがデータシート相当の SSOT であり、`docs/blog/` や `podcast/` はストーリー（非 SSOT）、`docs/index.html`・`docs/flasher/` は Web/PWA 公開枠であることを明記する。
3. **社内メモの `docs/` 混入禁止**：計画・検討・戦略メモはすべて `memo/` 配下へ収容し、`docs/` に置かない。
4. **現役と過去世代の分離**：開発終了・旧世代化したハード／ファーム／ソフトは各ドメイン直下の `archive/`（1 箇所のみ）へ退避し、トップ階層に現役資産だけが並ぶ状態を保つ。

---

## 3. 新コンセプト ＆ メッセージ体系（内容刷新の基準 SSOT）

すべてのアクティブドキュメント・公開サイトは、以下のメッセージ体系に統一する。

### 3.1 タグラインと 3 本柱

- **タグライン（What：約束 — 1 行で自立する看板）**
  > **`Build, Mount, and Run Your Board Anywhere.`**
  - ソフトウェアにおけるコンテナ化（机上環境からあらゆる本番環境へ配備・運用する発想）の物理ハードウェア版を、バズワードなし・目的語（`Your Board`）入りで等身大に言い切る表現。
- **3 本柱（How：仕組み）**
  > **`Open Board. Open Enclosure. Open Control.`**
  1. **Open Board（開かれた回路）**：`ADX-BUS v5.0`、保護（eFuse / 逆流阻止）、電力観測、独立復旧経路（`CERN-OHL-P-v2`）
  2. **Open Enclosure（開かれた筐体）**：`8858 Form Factor`（`88.0 × 58.0 mm`）、M3 座面クリアランス、片辺 `66.0 mm` I/O 集約、V カット量産・3D ケース／ラック適合
  3. **Open Control（開かれた制御）**：専用 IDE やラダーに閉じず、CLI・ベアメタル C・MCP・AI エージェントから直接扱えるソフトウェアハンドリング（`MIT`）

### 3.2 レイヤー切り分けの鉄則（混同防止ルール）

| 層 | 位置づけ | ドキュメント上の記述ルール |
| :--- | :--- | :--- |
| **1. ADX（規格）** | **普遍的な物理・電気・運用規格** | `8858 Form Factor` ＋ `ADX-BUS v5.0` を土台とし、箱に閉じて現場で運用するための共通契約を定義する。特定 MCU や MCP に縛られない。 |
| **2. ADX CORE-U v3（旗艦コア第 1 号）** | **ADX 思想の最小リファレンス実機** | `ATtiny1616` ＋ `CH342K`（UPDI/UART 物理分離）＋ `TPS259470` eFuse ＋ `VBUS/IBUS` 計測を 1 枚に凝縮（想定 \$27）。ボタンレス復旧・電力観測は **`CORE-U` 固有の物理回路特性** として誠実に記述する。 |
| **3. CORE-U × MCP / Field Bridge** | **Open Control の実証例** | 「箱を開けずに運用できる」物理設計の結果として、AI エージェントが 600B パワーオシロ計測や 7.5 秒ゼロタッチ自己修復を直接回せることを証明した実戦デモとして位置づける。 |

### 3.3 トーン＆マナー原則

- [ADX_TONE_AND_MANNER.md](../ADX_TONE_AND_MANNER.md) の「誠実な工学主義」および [M1/M2 哲学](../98_Hidden_assumption/20261127_0903_M1_M2_and_measure_philosophy.md) の **`M₂ ≥ M₁`（実体が約束を裏切らない）** を厳守する。
- 正式名称は **`ADX (Advanced Devices eXtended)`** に統一し、旧称「はたらく Arduino / The Working Arduino」はメイン看板から卒業させる。

---

## 4. 全リポジトリ影響範囲マトリクス（Tier 0〜4）

### Tier 0：構造再編（廃止・退避・統合・区画宣言 — Phase 0 / M1〜M2）

| 対象パス | 処置 | 移動先 / 変更内容 |
| :--- | :--- | :--- |
| `Project_Snapshot.md` | **廃止・退避** | `memo/archive/Project_Snapshot_legacy_202610.md` へ `git mv` |
| `docs/en/README.md` | **廃止** | 削除（英語玄関口をルート `README.md` に一本化） |
| `docs/README.md` | **新設** | `docs/` 内の `[SSOT]` / `[Media / CDN保護]` / `[Web / PWA枠]` 境界宣言ドキュメントを作成 |
| `docs/memo/` | **移管** | `memo/archive/docs_memo_legacy/` へ `git mv` |
| `docs/project/` | **移管** | `launch_concept.md` → `memo/archive/docs_project_legacy/`、`product_four quadrants.md` → `memo/strategy/product_four_quadrants.md`（現役思想として保全） |
| `memo/architecture/` | **退避** | `memo/archive/architecture_legacy/` へ `git mv` |
| `memo/merketing/` | **改名** | `memo/marketing/` へ `git mv`（タイポ修正） |
| `hardware/OLD/` | **統合** | `hardware/archive/OLD/` へ `git mv`（アーカイブ箱を一本化） |
| `hardware/Formfactor/` | **整理** | `hardware/Formfactor/memo.md` → `memo/archive/formfactor_memo_legacy.md` へ `git mv` |
| `firmware/bootloader/`, `firmware/sample/`, `firmware/tests/ADX_Core-D/` | **退避** | `firmware/archive/` 配下へ `git mv` |
| `firmware/sandbox/`（`CORE-U_MCP/` 以外の旧 MR32/WU 群） | **退避** | `firmware/archive/sandbox_mr32_legacy/` へ `git mv`（`firmware/sandbox/CORE-U_MCP/` のみ現役維持） |
| `software/sandbox/`（旧 Break Probe / MR32 Flasher 一式） | **退避** | `software/archive/sandbox_legacy/` へ `git mv` |

### Tier 1：玄関口 SSOT 刷新（Phase 1 / M3）

| ファイルパス | 主な改修内容 |
| :--- | :--- |
| `hardware/CORE-U/v3/README.md` *(新設)* | `CORE-U v3` の公式ハブページを新設（スペック要約・実機 Bring-Up 実績・`price.md`・製造データ・UX 資料・`experiment_log.md`・`CORE-U_MCP` への導線を集約） |
| `README.md` | 新タグライン＋3 つの Open へ刷新、`rev6` 死リンクを `hardware/CORE-U/v3/README.md` へ修正、`Open Control (MCP)` 導線とリポジトリ構造マップを追加 |
| `docs/ja/README.md` | ルート `README.md` と 100% 同期（日本語玄関口として最新化、`rev6` 死リンク解消） |

### Tier 2：ロードマップ ＆ 領域ガイド刷新（Phase 2 / M4）

| ファイルパス | 主な改修内容 |
| :--- | :--- |
| `hardware/LINEUP.md` | `CORE-U v3` 実機 PASS 反映、`Andon CARD` を §4 アーカイブへ移設し死リンク解消、`5V Drive I/O CARD` 反映 |
| `hardware/README.md` | `CORE-U v3` を旗艦先頭へ更新、`rev6`・`pbp/`・`Prototype/proposal.md` 死リンク解消、`OLD/` 統合反映 |
| `firmware/README.md` | 現役構成（`sandbox/CORE-U_MCP/`, `VERSO-2/`, `archive/`）へ刷新、`CORE-U_MCP` / `Field Bridge` 導線を追加 |
| `memo/ADX_TONE_AND_MANNER.md` | 正式名称統一（`Advanced Devices eXtended`）、新タグライン・3 つの Open・`M₂ ≥ M₁` 原則を追記、旧 `docs/memo/` 記載を修正 |

### Tier 3：公式ブランドサイト `arle.cc` 同期（Phase 3 / M5）

| ファイルパス | 主な改修内容 |
| :--- | :--- |
| `site/src/content/docs/index.mdx`<br>`site/src/content/docs/ja/index.mdx` | Hero へ新タグライン＆3 つの Open を反映、`CardGrid` を 4 カード（Open Board / Open Enclosure / Open Control / Open Standards）へ再構成 |
| `site/src/content/docs/adx/index.mdx`<br>`site/src/content/docs/ja/adx/index.mdx` | 3 つの Open 構造へ導入刷新、`CORE-U v3` 実機 Bring-Up 完了反映、`Prototype CARD` 現行化 |
| `site/src/content/docs/adx/standards.mdx` | `mcu_mapping/attiny1616` ステータスを `Active (CORE-U v3)` へ更新 |

### Tier 4：今回スコープ外（現状維持）

- `docs/spec/`・`docs/en/`（規格本文）・`docs/images/hero_no_photo.svg`（実機写真準備後に別途差替）
- `docs/blog/`・`docs/index.html`・`docs/flasher/`（外部リンク・CDN・GitHub Pages 保護のため無移動）
- `hardware/VERSO-2/`・`firmware/VERSO-2/`・`software/VERSO-2-android/`（実機到着待ち）
- `podcast/`・`memo/99_Cafe/`・`archive/` 配下の過去記録（歴史保全）
- `site/` の新機能実装（Giscus / Waitlist / 新記事）および改訂版 GTM 計画（本再編完了後に別途起票）

---

## 5. 実行管理と完了条件

具体的な実行順序、マイルストーン（`M0〜M5`）、検証コマンド、コミット粒度および実施前チェック事項は、実行計画書 **[ADX_REORGANIZATION_MILESTONE_PLAN.md](ADX_REORGANIZATION_MILESTONE_PLAN.md)** にて管理する。

> [!IMPORTANT]
> **異常時即停止原則**: いずれのマイルストーンにおいても、Exit Criteria や検証が想定どおりに通らなかった場合は無理に修正・続行せず、直ちに作業を停止してユーザーへ報告し判断を仰ぐ。

すべてのマイルストーン（`M0〜M5`）が完了し、最終総合監査を通過した時点で、本計画書およびマイルストーン計画書を `memo/PLAN/archive/` へ移管してクローズする。
