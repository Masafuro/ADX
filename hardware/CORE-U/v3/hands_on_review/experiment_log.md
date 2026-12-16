<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U v3 実機実験記録（Experiment Log）

- **対象基板**: `ADX CORE-U v3`（Rev 1.3 / 8858 / 個体 `#1 / 5`）
- **テスト環境**: Windows PowerShell (`COM25` = `CH0` UPDI / `COM26` = `CH1` UART `115200 8N1`)、`pymcuprog` + `pyserial`
- **関連ドキュメント**: [readme.md](readme.md) / [bringup_checklist.md](bringup_checklist.md) / [review1.md](review1.md)

---

## Exp 01：基本 Bring-Up ＆ オンボード計測確認（`2026/12/15`）

- **使用 FW**: [bringup_test.c](bringup_fw/bringup_test.c) / [bringup_test.hex](bringup_fw/bringup_test.hex)（`2,258 B`、`10 MHz` 動作）
- **目的**: 電源・LED・UART 双方向・`PB5` 接続検知・`VDD(3V3)` 自己計測・`VSENSE(PA5)`・`ISENSE(PA7)` の全オンボード機能一括確認

### 結果
- **判定**: **`PASS`**（全項目一発動作）
- **実測ログ抜粋**:
  ```text
  [t=34s] VDD(3V3)=3290mV(raw=342) | VBUS(PA5)=5414mV(raw=842) | IBUS(PA7)=13mA(raw=4) | USB_COM(PB5)=1 | LED=BREATH(164)
  [t=35s] VDD(3V3)=3290mV(raw=342) | VBUS(PA5)=5442mV(raw=846) | IBUS(PA7)=6mA(raw=2)  | USB_COM(PB5)=1 | LED=BREATH(7)
  [ECHO] '.' (0x03)
  ```
- **主な知見**:
  - `VDD (3V3)` は `3290 mV` 固定で極めて安定（公称 `3.30 V` 比 `-0.3%`）。
  - `VBUS (PA5)` は `5409〜5442 mV` を示し、テスター実測 **`5.4 V`** と無校正で一致（USB-POW 側インラインメーター表示は `5.275 V`）。
  - `ISENSE (PA7)` は無負荷 `6〜7 mA`（LED 暗）↔ `10〜13 mA`（LED 明）と、数 mA の LED PWM 変動まで解像できた。
  - `USB-POW` 接続のまま `USB-COM` を抜くと、`SYS LED` がシアン→緑、`MCU LED` が呼吸→2 回点滅へ正常遷移（`PB5` 立ち上がり・立ち下がり両方向 OK）。

---

## Exp 02：M5StickC SPK HAT（`PAM8303`）音出し検証（`2026/12/15`）

- **使用 FW**: [spk_demo.c](bringup_fw/spk_demo.c) / [spk_demo.hex](bringup_fw/spk_demo.hex)（`2,471 B`、`PA6 DAC0` 16 kHz 正弦波 + `PA3` `/SD` 制御）
- **配線（最終確認版）**: `SPK HAT` `GND`→`Pin 1`、`5Vout`→`Pin 17`、`G26(IN-)`→`Pin 2(PA6)`、`G0(/SD)`→`Pin 4(PA3)`（公式回路図 `StickHat_SPK.pdf` 突合済）

### 結果
- **判定**: **`NG（SPK HAT 側異常挙動により中止）`**／CORE-U v3 側は **`PASS（異常検知・無傷復帰）`**
- **実測ログ抜粋（`5V` + `GND` + `G0` のみ接続、`G26` 未接続）**:
  ```text
  [BEFORE]  VDD=3290mV | VBUS=5429mV | IBUS=7mA
  [PLAYING] VDD=3290mV | VBUS=4464mV | IBUS=163mA
  [MUTED]   VDD=3290mV | VBUS=4529mV | IBUS=153mA
  [NOW]     VDD=3290mV | VBUS=4541mV | IBUS=151mA
  ```
