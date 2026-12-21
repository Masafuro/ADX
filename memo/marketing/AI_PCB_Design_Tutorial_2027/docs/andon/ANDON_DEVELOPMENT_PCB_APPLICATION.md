<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Applying ANDON Development to PCB and Hardware Product Development

- **Version**: v0.5 (Revised 2026-12-04 — incorporates feedback from the `VERSO-4` large mixed-signal board: standardizes **`Schematic Ranking` (strict tie-free priority `#01 -> #N` and Tiered build order)** at G2)
- **Date**: 2026-12-02 (Last revised: 2026-12-04)
- **Foundational Theory**: [ANDON_DEVELOPMENT_FOUNDATION.md](ANDON_DEVELOPMENT_FOUNDATION.md) (ANDON Development: Philosophy, Concept, and Foundational Theory)
- **Reference Implementation & Records**:
  - Current PBP standard v3.0: [pbp/README.md](pbp/README.md) / Naming convention canonical spec: [pbp/pbp_naming_convention.md](pbp/pbp_naming_convention.md)
  - `CORE-U_v3` 8-phase completion record: `freeze_ledger.md` / `phase5_route_retrospective.md` (ADX internal repository records)
  - Next validation target: `Prototype_CARD` concept specification (`concept.md`, ADX internal repository)

---

## 1. Why Hardware Product Development Became the Cradle of ANDON Development

Printed circuit board (PCB / PCBA) development is one of the most unforgiving domains for AI agents:

- **Physical irreversibility**: Once a board goes to fab, a single misrouted trace or misread pin translates immediately into a respin (time and cost loss), board damage, or a safety hazard.
- **Simultaneous collision of heterogeneous constraints**: Electrical behavior (ratings, transients, noise), 2D continuous geometry (routing, vias, clearances), mechanics (outline, screw pads, keepouts), thermals, manufacturing tolerances (DFM/DFA), and end-user experience (silkscreen, miswiring prevention) all interact on a single board.

Across three sandbox generations of `CORE-U`, the ADX project progressively decomposed this challenge:

| Generation | Validation Project | Challenge and Discovery |
| :-: | :--- | :--- |
| **v1** | `SANDBOX/ADX/CORE-U` | Attempted end-to-end single-shot AI design -> the search space stayed too open and diverged into broken local optima. **Proved that AI collapses unless the space is bounded.** |
| **v2** | `SANDBOX/ADX/CORE-U_v2` | Established **PBP (one page per 3M Parent Component)**, independent PDF audits, and collaborative Pre-Place -> Phases 1-4 stabilized dramatically. Meanwhile, mixing trunk and branch traces on the same net and the limits of full-board 2D AI routing stood out. |
| **v3** | `SANDBOX/ADX/CORE-U_v3` | Deployed `ADX Reducer Pad` board-wide, continuous autonomous Phase 2 generation with batch review, naming convention `v1.3`, **strict Net Ranking + micro-batch collaborative routing + complexity Semantic Andon**, and separated `6_finish` (copper lock) -> `7_silk` -> `8_UX` to reach JLCPCB PCBA order readiness. |
| **Synthesis** | **This Document (ANDON Applied)** | Reframed what began as "PBP (a schematic method)" into a unified end-to-end execution framework: **ANDON Development**, compressing the anomaly sensor into bounded compartments from `Prototype_CARD` onward across all ADX boards. |

---

## 2. Deduced from First Principles: Seven Core Hardware Practices

Applying the **Bounded Compartment Principle (Linguistic Focusing Device)** to PCB development lets all seven practices proven in `CORE-U_v2` and `CORE-U_v3` emerge as necessary consequences of one principle.

### 2.1 (1) Pre-Built Parts Shelf (Closed-World Primary Data Foundation)
- **Bounded compartment**: Before schematic capture begins, close candidate parts into a verified **parts shelf** consisting of `parts.sqlite` (pinouts, footprints, LCSC part numbers, price, stock) and the complete set of **original manufacturer datasheet PDFs**.
- **Anomaly sensor triggered**: Mixing part discovery into schematic design invites guesswork and hallucinations. Locking the shelf upfront lets both the builder AI and the independent auditor AI pinpoint even subtle mismatches between **"original datasheet PDF vs. schematic wiring and absolute maximum ratings."**

