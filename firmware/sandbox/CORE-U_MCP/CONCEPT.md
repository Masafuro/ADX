<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX CORE-U × MCP 構想メモ（CONCEPT）

- **作成日**: 2026-12-15
- **ステータス**: 構想・アイデア整理メモ（1 個ずつ検証して育てる前提）
- **現行開発版（`v2` 実機 PASS 済）**: [v2/README.md](v2/README.md) / [実機レポート](v2/results/windows_v2_self_recovery_report.md)（`CH0` UPDI 統合・Pattern B⇄A 往復・ゼロタッチ自己修復・全 14 ツール — **11/11 ALL PASS 済**）
- **前版（`v1` 実機 PASS 済）**: [v1/README.md](v1/README.md) / [v1/REVIEW_REPORT.md](v1/REVIEW_REPORT.md)（ミニパワーオシロ＋M5 Button・Gate 1 PASS 済）
- **出発点（`v0.1.0` 初回ハンズオン記録）**: [hardware/CORE-U/v3/hands_on_review/mcp_experiment](../../../hardware/CORE-U/v3/hands_on_review/mcp_experiment)
- **背景レポート**:
  - [MCU_MCP_ECOSYSTEM_AND_CORE_U_BENCHMARK_REPORT.md](../../../memo/REPORT/MCU_MCP_ECOSYSTEM_AND_CORE_U_BENCHMARK_REPORT.md)（既存マイコン × MCP 比較＆市場分析）
  - [CORE-U_AI_friendly_microcontroller_board.md](../../../hardware/CORE-U/CORE-U_AI_friendly_microcontroller_board.md)（大脳と脊髄・Pattern A / B 構想）
  - [DEVELOPER_REFERENCE.md](../../../hardware/SANDBOX/ADX/CORE-U_v3/8_UX/DEVELOPER_REFERENCE.md)（ATtiny1616 全ピン・ADX-BUS v5.0 仕様）

---

## 1. ひとことで言うと何を目指すか

> **「`$27` の 8-bit マイコン 1 枚で、AI が安全に実機を動かし・電力波形を測り・必要なら FW まで書き直して自己修復できる『AI-Native HIL ベンチ』」**

`v0.1.0` の実機実験（[windows_mcp_report.md](../../../hardware/CORE-U/v3/hands_on_review/mcp_experiment/results/windows_mcp_report.md)）で、以下はすでに動いて証明できている。

- `ATtiny1616`（16 KB Flash / 2 KB SRAM）上で **Flash `3.77 KB`（23%） / 静的 RAM `19 B`（0.9%）** という超軽量実装
- ホスト側も **Python 標準＋`pyserial` のみ**（MCP SDK 不要）で、`--port auto` 一発認識
- 実測オーバーヘッド **`2〜4 ms/step`** の決定論的応答
- 外部計測器ゼロで、AI が自律的に **ノイズ切り分け（LED `+4 mA` 分離）・電源インピーダンス推定（`4.22 Ω`）・過渡ドロップ捕捉（`3069 mV`）** まで完走

ここから先、**Flash 約 `12.6 KB`・SRAM 約 `1.9 KB`・`CH0 (UPDI)`・ADX-BUS の残り 9 本の信号線** がまだ丸ごと空いている。この余力を使って「何が作れそうか」を 4 本柱で整理する。

---

## 2. できそうな 4 つの柱（アイデア棚卸し）

### 柱 1：`CH0 (UPDI)` ＋ `CH1 (UART)` 統合（Pattern B ⇄ Pattern A の 2 秒往復）
- **何ができるか**:
  - MCP から `CH0`（SerialUPDI）を叩いて、任意の `.hex` を書き込み・デバイス ID 確認・**工場出荷 MCP FW への 2 秒強制復元** を実行する。
  - Pattern A の独自 FW を焼いた後は、`CH1`（UART）から生ログをそのまま観測する。
- **なぜ強いか**:
  - `CH342K` で書き込み線と通信線が物理分離されているため、既存 Arduino / ESP32 のようなポート競合が起きない。
  - AI がバグのある FW を書いて MCU が暴走・フリーズしても、**人間がリセットボタンを押さずに AI 自身が 2 秒で復旧できる**。
- **ハード根拠**: `CH0` = `PA0 (UPDI)` / `CH1` = `PB2/PB3 (UART)` 独立配線済、`pymcuprog` 導入済。

### 柱 2：ADX-BUS v5.0 汎用解放（＝ AI-Firmata v2）
- **何ができるか**:
  - 今の LED / サーボ / ファン専用に加えて、**I²C（`PB0/PB1`：スキャン・読み書き）**、**AIN / 8-bit DAC0（`PA6`）**、**汎用 GPIO / SPI（`PC0–PC3`, `PA1–PA2`）** をコンパイル待ち 0 秒で操作できるようにする。
- **なぜ強いか**:
  - `ADX-BUS v5.0`（電源 `5V` / 信号 `3.3V`）は **Grove / M5Stack Unit（Port A/B/C）と電気仕様が一致** しているため、市販センサやモジュールを繋いで AI が即座に自動認識・実験できるようになる。
