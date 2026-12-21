<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP (Page-by-Page) Development Philosophy & Overall Specification (v3.0)

- **Version**: **v3.0** (2026-12-01)
- **Role**: High-level specification explaining **why PBP is structured the way it is (philosophy, failure modes, and design principles)** and defining the **5-Phase lifecycle and role boundaries**.
- **Field Rules (MUST / MUST NOT SSOT)**: [pbp_rules.md](pbp_rules.md)
- **Independent Audit Criteria**: [pbp_audit_playbook.md](pbp_audit_playbook.md)
- **EasyEDA Pro Operational Practices**: [pbp_easyeda_guide.md](pbp_easyeda_guide.md)

---

## 1. Philosophy: Why PBP? (Evolution from v1 → v2 → v3)

ADX PBP (Page-by-Page Development) is not an abstract theory; it was derived inductively from two generations of hardware sandbox experiments.

| Generation | Test Target | Hypothesis Tested | Verified Conclusion |
| :-: | :--- | :--- | :--- |
| **v1** | `SANDBOX/ADX/CORE-U` | End-to-end autonomous AI circuit design pipeline | **"End-to-end generation in an open search space is not yet viable."** The AI drifts toward complex local optima that satisfy constraints by brute force. |
| **v2** | `SANDBOX/ADX/CORE-U_v2` | **PBP (3M Parent 1-page freeze)** + independent PDF audit + net-rule injection + collaborative Pre-Place + AI routing | **Phases 1–4 and Phase 5 completion audits are highly effective.** Two structural gaps surfaced: (1) trunk/branch sharing on a single net (need for `One Net, One Rule`), and (2) **full 2D continuous-space routing should not be delegated blindly to an LLM**. |
| **v3** | **This standard (all ADX boards)** | **PBP v2 strengths + standardized `ADX Reducer Pad` + human × AI Pre-Place + "human routing → AI audit" baton handoff** | A repeatable, high-confidence workflow from schematic to fabrication release that aligns human and AI strengths cleanly. |

### 1.1 Four Structural Observations Behind PBP

1. **The Open-Search-Space Trap**:
   - Hardware design couples part selection, transient behavior, 2D continuous layout/routing, thermals, noise, and manufacturing tolerances into one massive search problem. When left open, an AI rapidly produces brittle local optima that barely pass formal metrics (e.g., DRC 0).
2. **High AI Accuracy Inside Bounded Compartments**:
   - Once the search space is structurally closed (one parent part per page, rule verification against a locked netlist, raw Gerber/Drill/CPL binary checks, unbiased adversarial PDF audits), AI achieves superior completeness and repeatability compared to manual checks.
3. **Focusing the Human Manager's Role**:
   - The human's irreplaceable contributions distill into four responsibilities:
     1. **Bound the search space** (decide what to build, what to drop, and what assumptions hold).
     2. **Detect subtle wrongness and stop the line** (pull the Semantic Andon on local-optimum spirals or bloat).
     3. **Provide spatial intuition, aesthetics, and mechanical judgment** (GUI `Lock` in Pre-Place and Push-and-Shove routing).
     4. **Freeze with accountability** (sign `approval.md` once a unit is genuinely understood and verified).
4. **Reliability and Repeatability Over Raw Speed**:
   - PBP prioritizes **stacking fully verified, understood foundations one layer at a time** over raw single-pass speed. Avoiding half-baked freezes sharply reduces late rework and board respins, improving total schedule efficiency.

---

## 2. Top-Level Principle: Semantic Andon (Stop-and-Call)

- The moment an AI hits 2–3 retries on the same error, enters a second patch iteration, notices broken assumptions, senses a structural anomaly ("something feels wrong"), or receives an independent audit `FAIL`, it must stop immediately (Andon).
- When stopping, the AI must present three items to the human manager and wait for alignment before resuming: **(1) observed facts (metrics, logs, primary data), (2) root cause or nature of the concern, and (3) concrete options (e.g., rework class)**.

---

## 3. Three-Role Collaboration Model (Manager × Designer AI × Independent Auditor AI)

