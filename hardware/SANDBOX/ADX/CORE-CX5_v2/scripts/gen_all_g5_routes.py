#!/usr/bin/env python3
"""Unified deterministic Gate 5 route builder & full 39-net clearance verifier (CORE-CX5_v2)."""
import json, math
from pathlib import Path

ROOT = Path("/home/ubuntu/AgentWorkspace/Dev/github/ADX/hardware/SANDBOX/ADX/CORE-CX5_v2")
PRE = json.loads((ROOT / "4_preplace/preplace_report.json").read_text())
RULES = json.loads((ROOT / "3_nets/net_rules.json").read_text())
P_MAP = {}
for c in PRE["result"]["placedReadback"]:
    ref = c["ref"]
    for p in c["pads"]:
        P_MAP[f"{ref}.{p['num']}"] = (p["x_mm"], p["y_mm"])
def P(k): return P_MAP[k]

NET_CLR = {}
for nc in RULES["net_classes"]:
    for n in nc["nets"]:
        NET_CLR[n] = nc["routing_clearance_mm"]

segs, vias = [], []
def poly(net, layer, w, pts):
    for i in range(len(pts)-1):
        x1,y1 = pts[i]; x2,y2 = pts[i+1]
        if math.hypot(x2-x1, y2-y1) >= 0.008:
            segs.append((net, layer, w, round(x1,3), round(y1,3), round(x2,3), round(y2,3)))
def via(net, x, y, drill=0.30, od=0.60):
    vias.append((net, round(x,3), round(y,3), drill, od))

# ==============================================================================
# BATCH 1 (#01..#11): USB_FS + Power Trunks + 3V3 Rail (verified 0 DRC in EasyEDA!)
# ==============================================================================
dpA6, dpB6 = P("J0501.A6"), P("J0501.B6")
poly("USB_DP", 1, 0.20, [dpA6, (dpA6[0], 7.60), (dpB6[0], 7.60), dpB6])
poly("USB_DP", 1, 0.20, [(dpB6[0], 7.60), (P("U0601.3")[0], 8.20), P("U0601.3"), P("U0601.4")])
# Match USB_DP length to USB_DN (< 1 mil!) while keeping (39.20, 17.80) wide open for ROM_BOOT_SW!
poly("USB_DP", 1, 0.20, [P("U0601.4"), (40.31, 14.31), (40.31, 21.35),
                         P("R0901.2"), (39.20, 22.00), (P("U0701.27")[0], 22.40), P("U0701.27")])

dnB7, dnA7 = P("J0501.B7"), P("J0501.A7")
poly("USB_DN", 1, 0.20, [dnA7, (dnA7[0], 5.20), (dnB7[0], 5.20), dnB7])
poly("USB_DN", 1, 0.20, [dnB7, (dnB7[0], 9.20), (P("U0601.1")[0], 9.40), P("U0601.1"), P("U0601.6")])
poly("USB_DN", 1, 0.20, [P("U0601.6"), (36.85, 13.50), (36.85, 17.50), (38.40, 19.05), P("U0701.26")])

pA9, pB9 = P("J0101.A9"), P("J0101.B9")
poly("USB_POW_VBUS_PINA", 1, 0.70, [pA9, (pA9[0], 3.38), (73.50, 3.38), (73.50, 7.30), P("NT0101.2")])
poly("USB_POW_VBUS_PINB", 1, 0.70, [pB9, (pB9[0], 3.38), (61.40, 3.38), (61.40, 7.30), P("NT0102.2")])

poly("USB_POW_VBUS", 1, 1.20, [P("NT0102.1"), (62.50, 12.20), (72.50, 12.20), P("NT0101.1")])
poly("USB_POW_VBUS", 1, 1.20, [(68.45, 12.20), P("NT0201.1")])
poly("USB_POW_VBUS", 1, 1.20, [P("NT0201.1"), (70.20, 15.30), (71.10, 16.20), P("N_C0201.1")])
poly("USB_POW_VBUS", 1, 1.20, [(62.50, 12.20), (58.00, 12.20), (52.50, 6.70), P("NT0301.1")])