- **注意点**: `USART0` は PC (`PB2/PB3`) と BUS (`PA1/PA2`) で `PORTMUX` 共用のため、Pattern B 稼働中の `PA1/PA2` はまず汎用 GPIO として扱うのが安全。

### 柱 3：ミニパワーオシロ（過渡 `VBUS` / `IBUS` 波形キャプチャ）
- **何ができるか**:
  - アクチュエータ起動などのトリガ動作と同時に、**1〜2 ms 間隔 × 最大 150 点程度** で `VBUS` と `IBUS` を SRAM に高速記録し、要約統計（最小電圧・ピーク電流・サグ継続時間）＋波形配列を JSON で返す。
  - あわせて、電源経路インピーダンス `R_eff` の事前チェックや、無負荷ゼロ点オフセット校正も自動化する。
- **なぜ強いか**:
  - 普通のマイコンボードではオシロスコープがないと見えない **突入電流・電圧サグ・UVLO 発振** を、`$27` のボード単体で AI が直接「見て」診断できる。
- **ハード根拠**:
  - 余り SRAM 約 `1.9 KB` のうち `~600 B`（150 点 × 4 B）で収まる。
  - `PA5 (VBUS)` の RC フィルタ帯域が $f_c \approx 318\text{ Hz}$（時定数 `0.5 ms`）のため、`1〜2 ms`（`500 Hz〜1 kHz`）サンプリングが物理帯域と綺麗に一致する。`TCB1` の `1.000 ms` ティックも実装済。

### 柱 4：物理安全ガードレール（AI-Safe Hardware Spec）
- **何ができるか**:
  - **負荷別 Safe State（安全停止状態）の宣言**: サーボは `hi_z`、4 線 PWM ファンは `drive_low`（`0%` 保持）のように、安全停止の電気的定義を明示管理する。
  - **MCU 自律 Soft-eFuse / Watchdog**: 上限電流（`max_ibus_ma`）・下限電圧（`min_vbus_mv`）超過、あるいは `PB5`（USB-COM 抜去）・通信途絶時に、**ホスト AI の返事を待たず MCU 側がミリ秒単位で安全状態へ落とす**。
- **なぜ強いか**:
  - Exp 05 で踏んだ「4 線 PWM ファンは Hi-Z だとフェイルセーフ全速回転（6990 RPM）になる」実戦知見を、そのまま「AI が物理世界を安全に触るための標準仕様」に昇華できる。

### 横断アーキテクチャ：Field Bridge（3 層構成：大脳 — 脳幹 — 脊髄）
- **詳細ガイド**: [FIELD_BRIDGE.md](FIELD_BRIDGE.md)（`v0.1`: LAN HTTP 方式、Ubuntu ⇄ Windows 11 実機疎通 PASS 済）
- **狙い**:
  - 工場等の現場では、CORE-U に USB 直結する安価な現場端末（盤内 N100 / Raspberry Pi / 現場 Windows PC）を **薄いステートレスな Field Bridge（脳幹：`v2/server/core_u_bridge.py`）** に徹させ、高価な AI 計算機・LLM・ビルド環境・ソースコード（大脳）は安全な隔離エリアへ分離する。
  - UPDI 書込（`pymcuprog`）は現場端末側でローカル実行するため通信遅延や BREAK 信号の劣化がなく、万一の LAN 断や現場端末ハング時も **脊髄（CORE-U 本体の柱 4 Watchdog / eFuse）** が安全停止を担う。
- **将来の拡張余地（最小設計のまま確保）**:
  - API パスは `/v1/devices/{device_id}/...` として最初から 1 台の現場端末への複数 CORE-U 接続を想定（単体時は `default`）。
  - 開発期は LAN 内 HTTP＋Bearer Token でシンプルに運用し、工場本番の OT/IT 境界ではプロトコル契約を保ったまま VPN（WireGuard/Tailscale）やアウトバウンド WebSocket/mTLS へ載せ替え可能。

---

## 3. 特に強い掛け算：「柱 1 × 柱 3」の将来イメージ

柱 1（UPDI 自動書込＆自己修復）と柱 3（ミニパワーオシロ）を組み合わせると、既存のマイコン × MCP にはまだない **「AI による物理・電気特性の自律チューニングループ」** が 1 枚で成立する。

```mermaid
flowchart LR
    S1["1. 過渡波形を撮影 (柱3)\n例: ファン起動で VBUS 3.07V サグ検知"]
    S2["2. AI が対策 FW を生成 (柱1)\n例: ソフトスタート PWM 制御 C コード"]
    S3["3. 1秒ビルド → CH0 UPDI 焼込 (柱1)\n※暴走しても2秒で強制復旧"]
    S4["4. CH1 で改善後波形を再計測 (柱3)\nBefore/After 比較レポート自動生成"]

    S1 --> S2 --> S3 --> S4
    S4 -->|まだ改善余地あり| S2
```

