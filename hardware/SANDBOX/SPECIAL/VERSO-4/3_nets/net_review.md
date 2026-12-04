<!--
Copyright (c) 2026 ADX Project Contributors
SPDX-License-Identifier: CC-BY-4.0
-->

# Gate 3 ネット制約・電気的優先 Tier・絶縁非結合証明レビュー書（`net_review.md`）

- **統合プロジェクト**: `Sandbox_VERSO4_INTEGRATED_87021`（全 **44 頁** `Frozen`・実部品 **278 点** + `NT*` **10 点** = **288 PCB フットプリント**）
- **総ネット数 / 総接続ピン数**: **216 ネット** / **969 ピン**（意図的 N.C. 22 ピン）
- **One Net, One Rule 準拠**: **16 NetClass** / **6 差動ペア** / **Constraint Region `0` 件** / **全ビア `>= 0.30 mm`**
- **ガルバニック絶縁非結合証明（BFS）**: **`PASS`**（`HOST_OTG` **17 ネット** ↔ `ISO_MEAS` **199 ネット**、非絶縁部品による跨ぎ **`0` 件**、`GND_OTG`→`GND_ISO` 経路 **`False`**）

---

## 1. 全 16 NetClass（電気的 Priority Tier 順・100% 網羅）

| Priority Tier | NetClass | ネット数 | 幅 Min / Def / Max (mm) | Via OD/Drill | Clr (mm) | 主な対象・設計根拠 |
| :--- | :--- | :-: | :---: | :---: | :-: | :--- |
| `T0_PLANE_AND_SANCTUARY` | **`GND_ISO`** | 1 | `0.20 / 0.40 / 3.00` | `0.60/0.30` | `0.20` | Isolated measurement domain continuous solid L2 reference plane (GND_ISO). Strictly separated >=5.0mm (milled isolation slit + copper void on all 4 layers) from HOST GND_OTG. Voided beneath S22/S23 1M Ohm attenuator nodes. min=0.20mm fits RP2354B QFN-80 0.221mm pads. |
| `T0_PLANE_AND_SANCTUARY` | **`GND_OTG`** | 1 | `0.25 / 0.50 / 3.00` | `0.60/0.30` | `0.20` | Host USB-C OTG domain ground plane (S01..S05 ONLY). Intra-domain routing clearance 0.20mm fits J0101 USB-C B1/B12 pad-to-slot 0.236mm geometry cleanly (0 footprint DRC); strictly >=5.0mm galvanic barrier to ALL ISO_MEAS nets across all 4 layers (TOPO-01). |
| `T1_CRITICAL_HV_SHUNT_ISO` | **`SHUNT_4A`** | 2 | `1.00 / 2.00 / 4.00` | `0.80/0.40` | `0.30` | 4A DMM current measurement primary trunk: I_IN_RAW (J3301 [mA/A] -> F3301 RL60-300 3A PTC, 6A trip) and I_SHUNT_HI_P (F3301 -> R3301 50mR 2512 shunt). Heavy >=2.0mm pour/trace (dT=10.3C @ 4A, 25.8C @ 6A trip); Kelvin K_NT3301 taps inner pad edge. |
| `T1_CRITICAL_HV_SHUNT_ISO` | **`SHUNT_MID_4A`** | 1 | `0.80 / 1.50 / 3.00` | `0.80/0.40` | `0.25` | 4A mid-shunt node between R3301 (50mR), R3302 (10R), D3301/D3302 (S3MB), and K3501 (G6KU-2F-Y 2 poles parallel, 0.800mm pads). Kelvin K_NT3302/K_NT3303 tap inner shunt pads. |
| `T1_CRITICAL_HV_SHUNT_ISO` | **`HV_60V_AFE`** | 15 | `0.25 / 0.35 / 1.00` | `0.60/0.30` | `0.50` | +-60V rated front-end banana/AC-DC/1:20 attenuator/CH2-GEN relay nets (all pads >=0.800mm). >=0.50mm routing clearance (>2x IPC-2221B 60V spec) and L2 GND void beneath 1M Ohm nodes for minimal stray C. |
| `T1_CRITICAL_HV_SHUNT_ISO` | **`USB_DIFF_90R`** | 12 | `0.20 / 0.22 / 0.35` | `0.60/0.30` | `0.25` | USB 2.0 FS 12Mbps 90-ohm differential pairs (Host side over GND_OTG, Isolated side over GND_ISO; 4-layer JLC04161H-7628 0.22mm width / 0.18mm gap, P2P mismatch <=0.5mm). |
| `T1_CRITICAL_HV_SHUNT_ISO` | **`XTAL_12M`** | 3 | `0.20 / 0.22 / 0.35` | `0.60/0.30` | `0.30` | RP2354B 12MHz fundamental crystal oscillator loop (<=10mm ultra-short, unbroken L2 GND_ISO sanctuary, >=0.30mm guard clearance, zero noisy trace crossings). |
| `T2_PRECISION_ANALOG` | **`KELVIN_SENSE`** | 7 | `0.18 / 0.20 / 0.40` | `0.60/0.30` | `0.25` | 24-bit ADS131M04 4-wire Kelvin differential current-sense pairs (isolated via K_NT3301..04, 0.200mm thin pins) & CH1/CH2 precision DMM inputs. Route as tight matched differential pairs away from switching loops. |
| `T2_PRECISION_ANALOG` | **`AFE_AWG_ANALOG`** | 33 | `0.20 / 0.25 / 0.50` | `0.60/0.30` | `0.25` | Precision 35MSPS oscilloscope AFE (OPA2197 -> OPA365 -> MS9280) and 125MSPS AWG analog signal chain (MS9708 -> LC LPF -> LMH6643 -> 50R). Short low-capacitance paths over quiet L2 GND_ISO. |
| `T3_POWER_RAILS` | **`POWER_5V_TRUNK`** | 3 | `0.50 / 0.80 / 2.50` | `0.70/0.35` | `0.25` | 5V primary/secondary filtered trunks (5V_OTG_LIM, 5V_ISO_RAW) and POS_4V0_ANA rail (all pads >=0.574mm). Zero narrow-pad compromise. |
| `T3_POWER_RAILS` | **`POWER_OTG_IN`** | 2 | `0.30 / 0.80 / 2.50` | `0.70/0.35` | `0.25` | HOST_OTG 5V raw entry (5V_OTG_RAW, 4x 0.300mm USB-C pins paralleled into >=0.80mm trunk) and U0401 Side-1 internal 3.3V LDO output (USB_ISO_VDD1, 0.574mm pads) — kept strictly in HOST_OTG power class. |
| `T3_POWER_RAILS` | **`POWER_ISO_BUS`** | 4 | `0.24 / 0.50 / 2.00` | `0.60/0.30` | `0.20` | Isolated ISO_MEAS power rails (5V_ISO, 3V3_DIG, 3V3_POD, NEG_4V0_ANA — 100% pure ISO domain). Default 0.50mm–1.00mm trunk; min=0.24mm cleanly fits DRV8837 WSON-8 0.249mm pads with zero Constraint Regions. |
| `T3_POWER_RAILS` | **`POWER_ANA_3V3`** | 6 | `0.30 / 0.50 / 1.50` | `0.60/0.30` | `0.25` | Dedicated ultra-low-noise 3V3_ANA (TPS7A2033 7uVrms), 2V5_REF (REF5025), 1V0_MID, and OHM_REF_SRC rails (all pads >=0.343mm). Star-routed away from digital switching currents. |
| `T3_POWER_RAILS` | **`POWER_FINE_MCU`** | 13 | `0.20 / 0.25 / 0.80` | `0.60/0.30` | `0.18` | Fine-pitch IC local power branches isolated downstream of N_NT0301/02 (TPS2553D), N_NT0601/02 (LM27762 WSON-12), and N_NT1101/02 (RP2354B QFN-80 + 1V1 SMPS). Every pin >=0.200mm. |
| `T4_HS_PARALLEL_BUS` | **`HS_ADC_DAC_LA`** | 67 | `0.18 / 0.20 / 0.40` | `0.60/0.30` | `0.20` | 35MSPS ADC1/2 parallel buses, 125MSPS DAC bus, 100MSPS 8ch LA bus, SPI1 (ADS131M04 + 74HC595x2), and TRIG_AUX. Cleanly fits RP2354B 0.221mm pads; keep clock nets shielded/length-conscious. |
| `T5_CTRL_RELAY_LOCAL` | **`CTRL_RELAY_STD`** | 46 | `0.18 / 0.22 / 0.50` | `0.60/0.30` | `0.20` | Low-speed relay H-bridge coils (21.1mA), 74HC595 control lines, buzzer PWM, BOOTSEL, SWD, USB CC1/CC2, and local bias/fault nets. |

