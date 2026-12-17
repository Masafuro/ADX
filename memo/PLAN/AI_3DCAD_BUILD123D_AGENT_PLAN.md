<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# AI エージェント向け 3D CAD 環境（`build123d`）構築・アーキテクチャ計画書

- **文書 ID**: `PLAN-ADX-CAD-001`
- **文書バージョン**: `v1.0`（初期調査・セキュリティ境界検討・方針確定版）
- **作成日**: 2026-12-17
- **最終更新**: 2026-12-17
- **ステータス**: **方針確定・設計完了（実装着手前チェックポイント）**
- **先行参照基盤**: [agent/easyeda/status_summary.md](../../agent/easyeda/status_summary.md)（非・常駐 SSH リバーストンネル型 MCP ブリッジ）
- **対象スコープ**: Ubuntu（LXD / Antigravity）上の AI エージェントから、商用利用可能かつ安全に 3D CAD モデル（STEP / STL / 3MF / GLB / 確認用 PNG）を自律生成・検証するための実行基盤および閲覧ワークフローの設計

---

## 1. 背景と目的（Background & Objective）

AI エージェントによるハードウェア設計（基板設計〜筐体・治具・機構設計）を一気通貫で進めるにあたり、既存の EasyEDA Pro 連携基盤（`agent/easyeda/`）に続く **3D CAD 側のエージェント連携環境** を検討した。

発端として、MCP 標準内蔵のオープンソース 3D CAD「SolidCraft」のチュートリアル記事（FabScene）を起点に、2026 年現在の AI エージェント向け 3D CAD の潮流と、手元の 3 台のマシン構成における **セキュリティ境界・リソース安定性・商用利用適性** を多角的に検証した。

本計画書は、ここまでの技術調査・環境実測結果・採用アーキテクチャおよび今後の実装マイルストーンを記録し、次フェーズ（`agent/build123d/` 実装）の指針とするものである。

---

## 2. AI エージェント向け 3D CAD の比較検討

2026 年時点の AI 向け 3D CAD は大きく 3 つのアプローチに分かれている。

| 分類 | 代表ツール | 特徴・強み | 課題・制約 |
| :--- | :--- | :--- | :--- |
| **① MCP ネイティブ GUI CAD** | **SolidCraft**（純 Rust / OSS） | MCP サーバーを標準内蔵（`inspect_design` / `measure` / `body_topology` / `screenshot` 等）。GUI を見ながら人間×AI のハイブリッド編集が可能。無料・商用可。 | カーネルを `Truck` から SMLib 移植の `SolidCore` へ刷新中の過渡期（v0.x）。複雑なフィレット・ブーリアンでのエラーやサイレント障害、外部 STEP 読込互換性に荒削りさが残る。 |
| **② コードファースト CAD** | **`build123d`**（Python / OCCT）<br>Zoo (KCL) / OpenSCAD | Python コードとして書けるため LLM の生成・修正精度が極めて高い。`build123d` は実績ある OpenCASCADE (OCCT) カーネル基盤で STEP 出力・外部 STEP 読込が堅牢。Git 差分管理・自動テストが可能。Apache 2.0 で商用利用も容易。 | マウスによる直感的な直接編集（面をクリックして微調整など）は不可。Python コード実行型であるため、実行環境の隔離設計が不可欠。 |
| **③ 既存商用 CAD ＋ MCP** | **Autodesk Fusion**（公式 MCP）<br>Onshape（FeatureScript MCP）<br>FreeCAD（コミュニティ MCP） | 業務レベルの機能・CAM・アセンブリ資産が豊富。 | Fusion は個人無償版の商用利用制限・有料版コスト・クラウド縛りがネック。FreeCAD は UI/API 構造が複雑で AI 操作の快適さで後発に見劣りする。 |

### 選定結論

- **主軸（第一選択）**: **`build123d`**
  - 商用案件・実務を視野に入れた際の **STEP 品質（OpenCASCADE の実績）**、**EasyEDA からの基板 STEP 読込適性**、**Git 管理と AI による差分修正のしやすさ**、**完全無料 OSS（Apache 2.0）** の 4 点で最も堅実。
- **既存 Fusion 360 の位置づけ**: 複雑な有機曲面・CAM・最終検品などが必要なときの補助／保険として残す。
- **SolidCraft の位置づけ**: 「宣言的コマンド API 型＋GUI 併用」という設計思想は極めて優秀であり、今後の `SolidCore` カーネル成熟度を見ながら GUI 併用枠として継続ウォッチする。

