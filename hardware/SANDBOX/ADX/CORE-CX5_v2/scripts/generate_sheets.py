#!/usr/bin/env python3
"""
Generate all 11 PBP v3.0 sheet.json files for ADX CORE-CX5_v2
strictly matching check_sheets_static.py & build_schematic.mjs schema.
"""
import json
import pathlib
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "parts_db" / "parts.sqlite"
PAGES_DIR = ROOT / "2_pages"

REDUCER_SCH_PINS = {"1": (-20.0, 0.0), "2": (20.0, 0.0)}

con = sqlite3.connect(DB_PATH)
def get_pins(lcsc_id):
    rows = con.execute(
        "SELECT pin_number, dx, dy FROM part_pins WHERE lcsc_id=? AND domain='sch'",
        (lcsc_id,),
    ).fetchall()
    return {str(r[0]): (float(r[1]), float(r[2])) for r in rows}

def rot_pt(dx, dy, rot=0, mirror=False):
    if mirror:
        dx = -dx
    r = rot % 360
    if r == 0: return (dx, dy)
    if r == 90: return (dy, -dx)
    if r == 180: return (-dx, -dy)
    if r == 270: return (-dy, dx)
    raise ValueError(rot)

class SheetBuilder:
    def __init__(self, index, page_id, name, title, subtitle, parent_ref, parent_lcsc_id, parent_mpn):
        self.index = index
        self.page_id = page_id
        self.name = name
        self.title = title
        self.subtitle = subtitle
        self.parent_ref = parent_ref
        self.parent_lcsc_id = parent_lcsc_id
        self.parent_mpn = parent_mpn
        self.components = []
        self.net_ports = []
        self.net_flags = []
        self.intentional_nc = []
        self.connections = {}
        self.wires = []
        self.notes = []
        self.pin_pos = {}
        self.fc = 0
        self.pc = 0

    def _conn(self, net, ep):
        lst = self.connections.setdefault(net, [])
        if ep not in lst:
            lst.append(ep)

    def add_comp(self, ref, x, y, rot=0, mirror=False, lcsc_id=None, reducer_device=None,
                 value="", role="", add_into_bom=True):
        c = {
            "ref": ref,
            "value": value,
            "role": role,
            "x": x,
            "y": y,
            "rot": rot,
            "mirror": mirror,
            "add_into_bom": add_into_bom,
        }
        if reducer_device:
            c["reducer_device"] = reducer_device
            c["add_into_bom"] = False
            pins = REDUCER_SCH_PINS
        else:
            c["lcsc_id"] = lcsc_id
            pins = get_pins(lcsc_id)
        self.components.append(c)
        for pn, (dx, dy) in pins.items():
            rx, ry = rot_pt(dx, dy, rot, mirror)
            self.pin_pos[(ref, pn)] = (round(x + rx, 2), round(y + ry, 2))
        return c

    def set_rot(self, ref, rot):
        for c in self.components:
            if c["ref"] == ref:
                c["rot"] = rot
                pins = REDUCER_SCH_PINS if c.get("reducer_device") else get_pins(c["lcsc_id"])
                for pn, (dx, dy) in pins.items():
                    rx, ry = rot_pt(dx, dy, rot, c.get("mirror", False))
                    self.pin_pos[(ref, pn)] = (round(c["x"] + rx, 2), round(c["y"] + ry, 2))
                return

    def pt(self, ref, pin):
        return self.pin_pos[(ref, str(pin))]

    def pin_ep(self, ref, pin):
        return f"{ref}.{pin}"

    def add_flag(self, net, x, y, ftype=None, name=None, rot=0):
        self.fc += 1
        fid = name or f"F_{net}_{self.fc}"
        if ftype is None:
            ftype = "Ground" if net == "GND" else "Power"
        self.net_flags.append({"id": fid, "type": ftype, "net": net, "x": round(x, 2), "y": round(y, 2), "rot": rot})
        self._conn(net, f"FLAG:{fid}")
        return f"FLAG:{fid}"

    def add_port(self, net, x, y, direction="BI", name=None, rot=0):
        self.pc += 1
        pid = name or f"P_{net}_{self.pc}"
        self.net_ports.append({"id": pid, "net": net, "dir": direction, "x": round(x, 2), "y": round(y, 2), "rot": rot})
        self._conn(net, f"PORT:{pid}")
        return f"PORT:{pid}"

    def wire(self, net, path):
        clean = []
        for ep in path:
            if isinstance(ep, (list, tuple)):
                clean.append([round(ep[0], 2), round(ep[1], 2)])
            else:
                clean.append(ep)
                self._conn(net, ep)
        self.wires.append({"net": net, "path": clean})

    def stub_flag(self, net, ref, pin, dx=0, dy=0):
        px, py = self.pt(ref, pin)
        fid = self.add_flag(net, px + dx, py + dy, name=f"F_{ref}_{pin}_{net}")
        if dx != 0 and dy != 0:
            self.wire(net, [self.pin_ep(ref, pin), [px + dx, py], fid])
        else:
            self.wire(net, [self.pin_ep(ref, pin), fid])

    def stub_port(self, net, ref, pin, dx, dy=0, direction="BI"):
        px, py = self.pt(ref, pin)
        rot = 180 if dx < 0 else 0
        pid = self.add_port(net, px + dx, py + dy, direction=direction, name=f"P_{ref}_{pin}_{net}", rot=rot)
        if dy == 0:
            self.wire(net, [self.pin_ep(ref, pin), pid])
        else:
            self.wire(net, [self.pin_ep(ref, pin), [px + dx, py], pid])

    def nc(self, ref, pin, reason=""):
        self.intentional_nc.append({"ref": ref, "pin": str(pin), "reason": reason})

    def note(self, x, y, text, size=9, color="#224466", bold=False):
        self.notes.append({"x": x, "y": y, "text": text, "size": size, "color": color, "bold": bold})

    def build(self):
        return {
            "schema_version": "1.0",
            "project": "ADX CORE-CX5 v2 (ANDON G2 / 3M Parent + Reducer Pad)",
            "pbp_meta": {
                "page_id": self.page_id,
                "parent_ref": self.parent_ref,
                "parent_lcsc_id": self.parent_lcsc_id,
                "parent_mpn": self.parent_mpn,
                "status": "Draft",
                "ref_convention": "pbp_naming_convention_v1.0",
                "revision": "rev2",
            },
            "page": {
                "index": self.index,
                "name": self.name,
                "title": self.title,
                "subtitle": self.subtitle,
            },
            "components": self.components,
            "net_ports": self.net_ports,
            "net_flags": self.net_flags,
            "intentional_nc": self.intentional_nc,
            "connections": self.connections,
            "wires": self.wires,
            "notes": [
                {"x": 110, "y": 760, "text": f"{self.name} — ADX CORE-CX5 v2 (ANDON G2)", "size": 14, "color": "#113388", "bold": True},
                {"x": 110, "y": 738, "text": self.subtitle, "size": 9, "color": "#2255AA", "bold": False},
            ] + self.notes,
        }

