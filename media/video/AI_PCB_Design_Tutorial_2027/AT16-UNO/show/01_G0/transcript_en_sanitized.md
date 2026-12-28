# AI PCB Design Tutorial 2027 — No.2 Session Transcript (AT16-UNO, G0)

- **Episode**: No.2 — *Datasheets & Parts Shelf* (AT16-UNO, Gate G0)
- **Board**: AT16-UNO (Arduino UNO-compatible, ATtiny1616-MNR + CH342K)
- **Tools**: EasyEDA Pro (via MCP) × Google Antigravity IDE
- **Date**: 2026-12-25
- **ANDON Cheat Sheet (EN / JA)**: https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be
- **Previous Episode Transcript (No.1)**: https://gist.github.com/Masafuro/4da8b4781fd997916a419769e83ad2eb
- **Repository**: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- **Project site**: https://arle.cc

> Verbatim English session log from the Gate G0 refinement, datasheet verification, and parts shelf session (15:16–16:53). Local workspace paths and identifiers have been replaced with relative file paths or `<redacted>`.

---

## Turn 1 — Re-examining the 3.3 V Rail (3M: Muri / Mura / Muda) (`15:16`)

**DEV:**
> Please read our current board concept documents first.
> In the current design, how is the 3.3 V rail planned?
> Does that plan actually make sense?
> Please feel free to point out any awkwardness, concerns, or signs of muri, mura, or muda (overburden, inconsistency, or waste).

**GEMINI:**
Analyzed discussion.md:L1-70
Analyzed AT16-UNO_CONCEPT.md:L1-97
Ran list workspace files
Analyzed ANDON_PCB_CHEATSHEET_EN.md:L1-95

I read `AT16-UNO_CONCEPT.md`, `discussion.md`, and `ANDON_PCB_CHEATSHEET_EN.md`.

---

### 1. How the 3.3 V rail is currently planned

