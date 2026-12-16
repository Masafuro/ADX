<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Windows 実機検証レポート：ADX CORE-U MCP v2（Pattern B ⇄ Pattern A 往復 ＆ ゼロタッチ自律自己修復）

- **実施日時**: 2026-12-16 09:36–09:38 JST (`2026-12-16T00:36–00:38Z`)
- **対象バージョン**: `adx-core-u-v3` MCP Server `v2.0.0` / MCU FW `core-u-v3-mcp` `v2.0.0` (`ATtiny1616 @ 10 MHz`)
- **実行環境**: Windows + Python 3.14 (`pyserial` + `pymcuprog`) + Antigravity MCP (`adx-core-u-v3`)
- **物理操作**: **完全ゼロ**（物理ボタン押下・USB ケーブル抜き差し・電源入れ直し一切なし）

---

## 1. 試験構成（Gate 1 確定標準結線）

```text
【給電側】 ACアダプター 5V 1A（直結・checker / アイソレーター非挿入）──────▶ USB-POW
【通信側】 Windows PC ─▶ USB アイソレーター（12Mbps Full-Speed）───────────▶ USB-COM (CH342K)
```

- **接続負荷**: `FAN-4020-PWM-5V`（`PA4` PWM / `PA3` FG）＋ `M5 Button Unit (U027)`（`PC3`）
- **自動検出ポート**:
  - `CH0 (SerialUPDI)`: `COM25` (`USB-Enhanced-SERIAL-A CH342`, `VID:PID=1A86:55D2 SER=5D1C113280`)
  - `CH1 (UART 115200 8N1)`: `COM26` (`USB-Enhanced-SERIAL-B CH342`, `LOCATION=1-1.1.3:x.2`)

---

## 2. 総合結果サマリー

| フェーズ | 実行内容 | 結果 | 主な計測値・エビデンス |
| :--- | :--- | :---: | :--- |
| **Step 1-a** | `core_u_detect_ports` | **PASS** | `updi_port="COM25"`, `uart_port="COM26"` 自動同定 |
| **Step 1-b** | `core_u_updi_info(read_fuses=true)` | **PASS** | `device_id="1E9421"`, `elapsed_ms=2799`, `BODCFG=0x00` (DIS), `SYSCFG0=0xF6` (`updi_pin_safe=true`) |
| **Step 1-c** | `core_u_restore_agent_fw(fan_safe_stop=true)`（v1→v2 自動更新） | **PASS** | `total_recovery_ms=7453`（書込 `6977 ms` + 復帰確認 `476 ms`）, `ver="2.0.0"`, `VBUS=5121 mV`, `VDD=3290 mV`, `0 RPM` |
| **実験 1-a** | `core_u_flash_hex("samples/demo_beacon.hex", read_uart_ms=2200)` | **PASS** | `flash_elapsed_ms=3613`, `t=3 ms` で起動バナー＋`seq=0..3` の 5 行を即座に採取（ファン静音維持） |
| **実験 1-b** | `core_u_serial_read(duration_ms=1500)` | **PASS** | `seq=4..20`（17 行）を欠損ゼロで連続受信（周期 `513–514 ms`, `VDD=3290 mV`, `VBUS=5117–5126 mV`, `IBUS=10–11 mA`） |
| **実験 2-a** | `core_u_flash_hex("samples/demo_hang_test.hex")` | **PASS** | `flash_elapsed_ms=3292`（割り込み禁止・UART 未初期化・アンバー LED 全点灯のフリーズ状態へ移行） |
| **実験 2-b** | `core_u_info`（フリーズ中 `CH1` 疎通確認） | **PASS** | 期待通り完全無応答（`Serial command 'PING' failed`）を実証 |
| **実験 2-c** | `core_u_updi_info()`（フリーズ中 `CH0` 生存確認） | **PASS** | 基板非接触で `device_id="1E9421"` 正常応答（`elapsed_ms=2912`） |
| **実験 3-a** | `core_u_restore_agent_fw(fan_safe_stop=true)`（完全フリーズから自律自己修復） | **PASS** | `total_recovery_ms=7472`（書込 `6996 ms` + 復帰確認 `476 ms`）, `ver="2.0.0"`, `uptime_ms=432`, `0 RPM` |
| **実験 3-b** | `core_u_capture_transient`（復帰直後オシロ `0%→100%`） | **PASS** | `VBUS min=5043 mV`（サグ `75.0 mV`）, `IBUS peak=653 mA` @ `12 ms`, **`VDD=3290–3290 mV`（揺らぎ 0 mV）**, `uvlo_margin_low=false` |
| **実験 3-c** | `core_u_set_fan(pwm_pct=0, wait_ms=1500)`（安全停止） | **PASS** | `fan_pct=0`, `fg_hz=0`, `rpm=0`, `pa4=0`, `VBUS=5116 mV`, `IBUS=11 mA`, `VDD=3290 mV` |