sheets = []

# S01: USB-POW 6P Type-C (+ NT0101/NT0102 for 100% One Net One Rule)
s = SheetBuilder(1, "S01", "S01_USB_POW_6P",
    "S01: USB-POW 6P TYPE-C INPUT (+ NT0101/NT0102)",
    "5V/2A Input: J0101.A9/B9 (0.70mm) -> NT0101/0102 -> USB_POW_VBUS (1.50mm) | Independent 5.1k CC1/CC2 Rd",
    "J0101", "C52711237", "HH 6P TYPE-C (Y026X)")
s.add_comp("J0101", 650, 440, 0, False, lcsc_id="C52711237", value="HH 6P TYPE-C", role="[PARENT] Power-only 6P USB Type-C receptacle")
# J0101 left x=610: A5(470), A9(460), A12(450), B12(440), B9(430), B5(420); right x=690: 7(440)
s.add_comp("NT0101", 510, 460, 0, False, reducer_device="ADX_RED_150_070", value="1.50->0.70mm", role="[REDUCER] USB_POW_VBUS (1.50) -> USB_POW_VBUS_PINA (0.70) for J0101.A9")
s.add_comp("NT0102", 510, 430, 0, False, reducer_device="ADX_RED_150_070", value="1.50->0.70mm", role="[REDUCER] USB_POW_VBUS (1.50) -> USB_POW_VBUS_PINB (0.70) for J0101.B9")
s.add_comp("R0101", 400, 520, 0, False, lcsc_id="C23186", value="5.1k 1%", role="CC1 Rd pull-down (0603 Basic)")
s.add_comp("R0102", 400, 370, 0, False, lcsc_id="C23186", value="5.1k 1%", role="CC2 Rd pull-down (0603 Basic)")
# CC lines routed cleanly around NT0101/0102
s.wire("USB_POW_CC1", ["R0101.2", [565, 520], [565, 470], "J0101.A5"])
s.stub_flag("GND", "R0101", "1", dx=-30)
s.wire("USB_POW_CC2", ["R0102.2", [565, 370], [565, 420], "J0101.B5"])
s.stub_flag("GND", "R0102", "1", dx=-30)
# GND pins of J0101 routed right or short left inside x=580
f_a12 = s.add_flag("GND", 580, 450, ftype="Ground", name="F_J0101_A12_GND")
s.wire("GND", ["J0101.A12", f_a12])
f_b12 = s.add_flag("GND", 580, 440, ftype="Ground", name="F_J0101_B12_GND")
s.wire("GND", ["J0101.B12", f_b12])
s.stub_flag("GND", "J0101", "7", dx=35)
# A9 -> NT0101.2 -> NT0101.1 -> USB_POW_VBUS; B9 -> NT0102.2 -> NT0102.1 -> USB_POW_VBUS
s.wire("USB_POW_VBUS_PINA", ["NT0101.2", [545, 460], "J0101.A9"]) if False else s.wire("USB_POW_VBUS_PINA", ["NT0101.2", "J0101.A9"])
s.wire("USB_POW_VBUS_PINB", ["NT0102.2", "J0101.B9"])
pv = s.add_port("USB_POW_VBUS", 380, 445, direction="OUT", name="P_USB_POW_VBUS_OUT", rot=180)
s.wire("USB_POW_VBUS", ["NT0101.1", [465, 460], [465, 445]])
s.wire("USB_POW_VBUS", ["NT0102.1", [465, 430], [465, 445]])
s.wire("USB_POW_VBUS", [[465, 445], pv])
s.note(180, 310, "v1.1: NT0101/NT0102 (ADX_RED_150_070) added for 100% One-Net-One-Rule compliance (J0101.A9/B9 = 0.701mm pad).")
sheets.append(s)

