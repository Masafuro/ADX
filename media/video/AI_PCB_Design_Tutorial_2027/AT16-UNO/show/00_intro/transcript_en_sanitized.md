# AI PCB Design Tutorial 2027 — No.1 Session Transcript (AT16-UNO, G0)

- **Episode**: No.1 — *Intro: Designing the Board Concept*
- **Board**: AT16-UNO (Arduino UNO-compatible, ATtiny1616-MNR + CH342K)
- **Tools**: EasyEDA Pro (via MCP) × Google Antigravity IDE
- **Date**: 2026-12-23
- **ANDON Cheat Sheet (EN / JA)**: https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be
- **Repository**: https://github.com/Masafuro/AI-PCB-Design-Tutorial-2027
- **Project site**: https://arle.cc

> Verbatim English session log from the Gate G0 concept discussion. Local MCP session/endpoint identifiers have been replaced with `<redacted>`.

---

## Turn 1 — Load ANDON Cheat Sheet (`18:17`)

**DEV:**
> I have our PCB design workflow guidelines in this GitHub Gist:
> https://gist.github.com/Masafuro/6642a8a8c2622ace4edcfb3324fbb6be
>
> Please download and read the English version (`ANDON_PCB_CHEATSHEET_EN.md`).

**GEMINI:**
I've downloaded `ANDON_PCB_CHEATSHEET_EN.md` (95 lines, 7,637 bytes) into the workspace and read it thoroughly.

Key takeaways I'll follow:

- **Golden Rules**: Stop and pull the Andon cord instead of brute-forcing (especially on 2nd-round rework, tangled routing, rule exceptions, or datasheet conflicts); fix root causes at their owning gate rather than rewriting upstream decisions; verify against real manufacturer datasheet PDFs; keep one concern per gate (locking passed gates, including copper before G8); and present clear summaries/visuals at each pause.
- **Gate Rail (G0 → G9 + G10)**: Sequential checkpoints from Concept & Parts Shelf (G0) through Release & Audit (G9) and post-fab Bring-Up (G10), with the two critical stops at G2 → G3 (schematic review) and G8 → G9 (silk/DRC 0/0/0/3D review).
- **Optional Conventions**: `[<Tag>_]<Prefix><PP><EE>` naming (`N_` Near, `K_` Kelvin), One Net, One Rule (simple widths or 0 Ω resistor for Light profile; BOM-excluded net-ties for advanced boards), and Light-profile cadence for simple 1–2 layer boards.

I'm ready to begin at G0 whenever you'd like to share the AT16-UNO concept (and let me know if you want me to check EasyEDA Pro MCP connectivity now).

---

## Turn 2 — EasyEDA Pro MCP Connectivity Check (`18:19`)

**DEV:**
> Please check connectivity to the EasyEDA Pro MCP server.

**GEMINI:**
The EasyEDA Pro MCP server is connected and healthy.

doctor check:

- `endpoint`: `<redacted>`
- `connected`: `true`
- `bridgeVersion`: `4.1.105.0339a6cd`
- `versionMatch`: `true`
- `resultChannel`: `true`

Active session (`session.list`):

- `sessionId`: `<redacted>`
- `title`: `JLCEDA Pro - V4.1.105` (origin: user, status: alive, headless: false, path: null — no project currently open)

Ready to move into G0 whenever you share the board concept and any target specs/requirements!

---

## Turn 3 — Concept Critique (`18:22`)

**DEV:**
> Let's start working on the board concept. This time, I want to develop an Arduino UNO-compatible board.
> Unlike the official board, though, I plan to base it on the ATtiny1616-MNR.
> First, do you see any concerns, awkward points, or potential issues with this idea?

**GEMINI:**
Good catch to pause here at G0 — an ATtiny1616-MNR UNO-form-factor board is very doable and fun (tiny, cheap, 1.8–5.5 V, modern tinyAVR peripherals, megaTinyCore support), but it cannot be a 100% 1-to-1 Arduino UNO R3 clone.

Here are the main concerns and awkward points to resolve before we lock the concept:

