#!/usr/bin/env python3
"""Generate & strictly verify ZERO-CROSSING 2-layer switchbox routes for Gate 5 Batch 2 (#12..#24)."""
import json, math
from pathlib import Path

ROOT = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/ADX/CORE-CX5_v2")
PRE = json.loads((ROOT / "4_preplace/preplace_report.json").read_text())
P_MAP = {}
for c in PRE["result"]["placedReadback"]:
    ref = c["ref"]
    for p in c["pads"]:
        P_MAP[f"{ref}.{p['num']}"] = (p["x_mm"], p["y_mm"])
def P(k): return P_MAP[k]

segs, vias = [], []
def poly(net, layer, w, pts):
    for i in range(len(pts)-1):
        x1,y1 = pts[i]; x2,y2 = pts[i+1]
        if math.hypot(x2-x1, y2-y1) >= 0.008:
            segs.append((net, layer, w, round(x1,3), round(y1,3), round(x2,3), round(y2,3)))
def via(net, x, y, drill=0.30, od=0.60):
    vias.append((net, round(x,3), round(y,3), drill, od))

# 1. RIGHT SIDE (COPLANAR_SIG 0.30mm clr)
# Enter CN1001.2 & CN1001.4 from OUTSIDE/ABOVE (Y=50.10) — >0.60mm clear of CN1001.1/3/5!
poly("ADX_P02_EXTCLK", 1, 0.20, [(40.25, 26.30), (40.80, 26.30), (41.35, 26.85), (41.80, 26.85), (41.80, 31.20)])
via ("ADX_P02_EXTCLK", 41.80, 31.20)
poly("ADX_P02_EXTCLK", 2, 0.20, [(41.80, 31.20), (28.60, 31.20)])
via ("ADX_P02_EXTCLK", 28.60, 31.20)
poly("ADX_P02_EXTCLK", 1, 0.20, [(28.60, 31.20), (28.60, 50.10), (35.11, 50.10), P("CN1001.4")])

poly("ADX_P01_AIN", 1, 0.20, [(40.25, 25.77), (40.85, 25.77), (41.50, 25.12), (43.00, 25.12), (43.00, 29.80)])
via ("ADX_P01_AIN", 43.00, 29.80)
poly("ADX_P01_AIN", 2, 0.20, [(43.00, 29.80), (30.80, 29.80)])
via ("ADX_P01_AIN", 30.80, 29.80)
poly("ADX_P01_AIN", 1, 0.20, [(30.80, 29.80), (30.80, 47.00), (32.07, 48.27), P("CN1001.2")])

# 2. TOP SIDE (P09, P10, P11, P08) — clean >=0.30mm spread on exit!
poly("ADX_P09_MOSI", 1, 0.20, [(37.60, 27.00), (37.60, 28.00), (37.20, 28.40), (37.20, 32.40)])
via ("ADX_P09_MOSI", 37.20, 32.40)
poly("ADX_P09_MOSI", 2, 0.20, [(37.20, 32.40), (47.81, 32.40)])
via ("ADX_P09_MOSI", 47.81, 32.40)
poly("ADX_P09_MOSI", 1, 0.20, [(47.81, 32.40), P("CN1001.13")])

poly("ADX_P10_MISO", 1, 0.20, [(38.00, 27.00), (38.00, 28.50), (38.40, 28.90), (38.40, 33.60)])
via ("ADX_P10_MISO", 38.40, 33.60)
poly("ADX_P10_MISO", 2, 0.20, [(38.40, 33.60), (49.08, 33.60)])
via ("ADX_P10_MISO", 49.08, 33.60)
poly("ADX_P10_MISO", 1, 0.20, [(49.08, 33.60), (49.08, 47.00), P("CN1001.14")])

poly("ADX_P11_SCK", 1, 0.20, [(38.40, 27.00), (38.40, 27.95), (39.50, 29.05), (39.50, 34.80)])
via ("ADX_P11_SCK", 39.50, 34.80)
poly("ADX_P11_SCK", 2, 0.20, [(39.50, 34.80), (50.35, 34.80)])
via ("ADX_P11_SCK", 50.35, 34.80)
poly("ADX_P11_SCK", 1, 0.20, [(50.35, 34.80), P("CN1001.15")])

poly("ADX_P08_CS", 1, 0.20, [(38.80, 27.00), (38.80, 27.55), (39.45, 28.20), (40.50, 28.20), (40.50, 36.00)])
via ("ADX_P08_CS", 40.50, 36.00)
poly("ADX_P08_CS", 2, 0.20, [(40.50, 36.00), (46.54, 36.00)])
via ("ADX_P08_CS", 46.54, 36.00)
poly("ADX_P08_CS", 1, 0.20, [(46.54, 36.00), (46.54, 47.00), P("CN1001.12")])

# 3. LEFT SIDE (P06_SCL, P07_SDA, P04_TX)
poly("ADX_P06_SCL", 1, 0.20, [(36.00, 24.60), (35.00, 24.60), (35.00, 38.40)])
via ("ADX_P06_SCL", 35.00, 38.40)
poly("ADX_P06_SCL", 2, 0.20, [(35.00, 38.40), (42.73, 38.40)])
via ("ADX_P06_SCL", 42.73, 38.40)
poly("ADX_P06_SCL", 1, 0.20, [(42.73, 38.40), P("CN1001.9")])