# S02: SY6280AAAC 5V/2A Switch
s = SheetBuilder(2, "S02", "S02_EFUSE_SY6280",
    "S02: 5V/2A CURRENT-LIMIT SWITCH (SY6280AAAC)",
    "USB_POW_VBUS -> N_C0201(10uF) -> NT0201 -> U0201(63mR, RCB) -> NT0202 -> N_C0202(10uF) -> VBUS | RSET=3.3k (2.06A typ)",
    "U0201", "C207620", "SY6280AAAC")
s.add_comp("U0201", 560, 460, 0, False, lcsc_id="C207620", value="SY6280AAAC", role="[PARENT] 5.5V 2A low-loss switch w/ RCB (no output discharge)")
s.add_comp("NT0201", 670, 470, 180, False, reducer_device="ADX_RED_150_040", value="1.50->0.40mm", role="[REDUCER] USB_POW_VBUS -> USB_POW_VBUS_IN_IC")
s.add_comp("N_C0201", 750, 420, 90, False, lcsc_id="C15850", value="10uF 25V X5R", role="[NEAR] SY6280 IN 10uF (0805 Basic)")
s.add_comp("NT0202", 450, 470, 0, False, reducer_device="ADX_RED_150_040", value="1.50->0.40mm", role="[REDUCER] VBUS -> VBUS_OUT_IC")
s.add_comp("N_C0202", 370, 420, 90, False, lcsc_id="C15850", value="10uF 25V X5R", role="[NEAR] SY6280 OUT 10uF (0805 Basic)")
s.add_comp("R0201", 430, 380, 0, False, lcsc_id="C22978", value="3.3k 1%", role="ISET: I_LIM = 6800/3300 = 2.06A typ (0603 Basic)")
s.add_comp("R0202", 690, 380, 0, False, lcsc_id="C25804", value="10k 1%", role="EN pull-down (0603 Basic)")
# IN side
s.wire("USB_POW_VBUS_IN_IC", ["U0201.5", "NT0201.2"])
s.wire("USB_POW_VBUS", ["NT0201.1", [750, 470]])
s.wire("USB_POW_VBUS", [[750, 470], "N_C0201.1"])
pv_in = s.add_port("USB_POW_VBUS", 830, 470, direction="IN", name="P_USB_POW_VBUS_IN", rot=0)
s.wire("USB_POW_VBUS", [[750, 470], pv_in])
s.stub_flag("GND", "N_C0201", "2", dy=-30)
# OUT side
s.wire("VBUS_OUT_IC", ["U0201.1", "NT0202.2"])
s.wire("VBUS", ["NT0202.1", [370, 470]])
s.wire("VBUS", [[370, 470], "N_C0202.1"])
fv_out = s.add_flag("VBUS", 290, 470, ftype="Power", name="F_VBUS_OUT")
s.wire("VBUS", [[370, 470], fv_out])
s.stub_flag("GND", "N_C0202", "2", dy=-30)
# U0201 GND
s.stub_flag("GND", "U0201", "2", dx=-30)
# ISET
s.wire("SY6280_ISET", ["U0201.3", [490, 450], [490, 380], "R0201.2"])
s.stub_flag("GND", "R0201", "1", dx=-30)
# EN
s.wire("POW_SW_EN", ["U0201.4", [630, 460]])
s.wire("POW_SW_EN", [[630, 460], [630, 380], "R0202.1"])
pe = s.add_port("POW_SW_EN", 830, 310, direction="IN", name="P_POW_SW_EN_IN", rot=0)
s.wire("POW_SW_EN", [[630, 380], [630, 310], pe])
s.stub_flag("GND", "R0202", "2", dx=30)
s.note(180, 260, "SY6280AAAC: 2A cont (~0.25W loss -> copper pour + thermal vias). RCB blocks VOUT>VIN when EN=LOW. No output discharge.")
sheets.append(s)

