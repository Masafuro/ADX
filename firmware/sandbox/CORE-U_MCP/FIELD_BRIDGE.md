<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U Field Bridge ガイド（`v0.1`: LAN HTTP 方式）

**ADX CORE-U Field Bridge（フィールドブリッジ）**は、USB 接続された CORE-U v3（`CH0` SerialUPDI ＋ `CH1` UART）を現場端末側でローカル制御し、LAN / VPN 越しの AI エージェント・開発マシンへ薄い JSON API として中継する仕組みです。

- **現行実装**: [v2/server/core_u_bridge.py](v2/server/core_u_bridge.py)（単体動作・Python 3 標準ライブラリ ＋ `pyserial` ＋ `pymcuprog` のみ）
- **Windows 起動バッチ**: [v2/server/start_core_u_bridge.bat](v2/server/start_core_u_bridge.bat)（IPv4 自動表示・`y` 確認終了・`r` 再起動）
- **リモートクライアント**: [v2/server/core_u_mcp_server.py](v2/server/core_u_mcp_server.py)（`--remote` オプションで既存 14 ツールがそのまま動作）
- **自動検証**: [v2/server/test_bridge_loopback.py](v2/server/test_bridge_loopback.py)（`make -C v2 test` に統合済）

---

## 1. 位置づけ：3 層アーキテクチャ（大脳 — 脳幹 — 脊髄）

Field Bridge は単なる開発時の利便ツールにとどまらず、工場・現場展開における **「高度な AI 計算機の隔離」と「物理安全」の両立** を担う中間層です。

```mermaid
flowchart LR
    subgraph T1["Tier 1: 大脳（隔離エリア / 開発 Ubuntu / AI サーバー）"]
        AI["AI エージェント / LLM"]
        MCP["core_u_mcp_server.py\n(--remote)"]
        GCC["avr-gcc ビルド\n(.hex 生成)"]
        AI --> MCP
        GCC --> MCP
    end

    subgraph T2["Tier 2: 脳幹 / Field Bridge（現場 Windows 11 / N100 / ラズパイ）"]
        BR["core_u_bridge.py\n(薄い HTTP JSON 中継・監査ログ)"]
        PYM["ローカル pymcuprog\n(CH0 UPDI)"]
        PYS["ローカル pyserial\n(CH1 UART)"]
        BR --> PYM
        BR --> PYS
    end

    subgraph T3["Tier 3: 脊髄（CORE-U v3 / ATtiny1616）"]
        MCU["ATtiny1616 + eFuse\n(物理安全・Safe State)"]
    end

    MCP <-->|"LAN / VPN\nHTTP JSON + Bearer Token"| BR
    PYM -->|"USB CH0 (UPDI)"| MCU
    PYS <-->|"USB CH1 (UART)"| MCU
```

### なぜ「生シリアル転送」ではなく「薄い HTTP API ブリッジ」か

| 観点 | Field Bridge（薄い HTTP API） | 生シリアル TCP 転送 (`ser2net` 等) / USB-IP |
| :--- | :--- | :--- |
| **`CH0` UPDI 書込安定性** | **◎** `.hex` テキストだけ転送し、`pymcuprog` は現場 PC でローカル実行（BREAK・タイミング劣化ゼロ） | △〜× BREAK 信号伝搬・遅延・USB 抜き差し再接続で不安定になりやすい |
| **現場 PC のメンテ負荷** | **◎** 現場側は 7 個の基本操作だけで固定。AI 側でツールや FW が増えても現場更新ほぼ不要 | ○〜△ ドライバ／カーネルモジュール依存が増える |
| **OS 非依存性** | **◎** Windows 11 / 産業用 N100 (Ubuntu) / Raspberry Pi で **同一コード** がそのまま動作 | △ OS ごとの手順差が大きい |
| **物理安全との整合** | **◎** LAN 断や現場 PC 停止時は Tier 3（CORE-U 柱 4 Watchdog / eFuse）がミリ秒単位で安全停止 | — |

---

## 2. クイックスタート

### 2-1. 現場側 PC（Windows 11）で Field Bridge を起動

