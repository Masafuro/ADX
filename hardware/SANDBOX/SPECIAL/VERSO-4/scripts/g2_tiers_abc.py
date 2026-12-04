# Copyright (c) 2026 ADX Project Contributors
# SPDX-License-Identifier: MIT
"""
Tier A (#11..#22), Tier B (#23..#35), and Tier C (#36..#44) G2 sheet.json builders for VERSO-4.
All coordinates strictly orthogonal, generously spaced to avoid label overlap, verified against parts.sqlite.
"""


# ==============================================================================
# TIER A (#11 .. #22)
# ==============================================================================

def build_s37(SheetBuilder):
    """#11 S37_AWG_AMP: U3701 LMH6643MAX/NOPB (C44880) — ChA G=1 Diff-to-SE + ChB Inverting G=-3 (Vcm=0V!) + 50R(2x100R 0.1%)"""
    s = SheetBuilder(
        37, "S37", "S37_AWG_AMP",
        "S37: 130MHz AWG DIFF AMP & INVERTING DRIVER — U3701 LMH6643MAX/NOPB (3M PARENT)",
        "C44880 (+-4V0_ANA) | ChA G=1 Diff-to-SE (3k/3k 0.1%, Vcm=+0.48V) | ChB Inv G=-3 (1k/3k 0.1%, Vcm=0V -> +-2.86V) | 2x100R=50R 250mW",
        "U3701", "C44880", "LMH6643MAX/NOPB", rank_str="#11 Tier A"
    )
    # LMH6643MAX at (540, 480):
    # Left (x=480): 1(OUTA):495, 2(-INA):485, 3(+INA):475, 4(V-):465
    # Right (x=600): 8(V+):495, 7(OUTB):485, 6(-INB):475, 5(+INB):465
    s.add_comp("U3701", "C44880", "LMH6643MAX/NOPB", "[PARENT] 130MHz Dual Op-Amp +-4V0_ANA AWG Output Stage (SOIC-8)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    # Power rails +-4V0_ANA + bypass (generously spaced clear of signals)
    s.add_port("P_POS_4V0", "IN", "POS_4V0_ANA", 780, 675, 0)
    s.add_comp("N_C3701", "C14663", "100nF 50V", "POS_4V0_ANA HF bypass", 650, 635, 90)
    s.add_comp("C3702", "C28323", "1uF 50V", "POS_4V0_ANA bulk bypass", 715, 635, 90)
    s.wire("POS_4V0_ANA", ["U3701.8", [615, 495], [615, 675], [650, 675], [715, 675], "PORT:P_POS_4V0"])
    s.wire("POS_4V0_ANA", [[650, 675], "N_C3701.1"])
    s.wire("POS_4V0_ANA", [[715, 675], "C3702.1"])
    s.add_gnd("GND_ISO", "N_C3701.2", dy=-15, dx=0, tag="F_GND_CP1")
    s.add_gnd("GND_ISO", "C3702.2", dy=-15, dx=0, tag="F_GND_CP2")

    s.add_port("P_NEG_4V0", "IN", "NEG_4V0_ANA", 190, 295, 180)
    s.add_comp("C3704", "C28323", "1uF 50V", "NEG_4V0_ANA bulk bypass", 270, 335, 90)
    s.add_comp("N_C3703", "C14663", "100nF 50V", "NEG_4V0_ANA HF bypass", 335, 335, 90)
    s.wire("NEG_4V0_ANA", ["PORT:P_NEG_4V0", [270, 295], [335, 295], [455, 295], [455, 465], "U3701.4"])
    s.wire("NEG_4V0_ANA", [[270, 295], "C3704.2"])
    s.wire("NEG_4V0_ANA", [[335, 295], "N_C3703.2"])
    s.add_gnd("GND_ISO", "C3704.1", dy=15, dx=0, tag="F_GND_CN1")
    s.add_gnd("GND_ISO", "N_C3703.1", dy=15, dx=0, tag="F_GND_CN2")

    # Ch A Unity-Gain Diff-to-Single-Ended (3.0k 0.1% x4 -> G = 3.0k/(3.0k+0.1k) = 0.968, Vcm=+0.48V, Vout=+-0.953V << +2.60V CMVR!)
    s.add_port("P_AWG_DIFF_N", "IN", "AWG_DIFF_N", 160, 565, 180)
    s.add_port("P_AWG_DIFF_P", "IN", "AWG_DIFF_P", 160, 475, 180)
    s.add_comp("R3701", "C136963", "3.0k 0.1%", "ChA diff inverting input R (G=1, low DAC loading)", 260, 565, 0)
    s.add_comp("R3702", "C136963", "3.0k 0.1%", "ChA diff feedback R (G=1)", 400, 625, 0)
    s.add_comp("R3703", "C136963", "3.0k 0.1%", "ChA diff non-inverting input R", 260, 475, 0)
    s.add_comp("R3704", "C136963", "3.0k 0.1%", "ChA diff non-inverting GND reference R", 405, 430, 90)
    s.wire("AWG_DIFF_N", ["PORT:P_AWG_DIFF_N", "R3701.1"])
    s.wire("AWG_INA_N", ["R3701.2", [350, 565], [350, 485], "U3701.2"])
    s.wire("AWG_INA_N", [[350, 565], [350, 625], "R3702.1"])
    s.wire("AWG_DIFF_P", ["PORT:P_AWG_DIFF_P", "R3703.1"])
    s.wire("AWG_INA_P", ["R3703.2", [405, 475], "U3701.3"])
    s.wire("AWG_INA_P", [[405, 475], "R3704.1"])
    s.add_gnd("GND_ISO", "R3704.2", dy=-15, dx=0, tag="F_GND_R4")

    # Ch A OUTA(1: 480,495) -> R3702.2(420,625) -> routed cleanly down under IC to Ch B inverting input R3706 (1.0k 0.1%)
    # Ch B Inverting G=-3.0 Stage: +INB(5) = GND_ISO (Vcm=0.00V DEAD CENTER IN CMVR!), R3706=1.0k, R3707=3.0k -> +-2.86V (5.72Vpp)!
    s.add_comp("R3706", "C110776", "1.0k 0.1%", "ChB inverting gain-set input R (G=-3.0, Vcm=0V)", 690, 385, 0)
    s.add_comp("R3707", "C136963", "3.0k 0.1%", "ChB inverting feedback R (G=-3.0 -> +-2.86V RRO)", 710, 550, 0)
    s.wire("AWG_STG1_OUT", ["U3701.1", [465, 495], [465, 625], "R3702.2"])
    s.wire("AWG_STG1_OUT", [[465, 625], [465, 650], [585, 650], [585, 385], "R3706.1"])
    s.wire("AWG_INB_N", ["R3706.2", [755, 385], [755, 435], [645, 435], [645, 475], "U3701.6"])
    s.wire("AWG_INB_N", [[645, 475], [645, 550], "R3707.1"])
    s.add_gnd("GND_ISO", "U3701.5", dy=-35, dx=20, tag="F_GND_INB_P")

    # Output 50.0R 0.1% / 250mW short-circuit-proof termination: R3705 (100R 0.1%) || R3708 (100R 0.1%)
    s.add_comp("R3705", "C122970", "100R 0.1%", "50R output term half A (2x100R = 50.0R 250mW DC-short safe)", 845, 515, 0)
    s.add_comp("R3708", "C122970", "100R 0.1%", "50R output term half B (2x100R = 50.0R 250mW DC-short safe)", 845, 455, 0)
    s.add_port("P_AWG_OUT", "OUT", "AWG_OUT_NODE", 960, 485, 0)
    s.wire("AWG_BUF_OUT", ["U3701.7", [780, 485], [780, 515], "R3705.1"])
    s.wire("AWG_BUF_OUT", [[780, 515], [780, 550], "R3707.2"])
    s.wire("AWG_BUF_OUT", [[780, 485], [780, 455], "R3708.1"])
    s.wire("AWG_OUT_NODE", ["R3705.2", [905, 515], [905, 485], "PORT:P_AWG_OUT"])
    s.wire("AWG_OUT_NODE", ["R3708.2", [905, 455], [905, 485]])

    s.add_note(150, 235, "CMVR-SAFE TOPOLOGY: ChA G=1 (+-0.95V, Vcm=+0.48V << +2.60V) -> ChB INVERTING G=-3 (+INB=0V -> Vcm=0V!) -> +-2.86V (5.72Vpp) -> 2x100R=50R 250mW.", "#225533", 8, True)
    return s.save()


def build_s28(SheetBuilder):
    """#12 S28_AFE_STAGE1: U2801 OPA2197IDR (C139363) — CH1/CH2 Stage 1 Buffers + DMM 15k/10k Dividers"""
    s = SheetBuilder(
        28, "S28", "S28_AFE_STAGE1",
        "S28: CH1/CH2 STAGE 1 HIGH-Z BUFFER — U2801 OPA2197IDR (3M PARENT)",
        "C139363 (+-4.0V_ANA, 2pA, 25uV) | ChA=CH1 Unity Buffer + 15k/10k (0.1%) DMM Div | ChB=CH2 Unity Buffer + 15k/10k DMM Div",
        "U2801", "C139363", "OPA2197IDR", rank_str="#12 Tier A"
    )
    # OPA2197IDR at (520, 480):
    # Left (x=460): 1(OUT/A):495, 2(-IN/A):485, 3(+IN/A):475, 4(-VS):465
    # Right (x=580): 8(+VS):495, 7(OUT/B):485, 6(-IN/B):475, 5(+IN/B):465
    s.add_comp("U2801", "C139363", "OPA2197IDR", "[PARENT] Precision Dual Op-Amp +-4V0_ANA CH1/CH2 Stage 1 Buffer (SOIC-8)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    # +-4V0_ANA Power rails
    s.add_port("P_POS_4V0", "IN", "POS_4V0_ANA", 760, 630, 0)
    s.add_comp("N_C2801", "C14663", "100nF 50V", "POS_4V0_ANA HF bypass", 640, 590, 90)
    s.wire("POS_4V0_ANA", ["U2801.8", [600, 495], [600, 630], [640, 630], "PORT:P_POS_4V0"])
    s.wire("POS_4V0_ANA", [[640, 630], "N_C2801.1"])
    s.add_gnd("GND_ISO", "N_C2801.2", dy=-15, dx=0, tag="F_GND_CP")

    s.add_port("P_NEG_4V0", "IN", "NEG_4V0_ANA", 260, 340, 180)
    s.add_comp("N_C2802", "C14663", "100nF 50V", "NEG_4V0_ANA HF bypass", 360, 380, 90)
    s.wire("NEG_4V0_ANA", ["PORT:P_NEG_4V0", [360, 340], [440, 340], [440, 465], "U2801.4"])
    s.wire("NEG_4V0_ANA", [[360, 340], "N_C2802.2"])
    s.add_gnd("GND_ISO", "N_C2802.1", dy=15, dx=0, tag="F_GND_CN")

    # Ch A (CH1): CH1_CLAMP_OUT -> +IN/A(3), OUT/A(1) tied to -IN/A(2) -> CH1_BUF_OUT + 15k/10k divider -> CH1_DMM_IN
    s.add_port("P_CH1_IN", "IN", "CH1_CLAMP_OUT", 180, 475, 180)
    s.wire("CH1_CLAMP_OUT", ["PORT:P_CH1_IN", "U2801.3"])
    s.add_port("P_CH1_BUF", "OUT", "CH1_BUF_OUT", 180, 595, 180)
    s.add_comp("R2801", "C318137", "15k 0.1%", "CH1 DMM 1:2.5 divider upper (+-3.0V -> +-1.20V)", 310, 540, 0)
    s.add_comp("R2802", "C95204", "10k 0.1%", "CH1 DMM 1:2.5 divider lower", 250, 500, 90)
    s.add_port("P_CH1_DMM", "OUT", "CH1_DMM_IN", 180, 540, 180)
    s.wire("CH1_BUF_OUT", ["U2801.1", [410, 495], [410, 595], "PORT:P_CH1_BUF"])
    s.wire("CH1_BUF_OUT", ["U2801.2", [410, 485], [410, 495]])
    s.wire("CH1_BUF_OUT", [[410, 540], "R2801.2"])
    s.wire("CH1_DMM_IN", ["R2801.1", [250, 540], "PORT:P_CH1_DMM"])
    s.wire("CH1_DMM_IN", [[250, 540], "R2802.1"])
    s.add_gnd("GND_ISO", "R2802.2", dy=-10, dx=0, tag="F_GND_R2")

    # Ch B (CH2): CH2_CLAMP_OUT -> +IN/B(5), OUT/B(7) tied to -IN/B(6) -> CH2_BUF_OUT + 15k/10k divider -> CH2_DMM_IN
    s.add_port("P_CH2_IN", "IN", "CH2_CLAMP_OUT", 880, 420, 0)
    s.wire("CH2_CLAMP_OUT", ["U2801.5", [630, 465], [630, 420], "PORT:P_CH2_IN"])
    s.add_port("P_CH2_BUF", "OUT", "CH2_BUF_OUT", 880, 540, 0)
    s.add_comp("R2803", "C318137", "15k 0.1%", "CH2 DMM 1:2.5 divider upper (+-3.0V -> +-1.20V)", 740, 485, 0)
    s.add_comp("R2804", "C95204", "10k 0.1%", "CH2 DMM 1:2.5 divider lower", 810, 445, 90)
    s.add_port("P_CH2_DMM", "OUT", "CH2_DMM_IN", 880, 485, 0)
    s.wire("CH2_BUF_OUT", ["U2801.7", [680, 485], "R2803.1"])
    s.wire("CH2_BUF_OUT", ["U2801.6", [680, 475], [680, 485]])
    s.wire("CH2_BUF_OUT", [[680, 485], [680, 540], "PORT:P_CH2_BUF"])
    s.wire("CH2_DMM_IN", ["R2803.2", [810, 485], "PORT:P_CH2_DMM"])
    s.wire("CH2_DMM_IN", [[810, 485], "R2804.1"])
    s.add_gnd("GND_ISO", "R2804.2", dy=-15, dx=0, tag="F_GND_R4")

    s.add_note(150, 260, "OPA2197 (+-4.0V_ANA): +-3.0V full-scale buffers -> Stage 2 (OPA365) & 15k/10k 0.1% divider -> +-1.20V to ADS131M04.", "#225533", 8, True)
    return s.save()


def build_s09(SheetBuilder):
    """#13 S09_VREF_2V5: U0901 REF5025AIDGKR (C2156492)"""
    s = SheetBuilder(
        9, "S09", "S09_VREF_2V5",
        "S09: PRECISION +2.500V REFERENCE — U0901 REF5025AIDGKR (3M PARENT)",
        "C2156492 (+-0.1%, 8ppm/C) | 5V_ISO -> +2V5_REF (1uF+10uF) | TRIM/NR 1uF | DNC(1,8), NC(7), TEMP(3) open | NEVER TO ADS131M04",
        "U0901", "C2156492", "REF5025AIDGKR", rank_str="#13 Tier A"
    )
    # REF5025 at (520, 480):
    # Left (x=465): 1(DNC):495, 2(VIN):485, 3(TEMP):475, 4(GND):465
    # Right (x=575): 8(DNC):495, 7(NC):485, 6(VOUT):475, 5(TRIM/NR):465
    s.add_comp("U0901", "C2156492", "REF5025AIDGKR", "[PARENT] Precision 2.500V Reference +-0.1% 8ppm/C (VSSOP-8)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    s.add_nc("U0901", "1", "DNC per TI REF50xx datasheet Table 6-1")
    s.add_nc("U0901", "3", "TEMP monitor output unused")
    s.add_nc("U0901", "7", "NC per TI REF50xx datasheet Table 6-1")
    s.add_nc("U0901", "8", "DNC per TI REF50xx datasheet Table 6-1")

    # VIN = 5V_ISO + 1uF + 100nF
    s.add_port("P_5V_ISO", "IN", "5V_ISO", 220, 560, 180)
    s.add_comp("N_C0901", "C28323", "1uF 25V", "VIN 1uF bypass per PDF Sec 11", 320, 520, 90)
    s.add_comp("N_C0902", "C14663", "100nF 50V", "VIN 100nF HF bypass", 380, 520, 90)
    s.wire("5V_ISO", ["PORT:P_5V_ISO", [320, 560], [380, 560], [430, 560], [430, 485], "U0901.2"])
    s.wire("5V_ISO", [[320, 560], "N_C0901.1"])
    s.wire("5V_ISO", [[380, 560], "N_C0902.1"])
    s.add_gnd("GND_ISO", "N_C0901.2", dy=-20, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C0902.2", dy=-20, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "U0901.4", dy=-35, dx=-25, tag="F_GND_IC")

    # VOUT = 2V5_REF + 1uF + 10uF
    s.add_port("P_2V5_REF", "OUT", "2V5_REF", 860, 540, 0)
    s.add_comp("N_C0903", "C28323", "1uF 25V", "VOUT stability cap", 700, 500, 90)
    s.add_comp("C0904", "C15850", "10uF 25V", "VOUT noise-reduction cap per PDF Table 10-1", 760, 500, 90)
    s.wire("2V5_REF", ["U0901.6", [630, 475], [630, 540], [700, 540], [760, 540], "PORT:P_2V5_REF"])
    s.wire("2V5_REF", [[700, 540], "N_C0903.1"])
    s.wire("2V5_REF", [[760, 540], "C0904.1"])
    s.add_gnd("GND_ISO", "N_C0903.2", dy=-20, dx=0, tag="F_GND_C3")
    s.add_gnd("GND_ISO", "C0904.2", dy=-20, dx=0, tag="F_GND_C4")

    # TRIM/NR (Pin 5) -> 1uF to GND_ISO per PDF Table 10-1
    s.add_comp("N_C0905", "C28323", "1uF 25V", "TRIM/NR noise reduction cap (PDF Table 10-1)", 640, 415, 90)
    s.wire("VREF_NR", ["U0901.5", [640, 465], "N_C0905.1"])
    s.add_gnd("GND_ISO", "N_C0905.2", dy=-20, dx=0, tag="F_GND_NR")

    s.add_note(150, 270, "INVARIANT: 2V5_REF feeds ONLY S10 (1V0_MID & Ohm ref buffers). NEVER connect to ADS131M04 (uses internal 1.200V ref).", "#AA1111", 9, True)
    return s.save()


def build_s10(SheetBuilder):
    """#14 S10_OPA_REF_OHM: U1001 OPA2197IDR (C139363) — ChA=1V0_MID Buffer, ChB=2V5 Ohm Ref Buffer"""
    s = SheetBuilder(
        10, "S10", "S10_OPA_REF_OHM",
        "S10: 1.000V MID & OHM REF BUFFERS — U1001 OPA2197IDR (3M PARENT)",
        "C139363 (+-4.0V_ANA) | ChA: 2V5_REF -> 15k/10k (0.1%) -> +1.000V (1V0_MID) | ChB: 2V5_REF Unity Buffer -> OHM_REF_SRC",
        "U1001", "C139363", "OPA2197IDR", rank_str="#14 Tier A"
    )
    # OPA2197IDR at (540, 480):
    # Left (x=480): 1(OUT/A):495, 2(-IN/A):485, 3(+IN/A):475, 4(-VS):465
    # Right (x=600): 8(+VS):495, 7(OUT/B):485, 6(-IN/B):475, 5(+IN/B):465
    s.add_comp("U1001", "C139363", "OPA2197IDR", "[PARENT] Precision Dual Op-Amp 1V0_MID & Ohm Reference Buffers (SOIC-8)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    # +-4V0_ANA Power rails
    s.add_port("P_POS_4V0", "IN", "POS_4V0_ANA", 780, 620, 0)
    s.add_comp("N_C1001", "C14663", "100nF 50V", "POS_4V0_ANA HF bypass", 660, 580, 90)
    s.wire("POS_4V0_ANA", ["U1001.8", [620, 495], [620, 620], [660, 620], "PORT:P_POS_4V0"])
    s.wire("POS_4V0_ANA", [[660, 620], "N_C1001.1"])
    s.add_gnd("GND_ISO", "N_C1001.2", dy=-15, dx=0, tag="F_GND_CP")

    s.add_port("P_NEG_4V0", "IN", "NEG_4V0_ANA", 260, 305, 180)
    s.add_comp("N_C1002", "C14663", "100nF 50V", "NEG_4V0_ANA HF bypass", 380, 345, 90)
    s.wire("NEG_4V0_ANA", ["PORT:P_NEG_4V0", [380, 305], [455, 305], [455, 465], "U1001.4"])
    s.wire("NEG_4V0_ANA", [[380, 305], "N_C1002.2"])
    s.add_gnd("GND_ISO", "N_C1002.1", dy=15, dx=0, tag="F_GND_CN")

    # 2V5_REF input -> Ch A 15k/10k divider (+1.000V) AND Ch B +IN/B(5) directly
    s.add_port("P_2V5_REF", "IN", "2V5_REF", 160, 475, 180)
    s.add_comp("R1001", "C318137", "15k 0.1%", "2V5_REF -> +1.000V upper divider resistor", 260, 475, 0)
    s.add_comp("R1002", "C95204", "10k 0.1%", "2V5_REF -> +1.000V lower divider resistor", 330, 435, 90)
    s.add_comp("C1003", "C14663", "100nF 50V", "1.000V divider noise filter cap", 425, 435, 90)
    s.wire("2V5_REF", ["PORT:P_2V5_REF", [210, 475], "R1001.1"])
    s.wire("2V5_REF", [[210, 475], [210, 275], [640, 275], [640, 465], "U1001.5"])
    s.wire("REF_1V0_DIV", ["R1001.2", [330, 475], [425, 475], "U1001.3"])
    s.wire("REF_1V0_DIV", [[330, 475], "R1002.1"])
    s.wire("REF_1V0_DIV", [[425, 475], "C1003.1"])
    s.add_gnd("GND_ISO", "R1002.2", dy=-15, dx=0, tag="F_GND_R2")
    s.add_gnd("GND_ISO", "C1003.2", dy=-15, dx=0, tag="F_GND_C3")

    # Ch A Unity Buffer OUT/A(1) = -IN/A(2) -> 1V0_MID
    s.add_port("P_1V0_MID", "OUT", "1V0_MID", 220, 580, 180)
    s.wire("1V0_MID", ["U1001.1", [430, 495], [430, 580], "PORT:P_1V0_MID"])
    s.wire("1V0_MID", ["U1001.2", [430, 485], [430, 495]])

    # Ch B Unity Buffer OUT/B(7) = -IN/B(6) -> OHM_REF_SRC (buffers 2.500V for S27 PhotoMOS)
    s.add_port("P_OHM_REF_SRC", "OUT", "OHM_REF_SRC", 860, 485, 0)
    s.wire("OHM_REF_SRC", ["U1001.7", [680, 485], "PORT:P_OHM_REF_SRC"])
    s.wire("OHM_REF_SRC", ["U1001.6", [680, 475], [680, 485]])

    s.add_note(150, 260, "ChA: 2.500V * 10k/(15k+10k) = +1.000V (1V0_MID for MS9280 Fig 4). ChB: Isolated 2.500V Ohm/Continuity buffer.", "#225533", 8, True)
    return s.save()


def build_s32(SheetBuilder):
    """#15 S32_ADC_CH2: U3201 MS9280 (C1509021) — Symmetric copy of S31 (CH2)"""
    s = SheetBuilder(
        32, "S32", "S32_ADC_CH2",
        "S32: CH2 35MSPS 10-BIT ADC — U3201 MS9280 (3M PARENT)",
        "C1509021 | +3V3_ANA | Internal 2V Ref (PDF Fig 4: 0.00~2.00V, center 1.00V) | CLK 22R | STBY=ADC_PWDN",
        "U3201", "C1509021", "MS9280", rank_str="#15 Tier A"
    )
    s.add_comp("U3201", "C1509021", "MS9280", "[PARENT] 10-bit 35MSPS CMOS ADC CH2 (SSOP-28)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "14"}, {"type": "right_of", "a": "28", "b": "1"}])

    s.add_gnd("GND_ISO", "U3201.1", dy=0, dx=-35, tag="F_AVSS")
    s.add_gnd("GND_ISO", "U3201.14", dy=0, dx=-35, tag="F_DRVSS")
    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 300, 640, 180)
    s.add_comp("N_C3201", "C14663", "100nF 50V", "DRVDD HF bypass", 380, 600, 90)
    s.add_comp("N_C3202", "C14663", "100nF 50V", "AVDD HF bypass", 660, 600, 90)
    s.add_comp("C3203", "C15850", "10uF 25V", "ADC 3V3_ANA bulk decoupler", 730, 600, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [380, 640], [660, 640], [730, 640]])
    s.wire("3V3_ANA", [[380, 640], "N_C3201.1"])
    s.wire("3V3_ANA", [[380, 640], [430, 640], [430, 535], "U3201.2"])
    s.wire("3V3_ANA", [[660, 640], "N_C3202.1"])
    s.wire("3V3_ANA", [[660, 640], [610, 640], [610, 545], "U3201.28"])
    s.wire("3V3_ANA", [[730, 640], "C3203.1"])
    s.add_gnd("GND_ISO", "N_C3201.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C3202.2", dy=-15, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "C3203.2", dy=-15, dx=0, tag="F_GND_C3")

    for bit in range(10):
        pnum = str(3 + bit)
        _, py = s.pt(f"U3201.{pnum}")
        s.add_port(f"P_ADC2_D{bit}", "OUT", f"ADC2_D{bit}", 290, py, 180)
        s.wire(f"ADC2_D{bit}", [f"PORT:P_ADC2_D{bit}", f"U3201.{pnum}"])
    s.add_nc("U3201", "13", "OTR out-of-range flag unused")

    s.add_port("P_CH2_ADC_IN", "IN", "CH2_ADC_IN", 920, 535, 0)
    s.wire("CH2_ADC_IN", ["U3201.27", "PORT:P_CH2_ADC_IN"])

    s.add_comp("N_C3204", "C28323", "1uF 50V", "VREF 1uF bypass per PDF Fig 4", 840, 495, 90)
    s.add_comp("N_C3205", "C14663", "100nF 50V", "VREF 100nF bypass per PDF Fig 4", 900, 495, 90)
    s.wire("ADC2_VREF", ["U3201.26", [790, 525], [840, 525], [900, 525]])
    s.wire("ADC2_VREF", [[840, 525], "N_C3204.1"])
    s.wire("ADC2_VREF", [[900, 525], "N_C3205.1"])
    s.wire("ADC2_VREF", ["U3201.21", [790, 475], [790, 525]])
    s.add_gnd("GND_ISO", "N_C3204.2", dy=-15, dx=0, tag="F_GND_VREF1")
    s.add_gnd("GND_ISO", "N_C3205.2", dy=-15, dx=0, tag="F_GND_VREF2")

    for pnum, nm in [("25", "REFBS"), ("20", "CLAMPIN"), ("19", "CLAMP"), ("18", "REFSENSE"), ("16", "3ST")]:
        s.add_gnd("GND_ISO", f"U3201.{pnum}", dy=0, dx=25, tag=f"F_GND_{nm}")
    s.add_pwr("3V3_ANA", "U3201.23", dy=0, dx=25, tag="F_MODE_AVDD")

    s.add_comp("N_C3206", "C15850", "10uF 25V", "REFTF-REFBF 10uF decoupler per PDF Fig 3", 680, 340, 90)
    s.add_comp("N_C3207", "C14663", "100nF 50V", "REFTF-REFBF 100nF decoupler per PDF Fig 3", 740, 340, 90)
    s.add_comp("N_C3208", "C14663", "100nF 50V", "REFTF to GND 100nF per PDF Fig 3", 810, 340, 90)
    s.add_comp("N_C3209", "C14663", "100nF 50V", "REFBF to GND 100nF per PDF Fig 3", 870, 340, 90)
    s.wire("ADC2_REFBF", ["U3201.24", [645, 505], [645, 380], [680, 380], [740, 380], [870, 380]])
    s.wire("ADC2_REFBF", [[680, 380], "N_C3206.1"])
    s.wire("ADC2_REFBF", [[740, 380], "N_C3207.1"])
    s.wire("ADC2_REFBF", [[870, 380], "N_C3209.1"])
    s.wire("ADC2_REFTF", ["U3201.22", [635, 485], [635, 305], [680, 305], [740, 305], [775, 305], [775, 365], [810, 365], "N_C3208.1"])
    s.wire("ADC2_REFTF", [[680, 305], "N_C3206.2"])
    s.wire("ADC2_REFTF", [[740, 305], "N_C3207.2"])
    s.add_gnd("GND_ISO", "N_C3208.2", dy=-15, dx=0, tag="F_GND_REFTF")
    s.add_gnd("GND_ISO", "N_C3209.2", dy=-15, dx=0, tag="F_GND_REFBF")

    s.add_port("P_ADC_PWDN", "IN", "ADC_PWDN", 920, 435, 0)
    s.wire("ADC_PWDN", ["U3201.17", "PORT:P_ADC_PWDN"])
    s.add_comp("R3201", "C23345", "22R 1%", "ADC_CLK series damping resistor", 760, 415, 0)
    s.add_port("P_ADC_CLK", "IN", "ADC_CLK", 920, 415, 0)
    s.wire("ADC2_CLK_DAMP", ["U3201.15", "R3201.1"])
    s.wire("ADC_CLK", ["R3201.2", "PORT:P_ADC_CLK"])

    s.add_note(150, 260, "CH2 Symmetric MS9280 PDF Fig 4 (Internal 2V Ref): AIN = 0.00V..2.00V (center +1.000V).", "#225533", 8, True)
    return s.save()


def build_s30(SheetBuilder):
    """#16 S30_AFE_STG2_CH2: U3001 OPA365AIDBVR (C96626) — STRICT +3V3_ANA SINGLE SUPPLY"""
    s = SheetBuilder(
        30, "S30", "S30_AFE_STG2_CH2",
        "S30: CH2 STAGE 2 AFE — U3001 OPA365AIDBVR (3M PARENT)",
        "C96626 (50MHz, +3V3_ANA SINGLE SUPPLY ONLY! NEVER +-4V0_ANA) | Gain -1/3 (3k/1k 0.1%) + 1.000V center -> 0.00~2.00V to MS9280",
        "U3001", "C96626", "OPA365AIDBVR", rank_str="#16 Tier A"
    )
    s.add_comp("U3001", "C96626", "OPA365AIDBVR", "[PARENT] 50MHz R-R Op-Amp CH2 Stage 2 (+3V3_ANA SINGLE SUPPLY ONLY!)", 540, 480, 0,
               assertions=[{"type": "above", "a": "5", "b": "2"}, {"type": "right_of", "a": "1", "b": "4"}])

    s.add_port("P_3V3_ANA", "IN", "3V3_ANA", 300, 620, 180)
    s.add_comp("N_C3001", "C14663", "100nF 50V", "OPA365 +3V3_ANA HF bypass", 440, 580, 90)
    s.add_comp("C3002", "C28323", "1uF 50V", "OPA365 +3V3_ANA bulk bypass", 380, 580, 90)
    s.wire("3V3_ANA", ["PORT:P_3V3_ANA", [380, 620], [440, 620], [540, 620], "U3001.5"])
    s.wire("3V3_ANA", [[380, 620], "C3002.1"])
    s.wire("3V3_ANA", [[440, 620], "N_C3001.1"])
    s.add_gnd("GND_ISO", "C3002.2", dy=-15, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", "N_C3001.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "U3001.2", dy=-45, dx=0, tag="F_GND_VS")

    s.add_port("P_CH2_BUF_OUT", "IN", "CH2_BUF_OUT", 180, 490, 180)
    s.add_comp("R3001", "C136963", "3.0k 0.1%", "Stage 2 input resistor (Gain = -1/3)", 310, 490, 0)
    s.add_comp("R3002", "C110776", "1.0k 0.1%", "Stage 2 feedback resistor", 540, 560, 0)
    s.wire("CH2_BUF_OUT", ["PORT:P_CH2_BUF_OUT", "R3001.1"])
    s.wire("CH2_STG2_SUM", ["R3001.2", [485, 490], "U3001.4"])
    s.wire("CH2_STG2_SUM", [[485, 490], [485, 560], "R3002.1"])
    s.wire("CH2_STG2_OUT", ["U3001.1", [620, 480], [620, 560], "R3002.2"])

    s.add_port("P_1V0_MID", "IN", "1V0_MID", 180, 410, 180)
    s.add_comp("R3003", "C110776", "1.0k 0.1%", "1V0_MID -> +0.750V bias upper resistor", 310, 410, 0)
    s.add_comp("R3004", "C136963", "3.0k 0.1%", "1V0_MID -> +0.750V bias lower resistor", 390, 365, 90)
    s.add_comp("C3003", "C14663", "100nF 50V", "+0.750V bias noise filter cap", 465, 365, 90)
    s.wire("1V0_MID", ["PORT:P_1V0_MID", "R3003.1"])
    s.wire("CH2_STG2_VBIAS", ["R3003.2", [390, 410], [465, 410], [465, 470], "U3001.3"])
    s.wire("CH2_STG2_VBIAS", [[390, 410], "R3004.1"])
    s.wire("CH2_STG2_VBIAS", [[465, 410], "C3003.1"])
    s.add_gnd("GND_ISO", "R3004.2", dy=-15, dx=0, tag="F_GND_R4")
    s.add_gnd("GND_ISO", "C3003.2", dy=-15, dx=0, tag="F_GND_C3")

    s.add_comp("R3005", "C23345", "22R 1%", "ADC SHA kickback isolation resistor", 710, 480, 0)
    s.add_port("P_CH2_ADC_IN", "OUT", "CH2_ADC_IN", 860, 480, 0)
    s.wire("CH2_STG2_OUT", [[620, 480], "R3005.1"])
    s.wire("CH2_ADC_IN", ["R3005.2", "PORT:P_CH2_ADC_IN"])

    s.add_note(150, 265, "ABSOLUTE INVARIANT: U3001 (OPA365, max 5.5V) MUST run ONLY on +3V3_ANA single supply. NEVER connect +-4V0_ANA!", "#AA1111", 9, True)
    return s.save()


def build_s03(SheetBuilder):
    """#17 S03_OTG_EFUSE: U0301 TPS2553DDBVR (C521201) + N_NT0301/02 + 68k R_ILIM (GND_OTG)"""
    s = SheetBuilder(
        3, "S03", "S03_OTG_EFUSE",
        "S03: OTG 400mA CURRENT LIMIT eFUSE — U0301 TPS2553DDBVR (3M PARENT)",
        "C521201 (GND_OTG host side!) | EN Active-HIGH | R_ILIM=68k (~400mA limit) | N_NT0301/02 Reducer Pads",
        "U0301", "C521201", "TPS2553DDBVR", rank_str="#17 Tier A"
    )
    # TPS2553 at (520, 480): Left(475): 1(IN):490, 2(GND):480, 3(EN):470 | Right(565): 6(OUT):490, 5(ILIM):480, 4(#FAULT):470
    s.add_comp("U0301", "C521201", "TPS2553DDBVR", "[PARENT] 400mA Programmable Current-Limit OTG Switch (SOT-23-6)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "6", "b": "1"}])

    # Input: 5V_OTG_RAW -> N_NT0301 (ADX_RED_150_030) -> OTG_EFUSE_IN -> U0301.1, EN(3) via 10k, #FAULT(4) via 100k, C_IN
    s.add_port("P_5V_OTG_RAW", "IN", "5V_OTG_RAW", 160, 560, 180)
    s.add_comp("N_NT0301", None, "ADX_RED_150_030", "5V_OTG_RAW (0.80mm) -> OTG_EFUSE_IN (0.30mm) Reducer Pad", 250, 560, 0,
               reducer_device="ADX_RED_150_030", add_into_bom=False)
    s.add_comp("N_C0301", "C14663", "100nF 50V", "TPS2553 IN HF bypass (PDF mandatory >=0.1uF)", 330, 520, 90)
    s.add_comp("C0302", "C15850", "10uF 25V", "TPS2553 IN bulk cap", 390, 520, 90)
    s.add_comp("R0301", "C25804", "10k 1%", "TPS2553D Active-HIGH EN pull-up", 435, 520, 90)
    s.wire("5V_OTG_RAW", ["PORT:P_5V_OTG_RAW", "N_NT0301.1"])
    s.wire("OTG_EFUSE_IN", ["N_NT0301.2", [330, 560], [390, 560], [435, 560], [455, 560], [455, 490], "U0301.1"])
    s.wire("OTG_EFUSE_IN", [[330, 560], "N_C0301.1"])
    s.wire("OTG_EFUSE_IN", [[390, 560], "C0302.1"])
    s.wire("OTG_EFUSE_IN", [[435, 560], "R0301.1"])
    s.wire("OTG_EFUSE_EN", ["R0301.2", [435, 470], "U0301.3"])

    # Output: U0301.6 -> OTG_EFUSE_OUT -> C_OUT + N_NT0302 (rot=180: Pin2 Thin left, Pin1 Wide right) -> 5V_OTG_LIM
    s.add_comp("N_C0303", "C14663", "100nF 50V", "TPS2553 OUT HF bypass", 650, 520, 90)
    s.add_comp("C0304", "C15850", "10uF 25V", "TPS2553 OUT bulk cap", 710, 520, 90)
    s.add_comp("N_NT0302", None, "ADX_RED_150_030", "5V_OTG_LIM (0.80mm) -> OTG_EFUSE_OUT (0.30mm) Reducer Pad", 800, 560, 180,
               reducer_device="ADX_RED_150_030", add_into_bom=False)
    s.add_port("P_5V_OTG_LIM", "OUT", "5V_OTG_LIM", 910, 560, 0)
    s.wire("OTG_EFUSE_OUT", ["U0301.6", [610, 490], [610, 560], [650, 560], [710, 560], "N_NT0302.2"])
    s.wire("OTG_EFUSE_OUT", [[650, 560], "N_C0303.1"])
    s.wire("OTG_EFUSE_OUT", [[710, 560], "C0304.1"])
    s.wire("5V_OTG_LIM", ["N_NT0302.1", "PORT:P_5V_OTG_LIM"])

    # R_ILIM = 68k (C23231) -> ~395mA nom limit (347..435mA), #FAULT 100k PU to OTG_EFUSE_OUT
    s.add_comp("R0302", "C23231", "68k 1%", "ILIM resistor (~400mA OTG current limit per TI Eq.)", 640, 420, 90)
    s.add_comp("R0303", "C25803", "100k 1%", "#FAULT open-drain pull-up", 750, 440, 90)
    s.wire("OTG_EFUSE_ILIM", ["U0301.5", [640, 480], "R0302.1"])
    s.wire("OTG_EFUSE_FAULT", ["U0301.4", [750, 470], "R0303.1"])
    s.wire("OTG_EFUSE_OUT", [[710, 560], [750, 560], [750, 480], [750, 480]])  # wait: connect R0303.2 cleanly!
    # Wait: R0303 at (750, 440) rot=90 -> pin1=(750,460), pin2=(750,420)! Better: pull R0303 UP to 560!
    s.sheet["components"] = [c for c in s.sheet["components"] if c["ref"] != "R0303"]
    s.sheet["wires"] = [w for w in s.sheet["wires"] if w["net"] != "OTG_EFUSE_FAULT" and [750, 480] not in w["path"]]
    s.sheet["connections"].pop("OTG_EFUSE_FAULT", None)
    s.add_comp("R0303", "C25803", "100k 1%", "#FAULT open-drain pull-up to OTG_EFUSE_OUT", 755, 515, 90)
    # R0303.1=(755,535), R0303.2=(755,495)
    s.wire("OTG_EFUSE_OUT", [[710, 560], [755, 560], "R0303.1"])
    s.wire("OTG_EFUSE_FAULT", ["U0301.4", [755, 470], "R0303.2"])

    # GND_OTG (HOST DOMAIN ONLY!)
    s.add_gnd("GND_OTG", "N_C0301.2", dy=-25, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_OTG", "C0302.2", dy=-25, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_OTG", "U0301.2", dy=-45, dx=-25, tag="F_GND_IC")
    s.add_gnd("GND_OTG", "N_C0303.2", dy=-15, dx=0, tag="F_GND_C3")
    s.add_gnd("GND_OTG", "C0304.2", dy=-15, dx=0, tag="F_GND_C4")
    s.add_gnd("GND_OTG", "R0302.2", dy=-20, dx=0, tag="F_GND_ILIM")

    s.add_note(150, 270, "HOST DOMAIN (GND_OTG ONLY): TPS2553D (EN=Active-HIGH) limits OTG inrush/load to ~400mA (R_ILIM=68k) with reverse-current blocking.", "#AA1111", 9, True)
    return s.save()


def _build_tps7a20(SheetBuilder, idx, page_id, name, out_net, rank_str, desc_note):
    s = SheetBuilder(
        idx, page_id, name,
        f"{page_id}: ULTRA-LOW-NOISE 3.3V LDO ({out_net}) — U{idx:02d}01 TPS7A2033PDBVR (3M PARENT)",
        f"C2862740 (7uVrms, 300mA, 95dB PSRR, COUT 0.47~200uF) | 5V_ISO -> {out_net} | EN=5V_ISO | 10uF+100nF in, 1uF+10uF out",
        f"U{idx:02d}01", "C2862740", "TPS7A2033PDBVR", rank_str=rank_str
    )
    # TPS7A2033PDBVR (C2862740) at (520, 480):
    # Left(485): 1(IN):490, 2(GND):480, 3(EN):470 | Right(555): 5(OUT):485, 4(NC):475
    u = f"U{idx:02d}01"
    s.add_comp(u, "C2862740", "TPS7A2033PDBVR", f"[PARENT] 300mA 7uVrms Ultra-Low-Noise 3.3V LDO for {out_net} (SOT-23-5, COUT<=200uF)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "5", "b": "1"}])
    s.add_nc(u, "4", "N/C per TI TPS7A20 DBV Pin Functions p.4")

    s.add_port("P_5V_ISO", "IN", "5V_ISO", 200, 560, 180)
    s.add_comp(f"C{idx:02d}01", "C15850", "10uF 25V", "LDO input bulk cap (CIN >= 1uF rec)", 310, 520, 90)
    s.add_comp(f"N_C{idx:02d}02", "C14663", "100nF 50V", "LDO input HF bypass", 385, 520, 90)
    s.wire("5V_ISO", ["PORT:P_5V_ISO", [310, 560], [385, 560], [450, 560], [450, 490], f"{u}.1"])
    s.wire("5V_ISO", [[450, 490], [450, 470], f"{u}.3"])  # EN Active-HIGH tied to IN (VIN <= 6.0V rec)
    s.wire("5V_ISO", [[310, 560], f"C{idx:02d}01.1"])
    s.wire("5V_ISO", [[385, 560], f"N_C{idx:02d}02.1"])
    s.add_gnd("GND_ISO", f"C{idx:02d}01.2", dy=-20, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", f"N_C{idx:02d}02.2", dy=-20, dx=0, tag="F_GND_C2")
    s.add_gnd("GND_ISO", f"{u}.2", dy=-45, dx=-25, tag="F_GND_IC")

    s.add_port(f"P_{out_net}", "OUT", out_net, 840, 560, 0)
    s.add_comp(f"N_C{idx:02d}03", "C28323", "1uF 50V", "LDO output 1uF local ceramic cap (COUT min 0.47uF)", 640, 520, 90)
    s.add_comp(f"C{idx:02d}04", "C15850", "10uF 25V", f"{out_net} rail bulk cap (total rail << 200uF max)", 715, 520, 90)
    s.wire(out_net, [f"{u}.5", [600, 485], [600, 560], [640, 560], [715, 560], f"PORT:P_{out_net}"])
    s.wire(out_net, [[640, 560], f"N_C{idx:02d}03.1"])
    s.wire(out_net, [[715, 560], f"C{idx:02d}04.1"])
    s.add_gnd("GND_ISO", f"N_C{idx:02d}03.2", dy=-20, dx=0, tag="F_GND_C3")
    s.add_gnd("GND_ISO", f"C{idx:02d}04.2", dy=-20, dx=0, tag="F_GND_C4")

    s.add_note(150, 280, desc_note, "#225533", 8, True)
    return s.save()


def build_s07(SheetBuilder):
    """#18 S07_LDO_3V3_DIG"""
    return _build_tps7a20(SheetBuilder, 7, "S07", "S07_LDO_3V3_DIG", "3V3_DIG", "#18 Tier A",
                          "Digital 3.3V Rail (TPS7A2033, COUT<=200uF, 300mA): RP2354B, ADUM3160 Side2, 74HC595x2, DRV8837x5, SN74LVC8T245, TPS2553D.")


def build_s08(SheetBuilder):
    """#19 S08_LDO_3V3_ANA"""
    return _build_tps7a20(SheetBuilder, 8, "S08", "S08_LDO_3V3_ANA", "3V3_ANA", "#19 Tier A",
                          "Dedicated Low-Noise Analog 3.3V Rail (TPS7A2033, 7uVrms, COUT<=200uF): OPA365x2 (SINGLE SUPPLY ONLY!), MS9280x2, ADS131M04, MS9708.")


def build_s40(SheetBuilder):
    """#20 S40_LA_BUF: U4001 SN74LVC8T245PWR (C27643) — 8ch 5.5V-Tolerant Logic Analyzer Buffer"""
    s = SheetBuilder(
        40, "S40", "S40_LA_BUF",
        "S40: 8CH LOGIC ANALYZER BUFFER — U4001 SN74LVC8T245PWR (3M PARENT)",
        "C27643 (TSSOP-24, VCCA=VCCB=3V3_DIG, 5.5V-tolerant inputs) | LA_DIR 100k PD (B->A Input Safe) | LA_OE_N 100k PU (Hi-Z Safe)",
        "U4001", "C27643", "SN74LVC8T245PWR", rank_str="#20 Tier A"
    )
    # SN74LVC8T245 at (520, 480):
    # Left (x=470): 1(VCCA):535, 2(DIR):525, 3..10(A1..A8):515..445, 11(GND):435, 12(GND):425
    # Right (x=570): 24(VCCB):535, 23(VCCB):525, 22(OE#):515, 21..14(B1..B8):505..435, 13(GND):425
    s.add_comp("U4001", "C27643", "SN74LVC8T245PWR", "[PARENT] 8ch Bidirectional 1.65V-5.5V Level-Shifting Buffer (TSSOP-24)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "12"}, {"type": "right_of", "a": "24", "b": "1"}])

    # Power 3V3_DIG -> VCCA(1) & VCCB(23, 24) + 100nF x2
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 300, 635, 180)
    s.add_comp("N_C4001", "C14663", "100nF 50V", "VCCA HF bypass", 390, 595, 90)
    s.add_comp("N_C4002", "C14663", "100nF 50V", "VCCB HF bypass", 650, 595, 90)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [390, 635], [440, 635], [600, 635], [650, 635]])
    s.wire("3V3_DIG", [[390, 635], "N_C4001.1"])
    s.wire("3V3_DIG", [[440, 635], [440, 535], "U4001.1"])
    s.wire("3V3_DIG", [[650, 635], "N_C4002.1"])
    s.wire("3V3_DIG", [[600, 635], [600, 535], "U4001.24"])
    s.wire("3V3_DIG", [[600, 535], [600, 525], "U4001.23"])
    s.add_gnd("GND_ISO", "N_C4001.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "N_C4002.2", dy=-15, dx=0, tag="F_GND_C2")

    # Control: DIR(2: 470,525) -> LA_DIR + 100k PD (safe B->A input); OE#(22: 570,515) -> LA_OE_N + 100k PU (safe Hi-Z)
    s.add_port("P_LA_DIR", "IN", "LA_DIR", 220, 525, 180)
    s.add_comp("R4001", "C25803", "100k 1%", "Safe startup PD on DIR (B->A Input mode)", 300, 560, 90)
    # Wait: R4001 at (300, 560) has pin2 at 540, above 525! Better put R4001 at (330, 560) pulling down? No, connect pin2 to 525, pin1 to GND!
    # Wait: vertical PD hangs BELOW the line -> at y=525 it would cross A1..A8! So route LA_DIR UP to y=560, or put R4001 horizontal!
    s.sheet["components"] = [c for c in s.sheet["components"] if c["ref"] != "R4001"]
    s.add_comp("R4001", "C25803", "100k 1%", "Safe startup PD on DIR (B->A Input mode)", 280, 565, 0)
    s.wire("LA_DIR", ["PORT:P_LA_DIR", [340, 525], "U4001.2"])
    s.wire("LA_DIR", [[340, 525], [340, 565], "R4001.2"])
    s.add_gnd("GND_ISO", "R4001.1", dy=-15, dx=-10, tag="F_GND_DIR")

    s.add_port("P_LA_OE_N", "IN", "LA_OE_N", 840, 515, 0)
    s.add_comp("R4002", "C25803", "100k 1%", "Safe startup PU on OE# (Hi-Z)", 740, 575, 90)
    s.wire("LA_OE_N", ["U4001.22", [740, 515], "PORT:P_LA_OE_N"])
    s.wire("LA_OE_N", [[740, 515], "R4002.2"])
    s.wire("3V3_DIG", [[650, 635], [740, 635], "R4002.1"])

    # A1..A8 (Pins 3..10: y=515..445) -> MCU side LA_D0..LA_D7
    for i in range(8):
        pnum = str(3 + i)
        _, py = s.pt(f"U4001.{pnum}")
        s.add_port(f"P_LA_D{i}", "BI", f"LA_D{i}", 290, py, 180)
        s.wire(f"LA_D{i}", [f"PORT:P_LA_D{i}", f"U4001.{pnum}"])

    # B1..B8 (Pins 21..14: y=505..435) -> External 20P header side LA_EXT_D0..LA_EXT_D7
    for i in range(8):
        pnum = str(21 - i)
        _, py = s.pt(f"U4001.{pnum}")
        s.add_port(f"P_LA_EXT_D{i}", "BI", f"LA_EXT_D{i}", 760, py, 0)
        s.wire(f"LA_EXT_D{i}", [f"U4001.{pnum}", f"PORT:P_LA_EXT_D{i}"])

    # GNDs (Pins 11, 12, 13)
    s.add_flag("F_GND_L", "Ground", "GND_ISO", 440, 380, 0)
    s.wire("GND_ISO", ["U4001.11", [440, 435], [440, 425], "FLAG:F_GND_L"])
    s.wire("GND_ISO", ["U4001.12", [440, 425]])
    s.add_gnd("GND_ISO", "U4001.13", dy=-45, dx=25, tag="F_GND_R")

    s.add_note(150, 280, "SN74LVC8T245: Power-Off Ioff protection + 5.5V-tolerant inputs on B-side. Startup defaults: DIR=LOW (Input), OE#=HIGH (Hi-Z).", "#225533", 8, True)
    return s.save()


def build_s44(SheetBuilder):
    """#21 S44_POD_PWR_SW: U4401 TPS2553DDBVR (C521201) — Guaranteed 117mA (100~137mA) Current-Limited 3V3_POD Switch"""
    s = SheetBuilder(
        44, "S44", "S44_POD_PWR_SW",
        "S44: 117mA POD POWER SWITCH — U4401 TPS2553DDBVR (3M PARENT)",
        "C521201 (SOT-23-6, BOM-unified w/ S03) | 3V3_DIG -> 3V3_POD | R_ILIM=232k (99.7~117~137mA, PDF p.15 Eq.1) | EN Active-HIGH 100k PD",
        "U4401", "C521201", "TPS2553DDBVR", rank_str="#21 Tier A"
    )
    # TPS2553DDBVR (C521201) at (520, 480):
    # Left (475): 1(IN):490, 2(GND):480, 3(EN):470
    # Right (565): 6(OUT):490, 5(ILIM):480, 4(#FAULT):470
    s.add_comp("U4401", "C521201", "TPS2553DDBVR", "[PARENT] Guaranteed 117mA Programmable Current-Limit Pod Load Switch (SOT-23-6)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "6", "b": "1"}])

    # Input 3V3_DIG -> Pin 1(IN: 475,490) + 1uF + 100nF bypass
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 180, 580, 180)
    s.add_comp("C4404", "C28323", "1uF 50V", "TPS2553D IN local bulk bypass", 290, 540, 90)
    s.add_comp("N_C4401", "C14663", "100nF 50V", "TPS2553D IN HF bypass (PDF mandatory >=0.1uF)", 365, 540, 90)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [290, 580], [365, 580], [435, 580], [435, 490], "U4401.1"])
    s.wire("3V3_DIG", [[290, 580], "C4404.1"])
    s.wire("3V3_DIG", [[365, 580], "N_C4401.1"])
    s.add_gnd("GND_ISO", "C4404.2", dy=-20, dx=0, tag="F_GND_C4")
    s.add_gnd("GND_ISO", "N_C4401.2", dy=-20, dx=0, tag="F_GND_C1")

    # Pin 2(GND: 475,480) -> GND_ISO
    s.add_gnd("GND_ISO", "U4401.2", dy=-65, dx=-35, tag="F_GND_IC")

    # Pin 3(EN: 475,470, Active-HIGH!) -> POD_3V3_EN + R4401 (100k PD -> safe startup OFF)
    s.add_port("P_POD_EN", "IN", "POD_3V3_EN", 180, 440, 180)
    s.add_comp("R4401", "C25803", "100k 1%", "Safe startup PD on EN (Pod power OFF)", 310, 400, 90)
    s.wire("POD_3V3_EN", ["PORT:P_POD_EN", [310, 440], [420, 440], [420, 470], "U4401.3"])
    s.wire("POD_3V3_EN", [[310, 440], "R4401.1"])
    s.add_gnd("GND_ISO", "R4401.2", dy=-20, dx=0, tag="F_GND_EN")

    # Output Pin 6(OUT: 565,490) -> 3V3_POD + 100nF + 10uF (raised to y=615 so F_GND_C3 clears POD_ILIM/POD_FAULT_N cleanly!)
    s.add_port("P_3V3_POD", "OUT", "3V3_POD", 860, 615, 0)
    s.add_comp("N_C4403", "C14663", "100nF 50V", "3V3_POD HF bypass", 665, 575, 90)
    s.add_comp("C4402", "C15850", "10uF 25V", "3V3_POD output bulk cap", 740, 575, 90)
    s.wire("3V3_POD", ["U4401.6", [615, 490], [615, 615], [665, 615], [740, 615], "PORT:P_3V3_POD"])
    s.wire("3V3_POD", [[665, 615], "N_C4403.1"])
    s.wire("3V3_POD", [[740, 615], "C4402.1"])
    s.add_gnd("GND_ISO", "N_C4403.2", dy=-20, dx=0, tag="F_GND_C3")
    s.add_gnd("GND_ISO", "C4402.2", dy=-20, dx=0, tag="F_GND_C2")

    # Pin 5(ILIM: 565,480) -> R4402 = 232k 1% (C227719, BOM-unified w/ S06!) -> I_OS = 99.7~117.0~137.3 mA (PDF p.15 Eq.1)
    s.add_comp("R4402", "C227719", "232k 1%", "ILIM resistor (TI PDF Eq.1: 99.7mA min / 117mA nom / 137.3mA max)", 665, 405, 90)
    s.wire("POD_ILIM", ["U4401.5", [665, 480], "R4402.1"])
    s.add_gnd("GND_ISO", "R4402.2", dy=-20, dx=0, tag="F_GND_ILIM")

    # Pin 4(#FAULT: 565,470) -> R4403 (100k PU to 3V3_DIG IN rail, open-drain safe)
    s.add_comp("R4403", "C25803", "100k 1%", "#FAULT open-drain pull-up to 3V3_DIG", 770, 405, 90)
    s.wire("POD_FAULT_N", ["U4401.4", [770, 470], "R4403.1"])
    s.add_pwr("3V3_DIG", "R4403.2", dy=-20, dx=0, tag="F_3V3_FLT")

    s.add_note(150, 260, "TPS2553DDBVR (C521201, shared w/ S03): R_ILIM=232k (15k..232k spec) guarantees 99.7~137.3mA limit + reverse blocking on 3V3_POD.", "#225533", 8, True)
    return s.save()


def build_s12(SheetBuilder):
    """#22 S12_XTAL_12MHZ: Y1201 X322512MSB4SI (C9002, CL=20pF) + 33pF C0G x2 + 1k Damping"""
    s = SheetBuilder(
        12, "S12", "S12_XTAL_12MHZ",
        "S12: 12.000MHz SYSTEM CRYSTAL — Y1201 X322512MSB4SI (3M PARENT)",
        "C9002 (+-10ppm, CL=20pF) | C_L1/C_L2 = 33pF C0G (C1663, 2*(20-3)=34pF) | R1201 1k XOUT damping (RP235x spec)",
        "Y1201", "C9002", "X322512MSB4SI", rank_str="#22 Tier A"
    )
    # Y1201 at (520, 480): 1(OSC1):(490,470), 4(GND):(490,490), 3(OSC2):(550,490), 2(GND):(550,470)
    s.add_comp("Y1201", "C9002", "12.000MHz 20pF", "[PARENT] 12MHz +-10ppm 20pF Crystal (SMD3225-4P)", 520, 480, 0,
               assertions=[{"type": "above", "a": "3", "b": "2"}, {"type": "right_of", "a": "3", "b": "1"}])

    s.add_gnd("GND_ISO", "Y1201.4", dy=35, dx=-25, tag="F_GND_P4")  # Wait: Ground flag points down, place below or above cleanly
    s.sheet["net_flags"] = []
    s.sheet["wires"] = []
    s.sheet["connections"] = {}
    s.add_flag("F_GND_P4", "Ground", "GND_ISO", 460, 520, 0)
    s.wire("GND_ISO", ["Y1201.4", [460, 490], "FLAG:F_GND_P4"])
    s.add_flag("F_GND_P2", "Ground", "GND_ISO", 580, 430, 0)
    s.wire("GND_ISO", ["Y1201.2", [580, 470], "FLAG:F_GND_P2"])

    # OSC1 (Pin 1: 490,470) -> N_C1201 (33pF C0G) -> XTAL_XIN
    s.add_comp("N_C1201", "C1663", "33pF 50V C0G", "12MHz load cap 1 (CL=20pF -> 33pF)", 390, 425, 90)
    s.add_port("P_XTAL_XIN", "OUT", "XTAL_XIN", 240, 470, 180)
    s.wire("XTAL_XIN", ["PORT:P_XTAL_XIN", [390, 470], "Y1201.1"])
    s.wire("XTAL_XIN", [[390, 470], "N_C1201.1"])
    s.add_gnd("GND_ISO", "N_C1201.2", dy=-25, dx=0, tag="F_GND_C1")

    # OSC2 (Pin 3: 550,490) -> N_C1202 (33pF C0G) + R1201 (1k damping per RP2350 guide) -> XTAL_XOUT
    s.add_comp("N_C1202", "C1663", "33pF 50V C0G", "12MHz load cap 2 (CL=20pF -> 33pF)", 640, 445, 90)
    s.add_comp("R1201", "C21190", "1k 1%", "RP235x XOUT series drive damping resistor", 720, 490, 0)
    s.add_port("P_XTAL_XOUT", "IN", "XTAL_XOUT", 840, 490, 0)
    s.wire("XTAL_OSC2", ["Y1201.3", [640, 490], "R1201.1"])
    s.wire("XTAL_OSC2", [[640, 490], "N_C1202.1"])
    s.add_gnd("GND_ISO", "N_C1202.2", dy=-25, dx=0, tag="F_GND_C2")
    s.wire("XTAL_XOUT", ["R1201.2", "PORT:P_XTAL_XOUT"])

    s.add_note(150, 280, "YXC X322512MSB4SI (C9002): CL=20pF, ESR<=80R. C1=C2=33pF C0G gives Ceff=16.5pF+~3.5pF stray=20pF exact for USB FS.", "#225533", 8, True)
    return s.save()


# ==============================================================================
# TIER B (#23 .. #35)
# ==============================================================================

def build_s21(SheetBuilder):
    """#23 S21_RLY_ACDC: K2101 G6KU-2F-Y (C2153173) + J2101[CH1] + J2102[COM] + 100nF 100V x2"""
    s = SheetBuilder(
        21, "S21", "S21_RLY_ACDC",
        "S21: CH1/CH2 AC-DC COUPLING RELAY & BANANA PADS — K2101 (3M PARENT)",
        "C2153173 DPDT Latching | J2101 [CH1/VOhm] + J2102 [COM] | PoleA=CH1, PoleB=CH2 | NC=DC Direct (default), NO=100nF 100V AC",
        "K2101", "C2153173", "G6KU-2F-Y-TR DC5", rank_str="#23 Tier B"
    )
    # K2101 at (540, 480): Top(510): 8(530), 7(540), 6(550), 5(560) | Bot(450): 1(530), 2(540), 3(550), 4(560)
    # Coil: 1/8 | Pole A (CH1): 3=COM, 2=NC(DC), 4=NO(AC) | Pole B (CH2): 6=COM, 7=NC(DC), 5=NO(AC)
    s.add_comp("K2101", "C2153173", "G6KU-2F-Y-TR DC5", "[PARENT] CH1/CH2 AC-DC Coupling DPDT Latching Relay", 540, 480, 0,
               assertions=[{"type": "above", "a": "8", "b": "1"}, {"type": "right_of", "a": "5", "b": "8"}])

    # Coil
    s.add_port("P_RLY4_P", "IN", "RLY4_COIL_P", 220, 410, 180)
    s.add_port("P_RLY4_N", "IN", "RLY4_COIL_N", 220, 560, 180)
    s.wire("RLY4_COIL_P", ["PORT:P_RLY4_P", [530, 410], "K2101.1"])
    s.wire("RLY4_COIL_N", ["PORT:P_RLY4_N", [530, 560], "K2101.8"])

    # Banana Pads J2101 [CH1/VOhm] & J2102 [COM -> GND_ISO] (C81276, 1P THT, pin1=(-15,0) -> rot=180 puts pin1 at +15)
    s.add_comp("J2101", "C81276", "BANANA_CH1_PAD", "Panel 4mm Safety Banana Jack J1 [CH1/VOhm] wire pad", 200, 340, 180)
    s.add_comp("J2102", "C81276", "BANANA_COM_PAD", "Panel 4mm Safety Banana Jack J2 [COM = GND_ISO] wire pad", 200, 290, 180)
    s.add_gnd("GND_ISO", "J2102.1", dy=-25, dx=25, tag="F_GND_COM")

    # Pole A (CH1): J2101 + CH1_OHM_INJ -> K2101.3 (COM); NC(2) direct to CH1_ACDC_OUT; NO(4) via C2101 (100nF 100V) to CH1_ACDC_OUT
    s.add_port("P_CH1_OHM", "BI", "CH1_OHM_INJ", 350, 300, 180)
    s.wire("CH1_OHM_INJ", ["J2101.1", [420, 340], [550, 340], "K2101.3"])
    s.wire("CH1_OHM_INJ", ["PORT:P_CH1_OHM", [420, 300], [420, 340]])

    s.add_comp("C2101", "C106243", "100nF 100V X7R", "CH1 AC-coupling 100V capacitor", 700, 380, 0)
    s.add_port("P_CH1_ACDC", "OUT", "CH1_ACDC_OUT", 860, 380, 0)
    s.wire("CH1_AC_NODE", ["K2101.4", [560, 380], "C2101.1"])
    s.wire("CH1_ACDC_OUT", ["C2101.2", [780, 380], "PORT:P_CH1_ACDC"])
    s.wire("CH1_ACDC_OUT", ["K2101.2", [540, 360], [780, 360], [780, 380]])

    # Pole B (CH2): CH2_INPUT_RAW (from S24 K2401 NC) -> K2101.6 (COM); NC(7) direct -> CH2_ACDC_OUT; NO(5) via C2102 (100nF 100V) -> CH2_ACDC_OUT
    s.add_port("P_CH2_RAW", "IN", "CH2_INPUT_RAW", 220, 620, 180)
    s.wire("CH2_INPUT_RAW", ["PORT:P_CH2_RAW", [550, 620], "K2101.6"])

    s.add_comp("C2102", "C106243", "100nF 100V X7R", "CH2 AC-coupling 100V capacitor", 700, 560, 0)
    s.add_port("P_CH2_ACDC", "OUT", "CH2_ACDC_OUT", 860, 560, 0)
    s.wire("CH2_AC_NODE", ["K2101.5", [560, 560], "C2102.1"])
    s.wire("CH2_ACDC_OUT", ["C2102.2", [780, 560], "PORT:P_CH2_ACDC"])
    s.wire("CH2_ACDC_OUT", ["K2101.7", [540, 595], [780, 595], [780, 560]])

    s.add_note(150, 215, "AC/DC Coupling: RESET(NC) = DC direct; SET(NO) = 100nF 100V AC coupling. J2101/J2102 connect to top-wall 4mm safety banana jacks.", "#225533", 8, True)
    return s.save()


def _build_att_relay(SheetBuilder, idx, page_id, name, ch, rly_idx, rank_str):
    """Shared builder for S22 (CH1) and S23 (CH2) 1:1 / 1:20 1M Ohm compensated attenuator."""
    s = SheetBuilder(
        idx, page_id, name,
        f"{page_id}: {ch} 1M OHM 1:1/1:20 ATTENUATOR — K{idx:02d}01 (3M PARENT)",
        f"C2153173 DPDT | RESET(NC)=1:20 (+-60V SAFE DEFAULT: 953k//4.7pF + 50k//82pF) | SET(NO)=1:1 (+-3V: 1M0 to GND)",
        f"K{idx:02d}01", "C2153173", "G6KU-2F-Y-TR DC5", rank_str=rank_str
    )
    k = f"K{idx:02d}01"
    s.add_comp(k, "C2153173", "G6KU-2F-Y-TR DC5", f"[PARENT] {ch} 1:1 / 1:20 Range Attenuator Relay (NC=1:20 Safe Default)", 540, 480, 0,
               assertions=[{"type": "above", "a": "8", "b": "1"}, {"type": "right_of", "a": "5", "b": "8"}])

    # Coil
    s.add_port(f"P_RLY{rly_idx}_P", "IN", f"RLY{rly_idx}_COIL_P", 220, 410, 180)
    s.add_port(f"P_RLY{rly_idx}_N", "IN", f"RLY{rly_idx}_COIL_N", 220, 550, 180)
    s.wire(f"RLY{rly_idx}_COIL_P", [f"PORT:P_RLY{rly_idx}_P", [530, 410], f"{k}.1"])
    s.wire(f"RLY{rly_idx}_COIL_N", [f"PORT:P_RLY{rly_idx}_N", [530, 550], f"{k}.8"])

    # Pole A (Input selector): COM(3) <- {ch}_ACDC_OUT; NC(2) -> 1:20 divider top; NO(4) -> 1:1 direct
    # Pole B (Output selector): COM(6) -> {ch}_ATT_OUT; NC(7) <- 1:20 divider mid; NO(5) <- 1:1 direct
    # Note: In RESET (NC) state, signal goes strictly through 1:20 (+-60V safe default)!
    s.add_port(f"P_{ch}_IN", "IN", f"{ch}_ACDC_OUT", 220, 340, 180)
    s.wire(f"{ch}_ACDC_OUT", [f"PORT:P_{ch}_IN", [550, 340], f"{k}.3"])

    # 1:20 Compensated Attenuator (right-bottom): R_TOP=953k 0.1% 1206 200V (C870943) || C_TOP=4.7pF 250V C0G 0603 (C2294341, rot=0 horizontal!)
    # R_BOT=50k 0.1% 1206 (C706417) || C_BOT=82pF C0G (C107056) to GND_ISO
    s.add_comp(f"R{idx:02d}01", "C870943", "953k 0.1% 200V", f"{ch} 1:20 attenuator upper 200V resistor", 680, 415, 0)
    # C2294341 (Murata GQM1875C2E4R7BB12D 250V C0G) is horizontal at rot=0 (dx=+-20, dy=0)!
    s.add_comp(f"C{idx:02d}01", "C2294341", "4.7pF 250V C0G", f"{ch} 1:20 HF phase compensation cap (upper, 250V rated >= 57V DC)", 680, 325, 0)
    s.add_comp(f"R{idx:02d}02", "C706417", "50.0k 0.1% 200V", f"{ch} 1:20 attenuator lower resistor (1:20.06)", 790, 365, 90)
    s.add_comp(f"C{idx:02d}02", "C107056", "82pF C0G", f"{ch} 1:20 HF phase compensation cap (lower)", 855, 365, 90)

    s.wire(f"{ch}_ATT20_IN", [f"{k}.2", [540, 380], [630, 380], [630, 415], f"R{idx:02d}01.1"])
    s.wire(f"{ch}_ATT20_IN", [[630, 380], [630, 325], f"C{idx:02d}01.1"])
    s.wire(f"{ch}_ATT20_MID", [f"R{idx:02d}01.2", [740, 415], [790, 415], [855, 415]])
    s.wire(f"{ch}_ATT20_MID", [f"C{idx:02d}01.2", [740, 325], [740, 415]])
    s.wire(f"{ch}_ATT20_MID", [[790, 415], f"R{idx:02d}02.1"])
    s.wire(f"{ch}_ATT20_MID", [[855, 415], f"C{idx:02d}02.1"])
    # Route ATT20_MID up to Pole B NC (Pin 7: 540,510)
    s.wire(f"{ch}_ATT20_MID", [[740, 415], [740, 595], [540, 595], f"{k}.7"])
    s.add_gnd("GND_ISO", f"R{idx:02d}02.2", dy=-20, dx=0, tag="F_GND_R2")
    s.add_gnd("GND_ISO", f"C{idx:02d}02.2", dy=-20, dx=0, tag="F_GND_C2")

    # 1:1 Direct path: Pole A NO (Pin 4: 560,450) -> Pole B NO (Pin 5: 560,510) + R_1M (C706228) to GND_ISO
    s.add_comp(f"R{idx:02d}03", "C706228", "1.00M 0.1% 150V", f"{ch} 1:1 mode 1M Ohm input termination", 630, 515, 90)
    s.wire(f"{ch}_ATT1_DIRECT", [f"{k}.4", [595, 450], [595, 510], f"{k}.5"])
    s.wire(f"{ch}_ATT1_DIRECT", [[595, 510], [595, 550], [630, 550], f"R{idx:02d}03.1"])
    s.add_gnd("GND_ISO", f"R{idx:02d}03.2", dy=-15, dx=0, tag="F_GND_1M")

    # Output: Pole B COM (Pin 6: 550,510) -> {ch}_ATT_OUT
    s.add_port(f"P_{ch}_OUT", "OUT", f"{ch}_ATT_OUT", 860, 625, 0)
    s.wire(f"{ch}_ATT_OUT", [f"{k}.6", [550, 625], f"PORT:P_{ch}_OUT"])

    s.add_note(150, 250, f"{ch} Attenuator: RESET(NC) = 1:20 (+-60V fail-safe default, 1.003M Ohm); SET(NO) = 1:1 (1.00M Ohm). Keep L2/Top GND clear beneath 1M node.", "#225533", 8, True)
    return s.save()


def build_s22(SheetBuilder):
    """#24 S22_RLY_CH1_ATT"""
    return _build_att_relay(SheetBuilder, 22, "S22", "S22_RLY_CH1_ATT", "CH1", 1, "#24 Tier B")


def build_s23(SheetBuilder):
    """#25 S23_RLY_CH2_ATT"""
    return _build_att_relay(SheetBuilder, 23, "S23", "S23_RLY_CH2_ATT", "CH2", 2, "#25 Tier B")


def build_s24(SheetBuilder):
    """#26 S24_RLY_CH2_GEN: K2401 G6KU-2F-Y (C2153173) + J2401 [CH2/GEN]"""
    s = SheetBuilder(
        24, "S24", "S24_RLY_CH2_GEN",
        "S24: CH2 INPUT / AWG OUTPUT RELAY — K2401 G6KU-2F-Y (3M PARENT)",
        "C2153173 DPDT (2 poles parallel) | J2401 [CH2/GEN] -> NC(RESET)=CH2 High-Z Input (FAIL-SAFE!) | NO(SET)=AWG_OUT_NODE",
        "K2401", "C2153173", "G6KU-2F-Y-TR DC5", rank_str="#26 Tier B"
    )
    s.add_comp("K2401", "C2153173", "G6KU-2F-Y-TR DC5", "[PARENT] CH2 Input / AWG Output Fail-Safe Latching Relay", 540, 480, 0,
               assertions=[{"type": "above", "a": "8", "b": "1"}, {"type": "right_of", "a": "5", "b": "8"}])

    # Coil
    s.add_port("P_RLY3_P", "IN", "RLY3_COIL_P", 240, 415, 180)
    s.add_port("P_RLY3_N", "IN", "RLY3_COIL_N", 240, 545, 180)
    s.wire("RLY3_COIL_P", ["PORT:P_RLY3_P", [530, 415], "K2401.1"])
    s.wire("RLY3_COIL_N", ["PORT:P_RLY3_N", [530, 545], "K2401.8"])

    # J2401 [CH2/GEN] banana wire pad -> COM Pins 3 & 6 paralleled
    s.add_comp("J2401", "C81276", "BANANA_CH2_GEN_PAD", "Panel 4mm Safety Banana Jack J3 [CH2/GEN] wire pad", 240, 480, 180)
    s.wire("CH2_GEN_BANANA", ["J2401.1", [480, 480], [480, 385], [550, 385], "K2401.3"])
    s.wire("CH2_GEN_BANANA", [[480, 480], [480, 580], [550, 580], "K2401.6"])

    # NC (RESET = FAIL-SAFE CH2 Input) Pins 2 & 7 -> CH2_INPUT_RAW (to S21)
    s.add_port("P_CH2_RAW", "OUT", "CH2_INPUT_RAW", 800, 605, 0)
    s.wire("CH2_INPUT_RAW", ["K2401.7", [540, 605], [700, 605], "PORT:P_CH2_RAW"])
    s.wire("CH2_INPUT_RAW", ["K2401.2", [540, 355], [700, 355], [700, 605]])

    # NO (SET = AWG Output) Pins 4 & 5 -> AWG_OUT_NODE (from S37/S38)
    s.add_port("P_AWG_OUT", "IN", "AWG_OUT_NODE", 800, 480, 0)
    s.wire("AWG_OUT_NODE", ["K2401.5", [560, 540], [640, 540], [640, 480], "PORT:P_AWG_OUT"])
    s.wire("AWG_OUT_NODE", ["K2401.4", [560, 420], [640, 420], [640, 480]])

    s.add_note(150, 280, "FAIL-SAFE: Power-off / boot RESET state connects J3 [CH2/GEN] strictly to CH2 High-Z Input (NC), isolating AWG amp from +-60V.", "#AA1111", 9, True)
    return s.save()


def build_s27(SheetBuilder):
    """#27 S27_PHOTOMOS_OHM: U2701 AQY210SX (C126989) — 350V Ohm/Continuity Source Switch"""
    s = SheetBuilder(
        27, "S27", "S27_PHOTOMOS_OHM",
        "S27: 350V OHM/CONTINUITY PHOTOMOS — U2701 AQY210SX (3M PARENT)",
        "C126989 Panasonic (350V, 120mA, 17R, 1.5kV opto) | OHM_SRC_EN -> 220R (~7.5mA) | OHM_REF_SRC -> 10.0k 0.1% -> PhotoMOS -> CH1_OHM_INJ",
        "U2701", "C126989", "AQY210SX", rank_str="#27 Tier B"
    )
    # AQY210SX (C126989) at (520, 480): Left(470): 1(Anode):490, 2(Cathode):470 | Right(560): 4(MOS):490, 3(MOS):470
    s.add_comp("U2701", "C126989", "AQY210SX", "[PARENT] 350V 120mA Panasonic PhotoMOS Relay for Ohm/Continuity (SOP-4)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "2"}, {"type": "right_of", "a": "4", "b": "1"}])

    # LED input: OHM_SRC_EN (3.3V) -> R2701 (220R) -> Pin 1 (Anode); Pin 2 (Cathode) -> GND_ISO
    s.add_port("P_OHM_EN", "IN", "OHM_SRC_EN", 200, 490, 180)
    s.add_comp("R2701", "C22962", "220R 1%", "PhotoMOS LED current limit (~7.5mA @ 3.3V, IFon max 3mA)", 340, 490, 0)
    s.wire("OHM_SRC_EN", ["PORT:P_OHM_EN", "R2701.1"])
    s.wire("OHM_LED_A", ["R2701.2", "U2701.1"])
    s.add_gnd("GND_ISO", "U2701.2", dy=-35, dx=-25, tag="F_GND_LED")

    # Output switch: OHM_REF_SRC (+2.500V buffered) -> R2702 (10.0k 0.1%) -> Pin 4; Pin 3 -> CH1_OHM_INJ (to J2101)
    s.add_port("P_OHM_REF", "IN", "OHM_REF_SRC", 860, 490, 0)
    s.add_comp("R2702", "C95204", "10.0k 0.1%", "Precision ratiometric Ohm/Diode reference resistor (Isc=0.25mA)", 720, 490, 0)
    s.wire("OHM_REF_SRC", ["PORT:P_OHM_REF", "R2702.2"])
    s.wire("OHM_MOS_IN", ["R2702.1", "U2701.4"])
    s.add_port("P_CH1_OHM", "BI", "CH1_OHM_INJ", 860, 470, 0)
    s.wire("CH1_OHM_INJ", ["U2701.3", "PORT:P_CH1_OHM"])

    s.add_note(150, 290, "AQY210SX (350V rated, 5.6x margin over 62.5V worst-case at -60V input): blocks +-60V cleanly when OFF; Ron=17R (0.17% of 10k) FW-calibrated.", "#225533", 8, True)
    return s.save()


def build_s14(SheetBuilder):
    """#28 S14_SR1_RLY_CTRL: U1401 74HC595D (C5947) — Bit 0..7 Relay H-Bridge Control + SR_OE_N"""
    s = SheetBuilder(
        14, "S14", "S14_SR1_RLY_CTRL",
        "S14: SHIFT REG #1 (RELAYS 1-4) — U1401 74HC595D (3M PARENT)",
        "C5947 Basic | Q0..Q7 -> RLY1..4 IN1/IN2 | SR_OE_N (GPIO46) 10k PU = Glitch-Free Hi-Z at Power-Up | Q7S -> S15",
        "U1401", "C5947", "74HC595D,118", rank_str="#28 Tier B"
    )
    # 74HC595D at (520, 480):
    # Left (x=480): 1(Q1):515, 2(Q2):505, 3(Q3):495, 4(Q4):485, 5(Q5):475, 6(Q6):465, 7(Q7):455, 8(GND):445
    # Right (x=560): 16(VCC):515, 15(Q0):505, 14(DS):495, 13(OE#):485, 12(STCP):475, 11(SHCP):465, 10(MR#):455, 9(Q7S):445
    s.add_comp("U1401", "C5947", "74HC595D,118", "[PARENT] 8-bit Shift Register #1 (Relays 1..4 H-Bridge Control, SO-16)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "8"}, {"type": "right_of", "a": "16", "b": "1"}])

    # Power + 100nF + MR#(10) tied high to 3V3_DIG
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 340, 610, 180)
    s.add_comp("N_C1401", "C14663", "100nF 50V", "U1401 VCC HF bypass", 450, 570, 90)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [450, 610], [600, 610], [600, 515], "U1401.16"])
    s.wire("3V3_DIG", [[450, 610], "N_C1401.1"])
    s.add_gnd("GND_ISO", "N_C1401.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_pwr("3V3_DIG", "U1401.10", dy=0, dx=30, tag="F_MR_HIGH")
    s.add_gnd("GND_ISO", "U1401.8", dy=-35, dx=-25, tag="F_GND_IC")

    # Left outputs Q1..Q7 (Pins 1..7)
    left_outs = [
        ("1", "RLY1_IN2"), ("2", "RLY2_IN1"), ("3", "RLY2_IN2"),
        ("4", "RLY3_IN1"), ("5", "RLY3_IN2"), ("6", "RLY4_IN1"), ("7", "RLY4_IN2"),
    ]
    for pnum, net in left_outs:
        _, py = s.pt(f"U1401.{pnum}")
        s.add_port(f"P_{net}", "OUT", net, 280, py, 180)
        s.wire(net, [f"PORT:P_{net}", f"U1401.{pnum}"])

    # Right pins: Q0(15)=RLY1_IN1, DS(14)=SPI1_MOSI, OE#(13)=SR_OE_N(+10k PU), STCP(12)=SR_LATCH, SHCP(11)=SPI1_SCK, Q7S(9)=SR_CHAIN_DATA
    s.add_port("P_RLY1_IN1", "OUT", "RLY1_IN1", 800, 505, 0)
    s.wire("RLY1_IN1", ["U1401.15", "PORT:P_RLY1_IN1"])
    s.add_port("P_SPI1_MOSI", "IN", "SPI1_MOSI", 800, 495, 0)
    s.wire("SPI1_MOSI", ["U1401.14", "PORT:P_SPI1_MOSI"])

    # SR_OE_N (Pin 13: 560,485) + 10k PU (R1401) -> guarantees Hi-Z during MCU boot!
    s.add_port("P_SR_OE_N", "IN", "SR_OE_N", 800, 485, 0)
    s.add_comp("R1401", "C25804", "10k 1%", "SR_OE_N hardware pull-up (Hi-Z until FW init)", 700, 560, 90)
    s.wire("SR_OE_N", ["U1401.13", [700, 485], "PORT:P_SR_OE_N"])
    s.wire("SR_OE_N", [[700, 485], "R1401.2"])
    s.wire("3V3_DIG", [[600, 610], [700, 610], "R1401.1"])

    s.add_port("P_SR_LATCH", "IN", "SR_LATCH", 800, 475, 0)
    s.wire("SR_LATCH", ["U1401.12", "PORT:P_SR_LATCH"])
    s.add_port("P_SPI1_SCK", "IN", "SPI1_SCK", 800, 465, 0)
    s.wire("SPI1_SCK", ["U1401.11", "PORT:P_SPI1_SCK"])
    s.add_port("P_SR_CHAIN", "OUT", "SR_CHAIN_DATA", 800, 445, 0)
    s.wire("SR_CHAIN_DATA", ["U1401.9", "PORT:P_SR_CHAIN"])

    s.add_note(150, 280, "GLITCH-FREE BOOT: R1401 (10k PU) holds SR_OE_N HIGH (outputs Hi-Z) during power-up/reset while DRV8837 100k PDs keep all relays off.", "#225533", 8, True)
    return s.save()


def build_s15(SheetBuilder):
    """#29 S15_SR2_SYS_CTRL: U1501 74HC595D (C5947) — Bit 8..15 System Control + Safe PU/PD + PWR LED"""
    s = SheetBuilder(
        15, "S15", "S15_SR2_SYS_CTRL",
        "S15: SHIFT REG #2 (SYSTEM CTRL & PWR LED) — U1501 74HC595D (3M PARENT)",
        "C5947 Basic | Q0/Q1=RLY5_IN1/2, Q2=OHM_SRC_EN(PD), Q3=ADC_PWDN(PU), Q4=DAC_SLEEP(PU), Q5=LA_OE_N(PU), Q6=POD_3V3_EN(PD), Q7=LA_DIR(PD) | LED1501 3V3_DIG",
        "U1501", "C5947", "74HC595D,118", rank_str="#29 Tier B"
    )
    s.add_comp("U1501", "C5947", "74HC595D,118", "[PARENT] 8-bit Shift Register #2 (System Power-Down & Mode Control, SO-16)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "8"}, {"type": "right_of", "a": "16", "b": "1"}])
    s.add_nc("U1501", "9", "End of 16-bit daisy chain (Q7S unused)")

    # Power + 100nF + 3V3_DIG Power-On LED1501 (KT-0603G C12624: 2=A, 1=K -> rot=270 puts A on TOP, K on BOTTOM!)
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 240, 700, 180)
    s.add_comp("N_C1501", "C14663", "100nF 50V", "U1501 VCC HF bypass", 460, 660, 90)
    s.add_comp("R1501", "C21190", "1k 1%", "3V3_DIG power LED current limit (~0.7mA @ VF~2.6V)", 320, 660, 90)
    s.add_comp("LED1501", "C12624", "KT-0603G Green", "Isolated side 3V3_DIG power-good LED", 320, 585, 270,
               assertions=[{"type": "above", "a": "2", "b": "1"}])
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [320, 700], [460, 700], [600, 700], [600, 515], "U1501.16"])
    s.wire("3V3_DIG", [[320, 700], "R1501.1"])
    s.wire("PWR_LED_A", ["R1501.2", "LED1501.2"])
    s.add_gnd("GND_ISO", "LED1501.1", dy=-15, dx=0, tag="F_GND_LED")
    s.wire("3V3_DIG", [[460, 700], "N_C1501.1"])
    s.add_gnd("GND_ISO", "N_C1501.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_pwr("3V3_DIG", "U1501.10", dy=0, dx=30, tag="F_MR_HIGH")
    s.add_gnd("GND_ISO", "U1501.8", dy=-35, dx=-25, tag="F_GND_IC")

    # Right control inputs + Q0 (RLY5_IN1)
    s.add_port("P_RLY5_IN1", "OUT", "RLY5_IN1", 800, 505, 0)
    s.wire("RLY5_IN1", ["U1501.15", "PORT:P_RLY5_IN1"])
    s.add_port("P_SR_CHAIN", "IN", "SR_CHAIN_DATA", 800, 495, 0)
    s.wire("SR_CHAIN_DATA", ["U1501.14", "PORT:P_SR_CHAIN"])
    s.add_port("P_SR_OE_N", "IN", "SR_OE_N", 800, 485, 0)
    s.wire("SR_OE_N", ["U1501.13", "PORT:P_SR_OE_N"])
    s.add_port("P_SR_LATCH", "IN", "SR_LATCH", 800, 475, 0)
    s.wire("SR_LATCH", ["U1501.12", "PORT:P_SR_LATCH"])
    s.add_port("P_SPI1_SCK", "IN", "SPI1_SCK", 800, 465, 0)
    s.wire("SPI1_SCK", ["U1501.11", "PORT:P_SPI1_SCK"])

    # Left outputs Q1..Q7 (Pins 1..7)
    left_outs = [
        ("1", "RLY5_IN2"),
        ("2", "OHM_SRC_EN"),
        ("3", "ADC_PWDN"),
        ("4", "DAC_SLEEP"),
        ("5", "LA_OE_N"),
        ("6", "POD_3V3_EN"),
        ("7", "LA_DIR"),
    ]
    for pnum, net in left_outs:
        _, py = s.pt(f"U1501.{pnum}")
        s.add_port(f"P_{net}", "OUT", net, 200, py, 180)
        s.wire(net, [f"PORT:P_{net}", f"U1501.{pnum}"])

    # Safe startup PU/PD resistors for signals that don't have local PU/PD on their destination page:
    # - OHM_SRC_EN (Pin 2, y=505): 100k PD (R1502) -> PhotoMOS OFF
    # - ADC_PWDN   (Pin 3, y=495): 10k PU  (R1503, C25804) -> guarantees VIH>2.4V on 2x MS9280 STBY!
    # - DAC_SLEEP  (Pin 4, y=485): 10k PU  (R1504, C25804) -> beats MS9708 SLEEP internal active PD (VIH>2.1V)!
    s.add_comp("R1502", "C25803", "100k 1%", "OHM_SRC_EN safe startup PD (PhotoMOS OFF)", 390, 385, 90)
    s.add_comp("R1503", "C25804", "10k 1%", "ADC_PWDN safe startup PU (beats leakage -> MS9280x2 standby)", 315, 385, 90)
    s.add_comp("R1504", "C25804", "10k 1%", "DAC_SLEEP safe startup PU (beats MS9708 SLEEP internal PD)", 240, 385, 90)
    s.wire("OHM_SRC_EN", [[390, 505], "R1502.1"])
    s.add_gnd("GND_ISO", "R1502.2", dy=-20, dx=0, tag="F_GND_OHM_PD")
    s.wire("ADC_PWDN", [[315, 495], "R1503.1"])
    s.add_pwr("3V3_DIG", "R1503.2", dy=-20, dx=0, tag="F_3V3_ADC_PU")
    s.wire("DAC_SLEEP", [[240, 485], "R1504.1"])
    s.add_pwr("3V3_DIG", "R1504.2", dy=-20, dx=0, tag="F_3V3_DAC_PU")

    s.add_note(150, 260, "STARTUP IN-RUSH PROTECTION: ADC_PWDN & DAC_SLEEP pulled HIGH via 10k (beats MS9708 internal PD) and OHM_SRC_EN pulled LOW while SR_OE_N=HIGH.", "#225533", 8, True)
    return s.save()


def _build_hbr_drv8837(SheetBuilder, idx, page_id, name, rly_idx, target_desc, rank_str):
    """Shared clean builder for S16..S19 (replicates Tier S S34 pattern with generous spacing)."""
    s = SheetBuilder(
        idx, page_id, name,
        f"{page_id}: RELAY #{rly_idx} H-BRIDGE ({target_desc}) — U{idx:02d}01 DRV8837DSGR (3M PARENT)",
        f"C39159 (5V_ISO VM, 3V3_DIG VCC/nSLEEP, 100k safe PD on IN1/IN2) | Drives {target_desc} latching relay",
        f"U{idx:02d}01", "C39159", "DRV8837DSGR", rank_str=rank_str
    )
    u = f"U{idx:02d}01"
    s.add_comp(u, "C39159", "DRV8837DSGR", f"[PARENT] 5V Latching Relay H-Bridge Driver for {target_desc} (WSON-8-EP)", 540, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "4"}, {"type": "right_of", "a": "8", "b": "1"}])

    s.add_port("P_5V_ISO", "IN", "5V_ISO", 240, 595, 180)
    s.add_comp(f"N_C{idx:02d}01", "C14663", "100nF 50V", "VM 5V_ISO HF bypass", 340, 555, 90)
    s.add_comp(f"C{idx:02d}02", "C15850", "10uF 25V", "VM 5V_ISO relay pulse bulk cap", 410, 555, 90)
    s.wire("5V_ISO", ["PORT:P_5V_ISO", [340, 595], [410, 595], [455, 595], [455, 495], f"{u}.1"])
    s.wire("5V_ISO", [[340, 595], f"N_C{idx:02d}01.1"])
    s.wire("5V_ISO", [[410, 595], f"C{idx:02d}02.1"])
    s.add_gnd("GND_ISO", f"N_C{idx:02d}01.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", f"C{idx:02d}02.2", dy=-15, dx=0, tag="F_GND_C2")

    s.add_port(f"P_RLY{rly_idx}_P", "OUT", f"RLY{rly_idx}_COIL_P", 240, 485, 180)
    s.add_port(f"P_RLY{rly_idx}_N", "OUT", f"RLY{rly_idx}_COIL_N", 240, 475, 180)
    s.wire(f"RLY{rly_idx}_COIL_P", [f"PORT:P_RLY{rly_idx}_P", f"{u}.2"])
    s.wire(f"RLY{rly_idx}_COIL_N", [f"PORT:P_RLY{rly_idx}_N", f"{u}.3"])

    s.add_gnd("GND_ISO", f"{u}.4", dy=-45, dx=-35, tag="F_GND_IC")
    s.add_gnd("GND_ISO", f"{u}.9", dy=-35, dx=0, tag="F_GND_EP")

    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 860, 595, 0)
    s.add_comp(f"N_C{idx:02d}03", "C14663", "100nF 50V", "VCC 3V3_DIG logic bypass", 740, 555, 90)
    s.wire("3V3_DIG", [f"{u}.8", [640, 495], [640, 595], [740, 595], "PORT:P_3V3_DIG"])
    s.wire("3V3_DIG", [f"{u}.7", [640, 485], [640, 495]])
    s.wire("3V3_DIG", [[740, 595], f"N_C{idx:02d}03.1"])
    s.add_gnd("GND_ISO", f"N_C{idx:02d}03.2", dy=-15, dx=0, tag="F_GND_C3")

    s.add_port(f"P_RLY{rly_idx}_IN1", "IN", f"RLY{rly_idx}_IN1", 860, 475, 0)
    s.add_port(f"P_RLY{rly_idx}_IN2", "IN", f"RLY{rly_idx}_IN2", 860, 465, 0)
    s.add_comp(f"R{idx:02d}01", "C25803", "100k 1%", "Safe startup PD on IN1 (coast)", 685, 410, 90)
    s.add_comp(f"R{idx:02d}02", "C25803", "100k 1%", "Safe startup PD on IN2 (coast)", 765, 410, 90)
    s.wire(f"RLY{rly_idx}_IN1", [f"{u}.6", [685, 475], f"PORT:P_RLY{rly_idx}_IN1"])
    s.wire(f"RLY{rly_idx}_IN1", [[685, 475], f"R{idx:02d}01.1"])
    s.wire(f"RLY{rly_idx}_IN2", [f"{u}.5", [765, 465], f"PORT:P_RLY{rly_idx}_IN2"])
    s.wire(f"RLY{rly_idx}_IN2", [[765, 465], f"R{idx:02d}02.1"])
    s.add_gnd("GND_ISO", f"R{idx:02d}01.2", dy=-15, dx=0, tag="F_GND_R1")
    s.add_gnd("GND_ISO", f"R{idx:02d}02.2", dy=-15, dx=0, tag="F_GND_R2")

    s.add_note(180, 290, f"SAFE STARTUP: IN1=IN2=LOW (100k PD) -> Coast 0mA. Latching relay {target_desc} stays in safe state.", "#225533", 8, True)
    return s.save()


