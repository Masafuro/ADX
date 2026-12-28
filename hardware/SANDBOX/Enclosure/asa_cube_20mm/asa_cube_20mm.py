"""ADX ASA Test Piece — 20 mm XYZ Calibration Cube + M3 Heat-Set Insert Hole.

Features:
  - Exact 20.0 x 20.0 x 20.0 mm outer dimensions (X/Y/Z shrinkage measurement)
  - Sharp bottom edges (honest check for ASA warping & elephant foot)
  - Debossed 0.6 mm axis labels directly on their matching axis faces:
      * 'X' on the +X and -X faces (measure caliper distance between X faces)
      * 'Y' on the +Y and -Y faces (measure caliper distance between Y faces)
      * 'Z' on the +Z (top) face (near edge so flat rim stays clear for calipers)
  - Center M3 brass heat-set insert test pocket on top (+Z): Phi 4.60 mm x depth 6.00 mm
    (matches ADX enclosure boss insert hole exactly)
"""

from OCP.OSD import OSD_ThreadPool

try:
    OSD_ThreadPool.DefaultPool_s().Init(1)
except Exception:
    pass

from build123d import *

SIZE = 20.0
LABEL_DEPTH = 0.60
LABEL_SIZE = 10.0
Z_LABEL_SIZE = 5.0
INSERT_D = 4.60
INSERT_DEPTH = 6.00


def build_cube() -> Part:
    with BuildPart() as bp:
        Box(SIZE, SIZE, SIZE, align=(Align.MIN, Align.MIN, Align.MIN))

        # +X face ('X')
        with BuildSketch(Plane.YZ.offset(SIZE)):
            with Locations((SIZE / 2.0, SIZE / 2.0)):
                Text("X", font_size=LABEL_SIZE, font_style=FontStyle.BOLD)
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

        # -X face ('X')
        with BuildSketch(Plane(origin=(0, SIZE / 2.0, SIZE / 2.0), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))):
            Text("X", font_size=LABEL_SIZE, font_style=FontStyle.BOLD)
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

        # +Y face ('Y')
        with BuildSketch(Plane(origin=(SIZE / 2.0, SIZE, SIZE / 2.0), x_dir=(-1, 0, 0), z_dir=(0, 1, 0))):
            Text("Y", font_size=LABEL_SIZE, font_style=FontStyle.BOLD)
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

        # -Y face ('Y')
        with BuildSketch(Plane(origin=(SIZE / 2.0, 0, SIZE / 2.0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))):
            Text("Y", font_size=LABEL_SIZE, font_style=FontStyle.BOLD)
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

        # +Z top face: M3 heat-set insert test pocket (Phi 4.6 x 6.0 mm) + small 'Z'
        with BuildSketch(Plane.XY.offset(SIZE)):
            with Locations((SIZE / 2.0, SIZE / 2.0)):
                Circle(INSERT_D / 2.0)
        extrude(amount=-INSERT_DEPTH, mode=Mode.SUBTRACT)

        with BuildSketch(Plane.XY.offset(SIZE)):
            with Locations((SIZE / 2.0, 4.0)):
                Text("Z", font_size=Z_LABEL_SIZE, font_style=FontStyle.BOLD)
        extrude(amount=-LABEL_DEPTH, mode=Mode.SUBTRACT)

    return bp.part.clean()


if __name__ == "__main__":
    cube = build_cube()
    bb = cube.bounding_box()
    print(f"BBOX: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")
    print(f"SOLID_COUNT={len(cube.solids())}, IS_VALID={cube.is_valid}, VOL={cube.volume:.2f} mm3 (~{cube.volume*1.07/1000:.2f} g solid ASA)")
    result = cube