## 2. USB 2.0 FS 90Ω 差動ペア（全 6 ペア）

| Pair Name | Pos (`D+`) | Neg (`D-`) | Target Z | W / Gap (mm) | Max Skew | Domain |
| :--- | :--- | :--- | :-: | :---: | :-: | :-: |
| `USB_OTG_RAW` | `USB_OTG_DP_RAW` | `USB_OTG_DM_RAW` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `HOST_OTG` |
| `USB_OTG` | `USB_OTG_DP` | `USB_OTG_DM` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `HOST_OTG` |
| `USB_ISO_U` | `USB_ISO_UDP` | `USB_ISO_UDM` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `HOST_OTG` |
| `USB_ISO_D` | `USB_ISO_DDP` | `USB_ISO_DDM` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `ISO_MEAS` |
| `USB_ISO` | `USB_ISO_DP` | `USB_ISO_DM` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `ISO_MEAS` |
| `MCU_USB` | `MCU_USB_DP` | `MCU_USB_DM` | `90Ω` | `0.22 / 0.18` | `<= 0.5mm` | `ISO_MEAS` |

## 3. ガルバニック絶縁非結合証明（Graph BFS 機械検証）

- **検証手法**: Full-Netlist Component-Graph BFS (excluding verified 2.5kV/3kV galvanic barrier devices PS0501 & U0401)
- **絶縁バリア跨ぎ許可部品（2点のみ）**:
  - `PS0501` (`F0505S-2WR3`, 3kVrms / 6.12mm): `5V_ISO_RAW, 5V_OTG_LIM, GND_ISO, GND_OTG`
  - `U0401` (`ADUM3160BRWZ-RL`, 2.5kVrms / 7.5mm): `3V3_DIG, 5V_OTG_LIM, GND_ISO, GND_OTG, USB_ISO_DDM, USB_ISO_DDP, USB_ISO_UDM, USB_ISO_UDP, USB_ISO_VDD1`
