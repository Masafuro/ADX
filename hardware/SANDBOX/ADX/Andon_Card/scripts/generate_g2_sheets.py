#!/usr/bin/env python3
# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Deterministic G2 sheet.json generator for ADX Andon CARD (22 pages, 3M Parent + v1.3 Naming).
Reads exact SCH pin offsets directly from parts_db/parts.sqlite so every wire is 100% orthogonal,
5/10-grid aligned, Y >= 250, T-junction split, and verified by check_sheets_static.py.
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
    def __init__(self, idx, page_id, name, title, subtitle, parent_ref, parent_lcsc, parent_mpn):
        self.sheet = {
            "schema_version": "1.0",
            "project": "ADX Andon CARD (ANDON G2 / 3M Parent + Reducer Pad)",
            "pbp_meta": {
                "page_id": page_id,
                "parent_ref": parent_ref,
                "parent_lcsc_id": parent_lcsc,
                "parent_mpn": parent_mpn,
                "status": "Draft",
                "ref_convention": "pbp_naming_convention_v1.0",
                "revision": "v1.1",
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
                {"x": 110, "y": 765, "text": f"{name} — ADX Andon CARD (ANDON G2 / 3M Parent)", "size": 14, "color": "#113388", "bold": True},
                {"x": 110, "y": 742, "text": subtitle, "size": 9, "color": "#2255AA", "bold": True},
            ],
        }
        self.pts = {}

    def add_comp(self, ref, lcsc_id, value, role, x, y, rot=0, mirror=False, assertions=None, reducer_device=None):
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
            c["add_into_bom"] = True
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
        # EasyEDA NetPort pin/text orientation:
        #   OUT / BI: rot=0 puts pin on LEFT & text on RIGHT (good for right-side ports); rot=180 puts text on LEFT.
        #   IN      : rot=0 puts pin on RIGHT & text on LEFT (good for left-side ports); rot=180 puts text on RIGHT!
        # Caller passes rot=0 for right-side port (text pointing right) and rot=180 for left-side port (text pointing left).
        eff_rot = rot
        if pdir == "IN":
            eff_rot = (rot + 180) % 360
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
        """Connect two endpoints orthogonally with 1 bend if needed."""
        xa, ya = self.pt(ep_a) if isinstance(ep_a, str) else tuple(ep_a)
        xb, yb = self.pt(ep_b) if isinstance(ep_b, str) else tuple(ep_b)
        if xa == xb or ya == yb:
            self.wire(net, [ep_a, ep_b])
        elif horiz_first:
            self.wire(net, [ep_a, [xb, ya], ep_b])
        else:
            self.wire(net, [ep_a, [xa, yb], ep_b])

    def add_gnd_drop(self, ep, dy=-30, dx=0, tag=None):
        x, y = self.pt(ep)
        fx, fy = x + dx, y + dy
        fid = tag or f"F_GND_{ep.replace('.', '_')}"
        self.add_flag(fid, "Ground", "GND", fx, fy, 0)
        self.wire_orth("GND", ep, f"FLAG:{fid}", horiz_first=True)

    def add_pwr_up(self, net, ep, dy=35, dx=0, tag=None):
        x, y = self.pt(ep)
        fx, fy = x + dx, y + dy
        fid = tag or f"F_{net}_{ep.replace('.', '_')}"
        self.add_flag(fid, "Power", net, fx, fy, 0)
        self.wire_orth(net, ep, f"FLAG:{fid}", horiz_first=False)

    def add_bus_t(self, net, y_bus, x_pts, taps):
        """Draw horizontal bus at y_bus split cleanly at every tap X coordinate."""
        xs = sorted(set(round(x, 2) for x in x_pts))
        for i in range(len(xs) - 1):
            self.wire(net, [[xs[i], y_bus], [xs[i + 1], y_bus]])
        for ep in taps:
            px, py = self.pt(ep)
            if py == y_bus:
                self.conn(net, ep)
            else:
                self.wire(net, [[px, y_bus], ep])

    def finalize_split_t(self):
        """Auto-split any collinear same-net wire segments at T-junction endpoints."""
        # Resolve each wire into raw segments, then split segments at all same-net vertices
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

        # Collect all endpoints per net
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
            if a[0] == b[0]:
                pts_on.sort(key=lambda t: t[1])
            else:
                pts_on.sort(key=lambda t: t[0])
            for i in range(len(pts_on) - 1):
                u, v = pts_on[i], pts_on[i + 1]
                key = (net, min(u, v), max(u, v))
                if key in seen_segs:
                    continue
                seen_segs.add(key)
                # Prefer endpoint name if a pin/flag/port of this net sits at u or v
                net_eps = set(self.sheet["connections"].get(net, []))
                def fmt(coord):
                    for cand in pt_to_ep.get(coord, []):
                        if cand in net_eps:
                            return cand
                    return [coord[0], coord[1]]
                split_wires.append({"net": net, "path": [fmt(u), fmt(v)]})
        self.sheet["wires"] = split_wires

    def save(self):
        self.finalize_split_t()
        out_dir = PAGES_DIR / self.sheet["page"]["name"]
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "sheet.json"
        out_path.write_text(json.dumps(self.sheet, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return out_path


def build_all():
    built = []

    # ------------------------------------------------------------------
    # S01: BUS IDC 20P (CN0101 + N_D0101 SMF12A + C0101 10uF)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        1, "S01", "S01_BUS_IDC20P",
        "S01: ADX-BUS v5.0 20P IDC HEADER — CN0101 (3M PARENT)",
        "C9039 2x10P IDC | P01-P11 (P06/P07 I2C NC) | VBUS (4.5~5.5V 2A) -> N_D0101 (SMF12A) + C0101 (10uF)",
        "CN0101", "C9039", "2.54-2*10PStraight Header"
    )
    s.sheet["pbp_meta"]["revision"] = "v2.1"
    s.add_comp("CN0101", "C9039", "ADX-BUS 20P", "[PARENT] ADX-BUS v5.0 20P Eject Header (3A/pin, -55~+105C)", 500, 485, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}, {"type": "above", "a": "1", "b": "19"}])
    # Odd pins (left, x=460): 1(530), 3(520), 5(510), 7(500), 9(490), 11(480), 13(470), 15(460), 17(450), 19(440)
    # Even pins (right, x=540): 2(530), 4(520), 6(510), 8(500), 10(490), 12(480), 14(470), 16(460), 18(450), 20(440)
    # Left GND pins 1, 3, 5, 11 -> vertical GND trunk at x=420 -> offset left to clear GND label from vertical wire
    for p in ["1", "3", "5", "11"]:
        px, py = s.pt(f"CN0101.{p}")
        s.wire("GND", [f"CN0101.{p}", [420, py]])
    s.wire("GND", [[420, 530], [420, 480]])
    s.add_flag("F_GND_LEFT", "Ground", "GND", 375, 535, 0)
    s.wire("GND", [[420, 530], [420, 555], [375, 555], "FLAG:F_GND_LEFT"])
    # Right GND pin 16 -> short drop
    s.add_flag("F_GND_P16", "Ground", "GND", 600, 460, 0)
    s.wire("GND", ["CN0101.16", "FLAG:F_GND_P16"])

    # Left signal ports (rot=180 so pin points right toward CN0101)
    left_sigs = [
        ("7", "P_ADX_P04_BMC_CTRL", "OUT", "ADX_P04_BMC_CTRL", 310, 500),
        ("13", "P_ADX_P09_SPI_MOSI", "OUT", "ADX_P09_SPI_MOSI", 310, 470),
        ("15", "P_ADX_P11_SPI_SCK", "OUT", "ADX_P11_SPI_SCK", 310, 460),
    ]
    for pnum, pid, pdir, net, px, py in left_sigs:
        s.add_port(pid, pdir, net, px, py, 180)
        s.wire(net, [f"PORT:{pid}", f"CN0101.{pnum}"])

    # Right signal ports (rot=0 so pin points left toward CN0101)
    right_sigs = [
        ("2", "P_ADX_P01_EXT_SW", "IN", "ADX_P01_EXT_SW", 720, 530),
        ("4", "P_ADX_P02_BUZZER", "OUT", "ADX_P02_BUZZER", 720, 520),
        ("6", "P_ADX_P03_LED_DATA", "OUT", "ADX_P03_LED_DATA", 720, 510),
        ("8", "P_ADX_P05_W5500_RST", "OUT", "ADX_P05_W5500_RST", 720, 500),
        ("12", "P_ADX_P08_W5500_CS", "OUT", "ADX_P08_W5500_CS", 720, 480),
        ("14", "P_ADX_P10_SPI_MISO", "IN", "ADX_P10_SPI_MISO", 720, 470),
    ]
    for pnum, pid, pdir, net, px, py in right_sigs:
        s.add_port(pid, pdir, net, px, py, 0)
        s.wire(net, [f"CN0101.{pnum}", f"PORT:{pid}"])

    # Intentional NC: P06 (Pin 9) & P07 (Pin 10) reserved for I2C expansion
    s.add_nc("CN0101", "9", "ADX_P06 (I2C_SCL) intentionally unconnected per G0 decision #5 (I2C expansion reserve).")
    s.add_nc("CN0101", "10", "ADX_P07 (I2C_SDA) intentionally unconnected per G0 decision #5 (I2C expansion reserve).")

    # VBUS cluster (Pins 17, 19 on left x=460; Pins 18, 20 on right x=540) -> horizontal trunk at y=365 (clear of CN0101 attrs)
    s.wire("VBUS", ["CN0101.17", [430, 450], [430, 365]])
    s.wire("VBUS", ["CN0101.19", [430, 440]])
    s.wire("VBUS", ["CN0101.18", [570, 450], [570, 365]])
    s.wire("VBUS", ["CN0101.20", [570, 440]])
    s.wire("VBUS", [[430, 365], [780, 365]])
    s.add_comp("N_D0101", "C178259", "SMF12A", "[NEAR] VBUS 12V 200W Unidirectional TVS (Pin1=K->VBUS, Pin2=A->GND)", 640, 320, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("C0101", "C15850", "10uF 25V X5R", "VBUS bulk decoupling MLCC (0805 Basic, pad 1.349mm >= 1.20mm)", 720, 320, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("VBUS", [[640, 365], "N_D0101.1"])
    s.wire("VBUS", [[720, 365], "C0101.1"])
    s.add_flag("F_VBUS_BUS", "Power", "VBUS", 780, 395, 0)
    s.wire("VBUS", [[780, 365], "FLAG:F_VBUS_BUS"])
    s.add_gnd_drop("N_D0101.2", -25)
    s.add_gnd_drop("C0101.2", -25)
    s.add_note(150, 260, "ADX-BUS v5.0: Pin 16 GND barrier wall, Pins 17-20 VBUS (4.5~5.5V, 2A). SMF12A (Vc=19.9V) coordinates w/ 30V Buck (S02) & 45V LED LDO (S16). P06/P07 NC.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S02: BUCK TPS54202DDCR (5V -> 3.305V 2A PoL + NT0201)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        2, "S02", "S02_BUCK_TPS54202",
        "S02: LOCAL 3.3V PoL BUCK — U0201 TPS54202DDCR (3M PARENT + NT0201)",
        "VBUS -> NT0201 (1.50->0.40mm) -> TPS54202 (28V 2A 500kHz) -> 10uH + 22uFx2 + 100k/22k (3.305V +0.15%) + 56pF -> 3V3",
        "U0201", "C191884", "TPS54202DDCR"
    )
    # U0201 pins at rot=0: 1(GND)=-50,+10; 2(SW)=-50,0; 3(VIN)=-50,-10; 4(FB)=+50,-10; 5(EN)=+50,0; 6(BOOT)=+50,+10
    s.add_comp("NT0201", None, "1.50->0.40mm", "[REDUCER PAD] VBUS (POWER_2A) -> VBUS_BUCK_IN (POWER_3V3 0.40mm)", 250, 470, 0,
               reducer_device="ADX_RED_150_040", assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("N_C0201", "C15850", "10uF 25V X5R", "[NEAR] Buck VIN bulk input MLCC (0805 Basic)", 340, 425, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0202", "C14663", "100nF 50V X7R", "[NEAR] Buck VIN HF bypass MLCC (0603 Basic)", 400, 425, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("U0201", "C191884", "TPS54202DDCR", "[PARENT] TI 28V 2A 500kHz Sync Buck (Vref=0.596V, internal EN PU)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "4", "b": "3"}])
    # Mirror or route SW nicely: U0201.2 (SW) is at (470, 480), U0201.6 (BOOT) is at (570, 490)
    # Place N_C0203 (BOOT cap 100nF) horizontally above U0201 at (520, 560) rot=0 -> Pin1(500,560) to SW, Pin2(540,560) to BOOT
    s.add_comp("N_C0203", "C14663", "100nF 50V X7R", "[NEAR] Buck BOOT-SW bootstrap MLCC (0603 Basic)", 520, 570, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    # Place N_L0201 (10uH) at (650, 535) rot=0 -> Pin1(630,535) = BUCK_SW, Pin2(670,535) = 3V3
    s.add_comp("N_L0201", "C98364", "10uH 2A/3.5A", "[NEAR] Buck shielded power inductor (WPN4020H100MT, TI Table 2)", 650, 535, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    # Output caps on 3V3 bus at y=535
    s.add_comp("N_C0204", "C45783", "22uF 25V X5R", "[NEAR] Buck VOUT bulk MLCC #1 (0805 Basic, 44uF total per TI Table 2)", 740, 485, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0205", "C45783", "22uF 25V X5R", "[NEAR] Buck VOUT bulk MLCC #2 (0805 Basic)", 800, 485, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0206", "C14663", "100nF 50V X7R", "[NEAR] Buck VOUT HF bypass MLCC (0603 Basic)", 860, 485, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    # Feedback divider R0201 (100k) + N_C0207 (56pF) parallel, R0202 (22k) to GND
    s.add_comp("R0201", "C25803", "100k 1%", "Buck FB top resistor (0603 Basic, TI Table 2)", 920, 485, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0207", "C1676", "56pF C0G", "[NEAR] Buck FB feedforward cap Cff across R0201 (TI Table 2)", 980, 485, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("R0202", "C31850", "22k 1%", "Buck FB bottom resistor (0603 Basic -> Vout=3.305V, +0.15%)", 920, 395, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])

    # VBUS -> NT0201.1
    s.add_pwr_up("VBUS", "NT0201.1", dy=45, dx=-35)
    # VBUS_BUCK_IN: NT0201.2(270,470) -> N_C0201.1(340,445), N_C0202.1(400,445), U0201.3(470,470)
    s.wire("VBUS_BUCK_IN", ["NT0201.2", [470, 470]])
    s.wire("VBUS_BUCK_IN", [[340, 470], "N_C0201.1"])
    s.wire("VBUS_BUCK_IN", [[400, 470], "N_C0202.1"])
    s.conn("VBUS_BUCK_IN", "U0201.3")
    # U0201.1 GND (470,490) -> left x=425 -> up to y=505? Put clean GND flag at (425, 490) rotated/dropped nicely away from SW
    s.add_flag("F_GND_U0201", "Ground", "GND", 425, 510, 0)
    s.wire("GND", ["U0201.1", [425, 490], "FLAG:F_GND_U0201"])
    s.add_gnd_drop("N_C0201.2", -35)
    s.add_gnd_drop("N_C0202.2", -35)
    # BUCK_SW: U0201.2(470,480) -> left x=450 -> up y=535 -> right to N_L0201.1(630,535), tap at x=500 up to N_C0203.1(500,570)
    s.wire("BUCK_SW", ["U0201.2", [450, 480], [450, 535], "N_L0201.1"])
    s.wire("BUCK_SW", [[500, 535], "N_C0203.1"])
    # BUCK_BOOT: U0201.6(570,490) -> right x=590 -> up y=570 -> left to N_C0203.2(540,570)
    s.wire("BUCK_BOOT", ["U0201.6", [590, 490], [590, 570], "N_C0203.2"])
    # U0201.5 EN intentional NC
    s.add_nc("U0201", "5", "TPS54202 EN pin has internal pull-up current source; float to auto-enable per TI SLVSD26A Sec 7.3.4.")
    # 3V3 bus at y=535 from N_L0201.2(670,535) to x=1040
    s.wire("3V3", ["N_L0201.2", [1040, 535]])
    for ref in ["N_C0204", "N_C0205", "N_C0206", "R0201", "N_C0207"]:
        rx, _ = s.pt(f"{ref}.1")
        s.wire("3V3", [[rx, 535], f"{ref}.1"])
    s.add_flag("F_3V3_OUT", "Power", "3V3", 1040, 570, 0)
    s.wire("3V3", [[1040, 535], "FLAG:F_3V3_OUT"])
    # Output cap GNDs
    for ref in ["N_C0204", "N_C0205", "N_C0206"]:
        s.add_gnd_drop(f"{ref}.2", -35)
    # BUCK_FB: U0201.4(570,470) -> down to y=435 -> right to x=980 -> up to R0201.2(920,465), N_C0207.2(980,465), down to R0202.1(920,415)
    s.wire("BUCK_FB", ["U0201.4", [610, 470], [610, 435], [980, 435], "N_C0207.2"])
    s.wire("BUCK_FB", [[920, 435], "R0201.2"])
    s.wire("BUCK_FB", [[920, 435], "R0202.1"])
    s.add_gnd_drop("R0202.2", -35)
    s.add_note(150, 290, "TI SLVSD26A Table 2 (3.3V): L=10uH, Cout=44uF (22uFx2), Rtop=100k, Rbot=22k (Vout=0.596*(1+100/22)=3.305V), Cff=56pF.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S03: ETHERNET W5500 (U0301 + FB0301 + N_NT0301/02 + passives)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        3, "S03", "S03_ETH_W5500",
        "S03: ETHERNET CONTROLLER — U0301 W5500 (3M PARENT + N_NT0301 / N_NT0302)",
        "W5500 LQFP-48 | 3V3 -> FB0301 -> 3V3_AVDD -> N_NT0302 -> AVDD | 3V3 -> N_NT0301 -> VDD | EXRES1=12.4k | TOCAP=4.7uF | 1V2O=10nF",
        "U0301", "C32843", "W5500"
    )
    # U0301 at (560, 485): left pins x=495 (y=600 down to 370), right pins x=625 (y=370 up to 600)
    s.add_comp("U0301", "C32843", "W5500", "[PARENT] WIZnet Hardwired TCP/IP Ethernet Controller (LQFP-48, -40~+85C)", 560, 485, 0,
               assertions=[{"type": "above", "a": "1", "b": "24"}, {"type": "right_of", "a": "48", "b": "1"}])
    # Intentional NC pins (14 pins per W5500 Datasheet v1.1.0)
    nc_reasons = {
        "7": "W5500 Pin 7 (DNC): Do Not Connect per Datasheet Table 2.",
        "12": "W5500 Pin 12 (NC): Internally not connected.",
        "13": "W5500 Pin 13 (NC): Internally not connected.",
        "18": "W5500 Pin 18 (VBG): Bandgap output 1.2V; MUST be left floating per Datasheet Table 2.",
        "24": "W5500 Pin 24 (SPDLED): Unused status LED output.",
        "26": "W5500 Pin 26 (DUPLED): Unused status LED output.",
        "36": "W5500 Pin 36 (INTn): Polling mode per G0 decision #5 (P06/P07 kept free for I2C).",
        "38": "W5500 Pin 38 (RSVD): Internal pull-down, leave NC per Datasheet Table 2.",
        "39": "W5500 Pin 39 (RSVD): Internal pull-down, leave NC per Datasheet Table 2.",
        "40": "W5500 Pin 40 (RSVD): Internal pull-down, leave NC per Datasheet Table 2.",
        "41": "W5500 Pin 41 (RSVD): Internal pull-down, leave NC per Datasheet Table 2.",
        "42": "W5500 Pin 42 (RSVD): Internal pull-down, leave NC per Datasheet Table 2.",
        "46": "W5500 Pin 46 (NC): Internally not connected.",
        "47": "W5500 Pin 47 (NC): Internally not connected.",
    }
    for pnum, reason in nc_reasons.items():
        s.add_nc("U0301", pnum, reason)

    # Left side ETH diff ports (rot=180)
    for pnum, pid, pdir, net in [
        ("1", "P_ETH_TXN", "OUT", "ETH_TXN"),
        ("2", "P_ETH_TXP", "OUT", "ETH_TXP"),
        ("5", "P_ETH_RXN", "IN", "ETH_RXN"),
        ("6", "P_ETH_RXP", "IN", "ETH_RXP"),
    ]:
        _, py = s.pt(f"U0301.{pnum}")
        s.add_port(pid, pdir, net, 330, py, 180)
        s.wire(net, [f"PORT:{pid}", f"U0301.{pnum}"])

    # Left side AGND + Pin 23 RSVD (MUST tie to GND): vertical trunk at x=450
    for pnum in ["3", "9", "14", "16", "19", "23"]:
        _, py = s.pt(f"U0301.{pnum}")
        s.wire("GND", [[450, py], f"U0301.{pnum}"])
    s.wire("GND", [[450, 580], [450, 380]])
    s.add_flag("F_GND_AGND_L", "Ground", "GND", 450, 340, 0)
    s.wire("GND", [[450, 380], "FLAG:F_GND_AGND_L"])

    # Left side AVDD pins (4, 8, 11, 15, 17, 21) -> vertical trunk at x=430 -> up to y=665 -> N_NT0302
    for pnum in ["4", "8", "11", "15", "17", "21"]:
        _, py = s.pt(f"U0301.{pnum}")
        s.wire("3V3_W5500_AVDD", [[430, py], f"U0301.{pnum}"])
    s.wire("3V3_W5500_AVDD", [[430, 400], [430, 665]])

    # Power filter chain at top (y=665): 3V3 -> FB0301 -> 3V3_AVDD (+ C0301 10uF) -> N_NT0302 -> 3V3_W5500_AVDD (+ N_C0302..05)
    s.add_comp("FB0301", "C74333", "220R@100MHz 1.4A", "W5500 AVDD ferrite bead filter (PZ1608U221-1R4TF)", 200, 665, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_pwr_up("3V3", "FB0301.1", dy=35, dx=-30, tag="F_3V3_FB")
    s.add_comp("C0301", "C15850", "10uF 25V X5R", "W5500 3V3_AVDD bulk MLCC (0805 Basic)", 260, 625, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_NT0302", None, "0.40->0.20mm", "[NEAR] 3V3_AVDD (0.40mm) -> 3V3_W5500_AVDD (0.20mm for 0.269mm LQFP pins)", 330, 665, 0,
               reducer_device="ADX_RED_040_020", assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.wire("3V3_AVDD", ["FB0301.2", "N_NT0302.1"])
    s.wire("3V3_AVDD", [[260, 665], "C0301.1"])
    s.add_flag("F_3V3_AVDD_OUT", "Power", "3V3_AVDD", 260, 700, 0)
    s.wire("3V3_AVDD", [[260, 665], "FLAG:F_3V3_AVDD_OUT"])
    s.add_gnd_drop("C0301.2", -25)

    # AVDD bypass caps on 3V3_W5500_AVDD bus at y=665 (x=380..540 -> wait, let's place N_C0302..05 at x=470, 520, 570, 620? No, keep x=390..570 above U0301 y=665!)
    # Actually place N_C0302..05 at x=470, 515, 560, 605? Wait: y=665, cap center y=625 -> bottom pin at y=605, GND at y=580 (Wait: U0301 top pin is y=600! Too close!).
    # Put power rail higher at y=700, caps at y=660 (bottom pin 640, GND at 625) — plenty of clearance above U0301 y=600!
    # Let's adjust FB0301/N_NT0302 y to 700, C0301 y=660, and move note subtitle slightly? Subtitle is at y=742, flags at 725 -> clean!
    # Wait, even cleaner: place AVDD bypass caps horizontally left of U0301 at x=160, 210, 260, 310 on a dedicated rail at y=460?
    # No! Let's check vertical room: U0301 top pin is at y=600 (485+115), bottom pin at y=370 (485-115).
    # If U0301 is centered at y=465: top pin=580, bottom pin=350! Then y=685 bus has 105 units above U0301! Super spacious!
    s.sheet["components"][-4]["y"] = 465  # rebuild cleanly below instead of patching!
    # Re-create S03 cleanly with U0301 at (550, 465)
    s = SheetBuilder(
        3, "S03", "S03_ETH_W5500",
        "S03: ETHERNET CONTROLLER — U0301 W5500 (3M PARENT + N_NT0301 / N_NT0302)",
        "W5500 LQFP-48 | 3V3->FB0301->3V3_AVDD->N_NT0302->AVDD | 3V3->N_NT0301->VDD | EXRES1=12.4k | TOCAP=4.7uF | 1V2O=10nF",
        "U0301", "C32843", "W5500"
    )
    s.add_comp("U0301", "C32843", "W5500", "[PARENT] WIZnet Hardwired TCP/IP Ethernet Controller (LQFP-48, -40~+85C)", 550, 465, 0,
               assertions=[{"type": "above", "a": "1", "b": "24"}, {"type": "right_of", "a": "48", "b": "1"}])
    for pnum, reason in nc_reasons.items():
        s.add_nc("U0301", pnum, reason)
    # Left pins x=485, y=580 (Pin 1) down to 350 (Pin 24). Right pins x=615, y=350 (Pin 25) up to 580 (Pin 48).
    # ETH diff ports on left at x=215 (clear of C0301 GND flag at x=285)
    for pnum, pid, pdir, net in [
        ("1", "P_ETH_TXN", "OUT", "ETH_TXN"),
        ("2", "P_ETH_TXP", "OUT", "ETH_TXP"),
        ("5", "P_ETH_RXN", "IN", "ETH_RXN"),
        ("6", "P_ETH_RXP", "IN", "ETH_RXP"),
    ]:
        _, py = s.pt(f"U0301.{pnum}")
        s.add_port(pid, pdir, net, 215, py, 180)
        s.wire(net, [f"PORT:{pid}", f"U0301.{pnum}"])

    # EXRES1 (Pin 10, y=490), TOCAP (Pin 20, y=390), 1V2O (Pin 22, y=370) -> components left of trunks
    # AGND trunk x=445 (Pins 3,9,14,16,19,23)
    for pnum in ["3", "9", "14", "16", "19", "23"]:
        _, py = s.pt(f"U0301.{pnum}")
        s.wire("GND", [[445, py], f"U0301.{pnum}"])
    s.wire("GND", [[445, 560], [445, 320]])
    s.add_flag("F_GND_AGND_L", "Ground", "GND", 445, 300, 0)
    s.wire("GND", [[445, 320], "FLAG:F_GND_AGND_L"])

    # AVDD trunk x=420 (Pins 4,8,11,15,17,21) -> up to y=695
    for pnum in ["4", "8", "11", "15", "17", "21"]:
        _, py = s.pt(f"U0301.{pnum}")
        s.wire("3V3_W5500_AVDD", [[420, py], f"U0301.{pnum}"])
    s.wire("3V3_W5500_AVDD", [[420, 380], [420, 695]])

    # EXRES1 (Pin 10, y=490) -> left to x=365 -> N_R0301 (12.4k 1%) vertically at (365, 455) rot=90
    s.add_comp("N_R0301", "C22865", "12.4k 1%", "[NEAR] W5500 EXRES1 (Pin10) analog bias resistor (12.4k 1% to AGND)", 365, 455, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("W5500_EXRES1", ["U0301.10", [365, 490], "N_R0301.1"])
    s.add_gnd_drop("N_R0301.2", -25)

    # TOCAP (Pin 20, y=390) -> left to x=305 -> N_C0307 (4.7uF) at (305, 355) rot=90
    s.add_comp("N_C0307", "C29823", "4.7uF 50V X7R", "[NEAR] W5500 TOCAP (Pin20) mandatory 4.7uF cap (1206 Basic)", 305, 355, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("W5500_TOCAP", ["U0301.20", [305, 390], "N_C0307.1"])
    s.add_gnd_drop("N_C0307.2", -25)

    # 1V2O (Pin 22, y=370) -> left to x=370 -> N_C0308 (10nF) at (370, 335) rot=90
    s.add_comp("N_C0308", "C57112", "10nF 50V X7R", "[NEAR] W5500 1V2O (Pin22) internal 1.2V LDO cap (0603 Basic)", 370, 335, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("W5500_1V2O", ["U0301.22", [370, 370], "N_C0308.1"])
    s.add_gnd_drop("N_C0308.2", -25)

    # Top AVDD filter chain at y=695 (generous clearance above U0301 top y=580)
    s.add_comp("FB0301", "C74333", "220R@100MHz 1.4A", "W5500 AVDD ferrite bead filter (PZ1608U221-1R4TF)", 200, 695, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_flag("F_3V3_FB", "Power", "3V3", 150, 720, 0)
    s.wire("3V3", ["FLAG:F_3V3_FB", [150, 695], "FB0301.1"])
    s.add_comp("C0301", "C15850", "10uF 25V X5R", "W5500 3V3_AVDD bulk MLCC (0805 Basic)", 285, 660, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_flag("F_3V3_AVDD_OUT", "Power", "3V3_AVDD", 285, 720, 0)
    s.add_comp("N_NT0302", None, "0.40->0.20mm", "[NEAR] 3V3_AVDD (0.40mm) -> 3V3_W5500_AVDD (0.20mm)", 355, 695, 0,
               reducer_device="ADX_RED_040_020", assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.wire("3V3_AVDD", ["FB0301.2", "N_NT0302.1"])
    s.wire("3V3_AVDD", [[285, 695], "C0301.1"])
    s.wire("3V3_AVDD", [[285, 695], "FLAG:F_3V3_AVDD_OUT"])
    s.add_gnd_drop("C0301.2", -20)

    # 3V3_W5500_AVDD bypass caps at y=695
    s.wire("3V3_W5500_AVDD", ["N_NT0302.2", [600, 695]])
    for ref, cid, val, cx in [
        ("N_C0302", "C14663", "100nF 50V X7R", 445),
        ("N_C0303", "C14663", "100nF 50V X7R", 495),
        ("N_C0304", "C14663", "100nF 50V X7R", 545),
        ("N_C0305", "C57112", "10nF 50V X7R", 600),
    ]:
        s.add_comp(ref, cid, val, f"[NEAR] W5500 AVDD HF bypass MLCC ({val})", cx, 660, 90,
                   assertions=[{"type": "above", "a": "1", "b": "2"}])
        s.wire("3V3_W5500_AVDD", [[cx, 695], f"{ref}.1"])
        s.add_gnd_drop(f"{ref}.2", -20)

    # Right side: Pin 48 AGND (615,580) -> GND
    s.add_flag("F_GND_P48", "Ground", "GND", 670, 580, 0)
    s.wire("GND", ["U0301.48", "FLAG:F_GND_P48"])

    # Pin 43,44,45 (PMODE2..0, y=530,540,550) -> vertical wire x=660 -> R0304 (10k) -> 3V3
    s.wire("W5500_PMODE_HI", ["U0301.43", [660, 530], [660, 550], "U0301.45"])
    s.wire("W5500_PMODE_HI", ["U0301.44", [660, 540]])
    s.add_comp("R0304", "C25804", "10k 1%", "W5500 PMODE[2:0]=111 (All-capable Auto-Negotiation) PU", 720, 575, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("W5500_PMODE_HI", [[660, 540], [720, 540], "R0304.2"])
    s.add_pwr_up("3V3", "R0304.1", dy=25)

    # Pin 37 RSTn (615, 470) -> R0303 (10k PU) + C0309 (100nF to GND placed above RST wire in open whitespace) + PORT:P_ADX_P05_W5500_RST
    s.add_comp("R0303", "C25804", "10k 1%", "W5500 RSTn pull-up (forms ~1ms POR RC with C0309 >= 500us)", 760, 505, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("C0309", "C14663", "100nF 50V X7R", "W5500 RSTn POR delay cap (0603 Basic)", 830, 505, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_ADX_P05_W5500_RST", "IN", "ADX_P05_W5500_RST", 865, 470, 0)
    s.wire("ADX_P05_W5500_RST", ["U0301.37", "PORT:P_ADX_P05_W5500_RST"])
    s.wire("ADX_P05_W5500_RST", [[760, 470], "R0303.2"])
    s.wire("ADX_P05_W5500_RST", [[830, 470], "C0309.2"])
    s.add_pwr_up("3V3", "R0303.1", dy=25, dx=0)
    s.add_flag("F_GND_C0309", "Ground", "GND", 830, 550, 180)
    s.wire("GND", ["C0309.1", "FLAG:F_GND_C0309"])

    # SPI pins 32..35 (y=420,430,440,450): MOSI/MISO/SCK at x=770, CS extended cleanly to x=1010 with R0302 at x=980 in open whitespace
    for pnum, pid, pdir, net in [
        ("35", "P_ADX_P09_SPI_MOSI", "IN", "ADX_P09_SPI_MOSI"),
        ("34", "P_ADX_P10_SPI_MISO", "OUT", "ADX_P10_SPI_MISO"),
        ("33", "P_ADX_P11_SPI_SCK", "IN", "ADX_P11_SPI_SCK"),
    ]:
        _, py = s.pt(f"U0301.{pnum}")
        s.add_port(pid, pdir, net, 770, py, 0)
        s.wire(net, [f"U0301.{pnum}", f"PORT:{pid}"])
    s.add_port("P_ADX_P08_W5500_CS", "IN", "ADX_P08_W5500_CS", 1010, 420, 0)
    s.wire("ADX_P08_W5500_CS", ["U0301.32", "PORT:P_ADX_P08_W5500_CS"])
    s.add_comp("R0302", "C25804", "10k 1%", "W5500 SCSn pull-up (keeps SPI bus deselected during boot)", 980, 455, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ADX_P08_W5500_CS", [[980, 420], "R0302.2"])
    s.add_pwr_up("3V3", "R0302.1", dy=20)

    # Crystal pins 31 (XO, y=410), 30 (XI, y=400) -> ports at x=770
    for pnum, pid, net in [("31", "P_W5500_XO", "W5500_XO"), ("30", "P_W5500_XI", "W5500_XI")]:
        _, py = s.pt(f"U0301.{pnum}")
        s.add_port(pid, "BI", net, 770, py, 0)
        s.wire(net, [f"U0301.{pnum}", f"PORT:{pid}"])

    # Pin 29 GND (615, 390)
    s.add_flag("F_GND_P29", "Ground", "GND", 680, 390, 0)
    s.wire("GND", ["U0301.29", "FLAG:F_GND_P29"])

    # Pin 28 VDD (615, 380) -> right to x=845 -> down to y=325 -> N_NT0301 + N_C0306 (100nF) -> 3V3
    s.add_comp("N_C0306", "C14663", "100nF 50V X7R", "[NEAR] W5500 digital VDD (Pin28) bypass MLCC (0603 Basic)", 795, 290, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_NT0301", None, "0.40->0.20mm", "[NEAR] 3V3 (0.40mm) -> 3V3_W5500_VDD (0.20mm for Pin28)", 865, 325, 180,
               reducer_device="ADX_RED_040_020", assertions=[{"type": "right_of", "a": "1", "b": "2"}])
    s.wire("3V3_W5500_VDD", ["U0301.28", [845, 380], "N_NT0301.2"])
    s.wire("3V3_W5500_VDD", [[845, 325], [795, 325], "N_C0306.1"])
    s.add_gnd_drop("N_C0306.2", -20)
    s.add_flag("F_3V3_VDD", "Power", "3V3", 925, 355, 0)
    s.wire("3V3", ["N_NT0301.1", [925, 325], "FLAG:F_3V3_VDD"])
    s.add_port("P_W5500_ACTLED", "OUT", "W5500_ACTLED", 740, 370, 0)
    s.wire("W5500_ACTLED", ["U0301.27", "PORT:P_W5500_ACTLED"])
    s.add_port("P_W5500_LINKLED", "OUT", "W5500_LINKLED", 740, 350, 0)
    s.wire("W5500_LINKLED", ["U0301.25", "PORT:P_W5500_LINKLED"])
    s.add_note(150, 235, "W5500 Datasheet v1.1.0: Pin 23 RSVD=GND (MANDATORY), Pin 18 VBG=FLOAT, Pin 20 TOCAP=4.7uF, Pin 22 1V2O=10nF, Pin 10 EXRES1=12.4k 1%.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S04: 25MHz CRYSTAL (Y0401 + N_R0401 1M + R0402 0R + N_C0401/02 18pF)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        4, "S04", "S04_XTAL_25MHZ",
        "S04: 25MHz CRYSTAL OSCILLATOR — Y0401 X322525MOB4SI (3M PARENT)",
        "C9006 25MHz 12pF +/-10ppm (-40~+85C, Basic) | W5500 Fig.3: R16=1M parallel, R17=0R series, C19/C20=18pF C0G",
        "Y0401", "C9006", "X322525MOB4SI"
    )
    # Y0401 at (520, 480) rot=0: 4(GND)=-30,+10 (490,490); 1(OSC1)=-30,-10 (490,470); 3(OSC2)=+30,+10 (550,490); 2(GND)=+30,-10 (550,470)
    s.add_comp("Y0401", "C9006", "25MHz 12pF", "[PARENT] 25MHz 12pF +/-10ppm SMD3225-4P Crystal (Basic, -40~+85C)", 520, 480, 0,
               assertions=[{"type": "above", "a": "4", "b": "1"}, {"type": "right_of", "a": "3", "b": "4"}])
    s.add_comp("N_R0401", "C22935", "1M 1%", "[NEAR] W5500 Fig.3 R16 parallel feedback resistor (0603 Basic)", 520, 560, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("R0402", "C17477", "0R", "W5500 Fig.3 R17 XO series damping resistor (0805 Basic)", 650, 490, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("N_C0401", "C1647", "18pF 50V C0G", "[NEAR] 25MHz XI load cap (0603 Basic, CL=12pF -> 2*(12-3)=18pF)", 420, 435, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0402", "C1647", "18pF 50V C0G", "[NEAR] 25MHz XO load cap (0603 Basic)", 600, 435, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_W5500_XI", "BI", "W5500_XI", 310, 470, 180)
    s.add_port("P_W5500_XO", "BI", "W5500_XO", 760, 490, 0)
    # XI: PORT -> x=420 (N_C0401.1) -> Y0401.1(490,470), tap at x=450 up to y=560 -> N_R0401.1(500,560)
    s.wire("W5500_XI", ["PORT:P_W5500_XI", "Y0401.1"])
    s.wire("W5500_XI", [[420, 470], "N_C0401.1"])
    s.wire("W5500_XI", [[450, 470], [450, 560], "N_R0401.1"])
    # XTAL_XO_PIN: Y0401.3(550,490) -> R0402.1(630,490), tap at x=600 down to N_C0402.1(600,455)
    s.wire("XTAL_XO_PIN", ["Y0401.3", "R0402.1"])
    s.wire("XTAL_XO_PIN", [[600, 490], "N_C0402.1"])
    # XO: R0402.2(670,490) -> PORT:P_W5500_XO(760,490), tap at x=700 up to y=560 -> N_R0401.2(540,560)
    s.wire("W5500_XO", ["R0402.2", "PORT:P_W5500_XO"])
    s.wire("W5500_XO", [[700, 490], [700, 560], "N_R0401.2"])
    # Crystal GNDs: Y0401.4(490,490) -> left 470 -> up 525? Better: Y0401.4(490,490)->(470,490)->(470,515) GND flag, Y0401.2(550,470)->(570,470)->(570,445) GND
    s.add_flag("F_GND_Y4", "Ground", "GND", 465, 530, 180)
    s.wire("GND", ["Y0401.4", [465, 490], "FLAG:F_GND_Y4"])
    s.add_flag("F_GND_Y2", "Ground", "GND", 565, 445, 0)
    s.wire("GND", ["Y0401.2", [565, 470], "FLAG:F_GND_Y2"])
    s.add_gnd_drop("N_C0401.2", -30)
    s.add_gnd_drop("N_C0402.2", -30)
    s.add_note(150, 290, "Exact W5500 Datasheet Fig.3 crystal circuit. Keep L2 GND plane solid under Y0401/N_C0401/N_C0402.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S05: RJ45 MAGJACK HR911105A (J0501 + 49.9R x4 + CT caps + LEDs + 1nF 2kV)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        5, "S05", "S05_RJ45_HR911105A",
        "S05: RJ45 100BASE-TX MAGJACK — J0501 HR911105A (3M PARENT)",
        "HanRun HR911105A (0~+70C, 1500Vrms, internal 4x75R+1nF2kV) | Separate-CT 49.9R 1% x4 | Link/Act LEDs | Shield 1nF 2kV",
        "J0501", "C12074", "HR911105A"
    )
    # J0501 at (700, 480) rot=0:
    # Left pins (x=590): 6(RD-)=550, 5(RCT)=540, 3(RD+)=530, 2(TD-)=510, 4(TCT)=500, 1(TD+)=490, 7(NC)=470, 8(CHS)=460, 9(GrnA)=440, 10(GrnK)=430, 12(YelA)=410, 11(YelK)=400
    # Right pins (x=810): SH1=420, SH2=400
    s.add_comp("J0501", "C12074", "HR911105A", "[PARENT] RJ45 MagJack w/ LEDs (0~+70C, separate TCT/RCT, internal Bob Smith)", 700, 480, 0,
               assertions=[{"type": "above", "a": "6", "b": "1"}, {"type": "right_of", "a": "SH1", "b": "8"}])
    s.add_nc("J0501", "7", "HR911105A Pin 7 is internally N.C. per HanRun datasheet page 1.")

    # RX side (y=550 RD-, y=540 RCT, y=530 RD+)
    s.add_port("P_ETH_RXN", "OUT", "ETH_RXN", 270, 610, 180)
    s.add_port("P_ETH_RXP", "OUT", "ETH_RXP", 270, 530, 180)
    s.add_comp("N_R0504", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX RXN termination (49.9R 1% to RCT)", 430, 580, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_R0503", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX RXP termination (49.9R 1% to RCT)", 490, 560, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_C0502", "C14663", "100nF 50V X7R", "[NEAR] RX center-tap (RCT) AC ground decoupling (0603 Basic)", 360, 560, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    # Wait: simplify geometry so zero overlaps!
    # Put RX_CT rail at y=635, TX_CT (3V3_AVDD) rail at y=465? Let's trace carefully:
    # Actually place N_R0504/0503 ABOVE y=550, and N_R0501/0502 BELOW y=490? No, y=470 is NC and y=460 is CHS_GND!
    # Let's give each pair clean non-crossing channels:
    # Rebuild S05 cleanly with J0501 at (740, 480) -> left pins at x=630:
    # y=550 (RD-), y=540 (RCT), y=530 (RD+), y=510 (TD-), y=500 (TCT), y=490 (TD+)
    s = SheetBuilder(
        5, "S05", "S05_RJ45_HR911105A",
        "S05: RJ45 100BASE-TX MAGJACK — J0501 HR911105A (3M PARENT)",
        "HanRun HR911105A (0~+70C, 1500Vrms, internal 4x75R+1nF2kV) | Separate-CT 49.9R 1% x4 | Link/Act LEDs | Shield 1nF 2kV",
        "J0501", "C12074", "HR911105A"
    )
    s.add_comp("J0501", "C12074", "HR911105A", "[PARENT] RJ45 MagJack w/ LEDs (0~+70C, separate TCT/RCT, internal Bob Smith)", 740, 480, 0,
               assertions=[{"type": "above", "a": "6", "b": "1"}, {"type": "right_of", "a": "SH1", "b": "8"}])
    s.add_nc("J0501", "7", "HR911105A Pin 7 is internally N.C. per HanRun datasheet page 1.")

    # RX group routed UP into y=580..680 zone:
    # Pin 6 (RD-, 630,550) -> x=530 -> y=600 -> PORT:P_ETH_RXN (240,600)
    # Pin 3 (RD+, 630,530) -> x=550 -> y=565? Wait: x=530 crosses y=540 (RCT)!
    # Keep non-crossing order from top to bottom!
    # Top-to-bottom on J0501: 6(550)=RD-, 5(540)=RCT, 3(530)=RD+, 2(510)=TD-, 4(500)=TCT, 1(490)=TD+
    # Fan them out with stair-step X:
    #   Pin 6 (RD-, 550) -> x=560 -> y=640 -> left to PORT (230,640)
    #   Pin 5 (RCT, 540) -> x=580 -> y=690 -> left to x=350 (ETH_RX_CT bus!)
    #   Pin 3 (RD+, 530) -> x=530 -> y=590 -> left to PORT (230,590)
    # Check: x=560 goes from y=550 UP to 640 (never crosses 540 or 530!).
    #        x=580 goes from y=540 UP to 690 -> wait, it crosses Pin 6 wire (y=550 from 560 to 630)!
    # So put Pin 6 turn at x=600 (right of 580)? No, Pin 6 is y=550! If Pin 6 turns UP at x=600, then x=580 (from y=540 UP to 690) does NOT cross Pin 6 wire (which only goes 600..630 at y=550)!
    # Check all three:
    #   Pin 6 (550): (630,550)->(600,550)->(600,640)->(230,640)
    #   Pin 5 (540): (630,540)->(580,540)->(580,690)->(340,690)  [crosses (580,640) = ETH_RXN perpendicular! Perpendicular crossing of different nets is 100% legal in schematics!]
    # Even better: put ETH_RX_CT bus at y=615 (BETWEEN RD- at 640 and RD+ at 590)! ZERO crossings!!
    # Let's check!
    #   Pin 6 (RD-, 550) -> (590,550)->(590,660)->(230,660)  [RD- is at y=660]
    #   Pin 5 (RCT, 540) -> (570,540)->(570,615)->(340,615)  [RCT is at y=615, strictly below 660 and above 570!]
    #   Pin 3 (RD+, 530) -> (550,530)->(550,570)->(230,570)  [RD+ is at y=570!]
    # Wait: x=590 goes y=550..660 (never touches 540 or 530). x=570 goes y=540..615 (never touches 550 or 530). x=550 goes y=530..570 (never touches 550 or 540)!
    # ZERO CROSSINGS!!
    # Now place N_R0504 (49.9R) between y=660 (RD-) and y=615 (RCT)? Wait: 660-615 = 45, resistor length is 40 (pins at +20/-20), so put RD- at y=675, RCT at y=615, RD+ at y=555 (60 spacing each)!
    s.add_port("P_ETH_RXN", "OUT", "ETH_RXN", 230, 675, 180)
    s.add_port("P_ETH_RXP", "OUT", "ETH_RXP", 230, 555, 180)
    s.wire("ETH_RXN", ["J0501.6", [590, 550], [590, 675], "PORT:P_ETH_RXN"])
    s.wire("ETH_RX_CT", ["J0501.5", [570, 540], [570, 615], [340, 615]])
    s.wire("ETH_RXP", ["J0501.3", [550, 530], [550, 555], "PORT:P_ETH_RXP"])
    s.add_comp("N_R0504", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX RXN 49.9R 1% termination to RCT", 460, 645, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ETH_RXN", [[460, 675], "N_R0504.1"])
    s.wire("ETH_RX_CT", [[460, 615], "N_R0504.2"])
    s.add_comp("N_R0503", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX RXP 49.9R 1% termination to RCT", 460, 585, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ETH_RX_CT", [[460, 615], "N_R0503.1"])
    s.wire("ETH_RXP", [[460, 555], "N_R0503.2"])
    s.add_comp("N_C0502", "C14663", "100nF 50V X7R", "[NEAR] RX center-tap AC GND bypass (0603 Basic)", 340, 645, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ETH_RX_CT", [[340, 615], "N_C0502.2"])
    s.add_flag("F_GND_RCT", "Ground", "GND", 340, 690, 0)
    s.wire("GND", ["N_C0502.1", "FLAG:F_GND_RCT"])

    # TX group (Pin 2=TD- y=510, Pin 4=TCT y=500, Pin 1=TD+ y=490) -> exact same ZERO-CROSSING pattern!
    #   Pin 2 (TD-, 510): (630,510)->(530,510)->(530,510)->(230,510)  [TD- at y=510]
    #   Pin 4 (TCT, 500): (630,500)->(550,500)->(550,450)->(340,450)  [3V3_AVDD at y=450]
    #   Pin 1 (TD+, 490): (630,490)->(570,490)->(570,390)->(230,390)  [TD+ at y=390]
    # Wait: check Pin 4 (x=550, y=500->450) vs Pin 1 (y=490, x=570..630) -> ZERO crossing!
    s.add_port("P_ETH_TXN", "IN", "ETH_TXN", 230, 510, 180)
    s.add_port("P_ETH_TXP", "IN", "ETH_TXP", 230, 390, 180)
    s.wire("ETH_TXN", ["J0501.2", "PORT:P_ETH_TXN"])
    s.wire("3V3_AVDD", ["J0501.4", [550, 500], [550, 450], [340, 450]])
    s.wire("ETH_TXP", ["J0501.1", [570, 490], [570, 390], "PORT:P_ETH_TXP"])
    s.add_comp("N_R0502", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX TXN 49.9R 1% pull-up to 3V3_AVDD", 460, 480, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ETH_TXN", [[460, 510], "N_R0502.1"])
    s.wire("3V3_AVDD", [[460, 450], "N_R0502.2"])
    s.add_comp("N_R0501", "C269902", "49.9R 1%", "[NEAR] 100BASE-TX TXP 49.9R 1% pull-up to 3V3_AVDD", 460, 420, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("3V3_AVDD", [[460, 450], "N_R0501.1"])
    s.wire("ETH_TXP", [[460, 390], "N_R0501.2"])
    s.add_flag("F_3V3_AVDD_TCT", "Power", "3V3_AVDD", 340, 485, 0)
    s.wire("3V3_AVDD", [[340, 450], "FLAG:F_3V3_AVDD_TCT"])
    s.add_comp("N_C0501", "C14663", "100nF 50V X7R", "[NEAR] TX center-tap 3V3_AVDD decoupling (0603 Basic)", 340, 415, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("3V3_AVDD", [[340, 450], "N_C0501.1"])
    s.add_gnd_drop("N_C0501.2", -25)

    # Pin 8 CHS GND (630,460) -> GND
    s.add_flag("F_GND_CHS", "Ground", "GND", 590, 460, 0)
    s.wire("GND", ["J0501.8", "FLAG:F_GND_CHS"])

    # LEDs: Pin 9 (GrnA, 440) -> R0505(150R) -> 3V3, Pin 10 (GrnK, 430) -> PORT W5500_LINKLED
    #       Pin 12 (YelA, 410) -> R0506(150R) -> 3V3, Pin 11 (YelK, 400) -> PORT W5500_ACTLED
    # Route cleanly downward below y=390!
    s.add_comp("R0505", "C22808", "150R 1%", "RJ45 Green Link LED resistor (3.3V -> ~8mA, 0603 Basic)", 480, 330, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("RJ45_LED_GRN_A", ["J0501.9", [610, 440], [610, 365], [480, 365], "R0505.1"])
    s.add_flag("F_3V3_LGRN", "Power", "3V3", 480, 285, 180)
    s.wire("3V3", ["R0505.2", "FLAG:F_3V3_LGRN"])

    s.add_port("P_W5500_LINKLED", "IN", "W5500_LINKLED", 230, 345, 180)
    s.wire("W5500_LINKLED", ["J0501.10", [595, 430], [595, 345], "PORT:P_W5500_LINKLED"])

    s.add_comp("R0506", "C22808", "150R 1%", "RJ45 Yellow Act LED resistor (3.3V -> ~8mA, 0603 Basic)", 555, 330, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("RJ45_LED_YEL_A", ["J0501.12", [620, 410], [620, 355], [555, 355], "R0506.1"])
    s.add_flag("F_3V3_LYEL", "Power", "3V3", 555, 285, 180)
    s.wire("3V3", ["R0506.2", "FLAG:F_3V3_LYEL"])

    s.add_port("P_W5500_ACTLED", "IN", "W5500_ACTLED", 230, 265, 180)
    s.wire("W5500_ACTLED", ["J0501.11", [585, 400], [585, 265], "PORT:P_W5500_ACTLED"])

    # Shield SH1(850,420), SH2(850,400) -> C0503 (1nF 2kV) -> GND
    s.add_comp("C0503", "C9196", "1nF 2kV X7R", "RJ45 metal shield AC-coupling cap to GND (1206 Basic, W5500-EVB-Pico)", 920, 370, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ETH_SHIELD", ["J0501.SH1", [890, 420], [890, 400], [920, 400], "C0503.1"])
    s.wire("ETH_SHIELD", ["J0501.SH2", [890, 400]])
    s.add_gnd_drop("C0503.2", -30)
    s.add_note(150, 230, "WIZnet Separate-CT 100BASE-TX termination. HR911105A embeds 4x75R+1nF2kV Bob Smith to P8 (CHS GND -> GND).")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S06: LEVEL SHIFTER SN74LVC1T45DBVR (U0601 + PDs + damping + caps, powered by S16 VBUS_LED 5.0V)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        6, "S06", "S06_LVL_SN74LVC1T45",
        "S06: 3.3V->5V LED LEVEL SHIFTER — U0601 SN74LVC1T45DBVR (3M PARENT)",
        "Dual-supply Ioff isolated (VCCA=3V3, VCCB=VBUS_LED 5.0V reg from S16) | P03 & B 10k PD + 150R damping -> LED_DIN_5V",
        "U0601", "C7843", "SN74LVC1T45DBVR"
    )
    s.sheet["pbp_meta"]["revision"] = "v2.1"
    # U0601 at (540, 480) rot=0:
    # Left (x=490): 1(VCCA)=490, 2(GND)=480, 3(A)=470
    # Right (x=590): 6(VCCB)=490, 5(DIR)=480, 4(B)=470
    s.add_comp("U0601", "C7843", "SN74LVC1T45DBVR", "[PARENT] TI Dual-Supply 1-bit Level Shifter (SOT-23-6, Ioff +/-2uA, -40~+85C)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "6", "b": "1"}])
    # A-side (3.3V): VCCA + N_C0601 (100nF well left of x=450 vertical wire), GND, A + R0601 (10k PD mandatory per ADX-BUS v5.0)
    s.add_comp("N_C0601", "C14663", "100nF 50V X7R", "[NEAR] SN74LVC1T45 VCCA (3.3V) bypass MLCC (0603 Basic)", 340, 540, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_flag("F_3V3_VCCA", "Power", "3V3", 340, 600, 0)
    s.wire("3V3", ["U0601.1", [450, 490], [450, 580], [340, 580], "FLAG:F_3V3_VCCA"])
    s.wire("3V3", [[340, 580], "N_C0601.1"])
    s.add_gnd_drop("N_C0601.2", -20)
    s.add_flag("F_GND_U0601", "Ground", "GND", 460, 425, 0)
    s.wire("GND", ["U0601.2", [460, 480], "FLAG:F_GND_U0601"])
    s.add_port("P_ADX_P03_LED_DATA", "IN", "ADX_P03_LED_DATA", 230, 470, 180)
    s.add_comp("R0601", "C25804", "10k 1%", "Mandatory P03 pull-down (ADX-BUS v5.0 Sec 4.3.2, keeps LED data LOW at reset)", 340, 420, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("ADX_P03_LED_DATA", ["PORT:P_ADX_P03_LED_DATA", "U0601.3"])
    s.wire("ADX_P03_LED_DATA", [[340, 470], "R0601.1"])
    s.add_gnd_drop("R0601.2", -25)

    # DIR (Pin 5, 590,480) -> 3V3 (A -> B direction fixed), kept cleanly left of R0603
    s.add_flag("F_3V3_DIR", "Power", "3V3", 645, 530, 0)
    s.wire("3V3", ["U0601.5", [645, 480], "FLAG:F_3V3_DIR"])

    # B-side VBUS_LED (regulated 5.0V IN from S16) at y=635 -> U0601.6 (VCCB) + N_C0602 (100nF) + C0603 (10uF local bulk)
    s.add_port("P_VBUS_LED_IN", "IN", "VBUS_LED", 480, 635, 180)
    s.add_comp("N_C0602", "C14663", "100nF 50V X7R", "[NEAR] SN74LVC1T45 VCCB (VBUS_LED) bypass MLCC (0603 Basic)", 720, 595, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("C0603", "C15850", "10uF 25V X5R", "VBUS_LED local bulk decoupling MLCC for 3-tier 4kHz PWM LEDs (0805 Basic)", 810, 595, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.wire("VBUS_LED", ["PORT:P_VBUS_LED_IN", [810, 635]])
    s.wire("VBUS_LED", ["U0601.6", [615, 490], [615, 635]])
    s.wire("VBUS_LED", [[720, 635], "N_C0602.1"])
    s.wire("VBUS_LED", [[810, 635], "C0603.1"])
    s.add_gnd_drop("N_C0602.2", -20)
    s.add_gnd_drop("C0603.2", -20)

    # B output (Pin 4, 590,470) -> R0603 (10k PD for Buck soft-start Hi-Z) + R0602 (150R damping) -> PORT:P_LED_DIN_5V
    s.add_comp("R0603", "C25804", "10k 1%", "Output pull-down keeping LED_DIN_5V LOW during VCCA soft-start Ioff Hi-Z", 710, 415, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("R0602", "C22808", "150R 1%", "5V serial LED data damping & fault current-limit resistor (0603 Basic, tau=2.3ns)", 815, 470, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_port("P_LED_DIN_5V", "OUT", "LED_DIN_5V", 915, 470, 0)
    s.wire("LED_DIN_5V_RAW", ["U0601.4", "R0602.1"])
    s.wire("LED_DIN_5V_RAW", [[710, 470], "R0603.1"])
    s.add_gnd_drop("R0603.2", -25)
    s.wire("LED_DIN_5V", ["R0602.2", "PORT:P_LED_DIN_5V"])
    s.add_note(150, 290, "SN74LVC1T45 (VCCA=3V3, VCCB=VBUS_LED 5.0V reg from S16, DIR=3V3): Dual Ioff (+/-2uA) prevents back-feed; R0603 holds LED_DIN_5V LOW during Buck startup.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S07..S09: 1x3 PATLITE FULL-COLOR SERIAL RGB LEDs (XL-5050RGBC-2812B x3)
    # ------------------------------------------------------------------
    led_specs = [
        (7, "S07", "S07_LED1_TOP", "TIER 1 (TOP / RED)", "LED_DIN_5V", "LED1_TO_LED2"),
        (8, "S08", "S08_LED2_MID", "TIER 2 (MID / YELLOW)", "LED1_TO_LED2", "LED2_TO_LED3"),
        (9, "S09", "S09_LED3_BTM", "TIER 3 (BTM / GREEN)", "LED2_TO_LED3", None),
    ]
    for idx, pid, pname, label, din_net, dout_net in led_specs:
        pp = pid[1:]
        led_ref = f"LED{pp}01"
        cap_ref = f"N_C{pp}01"
        s = SheetBuilder(
            idx, pid, pname,
            f"{pid}: 3-TIER PATLITE RGB LED [{label}] — {led_ref} XL-5050RGBC-2812B (3M PARENT)",
            f"5050 3.5~5.5V (-40~+85C, 4kHz PWM, 12mA/ch = 36mA max, built-in POR) | {din_net} -> {dout_net or 'END OF CHAIN (NC)'}",
            led_ref, "C2843785", "XL-5050RGBC-2812B"
        )
        # XL-5050RGBC-2812B at (580, 480) rot=0, mirror=True:
        # Left (x=545): 4(DIN)=485, 3(GND)=475; Right (x=615): 1(VDD)=485, 2(DOU)=475
        s.add_comp(led_ref, "C2843785", "XL-5050RGBC-2812B", f"[PARENT] 5050 Addressable Full-Color RGB LED [{label}] (3.5~5.5V, 4kHz PWM, -40~+85C)", 580, 480, 0, mirror=True,
                   assertions=[{"type": "right_of", "a": "1", "b": "4"}, {"type": "above", "a": "4", "b": "3"}])
        s.add_comp(cap_ref, "C14663", "100nF 50V X7R", f"[NEAR] {led_ref} local 5V PWM decoupling MLCC (0603 Basic, datasheet p.8)", 690, 550, 90,
                   assertions=[{"type": "above", "a": "1", "b": "2"}])
        # VBUS_LED power rail at y=590 (GND flag of cap sits cleanly at y=510, 35mil above DOU wire y=475!)
        s.add_port("P_VBUS_LED_IN", "IN", "VBUS_LED", 350, 590, 180)
        s.wire("VBUS_LED", ["PORT:P_VBUS_LED_IN", [690, 590], f"{cap_ref}.1"])
        s.wire("VBUS_LED", [[645, 590], [645, 485], f"{led_ref}.1"])
        s.add_gnd_drop(f"{cap_ref}.2", -20)
        # LED GND (Pin 3, 545,475)
        s.add_flag(f"F_GND_{led_ref}", "Ground", "GND", 505, 435, 0)
        s.wire("GND", [f"{led_ref}.3", [505, 475], f"FLAG:F_GND_{led_ref}"])
        # DIN (Pin 4, 545,485)
        s.add_port(f"P_{din_net}", "IN", din_net, 350, 485, 180)
        s.wire(din_net, [f"PORT:P_{din_net}", f"{led_ref}.4"])
        # DOU (Pin 2, 615,475)
        if dout_net:
            s.add_port(f"P_{dout_net}", "OUT", dout_net, 780, 475, 0)
            s.wire(dout_net, [f"{led_ref}.2", f"PORT:P_{dout_net}"])
        else:
            s.add_nc(led_ref, "2", "Final LED in 3-tier daisy chain; DOUT (Pin 2) is an output pin intentionally left unconnected.")
        s.add_note(150, 290, "XL-5050RGBC-2812B (GRB 24-bit, 800kbps, 12mA/ch): Placed in 1x3 Patlite column (pitch 6.2mm, 1.2mm baffle). MSL-5, reflow 240+/-5C.")
        built.append(s.save())

    # ------------------------------------------------------------------
    # S10: BUZZER MLT-8530 (BZ1001 + N_D1001 BAT54WS + C1001 10uF)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        10, "S10", "S10_BUZZER_MLT8530",
        "S10: PASSIVE BUZZER — BZ1001 MLT-8530 (3M PARENT)",
        "Card 3.3V driven (2.5~4.5Vo-p, 2.7kHz, 95mA max, -20~+70C) + N_D1001 (BAT54WS flyback) + C1001 (10uF local bypass)",
        "BZ1001", "C94599", "MLT-8530"
    )
    # BZ1001 moved cleanly right to x=620 so BUZZER_N vertical drop (x=565) never overlaps N_D1001 text (x=460)!
    s.add_comp("BZ1001", "C94599", "MLT-8530", "[PARENT] 3.6V 2.7kHz SMD Electromagnetic Passive Buzzer (Card 3.3V driven)", 620, 495, 0,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_nc("BZ1001", "3", "MLT-8530 Dummy Pad #1 (mechanical solder pad only per datasheet p.2/p.4).")
    s.add_nc("BZ1001", "4", "MLT-8530 Dummy Pad #2 (mechanical solder pad only per datasheet p.2/p.4).")
    s.add_comp("N_D1001", "C124205", "BAT54WS-7-F", "[NEAR] Flyback Schottky diode across buzzer coil (Pin1=K->3V3, Pin2=A->BUZZER_N, IO=100mA / IFRM=300mA)", 460, 480, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("C1001", "C15850", "10uF 25V X5R", "Local 3.3V decoupling cap for 95mA buzzer PWM switching (0805 Basic)", 360, 480, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_flag("F_3V3_BUZ", "Power", "3V3", 360, 570, 0)
    s.wire("3V3", ["FLAG:F_3V3_BUZ", [360, 535], [575, 535], [575, 500], "BZ1001.1"])
    s.wire("3V3", [[360, 535], "C1001.1"])
    s.wire("3V3", [[460, 535], "N_D1001.1"])
    s.add_gnd_drop("C1001.2", -35)
    s.add_port("P_BUZZER_N", "OUT", "BUZZER_N", 760, 430, 0)
    s.wire("BUZZER_N", ["BZ1001.2", [565, 490], [565, 430], "PORT:P_BUZZER_N"])
    s.wire("BUZZER_N", [[565, 430], [460, 430], "N_D1001.2"])
    s.add_note(150, 290, "CRITICAL: MLT-8530 max operating voltage is 4.5Vo-p — MUST run on Card 3.3V (NOT 5V VBUS). Reflow max 250C, No-Clean.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S11: BUZZER MOSFET DRIVER (Q1101 + R1101 100R + R1102 10k PD)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        11, "S11", "S11_DRV_BUZZER",
        "S11: BUZZER PWM DRIVER — Q1101 AO3400A (3M PARENT)",
        "ADX_P02_BUZZER (TCB1 WO PWM) -> R1102 (10k PD) + R1101 (100R gate) -> Q1101 (AO3400A) -> BUZZER_N",
        "Q1101", "C20917", "AO3400A"
    )
    # Q1101 spaced cleanly at x=620 so BUZZER_GATE label never touches gate symbol
    s.add_comp("Q1101", "C20917", "AO3400A", "[PARENT] Buzzer low-side PWM driver N-MOSFET (Basic)", 620, 480, 0,
               assertions=[{"type": "above", "a": "3", "b": "2"}, {"type": "right_of", "a": "3", "b": "1"}])
    s.add_comp("R1101", "C22775", "100R 1%", "Buzzer MOSFET gate series resistor (0603 Basic)", 460, 480, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("R1102", "C25804", "10k 1%", "P02 buzzer gate pull-down (0603 Basic, guarantees silent OFF at reset)", 380, 435, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_ADX_P02_BUZZER", "IN", "ADX_P02_BUZZER", 270, 480, 180)
    s.wire("ADX_P02_BUZZER", ["PORT:P_ADX_P02_BUZZER", "R1101.1"])
    s.wire("ADX_P02_BUZZER", [[380, 480], "R1102.1"])
    s.add_gnd_drop("R1102.2", -35)
    s.wire("BUZZER_GATE", ["R1101.2", "Q1101.1"])
    s.add_gnd_drop("Q1101.2", -45)
    s.add_port("P_BUZZER_N", "IN", "BUZZER_N", 760, 540, 0)
    s.wire("BUZZER_N", ["Q1101.3", [630, 540], "PORT:P_BUZZER_N"])
    s.add_note(150, 290, "P02 (EXTCLK / TCB1 WO) drives Q1101 with 2.7kHz square wave (50% duty; FW must hold LOW when idle).")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S12: EXTERNAL RESPONSE / E-STOP SWITCH INPUT (J1201 + ESD + 10k PU + 1k/100nF RC)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        12, "S12", "S12_IO_EXT_SW",
        "S12: EXTERNAL SWITCH INPUT (2P) — J1201 DB142R-5.08-2P-GN (3M PARENT)",
        "5.08mm 2P Spring Terminal #1 | N_D1201 (PESD3V3L1BA) + R1201 (10k PU) + R1202/C1201 (1k/100nF fc=1.6kHz) -> P01 (AIN)",
        "J1201", "C2898709", "DB142R-5.08-2P-GN"
    )
    # Extra horizontal spacing after J1201 so J1201 text clears GND vertical wire cleanly
    s.add_comp("J1201", "C2898709", "EXT_SW 2P (5.08mm)", "[PARENT] 5.08mm 2P Spring Terminal #1 (EXT_SW / E-Stop, PCB 4P, -40~+105C)", 270, 475, 0, mirror=True,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_D1201", "C51450", "PESD3V3L1BA", "[NEAR] 3.3V Bidirectional ESD protection diode (SOD-323, IEC 61000-4-2)", 450, 430, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("R1201", "C25804", "10k 1%", "EXT_SW pull-up to 3V3 (0603 Basic; supports NO/NC & resistor-ladder ADC)", 530, 530, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("R1202", "C21190", "1k 1%", "EXT_SW RC filter & current limit series resistor (0603 Basic)", 620, 480, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("C1201", "C14663", "100nF 50V X7R", "EXT_SW debounce/RF filter cap (0603 Basic, fc=1.6kHz)", 710, 435, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_ADX_P01_EXT_SW", "OUT", "ADX_P01_EXT_SW", 810, 480, 0)
    s.wire("EXT_SW_TERM", ["J1201.1", "R1202.1"])
    s.wire("EXT_SW_TERM", [[450, 480], "N_D1201.1"])
    s.wire("EXT_SW_TERM", [[530, 480], "R1201.2"])
    s.add_pwr_up("3V3", "R1201.1", dy=30)
    s.add_gnd_drop("N_D1201.2", -25)
    s.add_flag("F_GND_J1201", "Ground", "GND", 385, 425, 0)
    s.wire("GND", ["J1201.2", [385, 470], "FLAG:F_GND_J1201"])
    s.wire("ADX_P01_EXT_SW", ["R1202.2", "PORT:P_ADX_P01_EXT_SW"])
    s.wire("ADX_P01_EXT_SW", [[710, 480], "C1201.1"])
    s.add_gnd_drop("C1201.2", -30)
    s.add_note(150, 290, "P01 (AIN / ADC0 AIN6): Works with NO button, NC E-stop (0.33mA), or 2-wire resistor-ladder tamper/multi-button detection.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S13: ISOLATED BMC PHOTOMOS RELAY (U1301 KAQY212A + R1301 150R)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        13, "S13", "S13_BMC_PHOTOMOS",
        "S13: ISOLATED BMC PHOTOMOS RELAY — U1301 KAQY212A (3M PARENT)",
        "Cosmo KAQY212A (3.75kVrms UL1577, +/-60V, 250mA@+70C, -40~+85C) | Primary LED 3.3V/150R (~14mA) | Secondary -> S15",
        "U1301", "C194713", "KAQY212A"
    )
    s.add_comp("U1301", "C194713", "KAQY212A", "[PARENT] 3.75kV Isolated PhotoMOS Relay (60V 400mA@25C / 275mA@70C, -40~+85C)", 560, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "2"}, {"type": "right_of", "a": "4", "b": "1"}])
    s.add_comp("R1301", "C22808", "150R 1%", "PhotoMOS LED current-limit resistor (3.3V -> ~14mA, 0603 Basic)", 410, 500, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_flag("F_3V3_BMC", "Power", "3V3", 330, 535, 0)
    s.wire("3V3", ["FLAG:F_3V3_BMC", [330, 500], "R1301.1"])
    s.wire("BMC_LED_A", ["R1301.2", "U1301.1"])
    s.add_port("P_BMC_LED_K", "OUT", "BMC_LED_K", 330, 460, 180)
    s.wire("BMC_LED_K", ["PORT:P_BMC_LED_K", "U1301.2"])
    s.add_port("P_BMC_ISO_A", "OUT", "BMC_ISO_A", 760, 500, 0)
    s.add_port("P_BMC_ISO_B", "OUT", "BMC_ISO_B", 760, 460, 0)
    s.wire("BMC_ISO_A", ["U1301.4", "PORT:P_BMC_ISO_A"])
    s.wire("BMC_ISO_B", ["U1301.3", "PORT:P_BMC_ISO_B"])
    s.add_note(150, 290, "ISOLATION BARRIER (3.75 kVrms): Primary (Pins 1-2) and Secondary (Pins 3-4) MUST keep >= 2.0mm copper/GND void in PCB.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S14: BMC MOSFET DRIVER (Q1401 + R1401 100R + R1402 10k PD)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        14, "S14", "S14_DRV_BMC",
        "S14: BMC OUTPUT MOSFET DRIVER — Q1401 AO3400A (3M PARENT)",
        "ADX_P04_BMC_CTRL -> R1402 (10k PD: fail-safe OPEN) + R1401 (100R) -> Q1401 -> BMC_LED_K (0mA OFF / 0.33mA ON Core 3V3)",
        "Q1401", "C20917", "AO3400A"
    )
    s.add_comp("Q1401", "C20917", "AO3400A", "[PARENT] BMC PhotoMOS low-side driver N-MOSFET (Basic)", 610, 480, 0,
               assertions=[{"type": "above", "a": "3", "b": "2"}, {"type": "right_of", "a": "3", "b": "1"}])
    s.add_comp("R1401", "C22775", "100R 1%", "BMC MOSFET gate series resistor (0603 Basic)", 460, 480, 0,
               assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_comp("R1402", "C25804", "10k 1%", "Mandatory P04 pull-down (0603 Basic, guarantees BMC OPEN at boot/reset)", 380, 435, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_ADX_P04_BMC_CTRL", "IN", "ADX_P04_BMC_CTRL", 270, 480, 180)
    s.wire("ADX_P04_BMC_CTRL", ["PORT:P_ADX_P04_BMC_CTRL", "R1401.1"])
    s.wire("ADX_P04_BMC_CTRL", [[380, 480], "R1402.1"])
    s.add_gnd_drop("R1402.2", -35)
    s.wire("BMC_GATE", ["R1401.2", "Q1401.1"])
    s.add_gnd_drop("Q1401.2", -45)
    s.add_port("P_BMC_LED_K", "IN", "BMC_LED_K", 760, 540, 0)
    s.wire("BMC_LED_K", ["Q1401.3", [620, 540], "PORT:P_BMC_LED_K"])
    s.add_note(150, 290, "Fail-safe default: R1402 (10k PD) keeps Q1401 OFF and BMC contact OPEN during MCU reset/UPDI flashing.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S15: ISOLATED BMC OUTPUT TERMINAL (J1501 + N_D1501 SMF33CA)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        15, "S15", "S15_IO_BMC_OUT",
        "S15: ISOLATED BMC OUTPUT TERMINAL (2P) — J1501 DB142R-5.08-2P-GN (3M PARENT)",
        "5.08mm 2P Spring Terminal #2 (Polarity-Free Dry Contact, MAX DC 30V / 250mA @ +70C) + N_D1501 (SMF33CA Bidirectional TVS)",
        "J1501", "C2898709", "DB142R-5.08-2P-GN"
    )
    s.add_comp("J1501", "C2898709", "BMC_OUT 2P (5.08mm)", "[PARENT] 5.08mm 2P Spring Terminal #2 (Isolated BMC Dry Contact, PCB 4P)", 660, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("N_D1501", "C353287", "SMF33CA", "[NEAR] 33V Bidirectional TVS across BMC output (Vc=53.3V < 60V KAQY212A)", 500, 480, 90,
               assertions=[{"type": "above", "a": "2", "b": "1"}])
    s.add_port("P_BMC_ISO_A", "IN", "BMC_ISO_A", 320, 515, 180)
    s.add_port("P_BMC_ISO_B", "IN", "BMC_ISO_B", 320, 445, 180)
    s.wire("BMC_ISO_A", ["PORT:P_BMC_ISO_A", [580, 515], [580, 485], "J1501.1"])
    s.wire("BMC_ISO_A", [[500, 515], "N_D1501.2"])
    s.wire("BMC_ISO_B", ["PORT:P_BMC_ISO_B", [580, 445], [580, 475], "J1501.2"])
    s.wire("BMC_ISO_B", [[500, 445], "N_D1501.1"])
    s.add_note(150, 290, "FULLY ISOLATED DOMAIN (NO GND CONNECTION): Rated MAX DC 30V / 250mA resistive (@+70C per KAQY212A Fig.1). Polarity-free.")
    built.append(s.save())

    # ------------------------------------------------------------------
    # S16: LED 5.0V PROTECTION LDO (U1601 TPS7B6950DBVR + NT1601 + 4.7uF/10uF)
    # ------------------------------------------------------------------
    s = SheetBuilder(
        16, "S16", "S16_LDO_LED5V",
        "S16: LED 5.0V PROTECTION LDO — U1601 TPS7B6950DBVR (3M PARENT + NT1601)",
        "VBUS -> NT1601 (1.50->0.40mm) -> TPS7B6950 (40V op / 45V AMR, 5.0V 150mA) -> VBUS_LED (SMF12A Vc=19.9V coordinated)",
        "U1601", "C174327", "TPS7B6950DBVR"
    )
    s.sheet["pbp_meta"]["revision"] = "v2.1"
    # U1601 at (540, 490) rot=90:
    #   Left (x=500):  1(IN)=500, 2(NC)=490, 3(GND)=480
    #   Right (x=580): 5(OUT)=500, 4(GND)=480
    s.add_comp("NT1601", None, "1.50->0.40mm", "[REDUCER PAD] VBUS (POWER_2A) -> VBUS_LED_IN (POWER_3V3 0.40mm for U1601 0.49mm pad)", 290, 500, 0,
               reducer_device="ADX_RED_150_040", assertions=[{"type": "right_of", "a": "2", "b": "1"}])
    s.add_flag("F_VBUS_LED_LDO", "Power", "VBUS", 220, 535, 0)
    s.wire("VBUS", ["FLAG:F_VBUS_LED_LDO", [220, 500], "NT1601.1"])

    s.add_comp("N_C1601", "C29823", "4.7uF 50V X7R", "[NEAR] TPS7B6950 input cap (TI SLVSDI2 Fig.19 rec 4.7uF, 50V > 19.9V SMF12A clamp)", 390, 455, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("U1601", "C174327", "TPS7B6950DBVR", "[PARENT] TI 40V (45V AMR) 5.0V 150mA Ultra-Low-Iq LDO (SOT-23-5, -40~+105C Ta)", 540, 490, 90,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "5", "b": "1"}])
    s.add_nc("U1601", "2", "TPS7B6950 Pin 2 (NC): No internal connection per TI SLVSDI2 p.3; leave unconnected.")
    s.add_comp("N_C1602", "C15850", "10uF 25V X5R", "[NEAR] TPS7B6950 output cap (TI SLVSDI2 Fig.19 rec 10uF, eff ~6uF in 2.2-100uF range)", 695, 455, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_port("P_VBUS_LED_OUT", "OUT", "VBUS_LED", 805, 500, 0)

    s.wire("VBUS_LED_IN", ["NT1601.2", "U1601.1"])
    s.wire("VBUS_LED_IN", [[390, 500], "N_C1601.1"])
    s.add_gnd_drop("N_C1601.2", -30)

    s.add_flag("F_GND_U1601_L", "Ground", "GND", 470, 425, 0)
    s.wire("GND", ["U1601.3", [470, 480], "FLAG:F_GND_U1601_L"])
    s.add_flag("F_GND_U1601_R", "Ground", "GND", 610, 425, 0)
    s.wire("GND", ["U1601.4", [610, 480], "FLAG:F_GND_U1601_R"])

    s.wire("VBUS_LED", ["U1601.5", "PORT:P_VBUS_LED_OUT"])
    s.wire("VBUS_LED", [[695, 500], "N_C1602.1"])
    s.add_gnd_drop("N_C1602.2", -30)
    s.add_note(150, 290, "TPS7B6950DBVR (40V op / 45V AMR): Coordinates 100% w/ SMF12A (Vc=19.9V); caps VBUS_LED<=5.15V at VBUS=5.5V & >=3.63V at VBUS=4.5V/109mA.")
    built.append(s.save())

    print(f"Generated {len(built)} sheet.json files successfully!")


if __name__ == "__main__":
    build_all()