### 2.2 (2) PBP (Page-by-Page), the 3M Parent Rule, and `Schematic Ranking`
- **Bounded compartment**: Every component with `pin_count >= 3` is defined as a **3M Parent Component (pin_count >= 3)**. Mechanically split the schematic using the strict rule: **1 parent component instance = 1 schematic page (+ its associated 2-pin passives only).** Do not merge or waive pages to compress page count, even on large designs.
- **`Schematic Ranking` (strict G2 build order — the schematic counterpart to G5 `Net Ranking`)**:
  - Page numbers (`S01`-`SNN`) stay fixed as permanent addresses per functional block (Zone), while the **actual review, design, drawing, and audit execution order is locked at G2 entry as a strict tie-free sequence `#01 -> #N` (`Schematic Ranking`) plus Tiers (e.g., `Tier S / A / B / C`).**
  - **Five ranking criteria**:
    1. **Downstream design leverage**: Power rails, voltage references, isolation boundaries, ADC/DAC input ranges, and MCU pin assignments—pages whose changes cascade across other sheets—go first.
    2. **Physical, safety, and datasheet risk**: High-voltage, high-current, isolated polarity, micro-leakage, or complex datasheet parts go ahead of simple blocks.
    3. **Template-first for symmetric/replicated blocks**: Lock CH1 before fanning out to CH2, or driver #1 before #2-#N, preventing duplicated rework.
    4. **Inter-page interface density**: Prioritize pages with high NetPort counts, wide high-speed buses, or heavy `NT*` usage.
    5. **Swap/topology blast radius**: Finishing datasheet pin-level verification, operating-point checks, and parts alignment in `Tier S` first drives downstream drawing rework down toward zero.
  - **Operating rule**: Process top-down by Tier: **original PDF pin/operating-point review -> shelf alignment for needed 2-pin passives -> `sheet.json` generation -> static validation -> EasyEDA drawing -> independent PDF audit.** Register any tweaked 2-pin passives (R/C/L, test pads) properly in `parts.sqlite` (with PDF and probe checks) as upper Tiers finalize, then freeze at G3 entry.
- **Anomaly sensor triggered**:
  - Every sheet fits on a single static A4 image (1-10 parts), maximizing both human and AI sensitivity to wiring mistakes, missing protection, and bad component values.
  - The parent-page count per block acts as an early upstream Andon gauge: "Is this circuit growing too complex? Should we integrate into an IC or simplify?"
  - With `Schematic Ranking`, **the riskiest, highest-leverage parts face original PDF quarantine first**, catching polarity conflicts, reference range mismatches, and negative-voltage leakage *before a single page is drawn*.

### 2.3 (3) Semantic Naming Convention (`[<Tag>_]<Prefix><PP><EE>`) — Turning Designators into a Lens
Traditional 100-series numbering (e.g., `C105`, `NT102`) hides which functional block a part belongs to and whether placing it away from its pin breaks the circuit, dulling anomaly sensitivity in layout and routing dumps. Following [pbp/pbp_naming_convention.md](pbp/pbp_naming_convention.md), we apply a naming convention from G1 that **encodes both compartment and physical constraint directly into the reference designator.**