def build_s16(SheetBuilder):
    return _build_hbr_drv8837(SheetBuilder, 16, "S16", "S16_HBR_RLY1", 1, "K2201 CH1_ATT", "#30 Tier B")


def build_s17(SheetBuilder):
    return _build_hbr_drv8837(SheetBuilder, 17, "S17", "S17_HBR_RLY2", 2, "K2301 CH2_ATT", "#31 Tier B")


def build_s18(SheetBuilder):
    return _build_hbr_drv8837(SheetBuilder, 18, "S18", "S18_HBR_RLY3", 3, "K2401 CH2_GEN", "#32 Tier B")


def build_s19(SheetBuilder):
    return _build_hbr_drv8837(SheetBuilder, 19, "S19", "S19_HBR_RLY4", 4, "K2101 AC_DC", "#33 Tier B")


def build_s01(SheetBuilder):
    """#34 S01_USB_OTG_16P: J0101 UC09-0B16F00P11 (C36936538) — Host USB-C OTG Entry (GND_OTG)"""
    s = SheetBuilder(
        1, "S01", "S01_USB_OTG_16P",
        "S01: USB-C OTG HOST ENTRY — J0101 UC09-0B16F00P11 (3M PARENT)",
        "C36936538 16P USB-C (GND_OTG HOST DOMAIN ONLY!) | CC1/CC2 5.1k PD (DFP OTG 5V request) | Shield -> GND_OTG",
        "J0101", "C36936538", "UC09-0B16F00P11", rank_str="#34 Tier B"
    )
    # J0101 at (520, 480):
    # Left (460): A1(GND):540, A4(VBUS):510, A5(CC1):500, A6(Dp1):490, A7(Dn1):480, A8(SBU1):470, A9(VBUS):460, A12(GND):430
    # Right (580): B12(GND):540, B9(VBUS):510, B8(SBU2):500, B7(Dn2):490, B6(Dp2):480, B5(CC2):470, B4(VBUS):460, B1(GND):430
    # Top EH: 20:(500,570), 19:(540,570) | Bot EH: 17:(500,400), 18:(540,400)
    s.add_comp("J0101", "C36936538", "UC09-0B16F00P11", "[PARENT] 16-Pin USB Type-C Receptacle (Bottom Edge OTG Entry)", 520, 480, 0,
               assertions=[{"type": "above", "a": "A1", "b": "A12"}, {"type": "right_of", "a": "B12", "b": "A1"}])
    s.add_nc("J0101", "A8", "SBU1 unused in USB 2.0 FS OTG")
    s.add_nc("J0101", "B8", "SBU2 unused in USB 2.0 FS OTG")

    # VBUS (A4, A9, B4, B9) -> 5V_OTG_RAW + 100nF bypass
    s.add_port("P_5V_OTG_RAW", "OUT", "5V_OTG_RAW", 880, 620, 0)
    s.add_comp("N_C0101", "C14663", "100nF 50V", "USB-C VBUS entry HF bypass", 760, 580, 90)
    s.wire("5V_OTG_RAW", ["J0101.A4", [420, 510], [420, 620], [640, 620], [760, 620], "PORT:P_5V_OTG_RAW"])
    s.wire("5V_OTG_RAW", ["J0101.A9", [420, 460], [420, 510]])
    s.wire("5V_OTG_RAW", ["J0101.B9", [640, 510], [640, 620]])
    s.wire("5V_OTG_RAW", ["J0101.B4", [640, 460], [640, 510]])
    s.wire("5V_OTG_RAW", [[760, 620], "N_C0101.1"])
    s.add_gnd("GND_OTG", "N_C0101.2", dy=-15, dx=0, tag="F_GND_C1")

    # CC1 (A5: 460,500) -> 5.1k PD (R0101); CC2 (B5: 580,470) -> 5.1k PD (R0102)
    s.add_comp("R0101", "C23186", "5.1k 1%", "USB-C CC1 OTG sink 5.1k pull-down", 300, 435, 90)
    s.add_comp("R0102", "C23186", "5.1k 1%", "USB-C CC2 OTG sink 5.1k pull-down", 700, 415, 90)
    s.wire("USB_CC1", ["J0101.A5", [300, 500], "R0101.1"])
    s.add_gnd("GND_OTG", "R0101.2", dy=-20, dx=0, tag="F_GND_CC1")
    s.wire("USB_CC2", ["J0101.B5", [700, 470], "R0102.1"])
    s.add_gnd("GND_OTG", "R0102.2", dy=-20, dx=0, tag="F_GND_CC2")

    # D+ (A6 & B6) -> USB_OTG_DP_RAW; D- (A7 & B7) -> USB_OTG_DM_RAW (to S02 USBLC6 ESD)
    s.add_port("P_USB_DP_RAW", "BI", "USB_OTG_DP_RAW", 880, 490, 0)
    s.add_port("P_USB_DM_RAW", "BI", "USB_OTG_DM_RAW", 880, 480, 0)
    # Route A6(460,490) over top at y=645 to B6(580,480) -> wait: cleaner to put DP/DM ports on RIGHT and tie A6/B6, A7/B7 around bottom!
    s.wire("USB_OTG_DP_RAW", ["J0101.A6", [360, 490], [360, 340], [780, 340], [780, 490], "PORT:P_USB_DP_RAW"])
    s.wire("USB_OTG_DP_RAW", ["J0101.B6", [780, 480], [780, 490]])  # wait: B6 is at 480, same Y as P_USB_DM_RAW(480)! Move P_USB_DM_RAW to y=490 and P_USB_DP_RAW to y=480!
    s.sheet["net_ports"] = [p for p in s.sheet["net_ports"] if p["id"] not in ("P_USB_DP_RAW", "P_USB_DM_RAW")]
    s.sheet["wires"] = [w for w in s.sheet["wires"] if w["net"] not in ("USB_OTG_DP_RAW", "USB_OTG_DM_RAW")]
    s.sheet["connections"].pop("USB_OTG_DP_RAW", None); s.sheet["connections"].pop("USB_OTG_DM_RAW", None)
    s.add_port("P_USB_DM_RAW", "BI", "USB_OTG_DM_RAW", 880, 490, 0)
    s.add_port("P_USB_DP_RAW", "BI", "USB_OTG_DP_RAW", 880, 480, 0)
    s.wire("USB_OTG_DM_RAW", ["J0101.B7", "PORT:P_USB_DM_RAW"])
    s.wire("USB_OTG_DM_RAW", ["J0101.A7", [350, 480], [350, 330], [790, 330], [790, 490]])
    s.wire("USB_OTG_DP_RAW", ["J0101.B6", "PORT:P_USB_DP_RAW"])
    s.wire("USB_OTG_DP_RAW", ["J0101.A6", [375, 490], [375, 350], [770, 350], [770, 480]])

    # GND_OTG (A1, A12, B1, B12, Shield EH 17..20)
    s.add_gnd("GND_OTG", "J0101.A1", dy=0, dx=-30, tag="F_GND_A1")
    s.add_gnd("GND_OTG", "J0101.A12", dy=-25, dx=-25, tag="F_GND_A12")
    s.add_gnd("GND_OTG", "J0101.B12", dy=0, dx=30, tag="F_GND_B12")
    s.add_gnd("GND_OTG", "J0101.B1", dy=-25, dx=25, tag="F_GND_B1")
    s.add_flag("F_GND_SH_T", "Ground", "GND_OTG", 520, 595, 0)
    s.wire("GND_OTG", ["J0101.20", [500, 595], [520, 595], [540, 595], "J0101.19"])
    s.wire("GND_OTG", [[520, 595], "FLAG:F_GND_SH_T"])
    s.add_flag("F_GND_SH_B", "Ground", "GND_OTG", 520, 370, 0)
    s.wire("GND_OTG", ["J0101.17", [500, 385], [520, 385], [540, 385], "J0101.18"])
    s.wire("GND_OTG", [[520, 385], "FLAG:F_GND_SH_B"])

    s.add_note(150, 260, "HOST DOMAIN (GND_OTG ONLY): Never tie shield or GND_OTG to GND_ISO. Insulating collar isolates USB-C shell from CNC aluminum enclosure.", "#AA1111", 9, True)
    return s.save()


