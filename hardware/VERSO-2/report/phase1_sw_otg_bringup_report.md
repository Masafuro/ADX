<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Phase 1 ソフトウェア・Android OTG 疎通確認レポート

- **作成日**: 2026-12-05 (JST) / 2026-12-04 (UTC)
- **対象フェーズ**: Phase 1（Android OTG ⇔ USB CDC 最小縦貫通検証）
- **総合判定**: **PASS（GREEN）** — ビルド・実機接続・リアルタイム波形描画・CSV ログ保存まで一発疎通完了
- **関連文書・成果物**:
  - コンセプト構想書: [concept.md](../concept.md)
  - 技術仕様書 (G0 Baseline): [spec.md](../spec.md)
  - Pico SDK ファームウェア: [firmware/VERSO-2/src/main.c](../../../firmware/VERSO-2/src/main.c)（ビルド成果物: `verso2_fw.uf2`, 109 KB）
  - Android ネイティブアプリ: [software/VERSO-2-android/](../../../software/VERSO-2-android/README.md)（ビルド成果物: `app-debug.apk`, 5.4 MB）
  - 取得ログデータ: [VERSO-2 Log 20261205_080855.txt](../data/VERSO-2%20Log%2020261205_080855.txt)

---

## 1. 検証目的

ハードウェア詳細設計（G1）および基板試作に入る前に、`VERSO-2` の生命線である **「RP2040/RP2354（Pico SDK / USB CDC-ACM） ⇔ OTG ケーブル ⇔ Android ネイティブアプリ」** の物理層・プロトコル層・UI 描画・データロギングを一気通貫で実機確認し、後工程でのソフト起因ブロッカーを早期に解消する。

---

## 2. 検証環境・開発フロー

サーバー室 Ubuntu 環境でクロスビルドを行い、現場 Windows ノート PC 経由で実機へ転送・書き込みする開発ワークフローもあわせて確立した。

| 役割 | 環境・機材 | 備考 |
| :--- | :--- | :--- |
| **ビルド環境** | Ubuntu Linux サーバー | Pico SDK `1.5.1` (`arm-none-eabi-gcc` / `cmake`)、Android SDK 34 (`Gradle 8.5` / `AGP 8.2.2` / `Kotlin 1.9.22` / `OpenJDK 17`) |
| **現場書込・転送 PC** | Windows ノート PC | `.uf2`（RPI-RP2 ドラッグ＆ドロップ書込）および `.apk` 転送 |
| **計測器エミュレータ** | Raspberry Pi Pico（`RP2040`） | `VERSO2_SIM=1`（`RP2354A` 本番基板と同一の USB CDC スタック・`GPIO0〜17` 互換構成） |
| **ホスト端末・接続** | 開発用 Android 端末 ＋ USB OTG ケーブル | USB CDC-ACM（115200 bps 設定、`DTR=true / RTS=true` 制御） |

---

## 3. 実装済みソフトウェア現況

### 3.1 ファームウェア（`firmware/VERSO-2` — `FW0.1`, `VERSO2_SIM=1`）
* **基盤**：公式 Pico SDK（C11、`pico_enable_stdio_usb` による USB CDC-ACM）。
* **実装済コマンド**（[spec.md](../spec.md) §7 準拠）：
  * `ID?`（`OK,ID,VERSO-2,HW0,FW0.1,SIM` 応答）
  * `MODE <DCV|ACV|OHM|CONT|DIODE>`
  * `RATE <1..200>`（デフォルト `20 Hz`）
  * `STREAM <0|1>`
  * `BUZZ <AUTO|ON|OFF>` / `CONT_TH <ohm>`
  * `BOOTSEL`（USB コマンドからの UF2 ブートローダー遷移）
* **模擬計測ソース**：全 5 モード（`DCV` リップル付 3.3V、`ACV` 60Hz 1.2Vrms、`OHM` 1kΩ、`CONT` 開放/導通周期切替、`DIODE` 0.618V）＋オンボード LED 状態表示。

### 3.2 Android ネイティブアプリ（`software/VERSO-2-android` — `v0.1.0`）
* **通信層**：`com.github.mik3y:usb-serial-for-android:3.8.0` ベース。Raspberry Pi VID (`0x2E8A`) 専用プローバ ＋ 汎用 USB CDC-ACM フォールバック、`DTR=true` 明示設定（Pico SDK `stdio_usb_connected()` 要件対応）、Android 13/14 準拠の USB 権限ブロードキャストレシーバ。
* **UI・計測機能**：
  * 大型デジタル数値表示（オート単位変換 `Ω / kΩ / MΩ`・`V / Vrms`・`OL`）
  * リアルタイム折れ線トレンドグラフ（`TrendGraphView`、直近 300 点、Y 軸オートスケール）
  * 統計表示（`MIN` / `MAX` / `AVG` / サンプル数）
  * 操作系：`CONNECT`、`RATE` 切替（`5/10/20/50/100 Hz`）、`HOLD`、`REL Δ`、`CLEAR`、`REC CSV`、5 モード切替（`DCV` / `ACV` / `OHM` / `CONT` / `DIODE`）、導通ビープ音（`ToneGenerator`）。