# S03: POW_SW Slide Switch
s = SheetBuilder(3, "S03", "S03_SW_POW",
    "S03: FRONT POWER / RESET SLIDE SWITCH (MSK12C02)",
    "SPDT Side Slide SW: ON -> USB_POW_VBUS (via NT0301), OFF -> GND | Common -> POW_SW_EN",
    "SW0301", "C431540", "MSK12C02")
s.add_comp("SW0301", 560, 430, 0, False, lcsc_id="C431540", value="MSK12C02", role="[PARENT] Front side slide SW (POW_SW / RESET by power-cycle)")
s.add_comp("NT0301", 400, 500, 0, False, reducer_device="ADX_RED_150_025", value="1.50->0.25mm", role="[REDUCER] USB_POW_VBUS (1.50) -> SW_POW_VIN (0.25)")
s.stub_port("USB_POW_VBUS", "NT0301", "1", dx=-60, direction="IN")
s.wire("SW_POW_VIN", ["NT0301.2", [540, 500], "SW0301.1"])
s.stub_port("POW_SW_EN", "SW0301", "2", dx=0, dy=80, direction="OUT")
# SW0301.3 = (580, 460) -> right to GND
s.stub_flag("GND", "SW0301", "3", dx=0, dy=50)
s.stub_flag("GND", "SW0301", "4", dx=35)
s.note(180, 310, "QFN-28 has NO HW RST pin: toggling POW_SW acts as hardware reset.")
sheets.append(s)

# S04: 3.3V LDO ME6211 + PWR LED
s = SheetBuilder(4, "S04", "S04_LDO_ME6211",
    "S04: 3.3V 500mA LDO & PWR GREEN LED (ME6211C33M5G-N)",
    "VBUS -> NT0401 -> VBUS_LDO_IN -> N_C0401(1uF) -> ME6211 (CE=VIN) -> N_C0402(1uF)/N_C0403(100nF) -> 3V3 + PWR LED",
    "U0401", "C82942", "ME6211C33M5G-N")
s.add_comp("NT0401", 280, 470, 0, False, reducer_device="ADX_RED_150_040", value="1.50->0.40mm", role="[REDUCER] VBUS (1.50) -> VBUS_LDO_IN (0.40)")
s.add_comp("N_C0401", 390, 420, 90, False, lcsc_id="C28323", value="1uF 50V X7R", role="[NEAR] ME6211 CIN 1uF (0805 Basic)")
s.add_comp("U0401", 520, 460, 0, False, lcsc_id="C82942", value="ME6211C33M5G-N", role="[PARENT] Ultra-low-cost 3.3V 500mA LDO (Vin max 6.0V, CE Active-HIGH)")
s.add_comp("N_C0402", 640, 420, 90, False, lcsc_id="C28323", value="1uF 50V X7R", role="[NEAR] ME6211 CL 1uF (0805 Basic)")
s.add_comp("N_C0403", 715, 420, 90, False, lcsc_id="C14663", value="100nF 50V X7R", role="[NEAR] ME6211 OUT HF bypass (0603 Basic)")
s.add_comp("R0401", 795, 420, 90, False, lcsc_id="C21190", value="1k 1%", role="PWR LED resistor (~1.0mA @ 3.3V, 0603 Basic)")
s.add_comp("LED0401", 795, 340, 270, False, lcsc_id="C2297", value="KT-0805G", role="PWR Green LED (0805 Basic, Pin1=A, Pin2=K)")
s.stub_flag("VBUS", "NT0401", "1", dx=-45)
s.wire("VBUS_LDO_IN", ["NT0401.2", [390, 470]])
s.wire("VBUS_LDO_IN", [[390, 470], "N_C0401.1"])
s.wire("VBUS_LDO_IN", [[390, 470], [455, 470]])
s.wire("VBUS_LDO_IN", [[455, 470], "U0401.1"])
s.wire("VBUS_LDO_IN", [[455, 470], [455, 450], "U0401.3"])
s.stub_flag("GND", "N_C0401", "2", dy=-30)
f_u4_gnd = s.add_flag("GND", 440, 415, ftype="Ground", name="F_U0401_2_GND")
s.wire("GND", ["U0401.2", [440, 460], f_u4_gnd])
s.nc("U0401", "4", "ME6211 NC pin")
s.wire("3V3", ["U0401.5", [640, 470]])
s.wire("3V3", [[640, 470], "N_C0402.1"])
s.wire("3V3", [[640, 470], [715, 470]])
s.wire("3V3", [[715, 470], "N_C0403.1"])
s.wire("3V3", [[715, 470], [795, 470]])
s.wire("3V3", [[795, 470], "R0401.1"])
f3 = s.add_flag("3V3", 860, 470, ftype="Power", name="F_3V3_OUT")
s.wire("3V3", [[795, 470], f3])
s.stub_flag("GND", "N_C0402", "2", dy=-30)
s.stub_flag("GND", "N_C0403", "2", dy=-30)
s.wire("LED_PWR_A", ["R0401.2", "LED0401.1"])
s.stub_flag("GND", "LED0401", "2", dy=-30)
s.note(180, 260, "CAUTION: ME6211 Vin rec max = 6.0V (abs max 6.5V, ultra-low-cost choice). Keep N_C0401 close to U0401.1 to damp ringing.")
sheets.append(s)