def build_s39(SheetBuilder):
    """#35 S39_EXP_IDC20P: CN3901 2.54-2*10P RA Shrouded Box Header (C9144) + 220R x8"""
    s = SheetBuilder(
        39, "S39", "S39_EXP_IDC20P",
        "S39: SIDE 20P LOGIC ANALYZER & EXP HEADER — CN3901 (3M PARENT)",
        "C9144 Right-Angle 2x10P Shrouded Header | Odd: D0..D7 (+220R), TRIG_AUX_EXT, 3V3_POD | Even (2..20): 10x GND_ISO",
        "CN3901", "C9144", "2.54-2*10PBent Header", rank_str="#35 Tier B"
    )
    # CN3901 at (560, 480):
    # Left (525): 1:525, 3:515, 5:505, 7:495, 9:485, 11:475, 13:465, 15:455, 17:445, 19:435
    # Right (595): 2:525, 4:515, 6:505, 8:495, 10:485, 12:475, 14:465, 16:455, 18:445, 20:435
    s.add_comp("CN3901", "C9144", "2.54-2*10P RA", "[PARENT] Right-Edge 20P Shrouded Box Header (LA + Expansion Pod)", 560, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "19"}, {"type": "right_of", "a": "2", "b": "1"}])

    # Even pins 2,4,6,8,10,12,14,16,18,20 -> vertical GND_ISO bus at x=640
    for p in range(2, 22, 2):
        _, py = s.pt(f"CN3901.{p}")
        s.wire("GND_ISO", [f"CN3901.{p}", [640, py]])
    s.add_flag("F_GND_EVEN", "Ground", "GND_ISO", 640, 395, 0)
    s.wire("GND_ISO", [[640, 525], [640, 435], "FLAG:F_GND_EVEN"])

    # Odd pins 1..15 (D0..D7) -> 220R series protection (staggered horizontally x=370 / x=260 to eliminate text collisions!)
    for i in range(8):
        pnum = str(1 + 2 * i)
        _, py = s.pt(f"CN3901.{pnum}")
        rx = 390 if (i % 2 == 0) else 280
        # Wait: even with 2 columns, 20-mil vertical spacing can touch 6-line attribute stacks; spread wires out cleanly or accept compact bus!
        # Let's fan out Y cleanly: y = 630, 580, 530, 480, 430, 380, 330, 280 -> 50 mil vertical spacing -> ZERO overlap!
        ry = 630 - i * 45
        fx = 485 - i * 10
        rref = f"R390{i+1}"
        s.add_comp(rref, "C22962", "220R 1%", f"LA D{i} 220R external input series protection", 320, ry, 0)
        s.add_port(f"P_LA_EXT_D{i}", "BI", f"LA_EXT_D{i}", 210, ry, 180)
        s.wire(f"LA_PIN_D{i}", [f"CN3901.{pnum}", [fx, py], [fx, ry], f"{rref}.2"])
        s.wire(f"LA_EXT_D{i}", [f"PORT:P_LA_EXT_D{i}", f"{rref}.1"])

    # Pin 17 (525, 445) -> TRIG_AUX_EXT (route cleanly below fan-out at y=260)
    s.add_port("P_TRIG_EXT", "BI", "TRIG_AUX_EXT", 760, 360, 0)
    s.wire("TRIG_AUX_EXT", ["CN3901.17", [505, 445], [505, 360], "PORT:P_TRIG_EXT"])

    # Pin 19 (525, 435) -> 3V3_POD (100mA current-limited power to expansion Pod)
    s.add_port("P_3V3_POD", "IN", "3V3_POD", 760, 320, 0)
    s.wire("3V3_POD", ["CN3901.19", [515, 435], [515, 320], "PORT:P_3V3_POD"])

    s.add_note(150, 240, "20P BOX HEADER PINOUT: Odd 1..15=D0..D7 (+220R), 17=TRIG_AUX, 19=3V3_POD (100mA); Even 2..20=10x GND_ISO signal-return pairs.", "#225533", 8, True)
    return s.save()