#### 方法 A：バッチでダブルクリック起動（おすすめ）
1. [v2/server/core_u_bridge.py](v2/server/core_u_bridge.py) と [v2/server/start_core_u_bridge.bat](v2/server/start_core_u_bridge.bat) の **2 ファイルだけ** を現場 PC の任意フォルダ（例：`C:\Users\User\Documents\AntogravityApp\`）へ配置する。
2. 必要なら `start_core_u_bridge.bat` 先頭の `BRIDGE_PORT` / `BRIDGE_TOKEN` を編集する（既定：`8765` / `adx-dev-token`）。
3. `start_core_u_bridge.bat` をダブルクリックする。
   - 起動時にこの PC の IPv4 アドレス候補と待受 URL が表示されます。
   - 初回のみ Windows Defender ファイアウォールの確認が出たら **「プライベート ネットワーク」を許可** してください。
   - エラー停止・`Ctrl+C` 停止（※ `cmd.exe` の確認で `N` 選択時）でもウィンドウは勝手に閉じず、`終了しますか？ [y=終了 / r=再起動]:` で待機します。

#### 方法 B：コマンドライン起動（Windows / Linux / 産業用 N100 / ラズパイ共通）
```bash
python3 core_u_bridge.py --host 0.0.0.0 --port 8765 --token adx-dev-token
```

主な起動オプション：
- `--host`（既定 `0.0.0.0` / 環境変数 `CORE_U_BRIDGE_HOST`）
- `--port`（既定 `8765` / 環境変数 `CORE_U_BRIDGE_PORT`）
- `--token`（任意 Bearer トークン / 環境変数 `CORE_U_BRIDGE_TOKEN`）
- `--uart-port` / `--updi-port`（既定 `auto` / 固定時は `COM26`, `/dev/ttyACM1` 等を指定）
- `--device-id`（既定 `default` / 環境変数 `CORE_U_DEVICE_ID`）
- `--mock`（実機なしループバック検証用モック）

---

### 2-2. 大脳側 PC（Ubuntu 開発機など）から疎通テスト

Ubuntu 側には `pyserial` や `pymcuprog` がなくても `--remote` モードが動作します。

```bash
# 1. ヘルスチェック（認証不要）
curl -s http://<現場PCのIP>:8765/v1/health

# 2. デュアルチャネル＆ミニオシロ一括セルフテスト
python3 firmware/sandbox/CORE-U_MCP/v2/server/core_u_mcp_server.py \
  --remote http://<現場PCのIP>:8765 \
  --remote-token adx-dev-token \
  --self-test
