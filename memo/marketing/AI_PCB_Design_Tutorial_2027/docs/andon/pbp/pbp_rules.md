<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP Development Rules v3.0 (Field Rules SSOT)

- **Version**: **v3.0** (2026-12-01 — promoted to the repository-wide ADX hardware standard following `CORE-U_v2` Phase 1–5 completion, retrospective, and `ADX Reducer Pad` library rollout)
- **Scope**: All PBP-governed board projects in the ADX repository (`hardware/CORE-U/`, `hardware/CARD/`, `hardware/SANDBOX/ADX/CORE-U_v3/`, etc.), all design AI threads, and all independent audit AIs
- **Related Documents**:
  - Philosophy & overall specification: [pbp_philosophy_and_spec.md](pbp_philosophy_and_spec.md)
  - Independent adversarial audit playbook: [pbp_audit_playbook.md](pbp_audit_playbook.md)
  - EasyEDA Pro × PBP operational guide: [pbp_easyeda_guide.md](pbp_easyeda_guide.md)
  - Component reference naming convention (`[<Tag>_]<Prefix><PP><EE>`): [pbp_naming_convention.md](pbp_naming_convention.md)
  - Shared Reducer Pad library spec: `hardware/library/reducer_pad/spec/reducer_pad_spec.md` (ADX repository)
  - EasyEDA MCP safety rules: `agent/easyeda/agent_rules.md` (ADX repository)

> [!IMPORTANT]
> **Every new thread — whether design AI or independent audit AI — must read and obey these rules before starting work. The instant a problem cannot be solved within these rules, or would require relaxing one, stop immediately (Semantic Andon).**

---

## R1. Top-Level Principle: Immediate Stop (Andon)

- **MUST**: Stop immediately without unauthorized edits, rule relaxations, ad-hoc patches, or extended trial-and-error when any of the following occurs:
  1. Retries on the same error reach 2–3 attempts, or a fix enters a second patch iteration.
  2. A broken assumption, structural anomaly ("something feels wrong"), or contradiction unresolvable within these rules is detected.
  3. Any independent audit (Phase 2 / 3 / 5B) reports `FAIL >= 1`.
  4. A dependency hash freshness error (`[STALE]` / R9) or a requested edit to a frozen artifact occurs.
  5. Any phase-specific Andon trigger defined in R4–R7 is hit.
- **MUST (3-Point Stop Report)**: Report **(1) observed facts (logs, numbers, coordinates, primary-source citations), (2) root cause or nature of the concern, and (3) options (redesign, upstream rework Class-A / Class-B, etc.)** to the human manager and wait for agreement before resuming.

---

## R2. Standard Numbered Phase Directory Structure & Separation of Concerns

Each board project strictly separates **phase data (`1_`–`5_`)** from **cross-cutting management and regenerable cache (unnumbered)**:

```text
<PROJECT_ROOT>/                   # e.g., hardware/SANDBOX/ADX/CORE-U_v3/
├── concept.md                    # Origin memo, target spec references, applicable rule declaration (Phase 0)
├── plan/                         # [Cross-cutting] Project plan & central freeze ledger (freeze_ledger.md)
├── report/                       # [Cross-cutting] Phase execution reports, retrospectives, summaries
├── scripts/                      # [Cross-cutting] Static checkers, builders, rule injectors, deterministic gates
├── outputs/                      # [Pure cache] Temporary state JSONs, ZIPs (never store SSOT or approvals here)
│
├── 1_architecture/               # Phase 1: Architecture trade studies, transient freeze, parent-page plan
├── 2_pages/                      # Phase 2: Component (node) layer — 1 3M Parent = 1 folder (S01..SNN)
├── 3_nets/                       # Phase 3: Net (edge) layer — net review, One Net One Rule injection, BOM lock
├── 4_preplace/                   # Phase 4: Placement layer (zero routing) — mechanical Lock + human×AI Pre-Place
└── 5_route/                      # Phase 5: Routing & release — Stage 5A (human routing) → Stage 5B (AI audit & release)
```

