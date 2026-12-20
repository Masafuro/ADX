"""ADX 8858 v1 Phase 1 Parametric Slot-In Enclosure (build123d).

Target PCB: ADX Reference CARD v1 / CORE-U v4 (8858 v1 Form Factor)
  - Board outline : 88.0 x 58.0 mm, R=4.0 mm corner fillets (straight 80.0 x 50.0 mm), thickness 1.6 mm
  - M3 holes      : 4x Phi 3.30 mm at (+/-38.0, 6.0) and (+/-38.0, 52.0)
  - 20P IDC       : C221002 (Nextron Z-230011020209, Right-Angle Eject Header) at (0.0, 47.0), 180 deg (+Y)
                    body width 44.96 mm, Y in [44.46, 61.48], closed latches to Y=72.40, H=8.3 mm, THT leads -3.0 mm
  - Internal cable: 20P flat ribbon socket + bend enclosed inside rear duct (Y in [58.0, 85.0])
  - Front I/O     : CORE-U v4 Dual USB-C at X=-13.0 (COM), X=+27.0 (POW) [+1.5 mm overhang] + LEDs at X=-0.5, +14.5

Coordinate convention (unified with VERSO-2 enclosure):
  - X = 0 : PCB centerline (PCB spans X in [-44.0, +44.0])
  - Y = 0 : PCB front I/O edge (PCB spans Y in [0.0, +58.0]; outer enclosure Y in [-3.0, +87.0], total D=90.0 mm)
  - Z = 0 : Outer bottom face of enclosure (total H=24.0 mm)
  - Gerber/EasyEDA conversion: x = pcb_x - 44.0, y = pcb_y

BUILD_MODE options:
  - "shell"             : Main slot-in unibody shell (print upright on Y=-1 face -> ZERO supports!)
  - "front_plate_core_u": Interchangeable CORE-U front faceplate (Dual USB-C + 2x LED holes + PCB lock ribs)
  - "front_plate_blank" : Blank interchangeable front faceplate for custom CARDs
  - "rear_cover"        : Removable rear cover (optional flat-cable exit slot)
  - "cutaway"           : Sectioned assembly (top half of shell cut open to inspect PCB + IDC + cable clearances)
  - "assembly"          : Exploded overview (shell + PCB/IDC/cable dummy + offset front/rear plates)
"""

from OCP.OSD import OSD_ThreadPool

try:
    OSD_ThreadPool.DefaultPool_s().Init(1)
except Exception:
    pass

from build123d import *

# ---------------------------------------------------------------------------
# 1. Verified 8858 v1 PCB & Component Parameters (mm)
# ---------------------------------------------------------------------------
PCB_W = 88.0
PCB_L = 58.0
PCB_T = 1.6
PCB_R = 4.0

# C221002 Right-Angle Eject Header (Plan B: Y_c = 47.0 mm)
IDC_W = 44.96
IDC_BACK_Y = 44.46
IDC_FRONT_Y = 61.48
IDC_LATCH_Y = 72.40
IDC_H = 8.3
IDC_THT_DROP = 3.0
CABLE_MAX_Y = 83.5  # socket + 20P ribbon 90-deg bend envelope

# CORE-U v3/v4 Front Edge I/O (pcb_x - 44.0)
USB_COM_X = -13.0   # J0301 at pcb_x = 31.0 mm
USB_POW_X = +27.0   # J0601 at pcb_x = 71.0 mm
USB_OVERHANG = 1.5  # +1.0..+1.5 mm front protrusion target
USB_H = 3.2
LED_MCU_X = -0.5    # LED1301 at pcb_x = 43.5 mm
LED_SYS_X = +14.5   # LED1101 at pcb_x = 58.5 mm

# ---------------------------------------------------------------------------
# 2. Phase 1 Slim Slot-In Enclosure Dimensions (96.0 x 90.0 x H24.0 mm)
# ---------------------------------------------------------------------------
WALL_T = 2.0
PLATE_T = 2.0
OUTER_W = 96.0
OUTER_H = 24.0
INNER_W = OUTER_W - 2 * WALL_T  # 92.0 mm (X in [-46.0, +46.0])
INNER_H = OUTER_H - 2 * WALL_T  # 20.0 mm (Z in [2.0, 22.0])

