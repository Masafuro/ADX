#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Deterministic G2 sheet.json generator for VERSO-2 (ANDON v0.5 — Ranked PBP Schematic).
Generates all 18 3M-Parent pages (S01..S18) strictly aligned with:
  - 1_architecture/architecture_contract.md (v1.0)
  - 1_architecture/parent_pages_manifest.json (v1.0)
  - 2_pages/schematic_ranking.md (#01..#18, Tier S/A/B/C)
  - parts_db/parts.sqlite (41/41 verified EasyEDA 4.1.105 SCH pin offsets)
"""

import json
import pathlib
import sqlite3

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
            "project": "VERSO-2 (ANDON v0.5 / Ranked PBP Schematic)",
            "pbp_meta": {
                "page_id": page_id,
                "parent_ref": parent_ref,
                "parent_lcsc_id": parent_lcsc,
                "parent_mpn": parent_mpn,
                "rank": rank_str,
                "status": "Draft",
                "ref_convention": "pbp_naming_convention_v1.3",
                "revision": "v1.0",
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
                {"x": 110, "y": 768, "text": f"{name} [{rank_str}] — VERSO-2 (ANDON G2 / 3M Parent)", "size": 14, "color": "#113388", "bold": True},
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
# TIER S (#01..#05)
# ==============================================================================

def build_s05():
    """#01 (Tier S): S05_ISO_DCDC_1W — B0505S-1WR3 (C512048, 1kV 1W SIP-4)"""
    s = SheetBuilder(
        5, "S05", "S05_ISO_DCDC_1W",
        "1kV 1W Isolated DC-DC Converter",
        "B0505S-1WR3 (C512048) 5V_OTG_LIM -> 5V_ISO (4.7uF Cout, total 6.8uF<=10uF) + 5.6V 1W Zener (C110526) + FB -> 5V_ISO_FILT",
        "PS0501", "C512048", "B0505S-1WR3", "#01 / Tier S"
    )
    # C512048 pins at rot=0: Pin1(-Vin)=(-20,+10), Pin2(+Vin)=(-20,0), Pin3(0V)=(-20,-10), Pin4(+Vo)=(-20,-20)
    # Place PS0501 at (500, 500)
    s.add_comp("PS0501", "C512048", "B0505S-1WR3", "[PARENT] 1kV 1W 5V->5V Isolated DC-DC (SIP-4, rlt)", 500, 500, 0)
    # Host side input decoupling (5V_OTG_LIM -> GND_OTG)
    s.add_comp("N_C0501", "C15850", "10uF 25V", "Input ceramic bulk cap (near Pin 1/2)", 340, 420, 90)
    s.add_comp("N_C0502", "C14663", "100nF 50V", "Input HF bypass cap", 250, 420, 90)
    # Isolated side output cap (4.7uF Basic C1779 -> total 6.8uF <= 10uF per rlt PDF p.3!), 5.6V 1W SMA Zener, FB -> 5V_ISO_FILT
    # C110526 SMAZ5V6-13-F probed pins: Pin1(C)=(-20,0), Pin2(A)=(+20,0) -> rot=90 puts Pin1(C) at (0,+20) TOP, Pin2(A) at (0,-20) BOT
    s.add_comp("N_C0503", "C1779", "4.7uF 25V", "Output ceramic cap (4.7uF -> total 6.8uF <= 10uF rlt max)", 620, 420, 90)
    s.add_comp("D0501", "C110526", "SMAZ5V6-13-F 5.6V 1W", "5.6V 1W SMA clamp Zener (Pin1=C->5V_ISO, Pin2=A->GND_ISO; off @5.25V nom)", 720, 420, 90)
    s.add_comp("FB0501", "C74333", "220R@100MHz FB", "5V_ISO -> 5V_ISO_FILT EMI/ripple ferrite bead", 830, 500, 0)
    s.add_comp("C0504", "C14663", "100nF 50V", "Post-FB HF bypass on 5V_ISO_FILT", 920, 420, 90)
    s.add_comp("TP0501", "C5199798", "TP_5V_ISO", "5V_ISO debug test pad", 720, 620, 0)

    # Ports
    p_in = s.add_port("P_5V_IN", "IN", "5V_OTG_LIM", 150, 500, 180)
    p_out_raw = s.add_port("P_5V_ISO", "OUT", "5V_ISO", 800, 570, 0)
    p_out_filt = s.add_port("P_5V_FILT", "OUT", "5V_ISO_FILT", 1010, 500, 0)

    # Host side wiring
    # PS0501.2 (+Vin) at (480, 500); PS0501.1 (-Vin) at (480, 510)
    s.wire("5V_OTG_LIM", [p_in, [250, 500], [340, 500], "PS0501.2"])
    s.wire_orth("5V_OTG_LIM", "N_C0501.1", [340, 500], horiz_first=False)
    s.wire_orth("5V_OTG_LIM", "N_C0502.1", [250, 500], horiz_first=False)

    s.wire("GND_OTG", ["PS0501.1", [420, 510], [420, 350], [340, 350], [250, 350]])
    s.wire_orth("GND_OTG", "N_C0501.2", [340, 350], horiz_first=False)
    s.wire_orth("GND_OTG", "N_C0502.2", [250, 350], horiz_first=False)
    s.add_gnd("GND_OTG", "N_C0501.2", dy=-90)

    # Isolated side wiring
    # PS0501.4 (+Vo) at (480, 480); PS0501.3 (0V) at (480, 490)
    s.wire("5V_ISO", ["PS0501.4", [460, 480], [460, 465], [620, 465], [720, 465], [720, 500], "FB0501.1"])
    s.wire_orth("5V_ISO", "N_C0503.1", [620, 465], horiz_first=False)
    s.wire_orth("5V_ISO", "D0501.1", [720, 465], horiz_first=False)
    s.wire("5V_ISO", [[720, 500], [720, 570], p_out_raw])
    s.wire("5V_ISO", [[720, 570], [720, 620], "TP0501.1"])

    s.wire("5V_ISO_FILT", ["FB0501.2", [920, 500], p_out_filt])
    s.wire_orth("5V_ISO_FILT", "C0504.1", [920, 500], horiz_first=False)

    # PS0501.3 (0V) at (480, 490) -> left to x=440 -> down to y=330 -> right to 620, 720, 920
    s.wire("GND_ISO", ["PS0501.3", [440, 490], [440, 330], [620, 330], [720, 330], [920, 330]])
    s.wire_orth("GND_ISO", "N_C0503.2", [620, 330], horiz_first=False)
    s.wire_orth("GND_ISO", "D0501.2", [720, 330], horiz_first=False)
    s.wire_orth("GND_ISO", "C0504.2", [920, 330], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C0503.2", dy=-110)

    s.add_note(110, 230, "ISOLATION BARRIER: GND_OTG (Pins 1-2) and GND_ISO (Pins 3-4) MUST NOT CONNECT. Total 5V_ISO Cout=6.8uF<=10uF; D0501=5.6V 1W.", "#AA2222", 8, True)
    return s.save()


def build_s04():
    """#02 (Tier S): S04_USB_ISOLATOR — ADUM3160BRWZ-RL (C284149, 2.5kVrms USB FS)"""
    s = SheetBuilder(
        4, "S04", "S04_USB_ISOLATOR",
        "2.5kVrms USB Full-Speed Isolator",
        "ADUM3160BRWZ-RL (C284149): Side1=5V_OTG_LIM (int 3.3V VDD1), Side2=3V3_DIG (3.3V mode), FS strapping, 24R+-1% single-stage",
        "U0401", "C284149", "ADUM3160BRWZ-RL", "#02 / Tier S"
    )
    # U0401 at (540, 500)
    # Left pins x=480: 1(VBUS1)=530, 2(GND1)=520, 3(VDD1)=510, 4(PDEN)=500, 5(SPU)=490, 6(UD-)=480, 7(UD+)=470, 8(GND1)=460
    # Right pins x=600: 16(VBUS2)=530, 15(GND2)=520, 14(VDD2)=510, 13(SPD)=500, 12(PIN)=490, 11(DD-)=480, 10(DD+)=470, 9(GND2)=460
    s.add_comp("U0401", "C284149", "ADUM3160BRWZ-RL", "[PARENT] 2.5kVrms Full-Speed USB Isolator (SOIC-16W)", 540, 500, 0)

    # Side 1 bypass & ADI-spec 24R +-1% series resistors (wide 70-unit vertical pitch for clean text)
    s.add_comp("N_C0401", "C14663", "100nF 50V", "VBUS1 HF bypass to GND_OTG", 380, 610, 90)
    s.add_comp("N_C0402", "C15850", "10uF 25V", "VBUS1 bulk cap to GND_OTG", 300, 610, 90)
    s.add_comp("N_C0403", "C14663", "100nF 50V", "VDD1 int 3.3V reg HF bypass to GND_OTG", 380, 320, 90)
    s.add_comp("N_C0404", "C28323", "1uF 50V", "VDD1 int 3.3V reg cap to GND_OTG (ADI Fig.5)", 300, 320, 90)
    s.add_comp("R0401", "C4198", "24R 1%", "Upstream UD- 24R+-1% series termination (ADI PDF p.10)", 300, 495, 0)
    s.add_comp("R0402", "C4198", "24R 1%", "Upstream UD+ 24R+-1% series termination (ADI PDF p.10)", 300, 425, 0)

    # Side 2 bypass & ADI-spec 24R +-1% single-stage series resistors (RP2354A connects directly)
    s.add_comp("N_C0405", "C14663", "100nF 50V", "Side2 3V3_DIG HF bypass to GND_ISO", 700, 610, 90)
    s.add_comp("N_C0406", "C15850", "10uF 25V", "Side2 3V3_DIG bulk cap to GND_ISO", 780, 610, 90)
    s.add_comp("R0403", "C4198", "24R 1%", "Downstream DD- 24R+-1% single-stage termination", 780, 495, 0)
    s.add_comp("R0404", "C4198", "24R 1%", "Downstream DD+ 24R+-1% single-stage termination", 780, 425, 0)

    # Ports
    p_vbus = s.add_port("P_5V_LIM", "IN", "5V_OTG_LIM", 170, 650, 180)
    p_udm = s.add_port("P_OTG_DM", "BI", "USB_OTG_DM", 170, 495, 180)
    p_udp = s.add_port("P_OTG_DP", "BI", "USB_OTG_DP", 170, 425, 180)

    p_3v3 = s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 920, 650, 0)
    p_ddm = s.add_port("P_ISO_DM", "BI", "USB_ISO_DM", 920, 495, 0)
    p_ddp = s.add_port("P_ISO_DP", "BI", "USB_ISO_DP", 920, 425, 0)

    # Side 1 power & strapping (VBUS1=5V_OTG_LIM; VDD1=PDEN=SPU=USB_ISO_VDD1)
    s.wire("5V_OTG_LIM", [p_vbus, [300, 650], [380, 650], [440, 650], [440, 530], "U0401.1"])
    s.wire_orth("5V_OTG_LIM", "N_C0401.1", [380, 650], horiz_first=False)
    s.wire_orth("5V_OTG_LIM", "N_C0402.1", [300, 650], horiz_first=False)

    s.wire("USB_ISO_VDD1", ["U0401.3", [420, 510], [420, 500], "U0401.4"])
    s.wire("USB_ISO_VDD1", [[420, 500], [420, 490], "U0401.5"])
    s.wire("USB_ISO_VDD1", [[420, 490], [420, 360], [380, 360], [300, 360]])
    s.wire_orth("USB_ISO_VDD1", "N_C0403.1", [380, 360], horiz_first=False)
    s.wire_orth("USB_ISO_VDD1", "N_C0404.1", [300, 360], horiz_first=False)

    # Side 1 USB data
    s.wire("USB_OTG_DM", [p_udm, "R0401.1"])
    s.wire("USB_UDM_ISO", ["R0401.2", [400, 495], [400, 480], "U0401.6"])
    s.wire("USB_OTG_DP", [p_udp, "R0402.1"])
    s.wire("USB_UDP_ISO", ["R0402.2", [400, 425], [400, 470], "U0401.7"])

    # Side 1 GND_OTG
    s.wire("GND_OTG", ["U0401.2", [460, 520], [460, 570], [380, 570], [300, 570]])
    s.wire_orth("GND_OTG", "N_C0401.2", [380, 570], horiz_first=False)
    s.wire_orth("GND_OTG", "N_C0402.2", [300, 570], horiz_first=False)
    s.add_gnd("GND_OTG", "N_C0402.2", dx=-50, dy=-10, tag="F_GND_OTG_TOP")

    s.wire("GND_OTG", ["U0401.8", [460, 460], [460, 280], [380, 280], [300, 280]])
    s.wire_orth("GND_OTG", "N_C0403.2", [380, 280], horiz_first=False)
    s.wire_orth("GND_OTG", "N_C0404.2", [300, 280], horiz_first=False)
    s.add_gnd("GND_OTG", "N_C0403.2", dy=-40, tag="F_GND_OTG_BOT")

    # Side 2 power & strapping (3.3V mode: VBUS2=VDD2=SPD=PIN=3V3_DIG)
    s.wire("3V3_DIG", [p_3v3, [780, 650], [700, 650], [640, 650], [640, 530], "U0401.16"])
    s.wire("3V3_DIG", [[640, 530], [640, 510], "U0401.14"])
    s.wire("3V3_DIG", [[640, 510], [640, 500], "U0401.13"])
    s.wire("3V3_DIG", [[640, 500], [640, 490], "U0401.12"])
    s.wire_orth("3V3_DIG", "N_C0405.1", [700, 650], horiz_first=False)
    s.wire_orth("3V3_DIG", "N_C0406.1", [780, 650], horiz_first=False)

    # Side 2 USB data
    s.wire("USB_DDM_ISO", ["U0401.11", [680, 480], [680, 495], "R0403.1"])
    s.wire("USB_ISO_DM", ["R0403.2", p_ddm])
    s.wire("USB_DDP_ISO", ["U0401.10", [680, 470], [680, 425], "R0404.1"])
    s.wire("USB_ISO_DP", ["R0404.2", p_ddp])

    # Side 2 GND_ISO
    s.wire("GND_ISO", ["U0401.15", [620, 520], [620, 570], [700, 570], [780, 570]])
    s.wire_orth("GND_ISO", "N_C0405.2", [700, 570], horiz_first=False)
    s.wire_orth("GND_ISO", "N_C0406.2", [780, 570], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C0406.2", dx=55, dy=-10, tag="F_GND_ISO_TOP")

    s.add_gnd("GND_ISO", "U0401.9", dx=35, dy=-60, tag="F_GND_ISO_BOT")

    s.add_note(110, 210, "2.5kVrms GALVANIC ISOLATION: Side 1 (GND_OTG) and Side 2 (GND_ISO) strictly separated (>= 6.0mm PCB slot). 24R single-stage termination.", "#AA2222", 8, True)
    return s.save()


def build_s08():
    """#03 (Tier S): S08_MCU_RP2354A — RP2354A (C41378174, QFN-60 2MB Flash) + SMPS + Buzzer + LED + SWD"""
    s = SheetBuilder(
        8, "S08", "S08_MCU_RP2354A",
        "Main MCU RP2354A (QFN-60) + SMPS + Local UX",
        "RP2354A (2MB Flash) + N_NT0801/02 + 3.3uH SMPS (COUT=4.7uFx2, VREG_AVDD 33R+4.7uF) + Buzzer + 470R LEDs + SWD/UART",
        "U0801", "C41378174", "RP2354A", "#03 / Tier S"
    )
    # Place U0801 centered at (500, 470) — leaves generous room above A4 title block (x>=435, y<=215)!
    # Left pins x=400: y=545 (Pin1 IOVDD) .. 395 (Pin16 GPIO12)
    # Bot pins y=320: x=425 (Pin17 GPIO13) .. 575 (Pin32 GPIO20)
    # Right pins x=600: y=395 (Pin33 GPIO21) .. 545 (Pin48 VREG_LX)
    # Top pins y=620: x=560 (Pin49 VREG_VIN) .. 440 (Pin61 EP)
    s.add_comp("U0801", "C41378174", "RP2354A", "[PARENT] Dual-Core Cortex-M33 MCU 2MB Flash 30 GPIO (QFN-60)", 500, 470, 0)

    # Reducer Pads for 3V3_DIG (0.40mm) -> MCU_IOVDD / MCU_VREG_VIN (0.20mm)
    s.add_comp("N_NT0801", None, "ADX_RED_040_020", "3V3_DIG (0.40mm) -> MCU_IOVDD (0.20mm) Reducer Pad", 150, 710, 0, reducer_device="ADX_RED_040_020", add_into_bom=False)
    s.add_comp("N_NT0802", None, "ADX_RED_040_020", "3V3_DIG (0.40mm) -> MCU_VREG_VIN (0.20mm) Reducer Pad", 150, 625, 0, reducer_device="ADX_RED_040_020", add_into_bom=False)
    p_3v3 = s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 85, 670, 180)
    s.wire("3V3_DIG", [p_3v3, [115, 670], [115, 710], "N_NT0801.1"])
    s.wire("3V3_DIG", [[115, 670], [115, 625], "N_NT0802.1"])

    # MCU_IOVDD decoupling bank (6x 100nF + 1x 4.7uF bulk covering all 9 supply pins incl. QSPI_IOVDD & USB_OTP_VDD)
    # Row 1 at y=695 (GND text clears y>=645); Row 2 at y=600 (100-unit vertical gap, shifted right of TP0801/TP0802!)
    s.add_comp("N_C0813", "C1779", "4.7uF 25V", "MCU_IOVDD local bulk decoupling cap", 225, 695, 90)
    s.add_comp("N_C0801", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #1", 280, 695, 90)
    s.add_comp("N_C0802", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #2", 335, 695, 90)
    s.add_comp("N_C0803", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #3", 390, 695, 90)

    s.add_comp("N_C0804", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #4", 265, 600, 90)
    s.add_comp("N_C0809", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #5 (QSPI_IOVDD Pin 54)", 320, 600, 90)
    s.add_comp("N_C0810", "C14663", "100nF 50V", "MCU_IOVDD HF bypass #6 (USB_OTP_VDD Pin 53)", 375, 600, 90)

    s.wire("MCU_IOVDD", ["N_NT0801.2", [225, 710], [280, 710], [335, 710], [390, 710]])
    for cref, cx in [("N_C0813", 225), ("N_C0801", 280), ("N_C0802", 335), ("N_C0803", 390)]:
        s.wire_orth("MCU_IOVDD", f"{cref}.1", [cx, 710], horiz_first=False)
        s.add_gnd("GND_ISO", f"{cref}.2", dy=-15)
    s.add_flag("F_IOVDD_SRC", "Power", "MCU_IOVDD", 390, 725, 0)
    s.wire("MCU_IOVDD", [[390, 710], "FLAG:F_IOVDD_SRC"])

    s.wire("MCU_IOVDD", [[265, 620], [320, 620], [375, 620]])
    s.add_flag("F_IOVDD_ROW2", "Power", "MCU_IOVDD", 375, 630, 0)
    s.wire("MCU_IOVDD", [[375, 620], "FLAG:F_IOVDD_ROW2"])
    for cref, cx in [("N_C0804", 265), ("N_C0809", 320), ("N_C0810", 375)]:
        s.wire_orth("MCU_IOVDD", f"{cref}.1", [cx, 620], horiz_first=False)
        s.add_gnd("GND_ISO", f"{cref}.2", dy=-15)

    # Connect MCU_IOVDD pins with staggered, collision-free flags
    s.add_flag("F_IOVDD_P1", "Power", "MCU_IOVDD", 355, 555, 0)
    s.wire("MCU_IOVDD", ["U0801.1", [355, 545], "FLAG:F_IOVDD_P1"])
    s.add_flag("F_IOVDD_P11", "Power", "MCU_IOVDD", 340, 445, 0)
    s.wire("MCU_IOVDD", ["U0801.11", "FLAG:F_IOVDD_P11"])
    s.add_flag("F_IOVDD_P20", "Power", "MCU_IOVDD", 455, 290, 0)
    s.wire("MCU_IOVDD", ["U0801.20", "FLAG:F_IOVDD_P20"])
    s.add_flag("F_IOVDD_P30", "Power", "MCU_IOVDD", 580, 310, 0)
    s.wire("MCU_IOVDD", ["U0801.30", [555, 310], "FLAG:F_IOVDD_P30"])
    s.add_flag("F_IOVDD_P38", "Power", "MCU_IOVDD", 630, 415, 0)
    s.wire("MCU_IOVDD", ["U0801.38", [630, 445], "FLAG:F_IOVDD_P38"])
    s.add_flag("F_IOVDD_R1", "Power", "MCU_IOVDD", 640, 485, 0)
    s.wire("MCU_IOVDD", ["U0801.45", [625, 515], [625, 505], "U0801.44"])
    s.wire("MCU_IOVDD", [[625, 505], [640, 505], "FLAG:F_IOVDD_R1"])
    # Pin 53 (520, 620) & Pin 54 (510, 620) tied cleanly to one flag at (515, 650)
    s.add_flag("F_IOVDD_TOP", "Power", "MCU_IOVDD", 515, 650, 0)
    s.wire("MCU_IOVDD", ["U0801.54", [510, 635], [520, 635], "U0801.53"])
    s.wire("MCU_IOVDD", [[515, 635], "FLAG:F_IOVDD_TOP"])

    # VREG_VIN (Pin 49=560,620) + 10uF CIN + VREG_AVDD RC filter (33R R0801 + 4.7uF CFILT N_C0812) — shifted high & right clear of L0801 & USB!
    s.add_flag("F_VREG_SRC", "Power", "MCU_VREG_VIN", 215, 625, 0)
    s.wire("MCU_VREG_VIN", ["N_NT0802.2", "FLAG:F_VREG_SRC"])

    s.add_comp("N_C0805", "C15850", "10uF 25V", "VREG_VIN SMPS input bulk cap (CIN >= 4.7uF)", 790, 645, 90)
    s.add_comp("R0801", "C23140", "33R 1%", "VREG_AVDD RC filter series R (RP2354A Fig.19)", 880, 675, 0)
    s.add_comp("N_C0812", "C1779", "4.7uF 25V", "VREG_AVDD CFILT cap (dedicated GND to EP, RP2354A p.453)", 965, 645, 90)

    s.add_flag("F_VREG_IN", "Power", "MCU_VREG_VIN", 790, 700, 0)
    s.wire("MCU_VREG_VIN", ["U0801.49", [560, 660], [720, 660], [720, 675], [790, 675], "R0801.1"])
    s.wire("MCU_VREG_VIN", [[790, 675], "FLAG:F_VREG_IN"])
    s.wire_orth("MCU_VREG_VIN", "N_C0805.1", [790, 675], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C0805.2", dy=-20, tag="F_GND_CIN")

    s.wire("MCU_VREG_AVDD", ["R0801.2", [965, 675], "N_C0812.1"])
    s.add_flag("F_VREG_AVDD_SRC", "Power", "MCU_VREG_AVDD", 965, 700, 0)
    s.wire("MCU_VREG_AVDD", [[965, 675], "FLAG:F_VREG_AVDD_SRC"])
    s.add_gnd("GND_ISO", "N_C0812.2", dy=-20, tag="F_GND_CFILT")
    s.add_flag("F_VREG_AVDD_P46", "Power", "MCU_VREG_AVDD", 675, 525, 0)
    s.wire("MCU_VREG_AVDD", ["U0801.46", "FLAG:F_VREG_AVDD_P46"])

    # SMPS Inductor L0801 (3.3uH) on Pin 48 (VREG_LX=600,545) -> MCU_DVDD_1V1 + 4.7uF COUT + 4.7uF Pin23 + 100nF x2
    s.add_comp("L0801", "C42411119", "3.3uH SMPS", "RP235x official 3.3uH SMPS inductor (dot->VREG_LX)", 720, 545, 0)
    s.add_comp("N_C0806", "C1779", "4.7uF 25V", "MCU_DVDD_1V1 SMPS mandatory COUT (4.7uF +-20% per p.453)", 815, 500, 90)
    s.add_comp("N_C0811", "C1779", "4.7uF 25V", "MCU_DVDD_1V1 recommended 2nd 4.7uF cap (place at DVDD Pin 23)", 885, 500, 90)
    s.add_comp("N_C0807", "C14663", "100nF 50V", "MCU_DVDD_1V1 core HF bypass #1", 955, 500, 90)
    s.add_comp("N_C0808", "C14663", "100nF 50V", "MCU_DVDD_1V1 core HF bypass #2", 1020, 500, 90)
    s.wire("MCU_VREG_LX", ["U0801.48", "L0801.1"])
    s.wire("MCU_DVDD_1V1", ["L0801.2", [815, 545], [885, 545], [955, 545], [1020, 545]])
    for cref, cx in [("N_C0806", 815), ("N_C0811", 885), ("N_C0807", 955), ("N_C0808", 1020)]:
        s.wire_orth("MCU_DVDD_1V1", f"{cref}.1", [cx, 545], horiz_first=False)
        s.add_gnd("GND_ISO", f"{cref}.2", dy=-20)
    s.add_flag("F_DVDD_SRC", "Power", "MCU_DVDD_1V1", 1020, 570, 0)
    s.wire("MCU_DVDD_1V1", [[1020, 545], "FLAG:F_DVDD_SRC"])
    s.add_flag("F_DVDD_P50", "Power", "MCU_DVDD_1V1", 590, 640, 0)
    s.wire("MCU_DVDD_1V1", ["U0801.50", [550, 640], "FLAG:F_DVDD_P50"])
    s.add_flag("F_DVDD_P6", "Power", "MCU_DVDD_1V1", 340, 495, 0)
    s.wire("MCU_DVDD_1V1", ["U0801.6", "FLAG:F_DVDD_P6"])
    s.add_flag("F_DVDD_P23", "Power", "MCU_DVDD_1V1", 485, 275, 0)
    s.wire("MCU_DVDD_1V1", ["U0801.23", "FLAG:F_DVDD_P23"])
    s.add_flag("F_DVDD_P39", "Power", "MCU_DVDD_1V1", 675, 455, 0)
    s.wire("MCU_DVDD_1V1", ["U0801.39", "FLAG:F_DVDD_P39"])

    # GND pins: Pin 47 (VREG_PGND=600,535) clear down-right; Pin 61 (EP=440,620) left-up clear of U0801 text
    s.add_gnd("GND_ISO", "U0801.47", dx=45, dy=-25, tag="F_GND_PGND")
    s.add_gnd("GND_ISO", "U0801.61", dx=-25, dy=30, tag="F_GND_EP")

    # USB DP/DM (Pin 52=530,620 / Pin 51=540,620) -> direct to S04 single-stage 24R termination (well left of F_VREG_IN at x=790!)
    p_udp = s.add_port("P_USB_DP", "BI", "USB_ISO_DP", 630, 725, 0)
    p_udm = s.add_port("P_USB_DM", "BI", "USB_ISO_DM", 630, 695, 0)
    s.wire("USB_ISO_DP", ["U0801.52", [530, 725], p_udp])
    s.wire("USB_ISO_DM", ["U0801.51", [540, 695], p_udm])

    # QSPI_SS (Pin 60 at 450,620) + 10k PU (R0802) -> QSPI_SS_N port (shifted clear of F_IOVDD_TOP!)
    s.add_comp("R0802", "C25804", "10k 1%", "QSPI_SS_N pull-up to MCU_IOVDD", 475, 690, 90)
    p_qspi = s.add_port("P_QSPI_SS", "BI", "QSPI_SS_N", 445, 730, 180)
    s.wire("QSPI_SS_N", ["U0801.60", [450, 665], [475, 665], "R0802.2"])
    s.wire("QSPI_SS_N", [[450, 665], [450, 730], p_qspi])
    s.add_flag("F_IOVDD_R0802", "Power", "MCU_IOVDD", 475, 725, 0)
    s.wire("MCU_IOVDD", ["R0802.1", "FLAG:F_IOVDD_R0802"])

    # Left side GPIO ports (ADC SPI0 + Control)
    left_ports = [
        ("7", "ADC_MISO", "IN"),
        ("8", "ADC_CS_N", "OUT"),
        ("9", "ADC_SCK", "OUT"),
        ("10", "ADC_MOSI", "OUT"),
        ("12", "ADC_CLKIN", "OUT"),
        ("13", "ADC_DRDY_N", "IN"),
        ("14", "ADC_RST_N", "OUT"),
        ("15", "OHM_EN", "OUT"),
        ("16", "OHM_RANGE_HI", "OUT"),
    ]
    for pnum, net, pdir in left_ports:
        _, py = s.pt(f"U0801.{pnum}")
        pid = f"P_{net}"
        p = s.add_port(pid, pdir, net, 165, py, 180)
        s.wire(net, [p, f"U0801.{pnum}"])

    # Debug UART0 test pads on GPIO0/1 — placed cleanly LEFT of Row-2 decoupling bank (zero overlap!)
    s.add_comp("TP0801", "C5199798", "TP_DBG_TX", "Internal UART0_TX debug test pad", 165, 545, 180)
    s.add_comp("TP0802", "C5199798", "TP_DBG_RX", "Internal UART0_RX debug test pad", 165, 505, 180)
    s.wire("DBG_TX", ["U0801.2", [240, 535], [240, 545], "TP0801.1"])
    s.wire("DBG_RX", ["U0801.3", [230, 525], [230, 505], "TP0802.1"])

    # Crystal ports on XIN (Pin21=465,320) & XOUT (Pin22=475,320) — strictly clear of BUZZ_N (y=225) & title block (x>=445,y<=195)!
    p_xin = s.add_port("P_XIN", "IN", "XTAL_XIN", 375, 205, 180)
    p_xout = s.add_port("P_XOUT", "OUT", "XTAL_XOUT", 375, 175, 180)
    s.wire("XTAL_XIN", ["U0801.21", [465, 205], p_xin])
    s.wire("XTAL_XOUT", ["U0801.22", [475, 200], [420, 200], [420, 175], p_xout])

    # SWD & RUN internal debug test pads (Pins 24,25,26) — STRICTLY ABOVE A4 title block (y >= 235)!
    s.add_comp("TP0803", "C5199798", "TP_SWCLK", "Internal SWCLK test pad", 495, 235, 90)
    s.add_comp("TP0804", "C5199798", "TP_SWDIO", "Internal SWDIO test pad", 555, 235, 90)
    s.add_comp("TP0805", "C5199798", "TP_RUN", "Internal RUN reset test pad", 615, 235, 90)
    s.add_comp("R0803", "C25804", "10k 1%", "RUN reset pull-up to MCU_IOVDD", 675, 250, 90)
    s.add_comp("TP0806", "C5199798", "TP_SWD_GND", "Internal SWD GND_ISO pad", 735, 235, 90)
    s.wire("SWD_CLK", ["U0801.24", "TP0803.1"])
    s.wire("SWD_DIO", ["U0801.25", [505, 275], [555, 275], "TP0804.1"])
    s.wire("MCU_RUN", ["U0801.26", [515, 265], [615, 265], "TP0805.1"])
    s.wire("MCU_RUN", [[615, 265], [615, 225], [675, 225], "R0803.2"])
    s.add_flag("F_IOVDD_RUN", "Power", "MCU_IOVDD", 675, 280, 0)
    s.wire("MCU_IOVDD", ["R0803.1", "FLAG:F_IOVDD_RUN"])
    s.add_gnd("GND_ISO", "TP0806.1", dx=30, dy=0, tag="F_GND_SWD")

    # Differential Piezo Buzzer (BZ0801 C113159) on GPIO14/15 — wide 70-unit vertical pitch, clear of BZ0801 text!
    s.add_comp("R0804", "C22775", "100R 1%", "Piezo buzzer diff series R (+)", 250, 295, 0)
    s.add_comp("R0805", "C22775", "100R 1%", "Piezo buzzer diff series R (-)", 250, 225, 0)
    s.add_comp("BZ0801", "C113159", "PKLCS1212E4001-R1", "Onboard SMD piezo continuity buzzer (6.6Vpp diff PWM, zero DC idle)", 120, 260, 90)
    s.wire("BUZZ_P", ["U0801.18", [435, 295], "R0804.2"])
    s.wire("BUZZ_N", ["U0801.19", [445, 225], "R0805.2"])
    s.wire("BUZZ_DRV_P", ["R0804.1", [120, 295], "BZ0801.1"])
    s.wire("BUZZ_DRV_N", ["R0805.1", [120, 225], "BZ0801.2"])

    # Status LEDs on GPIO16/17 — 470R Basic (C23179), shifted right & wide 80-unit pitch (clear of SWD/RUN & title block!)
    s.add_comp("R0806", "C23179", "470R 1%", "Status LED current limit (~1.2mA @ Vf=2.7V)", 845, 390, 0)
    s.add_comp("LED0801", "C12624", "KT-0603G", "USB / Status Green LED (Pin1=K->GND, Pin2=A->R0806)", 945, 390, 180)
    s.add_comp("R0807", "C23179", "470R 1%", "Alert / Continuity LED current limit (~1.2mA)", 845, 310, 0)
    s.add_comp("LED0802", "C12624", "KT-0603G", "Continuity / Alert Green LED (Pin1=K->GND, Pin2=A->R0807)", 945, 310, 180)
    s.wire("LED_STAT", ["U0801.27", [525, 300], [785, 300], [785, 390], "R0806.1"])
    s.wire("LED_STAT_A", ["R0806.2", "LED0801.2"])
    s.add_gnd("GND_ISO", "LED0801.1", dx=35, dy=0, tag="F_GND_LED1")
    s.wire("LED_ALERT", ["U0801.28", [535, 290], [800, 290], [800, 310], "R0807.1"])
    s.wire("LED_ALERT_A", ["R0807.2", "LED0802.2"])
    s.add_gnd("GND_ISO", "LED0802.1", dx=35, dy=0, tag="F_GND_LED2")

    # Intentional N.C. pins: internal stacked Flash QSPI_SD0..3/SCLK + unused GPIOs
    for pin, desc in [
        ("55", "RP2354A internal 2MB stacked QSPI Flash (QSPI_SD3)"),
        ("56", "RP2354A internal 2MB stacked QSPI Flash (QSPI_SCLK)"),
        ("57", "RP2354A internal 2MB stacked QSPI Flash (QSPI_SD0)"),
        ("58", "RP2354A internal 2MB stacked QSPI Flash (QSPI_SD2)"),
        ("59", "RP2354A internal 2MB stacked QSPI Flash (QSPI_SD1)"),
    ]:
        s.add_nc("U0801", pin, desc)
    for pin in ["4", "5", "17", "29", "31", "32", "33", "34", "35", "36", "37", "40", "41", "42", "43"]:
        s.add_nc("U0801", pin, "Unused spare GPIO (RP2354A)")

    # Two short wrapped note lines strictly LEFT of A4 title block (x = 85..420)!
    s.add_note(85, 130, "PCB SMPS: L2 cutout under VREG_LX; L0801 dot->VREG_LX;", "#225522", 8, True)
    s.add_note(85, 112, "Kelvin VREG_FB from COUT; dedicated CFILT GND via to EP.", "#225522", 8, True)
    s.add_note(85, 94, "FW RULES: BUZZ_P=BUZZ_N idle (0 DC); GPIO11=12mA drive.", "#225522", 8, True)
    return s.save()


def build_s11():
    """#04 (Tier S): S11_DMM_ADS131M04 — 24-bit 4ch Simultaneous Delta-Sigma ADC"""
    s = SheetBuilder(
        11, "S11", "S11_DMM_ADS131M04",
        "24-bit 4ch Simultaneous Delta-Sigma ADC",
        "TI ADS131M04IPWR (C2862562): Internal 1.200V ref, CAP=220nF, CH0/CH1/CH2 local 1.5nF C0G AAF, CH3=GND",
        "U1101", "C2862562", "ADS131M04IPWR", "#04 / Tier S"
    )
    # U1101 at (560, 470)
    # Left x=485: 1(AVDD)=515, 2(AGND)=505, 3(AIN0P)=495, 4(AIN0N)=485, 5(AIN1N)=475, 6(AIN1P)=465, 7(AIN2P)=455, 8(AIN2N)=445, 9(AIN3N)=435, 10(AIN3P)=425
    # Right x=635: 20(DVDD)=515, 19(DGND)=505, 18(CAP)=495, 17(CLKIN)=485, 16(DIN)=475, 15(DOUT)=465, 14(SCLK)=455, 13(DRDY#)=445, 12(CS#)=435, 11(SYNC#/RESET#)=425
    s.add_comp("U1101", "C2862562", "ADS131M04IPWR", "[PARENT] 24-bit 4ch Simultaneous Delta-Sigma ADC (TSSOP-20)", 560, 470, 0)

    # Power bypasses (AVDD=3V3_ANA, DVDD=3V3_DIG, CAP=220nF per TI PDF Sec 10.1/10.3)
    s.add_comp("N_C1101", "C28323", "1uF 50V", "AVDD 1uF bypass per TI PDF Sec 10.3", 410, 620, 90)
    s.add_comp("N_C1102", "C14663", "100nF 50V", "AVDD 100nF HF bypass", 340, 620, 90)
    s.add_comp("N_C1103", "C28323", "1uF 50V", "DVDD 1uF bypass per TI PDF Sec 10.3", 710, 620, 90)
    s.add_comp("N_C1104", "C14663", "100nF 50V", "DVDD 100nF HF bypass", 780, 620, 90)
    s.add_comp("N_C1105", "C21120", "220nF 25V", "Internal 1.8V LDO CAP bypass (Pin 18, TI PDF Sec 10.1)", 710, 540, 90)

    p_3v3a = s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 180, 660, 180)
    p_3v3d = s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 930, 660, 0)

    s.wire("3V3_ANA", [p_3v3a, [340, 660], [410, 660], [460, 660], [460, 515], "U1101.1"])
    s.wire_orth("3V3_ANA", "N_C1101.1", [410, 660], horiz_first=False)
    s.wire_orth("3V3_ANA", "N_C1102.1", [340, 660], horiz_first=False)
    s.wire("GND_ISO", ["N_C1101.2", [410, 585], [340, 585], "N_C1102.2"])
    s.add_gnd("GND_ISO", "N_C1102.2", dx=-35, dy=-10, tag="F_GND_AVDD")
    # AGND Pin 2 (485, 505) routed UP to clear AIN0 wires
    s.wire("GND_ISO", ["U1101.2", [445, 505], [445, 585], [410, 585]])

    # Explicit FLAG:F_3V3D_BUS split along 3V3_DIG bus (no implicit geometry junction)
    s.add_flag("F_3V3D_BUS", "Power", "3V3_DIG", 850, 660, 0)
    s.wire("3V3_DIG", [p_3v3d, "FLAG:F_3V3D_BUS"])
    s.wire("3V3_DIG", ["FLAG:F_3V3D_BUS", [780, 660], [710, 660], [655, 660], [655, 515], "U1101.20"])
    s.wire_orth("3V3_DIG", "N_C1103.1", [710, 660], horiz_first=False)
    s.wire_orth("3V3_DIG", "N_C1104.1", [780, 660], horiz_first=False)
    s.wire("GND_ISO", ["N_C1103.2", [710, 585], [780, 585], "N_C1104.2"])
    s.add_gnd("GND_ISO", "N_C1104.2", dx=35, dy=-10, tag="F_GND_DVDD")
    # DGND Pin 19 (635, 505) routed UP to GND_ISO bus at y=585
    s.wire("GND_ISO", ["U1101.19", [670, 505], [670, 585], [710, 585]])

    # CAP Pin 18 (635, 495) routed UP-RIGHT to N_C1105 (710, 540, 90) — cleanly clear of SPI wires below!
    s.wire("ADC_CAP_1V8", ["U1101.18", [685, 495], [685, 560], [710, 560], "N_C1105.1"])
    s.add_gnd("GND_ISO", "N_C1105.2", dx=35, dy=0, tag="F_GND_CAP")

    # CH0: V_DIV -> R1101 (1.00k 0.1%) -> AIN0P; GND_ISO -> R1102 (1.00k 0.1%) -> AIN0N + C1106 (1.5nF C0G diff AAF)
    s.add_comp("R1101", "C110776", "1.00k 0.1%", "CH0P AAF series matched R", 290, 550, 0)
    s.add_comp("R1102", "C110776", "1.00k 0.1%", "CH0N Kelvin GND matched R", 290, 485, 0)
    s.add_comp("C1106", "C107039", "1.5nF C0G", "CH0 diff AAF / delta-sigma charge reservoir (TI Fig.9-1)", 385, 515, 90)
    p_vdiv = s.add_port("P_VDIV", "IN", "V_DIV", 150, 550, 180)
    s.wire("V_DIV", [p_vdiv, "R1101.1"])
    s.wire("ADC_AIN0P", ["R1101.2", [385, 550], [425, 550], [425, 495], "U1101.3"])
    s.wire_orth("ADC_AIN0P", "C1106.1", [385, 550], horiz_first=False)
    s.add_gnd("GND_ISO", "R1102.1", dx=-30, dy=-10, tag="F_GND_CH0N")
    s.wire("ADC_AIN0N", ["R1102.2", [385, 485], "U1101.4"])
    s.wire_orth("ADC_AIN0N", "C1106.2", [385, 485], horiz_first=False)

    # CH1: V_CLAMP_BUF -> 20.0k (R1103) / 10.0k (R1104) (1:3) + C1107 (1.5nF C0G) -> AIN1P; AIN1N -> GND_ISO
    s.add_comp("R1103", "C723637", "20.0k 0.1%", "CH1 1:3 precision divider top", 250, 415, 0)
    s.add_comp("R1104", "C95204", "10.0k 0.1%", "CH1 1:3 precision divider bottom", 320, 380, 90)
    s.add_comp("C1107", "C107039", "1.5nF C0G", "CH1 local AAF / charge reservoir", 385, 380, 90)
    p_vcb = s.add_port("P_VCLAMP_BUF", "IN", "V_CLAMP_BUF", 150, 415, 180)
    s.wire("V_CLAMP_BUF", [p_vcb, "R1103.1"])
    s.wire("ADC_AIN1P", ["R1103.2", [320, 415], [385, 415], [435, 415], [435, 465], "U1101.6"])
    s.wire_orth("ADC_AIN1P", "R1104.1", [320, 415], horiz_first=False)
    s.wire_orth("ADC_AIN1P", "C1107.1", [385, 415], horiz_first=False)
    s.wire("GND_ISO", ["R1104.2", [320, 345], [385, 345], "C1107.2"])
    s.add_gnd("GND_ISO", "R1104.2", dy=-35, tag="F_GND_CH1DIV")

    # CH2: V_EX -> 20.0k (R1105) / 10.0k (R1106) (1:3) + C1108 (1.5nF C0G) -> AIN2P; AIN2N -> GND_ISO
    s.add_comp("R1105", "C723637", "20.0k 0.1%", "CH2 1:3 precision divider top (V_EX)", 250, 290, 0)
    s.add_comp("R1106", "C95204", "10.0k 0.1%", "CH2 1:3 precision divider bottom", 320, 255, 90)
    s.add_comp("C1108", "C107039", "1.5nF C0G", "CH2 local AAF / charge reservoir", 385, 255, 90)
    p_vex = s.add_port("P_VEX", "IN", "V_EX", 150, 290, 180)
    s.wire("V_EX", [p_vex, "R1105.1"])
    s.wire("ADC_AIN2P", ["R1105.2", [320, 290], [385, 290], [450, 290], [450, 455], "U1101.7"])
    s.wire_orth("ADC_AIN2P", "R1106.1", [320, 290], horiz_first=False)
    s.wire_orth("ADC_AIN2P", "C1108.1", [385, 290], horiz_first=False)
    s.wire("GND_ISO", ["R1106.2", [320, 220], [385, 220], "C1108.2"])
    s.add_gnd("GND_ISO", "R1106.2", dy=-35, tag="F_GND_CH2DIV")

    # Tie AIN1N (Pin5=485,475), AIN2N (Pin8=485,445), AIN3N (Pin9=485,435), AIN3P (Pin10=485,425) cleanly to ONE bottom GND_ISO spine!
    s.wire("GND_ISO", ["U1101.5", [465, 475], [465, 445], "U1101.8"])
    s.wire("GND_ISO", [[465, 445], [465, 435], "U1101.9"])
    s.wire("GND_ISO", [[465, 435], [465, 425], "U1101.10"])
    s.wire("GND_ISO", [[465, 425], [465, 370]])
    s.add_gnd("GND_ISO", "U1101.10", dx=-20, dy=-65, tag="F_GND_AIN_N")

    # SPI & Control right side ports (5 direct + 2 fanned down for upright pull-ups!)
    for pnum, net, pdir, py in [
        ("17", "ADC_CLKIN", "IN", 485),
        ("16", "ADC_MOSI", "IN", 475),
        ("15", "ADC_MISO", "OUT", 465),
        ("14", "ADC_SCK", "IN", 455),
        ("13", "ADC_DRDY_N", "OUT", 445),
    ]:
        p = s.add_port(f"P_{net}", pdir, net, 930, py, 0)
        s.wire(net, [f"U1101.{pnum}", p])

    # Fan ADC_CS_N (Pin12=635,435) and ADC_RST_N (Pin11=635,425) down so upright 10k pull-ups sit ABOVE the nets!
    p_cs = s.add_port("P_ADC_CS_N", "IN", "ADC_CS_N", 930, 360, 0)
    p_rst = s.add_port("P_ADC_RST_N", "IN", "ADC_RST_N", 930, 260, 0)
    s.wire("ADC_CS_N", ["U1101.12", [685, 435], [685, 360], [740, 360], p_cs])
    s.wire("ADC_RST_N", ["U1101.11", [665, 425], [665, 260], [820, 260], p_rst])

    # Upright pull-ups: 3V3_DIG Power flag ON TOP (Pin 1 = top for rot=90), signal wire ON BOTTOM (Pin 2 = bottom)!
    s.add_comp("R1107", "C25804", "10k 1%", "ADC_CS_N pull-up to 3V3_DIG", 740, 395, 90)
    s.add_comp("R1108", "C25804", "10k 1%", "ADC_RST_N pull-up to 3V3_DIG", 820, 295, 90)
    s.wire("ADC_CS_N", [[740, 360], "R1107.2"])
    s.wire("ADC_RST_N", [[820, 260], "R1108.2"])
    s.add_flag("F_3V3D_PU1", "Power", "3V3_DIG", 740, 425, 0)
    s.add_flag("F_3V3D_PU2", "Power", "3V3_DIG", 820, 325, 0)
    s.wire("3V3_DIG", ["R1107.1", "FLAG:F_3V3D_PU1"])
    s.wire("3V3_DIG", ["R1108.1", "FLAG:F_3V3D_PU2"])

    s.add_note(110, 155, "ADS131M04: Internal 1.200V ref (7.5ppm/C), CAP=220nF (1.8V LDO), internal neg charge pump (-1.3V..+3.3V), local 1.5nF C0G AAF on CH0/1/2.", "#225522", 8, True)
    return s.save()


def build_s14():
    """#05 (Tier S): S14_PHOTOMOS_OHM — AQY210SX (C126989, 350V) + 2x 2.0kOhm 1W 2512 Protection"""
    s = SheetBuilder(
        14, "S14", "S14_PHOTOMOS_OHM",
        "350V PhotoMOS & Continuous +-60V Protection",
        "AQY210SX (C126989) + 2x 2.0kOhm 1W 2512 (C150966, 4.0k/2W -> <=15.2mA at +-60V) + OHM_EN failsafe PD",
        "U1401", "C126989", "AQY210SX", "#05 / Tier S"
    )
    # AQY210SX at (500, 480): Pin1(LED+)=450,490; Pin2(LED-)=450,470; Pin3(Out)=540,470; Pin4(Out)=540,490
    s.add_comp("U1401", "C126989", "AQY210SX", "[PARENT] 350V 120mA Panasonic PhotoMOS Relay (SOP-4)", 500, 480, 0)
    s.add_comp("R1401", "C150966", "2.0k 1W 2512", "Path B continuous +-60V fault limiter #1 (0.46W @60V)", 660, 490, 0)
    s.add_comp("R1402", "C150966", "2.0k 1W 2512", "Path B continuous +-60V fault limiter #2 (0.46W @60V)", 810, 490, 0)
    s.add_comp("R1403", "C22962", "220R 1%", "PhotoMOS LED drive current limit (~9.3mA @ 3.3V, set GPIO11=12mA)", 340, 490, 0)
    s.add_comp("R1404", "C25804", "10k 1%", "OHM_EN failsafe pull-down (power-on OFF -> 1MOhm V-mode)", 260, 420, 90)

    p_en = s.add_port("P_OHM_EN", "IN", "OHM_EN", 160, 490, 180)
    p_j1 = s.add_port("P_J1_VOHM", "BI", "J1_V_OHM", 940, 490, 0)
    p_vc = s.add_port("P_VCLAMP", "BI", "V_CLAMP", 940, 390, 0)

    s.wire("OHM_EN", [p_en, [260, 490], "R1403.1"])
    s.wire_orth("OHM_EN", "R1404.1", [260, 490], horiz_first=False)
    s.add_gnd("GND_ISO", "R1404.2", dy=-30, tag="F_GND_PD")
    s.wire("OHM_LED_A", ["R1403.2", "U1401.1"])
    s.add_gnd("GND_ISO", "U1401.2", dx=-35, dy=-30, tag="F_GND_LED")

    # Output switch: Pin4 -> R1401 -> R1402 -> J1_V_OHM; Pin3 -> V_CLAMP
    s.wire("OHM_SW_HV", ["U1401.4", "R1401.1"])
    s.wire("OHM_PROT_MID", ["R1401.2", "R1402.1"])
    s.wire("J1_V_OHM", ["R1402.2", p_j1])
    s.wire("V_CLAMP", ["U1401.3", [590, 470], [590, 390], p_vc])

    s.add_note(110, 290, "SAFETY: 2x 2.0kOhm 1W 2512 limits +-60V continuous fault to <= 15.2mA (0.46W/ea). R1404 guarantees OFF on boot. FW: GPIO11 12mA drive.", "#AA2222", 8, True)
    return s.save()


# ==============================================================================
# TIER A (#06..#12)
# ==============================================================================

def build_ldo_page(idx, page_id, name, out_net, rank_str, subtitle):
    s = SheetBuilder(
        idx, page_id, name,
        f"Ultra-Low-Noise 3.3V LDO ({out_net})",
        subtitle,
        f"U{idx:02d}01", "C2862740", "TPS7A2033PDBVR", rank_str
    )
    # TPS7A2033PDBVR at (520, 480): Pin1(IN)=485,490; Pin2(GND)=485,480; Pin3(EN)=485,470; Pin4(NC)=555,475; Pin5(OUT)=555,485
    pp = f"{idx:02d}"
    s.add_comp(f"U{pp}01", "C2862740", "TPS7A2033PDBVR", f"[PARENT] 3.3V 300mA 7uVrms LDO (COUT max 200uF) -> {out_net}", 520, 480, 0)
    s.add_comp(f"N_C{pp}01", "C28323", "1uF 50V", "LDO input bypass cap (near Pin 1)", 380, 440, 90)
    s.add_comp(f"N_C{pp}02", "C15850", "10uF 25V", f"{out_net} output bulk cap (COUT max 200uF)", 660, 440, 90)
    s.add_comp(f"N_C{pp}03", "C14663", "100nF 50V", f"{out_net} output HF bypass cap", 720, 440, 90)
    s.add_comp(f"TP{pp}01", "C5199798", f"TP_{out_net}", f"{out_net} debug test pad", 720, 540, 0)

    p_in = s.add_port("P_5V_FILT", "IN", "5V_ISO_FILT", 220, 490, 180)
    p_out = s.add_port(f"P_{out_net}", "OUT", out_net, 840, 485, 0)

    s.wire("5V_ISO_FILT", [p_in, [380, 490], [450, 490], f"U{pp}01.1"])
    s.wire("5V_ISO_FILT", [[450, 490], [450, 470], f"U{pp}01.3"])
    s.wire_orth("5V_ISO_FILT", f"N_C{pp}01.1", [380, 490], horiz_first=False)

    s.wire(out_net, [f"U{pp}01.5", [660, 485], [720, 485], p_out])
    s.wire_orth(out_net, f"N_C{pp}02.1", [660, 485], horiz_first=False)
    s.wire_orth(out_net, f"N_C{pp}03.1", [720, 485], horiz_first=False)
    s.wire(out_net, [[720, 485], [720, 540], f"TP{pp}01.1"])

    s.wire("GND_ISO", [f"U{pp}01.2", [430, 480], [430, 380], [380, 380]])
    s.wire_orth("GND_ISO", f"N_C{pp}01.2", [380, 380], horiz_first=False)
    s.wire("GND_ISO", [[430, 380], [660, 380], [720, 380]])
    s.wire_orth("GND_ISO", f"N_C{pp}02.2", [660, 380], horiz_first=False)
    s.wire_orth("GND_ISO", f"N_C{pp}03.2", [720, 380], horiz_first=False)
    s.add_gnd("GND_ISO", f"N_C{pp}02.2", dy=-60)

    s.add_nc(f"U{pp}01", "4", "TPS7A2033 Pin 4 is internal NC per TI datasheet")
    return s.save()


def build_s06():
    return build_ldo_page(6, "S06", "S06_LDO_3V3_DIG", "3V3_DIG", "#06 / Tier A",
                          "TPS7A2033PDBVR (C2862740): 5V_ISO_FILT -> 3V3_DIG (MCU / ADUM3160 Side2 / Buzzer / LED)")


def build_s07():
    return build_ldo_page(7, "S07", "S07_LDO_3V3_ANA", "3V3_ANA", "#07 / Tier A",
                          "TPS7A2033PDBVR (C2862740): 5V_ISO_FILT -> 3V3_ANA (ADS131M04 AVDD / OPA365 x2 / SN74LVC1G3157)")


def build_s12():
    """#06 (Tier A): S12_CLAMP_VDIV_POS — 2P PTH Screw Terminal (KF301) + SMBJ70CA + 1:100.8 Divider + 1.5nF C0G + +1.3V Clamp"""
    s = SheetBuilder(
        12, "S12", "S12_CLAMP_VDIV_POS",
        "2-Terminal Input (PTH), 70V TVS, 1:100.8 Divider & +1.3V Clamp",
        "KF301-5.0-2P PTH terminal (C474881) + SMBJ70CA + 499kOhm x2 / 10.0kOhm (1:100.8) + 1.5nF C0G (~5kHz w/ S11 C1106) + BAV199 +1.3V",
        "D1201", "C40919", "BAV199,215", "#06 / Tier A"
    )
    # J1201: KF301-5.0-2P (C474881, 2P 5.0mm PTH screw terminal, 250V 17A, AWG14-22, 2.2mm THT pads)
    # Probed pins @ rot=0: Pin1=(-20,+5), Pin2=(-20,-5) -> rot=0, mirror=True puts Pin1(J1 V/OHM) at (+20,+5) TOP-RIGHT, Pin2(J2 COM) at (+20,-5) BOT-RIGHT
    s.add_comp("J1201", "C474881", "KF301-5.0-2P", "2P 5.0mm PTH Screw Terminal for Panel 4mm Banana Leads (Pin1=J1 V/OHM Red, Pin2=J2 COM Black)", 150, 455, 0, mirror=True)
    s.add_comp("D1202", "C224026", "SMBJ70CA", "Bidirectional 70V 600W ESD/surge TVS (Littelfuse)", 275, 445, 90)
    s.add_comp("R1201", "C706243", "499k 0.1% 0805", "1:100.8 precision HV divider top #1 (150V/ea)", 395, 535, 0)
    s.add_comp("R1202", "C706243", "499k 0.1% 0805", "1:100.8 precision HV divider top #2 (300V comb)", 535, 535, 0)
    s.add_comp("R1203", "C95204", "10.0k 0.1% 0603", "1:100.8 precision divider bottom (V_DIV = +-595mV @ +-60V)", 625, 445, 90)
    s.add_comp("C1201", "C107039", "1.5nF 50V C0G", "CH0 stage-1 AAF capacitor (~5kHz combined with S11 C1106)", 715, 445, 90)
    # BAV199 D1201: rot=270 puts Pin1(A1) TOP (V_DIV), Pin2(K2) BOT (GND_ISO), Pin3(mid) NC
    s.add_comp("D1201", "C40919", "BAV199,215", "[PARENT] +1.3V series clamp (Pin1=A1->V_DIV, Pin2=K2->GND_ISO, Pin3=NC)", 835, 445, 270)

    p_j1 = s.add_port("P_J1_OUT", "BI", "J1_V_OHM", 335, 610, 0)
    p_vdiv = s.add_port("P_VDIV", "OUT", "V_DIV", 950, 535, 0)

    # J1_V_OHM (Pin 1 at 170,460) -> TVS, R1201, port to Path B (S14)
    s.wire("J1_V_OHM", ["J1201.1", [220, 460], [220, 535], [275, 535], [335, 535], "R1201.1"])
    s.wire_orth("J1_V_OHM", "D1202.1", [275, 535], horiz_first=False)
    s.wire("J1_V_OHM", [[335, 535], [335, 610], p_j1])

    # HV divider mid node (wide 100-unit clear wire for VDIV_HV_MID label)
    s.wire("VDIV_HV_MID", ["R1201.2", "R1202.1"])

    # V_DIV node -> R1203.1, C1201.1, D1201.1 (Pin1=A1 at 825,495), p_vdiv
    s.wire("V_DIV", ["R1202.2", [625, 535], [715, 535], [825, 535], p_vdiv])
    s.wire_orth("V_DIV", "R1203.1", [625, 535], horiz_first=False)
    s.wire_orth("V_DIV", "C1201.1", [715, 535], horiz_first=False)
    s.wire_orth("V_DIV", "D1201.1", [825, 535], horiz_first=False)

    # GND_ISO (COM, Pin 2 at 170,450)
    s.wire("GND_ISO", ["J1201.2", [220, 450], [220, 355], [275, 355], [625, 355], [715, 355], [825, 355]])
    s.wire_orth("GND_ISO", "D1202.2", [275, 355], horiz_first=False)
    s.wire_orth("GND_ISO", "R1203.2", [625, 355], horiz_first=False)
    s.wire_orth("GND_ISO", "C1201.2", [715, 355], horiz_first=False)
    s.wire_orth("GND_ISO", "D1201.2", [825, 355], horiz_first=False)
    s.add_gnd("GND_ISO", "R1203.2", dy=-115)

    s.add_nc("D1201", "3", "BAV199 internal series midpoint (2 diodes in series = +1.3V clamp)")
    s.add_note(110, 255, "HV DIVIDER: 998k / 10.0k (1:100.8). +-60V -> +-595.2mV. J1201 KF301-5.0-2P PTH screw terminal (AWG14-22). D1201 (+1.3V) + S13 D1301 (-1.3V).", "#AA2222", 8, True)
    return s.save()


def build_s15():
    """#09 (Tier A): S15_CLAMP_VCLAMP — BAV199 Rail Clamp (5V_ISO / GND_ISO) + 10k OpAmp Protection"""
    s = SheetBuilder(
        15, "S15", "S15_CLAMP_VCLAMP",
        "Ultra-Low-Leakage V_CLAMP Rail Clamp (< 5pA)",
        "BAV199 (C40919): Pin1(A1)=GND_ISO, Pin3(K1/A2)=V_CLAMP, Pin2(K2)=5V_ISO + 10kOhm R1501 -> V_CLAMP_PROT",
        "D1501", "C40919", "BAV199,215", "#09 / Tier A"
    )
    # BAV199 at (500, 480) rot=90:
    # Pin1(A1) = rot_pt(50,10,90) = (10,-50) -> (510, 430) BOT (GND_ISO)
    # Pin2(K2) = rot_pt(-50,10,90) = (10,+50) -> (510, 530) TOP (5V_ISO)
    # Pin3(K1/A2) = rot_pt(0,-25,90) = (-25,0) -> (475, 480) LEFT (V_CLAMP)
    s.add_comp("D1501", "C40919", "BAV199,215", "[PARENT] <5pA rail clamp (Pin1=GND_ISO, Pin3=V_CLAMP, Pin2=5V_ISO)", 500, 480, 90)
    s.add_comp("R1501", "C25804", "10k 1%", "OPA365 input ESD current limiter (<=0.22mA at +5.8V fault)", 640, 480, 0)
    s.add_comp("TP1501", "C5199798", "TP_VCLAMP", "V_CLAMP debug test pad", 380, 550, 0)

    p_vc = s.add_port("P_VCLAMP", "BI", "V_CLAMP", 220, 480, 180)
    p_5v = s.add_port("P_5V_ISO", "IN", "5V_ISO", 510, 590, 0)
    p_vcp = s.add_port("P_VCLAMP_PROT", "OUT", "V_CLAMP_PROT", 820, 480, 0)

    s.wire("V_CLAMP", [p_vc, [380, 480], "D1501.3"])
    s.wire("V_CLAMP", [[380, 480], [380, 550], "TP1501.1"])
    s.wire("V_CLAMP", [[380, 480], [380, 420], [580, 420], [580, 480], "R1501.1"])
    s.wire("V_CLAMP_PROT", ["R1501.2", p_vcp])
    s.wire("5V_ISO", ["D1501.2", p_5v])
    s.add_gnd("GND_ISO", "D1501.1", dy=-40)

    s.add_note(110, 310, "NORMAL (0..2.54V): Both BAV199 diodes reverse-biased (<5pA leak). FAULT (+-60V): Clamps -0.8V..+5.8V; 13.5mA absorbed by 5V_ISO load.", "#225522", 8, True)
    return s.save()


def build_s16():
    """#10 (Tier A): S16_OPA_VEX — OPA365AIDBVR Single-Supply V_EX (+2.54V) Unity Buffer"""
    s = SheetBuilder(
        16, "S16", "S16_OPA_VEX",
        "Excitation Voltage Buffer V_EX (~+2.54V)",
        "OPA365AIDBVR (C96626, +3V3_ANA single supply): 3.00k/10.0k divider from 3V3_ANA -> Unity Buffer -> V_EX",
        "U1601", "C96626", "OPA365AIDBVR", "#10 / Tier A"
    )
    # OPA365 at (540, 480): Pin1(OUT)=580,480; Pin2(VS-)=540,440; Pin3(IN+)=500,470; Pin4(IN-)=500,490; Pin5(VS+)=540,520
    s.add_comp("U1601", "C96626", "OPA365AIDBVR", "[PARENT] +3V3_ANA Single-Supply 50MHz CMOS Buffer (V_EX)", 540, 480, 0)
    s.add_comp("N_C1601", "C14663", "100nF 50V", "OPA365 VS+ bypass cap (near Pin 5)", 620, 560, 90)
    s.add_comp("R1601", "C136963", "3.00k 0.1%", "V_EX divider top (3.3V * 10/13 = 2.538V)", 340, 530, 90)
    s.add_comp("R1602", "C95204", "10.0k 0.1%", "V_EX divider bottom", 340, 430, 90)
    s.add_comp("C1602", "C14663", "100nF 50V", "V_EX divider noise filter cap", 410, 430, 90)
    s.add_comp("TP1601", "C5199798", "TP_VEX", "V_EX (+2.54V) debug test pad", 700, 540, 0)

    p_3v3 = s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 220, 600, 180)
    p_vex = s.add_port("P_VEX", "OUT", "V_EX", 820, 480, 0)

    s.wire("3V3_ANA", [p_3v3, [340, 600], [540, 600], [620, 600]])
    s.wire_orth("3V3_ANA", "R1601.1", [340, 600], horiz_first=False)
    s.wire_orth("3V3_ANA", "U1601.5", [540, 600], horiz_first=False)
    s.wire_orth("3V3_ANA", "N_C1601.1", [620, 600], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C1601.2", dx=25, dy=0, tag="F_GND_BYP")

    s.wire("V_EX_DIV", ["R1601.2", [340, 470], [410, 470], "U1601.3"])
    s.wire_orth("V_EX_DIV", "R1602.1", [340, 470], horiz_first=False)
    s.wire_orth("V_EX_DIV", "C1602.1", [410, 470], horiz_first=False)

    # Unity gain feedback: OUT (580,480) -> IN- (500,490) via top loop at y=505 -> wait: Pin5 is at (540,520), so loop at y=505 crosses Pin5 stem (x=540,y=520..600)? No! y=505 is BELOW y=520! Check Pin5: y=520 to 600; so y=505 is completely clear of Pin5!
    s.wire("V_EX", ["U1601.1", [610, 480], [700, 480], p_vex])
    s.wire("V_EX", [[610, 480], [610, 505], [475, 505], [475, 490], "U1601.4"])
    s.wire("V_EX", [[700, 480], [700, 540], "TP1601.1"])

    s.wire("GND_ISO", ["R1602.2", [340, 380], [410, 380], [540, 380], "U1601.2"])
    s.wire_orth("GND_ISO", "C1602.2", [410, 380], horiz_first=False)
    s.add_gnd("GND_ISO", "R1602.2", dy=-55)

    s.add_note(110, 290, "OPA365 (+3V3_ANA ONLY, 5.5V max): V_EX ~ +2.538V (0.76V headroom below 3.3V). Measured ratiometrically by ADS131M04 CH2.", "#225522", 8, True)
    return s.save()


def build_s17():
    """#11 (Tier A): S17_OPA_VCLAMP — OPA365AIDBVR 0.2pA Unity Buffer for V_CLAMP_PROT -> V_CLAMP_BUF"""
    s = SheetBuilder(
        17, "S17", "S17_OPA_VCLAMP",
        "High-Z V_CLAMP Precision Buffer (0.2pA)",
        "OPA365AIDBVR (C96626, +3V3_ANA single supply): Zero-loading buffer on 300kOhm range -> V_CLAMP_BUF (to ADS131M04 CH1)",
        "U1701", "C96626", "OPA365AIDBVR", "#11 / Tier A"
    )
    s.add_comp("U1701", "C96626", "OPA365AIDBVR", "[PARENT] +3V3_ANA Single-Supply 0.2pA CMOS Buffer (V_CLAMP)", 540, 480, 0)
    s.add_comp("N_C1701", "C14663", "100nF 50V", "OPA365 VS+ bypass cap (near Pin 5)", 620, 560, 90)

    p_3v3 = s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 340, 600, 180)
    p_in = s.add_port("P_VCLAMP_PROT", "IN", "V_CLAMP_PROT", 260, 470, 180)
    p_out = s.add_port("P_VCLAMP_BUF", "OUT", "V_CLAMP_BUF", 800, 480, 0)

    s.wire("3V3_ANA", [p_3v3, [540, 600], [620, 600]])
    s.wire_orth("3V3_ANA", "U1701.5", [540, 600], horiz_first=False)
    s.wire_orth("3V3_ANA", "N_C1701.1", [620, 600], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C1701.2", dx=25, dy=0, tag="F_GND_BYP")

    s.wire("V_CLAMP_PROT", [p_in, "U1701.3"])
    s.wire("V_CLAMP_BUF", ["U1701.1", [610, 480], p_out])
    s.wire("V_CLAMP_BUF", [[610, 480], [610, 505], [475, 505], [475, 490], "U1701.4"])
    s.add_gnd("GND_ISO", "U1701.2", dy=-45)

    s.add_note(110, 290, "OPA365 (+3V3_ANA ONLY): 0.2pA bias prevents CH1 30kOhm divider from loading R_REF_HI (300kOhm). Protected by S15 R1501 (10k).", "#225522", 8, True)
    return s.save()


def build_s18():
    """#12 (Tier A): S18_SW_OHM_RANGE — SN74LVC1G3157DBVR SPDT + R_REF_LO (1.00k) / R_REF_HI (300k)"""
    s = SheetBuilder(
        18, "S18", "S18_SW_OHM_RANGE",
        "SPDT Resistance Range Switch (1.00k / 300k)",
        "TI SN74LVC1G3157DBVR (C10426): S=L -> B1 (1.00kOhm 0.1%), S=H -> B2 (300kOhm 0.1%) + failsafe PD on S",
        "U1801", "C10426", "SN74LVC1G3157DBVR", "#12 / Tier A"
    )
    # SN74LVC1G3157 at (500, 480) rot=0:
    # Left x=460: Pin1(B2)=490, Pin2(GND)=480, Pin3(B1)=470
    # Right x=540: Pin6(S)=490, Pin5(VCC)=480, Pin4(A)=470
    # Mirror horizontally? No! rot=180 puts A/VCC/S on left and B1/GND/B2 on right — super clean L->R signal flow!
    # Check rot=180 at (480, 480):
    # Pin1(B2): (-40,10) -> (+40,-10) = (520, 470) RIGHT
    # Pin2(GND): (-40,0) -> (+40,0) = (520, 480) RIGHT
    # Pin3(B1): (-40,-10) -> (+40,+10) = (520, 490) RIGHT
    # Pin4(A): (40,-10) -> (-40,+10) = (440, 490) LEFT (V_EX!)
    # Pin5(VCC): (40,0) -> (-40,0) = (440, 480) LEFT (3V3_ANA!)
    # Pin6(S): (40,10) -> (-40,-10) = (440, 470) LEFT (OHM_RANGE_HI!)
    s.add_comp("U1801", "C10426", "SN74LVC1G3157DBVR", "[PARENT] SPDT Analog Switch (S=L: B1 1k, S=H: B2 300k)", 480, 480, 180)
    s.add_comp("N_C1801", "C14663", "100nF 50V", "VCC bypass cap (near Pin 5)", 380, 540, 90)
    s.add_comp("R1801", "C110776", "1.00k 0.1%", "R_REF_LO precision ratiometric reference (S=L, B1)", 640, 510, 0)
    s.add_comp("R1802", "C705762", "300k 0.1%", "R_REF_HI precision ratiometric reference (S=H, B2)", 640, 450, 0)
    s.add_comp("R1803", "C25804", "10k 1%", "OHM_RANGE_HI failsafe pull-down (power-on B1=1k)", 340, 420, 90)

    p_3v3 = s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 220, 580, 180)
    p_vex = s.add_port("P_VEX", "IN", "V_EX", 220, 490, 180)
    p_sel = s.add_port("P_RANGE", "IN", "OHM_RANGE_HI", 220, 470, 180)
    p_vc = s.add_port("P_VCLAMP", "OUT", "V_CLAMP", 820, 480, 0)

    # Power
    s.wire("3V3_ANA", [p_3v3, [380, 580], [410, 580], [410, 480], "U1801.5"])
    s.wire_orth("3V3_ANA", "N_C1801.1", [380, 580], horiz_first=False)
    s.add_gnd("GND_ISO", "N_C1801.2", dx=-30, dy=0, tag="F_GND_BYP")

    # V_EX -> Pin 4 (A)
    s.wire("V_EX", [p_vex, "U1801.4"])

    # OHM_RANGE_HI -> Pin 6 (S) + R1803 PD
    s.wire("OHM_RANGE_HI", [p_sel, [340, 470], "U1801.6"])
    s.wire_orth("OHM_RANGE_HI", "R1803.1", [340, 470], horiz_first=False)
    s.add_gnd("GND_ISO", "R1803.2", dy=-25, tag="F_GND_SEL")

    # Pin 2 (GND)
    s.add_gnd("GND_ISO", "U1801.2", dx=40, dy=0, tag="F_GND_SW")

    # B1 (520,490) -> R1801 (1.00k); B2 (520,470) -> R1802 (300k); join -> V_CLAMP
    s.wire("OHM_SW_LO", ["U1801.3", [570, 490], [570, 510], "R1801.1"])
    s.wire("OHM_SW_HI", ["U1801.1", [570, 470], [570, 450], "R1802.1"])
    s.wire("V_CLAMP", ["R1801.2", [720, 510], [720, 480], p_vc])
    s.wire("V_CLAMP", ["R1802.2", [720, 450], [720, 480]])

    s.add_note(110, 310, "SN74LVC1G3157 (TI): S=L selects B1 (1.00k 0.1%), S=H selects B2 (300k 0.1%). Ioff=50nA typ; Iok=+-50mA.", "#225522", 8, True)
    return s.save()


# ==============================================================================
# TIER B (#13..#16)
# ==============================================================================

def build_s03():
    """#13 (Tier B): S03_OTG_EFUSE — TPS2553DDBVR (C521201, ~260mA OTG Current Limit)"""
    s = SheetBuilder(
        3, "S03", "S03_OTG_EFUSE",
        "Android OTG eFuse & Soft-Start (~260mA)",
        "TI TPS2553DDBVR (C521201): R_ILIM=100kOhm (~260mA limit), active-high EN PU, reverse-current blocking",
        "U0301", "C521201", "TPS2553DDBVR", "#13 / Tier B"
    )
    # TPS2553 at (520, 480): Pin1(IN)=475,490; Pin2(GND)=475,480; Pin3(EN)=475,470; Pin4(#FAULT)=565,470; Pin5(ILIM)=565,480; Pin6(OUT)=565,490
    s.add_comp("U0301", "C521201", "TPS2553DDBVR", "[PARENT] Adjustable Current-Limit OTG Power Switch (~260mA)", 520, 480, 0)
    s.add_comp("N_C0301", "C28323", "1uF 50V", "eFuse input decoupling cap", 380, 440, 90)
    s.add_comp("N_C0302", "C28323", "1uF 50V", "eFuse output decoupling cap", 680, 440, 90)
    s.add_comp("R0301", "C25803", "100k 1%", "ILIM current-limit resistor (~260mA nom)", 620, 415, 90)
    s.add_comp("R0302", "C25804", "10k 1%", "EN active-high pull-up to 5V_OTG_RAW", 425, 440, 90)
    s.add_comp("R0303", "C25803", "100k 1%", "#FAULT open-drain pull-up to 5V_OTG_LIM", 740, 440, 90)

    p_in = s.add_port("P_5V_RAW", "IN", "5V_OTG_RAW", 220, 490, 180)
    p_out = s.add_port("P_5V_LIM", "OUT", "5V_OTG_LIM", 840, 490, 0)

    s.wire("5V_OTG_RAW", [p_in, [380, 490], [425, 490], "U0301.1"])
    s.wire_orth("5V_OTG_RAW", "N_C0301.1", [380, 490], horiz_first=False)
    s.wire_orth("5V_OTG_RAW", "R0302.1", [425, 490], horiz_first=False)
    s.wire("OTG_EFUSE_EN", ["R0302.2", [425, 410], [445, 410], [445, 470], "U0301.3"])

    s.wire("5V_OTG_LIM", ["U0301.6", [680, 490], [740, 490], p_out])
    s.wire_orth("5V_OTG_LIM", "N_C0302.1", [680, 490], horiz_first=False)
    s.wire_orth("5V_OTG_LIM", "R0303.1", [740, 490], horiz_first=False)

    s.wire("OTG_EFUSE_ILIM", ["U0301.5", [620, 480], "R0301.1"])
    s.wire("OTG_EFUSE_FAULT", ["U0301.4", [595, 470], [595, 360], [740, 360], "R0303.2"])

    s.wire("GND_OTG", ["U0301.2", [455, 480], [455, 340], [380, 340]])
    s.wire_orth("GND_OTG", "N_C0301.2", [380, 340], horiz_first=False)
    s.wire("GND_OTG", [[455, 340], [620, 340], [680, 340]])
    s.wire_orth("GND_OTG", "R0301.2", [620, 340], horiz_first=False)
    s.wire_orth("GND_OTG", "N_C0302.2", [680, 340], horiz_first=False)
    s.add_gnd("GND_OTG", "N_C0301.2", dy=-60)

    s.add_note(110, 260, "HOST DOMAIN (GND_OTG): TPS2553DDBVR soft-start prevents Android OTG VBUS brownout on plug-in.", "#225522", 8, True)
    return s.save()


def build_s01():
    """#14 (Tier B): S01_USB_OTG_16P — UC09-0B16F00P11 (C36936538) + 5.1k CCx2 + N_NT0101"""
    s = SheetBuilder(
        1, "S01", "S01_USB_OTG_16P",
        "USB Type-C OTG Receptacle (16P)",
        "UC09-0B16F00P11 (C36936538): 5.1kOhm x2 CC pulldowns + N_NT0101 (0.50->0.30mm VBUS pad match)",
        "J0101", "C36936538", "UC09-0B16F00P11", "#14 / Tier B"
    )
    # J0101 at (440, 480):
    # Left x=380: A1(GND)=540, A4(VBUS)=510, A5(CC1)=500, A6(Dp1)=490, A7(Dn1)=480, A8(SBU1)=470, A9(VBUS)=460, A12(GND)=430
    # Right x=500: B12(GND)=540, B9(VBUS)=510, B8(SBU2)=500, B7(Dn2)=490, B6(Dp2)=480, B5(CC2)=470, B4(VBUS)=460, B1(GND)=430
    # Shell: 17=(420,400), 18=(460,400), 19=(460,570), 20=(420,570)
    s.add_comp("J0101", "C36936538", "UC09-0B16F00P11", "[PARENT] USB Type-C 16P Receptacle (Android OTG)", 440, 480, 0)
    s.add_comp("R0101", "C23186", "5.1k 1%", "USB-C CC1 5.1k pull-down (UFP/OTG)", 280, 460, 90)
    s.add_comp("R0102", "C23186", "5.1k 1%", "USB-C CC2 5.1k pull-down (UFP/OTG)", 600, 430, 90)
    s.add_comp("N_NT0101", None, "ADX_RED_150_030", "5V_OTG_RAW (0.50mm) -> USB_VBUS_PIN (0.30mm) Reducer Pad", 700, 610, 180, reducer_device="ADX_RED_150_030", add_into_bom=False)

    p_5v = s.add_port("P_5V_RAW", "OUT", "5V_OTG_RAW", 840, 610, 0)
    p_dp = s.add_port("P_OTG_DP", "BI", "USB_OTG_DP", 840, 520, 0)
    p_dm = s.add_port("P_OTG_DM", "BI", "USB_OTG_DM", 840, 490, 0)

    # VBUS tie (A4, A9, B4, B9) -> USB_VBUS_PIN -> N_NT0101.2 -> N_NT0101.1 -> 5V_OTG_RAW
    s.wire("USB_VBUS_PIN", ["J0101.A4", [340, 510], [340, 460], "J0101.A9"])
    s.wire("USB_VBUS_PIN", [[340, 510], [340, 610], [540, 610], "N_NT0101.2"])
    s.wire("USB_VBUS_PIN", ["J0101.B9", [540, 510], [540, 610]])
    s.wire("USB_VBUS_PIN", ["J0101.B4", [560, 460], [560, 510], [540, 510]])
    s.wire("5V_OTG_RAW", ["N_NT0101.1", p_5v])

    # CC1 / CC2
    s.wire("USB_CC1", ["J0101.A5", [280, 500], "R0101.1"])
    s.add_gnd("GND_OTG", "R0101.2", dy=-35, tag="F_GND_CC1")
    s.wire("USB_CC2", ["J0101.B5", [600, 470], "R0102.1"])
    s.add_gnd("GND_OTG", "R0102.2", dy=-35, tag="F_GND_CC2")

    # D+ (A6, B6) & D- (A7, B7)
    s.wire("USB_OTG_DP", ["J0101.A6", [320, 490], [320, 640], [650, 640], [650, 520], p_dp])
    s.wire("USB_OTG_DP", ["J0101.B6", [650, 480], [650, 520]])
    s.wire("USB_OTG_DM", ["J0101.A7", [300, 480], [300, 660], [760, 660], [760, 490], p_dm])
    s.wire("USB_OTG_DM", ["J0101.B7", [760, 490]])

    # GND pins (A1, A12, B1, B12, Shell 17..20)
    s.wire("GND_OTG", ["J0101.A1", [360, 540], [360, 580], [420, 580], "J0101.20"])
    s.wire("GND_OTG", [[420, 580], [460, 580], "J0101.19"])
    s.wire("GND_OTG", [[460, 580], [520, 580], [520, 540], "J0101.B12"])
    s.add_gnd("GND_OTG", "J0101.A1", dx=-20, dy=45, tag="F_GND_TOP")

    s.wire("GND_OTG", ["J0101.A12", [360, 430], [360, 380], [420, 380], "J0101.17"])
    s.wire("GND_OTG", [[420, 380], [460, 380], "J0101.18"])
    s.wire("GND_OTG", [[460, 380], [520, 380], [520, 430], "J0101.B1"])
    s.add_gnd("GND_OTG", "J0101.17", dy=-45, tag="F_GND_BOT")

    s.add_nc("J0101", "A8", "SBU1 unused in USB 2.0 Full-Speed OTG")
    s.add_nc("J0101", "B8", "SBU2 unused in USB 2.0 Full-Speed OTG")
    return s.save()


def build_s09():
    """#15 (Tier B): S09_XTAL_12MHZ — X322512MSB4SI (C9002) + 18pF x2 + 1k Damping"""
    s = SheetBuilder(
        9, "S09", "S09_XTAL_12MHZ",
        "12.000 MHz System Crystal Oscillator",
        "X322512MSB4SI (C9002, Basic) + 18pF C0G x2 + 1kOhm XOUT series damping (RP235x hardware design guide)",
        "Y0901", "C9002", "X322512MSB4SI", "#15 / Tier B"
    )
    # C9002 at (500, 480): Pin1(OSC1)=470,470; Pin2(GND)=530,470; Pin3(OSC2)=530,490; Pin4(GND)=470,490
    s.add_comp("Y0901", "C9002", "12.000MHz", "[PARENT] 12MHz +-10ppm 20pF SMD3225 Crystal", 500, 480, 0)
    s.add_comp("N_C0901", "C1647", "18pF 50V C0G", "Crystal load capacitor (XIN)", 380, 430, 90)
    s.add_comp("N_C0902", "C1647", "18pF 50V C0G", "Crystal load capacitor (XOUT)", 620, 430, 90)
    s.add_comp("R0901", "C21190", "1k 1%", "RP235x XOUT series damping resistor", 700, 490, 0)

    p_xin = s.add_port("P_XIN", "OUT", "XTAL_XIN", 240, 470, 180)
    p_xout = s.add_port("P_XOUT", "IN", "XTAL_XOUT", 820, 490, 0)

    s.wire("XTAL_XIN", [p_xin, [380, 470], "Y0901.1"])
    s.wire_orth("XTAL_XIN", "N_C0901.1", [380, 470], horiz_first=False)

    s.wire("XTAL_XOUT_RAW", ["Y0901.3", [620, 490], "R0901.1"])
    s.wire_orth("XTAL_XOUT_RAW", "N_C0902.1", [620, 490], horiz_first=False)
    s.wire("XTAL_XOUT", ["R0901.2", p_xout])

    s.add_gnd("GND_ISO", "Y0901.4", dx=-30, dy=20, tag="F_GND_Y4")
    s.add_gnd("GND_ISO", "Y0901.2", dx=30, dy=-20, tag="F_GND_Y2")
    s.wire("GND_ISO", ["N_C0901.2", [380, 380], [620, 380], "N_C0902.2"])
    s.add_gnd("GND_ISO", "N_C0901.2", dy=-45, tag="F_GND_CAPS")
    return s.save()


def build_s13():
    """#16 (Tier B): S13_CLAMP_VDIV_NEG — BAV199 -1.3V Anti-Parallel Clamp (Symmetric to S12)"""
    s = SheetBuilder(
        13, "S13", "S13_CLAMP_VDIV_NEG",
        "V_DIV Negative -1.3V Series Clamp",
        "BAV199 (C40919) anti-parallel to S12 D1201: Pin1(A1)=GND_ISO, Pin2(K2)=V_DIV, Pin3=NC -> clamps at -1.3V (no -0.6V clip)",
        "D1301", "C40919", "BAV199,215", "#16 / Tier B"
    )
    # BAV199 at (500, 480) rot=90: Pin1(A1)=(510,430) BOT (GND_ISO), Pin2(K2)=(510,530) TOP (V_DIV), Pin3=(475,480) NC
    s.add_comp("D1301", "C40919", "BAV199,215", "[PARENT] -1.3V series clamp (Pin1=A1->GND_ISO, Pin2=K2->V_DIV, Pin3=NC)", 500, 480, 90)
    s.add_comp("TP1301", "C5199798", "TP_VDIV", "V_DIV debug test pad", 640, 560, 0)

    p_vdiv = s.add_port("P_VDIV", "BI", "V_DIV", 340, 560, 180)
    s.wire("V_DIV", [p_vdiv, [510, 560], [640, 560], "TP1301.1"])
    s.wire("V_DIV", [[510, 560], "D1301.2"])
    s.add_gnd("GND_ISO", "D1301.1", dy=-40)

    s.add_nc("D1301", "3", "BAV199 internal series midpoint (2 diodes in series = -1.3V clamp)")
    return s.save()


# ==============================================================================
# TIER C (#17..#18)
# ==============================================================================

def build_s02():
    """#17 (Tier C): S02_USB_ESD — USBLC6-2SC6 (C2827654)"""
    s = SheetBuilder(
        2, "S02", "S02_USB_ESD",
        "Host USB-C ESD Protection",
        "USBLC6-2SC6 (C2827654): Low-capacitance ESD protection on USB_OTG_DP/DM & 5V_OTG_RAW (GND_OTG)",
        "U0201", "C2827654", "USBLC6-2SC6", "#17 / Tier C"
    )
    # USBLC6 at (500, 480): Pin1(IO1)=460,490; Pin2(GND)=460,480; Pin3(IO2)=460,470; Pin4(IO2)=540,470; Pin5(VBUS)=540,480; Pin6(IO1)=540,490
    s.add_comp("U0201", "C2827654", "USBLC6-2SC6", "[PARENT] Ultra-Low-Cap USB 2.0 ESD Suppressor (SOT-23-6)", 500, 480, 0)
    s.add_comp("N_C0201", "C14663", "100nF 50V", "VBUS ESD clamp HF bypass", 620, 440, 90)

    p_dp = s.add_port("P_OTG_DP", "BI", "USB_OTG_DP", 300, 510, 180)
    p_dm = s.add_port("P_OTG_DM", "BI", "USB_OTG_DM", 300, 450, 180)
    p_5v = s.add_port("P_5V_RAW", "IN", "5V_OTG_RAW", 740, 480, 0)

    s.wire("USB_OTG_DP", [p_dp, [420, 510], [420, 490], "U0201.1"])
    s.wire("USB_OTG_DP", [[420, 510], [580, 510], [580, 490], "U0201.6"])
    s.wire("USB_OTG_DM", [p_dm, [420, 450], [420, 470], "U0201.3"])
    s.wire("USB_OTG_DM", [[420, 450], [580, 450], [580, 470], "U0201.4"])

    s.wire("5V_OTG_RAW", ["U0201.5", [620, 480], p_5v])
    s.wire_orth("5V_OTG_RAW", "N_C0201.1", [620, 480], horiz_first=False)

    s.add_gnd("GND_OTG", "U0201.2", dx=-30, dy=-80, tag="F_GND_U02")
    s.add_gnd("GND_OTG", "N_C0201.2", dy=-35, tag="F_GND_C02")
    return s.save()


def build_s10():
    """#18 (Tier C): S10_SW_BOOTSEL — TS-1187A-B-A-B (C318884) Internal BOOTSEL Switch"""
    s = SheetBuilder(
        10, "S10", "S10_SW_BOOTSEL",
        "Internal BOOTSEL Tact Switch",
        "TS-1187A-B-A-B (C318884, internal PCB only) + 1kOhm series protection resistor to QSPI_SS_N",
        "SW1001", "C318884", "TS-1187A-B-A-B", "#18 / Tier C"
    )
    # C318884 at (520, 480): Pin1(A)=500,490; Pin2(B)=540,490; Pin3(C)=500,460; Pin4(D)=540,460
    # Internal tactile switch: 1-2 paired, 3-4 paired, closes (1,2) to (3,4) when pressed
    s.add_comp("SW1001", "C318884", "BOOTSEL", "[PARENT] Internal PCB BOOTSEL Tact Switch (no enclosure hole)", 520, 480, 0)
    s.add_comp("R1001", "C21190", "1k 1%", "RP235x BOOTSEL 1kOhm series protection resistor", 380, 490, 0)

    p_qspi = s.add_port("P_QSPI_SS", "BI", "QSPI_SS_N", 240, 490, 180)
    s.wire("QSPI_SS_N", [p_qspi, "R1001.1"])
    s.wire("BOOTSEL_SW", ["R1001.2", "SW1001.1"])
    s.wire("GND_ISO", ["SW1001.3", [500, 430], [540, 430], "SW1001.4"])
    s.add_gnd("GND_ISO", "SW1001.3", dy=-55)
    s.add_nc("SW1001", "2", "Paired terminal of SW1001 Pin 1 (internally shorted to Pin 1)")
    return s.save()


BUILDERS = [
    # Tier S
    build_s05, build_s04, build_s08, build_s11, build_s14,
    # Tier A
    build_s06, build_s07, build_s12, build_s15, build_s16, build_s17, build_s18,
    # Tier B
    build_s03, build_s01, build_s09, build_s13,
    # Tier C
    build_s02, build_s10,
]


def main():
    for fn in BUILDERS:
        out = fn()
        print(f"Generated {out.relative_to(ROOT)}")
    print(f"\nGenerated all {len(BUILDERS)} ranked G2 sheets!")


if __name__ == "__main__":
    main()
