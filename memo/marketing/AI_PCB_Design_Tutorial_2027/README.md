<!--
Copyright (c) 2026 AI-PCB-Design-Tutorial-2027 Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# AI-PCB-Design-Tutorial-2027

**AI-assisted PCB design tutorial (2027 snapshot): building `AT32 UNO`, an AI-ready UNO-compatible board, with Antigravity IDE, EasyEDA Pro MCP, and JLCPCB.**

> Note: This repository captures a practical workflow as of late 2026 / early 2027. Specific prompts, tool bridges, and agent workflows evolve quickly; the focus here is on the repeatable structure, guardrails, and review process behind them.

---

## Series Outline (4-Part Mini-Series)

1. **Result, Demo & Environment Setup** — Final board demo, required tools, and EasyEDA Pro MCP setup
2. **Hands-On Design to PCBA Files** — Designing `AT32 UNO` and generating Gerber, BOM, and CPL files
3. **Testing & Review** — Reviewing manufacturing outputs and bringing up the assembled hardware
4. **Philosophy (ANDON Development)** — Jidoka, Semantic Andon, Bounded Compartments, and passing on tacit AI-collaboration knowledge

---

## Repository Structure

| Path | Contents |
| :--- | :--- |
| [`hardware/AT32-UNO/`](hardware/AT32-UNO/README.md) | Design workspace and specification for **AT32 UNO** (`ATtiny3217-MFR` + `CH342K`, 5V AI-ready UNO-compatible) |
| [`mcp/easyeda/`](mcp/easyeda/README.md) | EasyEDA Pro HTTP MCP bridge setup (`win/`, `ubuntu/`), manuals, agent rules, checklist, and `poc_hello_circuit/` |
| [`docs/andon/`](docs/andon/ANDON_DEVELOPMENT_FOUNDATION.md) | **ANDON Development** foundation, PCB application guide, and [`pbp/`](docs/andon/pbp/README.md) (Page-by-Page) rules & naming convention |
| [`docs/reference/`](docs/reference/pcb_typography_rules.md) | PCB typography rules and JLCPCB order-number / mark reference reports |
| [`library/reducer_pad/`](library/reducer_pad/README.md) | Shared custom pad library for EasyEDA Pro (`.elibz`, specs, and verification scripts) |
| [`LICENSE.md`](LICENSE.md) | Tri-License policy (`CERN-OHL-P-v2` / `MIT` / `CC-BY-4.0`) and full texts in [`LICENSES/`](LICENSES/) |

---

## Quick Start

1. **Set up EasyEDA Pro MCP**: Follow [`mcp/easyeda/setup_manual.md`](mcp/easyeda/setup_manual.md) and verify with [`mcp/easyeda/poc_hello_circuit/`](mcp/easyeda/poc_hello_circuit/).
2. **Read the PCB workflow**: Start with [`docs/andon/pbp/README.md`](docs/andon/pbp/README.md) and [`docs/andon/pbp/pbp_naming_convention.md`](docs/andon/pbp/pbp_naming_convention.md).
3. **Review board design specs**: Check [`hardware/AT32-UNO/spec.md`](hardware/AT32-UNO/spec.md) for the `AT32 UNO` specification.

---

## Licensing

This repository uses a permissive Tri-License model (see [`LICENSE.md`](LICENSE.md)):

- **Hardware Designs** (`hardware/`, `library/`): [`CERN-OHL-P-v2`](LICENSES/CERN-OHL-P-2.0.txt) (Permissive)
- **Code & Scripts** (`mcp/`, tools, firmware): [`MIT License`](LICENSES/MIT.txt)
- **Documentation** (`docs/`, `README.md`): [`CC-BY-4.0`](LICENSES/CC-BY-4.0.txt)

*Disclaimer: "Arduino" and "UNO" are trademarks of Arduino S.r.l. `AT32 UNO` is an independent, UNO-compatible educational board and is not affiliated with or endorsed by Arduino.*
