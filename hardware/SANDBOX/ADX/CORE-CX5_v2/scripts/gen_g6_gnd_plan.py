#!/usr/bin/env python3
"""Gate 6 (6_finish): Plan & strictly verify dedicated SMD GND vias, QFN EPAD 4x thermal vias,
SY6280AAAC 3x thermal vias, ME6211 thermal stub, and Bottom L2 solid GND plane."""
import json, math
from pathlib import Path

ROOT = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/ADX/CORE-CX5_v2")
PRE = json.loads((ROOT / "4_preplace/preplace_report.json").read_text())
G5 = json.loads((ROOT / "outputs/g5_all_plan.json").read_text())
RULES = json.loads((ROOT / "3_nets/net_rules.json").read_text())

P_MAP = {}
for c in PRE["result"]["placedReadback"]:
    for p in c["pads"]:
        key = f"{c['ref']}.{p['num']}"
        P_MAP.setdefault(key, []).append((p["x_mm"], p["y_mm"]))

NET_CLR = {n: nc["routing_clearance_mm"] for nc in RULES["net_classes"] for n in nc["nets"]}

gnd_segs = []   # (layer, w_mm, x1, y1, x2, y2)
gnd_vias = []   # (x, y, drill, od, label)

def stub_and_via(label, x1, y1, vx, vy, w=0.25, drill=0.30, od=0.60, extra_pts=None):
    pts = [(x1, y1)] + (extra_pts or []) + [(vx, vy)]
    for i in range(len(pts)-1):
        ax, ay = pts[i]; bx, by = pts[i+1]
        if math.hypot(bx-ax, by-ay) >= 0.008:
            gnd_segs.append((1, w, round(ax,3), round(ay,3), round(bx,3), round(by,3)))
    gnd_vias.append((round(vx,3), round(vy,3), drill, od, label))

def seg_only(layer, w, pts):
    for i in range(len(pts)-1):
        ax, ay = pts[i]; bx, by = pts[i+1]
        if math.hypot(bx-ax, by-ay) >= 0.008:
            gnd_segs.append((layer, w, round(ax,3), round(ay,3), round(bx,3), round(by,3)))

# ------------------------------------------------------------------------------
# 1) U0701.29 (CH32X035 QFN-28 EPAD 2.80x2.80mm @ (37.98, 25.00)): 4x thermal vias!
#    Clear of all 28 perimeter pads (radius >= 1.65mm) & clearly inside EPAD (±1.40mm)
# ------------------------------------------------------------------------------
for i, (vx, vy) in enumerate([(37.38, 24.40), (38.58, 24.40), (37.38, 25.60), (38.58, 25.60)], 1):
    gnd_vias.append((vx, vy, 0.30, 0.60, f"U0701_EPAD_{i}"))

# ------------------------------------------------------------------------------
# 2) U0201.2 (SY6280AAAC GND @ (67.50, 20.15)): F-04 thermal copper + 3x thermal vias!
#    Exit north-west cleanly between U0201.1(OUT=68.45) and U0201.3(ISET=66.55)
# ------------------------------------------------------------------------------
seg_only(1, 0.40, [(67.50, 20.15), (67.50, 23.80), (65.40, 25.90)])
gnd_vias.append((67.50, 22.80, 0.30, 0.60, "U0201_TH_1")) # check NT0202!
gnd_vias.pop()
# Actually NT0202 is at (68.45, 22.0), so go NORTH slightly then WEST to (65.20, 23.80)!
gnd_segs.clear()
gnd_vias = [v for v in gnd_vias if not v[4].startswith("U0201")]
stub_and_via("U0201_TH_1", 67.50, 20.15, 67.50, 19.00, w=0.40) # directly under U0201 body!
gnd_vias.append((66.60, 19.00, 0.30, 0.60, "U0201_TH_2"))
gnd_vias.append((68.40, 19.00, 0.30, 0.60, "U0201_TH_3"))
seg_only(1, 0.40, [(66.60, 19.00), (68.40, 19.00)])

