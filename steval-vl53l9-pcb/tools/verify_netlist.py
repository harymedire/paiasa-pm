#!/usr/bin/env python3
"""Independent netlist check (Agent 10).

Compares, by connectivity only (net names ignored):
  A) the netlist exported by kicad-cli from the reconstructed schematic
  B) a pin-by-pin transcription of the ST schematic PDF made independently
and optionally C) the pad nets of the .kicad_pcb.
Usage: verify_netlist.py <kicad .net> <independent csv> [board.kicad_pcb]
"""
import csv, re, sys

def parse_kicad_net(path):
    t = open(path).read()
    nets = {}
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "([^"]*)"\)(.*?)(?=\(net \(code|\Z)', t, re.S):
        name, body = m.group(1), m.group(2)
        pins = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', body))
        nets[name] = pins
    return nets

def parse_csv(path):
    nets = {}
    for r in csv.DictReader(open(path)):
        nets.setdefault(r["net"].strip(), set()).add((r["ref"].strip(), r["pin"].strip()))
    return nets

def parse_pcb(path):
    import pcbnew
    b = pcbnew.LoadBoard(path)
    nets = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNumber():
                nets.setdefault(p.GetNetname() or "NC", set()).add((fp.GetReference(), p.GetNumber()))
    return nets

# pin-name aliases between the ST drawing and this reconstruction (documented deviations)
ALIAS = {("J1", "23"): ("J1", "MP"), ("J1", "24"): ("J1", "MP")}
ALIAS.update({(("U3", "C%d" % i)): ("U3", "D%d" % i) for i in range(4, 10)})  # ST symbol labels thermal row C4-C9; datasheet D4-D9

def norm(nets, drop_single=True):
    groups = set()
    for name, pins in nets.items():
        pins = frozenset(ALIAS.get(p, p) for p in pins if not p[0].startswith("#"))
        if name.upper() in ("NC",) or name.startswith("unconnected-"):
            continue
        if drop_single and len(pins) < 2:
            continue
        groups.add(pins)
    return groups

def compare(a, b, la, lb):
    ga, gb = norm(a), norm(b)
    ok = True
    for g in sorted(ga - gb, key=sorted):
        ok = False
        print("  only in %s: %s" % (la, " ".join("%s.%s" % p for p in sorted(g))))
    for g in sorted(gb - ga, key=sorted):
        ok = False
        print("  only in %s: %s" % (lb, " ".join("%s.%s" % p for p in sorted(g))))
    print("%s vs %s: %d / %d multi-pin nets -> %s" % (la, lb, len(ga), len(gb), "IDENTICAL CONNECTIVITY" if ok else "MISMATCH"))
    return ok

if __name__ == "__main__":
    k = parse_kicad_net(sys.argv[1]); i = parse_csv(sys.argv[2])
    ok = compare(k, i, "reconstructed-schematic", "independent-transcription")
    if len(sys.argv) > 3:
        ok &= compare(k, parse_pcb(sys.argv[3]), "reconstructed-schematic", "pcb")
    sys.exit(0 if ok else 1)