- **MUST (Cache Separation)**: Never place canonical artifacts or `approval.md` inside `outputs/`. Keep only deletable, regenerable intermediates there.
- **MUST (Immutable Historical Evidence)**: Never rewrite paths or wording inside a frozen `approval.md` after a directory move; record migrations in `plan/freeze_ledger.md`.

---

## R3. Role Boundaries (MUST / MUST NOT)

| Role | MUST | MUST NOT |
| :--- | :--- | :--- |
| **Human Manager** | Set direction and bound search space; review each page/phase; **create and append to `approval.md` (Freeze)**; declare Unfreeze; resolve Andon stops; apply Phase 4 GUI `Lock`; execute **Phase 5A routing** | Freeze half-understood or unverified artifacts |
| **Design / Implementation AI** | Design from DB & primary PDFs; run static checks; automate EasyEDA drafting and rule injection; optimize Pre-Place; prepare review docs & `README.md`; run deterministic gates & export manufacturing files; verify SHA-256 freshness | Write MPNs/pinouts from memory; alter or relax specs/rules without approval; edit frozen artifacts; **create or edit `approval.md`**; move human-`Lock`ed parts |
| **Independent Auditor AI (separate context, read-only)** | Audit adversarially from a clean context using only **original manufacturer PDFs × actual netlists / rules / Gerber, Drill & CPL binaries**, reporting facts and verdicts (`PASS / WARN / FAIL`) | Modify circuits, rules, PCB data, or docs; accept design AI claims without checking primary data |

---

## R4. Phase 1 (`1_architecture/`) & Phase 2 (`2_pages/`) Rules

### 4.1 Phase 1 (`1_architecture/`) Mandatory Gate
- Perform set-based comparisons and transient analysis for multi-parent transient-critical paths (power-up, hot-plug, backfeed, mode transitions, protection coordination) before drafting individual pages, and lock the chosen architecture in `1_architecture/`.
- Agree upfront on the full 3M Parent Component list, page assignments (`S01..SNN`), cross-page NetPort contract table, and **planned Reducer Pad (`NT*`) locations**.

### 4.2 Phase 2 (`2_pages/`) 3M Parent & DB / Primary-PDF Rules
1. **MUST (3M Parent Definition)**: Every part in the component DB (`parts.sqlite`, etc.) satisfying `max(sch_pin_count, pcb_pad_count) >= 3` is a **3M Parent Component**.
2. **MUST (1 Parent Instance = 1 Page)**: Place **exactly one 3M Parent instance** per page. Only its directly attached **2-terminal components (`pin_count == 2`: R / C / L / 2-pin diode, TVS, Zener / shunt / 2-pin Reducer Pad `NT*`)** may share the page.
3. **MUST (Pure 2-Terminal Sub-Blocks)**: Assign purely 2-terminal sub-blocks (voltage dividers, input TVS, etc.) to the closest related parent page and document ownership in both `README.md` and `1_architecture/`.
4. **MUST NOT (No Memory-Based Entry)**: Never write LCSC numbers, EasyEDA UUIDs, pin numbers, absolute maximum ratings, or footprint dimensions from memory. Always source them from the parts DB and **original manufacturer PDFs**; inspect scanned/drawing PDFs visually via multimodal reading instead of relying on text extraction.

### 4.3 Phase 2 Reducer Pad (`NT*`) Rules (v3.0 Standard)
- **MUST (Separate Trunk & Branch at Entry)**: Whenever branches with different current, width, or noise requirements split from the same potential (e.g., `2A` trunk `1.50 mm` → Kelvin sense `0.20 mm`, divider `0.25 mm`, LDO input `0.40 mm`, LED branch `0.25 mm`, or `AGND ↔ DGND` star tie), place an **`ADX Reducer Pad`** (`NT*`, 2-terminal logical part) at the **entry of the thin-branch page** to split trunk and branch nets.
- **MUST (Orientation & BOM Exclusion)**: Connect `Pin 1 (W)` to the wide (trunk) side and `Pin 2 (T)` to the thin (branch) side. Always pass **`addIntoBom = false`** explicitly when placing via CLI to avoid the JS API default trap (see [pbp_easyeda_guide.md](pbp_easyeda_guide.md) §4).
- **Recommended Branch Net Suffixes**: `*_SNS` (Kelvin sense), `*_DIV` (divider), `*_LDO` / `*_BR` (power branch), `*_LED` (LED branch).

