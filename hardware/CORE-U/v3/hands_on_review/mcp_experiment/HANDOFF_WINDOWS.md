<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# CORE-U v3 × Windows Antigravity MCP 実験ハンドオフ手順書

このパックは、**追加の pip パッケージ不要**（すでに導入済みの `pymcuprog` + `pyserial` のみ）で、Windows 側の Antigravity から実機 `ADX CORE-U v3` を MCP ツールとして直接操作・計測・結果保存するための実験セットです。

---

## 0. パック構成

| ファイル | 役割 |
| :--- | :--- |
| [fw/core_u_mcp_fw.hex](fw/core_u_mcp_fw.hex) | 統合 MCP エージェント FW（LED / `VDD`・`VBUS`・`IBUS` / `MG90S` サーボ / `FAN-4020` 25kHz PWM＋RPM を 1 本で切替制御） |
| [fw/core_u_mcp_fw.c](fw/core_u_mcp_fw.c) | 上記 FW の C ソース（`ATtiny1616 @ 10 MHz`、`TCA0`/`TCB0`/`TCB1`/`TCD0` 競合ゼロ構成） |
| [core_u_mcp_server.py](core_u_mcp_server.py) | Python 標準ライブラリ＋`pyserial` のみの STDIO MCP サーバー（全 7 ツール＋`auto` ポート検出＋結果 JSON 自動保存） |

*(Windows 側へは `mcp_experiment/` フォルダごとコピー、または `git pull` で持って行ってください。例：`C:\work\mcp_experiment\`)*

---

## 1. CORE-U v3 へ統合 MCP ファームウェアを書き込む（Windows PowerShell）

`USB-POW`（5V）と `USB-COM`（PC）を両方接続し、**`miniterm` などのシリアルモニタは閉じた状態**で実行します：

```powershell
pymcuprog write -t uart -u COM25 -d attiny1616 -f .\fw\core_u_mcp_fw.hex --erase --verify
```
- 書き込み完了直後に左下アンバー `MCU LED` が一瞬パッと光ってから薄く点灯すれば起動 OK です。

---

## 2. Antigravity 登録前の 3 秒セルフテスト（PowerShell）

```powershell
python .\core_u_mcp_server.py --port auto --self-test
```
*(もし `auto` で見つからない場合は `--port COM26` のように `CH1` の COM 番号を直接指定してください)*

- `=== SELF-TEST PASSED ===` と表示され、アンバー `MCU LED` が一瞬明るく光って戻れば **ハード＆シリアル連携は 100% 準備完了** です！

---

## 3. Windows 側 Antigravity への MCP 登録

Windows 側の `%USERPROFILE%\.gemini\config\mcp_config.json` を開き、`mcpServers` に以下を追加してください（パスは Windows 側に置いた実際の場所に合わせて書き換えてください）：

```json
{
  "mcpServers": {
    "adx-core-u-v3": {
      "command": "python",
      "args": [
        "C:\\work\\mcp_experiment\\core_u_mcp_server.py",
        "--port",
        "auto"
      ]
    }
  }
}
```

- 登録後、Antigravity 側で MCP をリロード（または新しい会話を開く）し、`adx-core-u-v3` の 7 ツールが見えていれば準備完了です：
  - `core_u_info` / `core_u_sense` / `core_u_set_led` / `core_u_set_servo` / `core_u_set_fan` / `core_u_set_idle` / `core_u_run_sweep`

---

## 4. Windows 側 Antigravity にそのまま貼る実験プロンプト

### パターン A：`FAN-4020-PWM-5V` を繋いだまま試す場合（おすすめ）
> 以下のプロンプトをそのまま Windows 側 Antigravity に貼り付けて実行してください：

```text
MCP サーバー `adx-core-u-v3` を使って、実機 ADX CORE-U v3（現在 CN1001 に 5V 4ピン PWM ファン FAN-4020-PWM-5V が接続中）のハードウェア自動実験を行ってください。

手順：
1. `core_u_info` と `core_u_sense` で接続と初期状態（VDD / VBUS / IBUS）を確認する。
2. `core_u_set_led` でアンバー LED を 255 → 0 → 32 と操作し、電流変化（mA）を記録する。
3. `core_u_run_sweep` で `target="fan"`, `values=[0, 20, 40, 60, 80, 100]`, `settle_ms=2000`, `spinup_kick=true`, `save_name="fan_sweep_mcp"` を実行し、PWM・RPM・VBUS・IBUS の特性カーブを取得する。
4. （任意）`core_u_set_fan` で 10% (`spinup_kick=true` と `spinup_kick=false`) の起動挙動の違いも試して比較する。
5. 最後に `core_u_set_idle` で安全に停止したことを確認する。
6. 取得したデータをもとに、結果サマリー（表・気づき・電源インピーダンス推定など）を `mcp_experiment/results/windows_mcp_report.md` にまとめて保存してください。
```

### パターン B：`MG90S` サーボに差し替えて試す場合

```text
MCP サーバー `adx-core-u-v3` を使って、CN1001 Pin 6 に接続した MG90S サーボの自動実験を行ってください。
1. `core_u_info` と `core_u_sense` で初期状態を確認。
2. `core_u_run_sweep` で `target="servo"`, `values=[30, 90, 150, 90]`, `settle_ms=600`, `save_name="servo_sweep_mcp"` を実行。
3. `core_u_set_idle` で脱力・停止を確認し、結果を `mcp_experiment/results/windows_mcp_servo_report.md` にまとめてください。
```

---

## 5. Ubuntu 側への持ち帰り

Windows 側での実験が終わったら、生成された `mcp_experiment/results/` 内のファイル（`fan_sweep_mcp.json` / `windows_mcp_report.md` 等）を Ubuntu 側の同じ場所：

```text
hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/
```

へ戻して教えていただければ、こちらで [experiment_log.md](../experiment_log.md) への統合・比較分析まで一気に仕上げます！