- **Canonical format and four rules**:
  ```text
  [<Tag>_]<Prefix><PP><EE>
  ```
  1. **1:1 Page-Compartment Mapping (`<PP>`)**: Embed the owning 3M parent page number `S01`-`S99` into the two-digit `<PP>` field (board-wide mechanical items such as mounting holes and fiducials reserve `PP = 00`: `MH0001`, `FID0001`).
  2. **No Implicit Meaning in `<EE>`**: Use pure sequential numbers (`01..99`) within each page and `<Prefix>`. Do not assign semantic ranges like "`01-09` for bypass caps." **The sole exception:** each page's 3M Parent Component is always untagged with `EE = 01` (e.g., `U0101`, `J0601`, `CN1001`, `LED1101`).
  3. **Prefix Tag + 4-Digit Numeric Suffix**: Because trailing suffixes collide with EDA auto-numbering and JLCPCB parsers, constraint badge `<Tag>_` always goes at the front and the string ends with `<PP><EE>`. The tag-stripped base `<Prefix><PP><EE>` must also be **unique across the entire board** (e.g., `N_C0101`, `N_C0102`, `C0103`).
  4. **Minimal Tag Discipline (Signal-to-Noise)**: To keep warning badges from diluting, official tags are strictly limited to **two tags (plus untagged)** covering constraints where misplacement directly harms function or reliability. Target keeping **`N_` + `K_` within 20-35% of total parts.**

| Tag | Meaning | Mandatory PCB Placement / Routing Rule | Typical Parts |
| :---: | :--- | :--- | :--- |
| *(none)* | Normal | Place naturally inside owning page `S<PP>`'s functional zone. | 3M Parent Components, pull-up/down resistors, general dividers, normal `NT*` taps |
| **`N_`** | **Near (adjacent placement)** | Place immediately adjacent to the target pin of the owning parent (guideline: `<= 1-3 mm`) as highest priority. | Power bypass/LDO stabilizing MLCCs, ESD clamp MLCCs, primary surge TVS, fine-pin breakout `N_NT*` |
| **`K_`** | **Kelvin (4-wire Kelvin)** | Tap symmetrically from the inner edges of a high-current shunt pad without sharing any high-current path. | Current-sense shunt Kelvin taps (`K_NT0801`, `K_NT0802`) |

- **Interface contracts with folders, nets, and manufacturing data**:
  - **Page folder names**: `S<PP>_<function_or_IC_name>` (do not embed part designators in folder names to keep coupling loose).
  - **Net names**: Because nets cross pages, keep physical/functional names (e.g., `USB_POW_VBUS`, `MCU_LED_PWM`) without page numbers.
  - **Fab data and silkscreen**: Proven compatible with BOM, CPL, and EasyEDA (underscores + alphanumerics only). At G8 silkscreen, split parts into **Hero (e.g., top ~16 user-facing labels) and Assembly (relegated to assembly drawing)**, while **never altering the Designator string itself** so 1:1 parity with BOM/CPL remains intact.
  - **Machine-checkable regex contracts**:
    - All parts: `^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$`
    - Reducer Pad detection: `^(?:[A-Z]_)?NT\d{4}$` (BOM leak checks catch `N_NT*` and `K_NT*` without gaps)
- **Anomaly sensor triggered**: In any PCB view or JSON dump, every designator broadcasts its owning compartment and physical constraint—so **"why is `N_C0701` sitting 6 mm away from `U0701`?"** or **"why is `K_NT0801` merging onto the high-current trace?"** fires within one second for both human and AI.

### 2.4 (4) Enforcing `One Net, One Rule` via `ADX Reducer Pad`
- **Bounded compartment**: In conventional EDA flows, thick high-current trunks and thin branch traces share the same net, spawning `Constraint Region` exceptions that blur both automated checks and anomaly sensing. Inserting a BOM-excluded transition pad—**`ADX Reducer Pad` (`NT*`)**—physically and logically separates trunk and branch nets, producing a clean space with **1 net = 1 rule (zero exceptions, 0 Constraint Regions).**
- **Anomaly sensor triggered**: Ambiguity over "is it okay to neck down here as an exception?" disappears. Deviations in trace width, clearance, or pad exit geometry stand out sharply.

