#!/bin/sh
# Rebuild the whole KiCad project from tools/design.py and run the checks.
set -e
cd "$(dirname "$0")"
PY=${PY:-/usr/bin/python3}
P=../05_pcb_layout/steval-vl53l9
$PY gen_kicad.py
kicad-cli sch erc --severity-all --format report -o ../03_schematic/ERC_report.rpt $P/steval-vl53l9.kicad_sch
kicad-cli sch export netlist --format kicadsexpr -o ../03_schematic/steval-vl53l9.net $P/steval-vl53l9.kicad_sch
$PY gen_pcb.py
$PY route.py || echo "ROUTING INCOMPLETE"
$PY fab_notes.py
kicad-cli pcb drc --severity-all --schematic-parity --format report -o ../05_pcb_layout/DRC_report.rpt $P/steval-vl53l9.kicad_pcb || true
kicad-cli pcb drc --severity-all --schematic-parity --format json -o ../05_pcb_layout/DRC_report.json $P/steval-vl53l9.kicad_pcb || true
$PY drc_summary.py ../05_pcb_layout/DRC_report.json | tee ../05_pcb_layout/DRC_summary.txt
$PY verify_netlist.py ../03_schematic/steval-vl53l9.net ../09_verification/independent_transcription/netlist.csv $P/steval-vl53l9.kicad_pcb | grep -v "Debug:" | tee ../09_verification/netlist_verification.txt
$PY analyze.py | grep -v "Debug:" > /dev/null
./export_fab.sh > /dev/null
