# DFM report and manufacturing package — PCB4600A-EQ R1

No fabricator's DFM tool was run; this is a check against the design rules stated below plus KiCad DRC.
Confirm against your fabricator's capabilities before ordering.

## Package contents

| Path | Content |
|------|---------|
| `gerber/*.gtl .g1 .g2 .gbl` | Copper F / In1 / In2 / B, Gerber X2 (RS-274X with attributes) |
| `gerber/*.gts .gbs .gtp .gbp .gto .gbo .gm1` | Mask, paste, legend, outline |
| `gerber/*.gbrjob` | Gerber job file (stackup order) |
| `gerber/steval-vl53l9.d356` | IPC-D-356 netlist for electrical test |
| `drill/*-PTH.drl`, `*-NPTH.drl` | Excellon, metric. NPTH file is empty (no non-plated holes) |
| `drill/*-drl_map.gbr` | Drill maps |
| `assembly/pick_and_place.csv` | Centroid data, fitted parts only (42 component placements + 6 fiducials), mm, origin bottom-left corner in top view, KiCad convention (bottom-side X not mirrored, rotation as seen from top) — **confirm rotation convention with the assembler** |
| `drawings/fabrication_drawing.pdf` | Outline, dimensions, fabrication notes |
| `drawings/assembly_top.pdf`, `assembly_bottom.pdf` | Assembly drawings with designators (bottom is mirrored = viewed from the bottom) |
| `drawings/copper_*.pdf` | Copper layer plots for review |
| `../04_components_bom/BOM.csv`, `BOM.xlsx` | Bill of materials (21 lines: 42 placed parts + 1 jumper shunt on J3 pins 1-2 fitted; 6 positions not fitted) |
| `../07_mechanical_3d/steval-vl53l9.step` | 3D model of the assembly |
| `../05_pcb_layout/PCB_Stackup_Specification.md` | Stackup and impedance requirements |

## Design-rule summary (as designed)

| Parameter | Value | Typical standard capability |
|-----------|-------|------------------------------|
| Min. track | 0.15 mm | 0.10–0.127 mm |
| Min. clearance | 0.127 mm | 0.10–0.127 mm |
| Via | 0.5 mm pad / 0.25 mm drill (annular ring 0.125 mm) | 0.45 / 0.2 mm |
| Drill sizes | 0.25, 0.65, 1.0, 2.2 mm | — |
| Copper to edge | ≥ 0.2 mm (router keeps 0.35 mm) | 0.2 mm |
| Smallest pad pitch | 0.4 mm (U4 WLCSP, diagonal), 0.5 mm (U1, U2, J1) | fine-pitch assembly needed |
| Solder-mask web | min. 0.16 mm (U4) | 0.1 mm |
| DRC | 0 errors, 10 legend warnings | — |

## Items needing attention

| # | Item | Action |
|---|------|--------|
| 1 | 12 via-in-pad under U3 thermal pads | Order as resin-filled, copper-capped vias. This is a cost adder; standard pooling services may not offer it |
| 2 | Impedance control 100 Ω differential | Order with impedance control; let the fabricator tune 0.20/0.15 mm |
| 3 | U3 (LGA module, MSL3) | Bake/handle per MSL3, reflow profile per VL53L9CX datasheet, no force > 25 N on the lid, keep the optical apertures covered (protective liner) until after cleaning. Stencil apertures per the datasheet recommendation — not designed here |
| 4 | U4 (WLCSP-8, 0.4 mm) and U3 | X-ray inspection after reflow |
| 5 | U1/U2 exposed pad | Reduce paste aperture to 60–70 % |
| 6 | Double-sided assembly | Top: U3, J2, J3 (through-hole headers). Bottom: everything else. Suggested order: bottom SMT, top SMT (U3), then through-hole |
| 7 | Not-fitted parts | R1, R3, R5, R10, R17, R18 (excluded from the placement file) |
| 8 | Fiducials | 3 per side, 1 mm copper / 2 mm mask opening |
| 9 | Panelisation | Not provided; 30 × 30 mm board, tab-route or V-score at the fabricator's choice (no components overhang the edge except the FPC cable entry) |
| 10 | J1 footprint | See audit finding A-01 before ordering |