# ------------------------------------------------------------------------------
# 3) U0401.2 (ME6211C33 GND @ (62.15, 32.00)): dedicated GND stub + thermal via
#    Exit LEFT under U0401 body (62.15 -> 61.10, 32.00)!
# ------------------------------------------------------------------------------
stub_and_via("U0401_GND", 62.15, 32.00, 61.05, 32.00, w=0.40)

# ------------------------------------------------------------------------------
# 4) U0601.2 (USBLC6-2SC6 GND @ (38.00, 10.65)): via straight UP inside body (38.00, 11.70)
# ------------------------------------------------------------------------------
stub_and_via("U0601_GND", 38.00, 10.65, 38.00, 11.75, w=0.30)

# ------------------------------------------------------------------------------
# 5) Dedicated SMD GND vias for ALL passives & LEDs (NO sharing!)
# ------------------------------------------------------------------------------
stub_and_via("LED0401_2", 75.05, 35.50, 76.25, 35.50, w=0.30)
stub_and_via("LED0701_2", 21.45, 25.40, 20.25, 25.40, w=0.30)
stub_and_via("LED0702_2", 21.45, 28.40, 20.25, 28.40, w=0.30)
stub_and_via("N_C0201_2", 71.80, 14.20, 73.30, 14.20, w=0.40)
stub_and_via("N_C0202_2", 71.80, 23.80, 73.30, 23.80, w=0.40)
stub_and_via("N_C0401_2", 62.80, 26.60, 62.80, 25.30, w=0.40)
stub_and_via("N_C0402_2", 57.50, 28.00, 57.50, 26.70, w=0.40)
stub_and_via("N_C0403_2", 56.10, 32.60, 54.80, 32.60, w=0.40)
stub_and_via("N_C0601_2", 38.00, 15.95, 38.00, 17.05, w=0.30)
stub_and_via("N_C0701_2", 42.30, 21.10, 42.30, 19.90, w=0.30)
stub_and_via("N_C0702_2", 48.00, 22.91, 48.00, 21.50, w=0.40)
stub_and_via("R0101_1",   65.50,  7.25, 64.30,  7.25, w=0.25)
stub_and_via("R0102_1",   69.50,  7.25, 70.70,  7.25, w=0.25)
stub_and_via("R0201_1",   62.25, 21.00, 60.95, 21.00, w=0.25)
stub_and_via("R0202_2",   63.25, 15.80, 64.55, 15.80, w=0.25)
stub_and_via("R0501_1",   34.00,  8.05, 32.80,  8.05, w=0.25)
stub_and_via("R0502_2",   42.00,  9.55, 43.20,  9.55, w=0.25)

# ------------------------------------------------------------------------------
# 6) Connector & Switch SMD GND pads -> short L1 strap to nearest TH shell pad or dedicated via!
# ------------------------------------------------------------------------------
# J0101 B12/A12 -> nearest J0101.7 upper TH shell slot!
seg_only(1, 0.40, [(64.80, 5.52), (63.18, 5.28)])
seg_only(1, 0.40, [(70.20, 5.52), (71.82, 5.28)])
# J0501 B12/A1 -> J0501.20 TH shell; A12/B1 -> J0501.17 TH shell
seg_only(1, 0.30, [(34.95, 6.43), (34.65, 6.43), (33.68, 5.82)])
seg_only(1, 0.30, [(41.05, 6.43), (41.35, 6.43), (42.32, 5.82)])

# SW0301 (no TH GND pads!) -> dedicated GND vias on outer sides + strap 3->4
stub_and_via("SW0301_FL", 48.90, 0.95, 47.70, 1.35, w=0.40)
stub_and_via("SW0301_FR", 56.10, 0.95, 57.30, 1.35, w=0.40)
stub_and_via("SW0301_RL", 48.90, 3.25, 47.70, 3.25, w=0.40)
stub_and_via("SW0301_RR", 56.10, 3.25, 57.30, 3.25, w=0.40)
seg_only(1, 0.40, [(54.75, 4.35), (56.10, 3.25)])