| Role | Actor | Core Responsibility | Why Separated |
| :--- | :---: | :--- | :--- |
| **Manager (PM)** | **Human** | Direction, bounding the search space, reviewing and **freezing each page/phase (`approval.md`)**, Pre-Place `Lock`, **Phase 5A routing**, and issuing Unfreeze declarations | Holds final accountability for physical, aesthetic, and trade-off decisions |
| **Designer / Implementer** | **AI** | DB- and primary-PDF-driven circuit design, declarative definitions, static checks, EasyEDA automation, rule injection, Pre-Place optimization, manufacturing exports, and **Phase 5B deterministic gates** | Eliminates memory-based errors through reproducible automation |
| **Independent Auditor** | **AI (separate context, read-only)** | Starts with zero design history and inspects only **original manufacturer PDFs × actual netlists / rules / Gerber, Drill & CPL binaries** to return `PASS / WARN / FAIL` | Structurally breaks designer confirmation bias and exposes real-world manufacturing traps early |

---

## 4. Four Structural Pillars of PBP

### Pillar 1: The 3M Parent Rule (Mechanical Schematic Pagination)
Eliminates arbitrary decisions about "how much fits on one schematic page" and keeps human review load to a single A4 sheet.

- **Parent Definition**: Any part in `parts.sqlite` (`part_pins`) with `max(sch_pin_count, pcb_pad_count) >= 3` is a **3M Parent Component**.
- **1 Parent Instance = 1 Schematic Page**: Each page may contain **exactly one 3M Parent instance**, accompanied only by its directly attached **2-terminal parts (`pin_count == 2`: R / C / L / 2-pin diodes, TVS, Zener / shunt / 2-pin Reducer Pad `NT*`)**.
- **Design Health Meter**: Count parent pages per functional block before drawing. An unusually high page count acts as an early Semantic Andon signal to simplify assumptions or consolidate into a more integrated IC.
- **Effective Review Experience (Validated in v2)**: Because each page contains 1 parent plus attached 2-terminal parts (1–10 components total), no custom schematic viewer is needed. **`schematic.png` (one A4 image) + the 6-element review package + human–AI dialogue** functions directly as a semantic viewer.

### Pillar 2: True `One Net, One Rule` & `ADX Reducer Pad`
Resolves the classic EDA conflation of electrical connectivity with physical routing domain rules.

- **Problem (Demonstrated in v2 Phases 3 / 5)**: Putting a high-current trunk (e.g., `2A` / `1.50 mm`) and thin branches (e.g., Kelvin sense `0.20 mm`, divider `0.25 mm`, LDO input `0.40 mm`) on the same net forces the trunk `NetClass` `minWidth` down to the thinnest branch, **preventing CAD DRC from catching accidental trunk neck-downs**.
- **Solution**:
  1. At the branch entry on the schematic (typically on the thin-branch page), place a BOM-excluded logical width-transition part — **`ADX Reducer Pad`** (`NT*`, e.g., `ADX_RED_150_020`, `addIntoBom: false`) — to split trunk and branch into separate nets.
  2. In Phase 3, inject **zero-compromise width and clearance rules** into each `NetClass` (e.g., `POWER_2A minWidth >= 1.20 mm`). Solve fine-pitch pad clearances not by compromising net rules, but via **Pad/Track separation (`0.15 mm`) in the 13×13 `Safe Spacing` matrix** and local fanout Region Rules.
  3. In Phase 5A, after placement and routing, `sync_reducer_pads.mjs` batch-generates EasyEDA-native tapered bridging copper (`isBridgingCopper: true`) for every `NT*`. In Phase 5B, `verify_reducer_pads.py` deterministically verifies `0` unbridged opens, `0` mask/paste openings, and `0` BOM/CPL leaks.

### Pillar 3: Human × AI Collaborative Pre-Place (Zero-Routing Independent Gate)
Roughly 80–90% of PCB quality is locked in by placement and ratsnest flow. At the same time, rigidly freezing ordinary SMD coordinates to 0.1 mm before routing conflicts with practical layout work.

- Before routing begins, insert an independent **zero-routing gate (Phase 4 `4_preplace/`: 0 copper tracks, 0 vias)** managed in two tiers:
  - **Hard Lock (Immutable)**: Board outline, M3 mounting holes, keepouts, connectors / external I/O, and reference parts `Lock`ed by the human in the GUI.
  - **Soft Pre-Place (Agreed Rough Zones)**: Zone grouping, orientation, and ratsnest flow of ordinary SMDs (minor sliding during Phase 5A routing is allowed).
- **4-Step Loop**: `AI initial placement (measured footprints, rotation sweep, GND-hidden color ratsnest)` → `Human adjusts intuitively in GUI & applies Lock` → `AI reads Lock flags, repositions only unlocked parts, checks all-pair collisions & DRC 0` → `Human freezes`.