poly("USB_POW_VBUS_IN_IC", 1, 0.40, [P("NT0201.2"), P("U0201.5")])
poly("VBUS_OUT_IC",        1, 0.40, [P("U0201.1"), P("NT0202.2")])

poly("VBUS", 1, 1.20, [P("NT0202.1"), (68.45, 25.40), (66.20, 27.65), P("NT0401.1")])
poly("VBUS", 1, 1.20, [P("NT0202.1"), (70.20, 22.70), (71.10, 21.80), P("N_C0202.1")])
poly("VBUS", 1, 1.20, [P("NT0401.1"), (66.20, 32.80), (55.43, 43.57), P("CN1001.19")])
poly("VBUS", 1, 1.20, [P("CN1001.17"), P("CN1001.19"), P("CN1001.20"), P("CN1001.18"), P("CN1001.17")])

poly("VBUS_LDO_IN", 1, 0.40, [P("NT0401.2"), (63.55, 31.00), (63.50, 31.05), P("U0401.1")])
poly("VBUS_LDO_IN", 1, 0.40, [P("U0401.1"), (62.80, 30.40), P("N_C0401.1")])
poly("VBUS_LDO_IN", 1, 0.40, [(63.55, 31.00), (63.55, 32.95), P("U0401.3")])

poly("3V3_MCU", 1, 0.20, [(40.00, 24.20), (40.45, 24.20), (40.80, 23.85), (41.30, 24.20), P("NT0701.2"), (41.30, 23.20), (42.00, 22.50), P("N_C0701.1")])

poly("3V3", 1, 0.40, [P("U0401.5"), (58.50, 31.05), (57.50, 30.05), P("N_C0402.1")])
poly("3V3", 1, 0.40, [(58.50, 31.05), (58.50, 32.60), P("N_C0403.1")])
poly("3V3", 1, 0.40, [(58.50, 32.60), (58.50, 34.40), (59.60, 35.50), (60.60, 35.50)])
via ("3V3", 60.60, 35.50)
poly("3V3", 2, 0.40, [(60.60, 35.50), (66.60, 35.50)])
via ("3V3", 66.60, 35.50)
poly("3V3", 1, 0.40, [(66.60, 35.50), P("R0401.1")])
poly("3V3", 1, 0.40, [P("N_C0402.1"), (53.41, 30.00), (49.50, 26.09), P("N_C0702.1")])
poly("3V3", 1, 0.40, [P("N_C0702.1"), (46.66, 26.09), (45.25, 27.50), P("R0801.1")])
poly("3V3", 1, 0.40, [P("R0801.1"), (45.25, 23.55), (42.95, 23.55), (42.30, 24.20), P("NT0701.1")])
poly("3V3", 1, 0.40, [(45.25, 23.55), (45.25, 20.00), (44.25, 19.00)])
via ("3V3", 44.25, 19.00)
poly("3V3", 2, 0.40, [(44.25, 19.00), (34.25, 19.00)])
via ("3V3", 34.25, 19.00)
poly("3V3", 1, 0.40, [(34.25, 19.00), P("R0703.1")])
poly("3V3", 1, 0.40, [P("R0703.1"), (34.25, 19.90), (17.29, 19.90), P("J1101.1")])
poly("3V3", 1, 0.40, [P("J1101.1"), (15.50, 6.05), (18.20, 3.35), P("SW0901.1")])

# ==============================================================================
# BATCH 2 (#12..#24): Zero-Crossing 2-Layer Switchbox
# NOTE: Left columns shifted slightly left (P06=34.0, P07=33.0, P04=32.0, P05=31.0, P03=29.8)
#       to leave wide open X=35.10 for MCU_LED1/2 L2 escape vias!
# ==============================================================================
poly("ADX_P02_EXTCLK", 1, 0.20, [(40.25, 26.30), (40.80, 26.30), (41.35, 26.85), (41.80, 26.85), (41.80, 31.20)])
via ("ADX_P02_EXTCLK", 41.80, 31.20)
poly("ADX_P02_EXTCLK", 2, 0.20, [(41.80, 31.20), (28.60, 31.20)])
via ("ADX_P02_EXTCLK", 28.60, 31.20)
poly("ADX_P02_EXTCLK", 1, 0.20, [(28.60, 31.20), (28.60, 50.10), (35.11, 50.10), P("CN1001.4")])