### 2.5 (5) Macro Gates, Micro Gates, Freshness Tracking, and Independent Audits
- **Bounded compartment**: Separate phases with **Macro Gates** (folder isolation, human-signed `approval.md`, and central `freeze_ledger.md`), and separate work inside each phase with **Micro Gates** (per-page static validation + independent PDF audit; per-batch DRC 0 + PNG review). Monitor artifact freshness with SHA-256 hashes (R9).
- **Anomaly sensor triggered**: Concerns stay strictly separated ("schematics only," "placement only"), while an isolated read-only auditor AI blocks builder confirmation bias. When an upstream cause appears, `[STALE]` flags enumerate every impacted artifact so controlled backtracking stays safe.

### 2.6 (6) Separating Electrical Priority (G3 Tier) from `Net Ranking` (G5 Build Order) + Micro-Batch Collaborative Routing
- **Bounded compartment (a breakthrough as a Linguistic Focusing Device)**: Explicitly split net priority into **coordinate-free electrical importance (G3: `Priority Tier`, guiding G4 placement)** and **spatial routing sequence finalized after G4 Lock (G5: strict tie-free `#01 -> #N`).** In G5, the **AI pre-routes tiny batches of 3-5 nets** strictly in order, and **the human tweaks spatial geometry and aesthetics in the GUI** using high-contrast PNGs that spotlight only the active nets.
- **Proven paradigm shift (`v2` -> `v3`)**:
  - At the end of `CORE-U_v2` (PBP v3.0), the team concluded that 2D continuous routing could not be entrusted to an LLM and should be done entirely by humans.
  - In `CORE-U_v3`, the underlying model did not become a dedicated autorouter. Simply giving it a **Linguistic Focusing Device (lens)**—**`One Net, One Rule` (zero width/exception ambiguity) + `Net Ranking` (zero ordering ambiguity) + micro-batches and high-contrast PNGs (visual noise removal)**—transformed performance.
  - Because candidate anomalies collapsed to **"bends, via count, gaps, and keepout intrusion for these exact 3-5 nets,"** the AI routed cleanly one net at a time and pulled its own Andon cord whenever local complexity spiked.
- **Anomaly sensor triggered (recorded complexity Andons)**:
  - Both complexity Andon stops in `CORE-U_v3` (`#39 MCU_USB_TX`, `#42 MCU_LED_PWM`) resolved cleanly once an upstream net's via shifted by just 0.6-1.4 mm.

### 2.7 (7) Five-Way Split After Placement: Routing, Electrical Finish, Total Copper Finish, UX/Silk, and Binary Audit
- **Bounded compartment**: Never lump everything after routing into a single "finish" phase. Split it cleanly into five concerns:
  1. **Signal Routing (G5)**: Focus solely on non-GND topology and routing cleanliness.
  2. **Electrical Finish (G6: `Electrical Finish`)**: Keep **Top GND pour OFF (X-ray view)** while completing the Bottom reference GND pour, dedicated vias for every SMD GND pad, coplanar GND guards, and `NT*` re-sync—locking **100% connectivity and Total DRC `0`.**
  3. **Total Copper Finish (G7: `Total Copper Finish`)**: On top of the proven-connected base, finalize **physical, thermal, EMC, and mechanical copper quality**—Top GND pour inclusion/exclusion zones, perimeter/guard stitching via arrays, thermal copper/vias for heat sources, removal of dead islands and slivers, top/bottom copper balance, and final `NT*` sync—locking **`copper_lock_sha256`.**
  4. **UX & Silkscreen Finish (G8: `UX, Silk & Docs`)**: Under a hard copper lock (zero copper movement, not even 1 µm), focus 100% on multi-angle UX review (end-user and FW developer perspective), silkscreen layout, and user documentation.
  5. **Manufacturing Export & Independent Binary Audit (G9: `Release & Binary Audit`)**: Run Deterministic Gates and an independent read-only audit against raw Gerber, Drill, BOM, and CPL binaries, then freeze the fab package.
- **Anomaly sensor triggered**: Splitting electrical connectivity (G6) from thermal/EMC/mechanical copper quality (G7) lets G6 spotlight unrouted pads, shared vias, and return-path splits cleanly, while G7 focuses on stitching density, antenna-like pour edges, sliver intrusion, and thermal spreading. With copper locked, G8 activates full sensitivity to **first-time miswiring risk and silkscreen readability.**