- **Source:** USB Type-C `VBUS` → `500 mA` polyfuse (+ ESD) → `5 V` rail → **onboard 3.3 V LDO**.
- **Destination:** **Only** the UNO Power header's `3.3V` pin ("for shield/sensor compatibility").
- **Onboard loads:** **None.** `ATtiny1616-MNR`, `CH342K` (`VDD5` and `VIO`), `PWR` LED, and `TX`/`RX`/`L` LEDs are all planned on **5 V**. (`CH342K`'s `V3` pin is treated separately as a decoupled pin — exact behavior still pending official datasheet check.)
- **Sizing status:** Open in `discussion.md` — considering a `SOT-23-5` or `SOT-89` LDO rated around `150–300 mA` "within the 500 mA USB budget," referencing the classic UNO `LP2985` as `~50 mA`.

---

### 2. Does it actually make sense?

**Barely — it's physically simple and cheap, so it won't hurt much, *but* its rationale is shaky in the context of the rest of the board.**

If your real use case is plugging in occasional 3.3 V breakout boards/sensors on the bench, keeping a modest 3.3 V rail is convenient. If you're justifying it specifically for **UNO shield compatibility**, it clashes with the other compromises already made in the concept. Right now the plan sits awkwardly in the middle: paying for a dedicated power rail without yet defining *what* load it is supposed to support or *how* safely it supports it.

---

### 3. Muri / Mura / Muda

#### Muri (Overburden & hidden stress)
- **`SOT-23-5` thermal headroom at 150–300 mA:** Drop is `5.0 V − 3.3 V = 1.7 V`.
  - At `50 mA`: `0.085 W` — trivial in any package.
  - At `150 mA`: `0.255 W` — already warm on a small `SOT-23-5` (~40–60 °C rise depending on copper).
  - At `300 mA`: `0.51 W` — **too hot for a generic `SOT-23-5`** (easily ~75–125 °C rise, pushing into thermal shutdown in warm enclosures). Reaching 300 mA comfortably really calls for `SOT-89`/`SOT-223` plus real thermal copper.
- **Fact check on the `LP2985` reference:** Classic UNO's `LP2985-33` is actually a **150 mA** LDO; Arduino's official spec cites **50 mA** as a conservative system/thermal limit. (Good to keep straight so you don't undersize thermal copper assuming 50 mA while picking a 300 mA rating.)
- **The "`500 mA` USB budget / polyfuse" assumption:** A `500 mA` *hold* PTC polyfuse typically trips closer to `~1 A`, not `500 mA`. It protects against dead shorts, **not** against an LDO overheating at 300–500 mA or a 3.3 V shield spiking current (e.g., Wi-Fi/BLE/display modules) past the host port limit.
- **Back-powering risk:** Cheap LDOs often lack reverse-current protection. If an external 3.3 V supply touches the `3.3V` pin while USB is unplugged, it can back-feed the 5 V rail (`PWR` LED, `CH342K`, `ATtiny1616`).

#### Mura (Inconsistency)
- **Selective "UNO compatibility":** You're keeping the `3.3V` LDO *for shield compatibility*, yet:
  - `RESET` header pin = `N.C.` (and no reset button),
  - `VIN` leaning `N.C.`,
  - `ICSP` likely omitted,
  - **3–4 GPIO header pins = `N.C.`**,
  - pre-R3 `6/6/8/8` layout (no `IOREF` or R3 duplicate `SDA`/`SCL`),
  - non-`ATmega328P` MCU (`megaTinyCore`).
  That combination already makes this an **ATtiny1616 dev board in an UNO footprint**, not a general UNO-shield-compatible board. Keeping the `3.3V` pin alive is the odd one out unless you specifically want a bench 3.3 V supply pin.
- **3.3 V power with fixed 5 V logic:** Any 3.3 V sensor/shield powered from that `3.3V` pin still gets **5 V GPIO / I²C / SPI** on the data pins with no level shifting. Classic UNO has the same quirk, yes — but on a fresh design with no `IOREF` pin, that's an easy foot-gun unless called out clearly on the silkscreen.
- **Two unrelated 3.3 V nodes:** `CH342K`'s `V3` pin (internal regulator/decoupling — still unverified against the official datasheet PDF) exists alongside the external 3.3 V LDO. Current notes keep them separate, which is good; just make sure that boundary stays explicit in `G1`/`G2` so nobody assumes `V3` is the same net or usable as a power rail.

#### Muda (Waste)
- **Zero onboard consumers:** An entire regulator IC, input/output caps, a schematic block/sheet (`Power/LDO`), extra `N_` placement constraints, thermal copper consideration, and potential **JLCPCB Extended-part setup fee** (if you don't pick a Basic part) — all for a single header pin that nothing on the PCB uses.
- **ESR/cap complexity trap:** Choosing an older LDO topology that needs specific output-cap ESR (instead of an MLCC-stable CMOS LDO) adds part-selection waste for no benefit.

---

### 4. Practical ways to resolve this before locking `G0`

1. **Keep it, but be explicit (pragmatic for a bench dev board):**
   - Treat it honestly as a **convenience 3.3 V supply pin for low-power breakouts** (not "full shield compatibility").
   - Lock a concrete current target *and* matching package: e.g., **≤100–150 mA** in `SOT-23-5`, or **250–300 mA** in `SOT-89`/`SOT-223` with copper pour. Pick an **MLCC-stable**, JLCPCB Basic/preferred LDO.
   - Plan silkscreen warning in `G8` (e.g., `3V3 MAX XXXmA` and `5V LOGIC`).
2. **Drop it (`3.3V` = `N.C.`):**
   - Most internally consistent with `RESET = N.C.`, `VIN = N.C.`, and no onboard 3.3 V parts. Removes one IC, its caps, thermal design, and back-feed risk — and leaves the `Power` header clearly documented as 5 V-only.
3. **Bigger rethink (only if 3.3 V sensors are actually your main target):**
   - Revisit the locked `5 V logic` decision (`ATtiny1616` runs down to `1.8 V`, and `CH342K` has a `VIO` pin — pending official datasheet verification). That turns the 3.3 V LDO from *muda* into the main board rail, though it breaks the "classic 5 V UNO" concept.

No files were modified. Let me know which direction you want (keep & right-size, drop to `N.C.`, or reconsider 3.3 V logic), and I can help update `AT16-UNO_CONCEPT.md` and `discussion.md` when you're ready.

---

## Turn 2 — Arduino UNO Shield 3.3 V Compatibility Research (`15:22`)

**DEV:**
> Thank you — those are very sharp points.
> I'd like to explore omitting the 3.3 V rail.
> Before deciding, I want to know: if we omit 3.3 V, which Arduino UNO shields on the market would stop working, and conversely, which shields would still work fine?
> Please research this and summarize it in a Markdown (.md) file.

**GEMINI:**
Searched Arduino UNO shield uses "3.3V pin" schematic requires 3.3V rail
Searched "Arduino Ethernet Shield 2" schematic 3.3V regulator 5V ICSP
Searched "Adafruit Data Logger Shield" OR "Adafruit Motor Shield V2" schematic 3.3V pin regulator
Searched "USB Host Shield" Arduino UNO schematic 3.3V regulator 5V MAX3421E
Searched "LCD Keypad Shield" "CNC Shield V3" Arduino UNO 3.3V pin 5V
Searched "SparkFun Weather Shield" OR "SparkFun XBee Shield" OR "SparkFun Joystick Shield" schematic 3.3V pin regulator
Searched "MCUFRIEND" 2.4 OR 2.8 OR 3.5 TFT LCD shield Arduino UNO schematic "3.3V" pin regulator
Searched "Adafruit" "PN532" OR "Music Maker" OR "2.8" TFT shield schematic 3.3V regulator "5V"
Searched "Arduino Motor Shield Rev3" OR "Arduino 4 Relays Shield" schematic 3.3V pin
Searched "Seeed Studio" "CAN-BUS Shield" OR "Base Shield" OR "TFT Touch Shield" schematic 3.3V pin regulator
Searched "SparkFun Qwiic Shield for Arduino" schematic 3.3V pin regulator
Searched "Dragino LoRa Shield" schematic 3.3V pin OR 5V regulator SX1276 SX1278
Searched "Arduino WiFi Shield" OR "Arduino Proto Shield" OR "Keyestudio Sensor Shield" schematic 3.3V pin
Searched "SparkFun MP3 Player Shield" OR "SD Card Shield" Arduino UNO schematic "3.3V" pin regulator
Searched "nRF24L01" OR "ESP8266" OR "HM-10" Arduino UNO shield schematic "3.3V pin"
Searched "A000110" "4 Relays Shield" schematic "3V3" OR "3.3V"
Searched "DEV-13956" OR "DEV-12081" SparkFun Weather Shield schematic "3.3V" "MIC5205" OR "5V"
Searched "Arduino Wireless SD Shield" OR "XBee Shield" schematic "3.3V" pin regulator
Searched "Multi-Function Shield" OR "Sensor Shield V5.0" Arduino UNO schematic "3.3V"
Searched "SparkFun Qwiic Shield" OR "Adafruit Shield" OR "Dragino LoRa Shield v1.4" "3.3V pin" github schematic
Searched "SparkFun microSD Shield" "DEV-12761" OR "L293D Motor Shield" schematic "3.3V" regulator 5V
Searched "Adafruit 16-Channel PWM" shield "PCA9685" OR "Adafruit Ultimate GPS Logger Shield" schematic "3.3V" pin regulator
Searched "Waveshare" "e-Paper Shield" OR "RS485 CAN Shield" Arduino schematic "3.3V" "5V" regulator
Searched "Ethernet Shield" W5100 schematic "MC33269" 5V 3.3V regulator
Searched "Arduino" "4 Relays Shield" schematic "3V3" actually connected to what
Searched "Arduino Proto Shield" Rev3 schematic "3.3V" pin "IOREF"
Searched "DFRobot" "LCD Keypad Shield" "DFR0009" schematic "3.3V" "5V"
Searched "Adafruit" "Motor Shield V2" "IOREF" OR "3.3V" "VIN" schematic
Created SHIELD_3V3_COMPATIBILITY.md

I researched published vendor schematics and hardware documentation across official Arduino, Adafruit, SparkFun, Seeed Studio, DFRobot, Dragino, Waveshare, and common clone shields, and summarized everything in `SHIELD_3V3_COMPATIBILITY.md`.

### Key Takeaways
- **Most classic UNO shields don't need host `3.3V`:** Because the original UNO's `3.3V` pin had limited current, major shields with 3.3 V chips (Ethernet W5100/W5500, Wireless SD, Data Logger, GPS, PN532 NFC, Music Maker, Adafruit/Seeed TFTs, XBee, USB Host, e-Paper) regulate `5V → 3.3V` onboard — and simple shields (LCD Keypad, CNC, Motor, Multi-Function, Joystick) run on `5V`.
- **Shields that *do* break without `3.3V`:** Primarily passive/cost-reduced designs with no onboard LDO — **SparkFun Qwiic Shield (`DEV-14352`)**, **SparkFun microSD Shield (`DEV-12761`)**, **Dragino LoRa Shield v1.3/v1.4** (v1.2 had an LDO), **regulator-omitted `MCUFRIEND` TFT clones**, and bare 3.3 V DIY/breakout shields (`nRF24L01`, `HM-10`, etc.).
- **Partially affected:** **Grove Base Shield V2/V2.1** (works at `5V`, dead at `3.3V`), **Sensor Shield V5.0** (main rows work, `3V3` AUX headers dead), **Arduino 4 Relays Shield** (`5V` relays work, `+3V3` pull-ups/TinkerKit ports lose power), and prototyping shields (`3.3V` pass-through dead). Two items (**SparkFun Weather Shield `DEV-12081`/`DEV-13956`** and **Waveshare RS485 CAN Shield**) are flagged to check exact schematic power-feed traces before relying on them.
- **Bigger picture:** Other `AT16-UNO` design choices (missing `2×3 ICSP`, 3–4 `N.C.` GPIOs, pre-R3 `6/6/8/8` without `IOREF`/duplicate `SDA`/`SCL`, no `VIN`/`RESET`, and `ATtiny1616` / 16 KB Flash) filter out far more commercial shields than omitting `3.3V` does. The main practical trade-off of omitting `3.3V` is losing **Qwiic / 3.3 V Grove / passive 3.3 V sensor bench convenience**, not classic shield compatibility.

Let me know whether you'd like to drop `3.3V` to `N.C.` or keep a small right-sized LDO, and I can update `AT16-UNO_CONCEPT.md` and `discussion.md` to match.

---

## Turn 3 — Resistor Divider vs. Clean Omission vs. Small LDO (`15:28`)

**DEV:**
> Thank you — this makes it a really tough call.
> Honestly, adding an LDO feels right on the borderline.
> What about deriving 3.3 V from the 5 V rail with resistors (e.g., a resistor divider) and routing that to the 3.3V pin?
> Or is a half-measure like that a bad idea, and we're better off cleanly omitting 3.3 V instead?
> What do you think?

**GEMINI:**
**Hard no on a resistor divider.** That's a classic textbook trap, and you're completely right to suspect a half-measure is worse than cleanly omitting `3.3V`.

### Why a resistor divider doesn't work as a power rail

A resistor divider only produces `3.3 V` when **zero current** is drawn from it. As soon as you plug in a load, the output impedance drags the voltage down:

- **"Reasonable" divider** (`R1 = 1 kΩ`, `R2 = 2 kΩ`):
  - Open-circuit: `3.33 V` (looks fine on a multimeter!).
  - Equivalent source resistance: `R1 ‖ R2 = 667 Ω`.
  - Just a **`1 mA` load** drops it to **`2.66 V`**.
  - A **`5 mA` load** collapses it to **`0 V`**.
- **"Stiff" divider** (`R1 = 10 Ω`, `R2 = 20 Ω`, `R_th = 6.7 Ω`):
  - Burns **`167 mA` (`0.83 W`) constantly as heat** even with *nothing* plugged in — blowing up standard `0603`/`0805` resistors and eating a third of your 500 mA USB budget.
  - Still drops to **`2.66 V`** at `100 mA` (brownouts / reset loops on SD cards, LoRa, OLEDs).

*(Resistor dividers work for **logic-level signals** going into high-impedance inputs — never for power rails.)*

Quick sanity check on the other common "cheap tricks," just to rule them out too:
- **Series diodes** (e.g., 3× silicon diodes dropping `~1.8 V`): At light/sleep load the forward drop shrinks, so voltage can rise toward `~4.0–4.5 V` and **damage 3.3 V-only chips**.
- **Zener + resistor (shunt regulator):** Wastes constant idle current equal to your max load, runs hot, and regulates poorly.
- **Tapping `CH342K`'s `V3` pin:** That pin is for internal USB transceiver decoupling/regulation, not a general-purpose supply (and its rating still needs datasheet verification anyway).

---

### My Honest Take: Binary Choice, No Middle Ground

It really comes down to two clean options — **never** a resistor hack:

1. **Cleanly omit `3.3V` (`N.C.`)** — *Best if you value simplicity and design consistency.*
   - Matches `RESET = N.C.`, `VIN = N.C.`, pre-R3 `6/6/8/8`, and zero onboard 3.3 V loads.
   - Zero *muda*, zero brownout/overvoltage failure modes, clearly labeled on silkscreen.
2. **Use a real, tiny LDO** — *Best if you want Qwiic / 3.3 V breakouts to "just work."*
   - On **JLCPCB PCBA**, a tiny `SOT-23` CMOS LDO (Basic part if available) + 2 MLCC caps is only **3 tiny parts, pennies in BOM, and ~10 mm² of board area** — genuinely cheaper in engineering headache than any half-measure.
   - Just size/label it honestly (e.g., `3V3 MAX 100mA` / `5V LOGIC`) and verify exact datasheet ratings & MLCC stability in `G0`.

If you're still on the fence, ask one question: **do *you* personally want to plug a Qwiic shield or bare 3.3 V sensor straight into this board on your bench?**
- **No** → omit `3.3V` (`N.C.`). Cleanest board.
- **Yes** → put a real tiny LDO on it. Don't compromise.

---

## Turn 4 — Omitting 3.3 V & Setting Strict Simplicity (`15:32`)

**DEV:**
> Understood — let's omit the 3.3 V rail.
> More broadly, for this board, I want to follow a strict principle of not compromising on simplicity.

**GEMINI:**
Edited AT16-UNO_CONCEPT.md
Edited discussion.md

Updated both concept documents to omit the 3.3 V rail and lock in **strict simplicity** as a guiding principle:

- `AT16-UNO_CONCEPT.md`
  - Recorded **Strict Simplicity** as the overarching guiding principle.
  - Updated the `3.3 V Rail` decision to **Omitted (`3.3V` header pin = `N.C.`)** with explicit notes against resistor-divider/diode/`CH342K` `V3` workarounds, linking `SHIELD_3V3_COMPATIBILITY.md`.
  - Removed the `LDO` block from the architecture diagram, updated the Power header pinout (`3.3V (N.C.)`), removed `LDO` from §5, and renamed the planned `G1` sheet from `Power/LDO` to `5V Power/Protection`.
- `discussion.md`
  - Added the **Strict Simplicity** filter and moved `3.3 V rail` into a `Decided Items` section (with a `G8` reminder to mark `3.3V` as `N.C.` / `5V ONLY` on silkscreen).
  - Removed the open `3.3 V LDO sizing & part selection` item and `3.3 V LDO + input/output caps` from the `G0` Parts Shelf checklist.

When you're ready, the same simplicity lens naturally raises a few quick calls among the remaining parked items in `discussion.md` (`VIN = N.C.`, `AREF = N.C.`, omitting `ICSP`, direct resistor-driven `L` LED instead of an op-amp buffer, and SerialUPDI topology) — we can walk through those next or jump to verifying the `ATtiny1616-MNR` and `CH342K` official datasheet PDFs.

---

## Turn 5 — Simplicity Cleanup Proposal List (`15:40`)

**DEV:**
> Great suggestion. Let's apply that same simplicity lens and boldly clean up our existing documents.
> Before editing any files, please put together a list of the changes you think we should make.

**GEMINI:**
Here is the proposed cleanup list across the workspace docs, filtered strictly through **do not compromise on simplicity** (and without touching `ANDON_PCB_CHEATSHEET_EN.md`). No files have been edited yet.

---

### A. Boldly Lock / Cut Open Hardware Items

These items are currently open or "maybe later" in `discussion.md` and `AT16-UNO_CONCEPT.md`:

1. **`VIN` header pin → Lock as `N.C.`**
   - No barrel jack and no onboard 5 V regulator — eliminate the `TBD` so no shield tries to back-feed unregulated voltage onto the 5 V rail.
2. **`AREF` header pin → Lock as `N.C.`**
   - Saves **1 precious GPIO** (out of 17). `ATtiny1616` already has internal voltage references (exact options to verify in datasheet).
3. **Classic `2×3 ICSP` header → Lock as omitted (no unpopulated footprint)**
   - `ATtiny1616` uses `UPDI`, not ISP. Dropping the ghost footprint keeps routing and silkscreen honest and clean.
4. **Reset / `VBUS` power-cycle switch or jumper → Lock as omitted**
   - Don't add speculative reset hardware before bring-up (`G10`) proves it's needed. Unplugging USB-C handles rare lockups.
5. **External `UPDI` test header / `0 Ω` disconnect jumper on `PA0` → Lock as omitted**
   - `CH342K` `UART1` is dedicated to `SerialUPDI`; skip "just-in-case" jumpers/headers.
6. **`SerialUPDI` bridge topology → Lean toward single `4.7 kΩ` resistor** *(keep marked "verify vs. datasheet / `megaTinyCore`")*
   - Fewer parts than Schottky diode + resistor (1 part vs. 2). Confirm flashing speed and reliability once we pull the `ATtiny1616`/`CH342K` datasheets before finally locking in `G2`.
7. **`L` LED (`D13`) → Lock as direct resistor-driven (no op-amp buffer)**
   - Skip the UNO R3-style op-amp buffer IC; use a high-efficiency LED with a larger resistor (low current draw) to avoid disturbing `D13` as `SCK`/input.
8. **R3 overhang clearance → Demote from open decision to a 1-line `G4` placement note**
   - Costs zero parts to avoid tall components right next to those two header ends, so stop treating it as a parked design debate. Drop the speculative parenthetical about "reconsidering extra R3 pins later."
9. **Arduino core / custom `pins_arduino.h` → Cut from scope**
   - Use stock **`megaTinyCore`** + clear silkscreen labels rather than maintaining a custom board variant file.
10. **Planned `G1` schematic sheets → Merge `4 → 3` sheets**
    - Fold `5V Power/Protection` (USB-C, dual `5.1 kΩ` CC, `500 mA` PTC, ESD, `PWR` LED) into `USB-C & CH342K`, giving 3 clean sheets: **`ATtiny1616`**, **`USB-C & CH342K`**, **`UNO Headers`**. (Avoids an almost-empty power sheet.)

### B. Keep Intentionally (Real Value, Not Bloat)

Briefly noting what I would **not** cut in the name of simplicity:

11. **Dual `5.1 kΩ` CC pull-downs** — mandatory for USB-C power negotiation.
12. **`500 mA` PTC polyfuse + USB ESD diode (`USBLC6-2SC6` or equivalent)** — cutting basic USB protection isn't simplicity, it's fragile corner-cutting.
13. **`PWR`, `L`, `TX`, `RX` LEDs** — tiny, cheap, high-value bring-up and debugging feedback (all kept strictly off `UART1`/`UPDI`). *(Flag if you'd even prefer to drop `TX`/`RX`!)*
14. **Stock-checked `G0` parts shelf + official datasheet PDF checks** (`ATtiny1616-MNR` & `CH342K`) — core `ANDON` exit gates.

### C. Document Cleanup & Deduplication

15. **`AT16-UNO_CONCEPT.md` = Single source of truth for locked decisions:**
    - Update Power header line (`RESET`, `3.3V`, `VIN` all `N.C.`) and Digital High (`AREF` = `N.C.`).
    - Tighten prose: compress the `Rev1 vs. Rev2` explanation to 1–2 crisp lines, remove the "if R3 pins ever reconsidered" parenthetical, and remove duplicate open-item summaries that belong in `discussion.md`.
    - Update the `G1` sheet preview line (`4 → 3` sheets).
16. **`discussion.md` = Lean active checklist only:**
    - Remove the newly locked items (`VIN`, `AREF`, `ICSP`, `RESET` switch, `UPDI` test header/jumper, `L` LED buffer, R3 overhang debate, `pins_arduino.h`) — keep at most a compact 1-line summary table of decisions (pointing back to `AT16-UNO_CONCEPT.md`) instead of maintaining duplicate detail.
    - Leave only the **genuinely open** pre-`G1` items:
      1. Official datasheet PDF verification (`ATtiny1616-MNR`, `CH342K`).
      2. Final `D0–D13` / `A0–A5` → `ATtiny1616` pin map (which 3 pins become `N.C.`, now that `AREF` is already `N.C.`).
      3. `SerialUPDI` single-resistor vs. diode+resistor confirmation.
      4. Exact part picks (`USB-C` 16-pin, `500 mA` PTC, ESD IC, LED colors/resistors, headers) + JLCPCB stock check.
      5. EasyEDA Pro `.eprj3` setup.
    - Update `G0` Parts Shelf list (remove `UPDI` test header / jumper / op-amp buffer if implied; note `SerialUPDI` resistor/diode TBD).
17. **`SHIELD_3V3_COMPATIBILITY.md`:**
    - Just add a 1-line **Decision** banner at the top (`Decision made: 3.3V rail omitted — see AT16-UNO_CONCEPT.md`) and leave the research body untouched.

---

Let me know which numbers to **apply, tweak, or drop** (e.g., "apply all" or "apply all except keep #5 / keep #10 at 4 sheets / drop `TX`/`RX` LEDs"), and I'll make all the edits cleanly in one pass.

---

## Turn 6 — Applying All Approved Concept Cleanups (#1–#17) (`15:47`)

**DEV:**
> Thank you — I've carefully reviewed every item.
> I approve the full list. Please apply all recommended changes and go ahead.

**GEMINI:**
Edited AT16-UNO_CONCEPT.md
Edited discussion.md
Edited SHIELD_3V3_COMPATIBILITY.md

All approved changes (#1–#17) have been applied:

- `AT16-UNO_CONCEPT.md` — Updated as the single source of truth for locked decisions: `VIN`, `AREF`, `3.3V`, and `RESET` locked as `N.C.`; `2×3 ICSP` omitted; no reset/`VBUS` switch, no `UPDI` test header or `0 Ω` jumper; resistor-driven `L` LED; stock `megaTinyCore`; R3 overhang reduced to a 1-line `G4` placement note; tightened `Rev1 vs. Rev2` prose; updated `G1` preview to **3 sheets** (`ATtiny1616`, `USB-C & CH342K`, `UNO Headers`); removed duplicate open-item summaries.
- `discussion.md` — Stripped down to genuinely open `G0` items only: official datasheet PDF verification (`ATtiny1616-MNR`, `CH342K`), choosing the **3** `N.C.` positions among `D0–D13`/`A0–A5`, confirming the `SerialUPDI` bridge (leaning single `4.7 kΩ`), building the JLCPCB/LCSC parts shelf, and EasyEDA Pro `.eprj3` setup — plus brief `G4`/`G8` reminders.
- `SHIELD_3V3_COMPATIBILITY.md` — Added a decision banner at the top noting `3.3V` is omitted; left the research body untouched.
- `ANDON_PCB_CHEATSHEET_EN.md` — Left untouched.

Next natural step at `G0`: verify the official **`ATtiny1616-MNR`** and **`CH342K`** datasheet PDFs so we can lock the exact `D0–D13`/`A0–A5` pin map (and the 3 `N.C.` pins) and confirm the `SerialUPDI` bridge.

---

## Turn 7 — JLCPCB Parts Selection Criteria Brainstorm (`15:51`)

**DEV:**
> Sounds good. Before we pull the datasheets, I'd like to think through what part-selection criteria we should use on JLCPCB Parts.
> Do you have any ideas on how we should approach that?

**GEMINI:**
For `AT16-UNO` under **strict simplicity** + **JLCPCB PCBA**, I'd use a simple 4-step triage rule for every part:

> **1. Meets datasheet specs → 2. Single-sided Top SMD + healthy stock + clean footprint → 3. `Basic` > `Preferred` > `Extended` (reuse values) → 4. `0603` default**

---

### Practical Criteria by Category

#### 1. Cost & Assembly Simplicity (`Basic` / `Preferred` / `Extended`)
- **Default to `Basic` parts** (no feeder-setup fee per unique line on Economic PCBA), then **`Preferred`**, and use **`Extended` only where unavoidable** (likely `ATtiny1616-MNR`, `CH342K`, and possibly the USB-C / PTC / ESD if no Preferred part fits). *(Check each part's current badge in JLCPCB Parts — eligibility shifts over time.)*
- **Reuse values aggressively** to shrink BOM line count:
  - Decoupling: standardize on **`100 nF`** everywhere needed, plus **one** bulk value (e.g., `10 µF`) if the datasheets ask for it.
  - Resistors: share values across LEDs, `CC1`/`CC2` (`5.1 kΩ` ×2), and `SerialUPDI` (`4.7 kΩ` if verified) — e.g., if `2.2 kΩ` or `4.7 kΩ` works nicely for the LEDs *and* `SerialUPDI`, that's one fewer line item and one fewer thing to mix up in `G2`–`G9`.
- **Single-sided Top SMD only:** Keep all SMD parts on the Top side so Economic PCBA stays simple and cheap, and the underside stays flat and shield-safe.
- **THT headers (`1×6`, `1×6`, `1×8`, `1×8`):** Decide upfront whether to **hand-solder them yourself** (trivial 28 joints, keeps PCBA 100% pure SMD and avoids THT assembly charges) or have JLCPCB assemble them (worth noting before checking connector stock).

#### 2. Stock, Lifecycle & Exact Part Numbers
- **Healthy stock buffer:** Aim for plenty of margin so a part doesn't vanish between prototype and small batch (e.g., **1,000+** for passives/LEDs, **100+** for ICs/connectors).
- **Avoid NRND / obscure clones** on core parts (`ATtiny1616-MNR`, `CH342K`, USB ESD).
- **Double-check exact suffix & package:** Easy trap on `ATtiny1616-MNR` (`VQFN-20` 3×3 mm vs. `SOIC-20`) and `CH342K` (`ESSOP-10` vs. `CH342F` `QFN-24`).

#### 3. Package Size (Reflow-First, Bring-Up-Friendly)
- **`0603` (metric 1608) as the default** for resistors, caps, and LEDs: huge JLCPCB Basic selection, compact enough for an UNO board, and still easy to visually inspect and hand-rework during `G10` bring-up (unlike `0201`).
- Step to **`0402` only if** a decoupling cap needs to hug a tight `VQFN-20` pin in `G4`.
- Keep footprints **boring and inspectable** (`SOT-23-6` for ESD, `0805`/`1206` for PTC depending on rating).

#### 4. Key Electrical & Mechanical Checks (Don't Chase `Basic` Blindly)
- **Capacitors:** **`X5R` or `X7R`** dielectric (skip `Y5V`), **`≥10 V–25 V`** rating for the 5 V rail (so DC-bias derating doesn't wipe out bulk capacitance).
- **Resistors:** **`1%` tolerance** (almost always same price as `5%` in Basic), `0603` `1/10 W`.
- **16-pin USB-C receptacle:**
  - Confirm **single-row / easy-to-route USB 2.0 16-pin** footprint (no buried inner pins!).
  - Confirm **`SMT` assembly eligibility** (watch out for hybrid shield tabs that need THT/Standard PCBA vs. Economic PCBA).
  - Double-check **footprint, mechanical overhang, and 3D model** — bad USB-C footprints are one of the most common first-spin failures.
- **`500 mA` PTC polyfuse:** Check **`I_hold = 500 mA`**, **`I_trip`**, **max resistance (`R_max`)** (voltage drop on the 5 V rail!), and **voltage rating (`≥6 V–16 V`)**. Don't just pick the cheapest part labeled "500 mA."
- **USB ESD IC (`USBLC6-2SC6` or equivalent):** Check **`V_RWM ≥ 5 V`** on the `VBUS` pin and low line capacitance on `D+`/`D-` (confirm USB speed requirements in the `CH342` datasheet).
- **LEDs (`PWR`, `L`, `TX`, `RX`):** Check **forward voltage (`V_F`)** and **brightness** at low current (`~0.5–2 mA`) — especially for `L` on `D13`, since modern green/blue/white LEDs can be painfully bright even at 1 mA, while red LEDs are dimmer. Confirm unambiguous **cathode/polarity marking** for `G8` silkscreen.

#### 5. EasyEDA Pro / PCBA Readiness
- Prefer parts with an **existing LCSC symbol + footprint + 3D model** in EasyEDA Pro — *still* verify every pin (especially `EP` pads, USB-C `A/B` mirror pins, and diode/LED polarity) against the **manufacturer PDF datasheet**.
- Note any polarized or asymmetric parts (`CH342K`, `ATtiny1616`, ESD, LEDs, diode if used) for a careful **CPL rotation check in `G9`**.

---

If you'd like, we can distill this into a short checklist in `discussion.md` (and answer the THT-headers question: self-solder vs. JLCPCB assembly) — or go straight into pulling/verifying the **`ATtiny1616-MNR`** and **`CH342K`** official datasheets.

---

## Turn 8 — Flipping to 6 Hard "NO" Rules (`16:01`)

**DEV:**
> Thank you, though the selection criteria feel like they're getting complicated overall.
> Instead of a long list of "what to pick," I'd like to flip it around and define a short list of hard "NO" rules.
> For starters:
> - PCBA Type must be Economic (Standard is a NO).
> - Stock must be at least 500 (under 500 is a NO).
> Does that approach make sense? And are there any other hard "NO" rules you think clearly apply to this board?

**GEMINI:**
Yes — flipping to a short list of hard **"NO" rules** is much cleaner and fits both **strict simplicity** and the ANDON workflow far better than a long shopping checklist.

### On Your Two Rules
- **No `Standard` PCBA (`Economic` only):** Great rule. It automatically locks in single-sided Top SMD and keeps costs down. *(One thing to verify early: `ATtiny1616-MNR` is a 3×3 mm `VQFN-20` with fine pitch — confirm it qualifies for Economic PCBA, and expect the 4 THT female headers to be hand-soldered if Economic doesn't cover them cleanly.)*
- **No stock `< 500`:** Also great. It protects against part-disappearance surprises — and if one of the two locked ICs (`ATtiny1616-MNR` or `CH342K`) happens to dip under 500, that cleanly triggers an Andon stop instead of a quiet gamble.

---

### Suggested Complete List (6 Hard "NO" Rules)

Adding just **4 more** covers the real failure/bloat traps without over-complicating things:

1. **No `Standard` PCBA** — `Economic` only (single-sided Top SMD).
2. **No stock `< 500`** — pull the Andon cord if a core IC is under 500.
3. **No `Extended` if a `Basic` or `Preferred` equivalent works** — keeps setup fees and BOM bloat out.
4. **No passives/LEDs smaller than `0603`** — keeps `G10` visual inspection and rework easy on an UNO-sized board.
5. **No `Y5V` or `< 10 V` capacitors** — avoids poor DC-bias derating and tight voltage margin on the 5 V rail.
6. **No part without a manufacturer PDF + matching EasyEDA footprint** — blocks mystery clones and bad QFN/USB-C footprints.

*(Everything else — like LED brightness, PTC resistance drop, or USB-C pin accessibility — can just be checked normally when picking each individual part, rather than bloating the rule list.)*

Want me to drop these 6 rules into Section 3 of `discussion.md`?

---

## Turn 9 — Documenting PART_SELECTION_RULES.md (`16:05`)

**DEV:**
> Thank you — let's adopt those 6 rules.
> Please document them clearly as our part-selection criteria in a Markdown (.md) file.

**GEMINI:**
Created PART_SELECTION_RULES.md
Edited discussion.md

Done! Created `PART_SELECTION_RULES.md` with the 6 hard **"NO"** rules (plus the brief early-check reminders for `ATtiny1616-MNR` Economic PCBA eligibility/stock, THT female headers, and BOM value reuse), and linked it in Section 3 of `discussion.md`.

Ready whenever you want to pull and verify the official **`ATtiny1616-MNR`** and **`CH342K`** datasheets next.

---

## Turn 10 — Drafting the Datasheet Verification Plan (`16:07`)

**DEV:**
> I've created a PLAN directory — please draft a plan for collecting and verifying the datasheets.

**GEMINI:**
Ran check PLAN directory contents
Created DATASHEET_VERIFICATION_PLAN.md

Drafted `PLAN/DATASHEET_VERIFICATION_PLAN.md` in `PLAN/`.

### Outline
1. **Scope & storage:** Primary focus on `ATtiny1616-MNR` (`VQFN-20`), `CH342K` (`ESSOP-10`), and `megaTinyCore` `SerialUPDI` docs — stored in `DATASHEETS/` with document ID/revision logged. Secondary parts (`USB-C`, `PTC`, `ESD`) follow after primary passes.
2. **Source priority:** Official manufacturer PDFs only (LCSC mirror only to cross-check matching revision; reject snippets/mirrors).
3. **6-step flow:**
   - **Step 1:** Fail-fast JLCPCB sanity check against `PART_SELECTION_RULES.md` (`Economic PCBA` + `stock ≥ 500`, exact package/LCSC ID).
   - **Step 2:** Collect official PDFs (+ `ATtiny1616` errata; watch for English vs. Chinese `CH342` revision lag).
   - **Step 3:** Verify `ATtiny1616-MNR` (`VQFN-20` pinout, `EP`, full `PORTMUX`, internal `VREF`, `PA0`/`UPDI`, decoupling & current limits, land pattern, errata).
   - **Step 4:** Verify `CH342K` (`ESSOP-10` pinout, `EP`, `VDD5`/`VIO`/`V3`, USB transceiver/speed, `UART0`/`UART1` enumeration order & drive, land pattern).
   - **Step 5:** Cross-check `SerialUPDI` single `4.7 kΩ` resistor vs. diode+resistor against both datasheets and `megaTinyCore` docs.
   - **Step 6:** Write a concise verified summary with exact PDF page/table citations + proposed `D0–D13`/`A0–A5` pin map (showing the **3 `N.C.` pins**).
4. **Andon stop triggers & exit criteria:** Explicit stop rules before moving on to the remaining `G0` Parts Shelf.

Let me know if you want to adjust anything in the plan, or if you'd like me to start executing Step 1 & Step 2.

---

## Turn 11 — Checking Secondary Power/USB Parts to Promote (`16:12`)

**DEV:**
> Are there any other ICs or parts — for example around receiving 5 V from USB — whose datasheets we should also collect here?
> If so, I'd like to gather them now as well; if not, that's fine too.

**GEMINI:**
**Good news on the architecture first:** You do **not** need any extra IC to receive 5 V from USB Type-C. Because `AT16-UNO` is a plain **5 V / 500 mA sink** with no barrel jack, no `VIN`, and no `3.3V` rail:
- **No USB PD / sink controller IC** (e.g., no `CH224K` / `FUSB302`) — two `5.1 kΩ` pull-downs on `CC1`/`CC2` are all USB-C requires for 5 V.
- **No power-mux / ideal-diode IC** — there is only one power source.
- **No voltage regulator IC** — `3.3V` is omitted.

### The 3 Other Datasheets Worth Collecting Now

Besides **`ATtiny1616-MNR`** and **`CH342K`**, I would promote these 3 from "secondary" into the **current collection round** (as soon as you pick concrete LCSC candidates under the 6 rules in `PART_SELECTION_RULES.md`):

1. **16-pin USB Type-C receptacle** *(high priority)*
   - Verify exact pin numbering (`A/B` mirror pins, `CC1`/`CC2`, `D+`/`D-`, `VBUS`, `GND`), **shield-tab / NPTH slot geometry**, **board-edge overhang**, and `VBUS` current rating. Bad USB-C footprints are a classic first-spin failure.
2. **USB ESD protection IC** (e.g., `USBLC6-2SC6` or equivalent) *(high priority)*
   - Verify exact pinout (flow-through pins differ across equivalents), **`V_RWM ≥ 5 V`** on `VBUS`, clamping voltage, and low `D+`/`D-` capacitance for USB Full-Speed (12 Mbps).
3. **`500 mA` PTC resettable polyfuse** *(high priority)*
   - Verify **`I_hold = 500 mA`**, **`I_trip`**, temperature derating, voltage rating (`≥ 6 V–16 V`), and **`R_max`** (determines voltage drop on the 5 V rail under load).

### Quick Checks / Conditional Only
- **LEDs (`PWR`, `L`, `TX`, `RX`):** Just check the LCSC datasheet snippet for **`V_F`**, **brightness (`mcd`)** at low current, and **cathode polarity marking** (polarity marks vary across vendors).
- **Schottky diode (e.g., `BAT54`):** **Only if** Step 5 rules out the single `4.7 kΩ` `SerialUPDI` resistor — skip it for now.
- **Resistors, caps, and `2.54 mm` female headers:** Quick JLCPCB listing check is enough; no need to collect full PDFs unless a drawing looks suspicious.

*(Right now these 3 parts sit under "Secondary" in `PLAN/DATASHEET_VERIFICATION_PLAN.md`.)* Want me to promote **USB-C 16P**, **USB ESD**, and **`500 mA` PTC** into the primary collection scope in `PLAN/DATASHEET_VERIFICATION_PLAN.md` (and then start pulling/verifying the PDFs)?

---

## Turn 12 — Downloading & Verifying Primary Datasheet PDFs (`16:15`)

**DEV:**
> Sounds good — approved.
> Please promote those three items from Secondary into the primary scope, and proceed with pulling and verifying the PDFs.

**GEMINI:**
Edited DATASHEET_VERIFICATION_PLAN.md
Ran create DATASHEETS directory
Searching site:ww1.microchip.com ATtiny1616 datasheet PDF DS40001893 OR DS40002204 OR errata
Searched site:wch-ic.com OR site:wch.cn CH342DS1.PDF CH342K datasheet
Searched JLCPCB LCSC ATtiny1616-MNR CH342K part number stock basic extended
Searched JLCPCB basic preferred "TYPE-C-31-M-12" OR "KH-TYPE-C-16P" "USBLC6-2SC6" "0805" OR "1206" 500mA PTC C*
Searched site:github.com/SpenceKonde/megaTinyCore OR site:github.com/SpenceKonde/AVR-Guidance SerialUPDI resistor 4.7k diode
Searched "ATtiny1616" "DS40001893" OR "DS40002204" datasheet pdf microchip
Searched "CH342DS1.PDF" direct download url wch-ic wch.cn
Searched "TYPE-C-31-M-12" C165948 datasheet pdf stock jlcpcb lcsc
Searched "USBLC6-2SC6" datasheet pdf STMicroelectronics OR JLCPCB basic preferred equivalent
Searched JLCPCB "C66452" OR "C968441" OR "SMD0805-050" datasheet pdf Rmax basic preferred stock
Ran check curl and PDF tools
Searched "DS40002204" filetype:pdf microchip ATtiny1614 ATtiny1616 ATtiny1617
Searched "DS80000748" OR "DS80000" ATtiny1616 errata pdf microchip
Searched "TYPE-C-31-M-12" filetype:pdf datasheet
Searched "C968441" OR "JK-SMD0805-050-16" OR "MF-NSMF050" filetype:pdf datasheet
Searched site:github.com/SpenceKonde/AVR-Guidance "SerialUPDI" "CH340" "CH342" OR "4.7k" "470" "Schottky"
Ran download ST USBLC6-2 and probe WCH CH342 PDF
Ran probe Microchip, WCH, and LCSC PDF URLs
Searched JLCPCB "BAT54" OR "BAT54WS" OR "BAT54HT1G" "C*" basic preferred stock
Searched "ATtiny1614/1616/1617 Silicon Errata" microchip DS80000 OR DS4000 pdf
Ran download PDFs from LCSC and check Microchip direct
Ran check JLCPCB SMT stock and tier
Ran check Basic/Preferred alternatives on JLCPCB
Analyzed Microchip_ATtiny1616_C507118.pdf pages 1–5
Analyzed WCH_CH342_C2826608.pdf pages 1–8
Analyzed HRO_TYPE-C-31-M-12_C165948.pdf page 1
Analyzed ST_USBLC6-2.pdf pages 1–5
Analyzed Jinrui_JK-SMD0805-050-16_C968441.pdf pages 1–6
Analyzed Microchip_ATtiny1616_C507118.pdf pages 15–18
Analyzed Microchip_ATtiny1616_C507118.pdf pages 136–141
Analyzed WCH_CH342_C2826608.pdf page 6
Analyzed Jinrui_JK-SMD0805-050-16_C968441.pdf page 2
Analyzing TECHFUSE_SMD0805-050_C66452.pdf
Analyzed ST_USBLC6-2.pdf pages 6–8
Ran check 1N5819WS PDF and 1206 500mA PTC options
Analyzed Microchip_ATtiny1616_C507118.pdf pages 6–11
Analyzed WCH_CH342_C2826608.pdf pages 7–8
Ran check installed Python PDF libraries
Analyzed Microchip_ATtiny1616_C507118.pdf pages 552–553
Analyzed Microchip_ATtiny1616_C507118.pdf page 561
Analyzed Microchip_ATtiny1616_C507118.pdf pages 508–512
Analyzed Microchip_ATtiny1616_C507118.pdf page 573
Analyzed Microchip_ATtiny1616_C507118.pdf pages 620–623
Ran download 1N5819WS and 1206 PTC PDFs
Analyzed PTC_1206_nSMD050-16V_C70075.pdf pages 1–2
Analyzed Hottech_1N5819WS_C191023.pdf pages 1–2
Analyzed Microchip_ATtiny1616_C507118.pdf page 567
Analyzed Microchip_ATtiny1616_C507118.pdf page 625
Ran search ATtiny1616 PDF for decoupling and UPDI rules
Searched site:github.com/SpenceKonde/megaTinyCore "ATtiny1616" "PIN_PA" OR "arduino pin" mapping "D0" "D1" "TX" "RX"
Ran extract ATtiny1616 pinout, PORTMUX, and UPDI pages
Ran extract CH342, USBLC6-2 text and render USB-C drawing
Ran fetch megaTinyCore txy6 pins_arduino.h and UPDI doc
Analyzed hro_typec.png
Ran extract ATtiny1616 PORTMUX CTRLB/C/D details
Ran extract CH342 pages 3-4 details
Ran fetch megaTinyCore txy6 pin table and SerialUPDI connections
Ran download and read Nexperia BAT54C datasheet
Ran remove truncated/temp files and list DATASHEETS
Created DATASHEET_VERIFICATION.md
Edited AT16-UNO_CONCEPT.md
Edited discussion.md

All primary datasheets have been downloaded into `DATASHEETS/` and verified against the live JLCPCB/LCSC catalog and `megaTinyCore` / `AVR-Guidance` references. Full citation-backed findings and the proposed pin map are in `DATASHEET_VERIFICATION.md`.

### What Passed & Was Updated
- **PDFs saved & verified in `DATASHEETS/`:** `ATtiny1616-MNR` (`C507118`, `40001997C`), `CH342K` (`C2826608`, `CH342 手册 1E`), `TYPE-C-31-M-12` (`C165948`, Rev A), `USBLC6-2SC6` (`C7519`, `DS4260 Rev 7`), `nSMD050-16V` (`C70075`, `1206`, `16 V`), and `BAT54C,215` (`C37704`, Nexperia, JLCPCB **`Preferred`**). *(Also kept `C968441` and `C191023` PDFs for comparison; removed the truncated `C66452` download.)*
- **Docs updated:** `PLAN/DATASHEET_VERIFICATION_PLAN.md`, `AT16-UNO_CONCEPT.md`, and `discussion.md`.

### Key Catches From the Real PDFs
1. **`SerialUPDI` — switch away from `4.7 kΩ`:** Official `AVR-Guidance` (`UPDI/jtag2updi.md`) explicitly warns that **`4.7 kΩ` is not appropriate** for SerialUPDI and recommends **`BAT54C` + `470 Ω`**. `BAT54C,215` (`C37704`) is a JLCPCB **`Preferred`** part (`695,694` in stock, `≤ 10 pF`, `≤ 2 µA`, `≤ 320 mV` @ `1 mA`).
2. **PTC catch (`C968441` rejected):** `JK-SMD0805-050-16`'s attached datasheet PDF only lists **`V_max = 6 V`** (contradicting `-16`) and `R1_max = 0.85 Ω`. **`nSMD050-16V` (`C70075`, `1206`)** matches its `16 V` spec and lowers `R1_max` to `0.70 Ω` — still note that `ATtiny1616` `20 MHz` requires **`VDD ≥ 4.5 V`**, so at worst-case `500 mA` + `4.75 V` USB host (`4.40 V`), margin is tight (fine at typical loads or `10 MHz`).
3. **`CH342K` hard rules:** **Do NOT** put series resistors on `UD+`/`UD-`; decouple `V3` with `0.1 µF` only, and `VDD5`/`VIO` with `1 µF` (`0.1 µF` also shown on p. 8). `RXD1` has an internal `~150 µA` pull-up to `VIO = 5 V` (helpful for `UPDI`). OS enumeration order (`UART0` vs `UART1`) is **not stated** in `1E` → verify in `G10`.
4. **Proposed pin map (`D4`, `D7`, `D8` = `N.C.`):** Uses **100% stock `megaTinyCore` defaults (`PORTMUX = 0`)** for `USART0` (`D0/D1`), `SPI0` (`D10–D13` + `L` LED), and `TWI0` (`A4/A5`), keeping `A0–A3` analog (`PA5–PA7`, `PB4`).

### Needs Your Sign-Off / Quick Manual Check
1. **Sign off on the proposed pin map** (`D4`, `D7`, `D8` = `N.C.`) and **`BAT54C,215` (`C37704`) + `470 Ω`** for `SerialUPDI` in `DATASHEET_VERIFICATION.md`.
2. **Manual browser checks** (blocked from `curl` / absent from public API):
   - Optional: download Microchip **`DS80000886` errata** & newer **`DS40002204`** datasheet from Microchip's product page (`HTTP 403` via `curl`).
   - Confirm in JLCPCB's order screen that `C507118` (`0.40 mm` pitch `VQFN-20`), `C2826608`, and `C165948` qualify for **Economic PCBA**, and check `C70075` live JLCPCB SMT stock.

Let me know once you've reviewed those, and we can finish the remaining `G0` Parts Shelf (`LEDs`, `headers`, `passives`) or move into `G1`.

---

## Turn 13 — Pin Map Sign-off & DS80000886C Errata Review (`16:33`)

**DEV:**
> Approved on item 1 — let's lock the proposed pin map (and BAT54C + 470 Ω for SerialUPDI).
> I also downloaded the errata to:
> DATASHEETS/ATtiny1614-16-17-SilConErrataClarif-DS80000886C.pdf
> Please review it and update our docs.
> Afterward, feel free to point out any other concerns or awkward points you notice.

**GEMINI:**
Ran extract full text of DS80000886C errata PDF
Ran read DS80000886C errata details and clarifications
Ran read DS80000886C TWI, USART, and clarification pages
Edited DATASHEET_VERIFICATION.md
Edited AT16-UNO_CONCEPT.md
Edited discussion.md

Reviewed `DATASHEETS/ATtiny1614-16-17-SilConErrataClarif-DS80000886C.pdf` (Rev C, 09/2021, 22 pp.) and updated all three docs (`DATASHEET_VERIFICATION.md`, `AT16-UNO_CONCEPT.md`, `discussion.md`) with the errata notes and your locked decisions (**pin map `D4`/`D7`/`D8 = N.C.`** and **`BAT54C,215` + `470 Ω` `SerialUPDI`**).

---

### `DS80000886C` Errata Verdict: **No Hardware Blockers**
- **Zero PCB/schematic impact:** No `UPDI` errata, no `SPI0` errata, and no pinout/electrical changes affecting `AT16-UNO` (covers silicon Rev. A & Rev. B).
- **Great factory-default confirmation (§3.1.1, p. 14):** `FUSE.SYSCFG0` ships as **`0xF6` (`RSTPINCFG = 0b01`)** — fresh chips from PCBA come **already in `UPDI` mode** (no 12 V programmer needed on first boot). *(Minor typo inside Microchip's own table: `FUSE.OSCCFG` lists `0x10` hex / `0b00000010` binary; `FREQSEL = 0b10` = 20 MHz default.)*
- **Firmware-only quirks noted** (handled in `megaTinyCore` / user code): `Device 2.2.1` (don't set `OSCLOCK = 1`), `ADC 2.4.x`, `TWI 2.10.x`, `USART 2.11.x`, and timer quirks (`TCA`/`TCB`/`TCD`), plus `USART 3.3.1` clarification (double-buffered `TXDATA`).

---

### Other Concerns & Awkward Points I Noticed

1. **`TX` / `RX` LEDs on `CH342K` (worth deciding before `G2`):**
   - Unlike the UNO's `ATmega16U2`, **`CH342K` (`ESSOP-10`) has no dedicated `TXLED`/`RXLED` or `ACT#` pin.**
   - So `TX`/`RX` LEDs must hang **directly off `TXD0` and `RXD0`** (active-LOW from `5V` since both idle HIGH). At `~1–2 mA` both chips easily drive them, **but** any shield/circuit driving `D1`/`PB2` sees that pull-up LED load.
2. **Missing `1 kΩ` series resistors on `UART0` (`D0`/`D1`):**
   - Classic UNO puts `1 kΩ` between the USB bridge and `D0`/`D1` so an external shield driving `D0` won't fight the bridge's push-pull `TXD0` output at full short-circuit current. Right now our diagram connects `CH342K TXD0/RXD0` straight to `D0`/`D1` — adding two **`1 kΩ`** (`0603` Basic) series resistors (and putting the `TX` LED on the `CH342K` side!) is tiny, cheap, and much safer. *(Flagged in `discussion.md`.)*
3. **Silkscreen vs. `megaTinyCore` pin numbers:**
   - Because we skipped a custom `pins_arduino.h`, `D0` = `PB3` (`megaTinyCore` pin `6`), `D13` = `PA3` (`16`), `A0` = `PA5` (`A5` in `megaTinyCore`), etc. Plan to print **port names alongside UNO labels** in `G8` (e.g., `D13/PA3`, `D0/PB3`) so sketches using `PIN_PA3` don't confuse users.
4. **PWM pin expectations:**
   - Default `megaTinyCore` `analogWrite()` uses `TCA0` on `PB0–PB2`, `PA3–PA5` (some shared with `I²C`/`UART`/`SPI`/`A0`). `D3` (`PB5`), `D5` (`PC0`), `D6` (`PC1`), and `D9` (`PC3`) provide PWM via alternate `PORTMUX` / `TCD0` — no hardware issue, just worth documenting honestly.
5. **Minor doc-version lag:**
   - `DS80000886C` targets the newer combined datasheet **`DS40002204`**, while our local full datasheet is `40001997C` (2019 preliminary). Zero conflicts on any pins/limits we checked, and `§3.1.1` already fixed the fuse table mismatch.
6. **`5 V` drop at worst-case `20 MHz` + `500 mA`:**
   - Already noted in `DATASHEET_VERIFICATION.md`: fine at typical bench USB (`~5.0 V`, `< 200 mA` → `4.86–4.97 V`), tight only at `4.75 V` min USB × `500 mA` × `0.70 Ω` (`4.40 V` vs. `4.5 V` floor for `20 MHz`).

If you're happy with the next small call — **(a)** `1 kΩ` series resistors on `UART0` + `TX`/`RX` LEDs (or drop `TX`/`RX` LEDs for even stricter simplicity?) and **(b)** picking the remaining `0603` Basic passives/LEDs + female headers — we can wrap up `G0` cleanly.

---

## Turn 14 — UART0 1 kΩ Resistors & Full G0 Parts Shelf (`16:40`)

**DEV:**
> Thank you. Simplicity matters, but cutting corners into fragile territory isn't good either.
> Let's go with the safer recommended option (adding the two 1 kΩ series resistors on UART0) and move ahead — I approve the current direction.

**GEMINI:**
Ran query JLCPCB Basic passives, LEDs, headers, and C70075
Edited AT16-UNO_CONCEPT.md
Analyzed task-186.log:L1-50
Ran search JLCPCB Basic 0603 LEDs
Created G0_PARTS_SHELF.md
Edited discussion.md

Locked in the **two `1 kΩ` series resistors on `UART0`** (with `TX`/`RX` LEDs on the `CH342K` side) and completed the full **`G0` Parts Shelf** against all 6 hard **"NO"** rules:

- **`G0_PARTS_SHELF.md`** (new) — **16 unique SMD lines** (Top side only):
  - **5 `Extended`:** `ATtiny1616-MNR` (`C507118`), `CH342K` (`C2826608`), `TYPE-C-31-M-12` (`C165948`), `USBLC6-2SC6` (`C7519`), `nSMD050-16V` (`C70075`, **8,099** live JLCPCB SMT stock).
  - **1 `Preferred`:** `BAT54C,215` (`C37704`).
  - **10 `Basic`:** `100 nF` `50 V X7R`, `1 µF` `50 V X5R`, `10 µF` `25 V X5R` (`0805`), `5.1 kΩ`, `470 Ω`, `1 kΩ`, **`3.3 kΩ`** (shared across all 4 LEDs — gives `> 0.6 V` margin below `CH342K V_IL = 1.5 V` on `RXD0`), plus `0805` `Basic` LEDs (`KT-0805G` Green `PWR`, `KT-0805Y` Yellow `L`, `NCD0805R1` Red `TX`/`RX`).
  - **DNP / hand-solder:** `2× 1×6` + `2× 1×8` `2.54 mm` female headers (keeps PCBA 100% single-sided Top SMD).
- Updated `AT16-UNO_CONCEPT.md` and `discussion.md`.

### Only 2 Items Left Before `G0 → G1`
1. Confirm in JLCPCB's order screen that `C507118` (`0.40 mm` pitch `VQFN-20`), `C2826608`, and `C165948` qualify for **Economic PCBA**.
2. Confirm your **EasyEDA Pro `.eprj3` project folder** and live MCP session so we can start **`G1` (3-sheet architecture & naming)**.

*(Also note: I have not yet pulled LED PDFs to verify cathode polarity markings on `C2297`/`C2296`/`C84256` — we should double-check those before locking `G8` silkscreen.)*

---

## Turn 15 — JLCPCB Order Screen Check & G0 Status Report (`16:51`)

**DEV:**
> I've summarized my check results in memo/check_jlcpcb_order_screen.md — please review it.
> Please do not move on to G1 yet; instead, write a G0 status report in REPORT/.

**GEMINI:**
Analyzed check_jlcpcb_order_screen.md:L1-18
Ran inspect workspace, memo, and REPORT directories
Created G0_STATUS_REPORT.md
Edited discussion.md
Edited G0_PARTS_SHELF.md
Edited G0_STATUS_REPORT.md

Reviewed `memo/check_jlcpcb_order_screen.md` and wrote the `G0` status report to `REPORT/G0_STATUS_REPORT.md` (staying at **`G0`** — no `G1` work started).

### Quick Summary
- **All 3 checked components passed:** `C507118` (`ATTINY1616-MNR`, `10,156`), `C2826608` (`CH342K`, `9,845`), and `C165948` (`TYPE-C-31-M-12`, `187,432`) are all **`Economic and Standard`**, **`SMT Assembly`**, and well above the `≥ 500` stock rule.
- Synced those checkmarks into `discussion.md` and `G0_PARTS_SHELF.md` (also noted your good reminder to reconfirm full-board `Economic` eligibility once BOM + CPL are uploaded in `G9`, plus an optional quick look at `C7519` and `C70075`).
- **Only remaining `G0` exit item:** create/confirm your **EasyEDA Pro `.eprj3` project folder** and verify a **live MCP session** — ready whenever you give the go-ahead for `G1`.

---
