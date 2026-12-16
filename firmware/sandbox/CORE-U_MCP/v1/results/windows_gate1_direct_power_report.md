<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 × Windows Antigravity Gate 1 試験レポート：`USB-POW` 直結給電 Before/After 比較 ＆ ヒューズ確認

- **実施日時**: 2026-12-16 (JST) / UTC `2026-12-15T23:55Z – 2026-12-16T00:01Z`
- **実行環境**: Windows Antigravity + MCP サーバー `adx-core-u-v3`（[core_u_mcp_server.py](../server/core_u_mcp_server.py) `v1.0.0`, 全 9 ツール）
- **対象 FW / ボード**: `ADX CORE-U v3`（`ATtiny1616 @ 10 MHz`） / `core-u-v3-mcp` **`v1.0.0`**（再書込なし、`cap_max = 150`）
- **配線変更条件（After）**:
  - **`USB-POW`**: AC アダプター 5V 1A をケーブル 1 本で **直結**（前回の USB checker および USB アイソレーターを除去）
  - **`USB-COM`**: Windows PC → **USB アイソレーター（Full-Speed / 12 Mbps）** → `USB-COM`（本来の定位置へ移設・`COM25` / `COM26` 正常認識）
  - **接続負荷**: `FAN-4020-PWM-5V` ＋ `M5Stack Button Unit (U027)`（黒→Pin 11 / 赤→5V / 黄→Pin 12、`Before` と同一）

---

## 1. エグゼクティブサマリー（4 つの仮説検証結果）

開発部門の指示書（`order_20261226_0852.md`）で掲げられた **4 つの仮説すべてが 100% 実証** され、さらに 2 点の重要な新事実（①実機 `BODCFG = 0x00` の工場デフォルト無効、②0→10% 起動時の本来の突入時間は `400 ms` ではなくわずか `20 ms`）が判明した。

| 検証ポイント | Before（`USB-POW` にアイソレーター＋checker 有） | 今回の期待値 | **After（今回実測：`USB-POW` 直結）** | 判定 |
| :--- | :--- | :--- | :--- | :---: |
| **無負荷待機 `VBUS`** | `5.27–5.44 V`（絶縁 DC-DC 軽負荷跳ね上げ） | `5.00–5.20 V` | **`5.112–5.120 V`**（`IBUS = 12 mA`） | **実証済** |
| **経路実効抵抗 $R_{\text{eff}}$** | **`4.22 Ω`** | `< 0.6 Ω` | **`0.070 Ω`**（OLS 6 点、$R^2 = 0.092$）※過渡大電流域 `~0.027 Ω` | **実証済（約 1/60）** |
| **起動過渡 `VBUS` / UVLO** | `2.30–2.45 V` 急落・`60–80 Hz` UVLO ヒカップ | ヒカップ消滅、`VBUS min > 4.5 V`、`VDD ≈ 3.29 V` | **UVLO 完全消滅**、`VBUS min = 4.949–5.094 V`、`VDD = 3.286–3.290 V` | **実証済** |
| **100% 定常回転数** | `6840 RPM`（`VBUS = 4329 mV` で頭打ち） | `~7400–7600 RPM` 付近 | **`8610 RPM`**（`VBUS = 5104 mV`, `IBUS = 220 mA`） | **期待超（+25.9%）** |

- **`USB-COM` 絶縁通信の結論**: USB アイソレーターを `USB-COM` 側へ移設した状態で、`COM25`（SerialUPDI によるヒューズ読み出し）および `COM26`（115200 bps UART・3 秒セルフテスト・6 点スイープ・150 サンプル高速波形転送×3 回）の**全工程がエラーゼロで完走**した。**「`USB-POW` 直結 ＋ `USB-COM` アイソレーター絶縁」** が今後の標準構成として実用上まったく問題ないことを確認した。

---

## 2. Step 1：実機ヒューズ読み出し（`pymcuprog`）＆ 3 秒セルフテスト