poly("ADX_P01_AIN", 1, 0.20, [(40.25, 25.77), (40.85, 25.77), (41.28, 25.34), (43.00, 25.34), (43.00, 29.80)])
via ("ADX_P01_AIN", 43.00, 29.80)
poly("ADX_P01_AIN", 2, 0.20, [(43.00, 29.80), (30.40, 29.80)])
via ("ADX_P01_AIN", 30.40, 29.80)
poly("ADX_P01_AIN", 1, 0.20, [(30.40, 29.80), (30.40, 46.60), (32.07, 48.27), P("CN1001.2")])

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

poly("ADX_P06_SCL", 1, 0.20, [(36.00, 24.60), (35.50, 24.60), (35.00, 24.10), (34.30, 24.10), (34.30, 38.40)])
# Better: exit LEFT straight at Y=24.60 -> drop BELOW LED1/2 vias? No, put SCL(24.60) on X=34.0!
segs = [s for s in segs if s[0] != "ADX_P06_SCL"]
poly("ADX_P06_SCL", 1, 0.20, [(36.00, 24.60), (34.00, 24.60), (34.00, 38.40)])
via ("ADX_P06_SCL", 34.00, 38.40)
poly("ADX_P06_SCL", 2, 0.20, [(34.00, 38.40), (42.73, 38.40)])
via ("ADX_P06_SCL", 42.73, 38.40)
poly("ADX_P06_SCL", 1, 0.20, [(42.73, 38.40), P("CN1001.9")])

poly("ADX_P07_SDA", 1, 0.20, [(36.00, 24.20), (33.00, 24.20), (33.00, 39.60)])
via ("ADX_P07_SDA", 33.00, 39.60)
poly("ADX_P07_SDA", 2, 0.20, [(33.00, 39.60), (44.00, 39.60)])
via ("ADX_P07_SDA", 44.00, 39.60)
poly("ADX_P07_SDA", 1, 0.20, [(44.00, 39.60), (44.00, 47.00), P("CN1001.10")])

poly("ADX_P04_TX", 1, 0.20, [(36.00, 23.80), (32.00, 23.80), (32.00, 40.80)])
via ("ADX_P04_TX", 32.00, 40.80)
poly("ADX_P04_TX", 2, 0.20, [(32.00, 40.80), (40.19, 40.80)])
via ("ADX_P04_TX", 40.19, 40.80)
poly("ADX_P04_TX", 1, 0.20, [(40.19, 40.80), P("CN1001.7")])

poly("ADX_P05_RX", 1, 0.20, [(36.80, 23.00), (36.80, 22.90), (31.20, 22.90), (31.20, 42.00)])
via ("ADX_P05_RX", 31.20, 42.00)
poly("ADX_P05_RX", 2, 0.20, [(31.20, 42.00), (38.92, 42.00)])
via ("ADX_P05_RX", 38.92, 42.00)
poly("ADX_P05_RX", 1, 0.20, [(38.92, 42.00), (38.92, 47.00), P("CN1001.8")])

poly("ADX_P03_DE", 1, 0.20, [(37.20, 23.00), (37.20, 22.40), (29.50, 22.40), (29.50, 43.20)])
via ("ADX_P03_DE", 29.50, 43.20)
poly("ADX_P03_DE", 2, 0.20, [(29.50, 43.20), (36.38, 43.20)])
via ("ADX_P03_DE", 36.38, 43.20)
poly("ADX_P03_DE", 1, 0.20, [(36.38, 43.20), (36.38, 47.00), P("CN1001.6")])

