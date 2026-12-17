<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# VERSO-2 Firmware (Pico SDK 2.x / RP2354A)

`VERSO-2 Rev1.0`（`RP2354A` + `ADS131M04` 24-bit ADC + `ADUM3160` 2.5 kV USB 絶縁）用の C/C++ ファームウェア（公式 Pico SDK ベース）。
USB CDC-ACM 通信プロトコル（[spec.md](../../hardware/VERSO-2/spec.md) §7）に加え、Bring-Up 診断コマンド（`DIAG` / `RAW` / `LED` / `BEEP` / `OHM_CTRL` / `CAL_DCV`）および WDT 自動 BOOTSEL 復帰＋1200 bps タッチを備える。

## 1. 実機（`VERSO-2 Rev1.0` / `RP2354A`）向けビルド

```bash
cd firmware/VERSO-2
cmake -B build_rev1 -DPICO_SDK_PATH=/home/ubuntu/pico-sdk-2 -DVERSO2_SIM=0 -DPICO_BOARD=verso2_rev1
cmake --build build_rev1 -j$(nproc)
```

生成物：`build_rev1/verso2_fw.uf2`

## 2. リモート書込 ＆ 操作（`verso2_bridge`）

現場 Windows PC 側で [bridge/start_verso2_bridge.bat](bridge/start_verso2_bridge.bat)（[bridge/verso2_bridge.py](bridge/verso2_bridge.py) と同フォルダ）を起動しておくと、Ubuntu 側から 1 コマンドでゼロタッチ書込・診断ができる：

```bash
# 状態確認（CDC / BOOTSEL）
python3 firmware/VERSO-2/bridge/verso2_remote.py --url http://192.168.68.32:8766 status

# ゼロタッチ UF2 書込（自動で BOOTSEL 遷移 → 書込 → 再起動 → ID? 確認）
python3 firmware/VERSO-2/bridge/verso2_remote.py --url http://192.168.68.32:8766 flash firmware/VERSO-2/build_rev1/verso2_fw.uf2

# 診断・生データ確認
python3 firmware/VERSO-2/bridge/verso2_remote.py --url http://192.168.68.32:8766 cmd "DIAG"
python3 firmware/VERSO-2/bridge/verso2_remote.py --url http://192.168.68.32:8766 cmd "RAW"
```

## 3. シミュレータ版（Raspberry Pi Pico / `RP2040`）ビルド

```bash
cd firmware/VERSO-2
cmake -B build -DPICO_SDK_PATH=/home/ubuntu/pico-sdk -DVERSO2_SIM=1 -DPICO_BOARD=pico
cmake --build build -j$(nproc)
```