Y_FRONT_INNER = -1.0            # 1.0 mm gap in front of PCB Y=0
Y_FRONT_OUTER = Y_FRONT_INNER - PLATE_T  # -3.0 mm
Y_REAR_INNER = 85.0             # 27.0 mm rear cable duct (85.0 - 58.0)
Y_REAR_OUTER = Y_REAR_INNER + PLATE_T    # +87.0 mm (Total outer D = 90.0 mm)
SHELL_LEN = Y_REAR_INNER - Y_FRONT_INNER # 86.0 mm

OUTER_CORNER_C = 3.0            # 45-deg C3.0 outer chamfer on 4 longitudinal edges (matches front/rear plates)
INNER_CORNER_C = 1.6            # 45-deg C1.6 inner chamfer (preserves >=2.1 mm diagonal wall thickness)

# Card Guide Slot (fits inside PCB 3.0 mm left/right keepout zones)
PCB_Z_BOT = WALL_T + 5.0        # Z = 7.0 mm (5.0 mm below PCB -> clears 3.0 mm THT leads by 2.0 mm)
PCB_Z_TOP = PCB_Z_BOT + PCB_T   # Z = 8.6 mm
SLOT_Z_CLR = 0.20               # +/- 0.20 mm -> 2.00 mm slot height
SLOT_Z_MIN = PCB_Z_BOT - SLOT_Z_CLR   # 6.8 mm
SLOT_Z_MAX = PCB_Z_TOP + SLOT_Z_CLR   # 8.8 mm
RAIL_RIB_T = 1.8                # upper & lower rail flange thickness
RAIL_Z_MIN = SLOT_Z_MIN - RAIL_RIB_T  # 5.0 mm
RAIL_Z_MAX = SLOT_Z_MAX + RAIL_RIB_T  # 10.6 mm
SLOT_BACK_X = 44.5              # +/-44.5 mm (89.0 mm slot floor span -> 0.5 mm lateral clearance/side)
RAIL_INNER_X = 41.5             # +/-41.5 mm (2.5 mm engagement inside 3.0 mm PCB keepout)
PCB_STOP_Y = 58.3               # 0.3 mm axial allowance behind PCB Y=58.0

# Plate Fastener Bosses (2x upper corners — zero interference with PCB/guides/IDC)
BOSS_X = 42.2                   # X = +/- 42.2 mm
BOSS_Z = 18.2                   # Z = 18.2 mm (well above PCB_Z_TOP = 8.6 mm)
BOSS_W = 7.6                    # boss extends from |X|=38.4 to 46.0
BOSS_H = 7.6                    # boss extends from Z=14.4 to 22.0
BOSS_DEPTH = 6.5                # Y depth of boss block (with 45-deg self-supporting slope on rear)
INSERT_HOLE_D = 4.6             # M3 heat-set brass insert hole (OD 5.0 mm)
INSERT_HOLE_DEPTH = 5.5
M3_CLR_D = 3.4                  # M3 screw clearance hole in plates
M3_CBORE_D = 6.2                # M3 socket head recess
M3_CBORE_DEPTH = 0.8

FIT_CLR = 0.25                  # FDM lip fit clearance per side
LIP_DEPTH = 1.4
REAR_CABLE_SLOT = globals().get("REAR_CABLE_SLOT", False)
ENABLE_TEXT = globals().get("ENABLE_TEXT", False)  # Disabled by default in headless Docker (no Fontconfig)


def make_shell_profile_sketch(w: float, h: float, c: float):
    """Helper: centered-in-X, bottom-at-Z=0 chamfered rectangle in XZ plane (Plane.XZ)."""
    # Note: on Plane.XZ, local X = world X, local Y = world Z (normal is -Y).
    with BuildSketch(Plane.XZ) as sk:
        with Locations((0.0, h / 2.0)):
            Rectangle(w, h)
        chamfer(vertices(), length=c)
    return sk.sketch


