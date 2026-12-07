#!/usr/bin/env python3
"""Count KiCad DRC results by type and severity (input: kicad-cli pcb drc --format json)."""
import collections, json, sys
d = json.load(open(sys.argv[1]))
print("KiCad", d.get("kicad_version"), "DRC of", d.get("source"), "at", d.get("date"))
tot = collections.Counter()
for k in ("violations", "unconnected_items", "schematic_parity"):
    c = collections.Counter((v["type"], v["severity"]) for v in d.get(k, []))
    print(f"{k}: {len(d.get(k, []))}")
    for (t, s), n in sorted(c.items()):
        print(f"  {s:8s} {t:28s} {n}"); tot[s] += n
print("TOTAL errors:", tot["error"], " warnings:", tot["warning"])