### 2-1. Windows デバイス認識（`USB-COM` アイソレーター経由）
```text
Name                                DeviceID                                      Status
----                                --------                                      ------
USB-Enhanced-SERIAL-A CH342 (COM25) USB\VID_1A86&PID_55D2&MI_00\8&10CC64DB&0&0000 OK
USB-Enhanced-SERIAL-B CH342 (COM26) USB\VID_1A86&PID_55D2&MI_02\8&10CC64DB&0&0002 OK
```

### 2-2. `ATtiny1616` 実機ヒューズ読み出し結果
実行コマンド：`pymcuprog read -m fuses -t uart -u COM25 -d attiny1616`

```text
Connecting to SerialUPDI
Pinging device...
Ping response: 1E9421
Reading...
Memory type: fuses
---------------------------------------------------------
0x001280: 00 00 02 FF 00 F6 07 00 00 xx xx xx xx xx xx xx
---------------------------------------------------------
Done.
```

| アドレス | ヒューズ名 | 実測値 | デコード結果・意味 |
| :---: | :--- | :---: | :--- |
| `0x1280` | `WDTCFG` | `0x00` | `WINDOW = 0x0 (OFF)`, `PERIOD = 0x0 (OFF)`（WDT 無効） |
| **`0x1281`** | **`BODCFG`** | **`0x00`** | **`SLEEP = 0x0 (DIS)`, `ACTIVE = 0x0 (DIS)`, `SAMPFREQ = 0x0`, `LVL = 0x0 (1.8 V)` — 工場デフォルト（BOD 完全無効）** |
| `0x1282` | `OSCCFG` | `0x02` | `FREQSEL = 0x2`（20 MHz 内部発振器選択、FW 側プリスケーラ `/2` で 10 MHz 駆動） |
| `0x1283` | *(Reserved)* | `0xFF` | 予約領域 |
| `0x1284` | `TCD0CFG` | `0x00` | TCD0 初期出力すべて無効 |
| `0x1285` | `SYSCFG0` | `0xF6` | `CRCSRC = 0x3 (NOCRC)`, `RSTPINCFG = 0x1 (UPDI)`, `EESAVE = 0` |
| `0x1286` | `SYSCFG1` | `0x07` | `SUT = 0x7`（スタートアップ時間 `64 ms`） |
| `0x1287` | `APPEND` | `0x00` | フラッシュ分割なし（全領域 APP） |
| `0x1288` | `BOOTEND` | `0x00` | ブート領域なし |

- **重要知見**: `BODCFG = 0x00`（BOD 完全無効）だったため、前回 Before 実験で `VDD` が `2425 mV`（`ATtiny1616 @ 10 MHz` 推奨下限 `2.7 V` 未満）まで落ち込んだ際もブラウンアウトリセットが発動せず完走していたことが裏付けられた。

### 2-3. 3 秒疎通セルフテスト（`USB-COM` アイソレーター経由）
実行コマンド：`python .\server\core_u_mcp_server.py --port auto --self-test`

- `COM26` 自動検出、`core_u_info` (`fw=core-u-v3-mcp`, `ver=1.0.0`, `mcu=attiny1616`, `mhz=10`, `cap_max=150`) 正常応答
- 初期 `mode=idle`（`PA4` Hi-Z 全速回転）時点で既に `vbus_mv = 5116 mV`, `vdd_mv = 3290 mV`, `rpm = 9030` を記録
- クイックオシロ（`2 ms × 30`）：`vbus_min = 5040 mV`（サグ `64 mV`）、`ibus_peak = 428 mA`、`vdd = 3290 / 3290 mV`、`uvlo_margin_low = false` → **`SELF-TEST PASSED`**

---

## 3. 接続確認・初期状態・無負荷待機・最終停止テレメトリ

