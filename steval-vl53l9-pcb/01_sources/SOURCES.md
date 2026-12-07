# Phase 01 — Source discovery and documentation audit

Target: **STEVAL-VL53L9** (finished good `STV$VL53L9A`, bare board `PCB4600 Rev A`), the ST evaluation board for the
VL53L9CX 3D dToF lidar module. Only one board version exists (data brief Table 1).

## Documents used

ST documents are copyright STMicroelectronics ("All rights reserved"); they are **not redistributed in this repository**.
Fetch them from the URLs below; SHA-256 prefixes identify the exact files used on 2026-12-07.

| # | Document | Revision | URL | SHA-256 (first 16 hex) |
|---|----------|----------|-----|------------------------|
| S1 | Data brief DB5805 "STEVAL-VL53L9" (photos, schematics, board versions) | Rev 2, Apr 2026 | https://www.st.com/resource/en/data_brief/steval-vl53l9.pdf | b8f2323ed46082dd |
| S2 | Schematic diagrams STEVAL-VL53L9 (6 sheets) | Rev 1, Mar 2026 | https://www.st.com/resource/en/schematic_pack/steval-vl53l9-schematic.pdf | 5117dfa21b2e0c0b |
| S3 | Bill of materials STEVAL-VL53L9 | Rev 2, May 2026 | https://www.st.com/resource/en/bill_of_materials/steval-vl53l9-bom.pdf | 93e107dd70d4ea4b |
| S4 | Datasheet DS14879 VL53L9CX | Rev 9 | https://www.st.com/resource/en/datasheet/vl53l9cx.pdf | b9fc606b41fd4911 |
| S5 | Datasheet DS6638 M24C64-DF | Rev 38, Feb 2023 | https://www.st.com/resource/en/datasheet/m24c64-df.pdf | c95123bad692fd89 |
| S6 | Datasheet DS9465 LDK130 | Rev 10 | https://www.st.com/resource/en/datasheet/ldk130.pdf | 1f2c4735cf2d5a27 |
| S7 | Datasheet DS40161 PI4ULS3V204 | Rev 4-2, Jul 2021 | https://www.diodes.com/assets/Datasheets/PI4ULS3V204.pdf | c3b0dedf7119a895 |

The data brief supplied by the project owner is byte-identical to S1.

## What is and is not available

| Item | Status | Note |
|------|--------|------|
| Complete schematic | AVAILABLE (S2) | Vector PDF, every pin legible |
| Complete BOM with order codes | AVAILABLE (S3) | 22 lines incl. not-fitted parts |
| Photos, both sides | AVAILABLE (S1) | Front 2243x2209 px (about 69 px/mm); back about 11 px/mm, partly covered by wiring overlay |
| Gerber / ODB++ / CAD source | **NOT FOUND** | S1 links only schematic and BOM. Guessed `board_manufacturing_specification` URLs do not resolve. The ST product web page could not be read from this environment (the HTML page rejects automated clients; PDFs download fine), so the "CAD resources" tab was **not inspected** — see open item O-01 |
| Board dimensions, stackup, layer count, impedance spec | **NOT PUBLISHED** | Reconstructed from photos / chosen by this project |
| User manual, firmware package | NOT INSPECTED | Not needed for the PCB; see firmware compatibility report |
| ECS-2520MVLC, Hirose FH12A, Harwin datasheets | NOT FETCHED | KiCad library footprints used for these standard parts (INFERRED) |

## Licence and reproduction constraints

- S1–S3 state: "No license, express or implied, to any intellectual property right is granted by ST herein."
  The published schematic may be studied; ST's layout artwork, logo and trademarks are not licensed.
- This project therefore produces an **independent, functionally equivalent layout**. It does not copy ST's copper
  artwork, does not carry the ST logo, the "STEVAL" name, CE/RoHS/WEEE marks or ST's label, and is marked
  "RECONSTRUCTION — NOT AN ST PRODUCT".
- ST evaluation boards are sold under ST's evaluation-board terms (evaluation use only, not FCC approved for resale).
  A reconstruction inherits no approvals at all.
- Intended use of the output: internal prototyping and evaluation. Commercial resale would need its own legal review.