# SW0801 & SW0901 SMD shells -> connect directly to their own TH slots (already auto-connected by L2 plane!) + Pin 3 center via
seg_only(1, 0.30, [(23.90, 0.95), (23.77, 1.90)])
seg_only(1, 0.30, [(28.10, 0.95), (28.22, 1.90)])
seg_only(1, 0.30, [(24.30, 3.35), (23.77, 1.90)])
stub_and_via("SW0801_3", 26.00, 3.15, 26.00, 2.05, w=0.30)

seg_only(1, 0.30, [(14.40, 0.95), (14.28, 1.90)])
seg_only(1, 0.30, [(18.60, 0.95), (18.73, 1.90)])
stub_and_via("SW0901_3", 16.50, 3.15, 16.50, 2.05, w=0.30)

# ------------------------------------------------------------------------------
# Verify ALL GND segs & vias against ALL G5 signal segs & vias + self via-via!
# ------------------------------------------------------------------------------
def seg_seg_dist(s1, s2):
    ax,ay,bx,by = s1; cx,cy,dx,dy = s2
    def pt_seg(px,py, x1,y1,x2,y2):
        vx,vy = x2-x1, y2-y1
        L2 = vx*vx + vy*vy
        if L2 < 1e-12: return math.hypot(px-x1, py-y1)
        t = max(0.0, min(1.0, ((px-x1)*vx + (py-y1)*vy)/L2))
        return math.hypot(px-(x1+t*vx), py-(y1+t*vy))
    def ccw(p,q,r): return (r[1]-p[1])*(q[0]-p[0]) - (q[1]-p[1])*(r[0]-p[0])
    d1,d2 = ccw((ax,ay),(bx,by),(cx,cy)), ccw((ax,ay),(bx,by),(dx,dy))
    d3,d4 = ccw((cx,cy),(dx,dy),(ax,ay)), ccw((cx,cy),(dx,dy),(bx,by))
    if (d1*d2 < 0) and (d3*d4 < 0): return 0.0
    return min(pt_seg(ax,ay,cx,cy,dx,dy), pt_seg(bx,by,cx,cy,dx,dy),
               pt_seg(cx,cy,ax,ay,bx,by), pt_seg(dx,dy,ax,ay,bx,by))

bad = []
for l, w, *gc in gnd_segs:
    for n, sl, sw, *sc in G5["segs"]:
        if l != sl: continue
        gap = seg_seg_dist(gc, sc) - (w + sw) / 2
        req = max(0.20, NET_CLR.get(n, 0.20))
        if gap < req - 0.005:
            bad.append(("GND_S-SIG_S", l, n, round(gap,3), req, gc))
for vx, vy, _, od, lbl in gnd_vias:
    for n, sl, sw, *sc in G5["segs"]:
        gap = seg_seg_dist((vx,vy,vx,vy), sc) - (od + sw) / 2
        req = max(0.20, NET_CLR.get(n, 0.20))
        if gap < req - 0.005:
            bad.append(("GND_V-SIG_S", sl, lbl, n, round(gap,3), req))
    for n, svx, svy, _, sod in G5["vias"]:
        gap = math.hypot(vx-svx, vy-svy) - (od + sod) / 2
        req = max(0.20, NET_CLR.get(n, 0.20))
        if gap < req - 0.005:
            bad.append(("GND_V-SIG_V", 0, lbl, n, round(gap,3), req))
for i in range(len(gnd_vias)):
    for j in range(i+1, len(gnd_vias)):
        x1,y1,_,od1,l1 = gnd_vias[i]; x2,y2,_,od2,l2 = gnd_vias[j]
        gap = math.hypot(x2-x1, y2-y1) - (od1 + od2) / 2
        if gap < 0.20:
            bad.append(("GND_V-GND_V", l1, l2, round(gap,3)))

print(f"G6 GND Plan: {len(gnd_segs)} segs, {len(gnd_vias)} vias | Violations: {len(bad)}")
for b in bad: print(" ", b)
(ROOT / "outputs/g6_gnd_plan.json").write_text(json.dumps({"segs": gnd_segs, "vias": gnd_vias}, indent=2))