### 4.4 Per-Page Artifact Layout (1 Page = 1 Folder)
```text
2_pages/<PageName>/             # e.g., S01_EFUSE_TPS259470/
├── README.md                   # Design doc (1: context & modes, 2: NetPort contract, 3: all-pin rationale, 4: BOM rationale, 5: downstream notes)
├── sheet.json                  # Declarative sheet definition (frozen SSOT)
├── schematic.png               # Clean schematic PNG exported BEFORE running SCH DRC
├── bom.csv                     # EasyEDA BOM export (must contain 0 NT* entries)
├── netlist.json                # EasyEDA netlist export
├── netlist_verify.json         # SSOT netlist comparison result (errors = 0)
├── drc.json                    # Single-page SCH DRC report (0 errors, 0 floating pins)
├── placed_pins.json            # Measured EasyEDA pin coordinate log
├── audit.md                    # Separate-context independent PDF audit report (FAIL = 0 required)
└── approval.md                 # Human manager approval file (human create/append only)
```

### 4.5 Schematic Quality Gate & 6-Element Review Package
- **MUST**: Pass offline static checks prior to EasyEDA drafting (**3M Parent compliance, 0 diagonal wires, 0 shorts, 0 unsplit T-junctions, 0 disconnections**). Follow [pbp_easyeda_guide.md](pbp_easyeda_guide.md) §1 for EasyEDA drafting rules (5/10 grid, `Y >= 225`, `rot = 90`, Pattern-2 native attributes, `fontSize = 8`, native N.C. `×`).
- **MUST (Review Format)**: Do not build a custom viewer. Present a **6-element review package fitting in a single chat message**: (1) basic info & status, (2) `schematic.png`, (3) `README.md` link, (4) mini-BOM with JLCPCB/PDF links, (5) independent audit summary, and (6) human review points. Human reviews via dialogue and freezes by creating `approval.md`.
- **State Machine**: `Open → Draft → StaticOK → Rendered → Audited → Documented → Frozen` (`Audited → Draft` on audit `FAIL`; `Frozen → Draft` only via explicit human Unfreeze).

---

## R5. Phase 3 (`3_nets/`) Net Review & `One Net, One Rule` Injection Rules

### 5.1 Three Review Axes in Phase 3
Integrate all frozen pages and audit across nets (edges) on three axes:
1. **Axis A (Naming Consistency)**: Zero inconsistency or ambiguity across global power nets, cross-page NetPorts, local nets, and Reducer Pad branch suffixes.
2. **Axis B (Completeness & System Integrity)**: Integrated SCH DRC `strictPass = true` (0 errors, 0 warnings, 0 floating pins, 0 `SHOWDANDLING`), 100% integrated netlist match, 0 backfeed/sneak paths, valid capacitance/current/thermal totals, and defined handling for non-parent board elements (M3 holes, test points, fiducials).
3. **Axis C (True `One Net, One Rule` Definition & CAD Injection)**:
   - Assign 100% of nets to functional `NetClasses` with zero gaps or overlaps, and agree on `3_nets/net_rules.json` (SSOT) with the human.
   - **MUST (Zero-Compromise Trunk Width)**: Given trunk/branch separation via Reducer Pads (`NT*`), set strict `minWidth` on high-current trunks (e.g., `POWER_2A >= 1.20 mm`) without compromising for thin branches.
   - **MUST (Pad / Track Separation & Standard Drill)**: Separate fine-pitch Pad clearance (e.g., `0.15 mm`) from Track/Copper clearance (e.g., `0.18–0.35 mm`) in the 13×13 `Safe Spacing` matrix. **Standardize minimum via drill diameter `>= 0.30 mm` across all NetClasses** (never define `0.25 mm` micro-drills).
   - **MUST (Injection & Readback Verification)**: Auto-inject `pcb_Drc` (NetClass / width / via / differential pair / spacing) and `pcb_Net` (colors) into the integrated `.eprj3` immediately after `importChanges()`, and verify exact readback plus `0` unrouted pad DRC errors.
   - **MUST (Structured Topology & DFM Constraints)**: Record constraints that CAD DRC cannot express (4-wire Kelvin, TVS entry order, HotRod thermals, non-reflow parts, LED chamfer direction) inside `topology_and_dfm_constraints` in `net_rules.json`.

