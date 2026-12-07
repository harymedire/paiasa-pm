#!/bin/bash
# Manufacturing outputs from the routed board (run after build.sh).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PCB="$ROOT/05_pcb_layout/steval-vl53l9/steval-vl53l9.kicad_pcb"
M="$ROOT/08_manufacturing"
rm -rf "$M/gerber" "$M/drill" "$M/assembly" "$M/drawings"
mkdir -p "$M/gerber" "$M/drill" "$M/assembly" "$M/drawings" "$ROOT/07_mechanical_3d"
q() { "$@" 2>&1 | grep -v "Debug:" || true; }

LAYERS="F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"
q kicad-cli pcb export gerbers -o "$M/gerber/" --layers "$LAYERS" --subtract-soldermask --use-drill-file-origin "$PCB"
q kicad-cli pcb export drill -o "$M/drill/" --format excellon --excellon-units mm --excellon-separate-th \
    --generate-map --map-format gerberx2 --drill-origin plot "$PCB"
q kicad-cli pcb export pos -o "$M/assembly/pick_and_place.csv" --format csv --units mm --side both \
    --use-drill-file-origin --exclude-dnp "$PCB"
q kicad-cli pcb export ipcd356 -o "$M/gerber/steval-vl53l9.d356" "$PCB"

# drawings
q kicad-cli pcb export pdf -o "$M/drawings/fabrication_drawing.pdf" --layers "Edge.Cuts,User.Drawings,F.Fab" \
    --drill-shape-opt 2 --black-and-white "$PCB"
q kicad-cli pcb export pdf -o "$M/drawings/assembly_top.pdf" --layers "F.Fab,F.SilkS,Edge.Cuts" --black-and-white "$PCB"
q kicad-cli pcb export pdf -o "$M/drawings/assembly_bottom.pdf" --layers "B.Fab,B.SilkS,Edge.Cuts" --mirror --black-and-white "$PCB"
for L in F.Cu In1.Cu In2.Cu B.Cu; do
  q kicad-cli pcb export pdf -o "$M/drawings/copper_${L/./_}.pdf" --layers "$L,Edge.Cuts" "$PCB"
done

# 3D
q kicad-cli pcb export step -o "$ROOT/07_mechanical_3d/steval-vl53l9.step" --subst-models --force --no-dnp "$PCB"
ls -la "$M/gerber" "$M/drill" "$M/assembly" "$M/drawings" "$ROOT/07_mechanical_3d"
