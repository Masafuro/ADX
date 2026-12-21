<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# ADX PBP Component Reference Naming Convention v1.0 (PBP v3.1 Standard)

- **Version**: **v1.0 (Approved — 2026-12-02)** (codified from `CORE-U_v3` Phase 5A routing review findings; approved by human manager)
- **Role**: Companion standard to [pbp_rules.md](pbp_rules.md) (PBP Field Rules SSOT)
- **Scope**: All PBP-governed board projects in the ADX repository (`CORE-U_v3` v1.3 onward and all new projects)

> [!IMPORTANT]
> **Goal**: During PCB layout and routing (Phases 4–5A), make it immediately obvious **from the reference designator string alone** (1) which 3M Parent page (functional zone) a part belongs to, and (2) whether it must hug its parent pin or use a 4-wire Kelvin connection — eliminating implicit number-range conventions and trailing-suffix EDA collisions.

---

## 1. Background & Design Principles

Traditional hundred-series numbering (e.g., `U101 / J101 / U102` all in the `100` block, and `C101..C106` spread across three different parent pages) caused three practical failures on the PCB canvas:

1. **Opaque Zone Ownership**: It is impossible to tell from `C105` or `NT102` alone whether it belongs to 3M Parent page `S01`, `S06`, or `S07`.
2. **Invisible Placement Constraints**: LDO stability capacitors (`C105`), op-amp local bypass caps (`C201`), and 4-wire Kelvin taps (`NT201/NT202`) look identical to ordinary resistors and branches, making drift away from parent pins or accidental trunk sharing structurally likely during routing.
3. **Trap of Meaning Encoded in Numbers**: Implicit ranges like "`01–09` = bypass, `90–99` = special" break as soon as part counts change and confuse new contributors or other boards.

To solve these issues, this convention establishes **4 principles**:

1. **1:1 Page-Zone Mapping**: Embed the PBP 3M Parent page number `<PP>` into every reference designator.
2. **No Semantic Meaning in Sequence Numbers**: `<EE>` is strictly an appearance-order identifier; range-based classification is prohibited (sole exception: the 3M Parent Component on each page is always `EE = 01`).
3. **Leading Constraint Tags Only**: Trailing letters interfere with EDA auto-annotation, copy suffixes, and JLCPCB CPL/BOM parsers. Place constraint tags at the start (`[<Tag>_]`) and **terminate every designator with 4 pure digits (`<PP><EE>`)**.
4. **Minimal Tag Set (Signal-to-Noise Discipline)**: Too many tags dilute visual warnings. Restrict official tags strictly to the minimal set (`N_` / `K_`) where misplacement or bad routing directly compromises circuit function or reliability.

---

## 2. Syntax Specification (Formal Grammar)

### 2.1 Format

```text
[<Tag>_]<Prefix><PP><EE>
```

| Element | Required / Optional | Character Class & Length | Meaning | Examples |
| :--- | :---: | :--- | :--- | :--- |
| **`<Tag>_`** | Optional | 1 uppercase letter + `_` | Mandatory PCB placement/routing constraint badge (defined in §3) | `N_`, `K_` |
| **`<Prefix>`** | Required | 1–3 uppercase letters | Standard component prefix (defined in §4) | `U`, `J`, `CN`, `LED`, `Q`, `R`, `C`, `D`, `NT` |
| **`<PP>`** | Required | 2 digits (`01`–`99`) | Owning PBP 3M Parent page number (exact match to `S01`–`S99`) | `01`, `07`, `08`, `11` |
| **`<EE>`** | Required | 2 digits (`01`–`99`) | Pure sequential index within page and `<Prefix>` (no semantic meaning) | `01`, `02`, `03` |

### 2.2 Strict Regular Expressions (Machine Verification Contract)

- **General Format (All Components)**:
  ```regex
  ^(?:([A-Z])_)?([A-Z]{1,3})(\d{2})(\d{2})$
  ```
- **Current Official Tags Only (for PBP v3.1 Static Checkers)**:
  ```regex
  ^(?:([NK])_)?(U|J|CN|Q|D|LED|R|C|L|FB|SW|TP|MH|FID|NT)(\d{2})(\d{2})$
  ```
- **Reducer Pad (`NT`) Detection Regex (Shared Contract for BOM Leak Checks & Sync Tools)**:
  ```regex
  ^(?:[A-Z]_)?NT\d{4}$
  ```
  *(For BOM CSV line scanning: `(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b` — backward-compatible with legacy `NT\d+` while capturing `N_NT0101` and `K_NT0801` reliably.)*

### 2.3 Numbering Rules (MUST)

