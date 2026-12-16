<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# 既存マイコンボード × MCP（Model Context Protocol）開発状況調査 ＆ ADX CORE-U v3 実機ベンチマーク比較レポート

- **文書 ID**: `REPORT-ADX-MCP-001`
- **作成日**: 2026-12-15
- **ステータス**: 技術調査・ベンチマーク比較レポート
- **目的**: 2025〜2026 年時点における主要マイコンボードおよび半導体ベンダーの **MCP（Model Context Protocol）** 対応状況を体系的に調査・整理し、ADX プロジェクトが開発した `ADX CORE-U v3` の実機 MCP 実験結果をベンチマークとして多軸比較することで、CORE-U v3 の技術的優位性・課題・今後の差別化戦略を明確化する。
- **参照一次資料（ADX 側ベンチマーク）**:
  - 実機実験レポート: [windows_mcp_report.md](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/windows_mcp_report.md)
  - 計測データ JSON: [fan_sweep_mcp.json](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/fan_sweep_mcp.json)
  - MCP サーバー実装: [core_u_mcp_server.py](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/core_u_mcp_server.py)
  - MCU ファームウェア: [core_u_mcp_fw.c](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/fw/core_u_mcp_fw.c)
  - 実験ログ総括: [experiment_log.md](../../hardware/CORE-U/v3/hands_on_review/experiment_log.md)

---

## 1. エグゼクティブサマリー（5 つの核心的知見）

1. **2025〜2026 年で「マイコン × MCP」は 4 つの明確なレイヤーに分化して急拡大している**
   - 半導体大手の公式対応（Microchip / Nordic / NXP / ST / Espressif）はまず **ドキュメント参照・レジスタ検索 MCP** から始まり、次いで **開発ツールチェーン／デバッガ連携 MCP**（`arduino-cli`, `probe-rs`, `STM32CubeProgrammer`, `pymcuprog`）と **クラウド／オンデバイス IoT 制御 MCP**（Espressif `mcp-c-sdk`, `xiaozhi-esp32`, `Arduino Cloud MCP`, Home Assistant / ESPHome）へ拡大している。
2. **既存マイコンエコシステムは「開発自動化」と「IoT 遠隔操作」に二極化しており、「電気特性を自己計測する HIL 実験ベンチ」の空白地帯がある**
   - Arduino / STM32 / RP2040 系の MCP は「コード生成→ビルド→書き込み→ログ確認」が中心であり、ESP32 系は「Wi-Fi 越しに家電・ロボットを動かす」ことが中心である。一方、オシロスコープや電源を操作する `SCPI_MCP` 系は高価な卓上計測器を前提とする。
   - **ボード単体に電圧・電流・自己電源計測と eFuse 保護を備え、AI が外部計測器なしで物理特性を定量評価できるマイコンボード** は、既存の主流ボードにはほぼ存在しない。
3. **ADX CORE-U v3 の実機ベンチマークは「8-bit / 16 KB Flash 級」として異例の性能と実用性を実証した**
   - `ATtiny1616` 上の統合 MCP エージェント FW（LED・サーボ・25 kHz ファン・FG 回転数・VDD/VBUS/IBUS 計測を 1 本に集約）は **Flash `3,774 B`（23.0%）、静的 RAM わずか `19 B`（0.93%）** に収まった。
   - 実機スイープ JSON（`uptime_ms` 差分）から算出した 1 ステップあたりの通信＋3ch×16回 ADC＋JSON 応答オーバーヘッドは **`2〜4 ms`（ジッタ 2 ms 未満）** と極めて決定論的である。
   - AI エージェントは単なる「操作」に留まらず、**ノイズ源（ファン回転）の自律切り分け再計測、LED 単体電流（`+4 mA`）分離、OLS 回帰による電源インピーダンス推定（`4.22 Ω`, $R^2 = 0.936$）、過渡電圧ドロップ（`3069 mV`）捕捉、さらに 4 線 PWM ファンの Hi-Z フェイルセーフ仕様バグの発見・修正** まで一気通貫で完遂した。
4. **物理ハードウェア構造（`CH342K` 2ch 分離 ＋ `TPS259470` eFuse ＋ オンボード ADC）が AI エージェント運用上の本質的な弱点を解決している**
   - 既存マイコン MCP が最も苦戦する **「書き込みポートとシリアルモニタの競合」** と **「AI 誤操作による電気的破損リスク」** に対し、CORE-U v3 はソフトウェア側の回避策ではなくハードウェア構造で解答を出している。
5. **今後の最大の伸びしろは「未活用の `CH0`（UPDI 書き込み）統合」と「安全状態プロファイルの標準化」**
   - 現状の `core_u_mcp_server.py` は固定 FW 上の 7 ツール実行に特化しており、既存ツール群（`arduino-mcp-server`, `pymcuprog-mcp`, `embedded-debugger-mcp`）が強みを持つ **自律ビルド＆フラッシュ・ループ** は未統合である。`CH0`（UPDI）と `CH1`（UART）の物理分離を活かして `pymcuprog` 書き込みまで統合すれば、**「書き込み中でも計測・電源監視が途切れない」唯一無二の Agentic HIL プラットフォーム** へ進化できる。

---

## 2. 既存マイコンボード・半導体ベンダー × MCP の開発状況（2025〜2026）

### 2-1. アーキテクチャ 4 分類

2026 年 12 月現在、組み込み・マイコン領域における MCP の実装形態は以下の 4 タイプに整理できる。

