<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP (Page-by-Page) Hardware Development Standard (`hardware/pbp/`)

**A shared ADX hardware development standard (v3.0) for human managers, AI design partners, and independent read-only audit AIs collaborating to design and manufacture PCBs safely, reliably, and reproducibly.**

- **Version**: **v3.0** (2026-12-01 — codified as the repository-wide standard following `CORE-U_v2` Phase 1–5 validation experiments and production rollout of the `ADX Reducer Pad` library)
- **Scope**: All ADX hardware development projects, including `hardware/CORE-U/`, `hardware/CARD/`, and `hardware/SANDBOX/ADX/CORE-U_v3/`
- **License**: Documentation is licensed under `CC-BY-4.0` (Tri-License compliant)
- **Theoretical Foundation**: [ANDON_DEVELOPMENT_FOUNDATION.md](../ANDON_DEVELOPMENT_FOUNDATION.md) / [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../ANDON_DEVELOPMENT_PCB_APPLICATION.md)

---

## 1. Document Structure (Role-Based Guide)

The PBP standard separates **methodology (invariant principles)**, **independent audit criteria**, and **EDA-specific operational practices** into focused documents.

| File | Role | Primary Audience / When to Read |
| :--- | :--- | :--- |
| **[README.md](README.md)** *(this document)* | Overview map, quick start, and new-project checklist | Everyone (entry point) |
| **[pbp_philosophy_and_spec.md](pbp_philosophy_and_spec.md)** | **Philosophy & Overall Specification** — why PBP, v1 → v2 → v3 evolution, human × AI responsibility boundaries, 3M Parent rule, One Net One Rule, and the 5-Phase baton-handoff model | Human managers and anyone onboarding before design |
| **[pbp_rules.md](pbp_rules.md)** | **Field Rules SSOT v3.0** — binding MUST / MUST NOT rules for all AI threads and humans (R1–R10, Phase 1–5 inputs/outputs and state transitions, Semantic Andon triggers, 2-class Rework, SHA-256 staleness tracking, immutable `approval.md`) | **All design AIs & audit AIs (mandatory at thread start)** and human managers |
| **[pbp_audit_playbook.md](pbp_audit_playbook.md)** | **Independent Adversarial Audit Playbook** — unified pass/fail criteria for separate-context, read-only Semantic Audits: Phase 2 single-page PDF audit, Phase 3 cross-page & 3-way BOM audit, and Phase 5B PCB/Gerber/Drill/CPL/Reducer Pad binary audit | **Independent audit AIs (mandatory before auditing)** and design AIs (pre-audit self-check) |
| **[pbp_easyeda_guide.md](pbp_easyeda_guide.md)** | **EasyEDA Pro × PBP Operational Guide** — schematic drafting rules, 13×13 Safe Spacing & Region Rules, GUI `Lock` collaboration protocol, Reducer Pad sync/verify CLIs, and API/CPL/DFM pitfall catalog | Design AIs (when implementing EasyEDA scripts) and humans (during GUI collaboration) |
| **[pbp_naming_convention.md](pbp_naming_convention.md)** | **Component Reference Naming Convention (`[<Tag>_]<Prefix><PP><EE>`)** — 3M Parent page-coupled numbering (`<PP>`), leading constraint tags (`N_` Near / `K_` Kelvin), tag-stripped base uniqueness, and EasyEDA Pro validation results | All design AIs, audit AIs, and humans (Phases 2–5A) |

---

## 2. 5-Phase Development Flow Overview (v3.0 Handoff Standard)

```mermaid
flowchart LR
    P1["Phase 1\nArchitecture & Page Split\n(Human × AI)"]
    P2["Phase 2\nPBP Schematic Design\n(AI + Independent PDF Audit\n+ Human Freeze per Page)"]
    P3["Phase 3\nIntegration & Net Review\nOne Net, One Rule\n(AI Injection + Cross Audit\n+ Human Freeze)"]
    P4["Phase 4\nPre-Place (Zero Routing)\n(AI Placement ↔ Human GUI Lock\n+ Human Freeze)"]
    P5A["Phase 5A\nPCB Routing & GND Pour\nSilkscreen & Reducer Sync\n(Human-Led)"]
    P5B["Phase 5B\nDRC 0 & Binary Analysis\nIndependent Audit & Release\n(AI-Led → Human Final Freeze)"]

    P1 --> P2 --> P3 --> P4 --> P5A --> P5B
    P5B -. "FAIL detected (Andon)" .-> P5A
```