# ==============================================================================
# TIER C (#36 .. #44)
# ==============================================================================

def _build_bav99_clamp(SheetBuilder, idx, page_id, name, in_net, out_net, series_r, rank_str, is_bi_shunt=False):
    """Shared builder for S25 (CH1), S26 (CH2), and S38 (AWG) BAV99 +-4.0V_ANA clamps."""
    s = SheetBuilder(
        idx, page_id, name,
        f"{page_id}: +-4.0V OVERVOLTAGE CLAMP — D{idx:02d}01 BAV99 (3M PARENT)",
        f"C2500 BAV99 (Pin1=A1->NEG_4V0_ANA, Pin2=K2->POS_4V0_ANA, Pin3=Clamp Node) | Clamps {in_net} safely to +-4.0V_ANA",
        f"D{idx:02d}01", "C2500", "BAV99,215", rank_str=rank_str
    )
    # BAV99 (C2500) at (540, 480): 1(A1):(520,440), 2(K2):(560,440), 3(K1/A2):(540,520)
    # Verified from Nexperia BAV99 PDF Table 2: Pin 1=A1 (tie to NEG_4V0_ANA), Pin 2=K2 (tie to POS_4V0_ANA), Pin 3=K1/A2 (signal!)
    d = f"D{idx:02d}01"
    s.add_comp(d, "C2500", "BAV99,215", "[PARENT] Dual Series High-Speed Clamp Diode to +-4V0_ANA (SOT-23)", 540, 480, 0,
               assertions=[{"type": "above", "a": "3", "b": "1"}, {"type": "right_of", "a": "2", "b": "1"}])

    # Clamp rails: Pin 2 (K2) -> POS_4V0_ANA, Pin 1 (A1) -> NEG_4V0_ANA
    s.add_port("P_POS_4V0", "IN", "POS_4V0_ANA", 760, 400, 0)
    s.add_port("P_NEG_4V0", "IN", "NEG_4V0_ANA", 300, 400, 180)
    s.wire("POS_4V0_ANA", [f"{d}.2", [560, 400], "PORT:P_POS_4V0"])
    s.wire("NEG_4V0_ANA", ["PORT:P_NEG_4V0", [520, 400], f"{d}.1"])

    if is_bi_shunt:
        # S38 AWG shunt clamp on AWG_OUT_NODE
        s.add_port("P_AWG_OUT", "BI", in_net, 540, 580, 0)
        s.wire(in_net, [f"{d}.3", "PORT:P_AWG_OUT"])
    else:
        # S25 / S26 series protection 10k 0.1% (C95204) -> clamped node -> Stage 1 OPA2197
        s.add_port("P_IN", "IN", in_net, 240, 560, 180)
        s.add_comp(f"R{idx:02d}01", "C95204", "10.0k 0.1%", "Overvoltage fault current-limiting series resistor (<=6mA @ +-60V)", 380, 560, 0)
        s.add_port("P_OUT", "OUT", out_net, 760, 560, 0)
        s.wire(in_net, ["PORT:P_IN", f"R{idx:02d}01.1"])
        s.wire(out_net, [f"R{idx:02d}01.2", [540, 560], "PORT:P_OUT"])
        s.wire(out_net, [[540, 560], f"{d}.3"])

    s.add_note(150, 290, "BAV99 Pinning (Nexperia PDF Table 2): Pin 1(A1)->NEG_4V0_ANA, Pin 2(K2)->POS_4V0_ANA, Pin 3(K1/A2)->Signal Node.", "#225533", 8, True)
    return s.save()