```mermaid
flowchart LR
    AI["AI エージェント / IDE\n(Antigravity / Claude / Cursor / Codex)"]

    subgraph TypeA["Type A: 公式知識・仕様参照 MCP"]
        A1["Microchip MCP / MPLAB-DOCS\nNordic MCP / NXP Docs MCP\nmcp.espressif.com"]
    end

    subgraph TypeB["Type B: 開発ツール・デバッガ MCP"]
        B1["arduino-mcp-server (arduino-cli)\nembedded-debugger-mcp (probe-rs)\npymcuprog-mcp / STM32Cube"]
    end

    subgraph TypeC["Type C: ホスト側シリアル／HIL ブリッジ MCP"]
        C1["SWITCHSCIENCE/mcp-micropython-bridge\nFirmata / Serial MCP / SCPI_MCP\n★ ADX CORE-U v3 (core_u_mcp_server.py)"]
    end

    subgraph TypeD["Type D: オンデバイス ＆ クラウド IoT MCP"]
        D1["Espressif mcp-c-sdk / xiaozhi-esp32\nNXP Zephyr MCP\nArduino Cloud MCP / Home Assistant MCP"]
    end

    AI -->|Streamable HTTP| TypeA
    AI -->|STDIO / Local| TypeB
    AI -->|STDIO / Local UART・SCPI| TypeC
    AI -->|HTTP・SSE・MQTT・Cloud| TypeD

    TypeB -->|SWD / JTAG / UPDI / Bootloader| MCU1["実機 MCU\n(STM32 / RP2350 / ESP32 / AVR)"]
    TypeC -->|UART / USB-Serial / VISA| MCU2["実機 MCU / 計測器\n(ADX CORE-U v3 / MicroPython / 卓上機器)"]
    TypeD -->|Wi-Fi / Ethernet / Cloud API| MCU3["ネットワーク接続 MCU\n(ESP32-S3・C3・P4 / Arduino Cloud 対応機)"]
```

| 分類 | 概要 | 主な目的 | 物理ハードウェアとの距離 |
| :--- | :--- | :--- | :--- |
| **Type A：ベンダー公式ドキュメント MCP** | データシート、レジスタ定義、Kconfig、在庫・型番情報をリモート MCP で AI に供給 | コーディング時のハルシネーション防止・部品選定 | 論理層のみ（実機非接続） |
| **Type B：ツールチェーン／デバッガ MCP** | `arduino-cli`, `probe-rs`, OpenOCD, `pymcuprog`, ESP-IDF をラップし、AI にビルド・書き込み・メモリ/RTT 調査を委譲 | **自律 Edit-Build-Flash-Debug ループ** | 書き込み・デバッグ線（SWD/UPDI/Boot）経由 |
| **Type C：ホスト側シリアル／HIL ブリッジ MCP** | PC 上の軽量 MCP サーバーが UART / REPL / Firmata / SCPI 経由で実機と対話し、アクチュエータ操作や計測を実行 | **実機制御・試作・Hardware-in-the-Loop（HIL）評価** | リアルタイム I/O 制御（数 ms〜数十 ms） |
| **Type D：オンデバイス／クラウド IoT MCP** | ESP32 等の Wi-Fi マイコン自身に JSON-RPC MCP サーバーを搭載、またはクラウド/Home Assistant 側を MCP 化 | **スタンドアロン AI IoT・スマートホーム・音声ロボ制御** | ネットワーク経由（数十 ms〜数秒） |

---

### 2-2. 主要マイコンボード・半導体ベンダー別の最新対応状況

| プラットフォーム / ベンダー | 公式対応の有無 | 代表プロジェクト・製品 | 主なアーキテクチャ | 特徴・強み | 課題・制約 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Espressif (ESP32 / S3 / C3 / P4)** | **あり（最先端）** | `espressif/esp-iot-solution` (`mcp-c-sdk`), `mcp.espressif.com`, `78/xiaozhi-esp32`, `cmd0s/esp32-ai-loop-mcp-server` | **Type A / B / D** | **MCU 単体完結 MCP の先頭走者**。`mcp-c-sdk` は FreeRTOS 上で Streamable HTTP / MQTT 経由のネイティブ MCP サーバー／クライアントを実現。`xiaozhi-esp32` は音声対話＋MCP デバイス制御のデファクト級 OSS。 | Wi-Fi スタック＋HTTP/JSON-RPC＋TLS を抱えるため **MB 級 Flash・数十〜百 KB 級 RAM** が必要。オンボード電力/電流計測や eFuse 保護は標準搭載されない。 |
| **Arduino (UNO / Nano / R4 / Cloud)** | **あり（Cloud 中心）** | **Arduino Cloud MCP**（2026 年 12 月 Public Preview）、`hardware-mcp/arduino-mcp-server`、`amahpour/arduino-mcp-server-simple`、`mcp-arduino-server` | **Type B / C / D** | 公式 **Arduino Cloud MCP** はリモートホスト型で、自然言語から Things・変数・ダッシュボード・アラートを自動生成可能。コミュニティの `arduino-mcp-server` は `arduino-cli` ラップ＋電気安全事前チェック＋シリアル監視を実装。 | ローカル単体ボードの公式 MCP は未提供。Arduino Cloud MCP は有料プラン＆クラウド経由が前提。標準 UNO 等は **書き込みとシリアルモニタが単一 UART で競合** しやすい。 |
| **Raspberry Pi Pico (RP2040 / RP2350) & MicroPython 勢** | コミュニティ主導（Pi SBC は独自活用活発） | `SWITCHSCIENCE/mcp-micropython-bridge`、`embedded-debugger-mcp` (`probe-rs`)、Raspberry Pi 5 上の FastMCP サーバー | **Type B / C** | スイッチサイエンス発の **`mcp-micropython-bridge`** は USB シリアル / WebREPL 経由で MicroPython REPL を直接操作し、接続配線情報を **`/HARDWARE.md`** として AI と共有・蓄積する独自ワークフローを確立。RP2350 は `probe-rs` MCP とも高相性。 | MicroPython ランタイム前提のため、厳密なリアルタイム制御や 8-bit 級の極小コストには不向き。電源電圧・電流のオンボード計測機構は標準装備されない。 |
| **STMicroelectronics (STM32)** | **あり（ツール連携開始）** | **STM32CubeProgrammer Context**（公式 Agentic AI パッケージ）、`Adancurusul/embedded-debugger-mcp`、`stm32-mcp`、`mcp-stm32cubeide-server` | **Type B** | `probe-rs` / ST-Link / SWD 経由で **レジスタ参照・ブレークポイント・スタック巻き戻し・RTT ログ・クラッシュ自動診断** まで AI が実行可能。産業用ファームウェアの自律デバッグに最強クラス。 | 別途デバッグプローブ（ST-Link / J-Link 等）や Rust/CubeIDE 環境構築が必要。物理負荷（モータ・ファン等）の電力品質計測は外部機器任せ。 |
| **Microchip (AVR / ATtiny / PIC)** | **あり（Docs / 部品情報）** | **Microchip MCP Server** / **MPLAB-DOCS MCP Server**（公式 Streamable HTTP）、`lucasgerads/pymcuprog-mcp` | **Type A / B** | 公式リモート MCP でデータシート・コード例・在庫・価格・コンプライアンス情報を無料提供。コミュニティの `pymcuprog-mcp` が UPDI / PICkit 4 / nEDBG 経由の書き込みを MCP 化。 | **8-bit AVR / ATtiny 実機上で動作する HIL テレメトリ MCP の事例は極めて希少**（ほぼ書き込みツール止まり）。 |
| **Nordic Semiconductor (nRF)** | **あり** | **Nordic MCP**（nRF Connect SDK / nRF Cloud 連携） | **Type A / D** | Kconfig / DeviceTree / SDK ドキュメント参照に加え、nRF Cloud 経由のフリート・フィールドデータ取得を公式サポート。 | nRF エコシステム（BLE/Cellular IoT）特化。ベンチ上の汎用アクチュエータ評価用途ではない。 |
| **NXP Semiconductors** | **あり（積極的）** | **NXP Agentic AI**（Docs MCP, MCUXpresso for VS Code, FreeMASTER, S32DS, MBDT, Zephyr MCP 実装） | **Type A / B / D** | ドキュメントから IDE・FreeMASTER（リアルタイム変数監視）・Zephyr エッジ MCP まで半導体ベンダー中トップクラスの包括展開。 | 対象はハイエンド Cortex-M / 車載・産業 SoC 中心で、導入環境が大規模。 |
| **M5Stack / Seeed Studio** | コミュニティ主導 | `stackchan-mcp`（StackChan 向け MCP ブリッジ）、XIAO × MicroPython / Arduino MCP | **Type C / D** | 液晶・スピーカー・サーボが一体化した筐体で「身体を持つ AI コンパニオン」用途に強い。 | エンタメ・プロトタイピング寄りであり、電気的特性評価（電源インピーダンスや過渡ドロップ解析）の道具立ては持たない。 |
| **【参考】卓上計測器・HIL 専用勢** | コミュニティ / 専業 OSS | `colingimenez/SCPI_MCP`、`armchairdeity/mcp-server-scpi`、`siglent-scpi-mcp`、`agentic-hil/agentic-hil` | **Type C** | オシロスコープ・マルチメータ・安定化電源を SCPI/VISA 経由で AI が直接操作し、波形スクリーンショットの視覚解析まで実施可能。 | 計測器一式で **数万円〜数十万円規模の設備投資** と配線・セットアップが必要。 |