# S05: USB-COM 16P Type-C
s = SheetBuilder(5, "S05", "S05_USB_COM_16P",
    "S05: USB-COM 16P TYPE-C (ISOLATED VBUS)",
    "USB_COM_VBUS isolated from main rails (routes ONLY to S06 USBLC6 Pin 5) | Independent CC1/CC2 5.1k Rd",
    "J0501", "C36936538", "UC09-0B16F00P11")
s.add_comp("J0501", 560, 440, 0, False, lcsc_id="C36936538", value="UC09-0B16F00P11", role="[PARENT] Data-only 16P Type-C")
# Left x=500: A1(500), A4(470), A5(460), A6(450), A7(440), A8(430), A9(420), A12(390)
# Right x=620: B12(500), B9(470), B8(460), B7(450), B6(440), B5(430), B4(420), B1(390)
# Top: 20(540,530), 19(580,530); Bot: 17(540,360), 18(580,360)
s.add_comp("R0501", 340, 460, 0, False, lcsc_id="C23186", value="5.1k 1%", role="CC1 Rd pull-down (0603 Basic)")
s.add_comp("R0502", 780, 430, 0, False, lcsc_id="C23186", value="5.1k 1%", role="CC2 Rd pull-down (0603 Basic)")
s.wire("USB_COM_CC1", ["R0501.2", "J0501.A5"])
s.stub_flag("GND", "R0501", "1", dx=-30)
s.wire("USB_COM_CC2", ["R0502.1", "J0501.B5"])
s.stub_flag("GND", "R0502", "2", dx=30)
# USB_COM_VBUS (A4, A9 on left -> x=420, B9, B4 on right -> x=700, join top y=580)
pv = s.add_port("USB_COM_VBUS", 820, 580, direction="OUT", name="P_USB_COM_VBUS_OUT", rot=0)
s.wire("USB_COM_VBUS", ["J0501.A4", [420, 470]])
s.wire("USB_COM_VBUS", ["J0501.A9", [420, 420]])
s.wire("USB_COM_VBUS", [[420, 470], [420, 420]])
s.wire("USB_COM_VBUS", [[420, 470], [420, 580], [700, 580]])
s.wire("USB_COM_VBUS", ["J0501.B9", [700, 470]])
s.wire("USB_COM_VBUS", ["J0501.B4", [700, 420]])
s.wire("USB_COM_VBUS", [[700, 470], [700, 420]])
s.wire("USB_COM_VBUS", [[700, 470], [700, 580]])
s.wire("USB_COM_VBUS", [[700, 580], pv])
# USB_DP (A6, B6) -> bottom y=310
pdp = s.add_port("USB_DP", 820, 310, direction="BI", name="P_USB_DP", rot=0)
s.wire("USB_DP", ["J0501.A6", [450, 450], [450, 310], [670, 310]])
s.wire("USB_DP", ["J0501.B6", [670, 440], [670, 310]])
s.wire("USB_DP", [[670, 310], pdp])
# USB_DN (A7, B7) -> bottom y=290
pdn = s.add_port("USB_DN", 820, 290, direction="BI", name="P_USB_DN", rot=0)
s.wire("USB_DN", ["J0501.A7", [440, 440], [440, 290], [680, 290]])
s.wire("USB_DN", ["J0501.B7", [680, 450], [680, 290]])
s.wire("USB_DN", [[680, 290], pdn])
# SBU NC
s.nc("J0501", "A8", "SBU1 unused")
s.nc("J0501", "B8", "SBU2 unused")
# GND pins
for gp, dx, dy in [("A1",-30,0),("A12",-30,0),("B12",30,0),("B1",30,0),("17",0,-25),("18",0,-25),("19",0,25),("20",0,25)]:
    s.stub_flag("GND", "J0501", gp, dx=dx, dy=dy)
s.note(180, 230, "OPTION A: USB_COM_VBUS stays completely isolated from main 5V/3V3 (routes ONLY to S06 USBLC6 Pin 5 + 100nF).")
sheets.append(s)

# S06: USB-COM ESD (USBLC6-2SC6)
s = SheetBuilder(6, "S06", "S06_USB_COM_ESD",
    "S06: USB-COM ESD PROTECTION (USBLC6-2SC6, OPTION A)",
    "Isolated USB_COM_VBUS -> Pin 5 + N_C0601(100nF) | PCB Order: J0501 -> U0601 -> U0701",
    "U0601", "C2827654", "USBLC6-2SC6")