---

## 3. セキュリティ境界と配置先の検討（設計上の核心）

### 3.1 なぜ「Windows ホスト上の AST 検閲ゲートウェイ」を却下したか

`build123d` は Python スクリプトを実行してソリッドを構築する方式である。当初「Windows GPU マシンに直接 `build123d` を入れて LAN 内 MCP サーバー化する」案を検討したが、以下の本質的課題が明らかになった。

1. **任意コード実行の信頼境界問題**: Windows ホスト上で `exec()` を許すと、事実上 SSH ログインに近い権限を与えてしまう（当初方針として「SSH による GPU マシンへの接続は権限が強すぎるため NG」）。
2. **CPython 内サンドボックスの限界**: ゲートウェイ側で毎回 AST 解析（`os` / `subprocess` / `open` 等の禁止）を行う設計は、実装・保守が重い割に CPython のオブジェクト階層辿りやライブラリ自身のファイル I/O API を完全に塞ぎきれず、境界防御として不十分。
3. **王道の原則**: コードの中身をブラックリスト検閲するのではなく、**OS・仮想化レベルの隔離箱（VM / コンテナ）の中でコードを実行し、外には純粋なデータ（STEP / STL / 3MF / GLB / PNG）だけを出す** のがセキュリティ工学上の王道である。

### 3.2 既存 EasyEDA Pro 接続アーキテクチャの棚卸し

ワークスペース内の [agent/easyeda/status_summary.md](../../agent/easyeda/status_summary.md) を確認し、すでに確立されている安全設計の流儀を確認した。

- Windows 側には `sshd` もファイアウォール受信ポートも一切開けない。
- 作業時だけ `.bat` を起動し、`127.0.0.1:3030` で待受しつつ **Windows → Ubuntu（LXD `AG-G3`）方向の SSH リバーストンネル**（既存 `~/.ssh/config` の `AG-G3` / port 2222 / 公開鍵認証）を張る。
- Bearer トークンは Git・`mcp_config.json` から分離（Windows 側 `bridge.config.local.ps1` / Ubuntu 側 `~/.config/.../token` 権限 `600`）。
- Ubuntu 側はオフライン待機対応のゼロ依存 Node stdio ブリッジを常駐させ、Windows 側ランチャー停止中でも Antigravity がエラーにならない。

### 3.3 配置先 4 案の比較と最終判断

手元にある 3 台のマシン（Antigravity 用 Ubuntu ミニPC / 外部公開用 Ubuntu ミニPC / Windows 11 GPU マシン）を対象に 4 案を比較検討した。

| 案 | 配置先・方式 | 評価 | 採否・理由 |
| :--- | :--- | :--- | :--- |
| **案 A** | Windows 11 ネイティブ Python (`py -3.12`) ＋ AST ゲートウェイ | 実装が重く、Windows ホスト保護の信頼境界が弱い | **却下** |
| **案 B** | Antigravity 用 Ubuntu ミニPC（LXD `AG-G3`）上の Docker（上限固定） | 最も手軽だが、Antigravity 稼働基盤に CAD ビルド負荷を同居させたくない | **見送り**（安定性優先） |
| **案 C** | もう 1 台の Ubuntu ミニPC（外部公開トンネル用）上の Docker | `x86_64`・リソース余裕ありだが、**インターネット公開ゾーンに AI コード実行環境と未公開設計データを混在させるべきではない** | **却下**（ゾーン分離原則） |
| **案 D** | **Windows 11 GPU マシンの WSL2 (`Ubuntu`) 内 Docker Engine (CE) ＋ EasyEDA 方式リバーストンネル** | **二重隔離（WSL2 Hyper-V VM ＋ 低権限コンテナ）**で Windows 本体を完全保護。公開用マシン・Antigravity マシンともに無傷。GPU 機の CPU/RAM とブラウザ WebGL（RTX 4090）をフル活用可能。 | **採用** |

---

## 4. 環境調査・実測結果（2026-12-17 実施）

各マシンの実環境をコマンドで実測し、案 D の実現可能性を裏付けた。

