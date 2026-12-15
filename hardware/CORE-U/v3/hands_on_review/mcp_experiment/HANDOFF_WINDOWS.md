<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# CORE-U v3 × Windows Antigravity MCP 実験ハンドオフ手順書

> **📌 開発ディレクトリ移行のお知らせ**  
> 本フォルダは CORE-U v3 初回ハンズオン検証の記録（`v0.1.0` 実測ベンチマーク：[results/](results/)）として保持します。  
> 以降の正式な継続開発および最新 `v1`（ミニパワーオシロ＋M5 Button 対応）は **[firmware/sandbox/CORE-U_MCP/v1/](../../../../../firmware/sandbox/CORE-U_MCP/v1/README.md)** を参照してください。

このパックは、**追加の pip パッケージ不要**（すでに導入済みの `pymcuprog` + `pyserial` のみ）で、Windows 側の Antigravity から実機 `ADX CORE-U v3` を MCP ツールとして直接操作・計測・結果保存するための実験セットです。

---

## 0. パック構成

| ファイル | 役割 |
| :--- | :--- |
| [fw/core_u_mcp_fw.hex](fw/core_u_mcp_fw.hex) | 統合 MCP エージェント FW `v0.2.0`（LED / `VDD`・`VBUS`・`IBUS` / サーボ / 25kHz ファン＋RPM / **ミニパワーオシロ `CAP`** / **M5 Button `PC3`**、Flash `5,862 B` / RAM `775 B`） |
| [fw/core_u_mcp_fw.c](fw/core_u_mcp_fw.c) | 上記 FW の C ソース（`ATtiny1616 @ 10 MHz`、`TCA0`/`TCB0`/`TCB1`/`TCD0` 競合ゼロ構成） |
| [core_u_mcp_server.py](core_u_mcp_server.py) | Python 標準ライブラリ＋`pyserial` のみの STDIO MCP サーバー `v0.2.0`（全 9 ツール＋`auto` ポート検出＋JSON＆**SVG 波形自動保存**） |

### M5 Button Unit（U027）の安全な 2 本結線ガイド（ファン接続のまま追加 OK）

> **⚠️ 3.3V 保護の重要ポイント：Grove ケーブルの赤線（5V）は繋がないでください！**  
> M5Stack Button Unit (`U027`) は内部で「赤(5V) → 10kΩ プルアップ → 白(信号)」が繋がっています。完全パッシブ部品（IC なし）のため、**赤線をオープン**にして `ATtiny1616` の内蔵 3.3V プルアップで受けるのが最も安全です。

| 接続機器 | 配線色 | `CN1001` ピン | MCU ピン | 備考 |
| :--- | :--- | :--- | :--- | :--- |
| **FAN-4020-PWM-5V** *(既存)* | 黒 / 赤 / 黄 / 青 | `Pin 1` / `17` / `6` / `4` | `GND` / `5V` / `PA4` / `PA3` | そのまま接続維持 |
| **M5 Button Unit (U027)** | **黒 (GND)** | **`Pin 11 (GND)`** | `GND` | `Pin 12` のすぐ隣 |
| **M5 Button Unit (U027)** | **白 (Signal)** | **`Pin 12 (CS)`** | **`PC3`** | 内蔵 3.3V プルアップ（押下で Active-LOW） |
| **M5 Button Unit (U027)** | 赤 (5V) / 黄 (NC) | **未接続（オープン）** | — | 5V 印加防止のため挿さない *(Dual Button の場合は黄も必要なら別ピンへ)* |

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

- 登録後、Antigravity 側で MCP をリロード（または新しい会話を開く）し、`adx-core-u-v3` の **9 ツール** が見えていれば準備完了です：
  - 基本 7 ツール：`core_u_info` / `core_u_sense` / `core_u_set_led` / `core_u_set_servo` / `core_u_set_fan` / `core_u_set_idle` / `core_u_run_sweep`
  - **v0.2 追加 2 ツール**：`core_u_wait_button`（M5 Button 押下待機） / `core_u_capture_transient`（ミニパワーオシロ＋SVG 自動保存）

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

### パターン C（v0.2 新機能）：ミニパワーオシロ ＆ M5 Button トリガ実機実験

```text
MCP サーバー `adx-core-u-v3` (v0.2.0) を使って、FAN-4020-PWM-5V と M5 Button Unit (Pin 11 GND / Pin 12 PC3) を接続した ADX CORE-U v3 のミニパワーオシロ実験を行ってください。

手順：
1. `core_u_info` と `core_u_sense` で v0.2.0 接続・初期状態（`btn_pressed` / `btn_count` 含む）を確認する。
2. `core_u_set_fan(pwm_pct=0, wait_ms=3000)` でファンを完全停止（0 RPM）にする。
3. **実験 1（ステップ起動 0% → 100% 突入波形）**：
   `core_u_capture_transient` を `dt_ms=2`, `samples=150`（300 ms 窓）, `trigger="fan"`, `trigger_value=100`, `save_name="osc_fan_0_to_100"` で実行し、VBUS 最小値・サグ量・IBUS ピーク・VDD 最小値を解析する。
4. 再度 `core_u_set_fan(pwm_pct=0, wait_ms=3000)` で完全停止し、**実験 2（低デューティ 0% → 10% 起動波形）**：
   `core_u_capture_transient` を `dt_ms=5`, `samples=150`（750 ms 窓）, `trigger="fan"`, `trigger_value=10`, `save_name="osc_fan_0_to_10"` で実行し、UVLO 発振やサグの有無を解析する。
5. 再度 `core_u_set_fan(pwm_pct=0, wait_ms=2500)` で完全停止した後、**実験 3（M5 Button 物理トリガ撮影）**：
   ユーザーに「15 秒以内に M5 Button を押してください」と案内しつつ、`core_u_capture_transient` を `dt_ms=2`, `samples=150`, `trigger="fan"`, `trigger_value=100`, `wait_for_button=true`, `button_timeout_ms=15000`, `save_name="osc_btn_triggered_fan"` で実行する。
6. 最後に `core_u_set_fan(pwm_pct=0, wait_ms=1000)` で安全にファンを停止する。
7. 取得した波形サマリーと生成された SVG ファイル一覧・物理考察を `mcp_experiment/results/windows_oscilloscope_report.md` にまとめて保存する。
```

---

## 5. Ubuntu 側への持ち帰り

Windows 側での実験が終わったら、生成された `mcp_experiment/results/` 内のファイル（`fan_sweep_mcp.json` / `windows_mcp_report.md` 等）を Ubuntu 側の同じ場所：

```text
hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/
```

へ戻して教えていただければ、こちらで [experiment_log.md](../experiment_log.md) への統合・比較分析まで一気に仕上げます！