1. **3M Parent Component Is Always `EE = 01` (Untagged)**:
   - The single 3M Parent Component instance on page `S<PP>` is always `<Prefix><PP>01` with no `<Tag>_` (tags describe child-part constraints relative to that page's core component).
   - Examples: `S01` → `U0101`, `S03` → `J0301`, `S06` → `J0601`, `S08` → `U0801`, `S10` → `CN1001`, `S11` → `LED1101`, `S12` → `Q1201`.
2. **Tag-Stripped Base Uniqueness**:
   - **`<Prefix><PP><EE>` must be globally unique across the board even after stripping `<Tag>_`.**
   - Example: If `S01` has two bypass capacitors and one general capacitor, number them `N_C0101`, `N_C0102`, `C0103` (having both `N_C0101` and `C0101` is **prohibited**).
   - This lets designers add or remove `N_` during layout without creating designator collisions, preserving review history and BOM traceability.
3. **No Semantic Ranges in `<EE>`**:
   - Assign `01, 02, 03...` sequentially. Jumping to arbitrary sub-ranges (e.g., reserving `R0151` for pull-ups) is **prohibited**.
   - Gaps caused by deleted parts may be kept unrenumbered so frozen review evidence stays intact (compaction is allowed during a major re-architecture).
4. **Board-Common Non-Parent Elements (Mounting Holes, Fiducials, etc.)**:
   - Reserve `PP = 00` for board-wide mechanical elements that belong to no 3M Parent page (e.g., `MH0001`, `FID0001`).

---

## 3. Official `<Tag>_` Registry

Official tags are strictly limited to **2 values (plus untagged)**. Adding a new tag requires proven reuse across multiple projects and explicit human-manager approval via a standard revision.

| Tag | Full Name | Mandatory PCB Placement / Routing Rule | Representative Parts | Primary Risk if Misplaced |
| :--- | :--- | :--- | :--- | :--- |
| *(none)* | Normal | Place naturally within owning page `S<PP>`'s functional zone; avoid excessive detours. | 3M Parent bodies, pull-up/down resistors, LED current-limit resistors, general divider resistors, ordinary trunk-branch `NT*` | — |
| **`N_`** | **Near** | Hug the target pin of page `S<PP>`'s **3M Parent Component (target `<= 1–3 mm`)** with highest placement priority to minimize stub length and parasitic inductance. | (1) IC power bypass / LDO input-output stability MLCCs<br>(2) ESD clamp MLCCs<br>(3) Primary connector-entry surge TVS diodes<br>(4) Fine-pitch IC/connector pin-exit Reducer Pads (`N_NT*`) | LDO oscillation, increased supply ripple / MCU resets, delayed ESD clamping, blocked fine-pitch escape |
| **`K_`** | **Kelvin** | Tap symmetrically from the **inner edge of the shunt's high-current pads (orthogonal/independent from the current path)**; share **zero** copper length with the high-current trunk. | 4-wire Kelvin tap Reducer Pads for current-sense shunts (e.g., `K_NT0801`, `K_NT0802`) | Copper resistance (several mΩ) injected into sense path → 10–50%+ systematic current-measurement error |

> [!TIP]
> **Preventing Tag Overuse**: If more than half of all parts carry `N_`, the warning signal loses value. Aim to keep **`N_` + `K_` within 20–35% of total board part count**, reserving tags strictly for parts that fail electrically or become unroutable if moved away.

---

## 4. Standard Component Prefix (`<Prefix>`) Table

| `<Prefix>` | Component Category | Can Be a 3M Parent? | Notes |
| :--- | :--- | :---: | :--- |
| `U` | IC (MCU, eFuse, LDO, op-amp, USB bridge, buffer, ESD array, etc.) | Yes | >= 3 pins |
| `J` | External interface connector (USB Type-C, etc.) | Yes | Often board-edge and human-`Lock`ed |
| `CN` | Board-to-board / internal header connector (ADX-BUS IDC 20P, etc.) | Yes | Mechanically `Lock`ed |
| `Q` | Transistor / MOSFET | Yes | >= 3 pins |
| `LED` | Light-emitting diode (especially multi-pin RGB PLCC-6) | Yes (3P+) / No (2P) | 2-pin LEDs are children of a parent page |
| `D` | 2-terminal diode (TVS, Zener, Schottky, rectifier) | No (2-pin) | 3-pin combo diodes use `D` or `U` |
| `R` | Resistor, shunt resistor, 0 Ω jumper | No (2-pin) | 4-terminal shunts are 3M Parents |
| `C` | Capacitor (MLCC, electrolytic, etc.) | No (2-pin) | — |
| `L` / `FB` | Inductor / ferrite bead | No (2-pin) | — |
| `NT` | **ADX Reducer Pad (logical Net-Tie)** | No (2-pin, excluded from BOM) | `addIntoBom = false` mandatory; `N_NT*` / `K_NT*` / `NT*` |
| `MH` / `FID` / `TP` | Mounting hole / fiducial / test point | No | Use `PP = 00` when board-common |

---

## 5. Relationship to Page Folder Names & Net Names

### 5.1 Page Folder Names (`2_pages/S<PP>_<FUNC>/`)
- Use **`S<PP>_<FunctionOrMainIC>`** and **avoid embedding component reference designators (e.g., `Q501`) in folder names** so reference changes stay decoupled from directory structure.
  - Good examples: `S01_EFUSE_TPS259470`, `S12_LED_DRV_SYS`, `S14_LED_DRV_MCU`
  - *(Note: When preserving historical paths in already-frozen `approval.md` files takes priority on legacy projects, keep the old folder name and document it in `plan/freeze_ledger.md` per [pbp_rules.md](pbp_rules.md) R2.)*

### 5.2 Net Names (Unchanged)
- Keep net names as **physical/functional signal names** (e.g., `USB_POW_VBUS`, `VBUS_EFUSE_SNS`, `3V3_MCU_VDD`, `MCU_LED_PWM`). Do not embed page numbers or reference designators into net names, since nets are edges that cross pages.

---

## 6. EasyEDA Pro Real-Hardware Compatibility Evidence

An isolated smoke test of the `[<Tag>_]<Prefix><PP><EE>` syntax (leading tag with underscore) was executed on **EasyEDA Pro `V4.1.105` (Bridge `4.1.105.0339a6cd`)** on 2026-12-02, confirming non-destructive compatibility across all stages.

### Test Setup
- Populated part: **`N_C0701`** (YAGEO `C14663`, `C0603`, `addIntoBom = true`)
- Reducer Pad: **`K_NT0801`** (`ADX_RED_150_020`, `ADX_FP_RED_150_020`, `addIntoBom = false`)

### Measured Results

| Check | Result | Observed Output (Excerpt) |
| :--- | :---: | :--- |
| **SCH DRC (`strictPass`)** | **PASS** | `strictPass: true`, `verboseCount: 0` |
| **BOM CSV Export** | **PASS** | `Designator = N_C0701` exported cleanly without truncation or garbling; `K_NT0801` absent from BOM (0 leaks) |
| **PCB `importChanges()`** | **PASS** | `importOk: true`, PCB Designators = `["K_NT0801", "N_C0701"]` (no trailing suffix mutation) |
| **PCB DRC (excl. unconnected)** | **PASS** | `nonConnDrc: 0` |

### Silkscreen & Manufacturing (JLCPCB PCBA) Guidelines
- **PCB Silkscreen**: On compact parts such as 0603, `N_C0701` (7 chars) can be wide on silkscreen. On PBP standard 4-layer boards, retain the full designator on the **Fab / Assembly layer** and handle silkscreen clearance by shrinking text height (e.g., `0.7–0.8 mm`) or adjusting placement. **Never alter the Designator string itself** (maintain strict 1:1 parity across BOM, CPL, and Pick&Place).
- **JLCPCB BOM / CPL Compatibility**: Because designators contain only alphanumerics and underscores `_` — with no commas `,`, spaces, or hyphens `-` (which parsers can mistake for ranges like `R1-R5`) — they pass JLCPCB SMT parsing safely.

---

## 7. Tooling & Static-Checker Compatibility Contract

All projects and shared library tools adopting this convention must implement:

1. **Reducer Pad Detection**: Never rely on prefix-fixed matching (`ref.startsWith("NT")`). Match via `ADX_Type = ReducerPad` / `reducer_device` attributes or the regex **`/^(?:[A-Z]_)?NT\d+$/i`**.
2. **BOM Leak Monitoring**: Scan `bom.csv` / `sch_bom_easyeda.csv` with **`/(?<![A-Za-z0-9_])(?:[A-Z]_)?NT\d+\b|ADX_RED_|ADX_STAR_/i`**.
3. **Static Checkers (`check_sheets_static.py`, etc.)**:
   - Every part matches `^(?:([NK])_)?[A-Z]{1,3}(\d{2})(\d{2})$`
   - `<PP>` matches its owning `S<PP>_*` page number exactly
   - Every page's 3M Parent Component has no `<Tag>` and `EE == "01"`
   - After stripping `<Tag>_`, `<Prefix><PP><EE>` is 100% unique across the entire board