| タイミング | `mode` | `fan_pct` | `VDD` (mV) | `VBUS` (mV) | `IBUS` (mA) | `FG` (Hz) | 回転数 (RPM) | `btn_pressed` / `btn_count` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| 接続直後（`core_u_sense`, `PA4` Hi-Z） | `idle` | 0 | 3290 | 5082 | 278 | 298 | **8940** | `false` / `0` |
| 実験前停止（`core_u_set_fan(0, 3000)`） | `fan` | 0 | 3290 | **5120** | **12** | 0 | **0** | `false` / `0` |
| 試験 B 前停止（`core_u_set_fan(0, 3000)`） | `fan` | 0 | 3290 | 5120 | 12 | 0 | 0 | `false` / `0` |
| 試験 C 前停止（`core_u_set_fan(0, 3000)`） | `fan` | 0 | 3290 | 5113 | 12 | 0 | 0 | `false` / `0` |
| 試験 D 後停止（`core_u_set_fan(0, 1500)` 直後） | `fan` | 0 | 3290 | 5120 | 12 | 54 *(減速中)* | 1620 *(減速中)* | `false` / `5` |
| 最終停止確認（`core_u_sense`） | `fan` | 0 | 3290 | **5112** | **12** | 0 | **0** | `false` / `5` |

---

## 4. 試験 A：6 点定常スイープ ＆ インピーダンス再推定（`fan_sweep_direct.json`）

条件：`target="fan"`, `values=[0, 20, 40, 60, 80, 100]`, `settle_ms=2000`, `spinup_kick=true`, `return_to_idle=true`

| 設定 PWM (%) | `spinup_kicked` | `VBUS` (mV) | `IBUS` (mA) | `VDD` (mV) | `FG` (Hz) | 回転数 (RPM) | *(参考)* Before 100% 比較 |
| ---: | :---: | ---: | ---: | ---: | ---: | ---: | :--- |
| 0% | `false` | 5115 | 13 | 3290 | 0 | 0 | — |
| 20% | `true` | 5107 | 23 | 3290 | 55 | 1650 | — |
| 40% | `false` | 5126 | 73 | 3290 | 116 | 3480 | — |
| 60% | `false` | 5118 | 98 | 3290 | 179 | 5370 | — |
| 80% | `false` | 5076 | 114 | 3290 | 235 | 7050 | — |
| **100%** | `false` | **5104** | **220** | **3290** | **287** | **8610** | Before: `4329 mV`, `6840 RPM` (**+1770 RPM**) |

### OLS 線形回帰による実効電源抵抗 $R_{\text{eff}}$ 推定
`VBUS` [V] を `IBUS` [A] で最小二乗回帰（$V_{\text{BUS}} = V_0 - R_{\text{eff}} \cdot I_{\text{BUS}}$）した結果：

- **6 点定常スイープ（試験 A）**:
  - 無負荷開放電圧 $V_0 = 5.1140\text{ V}$
  - **実効電源抵抗 $R_{\text{eff}} = 0.0703\ \Omega$**（Before `4.22 Ω` → **`-98.3%`、約 1/60 へ劇減**）
  - 決定係数 $R^2 = 0.0922$
- **補足（$R^2$ が低い物理的理由と過渡大電流域でのクロスチェック）**:
  - 負荷電流 `13 → 220 mA`（$\Delta I = 0.207\text{ A}$）に対する電圧降下が `~15 mV` 程度と極めて小さく、AC アダプターのスイッチングリップルおよび ADC 量子化・BLDC 転流脈動（`±20 mV` 程度）に完全に埋もれているため、線形トレンドの寄与率 $R^2$ が低く出ている（＝電源が極めて硬いことの裏返し）。
  - より大きな電流変化を含む **試験 B（0→100% 過渡波形、`IBUS ≥ 600 mA` の 42 サンプル平均 vs 待機 5 サンプル平均）** で確認しても、`VBUS` は `5115.2 mV → 5098.5 mV`（$\Delta V = 16.7\text{ mV}$ @ $\Delta I = 621.3\text{ mA}$）、すなわち **実効 $\Delta V / \Delta I \approx 0.027\ \Omega$**（150 点 OLS でも `0.0242 Ω`）と、ケーブルドロップ補償（CDC）付き AC アダプター特有の超低出力インピーダンスを示した。
  - **結論**: 前回の $R_{\text{eff}} = 4.22\ \Omega$ は CORE-U v3 基板側ではなく、ほぼ全量が **`USB-POW` に誤挿入されていた USB アイソレーター（内蔵絶縁 DC-DC コンバータ）＋ USB checker 由来** であることが完全実証された。