---

## 3. Standard End-to-End Gate Map (Hardware ANDON Pipeline v0.5)

Combining lessons built iteratively in `CORE-U_v3`, the G6 vs. G7 copper-finish split clarified on `Prototype_CARD`, and **`Schematic Ranking` (`#01 -> #N`)** extracted from `VERSO-4`, the standard end-to-end Gate pipeline (G0-G9 plus post-fab G10) runs on one continuous rail from day one:

```mermaid
flowchart LR
    G0["G0: Concept & Parts Shelf\nSpec, standards, env, shelf"]
    G1["G1: Architecture & Naming\nContracts, page split, naming, NT"]
    G2["G2: Ranked PBP Schematic\nSchematic Ranking, Tier build, PDF audit"]
    G3["G3: Net, Rules & BOM\n1Net1Rule, pad-width audit, Tier, BOM"]
    G4["G4: Pre-Place\nMechanical lock, AI draft & human Lock"]
    G5["G5: Ranked Signal Route\nStrict Net Ranking, micro-batch, Andon"]
    G6["G6: Electrical Finish\nBottom GND, dedicated vias, Total DRC 0"]
    G7["G7: Total Copper Finish\nTop pour, stitch vias, thermal/EMC, hash"]
    G8["G8: UX, Silk & Docs\nUX review, silkscreen, guides"]
    G9["G9: Release & Binary Audit\nFab export, binary audit, freeze pack"]
    G10["G10: Bring-Up (Post-Fab)\nInspection, lab test, next-rev feedback"]

    G0 --> G1 --> G2 --> G3 --> G4 --> G5 --> G6 --> G7 --> G8 --> G9 -.-> G10
```

### 3.1 Bounded Compartments, Andons, and Locks per Gate