def build_s25(SheetBuilder):
    return _build_bav99_clamp(SheetBuilder, 25, "S25", "S25_CLAMP_CH1", "CH1_ATT_OUT", "CH1_CLAMP_OUT", True, "#36 Tier C")


def build_s26(SheetBuilder):
    return _build_bav99_clamp(SheetBuilder, 26, "S26", "S26_CLAMP_CH2", "CH2_ATT_OUT", "CH2_CLAMP_OUT", True, "#37 Tier C")


def build_s38(SheetBuilder):
    return _build_bav99_clamp(SheetBuilder, 38, "S38", "S38_CLAMP_AWG", "AWG_OUT_NODE", "AWG_OUT_NODE", False, "#38 Tier C", is_bi_shunt=True)


def build_s20(SheetBuilder):
    """#39 S20_DRV_BUZZER: Q2001 AO3400A (C20917) + 2-pin Piezo BZ2001 PKLCS1212E4001-R1 (C113159)"""
    s = SheetBuilder(
        20, "S20", "S20_DRV_BUZZER",
        "S20: CONTINUITY PIEZO BUZZER DRIVER — Q2001 AO3400A (3M PARENT)",
        "C20917 N-MOSFET | BZ2001 PKLCS1212E4001-R1 (2-pin 84dB piezo, ~2mA, zero OTG ripple) + 1k discharge R | BUZZER_PWM",
        "Q2001", "C20917", "AO3400A", rank_str="#39 Tier C"
    )
    # AO3400A at (520, 430): 1(G):(500,430), 2(S):(530,410), 3(D):(530,450)
    s.add_comp("Q2001", "C20917", "AO3400A", "[PARENT] Low-Side N-MOSFET Driver for Continuity Piezo Buzzer (SOT-23)", 520, 430, 0,
               assertions=[{"type": "above", "a": "3", "b": "2"}, {"type": "right_of", "a": "3", "b": "1"}])

    # Gate: BUZZER_PWM -> R2001 (220R) -> G(1), R2002 (100k PD)
    s.add_port("P_BUZZER_PWM", "IN", "BUZZER_PWM", 200, 430, 180)
    s.add_comp("R2001", "C22962", "220R 1%", "Gate series damping resistor", 340, 430, 0)
    s.add_comp("R2002", "C25803", "100k 1%", "Gate safe startup pull-down", 430, 385, 90)
    s.wire("BUZZER_PWM", ["PORT:P_BUZZER_PWM", "R2001.1"])
    s.wire("BUZ_GATE", ["R2001.2", [430, 430], "Q2001.1"])
    s.wire("BUZ_GATE", [[430, 430], "R2002.1"])
    s.add_gnd("GND_ISO", "R2002.2", dy=-20, dx=0, tag="F_GND_R2")
    s.add_gnd("GND_ISO", "Q2001.2", dy=-45, dx=0, tag="F_GND_SRC")

    # Drain -> BZ2001 (2-pin piezo C113159: 1(+):(-20,0), 2(-):(20,0) -> rot=90 puts 1(+) TOP, 2(-) BOT) || R2003 (1k discharge) -> 3V3_DIG
    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 340, 585, 180)
    s.add_comp("BZ2001", "C113159", "PKLCS1212E4001-R1", "4kHz 84dB SMD Piezo Buzzer (2-pin child, acoustic coupling via sealed wall)", 530, 520, 90,
               assertions=[{"type": "above", "a": "1", "b": "2"}])
    s.add_comp("R2003", "C21190", "1k 1%", "Piezo capacitance parallel discharge resistor", 640, 520, 90)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [530, 585], [640, 585]])
    s.wire("3V3_DIG", [[530, 585], "BZ2001.1"])
    s.wire("3V3_DIG", [[640, 585], "R2003.1"])
    s.wire("BUZ_DRAIN", ["Q2001.3", [530, 475], [640, 475]])
    s.wire("BUZ_DRAIN", [[530, 475], "BZ2001.2"])
    s.wire("BUZ_DRAIN", [[640, 475], "R2003.2"])

    s.add_note(150, 270, "Piezo PKLCS1212 (2-pin): ~2mA @ 4kHz PWM (no inductive flyback, no 100mA OTG spike). R2003 discharges piezo capacitance.", "#225533", 8, True)
    return s.save()