---

## 4. 実機動作確認結果 ＆ ログ定量解析

Android 端末と Raspberry Pi Pico を OTG ケーブルで接続し、`CONNECT` 後に模擬波形のリアルタイム表示および CSV ログ保存を実施した。

### 4.1 取得ログ定量検証（`VERSO-2 Log 20261205_080855.txt`）

| 検証項目 | 実測結果 | 評価 |
| :--- | :--- | :---: |
| **記録モード / フラグ** | `DCV` / `flags = 8`（`bit3: FLAG_SIM`） | ✅ 仕様通り |
| **記録時間** | `43,523 ms` 〜 `57,173 ms`（**`13.650 秒`**） | ✅ 正常 |
| **総サンプル数** | **`274` サンプル** | ✅ 正常 |
| **サンプリング間隔 $\Delta t$** | 最小 **`50 ms`** / 最大 **`50 ms`**（全 273 区間すべて `50 ms` 固定 ＝ **`20.00 Hz`**） | ✅ **欠損・ジッタ 0** |
| **通信エラー・パース異常** | **0 件**（全行正常 CSV 形式） | ✅ 完全安定 |
| **計測値レンジ（模擬 3.3V 波形）** | 最小 **`3.1050 V`** / 最大 **`3.4945 V`** / 平均 **`3.3083 V`** | ✅ 模擬式と一致 |

### 4.2 確認できた事項
1. **OTG 給電・USB 列挙・権限取得**：開発用 Android 端末 ＋ OTG ケーブル ＋ Pico の組み合わせで問題なく認識・接続完了。
2. **DTR ハンドシェイクと連続ストリーミング**：`CONNECT` 操作後に遅延なく `20 Hz` 連続フレーム受信およびグラフ描画が開始。
3. **ロギング・エクスポート**：`REC CSV` → `STOP` により全サンプル欠損ゼロでデータ出力に成功。

---

## 5. 現況マトリクス（完了 / 未確認・改善余地）

| 項目 | 状況 | メモ |
| :--- | :---: | :--- |
| USB OTG 接続 ＆ `DCV` 20Hz ストリーミング | ✅ 確認済 | パケット欠損ゼロ・波形描画良好 |
| CSV ログ記録・書き出し | ✅ 確認済 | 274 サンプル完全保存 |
| 他 4 モード（`ACV`/`OHM`/`CONT`/`DIODE`）実機確認 | ⬜ 未実施 | 実装済、任意タイミングで実機タップ確認可 |
| 高レート（`50 Hz` / `100 Hz`）動作ストレス確認 | ⬜ 未実施 | 実装済 |
| 長時間 CSV の `.csv` ファイル本体共有 | 🔧 改善予定 | 現状の Share テキスト出力は先頭 500 行上限（本体ファイルは内部ストレージへ全行保存済）。`FileProvider` 導入で全行 `.csv` 共有へ拡張予定 |
| グラフ表示の拡張（時間軸・ピンチズーム等） | 🔧 将来拡張 | 実機ハード到着前後で段階的に強化 |
| ビルド時の軽微な Kotlin 警告解消 | 🔧 軽微 | `TrendGraphView.kt` 未使用変数 `firstX`（動作影響なし） |

---

## 6. 次のアクション

Phase 1 のソフトウェア縦貫通は完了したため、次は **ハードウェア設計（G1）** へ進む準備が整っている。

1. **G1 部品選定（`parts_selection.md`）**：[spec.md](../spec.md) セクション 8 の新規部品（`RP2354A`、`350V` PhotoMOS、`100V+` セラミック PTC、単電源 CMOS デュアルオペアンプ、`BAV199`、`SMBJ70CA`、`1W` 絶縁 DC-DC、0.1% 薄膜抵抗）を JLCPCB 実在庫・データシートと照合して確定する。
2. **G1 回路図設計 ＆ 定数検証**：負電源レス・リレーレス 2 端子 AFE の最終定数検算と EasyEDA Pro 回路図作成。
3. **並行ソフト磨き込み（随時）**：`FileProvider` による全行 `.csv` 共有対応、実機 `ADS131M04` ドライバ実装準備。