s.add_comp("U0601", 520, 450, 0, False, lcsc_id="C2827654", value="USBLC6-2SC6", role="[PARENT] USB 2.0 ESD array (SOT-23-6)")
s.add_comp("N_C0601", 710, 395, 90, False, lcsc_id="C14663", value="100nF 50V X7R", role="[NEAR] USB_COM_VBUS clamp bypass (0603 Basic)")
s.stub_port("USB_DN", "U0601", "1", dx=-80, direction="BI")
s.stub_port("USB_DP", "U0601", "3", dx=-80, direction="BI")
s.stub_port("USB_DN", "U0601", "6", dx=100, direction="BI")
s.stub_port("USB_DP", "U0601", "4", dx=100, direction="BI")
s.stub_flag("GND", "U0601", "2", dx=-35)
s.wire("USB_COM_VBUS", ["U0601.5", [710, 450]])
s.wire("USB_COM_VBUS", [[710, 450], "N_C0601.1"])
pv = s.add_port("USB_COM_VBUS", 800, 450, direction="IN", name="P_USB_COM_VBUS_IN", rot=0)
s.wire("USB_COM_VBUS", [[710, 450], pv])
s.stub_flag("GND", "N_C0601", "2", dy=-30)
s.note(180, 300, "PCB ORDER: Route J0501 -> U0601 (Pin 1/6 DN, Pin 3/4 DP) -> U0701 with no bypass stub.")
sheets.append(s)

# S07: Main MCU CH32X035G8U6
s = SheetBuilder(7, "S07", "S07_MCU_CH32X035",
    "S07: MAIN MCU — CH32X035G8U6 (QFN-28, NO XTAL)",
    "48MHz HSI | NOT 5V-tolerant (VIN<=3.6V) | QFN-28 No HW RST | EPAD=Pin29 GND | ADX-BUS v5.0",
    "U0701", "C7437027", "CH32X035G8U6")
s.add_comp("U0701", 580, 470, 0, False, lcsc_id="C7437027", value="CH32X035G8U6", role="[PARENT] 32-bit RISC-V4C 48MHz MCU (62KB/20KB)")
# Power chain above U0701.2 (300, 520) so left NetPorts stay 100% unobstructed
s.add_comp("N_C0701", 230, 585, 90, False, lcsc_id="C14663", value="100nF 50V X7R", role="[NEAR] U0701.2 VDD HF bypass (0603 Basic)")
s.add_comp("NT0701", 170, 625, 0, False, reducer_device="ADX_RED_040_020", value="0.40->0.20mm", role="[REDUCER] 3V3 (0.40) -> 3V3_MCU (0.20) for QFN-28 0.201mm pad")
s.add_comp("N_C0702", 110, 585, 90, False, lcsc_id="C29823", value="4.7uF 50V X7R", role="[NEAR] U0701 VDD bulk on 3V3 side (1206 Basic)")
s.wire("3V3", ["NT0701.1", [110, 625]])
s.wire("3V3", [[110, 625], "N_C0702.1"])
f3m = s.add_flag("3V3", 60, 625, ftype="Power", name="F_3V3_MCU_IN")
s.wire("3V3", [[110, 625], f3m])
s.stub_flag("GND", "N_C0702", "2", dy=-30)
s.wire("3V3_MCU", ["NT0701.2", [230, 625]])
s.wire("3V3_MCU", [[230, 625], "N_C0701.1"])
s.wire("3V3_MCU", [[230, 625], [270, 625], [270, 520], "U0701.2"])
s.stub_flag("GND", "N_C0701", "2", dy=-30)
s.stub_flag("GND", "U0701", "29", dy=30)
# Left side
s.nc("U0701", "1", "PC15 unused")
s.stub_port("UF2_BOOT", "U0701", "3", dx=-50, direction="IN")
s.nc("U0701", "4", "PC3 unused (QFN-28 has NO HW RST)")
s.nc("U0701", "5", "PA0 unused")
s.stub_port("ADX_P01_AIN", "U0701", "6", dx=-50, direction="BI")
s.stub_port("ADX_P02_EXTCLK", "U0701", "7", dx=-50, direction="BI")
s.nc("U0701", "8", "PA3 unused (Note 3 ADC3)")
s.stub_port("ADX_P08_CS", "U0701", "9", dx=-50, direction="BI")
s.stub_port("ADX_P11_SCK", "U0701", "10", dx=-50, direction="BI")
s.stub_port("ADX_P10_MISO", "U0701", "11", dx=-50, direction="BI")
s.stub_port("ADX_P09_MOSI", "U0701", "12", dx=-50, direction="BI")
s.nc("U0701", "13", "PB0 unused")
s.nc("U0701", "14", "PB3 unused")
# Right side
s.nc("U0701", "15", "PB4 unused")
s.nc("U0701", "16", "PB1/PB5 internal short (Note 5) - MUST NC")
s.add_comp("R0701", 965, 365, 0, False, lcsc_id="C21190", value="1k 1%", role="USER1 LED resistor (0603 Basic)")
s.add_comp("LED0701", 1050, 365, 180, False, lcsc_id="C2296", value="KT-0805Y", role="USER1 Yellow LED (PB6, Active-HIGH)")
s.wire("MCU_LED1", ["U0701.17", [915, 420], [915, 365], "R0701.1"])
s.wire("LED_USER1_A", ["R0701.2", "LED0701.1"])
s.stub_flag("GND", "LED0701", "2", dx=25)
s.add_comp("R0702", 965, 290, 0, False, lcsc_id="C21190", value="1k 1%", role="USER2 LED resistor (0603 Basic)")
s.add_comp("LED0702", 1050, 290, 180, False, lcsc_id="C2296", value="KT-0805Y", role="USER2 Yellow LED (PB7, Active-HIGH)")
s.wire("MCU_LED2", ["U0701.18", [900, 430], [900, 290], "R0702.1"])
s.wire("LED_USER2_A", ["R0702.2", "LED0702.1"])
s.stub_flag("GND", "LED0702", "2", dx=25)
s.stub_port("ADX_P06_SCL", "U0701", "19", dx=55, direction="BI")
s.stub_port("ADX_P07_SDA", "U0701", "20", dx=55, direction="BI")
s.stub_port("ADX_P04_TX", "U0701", "21", dx=55, direction="BI")
s.stub_port("ADX_P05_RX", "U0701", "22", dx=55, direction="BI")
s.stub_port("ADX_P03_DE", "U0701", "23", dx=55, direction="BI")
s.stub_port("SDI_SWCLK", "U0701", "24", dx=55, direction="BI")
s.add_comp("R0703", 960, 565, 90, False, lcsc_id="C25804", value="10k 1%", role="SWDIO weak pull-up to 3V3 (0603 Basic)")
s.wire("SDI_SWDIO", ["U0701.25", [960, 500]])
s.wire("SDI_SWDIO", [[960, 500], "R0703.2"])
p_dio = s.add_port("SDI_SWDIO", 1030, 500, direction="BI", name="P_SDI_SWDIO", rot=0)
s.wire("SDI_SWDIO", [[960, 500], p_dio])
s.stub_flag("3V3", "R0703", "1", dy=25)
s.stub_port("USB_DN", "U0701", "26", dx=55, direction="BI")
s.stub_port("USB_DP", "U0701", "27", dx=55, direction="BI")
s.nc("U0701", "28", "PC14 unused")
s.note(180, 290, "CRITICAL: NOT 5V-tolerant (VIN<=VDD+0.3V). Note 3 batch errata: SW I2C on PB8/PB9; PA7 for SPI1_MOSI only.")
sheets.append(s)