### 5.2 `3_nets/` Artifact Layout & State Machine
```text
3_nets/
├── README.md                 # Phase 3 rules & Andon triggers
├── net_inventory.json        # Full net list from integrated netlist (embeds source_sheets_sha256)
├── net_rules.json            # Routing rules & physical constraints SSOT (embeds source_sheets_sha256)
├── net_review.md             # 3-axis human review record (rationale & rework decisions)
├── integrated/               # Canonical integrated build logs (never overwrite frozen 2_pages/)
│   ├── sch_drc_report.json        # Integrated SCH DRC (strictPass = true)
│   ├── sch_netlist_easyeda.json   # Integrated EasyEDA netlist
│   ├── sch_netlist_verify.json    # All-part & all-net SSOT verification (errors = 0)
│   ├── pcb_rules_applied.json     # pcb_Drc / pcb_Net injection, readback & unrouted DRC 0 log
│   ├── sch_bom_easyeda.csv        # Integrated EasyEDA BOM (confirmed 0 NT* rows)
│   └── project_ref.json           # Integrated .eprj3 path, UUID & source_sheets_sha256
├── cross_page_audit.md       # Separate-context cross-page adversarial audit (FAIL = 0 required)
├── bom_lock.md               # 3-way final BOM reconciliation & prototype/volume cost analysis
├── final_bom.csv             # Locked BOM (100% match: EasyEDA × 2_pages × parts DB)
└── approval.md               # Phase 3 human approval file (human create/append only)
```

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Integrated: Integrated build & SCH DRC strictPass=true & net_inventory generated
    Integrated --> ReworkNeeded: Naming / completeness / structural defect (return to Phase 2)
    ReworkNeeded --> Integrated: Unfreeze target page → fix → re-Freeze → re-integrate
    Integrated --> NetReviewed: 3-axis human review complete & net_rules.json locked
    NetReviewed --> RulesInjected: pcb_Drc/pcb_Net injected & readback + unrouted DRC 0 PASS
    RulesInjected --> Audited: Cross-page audit PASS & 3-way BOM lock PASS
    Audited --> ReworkNeeded: Cross-page audit FAIL (Andon → return upstream)
    Audited --> Frozen: Human manager approval (3_nets/approval.md)
