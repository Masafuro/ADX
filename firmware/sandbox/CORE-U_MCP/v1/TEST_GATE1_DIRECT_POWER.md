<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Windows 実行用 試験指示書：Gate 1（`USB-POW` 直結給電 Before/After 比較 ＆ ヒューズ確認）

- **対象ディレクトリ**: `firmware/sandbox/CORE-U_MCP/v1/`
- **前提 FW / MCP**: `core-u-v3-mcp` `v1.0.0`（書き込み済のまま再書込不要）
- **目的**:
  1. 前回計測で見えた `R_eff = 4.22 Ω`・`VBUS = 2.30 V` サグ・60〜80 Hz UVLO ヒカップ発振が、**`USB-POW` 側に挟まっていた USB アイソレーター（＋checker）由来であるかを Before/After で完全実証** する。
  2. USB アイソレーターを本来の定位置である **`USB-COM` 側** へ移設し、PC 絶縁状態での `CH342K` 通信安定性を確認する。
  3. `ATtiny1616` の実機ヒューズ（特に `BODCFG` が `BODLEVEL2 = 2.6 V` か工場デフォルト無効か）を確認する。

---

## 1. 事前再配線チェックリスト

ファン（`FAN-4020-PWM-5V`）と M5 Button Unit（`U027`：`黒→Pin 11` / `赤→5V` / `黄→Pin 12`）は **そのまま維持** し、USB 給電・通信ラインのみ以下へ繋ぎ変えます。

```text
【Before（前回）】
  ACアダプター 5V1A ─▶ checker ─▶ USB アイソレーター ─▶ USB-POW
  Windows PC ───────────────────────────────────────▶ USB-COM

【After（今回テスト）】
  ACアダプター 5V1A ───────────(直結・checkerなし)───▶ USB-POW
  Windows PC ─▶ USB アイソレーター（12Mbps Full-Speed）─▶ USB-COM
```

- [ ] `USB-POW` から **USB アイソレーター** と **USB checker** を外し、AC アダプター（5V 1A）をケーブル 1 本で直結した。
- [ ] USB アイソレーターを **`USB-COM` 側（PC と CORE-U の間）** へ移設した（速度切替スイッチがあれば **Full-Speed / 12 Mbps** 側）。
- [ ] Windows デバイスマネージャーで `CH342K` の 2 ポート（`COM25` / `COM26` 等）が正常認識している。
  *(※ 万一アイソレーター経由で COM ポートが認識されない／不安定な場合は、`USB-COM` も一旦直結にして試験を進め、その旨をレポートへ記録してください)*

---

## 2. Step 1：PowerShell でのヒューズ確認 ＆ 3 秒セルフテスト

Windows PowerShell で `v1/` フォルダへ移動し、シリアルモニタを閉じた状態で以下 2 コマンドを実行します（出力テキストはそのままコピーして Step 2 のプロンプトに貼るとレポートに統合できます）。

```powershell
# (1) ATtiny1616 実機ヒューズ読み出し（CH0 = COM25 の例）
pymcuprog read -m fuses -t uart -u COM25 -d attiny1616

# (2) USB-COM 側アイソレーター経由での 3 秒疎通セルフテスト
python .\server\core_u_mcp_server.py --port auto --self-test
```

---

## 3. Step 2：Windows 側 Antigravity へ貼り付ける実行プロンプト

以下をそのまま Windows 側の Antigravity に貼り付けて実行してください（冒頭のヒューズ出力欄だけ Step 1 の結果を差し替えてください）：

