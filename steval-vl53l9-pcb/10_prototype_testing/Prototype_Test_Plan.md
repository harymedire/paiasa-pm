# Phase 09 — Prototype test plan

Nothing in this plan has been executed. Every "limit" is taken from a cited datasheet (S4 VL53L9CX, S6 LDK130,
S7 PI4ULS3V204, S5 M24C64); where no published limit exists the column says so.
Record results in `10_prototype_testing/results/` (one file per board serial number).

## Safety first — read before powering a board

- The VL53L9CX contains a 940 nm (invisible) laser emitter. The module is a **Class 1** laser product under
  IEC 60825-1:2014 only in the configuration and with the drive settings ST certifies (S4).
- Do **not** raise the emitter drive, do not change laser-related registers beyond ST's documented settings, do not
  place focusing optics in front of the module (S4: "Do not increase the laser output power… Do not use any optics
  to focus the laser beam").
- A reconstructed board has **no laser-safety certification of its own**. Until an accredited assessment is done,
  treat a powered board as an uncertified laser product: no direct viewing of the aperture with magnifiers or
  cameras without an IR filter, bench use only.
- The module is MSL3 and must be reflowed dry (S4). Do not exceed 25 N on the module body.
- ESD precautions throughout.

## Equipment

Bench supply 3.3 V with current limit and readout; DMM (4.5 digit); oscilloscope ≥ 200 MHz with 10:1 probes (≥ 1 GHz
and differential probe for T-11); I2C host (for example a 3.3 V USB-I2C adapter) or the intended host board; thermal
camera or thermocouple; 22-way 0.5 mm FPC cable of the type decided in audit finding A-02; microscope.

## A. Bare board (before assembly)

| ID | Test | Method | Pass criterion |
|----|------|--------|----------------|
| T-01 | Visual / dimensional | Microscope, caliper | Outline 30.0 ± 0.2 mm, holes 2.2 mm, no mask on U3 pads, mask opening on back as drawn |
| T-02 | Fab electrical test | Flying-probe report from the fab (IPC-D-356 netlist supplied) | 100 % pass |
| T-03 | Supply shorts | DMM, P3V3/P2V8/P1V8/P1V2/HOST_IOVDD each to GND | Open circuit (> 1 MΩ) |
| T-04 | Impedance coupon (if ordered) | Fab TDR report | 100 Ω ± 10 % differential |

## B. Assembled board, sensor not yet trusted

| ID | Test | Method | Pass criterion | Source |
|----|------|--------|----------------|--------|
| T-05 | X-ray / inspection of U3, U4 | X-ray (LGA and WLCSP joints are hidden) | No bridges, no opens, thermal-pad voiding per assembler's standard | — |
| T-06 | First power-up | 3.30 V on J2-8, limit 50 mA, XSHUT low | No current-limit trip. Quiescent current: no published board figure — record it | — |
| T-06a | Rails | DMM at C-outputs of U5/U6/U7 | 2V8: 2.8 V ± 3 %; 1V8: 1.8 V ± 3 %; 1V2: 1.2 V ± 3 % and **below 1.26 V** (DVDD abs. max.) | S6, S4 |
| T-06b | Abs-max check | Same | AVDD < 3.63 V, IOVDD < 1.98 V, VBAT (3V3) < 4.8 V | S4 |
| T-06c | Rail sequencing | Scope on three rails at power-on | Record. Compare against S4 power-up sequence requirements before releasing XSHUT | S4 |
| T-07 | I2C scan (J3 = 3V3 and J3 = 1V8) | Host adapter, XSHUT high, AP_CLK supplied | ACK at 0x29 (sensor) and at the EEPROM address (expected 0x55) | S4, S2 |
| T-08 | EEPROM read/write | Write/read-back pattern at a scratch address | Data match | S5 |
| T-09 | Level-shifter levels | Scope on SDA/SCL both sides at 100 kHz and 400 kHz | Logic levels within S7 limits for both J3 settings; rise time within I2C spec for the bus speed used | S7 |
| T-10 | AP_CLK | Scope at R23 | Frequency as supplied by host, 6–27 MHz, 1.8 V swing; ±100 ppm must be guaranteed by the source | S4 |
| T-10a | On-board oscillator option | Move 0 Ω R23 → R24, remove R25 | 12 MHz ± 50 ppm at R24 | S3 |

## C. Functional

| ID | Test | Method | Pass criterion |
|----|------|--------|----------------|
| T-11 | MIPI CSI-2 link | Host receiver error counters; optionally differential probe at J1 | No CRC/ECC errors over 10 min streaming. Eye-diagram compliance cannot be claimed without a proper CSI-2 test set-up |
| T-12 | Ranging | ST's software, flat target at known distances inside the range in S4 | Compare with an original STEVAL-VL53L9 if one is available. Without a reference board, only plausibility can be stated |
| T-13 | INTR, SYNC_IN, XSHUT | Toggle / observe on J2 | Each line follows through the level shifter |
| T-14 | Supply current while ranging | Bench supply readout, scope with current probe for peaks | Average below the sum of S4 maxima (670 mA on 3V3); record peak. **If the average through J1 pin 22 approaches 0.5 A, power the board through J2-8 instead** (risk R-03) |
| T-15 | Thermal | 30 min continuous ranging at room temperature, thermal camera | U7 (1V2 LDO) and module body temperatures recorded; module case within S4 operating range (−30 … 70 °C ambient). Expected U7 rise about +40 °C (calculated, see `06_simulations`) |
| T-16 | Supply noise | Scope, AC-coupled, at C-decoupling of AVDD/DVDD during ranging | Record. S4 publishes no ripple limit that was found — UNKNOWN criterion |

## D. Not covered by this plan

- EMC pre-compliance, ESD immunity, environmental and lifetime tests.
- Laser-safety classification of the assembled product (needs an accredited lab).
- Any production test fixture.

## Exit criteria

"PROTOTYPE VALIDATED" requires T-01 … T-15 passed on at least three boards, and audit findings A-01 … A-03 closed.
"READY FOR PRODUCTION" additionally requires section D and is outside this project's evidence.