---

## 3. ADX CORE-U v3 MCP 実装のベンチマーク分析

### 3-1. システム構成と定量プロファイル

今回 ADX プロジェクトで実装・実機検証した `ADX CORE-U v3` の MCP 構成は、分類上 **「Type C（ホスト側シリアル HIL ブリッジ MCP）」の極限軽量・計測一体型** に位置づけられる。

| 評価項目 | ADX CORE-U v3 実測値・仕様 | 技術的意義 |
| :--- | :--- | :--- |
| **ターゲット MCU** | `ATtiny1616-MNR`（8-bit AVR, `10 MHz`, Flash `16 KB`, SRAM `2 KB`） | 32-bit Wi-Fi MCU ではなく **極小 8-bit MCU** で実用的な MCP デバイスを実現 |
| **FW フットプリント（実測）** | **Flash `3,774 B`**（`text 3770 + data 4`、占有率 **23.0%**）<br>**静的 RAM `19 B`**（`data 4 + bss 15`、占有率 **0.93%**）＋ スタック RX バッファ `64 B` | 1 本の統合 FW に LED PWM / サーボ 50 Hz / ファン 25 kHz / FG タコメータ / 3ch 16倍平均 ADC / JSON 応答を全て収めても **Flash 77%・RAM 95% 以上が余る** |
| **ハードウェアタイマ配分** | `TCA0`（LED ~610 Hz）、`TCB0`（サーボ 50 Hz）、`TCD0`（ファン 25.000 kHz）、`TCB1`（1.000 ms tick ＋ 1.000 s FG ゲート） | 4 系統タイマを完全分離し、**ペリフェラル競合ゼロ** で動的モード切替を実現 |
| **USB インターフェース** | `CH342K` 物理 2ch 分離（`CH0` = `COM25` SerialUPDI 書き込み / `CH1` = `COM26` `115200 8N1` UART 制御） | 書き込みポートと MCP 通信ポートが物理的に独立しており、**ポート取り合いが発生しない** |
| **オンボード計測＆保護** | `VDD`（1.1 V 内部基準自己計測）、`VBUS`（PA5, 0.5 V/V）、`IBUS`（PA7, 1.0 V/A）、`PB5`（USB-COM 検知）、`TPS259470` eFuse（UVLO 3.7/4.02 V・過電流保護・ソフトスタート） | **外部テスターや電流プローブ無し** で電圧・電流・消費電力・インピーダンス・過渡 sag をリアルタイム取得 |
| **ホスト側 MCP サーバー** | `core_u_mcp_server.py`（666 行、STDIO JSON-RPC 2.0、7 ツール） | **サードパーティ MCP SDK 依存ゼロ**（Python 3 標準ライブラリ ＋ `pyserial` のみ）。`--port auto` 自動検出、`--mock` オフライン検証、`--self-test` 3 秒疎通確認、結果 JSON 自動保存を内蔵 |
| **コスト構造** | 想定原価 `$6.8`（120 pcs ロット時）、想定販売価格 **`$27`** | 卓上計測器群の数十分の一の価格で「制御＋計測＋保護」を 1 枚に集約 |

---

### 3-2. 実機ベンチマーク結果（2026-12-15 Windows Antigravity 実験）

Windows 上の Antigravity IDE から `adx-core-u-v3` MCP サーバー（`Python 3.14.0`, `pyserial 3.5`, `--port auto` → `COM26` 自動認識）経由で `FAN-4020-PWM-5V` 接続実機を自律実験した結果から、以下の 4 つのベンチマーク指標が実証された。

