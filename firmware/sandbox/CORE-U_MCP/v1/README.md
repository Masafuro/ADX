<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U MCP v1 (`v1.0.0`)

**ミニパワーオシロ（過渡 `VBUS`/`IBUS` 波形キャプチャ＋SVG 自動描画）** と **M5 Button Unit（物理トリガ入力）** を統合した、ADX CORE-U v3 用 MCP サーバー＆エージェント FW の `v1` 実装です。

- **追加 pip パッケージ不要**: Python 3 標準ライブラリ ＋ `pyserial`（＋書込用の `pymcuprog`）のみで動作
- **実測フットプリント（`ATtiny1616 @ 10 MHz`）**:
  - Flash: **`5,862 B`** / `16,384 B`（**35.8%**）
  - SRAM: **`775 B`** / `2,048 B`（**37.8%**、150 サンプル波形バッファ込み）

---

## 1. 構成ファイル

| パス | 役割 |
| :--- | :--- |
| [fw/core_u_mcp_fw.c](fw/core_u_mcp_fw.c) | ATtiny1616 統合 MCP エージェント FW ソース（`v1.0.0`） |
| [fw/core_u_mcp_fw.hex](fw/core_u_mcp_fw.hex) | ビルド済 HEX（`pymcuprog` ですぐ書き込み可能） |
| [server/core_u_mcp_server.py](server/core_u_mcp_server.py) | STDIO JSON-RPC 2.0 MCP サーバー（全 9 ツール・`--port auto`・JSON＆SVG 自動保存） |
| [Makefile](Makefile) | `make all`（ビルド＋サイズ確認） / `make test`（オフライン `--mock` 検証） |
| [REVIEW_REPORT.md](REVIEW_REPORT.md) | **v1 技術レビュー**（電源インピーダンス切り分け・8-bit ミニオシロ計装レビュー・5V3A/2A 検証計画） |
| [TEST_GATE1_DIRECT_POWER.md](TEST_GATE1_DIRECT_POWER.md) | **Windows 試験指示書（Gate 1）**：`USB-POW` 直結給電 Before/After 比較 ＆ ヒューズ確認 |
| `results/` | 実機実験の計測 JSON・SVG 波形グラフ・レポート保存先 |

---

## 2. ハードウェア結線ガイド（ファン ＋ M5 Button Unit）

> **✅ 実機検証済（2026-12-16）: M5 Button Unit (`U027`) の正しい結線**  
> U027 内部には **`R1 = 10 kΩ`（5V 側）/ `R2 = 20 kΩ`（GND 側）の 5V→3.3V 分圧回路** が組み込まれています。  
> - **赤線（`5V`）は接続が必要**です（未接続だと `R2 = 20 kΩ` に MCU 内蔵プルアップが負けて常時 LOW 固定になります。`5.25 V` 給電時でも分圧により信号線は **`3.4〜3.5 V`** に収まり、`ATtiny1616` の定格内で安全に動作します）。
> - **信号線は「黄」** です（Grove Port B 準拠：白は NC）。

| 接続機器 | 配線色 | `CN1001` ピン | MCU ピン | 役割・備考 |
| :--- | :--- | :--- | :--- | :--- |
| **FAN-4020-PWM-5V** | 黒 / 赤 / 黄 / 青 | `Pin 1` / `17` / `6` / `4` | `GND` / `5V` / `PA4` / `PA3` | 25 kHz PWM (`TCD0`) ＋ FG 回転数 (`PORTA`) |
| **M5 Button Unit (U027)** | **黒 (GND)** | **`Pin 11 (GND)`** | `GND` | `Pin 12` のすぐ隣 |
| **M5 Button Unit (U027)** | **赤 (5V)** | **`Pin 18`（等 `5V`）** | `5V (VBUS_PROT)` | 内部 `10k/20k` 分圧基準（`5.25V → ~3.5V`） |
| **M5 Button Unit (U027)** | **黄 (Signal)** | **`Pin 12 (CS)`** | **`PC3`** | ボタン信号（押下で Active-LOW） |
| **M5 Button Unit (U027)** | 白 (NC) | **未接続（オープン）** | — | U027 側 NC |

---

## 3. ビルド・書き込み・セルフテスト

### 3-1. Ubuntu 側でのビルド＆オフライン検証（任意・HEX は生成済）
```bash
make -C firmware/sandbox/CORE-U_MCP/v1 all test
```

### 3-2. Windows 側での FW 書き込み（PowerShell）
`USB-POW`（5V）と `USB-COM`（PC）を接続し、シリアルモニタを閉じた状態で `CH0`（例：`COM25`）へ書き込みます：
```powershell
pymcuprog write -t uart -u COM25 -d attiny1616 -f .\fw\core_u_mcp_fw.hex --erase --verify
```

