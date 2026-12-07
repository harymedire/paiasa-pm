# Original vs reconstructed PCB — comparison report

Original: STEVAL-VL53L9, PCB4600 Rev A (ST). Reconstruction: "PCB4600A-EQ R1" (this repository).

**The reconstruction is not identical to the original and is not claimed to be.** It is equivalent at circuit level
(proven by netlist comparison against the published schematic) and approximately equivalent mechanically (photo
evidence only). No physical original was measured and no reconstructed board has been built.

| Aspect | Original | Reconstruction | Equivalence | Evidence |
|--------|----------|----------------|-------------|----------|
| Circuit (nets) | S2, 6 sheets | 58 components, 34 multi-pin nets | **Identical connectivity — VERIFIED** | `09_verification/netlist_verification.txt` (two independent transcriptions + PCB pad nets) |
| Components, values, order codes | S3 | same | **Identical — VERIFIED** (21/21 BOM lines) | `tools/gen_bom.py` cross-check |
| Fitted / not fitted options | S3 | same (R1, R3, R5, R10, R17, R18 not fitted) | Identical — VERIFIED | same |
| Connector pin assignment | S2 | same per pin number | Identical — VERIFIED | netlist |
| Connector physical orientation | photos | reproduced from photos | INFERRED — not proven (R-05) | S1 photos |
| Outline | not published | 30 × 30 mm | INFERRED ± 0.5 mm | S1 photos |
| Mounting holes | not published | 4 × 2.2 mm in corners | position INFERRED ± 0.5 mm, diameter ASSUMED | S1 photos |
| Sensor position | photo | board centre, top side | INFERRED ± 0.3 mm | S1 photos |
| Other component positions | photo | bottom side, as in photo | INFERRED ± 0.5–1 mm | S1 back photo |
| Layer count, stackup, thickness | not published | 4 layers, 1.6 mm | **ASSUMED** | — |
| Copper artwork (tracks, vias, pours) | not published | new, autorouted + hand-placed MIPI pairs | **Different by design** | — |
| MIPI impedance | not published | 100 Ω target, formula estimate | UNKNOWN vs original | `06_simulations` |
| Silkscreen / markings | ST logo, STEVAL name, compliance marks | none of these; "VL53L9CX EVAL - RECONSTRUCTION", "NOT AN ST PRODUCT", "PCB4600A-EQ R1" | **Deliberately different** (licence) | `01_sources/SOURCES.md` |
| Test points | 6 pads visible | 6 pads, approximate positions | INFERRED | photos |
| Solder-mask window on the bottom | visible in photo | reproduced | INFERRED | photo |
| Firmware-visible behaviour | — | expected identical | INFERRED, untested | `Firmware_Compatibility_Report.md` |
| Electrical performance (noise, SI, thermal) | not published | not measured | **UNKNOWN** | — |
| Laser-safety classification | ST module claim (Class 1) | none of its own | **Not equivalent until assessed** (R-01) | S4 |
| Regulatory marks | ST's | none | Not equivalent | — |

## What would be needed to claim "identical"

1. ST's own manufacturing data (open item O-01), or
2. a physical board: dimensional measurement, layer-by-layer imaging (X-ray or destructive delayering), and a
   side-by-side electrical and ranging comparison (tests T-11, T-12).
