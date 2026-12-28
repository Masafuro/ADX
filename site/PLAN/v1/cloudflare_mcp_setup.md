# Cloudflare API Token & MCP セットアップ手順

> **セキュリティ注意**: 発行した API Token の値は **チャットに貼らない・Git にコミットしない** でください。

---

## 1. Cloudflare ダッシュボードで API Token を作成

1. https://dash.cloudflare.com/profile/api-tokens を開く
2. **「Create Token」** → 一番下の **「Create Custom Token」** → **「Get started」**
3. **Token name**: 例 `antigravity-mcp`（用途が分かりやすい名前）

### Permissions（推奨：まず今回必要な最小構成）

| Scope | Resource | Permission | 用途 |
| :--- | :--- | :--- | :--- |
| `Account` | `Cloudflare Pages` | **`Edit`** | Pages プロジェクト確認・環境変数設定・再デプロイ |
| `Account` | `Turnstile` | **`Edit`** | Turnstile ウィジェット確認・`arle.cc` ホスト名追加 |

> 確認だけ（読み取り専用）で始めたい場合は、どちらも **`Read`** を選べば OK です。後から同じトークンを **Edit** して権限を追加できます。

### 今後の運用で追加しておくと便利な権限（任意）

必要に応じて後から足せます。最初から全部入れる必要はありません。

| Scope | Resource | Permission | 用途 |
| :--- | :--- | :--- | :--- |
| `Account` | `Workers Scripts` | `Edit` | Workers デプロイ・管理 |
| `Account` | `D1` | `Edit` | D1 データベース操作 |
| `Account` | `Workers R2 Storage` | `Edit` | R2 バケット操作 |
| `Zone` | `Zone` | `Read` | ゾーン一覧の参照 |
| `Zone` | `DNS` | `Edit` | DNS レコード管理（対象ゾーンを絞る推奨） |

### Account Resources / Zone Resources

- **Account Resources**: `Include` → **`Apa226@gmail.com's Account`**（`b0e9a7925b192e5f64d64430f70e7b07`）
- **Zone Resources**（`Zone` / `DNS` 権限を付ける場合のみ）: 必要なドメイン（例：`arle.cc`）だけに絞るのが安全です
- **TTL**: 任意（長期運用するなら未設定または適切な期限）

4. **「Continue to summary」** → **「Create Token」**
5. 表示されたトークンを安全な場所（パスワードマネージャー等）に控える（**一度しか表示されません**）

---

## 2. Antigravity での接続方法

### パターン A：`mcp-remote`（stdio ブリッジ）＋ API Token で接続（確実）
Antigravity の [`mcp_config.json`](file:///home/ubuntu/.gemini/config/mcp_config.json) はリモート HTTP サーバーの `url` 項目のみ公式記載されているため、Bearer トークンを確実に渡したい場合は環境変数と `mcp-remote` を介して接続します（トークンはシェル環境や別ファイルに置きます）。

1. シェル（例：`~/.bashrc`）などに環境変数を設定（値は自分で記入）:
   ```bash
   export CLOUDFLARE_API_TOKEN="<発行したトークン>"
   ```
2. `~/.gemini/config/mcp_config.json` にエントリを追加（既存サーバーは消さない）:
   ```json
   "cloudflare-token": {
     "command": "npx",
     "args": [
       "-y",
       "mcp-remote",
       "https://mcp.cloudflare.com/mcp",
       "--header",
       "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}"
     ]
   }
   ```
   ※ もし既存 `cloudflare` プラグインの OAuth 接続と紛らわしければ、確認後にどちらか一方を無効化してください。

> **代替（ローカル CLI）**: `CLOUDFLARE_API_TOKEN` を設定しておけば、同じトークンで **`wrangler` CLI**（`npx wrangler pages ...` 等）からも確実に操作できます。

### パターン B：既存 Cloudflare プラグインの OAuth 再認可を使う
- 左サイドバー **Plugins → Installed → Cloudflare** を一度 **アンインストール → 再インストール（または Authenticate）**
- ブラウザの Cloudflare 同意画面で、**ミニマルではなく `Pages` と `Turnstile` を含めて承認**する

---

## 3. 接続確認（完了したらお知らせください）

接続できたら、こちらから以下を確認します（読み取りのみから開始）：
1. `GET /accounts/b0e9a7925b192e5f64d64430f70e7b07/pages/projects`
2. `GET /accounts/b0e9a7925b192e5f64d64430f70e7b07/challenges/widgets`
