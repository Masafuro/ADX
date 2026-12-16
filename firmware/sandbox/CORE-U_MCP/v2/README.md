<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U MCP v2 (`v2.0.0`) — `CH0` UPDI ＋ `CH1` UART 物理 2ch 統合

**柱 1（`CH0` SerialUPDI 書込＆ゼロタッチ 2 秒自己修復）** と **柱 3（ミニパワーオシロ）** を 1 本の MCP サーバーへ統合した `v2` 実装です。

- **追加 pip パッケージ不要**: Python 3 標準ライブラリ ＋ `pyserial` ＋ 既存 `pymcuprog` のみ
- **全 14 ツール構成**: `v1` の全 9 ツール（ミニパワーオシロ・M5 Button 含む）＋ `CH0` UPDI / Pattern A⇄B 往復の **新 5 ツール**
- **ビルド済フットプリント（`ATtiny1616 @ 10 MHz`）**:
  - [fw/core_u_mcp_fw.hex](fw/core_u_mcp_fw.hex) (`v2.0.0`): Flash **`5,882 B`** (35.9%) / SRAM **`775 B`** (37.8%) *(※ `dt >= 2 ms` 時 `INTREF` `60 µs` 安定化改善済)*
  - [samples/demo_beacon.hex](samples/demo_beacon.hex): Flash **`1,330 B`**（Pattern A 独自 FW 実証用：LED ハートビート＋`CH1` 500 ms テレメトリ・ファン静音保持）
  - [samples/demo_hang_test.hex](samples/demo_hang_test.hex): Flash **`186 B`**（自己修復実証用：意図的フリーズ FW・LED 全点灯固定・`CH1` 完全沈黙・ファン静音保持）

---

## 1. 標準結線（Gate 1 確定構成そのまま）

```text
【給電側】 ACアダプター 5V（直結・checker / アイソレーター非挿入）──────▶ USB-POW
【通信側】 Windows PC ─▶ USB アイソレーター（12Mbps Full-Speed）────────▶ USB-COM
```

- **FAN-4020-PWM-5V**: `黒→Pin 1` / `赤→Pin 17` / `黄(PWM)→Pin 6 (PA4)` / `青(FG)→Pin 4 (PA3)`
- **M5 Button Unit (U027)**: `黒→Pin 11` / `赤→Pin 18 (5V)` / `黄(Signal)→Pin 12 (PC3)` / `白→NC`
  *(※ 同梱の Pattern A サンプル 2 本はどちらも `PA4` を Active-LOW 保持するため、実験中もファンは静かに `0 RPM` 待機します)*

---

## 2. セットアップ ＆ 3 秒セルフテスト

### 2-1. Ubuntu 側ビルド＆モック検証（任意・全 HEX 生成済）
```bash
make -C firmware/sandbox/CORE-U_MCP/v2 all test
```

### 2-2. Windows PowerShell での 2ch セルフテスト
> **💡 `v2` では手動 `pymcuprog` 書き込みすら不要です！**  
> `v1` が入っている状態のまま `v2` MCP サーバーを起動し、AI に `core_u_restore_agent_fw` を呼ばせるだけで `v2.0.0` FW へ自動更新できます（もちろん事前に `pymcuprog` で焼いても OK です）。

```powershell
python .\server\core_u_mcp_server.py --port auto --updi-port auto --self-test
```
`CH0` (`COM25` UPDI) と `CH1` (`COM26` UART) のペア自動検出・ヒューズ読出・ミニオシロ確認まで一気通貫で `SELF-TEST PASSED` が出ます。

### 2-3. Windows 側 Antigravity への MCP 登録（`mcp_config.json`）

```json
{
  "mcpServers": {
    "adx-core-u-v3": {
      "command": "python",
      "args": [
        "C:\\work\\CORE-U_MCP\\v2\\server\\core_u_mcp_server.py",
        "--port",
        "auto",
        "--updi-port",
        "auto"
      ]
    }
  }
}
```

### 2-4. Field Bridge リモート運用（Ubuntu 開発機 ⇄ 現場 Windows 11 / N100 / ラズパイ）

詳細は専用ガイド **[FIELD_BRIDGE.md](../FIELD_BRIDGE.md)**（API 仕様・トラブルシュート・3 層アーキテクチャ解説）を参照してください。