### 4.1 Antigravity 用 Ubuntu ミニPC（LXD コンテナ `AG-G3`）
- **CPU**: Intel N150（4 cores）
- **メモリ**: 15 GiB（使用 1.5 GiB / 利用可能 13 GiB）
- **ディスク**: 空き 208 GiB（使用率 24%）
- **Docker**: 利用可能
- **ネットワーク**: `10.111.65.96/24`（LXD ブリッジ配下、デフォルトルート経由で LAN 到達）
- **役割決定**: Antigravity 稼働基盤として負荷ゼロを維持（MCP stdio ブリッジのみ配置）

### 4.2 外部公開用 Ubuntu ミニPC
- **アーキテクチャ / CPU**: `x86_64` / Intel Celeron N5105 @ 2.00GHz（4 cores）
- **メモリ**: 7.5 GiB（使用 1.2 GiB / 利用可能 6.0 GiB / Swap 11 GiB）
- **ディスク**: 空き 83 GiB（使用率 25%）
- **Docker**: `29.10.1`（稼働中コンテナ 2）
- **ネットワーク**: `192.168.68.0/22` セグメント
- **役割決定**: インターネット公開用途専用としてゾーン分離を維持（本計画ではノータッチ）

### 4.3 Windows 11 GPU マシン（採用先）
- **GPU**: NVIDIA GeForce RTX 4090
- **ネットワーク**: `192.168.68.0/22` セグメント
- **導入済みツール**: Python 3.14.2（既定）, Python 3.12 / 3.10 / 3.8 (64-bit), `git`, `node`, `wsl`（`uv` / `conda` / `sshd` は未導入）
- **WSL2 状態（`wsl -l -v`）**:
  - `Ubuntu`（WSL Version 2 / 普段は `Stopped`）
  - `docker-desktop`（WSL Version 2 / 普段は `Stopped`）
- **WSL2 `Ubuntu` 内部調査結果**:
  - **OS**: `Ubuntu 22.04.3 LTS`
  - **init**: `systemd`（`/etc/wsl.conf` に `[boot] systemd=true` 設定済み）
  - **Docker**: 現時点では `/mnt/c/Program Files/Docker/Docker/resources/bin/docker` のみ参照（WSL2 ネイティブの `docker.io` は未導入）
- **評価**: `systemd=true` がすでに有効であり、普段は `Stopped` で常駐ゼロ。WSL2 `Ubuntu` 内に素の `docker.io`（完全無料 OSS）を入れれば、重い Docker Desktop を一切起動せずに軽量・安全な隔離コンテナ基盤をそのまま立ち上げられる。

---

## 5. 採用アーキテクチャ詳細（`agent/build123d/` 設計仕様）

### 5.1 システム構成図

```text
[Ubuntu / LXD コンテナ (AG-G3)]                  [Windows 11 GPU マシン (RTX 4090)]
  Antigravity (~/.gemini/config/mcp_config.json)   ブラウザ ──▶ http://localhost:3031/viewer/
    └─ build123d_mcp_stdio.mjs (Stdio ⇄ HTTP)                    ▲ (WSL2 localhost 自動転送)
         │  ~/.config/build123d-bridge/token       start_build123d_bridge.bat（作業時のみ起動）
         ▼  POST http://127.0.0.1:3031/mcp          ├─ ssh.exe -N -R 127.0.0.1:3031:... AG-G3
       SSH リバーストンネル (-R 3031) ◀─────────────┤    （既存 AG-G3 設定を再利用・WSL内に鍵なし）
                                                    └─ WSL2 (Ubuntu 22.04 / Hyper-V 軽量VM)
                                                         └─ Docker Engine (docker.io / 非rootコンテナ)
                                                              ├─ Streamable HTTP MCP (:3031/mcp)
                                                              ├─ build123d サブプロセス隔離実行
                                                              ├─ 多視点 PNG レンダリング（AI目視用）
                                                              └─ 静的 3D ビューア + STEP/STL/3MF/GLB 出力
```

### 5.2 セキュリティ・運用設計要件

1. **二重隔離（VM ＋ 低権限コンテナ）**
   - WSL2（Hyper-V 軽量 VM）内で、非 root（`user: 1000:1000`）・全ケイパビリティ剥奪（`cap_drop: ALL`）・`no-new-privileges`・`docker.sock` 非マウントの単一コンテナとして稼働させる。
   - **Windows の `C:` ドライブ（`/mnt/c`）はコンテナへ一切マウントしない**（コンテナ内専用ボリュームのみ）。