### Pillar 4: "Human Routing → AI Audit" Baton Handoff (Phase 5A / 5B)
Completing `CORE-U_v2` Phase 5 with AI-driven routing demonstrated that solving 2D continuous, multi-layer crossover topology directly via scripted LLM coordinates carries high search cost and local-optimum risk, scaling poorly to dense boards. It also showed that **for post-route deterministic checks, raw Gerber/Drill/CPL binary parsing, and adversarial independent audits, AI substantially outperforms manual review**.

Accordingly, PBP v3.0 splits Phase 5 into a two-stage baton handoff:
- **Stage 5A (Human-Led)**: Building on Phase 3's zero-compromise live DRC rules and Phase 4's human `Lock`s, the human executes Push-and-Shove routing, vias, GND pours, and silkscreen cleanup, then syncs bridging copper via `sync_reducer_pads.mjs`.
- **Stage 5B (AI-Led)**: After human routing finishes, AI runs live DRC `0`, deterministic checks, `verify_reducer_pads.py`, raw Gerber/Drill/CPL/BOM binary analysis, and a separate-context adversarial Semantic Audit. Once `FAIL: 0` is confirmed, the human signs final approval (`approval.md`) for manufacturing release.

---

## 5. 5-Phase Lifecycle & Responsibility Matrix

| Phase | Directory | Primary Owner | Gate / Support | Definition of Done (Freeze Criteria) |
| :-: | :--- | :---: | :---: | :--- |
| **Phase 1** | `1_architecture/` | **Human × AI** | Set-based comparison, transient analysis | Block architecture, transient-critical schemes, full 3M Parent page list, and NetPort contracts agreed and frozen |
| **Phase 2** | `2_pages/S01..SNN/` | **AI** | Separate AI (independent PDF audit) → **Human (page freeze)** | Every page has 0 static errors, 0 DRC errors, 100% netlist match, PDF audit `FAIL: 0`, complete `README.md`, and human `approval.md` |
| **Phase 3** | `3_nets/` | **AI** | Human (full-net review) + separate AI (cross-page audit) | Integrated SCH DRC `strictPass = true`, naming/completeness reviewed, `One Net, One Rule` `net_rules.json` finalized & injected/read back PASS, 3-way BOM locked, cross-page audit `FAIL: 0`, human `approval.md` |
| **Phase 4** | `4_preplace/` | **Human × AI** | EasyEDA `Lock`, unrouted DRC 0 | Zero routing, spec outline/keepouts met, human `Lock`s 100% preserved, 0 part collisions, unrouted PCB DRC `0`, Phase 3 rules 100% preserved, color ratsnest reviewed, human `approval.md` |
| **Phase 5A** | `5_route/` *(first half)* | **Human** | Phase 3 live DRC, `sync_reducer_pads.mjs` | All nets routed, GND pour/vias/silkscreen done, `NT*` bridging copper synced, live PCB DRC `0` (Unrouted `0`), baton handed to AI |
| **Phase 5B** | `5_route/` *(second half)* | **AI** | Separate AI (independent PCB/DFM audit) → **Human (final freeze)** | Live PCB DRC `0`, all deterministic gates PASS, `verify_reducer_pads.py` 7/7 PASS, Gerber/Drill/CPL/BOM binary match, independent audit `FAIL: 0`, R9 SHA-256 `[FRESH]`, human `approval.md` |

---

## 6. Compensating for Page-Split Blind Spots (4 System-Integrity Gates)

Freezing pages independently maximizes per-page quality, but naturally hides cross-page couplings (backfeed, sneak paths, transient sequencing, NetPort mismatches). PBP v3.0 closes that gap with four gates:

1. **Upfront Architecture Freeze for Transient-Critical Blocks (Phase 1)**: Analyze and freeze multi-parent power-up, hot-plug, protection, and mode-transition schemes before drafting individual pages.
2. **Static Cross-Page NetPort Closure Check (Phases 2–3)**: Mechanically verify send/receive closure of all cross-page NetPorts across all `sheet.json` files (`0` dangling or orphaned ports).
3. **Integrated Build & Separate-Context Cross-Page Adversarial Audit (Phase 3)**: Audit the complete integrated netlist for cross-domain backfeed/sneak paths, capacitance/current/thermal totals, spec compliance, and `One Net, One Rule` integrity.
4. **Cross-Phase SHA-256 Freshness Chain (Phases 2 → 3 → 4 → 5)**: Embed the hash map of all `sheet.json` files in downstream artifacts and mechanically block freezing while `[STALE]`.
