# STEVAL-VL53L9 independent netlist transcription - notes

Source: sch.pdf (Rev 1, March 2026) pages 1-5 (page 6 is only the legal notice; "sheet 6 of 6" = board labels /
mounting holes, printed at the bottom of PDF page 5). Cross-checked against bom.pdf (Rev 2, May 2026) and spot-checked
against data brief DB5805 Rev 2 p.7 (sensor sheet: identical connectivity and crosses).
netlist.csv: 58 components, 216 pins, 36 nets (34 multi-pin + 2 single-pin MIPI_D1_x), 19 NC pins.

## Conventions I chose
- Passives (R, C) have no printed pin numbers. I used pin 1 = supply/signal end, pin 2 = the other end (normally GND);
  for series parts: R23 1=level-shifter side, 2=U3 side; R24 1=Y1 OUT side, 2=U3 side; R25 1=Y1 OE, 2=GND;
  pull-downs R5/R6/R10 1=EEPROM pin, 2=GND. Pin order of 2-terminal parts is arbitrary.
- TP1..TP6 and MP2..MP5: single pin, number not printed -> pin "1".
- Hierarchy flattened via sheet 1: flex-sheet ports SCL/SDA/XSHUT/SYNC_IN/INTR/AP_CLK -> level-translator HOST_* ports
  (nets named HOST_*; on the flex sheet these wires carry local labels SCL_1, SDA_1, XSHUT_1, AP_CLK_1, SYNC_IN_1,
  INTR_1, which also tie J2 to J1). Level-translator SENSOR_* -> sensor-sheet SCL/SDA/XSHUT/SYNC_IN/INTR/AP_CLK
  (nets named SENSOR_*). MIPI_D0_P/N -> DATA_P/N, MIPI_CLK_P/N -> CLK_P/N directly (no level shifting).
- MIPI_D1_P / MIPI_D1_N sheet ports are left unconnected at the top level: J1.6 / J1.5 are single-pin nets
  (kept under their names rather than "NC").

## Fitted / not fitted
Not fitted (crossed on schematic AND qty 0 in BOM - consistent):
- R17, R18 (2.2k pull-ups of sensor-side SDA/SCL to P1V8)
- R1 (WC pull-up), R3 (E1 pull-up), R5 (E0 pull-down), R10 (E2 pull-down)
- JP3[2-3] shunt (1V8 position of J3)
Fitted: R2, R4 (E0, E2 -> P1V8), R6 (E1 -> GND) => EEPROM address 1010 101 = 0x55 (matches schematic note);
R7, R8 (2.2k host-side I2C pull-ups to HOST_IOVDD), R9 (LS_ENABLE pull-up), R20 (PWR_EN pull-up), R23, R24, R25 (0R),
C1-C21, J1, J2, J3, JP3[1-2] shunt (J3.1-J3.2: HOST_IOVDD = P3V3 by default), U1-U7, Y1.
All not-fitted parts are still in netlist.csv with their drawn connectivity.
BOM refs vs schematic refs: identical sets (C1-21; R1-10, R17, R18, R20, R23-25; U1-7; J1-3; Y1; JP3 shunts).
No R11-R16, R19, R21, R22 exist anywhere. TP1-6 ("Cu" copper pads), MP1-5, A1 (PCB4600A) are not in the BOM.

## Uncertainties / ambiguities / oddities
1. R23, R24, R25 all fitted per BOM (qty 3) and none is crossed on the schematic. Taken literally this (a) ties Y1 OE
   to GND through R25 - the sheet note says "Fit OE resistor to disable oscillator" - and (b) joins the host clock
   (via R23) and the oscillator output (via R24) on U3.E11. Electrically workable only because the oscillator is
   then disabled (output hi-Z), i.e. default = external AP_CLK from host. I transcribed as drawn; flagging it since
   it looks like a source-select population option that the documents do not mark.
2. PWR_EN: only R20 (pull-up to P3V3) and the three LDO EN pins (U5/U6/U7 pin 3). No connector/driver. Likewise
   LS_ENABLE: only R9 pull-up + U1.8 + U2.8. Both are permanently-enabled nets as drawn.
3. EE_WC (U4.A1): its only other connection is R1, which is not fitted -> pin effectively floating on the built board.
4. J1 pins 14 and 15: short stubs, no junction to the ground bus, no label -> NC. J1 pins 23/24 (shell/mounting
   tabs): drawn as stubs with no wire -> NC (could be grounded in layout; the schematic does not show it).
   J1 ground pins (junction dots / corner join): 1, 4, 7, 10, 13, 16, 19. Pin 22 = P3V3 (dot on the P3V3 rail; it
   crosses the ground bus without a dot). Signal wires cross the P3V3 rail without dots.
5. U1/U2 (PI4ULS3V204, 14 pins drawn): pins 6 and 9 named "NC", stubs only. U2 A3/A4 (4,5) and B3/B4 (11,10) are
   unconnected stubs (floating unused channels). No exposed pad is drawn for the TQFN.
6. U3: ATEST0 (E12), VHV (E3), VPP (E5) are open stubs -> NC. All 9 GND (A1 A4 A7 C1 E1 E2 E4 E9 E10), both LDGND
   (A2, A3) and all 12 THERMAL PAD (B4-B9, C4-C9) pads are dotted onto one bus going to GND. 42 pads drawn in total;
   I cannot tell from the schematic whether the physical package has pads that the symbol omits.
7. Symbol pin-name differences only: U7 is drawn with VIN/VOUT/VSS names, U5/U6 with IN/OUT/GND; same numbering
   (1 IN, 2 GND, 3 EN, 4 BYP, 5 OUT).
8. U4 I2C: local labels "SCL"/"SDA" on the sensor sheet, i.e. the 1.8 V sensor-side bus (same nets as U3 A11/A12).
   The only fitted I2C pull-ups are host side (R7/R8); sensor side relies on the level shifter / unfitted R17/R18.
9. MP2-MP5 mounting holes each have one pin drawn with nothing attached -> NC (not shown grounded). MP1 (label
   10x3 mm) and A1 (bare PCB PCB4600A) have no pins and are not in netlist.csv. JP3 shunts are also not listed.
10. Document revisions differ (schematic Rev 1 / BOM Rev 2 / data brief Rev 2); I found no connectivity difference
    in what I compared, but I only spot-checked the data brief (sensor sheet in detail).
11. HOST_SDA port drawn bidirectional, others unidirectional - no connectivity impact. R9's vertical wire crosses the
    four HOST_* wires of U1 with no junction dots (not connected). The AP_CLK/oscillator vertical crosses INTR with
    no dot (not connected).
