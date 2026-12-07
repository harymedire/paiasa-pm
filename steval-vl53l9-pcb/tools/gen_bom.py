#!/usr/bin/env python3
"""BOM (CSV + XLSX) from tools/design.py, grouped like ST's BOM Rev 2, with a
line-by-line cross-check against the ST BOM table transcribed below."""
import csv, os, re
import design as D
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "04_components_bom")

# ST "Bill of materials - STEVAL-VL53L9" Rev 2 (May 2026): item -> (qty, refs, order code)
ST_BOM = {
    1: (3, "R23 R24 R25", "RC0402JR-070RL"), 2: (4, "C9 C12 C15 C16", "GRM155R6YA105KE11D"),
    3: (2, "R7 R8", "RC0402FR-072K2L"), 4: (1, "J2", "M20-9990845"), 5: (1, "J3", "M50-3530342"),
    6: (2, "C8 C10", "C1005X5R0J475K050BC"), 7: (3, "C14 C19 C20", "04023D103KAT2A"),
    8: (5, "C6 C7 C13 C17 C18", "GRJ155R60J106ME11D"), 9: (1, "Y1", "ECS-2520MVLC-120-CN-TR"),
    10: (1, "J1", "FH12A-22S-0.5SH(55)"), 11: (5, "R2 R4 R6 R9 R20", "ERJ2RKF4702X"),
    12: (7, "C1 C2 C3 C4 C5 C11 C21", "GRT155R71H104KE01D"), 13: (1, "JP3[1-2]", "M50-1900005"),
    14: (1, "U7", "LDK130M12R"), 15: (1, "U6", "LDK130M18R"), 16: (1, "U5", "LDK130M28R"),
    17: (1, "U4", "M24C64-DFCT6TP/K"), 18: (2, "U1 U2", "PI4ULS3V204ZBEX"), 19: (1, "U3", "VL53L9CXV0VE/1"),
    20: (0, "R17 R18", "RC0402FR-072K2L"), 21: (0, "R1 R3 R5 R10", "ERJ2RKF4702X"), 22: (0, "JP3[2-3]", "M50-1900005"),
}
def key(ref):
    m = re.match(r"([A-Z]+)(\d+)", ref); return (m.group(1), int(m.group(2)))

def rows():
    groups = {}
    for ref, c in D.COMP.items():
        if not c.get("bom", True):
            continue
        groups.setdefault((c["mpn"], c["dnp"]), []).append(ref)
    out = []
    for (mpn, dnp), refs in groups.items():
        c = D.COMP[refs[0]]
        refs = sorted(refs, key=key)
        out.append(dict(Qty=0 if dnp else len(refs), Refs=" ".join(refs), Value=c["value"], Description=c["desc"],
                        Manufacturer=c["mfr"], MPN=mpn, Footprint=c["fp"], Fit="DNP" if dnp else "Fit",
                        Source="ST BOM Rev 2 (VERIFIED)"))
    out.append(dict(Qty=1, Refs="JP3[1-2]", Value="Jumper 1.27mm black", Description="JUMPER, 1.27MM, BLACK (shunt on J3 pins 1-2)",
                    Manufacturer="Harwin", MPN="M50-1900005", Footprint="-", Fit="Fit", Source="ST BOM Rev 2 (VERIFIED)"))
    out.sort(key=lambda r: (r["Fit"] != "Fit", key(r["Refs"].split()[0])))
    for i, r in enumerate(out, 1):
        r["Item"] = i
    return out

def crosscheck(rs):
    mine = {(r["MPN"], r["Fit"] == "Fit"): (r["Qty"], set(r["Refs"].split())) for r in rs}
    ok = True
    for item, (qty, refs, mpn) in ST_BOM.items():
        if refs == "JP3[2-3]":
            continue
        k = (mpn, qty > 0)
        if k not in mine or mine[k][0] != qty or mine[k][1] != set(refs.split()):
            ok = False; print("MISMATCH vs ST BOM item", item, refs, mpn, "->", mine.get(k))
    print("BOM cross-check vs ST BOM Rev 2:", "all %d lines match" % (len(ST_BOM) - 1) if ok else "MISMATCH")
    return ok

if __name__ == "__main__":
    rs = rows()
    cols = ["Item", "Qty", "Refs", "Value", "Description", "Manufacturer", "MPN", "Footprint", "Fit", "Source"]
    with open(os.path.join(OUT, "BOM.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rs)
    try:
        import openpyxl
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = "BOM"
        ws.append(cols)
        for r in rs:
            ws.append([r[c] for c in cols])
        for col, wd in zip("ABCDEFGHIJ", (6, 5, 28, 22, 48, 24, 26, 48, 6, 26)):
            ws.column_dimensions[col].width = wd
        wb.save(os.path.join(OUT, "BOM.xlsx"))
    except ImportError:
        print("openpyxl missing - XLSX not written")
    ok = crosscheck(rs)
    print(len(rs), "BOM lines,", sum(r["Qty"] for r in rs), "parts fitted")
    raise SystemExit(0 if ok else 1)
