# Independent PDF Audit — `S22_RLY_CH1_ATT` (`#24 Tier B`, Rev v1.2)

- **Auditor**: Read-Only `research` subagent (`831a9f06-4c9d-44a3-b4be-a169174044a5`)
- **Date**: 2026-12-04
- **Parent**: `K2201` `G6KU-2F-Y-TR DC5` (`C2153173`)
- **Primary PDFs**: `C2294341_GQM1875C2E4R7BB12D.pdf` (Murata `GQM1875C2E4R7BB12-01A`), `C2153173_G6KU-2F-Y-TR_DC5.pdf` (Omron), `C870943_RT1206BRD07953KL.pdf` (YAGEO RT V.16)
- **Verdict**: **`PASS`** (`FAIL: 0`, `WARN: 3`) — Prior `FAIL-1` (`C2201` 50 V under-rating) completely resolved via Murata `250 V` C0G replacement.

## (A) Electrical & Original PDF Verification
- **Prior `FAIL-1` Resolved (`C2201` Voltage Rating & Dielectric — `C2294341_GQM1875C2E4R7BB12D.pdf` p.1–2, p.10)**:
  - `C2201` replaced with Murata `GQM1875C2E4R7BB12D` (`C2294341`): `0603`, **`4.7 pF ±0.1 pF`**, **`C0G (EIA)`**, **`DC 250 V`** continuous (`4.39×` margin over `57.01 V DC` at `±60 V`; `2.19×` over `114.02 Vpp`). Placed horizontal (`rot = 0`) cleanly connected to `CH1_ATT20_IN` / `CH1_ATT20_MID`. **PASS**
- **Relay Pinout & Fail-Safe Default (Omron PDF p.7)**: `RESET(NC)` = `1:20.06` attenuator (`1.003 MΩ`); `SET(NO)` = `1:1` direct with `R2203` (`1.00 MΩ 150 V`). **PASS**
- **Resistor Voltage Ratings**: `R2201` (`953 kΩ 200 V`), `R2202` (`50.0 kΩ 200 V`), `R2203` (`1.00 MΩ 150 V`). **PASS**
- **Lower Cap & RC Compensation**: `C2202` (`82 pF 50 V NP0`, `>10×` margin); `R1×C1 = 4.48 µs` vs `R2×C2 = 4.10 µs` (`7.58 pF` stray budget). **PASS**

## (B) Micro-Gate Verification
- `netlist_verify.json`: `ok == true`, `8/8` nets, `0` errors. **PASS**
- `drc.json`: `0` non-`SHOWDANDLING` errors (`4` off-sheet port notices only). **PASS**
- `bom.csv`: `6/6` real components exact (`C2201 = GQM1875C2E4R7BB12D / C2294341`), `0` leaks. **PASS**

## (C) Visual Observations (Non-Fatal)
- Prior `R2201`/`C2201` text overlap resolved.
- **WARN-1..3**: Minor label proximity on `K2201` metadata, vertical `CH1_ATT20_IN`, and `C2201.2` wire (no shorts).
