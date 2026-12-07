# Risk and assumption register

Classes: VERIFIED / INFERRED / ASSUMED / UNKNOWN (definitions in `02_reverse_engineering/RE_report.md`).
"Owner" is the agent role responsible for closing the item. Safety-critical items cannot be closed by the orchestrator.

## Risks

| ID | Risk | Class of underlying fact | Severity | Mitigation / status | Owner |
|----|------|--------------------------|----------|---------------------|-------|
| R-01 | **Laser safety.** The Class 1 statement belongs to ST's module inside its specification; an assembled reconstruction has no classification of its own | VERIFIED (S4) | **Safety-critical** | No change to drive settings or optics; rails checked before first ranging (T-06); accredited assessment before any use outside a lab bench. **OPEN — needs a human safety decision** | 06 + human |
| R-02 | Outline and hole positions known only to ± 0.5 mm; hole diameter assumed | INFERRED / ASSUMED | Major for drop-in mechanical replacement, none for bench use | Measure an original board (caliper) and update `design.py` (`BOARD_W`, mounting-hole table). OPEN | 08 |
| R-03 | Worst-case 3V3 current (≈ 670 mA) exceeds the 0.5 A rating of the single J1 supply contact | VERIFIED ratings, INFERRED sum | Major (also present on the original) | Supply through J2 for full-power ranging; measure in T-14. OPEN | 07 |
| R-04 | MIPI differential impedance not field-solved, stackup assumed | ASSUMED | Major | Fabricator impedance control (100 Ω ± 10 %), coupon, T-11. OPEN | 07/09 |
| R-05 | J1 contact orientation (and therefore cable type) cannot be proven from the photos | INFERRED | Major | Audit item A-02; compare with a physical board or the cable shipped with it. OPEN | 10 |
| R-06 | Component positions on the bottom side reconstructed from an 11 px/mm photo | INFERRED | Minor electrically; relevant only if a fixture or heatsink matches the original | Accept for prototype | 02 |
| R-07 | U3 pads E3/E5/E12: schematic and datasheet disagree on names; left open as in the board schematic | VERIFIED discrepancy | Minor–Major | Ask ST, or probe an original board. OPEN | 03 |
| R-08 | U7 (1V2 LDO) dissipates ≈ 0.25 W in SOT23-5; estimated +40 K | INFERRED | Minor | T-15 | 07 |
| R-09 | Module temperature rise not simulated | UNKNOWN | Major | T-15; heatsink on the exposed bottom copper if needed | 06/08 |
| R-10 | DVDD abs-max 1.26 V is only 5 % above nominal | VERIFIED (S4) | Major (device damage) | T-06a on every board before releasing XSHUT | 07 |
| R-11 | WLCSP (0.4 mm pitch) and LGA module need X-ray inspection; module is MSL3 | VERIFIED (S4, S5) | Major (assembly yield) | Assembly notes in `08_manufacturing/DFM_report.md` | 09 |
| R-12 | Layout produced by a purpose-written autorouter, not by an established tool | — | Major | Result checked only by KiCad DRC (rules in the project file) and by connectivity comparison; no human layout review has taken place. **Human review of the layout is required before ordering** | 05/10 |
| R-13 | ST's licence terms: documents grant no IP licence | VERIFIED (S1–S3) | Legal | Independent layout, no ST marks; internal evaluation use only; legal review before any distribution | 01 + human |
| R-14 | EMC and ESD behaviour unknown | UNKNOWN | Major for a product, minor for bench evaluation | Not in scope | 07 |
| R-15 | Blank EEPROM: what ST's software expects in U4 is unknown | UNKNOWN | Minor–Major | Open item O-04 | 03 |

## Assumptions

| ID | Assumption | Consequence if wrong |
|----|------------|----------------------|
| AS-01 | 4 layers, 1.6 mm, FR-4, 35 µm copper, ENIG | Cost/thickness differ from the original; impedance geometry must be recalculated |
| AS-02 | Prepreg 0.21 mm, εr 4.3 between outer and inner layers | MIPI impedance off target → fabricator adjusts |
| AS-03 | Mounting holes 2.2 mm, plated, isolated from ground | Fit; chassis grounding differs |
| AS-04 | U1/U2 exposed pads left unconnected (not drawn in S2) | Slightly worse thermal path; electrically allowed by S7 as recorded in the audit |
| AS-05 | Exposed copper window on the bottom is ground and is meant for heat spreading | Cosmetic / thermal only |
| AS-06 | Stock KiCad footprints are adequate for FH12A-22S-0.5SH, ECS-2520MV, SOT23-5, headers, 0402 | Footprint mismatch → see audit |
| AS-07 | Test-point positions (TP1–TP6) approximate | Pogo-pin fixtures made for the original will not fit |

## Open items

| ID | Item |
|----|------|
| O-01 | ST product web page ("CAD resources" tab) could not be read from the build environment. If ST publishes Gerber/ODB++ or a board manufacturing specification there, it supersedes the assumptions above |
| O-02 | Measure a physical board: outline, holes, thickness, layer count (edge view), J1 orientation |
| O-03 | Fabricator stackup confirmation and impedance report |
| O-04 | EEPROM content expected by ST software |
| O-05 | Human layout review (R-12) and human laser-safety decision (R-01) |