```

### 5.3 Phase 3 Andon Triggers
1. Integrated SCH DRC does not achieve `strictPass = true`, or even 1 pin mismatches in netlist verification.
2. Any frozen page in `2_pages/` requires editing (rename, part/value change, `NT*` addition, etc.) — never edit silently; require explicit human Unfreeze.
3. Readback mismatch after `net_rules.json` injection, or unrouted pad DRC errors `> 0`.
4. Any `NT*` leaked into the integrated BOM, 3-way BOM mismatch, or `FAIL >= 1` in `cross_page_audit.md`.

---

## R6. Phase 4 (`4_preplace/`) Human × AI Collaborative Pre-Place Rules (Zero-Routing Gate)

### 6.1 Scope & Two-Tier Lock Model
- **MUST (Zero Routing)**: Maintain **0 copper tracks, 0 vias, and 0 copper pours** throughout Phase 4. Focus solely on mechanical positions, placement, and ratsnest flow.
- **Hard Lock (Immutable)**: Board outline (e.g., `8858`: `88.0 × 58.0 mm`), corner M3 NPTHs and seating keepouts, card-guide keepouts, optical marker zones, external I/O connectors, and any reference part **marked `Lock` by the human in the GUI**. Zero movement permitted in Phase 5 (`0.000 mm` / `0.0°` drift).
- **Soft Pre-Place (Agreed Rough Zones)**: Zone grouping, orientation, and ratsnest crossing minimization for ordinary SMDs (R/C/IC/`NT*`, etc.). Minor sliding during Phase 5A routing is permitted.

### 6.2 Standard 4-Step Collaboration Protocol
1. **Step 1 (AI Initial Placement)**: Measure all footprint outlines and pad coordinates; place parts respecting mechanical spec, M3 holes, rotation sweep (crossing minimization), `TOPO` constraints, and `NT*` entry placement. Verify unrouted PCB DRC `0` and export `preplace_full.png`, **`GND`-hidden color-coded ratsnest (`preplace_ratsnest_sig.png`)**, and zoomed block views (`preplace_zoom_blocks.png`).
2. **Step 2 (Human GUI Adjustment & `Lock`)**: Human refines V-cut panelization, symmetry, and mechanical feel in EasyEDA Pro GUI, applies standard **`Lock`** to anchor parts, and saves.
3. **Step 3 (AI `Lock`-Respecting Re-Layout & Verification)**: AI parses `COMPONENT.locked === true`, **skips locked parts with `0.000 mm` drift**, and re-aligns only unlocked parts. Verify all-pair minimum gap, ratsnest length, 100% preservation of Phase 3 rules, and unrouted PCB DRC `0`; publish updated PNGs (repeat Steps 2–3 as needed).
4. **Step 4 (Human Freeze)**: Human reviews the live board and color ratsnest, then creates `4_preplace/approval.md` to set `Frozen`.

### 6.3 `4_preplace/` Artifact Layout & Andon Triggers
```text
4_preplace/
├── README.md                  # Phase 4 rules & Andon triggers
├── footprint_metrics.json     # Measured outline & origin data for all footprints/pads
├── preplace_plan.json         # Declarative placement (coords, rotation, Hard/Soft, R9 SHA-256)
├── preplace_report.json       # EasyEDA readback, Lock list, all-pair clearance, unrouted DRC 0
├── preplace_full.png          # Full EasyEDA view
├── preplace_ratsnest_sig.png  # GND-hidden, NetClass-color-coded ratsnest
├── preplace_zoom_blocks.png   # Zoomed critical-block views
└── approval.md                # Phase 4 human approval file (human create/append only)
```

**Phase 4 Andon Triggers**: (1) outline, M3, keepout, or connector Pin 1 orientation violation; (2) part collision or non-connection unrouted DRC `> 0`; (3) R9 `[STALE]` or missing Phase 3 rules; (4) broken 2-layer/multi-layer routing channel or infeasible `TOPO`; (5) unapproved copper routing; (6) any human-`Lock`ed part moved by `>= 1 µm`.

---

## R7. Phase 5 (`5_route/`) Two-Stage Baton Handoff Rules (Stage 5A Human Routing → Stage 5B AI Audit & Release)

Phase 5 operates inside a single `5_route/` directory with two explicit gates: **human-led Stage 5A** and **AI-led Stage 5B**.

```mermaid
stateDiagram-v2
    [*] --> Stage5A_HumanRoute: Handoff from Phase 4 Frozen
    Stage5A_HumanRoute --> Stage5A_Synced: Human routing, GND pour & silk done → sync_reducer_pads.mjs
    Stage5A_Synced --> Stage5B_AIAudit: Human declares Stage 5A complete (handoff to AI)
    Stage5B_AIAudit --> Stage5A_HumanRoute: Deterministic gate / Reducer audit / Independent audit FAIL (Andon)
    Stage5B_AIAudit --> Frozen: Independent audit FAIL=0 & release package complete → Human final approval (5_route/approval.md)
