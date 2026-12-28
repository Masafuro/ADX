"""ADX 8858 v0.2 — 3-Slot Rail + Snap-Fit Prototype (v2, unified 7.4 mm finger clearance).

Revision from v1_3slot (based on physical print result/memo.md):
  - Physical v1_3slot feedback: "スライドノッチの最下段がせまい。上の2段と同じくらいのスペースにした方が良さそう。"
  - Root cause in v1_3slot:
      * Slot 1 / Slot 2 arm-bottom to lower insert-boss-top = 7.40 mm (5.80 mm at full 1.6 mm flex)
      * Slot 0 arm-bottom to bottom inner wall (Z=3.0)     = 2.60 mm (1.00 mm at full 1.6 mm flex)
  - Fix in v2_3slot:
      * Raise BASE_UNDER_PCB from 6.00 mm -> 10.80 mm (+4.80 mm)
      * All 3 slots now have EXACTLY 7.40 mm normal / 5.80 mm full-flex finger clearance below the arm!
      * Outer height becomes 85.8 mm (still well under 100 mm in all 3 axes: 94.8 x 69.9 x 85.8 mm).
  - Unchanged from v1_3slot:
      * Rail grooves, M3 snap-fit arms & pins, front panel clearance (Option A),
        rear 49.0 mm IDC escape opening, 5.0 x 5.0 mm rear 45-deg chamfers + inner bevel ribs,
        and 6x M3 heat-set insert bosses.
      * IDC ribbon cable length optimization is deferred to a later revision.

Print orientation:
  - Lay rear face (Y = Y_REAR) flat on the build plate -> ZERO supports needed!

Coordinate system (mm):
  - X = 0 .. 88.0 : PCB width (groove floor X = -0.4 .. +88.4, outer shell X = -3.4 .. +91.4)
  - Y = 0 .. 58.0 : PCB depth (Y = 0 front I/O edge, Y = 58 rear IDC edge)
  - Z = 0         : Outer bottom face of enclosure
"""

from OCP.OSD import OSD_ThreadPool

try:
    OSD_ThreadPool.DefaultPool_s().Init(1)
except Exception:
    pass

from build123d import *

# ---------------------------------------------------------------------------
# 1. Core Parameters (inherited from physically verified adx_enc_v0.step)
# ---------------------------------------------------------------------------
PCB_W = 88.0
PCB_L = 58.0
PCB_T = 1.6
PCB_R = 4.0
M3_HOLE_D = 3.30
M3_FRONT_XY = [(6.0, 6.0), (82.0, 6.0)]
M3_REAR_XY = [(6.0, 52.0), (82.0, 52.0)]

# Rail groove (exact adx_enc_v0 field-tested values)
GROOVE_Z_CLR = 0.40       # +/- 0.40 mm -> 2.40 mm groove height
GROOVE_X_CLR = 0.40       # +/- 0.40 mm -> 88.80 mm groove floor span
RAIL_ENGAGE_X = 3.00      # rail lip reaches X=3.0 and X=85.0 (matches 8858 keepout)
RAIL_FLANGE_T = 3.00      # upper/lower rail lip thickness (exact v0 rigidity)
WALL_T = 3.00             # outer shell wall thickness (exact v0 rigidity)
REAR_CLR_Y = 0.40         # stop face at Y = 58.4 mm

# Snap-fit arm & pin (exact adx_enc_v0 field-tested values, mirrored to Y=0 front)
ARM_X_IN = 4.00           # left arm spans X in [4.0, 8.0] (1.0 mm gap to rail lip X=3.0)
ARM_W = 4.00
ARM_T = 2.00
ARM_Z_BOT_REL = -3.40     # relative to PCB bottom face (flexes down to -5.00 mm)
ARM_Y_FRONT = -1.50       # exact v0 +1.50 mm finger tab beyond rail/PCB Y=0 (1.00 mm clear of flat front panel at Y=-2.5)
RAIL_Y_FRONT = 0.00       # rail front edge flush with PCB Y=0 (exact v0 style)
ARM_Y_STRAIGHT_END = 23.0 # gusset starts here
ARM_Y_ROOT = 35.0         # merges into rail inner face X=3.0
PIN_Y = 6.00              # aligns exactly with front M3 hole Y=6.00
PIN_X_LEFT = 6.00         # aligns exactly with front M3 hole X=6.00