# S08: UF2 BOOT SW
s = SheetBuilder(8, "S08", "S08_SW_UF2_BOOT",
    "S08: FRONT UF2 BOOT BUTTON (TS-1086EV-AR03526)",
    "PC0 pulled HIGH by R0801 (10k); pressed LOW to GND for UF2 bootloader",
    "SW0801", "C720474", "TS-1086EV-AR03526")
s.add_comp("SW0801", 560, 440, 0, False, lcsc_id="C720474", value="TS-1086EV-AR03526", role="[PARENT] Front UF2 BOOT tactile SW")
s.add_comp("R0801", 450, 505, 90, False, lcsc_id="C25804", value="10k 1%", role="UF2_BOOT pull-up to 3V3 (0603 Basic)")
s.wire("UF2_BOOT", ["SW0801.1", [450, 440]])
s.wire("UF2_BOOT", [[450, 440], "R0801.2"])
pu = s.add_port("UF2_BOOT", 370, 440, direction="OUT", name="P_UF2_BOOT_OUT", rot=180)
s.wire("UF2_BOOT", [[450, 440], pu])
s.stub_flag("3V3", "R0801", "1", dy=25)
s.stub_flag("GND", "SW0801", "2", dx=45)
s.stub_flag("GND", "SW0801", "3", dx=45, dy=-25)
s.stub_flag("GND", "SW0801", "4", dx=-45)
s.stub_flag("GND", "SW0801", "5", dx=0, dy=-40)
s.note(180, 310, "Verify C720474 pins 1-2 (contact) vs 3/4/5 (shell) on EasyEDA PCB footprint at G4.")
sheets.append(s)

# S09: ROM ISP BOOT SW (F-02 applied: 3V3 -> SW0901 -> R0901(1k, near U0701.27) -> USB_DP)
s = SheetBuilder(9, "S09", "S09_SW_ROM_BOOT",
    "S09: FRONT ROM ISP BOOT BUTTON (TS-1086EV-AR03526)",
    "F-02: 3V3 -> SW0901 -> R0901(1k near U0701.27) -> PC17 (USB_DP) | Shields USB_DP from SW cap & ESD",
    "SW0901", "C720474", "TS-1086EV-AR03526")
