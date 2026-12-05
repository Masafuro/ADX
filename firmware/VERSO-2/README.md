<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Firmware (Pico SDK)

`VERSO-2` 用の C/C++ ファームウェア（公式 Pico SDK ベース）。
初期フェーズでは Raspberry Pi Pico（`RP2040`）上で模擬計測ソース（`VERSO2_SIM=1`）を動作させ、Android OTG アプリおよび USB CDC-ACM 通信プロトコル（[spec.md](../../hardware/VERSO-2/spec.md) §7）を実機検証する。

## ビルド手順

```bash
cd firmware/VERSO-2
cmake -B build -DPICO_SDK_PATH=/home/ubuntu/pico-sdk -DVERSO2_SIM=1
cmake --build build -j$(nproc)
```

生成物：`build/verso2_fw.uf2`

## Raspberry Pi Pico への書き込み
1. Pico の `BOOTSEL` ボタンを押しながら PC へ USB 接続する（`RPI-RP2` ドライブが表示される）。
2. `build/verso2_fw.uf2` を `RPI-RP2` へコピーする。
3. 書き込み完了後は、USB CDC から `BOOTSEL\n` コマンドを送るだけで再書き込みモードへ入れる。
