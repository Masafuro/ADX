"""M4 PoC: Hello Enclosure — parametric electronics bottom shell with M3 standoffs,
USB-C cutout, and ventilation slots.
"""

from build123d import *

# Parametric dimensions (mm)
LENGTH = 64.0
WIDTH = 44.0
HEIGHT = 20.0
WALL = 2.5
FLOOR = 2.5
CORNER_R = 4.0

MOUNT_DX = 52.0
MOUNT_DY = 32.0
BOSS_OD = 6.5
BOSS_ID = 2.6
BOSS_H = 6.0

with BuildPart() as enclosure:
    # Outer shell block
    with BuildSketch(Plane.XY):
        RectangleRounded(LENGTH, WIDTH, CORNER_R)
    extrude(amount=HEIGHT)

    # Bottom outer chamfer for clean 3D-print bed adhesion
    bottom_edges = enclosure.edges().filter_by(lambda e: abs(e.center().Z) < 0.01)
    chamfer(bottom_edges, length=1.0)

    # Inner cavity (leave FLOOR at bottom and WALL around sides)
    with BuildSketch(Plane.XY.offset(FLOOR)):
        RectangleRounded(LENGTH - 2 * WALL, WIDTH - 2 * WALL, max(CORNER_R - WALL, 1.0))
    extrude(amount=HEIGHT - FLOOR + 1.0, mode=Mode.SUBTRACT)

    # 4x M3 PCB standoffs on inner floor
    with BuildSketch(Plane.XY.offset(FLOOR)):
        with GridLocations(MOUNT_DX, MOUNT_DY, 2, 2):
            Circle(BOSS_OD / 2)
    extrude(amount=BOSS_H)

    with BuildSketch(Plane.XY.offset(FLOOR + BOSS_H)):
        with GridLocations(MOUNT_DX, MOUNT_DY, 2, 2):
            Circle(BOSS_ID / 2)
    extrude(amount=-BOSS_H, mode=Mode.SUBTRACT)

    # USB-C slot cutout on front wall (-Y side)
    usb_z = FLOOR + BOSS_H + 2.5
    with BuildSketch(Plane.XZ.offset(WIDTH / 2)):
        with Locations((0, usb_z)):
            SlotOverall(10.0, 4.2)
    extrude(amount=-(WALL + 2.0), mode=Mode.SUBTRACT)

    # 3x ventilation slots on back wall (+Y side)
    with BuildSketch(Plane.XZ.offset(-WIDTH / 2)):
        with Locations((-14, HEIGHT * 0.62), (0, HEIGHT * 0.62), (14, HEIGHT * 0.62)):
            SlotOverall(10.0, 2.6)
    extrude(amount=(WALL + 2.0), mode=Mode.SUBTRACT)

result = enclosure.part