# Stack & Enclosure (all 3 dims < 100 mm!)
SLOT_COUNT = 3
SLOT_PITCH = 25.0         # generous 25.0 mm pitch (5.8 mm air even at full 1.6 mm flex)
BASE_UNDER_PCB = 10.80    # v2 fix: raised from 6.00 -> 10.80 mm so Slot 0 gets 7.40 mm normal / 5.80 mm flex clearance (matches Slot 1/2!)
TOP_ABOVE_PCB = 17.40     # matches 25.0 mm cell (4.80 mm above Slot 2 boss top)
Y_FRONT_FACE = -2.50      # 1.00 mm clear in front of ARM_Y_FRONT=-1.50 & +1.0..+1.5 mm USB-C overhang
REAR_BAR_DEPTH = 9.00     # rear frame pillar thickness (Y = 58.4 .. 67.4)
Y_REAR_OUTER = PCB_L + REAR_CLR_Y + REAR_BAR_DEPTH  # 67.4 mm
REAR_CHAMFER = 5.00       # 5.0 x 5.0 mm 45-deg chamfer on rear top & bottom edges (v0 style)
REAR_INNER_BEVEL_START_Y = Y_REAR_OUTER - REAR_CHAMFER - 1.0  # 61.4 mm -> 2.83 mm diagonal wall thickness

# IDC Escape Opening (C221002 width = 44.96 mm -> 49.0 mm generous opening)
IDC_OPEN_W = 49.00        # X in [19.5, 68.5] (+2.02 mm margin per side)
IDC_OPEN_X_MIN = (PCB_W - IDC_OPEN_W) / 2.0
IDC_OPEN_X_MAX = (PCB_W + IDC_OPEN_W) / 2.0

# Front-panel M3 Heat-Set Insert Bosses (1 pair per slot, upper corner zone)
BOSS_W = 7.60             # spans X = -0.4 .. +7.2 (left), X = 80.8 .. 88.4 (right)
BOSS_H = 7.60             # 1.5 mm radial wall around Phi 4.6 insert hole
BOSS_DEPTH = 9.00         # Y = -2.5 .. +6.5 (plus 45-deg self-supporting rear slope)
BOSS_Z_ABOVE_PCB_TOP = 5.00  # starts +5.0 mm above PCB top (clears washer & M3 pin)
INSERT_D = 4.60           # M3 brass heat-set insert hole (OD 5.0 mm)
INSERT_DEPTH = 6.00

# Derived outer bounds
X_GROOVE_L = -GROOVE_X_CLR               # -0.4
X_GROOVE_R = PCB_W + GROOVE_X_CLR        # 88.4
X_OUTER_L = X_GROOVE_L - WALL_T          # -3.4
X_OUTER_R = X_GROOVE_R + WALL_T          # 91.4 -> total width = 94.8 mm
OUTER_W = X_OUTER_R - X_OUTER_L

PCB_Z_BOTTOMS = [WALL_T + BASE_UNDER_PCB + i * SLOT_PITCH for i in range(SLOT_COUNT)]
# [13.8, 38.8, 63.8]
OUTER_H = PCB_Z_BOTTOMS[-1] + PCB_T + TOP_ABOVE_PCB + WALL_T  # 85.8 mm
OUTER_LEN = Y_REAR_OUTER - Y_FRONT_FACE  # 69.9 mm

OUTER_CHAMFER = 1.5       # subtle clean longitudinal edge chamfer