### 1. Pin Count Deficit (Biggest Structural Issue)
- Arduino UNO R3 exposes 20 GPIOs (D0–D13 + A0–A5), plus dedicated RESET and AREF (22 MCU signal pins total).
- ATtiny1616-MNR is a 20-pin package (VDD, GND, plus EP): it has only 18 I/O pins total (PA0–PA7, PB0–PB5, PC0–PC3) — and only 17 usable GPIOs if PA0 stays reserved for UPDI.
- That leaves us 2 to 5 header pins short (some UNO shield pins will have to be NC, shared/bridged, or repurposed — e.g., duplicating A4/A5 onto the R3 SDA/SCL pins, leaving other positions unconnected or jumper-selectable).

### 2. UPDI vs. RESET & Auto-Reset / Bootloader UX
- ATtiny1616 has no native USB and uses 1-wire UPDI (PA0), not classic AVR ISP (MOSI/MISO/SCK/RESET).
- PA0 is a 3-way trade-off (UPDI / RESET / GPIO):
  - Keeping PA0 as UPDI makes programming dead simple, but the onboard RESET button and UNO shield RESET pin won't act as a hardware reset directly.
  - Reconfiguring PA0 as hardware RESET via fuse locks you out of standard low-voltage UPDI programmers (you'd need a 12 V HV pulse to reprogram).
- USB/programming strategy choices:
  - Onboard USB-UART bridge wired for SerialUPDI (simple, no bootloader needed, keeps full 16 KB Flash; Serial monitor requires either a switch/second bridge or a shared mux).
  - Onboard USB-UART + Optiboot (closest to UNO upload UX, uses a slice of the 16 KB Flash, and auto-reset design needs extra care with PA0).
  - External UPDI header (no onboard USB chip at all — simplest board, less UNO-like).

### 3. Peripheral & PORTMUX Pin-Mapping Collisions
- ATtiny1616 has 1× USART, 1× SPI, and 1× TWI (I²C), with fixed default/alternate pin pairs controlled by PORTMUX.
- Matching UNO's standard shield locations simultaneously (D0/D1 UART, D10–D13 SPI, A4/A5 I²C, 6× PWM on D3/5/6/9/10/11, AREF vs VREFA on PA5) will be tight and cannot match every shield pin.
- **Andon note**: Quick web search snippets showed conflicting PORTMUX/package-pin details across VQFN-20 vs SOIC-20. Per our G0 rule, we must verify every pin against the official Microchip ATtiny1616 datasheet PDF before locking the pin map.

### 4. Memory, Clock & Software Compatibility
- Flash: 16 KB vs. ATmega328P's 32 KB (half — SRAM matches at 2 KB, EEPROM is 256 B vs. 1 KB).
- Clock: No external high-speed crystal oscillator pins (internal 16/20 MHz RC oscillator, optional 32.768 kHz TOSC crystal, or single-pin EXTCLK on PA3). Internal RC works well for normal use, though check baud/timing tolerance if precision matters.
- Code compatibility: It's not register-compatible with ATmega328P. Standard Arduino API sketches work via megaTinyCore, but libraries poking `PORTB`/`DDRD`/`TCCR*` directly won't compile without porting.

### 5. VQFN-20 (ATtiny1616-MNR) Package & Assembly Constraints
- The `-MNR` is a 3 × 3 mm VQFN-20 with 0.4 mm pitch and an exposed center pad (GND).
- Great for footprint/cost (and PCBA reflow), but harder to hand-solder, inspect, or probe than SOIC-20 (ATtiny1616-SNR), and requires careful stencil/exposed-pad via handling and compact 2-layer fan-out. (No issue if you plan reflow/PCBA!)

### 6. Minor Shield / Power Details
- Operating voltage is 1.8–5.5 V, so standard 5 V UNO logic works natively (and optionally 3.3 V / 5 V selectable logic is easy to add if useful).
- Still need to decide: USB connector (Type-C vs Type-B), barrel jack / VIN regulator (or USB-only), and 3.3 V rail current budget.

### Open G0 Decisions to Lock Before Proceeding
1. What level of "UNO-compatible" do you want? (e.g., mechanical outline + power/I²C/SPI/UART shields where possible, with a few NC pins — and which header pins matter most?)
2. Programming & USB approach: Onboard USB-C (SerialUPDI vs. Optiboot vs. dedicated UPDI+UART bridge/switch) or external UPDI header only?
3. Package: Stick with ATtiny1616-MNR (VQFN-20, 3×3 mm) for PCBA/reflow, or consider SOIC-20 for easier hand assembly?
4. Power / Logic voltage: Fixed 5 V (IOREF = 5 V, plus 3.3 V LDO rail), or 5 V / 3.3 V selectable? With or without VIN / DC barrel jack?
5. PA0 / RESET trade-off: Keep PA0 permanently as UPDI (safest), or expose a jumper/HV-reset strategy?

Once you share your preferences on those, I'll pull the official Microchip ATtiny1616 datasheet PDF and draft a verified G0 parts shelf and pin-mapping options table!

---

## Turn 4 — Direction, CH342K, USB-C & 5 V (`18:30`)

**DEV:**
> Thank you — those are very sharp points.
> First, I want to follow the original (first-generation) Arduino UNO pin layout as closely as possible. The board outline and pin sockets will use the UNO form factor, running at 5 V GPIO logic. As you pointed out, we will likely run short on GPIOs; in that case, we'll keep the standard Arduino UNO pin sockets and leave a few pins as N.C.
> For programming and serial, I want to use a CH342K to connect both UPDI and USART straight through a single USB Type-C port.
> For packaging and assembly, this board will be assembled via JLCPCB PCBA, so we don't need to plan for hand-soldering.
> Power can be fixed at 5 V. No DC barrel jack is needed — just a single USB Type-C port, limited to a standard 5 V / 500 mA class supply from a PC.
> As for the PA0 trade-off, I think choosing the CH342K resolves that issue — what do you think?

**GEMINI:**
Yes — CH342K is a really smart fit here and solves the biggest half of the PA0 trade-off cleanly. Here is how it plays out, plus the two things it doesn't solve automatically:

### What CH342K Solves Completely
- **Simultaneous UPDI + Serial over one USB-C cable** — two independent COM ports (UART0 for USART0 Serial Monitor, UART1 for SerialUPDI programming). No mode switch, no unplugging.
- **No Optiboot required** — saves precious Flash on the 16 KB ATtiny1616 and avoids the classic DTR auto-reset circuit (which is fortunate, because CH342K in ESSOP-10 does not break out DTR or RTS anyway).
- **Safe reprogramming** — keeping PA0 permanently in UPDI mode means you can't accidentally lock yourself out of low-voltage programming.
- **PCBA-friendly** — built-in oscillator (no external crystal), VIO can tie straight to 5 V, and ESSOP-10 with exposed GND pad is easy for JLCPCB.

### What CH342K Does Not Solve
- **Hardware RESET button & UNO header RESET pin**:
  - With PA0 kept in UPDI mode, pulling PA0 to GND will not reset the MCU core (it only disturbs UPDI).
  - Options if we decide what to do about RESET:
    - Drop hardware RESET (leave header pin N.C.) — simplest and cleanest; SerialUPDI handles reset automatically on upload.
    - Power-cycle reset button on VBUS / 5 V — cuts power to both chips (note: cutting only ATtiny1616 VDD risks back-powering through CH342K's I/O pins; cutting VBUS avoids back-powering but briefly re-enumerates USB on the PC).
    - 12 V HV reset pulse circuit — complex/overkill unless true shield RESET is mandatory.
- **Still 17 usable GPIOs** (PA0 stays UPDI) — we'll still leave a few UNO header pins as N.C. as you planned.

### Two CH342K + SerialUPDI Design Gotchas to Flag Now
- **No LEDs on UART1 (UPDI)!** Put TX/RX indicator LEDs only on UART0 (the normal Serial port). LED leakage on the SerialUPDI TXD1/RXD1 diode/resistor bridge breaks UPDI signaling.
- **USB-C CC1/CC2 + Polyfuse**: Add two 5.1 kΩ pull-downs on CC1/CC2 (required for 5 V from USB-C hosts) and a 500 mA polyfuse on VBUS (plus ESD protection on D+/D-).
- **Two COM ports on the host**: Totally normal for CH342K (e.g., port A = Serial Monitor, port B = SerialUPDI); we'll label the usage clearly in the docs / silkscreen later.

### Quick Final Check to Lock G0
Just confirm these 4 small details and I'll lock G0 and pull the official ATtiny1616 & CH342K datasheet PDFs to verify the exact pinout and draft the G0 parts shelf:

1. **Header footprint**: Strict Rev1/Rev2 (6 / 6 / 8 / 8 pins — no IOREF, NC, or duplicate SDA/SCL) or UNO R3 / 1.0 (8 / 6 / 8 / 10 pins — adds IOREF, NC, duplicate SDA/SCL)? (You said "original first-generation", so I want to be 100% sure before placing sockets!)
2. **RESET button / header pin**: Leave RESET as N.C. (rely on SerialUPDI reset), or add a whole-board VBUS power-cycle button?
3. **3.3 V pin on the power header**: Include a small 3.3 V LDO (like the classic UNO's 50–150 mA rail) for shield compatibility, or leave 3.3 V as N.C.?
4. **LEDs**: Keep standard PWR (5 V), L (D13), and TX/RX (on UART0 only)?

Once you confirm those, we'll fetch the official datasheets and finalize G0 (Concept & Parts Shelf) with a verified pin-mapping proposal!

---

## Turn 5 — Rev1 vs. Rev2 & Board Concept Doc (`18:37`)

**DEV:**
> Thank you. For the header footprint, I know UNO R3 added more pins than the original, which is already too many for the ATtiny1616 — though I'm not sure whether Rev1 or Rev2 is better (please advise).
> For RESET, let's leave it as N.C.
> Let's include the 3.3 V rail.
> I approve the LED setup as you suggested.
> Now, please summarize this as the AT16-UNO board concept in Markdown (`.md`) format.

**GEMINI:**
On Rev1 vs. Rev2: they are mechanically and header-pinout identical (same ~68.6 × 53.4 mm outline, same 4 mounting holes, and the same 6 / 6 / 8 / 8 female header layout — 28 socket positions total). The only official change from Rev1 to Rev2 was the ATmega8U2 USB-bridge circuit, which doesn't affect us since we're using CH342K. So either Rev1 or Rev2 works identically as the mechanical reference — I noted the pre-R3 6 / 6 / 8 / 8 layout in the concept doc, along with a clearance reminder in case an R3 shield's extra overhang pins are ever plugged in. (As an aside, R3's 4 extra pins — IOREF, NC, and duplicate SDA/SCL — wouldn't consume any extra MCU GPIOs if you ever wanted them, though 6 / 6 / 8 / 8 fits your original-UNO goal nicely.)

I've written the board concept summary to `AT16-UNO_CONCEPT.md`.

It captures all locked decisions, the high-level architecture diagram, CH342K + SerialUPDI / PA0 / USB-C notes, and the remaining G0 exit items:

- Fetch and verify the official Microchip ATtiny1616 and WCH CH342 datasheet PDFs
- Confirm the last small open choices: VIN (N.C.?), AREF (N.C. vs. PA5/VREFA), classic 2×3 ICSP header (omit?), and which 3–4 UNO socket pins to leave as N.C.
- Finalize the JLCPCB / LCSC parts shelf and confirm the EasyEDA Pro project setup

Let me know your thoughts on those open items or if you'd like me to proceed with downloading/verifying the official ATtiny1616 and CH342K datasheets next!

---

## Turn 6 — Parking Open Decisions in `discussion.md`

**DEV:**
> Thank you — this turned into a really solid concept.
> For the smaller open decisions, it seems better to finalize them alongside the datasheets and schematic design, so please park them in `discussion.md` for now.

**GEMINI:**
Done — I've parked all smaller open decisions, datasheet verification checkpoints, and schematic-phase details in `discussion.md`, and updated §5 of `AT16-UNO_CONCEPT.md` to link directly to it.

Whenever you're ready, we can tackle the next step: downloading and verifying the official Microchip ATtiny1616 and WCH CH342 datasheet PDFs and building the G0 JLCPCB/LCSC parts shelf.