```

`=== SELF-TEST PASSED ===` が出れば、`CH0` UPDI（ヒューズ読出・`.hex` 書込・自己修復）と `CH1` UART（操作・計測・ミニパワーオシロ）の両方が LAN 越しに開通しています。

---

### 2-3. Ubuntu 側 Antigravity への MCP 登録（`mcp_config.json`）

```json
{
  "mcpServers": {
    "adx-core-u-v3": {
      "command": "python3",
      "args": [
        "/home/ubuntu/AgentWorkspace/Dev/github/ADX/firmware/sandbox/CORE-U_MCP/v2/server/core_u_mcp_server.py",
        "--remote",
        "http://192.168.68.32:8765",
        "--remote-token",
        "adx-dev-token"
      ]
    }
  }
}
```

登録後は、Ubuntu 側の Antigravity から以下のサイクルが 1 台で完結します：
1. Ubuntu 上で C コード編集 → `make` で `avr-gcc` ビルド（`.hex` 生成）
2. `core_u_flash_hex` で `.hex` を Field Bridge 経由で現場 CORE-U へ UPDI 書込
3. `core_u_serial_read` / `core_u_capture_transient` で挙動・電力波形を計測
4. 万一フリーズしても `core_u_restore_agent_fw` でリモート自己修復

---

## 3. HTTP API リファレンス（`v1`）

- **認証**: `--token` 設定時、`/v1/health` 以外の全エンドポイントで `Authorization: Bearer <token>`（または `X-Auth-Token: <token>`）が必須。
- **複数台対応の予約**: パスに `{device_id}` を含めています（現行単体運用では `default`）。
- **排他制御**: デバイス単位の `threading.Lock` により、UART と UPDI の競合を防止します。

| Method | Path | Request JSON | 役割 |
| :---: | :--- | :--- | :--- |
| `GET` | `/v1/health` | — | 生存確認・ホスト名・OS・稼働秒数・認証有無 |
| `GET` | `/v1/devices` | — | 登録済み論理デバイス一覧 |
| `GET` | `/v1/devices/{id}/ports` | — | `CH342K` の `CH0(UPDI)` / `CH1(UART)` ポート自動検出 |
| `POST` | `/v1/devices/{id}/uart/command` | `{"cmd": "SENSE", "timeout_s": 2.0}` | `CH1` UART へ 1 行コマンド送信し JSON 応答を取得 |
| `POST` | `/v1/devices/{id}/uart/read_raw` | `{"duration_ms": 1500, "send_text": null, "max_lines": 50}` | Pattern A FW 稼働中の `CH1` 生テキストログ採取 |
| `POST` | `/v1/devices/{id}/uart/flush` | `{}` | `CH1` UART 受信バッファのクリア |
| `POST` | `/v1/devices/{id}/updi/ping` | `{}` | `CH0` UPDI `pymcuprog ping`（`1E9421` 確認） |
| `POST` | `/v1/devices/{id}/updi/fuses` | `{}` | `CH0` UPDI ヒューズ 9 バイト読出＆デコード |
| `POST` | `/v1/devices/{id}/updi/flash` | `{"filename": "fw.hex", "hex_content": "...", "erase": true, "verify": true}` | Intel HEX テキストを受信し一時ファイル経由で `pymcuprog write` 実行 |

### レスポンス形式とエラーコード

- **成功 (`200 OK`)**: `{"ok": true, "data": { ... }, "uart_port": "COM26", "updi_port": "COM25"}`
- **失敗**: `{"ok": false, "error": "...", "error_type": "..."}`
  - `400`: 不正なパラメータ / Intel HEX 形式エラー（`ValueError`）
  - `401`: トークン不一致・未指定（`PermissionError`）
  - `404`: 未知の `device_id` またはパス
  - `409`: COM ポートが他アプリに占有されている（`PermissionError`）
  - `504`: MCU 無応答タイムアウト（`TimeoutError` — Pattern A / ハング実証でも正常に伝搬）
  - `500`: その他実行時エラー（`pymcuprog` 失敗など）

### 監査ログ（現場 PC コンソール出力例）
```text
[10:13:27][adx-core-u-bridge] 192.168.68.10 POST /v1/devices/default/updi/flash (file=demo_beacon.hex bytes=3680) -> 200 (3610 ms)
[10:13:31][adx-core-u-bridge] 192.168.68.10 POST /v1/devices/default/uart/command (cmd='SENSE') -> 200 (18 ms)
```

---

## 4. 実機疎通記録（2026-12-16 PASS）

- **大脳側**: Ubuntu ミニPC（`core_u_mcp_server.py --remote`）
- **現場側**: Windows 11（`DESKTOP-DC4MIBU`, `start_core_u_bridge.bat`, `192.168.68.32:8765`, Bearer 認証有効）
- **結果**: **SELF-TEST 5/5 PASS**（現場側 USB 配線修正後も **Field Bridge 再起動ゼロ** で自動検出復帰）
  - `CH0(UPDI) = COM25` / `CH1(UART) = COM26`
  - `UPDI device_id = 1E9421`, `BODCFG = 0x00 (DIS)`
  - `CH1` FW = `core-u-v3-mcp v2.0.0`, `VDD = 3,290 mV`, `VBUS = 5,126 mV`, `IBUS = 7 mA`
  - ミニパワーオシロ 30 点: `VDD = 3,290–3,290 mV`（揺らぎ `0 mV`）

---

## 5. トラブルシューティング

### 症状 1：`CH0(UPDI)=None CH1(UART)=None` / `"ports": []` になる
- **切り分けコマンド（Windows PowerShell）**:
  ```powershell
  Get-PnpDevice -Class Ports -Status OK | Format-Table FriendlyName,InstanceId -AutoSize
  ```
- ここで何も出ない場合、Field Bridge ではなく **Windows OS まで USB データ信号（D+/D-）が届いていません**。以下を確認してください：
  1. `USB-COM` と `USB-POW` の挿し間違いがないか（PC と繋ぐのは `USB-COM`）
  2. USB ハブのポート電源スイッチ・PC 側接続、USB アイソレーターの向き
  3. 充電専用 USB-C ケーブルになっていないか（一度 PC 直結で接続音が鳴るか確認）
- 配線復帰後、**Field Bridge の再起動は不要**です（次のリクエストで自動再スキャンします）。

### 症状 2：Ubuntu 側から `Cannot reach remote CORE-U bridge` になる
- Windows PC 側で `ipconfig` の IPv4 アドレスが変わっていないか確認する（`start_core_u_bridge.bat` 起動時の表示でも確認可能）。
- Windows Defender ファイアウォールで `python.exe` の **プライベート ネットワーク** 着信が許可されているか確認する。

### 症状 3：`HTTP 409` / `port is busy or in use`
- Tera Term / Arduino IDE / 別ターミナル / 旧 MCP サーバーが `COM25` または `COM26` を開いたままになっています。該当アプリを閉じてから再実行してください。

### 症状 4：`HTTP 401 Unauthorized`
- 現場側 `--token`（または `.bat` 内の `BRIDGE_TOKEN`）と、Ubuntu 側 `--remote-token` が一致しているか確認してください。

---

## 6. 将来の工場展開に向けた拡張メモ（現時点では未実装・設計余地のみ確保）

1. **1 台の現場 PC への複数 CORE-U 接続**: `CH342K` の USB シリアル番号（例：`5D1C113280`）やロケーション ID を `device_id` へ紐づける設定ファイル（`devices.json`）を追加するだけで、`/v1/devices/{device_id}/...` API を壊さず多台数化可能。
2. **`pymcuprog` インプロセス化による自己修復高速化**: Field Bridge は常駐プロセスのため、`pymcuprog` を初回インプロセス `import` 化＋`230400 bps` オプション化すれば、書込時のサブプロセス起動コスト（約 `2.9 s`）を削減可能。
3. **工場 OT / IT 境界への対応**: インバウンド開放が禁止された工場網では、JSON 契約を変えずに通信経路だけを **WireGuard / Tailscale VPN** または **現場側起点のアウトバウンド WebSocket / mTLS** へ差し替え可能。
4. **現場側フェイルセーフ強化**: 大脳側からのハートビート断やブリッジ終了時に、CORE-U へ安全停止コマンドを送る補助ガード（Tier 3 の自律 Watchdog と二段構え）。
