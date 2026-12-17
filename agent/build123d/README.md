<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# build123d Agent 基盤（WSL2 Docker ＋ 非・常駐リバーストンネル）

Ubuntu（LXD コンテナ）上の AI エージェント（Antigravity）から、Windows 11 GPU マシンの **WSL2 内 Docker コンテナ** 上で `build123d`（OpenCASCADE）を安全（二重隔離・非・常駐）に実行し、STEP / STL / 3MF / GLB・4 視点 PNG を生成するためのツール一式です。

設計背景・選定理由・マイルストーン計画は [AI_3DCAD_BUILD123D_AGENT_PLAN.md](../../memo/PLAN/AI_3DCAD_BUILD123D_AGENT_PLAN.md) を参照してください。

---

## ディレクトリ構成

- **`docker/`**: 非 root・権限全剥奪コンテナ定義（`Dockerfile`, `requirements.txt`, `runner.py`, `server.py`, `viewer/index.html`）
- **`win/`**: Windows 側オンデマンド起動ランチャー（`start_build123d_bridge.bat`, `start_build123d_bridge.ps1`, `bridge.config.example.ps1`）
- **`ubuntu/`**: Ubuntu 側ツール（オフライン待機対応 MCP stdio ブリッジ `build123d_mcp_stdio.mjs` / 疎通診断 `check_bridge.sh`）

---

## クイックセットアップ

### 1. Windows 側（初回のみ：M0 — WSL2 に素の Docker Engine を導入）

Docker Desktop は不要です。PowerShell で以下を実行します：

```powershell
wsl -d Ubuntu -- bash -lc 'sudo apt-get update && sudo apt-get install -y docker.io && sudo usermod -aG docker "$USER" && sudo systemctl enable --now docker && /usr/bin/docker --version'
wsl --terminate Ubuntu
wsl -d Ubuntu -- bash -lc '/usr/bin/docker info --format "ServerVersion={{.ServerVersion}}"'
```

### 2. トークン設定（Windows / Ubuntu 共通のランダムトークン）

1. Windows 側で `agent\build123d\win\bridge.config.example.ps1` を `bridge.config.local.ps1` にコピーし、`$MCP_TOKEN` を設定（`$UBUNTU_HOST = "AG-G3"`、`$MCP_PORT = 3031`）。
2. Ubuntu 側で同じトークンを保存（権限 `600`）：
   ```bash
   mkdir -p ~/.config/build123d-bridge
   printf '%s\n' '<同じMCP_TOKEN>' > ~/.config/build123d-bridge/token
   chmod 600 ~/.config/build123d-bridge/token
   ```

### 3. 起動と確認

1. Windows 側で `agent\build123d\win\start_build123d_bridge.bat` を実行（初回は Docker イメージを自動ビルドします）。
2. Ubuntu 側で診断スクリプトを実行：
   ```bash
   ./agent/build123d/ubuntu/check_bridge.sh 3031
   ```
3. Windows のブラウザで `http://localhost:3031/viewer/` を開くと、生成された 3D モデルを RTX 4090 の WebGL で確認＆STEP/3MF ダウンロードできます。
4. 作業終了時は Windows のターミナルで `Ctrl+C` を押すとコンテナ停止・ポート `3031` 閉鎖まで自動で完了します。