---

## 5. 試験 B・C・D：ミニパワーオシロ過渡波形比較（Before / After）

| 実験 | 条件・時間窓 | Before `VBUS min` / サグ | **After `VBUS min` / サグ** | Before `IBUS peak` | **After `IBUS peak`** | Before `VDD min/max` | **After `VDD min/max`** | `uvlo_margin_low` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **試験 B**<br>`osc_fan_0_to_100_direct` | SW トリガ `0→100%`<br>`2 ms × 150` (`300 ms`) | `2422 mV`<br>サグ `2851.6 mV` | **`5023 mV`** (`t=58 ms`)<br>サグ **`92.2 mV`** | `437 mA`<br>*(UVLO 制限)* | **`680 mA`**<br>(`t=124 ms`) | `2501 / 3462 mV` | **`3286 / 3290 mV`** | Before: `true`<br>**After: `false`** |
| **試験 C**<br>`osc_fan_0_to_10_direct` | SW トリガ `0→10%`<br>`5 ms × 150` (`750 ms`) | `2448 mV`<br>サグ `2825.6 mV` | **`5094 mV`** (`t=35 ms`)<br>サグ **`21.8 mV`** | `447 mA`<br>*(400 ms 発振)* | **`699 mA`**<br>(`t=5 ms`, `20 ms` 単発) | `2540 / 3473 mV` | **`3290 / 3290 mV`** | Before: `true`<br>**After: `false`** |
| **試験 D**<br>`osc_btn_triggered_fan_direct` | **M5 Button 物理トリガ** `0→100%`<br>`2 ms × 150` (`300 ms`), `wait=1472 ms` | `2297 mV`<br>サグ `2953.2 mV` | **`4949 mV`** (`t=18 ms`)<br>サグ **`160.4 mV`** | `451 mA`<br>*(UVLO 制限)* | **`695 mA`**<br>(`t=2 ms`) | `2425 / 3479 mV` | **`3286 / 3290 mV`** | Before: `true`<br>**After: `false`** |

### 物理考察

1. **UVLO ヒカップ発振の完全消滅と本来の突入電流の可視化（試験 B・D）**
   - Before では `437–451 mA` に達した時点で `VBUS` が `2.30–2.45 V` へ崩壊し、ファン内蔵ドライバの UVLO 遮断→再起動が `60–80 Hz` で連発していた。
   - After（直結給電）では、`VBUS` が `4.95–5.10 V` に強固に維持されることで、ファン本来のロック・ロータ突入電流 **`680–699 mA`** がそのまま流れ、FG パルス間隔が連続的に短縮しながら逆起電力の上昇に伴って `670 mA → ~450 mA` へと滑らかに減衰する教科書的な BLDC 起動波形が得られた。
   - この約 `700 mA` のピーク突入下でも、オンボード 3.3V LDO 出力 **`VDD` は `3286–3290 mV`（最大変動わずか `4 mV`）** に張り付いており、CORE-U v3 の電源・LDO 設計自体は正常給電下において極めて健全であることが証明された。

2. **試験 C（0% → 10%）の新発見：本来のスピンアップは `400 ms` ではなくわずか `20 ms`**
   - Before では「10% 指令でも最初の `400 ms` はフル突入が続く」と観測されていたが、After の波形（`dt = 5 ms`）では、トリガ直後の **`t = 0..15 ms`（サンプル `5..8`、計 `20 ms`）のみ `293 → 699 → 693 → 690 mA`** の単発突入パルスが発生し、**`t = 20 ms`（サンプル `9`）で瞬時に `23 mA`（以降 `18–24 mA`）の安定低速回転へ移行** している（同時に `t = 20 ms` で最初の FG エッジを検出し、750 ms 窓内で計 23 回の安定した FG 遷移を記録）。
   - サンプル `9`（突入遮断の瞬間）に誘導負荷の逆起電力による一時的な小跳ね上がり（`VBUS max = 5245 mV`, `+130 mV`）が見られるのみで、直後のサンプル `10` で `5107 mV` に即座に収束し、**`VDD` は全 150 サンプルで `3290 mV` 完全に不動** だった。
   - すなわち、前回の `400 ms` 突入はファン固有の長いキックではなく、**給電インピーダンス過大による UVLO 起動失敗リトライの連続で起動時間が 20 倍に引き延ばされていた現象** であったことが明らかになった。