#### (1) 通信・計測レイテンシと決定論性（`fan_sweep_mcp.json` 実測解析）

`core_u_run_sweep`（`settle_ms = 2000 ms`、6 点スイープ）における MCU 内蔵 `uptime_ms` のステップ間差分を解析すると、以下の通り **極めて小さく安定したオーバーヘッド** が確認できる。

| ステップ | 設定 PWM | `spinup_kick` | `uptime_ms` (実測) | 前点との差分 Δt | 規定待機時間 | **純粋 MCP/UART/ADC オーバーヘッド** |
| :---: | ---: | :---: | ---: | ---: | ---: | ---: |
| 0 | `0%` | `false` | `319,754 ms` | — | `2000 ms` | — |
| 1 | `20%` | `true` | `322,130 ms` | `2,376 ms` | `2000 + 350 ms` | **`~26 ms`** *(事前 `SENSE` + `FAN 50` + `FAN 20` + `SENSE` 4往復)* |
| 2 | `40%` | `false` | `324,132 ms` | `2,002 ms` | `2000 ms` | **`~2 ms`** *(`FAN 40` + `SENSE` 2往復)* |
| 3 | `60%` | `false` | `326,136 ms` | `2,004 ms` | `2000 ms` | **`~4 ms`** |
| 4 | `80%` | `false` | `328,139 ms` | `2,003 ms` | `2000 ms` | **`~3 ms`** |
| 5 | `100%` | `false` | `330,143 ms` | `2,004 ms` | `2000 ms` | **`~4 ms`** |

- 1 コマンドあたり（PC 送信 → MCU 解析・3ch×16回 ADC 変換・JSON 出力 → PC パース）の実効遅延は **`1〜2 ms`（1 ステップ 2 往復で `2〜4 ms`）**。
- クラウド経由 MCP（`Arduino Cloud MCP` 等：数百 ms〜数秒）や Wi-Fi HTTP MCP（ESP32：数十 ms＋Wi-Fi ジッタ）と比較し、**2 桁近い低遅延・低ジッタ** を達成している。

#### (2) 自律ノイズ切り分け ＆ 微小電流分解能

- 初期 `idle` 状態ではファンが `6900 RPM` で全速回転しており、BLDC 転流リップル（`174〜249 mA`）が LED 消費電流を覆い隠していた。
- AI エージェントは数値の揺らぎからノイズ源を自ら特定し、`core_u_set_fan(0)` でファンを完全停止させた上で再計測を実行。結果、**待機 `13 mA`（LED 0）→ `14 mA`（LED 32, `+1 mA`）→ `17 mA`（LED 255, `+4 mA`）** を綺麗に分離した。

#### (3) 自動スイープによる物理モデリング（電源インピーダンス推定）

| PWM (%) | FG (Hz) | 回転数 (RPM) | 回転効率 (RPM/%) | `VBUS` (mV) | `IBUS` (mA) | 消費電力 (W) | `VDD` (mV) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `0` | `0` | `0` | — | `5435` | `13` | `0.071` | `3290` |
| `20` | `56` | `1680` | `84.0` | `5294` | `36` | `0.191` | `3290` |
| `40` | `112` | `3360` | `84.0` | `5103` | `44` | `0.225` | `3290` |
| `60` | `161` | `4830` | `80.5` | `4917` | `107` | `0.526` | `3290` |
| `80` | `199` | `5970` | `74.6` | `4522` | `167` | `0.755` | `3289` |
| `100` | `228` | `6840` | `68.4` | `4329` | `275` | `1.190` | `3288` |

- AI は取得データから OLS 線形回帰を実行し、$V_{\text{BUS}} = 5.385\text{ V} - 4.22\ \Omega \times I_{\text{BUS}}$ ($R^2 = 0.936$) を導出（0%→100% 端点計算の `4.22 Ω` と完全一致）。
- **【後続 Gate 1 実証追記（2026-12-16）】**: この `4.22 Ω` の正体は、実験台の **`USB-POW` 側に誤挿入されていた USB アイソレーター（内蔵絶縁 DC-DC）＋ checker** であることが `v1` ミニパワーオシロ検証（[REVIEW_REPORT.md](../../firmware/sandbox/CORE-U_MCP/v1/REVIEW_REPORT.md)）で特定された。`USB-POW` を直結しアイソレーターを本来の `USB-COM` 側へ移設した結果、**$R_{\text{eff}} = 0.070\ \Omega$・`700 mA` 突入時の `VDD` 変動 `≤ 4 mV`・ファン `8610 RPM`** へ劇的改善し、「オンボード計測が実験環境の誤配線トラブルを自己診断した」好例となった。
- さらに `60%` 以上で `VBUS < 5.0 V` となったことが原因で回転効率が `84.0 → 80.5 → 74.6 → 68.4 RPM/%` と頭打ちしている物理的因果関係まで自動解析した。

#### (4) 過渡耐性の捕捉 ＆ 物理仕様バグの発見・即時フィードバック

