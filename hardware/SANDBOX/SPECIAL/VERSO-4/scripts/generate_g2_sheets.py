#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Deterministic G2 sheet.json generator for VERSO-4 (ANDON v0.5 — Ranked PBP Schematic).
Reads exact SCH pin offsets directly from parts_db/parts.sqlite so every wire is 100% orthogonal,
grid-aligned, Y >= 220, T-junction split, and verified by check_sheets_static.py.

Currently builds Tier S (#01..#10):
  #01 S05_ISO_DCDC_2W   (PS0501  C7465184  F0505S-2WR3 EVISUN)
  #02 S04_USB_ISOLATOR  (U0401   C284149   ADUM3160BRWZ-RL)
  #03 S06_DUAL_LDO_ANA  (U0601   C473398   LM27762DSSR)
  #04 S11_MCU_RP2354B   (U1101   C39843328 RP2354B)
  #05 S33_DMM_ADS131M04 (U3301   C2862562  ADS131M04IPWR)
  #06 S34_HBR_RLY5      (U3401   C39159    DRV8837DSGR)
  #07 S35_RLY_SHUNT     (K3501   C2153173  G6KU-2F-Y-TR DC5)
  #08 S31_ADC_CH1       (U3101   C1509021  MS9280)
  #09 S29_AFE_STG2_CH1  (U2901   C96626    OPA365AIDBVR)
  #10 S36_DAC_MS9708    (U3601   C1509022  MS9708)
"""

import json
import pathlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "parts_db" / "parts.sqlite"
PAGES_DIR = ROOT / "2_pages"

REDUCER_PINS = {"1": (-20.0, 0.0), "2": (20.0, 0.0)}


def rot_pt(dx, dy, rot, mirror=False):
    if mirror:
        dx = -dx
    r = rot % 360
    if r == 0:
        return (dx, dy)
    if r == 90:
        return (dy, -dx)
    if r == 180:
        return (-dx, -dy)
    if r == 270:
        return (-dy, dx)
    raise ValueError(rot)


def load_pin_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    db = {}
    for cid, pnum, dx, dy in cur.execute(
        "SELECT lcsc_id, pin_number, dx, dy FROM part_pins WHERE domain='sch'"
    ).fetchall():
        db.setdefault(cid, {})[str(pnum)] = (float(dx), float(dy))
    conn.close()
    return db


PIN_DB = load_pin_db()


class SheetBuilder:
    def __init__(self, idx, page_id, name, title, subtitle, parent_ref, parent_lcsc, parent_mpn, rank_str=""):
        self.sheet = {
            "schema_version": "1.0",
            "project": "VERSO-4 (ANDON v0.5 / Ranked PBP Schematic)",
            "pbp_meta": {
                "page_id": page_id,
                "parent_ref": parent_ref,
                "parent_lcsc_id": parent_lcsc,
                "parent_mpn": parent_mpn,
                "rank": rank_str,
                "status": "Draft",
                "ref_convention": "pbp_naming_convention_v1.3",
                "revision": "v1.2",
            },
            "page": {
                "index": idx,
                "name": name,
                "title": title,
                "subtitle": subtitle,
            },
            "components": [],
            "net_ports": [],
            "net_flags": [],
            "intentional_nc": [],
            "connections": {},
            "wires": [],
            "notes": [
                {"x": 110, "y": 768, "text": f"{name} [{rank_str}] — VERSO-4 (ANDON G2 / 3M Parent)", "size": 14, "color": "#113388", "bold": True},
                {"x": 110, "y": 745, "text": subtitle, "size": 9, "color": "#2255AA", "bold": True},
            ],
        }
        self.pts = {}

    def add_comp(self, ref, lcsc_id, value, role, x, y, rot=0, mirror=False, assertions=None, reducer_device=None, add_into_bom=True):
        c = {
            "ref": ref,
            "value": value,
            "role": role,
            "x": x,
            "y": y,
            "rot": rot,
            "mirror": mirror,
            "assertions": assertions or [],
        }
        if reducer_device:
            c["reducer_device"] = reducer_device
            c["add_into_bom"] = False
            pins = REDUCER_PINS
        else:
            c["lcsc_id"] = lcsc_id
            c["add_into_bom"] = bool(add_into_bom)
            pins = PIN_DB[lcsc_id]
        self.sheet["components"].append(c)
        for pnum, (dx, dy) in pins.items():
            rdx, rdy = rot_pt(dx, dy, rot, mirror)
            self.pts[f"{ref}.{pnum}"] = (round(x + rdx, 2), round(y + rdy, 2))
        return c

    def add_flag(self, fid, ftype, net, x, y, rot=0):
        self.sheet["net_flags"].append({"id": fid, "type": ftype, "net": net, "x": x, "y": y, "rot": rot})
        self.pts[f"FLAG:{fid}"] = (round(x, 2), round(y, 2))
        self.conn(net, f"FLAG:{fid}")
        return f"FLAG:{fid}"

    def add_port(self, pid, pdir, net, x, y, rot=0):
        # Caller passes rot=0 for right-side port (text pointing right) and rot=180 for left-side port (text pointing left).
        eff_rot = (rot + 180) % 360 if pdir == "IN" else rot
        self.sheet["net_ports"].append({"id": pid, "dir": pdir, "net": net, "x": x, "y": y, "rot": eff_rot})
        self.pts[f"PORT:{pid}"] = (round(x, 2), round(y, 2))
        self.conn(net, f"PORT:{pid}")
        return f"PORT:{pid}"

    def add_nc(self, ref, pin, reason):
        self.sheet["intentional_nc"].append({"ref": ref, "pin": str(pin), "reason": reason})

    def add_note(self, x, y, text, color="#335533", size=8, bold=False):
        self.sheet["notes"].append({"x": x, "y": y, "text": text, "size": size, "color": color, "bold": bold})

    def conn(self, net, *endpoints):
        lst = self.sheet["connections"].setdefault(net, [])
        for ep in endpoints:
            if ep not in lst:
                lst.append(ep)

    def pt(self, ep):
        return self.pts[ep]

    def wire(self, net, path):
        for ep in path:
            if isinstance(ep, str):
                self.conn(net, ep)
        self.sheet["wires"].append({"net": net, "path": path})

    def wire_orth(self, net, ep_a, ep_b, horiz_first=True):
        xa, ya = self.pt(ep_a) if isinstance(ep_a, str) else tuple(ep_a)
        xb, yb = self.pt(ep_b) if isinstance(ep_b, str) else tuple(ep_b)
        if xa == xb or ya == yb:
            self.wire(net, [ep_a, ep_b])
        elif horiz_first:
            self.wire(net, [ep_a, [xb, ya], ep_b])
        else:
            self.wire(net, [ep_a, [xa, yb], ep_b])

    def add_gnd(self, net, ep, dy=-25, dx=0, tag=None):
        x, y = self.pt(ep)
        fx, fy = round(x + dx, 2), round(y + dy, 2)
        fid = tag or f"F_{net}_{ep.replace('.', '_')}"
        self.add_flag(fid, "Ground", net, fx, fy, 0)
        self.wire_orth(net, ep, f"FLAG:{fid}", horiz_first=True)

    def add_pwr(self, net, ep, dy=25, dx=0, tag=None):
        x, y = self.pt(ep)
        fx, fy = round(x + dx, 2), round(y + dy, 2)
        fid = tag or f"F_{net}_{ep.replace('.', '_')}"
        self.add_flag(fid, "Power", net, fx, fy, 0)
        self.wire_orth(net, ep, f"FLAG:{fid}", horiz_first=False)

    def finalize_split_t(self):
        raw_segs = []
        pt_to_ep = {}
        for ep, coord in self.pts.items():
            pt_to_ep.setdefault(coord, []).append(ep)
        for w in self.sheet["wires"]:
            net = w["net"]
            coords = []
            for el in w["path"]:
                c = self.pts[el] if isinstance(el, str) else (round(float(el[0]), 2), round(float(el[1]), 2))
                if not coords or coords[-1] != c:
                    coords.append(c)
            for i in range(len(coords) - 1):
                raw_segs.append((net, coords[i], coords[i + 1]))

        net_pts = {}
        for net, a, b in raw_segs:
            net_pts.setdefault(net, set()).add(a)
            net_pts[net].add(b)

        split_wires = []
        seen_segs = set()
        for net, a, b in raw_segs:
            pts_on = [a, b]
            for p in net_pts[net]:
                if p == a or p == b:
                    continue
                if a[0] == b[0] == p[0] and min(a[1], b[1]) < p[1] < max(a[1], b[1]):
                    pts_on.append(p)
                elif a[1] == b[1] == p[1] and min(a[0], b[0]) < p[0] < max(a[0], b[0]):
                    pts_on.append(p)
            pts_on.sort(key=(lambda t: t[1]) if a[0] == b[0] else (lambda t: t[0]))
            net_eps = set(self.sheet["connections"].get(net, []))

            def fmt(coord):
                for cand in pt_to_ep.get(coord, []):
                    if cand in net_eps:
                        return cand
                return [coord[0], coord[1]]

            for i in range(len(pts_on) - 1):
                u, v = pts_on[i], pts_on[i + 1]
                key = (net, min(u, v), max(u, v))
                if key in seen_segs:
                    continue
                seen_segs.add(key)
                split_wires.append({"net": net, "path": [fmt(u), fmt(v)]})
        self.sheet["wires"] = split_wires

    def save(self):
        self.finalize_split_t()
        out_dir = PAGES_DIR / self.sheet["page"]["name"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "sheet.json"
        out_path.write_text(json.dumps(self.sheet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return out_path


# ==============================================================================
# TIER S (#01 .. #10)
# ==============================================================================

def build_s05():
    """#01 S05_ISO_DCDC_2W: PS0501 EVISUN F0505S-2WR3 (C7465184)"""
    s = SheetBuilder(
        5, "S05", "S05_ISO_DCDC_2W",
        "S05: 3kV 2W ISOLATED DC-DC — PS0501 F0505S-2WR3 (3M PARENT)",
        "C7465184 EVISUN (3kV, 400mA, -40~+105C, Pin1=+Vin/2=GND_OTG | 5=GND_ISO/7=+5V_ISO) | Cin=4.7uF | Cout=10uF + 5.1V Zener + FB",
        "PS0501", "C7465184", "F0505S-2WR3", rank_str="#01 Tier S"
    )
    # PS0501 pins at rot=0: 1(VIN):(-25,15), 2(GND):(-25,5), 5(0V):(-25,-5), 7(+VO):(-25,-15)
    # Place PS0501 at (500, 480) -> pins at x=475, y=495, 485, 475, 465
    s.add_comp("PS0501", "C7465184", "F0505S-2WR3", "[PARENT] 3kV 2W Isolated DC-DC 5V->5V 400mA (EVISUN)", 500, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "2"}, {"type": "above", "a": "5", "b": "7"}])

    # HOST SIDE (LEFT, GND_OTG domain): 5V_OTG_LIM -> Cin (4.7uF + 100nF) -> PS0501.1(VIN), PS0501.2(GND_OTG)
    s.add_port("P_5V_OTG_LIM", "IN", "5V_OTG_LIM", 200, 560, 180)
    s.add_comp("N_C0501", "C29823", "4.7uF 50V", "Primary input filter cap per EVISUN Table 1", 280, 515, 90)
    s.add_comp("N_C0502", "C14663", "100nF 50V", "Primary HF bypass cap", 350, 515, 90)
    # N_C0501 (C29823 dx=+-15, rot=90 -> 1:(280,530), 2:(280,500)); N_C0502 (C14663 dx=+-20, rot=90 -> 1:(350,535), 2:(350,495))
    s.wire("5V_OTG_LIM", ["PORT:P_5V_OTG_LIM", [280, 560], [350, 560], [430, 560], [430, 495], "PS0501.1"])
    s.wire("5V_OTG_LIM", [[280, 560], "N_C0501.1"])
    s.wire("5V_OTG_LIM", [[350, 560], "N_C0502.1"])
    s.add_flag("F_GND_OTG_IN", "Ground", "GND_OTG", 280, 440, 0)
    s.wire("GND_OTG", ["N_C0501.2", [280, 485], [350, 485], "PS0501.2"])
    s.wire("GND_OTG", ["N_C0502.2", [350, 485]])
    s.wire("GND_OTG", [[280, 485], "FLAG:F_GND_OTG_IN"])

    # ISOLATED SIDE (RIGHT/LOWER, GND_ISO domain):
    # PS0501.7 (+VO, 475,465) -> route down-right to x=580, y=560 rail -> FB0501 -> 5V_ISO
    # PS0501.5 (0V, 475,475) -> route left-down to x=410 -> down to y=360 -> right to GND_ISO bus
    s.add_comp("N_C0503", "C15850", "10uF 25V", "Secondary output filter cap per EVISUN Table 1", 600, 515, 90)
    s.add_comp("N_C0504", "C14663", "100nF 50V", "Secondary HF bypass cap", 660, 515, 90)
    # Zener 5.1V MMSZ5231BT1G (C66198): 1(K)=(+20,0), 2(A)=(-20,0). At rot=270: 1(K)=(0,+20) TOP, 2(A)=(0,-20) BOTTOM!
    s.add_comp("D0501", "C66198", "MMSZ5231BT1G 5.1V", "5.1V Zener overvoltage clamp (<5.5V LM27762 max)", 720, 515, 270,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    # Ferrite bead PZ1608U221 (C74333): 1:(-20,0), 2:(+20,0) at rot=0
    s.add_comp("FB0501", "C74333", "220R@100MHz 1.4A", "5V_ISO EMI filter ferrite bead", 800, 560, 0)
    s.add_comp("C0505", "C15850", "10uF 25V", "Post-FB 5V_ISO bulk cap (total <=220uF)", 870, 515, 90)
    s.add_port("P_5V_ISO", "OUT", "5V_ISO", 950, 560, 0)

    # Wire isolated +VO (5V_ISO_RAW) from PS0501.7 (475, 465) down to y=420, right to x=560, up to y=560
    s.wire("5V_ISO_RAW", ["PS0501.7", [450, 465], [450, 410], [560, 410], [560, 560], [600, 560], [660, 560], [720, 560], "FB0501.1"])
    s.wire("5V_ISO_RAW", [[600, 560], "N_C0503.1"])
    s.wire("5V_ISO_RAW", [[660, 560], "N_C0504.1"])
    s.wire("5V_ISO_RAW", [[720, 560], "D0501.1"])

    # Wire filtered 5V_ISO after FB0501.2 (820, 560)
    s.wire("5V_ISO", ["FB0501.2", [870, 560], "PORT:P_5V_ISO"])
    s.wire("5V_ISO", [[870, 560], "C0505.1"])

    # Wire GND_ISO from PS0501.5 (475, 475) cleanly around without crossing 5V_ISO_RAW
    # PS0501.5 is at (475,475). Route left to x=410, down to y=380, right to x=870!
    s.add_flag("F_GND_ISO", "Ground", "GND_ISO", 600, 340, 0)
    s.wire("GND_ISO", ["PS0501.5", [410, 475], [410, 380], [600, 380], [660, 380], [720, 380], [870, 380]])
    s.wire("GND_ISO", ["N_C0503.2", [600, 380]])
    s.wire("GND_ISO", ["N_C0504.2", [660, 380]])
    s.wire("GND_ISO", ["D0501.2", [720, 380]])
    s.wire("GND_ISO", ["C0505.2", [870, 380]])
    s.wire("GND_ISO", [[600, 380], "FLAG:F_GND_ISO"])

    s.add_note(150, 290, "ISOLATION BARRIER INVARIANT: GND_OTG (left) and GND_ISO (right) MUST NEVER connect (>=5.0mm slit across all 4 layers).", "#AA1111", 9, True)
    s.add_note(150, 272, "EVISUN F0505S-2WR3 (C7465184): Pin1=+Vin, Pin2=GND_OTG | Pin5=0V(GND_ISO), Pin7=+Vo(5V_ISO_RAW). Min load >=40mA, Zener D0501 clamps light-load rise <=5.1V.", "#225533", 8)
    return s.save()


def build_s04():
    """#02 S04_USB_ISOLATOR: U0401 ADUM3160BRWZ-RL (C284149)"""
    s = SheetBuilder(
        4, "S04", "S04_USB_ISOLATOR",
        "S04: 2.5kVrms USB FS ISOLATOR — U0401 ADUM3160BRWZ-RL (3M PARENT)",
        "C284149 | Side1: 5V_OTG_LIM -> int 3.3V VDD1, PDEN=SPU=VDD1, GND_OTG | Side2: 3V3_DIG -> VBUS2=VDD2=SPD=PIN, GND_ISO | 24R series",
        "U0401", "C284149", "ADUM3160BRWZ-RL", rank_str="#02 Tier S"
    )
    # U0401 at (540, 480):
    # Left (x=480): 1(VBUS1):510, 2(GND1):500, 3(VDD1):490, 4(PDEN):480, 5(SPU):470, 6(UD-):460, 7(UD+):450, 8(GND1):440
    # Right (x=600): 16(VBUS2):510, 15(GND2):500, 14(VDD2):490, 13(SPD):480, 12(PIN):470, 11(DD-):460, 10(DD+):450, 9(GND2):440
    s.add_comp("U0401", "C284149", "ADUM3160BRWZ-RL", "[PARENT] 2.5kVrms Full-Speed USB Isolator (SOIC-16W)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "8"}, {"type": "right_of", "a": "16", "b": "1"}])

    # ---- SIDE 1 (HOST / GND_OTG) ----
    s.add_port("P_5V_OTG_LIM", "IN", "5V_OTG_LIM", 180, 600, 180)
    s.add_comp("N_C0401", "C14663", "100nF 50V", "VBUS1 bypass to GND_OTG", 260, 560, 90)
    s.add_comp("N_C0402", "C15850", "10uF 25V", "VBUS1 bulk to GND_OTG", 320, 560, 90)
    s.wire("5V_OTG_LIM", ["PORT:P_5V_OTG_LIM", [260, 600], [320, 600], [420, 600], [420, 510], "U0401.1"])
    s.wire("5V_OTG_LIM", [[260, 600], "N_C0401.1"])
    s.wire("5V_OTG_LIM", [[320, 600], "N_C0402.1"])

    # VDD1 (internal 3.3V LDO out) -> PDEN(4), SPU(5), N_C0403(100nF), N_C0404(10uF)
    s.add_comp("N_C0403", "C14663", "100nF 50V", "VDD1 bypass to GND_OTG", 380, 380, 90)
    s.add_comp("N_C0404", "C15850", "10uF 25V", "VDD1 bulk to GND_OTG", 320, 380, 90)
    # Tie pins 3(490), 4(480), 5(470) at x=450 -> route down to y=420 -> caps
    s.wire("USB_ISO_VDD1", ["U0401.3", [450, 490], [450, 480], [450, 470], [450, 420], [380, 420], [320, 420]])
    s.wire("USB_ISO_VDD1", ["U0401.4", [450, 480]])
    s.wire("USB_ISO_VDD1", ["U0401.5", [450, 470]])
    s.wire("USB_ISO_VDD1", [[380, 420], "N_C0403.1"])
    s.wire("USB_ISO_VDD1", [[320, 420], "N_C0404.1"])

    # Host USB D-/D+ via 24R (C4198) — spread vertically by 60 mil to eliminate text collisions!
    s.add_comp("R0401", "C4198", "24R 1%", "Upstream UD- 24R series termination", 290, 470, 0)
    s.add_comp("R0402", "C4198", "24R 1%", "Upstream UD+ 24R series termination", 290, 405, 0)
    s.add_port("P_USB_OTG_DM", "BI", "USB_OTG_DM", 180, 470, 180)
    s.add_port("P_USB_OTG_DP", "BI", "USB_OTG_DP", 180, 405, 180)
    s.wire("USB_OTG_DM", ["PORT:P_USB_OTG_DM", "R0401.1"])
    s.wire("USB_ISO_UDM", ["R0401.2", [420, 470], [420, 460], "U0401.6"])
    s.wire("USB_OTG_DP", ["PORT:P_USB_OTG_DP", "R0402.1"])
    s.wire("USB_ISO_UDP", ["R0402.2", [430, 405], [430, 450], "U0401.7"])

    # GND_OTG (Pins 2 and 8 + all Side 1 caps)
    s.add_flag("F_GND_OTG_T", "Ground", "GND_OTG", 260, 515, 0)
    s.wire("GND_OTG", ["N_C0401.2", [260, 525], [320, 525], [400, 525], [400, 500], "U0401.2"])
    s.wire("GND_OTG", ["N_C0402.2", [320, 525]])
    s.wire("GND_OTG", [[260, 525], "FLAG:F_GND_OTG_T"])

    s.add_flag("F_GND_OTG_B", "Ground", "GND_OTG", 320, 315, 0)
    s.wire("GND_OTG", ["N_C0404.2", [320, 335], [380, 335], [470, 335], [470, 440], "U0401.8"])
    s.wire("GND_OTG", ["N_C0403.2", [380, 335]])
    s.wire("GND_OTG", [[320, 335], "FLAG:F_GND_OTG_B"])

    # ---- SIDE 2 (MEASUREMENT / GND_ISO) ----
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 900, 600, 0)
    s.add_comp("N_C0405", "C14663", "100nF 50V", "Side2 3V3_DIG HF bypass to GND_ISO", 760, 560, 90)
    s.add_comp("N_C0406", "C15850", "10uF 25V", "Side2 3V3_DIG bulk cap to GND_ISO", 820, 560, 90)
    s.wire("3V3_DIG", ["U0401.16", [670, 510], [670, 600], [760, 600], [820, 600], "PORT:P_3V3_DIG"])
    s.wire("3V3_DIG", ["U0401.14", [640, 490], [670, 490], [670, 510]])
    s.wire("3V3_DIG", ["U0401.13", [640, 480], [640, 490]])
    s.wire("3V3_DIG", ["U0401.12", [640, 470], [640, 480]])
    s.wire("3V3_DIG", [[760, 600], "N_C0405.1"])
    s.wire("3V3_DIG", [[820, 600], "N_C0406.1"])

    # Downstream USB D-/D+ via 24R (C4198) — spread vertically by 60 mil!
    s.add_comp("R0403", "C4198", "24R 1%", "Downstream DD- 24R series termination", 770, 460, 0)
    s.add_comp("R0404", "C4198", "24R 1%", "Downstream DD+ 24R series termination", 770, 395, 0)
    s.add_port("P_USB_ISO_DM", "BI", "USB_ISO_DM", 900, 460, 0)
    s.add_port("P_USB_ISO_DP", "BI", "USB_ISO_DP", 900, 395, 0)
    s.wire("USB_ISO_DDM", ["U0401.11", "R0403.1"])
    s.wire("USB_ISO_DM", ["R0403.2", "PORT:P_USB_ISO_DM"])
    s.wire("USB_ISO_DDP", ["U0401.10", [690, 450], [690, 395], "R0404.1"])
    s.wire("USB_ISO_DP", ["R0404.2", "PORT:P_USB_ISO_DP"])

    s.add_flag("F_GND_ISO_T", "Ground", "GND_ISO", 860, 500, 0)
    s.wire("GND_ISO", ["U0401.15", [760, 500], [820, 500], "FLAG:F_GND_ISO_T"])
    s.wire("GND_ISO", ["N_C0405.2", [760, 500]])
    s.wire("GND_ISO", ["N_C0406.2", [820, 500]])
    s.add_flag("F_GND_ISO_B", "Ground", "GND_ISO", 660, 365, 0)
    s.wire("GND_ISO", ["U0401.9", [660, 440], "FLAG:F_GND_ISO_B"])

    s.add_note(150, 260, "ISOLATION BARRIER: Side1 (Pins 1-8) = GND_OTG / 5V_OTG_LIM. Side2 (Pins 9-16) = GND_ISO / 3V3_DIG (3.3V bypass per PDF Fig 5).", "#AA1111", 9, True)
    s.add_note(150, 242, "Full-Speed 12Mbps fixed: PDEN=SPU=VDD1, SPD=PIN=3V3_DIG. Both sides have 24R 1% series termination resistors.", "#225533", 8)
    return s.save()


def build_s06():
    """#03 S06_DUAL_LDO_ANA: U0601 LM27762DSSR (C473398) + N_NT0601/02"""
    s = SheetBuilder(
        6, "S06", "S06_DUAL_LDO_ANA",
        "S06: +-4.0V ANALOG DUAL RAIL — U0601 LM27762DSSR (3M PARENT)",
        "C473398 | 5V_ISO -> +3.984V (R1=232k/R2=100k) & -3.977V (R3=226k/R4=100k) | N_NT0601/02 Reducer Pads | OPA365 MUST NOT CONNECT",
        "U0601", "C473398", "LM27762DSSR", rank_str="#03 Tier S"
    )
    # U0601 at (520, 480):
    # Left (x=475): 1(PGOOD):500, 2(FB+):490, 3(VIN):480, 4(GND):470, 5(CP):460, 6(OUT-):450
    # Right (x=565): 13(EP):510, 12(EN+):500, 11(OUT+):490, 10(C1+):480, 9(C1-):470, 8(EN-):460, 7(FB-):450
    s.add_comp("U0601", "C473398", "LM27762DSSR", "[PARENT] Low-Noise +-4.0V Charge Pump + Dual LDO (WSON-12-EP)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "6"}, {"type": "right_of", "a": "11", "b": "3"}])

    # Input: 5V_ISO -> N_NT0601 (ADX_RED_150_025) -> LM27762_VIN -> U0601.3, U0601.12(EN+), U0601.8(EN-) + N_C0601 (4.7uF)
    s.add_port("P_5V_ISO", "IN", "5V_ISO", 160, 580, 180)
    s.add_comp("N_NT0601", None, "ADX_RED_150_025", "5V_ISO (0.60mm) -> LM27762_VIN (0.25mm) Reducer Pad", 250, 580, 0,
               reducer_device="ADX_RED_150_025", add_into_bom=False)
    s.add_comp("N_C0601", "C29823", "4.7uF 50V", "LM27762 VIN input cap (near Pin 3)", 340, 540, 90)
    s.wire("5V_ISO", ["PORT:P_5V_ISO", "N_NT0601.1"])
    # Route LM27762_VIN from N_NT0601.2 (270,580) to N_C0601.1 (340,555), to U0601.3 (475,480), and over top (y=580) to EN+(12) & EN-(8)
    s.wire("LM27762_VIN", ["N_NT0601.2", [340, 580], [410, 580], [660, 580]])
    s.wire("LM27762_VIN", [[340, 580], "N_C0601.1"])
    s.wire("LM27762_VIN", [[410, 580], [410, 480], "U0601.3"])
    s.wire("LM27762_VIN", [[660, 580], [660, 500], "U0601.12"])
    s.wire("LM27762_VIN", [[660, 500], [660, 460], "U0601.8"])

    # Flying capacitor C1 (1uF, C28323, dx=+-15) cleanly below at (615, 415) rot=0 -> pin1=(600,415), pin2=(630,415)
    s.add_comp("N_C0602", "C28323", "1uF 25V", "Charge pump flying capacitor C1", 615, 415, 0)
    s.wire("LM27762_C1P", ["U0601.10", [600, 480], "N_C0602.1"])
    s.wire("LM27762_C1N", ["U0601.9", [630, 470], "N_C0602.2"])

    # Charge pump output CP (Pin 5: 475,460) -> N_C0603 (4.7uF) to GND_ISO
    s.add_comp("N_C0603", "C29823", "4.7uF 50V", "Charge pump output cap CCPOUT", 360, 430, 90)
    s.wire("LM27762_CP", ["U0601.5", [430, 460], [430, 445], "N_C0603.1"])

    # Positive output OUT+ (Pin 11: 565,490) -> LM27762_VOUTP -> N_C0604 (4.7uF), R0601(232k)/R0602(100k) -> N_NT0602 -> POS_4V0_ANA
    s.add_comp("N_C0604", "C29823", "4.7uF 50V", "OUT+ stability cap (near Pin 11)", 710, 540, 90)
    s.add_comp("R0601", "C227719", "232k 1%", "FB+ upper resistor (+3.984V)", 770, 560, 90)
    s.add_comp("R0602", "C25803", "100k 1%", "FB+ lower resistor (R2>=50k per PDF)", 770, 490, 90)
    s.add_comp("N_NT0602", None, "ADX_RED_150_025", "POS_4V0_ANA (0.40mm) -> LM27762_VOUTP (0.25mm) Reducer Pad", 850, 620, 180,
               reducer_device="ADX_RED_150_025", add_into_bom=False)
    # Note: N_NT0602 rot=180 puts Pin 1 (Wide) on RIGHT (870,620) and Pin 2 (Thin) on LEFT (830,620)!
    s.add_port("P_POS_4V0", "OUT", "POS_4V0_ANA", 950, 620, 0)
    s.wire("LM27762_VOUTP", ["U0601.11", [680, 490], [680, 620], [710, 620], [770, 620], "N_NT0602.2"])
    s.wire("LM27762_VOUTP", [[710, 620], "N_C0604.1"])
    s.wire("LM27762_VOUTP", [[770, 620], "R0601.1"])
    s.wire("POS_4V0_ANA", ["N_NT0602.1", "PORT:P_POS_4V0"])
    # FB+ feedback from R0601.2(770,540)/R0602.1(770,510) -> route cleanly over top at y=650 to left side U0601.2(475,490)
    s.wire("LM27762_FBP", ["R0601.2", [770, 525], "R0602.1"])
    s.wire("LM27762_FBP", [[770, 525], [740, 525], [740, 660], [440, 660], [440, 490], "U0601.2"])

    # Negative output OUT- (Pin 6: 475,450) -> NEG_4V0_ANA -> N_C0605 (4.7uF), R0603(226k)/R0604(100k) -> P_NEG_4V0
    s.add_comp("N_C0605", "C29823", "4.7uF 50V", "OUT- stability cap (near Pin 6)", 710, 325, 90)
    s.add_comp("R0603", "C103432", "226k 1%", "FB- lower resistor (-3.977V)", 770, 330, 90)
    s.add_comp("R0604", "C25803", "100k 1%", "FB- upper resistor to GND_ISO (R4>=50k)", 770, 400, 90)
    s.add_port("P_NEG_4V0", "OUT", "NEG_4V0_ANA", 950, 290, 0)
    s.wire("NEG_4V0_ANA", ["U0601.6", [450, 450], [450, 290], [710, 290], [770, 290], "PORT:P_NEG_4V0"])
    s.wire("NEG_4V0_ANA", [[710, 290], "N_C0605.2"])
    s.wire("NEG_4V0_ANA", [[770, 290], "R0603.2"])
    # FB- (Pin 7: 565,450) -> junction R0603.1(770,350)/R0604.2(770,380) at (770,365)
    s.wire("LM27762_FBN", ["R0603.1", [770, 365], "R0604.2"])
    s.wire("LM27762_FBN", ["U0601.7", [660, 450], [660, 365], [770, 365]])

    # GND_ISO connections: U0601.4(GND), U0601.1(PGOOD per PDF unused->GND), U0601.13(EP), all cap/resistor returns
    s.add_flag("F_GND_L", "Ground", "GND_ISO", 340, 370, 0)
    s.wire("GND_ISO", ["N_C0601.2", [340, 500], [310, 500], [310, 390], [340, 390], [360, 390]])
    s.wire("GND_ISO", [[340, 390], "FLAG:F_GND_L"])
    s.wire("GND_ISO", ["N_C0603.2", [360, 390]])
    s.add_flag("F_GND_IC", "Ground", "GND_ISO", 460, 540, 0)
    s.wire("GND_ISO", ["U0601.1", [460, 500], "FLAG:F_GND_IC"])
    s.wire("GND_ISO", ["U0601.4", [460, 470], [460, 500]])
    s.add_flag("F_GND_EP", "Ground", "GND_ISO", 605, 545, 0)
    s.wire("GND_ISO", ["U0601.13", [605, 510], "FLAG:F_GND_EP"])
    s.add_flag("F_GND_R", "Ground", "GND_ISO", 830, 440, 0)
    s.wire("GND_ISO", ["N_C0604.2", [710, 450], [770, 450], [830, 450], "FLAG:F_GND_R"])
    s.wire("GND_ISO", ["R0602.2", [770, 450]])
    s.wire("GND_ISO", ["R0604.1", [770, 450]])
    s.wire("GND_ISO", ["N_C0605.1", [710, 450]])

    s.add_note(150, 250, "INVARIANT: +-4.0V_ANA supplies ONLY OPA2197, LMH6643MAX, and BAV99 clamps. NEVER connect to OPA365 (+3.3V_ANA max 5.5V)!", "#AA1111", 9, True)
    return s.save()


def build_s11():
    """#04 S11_MCU_RP2354B: U1101 RP2354B (C39843328, QFN-80-EP) + SMPS + N_NT1101/02 + TP1101..04"""
    s = SheetBuilder(
        11, "S11", "S11_MCU_RP2354B",
        "S11: MAIN MCU + SMPS — U1101 RP2354B QFN-80 (3M PARENT)",
        "C39843328 (2MB Flash, 520KB SRAM, 3 PIO, 48 GPIO) | L1101 3.3uH SMPS | USB 27R | N_NT1101/02 | Internal SWD/RUN TP1101..04",
        "U1101", "C39843328", "RP2354B", rank_str="#04 Tier S"
    )
    # U1101 at (540, 480) -> Left pins x=465 (y=670..280), Right pins x=615 (y=280..680)
    s.add_comp("U1101", "C39843328", "RP2354B", "[PARENT] Dual-Core MCU 48 GPIO / 2MB Flash / 3 PIO (QFN-80)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "40"}, {"type": "right_of", "a": "80", "b": "1"}])

    # ---- LEFT SIDE GPIOs (direct horizontal NetPorts at x=350, rot=180) ----
    left_ports = [
        ("1",  "ADC1_D4", "IN"),   ("2",  "ADC1_D5", "IN"),   ("3",  "ADC1_D6", "IN"),   ("4",  "ADC1_D7", "IN"),
        ("6",  "ADC1_D8", "IN"),   ("7",  "ADC1_D9", "IN"),   ("8",  "ADC2_D0", "IN"),   ("9",  "ADC2_D1", "IN"),
        ("11", "ADC2_D2", "IN"),   ("12", "ADC2_D3", "IN"),   ("13", "ADC2_D4", "IN"),   ("14", "ADC2_D5", "IN"),
        ("16", "ADC2_D6", "IN"),   ("17", "ADC2_D7", "IN"),   ("18", "ADC2_D8", "IN"),   ("19", "ADC2_D9", "IN"),
        ("20", "ADC_CLK", "OUT"),
        ("21", "LA_D0", "BI"),     ("22", "LA_D1", "BI"),     ("23", "LA_D2", "BI"),
        ("25", "LA_D3", "BI"),     ("26", "LA_D4", "BI"),     ("27", "LA_D5", "BI"),     ("28", "LA_D6", "BI"),
        ("30", "XTAL_XIN", "IN"),  ("31", "XTAL_XOUT", "OUT"),
        ("36", "LA_D7", "BI"),
        ("37", "DAC_D0", "OUT"),   ("38", "DAC_D1", "OUT"),   ("39", "DAC_D2", "OUT"),   ("40", "DAC_D3", "OUT"),
    ]
    for pnum, net, pdir in left_ports:
        px, py = s.pt(f"U1101.{pnum}")
        s.add_port(f"P_{net}", pdir, net, 350, py, 180)
        s.wire(net, [f"PORT:P_{net}", f"U1101.{pnum}"])

    # ---- RIGHT SIDE GPIOs (direct horizontal NetPorts at x=730, rot=0) ----
    right_ports = [
        ("42", "DAC_D4", "OUT"),   ("43", "DAC_D5", "OUT"),   ("44", "DAC_D6", "OUT"),   ("45", "DAC_D7", "OUT"),
        ("46", "DAC_CLK", "OUT"),  ("47", "DMM_CLKIN", "OUT"),("48", "DMM_DRDY_N", "IN"),
        ("49", "SPI1_MISO", "IN"), ("52", "DMM_CS_N", "OUT"), ("53", "SPI1_SCK", "OUT"), ("54", "SPI1_MOSI", "OUT"),
        ("55", "SR_LATCH", "OUT"), ("56", "BUZZER_PWM", "OUT"),("57", "SR_OE_N", "OUT"), ("58", "TRIG_AUX", "BI"),
        ("77", "ADC1_D0", "IN"),   ("78", "ADC1_D1", "IN"),   ("79", "ADC1_D2", "IN"),   ("80", "ADC1_D3", "IN"),
    ]
    for pnum, net, pdir in right_ports:
        px, py = s.pt(f"U1101.{pnum}")
        s.add_port(f"P_{net}", pdir, net, 730, py, 0)
        s.wire(net, [f"U1101.{pnum}", f"PORT:P_{net}"])

    # ---- USB D-/D+ (Pins 66, 67 -> 27R C25190, cleanly staggered vertically to avoid overlap) ----
    s.add_comp("R1101", "C25190", "27R 1%", "USB D- 27R series termination", 850, 530, 0)
    s.add_comp("R1102", "C25190", "27R 1%", "USB D+ 27R series termination", 850, 585, 0)
    s.add_port("P_USB_ISO_DM", "BI", "USB_ISO_DM", 950, 530, 0)
    s.add_port("P_USB_ISO_DP", "BI", "USB_ISO_DP", 950, 585, 0)
    s.wire("MCU_USB_DM", ["U1101.66", "R1101.1"])
    s.wire("USB_ISO_DM", ["R1101.2", "PORT:P_USB_ISO_DM"])
    s.wire("MCU_USB_DP", ["U1101.67", [790, 540], [790, 585], "R1102.1"])
    s.wire("USB_ISO_DP", ["R1102.2", "PORT:P_USB_ISO_DP"])

    # ---- QSPI Internal Flash (Pins 70..74 NC, Pin 75 QSPI_SS -> 10k PU + BOOTSEL_N) ----
    for p, nm in [("70", "QSPI_SD3"), ("71", "QSPI_SCLK"), ("72", "QSPI_SD0"), ("73", "QSPI_SD2"), ("74", "QSPI_SD1")]:
        s.add_nc("U1101", p, f"RP2354B internal 2MB stacked QSPI Flash ({nm} internally bonded)")
    # Pin 75 (615, 620) -> 10k pull-up R1103 + BOOTSEL_N port (cleared right of ADC1_D0..3!)
    s.add_comp("R1103", "C25804", "10k 1%", "QSPI_SS boot pull-up to MCU_IOVDD", 850, 665, 0)
    s.add_port("P_BOOTSEL_N", "IN", "BOOTSEL_N", 950, 620, 0)
    s.wire("BOOTSEL_N", ["U1101.75", [810, 620], "PORT:P_BOOTSEL_N"])
    s.wire("BOOTSEL_N", [[810, 620], [810, 665], "R1103.1"])
    s.add_pwr("MCU_IOVDD", "R1103.2", dy=15, dx=10, tag="F_IOVDD_QSPI")

    # ---- SWD & RUN Internal Test Pads (placed cleanly in left margin x=150, spaced vertically!) ----
    s.add_comp("TP1101", "C5199798", "TP_SWCLK", "Internal SWCLK debug test pad (no enclosure hole)", 150, 385, 180)
    s.add_comp("TP1102", "C5199798", "TP_SWDIO", "Internal SWDIO debug test pad", 150, 340, 180)
    s.add_comp("TP1103", "C5199798", "TP_RUN", "Internal RUN reset test pad", 150, 295, 180)
    s.add_comp("TP1104", "C5199798", "TP_GND", "Internal SWD GND_ISO reference test pad", 150, 250, 180)
    s.add_comp("R1104", "C25804", "10k 1%", "RUN reset pull-up to MCU_IOVDD", 240, 250, 90)
    s.wire("MCU_SWCLK", ["TP1101.1", [260, 385], [260, 350], "U1101.33"])
    s.wire("MCU_SWDIO", ["TP1102.1", "U1101.34"])
    s.wire("MCU_RUN", ["TP1103.1", [240, 295], [280, 295], [280, 330], "U1101.35"])
    s.wire("MCU_RUN", [[240, 295], "R1104.1"])
    s.add_pwr("MCU_IOVDD", "R1104.2", dy=-15, dx=0, tag="F_IOVDD_RUN")
    s.add_gnd("GND_ISO", "TP1104.1", dy=-15, dx=15, tag="F_GND_TP")

    # ---- POWER TREE & REDUCER PADS (N_NT1101 -> MCU_IOVDD, N_NT1102 -> MCU_VREG_VIN) ----
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 150, 710, 180)
    s.add_comp("N_NT1101", None, "ADX_RED_040_020", "3V3_DIG (0.40mm) -> MCU_IOVDD (0.20mm) Reducer Pad", 250, 725, 0,
               reducer_device="ADX_RED_040_020", add_into_bom=False)
    s.add_comp("N_NT1102", None, "ADX_RED_040_020", "3V3_DIG (0.40mm) -> MCU_VREG_VIN (0.20mm) Reducer Pad", 250, 685, 0,
               reducer_device="ADX_RED_040_020", add_into_bom=False)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [200, 710], [200, 725], "N_NT1101.1"])
    s.wire("3V3_DIG", [[200, 710], [200, 685], "N_NT1102.1"])
    s.add_pwr("MCU_IOVDD", "N_NT1101.2", dy=0, dx=30, tag="F_MCU_IOVDD_SRC")
    s.add_pwr("MCU_VREG_VIN", "N_NT1102.2", dy=0, dx=30, tag="F_MCU_VREG_SRC")

    for pnum, side in [
        ("5", "L"), ("15", "L"), ("24", "L"), ("29", "L"),
        ("41", "R"), ("50", "R"), ("59", "R"), ("60", "R"), ("68", "R"), ("69", "R"), ("76", "R")
    ]:
        dx = -25 if side == "L" else 25
        s.add_pwr("MCU_IOVDD", f"U1101.{pnum}", dy=0, dx=dx, tag=f"F_IOVDD_P{pnum}")

    # Dedicated IOVDD decoupling bank (spaced 55 mil apart along bottom-left)
    for i, cx in enumerate([160, 215, 270, 325], 1):
        s.add_comp(f"N_C11{i:02d}", "C14663", "100nF 50V", f"MCU_IOVDD bypass cap #{i}", cx, 170, 90)
        s.add_pwr("MCU_IOVDD", f"N_C11{i:02d}.1", dy=10, dx=0, tag=f"F_IOVDD_C{i}")
        s.add_gnd("GND_ISO", f"N_C11{i:02d}.2", dy=-15, dx=0, tag=f"F_GND_C{i}")

    # ---- INTERNAL 1.1V BUCK SMPS (Pins 61..65 + L1101 3.3uH + 4.7uF in/out + DVDD Pins 10, 32, 51) ----
    s.add_pwr("MCU_VREG_VIN", "U1101.61", dy=0, dx=25, tag="F_VREG_AVDD")
    s.add_gnd("GND_ISO", "U1101.62", dy=0, dx=25, tag="F_VREG_PGND")
    s.add_pwr("MCU_VREG_VIN", "U1101.64", dy=0, dx=25, tag="F_VREG_VIN")
    s.add_comp("N_C1105", "C29823", "4.7uF 50V", "VREG_VIN SMPS input bulk cap (near Pin 64)", 980, 445, 90)
    s.add_pwr("MCU_VREG_VIN", "N_C1105.1", dy=15, dx=0, tag="F_VREG_CIN")
    s.add_gnd("GND_ISO", "N_C1105.2", dy=-15, dx=0, tag="F_GND_VCIN")

    s.add_comp("L1101", "C42411119", "3.3uH RP235x SMPS", "Official RP235x polarized 3.3uH SMPS inductor", 850, 480, 0)
    s.add_comp("N_C1106", "C29823", "4.7uF 50V", "1V1_DVDD SMPS output bulk cap (near VREG_FB)", 920, 445, 90)
    s.wire("MCU_VREG_LX", ["U1101.63", [800, 500], [800, 480], "L1101.1"])
    s.wire("1V1_DVDD", ["L1101.2", [920, 480], "N_C1106.1"])
    s.add_pwr("1V1_DVDD", "U1101.65", dy=0, dx=25, tag="F_VREG_FB")
    s.add_pwr("1V1_DVDD", "L1101.2", dy=20, dx=20, tag="F_1V1_SRC")
    s.add_gnd("GND_ISO", "N_C1106.2", dy=-15, dx=0, tag="F_GND_1V1OUT")

    for pnum, side in [("10", "L"), ("32", "L"), ("51", "R")]:
        dx = -25 if side == "L" else 25
        s.add_pwr("1V1_DVDD", f"U1101.{pnum}", dy=0, dx=dx, tag=f"F_DVDD_P{pnum}")
    for i, cx in enumerate([850, 910, 970], 7):
        s.add_comp(f"N_C11{i:02d}", "C14663", "100nF 50V", f"1V1_DVDD core bypass cap #{i-6}", cx, 330, 90)
        s.add_pwr("1V1_DVDD", f"N_C11{i:02d}.1", dy=10, dx=0, tag=f"F_1V1_C{i}")
        s.add_gnd("GND_ISO", f"N_C11{i:02d}.2", dy=-15, dx=0, tag=f"F_GND_1V1C{i}")

    s.add_gnd("GND_ISO", "U1101.81", dy=0, dx=25, tag="F_MCU_GND_EP")

    s.add_note(430, 210, "RP2354B: PIO0(0-20)=MS9280x2+CLK | PIO1(21-28)=8ch LA | PIO2(29-37)=MS9708+CLK | SPI1(40-43)=DMM+SR | GPIO46=SR_OE_N", "#225533", 8, True)
    return s.save()


