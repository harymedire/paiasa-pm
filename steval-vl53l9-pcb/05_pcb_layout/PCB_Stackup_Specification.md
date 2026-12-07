# PCB stackup specification — PCB4600A-EQ R1

The original stackup is **not published** (UNKNOWN). Everything below is this project's choice (ASSUMED) unless marked.
The fabricator must confirm or adjust the differential-pair geometry for their own material before production.

## Board

| Parameter | Value | Class |
|-----------|-------|-------|
| Size | 30.0 × 30.0 mm, tolerance ± 0.15 mm | outline INFERRED ± 0.5 mm from photos |
| Layers | 4 | ASSUMED |
| Finished thickness | 1.6 mm ± 10 % | ASSUMED |
| Material | FR-4, Tg ≥ 150 °C, lead-free reflow compatible | ASSUMED |
| Outer copper | 35 µm finished (18 µm base + plating) | ASSUMED |
| Inner copper | 35 µm | ASSUMED |
| Surface finish | ENIG (flat pads needed for the 0.4 mm-pitch WLCSP and the LGA module) | ASSUMED |
| Solder mask | both sides, LPI; colour free | original colour visible in photos only |
| Silkscreen | white, both sides | — |
| Min. track / gap | 0.15 mm / 0.127 mm | design value |
| Min. via | 0.5 mm pad / 0.25 mm drill, plated through, tented both sides | design value |
| Vias in U3 thermal pads (12 pcs, via-in-pad) | 0.5 / 0.25 mm, **resin-filled and copper-capped (IPC-4761 Type VII)**. The VL53L9CX datasheet (S4 §12.1) asks for tented vias or split pads to avoid solder voids; an open via under paste is not acceptable (audit finding F3) | requirement VERIFIED (S4); filled-and-capped is this project's choice |
| Electrical test | 100 % netlist test against the supplied IPC-D-356 file | requirement |
| Standard | IPC-6012 Class 2, IPC-A-600 Class 2 | ASSUMED |

## Layer build

| # | Layer | Use | Dielectric below |
|---|-------|-----|------------------|
| 1 | F.Cu | Sensor module, MIPI pairs (first section), signals, GND pour | prepreg ≈ 0.21 mm (e.g. 7628), εr ≈ 4.3 |
| 2 | In1.Cu | **Solid ground plane, no tracks** | core ≈ 1.065 mm |
| 3 | In2.Cu | Ground plane; carries a small number of low-speed/power tracks. Kept uncut under the back-side MIPI segments | prepreg ≈ 0.21 mm, εr ≈ 4.3 |
| 4 | B.Cu | All other components, MIPI pairs (second section), signals, GND pour | — |

## Controlled impedance

| Net class | Layers | Geometry | Target | Basis |
|-----------|--------|----------|--------|-------|
| MIPI (MIPI_D0_P/N, MIPI_CLK_P/N) | F.Cu, B.Cu | 0.20 mm track / 0.15 mm gap, edge-coupled microstrip over the adjacent plane | 100 Ω ± 10 % differential | CSI-2 D-PHY nominal; closed-form estimate ≈ 104 Ω for the build above (`06_simulations/computed_numbers.txt`). **Not field-solved.** Fabricator to adjust width/gap for their stackup |

Everything else is uncontrolled.

## Notes to the fabricator

1. Do not add or remove copper (thieving) inside the board outline.
2. The rectangular solder-mask opening on the bottom side under the module (11.3–18.7 × 13.7–16.3 mm, ground copper)
   is intentional: it reproduces the exposed area visible on the original board photo (INFERRED purpose: heat
   spreading / heatsink contact).
3. Mounting holes: 2.2 mm finished, plated, isolated.
4. No logos, date codes or UL marks on copper; a fabricator date code on silkscreen (bottom side) is acceptable.