---

## 3. 詳細タイムライン ＆ 実測データ

### 3-1. デュアルポート認識 ＆ ヒューズ読出（Step 1）

`CH0 (COM25)` 経由で USB アイソレーター越しに `ATtiny1616` のデバイス ID および全 9 バイトのヒューズを読み出しました（`elapsed_ms = 2,799 ms`）。

- **デバイス ID**: `1E9421` (`attiny1616`)
- **ヒューズ生値**: `["0x00", "0x00", "0x02", "0xFF", "0x00", "0xF6", "0x07", "0x00", "0x00"]`
  - `WDTCFG = 0x00` (`enabled: false`)
  - `BODCFG = 0x00` (`sleep: DIS`, `active: DIS`, `level_v: 1.8`, `bod_enabled: false`)
  - `OSCCFG = 0x02` (`base_osc_mhz: 20` → FW 側 2 分周で `10 MHz` 動作)
  - `SYSCFG0 = 0xF6` (`rstpincfg: 1`, `updi_pin_safe: true`, `eesave: false`)
  - `SYSCFG1 = 0x07` (`sut_code: 7`)

続けて手動 `pymcuprog` を使わずに `core_u_restore_agent_fw(fan_safe_stop=true)` を実行し、`v1.0.0` → `v2.0.0` への自動更新を完了しました：
- `flash_elapsed_ms`: **`6,977 ms`** (`fw/core_u_mcp_fw.hex`, 5,882 B, `--erase --verify`)
- `total_recovery_ms`: **`7,453 ms`**（書込完了後〜ブート〜`PING`/`FAN 0`/`SENSE` 完了まで **`476 ms`**）
- 初期テレメトリ: `uptime_ms=432`, `vdd_mv=3290`, `vbus_mv=5121`, `ibus_ma=13`, `fan_pct=0`, `rpm=0`, `pa4=0`

---

### 3-2. 実験 1：Pattern B → Pattern A（`samples/demo_beacon.hex` 焼込＆生ログ観測）

1. **`core_u_flash_hex(hex_path="samples/demo_beacon.hex", read_uart_ms=2200)`**
   - `flash_elapsed_ms`: **`3,613 ms`** (`samples/demo_beacon.hex`, 1,330 B)
   - 書込直後の `CH1 (COM26)` ログ（`duration_ms=2203`, 5 行）：

```text
[t=   3 ms] [DEMO_BEACON] Pattern A firmware booted (ATtiny1616 @ 10MHz, PA4=LOW silent)
[t= 427 ms] [DEMO_BEACON] seq=0 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
[t= 940 ms] [DEMO_BEACON] seq=1 vdd_mv=3290 vbus_mv=5126 ibus_ma=10 btn=0
[t=1454 ms] [DEMO_BEACON] seq=2 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
[t=1967 ms] [DEMO_BEACON] seq=3 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
```

2. **`core_u_serial_read(duration_ms=1500)`**
   - `duration_ms=1506`, 17 行（`seq=4..20`）：

```text
[t=   3 ms] [DEMO_BEACON] seq=4 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
... (中略: 直前コマンド終了後〜本コマンド呼び出し間に OS 受信バッファへ蓄積した seq=4..17 を 46 ms で全回収) ...
[t=  46 ms] [DEMO_BEACON] seq=17 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
[t= 456 ms] [DEMO_BEACON] seq=18 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
[t= 970 ms] [DEMO_BEACON] seq=19 vdd_mv=3290 vbus_mv=5120 ibus_ma=10 btn=0
[t=1483 ms] [DEMO_BEACON] seq=20 vdd_mv=3290 vbus_mv=5117 ibus_ma=10 btn=0
```