現場 PC に [server/core_u_bridge.py](server/core_u_bridge.py)（単体動作・標準ライブラリ＋`pyserial`＋`pymcuprog` のみ）を常駐させると、Ubuntu 側の `avr-gcc` ビルド・`.hex` 書き込み・MCP 全 14 ツールを LAN 経由で直接実行できます。

1. **現場 PC（Windows 11）でブリッジ起動**
   - **ダブルクリック起動（おすすめ）**: [server/core_u_bridge.py](server/core_u_bridge.py) と [server/start_core_u_bridge.bat](server/start_core_u_bridge.bat) を同じフォルダに置き、`start_core_u_bridge.bat` をダブルクリック（起動時に IPv4 を自動表示、停止・エラー時も勝手に閉じず `y=終了 / r=再起動` を確認）。
   - **コマンド起動（PowerShell / Linux / ラズパイ共通）**:
     ```powershell
     python .\server\core_u_bridge.py --host 0.0.0.0 --port 8765 --token adx-dev-token
     ```
   *(初回起動時に Windows Defender ファイアウォールが出たら「プライベートネットワーク」を許可してください)*

2. **Ubuntu 側から疎通セルフテスト**
   ```bash
   python3 server/core_u_mcp_server.py \
     --remote http://<Windows-IP>:8765 \
     --remote-token adx-dev-token \
     --self-test
   ```

3. **Ubuntu 側 Antigravity への MCP 登録（`mcp_config.json`）**
   ```json
   {
     "mcpServers": {
       "adx-core-u-v3": {
         "command": "python3",
         "args": [
           "/home/ubuntu/AgentWorkspace/Dev/github/ADX/firmware/sandbox/CORE-U_MCP/v2/server/core_u_mcp_server.py",
           "--remote",
           "http://<Windows-IP>:8765",
           "--remote-token",
           "adx-dev-token"
         ]
       }
     }
   }
   ```

---

## 3. 新設 5 ツール（`CH0` UPDI ＆ Pattern A ⇄ B ライフサイクル）

| ツール名 | 役割 |
| :--- | :--- |
| **`core_u_detect_ports`** | `CH342K` の物理 2ch ペア（`CH0`: UPDI `MI_00` / `CH1`: UART `MI_02`）を自動同定（MCU ハング中でも動作） |
| **`core_u_updi_info`** | `CH0` UPDI 経由の生存確認（`1E9421`）＆ ヒューズ読出・自動デコード（`BODCFG`/`OSCCFG`/`SYSCFG0`） |
| **`core_u_flash_hex`** | 任意の Pattern A `.hex` を `CH0` から物理ボタンゼロで書込（`--erase --verify`）＋ 書込直後の `CH1` ログ自動採取 |
| **`core_u_restore_agent_fw`** | **ゼロタッチ 2 秒自己修復**：同梱 `fw/core_u_mcp_fw.hex` を `CH0` から強制書込し、`PING`/`FAN 0`/`SENSE` で完全復帰確認 |
| **`core_u_serial_read`** | Pattern A 独自 FW 稼働中に、`CH1` UART（`115200 8N1`）から生テキストログを任意のミリ秒間キャプチャ |

*(既存 9 ツール：`core_u_info`, `core_u_sense`, `core_u_set_led`, `core_u_set_servo`, `core_u_set_fan`, `core_u_set_idle`, `core_u_run_sweep`, `core_u_wait_button`, `core_u_capture_transient` はすべてそのまま上位互換)*

---

## 4. Windows 側 Antigravity 実験プロンプト（Pattern B ⇄ A ＆ 2 秒自己修復デモ）

**基板に一切手を触れず（物理ボタン・ケーブル抜き差しゼロ）**、以下をそのまま Windows 側 Antigravity に貼り付けて実行してみてください：

