# ANDON Development for AI-Assisted PCB Design — Cheat Sheet

A compact, copy-pasteable workflow for building PCBs with an AI agent + EasyEDA Pro (MCP) while keeping **your own design intent** in every corner of the board.

> **Core Idea:** AI is fast, but its attention dilutes when too many concerns collide at once.  
> Divide the work into **small, single-concern Gates** — and give the AI permission to **stop and call you (pull the Andon cord)** whenever something feels awkward, complex, or contradictory, instead of brute-forcing a patch.

---

## 1. Golden Rules (Give These to the AI)

1. **Stop, don't brute-force.**  
   If a fix enters a 2nd round, routing gets suddenly tangled, a rule needs an exception, or a datasheet contradicts an assumption — **pause immediately**, report the observed facts and options, and wait for the human.
2. **Never silently rewrite upstream decisions.**  
   Fix root causes at the gate where they belong (e.g. move parts in `G4` instead of forcing spaghetti routes in `G5`).
3. **Close the context.**  
   Verify parts against real **manufacturer datasheet PDFs** before drawing schematics. Do not mix part hunting with schematic capture.
4. **One Gate, one concern.**  
   Once a gate passes human review, treat its output as **locked** while working on the next gate (especially copper lock before silkscreen/UX work in `G8`).
5. **Show your work clearly.**  
   Pause at each gate with a concise summary and clean visual artifacts (schematic PDF/image, 2D top/bottom, high-contrast batch PNG, DRC/ERC report, 3D view).

---

## 2. The Gate Rail (`G0` → `G9`, plus `G10` After Manufacturing)

Use the full rail for complex multi-sheet PCBA boards, or keep it lightweight for simple 1–2 layer boards (every gate stays as a clear checkpoint, even if some take only minutes).

| Gate | Focus | What Must Be Ready (Exit Check) | Pull Andon If... |
| :---: | :--- | :--- | :--- |
| **G0** | **Concept & Parts Shelf** | Vision, open design choices resolved, key specs locked, verified parts list + datasheet PDFs, EasyEDA MCP connected. | Missing/unverified part ratings, conflicting requirements. |
| **G1** | **Architecture & Naming** | Functional block split (1 primary `>=3-pin` part per sheet), netport interface list, naming convention applied from day one. | Sheet count balloons (simplify/merge with an IC?), fuzzy power/signal boundaries. |
| **G2** | **Ranked PBP Schematic** | Sheet priority ranked (`#01 → #N`, highest risk/impact first). Draw sheet by sheet, check pin-by-pin vs datasheet, run ERC, **human reviews real schematic in EasyEDA Pro**. | Pin/polarity/voltage mismatch, 2nd-round rework on the same sheet, messy crossing blocks. |
| **G3** | **Net Rules & BOM** | Set trace widths and clearances, check pad-width vs trace-width (`0 Ω` resistor or optional net-tie only if needed), electrical priority tiers, BOM frozen. | Compromise widths needed, unexplained constraint hacks, BOM/netlist mismatch. |
| **G4** | **Pre-Place (2D Layout)** | Board outline, mounting holes, connectors, key LEDs/keepouts locked in EasyEDA Pro. Draft placement ⇄ **human GUI `Lock`**. Check `N_`/`K_` distances and ratsnest crossings. | Mechanical interference, `N_` bypass cap too far from pin, tangled ratsnest. |
| **G5** | **Signal Route** | Non-GND nets routed in strict priority order (`#01 → #N`) in **small batches (3–5 nets)**. Inspect high-contrast highlight PNG per batch + minor GUI tweaks. | Sudden detours, excessive vias, tight squeezes, sanctuary/keepout intrusion. |
| **G6** | **Electrical Finish** | Bottom reference GND pour (**before** Top GND pour so vias stay easy to audit), dedicated GND vias for SMD pads, optional net-tie sync, **Total DRC = 0**. | Unconnected pads, shared bypass vias, split return path, rule waivers unexplained. |
| **G7** | **Total Copper Finish** | Top GND pour + keepouts, perimeter/guard stitching vias, thermal copper where needed, remove isolated islands/slivers, **lock copper**. | Missing stitching vias, sliver copper entering fine pins, unbalanced copper. |
| **G8** | **UX, Silk & Docs** | With **copper 100% locked**: user-facing pin labels, polarity marks, artwork/silkscreen, version/dev markings, **EasyEDA 3D visual check**. | Ambiguous polarity/pin labels, silkscreen overlapping pads/vias, unreadable font, copper changed. |
| **G9** | **Release & Audit** | Export Gerber, Drill, BOM, CPL. Confirm any optional net-ties are excluded from BOM/CPL, visually verify Gerber/preview before ordering. | Copper mismatch, missing drill/mask opening, stray parts in BOM/CPL, visual defect. |
| **G10** | **Bring-Up** *(Post-Fab)* | Incoming visual check, power-on / current check, functional tests, notes for the next revision. | Reality diverges from design assumptions or assembly feels awkward. |

