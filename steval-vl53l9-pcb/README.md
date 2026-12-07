# STEVAL-VL53L9 PCB reconstruction ("PCB4600A-EQ R1")

Independent, functionally equivalent reconstruction of ST's STEVAL-VL53L9 evaluation board (VL53L9CX dToF lidar),
built from ST's published schematic, BOM, datasheets and board photos. **Not an ST product, not a copy of ST's layout,
not identical to the original** — see `11_final_release/Original_vs_Reconstructed.md`.

## Status: ENGINEERING REVIEW

Design data are complete and pass the automatic checks, but the independent audit blocks "READY FOR PROTOTYPE" on
three open verifications (FPC connector land pattern/orientation, human layout review, laser-safety decision).
Nothing has been built or tested. Details: `09_verification/Independent_Engineering_Audit_Report.md`.

| Check | Result |
|-------|--------|
| ERC (KiCad 9.0.9) | 0 errors, 0 warnings |
| DRC incl. schematic parity | 0 errors, 0 unconnected, 10 legend warnings |
| Netlist vs independent transcription of the ST schematic | 34/34 nets identical |
| BOM vs ST BOM | 21/21 lines |
| Simulation (SI/PI/thermal/optical) | not run — hand calculations only |
| Hardware test | none |

## Layout

| Directory | Content |
|-----------|---------|
| `01_sources/` | Source list, availability, licence constraints (ST PDFs are not redistributed) |
| `02_reverse_engineering/` | Reverse-engineering report |
| `03_schematic/` | ERC report, netlist, schematic PDF |
| `04_components_bom/` | BOM (CSV, XLSX) |
| `05_pcb_layout/steval-vl53l9/` | **KiCad 9 project**: `.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, symbol library, footprint library, 3D models |
| `05_pcb_layout/` | Stackup specification, DRC report |
| `06_simulations/` | Analysis report and computed numbers |
| `07_mechanical_3d/` | STEP model of the assembly |
| `08_manufacturing/` | Gerber X2, Excellon, IPC-D-356, pick-and-place, drawings, DFM report |
| `09_verification/` | Independent audit report, netlist verification, independent transcription |
| `10_prototype_testing/` | Prototype test plan |
| `11_final_release/` | Firmware compatibility, risk register, comparison report, release index |
| `tools/` | Generators. `tools/design.py` is the single source of truth; `tools/build.sh` rebuilds everything (about 15 min, most of it routing) |

## Rebuilding

Needs KiCad 9 (`kicad-cli`, `pcbnew` Python module), Python 3 with `numpy`, `openpyxl`, `cadquery` (3D bodies only).

    tools/build.sh

Do not hand-edit generated files; change `tools/design.py` and rebuild.

## Safety

The VL53L9CX contains a 940 nm laser. Read the safety section of `10_prototype_testing/Prototype_Test_Plan.md`
before powering any board. Do not increase laser output power; do not add focusing optics.