def build_s02(SheetBuilder):
    """#40 S02_USB_ESD: U0201 USBLC6-2SC6 (C2827654) — Host USB Flow-Through ESD (GND_OTG)"""
    s = SheetBuilder(
        2, "S02", "S02_USB_ESD",
        "S02: HOST USB ESD PROTECTION — U0201 USBLC6-2SC6 (3M PARENT)",
        "C2827654 (GND_OTG HOST DOMAIN ONLY!) | Flow-through D+/D- ESD + 5V_OTG_RAW TVS clamp",
        "U0201", "C2827654", "USBLC6-2SC6", rank_str="#40 Tier C"
    )
    # USBLC6 at (520, 480): Left(480): 1(IO1):490, 2(GND):480, 3(IO2):470 | Right(560): 6(IO1):490, 5(VBUS):480, 4(IO2):470
    s.add_comp("U0201", "C2827654", "USBLC6-2SC6", "[PARENT] Host USB 2.0 Low-Cap ESD Protection Array (SOT-23-6)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "6", "b": "1"}])

    s.add_port("P_USB_DP_RAW", "BI", "USB_OTG_DP_RAW", 240, 520, 180)
    s.add_port("P_USB_DM_RAW", "BI", "USB_OTG_DM_RAW", 240, 440, 180)
    s.add_port("P_USB_DP", "BI", "USB_OTG_DP", 800, 520, 0)
    s.add_port("P_USB_DM", "BI", "USB_OTG_DM", 800, 440, 0)

    # Note: Pin 1 & 6 are internally shorted (IO1 = DP); Pin 3 & 4 are internally shorted (IO2 = DM) — flow-through!
    # Wait: in EasyEDA netlist, Pin 1 and Pin 6 are SEPARATE pins unless shorted or on different nets!
    # Wait: if Pin 1 is USB_OTG_DP_RAW and Pin 6 is USB_OTG_DP, in PCB footprint Pin 1 and Pin 6 are physically separate pads on opposite sides of SOT-23-6 (internally connected inside the IC die!).
    # That's literally the ST USBLC6-2SC6 "flow-through" routing design!
    s.wire("USB_OTG_DP_RAW", ["PORT:P_USB_DP_RAW", [420, 520], [420, 490], "U0201.1"])
    s.wire("USB_OTG_DP", ["U0201.6", [620, 490], [620, 520], "PORT:P_USB_DP"])
    s.wire("USB_OTG_DM_RAW", ["PORT:P_USB_DM_RAW", [420, 440], [420, 470], "U0201.3"])
    s.wire("USB_OTG_DM", ["U0201.4", [620, 470], [620, 440], "PORT:P_USB_DM"])

    # Pin 5 VBUS -> 5V_OTG_RAW + 100nF; Pin 2 GND -> GND_OTG
    s.add_port("P_5V_OTG_RAW", "IN", "5V_OTG_RAW", 800, 585, 0)
    s.add_comp("N_C0201", "C14663", "100nF 50V", "USBLC6 VBUS clamp bypass", 700, 545, 90)
    s.wire("5V_OTG_RAW", ["U0201.5", [650, 480], [650, 585], [700, 585], "PORT:P_5V_OTG_RAW"])
    s.wire("5V_OTG_RAW", [[700, 585], "N_C0201.1"])
    s.add_gnd("GND_OTG", "N_C0201.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_OTG", "U0201.2", dy=-75, dx=-35, tag="F_GND_IC")

    s.add_note(150, 280, "HOST DOMAIN (GND_OTG ONLY): Flow-through routing via USBLC6-2SC6 (IO1=Pin1->6 DP, IO2=Pin3->4 DM) minimizes stub inductance.", "#AA1111", 9, True)
    return s.save()


def _build_srv05_esd(SheetBuilder, idx, page_id, name, bits, rank_str):
    """Shared builder for S41 (D0..D3) and S42 (D4..D7) SRV05-4 ultra-low-cap ESD."""
    bstr = f"D{bits[0]}..D{bits[-1]}"
    s = SheetBuilder(
        idx, page_id, name,
        f"{page_id}: LA {bstr} LOW-CAP ESD — U{idx:02d}01 SRV05-4 (3M PARENT)",
        f"C558418 SRV05-4 (0.3pF typ, SOT-23-6: Pin2=GND_ISO, Pin5=3V3_DIG, Pins 1/3/4/6 = {bstr})",
        f"U{idx:02d}01", "C558418", "SRV05-4", rank_str=rank_str
    )
    # SRV05-4 at (520, 480):
    # Bot(440): 1:(490,440), 2(GND):(520,440), 3:(550,440)
    # Top(520): 6:(490,520), 5(VDD):(520,520), 4:(550,520)
    u = f"U{idx:02d}01"
    s.add_comp(u, "C558418", "SRV05-4", f"[PARENT] 4-Line 0.3pF ESD Array for LA {bstr} (SOT-23-6)", 520, 480, 0,
               assertions=[{"type": "above", "a": "5", "b": "2"}, {"type": "right_of", "a": "3", "b": "1"}])

    s.add_port("P_3V3_DIG", "IN", "3V3_DIG", 340, 650, 180)
    s.add_comp(f"N_C{idx:02d}01", "C14663", "100nF 50V", "SRV05-4 VDD ESD clamp bypass", 440, 610, 90)
    s.wire("3V3_DIG", ["PORT:P_3V3_DIG", [440, 650], [520, 650], f"{u}.5"])
    s.wire("3V3_DIG", [[440, 650], f"N_C{idx:02d}01.1"])
    s.add_gnd("GND_ISO", f"N_C{idx:02d}01.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", f"{u}.2", dy=-45, dx=0, tag="F_GND_IC")

    # 4 I/O channels: Pin 1 -> bits[0], Pin 6 -> bits[1], Pin 3 -> bits[2], Pin 4 -> bits[3]
    s.add_port(f"P_LA_EXT_D{bits[0]}", "BI", f"LA_EXT_D{bits[0]}", 280, 405, 180)
    s.wire(f"LA_EXT_D{bits[0]}", [f"PORT:P_LA_EXT_D{bits[0]}", [490, 405], f"{u}.1"])
    s.add_port(f"P_LA_EXT_D{bits[1]}", "BI", f"LA_EXT_D{bits[1]}", 280, 550, 180)
    s.wire(f"LA_EXT_D{bits[1]}", [f"PORT:P_LA_EXT_D{bits[1]}", [490, 550], f"{u}.6"])
    s.add_port(f"P_LA_EXT_D{bits[2]}", "BI", f"LA_EXT_D{bits[2]}", 760, 405, 0)
    s.wire(f"LA_EXT_D{bits[2]}", [f"{u}.3", [550, 405], f"PORT:P_LA_EXT_D{bits[2]}"])
    s.add_port(f"P_LA_EXT_D{bits[3]}", "BI", f"LA_EXT_D{bits[3]}", 760, 550, 0)
    s.wire(f"LA_EXT_D{bits[3]}", [f"{u}.4", [550, 550], f"PORT:P_LA_EXT_D{bits[3]}"])

    s.add_note(150, 280, f"SRV05-4 (PDF p1): Pin 2=GND_ISO, Pin 5=3V3_DIG, Pins 1/3/4/6 = 0.3pF ESD protection for {bstr} (100MSPS safe).", "#225533", 8, True)
    return s.save()


def build_s41(SheetBuilder):
    return _build_srv05_esd(SheetBuilder, 41, "S41", "S41_LA_ESD_LO", [0, 1, 2, 3], "#41 Tier C")


def build_s42(SheetBuilder):
    return _build_srv05_esd(SheetBuilder, 42, "S42", "S42_LA_ESD_HI", [4, 5, 6, 7], "#42 Tier C")


def build_s43(SheetBuilder):
    """#43 S43_TRIG_ESD: U4301 USBLC6-2SC6 (C2827654) — TRIG_AUX & 3V3_POD ESD"""
    s = SheetBuilder(
        43, "S43", "S43_TRIG_ESD",
        "S43: TRIG_AUX & 3V3_POD ESD — U4301 USBLC6-2SC6 (3M PARENT)",
        "C2827654 (GND_ISO) | TRIG_AUX_EXT -> 220R -> USBLC6 IO1 -> TRIG_AUX | Pin 5 clamps 3V3_POD",
        "U4301", "C2827654", "USBLC6-2SC6", rank_str="#43 Tier C"
    )
    s.add_comp("U4301", "C2827654", "USBLC6-2SC6", "[PARENT] TRIG_AUX & 3V3_POD ESD Protection (SOT-23-6)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "6", "b": "1"}])
    s.add_nc("U4301", "3", "Unused IO2 channel")
    s.add_nc("U4301", "4", "Unused IO2 channel")

    # TRIG_AUX_EXT -> R4301 (220R) -> IO1(Pin 1 -> Pin 6) -> TRIG_AUX
    s.add_port("P_TRIG_EXT", "BI", "TRIG_AUX_EXT", 200, 520, 180)
    s.add_comp("R4301", "C22962", "220R 1%", "TRIG_AUX series protection resistor", 330, 520, 0)
    s.add_port("P_TRIG_AUX", "BI", "TRIG_AUX", 800, 520, 0)
    s.wire("TRIG_AUX_EXT", ["PORT:P_TRIG_EXT", "R4301.1"])
    s.wire("TRIG_ESD_NODE", ["R4301.2", [440, 520], [440, 490], "U4301.1"])
    s.wire("TRIG_AUX", ["U4301.6", [620, 490], [620, 520], "PORT:P_TRIG_AUX"])

    # Pin 5 VBUS -> 3V3_POD + 100nF; Pin 2 GND -> GND_ISO
    s.add_port("P_3V3_POD", "IN", "3V3_POD", 800, 585, 0)
    s.add_comp("N_C4301", "C14663", "100nF 50V", "3V3_POD ESD bypass", 700, 545, 90)
    s.wire("3V3_POD", ["U4301.5", [650, 480], [650, 585], [700, 585], "PORT:P_3V3_POD"])
    s.wire("3V3_POD", [[700, 585], "N_C4301.1"])
    s.add_gnd("GND_ISO", "N_C4301.2", dy=-15, dx=0, tag="F_GND_C1")
    s.add_gnd("GND_ISO", "U4301.2", dy=-65, dx=-35, tag="F_GND_IC")

    s.add_note(150, 280, "TRIG_AUX & 3V3_POD ESD protection adjacent to right-edge 20P header (CN3901 Pins 17 & 19).", "#225533", 8, True)
    return s.save()


def build_s13(SheetBuilder):
    """#44 S13_SW_BOOTSEL: SW1301 TS-1187A-B-A-B (C318884) + 1k series resistor"""
    s = SheetBuilder(
        13, "S13", "S13_SW_BOOTSEL",
        "S13: INTERNAL BOOTSEL SWITCH — SW1301 TS-1187A-B-A-B (3M PARENT)",
        "C318884 (Internal PCB only, NO enclosure opening!) | PDF p1: A(1)-B(2) short, C(3)-D(4) short | 1k series to BOOTSEL_N",
        "SW1301", "C318884", "TS-1187A-B-A-B", rank_str="#44 Tier C"
    )
    # TS-1187A at (520, 480): 1(A):(500,490), 2(B):(540,490), 3(C):(500,460), 4(D):(540,460)
    s.add_comp("SW1301", "C318884", "TS-1187A-B-A-B", "[PARENT] Internal PCB-Only BOOTSEL Tact Switch (No Enclosure Hole)", 520, 480, 0,
               assertions=[{"type": "above", "a": "1", "b": "3"}, {"type": "right_of", "a": "2", "b": "1"}])
    # Per XKB TS-1187A PDF p1: 1(A)&2(B) connected, 3(C)&4(D) connected; press shorts (1,2)<->(3,4)
    s.add_port("P_BOOTSEL_N", "OUT", "BOOTSEL_N", 240, 490, 180)
    s.add_comp("R1301", "C21190", "1k 1%", "RP235x QSPI_SS BOOTSEL protection resistor", 380, 490, 0)
    s.wire("BOOTSEL_N", ["PORT:P_BOOTSEL_N", "R1301.1"])
    s.wire("BOOTSEL_SW", ["R1301.2", "SW1301.1"])
    s.add_nc("SW1301", "2", "Internally shorted to Pin 1 (A-B pair per XKB PDF p1)")
    s.add_gnd("GND_ISO", "SW1301.3", dy=-40, dx=-20, tag="F_GND_SW")
    s.add_nc("SW1301", "4", "Internally shorted to Pin 3 (C-D pair per XKB PDF p1)")

    s.add_note(150, 290, "ENCLOSURE RULE: SW1301 is internal-only for firmware bring-up (ZERO external button holes on enclosure).", "#225533", 8, True)
    return s.save()


TIER_A_BUILDERS = [
    ("#11", build_s37), ("#12", build_s28), ("#13", build_s09), ("#14", build_s10),
    ("#15", build_s32), ("#16", build_s30), ("#17", build_s03), ("#18", build_s07),
    ("#19", build_s08), ("#20", build_s40), ("#21", build_s44), ("#22", build_s12),
]

TIER_B_BUILDERS = [
    ("#23", build_s21), ("#24", build_s22), ("#25", build_s23), ("#26", build_s24),
    ("#27", build_s27), ("#28", build_s14), ("#29", build_s15), ("#30", build_s16),
    ("#31", build_s17), ("#32", build_s18), ("#33", build_s19), ("#34", build_s01),
    ("#35", build_s39),
]

TIER_C_BUILDERS = [
    ("#36", build_s25), ("#37", build_s26), ("#38", build_s38), ("#39", build_s20),
    ("#40", build_s02), ("#41", build_s41), ("#42", build_s42), ("#43", build_s43),
    ("#44", build_s13),
]
