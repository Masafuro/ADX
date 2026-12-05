<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Android Companion App (MVP)

`VERSO-2` 用の Android ネイティブ計測アプリ（Kotlin + `usb-serial-for-android`）。
Raspberry Pi Pico（`VERSO2_SIM=1`）および将来の `VERSO-2` 本番基板（`RP2354A`）と USB OTG（CDC-ACM）で接続し、リアルタイム数値表示・トレンドグラフ・統計・CSV ロギングを行う。

## ビルド手順

```bash
cd software/VERSO-2-android
./build_apk.sh
```

生成 APK：`app/build/outputs/apk/debug/app-debug.apk`

## ADB インストール（Android 端末を PC 接続時）

```bash
/home/ubuntu/android-sdk/platform-tools/adb install -r app/build/outputs/apk/debug/app-debug.apk
```