### 3-3. 3 秒セルフテスト（PowerShell）
```powershell
python .\server\core_u_mcp_server.py --port auto --self-test
```
`=== SELF-TEST PASSED ===` とミニパワーオシロの簡易サマリーが表示されれば準備完了です。

---

## 4. Antigravity への MCP 登録

Windows 側の `%USERPROFILE%\.gemini\config\mcp_config.json` に以下を登録します（パスは実際の配置先に合わせてください）：

```json
{
  "mcpServers": {
    "adx-core-u-v3": {
      "command": "python",
      "args": [
        "C:\\work\\CORE-U_MCP\\v1\\server\\core_u_mcp_server.py",
        "--port",
        "auto"
      ]
    }
  }
}
```

### 提供ツール一覧（全 9 ツール）

| ツール名 | 機能 |
| :--- | :--- |
| `core_u_info` | 接続・FW バージョン (`1.0.0`)・オシロ容量 (`cap_max=150`)・COM ポート確認 |
| `core_u_sense` | `VDD` / `VBUS` / `IBUS` / `RPM` / `LED` / `mode` / `btn_pressed`・`btn_count` 取得 |
| `core_u_set_led` | オンボードアンバー LED（`PB4`）の PWM 輝度制御 (`0..255`) |
| `core_u_set_servo` | RC サーボ（`PA4`, 50 Hz）の角度指定 (`0..180°`) または脱力 (`detach`) |
| `core_u_set_fan` | 4 線 PWM ファン（`PA4`, 25 kHz）のデューティ制御 (`0..100%`, キック対応) |
| `core_u_set_idle` | `PA4` を Hi-Z IDLE 化 *(※ 4 線 PWM ファンは Hi-Z=全速回転のため停止には `core_u_set_fan(0)` を使用)* |
| `core_u_run_sweep` | ファン／サーボの多点特性スイープ＆ `results/<save_name>.json` 自動保存 |
| **`core_u_wait_button`** | M5 Button (`PC3`) の物理押下待機 (`timeout_ms=100..30000`) |
| **`core_u_capture_transient`** | **ミニパワーオシロ**：`dt_ms (1..50)` × `samples (10..150)` 過渡波形撮影＋`wait_for_button` 物理トリガ＋**JSON＆SVG 自動保存** |

---

## 5. Windows 側 Antigravity 実験プロンプト例（ミニパワーオシロ ＆ M5 Button）

```text
MCP サーバー `adx-core-u-v3` (v1.0.0) を使って、FAN-4020-PWM-5V と M5 Button Unit (Pin 11 GND / Pin 12 PC3) を接続した ADX CORE-U v3 のミニパワーオシロ実験を行ってください。

手順：
1. `core_u_info` と `core_u_sense` で v1.0.0 接続・初期状態（`btn_pressed` / `btn_count` 含む）を確認する。
2. `core_u_set_fan(pwm_pct=0, wait_ms=3000)` でファンを完全停止（0 RPM）にする。
3. **実験 1（ステップ起動 0% → 100% 突入波形）**：
   `core_u_capture_transient` を `dt_ms=2`, `samples=150`（300 ms 窓）, `trigger="fan"`, `trigger_value=100`, `save_name="osc_fan_0_to_100"` で実行し、VBUS 最小値・サグ量・IBUS ピーク・VDD 最小値を解析する。
4. 再度 `core_u_set_fan(pwm_pct=0, wait_ms=3000)` で完全停止し、**実験 2（低デューティ 0% → 10% 起動波形）**：
   `core_u_capture_transient` を `dt_ms=5`, `samples=150`（750 ms 窓）, `trigger="fan"`, `trigger_value=10`, `save_name="osc_fan_0_to_10"` で実行し、UVLO 発振やサグの有無を解析する。
5. 再度 `core_u_set_fan(pwm_pct=0, wait_ms=2500)` で完全停止した後、**実験 3（M5 Button 物理トリガ撮影）**：
   ユーザーに「15 秒以内に M5 Button を押してください」と案内しつつ、`core_u_capture_transient` を `dt_ms=2`, `samples=150`, `trigger="fan"`, `trigger_value=100`, `wait_for_button=true`, `button_timeout_ms=15000`, `save_name="osc_btn_triggered_fan"` で実行する。
6. 最後に `core_u_set_fan(pwm_pct=0, wait_ms=1000)` で安全にファンを停止する。
7. 取得した波形サマリーと生成された SVG ファイル一覧・物理考察を `results/windows_oscilloscope_report.md` にまとめて保存する。
```
