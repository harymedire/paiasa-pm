# Phase 06 — Electrical, optical, thermal and mechanical analysis

**What this is:** hand calculations with closed-form formulas and numbers extracted from the routed board by
`tools/analyze.py` (output: `computed_numbers.txt`, regenerated on every build).
**What this is not:** no SPICE, no field solver, no IBIS/eye simulation, no thermal FEA and no optical simulation
was run. No measurement exists. Where a result would need one of those, it is marked NOT SIMULATED.

Sources: S4 = VL53L9CX datasheet, S6 = LDK130, S7 = PI4ULS3V204 (see `01_sources/SOURCES.md`).

## 1. Power integrity (Agent 07)

| Item | Value | Class | Basis |
|------|-------|-------|-------|
| Sensor maximum currents while ranging | AVDD 40 mA, DVDD 120 mA, IOVDD 10 mA, VBAT_LDD 250 mA, VBAT_RX 250 mA; peaks up to +50 % | VERIFIED | S4 |
| Worst-case 3V3 input current | ≈ 670 mA (sum of maxima, LDOs are linear) | INFERRED | sum |
| J1 FPC contact rating | 0.5 A per contact (ST note on the schematic) | VERIFIED | S2 |
| → J1 pin 22 is the only 3V3 contact | 670 mA worst case exceeds 0.5 A | **RISK R-03** | The same condition exists on the original board. Use J2-8 for supply when ranging at full power, or verify actual current (test T-14) |
| LDO output capability | 300 mA each | VERIFIED | S6 |
| LDO margin | 1V2: 120/300 mA; 2V8: 40/300; 1V8: 10 mA + level shifters + EEPROM + oscillator (small, not itemised) | INFERRED | S4, S6 |
| Track current capacity (IPC-2221, 10 K rise) | see `computed_numbers.txt`; 0.25 mm outer ≈ 0.87 A, 0.15 mm outer ≈ 0.60 A, inner layer half of that | INFERRED | formula |
| Minimum width actually used per power net, length, upper-bound resistance | see `computed_numbers.txt` | extracted | routed board |
| DC drop on P3V3 to U3 B1/D1 | upper bound = listed series resistance × 0.5 A; see file | INFERRED | formula, ρ = 1.72e-8 Ω·m, 35 µm |
| Decoupling | Same capacitor values and count as the original (S2/S3). Each capacitor is placed on the bottom side under/near its pin with a via pair to the planes | VERIFIED values; placement INFERRED from back photo |
| PDN impedance vs frequency | NOT SIMULATED | — | would need capacitor ESL/ESR models and plane extraction |
| Laser-driver pulse current loop | Inside the module (S4 integrates the driver and emitter). The board only supplies VBAT_LDD with local decoupling | VERIFIED | S4 |

## 2. Signal integrity (Agent 07)

| Item | Value | Class |
|------|-------|-------|
| MIPI CSI-2 pairs | 2 pairs (D0, CLK), placed by script before autorouting, one layer change each (F.Cu → B.Cu). Ground vias of the general fan-out are nearby; **no dedicated return vias were placed next to the signal vias** | design |
| Coupled fraction | Only 41 % (D0) and 29 % (CLK) of each ≈ 10 mm pair runs at the nominal 0.15 mm gap; the rest is fan-out between the 0.95 mm pad pitch at U3 and 0.5 mm at J1, loosely coupled (estimated up to ≈ 136 Ω differential). Audit finding A-04 | extracted + INFERRED |
| Geometry | 0.20 / 0.15 mm over a plane 0.21 mm away (ASSUMED stackup) | ASSUMED |
| Estimated Zdiff | ≈ 103 Ω (IPC-2141 formula, ± 10 %) | INFERRED — fabricator must confirm |
| Pair lengths, intra-pair mismatch, data-to-clock mismatch | see `computed_numbers.txt` | extracted |
| D-PHY skew budget | The CSI-2/D-PHY specification text was not consulted in this project; no numeric compliance claim is made. As a sanity figure, 1 mm ≈ 6.8 ps, small compared with a bit period of about 1 ns at 1 Gbit/s | INFERRED |
| Reference plane continuity | F.Cu sections run over In1 (solid, no tracks). B.Cu sections run over In2, which the router keeps free of tracks within 0.4 mm of the pairs | design, checked by rule in `tools/route.py` |
| Via stubs | Through vias, 1.6 mm board: stub effects negligible below a few GHz — not simulated | INFERRED |
| Eye diagram / loss / crosstalk | NOT SIMULATED | — |
| I2C, XSHUT, INTR, SYNC_IN | ≤ 1 MHz class signals, lengths of a few cm at most, no termination needed | INFERRED |
| AP_CLK (6–27 MHz, 1.8 V CMOS) | Short point-to-point net U2 → R23 → U3 E11; no series termination in the original either | VERIFIED topology (S2) |