```

### 7.1 Stage 5A: Human-Led PCB Routing & Finishing
- **Input**: Phase 4 frozen `.eprj3` (carrying Phase 3's zero-compromise `One Net, One Rule` live DRC rules and human `Lock`s).
- **Actions (Human)**:
  1. Confirm any required local fanout Region Rules (AI may assist).
  2. Route critical nets (differential pairs, high-current trunks, Kelvin, high-impedance) → general signals (0°/45°/90°) → reference GND pours & thermal/stitching vias → Top silkscreen (0° upright, no pad overlap, polarity/Pin 1, board name & revision).
  3. At completion (and at any intermediate checkpoint), run **`sync_reducer_pads.mjs`** (or ask the AI to run it) to batch-sync tapered bridging copper on all `NT*` devices, rebuild pours, and confirm live EasyEDA PCB DRC `0` (`Unrouted = 0`).
  4. **Handoff Declaration**: Human manager declares "Stage 5A complete — proceed to Stage 5B audit."

### 7.2 Stage 5B: AI-Led Completion Review, Independent Audit & Release
Without silently editing copper or parts, the AI executes the following sequence:
1. **Live PCB Snapshot & Manufacturing Exports**:
   - Run and save live EasyEDA Pro PCB DRC (`totalErrors == 0`, `conn == 0`, `nonConn == 0`).
   - Save latest `sync_report.json` from `sync_reducer_pads.mjs`, Gerber ZIP, Drill, BOM, and raw CPL (`.xlsx`) to `5_route/manufacturing/`.
   - Export visual audit PNGs (rendered EasyEDA view, Top copper + silkscreen, Bottom GND pour).
2. **Deterministic Automated Gates (100% PASS Required)**:
   - **`verify_reducer_pads.py`**: Execute all 7 checks (`CHK-01`–`CHK-07`: `0` unbridged opens, `0` BOM leaks, `0` mask/paste openings, Gerber copper present, clean UTF-8 CPL CSV without `NT*` matching BOM 1:1).
   - **Board Deterministic Check Script**: Verify human `Lock` immutability (`0.000 mm`), 45° routing, min via drill (`>= 0.30 mm`), 100% bottom via tenting, L2 jumper lengths (`< 5.0 mm`) & zero intrusion under protection ICs, outline/keepouts, `TOPO`/thermal via rules, and R9 SHA-256 `[FRESH]`.
3. **Separate-Context Independent PCB / DFM Adversarial Audit ([pbp_audit_playbook.md](pbp_audit_playbook.md) §4)**:
   - A clean read-only context directly parses raw Gerber (`.GTL`/`.GBL`/`.GTS`/`.GBS`/`.GTO`/`.GKO`/`.GTP`), `.DRL`, clean CPL, frozen BOM, 4 PNGs, and all `sheet.json` hashes, writing **`PASS` / `PASS WITH NOTES` (`FAIL: 0`) / `FAIL`** to `5_route/pcb_audit.md`.
   - **If `FAIL >= 1`, trigger Andon immediately**: Return to Stage 5A with exact coordinates, net names, and primary evidence (AI never modifies routing unilaterally).
4. **Human Final Review & Manufacturing Freeze**:
   - Once independent audit shows `FAIL: 0` (with any remaining `WARN` items explicitly listed), the human manager creates `5_route/approval.md` to freeze (including the JLCPCB order remark confirming `NT*` bridging copper is an intentional Net-Tie short).

### 7.3 `5_route/` Artifact Layout
```text
5_route/
├── README.md                         # Phase 5 rules, 5A/5B handoff & Andon triggers
├── sync_report.json                  # sync_reducer_pads.mjs execution report
├── reducer_pad_audit.json            # verify_reducer_pads.py report (7/7 PASS)
├── pcb_drc_report.json               # Live EasyEDA PCB DRC (totalErrors = 0)
├── pcb_rules_verification.json       # Deterministic PCB/DFM/SHA-256 verification report
├── pcb_audit.md                      # Separate-context independent PCB/DFM audit (FAIL = 0 required)
├── pcb_rendered_easyeda.png          # EasyEDA rendered board image
├── pcb_top.png                       # Top layer + silkscreen visualization
├── pcb_bottom.png                    # Bottom GND pour + jumper visualization
├── manufacturing/                    # Final JLCPCB order package
│   ├── <board>_gerber.zip            # Gerber & Drill bundle
│   ├── <board>_bom.csv               # Locked BOM (SHA-256 identical to 3_nets/final_bom.csv)
│   ├── <board>_cpl.csv               # NT*-filtered UTF-8 clean CPL CSV (1:1 match with BOM)
│   └── <board>_cpl_raw.xlsx          # Raw EasyEDA CPL export (audit trail)
└── approval.md                       # Phase 5 final human approval file (human create/append only)
```

---

## R8. Two-Class Upstream Rework / Unfreeze Rules

When downstream phases (Phases 3–5) uncover issues requiring changes to a frozen `2_pages/SXX/` (or `3_nets/` / `4_preplace/`), handle them in **2 classes** based on impact. Both classes **must begin with an explicit human Unfreeze declaration recorded in `plan/freeze_ledger.md`**.

| Rework Class | Scope of Change | Required Verification Gates | `approval.md` Handling |
| :--- | :--- | :--- | :--- |
| **Class-A (Lightweight Rework)** | Zero change to electrical connectivity, parts, or values (net renames, notes, wording fixes only) | (1) Log Unfreeze rationale in `freeze_ledger.md`<br>(2) Update `sheet.json` / `README.md`<br>(3) Static check + re-render + PNG visual check + electrical equivalence (netlist match)<br>(4) *(Independent PDF audit may be skipped with diff verification since electrical design is unchanged)* | Preserve prior approval; human appends **`## Rev N Approval (Class-A Rework: ...)`** |
| **Class-B (Full Rework)** | Adding/removing parts or `NT*`, value changes, wiring changes, new pages, or rule/placement basis changes | (1) Log Unfreeze rationale in `freeze_ledger.md`<br>(2) Run the **full verification loop** for that phase (for Phase 2: static check → render → PNG check → **separate-context independent PDF audit** → `README.md` update)<br>(3) Re-integrate and re-verify all `[STALE]` downstream artifacts | Preserve prior approval; human appends **`## Rev N Approval (Class-B Rework: ...)`** |