s.add_comp("SW0901", 490, 440, 0, False, lcsc_id="C720474", value="TS-1086EV-AR03526", role="[PARENT] Front ROM ISP BOOT tactile SW")
s.add_comp("R0901", 610, 440, 0, False, lcsc_id="C21190", value="1k 1%", role="Series resistor placed near U0701.27 (F-02: isolates SW cap & ESD from USB_DP)")
s.stub_flag("3V3", "SW0901", "1", dx=-45)
s.wire("ROM_BOOT_SW", ["SW0901.2", "R0901.1"])
s.stub_port("USB_DP", "R0901", "2", dx=65, direction="OUT")
s.stub_flag("GND", "SW0901", "3", dx=45, dy=-25)
s.stub_flag("GND", "SW0901", "4", dx=-45)
s.stub_flag("GND", "SW0901", "5", dx=0, dy=-40)
s.note(180, 310, "Datasheet V2.2 Note 8: PC17 HIGH at power-on enters unbrickable WCH ROM ISP.")
sheets.append(s)

# S10: ADX-BUS v5.0 20P Box Header (C9144)
s = SheetBuilder(10, "S10", "S10_BUS_IDC20P",
    "S10: ADX-BUS v5.0 20P RIGHT-ANGLE BOX HEADER (C9144)",
    "P01-P11 3.3V Signals | Coplanar GND Guards (1,3,5,11,16) | VBUS 4.5-5.5V 2A (17-20)",
    "CN1001", "C9144", "2.54-2*10PBent Header")
s.add_comp("CN1001", 560, 440, 0, False, lcsc_id="C9144", value="2.54-2*10PBent Header", role="[PARENT] ADX-BUS v5.0 Box Header (0.000mm pin match to C221002)")
for g in ["1", "3", "5", "11"]:
    s.stub_flag("GND", "CN1001", g, dx=-40)
s.stub_flag("GND", "CN1001", "16", dx=40)
for vp in ["17", "19"]:
    s.stub_flag("VBUS", "CN1001", vp, dx=-40)
for vp in ["18", "20"]:
    s.stub_flag("VBUS", "CN1001", vp, dx=40)
s.stub_port("ADX_P01_AIN", "CN1001", "2", dx=60, direction="BI")
s.stub_port("ADX_P02_EXTCLK", "CN1001", "4", dx=60, direction="BI")
s.stub_port("ADX_P03_DE", "CN1001", "6", dx=60, direction="BI")
s.stub_port("ADX_P04_TX", "CN1001", "7", dx=-60, direction="BI")
s.stub_port("ADX_P05_RX", "CN1001", "8", dx=60, direction="BI")
s.stub_port("ADX_P06_SCL", "CN1001", "9", dx=-60, direction="BI")
s.stub_port("ADX_P07_SDA", "CN1001", "10", dx=60, direction="BI")
s.stub_port("ADX_P08_CS", "CN1001", "12", dx=60, direction="BI")
s.stub_port("ADX_P09_MOSI", "CN1001", "13", dx=-60, direction="BI")
s.stub_port("ADX_P10_MISO", "CN1001", "14", dx=60, direction="BI")
s.stub_port("ADX_P11_SCK", "CN1001", "15", dx=-60, direction="BI")
s.note(180, 290, "ADX-BUS v5.0 (DO NOT mix with v4.x!). 8858 v0.2 placement: (44.0, 47.0) mm rot=180.")
sheets.append(s)

# S11: Onboard 1x4P SDI Debug Header
s = SheetBuilder(11, "S11", "S11_DBG_SDI_4P",
    "S11: ONBOARD 1x4P SDI DEBUG HEADER (C2905435)",
    "OSP-safe 2.54mm straight header for WCH-LinkE: 1=3V3, 2=GND, 3=SWDIO(PC18), 4=SWCLK(PC19)",
    "J1101", "C2905435", "KH-2.54PH180-1X4P-L11.5")
s.add_comp("J1101", 560, 440, 0, False, lcsc_id="C2905435", value="1x4P 2.54mm", role="[PARENT] OSP-safe onboard 2-wire SDI debug header")
s.stub_flag("3V3", "J1101", "1", dx=-40)
s.stub_flag("GND", "J1101", "2", dx=-40)
s.stub_port("SDI_SWDIO", "J1101", "3", dx=-60, direction="BI")
s.stub_port("SDI_SWCLK", "J1101", "4", dx=-60, direction="BI")
s.note(180, 310, "Pin order: 1=3V3, 2=GND, 3=SWDIO(PC18), 4=SWCLK(PC19). Label clearly on PCB silk.")
sheets.append(s)

con.close()

for s in sheets:
    d = PAGES_DIR / s.name
    d.mkdir(parents=True, exist_ok=True)
    out = d / "sheet.json"
    out.write_text(json.dumps(s.build(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"WROTE {out.relative_to(ROOT)} (comps={len(s.components)}, wires={len(s.wires)}, flags={len(s.net_flags)}, ports={len(s.net_ports)}, nc={len(s.intentional_nc)})")
