<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX (Advanced Devices eXtended)

<p align="center">
  <strong>[ English | <a href="docs/ja/README.md">日本語</a> ]</strong><br>
  <a href="https://arle.cc">🌐 <strong>Official Brand Website (ARLE.cc)</strong></a> &nbsp;|&nbsp;
  <a href="https://hackaday.io/project/205547-adx-enclosure-native-modular-hardware-standard">🛠 <strong>Hackaday.io Project</strong></a>
</p>

<p align="center">
  <img src="docs/images/hero_no_photo.svg" alt="ADX: Build, Mount, and Run Your Board Anywhere." width="100%">
</p>

## Build, Mount, and Run Your Board Anywhere.

> **Open Board. Open Enclosure. Open Control.**  
> An open modular hardware standard (`8858` mechanics + `ADX-BUS v5.0`) designed to move electronics off the breadboard—bolted cleanly into real enclosures, protected and observable, and directly controllable by humans or AI without vendor IDEs.

**ADX** is developed by **[ARLE.cc](https://arle.cc)** (backed by Furukawa Kikaku, Sasebo, Nagasaki, Japan).

---

## Quick Navigation

| What do you want to do? | Key Documentation | Primary Links |
| :--- | :--- | :--- |
| 🚀 **Start with the Flagship Board** | Verified first-silicon Core (`ATtiny1616` + `CH342K` + eFuse + V/I telemetry) | [ADX CORE-U v3 Hub](hardware/CORE-U/v3/README.md) |
| 🤖 **Explore Open Control (CLI / MCP)** | 600-byte power oscilloscope, zero-touch UPDI self-recovery & Field Bridge | [CORE-U × MCP Sandbox](firmware/sandbox/CORE-U_MCP/README.md) |
| 🔌 **Design Expansion CARDs** | Universal 20-pin bus specification (`ADX-BUS-SPEC-v5.0`, English SSOT) | [ADX 20-Pin Bus (SSOT)](docs/spec/ADX_PINOUT.md) |
| 📦 **Design Enclosures & Mounts** | `88.0 × 58.0 mm` dimensions, M3 clearances, card guides & optical markers | [8858 Form Factor Spec](docs/en/8858_formfactor.md) |
| 🗺️ **Understand Hardware Roadmap** | Active lineup, wave strategy & CARD backlog | [Hardware Lineup](hardware/LINEUP.md) |
| 📚 **Check Docs & SSOT Boundaries** | Clear split between `[SSOT]` specs, `[Media]` stories & `[Web/PWA]` tools | [docs/ Boundary Contract](docs/README.md) |

---

## 1. Why ADX: Three Layers, All Open

Conventional development boards open the circuit schematic, then leave mounting, wiring, protection, and field recovery up to you. Industrial PLCs solve mounting and protection, but lock the hardware, enclosure, and control software inside proprietary ecosystems.

**ADX opens all three layers together:**

1. **Open Board (`CERN-OHL-P-v2`)** — Standardized `ADX-BUS v5.0` interconnect with panel-aligned bottom `VBUS` (`5V / 2A–3A`), protective `GND` shielding, dedicated RS-485 direction control (`UART_DE`), and core-side programming isolation.
2. **Open Enclosure (`8858 Form Factor v0.2`)** — `88.0 × 58.0 mm` profile with `R = 4.0 mm` corner fillets, `Φ10.0 mm` M3 washer clearances, `3.0 mm` side card guides, single-edge `66.0 mm` I/O alignment, right-angle latched IDC, and a parametric cable-enclosed slot-in enclosure (`96 × 90 × H24 mm`).
3. **Open Control (`MIT`)** — No mandatory proprietary IDE or ladder lock-in. Boards can be flashed, observed, and controlled directly via bare-metal C, plain CLI tools, or Model Context Protocol (MCP) and HTTP bridges.

> **Important Distinction (Standard vs. Core Implementation):**  
> **ADX** itself is a general-purpose modular hardware standard—not an "MCP-only" specification. Features such as buttonless zero-touch self-recovery and onboard power oscillography are specific hardware properties of **`ADX CORE-U v3`** (achieved via physically separated `CH342K` UPDI/UART channels and `VBUS`/`IBUS` sensing), demonstrating what becomes possible when hardware is engineered to stay reachable without opening the lid.

---

## 2. Core Standards Overview

```text
       ════════════════════════════════════════════════════════════════════
                         【 ADX OPEN HARDWARE STANDARD 】
         ・8858 Form Factor v0.2 (88.0 × 58.0 mm, R=4.0 mm corners, Right-Angle IDC)
         ・Corner M3 Mounting Holes (76.0 × 46.0 mm pitch, Φ10.0 mm clearances)
         ・Unidirectional I/O Edge (66.0 mm) + Standard Slot-In Enclosure (96×90×24 mm)
         ・ADX-BUS-SPEC-v5.0 (P01–P11 3.3V signals, UART_DE, bottom 5V VBUS)
       ════════════════════════════════════════════════════════════════════
                                       │
            ┌──────────────────────────┴──────────────────────────┐
            ▼                                                     ▼
   【 Flagship Core Board 】                             【 Modular CARDs 】
     ・ADX CORE-U v3 (Verified Silicon / ATtiny1616)       ・ADX Prototype CARD (8858 Bare PCB)
       - Dual Type-C: USB-POW (5V/2A) + USB-COM (DATA)     ・ADX 5V Drive I/O CARD (Next Candidate)
       - CH342K separated CH0 (UPDI) + CH1 (UART)          ・ADX Reference CARD & Future Wave 2 CARDs
       - TPS259470 eFuse + PA5/PA7 VBUS/IBUS telemetry
       - Open Control demo: MCP v2 + 600B scope + Field Bridge
```

- **8858 Form Factor (`v0.2`)**: [English Specification](docs/en/8858_formfactor.md) | [日本語仕様書](docs/ja/8858_formfactor.md)
- **ADX 20-Pin Bus (`v5.0`)**: [English SSOT](docs/spec/ADX_PINOUT.md) | [Pinout Architecture Guide (EN)](docs/en/ADX_pinout.md) | [解説ガイド (JA)](docs/ja/ADX_pinout.md)
- **Design Guidelines (RFC 2119)**: [English](docs/en/adx_formfactor_guidelines.md) | [日本語](docs/ja/adx_formfactor_guidelines.md)
- **PCB Silkscreen & Typography Rules (`v1.0`)**: [English](docs/en/pcb_typography_rules.md) | [日本語](docs/ja/pcb_typography_rules.md)

---

## 3. Repository Map

| Directory | Zone | Contents |
| :--- | :--- | :--- |
| [`docs/`](docs/README.md) | **Public Interface / Permalinks** | `[SSOT]` specs (`spec/`, `en/`, `ja/`), `[Media]` Hackaday blog & CDN assets (`blog/`), `[Web/PWA]` GitHub Pages tools |
| [`hardware/`](hardware/README.md) | **Hardware Designs** | Active boards ([`CORE-U/v3/`](hardware/CORE-U/v3/README.md), [`CARD/`](hardware/CARD/)), [`LINEUP.md`](hardware/LINEUP.md), shared CAD [`library/`](hardware/library/), [`SANDBOX/`](hardware/SANDBOX/), [`archive/`](hardware/archive/) |
| [`firmware/`](firmware/README.md) | **Firmware & Open Control** | Active [`sandbox/CORE-U_MCP/`](firmware/sandbox/CORE-U_MCP/README.md) (bare-metal C, MCP server, Field Bridge), [`archive/`](firmware/archive/) |
| [`software/`](software/) | **Host Tools & Apps** | Production utilities (`tools/`), companion apps, and [`archive/`](software/archive/) |
| [`site/`](site/README.md) | **Official Website** | Source for **[ARLE.cc](https://arle.cc)** (Astro Starlight) |
| [`media/`](media/) | **Media (Non-SSOT)** | *Off the Breadboard* audio scripts ([`podcast/`](media/podcast/README.md)) and video production pipelines ([`video/`](media/video/)) |
| [`brand/`](brand/README.md) | **Brand Assets (Non-OSS)** | Official logos, archives & drafts partitioned by brand (`adx/`, `arle-cc/`, `furukawakikaku/`) |
| [`agent/`](agent/easyeda/README.md) | **Automation Infrastructure** | EasyEDA Pro MCP automation bridge and PoC scripts |
| [`memo/`](memo/README.md) | **Internal Workspace** | Plans (`PLAN/`), research & ANDON theory (`REPORT/`), strategy, guidelines, philosophy, and archives |

---

## 4. Brand & Governance

- **Brand & Manufacturer**: **[ARLE.cc](https://arle.cc)** — Independent open-hardware label building boards engineered to leave the workbench.
- **Engineering Heritage**: Backed by **Furukawa Kikaku (古川企画)**, an embedded engineering firm based in Sasebo, Nagasaki, Japan ([furukawakikaku.jp](https://furukawakikaku.jp)).
- **Licensing Model (Tri-License)**:
  - **Hardware Designs**: [CERN-OHL-P-v2](LICENSES/CERN-OHL-P-2.0.txt) (Permissive)
  - **Firmware & Software**: [MIT License](LICENSES/MIT.txt)
  - **Documentation & Specifications**: [CC-BY-4.0](LICENSES/CC-BY-4.0.txt)