| Gate | Folder | Bounded Compartment | Core Tactic / Micro Gate | Typical Semantic Andon | Lock at Gate Exit | Independent Audit |
| :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| **G0** | `0_concept/` *(or root)* | Concept, applicable standards, verified parts shelf | `concept.md`, applicable specs (8858 / BUS-v5.0, etc.), `parts.sqlite` + primary PDFs, MCP connectivity | Missing stock/rating mismatch, spec conflicts | Spec, parts shelf, preflight `approval.md` | — |
| **G1** | `1_architecture/` | System architecture, page split, naming, `NT*` contract | 3M Parent manifest, **apply `v1.3` naming convention from day one**, NetPort contracts, initial `NT*` map | Exploding parent-page count (simplify/IC-ize?), mixed power/signal ownership | Architecture contract & manifest `approval.md` | — |
| **G2** | `2_pages/` | 1 parent component = 1 page (static A4 image) | **Lock `Schematic Ranking` (`#01 -> #N` + Tiers)** -> build top-down (PDF check -> static check -> draw -> Netlist/DRC/BOM -> per-page PDF audit) -> batch human review | Second rework pass on same page, PDF rating/polarity/pin conflict, Tier S topology flaw, contract drift, `NT*` BOM leak | `schematic_ranking.md`, all-page `sheet.json` SHA-256 & `approval.md` | **Yes (per-page PDF)** |
| **G3** | `3_nets/` | Unified netlist, rules, Priority Tier, BOM | Inject `One Net, One Rule`, **full pad-width vs. net-width pre-audit (catch missing `NT*`)**, electrical Priority Tier, BOM check, cross-page audit | Compromise trace widths, Constraint Region requests, BOM mismatch, port mismatch | Frozen BOM, `net_rules.json`, `pad_width_audit.json`, `approval.md` | **Yes (cross-page & BOM)** |
| **G4** | `4_preplace/` | Wire-free 2D mechanics & placement space | Lock outline/keepouts, G3-Tier AI draft <-> human GUI `Lock`, re-align unlocked parts, GND-hidden ratsnest PNG | Connector/keepout interference, `N_`/`K_` distance violation, top-Tier ratsnest tangles | Hard-locked coordinates & `approval.md` | — |
| **G5** | `5_route/` | Non-GND nets in batches of 3-5 by strict rank | **Tie-free Net Ranking (`#01 -> #N`)** from locked G4 coords, AI micro-batch <-> human GUI tweak, high-contrast PNG, `NT*` sync | **Complexity Andon** (excess vias, awkward detours, tight squeezes, keepout intrusion) | 100% non-GND connected, non-Conn DRC 0, `approval.md` | — |
| **G6** | `6_finish/` | **Electrical Finish** (connectivity, return path, Top pour OFF X-ray) | Bottom reference GND pour, dedicated SMD GND vias, coplanar GND guards, primary thermal vias, `NT*` re-sync, **Total DRC 0** | Unrouted items, shared cap vias, split L2 return, sub-minimum via drill | **100% net connectivity, Total DRC 0**, `approval.md` | — |
| **G7** | `7_total_finish/` | **Total Copper Finish** (physical, thermal, EMC, balance) | Top GND pour (keep-in/keep-out), through-board stitching via array (`5-10 mm` guideline), thermal spreading, dead-island/sliver removal, final `NT*` sync | Sparse/uneven stitching vias, antenna-like Top pour edges, slivers near perfboard/high-Z pins, copper imbalance | **`copper_lock_sha256`**, Total DRC 0, `approval.md` | — |
| **G8** | `8_ux_silk/` | Appearance & UX under locked copper | **Lead with multi-angle UX review** (unboxing, readability, miswiring prevention, FW dev UX) -> Hero/Asm split -> Top/Bottom silkscreen -> user/dev guides | First-time misread risk, ambiguous polarity/pin labels, silk-on-pad/via, poor readability, copper hash drift | UX-verified silk, docs, matching copper hash `approval.md` | — |
| **G9** | `9_release/` | Raw fab binaries (Gerber/Drill/BOM/CPL) | Export fab files, `verify_reducer_pads.py`, quantitative fab gates, **independent read-only binary/DFM audit** -> lock `release_jlcpcb/` | Copper hash mismatch, unbridged `NT*` / mask opening / CPL leak, Gerber visual flaw, audit `FAIL` | Order pack + `.epro` + `SHA256SUMS.txt` + Waiver log `approval.md` | **Yes (binary/DFM)** |
| **G10** | `10_bringup/` *(post-fab)* | Real hardware & measurements | Incoming visual check, power-on check, functional/thermal/comms testing, field UX retrospective | Lab result vs. design calculation gap, assembly/bring-up friction | Bring-up report & feedback to next rev/standard | — |

> [!NOTE]
> **Vendor-specific markings (order numbers, 2D barcodes, etc.) are intentionally not hardcoded into this standard.**  
> Keep generic silkscreen clean through G8 with reserved flat space as needed, and handle vendor markings strictly during G9 fab-specific export. Refer to current vendor-specific specs when exporting:
> - JLCPCB Order Number specification (`Remove Order Number` / `JLCJLCJLCJLC`)
> - JLCPCB `Mark on PCB` specification (2D barcode / serial numbering)

### 3.2 Six Structural Improvements from `CORE-U_v3`, `Prototype_CARD`, and `VERSO-4`

1. **Two-stage copper finish split: G6 (Electrical) vs. G7 (Physical/Thermal/EMC Total Copper)** *(new in v0.4)*
   - Inspect 100% connectivity, dedicated vias, return paths, and Total DRC 0 with Top pour OFF in G6; then refine Top pour zones, stitching vias, thermals, copper balance, and sliver removal as a separate compartment in G7 before locking the copper hash.
2. **Consolidating G8 (UX & Silk) -> G9 (Release & Final Independent Audit)**
   - In `CORE-U_v3`, `7_silk` ran audit/export before `8_UX` revised silkscreen and re-exported. Folding UX review directly into G8 lets G9 audit and freeze the true final product in a single pass. (If G9 flags a UX/silk issue, backtrack lightly to G8 with the copper lock untouched.)