poly("SDI_SWDIO", 1, 0.20, [(38.00, 23.00), (38.00, 21.45), (37.45, 20.90)])
via ("SDI_SWDIO", 37.45, 20.90)
poly("SDI_SWDIO", 2, 0.20, [(37.45, 20.90), (31.50, 20.90), (31.50, 21.30)])
via ("SDI_SWDIO", 31.50, 21.30)
poly("SDI_SWDIO", 1, 0.20, [(31.50, 21.30), (31.50, 21.50), P("R0703.2")])
poly("SDI_SWDIO", 1, 0.20, [(31.50, 21.30), (20.20, 21.30), (19.00, 22.50), (19.00, 26.77), P("J1101.3")])

poly("SDI_SWCLK", 1, 0.20, [(37.60, 23.00), (37.60, 21.95), (36.10, 20.45), (36.10, 20.10)])
via ("SDI_SWCLK", 36.10, 20.10)
poly("SDI_SWCLK", 2, 0.20, [(36.10, 20.10), (36.10, 19.60), (17.80, 19.60), (17.80, 29.31), P("J1101.4")])

# ==============================================================================
# BATCH 3 (#25..#39): Remaining 15 control/LED/CC/USB_COM_VBUS nets
# ==============================================================================
# #25 USB_COM_VBUS (Option A strictly isolated! Vias at Y=7.75 clear J0501_B1/B12!)
poly("USB_COM_VBUS", 1, 0.20, [P("J0501.A4"), P("J0501.B9"), (35.45, 7.75)])
via ("USB_COM_VBUS", 35.45, 7.75)
poly("USB_COM_VBUS", 2, 0.20, [(35.45, 7.75), (35.45, 13.75), (38.00, 13.75), (40.55, 13.75), (40.55, 7.75)])
via ("USB_COM_VBUS", 40.55, 7.75)
poly("USB_COM_VBUS", 1, 0.20, [(40.55, 7.75), P("J0501.A9"), P("J0501.B4")])
via ("USB_COM_VBUS", 38.00, 13.75)
poly("USB_COM_VBUS", 1, 0.20, [(38.00, 13.75), P("U0601.5"), P("N_C0601.1")])

# #26 ROM_BOOT_SW (F-02): L1 south past 3V3(L2=19.00) -> L2 at Y=17.80!
poly("ROM_BOOT_SW", 1, 0.20, [P("R0901.1"), (39.20, 17.80)])
via ("ROM_BOOT_SW", 39.20, 17.80)
poly("ROM_BOOT_SW", 2, 0.20, [(39.20, 17.80), (14.80, 17.80), (14.80, 5.20)])
via ("ROM_BOOT_SW", 14.80, 5.20)
poly("ROM_BOOT_SW", 1, 0.20, [(14.80, 5.20), P("SW0901.2")])

# #27 UF2_BOOT: exit Y=24.72 (>=0.25mm above NT0701.1 pad & >=0.30mm below P01_AIN!)
poly("UF2_BOOT", 1, 0.20, [(40.00, 24.60), (40.70, 24.60), (40.82, 24.72), (43.10, 24.72), (43.75, 25.37), P("R0801.2")])
via ("UF2_BOOT", 43.75, 25.80)
poly("UF2_BOOT", 2, 0.20, [(43.75, 25.80), (46.00, 25.80), (46.00, 16.40), (27.70, 16.40), (27.70, 5.20)])
via ("UF2_BOOT", 27.70, 5.20)
poly("UF2_BOOT", 1, 0.20, [(27.70, 5.20), P("SW0801.1")])

# #28 SW_POW_VIN, #29 POW_SW_EN, #30 SY6280_ISET
poly("SW_POW_VIN", 1, 0.20, [P("NT0301.2"), (49.40, 8.10), (49.40, 5.20), P("SW0301.1")])
poly("POW_SW_EN",  1, 0.20, [P("SW0301.2"), (53.25, 5.60)])
via ("POW_SW_EN", 53.25, 5.60)
poly("POW_SW_EN",  2, 0.20, [(53.25, 5.60), (53.25, 14.00), (60.20, 14.00), (60.20, 15.80)])
via ("POW_SW_EN", 60.20, 15.80)
poly("POW_SW_EN",  1, 0.20, [(60.20, 15.80), P("R0202.1"), (61.75, 17.85), P("U0201.4")])
poly("SY6280_ISET", 1, 0.20, [P("U0201.3"), (64.60, 20.15), P("R0201.2")])