def build_s33():
    """#05 S33_DMM_ADS131M04: U3301 ADS131M04IPWR (C2862562) + K_NT3301..04 + RL60-300 + 50mR + 10R + S3MBx2 + J3301"""
    s = SheetBuilder(
        33, "S33", "S33_DMM_ADS131M04",
        "S33: 24-BIT DMM & DUAL SHUNT — U3301 ADS131M04IPWR (3M PARENT)",
        "C2862562 (Int 1.200V ref, 220nF CAP) | J3301 [I] -> RL60-300 -> 50mR(3W) + 10R(0.1%) | K_NT3301..04 Kelvin | S3MBx2 low-leak silicon",
        "U3301", "C2862562", "ADS131M04IPWR", rank_str="#05 Tier S"
    )
    # U3301 at (720, 500):
    # Left (x=645): 1(AVDD):545, 2(AGND):535, 3(AIN0P):525, 4(AIN0N):515, 5(AIN1N):505, 6(AIN1P):495, 7(AIN2P):485, 8(AIN2N):475, 9(AIN3N):465, 10(AIN3P):455
    # Right (x=795): 20(DVDD):545, 19(DGND):535, 18(CAP):525, 17(CLKIN):515, 16(DIN):505, 15(DOUT):495, 14(SCLK):485, 13(DRDY#):475, 12(CS#):465, 11(SYNC#/RESET#):455
    s.add_comp("U3301", "C2862562", "ADS131M04IPWR", "[PARENT] 24-bit 4ch Simultaneous Delta-Sigma ADC (TSSOP-20)", 720, 500, 0,
               assertions=[{"type": "above", "a": "1", "b": "10"}, {"type": "right_of", "a": "20", "b": "1"}])

    # ---- POWER & CAP (220nF mandatory per PDF Sec 10.1) ----
    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 600, 620, 180)
    s.add_comp("N_C3301", "C28323", "1uF 25V", "AVDD 1uF decoupler per PDF Sec 10.3", 645, 585, 90)
    s.add_comp("N_C3302", "C28323", "1uF 25V", "DVDD 1uF decoupler per PDF Sec 10.3", 795, 585, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [645, 620], [795, 620]])
    s.wire("3V3_ANA", [[645, 620], "N_C3301.1"])
    s.wire("3V3_ANA", ["N_C3301.1", [620, 600], [620, 545], "U3301.1"])  # wait: N_C3301.1 is (645,600), so wire straight!
    # Wait: N_C3301 at (645, 585) rot=90 -> pin1=(645,600), pin2=(645,570) -> avoid colliding with U3301.1 at (645,545)!
    # Let's check! Put N_C3301 at (620, 585) rot=90 (pin1=620,600, pin2=620,570) and N_C3302 at (820, 585) rot=90 (pin1=820,600, pin2=820,570).
    s.sheet["components"] = [c for c in s.sheet["components"] if c["ref"] not in ("N_C3301", "N_C3302")]
    s.sheet["wires"] = []
    s.sheet["connections"] = {"3V3_ANA": ["PORT:P_3V3_ANA"]}
    s.add_comp("N_C3301", "C28323", "1uF 25V", "AVDD 1uF decoupler per PDF Sec 10.3", 600, 595, 90)
    s.add_comp("N_C3302", "C28323", "1uF 25V", "DVDD 1uF decoupler per PDF Sec 10.3", 840, 595, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [600, 620], [625, 620], [815, 620], [840, 620]])
    s.wire("3V3_ANA", [[600, 620], "N_C3301.1"])
    s.wire("3V3_ANA", [[625, 620], [625, 545], "U3301.1"])
    s.wire("3V3_ANA", [[815, 620], [815, 545], "U3301.20"])
    s.wire("3V3_ANA", [[840, 620], "N_C3302.1"])
    s.add_gnd("GND_ISO", "N_C3301.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C3302.2", dy=-15, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "U3301.2", dy=0, dx=-25, tag="F_AGND")
    s.add_gnd("GND_ISO", "U3301.19", dy=0, dx=25, tag="F_DGND")

    # Pin 18 CAP (795, 525) -> 220nF (C21120) to GND_ISO (mandatory per PDF Sec 10.1 for DVDD>2.7V)
    s.add_comp("N_C3303", "C21120", "220nF 25V", "ADS131M04 internal 1.8V LDO CAP bypass (PDF Sec 10.1)", 865, 525, 0)
    s.wire("DMM_LDO_CAP", ["U3301.18", "N_C3303.1"])
    s.add_gnd("GND_ISO", "N_C3303.2", dy=-15, dx=10, tag="F_GND_CAP")

    # ---- SPI1 / CLKIN / DRDY# / SYNC# (Right side) ----
    for pnum, net, pdir in [
        ("17", "DMM_CLKIN", "IN"),
        ("16", "SPI1_MOSI", "IN"),
        ("15", "SPI1_MISO", "OUT"),
        ("14", "SPI1_SCK", "IN"),
        ("13", "DMM_DRDY_N", "OUT"),
        ("12", "DMM_CS_N", "IN"),
    ]:
        _, py = s.pt(f"U3301.{pnum}")
        s.add_port(f"P_{net}", pdir, net, 910, py, 0)
        s.wire(net, [f"U3301.{pnum}", f"PORT:P_{net}"])

    # Pin 11 SYNC#/RESET# (795, 455) -> 10k pull-up to 3V3_ANA (keep active, not in reset)
    s.add_comp("R3305", "C25804", "10k 1%", "SYNC#/RESET# pull-up to 3V3_ANA", 845, 425, 90)
    s.wire("DMM_SYNC_N", ["U3301.11", [845, 455], "R3305.1"])
    s.add_pwr("3V3_ANA", "R3305.2", dy=-15, dx=0, tag="F_3V3_SYNC")  # wait: put R3305 pin1 at 445 -> R3305 at (845,425) has pin1=(845,445), pin2=(845,405)

    # ---- CH0 & CH1 DMM VOLTAGE INPUTS (AIN0P/N, AIN1P/N) ----
    s.add_port("P_CH1_DMM", "IN", "CH1_DMM_IN", 520, 525, 180)
    s.wire("CH1_DMM_IN", ["PORT:P_CH1_DMM", "U3301.3"])
    s.add_gnd("GND_ISO", "U3301.4", dy=0, dx=-35, tag="F_AIN0N")
    s.add_gnd("GND_ISO", "U3301.5", dy=0, dx=-35, tag="F_AIN1N")
    s.add_port("P_CH2_DMM", "IN", "CH2_DMM_IN", 520, 495, 180)
    s.wire("CH2_DMM_IN", ["PORT:P_CH2_DMM", "U3301.6"])

    # ---- HIGH-CURRENT & LOW-CURRENT DUAL SHUNT PATH (Left side: J3301 -> PTC -> 50mR -> 10R -> GND_ISO) ----
    # J3301 (C81276, 1P THT banana wire pad, pin1=(-15,0) -> rot=180 puts pin1 at +15)
    s.add_comp("J3301", "C81276", "BANANA_I_PAD", "Panel 4mm Safety Banana Jack J4 [I] heavy wire THT solder pad (3A)", 140, 420, 180)
    # F3301 RL60-300 PTC (C20859, dx=+-35) at (220, 420) -> pin1=185, pin2=255
    s.add_comp("F3301", "C20859", "RL60-300 60V/3A PTC", "Resettable 60V/3A PTC overcurrent protection (sealed enclosure)", 220, 420, 0)
    # R3301 50mR 3W Shunt (C5375474, dx=+-20) at (320, 420) -> pin1=300, pin2=340
    s.add_comp("R3301", "C5375474", "50mR 3W 1%", "High-current shunt (+-3A -> +-150mV, Gain=8 FSR)", 320, 420, 0)
    # R3302 10R 0.1% Shunt (C319923, dx=+-20) at (420, 420) -> pin1=400, pin2=440
    s.add_comp("R3302", "C319923", "10R 0.1% 25ppm", "Low-current shunt (uA..100mA, bypassed by K3501 in 3A mode)", 420, 420, 0)
    s.wire("I_IN_RAW", ["J3301.1", "F3301.1"])
    s.wire("I_SHUNT_HI_P", ["F3301.2", [280, 420], "R3301.1"])
    s.wire("I_SHUNT_MID", ["R3301.2", [370, 420], "R3302.1"])
    s.add_gnd("GND_ISO", "R3302.2", dy=-30, dx=20, tag="F_GND_SHUNT")

    # Anti-parallel low-leakage silicon protection diodes S3MB (C47524) across 10R shunt (I_SHUNT_MID <-> GND_ISO)
    # C47524: 1(K):(-20,0), 2(A):(20,0). rot=90 -> 1(K) TOP, 2(A) BOT; rot=270 -> 2(A) TOP, 1(K) BOT
    s.add_comp("D3301", "C47524", "S3MB 3A Si", "10R shunt positive clamp (+0.7V, LOW-LEAK SILICON — NO SCHOTTKY!)", 350, 355, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("D3302", "C47524", "S3MB 3A Si", "10R shunt negative clamp (-0.7V, LOW-LEAK SILICON — NO SCHOTTKY!)", 410, 355, 270,
               assertions=[{"type": "above", "a": "2", "b": "1"}])
    s.wire("I_SHUNT_MID", [[370, 420], [370, 395], [350, 395], "D3301.1"])
    s.wire("I_SHUNT_MID", [[370, 395], [410, 395], "D3302.2"])
    s.add_flag("F_GND_CLAMP", "Ground", "GND_ISO", 380, 305, 0)
    s.wire("GND_ISO", ["D3301.2", [350, 325], [380, 325], [410, 325], "D3302.1"])
    s.wire("GND_ISO", [[380, 325], "FLAG:F_GND_CLAMP"])

    # Export I_SHUNT_MID to S35_RLY_SHUNT (K3501 latching relay 10R bypass)
    s.add_port("P_I_SHUNT_MID", "BI", "I_SHUNT_MID", 220, 355, 180)
    s.wire("I_SHUNT_MID", ["PORT:P_I_SHUNT_MID", [280, 355], [280, 395], [350, 395]])

    # ---- 4-WIRE KELVIN REDUCER PADS (K_NT3301..04, ADX_RED_150_020, add_into_bom=false) ----
    # Place K_NT3301..04 horizontally at x=530, y=485, 475, 465, 455? Wait: pins are 485(AIN2P), 475(AIN2N), 465(AIN3N), 455(AIN3P)!
    # Space them vertically by 25 mil at x=540 so labels don't overlap!
    # K_NT3301 (y=485 -> AIN2P), K_NT3302 (y=460 -> AIN2N), K_NT3303 (y=435 -> AIN3P), K_NT3304 (y=410 -> AIN3N)
    #Wait: let's keep x=540 clear of R3302 (x=420, pin2=440)! Yes, 540-20=520 > 440!
    s.add_comp("K_NT3301", None, "ADX_RED_150_020", "50mR Shunt Kelvin (+) tap -> AIN2P", 540, 485, 0, reducer_device="ADX_RED_150_020", add_into_bom=False)
    s.add_comp("K_NT3302", None, "ADX_RED_150_020", "50mR Shunt Kelvin (-) tap -> AIN2N", 540, 465, 0, reducer_device="ADX_RED_150_020", add_into_bom=False)
    s.add_comp("K_NT3303", None, "ADX_RED_150_020", "10R Shunt Kelvin (+) tap -> AIN3P", 540, 445, 0, reducer_device="ADX_RED_150_020", add_into_bom=False)
    s.add_comp("K_NT3304", None, "ADX_RED_150_020", "10R Shunt Kelvin (-) tap -> AIN3N", 540, 425, 0, reducer_device="ADX_RED_150_020", add_into_bom=False)

    # Connect Kelvin Pin 1 (trunk side, x=520)
    s.wire("I_SHUNT_HI_P", [[280, 420], [280, 485], "K_NT3301.1"])
    s.wire("I_SHUNT_MID", [[370, 420], [370, 465], "K_NT3302.1"])
    s.wire("I_SHUNT_MID", [[370, 465], [485, 465], [485, 445], "K_NT3303.1"])
    s.wire("GND_ISO", ["R3302.2", [460, 420], [460, 425], "K_NT3304.1"])

    # Connect Kelvin Pin 2 (sense side, x=560) to U3301 AIN2P(485), AIN2N(475), AIN3P(455), AIN3N(465)
    s.wire("I_SENSE_HI_P", ["K_NT3301.2", "U3301.7"])
    s.wire("I_SENSE_HI_N", ["K_NT3302.2", [580, 465], [580, 475], "U3301.8"])
    s.wire("I_SENSE_LO_P", ["K_NT3303.2", [600, 445], [600, 455], "U3301.10"])
    s.wire("I_SENSE_LO_N", ["K_NT3304.2", [620, 425], [620, 465], "U3301.9"])

    s.add_note(130, 260, "INVARIANTS: (1) ADS131M04 uses internal 1.200V ref (220nF on CAP Pin18, NO 2.5V ref). (2) S3MB low-leak Si clamp ONLY (NO Schottky!).", "#AA1111", 9, True)
    return s.save()


def build_s34():
    """#06 S34_HBR_RLY5: U3401 DRV8837DSGR (C39159) for K3501 10R shunt latching relay"""
    s = SheetBuilder(
        34, "S34", "S34_HBR_RLY5",
        "S34: SHUNT RELAY H-BRIDGE — U3401 DRV8837DSGR (3M PARENT)",
        "C39159 (5V VM, 3V3_DIG VCC/nSLEEP, 100k safe PD on IN1/IN2) | Drives K3501 (S35) single-coil latching shunt bypass relay",
        "U3401", "C39159", "DRV8837DSGR", rank_str="#06 Tier S"
    )
    # DRV8837 at (540, 480):
    # Left (x=485): 1(VM):495, 2(OUT1):485, 3(OUT2):475, 4(GND):465
    # Right (x=595): 8(VCC):495, 7(nSLEEP):485, 6(IN1):475, 5(IN2):465; Bottom: 9(EP):(540, 445)
    s.add_comp("U3401", "C39159", "DRV8837DSGR", "[PARENT] 5V Single-Coil Latching Relay H-Bridge Driver (WSON-8-EP)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    # VM (5V_ISO) + 100nF + 10uF (placed at y=550 so GND flags sit cleanly at y=515, above RLY5_COIL_P at y=485)
    s.add_port("P_5V_ISO", "IN", "5V_ISO", 240, 590, 180)
    s.add_comp("N_C3401", "C14663", "100nF 50V", "VM 5V_ISO HF bypass", 340, 550, 90)
    s.add_comp("C3402", "C15850", "10uF 25V", "VM 5V_ISO relay pulse bulk cap", 400, 550, 90)
    s.wire("5V_ISO", ["PORT:P_5V_ISO", [340, 590], [400, 590], [450, 590], [450, 495], "U3401.1"])
    s.wire("5V_ISO", [[340, 590], "N_C3401.1"])
    s.wire("5V_ISO", [[400, 590], "C3402.1"])
    s.add_gnd("GND_ISO", "N_C3401.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "C3402.2", dy=-15, dx=0, tag="F_GND_C2")

    # Coil outputs OUT1(485), OUT2(475) -> Ports to S35
    s.add_port("P_RLY5_COIL_P", "OUT", "RLY5_COIL_P", 240, 485, 180)
    s.add_port("P_RLY5_COIL_N", "OUT", "RLY5_COIL_N", 240, 475, 180)
    s.wire("RLY5_COIL_P", ["PORT:P_RLY5_COIL_P", "U3401.2"])
    s.wire("RLY5_COIL_N", ["PORT:P_RLY5_COIL_N", "U3401.3"])

    # GND & EP
    s.add_gnd("GND_ISO", "U3401.4", dy=-35, dx=-25, tag="F_GND_IC")
    s.add_gnd("GND_ISO", "U3401.9", dy=-25, dx=0, tag="F_GND_EP")

    # VCC (3V3_DIG) + nSLEEP tied high + 100nF bypass
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 840, 560, 0)
    s.add_comp("N_C3403", "C14663", "100nF 50V", "VCC 3V3_DIG logic bypass", 740, 520, 90)
    s.wire("3V3_DIG", ["U3401.8", [640, 495], [640, 560], [740, 560], "PORT:P_3V3_DIG"])
    s.wire("3V3_DIG", ["U3401.7", [640, 485], [640, 495]])
    s.wire("3V3_DIG", [[740, 560], "N_C3403.1"])
    s.add_gnd("GND_ISO", "N_C3403.2", dy=-15, dx=0, tag="F_GND_C3")

    # Control inputs IN1(475), IN2(465) + 100k safe startup pull-downs
    s.add_port("P_RLY5_IN1", "IN", "RLY5_IN1", 840, 475, 0)
    s.add_port("P_RLY5_IN2", "IN", "RLY5_IN2", 840, 465, 0)
    s.add_comp("R3401", "C25803", "100k 1%", "Safe startup pull-down on IN1 (coast)", 690, 415, 90)
    s.add_comp("R3402", "C25803", "100k 1%", "Safe startup pull-down on IN2 (coast)", 750, 415, 90)
    s.wire("RLY5_IN1", ["U3401.6", [690, 475], "PORT:P_RLY5_IN1"])
    s.wire("RLY5_IN1", [[690, 475], "R3401.1"])
    s.wire("RLY5_IN2", ["U3401.5", [750, 465], "PORT:P_RLY5_IN2"])
    s.wire("RLY5_IN2", [[750, 465], "R3402.1"])
    s.add_gnd("GND_ISO", "R3401.2", dy=-15, dx=0, tag="F_GND_R1")
    s.add_gnd("GND_ISO", "R3402.2", dy=-15, dx=0, tag="F_GND_R2")

    s.add_note(180, 310, "SAFE STARTUP: IN1=IN2=LOW (100k PD) -> H-bridge coast (0mA). Latching relay K3501 stays in safe NC (50mR bypass) state.", "#225533", 8, True)
    return s.save()


def build_s35():
    """#07 S35_RLY_SHUNT: K3501 G6KU-2F-Y-TR DC5 (C2153173) 2-pole parallel 4A 10R shunt bypass"""
    s = SheetBuilder(
        35, "S35", "S35_RLY_SHUNT",
        "S35: 10R SHUNT BYPASS RELAY — K3501 G6KU-2F-Y-TR DC5 (3M PARENT)",
        "C2153173 Omron DPDT Latching (2 poles in parallel = 4A, ~35mR, 0nA leakage, 0mW steady) | NC (RESET) = Safe 50mR Bypass",
        "K3501", "C2153173", "G6KU-2F-Y-TR DC5", rank_str="#07 Tier S"
    )
    # G6KU-2F-Y-TR DC5 pins at rot=0:
    # Top (y+30): 8:(-10,30), 7:(0,30), 6:(10,30), 5:(20,30)
    # Bot (y-30): 1:(-10,-30), 2:(0,-30), 3:(10,-30), 4:(20,-30)
    # Verified from Omron PDF p7 (g6ku_p7.png):
    #   Coil: Pin 1 (+SET/-RESET), Pin 8 (-SET/+RESET)
    #   Pole A: Pin 3 (COM), Pin 2 (NC @ RESET), Pin 4 (NO @ SET)
    #   Pole B: Pin 6 (COM), Pin 7 (NC @ RESET), Pin 5 (NO @ SET)
    s.add_comp("K3501", "C2153173", "G6KU-2F-Y-TR DC5", "[PARENT] 5V Single-Winding Latching DPDT Relay (2A/pole -> 4A parallel)", 540, 480, 0,
               assertions=[{"type": "above", "a": "8", "b": "1"}, {"type": "right_of", "a": "5", "b": "8"}])

    # Coil Pins 1 (530, 450) and 8 (530, 510)
    s.add_port("P_RLY5_COIL_P", "IN", "RLY5_COIL_P", 320, 420, 180)
    s.add_port("P_RLY5_COIL_N", "IN", "RLY5_COIL_N", 320, 540, 180)
    s.wire("RLY5_COIL_P", ["PORT:P_RLY5_COIL_P", [530, 420], "K3501.1"])
    s.wire("RLY5_COIL_N", ["PORT:P_RLY5_COIL_N", [530, 540], "K3501.8"])

    # Parallel DPDT Contacts:
    # COM (Pins 3 & 6) -> I_SHUNT_MID (high side of 10R shunt)
    # NC  (Pins 2 & 7) -> GND_ISO (bypasses 10R shunt when RESET = safe 50mR high-current mode!)
    # NO  (Pins 4 & 5) -> Intentional NC (open circuit in 10R uA measurement mode -> 0 nA leakage!)
    s.add_port("P_I_SHUNT_MID", "BI", "I_SHUNT_MID", 760, 480, 0)
    # Pin 6 is (550, 510), Pin 3 is (550, 450)
    s.wire("I_SHUNT_MID", ["K3501.6", [550, 560], [640, 560], [640, 480], "PORT:P_I_SHUNT_MID"])
    s.wire("I_SHUNT_MID", ["K3501.3", [550, 400], [640, 400], [640, 480]])

    # Pin 7 is (540, 510), Pin 2 is (540, 450) -> route cleanly to GND_ISO flags
    s.add_gnd("GND_ISO", "K3501.7", dy=35, dx=0, tag="F_GND_NC_B")  # Wait: Ground flag pointing down at y=545 sits nicely at top or route right!
    # Even cleaner: route Pin 7 (540,510) -> [540,585] -> [470,585] -> GND flag; Pin 2 (540,450) -> [540,390] -> GND flag!
    s.sheet["net_flags"] = []
    s.sheet["connections"].pop("GND_ISO", None)
    s.sheet["wires"] = [w for w in s.sheet["wires"] if w["net"] != "GND_ISO"]
    s.add_flag("F_GND_NC_B", "Ground", "GND_ISO", 460, 565, 0)
    s.wire("GND_ISO", ["K3501.7", [540, 585], [460, 585], "FLAG:F_GND_NC_B"])
    s.add_flag("F_GND_NC_A", "Ground", "GND_ISO", 540, 385, 0)
    s.wire("GND_ISO", ["K3501.2", "FLAG:F_GND_NC_A"])

    s.add_nc("K3501", "4", "Pole A NO contact open in 10R uA range (0nA isolation)")
    s.add_nc("K3501", "5", "Pole B NO contact open in 10R uA range (0nA isolation)")

    s.add_note(200, 310, "TIER S UPGRADE: Replaced AO3400A FETs with 2-pole parallel G6KU-2F-Y (4A, ~35mR, 0nA leakage on bipolar +-0.7V clamp, 0mW steady).", "#225533", 8, True)
    return s.save()


def build_s31():
    """#08 S31_ADC_CH1: U3101 MS9280 (C1509021) — Internal 2V Ref Mode (Fig 4: 0.00-2.00V)"""
    s = SheetBuilder(
        31, "S31", "S31_ADC_CH1",
        "S31: CH1 35MSPS 10-BIT ADC — U3101 MS9280 (3M PARENT)",
        "C1509021 | +3V3_ANA | Internal 2V Ref (PDF Fig 4: 0.00~2.00V, center 1.00V) | CLK 22R | STBY=ADC_PWDN",
        "U3101", "C1509021", "MS9280", rank_str="#08 Tier S"
    )
    # U3101 at (540, 480):
    # Left (x=470): 1(AVSS):545, 2(DRVDD):535, 3..12(D0..D9):525..435, 13(OTR):425, 14(DRVSS):415
    # Right (x=610): 28(AVDD):545, 27(AIN):535, 26(VREF):525, 25(REFBS):515, 24(REFBF):505, 23(MODE):495, 22(REFTF):485, 21(REFTS):475, 20(CLAMPIN):465, 19(CLAMP):455, 18(REFSENSE):445, 17(STBY):435, 16(THREE_STATE):425, 15(CLK):415
    s.add_comp("U3101", "C1509021", "MS9280", "[PARENT] 10-bit 35MSPS CMOS ADC CH1 (SSOP-28)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "14"}, {"type": "right_of", "a": "28", "b": "1"}])

    # ---- LEFT SIDE: Power, D0..D9, OTR(NC), DRVSS ----
    s.add_gnd("GND_ISO", "U3101.1", dy=0, dx=-35, tag="F_AVSS")
    s.add_gnd("GND_ISO", "U3101.14", dy=0, dx=-35, tag="F_DRVSS")
    s.add_pwr("3V3_ANA", "U3101.2", dy=45, dx=-45, tag="F_DRVDD")  # Wait: wire_orth(horiz_first=False) goes UP then LEFT, crosses AVSS? No, AVSS goes LEFT at 545!
    # Let's avoid crossing: put DRVDD decoupler & port cleanly at top!
    s.sheet["net_flags"] = [f for f in s.sheet["net_flags"] if f["id"] != "F_DRVDD"]
    s.sheet["wires"] = [w for w in s.sheet["wires"] if w["net"] != "3V3_ANA"]
    s.sheet["connections"].pop("3V3_ANA", None)
    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 340, 620, 180)
    s.add_comp("N_C3101", "C14663", "100nF 50V", "DRVDD HF bypass", 420, 580, 90)
    s.add_comp("N_C3102", "C14663", "100nF 50V", "AVDD HF bypass", 660, 580, 90)
    s.add_comp("C3103", "C15850", "10uF 25V", "ADC 3V3_ANA bulk decoupler", 720, 580, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [420, 620], [660, 620], [720, 620]])
    s.wire("3V3_ANA", [[420, 620], "N_C3101.1"])
    s.wire("3V3_ANA", [[420, 620], [450, 620], [450, 535], "U3101.2"])
    s.wire("3V3_ANA", [[660, 620], "N_C3102.1"])
    s.wire("3V3_ANA", [[660, 620], [630, 620], [630, 545], "U3101.28"])
    s.wire("3V3_ANA", [[720, 620], "C3103.1"])
    s.add_gnd("GND_ISO", "N_C3101.2", dy=-10, dx=-25, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C3102.2", dy=-10, dx=25, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "C3103.2", dy=-15, dx=0, tag="F_GND_C3")

    # D0..D9 (Pins 3..12 -> y=525..435) straight left to NetPorts at x=310
    for bit in range(10):
        pnum = str(3 + bit)
        _, py = s.pt(f"U3101.{pnum}")
        s.add_port(f"P_ADC1_D{bit}", "OUT", f"ADC1_D{bit}", 310, py, 180)
        s.wire(f"ADC1_D{bit}", [f"PORT:P_ADC1_D{bit}", f"U3101.{pnum}"])
    s.add_nc("U3101", "13", "OTR out-of-range flag unused (detected digitally in software)")

    # ---- RIGHT SIDE: AIN, Internal 2V Ref (PDF Fig 4 + Fig 3), Control, CLK ----
    # Pin 27 AIN (610, 535) -> CH1_ADC_IN port
    s.add_port("P_CH1_ADC_IN", "IN", "CH1_ADC_IN", 880, 535, 0)
    s.wire("CH1_ADC_IN", ["U3101.27", "PORT:P_CH1_ADC_IN"])

    # Internal 2V Ref (PDF Fig 4): VREF(26:525) tied to REFTS(21:475) + 1uF (N_C3104) + 100nF (N_C3105) to GND
    s.add_comp("N_C3104", "C28323", "1uF 25V", "VREF 1uF bypass per PDF Fig 4", 820, 495, 90)
    s.add_comp("N_C3105", "C14663", "100nF 50V", "VREF 100nF bypass per PDF Fig 4", 870, 495, 90)
    s.wire("ADC1_VREF", ["U3101.26", [770, 525], [820, 525], [870, 525]])
    s.wire("ADC1_VREF", [[820, 525], "N_C3104.1"])
    s.wire("ADC1_VREF", [[870, 525], "N_C3105.1"])
    s.wire("ADC1_VREF", ["U3101.21", [770, 475], [770, 525]])
    s.add_gnd("GND_ISO", "N_C3104.2", dy=-15, dx=0, tag="F_GND_VREF1")
    s.add_gnd("GND_ISO", "N_C3105.2", dy=-15, dx=0, tag="F_GND_VREF2")

    # REFBS(25:515), CLAMPIN(20:465), CLAMP(19:455), REFSENSE(18:445), THREE_STATE(16:425) -> GND_ISO
    for pnum, nm in [("25", "REFBS"), ("20", "CLAMPIN"), ("19", "CLAMP"), ("18", "REFSENSE"), ("16", "3ST")]:
        s.add_gnd("GND_ISO", f"U3101.{pnum}", dy=0, dx=25, tag=f"F_GND_{nm}")

    # MODE(23:495) -> +3V3_ANA (Top/Bottom mode per PDF Fig 4)
    s.add_pwr("3V3_ANA", "U3101.23", dy=0, dx=25, tag="F_MODE_AVDD")

    # REFTF(22:485) & REFBF(24:505) decoupling network per PDF Fig 3:
    #   10uF (N_C3106) + 100nF (N_C3107) between REFTF & REFBF; 100nF (N_C3108) REFTF->GND; 100nF (N_C3109) REFBF->GND
    s.add_comp("N_C3106", "C15850", "10uF 25V", "REFTF-REFBF 10uF decoupler per PDF Fig 3", 680, 350, 90)
    s.add_comp("N_C3107", "C14663", "100nF 50V", "REFTF-REFBF 100nF decoupler per PDF Fig 3", 730, 350, 90)
    s.add_comp("N_C3108", "C14663", "100nF 50V", "REFTF to GND 100nF per PDF Fig 3", 790, 350, 90)
    s.add_comp("N_C3109", "C14663", "100nF 50V", "REFBF to GND 100nF per PDF Fig 3", 850, 350, 90)
    # Route REFBF (24: 610,505) -> [655,505] -> [655,390] -> N_C3106.1(680,370), N_C3107.1(730,370), N_C3109.1(850,370)
    s.wire("ADC1_REFBF", ["U3101.24", [655, 505], [655, 390], [680, 390], [730, 390], [850, 390]])
    s.wire("ADC1_REFBF", [[680, 390], "N_C3106.1"])
    s.wire("ADC1_REFBF", [[730, 390], "N_C3107.1"])
    s.wire("ADC1_REFBF", [[850, 390], "N_C3109.1"])
    # Route REFTF (22: 610,485) -> [645,485] -> [645,315] -> N_C3106.2(680,330), N_C3107.2(730,330), N_C3108.1(790,370)
    s.wire("ADC1_REFTF", ["U3101.22", [645, 485], [645, 315], [680, 315], [730, 315], [760, 315], [760, 375], [790, 375], "N_C3108.1"])
    s.wire("ADC1_REFTF", [[680, 315], "N_C3106.2"])
    s.wire("ADC1_REFTF", [[730, 315], "N_C3107.2"])
    s.add_gnd("GND_ISO", "N_C3108.2", dy=-15, dx=0, tag="F_GND_REFTF")
    s.add_gnd("GND_ISO", "N_C3109.2", dy=-15, dx=0, tag="F_GND_REFBF")

    # STBY (17: 610,435) -> ADC_PWDN (shared standby control)
    s.add_port("P_ADC_PWDN", "IN", "ADC_PWDN", 880, 435, 0)
    s.wire("ADC_PWDN", ["U3101.17", "PORT:P_ADC_PWDN"])

    # CLK (15: 610,415) -> 22R damping R3101 -> ADC_CLK
    s.add_comp("R3101", "C23345", "22R 1%", "ADC_CLK series damping resistor", 760, 415, 0)
    s.add_port("P_ADC_CLK", "IN", "ADC_CLK", 880, 415, 0)
    s.wire("ADC1_CLK_DAMP", ["U3101.15", "R3101.1"])
    s.wire("ADC_CLK", ["R3101.2", "PORT:P_ADC_CLK"])

    s.add_note(150, 265, "MS9280 PDF Fig 4 (Internal 2V Ref): MODE=AVDD, REFSENSE=GND, REFTS=VREF(2.0V), REFBS=GND -> AIN = 0.00V..2.00V (center +1.000V).", "#225533", 8, True)
    return s.save()


def build_s29():
    """#09 S29_AFE_STG2_CH1: U2901 OPA365AIDBVR (C96626) — STRICT +3V3_ANA SINGLE SUPPLY"""
    s = SheetBuilder(
        29, "S29", "S29_AFE_STG2_CH1",
        "S29: CH1 STAGE 2 AFE — U2901 OPA365AIDBVR (3M PARENT)",
        "C96626 (50MHz, +3V3_ANA SINGLE SUPPLY ONLY! NEVER +-4V0_ANA) | Gain -1/3 (3k/1k 0.1%) + 1.000V center -> 0.00~2.00V to MS9280",
        "U2901", "C96626", "OPA365AIDBVR", rank_str="#09 Tier S"
    )
    # OPA365AIDBVR (C96626) at (540, 480):
    # 5(VS+):(540,520), 2(VS-):(540,440), 4(IN-):(500,490), 3(IN+):(500,470), 1(OUT):(580,480)
    s.add_comp("U2901", "C96626", "OPA365AIDBVR", "[PARENT] 50MHz R-R Op-Amp CH1 Stage 2 (+3V3_ANA SINGLE SUPPLY ONLY!)", 540, 480, 0,
               assertions=[{"type": "above", "a": "5", "b": "2"}, {"type": "right_of", "a": "1", "b": "4"}])

    # STRICT +3V3_ANA single supply + 100nF & 1uF bypass
    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 340, 610, 180)
    s.add_comp("N_C2901", "C14663", "100nF 50V", "OPA365 +3V3_ANA HF bypass", 460, 570, 90)
    s.add_comp("C2902", "C28323", "1uF 25V", "OPA365 +3V3_ANA bulk bypass", 410, 570, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [410, 610], [460, 610], [540, 610], "U2901.5"])
    s.wire("3V3_ANA", [[410, 610], "C2902.1"])
    s.wire("3V3_ANA", [[460, 610], "N_C2901.1"])
    s.add_gnd("GND_ISO", "C2902.2", dy=-15, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "N_C2901.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "U2901.2", dy=-35, dx=0, tag="F_GND_VS")

    # Inverting -1/3 gain stage: CH1_BUF_OUT (+-3.0V) -> R2901 (3.0k 0.1%) -> IN-(4) -> R2902 (1.0k 0.1%) -> OUT(1)
    s.add_port("P_CH1_BUF_OUT", "IN", "CH1_BUF_OUT", 200, 490, 180)
    s.add_comp("R2901", "C136963", "3.0k 0.1%", "Stage 2 input resistor (Gain = -1k/3k = -1/3, >25MHz BW)", 340, 490, 0)
    s.add_comp("R2902", "C110776", "1.0k 0.1%", "Stage 2 feedback resistor (exact -1/3 gain)", 540, 560, 0)
    s.wire("CH1_BUF_OUT", ["PORT:P_CH1_BUF_OUT", "R2901.1"])
    s.wire("CH1_STG2_SUM", ["R2901.2", [480, 490], "U2901.4"])
    s.wire("CH1_STG2_SUM", [[480, 490], [480, 560], "R2902.1"])
    s.wire("CH1_STG2_OUT", ["U2901.1", [620, 480], [620, 560], "R2902.2"])

    # Non-inverting bias V+ = +0.750V from 1V0_MID (1.000V) via R2903 (1.0k 0.1%) / R2904 (3.0k 0.1%)
    # Vout = (1 + 1/3)*0.750 - (1/3)*Vin = 1.000 - (1/3)*Vin => +-3.0V maps to 0.00V..2.00V!
    s.add_port("P_1V0_MID", "IN", "1V0_MID", 200, 420, 180)
    s.add_comp("R2903", "C110776", "1.0k 0.1%", "1V0_MID -> +0.750V bias upper resistor", 340, 420, 0)
    s.add_comp("R2904", "C136963", "3.0k 0.1%", "1V0_MID -> +0.750V bias lower resistor", 420, 380, 90)
    s.add_comp("C2903", "C14663", "100nF 50V", "+0.750V bias noise filter cap", 470, 380, 90)
    s.wire("1V0_MID", ["PORT:P_1V0_MID", "R2903.1"])
    s.wire("CH1_STG2_VBIAS", ["R2903.2", [420, 420], [470, 420], [470, 470], "U2901.3"])
    s.wire("CH1_STG2_VBIAS", [[420, 420], "R2904.1"])
    s.wire("CH1_STG2_VBIAS", [[470, 420], "C2903.1"])
    s.add_gnd("GND_ISO", "R2904.2", dy=-15, dx=0, tag="F_GND_R4")
    s.add_gnd("GND_ISO", "C2903.2", dy=-15, dx=0, tag="F_GND_C3")

    # Output series damping 22R -> CH1_ADC_IN (protects OPA365 against ADC SHA kickback)
    s.add_comp("R2905", "C23345", "22R 1%", "ADC SHA kickback isolation resistor", 700, 480, 0)
    s.add_port("P_CH1_ADC_IN", "OUT", "CH1_ADC_IN", 840, 480, 0)
    s.wire("CH1_STG2_OUT", [[620, 480], "R2905.1"])
    s.wire("CH1_ADC_IN", ["R2905.2", "PORT:P_CH1_ADC_IN"])

    s.add_note(150, 280, "ABSOLUTE INVARIANT: U2901 (OPA365, max 5.5V) MUST run ONLY on +3V3_ANA single supply. NEVER connect +-4V0_ANA!", "#AA1111", 9, True)
    s.add_note(150, 262, "Transfer function: Vout = 1.000V - (1/3)*CH1_BUF_OUT (+-3.0V -> 0.00V..2.00V for MS9280 Fig 4; auto-clamps <3.3V on overload).", "#225533", 8)
    return s.save()


def build_s36():
    """#10 S36_DAC_MS9708: U3601 MS9708 (C1509022) + R_SET=3.9k + 100R x2 + LC filter"""
    s = SheetBuilder(
        36, "S36", "S36_DAC_MS9708",
        "S36: 125MSPS 8-BIT AWG DAC — U3601 MS9708 (3M PARENT)",
        "C1509022 (AD9708 compat, MSB Pin1=DB7..Pin8=DB0, NC->GND per PDF p6) | Rset=3.9k (9.85mA) | 100R term (0~0.985V) + LC LPF",
        "U3601", "C1509022", "MS9708", rank_str="#10 Tier S"
    )
    # U3601 at (500, 480):
    # Left (x=455): 1(DB7):545 .. 8(DB0):475, 9..14(NC):465..415
    # Right (x=545): 28(CLOCK):545, 27(DVDD):535, 26(DCOM):525, 25(NC):515, 24(AVDD):505, 23(COMP2):495, 22(IOUTA):485, 21(IOUTB):475, 20(ACOM):465, 19(COMP1):455, 18(FSADJ):445, 17(REFIO):435, 16(REFLO):425, 15(SLEEP):415
    s.add_comp("U3601", "C1509022", "MS9708", "[PARENT] 8-bit 125MSPS Current-Steering AWG DAC (TSSOP-28)", 500, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "14"}, {"type": "right_of", "a": "28", "b": "1"}])

    # ---- LEFT SIDE: MSB-justified DB7(Pin1)..DB0(Pin8) -> DAC_D7..DAC_D0 ----
    for idx in range(8):
        pnum = str(1 + idx)
        bit = 7 - idx  # Pin 1 = DB7, Pin 8 = DB0!
        _, py = s.pt(f"U3601.{pnum}")
        s.add_port(f"P_DAC_D{bit}", "IN", f"DAC_D{bit}", 310, py, 180)
        s.wire(f"DAC_D{bit}", [f"PORT:P_DAC_D{bit}", f"U3601.{pnum}"])

    # Pins 9..14 (NC): MUST be tied to GND_ISO per MS9708 PDF p6 ("NC 管脚需接地")!
    for pnum in ["9", "10", "11", "12", "13", "14"]:
        _, py = s.pt(f"U3601.{pnum}")
        s.wire("GND_ISO", [f"U3601.{pnum}", [410, py]])
    s.add_flag("F_GND_NC", "Ground", "GND_ISO", 410, 385, 0)
    s.wire("GND_ISO", [[410, 465], [410, 415], "FLAG:F_GND_NC"])

    # ---- RIGHT SIDE: CLOCK, DVDD/AVDD, DCOM/ACOM/NC25/REFLO, COMP1/2, REFIO, FSADJ, SLEEP, IOUTA/B ----
    # Pin 28 CLOCK (545, 545) -> 22R R3601 -> DAC_CLK (routed up to y=660 so clear of mid-right passives)
    s.add_comp("R3601", "C23345", "22R 1%", "DAC_CLK series damping resistor", 700, 660, 0)
    s.add_port("P_DAC_CLK", "IN", "DAC_CLK", 820, 660, 0)
    s.wire("DAC_CLK_DAMP", ["U3601.28", [630, 545], [630, 660], "R3601.1"])
    s.wire("DAC_CLK", ["R3601.2", "PORT:P_DAC_CLK"])

    # Power +3V3_ANA -> DVDD(27), AVDD(24) + bypass caps (placed cleanly top-left x=360..480)
    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 240, 660, 180)
    s.add_comp("N_C3601", "C14663", "100nF 50V", "DVDD HF bypass", 340, 620, 90)
    s.add_comp("N_C3602", "C14663", "100nF 50V", "AVDD HF bypass", 410, 620, 90)
    s.add_comp("C3603", "C15850", "10uF 25V", "DAC 3V3_ANA bulk cap", 480, 620, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [340, 660], [410, 660], [480, 660]])
    s.wire("3V3_ANA", [[340, 660], "N_C3601.1"])
    s.wire("3V3_ANA", [[410, 660], "N_C3602.1"])
    s.wire("3V3_ANA", [[480, 660], "C3603.1"])
    s.add_gnd("GND_ISO", "N_C3601.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C3602.2", dy=-15, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "C3603.2", dy=-15, dx=0, tag="F_GND_C3")
    s.add_pwr("3V3_ANA", "U3601.27", dy=0, dx=25, tag="F_DVDD")
    s.add_pwr("3V3_ANA", "U3601.24", dy=0, dx=25, tag="F_AVDD")

    # DCOM(26), NC(25 per PDF p6 -> GND!), ACOM(20), REFLO(16 -> internal 1.2V ref enabled)
    for pnum, nm in [("26", "DCOM"), ("25", "NC25"), ("20", "ACOM"), ("16", "REFLO")]:
        s.add_gnd("GND_ISO", f"U3601.{pnum}", dy=0, dx=25, tag=f"F_GND_{nm}")

    # Spread COMP2 / COMP1 / FSADJ / REFIO horizontally along bottom (y=340) so ZERO text collisions!
    s.add_comp("N_C3604", "C14663", "100nF 50V", "COMP2 internal bias decoupler to ACOM (PDF p7)", 670, 560, 90)
    s.wire("DAC_COMP2", ["U3601.23", [645, 495], [645, 595], [670, 595], "N_C3604.1"])
    s.add_gnd("GND_ISO", "N_C3604.2", dy=-15, dx=0, tag="F_GND_COMP2")

    s.add_comp("N_C3605", "C14663", "100nF 50V", "COMP1 bandwidth/noise bypass to AVDD (PDF p7)", 710, 345, 90)
    s.wire("DAC_COMP1", ["U3601.19", [710, 455], "N_C3605.1"])
    s.add_pwr("3V3_ANA", "N_C3605.2", dy=-15, dx=0, tag="F_3V3_COMP1")

    s.add_comp("R3602", "C728592", "3.9k 0.1%", "FSADJ full-scale current set (Ioutfs = 9.85mA)", 640, 345, 90)
    s.wire("DAC_FSADJ", ["U3601.18", [640, 445], "R3602.1"])
    s.add_gnd("GND_ISO", "R3602.2", dy=-15, dx=0, tag="F_GND_FSADJ")

    s.add_comp("N_C3606", "C21120", "220nF 25V", "REFIO internal 1.2V ref bypass (0.2uF per PDF p7)", 580, 345, 90)
    s.wire("DAC_REFIO", ["U3601.17", [580, 435], "N_C3606.1"])
    s.add_gnd("GND_ISO", "N_C3606.2", dy=-15, dx=0, tag="F_GND_REFIO")

    # SLEEP(15: 545,415) -> DAC_SLEEP port (below bottom caps)
    s.add_port("P_DAC_SLEEP", "IN", "DAC_SLEEP", 820, 290, 0)
    s.wire("DAC_SLEEP", ["U3601.15", [555, 415], [555, 290], "PORT:P_DAC_SLEEP"])

    # ---- DIFFERENTIAL CURRENT OUTPUTS IOUTA(22: 485) & IOUTB(21: 475) -> 100R 0.1% + LC LPF ----
    s.add_comp("R3603", "C122970", "100R 0.1%", "IOUTA 100R load (0~0.985V < 1.25V compliance)", 790, 540, 90)
    s.add_comp("L3601", "C1042", "1uH 0805", "AWG_DIFF_P LC reconstruction LPF (~17MHz fc)", 855, 580, 0)
    s.add_comp("C3607", "C107056", "82pF C0G", "AWG_DIFF_P LC filter cap", 920, 540, 90)
    s.add_port("P_AWG_DIFF_P", "OUT", "AWG_DIFF_P", 990, 580, 0)
    s.wire("DAC_IOUTA", ["U3601.22", [760, 485], [760, 580], [790, 580], "L3601.1"])
    s.wire("DAC_IOUTA", [[790, 580], "R3603.1"])
    s.wire("AWG_DIFF_P", ["L3601.2", [920, 580], "PORT:P_AWG_DIFF_P"])
    s.wire("AWG_DIFF_P", [[920, 580], "C3607.1"])
    s.add_gnd("GND_ISO", "R3603.2", dy=-15, dx=0, tag="F_GND_R3")
    s.add_gnd("GND_ISO", "C3607.2", dy=-15, dx=0, tag="F_GND_C7")

    s.add_comp("R3604", "C122970", "100R 0.1%", "IOUTB 100R load (0~0.985V < 1.25V compliance)", 790, 420, 90)
    s.add_comp("L3602", "C1042", "1uH 0805", "AWG_DIFF_N LC reconstruction LPF (~17MHz fc)", 855, 460, 0)
    s.add_comp("C3608", "C107056", "82pF C0G", "AWG_DIFF_N LC filter cap", 920, 420, 90)
    s.add_port("P_AWG_DIFF_N", "OUT", "AWG_DIFF_N", 990, 460, 0)
    s.wire("DAC_IOUTB", ["U3601.21", [770, 475], [770, 460], [790, 460], "L3602.1"])
    s.wire("DAC_IOUTB", [[790, 460], "R3604.1"])
    s.wire("AWG_DIFF_N", ["L3602.2", [920, 460], "PORT:P_AWG_DIFF_N"])
    s.wire("AWG_DIFF_N", [[920, 460], "C3608.1"])
    s.add_gnd("GND_ISO", "R3604.2", dy=-15, dx=0, tag="F_GND_R4")
    s.add_gnd("GND_ISO", "C3608.2", dy=-15, dx=0, tag="F_GND_C8")

    s.add_note(150, 265, "MS9708 PDF CHECK: Pin1=DB7..Pin8=DB0 (MSB-first!), NC pins 9..14 & 25 tied to GND_ISO, COMP1->AVDD, COMP2->ACOM, REFIO=220nF.", "#225533", 8, True)
    return s.save()