- **主な知見**:
  - `G0(/SD) = LOW` の間は `7 mA` で正常待機するが、`HIGH` にした瞬間に無音のまま `163 mA` へ跳ね、以後 `LOW` に戻しても電源断まで `151 mA` に張り付く挙動（`PAM8303` の CMOS ラッチアップまたは個体故障と推定）。
  - SPK HAT 取り外し後、`VDD=3290 mV` / `VBUS=5435 mV` / `IBUS=8 mA` へ即時復帰（CORE-U v3 無傷）。
  - **副次的な価値確認**: CORE-U v3 のリアルタイム `IBUS` / `VBUS` 監視が異常負荷を即座に可視化し、焼損防止に役立った。また `150 mA` 負荷時に `VBUS` が `5.43 V → 4.53 V`（`-0.90 V`）落ちたことから、使用中の USB 電源/ケーブル側インピーダンスが高いことも可視化された。

---

## Exp 03：`MG90S` 5V メタルギアサーボ制御 ＆ リアルタイム負荷モニタ（`2026/12/15`）

- **使用 FW**: [mg90s_demo.c](bringup_fw/mg90s_demo.c) / [mg90s_demo.hex](bringup_fw/mg90s_demo.hex)（`2,409 B`、`TCB0` 50 Hz サーボ PWM + 電流バーグラフ + アンバー LED 電流連動）
- **配線（3 本）**: `茶(GND)`→`CN1001 Pin 1`、`赤(5V)`→`Pin 17`、`橙(PWM)`→`Pin 6 (DE / PA4)`

### 結果
- **判定**: **`PASS`**
- **実測ログ抜粋**:
  ```text
  [SERVO] 114deg (1740us) [SWP] | VBUS=5122mV | IBUS= 104mA [####                ]
  [SERVO] 146deg (2060us) [SWP] | VBUS=5041mV | IBUS= 143mA [#####               ]
  [SERVO] 110deg (1700us) [SWP] | VBUS=5172mV | IBUS=  51mA [##                  ]
  [CMD] Sweep OFF
  [SERVO]  58deg (1180us)       | VBUS=5351mV | IBUS=  16mA [                    ]
  ```
- **主な知見**:
  - `ATtiny1616` の `3.3 V` GPIO（`PA4`）直結で 5V サーボ `MG90S` を滑らかに往復駆動できた。
  - 停止保持 `16〜19 mA` ↔ 動作・負荷時 `55〜143 mA` の変化が `IBUS` バーグラフおよびアンバー LED 輝度でリアルタイムに可視化できた。
  - サーボの負荷変動で `VBUS` が `5.37 V ↔ 4.80 V` まで揺れても、MCU (`3V3`) および `CH342K` USB シリアルは一切リセット・途切れなく安定稼働した。

---

## Exp 04：`WAVESHARE FAN-4020-PWM-5V` PWM 風速制御 ＋ `RPM` ＋ `IBUS` 計測（`2026/12/15`）

- **使用 FW**: [fan_demo.c](bringup_fw/fan_demo.c) / [fan_demo.hex](bringup_fw/fan_demo.hex)（`TCD0` 25 kHz PWM on `PA4` + `PA3` `FG` 回転数パルス計数）
- **配線（4 本）**: `黒(GND)`→`CN1001 Pin 1`、`赤(5V)`→`Pin 17`、`黄(PWM)`→`Pin 6 (DE / PA4)`、`青(FG)`→`Pin 4 (CLK / PA3)` *(ロットにより黄/青が逆の場合は差し替え)*

### 結果
- **判定**: **`PASS`**（黄=PWM・青=FG そのまま一発動作）
- **PWM 対 回転数・電圧・電流 実測まとめ**:

| PWM | 回転数 (`RPM`) | `FG` 周波数 | `VBUS (PA5)` | `IBUS (PA7)` | 備考 |
| :-: | :-: | :-: | :-: | :-: | :--- |
| `0%` | `0 RPM` | `0 Hz` | `5419 mV` | `11 mA` | 完全停止 |
| `10%` | `750 RPM` | `25 Hz` | `5360 mV` | `19 mA` | 起動キック直後に安定（瞬間 VBUS `2.45〜3.00 V` 低下あり） |
| `20%` | `1500 RPM` | `50 Hz` | `5296 mV` | `29 mA` | |
| `30%` | `1740 RPM` | `58 Hz` | `5214 mV` | `56 mA` | |
| `40%` | `2580 RPM` | `86 Hz` | `5086 mV` | `85 mA` | |
| `50%` | `3480〜3960 RPM` | `116〜132 Hz` | `4896 mV` | `83 mA` | |
| `60%` | `4350 RPM` | `145 Hz` | `4874 mV` | `118 mA` | |
| `70%` | `4920 RPM` | `164 Hz` | `4656 mV` | `123 mA` | |
| `90%` | `6150 RPM` | `205 Hz` | `4483 mV` | `249 mA` | 高速回転 |
| `90% → 0%` | `3840 → 0 RPM` | `128 → 0 Hz` | `5417 mV` | `11 mA` | 惰性回転中は即座に `11 mA` へ復帰 |