3. **試験 D（M5 Button 物理トリガ）の再現性**
   - 物理ボタン押下待機 `1472 ms`（`btn_count = 4`, 押下継続 `btn_active_samples = 150`）で `0→100%` 過渡波形を正常にキャプチャした。`VBUS min = 4949 mV`（`t = 18 ms`, 転流スパイク瞬間値）、`IBUS peak = 695 mA`、`VDD = 3286–3290 mV` となり、試験 B と高い再現性を確認した。

---

## 6. 設計・運用へのフィードバック

1. **基板内電源経路の健全性確認**: CORE-U v3 の `USB-POW` → `CN1001 5V` 経路および `3.3V LDO` は、正規の 5V 1A 直結給電下では `700 mA` 突入時でも `VDD` 変動 `≤ 4 mV` と極めて優秀であり、前回の異常は外部給電経路（アイソレーター誤配置）が主因であった。
2. **標準結線ルールの明文化**: 「**`USB-POW` は必ず直結給電、USB アイソレーターは必ず `USB-COM`（信号側・Full-Speed 12 Mbps）へ配置**」を運用マニュアルへ明記することで再発を完全に防止できる。
3. **実機 `BODCFG` ヒューズの検討**: 現状の `ATtiny1616` は工場出荷デフォルトの `BODCFG = 0x00`（BOD 無効）となっている。将来的に不安定電源やバッテリー駆動時のフラッシュ／EEPROM 破損・暴走を確実に防ぐ用途では、書き込みレシピ（`Makefile` / `pymcuprog`）にて **`BODLEVEL2 = 2.6 V`（`BODCFG = 0x55` 等、ACTIVE/SLEEP モードは省電力要件に応じて選択）** を明示的に設定することを推奨する。

---

## 7. 生成ファイル一覧（Ubuntu 側へ持ち帰る成果物）

すべて `v1/results/` に保存済み（Ubuntu 側 `firmware/sandbox/CORE-U_MCP/v1/results/` へコピー対象）：

| 種別 | ファイル名 | 概要 |
| :--- | :--- | :--- |
| **試験 A** | [fan_sweep_direct.json](fan_sweep_direct.json) | 6 点定常スイープ生データ（0〜100%, $R_{\text{eff}} = 0.070\ \Omega$, `8610 RPM`） |
| **試験 B** | [osc_fan_0_to_100_direct.json](osc_fan_0_to_100_direct.json) / [osc_fan_0_to_100_direct.svg](osc_fan_0_to_100_direct.svg) | 0→100% 過渡波形（`2 ms × 150`, `VBUS min 5023 mV`, `IBUS peak 680 mA`） |
| **試験 C** | [osc_fan_0_to_10_direct.json](osc_fan_0_to_10_direct.json) / [osc_fan_0_to_10_direct.svg](osc_fan_0_to_10_direct.svg) | 0→10% 過渡波形（`5 ms × 150`, `20 ms` 単発突入 `699 mA`, `VDD 3290 mV` 固定） |
| **試験 D** | [osc_btn_triggered_fan_direct.json](osc_btn_triggered_fan_direct.json) / [osc_btn_triggered_fan_direct.svg](osc_btn_triggered_fan_direct.svg) | M5 Button 物理トリガ 0→100% 過渡波形（`wait 1472 ms`, `VBUS min 4949 mV`, `IBUS peak 695 mA`） |
| **レポート** | [windows_gate1_direct_power_report.md](windows_gate1_direct_power_report.md) | 本レポート（ヒューズ解析・Before/After 比較・物理考察・提言） |