- 起動バナーから `seq=0..20` まで **1 行も欠損なく連続受信** できました。
- ビーコン周期は `513–514 ms`（LED ダブルブリンク 500 ms + ADC 測定 13 ms）で安定しており、`PA4=LOW` 保持によりファンは完全静音（`IBUS = 10–11 mA`）を維持しました。

---

### 3-3. 実験 2：意図的フリーズ・文鎮化シミュレーション（`samples/demo_hang_test.hex`）

1. **`core_u_flash_hex(hex_path="samples/demo_hang_test.hex")`**
   - `flash_elapsed_ms`: **`3,292 ms`** (`samples/demo_hang_test.hex`, 186 B, `--erase --verify` OK)
   - `cli()` + USART0 未初期化 + 無限ループ (`while(1) nop`) に入り、アンバー LED が全点灯固定のフリーズ状態に移行。
2. **`core_u_info`（`CH1` UART 疎通テスト）**
   - 結果：**エラー（完全無応答）**
   - 出力: `ERROR: Serial command 'PING' failed: Could not auto-discover CORE-U v3 MCP firmware on CH1 UART. Checked ports: ['COM26 (USB-Enhanced-SERIAL-B CH342 (COM26))', 'COM25 (USB-Enhanced-SERIAL-A CH342 (COM25))']`
3. **`core_u_updi_info()`（`CH0` UPDI 生存確認）**
   - 結果：**正常応答**（基板非接触）
   - 出力: `{"ok": true, "updi_port": "COM25", "device": "attiny1616", "device_id": "1E9421", "elapsed_ms": 2912}`

---

### 3-4. 実験 3：ゼロタッチ自律自己修復 → ミニパワーオシロ即時復帰

1. **`core_u_restore_agent_fw(fan_safe_stop=true)`（完全フリーズからの自律復帰）**
   - `flash_elapsed_ms`: **`6,996 ms`**
   - `total_recovery_ms`: **`7,472 ms`**（書込完了後〜ブート〜`PING`/`FAN 0`/`SENSE` 完了まで **`476 ms`**）
   - 復帰後 `info`: `fw="core-u-v3-mcp"`, `ver="2.0.0"`, `mcu="attiny1616"`, `mhz=10`, `cap_max=150`
   - 復帰後 `telemetry`: `uptime_ms=432`, `vdd_mv=3290`, `vbus_mv=5117`, `ibus_ma=13`, `fan_pct=0`, `rpm=0`, `pa4=0`

2. **`core_u_capture_transient(dt_ms=2, samples=150, trigger="fan", trigger_value=100, save_name="v2_post_recovery_osc")`**
   - 出力ファイル:
     - `v2/results/v2_post_recovery_osc.json`
     - `v2/results/v2_post_recovery_osc.svg`
   - Gate 1 (`v1.0.0`, `osc_fan_0_to_100_direct.json`) との比較：

| 指標（0% → 100% 起動過渡 / 300 ms 窓） | Gate 1 (`v1.0.0`) | 今回 復帰直後 (`v2.0.0`) | 変化・所見 |
| :--- | ---: | ---: | :--- |
| **Pre-trigger `VBUS`** | `5,115.2 mV` | **`5,118.0 mV`** | 一致（直結給電安定） |
| **Pre-trigger `IBUS`** | `12.2 mA` | **`10.2 mA`** | 待機電流安定 |
| **`VBUS min` / サグ量** | `5,023 mV` (`-92.2 mV`) | **`5,043 mV` (`-75.0 mV`)** | UVLO 発振ゼロ・高安定 |
| **`IBUS peak`** | `680 mA` | **`653 mA`** (@ `12 ms`) | 正常な突入電流波形 |
| **`VDD min` 〜 `VDD max`** | `3,286 〜 3,290 mV` (`Δ4 mV`) | **`3,290 〜 3,290 mV` (`Δ0 mV`)** | **v2 の `INTREF 60 µs` 安定化改善により全 150 点完全フラット達成** |
| **FG パルス遷移** | 正常加速 | **`t=20 ms` から周期短縮を確認** | ファン正常スピンアップ |

3. **`core_u_set_fan(pwm_pct=0, wait_ms=1500)`**
   - `fan_pct=0`, `fg_hz=0`, `rpm=0`, `pa4=0`, `vbus_mv=5116`, `ibus_ma=11`, `vdd_mv=3290` で安全停止を確認。