2. **SSH 秘密鍵を WSL2 内に置かない**
   - WSL2 内の `127.0.0.1:3031` は Windows 11 の localhost forwarding により Windows 側の `127.0.0.1:3031` に自動転送される。
   - そのため、EasyEDA と同じく **Windows 側の `ssh.exe`（既存 `AG-G3` 設定）** からリバーストンネルを張ればよく、WSL2 側に SSH 鍵を配置する必要がない。
3. **リソース上限と異常終了耐性**
   - コンテナに CPU / メモリ / PIDs 上限を設定し、各 `build123d` 実行はタイムアウト付きの独立サブプロセスで動かす（1 回の失敗で MCP サーバー本体が落ちない設計）。
4. **完全非・常駐と認証分離**
   - ポートは EasyEDA（`3030`）の隣りの **`3031`** とし、EasyEDA との同時起動を可能にする。
   - `/mcp` は Bearer トークン必須（`bridge.config.local.ps1` と `~/.config/build123d-bridge/token` に分離・`.gitignore` 厳守）。
   - `Ctrl+C` 終了時にコンテナ停止・トンネル切断・ポート閉鎖を自己確認（設定で `wsl --terminate Ubuntu` まで自動実行しメモリを完全解放するオプションを用意）。
5. **GPU を活かした閲覧体験（生成と閲覧の分離）**
   - **AI 側**: ビルドごとに 4 視点 PNG（等角・上面・正面・側面）を自動生成し、エージェントが視覚的に形状・穴位置・干渉を確認して自己修正ループを回す。
   - **人間側**: Windows ブラウザで `http://localhost:3031/viewer/` を開くことで RTX 4090 の WebGL を使って 3D モデルを滑らかに確認でき、ワンクリックで STEP / 3MF / STL をダウンロードしてスライサーや Fusion に渡せる。

### 5.3 予定ディレクトリ構成（`agent/build123d/`）

既存の `agent/easyeda/` と対称な構造とする。

```text
agent/build123d/
├── README.md
├── setup_manual.md
├── operation_manual.md
├── docker/
│   ├── Dockerfile                  # python:3.12-slim + build123d + MCP + 軽量ヘッドレス描画
│   ├── docker-compose.yml          # 非root / cap_drop: ALL / リソース上限 / 127.0.0.1:3031
│   ├── server.py                   # Streamable HTTP MCP + Bearer認証 + サブプロセス実行 + ビューア配信
│   └── viewer/                     # 静的 Three.js / WebGL 3D ビューア（GLB/STL 表示 & ダウンロード）
├── win/
│   ├── .gitignore                  # bridge.config.local.ps1 除外
│   ├── bridge.config.example.ps1   # ポート 3031 / AG-G3 / トークン / wsl --terminate オプション
│   ├── start_build123d_bridge.bat  # 非・常駐ランチャー入口
│   └── start_build123d_bridge.ps1  # WSL Docker 起動 → 疎通確認 → SSH リバーストンネル → クリーンアップ
├── ubuntu/
│   ├── build123d_mcp_stdio.mjs     # オフライン待機対応・ゼロ依存 Stdio ⇄ HTTP ブリッジ
│   └── check_bridge.sh             # 疎通・認証・ツール一覧診断スクリプト
└── poc_hello_enclosure/            # M4/M5 実証用スクリプト＆成果物
```

### 5.4 MCP ツール仕様（最小実用セット）

| ツール名 | 役割 |
| :--- | :--- |
| `build123d_health` | サーバー稼働状況・`build123d` / OCCT バージョン・コンテナ状態確認 |
| `build123d_run` | `build123d` Python スクリプトを実行し、STEP / STL / 3MF / GLB・寸法/体積/BBox 検証結果・4 視点 PNG・ブラウザ閲覧 URL を返す |
| `build123d_get_file` | 生成済みの STEP / STL / 3MF / PNG ファイルを Ubuntu 側ワークスペースへ取得する |
| `build123d_upload_step` | Ubuntu 側にある外部 STEP（EasyEDA Pro から出力した基板 STEP 等）をコンテナ作業領域へアップロードし、`import_step()` で参照可能にする |
| `build123d_list_jobs` | 生成済みジョブおよび成果物ファイルの一覧を取得する |