poly("ADX_P07_SDA", 1, 0.20, [(36.00, 24.20), (34.00, 24.20), (34.00, 39.60)])
via ("ADX_P07_SDA", 34.00, 39.60)
poly("ADX_P07_SDA", 2, 0.20, [(34.00, 39.60), (44.00, 39.60)])
via ("ADX_P07_SDA", 44.00, 39.60)
poly("ADX_P07_SDA", 1, 0.20, [(44.00, 39.60), (44.00, 47.00), P("CN1001.10")])

poly("ADX_P04_TX", 1, 0.20, [(36.00, 23.80), (33.00, 23.80), (33.00, 40.80)])
via ("ADX_P04_TX", 33.00, 40.80)
poly("ADX_P04_TX", 2, 0.20, [(33.00, 40.80), (40.19, 40.80)])
via ("ADX_P04_TX", 40.19, 40.80)
poly("ADX_P04_TX", 1, 0.20, [(40.19, 40.80), P("CN1001.7")])

# 4. BOTTOM-LEFT (P05_RX, P03_DE) — clear R0703 top (21.93)!
poly("ADX_P05_RX", 1, 0.20, [(36.80, 23.00), (36.80, 22.90), (32.00, 22.90), (32.00, 42.00)])
via ("ADX_P05_RX", 32.00, 42.00)
poly("ADX_P05_RX", 2, 0.20, [(32.00, 42.00), (38.92, 42.00)])
via ("ADX_P05_RX", 38.92, 42.00)
poly("ADX_P05_RX", 1, 0.20, [(38.92, 42.00), (38.92, 47.00), P("CN1001.8")])

poly("ADX_P03_DE", 1, 0.20, [(37.20, 23.00), (37.20, 22.40), (29.80, 22.40), (29.80, 43.20)])
via ("ADX_P03_DE", 29.80, 43.20)
poly("ADX_P03_DE", 2, 0.20, [(29.80, 43.20), (36.38, 43.20)])
via ("ADX_P03_DE", 36.38, 43.20)
poly("ADX_P03_DE", 1, 0.20, [(36.38, 43.20), (36.38, 47.00), P("CN1001.6")])

# 5. SDI_SWDIO & SDI_SWCLK — completely separated in X & Y!
# SWDIO: drop L2 at (37.45, 20.80) -> L2 west at Y=20.80 -> pop up L1 at (31.50, 21.30) -> R0703.2 & J1101.3
poly("SDI_SWDIO", 1, 0.20, [(38.00, 23.00), (38.00, 21.45), (37.45, 20.90)])
via ("SDI_SWDIO", 37.45, 20.90)
poly("SDI_SWDIO", 2, 0.20, [(37.45, 20.90), (31.50, 20.90), (31.50, 21.30)])
via ("SDI_SWDIO", 31.50, 21.30)
poly("SDI_SWDIO", 1, 0.20, [(31.50, 21.30), (31.50, 21.50), P("R0703.2")])
poly("SDI_SWDIO", 1, 0.20, [(31.50, 21.30), (20.20, 21.30), (19.00, 22.50), (19.00, 26.77), P("J1101.3")])

# SWCLK: exit south to (37.60, 21.95) -> wait L1 west to (35.90, 21.95)? Clear P03_DE(22.40) by 0.25mm!
# Even cleaner: SWCLK goes straight south (37.60, 23.00) -> (37.60, 21.95) -> (36.10, 20.10) -> via (36.10, 20.10) -> L2 south to Y=19.60 -> west!
poly("SDI_SWCLK", 1, 0.20, [(37.60, 23.00), (37.60, 21.95), (36.10, 20.45), (36.10, 20.10)])
via ("SDI_SWCLK", 36.10, 20.10)
poly("SDI_SWCLK", 2, 0.20, [(36.10, 20.10), (36.10, 19.60), (17.80, 19.60), (17.80, 29.31), P("J1101.4")])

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
for i in range(len(segs)):
    for j in range(i+1, len(segs)):
        n1,l1,w1,*c1 = segs[i]; n2,l2,w2,*c2 = segs[j]
        if n1 == n2 or l1 != l2: continue
        gap = seg_seg_dist(c1, c2) - (w1+w2)/2
        req = 0.30 if ("AIN" in n1 or "EXTCLK" in n1 or "AIN" in n2 or "EXTCLK" in n2) else 0.195
        if gap < req - 0.005:
            bad.append(("S-S", l1, n1, n2, round(gap,3), req))
for i in range(len(vias)):
    for j in range(i+1, len(vias)):
        n1,x1,y1,_,od1 = vias[i]; n2,x2,y2,_,od2 = vias[j]
        if n1 == n2: continue
        gap = math.hypot(x2-x1,y2-y1) - (od1+od2)/2
        req = 0.30 if ("AIN" in n1 or "EXTCLK" in n1 or "AIN" in n2 or "EXTCLK" in n2) else 0.195
        if gap < req - 0.005:
            bad.append(("V-V", 0, n1, n2, round(gap,3), req))
for n1,x,y,_,od in vias:
    for n2,l2,w2,*c2 in segs:
        if n1 == n2: continue
        gap = seg_seg_dist((x,y,x,y), c2) - (od+w2)/2
        req = 0.30 if ("AIN" in n1 or "EXTCLK" in n1 or "AIN" in n2 or "EXTCLK" in n2) else 0.195
        if gap < req - 0.005:
            bad.append(("V-S", l2, n1, n2, round(gap,3), req))
print(f"Generated {len(segs)} segs, {len(vias)} vias | Violations: {len(bad)}")
for b in bad: print(" ", b)
(ROOT / "outputs/batch2_plan.json").write_text(json.dumps({"segs": segs, "vias": vias}, indent=2))