---

## 3. Quick Start for a New Board Project

Minimal steps to start a new Core or CARD project (e.g., `hardware/SANDBOX/ADX/CORE-U_v3/`) under PBP v3.0:

1. **Verify Shared Prerequisites (one-time setup)**
   - Confirm `adx_reducer_pad.elibz` is imported into EasyEDA Pro (see the ADX Reducer Pad Library README at `hardware/library/reducer_pad/README.md` in the ADX repository).
   - Confirm EasyEDA Pro MCP bridge safety rules (`agent/easyeda/agent_rules.md`) and `doctor` connectivity.
2. **Create Project Skeleton**
   - Create `concept.md`, `plan/freeze_ledger.md`, `report/`, `scripts/`, `outputs/`, and the numbered phase directories (`1_architecture/`, `2_pages/`, `3_nets/`, `4_preplace/`, `5_route/`). See [pbp_rules.md](pbp_rules.md) R2 for the standard layout.
   - Explicitly declare the applicable rule set at the top of `concept.md` and `plan/freeze_ledger.md`: [pbp_rules.md](pbp_rules.md) (v3.0).
3. **Mandatory Context at AI Thread Start**
   - **Design AI thread**: Read [pbp_rules.md](pbp_rules.md), [pbp_easyeda_guide.md](pbp_easyeda_guide.md), and the target board's `concept.md` and `plan/freeze_ledger.md` before starting work.
   - **Independent audit AI thread (must be a separate, read-only context)**: Provide only [pbp_rules.md](pbp_rules.md) (R1, R3), [pbp_audit_playbook.md](pbp_audit_playbook.md), and primary source data (original manufacturer PDFs, raw JSON, Gerber/Drill/CPL/BOM binaries).

---

## 4. Related Assets & Reference Archives

- **ANDON Development Theory**:
  - [ANDON_DEVELOPMENT_FOUNDATION.md](../ANDON_DEVELOPMENT_FOUNDATION.md) — domain-independent theory, Semantic Andon, and bounded compartments
  - [ANDON_DEVELOPMENT_PCB_APPLICATION.md](../ANDON_DEVELOPMENT_PCB_APPLICATION.md) — application to PCB/hardware product development (G0–G9/G10, `Schematic Ranking`, `Net Ranking`)
- **Shared CAD Library (ADX Repository)**:
  - ADX Reducer Pad Library (`hardware/library/reducer_pad/README.md`) — specification (`reducer_pad_spec.md`), `.elibz` package, sync CLI (`sync_reducer_pads.mjs`), and verification CLI (`verify_reducer_pads.py`)
- **EasyEDA Pro Bridge Rules (ADX Repository)**:
  - `agent/easyeda/agent_rules.md` / `agent/easyeda/operation_manual.md`
- **ADX Mechanical & Bus Specifications (SSOT, ADX Repository)**:
  - 8858 Form Factor Specification (`docs/ja/8858_formfactor.md`) / `ADX-BUS-SPEC-v5.0` (`docs/spec/ADX_PINOUT.md`)
- **Primary Validation Reports Backing PBP v3.0 (`CORE-U_v2` & `Reducer Pad`, ADX Repository)**:
  - `CORE-U_v2` PBP experiment summary (`core_u_v2_pbp_experiment_summary.md`)
  - Phase 2 PBP schematic development report & retrospective (`phase2_pbp_schematic_report.md`)
  - Reducer Pad R&D report (`reducer_pad_rd_report.md`) / library verification report (`reducer_pad_library_report.md`)
  - Phase 4 human × AI collaborative Pre-Place report (`phase4_collaborative_preplace_report.md`)
  - Phase 5 independent PCB / DFM audit report (Rev 2, `FAIL: 0`, `5_route/pcb_audit.md`)