- **主な知見**:
  - `TCD0` による `25.000 kHz` PWM（`PA4`）と、`PORTA` 割り込みによる `FG` 回転数計測（`PA3`・内部 `3.3 V` プルアップ）が 100% 綺麗に動作した。
  - `0% → 90%` まで `0 → 6150 RPM`・`11 → 249 mA` の特性カーブを単体でリアルタイム取得でき、CORE-U v3 がそのまま **PWM ファン特性評価ベンチ** として機能することを実証。
  - `0%`（`5419 mV`, `11 mA`）→ `90%`（`4483 mV`, `249 mA`）の傾きから、`USB-POW` 側（インラインメーター＋ケーブル＋電源）の直列インピーダンスが約 `3.9 Ω` あることが定量的に見えた（`0% → 10%` 起動キック時の瞬間ドロップ `2.45 V` でも MCU・CH342K ともにリセットせず耐え切った）。
- **追加観測：`0 RPM` 完全停止 → `PWM 10%` 起動時の `80 Hz` UVLO 発振現象**:
  - 完全停止（`0 RPM`）から `10%` にした際、約 25 秒間 **`RPM = 2400 (80 Hz)` 固定・`VBUS = 2.45〜3.95 V`・`IBUS = 2〜288 mA`** で振動する現象を観測（MCU 自体はハングしておらず、`PWM -> 30%` 送信で即座に `5.25 V` へ正常復帰）。
  - **原因解析**: 低デューティ（`10%`）での完全停止からの起動突入電流 × `USB-POW` 側の高い直列抵抗（約 `3.9 Ω`）により、入力電圧が `U0101 (TPS259470)` の **UVLO（立下り約 `3.7 V` / 立上り `4.02 V`）** を下回って遮断 → 復帰（`DVDT 2.2 nF` ソフトスタート `5.5 ms`）→ 再突入の **約 `80 Hz`（周期 `12.5 ms`）弛張発振（Hiccup）** に陥ったもの（`VBUS` 上限が `3.95 V < 4.02 V` に頭打ちしていたこと、および `FG` パルスが `80 Hz` 電源断続をそのまま拾って `2400 RPM` と表示されたことと完全一致）。
  - **【後続確定（Exp 06）】**: この約 `3.9〜4.22 Ω` の正体はケーブルではなく **`USB-POW` 側に挿入されていた USB アイソレーター（絶縁 DC-DC）＋ USB checker** であることが `Exp 06` で完全実証された。`USB-POW` を直結しアイソレーターを `USB-COM` 側へ移設したところ、`R_eff = 0.070 Ω`・UVLO 発振 **0 回** へ完全解消した。
  - 2 回目の `0% → 10%` で再現しなかったのは、ファンが完全停止する前（`840 RPM` の惰性回転中）に `10%` へ戻したため起動突入が小さかったためと整合。低抵抗な電源ケーブル（インラインメーター無し等）に替えれば回避可能。

---

## Exp 05：Windows Antigravity × MCP 自律ハードウェア実験（`2026/12/15`）

- **使用構成**:
  - FW: [core_u_mcp_fw.c](mcp_experiment/fw/core_u_mcp_fw.c) / [core_u_mcp_fw.hex](mcp_experiment/fw/core_u_mcp_fw.hex)（`v0.1.0`）
  - MCP サーバー: [core_u_mcp_server.py](mcp_experiment/core_u_mcp_server.py)（STDIO JSON-RPC 2.0、`--port auto` で `COM26` 自動検出）
  - 実行主体: Windows 側 Antigravity IDE（自律ツール実行＆レポート生成）
- **一次成果物**:
  - デモ動画（YouTube / `ARLE.cc`）: https://www.youtube.com/watch?v=Kft6qNpibCk
  - 計測 JSON: [fan_sweep_mcp.json](mcp_experiment/results/fan_sweep_mcp.json)
  - 詳細レポート: [windows_mcp_report.md](mcp_experiment/results/windows_mcp_report.md)