3. **Applying Naming Convention `v1.3` from G1**
   - Eliminate mid-project mass renaming by enforcing `[<Tag>_]<Prefix><PP><EE>` from the initial G1 manifest.
4. **Full Pad-Width vs. Net-Width Pre-Audit (G3) + Separating G3 Electrical Tier from G5 Spatial Order**
   - Prevent the `CORE-U_v3` `v1.2` backtrack (wide trunk hitting a narrow pad) via `pad_width_audit.json` in G3, while separating coordinate-free Priority Tiers (G3) from locked spatial routing order `#01 -> #N` (G5).
5. **Separating Shared Tooling from Board-Specific Declarations**
   - Split the 40+ mixed scripts in `CORE-U_v3/scripts/` into (a) a shared generic validation/utility layer (static checks, 8858 keepouts, copper hash, Reducer Pad sync/verify, binary checks) and (b) a thin board-specific data/batch layer to slash startup overhead on future boards.
6. **Standardizing `Schematic Ranking` (`#01 -> #N` + Tiers) at G2** *(new in v0.5)*
   - Mirror G5's `Net Ranking` at G2: keep fixed page addresses (`S01..SNN`) separate from a strict execution order (`#01 -> #N`) and Tiers (`Tier S / A / B / C`). Auditing top-leverage, high-risk parts against primary PDFs first eliminates cascading part swaps on large mixed-signal boards.

---

## 4. Andon Response & Upstream Backtracking Matrix

When an AI pulls the Andon cord on the floor, use this matrix to diagnose **which Gate holds the root cause**:

| Anomaly / Discomfort Observed | Root-Cause Location | Human Diagnosis & Action | Field Example |
| :--- | :--- | :--- | :--- |
| One net suddenly detours, adds vias, or squeezes tightly | **Current Gate / local space** | Tweak an upper-priority via or margin in the GUI, reload coordinates, and continue. | `CORE-U_v3` `#39 MCU_USB_TX`, `#42 MCU_LED_PWM` (0.6-1.4 mm shift solved cleanly) |
| Top-Tier PDF review uncovers polarity conflict, reference range error, or micro-leakage | **G1 / G2 entry (Tier S rough design)** | Swap parts, fix topology, and add shelf passives in `Schematic Ranking` Tier S with zero drawing rework. | `VERSO-4` (`F0505S` polarity conflict, `MS9280` reference range, `AO3400A` negative-current leakage) |
| Multiple nets remain hopelessly tangled or `N_` distance cannot be met | **G4 (Placement)** | Backtrack to G4 to adjust part placement, rotation, or block allocation, then re-route G5. | Relocating floating decoupling caps or rotating blocks |
| Trunk width cannot enter a pad exit, or an exception rule is requested | **G1 / G2 / G3 (Structure / `NT*`)** | Unfreeze G1-G3, insert `NT*` or split the net, and re-pass with equivalence checks. | `CORE-U_v3` `v1.1` (`3V3` `NT*`), `v1.2` (4 `NT*` pads -> 0 Constraint Regions) |
| Naming or structure impairs human or AI comprehension | **G1 (Convention / Structure)** | Unfreeze G1 for a 1:1 bijective refactor and prove electrical and coordinate equivalence mechanically. | `CORE-U_v3` `v1.3` (renamed all 74 parts; 6/6 equivalence checks PASS) |
| Audit flags a minor deviation that is physically/electrically safe and justified | **Intentional tradeoff** | Do not mask it with a downstream patch. Record a quantitative **official Waiver** in `approval.md` and pass. | `CORE-U_v3` `PCB-AUD-06` (official Waiver for low-speed/DC L2 jumper) |

---

## 5. Tailoring Profiles by Board Scale and Complexity

To apply one framework consistently from dense PCBA boards like `CORE-U` down to perfboards like `Prototype_CARD` and simple power/sensor boards, keep the **G0-G9 Gate backbone uniform** while tailoring each Gate's depth and explicitly documenting `N/A` items.