- **HOST_OTG ドメイン（17 ネット）**: `5V_OTG_LIM, 5V_OTG_RAW, GND_OTG, OTG_EFUSE_EN, OTG_EFUSE_FAULT, OTG_EFUSE_ILIM, OTG_EFUSE_IN, OTG_EFUSE_OUT, USB_CC1, USB_CC2, USB_ISO_UDM, USB_ISO_UDP, USB_ISO_VDD1, USB_OTG_DM, USB_OTG_DM_RAW, USB_OTG_DP, USB_OTG_DP_RAW`
- **非絶縁部品によるドメイン跨ぎ**: **`0` 件** → **`PASS`**

## 4. 下流 G4〜G9 トポロジカル契約（`TOPO-01` 〜 `TOPO-12`）

- **`TOPO-01` (GALVANIC ISOLATION SLIT >= 5.0 mm)**: Maintain >= 5.0 mm physical copper void (all 4 layers) + routed air slit between HOST_OTG domain (S01..S05 left) and ISO_MEAS domain (S04..S44 right). ONLY PS0501 (6.12mm clearance) and U0401 (wide-body SOIC-16 7.5mm) may straddle the barrier.
- **`TOPO-02` (4-LAYER STACKUP (L1 Sig / L2 Solid GND / L3 Power+Sig / L4 Sig))**: JLCPCB JLC04161H-7628 1.6mm 1oz. L2 is unbroken GND_OTG (left of slit) and unbroken GND_ISO (right of slit).
- **`TOPO-03` (1M OHM ATTENUATOR GND VOID)**: Cut L2 GND_ISO pour directly beneath S22/S23 1M Ohm attenuator nodes (R2201/R2301/C2201/C2301/K2201/K2301) to keep parasitic capacitance within 7.58pF budget.
- **`TOPO-04` (4-WIRE KELVIN SHUNT TAP & 4A GND_ISO RETURN)**: K_NT3301..K_NT3304 tap inner edges of R3301 (50mR 2512) and R3302 (10R 1206) symmetrically; I_SENSE_HI/LO pairs NEVER share high-current 4A copper paths. Route 4A return (K3501.2/7 & D3301/D3302 -> J2102 [COM]) via direct Top copper pour + >=4 stitched 0.60/0.30mm vias to L2 GND_ISO, separated from quiet analog ground.
- **`TOPO-05` (RP2354B SMPS & XTAL SANCTUARY)**: Place N_C1105/N_C1106 (4.7uF 1206) and L1101 (3.3uH, check white-dot polarity!) < 2mm from U1101 Pins 62-65. Keep Y1201 + 33pF caps < 8mm from Pins 30-31 over solid L2 GND_ISO.
- **`TOPO-06` (ANALOG / DIGITAL PARTITIONING)**: Place S21..S38 (AFE, Relays, DMM, ADCs, DAC, AWG, +-4V0, 2V5_REF) in quiet top/left analog half; S11..S20 & S39..S44 (MCU, SR, LA, 20P Header) in digital bottom/right half.
- **`TOPO-07` (BANANA & EXPANSION EDGE PLACEMENT)**: Top edge: J2101 [CH1], J2102 [COM], J2401 [CH2/GEN], J3301 [mA/A] (4x safety banana wire pads). Bottom edge: J0101 USB-C OTG. Right edge: CN3901 20P RA Box Header.
- **`TOPO-08` (THERMAL COPPER FOR LDOs & SHUNT)**: Provide generous GND_ISO thermal copper & vias on U0701/U0801 (TPS7A2033 Pin 2), U0601 (LM27762 EP), U1101 (RP2354B EP), and R3301 (50mR 2512).
- **`TOPO-09` (TPS2553D ILIM SHORT TRACE)**: Keep R0302 (68k) and R4402 (232k) < 2mm from TPS2553D Pin 5 (ILIM) per TI SLVSDL7 p.15.
- **`TOPO-10` (CONSTRAINT REGION = 0 & VIA DRILL >= 0.30mm)**: Zero Constraint Regions permitted; all vias >= 0.30mm drill / 0.60mm OD; all 10 NT*/K_NT* pads verified with addIntoBom=false.
- **`TOPO-11` (DFM / NO-WASH PIEZO, SW1301 NC KEEPOUT & SILK POLARITY)**: BZ2001 (PKLCS1212E4001-R1) is unsealed -> no-clean flux only. Keep unrelated copper/traces clear of SW1301 NC pins 2/4 (internally bridged to 1/3). Verify LED1501 (KT-0603G) cathode mark and L1101 dot in JLCPCB 3D/CPL preview.
- **`TOPO-12` (HIGH-VOLTAGE ISOLATION SILK & WARNING)**: Mark 5.0mm galvanic isolation boundary clearly on Top & Bottom silkscreen in G8 (HOST 5V OTG | 2.5kV ISO BARRIER | +-60V / 3A MEAS).

