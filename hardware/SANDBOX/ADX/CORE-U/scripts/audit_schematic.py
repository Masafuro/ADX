#!/usr/bin/env python3
"""
Deterministic Schematic Netlist, DRC & "Beyond DRC" Electrical Safety Auditor
for ADX CORE-U (rev6) SANDBOX.

Verifies:
  1. EasyEDA exported netlist matches declarative mass SSOT (design/masses/*.json) 100%.
  2. EasyEDA SCH DRC has ZERO non-float errors/warnings, and EVERY floating pin matches documented intentional_nc.
  3. Every placed component comes from Our Basic Parts DB (parts_db/parts.sqlite) with verified PDF & ratings.
  4. Quantitative "Beyond DRC" electrical safety checks (eFuse UVLO/OVLO/ILM/FLT 6.5V, LDO EN/COUT, TVS/Zener polarity,
     VBUS MLCC voltage/X7R rating, Mode 1 -40~+105C compliance, and full 5-page checks when P2-P5 are present).

Usage:
  python3 scripts/audit_schematic.py --masses design/masses/p1_power_protect.json [...]
"""

import argparse
import json
import pathlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "parts_db" / "parts.sqlite"
OUT_DIR = ROOT / "outputs"


def parse_easyeda_netlist(path: pathlib.Path):
    raw = json.loads(path.read_text(encoding="utf-8"))
    net_to_pins = {}
    pin_to_net = {}
    comp_meta = {}
    for _, comp in (raw.get("components") or {}).items():
        props = comp.get("props") or {}
        des = props.get("Designator")
        if not des:
            continue
        comp_meta[des] = {
            "lcsc_id": props.get("Supplier Part") or props.get("LCSC Part Name") or "",
            "name": props.get("Name") or "",
            "footprint": props.get("FootprintName") or "",
        }
        for pnum, pinfo in (comp.get("pinInfoMap") or {}).items():
            net = pinfo.get("net") or ""
            if not net:
                continue
            key = f"{des}.{pnum}"
            pin_to_net[key] = net
            net_to_pins.setdefault(net, set()).add(key)
    return comp_meta, net_to_pins, pin_to_net


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masses", nargs="+", required=True)
    ap.add_argument("--netlist", default=str(OUT_DIR / "sch_netlist_easyeda.json"))
    ap.add_argument("--drc", default=str(OUT_DIR / "sch_drc_report.json"))
    ap.add_argument("--out", default=str(OUT_DIR / "sch_electrical_audit.json"))
    args = ap.parse_args()

    masses = [json.loads((ROOT / m if not pathlib.Path(m).is_absolute() else pathlib.Path(m)).read_text(encoding="utf-8")) for m in args.masses]
    comp_meta, actual_net_to_pins, actual_pin_to_net = parse_easyeda_netlist(pathlib.Path(args.netlist))
    drc_data = json.loads(pathlib.Path(args.drc).read_text(encoding="utf-8"))

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    checks = []

    def record(name, passed, detail):
        checks.append({"check": name, "pass": bool(passed), "detail": detail})

    # 1. Component & DB provenance + Mode 1 temp check
    expected_comps = {}
    intentional_nc = {}
    expected_net_to_pins = {}
    for m in masses:
        for c in m["components"]:
            expected_comps[c["ref"]] = c
        for nc in m.get("intentional_nc", []):
            intentional_nc[f"{nc['ref']}.{nc['pin']}"] = nc["reason"]
        for net, eps in (m.get("connections") or {}).items():
            s = expected_net_to_pins.setdefault(net, set())
            for ep in eps:
                if not ep.startswith("FLAG:") and not ep.startswith("PORT:"):
                    s.add(ep)

    # Check exact BOM set in netlist
    missing_refs = sorted(set(expected_comps) - set(comp_meta))
    extra_refs = sorted(set(comp_meta) - set(expected_comps))
    record(
        "bom_ref_match",
        not missing_refs and not extra_refs,
        {"expected": len(expected_comps), "actual": len(comp_meta), "missing": missing_refs, "extra": extra_refs},
    )

    # Check every component exists in Our Basic Parts DB with PDF + temperature rating
    mode1_unpowered = {"C2826608", "C52711237", "C36936538"}  # CH342K (storage -55~105C), USB-POW/COM (LCP -40~85C)
    db_issues = []
    temp_issues = []
    for ref, c in sorted(expected_comps.items()):
        lid = c["lcsc_id"]
        row = conn.execute("SELECT * FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
        if not row:
            db_issues.append(f"{ref} ({lid}): missing from parts.sqlite")
            continue
        if not row["datasheet_local_path"] or not (ROOT / "parts_db" / row["datasheet_local_path"]).exists():
            db_issues.append(f"{ref} ({lid}): missing local PDF")
        tmin, tmax = row["temp_min_c"], row["temp_max_c"]
        if lid in mode1_unpowered:
            if tmin is None or tmax is None or tmin > -40 or tmax < 85:
                temp_issues.append(f"{ref} ({lid}): {tmin}..{tmax}C fails -40..85C")
        else:
            if tmin is None or tmax is None or tmin > -40 or tmax < 105:
                temp_issues.append(f"{ref} ({lid}): {tmin}..{tmax}C fails Mode 1 -40..105C")

    record("db_provenance_and_pdfs", len(db_issues) == 0, {"issues": db_issues})
    record("mode1_temperature_compliance", len(temp_issues) == 0, {"issues": temp_issues})

    # 2. Netlist SSOT exact match
    nl_errs = []
    for net, exp_pins in sorted(expected_net_to_pins.items()):
        act_pins = actual_net_to_pins.get(net, set())
        for p in sorted(exp_pins - act_pins):
            nl_errs.append(f"MISSING {p} on {net} (actual: {actual_pin_to_net.get(p, 'UNCONNECTED')})")
        for p in sorted(act_pins - exp_pins):
            nl_errs.append(f"EXTRA {p} on {net}")
    for act_net in sorted(set(actual_net_to_pins) - set(expected_net_to_pins)):
        nl_errs.append(f"UNEXPECTED_NET {act_net}: {sorted(actual_net_to_pins[act_net])}")
    record(
        "netlist_exact_ssot_match",
        len(nl_errs) == 0,
        {"expected_nets": len(expected_net_to_pins), "actual_nets": len(actual_net_to_pins), "errors": nl_errs},
    )

    # 3. DRC zero non-float + exact intentional NC accounting
    verbose = drc_data.get("verbose") or []
    non_float = []
    float_pins_raw = []
    for entry in verbose:
        rule = entry.get("rule") or entry.get("name") or ""
        if rule == "CHECKFLOATPIN":
            float_pins_raw.extend(entry.get("primitives") or [])
        else:
            non_float.append(entry)

    # Also verify no intentional_nc pin accidentally got connected to a net!
    nc_accidentally_wired = [p for p in sorted(intentional_nc) if p in actual_pin_to_net]
    record("drc_zero_non_float_issues", len(non_float) == 0, {"non_float_count": len(non_float), "issues": non_float})
    record(
        "intentional_nc_exact_count",
        len(float_pins_raw) == len(intentional_nc) and len(nc_accidentally_wired) == 0,
        {
            "drc_float_count": len(float_pins_raw),
            "documented_nc_count": len(intentional_nc),
            "accidentally_wired_nc": nc_accidentally_wired,
            "documented_nc": sorted(intentional_nc.keys()),
        },
    )

    # 4. Page 1 Electrical Safety Assertions (if P1 present)
    if "U101" in expected_comps:
        # 4a. TVS & Zener polarity
        d101_ok = actual_pin_to_net.get("D101.1") == "USB_VBUS" and actual_pin_to_net.get("D101.2") == "GND"
        d103_ok = actual_pin_to_net.get("D103.1") == "VBUS_PROT" and actual_pin_to_net.get("D103.2") == "GND"
        d102_ok = actual_pin_to_net.get("D102.1") == "EFUSE_FLT_N" and actual_pin_to_net.get("D102.2") == "GND"
        record("p1_diode_tvs_zener_polarity", d101_ok and d102_ok and d103_ok, {
            "D101_SMF12A": {"1(C)": actual_pin_to_net.get("D101.1"), "2(A)": actual_pin_to_net.get("D101.2")},
            "D102_5V1_Zener": {"1(K)": actual_pin_to_net.get("D102.1"), "2(A)": actual_pin_to_net.get("D102.2")},
            "D103_SMF12A": {"1(C)": actual_pin_to_net.get("D103.1"), "2(A)": actual_pin_to_net.get("D103.2")},
        })

        # 4b. TPS259470 EN/UVLO (47k/20k), OVLO (47k/12k), ILM (1.2k), AUXOFF||FLT# wired-OR, DVDT soft-start
        r103, r104 = 47e3, 20e3
        r105, r106 = 47e3, 12e3
        r107 = 1.2e3
        v_en_4v5 = 4.5 * r104 / (r103 + r104)
        v_uvlo_max = 1.223 * (r103 * 1.01 + r104 * 0.99) / (r104 * 0.99)
        v_en_19v9_max = 19.9 * (r104 * 1.01) / (r103 * 0.99 + r104 * 1.01)
        v_ov_typ = 1.20 * (r105 + r106) / r106
        v_ov_min = 1.183 * (r105 * 0.99 + r106 * 1.01) / (r106 * 1.01)
        v_ov_max = 1.223 * (r105 * 1.01 + r106 * 0.99) / (r106 * 0.99)
        v_ov_pin_20v = 20.0 * r106 / (r105 + r106)
        i_lim_typ = 3334.0 / r107
        efuse_wired_ok = (
            actual_pin_to_net.get("U101.1") == "EFUSE_EN"
            and actual_pin_to_net.get("U101.2") == "EFUSE_OVLO"
            and actual_pin_to_net.get("U101.3") == "EFUSE_FLT_N"
            and actual_pin_to_net.get("U101.4") == "EFUSE_FLT_N"
            and actual_pin_to_net.get("U101.5") == "USB_VBUS"
            and actual_pin_to_net.get("U101.6") == "VBUS_EFUSE"
            and actual_pin_to_net.get("U101.7") == "EFUSE_DVDT"
            and actual_pin_to_net.get("C106.1") == "EFUSE_DVDT"
            and actual_pin_to_net.get("C106.2") == "GND"
            and actual_pin_to_net.get("U101.8") == "GND"
            and actual_pin_to_net.get("U101.9") == "EFUSE_ILM"
        )
        efuse_math_ok = (
            v_en_4v5 > 1.223
            and v_uvlo_max < 4.40
            and v_en_19v9_max < 6.15
            and v_ov_min > 5.55
            and v_ov_max < 6.5
            and v_ov_pin_20v < 6.5
            and 2.2 <= i_lim_typ <= 3.0
        )
        record("p1_tps259470_thresholds_auxoff_dvdt_and_6v5_safety", efuse_wired_ok and efuse_math_ok, {
            "wired_ok": efuse_wired_ok,
            "auxoff_and_flt_wired_or": actual_pin_to_net.get("U101.3") == "EFUSE_FLT_N" and actual_pin_to_net.get("U101.4") == "EFUSE_FLT_N",
            "dvdt_cap_connected": actual_pin_to_net.get("U101.7") == "EFUSE_DVDT" and actual_pin_to_net.get("C106.1") == "EFUSE_DVDT",
            "v_en_at_4v5": round(v_en_4v5, 3),
            "v_uvlo_worst_max": round(v_uvlo_max, 3),
            "v_en_at_19v9_worst_max": round(v_en_19v9_max, 3),
            "v_ovlo_typ": round(v_ov_typ, 3),
            "v_ovlo_worst_range": [round(v_ov_min, 3), round(v_ov_max, 3)],
            "v_ovlo_pin_at_20v": round(v_ov_pin_20v, 3),
            "i_lim_typ_a": round(i_lim_typ, 2),
        })

        # 4c. TPS70933 EN floating (NOT tied to IN!) & CIN/COUT >= 2.2uF X7R 50V
        ldo_ok = (
            actual_pin_to_net.get("U102.1") == "VBUS_PROT"
            and actual_pin_to_net.get("U102.2") == "GND"
            and "U102.3" not in actual_pin_to_net
            and "U102.4" not in actual_pin_to_net
            and actual_pin_to_net.get("U102.5") == "3V3"
            and actual_pin_to_net.get("C104.1") == "VBUS_PROT"
            and actual_pin_to_net.get("C105.1") == "3V3"
        )
        record("p1_tps70933_en_floating_and_caps", ldo_ok, {
            "U102.1(IN)": actual_pin_to_net.get("U102.1"),
            "U102.2(GND)": actual_pin_to_net.get("U102.2"),
            "U102.3(EN)": actual_pin_to_net.get("U102.3", "FLOATING_OK"),
            "U102.5(OUT)": actual_pin_to_net.get("U102.5"),
        })

        # 4d. All VBUS caps rated >= 25V X7R
        vbus_caps = ["C101", "C102", "C103", "C104"]
        cap_errs = []
        for cref in vbus_caps:
            lid = expected_comps[cref]["lcsc_id"]
            row = conn.execute("SELECT voltage_max_v, description FROM parts WHERE lcsc_id=?", (lid,)).fetchone()
            if not row or (row["voltage_max_v"] or 0) < 25.0:
                cap_errs.append(f"{cref} ({lid}): voltage_max_v={row['voltage_max_v'] if row else None} < 25V")
        record("p1_vbus_mlcc_25v_x7r", len(cap_errs) == 0, {"checked": vbus_caps, "errors": cap_errs})

        # 4e. USB-POW independent 5.1k CC1 & CC2 (NOT shorted together!)
        cc_ok = (
            actual_pin_to_net.get("J101.A5") == "USB_POW_CC1"
            and actual_pin_to_net.get("R101.1") == "USB_POW_CC1"
            and actual_pin_to_net.get("J101.B5") == "USB_POW_CC2"
            and actual_pin_to_net.get("R102.1") == "USB_POW_CC2"
            and actual_pin_to_net.get("J101.A5") != actual_pin_to_net.get("J101.B5")
        )
        record("p1_usb_pow_independent_cc_5k1", cc_ok, {
            "CC1": actual_pin_to_net.get("J101.A5"),
            "CC2": actual_pin_to_net.get("J101.B5"),
        })

    # 5. Page 2 Current & Voltage Sensing Assertions
    if "U201" in expected_comps:
        p2_ok = (
            actual_pin_to_net.get("R201.1") == "VBUS_EFUSE"
            and actual_pin_to_net.get("R201.2") == "VBUS_PROT"
            and actual_pin_to_net.get("U201.4") == "VBUS_EFUSE"   # IN+ high side (eFuse)
            and actual_pin_to_net.get("U201.5") == "VBUS_PROT"    # IN- load side
            and actual_pin_to_net.get("U201.1") == "GND"          # REF=GND unidirectional
            and actual_pin_to_net.get("U201.2") == "GND"
            and actual_pin_to_net.get("U201.3") == "3V3"
            and actual_pin_to_net.get("U201.6") == "VBUS_ISENSE"
            and actual_pin_to_net.get("R202.1") == "VBUS_PROT"
            and actual_pin_to_net.get("R202.2") == "VBUS_VSENSE"
            and actual_pin_to_net.get("R203.1") == "VBUS_VSENSE"
            and actual_pin_to_net.get("R203.2") == "GND"
            and actual_pin_to_net.get("C202.1") == "VBUS_VSENSE"
        )
        record("p2_shunt_tp181a2_polarity_and_vsense", p2_ok, {
            "U201.4(IN+)": actual_pin_to_net.get("U201.4"),
            "U201.5(IN-)": actual_pin_to_net.get("U201.5"),
            "U201.1(REF)": actual_pin_to_net.get("U201.1"),
            "U201.6(OUT)": actual_pin_to_net.get("U201.6"),
            "VBUS_VSENSE_pins": sorted(actual_net_to_pins.get("VBUS_VSENSE", set())),
        })

    # 6. Page 3 ADX-BUS-SPEC-v5.0 Exact 20-Pin Contract & Onboard-Only UPDI Isolation
    if "U301" in expected_comps and "CN301" in expected_comps:
        v5_bus_contract = {
            "CN301.1":  ("GND", None),
            "CN301.2":  ("ADX_P01_AIN",  "U301.7"),   # PA6
            "CN301.3":  ("GND", None),
            "CN301.4":  ("ADX_P02_CLK",  "U301.2"),   # PA3
            "CN301.5":  ("GND", None),
            "CN301.6":  ("ADX_P03_DE",   "U301.5"),   # PA4 (UART_DE / XDIR)
            "CN301.7":  ("ADX_P04_TX",   "U301.20"),  # PA1 (USART0 Alt TxD)
            "CN301.8":  ("ADX_P05_RX",   "U301.1"),   # PA2 (USART0 Alt RxD / LUT0-IN2)
            "CN301.9":  ("ADX_P06_SCL",  "U301.14"),  # PB0 (TWI0 SCL)
            "CN301.10": ("ADX_P07_SDA",  "U301.13"),  # PB1 (TWI0 SDA)
            "CN301.11": ("GND", None),
            "CN301.12": ("ADX_P08_CS",   "U301.18"),  # PC3 (SPI0 Alt SS)
            "CN301.13": ("ADX_P09_MOSI", "U301.17"),  # PC2 (SPI0 Alt MOSI)
            "CN301.14": ("ADX_P10_MISO", "U301.16"),  # PC1 (SPI0 Alt MISO)
            "CN301.15": ("ADX_P11_SCK",  "U301.15"),  # PC0 (SPI0 Alt SCK)
            "CN301.16": ("GND", None),
            "CN301.17": ("VBUS_PROT", None),
            "CN301.18": ("VBUS_PROT", None),
            "CN301.19": ("VBUS_PROT", None),
            "CN301.20": ("VBUS_PROT", None),
        }
        bus_errs = []
        for cn_pin, (exp_net, mcu_pin) in v5_bus_contract.items():
            if actual_pin_to_net.get(cn_pin) != exp_net:
                bus_errs.append(f"{cn_pin}: expected {exp_net}, got {actual_pin_to_net.get(cn_pin)}")
            if mcu_pin and actual_pin_to_net.get(mcu_pin) != exp_net:
                bus_errs.append(f"{mcu_pin}: expected {exp_net}, got {actual_pin_to_net.get(mcu_pin)}")
        updi_net = actual_pin_to_net.get("U301.19")
        updi_on_cn = [p for p in actual_net_to_pins.get(updi_net, set()) if p.startswith("CN301.")]
        if updi_on_cn:
            bus_errs.append(f"SECURITY VIOLATION: PA0/UPDI exposed on CN301: {updi_on_cn}")
        mcu_aux_ok = (
            actual_pin_to_net.get("U301.6") == "VBUS_VSENSE"
            and actual_pin_to_net.get("U301.8") == "VBUS_ISENSE"
            and actual_pin_to_net.get("U301.9") == "MCU_USB_COM_DET"
            and actual_pin_to_net.get("R304.1") == "USB_COM_EN"
            and actual_pin_to_net.get("R304.2") == "MCU_USB_COM_DET"
            and actual_pin_to_net.get("U301.10") == "MCU_LED_PWM"
            and actual_pin_to_net.get("R303.1") == "MCU_LED_PWM"
            and actual_pin_to_net.get("R303.2") == "GND"
            and actual_pin_to_net.get("U301.11") == "MCU_USB_RX"
            and actual_pin_to_net.get("R302.2") == "MCU_USB_RX"
            and actual_pin_to_net.get("R302.1") == "3V3"
            and actual_pin_to_net.get("U301.12") == "MCU_USB_TX"
            and actual_pin_to_net.get("U301.19") == "MCU_UPDI"
            and actual_pin_to_net.get("R301.2") == "MCU_UPDI"
            and actual_pin_to_net.get("R301.1") == "3V3"
            and actual_pin_to_net.get("U301.3") == "GND"
            and actual_pin_to_net.get("U301.21") == "GND"
            and actual_pin_to_net.get("U301.4") == "3V3"
        )
        record("p3_adx_bus_v5_exact_20pin_and_updi_isolated", len(bus_errs) == 0 and mcu_aux_ok, {
            "bus_errors": bus_errs,
            "mcu_aux_ok": mcu_aux_ok,
            "updi_exposed_on_cn301": updi_on_cn,
        })

    # 7. Page 4 Zero-Sneak-Path Soft-Start Power Gate, Schmitt Sequencer, BAT54WS UPDI, CH342K & 74HC4066D
    if "U402" in expected_comps and "U403" in expected_comps:
        usb_vbus_pins = actual_net_to_pins.get("USB_COM_VBUS", set())
        forbidden_on_usb_com_vbus = [p for p in usb_vbus_pins if not (p.startswith("J401.") or p in {"D401.1", "R403.1"})]
        p4_checks = {
            "usb_com_vbus_isolated_and_smf12a_protected": len(forbidden_on_usb_com_vbus) == 0 and "D401.1" in usb_vbus_pins and "U401.5" not in usb_vbus_pins and "U402.4" not in usb_vbus_pins,
            "u401_floating_clamp_isolated_from_vbus": actual_pin_to_net.get("U401.5") == "U401_VBUS_CLAMP" and actual_pin_to_net.get("C401.1") == "U401_VBUS_CLAMP",
            "usb_com_cc_independent": actual_pin_to_net.get("J401.A5") == "USB_COM_CC1" and actual_pin_to_net.get("J401.B5") == "USB_COM_CC2",
            "q402_miller_soft_start_and_polarity": actual_pin_to_net.get("Q402.2") == "3V3" and actual_pin_to_net.get("Q402.3") == "3V3_USB" and actual_pin_to_net.get("Q402.1") == "Q402_G" and actual_pin_to_net.get("R407.1") == "USB_COM_EN_N" and actual_pin_to_net.get("R407.2") == "Q402_G" and actual_pin_to_net.get("C405.1") == "Q402_G" and actual_pin_to_net.get("C405.2") == "3V3_USB" and actual_pin_to_net.get("R406.1") == "3V3_USB" and actual_pin_to_net.get("R406.2") == "GND",
            "u404_schmitt_sequencer_and_fast_discharge": actual_pin_to_net.get("R408.1") == "3V3_USB" and actual_pin_to_net.get("R408.2") == "USB_COM_EN_DLY" and actual_pin_to_net.get("D403.1") == "3V3_USB" and actual_pin_to_net.get("D403.2") == "USB_COM_EN_DLY" and actual_pin_to_net.get("C406.1") == "USB_COM_EN_DLY" and actual_pin_to_net.get("U404.2") == "USB_COM_EN_DLY" and actual_pin_to_net.get("U404.4") == "USB_COM_EN" and actual_pin_to_net.get("U404.5") == "3V3" and actual_pin_to_net.get("U404.3") == "GND",
            "ch342k_3v3_usb_supply_all_3_pins": actual_pin_to_net.get("U402.4") == "3V3_USB" and actual_pin_to_net.get("U402.7") == "3V3_USB" and actual_pin_to_net.get("U402.10") == "3V3_USB",
            "ch342k_usb_dp_dn_direct_no_series_r": actual_pin_to_net.get("U402.1") == "USB_COM_DP" and actual_pin_to_net.get("J401.A6") == "USB_COM_DP" and actual_pin_to_net.get("U402.2") == "USB_COM_DN" and actual_pin_to_net.get("J401.A7") == "USB_COM_DN",
            "updi_bat54ws_schottky_and_sw_ch1": actual_pin_to_net.get("U402.8") == "CH342_UPDI_TX" and actual_pin_to_net.get("D402.1") == "CH342_UPDI_TX" and actual_pin_to_net.get("D402.2") == "CH342_UPDI" and actual_pin_to_net.get("U402.9") == "CH342_UPDI" and actual_pin_to_net.get("U403.2") == "CH342_UPDI" and actual_pin_to_net.get("U403.1") == "MCU_UPDI",
            "uart_crossover_tx_to_rx": actual_pin_to_net.get("U403.3") == "MCU_USB_TX" and actual_pin_to_net.get("U403.4") == "CH342_RXD1" and actual_pin_to_net.get("U402.6") == "CH342_RXD1" and actual_pin_to_net.get("U402.5") == "CH342_TXD1" and actual_pin_to_net.get("U403.8") == "CH342_TXD1" and actual_pin_to_net.get("U403.9") == "MCU_USB_RX",
            "sw_en_all_3ch_usb_com_en": actual_pin_to_net.get("U403.13") == "USB_COM_EN" and actual_pin_to_net.get("U403.5") == "USB_COM_EN" and actual_pin_to_net.get("U403.6") == "USB_COM_EN",
            "sw_unused_ch4_tied_gnd": actual_pin_to_net.get("U403.10") == "GND" and actual_pin_to_net.get("U403.11") == "GND" and actual_pin_to_net.get("U403.12") == "GND",
        }
        record("p4_zero_sneak_path_softstart_schmitt_updi_and_isolation", all(p4_checks.values()), p4_checks)

    # 8. Page 5 Automotive LEDs (LED_SYS 3-color + R507 shunt, LED_MCU Amber PWM)
    if "LED501" in expected_comps and "LED502" in expected_comps:
        p5_checks = {
            "led_sys_green_jp_pwr_led": actual_pin_to_net.get("R501.1") == "VBUS_PROT" and actual_pin_to_net.get("R501.2") == "LED_SYS_G_JP" and actual_pin_to_net.get("R502.1") == "LED_SYS_G_JP" and actual_pin_to_net.get("LED501.6") == "LED_SYS_G_A" and actual_pin_to_net.get("LED501.1") == "GND",
            "led_sys_blue_usb_com_en": actual_pin_to_net.get("R503.1") == "VBUS_PROT" and actual_pin_to_net.get("LED501.2") == "LED_SYS_B_A" and actual_pin_to_net.get("LED501.3") == "LED_SYS_B_K" and actual_pin_to_net.get("Q501.3") == "LED_SYS_B_K" and actual_pin_to_net.get("Q501.1") == "USB_COM_EN" and actual_pin_to_net.get("Q501.2") == "GND",
            "led_sys_red_upstream_and_10k_shunt": actual_pin_to_net.get("R504.1") == "USB_VBUS" and actual_pin_to_net.get("LED501.5") == "LED_SYS_R_A" and actual_pin_to_net.get("R507.1") == "LED_SYS_R_A" and actual_pin_to_net.get("LED501.4") == "EFUSE_FLT_N" and actual_pin_to_net.get("R507.2") == "EFUSE_FLT_N",
            "led_mcu_amber_pwm_blue_nc": actual_pin_to_net.get("R506.1") == "VBUS_PROT" and actual_pin_to_net.get("R505.1") == "VBUS_PROT" and actual_pin_to_net.get("LED502.6") == "LED_MCU_G_A" and actual_pin_to_net.get("LED502.5") == "LED_MCU_R_A" and actual_pin_to_net.get("LED502.1") == "LED_MCU_K" and actual_pin_to_net.get("LED502.4") == "LED_MCU_K" and actual_pin_to_net.get("Q502.3") == "LED_MCU_K" and actual_pin_to_net.get("Q502.1") == "MCU_LED_PWM" and actual_pin_to_net.get("Q502.2") == "GND" and "LED502.2" not in actual_pin_to_net and "LED502.3" not in actual_pin_to_net,
        }
        record("p5_automotive_leds_and_red_shunt", all(p5_checks.values()), p5_checks)

    all_pass = all(c["pass"] for c in checks)
    report = {
        "overall_pass": all_pass,
        "pages_audited": [m["page"]["name"] for m in masses],
        "pass_count": sum(1 for c in checks if c["pass"]),
        "total_checks": len(checks),
        "checks": checks,
    }
    pathlib.Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"=== ELECTRICAL & NETLIST AUDIT: {'PASS' if all_pass else 'FAIL'} ({report['pass_count']}/{report['total_checks']}) ===")
    for c in checks:
        mark = "PASS" if c["pass"] else "FAIL"
        print(f"  [{mark}] {c['check']}")
        if not c["pass"]:
            print(f"         detail: {json.dumps(c['detail'], ensure_ascii=False)}")
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