| Profile | Typical Targets | G1-G2 (Schematic / PBP) | G3 (Nets / `NT*`) | G4-G5 (Place / Route) | G6-G9 (Finish / UX / Audit) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Full PCBA** | `CORE-U`, `CORE-A`, `VERSO-4`, complex comms boards | Full PBP (multi-page, **`Schematic Ranking` `#01 -> #N` Tiered build**, per-page PDF audit) | Full `One Net, One Rule`, `NT*`, 3-way BOM, cross-page audit | Full collaborative Pre-Place, full ranked micro-batch routing | G6 electrical -> G7 dual-side pour/stitch copper lock -> G8 UX silk -> G9 3-point PCBA binary audit |
| **Light CARD** | Simple power cards, small active prototype cards | Compact PBP (1 to a few pages, PDF audit) | Minimal NetClasses, BOM lock | Mechanical lock + lightweight ranked routing (a few batches) | G6 electrical -> G7 active-zone pour/thermal/stitch lock -> G8 UX silk -> G9 independent audit |
| **Passive / Bare Board** | Pure perfboard `Prototype_CARD`, breakouts | 1-2 pages (connectors/breakouts; PDF audit focused on pinout and BUS compliance) | `ADX-BUS-SPEC-v5.0` compliance, `5VBUS` width rule, 0-line BOM (reference only) | **Mechanical lock & parametric grid/keepout verification lead the stage** | G6 electrical -> G7 thermal/EMC/copper balance lock -> G8 UX/silk -> G9 Gerber/ENIG independent audit |

> [!IMPORTANT]
> **Non-negotiable backbone across every profile**:
> 1. Every Gate (G0-G9) remains present; record `N/A` items explicitly instead of silently skipping them.
> 2. Preserve immediate Semantic Andon stops, human line response, and controlled upstream backtracking.
> 3. Keep `G6` (electrical DRC 0) separated from `G7` (thermal/EMC/balance + `copper_lock_sha256`), isolating electrical, physical, and UX layers.
> 4. Always execute `G9` independent read-only audit (primary specs vs. raw fab binaries) plus final human sign-off.

---

## 6. Relationship to Existing Standards (`pbp/`) and Next Steps for `Prototype_CARD`

### 6.1 Positioning Alongside Existing `pbp/` v3.0
- The existing [pbp/](pbp/README.md) (v3.0) package provides battle-tested **schematic-phase tactics (PBP) and field rules** (`pbp_rules.md`, `pbp_audit_playbook.md`, `pbp_easyeda_guide.md`, `pbp_naming_convention.md`).
- Over time, these documents organize cleanly under ANDON Development as a coherent hierarchy: **ANDON Development (overall framework) > PBP (G2 schematic tactic) / Ranked Micro-Batch Routing (G5 routing tactic) / Two-Stage Copper Finish (G6-G7 tactic) / Copper-Locked UX & Silk (G8-G9 tactic).**

### 6.2 Validation Plan on `Prototype_CARD` (Sandbox)
Using the `Prototype_CARD` concept specification (`concept.md`) as the starting point, run the first end-to-end validation of the unified v0.5 framework in three steps:

1. **Review and align on both documents**: Confirm agreement on the ANDON Development theory and the G0-G9 hardware pipeline (especially the G6/G7 split, G8/G9 order, and tailoring profiles).
2. **Lock `Prototype_CARD` spec and profile (G0)**: Migrate from legacy `v0` (`8854 + ADX-BUS-SPEC-v4.2`) to `8858 + ADX-BUS-SPEC-v5.0`, and decide whether to validate as a `Passive / Bare Board` or as a `Light CARD` with minimal active circuitry to exercise all seven core practices.
3. **Run G0 -> G9 straight through**: Complete the board on the standard Gate rail from day one with no retrofitted rules, evaluate Semantic Andon effectiveness and script factorization opportunities, and feed findings back into the canonical repository standard.