TIER_S_BUILDERS = [
    ("#01", build_s05),
    ("#02", build_s04),
    ("#03", build_s06),
    ("#04", build_s11),
    ("#05", build_s33),
    ("#06", build_s34),
    ("#07", build_s35),
    ("#08", build_s31),
    ("#09", build_s29),
    ("#10", build_s36),
]


from g2_tiers_abc import TIER_A_BUILDERS, TIER_B_BUILDERS, TIER_C_BUILDERS


def main():
    only = sys.argv[1:]
    built = []
    named = (
        [(r, fn.__name__, lambda f=fn: f()) for r, fn in TIER_S_BUILDERS]
        + [(r, fn.__name__, lambda f=fn: f(SheetBuilder)) for r, fn in TIER_A_BUILDERS]
        + [(r, fn.__name__, lambda f=fn: f(SheetBuilder)) for r, fn in TIER_B_BUILDERS]
        + [(r, fn.__name__, lambda f=fn: f(SheetBuilder)) for r, fn in TIER_C_BUILDERS]
    )
    for rank, fname, runner in named:
        if only and not any(o.lower() in fname.lower() or o == rank for o in only):
            continue
        p = runner()
        print(f"[GEN {rank}] {p.relative_to(ROOT)}")
        built.append(p)
    print(f"Generated {len(built)} sheet.json files.")


if __name__ == "__main__":
    main()