- 定常負荷 `0〜275 mA` での `VDD` 変動はわずか **`-2 mV`（`3290 → 3288 mV`）**。
- `10% → core_u_set_idle` 遷移時（実質 `10% → 100%` ステップ突入）には **`VBUS = 3069 mV` / `VDD = 3144 mV`（`-146 mV`）** の過渡電圧ドロップを MCP テレメトリ上で捕捉しつつ、MCU リセット・USB 切断ゼロで定常復帰した。
- **最重要の副産物**：実機テストを通じて「サーボでは安全停止である `PA4 = Hi-Z`（`MODE IDLE`）が、Intel 4 線 PWM ファン規格では内部プルアップにより **フェイルセーフ全速回転（`6990 RPM`）** になる」という物理仕様差を発見し、即座に [core_u_mcp_server.py](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/core_u_mcp_server.py#L505-L512) のスイープ終了動作をアクティブ Low 保持（`FAN 0`）へ修正できた。

---

## 4. 既存マイコンボード × MCP との多軸ベンチマーク比較

### 4-1. 総合比較マトリクス

| 比較軸 | **ADX CORE-U v3**<br>(`core_u_mcp_server.py`) | **ESP32-S3 / C3**<br>(`esp-mcp` / `xiaozhi-esp32`) | **Arduino UNO / R4**<br>(`arduino-mcp-server`) | **Arduino Cloud**<br>(`Arduino Cloud MCP`) | **RP2040 / ESP32**<br>(`mcp-micropython-bridge`) | **STM32 / RP2350**<br>(`embedded-debugger-mcp`) | **卓上計測器群**<br>(`SCPI_MCP`) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **MCP 型分類** | Type C（HIL ブリッジ） | Type D（オンデバイス） | Type B（CLI ラッパ） | Type D（クラウド） | Type C（REPL ブリッジ） | Type B（SWD デバッガ） | Type C（計測器制御） |
| **MCU / 実行基盤** | **ATtiny1616** (8-bit, 10 MHz) | ESP32-S3/C3/P4 (32-bit, Wi-Fi) | AVR / RA4M1 等 | Arduino Cloud 対応ボード全般 | RP2040 / ESP32 (MicroPython) | Cortex-M / RISC-V + Debug Probe | オシロ・電源・DMM |
| **MCU 側占有リソース** | **Flash 3.77 KB / 静的 RAM 19 B** | Flash 数百 KB〜MB / RAM 数十〜百 KB 級 | スケッチ依存 | Cloud Agent FW（数十〜数百 KB） | MicroPython VM（数百 KB） | ターゲット FW 依存（RTT 数 KB） | 計測器内蔵 |
| **ホスト側依存環境** | **Python 標準 ＋ `pyserial` のみ**（MCP SDK 不要） | 不要（HTTP 直結）またはローカルゲートウェイ | Node.js / `arduino-cli` / Python | クラウド認証のみ（有料プラン要） | Python / `uv` / MCP SDK | Rust (`cargo`) / `probe-rs` / SWD プローブ | Python / PyVISA / LAN・USB |
| **書き込み vs 通信の分離** | **◎ 物理 2ch 完全分離** (`CH342K`: UPDI + UART) | △ 単一 USB-UART 競合あり（専用ツールで回避） | △ 単一 UART で競合しやすい | ◎ OTA（Wi-Fi 経由） | △ 同一 REPL シリアルを共有 | ◎ SWD + RTT で非干渉 | — |
| **内蔵物理テレメトリ** | **◎ 標準内蔵** (`VDD` / `VBUS` / `IBUS` / `RPM` / `USB_COM`) | × 外部センサ追加必須 | × 外部センサ追加必須 | △ 外部センサ接続前提 | × 外部センサ追加必須 | × 外部計測器必須（メモリ/レジスタのみ） | **◎ 高精度・広帯域** |
| **AI 誤操作時の物理保護** | **◎ eFuse (`TPS259470`) 内蔵**（過電流・UVLO・ソフトスタート） | × 保護回路は基本最小限 | × 基本ヒューズ程度 | × ソフト承認頼み | × 基本最小限 | × ターゲット基板依存 | ◎ 電源 OCP/OVP 内蔵 |
| **制御・計測レイテンシ** | **◎ `2〜4 ms`**（決定論的） | ○ 数十 ms（Wi-Fi 揺らぎあり） | △ ビルド込み数十秒 / UART 数十 ms | △ 数百 ms〜数秒 | ○ 数十 ms（REPL 解釈含む） | ○ 数 ms〜数十 ms（SWD/RTT） | ○ 数十〜数百 ms |
| **自律 FW 書換ループ** | **× 未実装（今後の最大課題）** | △ `esp32-ai-loop` 併用で可 | **◎ 標準対応** | △ スケッチ管理連携 | **◎ REPL で即時実行** | **◎ ビルド〜クラッシュ解析まで対応** | — |
| **ネットワーク単体自律性** | **× ホスト PC（USB）必須** | **◎ Wi-Fi / MQTT 単体動作** | × ホスト PC 必須 | **◎ クラウド常時接続** | △ WebREPL で一部可 | × ホスト PC 必須 | △ LAN 経由 PC 制御 |
| **実機導入コスト目安** | **約 `$27`**（想定売価） | `$5〜$15`（計測・保護なし） | `$15〜$30`（計測・保護なし） | ボード代 ＋ 月額課金 | `$5〜$15`（計測・保護なし） | ボード ＋ プローブ（`$20〜$60+`） | `$500〜$5,000+` |

---

### 4-2. ADX CORE-U v3 が既存エコシステムに対して持つ 5 つの独自優位性

1. **「外部計測器ゼロ」で完結する Closed-Loop 物理評価（Zero-Instrument HIL）**
   - 既存マイコンボード＋MCP の大半は「GPIO を High にした」「サーボ角度を送った」という **開ループ（Open-Loop）操作** に留まる。
   - ADX CORE-U v3 は `VBUS`・`IBUS`・`VDD`・`RPM` を標準搭載しているため、AI エージェントが「コマンドを打った結果、電力・電圧・回転数が物理的にどう変化したか」を **1 枚のボードだけで閉ループ観測** できる。今回の「LED `+4 mA` 分離」や「電源インピーダンス `4.22 Ω` 回帰推定」は、通常の Arduino や ESP32 では外付け INA219 やオシロスコープを追加しない限り原理的に不可能である。
2. **極小フットプリント（`3.77 KB Flash` / `19 B RAM`）による圧倒的な決定論性と低コスト**
   - JSON-RPC 2.0 の重いパース・スキーマ管理をホスト側（`core_u_mcp_server.py`）に寄せ、MCU 側は「1 行 ASCII → 1 行 JSON」の極小プロトコルに徹する二層分離により、ESP32 `mcp-c-sdk` 比で **Flash 約 1/100 規模、RAM 約 1/1000 規模** のリソースで同等の AI ツール体験を実現し、しかも **`2〜4 ms`** の決定論的応答を達成した。
3. **ハードウェアによる AI 安全境界（Physical Safety Guardrail）**
   - Arduino Cloud MCP の公式ガイドでも「AI がリレーやファン等の物理ハードウェアを誤操作するリスク」が最大の懸念として挙げられているが、既存勢の対策は主に「プロンプト注意喚起」や「人間の承認ダイアログ」などソフトウェア層に偏っている。
   - ADX CORE-U v3 は **`TPS259470` eFuse** ＋ **リアルタイム `IBUS` 監視** を基板標準装備しており、実際に Exp 02（`SPK HAT` の `163 mA` ラッチアップ異常検知）や Exp 04/05（`VBUS` 3 V 台ドロップ・UVLO 発振）でも **本体無傷・無リセット** で耐え切った。これは「AI に物理世界を触らせるボード」として極めて強い構造的優位性である。
4. **`CH342K` 物理 2ch 分離による「ポート競合ゼロ」構造**
   - `arduino-mcp-server` や `esp32-ai-loop-mcp-server` がわざわざ複雑なバックグラウンドスレッド制御（書き込み時だけシリアルモニタを一時解放する処理）を書いている根本原因は「書き込み線と通信線が 1 本の USB-UART を共有していること」にある。CORE-U v3 は `CH0 (UPDI)` と `CH1 (UART)` を物理分離しているため、この問題が構造上発生しない。
5. **導入摩擦の極小化（Zero MCP SDK Dependency）**
   - Python 標準ライブラリ＋`pyserial` のみで動作し、`npm`・`cargo`・`FastMCP` 等のバージョン依存に巻き込まれない。さらに `--port auto`（`VID 1A86` 優先＋`PING` ハンドシェイク）、`--self-test`、`--mock` を備え、Windows へのハンドオフ直後に一発で実機完走した実績が再現性の高さを証明している。

---

### 4-3. 正直なギャップ・弱点（既存エコシステムに劣る点）

ベンチマーク比較から、現時点の ADX CORE-U v3 MCP 実装における明確な弱点・未整備領域も浮き彫りになった。

1. **「自律 FW 生成 → ビルド → 書き込み → 検証」ループが未統合（最大ギャップ）**
   - 現状の `core_u_mcp_server.py` は事前書き込み済みの `core-u-v3-mcp` FW を操作する 7 ツールのみを提供する。
   - `arduino-mcp-server`、`pymcuprog-mcp`、`embedded-debugger-mcp` が実現している「AI が C コードを書き換え、コンパイルし、フラッシュしてテストする」機能は未実装である（せっかく `CH0` UPDI ポートが独立しているのに、まだ MCP ツールから触れていない）。
2. **スタンドアロン・ネットワーク自律性の欠如**
   - `ESP32`（`mcp-c-sdk` / `xiaozhi-esp32`）や `Arduino Cloud MCP` のように、PC なしで Wi-Fi / MQTT 経由でクラウド LLM やスマートホームと直接つながる用途には単体では使えない。
3. **汎用 I/O・接続デバイス自己記述の不足**
   - 現状のツール群は `LED` / `MG90S サーボ` / `4線 PWM ファン` に特化している。`SWITCHSCIENCE/mcp-micropython-bridge` の `/HARDWARE.md` 連携のような「ADX 20 ピンバスに何が繋がっているかを AI と構造化共有し、I²C/SPI/DAC/GPIO を汎用操作する仕組み」はまだない。
4. **負荷種別ごとの「安全停止（Safe State）」定義の抽象化不足**
   - Exp 05 で判明した通り、`PA4 = Hi-Z` はサーボには安全停止だが 4 線 PWM ファンには 100% 全速回転になる。汎用アクチュエータ対応を広げるほど、「ツール単位の安全な終了状態・電流上限（Soft eFuse 閾値）」を宣言的に管理する仕組みが不可欠になる。
5. **外部電源経路インピーダンスへの感度（＝給電環境の自動自己診断ニーズ）**
   - Exp 04（`3.9 Ω` での `80 Hz` UVLO 弛張発振）および Exp 05（`4.22 Ω` での 60% 以上 RPM 頭打ち）は、後続の Gate 1 検証により **`USB-POW` 側への USB アイソレーター誤配置** が真因であると確定した（直結化で $R_{\text{eff}} = 0.070\ \Omega$・UVLO 発振 0 回へ解消）。これはオンボード計測が実験環境の誤配線を可視化できる強みであると同時に、「`USB-POW` 直結・`USB-COM` 絶縁」という標準結線ガイドラインと、AI による事前インピーダンス警告機能の重要性を示している。

---

## 5. 市場構造分析：なぜ「AI-Native HIL ベンチ」はまだ存在しないのか ＆ 次期競合予測

技術的に見れば、電流センス・eFuse・2ch USB-UART を 1 枚のマイコン基板に載せること自体は決して不可能ではない。にもかかわらず 2026 年末時点で「AI-Native HIL ベンチ」と呼べる市販ボードがほとんど見当たらない背景には、**技術以外の 5 つの構造的要因** がある。

### 5-1. 未登場の 5 つの構造的理由

1. **ハードウェア開発サイクル（12〜24 ヶ月）と MCP 普及速度（数ヶ月）のタイムラグ**
   - MCP が組み込み開発・ハードウェア制御へ本格波及したのは 2025 年後半〜2026 年である。
   - 一方、商用マイコンボードの企画→設計→試作→認証（CE/FCC/技適）→量産には通常 1〜2 年を要する。現在流通しているボードの大半は **「MCP 登場以前に設計されたハードウェア」** に対してソフトウェア（CLI ラッパや Cloud MCP）を後付けしている段階に留まる。
2. **「人間が机の前に座っている前提」の設計慣性**
   - 従来の開発ボードは、人間の五感と手があることを暗黙の前提としてきた（発熱・異音・暴走は人間が気づいて USB を抜く、書き込み時は人間がシリアルモニタを閉じる）。
   - AI エージェントは臭いも音も分からず USB も抜けない。したがって **「eFuse による物理遮断」「毎コマンドでの `VBUS`/`IBUS` 自己計測」「UPDI/UART 物理 2ch 分離」が“贅沢品”から“必須要件”へ転換した** のは、AI が実機を自律操作し始めたごく最近のことである。
3. **BOM 価格破壊の呪縛（計測と保護は真っ先に削られる）**
   - 一般のマイコン開発ボード市場（ESP32 DevKit / Pico / XIAO 等）は `$4〜$10` 帯の激しい BOM 競争下にある。単価 `$1〜$2` 級の eFuse（`TPS259470` 等）・電流センス回路・2ch USB-UART（`CH342K`）・電源分離 USB-C を積めば BOM が 2〜3 倍に跳ね上がるため、人間向けの企画会議では「テスターで測ればよい」と真っ先に削減対象になる。
   - 逆に電流計測付きツールを提供するプロ向け市場（Nordic `PPK2` や ST `STLINK-V3PWR`、卓上計測器等）は `$100〜` の高単価帯であり、`$27` でマイコン一体型を作るインセンティブが働きにくい（イノベーションのジレンマ）。
4. **半導体ベンダー社内の組織 KPI のズレ**
   - 半導体メーカー（ST / Microchip / NXP / Espressif）の評価ボードは「自社シリコンを大量販売するための販促ツール」である。他社製 eFuse や電源計測回路を盛り込んで基板単価を上げるより、自社 MCU の全ピンを素直に引き出す構成の方が社内承認を通しやすい。
5. **「AI 対応＝高スペック 32-bit / Wi-Fi / NPU」という先入観**
   - 大手・メイカー系を問わず「AI 向けボード」を企画すると、反射的に ESP32-S3 / NPU / Linux 搭載機の発想へ傾く。**「知能はホスト側 LLM に全振りし、ボード側は 8-bit 10 MHz の決定論的タイマ＋電力計測＋保護に徹する」** という引き算の設計思想は、スペック表競争に慣れた既存プレイヤーほど出しにくい。

---

### 5-2. 2027〜2028 年に向けた次期競合予測（どこから出てきそうか）

上記のタイムラグが解消される **2027〜2028 年には、確実に複数の出自から類似コンセプトのハードウェアが登場する** と予測される。ただし、各プレイヤーの出自によって製品像と弱点は明確に分かれる。

| 出自・有力プレイヤー | 予測される次期製品像 | 強み | ADX CORE-U v3 対比での弱点・ズレ |
| :--- | :--- | :--- | :--- |
| **① メイカー系ハードウェア企業**<br>（Seeed Studio / M5Stack / SparkFun / Adafruit / Pimoroni） | 企画〜発売が 3〜6 ヶ月と最速。ESP32-S3 / RP2350 に INA219/INA226 等の電流センサ＋公式 MCP FW を積んだ **「MCP Agent Starter Kit」**。 | 圧倒的な開発速度・販路・Grove/Qwiic 資産・価格競争力。 | 液晶・Wi-Fi・バッテリー等の「全部盛りガジェット」になりやすく、産業寄りの電源分離・eFuse 保護・決定論的計測品質は中途半端になりやすい。 |
| **② デバッガ・半導体勢の進化版**<br>（Raspberry Pi Debug Probe 次世代 / `STLINK-V3PWR` / Nordic `PPK2` の MCP 直結） | SWD＋UART＋給電スイッチ＋電流計測を統合し、**「AI が消費電流プロファイルを見ながら省電力コード（Sleep/DeepSleep）を自動最適化する」** ワークフロー。 | 既存プロ向けデバッグ資産・精密な μA〜mA 計測・`probe-rs` 等の強固なエコシステム。 | 主眼が「自社 MCU の省電力最適化」であり、5V 2A クラスのモータ・ファン・アクチュエータを安全に駆動評価する HIL ベンチとはターゲットがズレる。 |
| **③ Arduino 系**<br>（Arduino Cloud / 次世代 UNO・Pro） | 公式 `Arduino Cloud MCP` の次の一手として、ローカル IDE と連動する AI 実験向けボード／電流監視＋リレー保護シールドの展開。 | 圧倒的なブランド力・教育現場への浸透度。 | クラウド課金モデルや、従来の単一 UART 互換性などのレガシー制約を引きずりやすい。 |
| **④ OSS ハード / Crowd Supply 勢**<br>（Bus Pirate 5/6・Glasgow 次世代、または新規スタートアップ） | **最も近い直接競合になり得るゾーン。** 最初から MCP 前提で設計された USB ハードウェア実験インターフェース（電源制御＋電流監視＋I²C/SPI/PWM）。 | エンジニア好みの硬派な設計・オープン仕様・MCP との高い親和性。 | 単体の計測プローブ／ツールで完結しがちで、標準化されたモジュール／カード拡張バス（物理規格＋20 ピンバス）までは持たないケースが多い。 |

---

### 5-3. 競合出現を見据えた ADX の先行優位（Moat）

他社が追随してくる前提でも、ADX CORE-U v3 には以下の 3 つの「真似されにくい堀」を構築する好機がある。

1. **一次実測データと「物理の泥臭い罠」を踏んだ先行実績**
   - 後発の初期デモが「LED 点滅・温度取得」止まりになりがちな中、ADX は 2026 年 12 月時点で既に **自律ノイズ切り分け・電源インピーダンス `4.22 Ω` 回帰推定・過渡電圧ドロップ捕捉・4 線 PWM ファン Hi-Z フェイルセーフ仕様バグ発見** まで実機一次データで実証している。
2. **「単発ボード」ではなく「安全・計測・バス規格（ADX 20 ピン + 8858）」というシステム性**
   - 単体ボード同士では中華クローンや大手メイカー勢と価格競争になるが、「eFuse＋計測内蔵 CORE」＋「同一 20 ピンバスで差し替えられるカード群」＋「統一 MCP 安全仕様（Safe State / Soft-eFuse）」のプラットフォーム化により、単発ガジェットでは代替できない再現性ある実験基盤となる。
3. **「AI × 物理ハードウェア安全仕様」の先行標準化**
   - 負荷種別ごとの安全停止状態（サーボ＝Hi-Z、4 線ファン＝Active-Low 等）や Soft-eFuse・事前インピーダンス自己診断を ADX 発のオープン仕様として先行定義することで、後発が出てきてもカテゴリのリファレンス（基準点）としての立場を確保できる。

---

## 6. ADX プロジェクトへの提言・ロードマップ

今回の市場調査・ベンチマーク比較・市場構造分析を踏まえ、ADX CORE-U v3 が取るべき勝ち筋は **「ESP32 のような IoT 端末」でも「Arduino のような単なる入門機」でもなく、**

> **「AI エージェントのための、安全保護・電力計測内蔵 `$27` ハードウェア実験ベンチ（AI-Native HIL Bench）」**

という独自ポジションの確立にある。他社（特に ② デバッガ勢・④ OSS ハード勢）が本格参入する前に先行優位を固めるため、具体的な開発ステップを以下に示す。

### Phase 1（短期：`v0.2`）— `CH0` UPDI 統合による「無停止 Edit-Build-Flash-Sense」完成
- `core_u_mcp_server.py` に `pymcuprog` ラップツール（`core_u_flash_hex`, `core_u_ping_updi`）および `avr-gcc` ビルド連携を追加する。
- **差別化ポイント**: `CH0`（UPDI）で書き込みつつ `CH1`（UART）を閉じずに待機できるため、既存 Arduino / ESP32 系 MCP が抱える「ポート再接続待ち・取りこぼし」がない最速の自律ファームウェア検証ループが完成する。

### Phase 2（中期：`v0.3〜v0.5`）— AI Safety Guardrail ＆ 汎用 ADX バスツール化
- **Soft-eFuse / Safety Profile の実装**: `core_u_set_safety(max_ibus_ma, min_vbus_mv, idle_policy)` のように、電流上限超過や電圧急落を検知したら MCU 側が自律的に指定の安全状態（Hi-Z / Active-Low / Active-High）へ落とすハードウェア協調ガードレールを導入する。
- **汎用バス計測ツール拡充**: ADX 20 ピンバス上の `DAC0 (PA6)`、`I²C` スキャン／読み書き、`GPIO` 状態取得、簡易ロジック／パルス幅計測を追加し、接続モジュール情報を構造化宣言するマニフェスト（`board_profile.json` / `HARDWARE.md` 互換）を用意する。
- **推奨テスト条件の標準化**: 評価時に `VBUS` 経路抵抗 `R_eff` を最初に自動診断し、一定値（例：`> 1.5 Ω`）を超える場合は AI が「給電ケーブルの抵抗が高い」とユーザーに警告する自己診断ステップを標準化する。

### Phase 3（長期：`v1.0` / エコシステム）— ADX ファミリー連携 ＆ 公開ベンチマーク発信
- **上位ボードとの役割分担**: ネットワーク常時接続が必要な Type D（オンデバイス MCP / Wi-Fi・Ethernet ゲートウェイ）は将来の上位 CORE（ESP32 / Linux / PoE 系）に任せ、CORE-U 系は「PC 直結の決定論的 HIL インターフェース ＆ 安全計測フロントエンド」として明確に棲み分ける。
- **差別化デモの展開**: 今回取得した実測ベンチマーク（`3.77 KB Flash`, `19 B RAM`, `2〜4 ms` 遅延、`4.22 Ω` 自動推定、YouTube 実機デモ動画）は、既存のマイコン MCP 事例にはない圧倒的な工学的説得力を持つ。Crowd Supply や技術記事（Zenn / Hackaday 等）向けに **「Why AI Agents Need Current Sensing & eFuses — Benchmarking an 8-bit MCU MCP Server」** として発信することで、メイカー層だけでなく組み込みエンジニア・教育・評価現場からの強い共感を獲得できる。

---

## 7. 参考資料・出典一覧

### ADX プロジェクト内 一次資料
1. [windows_mcp_report.md](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/windows_mcp_report.md) — ADX CORE-U v3 × Windows Antigravity MCP 実機実験レポート（2026-12-15）
2. [fan_sweep_mcp.json](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/fan_sweep_mcp.json) — 実機 6 点 PWM スイープ計測データ（`2026-12-15T13:04:10Z`）
3. [core_u_mcp_server.py](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/core_u_mcp_server.py) — STDIO JSON-RPC 2.0 MCP サーバー実装（v0.1.0）
4. [core_u_mcp_fw.c](../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/fw/core_u_mcp_fw.c) — ATtiny1616 統合 MCP エージェント FW（v0.1.0, `avr-size`: `text=3770, data=4, bss=15`）
5. [experiment_log.md](../../hardware/CORE-U/v3/hands_on_review/experiment_log.md) — Exp 01〜05 実機検証記録（デモ動画: https://www.youtube.com/watch?v=Kft6qNpibCk ）
6. [bringup_checklist.md](../../hardware/CORE-U/v3/hands_on_review/bringup_checklist.md) / [price.md](../../hardware/CORE-U/v3/price.md) — ハードウェア構成・価格諸元

### 外部エコシステム調査ソース（2025〜2026）
1. **Espressif Systems**: `espressif/esp-iot-solution` (`mcp-c-sdk`), `mcp.espressif.com`（ESP32 公式 MCP C SDK ＆ ドキュメント MCP サーバー）
2. **Xiaozhi ESP32**: `78/xiaozhi-esp32`（ESP32-S3/C3/P4 向け MCP ベース AI 音声・デバイス制御 OSS）
3. **Arduino**: Arduino Cloud MCP Public Preview 公式発表（2026 年 12 月）、`hardware-mcp/arduino-mcp-server`、`amahpour/arduino-mcp-server-simple`
4. **MicroPython / スイッチサイエンス**: `SWITCHSCIENCE/mcp-micropython-bridge`（USB シリアル / WebREPL 経由の MicroPython MCP ブリッジ ＆ `/HARDWARE.md` 運用）
5. **Embedded Debugger / HIL / AVR**: `Adancurusul/embedded-debugger-mcp`（`probe-rs` / OpenOCD 対応）、`okhsunrog/flashprobe-mcp`、`lucasgerads/pymcuprog-mcp`（AVR/ATtiny UPDI 書き込み MCP）、`agentic-hil/agentic-hil`、`cmd0s/esp32-ai-loop-mcp-server`
6. **半導体ベンダー公式 MCP**: Microchip MCP Server / MPLAB-DOCS MCP Server、Nordic MCP（nRF Connect SDK / nRF Cloud）、NXP Agentic AI（Docs MCP / MCUXpresso / FreeMASTER / Zephyr MCP）、STMicroelectronics STM32CubeProgrammer Context
7. **スマートホーム・卓上計測器 MCP**: Home Assistant 公式 Model Context Protocol Server 統合、ESPHome MCP、M5Stack `stackchan-mcp`、`colingimenez/SCPI_MCP`、`armchairdeity/mcp-server-scpi`