---

## 6. 今後の開発方針・マイルストーン（M0〜M5）

段階的に検証しながら進める（各マイルストーンごとに疎通・セキュリティ・クリーンアップを確認）。

| ID | マイルストーン | 主な作業内容 | 完了条件（DoD） |
| :--- | :--- | :--- | :--- |
| **M0** | WSL2 `Ubuntu` への Docker Engine (`docker.io`) 導入 | Windows 側 PowerShell から WSL2 `Ubuntu` へ `docker.io` をインストールし、Docker Desktop なしで動作することを確認 | `/usr/bin/docker --version` および非 root での `docker run hello-world` 成功、`docker-desktop` は `Stopped` のまま |
| **M1** | `build123d-mcp` コンテナ構築＆単体検証 | `docker/` 配下（`Dockerfile`, `server.py`, ヘッドレス 4 視点 PNG 描画、簡易 3D ビューア）を作成し、WSL2 内でビルド＆起動 | Windows ローカルで無認証 `401`・認証 `200`、サンプル部品の STEP/GLB/PNG 生成、Windows ブラウザで WebGL 閲覧成功 |
| **M2** | Windows 非・常駐ランチャー＆トンネル開通 | `win/start_build123d_bridge.{bat,ps1}` 作成（ポート `3031`・既存 `AG-G3` SSH 流用・終了時ポート閉鎖検証） | `.bat` 起動で Ubuntu 側から `127.0.0.1:3031/mcp` 到達、`Ctrl+C` でコンテナ＆ポート完全閉鎖 |
| **M3** | Ubuntu 側 MCP 統合＆診断整備 | `ubuntu/build123d_mcp_stdio.mjs`・`check_bridge.sh` 作成、`~/.gemini/config/mcp_config.json` 登録 | オフライン待機テスト通過、Antigravity から 5 ツール認識＆実行成功 |
| **M4** | 「Hello Part」自律モデリング PoC | エージェントに実用的な治具／簡易ケースを指示 → 4 視点 PNG 目視確認 → 寸法修正 → STEP/3MF 取得 | AI 自己修正ループが回り、出力 STEP/3MF が Windows 側のスライサー／Fusion で正常に開ける |
| **M5** | EasyEDA Pro 基板 STEP 連携 PoC | EasyEDA Pro で出力した基板 STEP を `build123d_upload_step` で渡し、コネクタ穴・ネジボス整合筐体を自動生成 | 基板と筐体のクリアランス・穴位置整合を PNG と Windows 3D ビューアで目視確認完了 |

### M0 実行用コマンド（着手時の参照メモ）

```powershell
# 1. WSL2 Ubuntu へ素の Docker Engine (docker.io) を導入
wsl -d Ubuntu -- bash -lc 'sudo apt-get update && sudo apt-get install -y docker.io && sudo usermod -aG docker "$USER" && sudo systemctl enable --now docker && /usr/bin/docker --version'

# 2. docker グループ反映のため一度再起動して疎通確認
wsl --terminate Ubuntu
wsl -d Ubuntu -- bash -lc '/usr/bin/docker info --format "ServerVersion={{.ServerVersion}}"'
```

---

## 7. 実装前に決める細部・今後の再評価ポイント

1. **終了時の `wsl --terminate Ubuntu` 挙動**: デフォルトで自動終了してメモリを完全回収するか、設定フラグ（`$TERMINATE_WSL_ON_EXIT = $true/$false`）で切り替えられるようにする（設定フラグ化を推奨）。
2. **ヘッドレス 4 視点 PNG レンダリング方式**: GPU なしの軽量コンテナ内で最も安定・高速かつ依存が少ない描画ライブラリ（`trimesh` + `pyrender`/OSMesa、`vtk`/`pyvista`、`matplotlib` 等の比較）を M1 で検証・確定する。
3. **ビューアの認証範囲**: `/mcp` は Bearer トークン必須とし、`/viewer/`（Windows ローカル閲覧用）は `127.0.0.1` 限定待受＋必要に応じてトークンまたはクエリ認証とするか M1 で設計を詰める。
4. **SolidCraft の継続評価**: `SolidCore` カーネルの安定性・外部 STEP 互換性が成熟した段階で、GUI 併用ツールとしての追加導入（同じく EasyEDA 方式トンネル）を再評価する。
