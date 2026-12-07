# Phase 02 — Reverse-engineering report

Board: STEVAL-VL53L9 (PCB4600 Rev A). Sources S1–S7 are listed in `01_sources/SOURCES.md`.
Claim classes: **VERIFIED** (read directly from a cited source), **INFERRED** (derived from evidence, tolerance stated),
**ASSUMED** (engineering choice, no evidence), **UNKNOWN** (no evidence, not decided).

No physical board was available. Nothing in this report was measured with an instrument; every dimension below comes
from the published photos (S1) scaled against parts of known size.

## 1. Functional blocks

| Block | Parts | Function | Class | Source |
|-------|-------|----------|-------|--------|
| Sensor | U3 VL53L9CXV0VE/1, C4–C10 decoupling | dToF lidar module, I2C 0x29, MIPI CSI-2 one data lane + clock | VERIFIED | S2 sheet 2, S4 |
| Power | U5/U6/U7 LDK130M28R/M18R/M12R, R20, bypass and output caps | 3V3 in → 2V8 (AVDD), 1V8 (IOVDD), 1V2 (DVDD); common enable PWR_EN pulled to 3V3 | VERIFIED | S2 sheet 5 |
| Laser/receiver supply | U3 B1, D1 on P3V3 | VBAT_LDD / VBAT_RX fed directly from the 3V3 input | VERIFIED | S2 sheet 2 |
| Level shifting | U1, U2 PI4ULS3V204, R7–R9, C1–C3 | HOST_IOVDD side ↔ 1V8 sensor side for SDA, SCL, SYNC_IN, XSHUT, AP_CLK, INTR | VERIFIED | S2 sheet 3 |
| Host I/O voltage select | J3 (3-pin 1.27 mm) | Jumper: HOST_IOVDD = 3V3 (1-2) or 1V8 (2-3) | VERIFIED | S2 sheet 3 |
| Clock | Y1 ECS-2520MVLC 12 MHz, R23, R24, R25 | AP_CLK from host through U2 and R23 (default). R25 (0 Ω to GND) holds the oscillator disabled; R24 selects the oscillator instead | VERIFIED | S2 sheet 4, S3 |
| EEPROM | U4 M24C64-DFCT6TP/K, R1–R6, R10 | Board ID / calibration store on the sensor-side I2C bus; address straps E0–E2 | VERIFIED | S2 sheet 4, S5 |
| Connectors | J1 FH12A-22S-0.5SH, J2 8-pin 2.54 mm | 22-way FPC (CSI-2 + control + 3V3), duplicate control/power header | VERIFIED | S2 sheet 6 |

Fitted / not-fitted status follows the ST BOM (S3); `tools/gen_bom.py` cross-checks every line (21 of 21 match).
Not fitted: R1, R3, R5, R10, R17, R18.

## 2. Mechanical reconstruction from photos

| Item | Value | Class | Evidence |
|------|-------|-------|----------|
| Outline | 30.0 × 30.0 mm square | INFERRED ±0.5 mm | Front photo scaled on the VL53L9CX body (12.83 mm, S4) and the 2.54 mm header pitch: about 69.4 px/mm |
| Mounting holes | 4, in the corners | INFERRED (count, location ±0.5 mm) | Front photo |
| Hole diameter | 2.2 mm (M2) | ASSUMED | Not measurable to better than ±0.3 mm in the photo |
| Hole plating / net | plated, isolated | ASSUMED | Not shown in S2 |
| Board thickness | 1.6 mm | ASSUMED | Not published |
| Layer count | 4 | ASSUMED | Not published; 4 layers are needed here for a solid reference plane |
| Sensor position | centred on the top side | INFERRED ±0.3 mm | Front photo |
| Everything else on the bottom side | U1, U2, U4–U7, Y1, passives, J1 | INFERRED | Back photo (about 11 px/mm, partly hidden by the wiring overlay in S1) |
| J2 header | along the top edge, through-hole | INFERRED | Both photos |
| J1 FPC connector | bottom side, lower edge | INFERRED | Back photo |
| Component positions on the back | ±0.5 mm, small passives ±1 mm | INFERRED | Back photo resolution |

Back-photo coordinates were mapped to the front-view frame with x = 30 − by, y = 30 − bx.

**Not recoverable from the available evidence (UNKNOWN):** copper artwork of any layer, via positions, original stackup
and impedance targets, exact hole and outline tolerances, surface finish, solder-mask colour specification, silkscreen
artwork, orientation of J1 contacts relative to the original (see `09_verification` blocking item).

## 3. Discrepancies found in the source documents

| ID | Finding | Decision |
|----|---------|----------|
| D-01 | S2 names U3 pads E3 = VHV, E5 = VPP, E12 = ATEST0 and leaves them open. S4 calls E3 RSVD1, E5 VSS, E12 RSVD2 | Follow the board schematic (S2): leave open. Recorded as risk R-07 |
| D-02 | S2 symbol labels the second thermal row C4–C9; S4 land pattern calls it D4–D9 | Footprint follows S4; alias handled in `tools/verify_netlist.py` |
| D-03 | J1 shell pads (23/24) are not drawn connected in S2 | Left unconnected, as drawn |
| D-04 | J1 pins 5/6 (second data lane position of the 22-pin pinout) have no connection on S2 | No connect |
| D-05 | U1/U2 exposed pad not shown connected in S2 | Left unconnected (ASSUMED; S7 allows floating or GND) |
| D-06 | Mounting holes are not in S2 | Isolated plated holes (ASSUMED) |

## 4. What "equivalent" means here

The reconstruction reproduces the **published circuit** (same nets, same parts, same fitted options) and the
**mechanical interface as far as the photos resolve it**. It is not a copy of ST's layout: track geometry, via
positions and stackup are new. See `11_final_release/Original_vs_Reconstructed.md`.