## 5. ファームウェア安全・電力ゲーティング契約（G2/G3 監査引継ぎ）

- **`FW-01`（5V OTG 電力バジェット管理）**: `U0301` 制限（`346.8mA min / 388.1mA nom`）保護のため、非使用時は `ADC_PWDN=H` / `DAC_SLEEP=H` を維持し、リレーは 1 個ずつ順次 15ms パルス駆動、`3V3_POD` 重負荷（`>50mA`）使用時は Scope 2ch + AWG 50Ω 同時駆動をスロットリングする。
- **`FW-02`（起動グリッチ防止）**: 起動時は `SR_OE_N=H`（`R1401 10kΩ` PU）のまま 16bit 安全初期値をシフト＆ラッチした後に `SR_OE_N=L` を許可する。
- **`FW-03`（過負荷保護・レンジ切替）**: `S25/S26` 1:1 モードで `±60V` 飽和検知時は `< 5 s` 以内に `K2201/K2301` を安全 `1:20` へ自動退避；`S33` 電流測定は `~50 mA` 未満で `10Ω→50mΩ` 自動切上（`S3MB` 軟導通前）。
- **`FW-04`（AWG・LA・Buzzer・TRIG 安全）**: `S37` AWG は反転構成（`-2.903×`）のため LUT 符号反転、`S20` `BUZZER_PWM` は待機時 `LOW` 固定、`S40` `OE#=H` 時は MCU 側 `LA_D0..7` 内部 PD 有効化、`S43` 外部 `TRIG_AUX` 入力時は `3V3_POD` 有効化。