```text
MCP サーバー `adx-core-u-v3` (v1.0.0) を使って、Gate 1「USB-POW 直結給電（アイソレーター＆checker 除外）Before/After 比較実験」を実行してください。

【今回の配線変更条件】
- USB-POW: ACアダプター 5V 1A を直結（前回の checker と USB アイソレーターを除去）
- USB-COM: Windows PC → USB アイソレーター → USB-COM（※直結に変更した場合は明記）
- 接続負荷: FAN-4020-PWM-5V ＋ M5 Button Unit (U027)（前回と同一）
- 事前に PowerShell で取得した `pymcuprog read -m fuses` 結果:
  （ここに Step 1 の出力を貼り付け）

【実行手順】
1. `core_u_info` と `core_u_sense` で接続確認し、無負荷・初期状態の `VBUS` / `VDD` / `IBUS` を記録する。
2. `core_u_set_fan(pwm_pct=0, wait_ms=3000)` でファンを完全停止（0 RPM）にし、無負荷待機 `VBUS` / `IBUS` / `VDD` を記録する（前回 Before は VBUS ≈ 5274–5435 mV / IBUS ≈ 12–13 mA）。
3. **試験 A（6 点定常スイープ・インピーダンス再推定）**：
   `core_u_run_sweep` を `target="fan"`, `values=[0, 20, 40, 60, 80, 100]`, `settle_ms=2000`, `spinup_kick=true`, `return_to_idle=true`, `save_name="fan_sweep_direct"` で実行する。
   - 6 点データから OLS 線形回帰で実効電源抵抗 `R_eff` と決定係数 `R^2` を算出し、前回 Before（`4.22 Ω` / 100% 時 `6840 RPM`, `4329 mV`）と比較する。
4. `core_u_set_fan(pwm_pct=0, wait_ms=3000)` で完全停止を確認後、**試験 B（0% → 100% 過渡波形）**：
   `core_u_capture_transient` を `dt_ms=2`, `samples=150`（300 ms 窓）, `trigger="fan"`, `trigger_value=100`, `save_name="osc_fan_0_to_100_direct"` で実行する。
   - 前回 Before（`VBUS min = 2422 mV`, `VDD min = 2501 mV`, `IBUS peak = 437 mA`, UVLO ヒカップ発振あり）と比較する。
5. `core_u_set_fan(pwm_pct=0, wait_ms=3000)` で完全停止を確認後、**試験 C（0% → 10% 過渡波形）**：
   `core_u_capture_transient` を `dt_ms=5`, `samples=150`（750 ms 窓）, `trigger="fan"`, `trigger_value=10`, `save_name="osc_fan_0_to_10_direct"` で実行する。
   - 前回 Before（`VBUS min = 2448 mV`, `VDD min = 2540 mV`, 400 ms ヒカップ）と比較し、本来の起動スピンアップ時間・突入電流・UVLO 発振の有無を解析する。
6. （任意）`core_u_set_fan(pwm_pct=0, wait_ms=2500)` で停止後、**試験 D（M5 Button 物理トリガ 0% → 100%）**：
   ユーザーへ「15 秒以内に M5 Button を押してください」と案内しつつ、`core_u_capture_transient` を `dt_ms=2`, `samples=150`, `trigger="fan"`, `trigger_value=100`, `wait_for_button=true`, `button_timeout_ms=15000`, `save_name="osc_btn_triggered_fan_direct"` で実行する。
7. 最後に `core_u_set_fan(pwm_pct=0, wait_ms=1500)` で完全停止を確認する。
8. 取得した全結果（ヒューズ解析・Before/After 比較表・`R_eff` 変化・UVLO 発振消滅の有無・`VDD` 安定性・生成ファイル一覧）を `results/windows_gate1_direct_power_report.md` にまとめて保存する。
```

---

## 4. 結果の見どころ（確認したい 4 つの仮説）

| 検証ポイント | Before（`USB-POW` にアイソレーター有） | 今回（`USB-POW` 直結）の期待値 |
| :--- | :--- | :--- |
| **無負荷 `VBUS`** | `5.27〜5.44 V`（絶縁 DC-DC 軽負荷跳ね上げ） | **`5.00〜5.20 V`** 付近の正常な AC アダプタ電圧へ変化 |
| **経路実効抵抗 `R_eff`** | **`4.22 Ω`** | **`< 0.6 Ω`** 程度へ劇減（アイソレーター要因の完全証明） |
| **起動過渡 `VBUS` / UVLO** | `2.30〜2.45 V` 急落・`60〜80 Hz` UVLO ヒカップ | **UVLO ヒカップ消滅**、`VBUS min > 4.5 V`、`VDD ≈ 3.29 V` 安定 |
| **100% 定常回転数** | `6840 RPM`（`VBUS = 4.33 V` で頭打ち） | `VBUS ≈ 5.0 V` 維持により **回転数上昇（`~7400–7600 RPM` 付近）** |

---

## 5. Ubuntu 側へ持ち帰るファイル

試験完了後、`v1/results/` に生成された以下のファイルを Ubuntu 側の `firmware/sandbox/CORE-U_MCP/v1/results/` へ戻してください：

- `fan_sweep_direct.json`
- `osc_fan_0_to_100_direct.json` / `osc_fan_0_to_100_direct.svg`
- `osc_fan_0_to_10_direct.json` / `osc_fan_0_to_10_direct.svg`
- `osc_btn_triggered_fan_direct.json` / `osc_btn_triggered_fan_direct.svg` *(試験 D 実施時)*
- `windows_gate1_direct_power_report.md`