def build_shell() -> Part:
    """Main monocoque slot-in shell (Y in [-1.0, +85.0], print upright on Y=-1 face -> zero supports)."""
    with BuildPart() as p:
        # 1. Outer monocoque tube extruded along +Y from Y=-1.0 to Y=+85.0
        # Plane.XZ normal points in -Y, so extrude(-SHELL_LEN) goes in +Y!
        with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
            with Locations((0.0, OUTER_H / 2.0)):
                Rectangle(OUTER_W, OUTER_H)
            chamfer(vertices(), length=OUTER_CORNER_C)
        extrude(amount=-SHELL_LEN)

        # Hollow interior cavity
        with BuildSketch(Plane.XZ.offset(-(Y_FRONT_INNER - 0.5))):
            with Locations((0.0, WALL_T + INNER_H / 2.0)):
                Rectangle(INNER_W, INNER_H)
            chamfer(vertices(), length=INNER_CORNER_C)
        extrude(amount=-(SHELL_LEN + 1.0), mode=Mode.SUBTRACT)

        # 2. Left & Right Card Guide Rails (run cleanly from Y=-1.0 to Y=PCB_STOP_Y + 2.0)
        rail_len = (PCB_STOP_Y + 2.0) - Y_FRONT_INNER
        rail_x_w = (INNER_W / 2.0) - RAIL_INNER_X  # 4.5 mm solid block attached to inner wall
        rail_x_c = RAIL_INNER_X + rail_x_w / 2.0   # 43.75 mm
        rail_z_h = RAIL_Z_MAX - RAIL_Z_MIN         # 5.6 mm
        rail_z_c = (RAIL_Z_MIN + RAIL_Z_MAX) / 2.0 # 7.8 mm

        for side in (-1, 1):
            # Solid guide rail body
            with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
                with Locations((side * rail_x_c, rail_z_c)):
                    Rectangle(rail_x_w, rail_z_h)
            extrude(amount=-rail_len)

            # Subtract the 2.0 mm PCB guide slot (stops at Y = PCB_STOP_Y -> creates rear shoulder stop!)
            slot_w = SLOT_BACK_X - RAIL_INNER_X + 0.5  # cuts cleanly from inner rail face to |X|=44.5
            slot_x_c = (RAIL_INNER_X - 0.5 + SLOT_BACK_X) / 2.0
            slot_len = PCB_STOP_Y - Y_FRONT_INNER + 0.2
            with BuildSketch(Plane.XZ.offset(-(Y_FRONT_INNER - 0.2))):
                with Locations((side * slot_x_c, (SLOT_Z_MIN + SLOT_Z_MAX) / 2.0)):
                    Rectangle(slot_w, SLOT_Z_MAX - SLOT_Z_MIN)
            extrude(amount=-slot_len, mode=Mode.SUBTRACT)

        # 3. Upper-Corner M3 Heat-Set Insert Bosses (Front & Rear, self-supporting 45-deg rear taper)
        for side in (-1, 1):
            bx_c = side * (INNER_W / 2.0 - BOSS_W / 2.0)
            bz_c = (WALL_T + INNER_H) - BOSS_H / 2.0

            # Front boss (Y = -1.0 .. -1.0 + BOSS_DEPTH) — rests directly on build plate when printed upright
            with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
                with Locations((bx_c, bz_c)):
                    Rectangle(BOSS_W, BOSS_H)
            extrude(amount=-BOSS_DEPTH)

            # Rear boss (Y = Y_REAR_INNER - BOSS_DEPTH .. Y_REAR_INNER)
            y_rear_boss_start = Y_REAR_INNER - BOSS_DEPTH
            with BuildSketch(Plane.XZ.offset(-y_rear_boss_start)):
                with Locations((bx_c, bz_c)):
                    Rectangle(BOSS_W, BOSS_H)
            extrude(amount=-BOSS_DEPTH)

            # 45-deg self-supporting lead-in prism underneath rear boss (in +Y build direction)
            # Loft from a thin sliver at Y = y_rear_boss_start - BOSS_W to full boss at Y = y_rear_boss_start
            with BuildSketch(Plane.XZ.offset(-(y_rear_boss_start - BOSS_W))) as sk_tip:
                with Locations((side * (INNER_W / 2.0 - 0.3), bz_c)):
                    Rectangle(0.6, BOSS_H)
            with BuildSketch(Plane.XZ.offset(-y_rear_boss_start)) as sk_base:
                with Locations((bx_c, bz_c)):
                    Rectangle(BOSS_W, BOSS_H)
            loft([sk_tip.sketch, sk_base.sketch])

            # Subtract M3 heat-set insert holes on Front & Rear ends
            with BuildSketch(Plane.XZ.offset(-(Y_FRONT_INNER - 0.2))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(INSERT_HOLE_D / 2.0)
            extrude(amount=-(INSERT_HOLE_DEPTH + 0.2), mode=Mode.SUBTRACT)

            with BuildSketch(Plane.XZ.offset(-(Y_REAR_INNER + 0.2))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(INSERT_HOLE_D / 2.0)
            extrude(amount=(INSERT_HOLE_DEPTH + 0.2), mode=Mode.SUBTRACT)

        # 4. Subtle top-surface ventilation slots (above board center, avoiding boss zones) & ADX mark
        with BuildSketch(Plane.XY.offset(OUTER_H + 0.5)):
            for sy in (22.0, 30.0, 38.0):
                with Locations((0.0, sy)):
                    SlotOverall(46.0, 2.2)
        extrude(amount=-(WALL_T + 1.0), mode=Mode.SUBTRACT)

        if ENABLE_TEXT:
            with BuildSketch(Plane.XY.offset(OUTER_H)):
                with Locations((0.0, 62.0)):
                    Text("ADX 8858", font_size=6.0)
            extrude(amount=-0.45, mode=Mode.SUBTRACT)

    return p.part


def build_front_plate(variant: str = "core_u") -> Part:
    """Interchangeable front faceplate (Y in [-3.0, -1.0]) with PCB axial retention pads."""
    with BuildPart() as p:
        # Outer plate face (Y = -3.0 .. -1.0)
        with BuildSketch(Plane.XZ.offset(-Y_FRONT_OUTER)):
            with Locations((0.0, OUTER_H / 2.0)):
                Rectangle(OUTER_W, OUTER_H)
            chamfer(vertices(), length=OUTER_CORNER_C)
        extrude(amount=-PLATE_T)

        # Bottom registration lip (engages lower inner cavity floor to prevent bottom flex -> 3-point lock!)
        lip_w = INNER_W - 2 * FIT_CLR - 12.0  # stays clear of guide rails
        with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
            with Locations((0.0, WALL_T + FIT_CLR + 1.2)):
                Rectangle(lip_w, 2.4)
        extrude(amount=-LIP_DEPTH)

        # Top registration lip (fits cleanly between the two upper screw bosses)
        top_lip_w = 2 * (INNER_W / 2.0 - BOSS_W - 1.5)  # ~73.8 mm
        with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
            with Locations((0.0, WALL_T + INNER_H - FIT_CLR - 1.2)):
                Rectangle(top_lip_w, 2.4)
        extrude(amount=-LIP_DEPTH)

        # PCB Axial Retention Pads (presses gently against PCB front edge at X = +/-38.5 mm, outside 66mm I/O Edge!)
        # Spans Y = -1.0 to Y = -0.15 (leaves 0.15 mm assembly tolerance against PCB Y = 0.0)
        for side in (-1, 1):
            with BuildSketch(Plane.XZ.offset(-Y_FRONT_INNER)):
                with Locations((side * 38.5, (PCB_Z_BOT + PCB_Z_TOP) / 2.0)):
                    Rectangle(3.2, 3.6)
            extrude(amount=-0.85)

        # 2x M3 mounting screw holes with shallow counterbore (upper corners)
        for side in (-1, 1):
            with BuildSketch(Plane.XZ.offset(-(Y_FRONT_OUTER - 0.2))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(M3_CLR_D / 2.0)
            extrude(amount=-(PLATE_T + 1.0), mode=Mode.SUBTRACT)

            with BuildSketch(Plane.XZ.offset(-(Y_FRONT_OUTER - 0.1))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(M3_CBORE_D / 2.0)
            extrude(amount=-(M3_CBORE_DEPTH + 0.1), mode=Mode.SUBTRACT)

        # CORE-U specific cutouts: Dual USB-C + 2x LED light holes + front labels
        if variant == "core_u":
            usb_z_c = PCB_Z_TOP + USB_H / 2.0  # 10.2 mm
            for ux in (USB_COM_X, USB_POW_X):
                with BuildSketch(Plane.XZ.offset(-(Y_FRONT_OUTER - 0.5))):
                    with Locations((ux, usb_z_c)):
                        RectangleRounded(11.4, 5.6, 2.0)
                extrude(amount=-(PLATE_T + 2.0), mode=Mode.SUBTRACT)

            # LED windows (MCU amber + SYS RGB)
            for lx in (LED_MCU_X, LED_SYS_X):
                with BuildSketch(Plane.XZ.offset(-(Y_FRONT_OUTER - 0.5))):
                    with Locations((lx, usb_z_c)):
                        Circle(1.6)
                extrude(amount=-(PLATE_T + 2.0), mode=Mode.SUBTRACT)

            if ENABLE_TEXT:
                with BuildSketch(Plane.XZ.offset(-Y_FRONT_OUTER)):
                    with Locations((USB_COM_X, 16.5)):
                        Text("COM", font_size=3.2)
                    with Locations((USB_POW_X, 16.5)):
                        Text("POW", font_size=3.2)
                    with Locations((LED_MCU_X, 16.0)):
                        Text("M", font_size=2.6)
                    with Locations((LED_SYS_X, 16.0)):
                        Text("S", font_size=2.6)
                extrude(amount=-0.45, mode=Mode.SUBTRACT)

    return p.part


def build_rear_cover(cable_slot: bool = REAR_CABLE_SLOT) -> Part:
    """Removable rear cover (Y in [85.0, 87.0]) enclosing the 27 mm internal IDC cable duct."""
    with BuildPart() as p:
        # Outer rear plate (Y = 85.0 .. 87.0)
        with BuildSketch(Plane.XZ.offset(-Y_REAR_INNER)):
            with Locations((0.0, OUTER_H / 2.0)):
                Rectangle(OUTER_W, OUTER_H)
            chamfer(vertices(), length=OUTER_CORNER_C)
        extrude(amount=-PLATE_T)

        # Bottom & Top registration lips protruding inward (-Y into shell cavity)
        lip_w = INNER_W - 2 * FIT_CLR - 4.0
        with BuildSketch(Plane.XZ.offset(-Y_REAR_INNER)):
            with Locations((0.0, WALL_T + FIT_CLR + 1.2)):
                Rectangle(lip_w, 2.4)
        extrude(amount=LIP_DEPTH)

        top_lip_w = 2 * (INNER_W / 2.0 - BOSS_W - 1.5)
        with BuildSketch(Plane.XZ.offset(-Y_REAR_INNER)):
            with Locations((0.0, WALL_T + INNER_H - FIT_CLR - 1.2)):
                Rectangle(top_lip_w, 2.4)
        extrude(amount=LIP_DEPTH)

        # 2x M3 mounting holes
        for side in (-1, 1):
            with BuildSketch(Plane.XZ.offset(-(Y_REAR_OUTER + 0.2))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(M3_CLR_D / 2.0)
            extrude(amount=(PLATE_T + 1.0), mode=Mode.SUBTRACT)

            with BuildSketch(Plane.XZ.offset(-(Y_REAR_OUTER + 0.1))):
                with Locations((side * BOSS_X, BOSS_Z)):
                    Circle(M3_CBORE_D / 2.0)
            extrude(amount=(M3_CBORE_DEPTH + 0.1), mode=Mode.SUBTRACT)

        # Optional 20P flat ribbon external pass-through slot
        if cable_slot:
            with BuildSketch(Plane.XZ.offset(-(Y_REAR_OUTER + 0.5))):
                with Locations((0.0, 11.5)):
                    SlotOverall(28.0, 3.2)
            extrude(amount=(PLATE_T + 2.0), mode=Mode.SUBTRACT)

    return p.part


def build_dummy_pcb_assembly() -> Part:
    """Accurate 8858 v1 PCB + C221002 Right-Angle Eject Header + IDC Cable Envelope + Dual USB-C."""
    with BuildPart() as p:
        # 88 x 58 mm PCB with R=4.0 mm corner fillets
        with BuildSketch(Plane.XY.offset(PCB_Z_BOT)):
            with Locations((0.0, PCB_L / 2.0)):
                RectangleRounded(PCB_W, PCB_L, PCB_R)
        extrude(amount=PCB_T)

        # 4x M3 mounting holes
        with BuildSketch(Plane.XY.offset(PCB_Z_BOT - 0.5)):
            with Locations((-38.0, 6.0), (38.0, 6.0), (-38.0, 52.0), (38.0, 52.0)):
                Circle(1.65)
        extrude(amount=PCB_T + 1.0, mode=Mode.SUBTRACT)

        # C221002 Main Shroud Body (44.96 x 17.02 x H8.3 mm)
        with BuildSketch(Plane.XY.offset(PCB_Z_TOP)):
            with Locations((0.0, (IDC_BACK_Y + IDC_FRONT_Y) / 2.0)):
                Rectangle(IDC_W, IDC_FRONT_Y - IDC_BACK_Y)
        extrude(amount=IDC_H)

        # C221002 Closed Ejector Latches (left/right ears to Y=72.40)
        for side in (-1, 1):
            with BuildSketch(Plane.XY.offset(PCB_Z_TOP + 0.5)):
                with Locations((side * 19.05, (IDC_FRONT_Y + IDC_LATCH_Y) / 2.0)):
                    Rectangle(2.6, IDC_LATCH_Y - IDC_FRONT_Y)
            extrude(amount=6.8)

        # C221002 THT solder leads envelope below PCB (3.0 mm drop)
        with BuildSketch(Plane.XY.offset(PCB_Z_BOT)):
            with Locations((0.0, 47.0)):
                Rectangle(24.0, 4.0)
        extrude(amount=-IDC_THT_DROP)

        # Mated 20P IDC Female Socket + Flat Ribbon Bend Envelope (to Y=83.5 mm)
        with BuildSketch(Plane.XY.offset(PCB_Z_TOP + 1.0)):
            with Locations((0.0, (57.5 + 71.5) / 2.0)):
                Rectangle(30.4, 14.0)
        extrude(amount=6.5)
        with BuildSketch(Plane.XY.offset(PCB_Z_TOP + 2.5)):
            with Locations((0.0, (71.5 + CABLE_MAX_Y) / 2.0)):
                Rectangle(25.4, CABLE_MAX_Y - 71.5)
        extrude(amount=3.5)

        # Dual USB-C Connectors (protruding +1.5 mm past Y=0)
        for ux in (USB_COM_X, USB_POW_X):
            with BuildSketch(Plane.XY.offset(PCB_Z_TOP)):
                with Locations((ux, 3.65 - USB_OVERHANG)):
                    Rectangle(9.0, 7.3)
            extrude(amount=USB_H)

    return p.part


BUILD_MODE = globals().get("BUILD_MODE", "assembly")

shell = build_shell()
front_core = build_front_plate("core_u")
front_blank = build_front_plate("blank")
rear = build_rear_cover(REAR_CABLE_SLOT)
dummy = build_dummy_pcb_assembly()

# Mathematical Interference Check (must be 0.000 mm^3!)
if BUILD_MODE in ("assembly", "cutaway"):
    pairs = [
        ("shell", shell, "PCB_ASM", dummy),
        ("front_core_u", front_core, "PCB_ASM", dummy),
        ("rear_cover", rear, "PCB_ASM", dummy),
        ("shell", shell, "front_core_u", front_core),
        ("shell", shell, "rear_cover", rear),
    ]
    for n1, p1, n2, p2 in pairs:
        inter = p1 & p2
        vol = sum(s.volume for s in inter.solids()) if inter else 0.0
        print(f"INTERFERENCE_CHECK {n1} vs {n2}: {vol:.4f} mm^3")

if BUILD_MODE == "shell":
    result = shell
elif BUILD_MODE == "front_plate_core_u":
    result = front_core
elif BUILD_MODE == "front_plate_blank":
    result = front_blank
elif BUILD_MODE == "rear_cover":
    result = rear
elif BUILD_MODE == "cutaway":
    # Cut top half (Z > 15.5) of shell open so internal PCB + C221002 + cable clearance is clearly visible!
    with BuildPart() as cutter:
        with BuildSketch(Plane.XY.offset(15.5)):
            with Locations((0.0, 42.0)):
                Rectangle(110.0, 100.0)
        extrude(amount=15.0)
    shell_cut = shell - cutter.part
    result = Compound(children=[shell_cut, dummy, front_core, rear])
else:
    # Exploded assembly view: front plate slid forward -14mm, rear cover slid back +14mm
    result = Compound(children=[
        shell,
        dummy,
        front_core.move(Location((0.0, -14.0, 0.0))),
        rear.move(Location((0.0, +14.0, 0.0))),
    ])
