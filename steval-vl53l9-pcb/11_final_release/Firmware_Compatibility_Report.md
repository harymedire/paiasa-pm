# Firmware compatibility report

Scope: whether host software written for the original STEVAL-VL53L9 should run unchanged on the reconstructed board.
**No firmware was executed** — no board exists yet and ST's software package was not downloaded or inspected.
The conclusion rests only on electrical identity of the host-visible interface.

## Host-visible interface

| Item | Original (S2/S3/S4/S5) | Reconstruction | Class |
|------|------------------------|----------------|-------|
| Sensor I2C address | 0x29 (7-bit) | same part, same bus | VERIFIED (S4) |
| EEPROM | M24C64-DFCT6TP/K on the sensor-side I2C bus, straps E0–E2 by R2/R4/R6 fitted, R1/R3/R5/R10 not fitted | same parts, same fitted options | VERIFIED (S2, S3) |
| EEPROM I2C address | 0x55 as recorded from S2 during transcription | same straps | INFERRED — confirm with an I2C scan (test T-07) |
| I2C pull-ups | host side R7/R8 2.2 kΩ to HOST_IOVDD; sensor side R17/R18 not fitted (level shifter provides pull-up) | same | VERIFIED (S2, S3) |
| Control lines | XSHUT, SYNC_IN (host → sensor), INTR (sensor → host) through PI4ULS3V204 | same | VERIFIED (S2) |
| Reference clock | AP_CLK from host via U2 and R23; on-board 12 MHz oscillator disabled by R25, R24 selects it | same fitted options | VERIFIED (S2, S3) |
| AP_CLK requirement | 6–27 MHz, ±100 ppm | unchanged (host responsibility) | VERIFIED (S4) |
| Video output | MIPI CSI-2, one data lane + clock on J1 pins 2/3 and 8/9 | same pins | VERIFIED (S2) |
| J1 pinout | 22-pin, 0.5 mm, pin 1 GND … pin 22 3V3 | same net per pin number | VERIFIED (S2) |
| J2 pinout | 1 GND, 2 SDA, 3 SCL, 4 AP_CLK, 5 XSHUT, 6 INTR, 7 SYNC_IN, 8 3V3 | same | VERIFIED (S2) |
| Host I/O voltage | J3 jumper 3V3 / 1V8 | same | VERIFIED (S2) |

Connectivity identity is machine-checked: `tools/verify_netlist.py` compares the KiCad netlist, an independently
transcribed netlist and the pad nets of the routed PCB (result in `09_verification/netlist_verification.txt`).

## Conclusion

- Register-level and bus-level behaviour depends only on the parts and nets above, which are identical. Host software
  should not be able to tell the boards apart — **INFERRED, not tested**.
- Things firmware cannot see but which affect results: MIPI signal integrity (new layout, impedance not measured),
  supply noise at the sensor, thermal behaviour, and optical cross-talk from anything placed over the module.
  Ranging accuracy and calibration data stored in an original board's EEPROM do **not** transfer; a new board has a
  blank EEPROM and whatever ST's software expects there is **UNKNOWN** (open item O-04).
- Physical orientation of the J1 contacts (top/bottom contact, which end is pin 1 as seen from the cable) could not be
  confirmed against the original board; a wrong orientation would not damage firmware compatibility but would require
  the opposite-type FPC cable. See audit finding A-02.

Status: **compatible by design (INFERRED); to be confirmed by tests T-06 … T-12 in the prototype test plan.**