---

## R9. Cross-Phase Freshness Tracking (SHA-256 Hash Lock / Staleness Detection)

- **MUST (Embed Dependency Hashes)**: Every canonical downstream artifact (`3_nets/net_inventory.json`, `3_nets/net_rules.json`, `3_nets/integrated/project_ref.json`, `4_preplace/preplace_plan.json`, `4_preplace/preplace_report.json`, `5_route/pcb_rules_verification.json`) must automatically record **`source_sheets_sha256` (per-page SHA-256 map)** for all source `2_pages/S*/sheet.json` files.
- **MUST (Auto-Detect `[STALE]` & Block Freeze)**: Verification scripts and independent audits in every phase must recompute on-disk `2_pages/S*/sheet.json` hashes and compare them. Any single mismatch flags **`[STALE]`** and triggers an immediate Andon stop. Freezing a downstream phase while `[STALE]` is strictly prohibited.

---

## R10. Immutable Append-Only `approval.md` & Central `freeze_ledger.md`

- **MUST (Human-Only Authority)**: Only the **human manager** may create or append to any `approval.md` (`2_pages/SXX/approval.md`, `3_nets/approval.md`, `4_preplace/approval.md`, `5_route/approval.md`). AI must never create, edit, or delete them.
- **MUST (Append-Only History)**: On rework re-approval, never delete or overwrite prior approval entries; append `## Rev N Approval` at the end.
- **MUST (Central Ledger)**: Track every page/phase state transition, approval date/revision, Unfreeze event, structural migration, and closure record centrally in each project's `plan/freeze_ledger.md`.