# #31..#34 CC Rd resistors (5.1k) — clear J0501_B8 & USB_COM_VBUS vias!
poly("USB_COM_CC1", 1, 0.20, [P("J0501.A5"), (36.75, 8.85), (34.80, 8.85), (34.80, 9.55), P("R0501.2")])
poly("USB_COM_CC2", 1, 0.20, [P("J0501.B5"), (39.75, 8.85), (41.55, 8.85), P("R0502.1")])
poly("USB_POW_CC1", 1, 0.20, [P("J0101.A5"), (67.00, 8.75), P("R0101.2")])
poly("USB_POW_CC2", 1, 0.20, [P("J0101.B5"), (68.00, 8.75), P("R0102.2")])

# #35..#39 LEDs — exit L1 clear of U0701_15/16 (X<=35.30) & keep >=0.20mm between LED1/LED2!
poly("MCU_LED1", 1, 0.20, [(36.00, 25.40), (35.35, 25.40), (35.35, 26.75), (35.10, 27.00)])
via ("MCU_LED1", 35.10, 27.00)
poly("MCU_LED1", 2, 0.20, [(35.10, 27.00), (28.75, 27.00)])
via ("MCU_LED1", 28.75, 27.00)
poly("MCU_LED1", 1, 0.20, [(28.75, 27.00), P("R0701.1")])
poly("LED_USER1_A", 1, 0.20, [P("R0701.2"), P("LED0701.1")])

poly("MCU_LED2", 1, 0.20, [(36.00, 25.00), (34.95, 25.00), (34.75, 25.20)])
via ("MCU_LED2", 34.75, 25.20)
poly("MCU_LED2", 2, 0.20, [(34.75, 25.20), (28.00, 25.20), (28.00, 27.60)])
via ("MCU_LED2", 28.00, 27.60)
poly("MCU_LED2", 1, 0.20, [(28.00, 27.60), (28.75, 27.60), P("R0702.1")])
poly("LED_USER2_A", 1, 0.20, [P("R0702.2"), P("LED0702.1")])
poly("LED_PWR_A",   1, 0.20, [P("R0401.2"), P("LED0401.1")])

# ==============================================================================
# FULL 39-NET PAIRWISE CLEARANCE CHECK (S-S, V-V, V-S)
# ==============================================================================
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
        req = max(NET_CLR.get(n1, 0.20), NET_CLR.get(n2, 0.20))
        if gap < req - 0.006:
            bad.append(("S-S", l1, n1, n2, round(gap,3), req))
for i in range(len(vias)):
    for j in range(i+1, len(vias)):
        n1,x1,y1,_,od1 = vias[i]; n2,x2,y2,_,od2 = vias[j]
        if n1 == n2: continue
        gap = math.hypot(x2-x1,y2-y1) - (od1+od2)/2
        req = max(NET_CLR.get(n1, 0.20), NET_CLR.get(n2, 0.20))
        if gap < req - 0.006:
            bad.append(("V-V", 0, n1, n2, round(gap,3), req))
for n1,x,y,_,od in vias:
    for n2,l2,w2,*c2 in segs:
        if n1 == n2: continue
        gap = seg_seg_dist((x,y,x,y), c2) - (od+w2)/2
        req = max(NET_CLR.get(n1, 0.20), NET_CLR.get(n2, 0.20))
        if gap < req - 0.006:
            bad.append(("V-S", l2, n1, n2, round(gap,3), req))

print(f"ALL 39 NETS: {len(segs)} segs, {len(vias)} vias | Violations: {len(bad)}")
for b in bad: print(" ", b)
(ROOT / "outputs/g5_all_plan.json").write_text(json.dumps({"segs": segs, "vias": vias}, indent=2))