### 結果
- **判定**: **`PASS`**（AI が自律的に計測・ノイズ切り分け再計測・6 点スイープ・回帰分析・MCP 仕様課題抽出まで完遂）
- **主な成果と発見**:
  1. **自律ノイズ切り分け計測（LED 単体消費電流の分離）**: 初期 `idle` 状態ではファンが `6900 RPM` で全速回転し電流リップルに埋もれていたため、AI が自ら `core_u_set_fan(0)` で停止させて再計測し、待機 `13 mA`・LED 100% `17 mA`（**`ΔIBUS = +4 mA`**）を綺麗に分離。
  2. **6 点 PWM スイープ（`0〜100%`）＆ 電源インピーダンス定量推定**:
     - `0%`（`0 RPM`, `5435 mV`, `13 mA`）→ `100%`（`6840 RPM`, `4329 mV`, `275 mA`, `1.19 W`）
     - OLS 回帰 $V_{\text{BUS}} = 5.385\text{ V} - 4.22\ \Omega \times I_{\text{BUS}}$（$R^2 = 0.936$、端点計算と `4.22 Ω` 完全一致）。
     - `20〜40%` は `84.0 RPM/%` の完全線形、`60%` 以上は `VBUS < 5.0 V` のドロップに伴い `80.5 → 74.6 → 68.4 RPM/%` へ頭打ち。
  3. **3.3V LDO (`VDD`) 安定性と過渡捕捉**: 定常 `0〜275 mA` で `VDD = 3290 → 3288 mV`（変動 `-2 mV`）。`10% → idle`（実質 `10% → 100%` ステップ加速）の瞬間突入で `VBUS = 3069 mV` / `VDD = 3144 mV` を捕捉したが MCU リセットなし。
  4. **実機 MCP 仕様バグの発見＆即修正**: Intel 4線 PWM ファンは `PA4 = Hi-Z` (`MODE IDLE`) でフェイルセーフ全速回転（`6990 RPM`）になるため、`core_u_run_sweep(target="fan")` の終了動作を `MODE IDLE` ではなくアクティブ Low 保持（`FAN 0`）へ [core_u_mcp_server.py](mcp_experiment/core_u_mcp_server.py) で修正反映済。

---

## Exp 06：MCP `v1` ミニパワーオシロ ＆ Gate 1 原因確定（`USB-POW` 直結 Before/After）（`2026/12/16`）

- **開発ディレクトリ（正式移行先）**: [firmware/sandbox/CORE-U_MCP/v1](../../../../firmware/sandbox/CORE-U_MCP/v1/README.md)（`v1.0.0`, Flash `5,862 B` / SRAM `775 B`）
- **追加ハードウェア**: `M5Stack Button Unit (U027)`（実機確定結線：黒→`Pin 11 GND` / 赤→`5V` / 黄→`Pin 12 PC3` / 白 NC、内部 `10k/20k` 分圧により信号 `~3.5 V`）
- **一次成果物**:
  - Gate 1（After）レポート: [windows_gate1_direct_power_report.md](../../../../firmware/sandbox/CORE-U_MCP/v1/results/windows_gate1_direct_power_report.md)
  - 技術レビュー総括: [REVIEW_REPORT.md](../../../../firmware/sandbox/CORE-U_MCP/v1/REVIEW_REPORT.md)

### 結果
- **判定**: **`PASS`**（8-bit ミニパワーオシロ時間軸ドリフト **`0 ms`**、および Exp 04–05 の電源ドロップ真因を完全特定・解消）
- **Before（`USB-POW` にアイソレーター＋checker 有）→ After（`USB-POW` 直結・`USB-COM` にアイソレーター移設）比較**:
  - 経路実効抵抗 $R_{\text{eff}}$: `4.22 Ω` → **`0.070 Ω`**（約 1/60 へ劇減）
  - 0→100% 起動 `VBUS` 最小 / サグ: `2422 mV`（サグ `2852 mV`）→ **`5023 mV`**（サグ **`92.2 mV`**）
  - UVLO ヒカップ発振: `132 回`（60–80 Hz）→ **`0 回`（完全消滅）**
  - `700 mA` 突入時の 3.3V LDO (`VDD`): `2425 / 3479 mV` → **`3286 / 3290 mV`（最大変動 `≤ 4 mV`）**
  - ファン 100% 回転数: `6840 RPM` → **`8610 RPM`（`+25.9%`）**、0→10% 起動突入時間: `400 ms` → **わずか `20 ms`**
  - **`USB-COM` 側アイソレーター移設**: `COM25`（UPDI ヒューズ読出）および `COM26`（UART 150 点高速波形転送×3）がエラーゼロで完走。**「`USB-POW` 直結 ＋ `USB-COM` アイソレーター絶縁」** が標準構成として確定。
  - **ヒューズ実測確認**: `BODCFG = 0x00`（工場デフォルト BOD 無効）であることを確認。今後の実運用レシピでは `BODLEVEL2 (2.6 V)` 設定を推奨。
  - **v4 改版への重要な結論**: CORE-U v3 の電源・eFuse・3.3V LDO 設計自体は極めて健全であり、誤配線時の波形を理由とした電源大幅改版は不要（LDO ホールドアップ／後段バルク容量の要否は今後の 5V 3A 電源・2A 定格ステップ負荷試験後に最終判断する）。