---

## 3. Compact Naming Convention (Optional, Recommended)

```text
[<Tag>_]<Prefix><PP><EE>
```

- **`<PP>`**: 2-digit sheet/block number (`01`..`99`; `00` for board-wide `MH0001`, `FID0001`).
- **`<EE>`**: Sequential item number inside that sheet (`01` reserved for the untagged primary component, e.g. `U0101`, `J0201`).
- **Two constraint tags only** (keep tags under ~20–35% of parts so warnings stay meaningful):
  - **`N_`** — *Near*: place tightly next to its parent IC pin (bypass caps, ESD clamps, TVS; target `<= 1–3 mm`).
  - **`K_`** — *Kelvin*: route as a dedicated 4-wire sense tap without sharing high-current copper.
- **Uniqueness**: Base name `<Prefix><PP><EE>` (ignoring `<Tag>_`) must be unique across the whole board.

---

## 4. `One Net, One Rule` (Optional — Advanced Boards)

On high-current or complex PCBA boards, avoid mixing thick power trunks and thin signal branches on the same net with messy exception regions. Separate them with a **`0 Ω` resistor** or a BOM-excluded **net-tie (`NT*`)** so every net obeys one clean width and clearance rule.

> **For simple 1–2 layer tutorial boards:** skip custom net-ties — a single sensible trace width (or a plain `0 Ω` resistor where separation actually matters) is simpler and easier to reproduce.

---

## 5. Tailoring for Small / Tutorial Boards (Light Profile)

- You do **not** need heavy bureaucracy or separate folders for a 1–2 layer hobby board.
- Keep `G0 → G9` as your **stop-and-check cadence**, especially the two irreversible stops:
  - **Stop A (`G2` → `G3`)**: Review the real schematic in EasyEDA Pro *before* laying out the PCB.
  - **Stop B (`G8` → `G9`)**: Review silkscreen, clearances, DRC `0/0/0`, and 3D view *before* exporting Gerbers.
- `G6` and `G7` can be done back-to-back in one short pass on simple boards — just keep the habit of confirming all GND connections before pouring Top copper.

---

## 6. Paste-Ready Starter Prompt (Start of `G0`)

```text
We will design a PCB in EasyEDA Pro using the ANDON Development workflow (G0 -> G9, Light profile).

Rules:
- Work one Gate at a time. Pause at each Gate exit with a concise summary and wait for my approval before moving on.
- Never silently brute-force fixes or rewrite upstream decisions. If you hit ambiguity, repeated rework (2nd pass), sudden routing complexity, or datasheet conflicts, pull the Andon cord: STOP, report facts + options, and ask me.
- Do not fabricate specs or pinouts; verify against real datasheets/tool data.
- Keep copper 100% locked once we enter G8 (UX & Silkscreen).

Start at G0:
1. Confirm connectivity to EasyEDA Pro MCP.
2. Review my initial concept below and list the open design decisions / trade-offs we should resolve before locking G0.

Initial concept:
<PASTE YOUR BOARD CONCEPT HERE>
```