## 3. EMC (Agent 07)

Not tested, not simulated. Design measures only: solid ground plane directly under both outer layers, ground pours
stitched with vias, MIPI pairs referenced to ground on both sides of their layer change, decoupling at every supply
pin. The board has no shield, no common-mode chokes and no ESD protection on J1/J2 — **same as the original
schematic** (VERIFIED S2). EMC behaviour of the reconstruction relative to the original is **UNKNOWN**.

## 4. Thermal (Agents 06/08)

| Item | Value | Class | Basis |
|------|-------|-------|-------|
| U7 (1V2) dissipation | (3.3 − 1.2) V × 120 mA = 252 mW → about +40 K above ambient | INFERRED | S6 RthJA 160 K/W (JEDEC board; real board may differ) |
| U5 (2V8) | 20 mW → +3 K; U6 (1V8) 15 mW sensor load → +2 K | INFERRED | same |
| U7 junction at 70 °C ambient | ≈ 110 °C, below the 125 °C operating limit | INFERRED | S6 |
| Module dissipation | VBAT rails: up to 0.5 A × 3.3 V = 1.65 W electrical input at datasheet maxima, plus regulated rails. How much becomes heat in the module versus emitted light is not published | UNKNOWN |
| Heat path | 12 thermal pads (B4–B9, D4–D9) with 12 vias 0.5/0.25 mm into two inner ground planes and the bottom pour; exposed copper window on the bottom side for a heatsink or thermal pad | design; S4 asks for "many thermal vias" |
| Module temperature rise | NOT SIMULATED. Must be measured (test T-15). S4 operating range −30 … 70 °C | — |

## 5. Optical and laser safety (Agent 06)

- The emitter, optics, driver and safety monitoring are inside the VL53L9CX module (S4). The PCB does not set laser
  power; firmware/register settings do. **This project changes nothing that raises optical output** and Agent 06 gives
  no approval for any such change.
- Class 1 (IEC 60825-1:2014) is ST's claim for the module operated within its specification (S4). It does **not**
  automatically cover a new board assembly: supply rails within limits and unmodified ST driver settings are
  preconditions, and a product-level classification needs an accredited assessment. Until then the status of an
  assembled reconstruction is **uncertified** (risk R-01, safety-critical — cannot be closed by the orchestrator).
- Supply over-voltage is the one board-level mechanism that could take the module outside its certified envelope.
  Abs-max values (S4): VBAT 4.8 V, AVDD 3.63 V, DVDD 1.26 V, IOVDD 1.98 V. The board has no over-voltage protection
  on 3V3 — same as the original (S2). DVDD nominal 1.2 V has only 5 % headroom to 1.26 V; LDK130 output tolerance must
  be checked on every board (test T-06a).
- Field of view / keep-out: no component on the top side is taller than the module (the header J2 is the only other
  top-side part; its position relative to the module follows the original photo). A cover window, if any, is the
  user's design; S4 cross-talk guidance applies and was not analysed here.
- No silkscreen or solder mask lies on the module's optical apertures (they are on the module top, 4.64 mm above the
  board).

## 6. Mechanical (Agent 08)

| Item | Value | Class |
|------|-------|-------|
| Outline / holes | 30 × 30 mm, 4 × 2.2 mm | INFERRED ± 0.5 mm / ASSUMED diameter |
| Tallest parts | Top: U3 4.64 mm (S4), J2 header ≈ 8.5 mm incl. plastic (library model). Bottom: J1 ≈ 2 mm, others < 1.2 mm | S4 / library models (INFERRED) |
| 3D model | `07_mechanical_3d/steval-vl53l9.step` exported from the routed board; U1/U2/U3/U4 bodies are simple envelope models generated by `tools/gen_3d_models.py` from datasheet dimensions, others are KiCad library models | generated |
| Module handling | Max. compression 25 N; MSL3; reflow per S4 profile | VERIFIED (S4) |
| Fit to an original enclosure or bracket | **Not guaranteed**: hole positions are known to ± 0.5 mm only (risk R-02) | — |