---

## Exp 07：MCP `v2`（`CH0` UPDI 統合・Pattern B ⇄ Pattern A 往復 ＆ ゼロタッチ自己修復）（`2026/12/16`）

- **開発ディレクトリ**: [firmware/sandbox/CORE-U_MCP/v2](../../../../firmware/sandbox/CORE-U_MCP/v2/README.md)（`v2.0.0`, 全 14 ツール、Flash `5,882 B` / SRAM `775 B`）
- **構成**: Gate 1 確定標準結線（`USB-POW` 5V 1A 直結 ＋ `USB-COM` 12 Mbps USB アイソレーター経由 `CH342K`：`COM25` UPDI / `COM26` UART）
- **一次成果物**:
  - 実機検証レポート: [windows_v2_self_recovery_report.md](../../../../firmware/sandbox/CORE-U_MCP/v2/results/windows_v2_self_recovery_report.md)
  - 復帰直後オシロ波形: [v2_post_recovery_osc.svg](../../../../firmware/sandbox/CORE-U_MCP/v2/results/v2_post_recovery_osc.svg) / [v2_post_recovery_osc.json](../../../../firmware/sandbox/CORE-U_MCP/v2/results/v2_post_recovery_osc.json)

### 結果
- **判定**: **`PASS`（全 11 フェーズ ALL PASS・物理操作完全ゼロ・USB アイソレーター経由エラーゼロ）**
- **主な成果と実測値**:
  1. **デュアルポート自動検出 ＆ 手動操作ゼロの `v1 → v2` 自動更新**: `COM25 (CH0 UPDI)` / `COM26 (CH1 UART)` を自動同定し、`core_u_restore_agent_fw` により `7,453 ms` で `v2.0.0` へ自動更新（書込 `6,977 ms` ＋ 起動確認 `476 ms`）。
  2. **Pattern B → Pattern A（`samples/demo_beacon.hex`, `1,330 B`）**: 書込 `3,613 ms`、`t = 3 ms` で起動バナー捕捉、`seq = 0..20`（周期 `513–514 ms`）を欠損ゼロで受信（`PA4 = LOW` によりファン静音 `10–11 mA` 維持）。
  3. **意図的フリーズ（`samples/demo_hang_test.hex`, `186 B`）からのゼロタッチ自律自己修復**: `cli()`＋`while(1)`＋UART 無効で `CH1` 完全無応答を実証した状態から、`CH0` UPDI で `1E9421` 生存を確認し、基板非接触のまま **`7,472 ms`**（書込 `6,996 ms` ＋ 復帰確認 `476 ms`）で `v2.0.0` へ完全復帰。
  4. **復帰直後のミニパワーオシロ ＆ `INTREF 60 µs` 改善実証**: `0→100%`（`dt=2 ms × 150`）で `elapsed_ms = 298 ms`（ドリフト `0 ms`）、`VBUS min = 5,043 mV`（サグ `75.0 mV`）、`IBUS peak = 653 mA`、**`VDD = 3,290–3,290 mV`（全 150 点で `Δ0 mV`）** を達成。
  5. **次回（`v2.1`）向け高速化・UX 課題抽出**: 所要時間 `7.47 s` の内訳（Windows `pymcuprog` サブプロセス起動 `~2.9 s` ＋ 115200 bps 書込 `~4.1 s` ＋ 復帰確認 `0.48 s`）を特定。インプロセス呼び出し＋`230400 bps` 化、`flush_before_read` オプション、ポート占有エラー明示をバックログ化。

