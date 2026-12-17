<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: MIT
-->

# ADX Firmware & Open Control

This directory contains firmware, host-side control servers, and field bridges implementing ADX's **Open Control** layer—direct, vendor-IDE-free flashing, telemetry, and hardware control via bare-metal C, plain CLI tools, and Model Context Protocol (MCP).

---

## 1. Active Directory Structure

```text
firmware/
├── README.md                  # Overview & navigation (this file)
├── sandbox/
│   └── CORE-U_MCP/            # [Active] CORE-U v3 bare-metal C FW, MCP server & Field Bridge
├── VERSO-2/                   # [Separate Line] RP2354A / Pico SDK multimeter firmware
└── archive/                   # [Legacy] Retired bootloaders, Core-D tests, MR32/WU experiments
```

---

## 2. Active Projects

### 2.1 `CORE-U × MCP` & Field Bridge (`sandbox/CORE-U_MCP/`)
The flagship demonstration of **Open Control** on [`ADX CORE-U v3`](../hardware/CORE-U/v3/README.md) (`ATtiny1616`, `16 KB` Flash / `2 KB` SRAM):

- **Overview & Architecture**: [sandbox/CORE-U_MCP/README.md](sandbox/CORE-U_MCP/README.md) | [CONCEPT.md](sandbox/CORE-U_MCP/CONCEPT.md)
- **`v1` — 600-Byte Mini Power Oscilloscope**: High-speed transient `VBUS`/`IBUS` capture in leftover SRAM (`500 Hz × 150 pts`), used in Gate 1 to pinpoint a `4.22 Ω` external USB isolator bottleneck and verify `0.070 Ω` direct-power performance ([v1/README.md](sandbox/CORE-U_MCP/v1/README.md) / [REVIEW_REPORT.md](sandbox/CORE-U_MCP/v1/REVIEW_REPORT.md)).
- **`v2` — Zero-Touch Self-Recovery (14 MCP Tools)**: Unified `CH0 (UPDI)` + `CH1 (UART)` control enabling `Pattern B ⇄ Pattern A` firmware round-trips and automatic recovery from an intentional `cli(); while(1);` hang in **`7.47 s`** without touching the board ([v2/README.md](sandbox/CORE-U_MCP/v2/README.md) / [Verification Report](sandbox/CORE-U_MCP/v2/results/windows_v2_self_recovery_report.md)).
- **Field Bridge (`v0.1`)**: Thin stateless HTTP-to-Serial/UPDI relay separating the AI host (Tier 1) from field edge terminals (Tier 2) and physical safety on the MCU (Tier 3) ([FIELD_BRIDGE.md](sandbox/CORE-U_MCP/FIELD_BRIDGE.md)).

Quick self-test (no hardware required):
```bash
make -C firmware/sandbox/CORE-U_MCP/v2 test
```

### 2.2 `VERSO-2` Firmware (`VERSO-2/`)
- Separate product line: Pico SDK C11 firmware for the `RP2354A` Android OTG smart multimeter ([VERSO-2/README.md](VERSO-2/README.md)). Currently awaiting hardware arrival.

---

## 3. Legacy Archive (`archive/`)

Retired firmware lines from earlier ADX iterations (preserved for historical reference):
- `archive/bootloader/`: Legacy `optiboot` / RS-485 bootloader studies
- `archive/sample/`: Legacy `optiboot_x` samples
- `archive/tests/`: Legacy `ADX Core-D` bring-up & verification suite
- `archive/sandbox_mr32_legacy/`: Legacy `MR32` / `WU` field-network prototypes

---

## 4. License

All firmware and software in this directory are released under the **MIT License**.  
See [../LICENSE.md](../LICENSE.md) and [../LICENSES/MIT.txt](../LICENSES/MIT.txt) for full license details.