---

## 4. 考察 ＆ 開発部へのフィードバック

### 4-1. 物理 2ch 統合（USB アイソレーター経由）の安定性
- `USB-COM` 側に 12 Mbps Full-Speed USB アイソレーターを挿入した状態で、`CH0 (COM25)` UPDI の連続書込 4 回（計 13.3 kB 以上の Erase/Write/Verify）と `CH1 (COM26)` 115200 bps UART 通信・300 ms 高速オシロ採取が **エラー・再試行ゼロで完走** しました。
- **完全フリーズ（`cli()` + `while(1)` + UART 無効）状態からのゼロタッチ自己修復** が物理操作一切なしで 100% 再現し、Pattern B ⇄ Pattern A の自律開発ループが実機で完全に成立しました。

### 4-2. 自己修復の所要時間（実測 `7.45–7.47 秒`）の内訳分析
今回の 4 回の UPDI 操作から所要時間を分解すると、以下が明確に見えました：

| 操作 | HEX サイズ | UPDI 実測 (`elapsed_ms`) | 備考 |
| :--- | ---: | ---: | :--- |
| `core_u_updi_info` (Ping のみ) | 0 B | `2,912 ms` | Python `pymcuprog` CLI 起動＋接続固定費 |
| `demo_hang_test.hex` 書込 | `186 B` | `3,292 ms` | 固定費 + Erase/Write/Verify (`~0.38 s`) |
| `demo_beacon.hex` 書込 | `1,330 B` | `3,613 ms` | 固定費 + Erase/Write/Verify (`~0.70 s`) |
| `core_u_mcp_fw.hex` 書込（1回目 / 2回目） | `5,882 B` | `6,977 ms` / `6,996 ms` | 再現性極めて高い（差 `19 ms`） |
| 復帰後ブート〜`PING`/`FAN 0`/`SENSE` | — | **`476 ms`** | MCU 側起動・検証は 0.5 秒未満 |

- **ボトルネック分析**: 実測約 `7.47 秒` のうち、**約 `2.9 秒` が Windows 上での `pymcuprog` サブプロセス起動＋シリアル接続の固定オーバーヘッド**、残り約 `4.1 秒` が 115200 bps UPDI での 5,882 B 書込＋ベリファイ時間です（MCU 復帰自体は `0.48 秒`）。
- **将来高速化の余地（v2.1 向け提案）**:
  1. `pymcuprog` をサブプロセス (`subprocess.run`) ではなく MCP サーバー内へ直接 `import` して呼び出すことで、毎回約 `1.5–2.0 s` のプロセス起動費を削減可能。
  2. UPDI ボーレート引き上げ（例：`-c 230400` 等）をオプション化できれば、正味の「2〜3 秒自己修復」に近づけられます。

### 4-3. `v2.0.0` FW の `INTREF 60 µs` 安定化改善の実証
- `v1.0.0` の `0%→100%` 過渡試験（`dt=2 ms`）では `VDD` が `3,286–3,290 mV` と `4 mV` の微細な揺らぎが出ていましたが、`v2.0.0` では同条件の全 150 サンプルで **`3,290 mV` 固定（`Δ0 mV`）** となり、`INTREF` 安定化改善の効果が実機データで明確に確認できました。

### 4-4. 運用・UX 上の小さな気づき
- **`core_u_serial_read` の受信バッファ挙動**: `send_text=None` で呼び出した際、前回コマンド終了後に OS バッファへ溜まっていた `seq=4..17` が一括ドレインされた後にリアルタイム行（`seq=18..20`）が続きました。欠損ゼロでログを追えるため有用ですが、「今この瞬間からの最新ログだけ見たい」用途向けに `flush_before_read: bool = false` オプションがあるとさらに便利です。
- **ポート占有チェック**: セルフテストを別プロセスから実行する際、既存の MCP サーバーが `COM26` を占有していると `Could not auto-discover...` と表示されます（実体は `PermissionError`）。ポート競合時に「別プロセスが `COM26` を使用中」と明示されると切り分けがより容易になります。

---

## 5. 生成・持ち帰りファイル一覧（`v2/results/`）

- `v2/results/windows_v2_self_recovery_report.md`（本レポート）
- `v2/results/v2_post_recovery_osc.json`
- `v2/results/v2_post_recovery_osc.svg`