```text
MCP サーバー `adx-core-u-v3` (v2.0.0) を使って、物理ボタン・ケーブル操作ゼロでの「Pattern B ⇄ Pattern A 往復 ＆ 意図的フリーズからの 2 秒自律自己修復」実機検証を行ってください。

手順：
1. **デュアルポート認識＆最新版復元**：
   - `core_u_detect_ports` で `CH0 (UPDI)` と `CH1 (UART)` の自動認識を確認する。
   - `core_u_updi_info(read_fuses=true)` でデバイス ID (`1E9421`) とヒューズを確認する。
   - `core_u_restore_agent_fw(fan_safe_stop=true)` を実行し、`v2.0.0` エージェント FW へ自動更新＆初期テレメトリを確認する（所要時間 ms を記録）。
2. **実験 1（Pattern B → Pattern A：`samples/demo_beacon.hex` 焼込＆生ログ観測）**：
   - `core_u_flash_hex(hex_path="samples/demo_beacon.hex", read_uart_ms=2200)` を実行し、書込所要時間と `CH1` からの起動バナー＆`[DEMO_BEACON]` ログを記録する。
   - 追加で `core_u_serial_read(duration_ms=1500)` を実行し、連続稼働中のログ受信を確認する。
3. **実験 2（意図的フリーズ・文鎮化シミュレーション：`samples/demo_hang_test.hex`）**：
   - `core_u_flash_hex(hex_path="samples/demo_hang_test.hex")` で、割り込み禁止・UART 停止・無限ループのフリーズ FW を書き込む（基板のアンバー LED が全点灯で固まる）。
   - `core_u_info` を呼んで、`CH1` UART が完全無応答（エラー／タイムアウト）であることを実証する。
   - 基板に一切触れず `core_u_updi_info()` を呼び、`CH0` UPDI 経由では `1E9421` が変わらず応答することを実証する。
4. **実験 3（ゼロタッチ 2 秒自律自己修復 → ミニパワーオシロ即時復帰）**：
   - `core_u_restore_agent_fw(fan_safe_stop=true)` を実行し、完全フリーズ状態から何秒で `v2.0.0` MCP エージェントへ自律復帰できたか（`total_recovery_ms` / `flash_elapsed_ms`）を記録する。
   - 復帰確認として、ファン停止確認後に `core_u_capture_transient(dt_ms=2, samples=150, trigger="fan", trigger_value=100, save_name="v2_post_recovery_osc")` を実行し、ミニパワーオシロも即座に正常稼働することを実証する。
   - 最後に `core_u_set_fan(pwm_pct=0, wait_ms=1500)` で安全停止を確認する。
5. 全工程のタイムライン・所要時間・ログ抜粋・考察を `results/windows_v2_self_recovery_report.md` にまとめて保存してください。
```

---

## 5. 実機検証結果（2026-12-16 ALL PASS）＆ `v2.1` バックログ

- **詳細レポート**: [results/windows_v2_self_recovery_report.md](results/windows_v2_self_recovery_report.md)
- **復帰直後オシロ波形**: [results/v2_post_recovery_osc.svg](results/v2_post_recovery_osc.svg) / [results/v2_post_recovery_osc.json](results/v2_post_recovery_osc.json)

### 検証サマリー
- **判定**: **全 11 フェーズ ALL PASS（物理操作完全ゼロ・USB-COM アイソレーター経由エラーゼロ）**
- `v1.0.0 → v2.0.0` 自動更新：`total_recovery_ms = 7,453 ms`（書込 `6,977 ms` ＋ 復帰確認 `476 ms`）
- `demo_beacon.hex` 焼込＆生ログ観測：`t = 3 ms` で起動バナー捕捉、`seq = 0..20` 欠損ゼロ連続受信
- `demo_hang_test.hex` 意図的フリーズ → `CH1` 無応答実証 → `CH0` UPDI `1E9421` 生存確認 → **`total_recovery_ms = 7,472 ms`** で完全自律復旧
- 復帰直後ミニオシロ（`0→100%`, `2 ms × 150`）：`elapsed_ms = 298 ms`（ドリフト `0 ms`）、`VBUS min = 5,043 mV`、`IBUS peak = 653 mA`、**`VDD = 3,290–3,290 mV`（全 150 点で `Δ0 mV`、`INTREF 60 µs` 改善を実証）**

### 次回改修（`v2.1` バックログ・現時点は記録のみ）
1. `pymcuprog` のインプロセス `import` 化 ＋ UPDI `230400 bps` オプションによる自己修復高速化（`7.47 s → ~2.5–3 s` 目標）
2. `core_u_serial_read` への `flush_before_read` オプション追加
3. ポート占有（`PermissionError`）時のエラーメッセージ明示化

