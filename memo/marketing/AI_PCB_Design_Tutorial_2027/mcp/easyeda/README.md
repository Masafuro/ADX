# EasyEDA Pro Agent Documentation

Tools and documentation for safely operating the **EasyEDA Pro desktop client** on a Windows development PC from an AI agent running on Ubuntu (LXD container) in a non-resident setup, enabling automated generation of schematics, PCBs, and manufacturing outputs.

---

## Documentation Guide

| File | Purpose / When to Read |
| :--- | :--- |
| **[setup_manual.md](setup_manual.md)** | **Setup manual** (initial Windows/Ubuntu setup, SSH tunnel configuration, MCP registration, troubleshooting) |
| **[operation_manual.md](operation_manual.md)** | **Operation manual** (daily startup, agent instructions, non-resident cleanup procedure) |
| **[agent_rules.md](agent_rules.md)** | **Agent operating rules** (safety rules, measured pin coordinates, settle waits, DRC verification) |
| **[checklist.md](checklist.md)** | Step-by-step setup checklist and verification logs |

*Note: Internal upstream ADX planning/log notes (`status_summary.md`, `milestone_plan.md`, `concept.md`, and `result/`) are not included in this repository.*

---

## Directory Structure

- **`win/`**: Windows on-demand launchers (`start_easyeda_bridge.bat` / `.ps1`, config template, and `setup_win_bridge.py`)
- **`ubuntu/`**: Ubuntu tools (connectivity check `check_bridge.sh`, MCP stdio bridge `easyeda_mcp_stdio.mjs`, CLI helper `mcp_call.mjs`)
- **`poc_hello_circuit/`**: M4 proof-of-concept scripts (schematic creation -> SCH DRC -> PCB sync -> routing & GND pour -> PCB DRC -> Gerber export)