def build_snap_arm(side: str, z_pcb_bot: float) -> Part:
    """Build exact adx_enc_v0 cantilever snap-fit arm + stepped M3 pin."""
    z_bot = z_pcb_bot + ARM_Z_BOT_REL
    z_top = z_bot + ARM_T

    # 2D arm footprint in XY plane (built for left side, mirrored for right)
    pts_left = [
        (ARM_X_IN, ARM_Y_FRONT),
        (ARM_X_IN + ARM_W, ARM_Y_FRONT),
        (ARM_X_IN + ARM_W, ARM_Y_STRAIGHT_END),
        (ARM_X_IN + ARM_W - 0.05, ARM_Y_STRAIGHT_END + 0.05),
        (RAIL_ENGAGE_X - 0.05, ARM_Y_ROOT),
        (RAIL_ENGAGE_X - 0.05, ARM_Y_STRAIGHT_END + 1.0),
        (ARM_X_IN, ARM_Y_STRAIGHT_END),
    ]
    if side == "left":
        pts = pts_left
        pin_x = PIN_X_LEFT
    else:
        pts = list(reversed([(PCB_W - x, y) for x, y in pts_left]))
        pin_x = PCB_W - PIN_X_LEFT

    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z_bot)):
            Polygon(*pts, align=None)
        extrude(amount=ARM_T)

        # Stepped M3 snap-fit pin centered at (6.0 / 82.0, 6.0)
        # Base taper (Phi 3.2 -> 2.4 over 0.4 mm), shaft (Phi 2.4 over 2.2 mm),
        # tip lead-in (Phi 2.4 -> 1.6 over 0.4 mm -> flush at PCB top Z_pcb_bot + 1.6)
        with Locations((pin_x, PIN_Y, z_top)):
            Cone(bottom_radius=1.6, top_radius=1.2, height=0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations((0, 0, 0.4)):
                Cylinder(radius=1.2, height=2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
            with Locations((0, 0, 2.6)):
                Cone(bottom_radius=1.2, top_radius=0.8, height=0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))

    return bp.part


def build_insert_boss(side: str, z_boss_bot: float) -> Part:
    """Front-panel M3 heat-set insert boss with 45-deg self-supporting rear slope."""
    y0 = Y_FRONT_FACE
    y1 = y0 + BOSS_DEPTH
    y_slope_end = y1 + BOSS_W  # 45-deg slope back to side groove wall (zero supports!)

    # Left side footprint in XY plane
    pts_left = [
        (X_GROOVE_L - 0.05, y0),
        (X_GROOVE_L + BOSS_W, y0),
        (X_GROOVE_L + BOSS_W, y1),
        (X_GROOVE_L - 0.05, y_slope_end),
    ]
    if side == "left":
        pts = pts_left
        insert_x = X_GROOVE_L + BOSS_W / 2.0  # 3.4 mm
    else:
        pts = list(reversed([(PCB_W - x, y) for x, y in pts_left]))
        insert_x = PCB_W - (X_GROOVE_L + BOSS_W / 2.0)  # 84.6 mm

    insert_z = z_boss_bot + BOSS_H / 2.0

    with BuildPart() as bp:
        with BuildSketch(Plane.XY.offset(z_boss_bot)):
            Polygon(*pts, align=None)
        extrude(amount=BOSS_H)

        # Drill M3 heat-set insert pocket facing front (-Y)
        with BuildSketch(Plane.XZ.offset(-y0)):
            with Locations((insert_x, insert_z)):
                Circle(INSERT_D / 2.0)
        extrude(amount=-INSERT_DEPTH, mode=Mode.SUBTRACT)

    return bp.part


def build_enclosure() -> Part:
    y_stop = PCB_L + REAR_CLR_Y  # 58.4

    with BuildPart() as bp:
        # 1. Outer hollow rectangular tube (front face to rear face)
        with BuildSketch(Plane.XZ.offset(-Y_FRONT_FACE)):
            with Locations((PCB_W / 2.0, OUTER_H / 2.0)):
                Rectangle(OUTER_W, OUTER_H)
            with Locations((PCB_W / 2.0, OUTER_H / 2.0)):
                Rectangle(X_GROOVE_R - X_GROOVE_L, OUTER_H - 2 * WALL_T, mode=Mode.SUBTRACT)
        extrude(amount=-OUTER_LEN)

        # 1b. Reinforce inner rear top/bottom edges with 45-deg bevels BEFORE outer chamfer
        #     so diagonal wall thickness stays ~2.83 mm everywhere (zero thinning!)
        y_in_b0 = REAR_INNER_BEVEL_START_Y  # 61.4
        y_in_b1 = Y_REAR_OUTER - 1.0        # 66.4
        y_in_b2 = Y_REAR_OUTER              # 67.4
        bot_rib_pts = [
            (y_in_b0, WALL_T),
            (y_in_b2, WALL_T),
            (y_in_b2, WALL_T + REAR_CHAMFER),
            (y_in_b1, WALL_T + REAR_CHAMFER),
        ]
        top_rib_pts = [
            (y_in_b0, OUTER_H - WALL_T),
            (y_in_b2, OUTER_H - WALL_T),
            (y_in_b2, OUTER_H - WALL_T - REAR_CHAMFER),
            (y_in_b1, OUTER_H - WALL_T - REAR_CHAMFER),
        ]
        with BuildSketch(Plane.YZ.offset(X_GROOVE_L - 0.05)):
            Polygon(*bot_rib_pts, align=None)
            Polygon(*top_rib_pts, align=None)
        extrude(amount=(X_GROOVE_R - X_GROOVE_L) + 0.10)

        # 2. Rear pillars with 49.0 mm central IDC escape opening
        with BuildSketch(Plane.XZ.offset(-y_stop)):
            lw = IDC_OPEN_X_MIN - X_GROOVE_L
            rw = X_GROOVE_R - IDC_OPEN_X_MAX
            with Locations((X_GROOVE_L + lw / 2.0, OUTER_H / 2.0)):
                Rectangle(lw, OUTER_H - 2 * WALL_T)
            with Locations((IDC_OPEN_X_MAX + rw / 2.0, OUTER_H / 2.0)):
                Rectangle(rw, OUTER_H - 2 * WALL_T)
        extrude(amount=-REAR_BAR_DEPTH)

        # 2b. Apply 5.0 x 5.0 mm 45-deg outer chamfers on BOTH rear bottom & rear top edges
        #     (done AFTER rear pillars so pillars are beveled seamlessly too!)
        cut_bot = [
            (Y_REAR_OUTER - REAR_CHAMFER - 0.5, -0.5),
            (Y_REAR_OUTER + 0.5, -0.5),
            (Y_REAR_OUTER + 0.5, REAR_CHAMFER + 0.5),
        ]
        cut_top = [
            (Y_REAR_OUTER - REAR_CHAMFER - 0.5, OUTER_H + 0.5),
            (Y_REAR_OUTER + 0.5, OUTER_H + 0.5),
            (Y_REAR_OUTER + 0.5, OUTER_H - REAR_CHAMFER - 0.5),
        ]
        with BuildSketch(Plane.YZ.offset(X_OUTER_L - 0.5)):
            Polygon(*cut_bot, align=None)
            Polygon(*cut_top, align=None)
        extrude(amount=OUTER_W + 1.0, mode=Mode.SUBTRACT)

        # 3. Left & Right card guide rails (all 3 slots, running RAIL_Y_FRONT=0.0 -> y_stop=58.4, exact v0 style!)
        rail_len = y_stop - RAIL_Y_FRONT
        rail_w_l = RAIL_ENGAGE_X - X_GROOVE_L  # 3.4 mm
        rail_h_flange = RAIL_FLANGE_T
        with BuildSketch(Plane.XZ.offset(-RAIL_Y_FRONT)):
            for z_bot in PCB_Z_BOTTOMS:
                gz_bot = z_bot - GROOVE_Z_CLR
                gz_top = z_bot + PCB_T + GROOVE_Z_CLR
                # Lower flange (left & right)
                with Locations((X_GROOVE_L + rail_w_l / 2.0, gz_bot - rail_h_flange / 2.0)):
                    Rectangle(rail_w_l + 0.1, rail_h_flange)
                with Locations((X_GROOVE_R - rail_w_l / 2.0, gz_bot - rail_h_flange / 2.0)):
                    Rectangle(rail_w_l + 0.1, rail_h_flange)
                # Upper flange (left & right)
                with Locations((X_GROOVE_L + rail_w_l / 2.0, gz_top + rail_h_flange / 2.0)):
                    Rectangle(rail_w_l + 0.1, rail_h_flange)
                with Locations((X_GROOVE_R - rail_w_l / 2.0, gz_top + rail_h_flange / 2.0)):
                    Rectangle(rail_w_l + 0.1, rail_h_flange)
        extrude(amount=-rail_len)

        # 4. Snap-fit arms (3 slots x 2 sides = 6 arms)
        for z_bot in PCB_Z_BOTTOMS:
            bp.part = bp.part + build_snap_arm("left", z_bot) + build_snap_arm("right", z_bot)

        # 5. Front-panel M3 heat-set insert bosses (3 slots x 2 sides = 6 bosses)
        for z_bot in PCB_Z_BOTTOMS:
            z_boss_bot = z_bot + PCB_T + BOSS_Z_ABOVE_PCB_TOP
            bp.part = bp.part + build_insert_boss("left", z_boss_bot) + build_insert_boss("right", z_boss_bot)

    return bp.part.clean()


def build_dummy_pcb_with_idc(z_bot: float) -> Compound:
    """Exact 8858 v0.2 dummy PCB + C221002 Right-Angle IDC + cable bend envelope."""
    with BuildPart() as pcb_bp:
        with BuildSketch(Plane.XY.offset(z_bot)):
            with Locations((PCB_W / 2.0, PCB_L / 2.0)):
                Rectangle(PCB_W, PCB_L)
            fillet(vertices(), radius=PCB_R)
            for hx, hy in M3_FRONT_XY + M3_REAR_XY:
                with Locations((hx, hy)):
                    Circle(M3_HOLE_D / 2.0, mode=Mode.SUBTRACT)
        extrude(amount=PCB_T)

    # C221002 body (W=44.96, Y in [44.46, 61.48], H=8.3)
    with BuildPart() as idc_bp:
        with Locations((PCB_W / 2.0, (44.46 + 61.48) / 2.0, z_bot + PCB_T + 8.3 / 2.0)):
            Box(44.96, 61.48 - 44.46, 8.3)

    return Compound([pcb_bp.part, idc_bp.part])


if __name__ == "__main__":
    enc = build_enclosure()
    bb = enc.bounding_box()
    print(f"ENCLOSURE BBOX: {bb.size.X:.2f} (W) x {bb.size.Y:.2f} (D) x {bb.size.Z:.2f} (H) mm")
    print(f"SOLID_COUNT={len(enc.solids())}, IS_VALID={enc.is_valid}, VOL={enc.volume:.1f} mm3")
    print(f"PCB_Z_BOTTOMS={PCB_Z_BOTTOMS}")
    print(f"IDC_OPENING: X=[{IDC_OPEN_X_MIN:.2f}..{IDC_OPEN_X_MAX:.2f}] (W={IDC_OPEN_W:.2f} mm)")

    # Print finger clearance verification under each snap-fit arm
    for i, z_bot in enumerate(PCB_Z_BOTTOMS):
        arm_bot = z_bot + ARM_Z_BOT_REL
        arm_bot_flex = arm_bot - PCB_T
        below_z = WALL_T if i == 0 else (PCB_Z_BOTTOMS[i - 1] + PCB_T + BOSS_Z_ABOVE_PCB_TOP + BOSS_H)
        print(
            f"SLOT {i}: PCB_Z=[{z_bot:.2f}..{z_bot+PCB_T:.2f}], "
            f"ARM_BOT={arm_bot:.2f} (flex {arm_bot_flex:.2f}), "
            f"BELOW_Z={below_z:.2f}, "
            f"CLEAR_NORM={arm_bot - below_z:.2f} mm, "
            f"CLEAR_FLEX={arm_bot_flex - below_z:.2f} mm"
        )

    # Interference checks against dummy PCBs, IDC+cable envelope, and flat front panel
    total_int = 0.0
    for i, z_bot in enumerate(PCB_Z_BOTTOMS):
        pcb_idc = build_dummy_pcb_with_idc(z_bot)
        with BuildPart() as cab_bp:
            with Locations((PCB_W / 2.0, (61.48 + 83.5) / 2.0, z_bot + PCB_T + 8.3 / 2.0)):
                Box(44.96, 83.5 - 61.48, 8.3)
        for label, solid in [("PCB", pcb_idc.solids()[0]), ("IDC", pcb_idc.solids()[1]), ("CABLE_ENV", cab_bp.part)]:
            inter = enc & solid
            vol = inter.volume if inter is not None else 0.0
            total_int += vol
            print(f"INTERFERENCE SLOT {i} {label}: {vol:.6f} mm3")

    with BuildPart() as panel_bp:
        with Locations((PCB_W / 2.0, Y_FRONT_FACE - 1.0, OUTER_H / 2.0)):
            Box(OUTER_W, 2.0, OUTER_H)
    p_inter = enc & panel_bp.part
    p_vol = p_inter.volume if p_inter is not None else 0.0
    total_int += p_vol
    print(f"INTERFERENCE FRONT_PANEL: {p_vol:.6f} mm3")
    print(f"TOTAL_INTERFERENCE: {total_int:.6f} mm3")

    # Bed contact area at Y = Y_REAR_OUTER
    rear_faces = [f for f in enc.faces() if abs(f.center().Y - Y_REAR_OUTER) < 1e-3]
    bed_area = sum(f.area for f in rear_faces)
    print(f"BED_CONTACT_AREA (Y={Y_REAR_OUTER:.1f}): {bed_area:.1f} mm2")

    result = enc