- `v1` の Gate 1 検証では、ミニパワーオシロが **`USB-POW` 側のアイソレーター誤配置（`4.22 Ω` / UVLO ヒカップ）を特定し、直結化で `0.070 Ω`・`VDD` 変動 `≤ 4 mV`・`20 ms` 起動へ改善する** 実証に成功した。今後は柱 1（UPDI 自動書込）を組み合わせ、「突入ピーク抑制ソフトスタート FW の自律チューニング」等へ発展させる。

---

## 4. 焦らず 1 個ずつ進めるステップ計画

全部を一度に作ろうとすると複雑になるため、**「1 ステップ＝1 つの小さな体験を実機で確認する」** ペースで刻む。

| Step | テーマ | やること（最小スコープ） | 完了の目安（実機で確認したいこと） |
| :---: | :--- | :--- | :--- |
| **Step 0** | 基礎プロトタイプ *(済)* | `v0.1.0`（`CH1` UART・7 ツール・スイープ） | Windows Antigravity からファン 6 点スイープ＆レポート自動生成（**PASS 済**） |
| **Step 1-A** | **柱 3 単体：ミニパワーオシロ（`v1` 実機 PASS 済）** | [v1/](v1/README.md) に `CAP` コマンド・M5 Button (`PC3`)・`core_u_capture_transient`（JSON＋SVG 自動保存）を実装 | 実機 6 波形すべてドリフト `0 ms`・M5 Button 物理トリガ同期・Gate 1 原因特定まで完遂（**PASS 済**） |
| **Step 1-B** | **柱 1 単体：`CH0` UPDI 連携（`v2` 実機 PASS 済）** | [v2/](v2/README.md) に `core_u_detect_ports` / `core_u_updi_info` / `core_u_flash_hex` / `core_u_restore_agent_fw` / `core_u_serial_read` と Pattern A デモ 2 本を追加 | 物理操作ゼロで `demo_beacon` 生ログ欠損ゼロ受信、`demo_hang_test` 完全フリーズから **`7.47 s` で自律復旧** → オシロ即時復帰（`VDD Δ0 mV`）まで **11/11 ALL PASS 済** |
| **Step 2** | **柱 1 × 柱 3 合体デモ** | 必要に応じて `avr-gcc` ビルド連携を追加 | 「過渡サグ観測 → ソフトスタート FW 生成・焼込 → 改善波形比較」を自律完走 |
| **Step 3** | **柱 4：安全ガードレール** | `idle_policy`（`hi_z` / `low` / `high`）と MCU 自律 Soft-eFuse / 通信断 Watchdog | 異常電流・PC 切断時に MCU が自律停止することを確認 |
| **Step 4** | **柱 2：ADX-BUS 汎用解放** | `I2C`（スキャン・送受信）・`PA6 (ADC/DAC)`・汎用 `GPIO` を追加 | M5Unit / Grove 等の I²C センサを繋いで、FW 書換ゼロで AI が値を取得できる |

> ※ **Step 1-A（ミニパワーオシロ）と Step 1-B（`CH0` UPDI 連携）は完全に独立しているため、どちらから先に着手しても OK。**

---

## 5. 追々決めること（急がなくてよい論点メモ）

- **ビルド環境の配置**: Windows 側に `avr-gcc` を入れてローカル完結にするか、当面は `.hex` 書き込み（`core_u_flash_hex`）から始めるか。
- **ポートペア自動検出のやり方**: Windows の `CH342K` は `CH0`（若い番号）と `CH1`（大きい番号）で列挙されるが、複数台接続時や Linux（`/dev/ttyACM0`, `/dev/ttyACM1`）でも確実にペア同定するルール（USB シリアル番号／ロケーション ID ベース）。
- **波形出力フォーマット**: `CAP` の生データ転送量を抑える形式（例：CSV 的なコンパクト配列 `{"dt_ms":2,"vbus":[...],"ibus":[...]}` にして 115200 bps でも 150 ms 以内で返し切る）。
- **コードの配置**: `hardware/CORE-U/v3/hands_on_review/mcp_experiment/` の実験版でどこまで検証し、どのタイミングで `firmware/sandbox/CORE-U_MCP/`（あるいは正式パッケージ）へ本体を移すか。
- **ツール数の上限意識**: 機能が増えても LLM が迷わないよう、MCP 公開ツールは全体で **10〜14 ツール前後** に整理して保つ。
- **`v2.1` 向け現場フィードバック（改修保留・バックログ）**:
  1. 自己修復の高速化（実測 `7.47 s` の内訳：Windows `pymcuprog` サブプロセス起動 `~2.9 s` ＋ 115200 bps 書込 `~4.1 s` ＋ 復帰確認 `0.48 s` → インプロセス `import` 化 ＆ UPDI `230400 bps` オプションで `~2.5〜3 s` 狙い）
  2. `core_u_serial_read` への `flush_before_read: bool` オプション追加
  3. ポート占有（`PermissionError`）時のエラーメッセージ明示化
