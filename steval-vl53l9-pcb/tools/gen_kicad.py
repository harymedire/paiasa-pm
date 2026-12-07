#!/usr/bin/env python3
"""Generate the KiCad symbol library, footprint library, schematic and project
file for the STEVAL-VL53L9 reconstruction from tools/design.py.

Run with the system interpreter that can import pcbnew (KiCad 9).
"""
import json, math, os, shutil, sys, uuid
import pcbnew
import design as D

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.normpath(os.path.join(HERE, "..", "05_pcb_layout", D.PROJECT))
STD = "/usr/share/kicad/footprints"
NS = uuid.UUID("6f1d3c5e-53a9-4c1e-9a53-564c35334c39")
def uid(*k): return str(uuid.uuid5(NS, "/".join(str(x) for x in k)))
ROOT = uid("root-sheet")

# =============================================================== symbols =====
# pin: (number, name, electrical type); sides: left list, right list
P, PI, PO, I, O, B = "passive", "power_in", "power_out", "input", "output", "bidirectional"
def two(n1="1", n2="2"): return dict(left=[("1", "~", P)], right=[("2", "~", P)], hw=1.27, pl=2.54, hide=True)

SYMS = {
    "R": dict(two(), ref="R", kind="R"),
    "C": dict(two(), ref="C", kind="C"),
    "TP": dict(left=[("1", "TP", P)], right=[], hw=2.54, pl=2.54, ref="TP"),
    "MH": dict(left=[("1", "PAD", P)], right=[], hw=2.54, pl=2.54, ref="MP"),
    "PWR_FLAG": dict(left=[("1", "pwr", PO)], right=[], hw=2.54, pl=2.54, ref="#FLG", power=True),
    "HDR3": dict(left=[(str(i), str(i), P) for i in range(1, 4)], right=[], hw=2.54, pl=2.54, ref="J"),
    "HDR8": dict(left=[(str(i), str(i), P) for i in range(8, 0, -1)], right=[], hw=2.54, pl=2.54, ref="J"),
    "FPC22": dict(left=[(str(i), str(i), P) for i in range(1, 25)], right=[], hw=2.54, pl=2.54, ref="J"),
    "LDK130": dict(left=[("1", "IN", PI), ("3", "EN", I), ("2", "GND", PI)],
                   right=[("5", "OUT", PO), ("4", "BYP", P)], hw=7.62, pl=2.54, ref="U"),
    "PI4ULS3V204": dict(left=[("1", "VCCA", PI), ("2", "A1", B), ("3", "A2", B), ("4", "A3", B), ("5", "A4", B),
                              ("8", "EN", I), ("6", "NC", P), ("7", "GND", PI)],
                        right=[("14", "VCCB", PI), ("13", "B1", B), ("12", "B2", B), ("11", "B3", B), ("10", "B4", B),
                               ("9", "NC", P), ("15", "EP", P)], hw=7.62, pl=2.54, ref="U"),
    "OSC4": dict(left=[("1", "OE", I), ("2", "GND", PI)], right=[("4", "VDD", PI), ("3", "OUT", O)],
                 hw=7.62, pl=2.54, ref="Y"),
    "M24C64_WLCSP8": dict(left=[("C1", "SCL", I), ("B2", "SDA", B), ("A1", "~{WC}", I)],
                          right=[("A3", "VCC", PI), ("B4", "E0", I), ("A5", "E1", I), ("C5", "E2", I), ("C3", "VSS", PI)],
                          hw=7.62, pl=2.54, ref="U"),
    "VL53L9CX": dict(
        left=[("A5", "DATA_P", O), ("A6", "DATA_N", O), ("A8", "CLK_P", O), ("A9", "CLK_N", O),
              ("A12", "SDA", B), ("A11", "SCL", I), ("D12", "SYNC_IN", B), ("E11", "AP_CLK", I),
              ("B12", "XSHUT", I), ("A10", "INTR", B), ("E12", "RSVD2/ATEST0", P), ("E3", "RSVD1/VHV", P),
              ("E5", "VPP(sch)/VSS(ds)", P)],
        right=[("B1", "VBAT_LDD", PI), ("D1", "VBAT_RX", PI), ("E6", "AVDD", PI), ("E7", "AVDD", PI),
               ("C12", "DVDD", PI), ("E8", "IOVDD", PI)]
              + [(p, "VSS_DRIVER" if p in ("A2", "A3") else ("VSS_THERMAL" if p[1:] in "456789" and p[0] in "BD" else "VSS"), PI)
                 for p in D.GND_U3],
        hw=22.86, pl=2.54, ref="U"),
}

def sym_body(name, s):
    """Return (lib symbol s-expr without lib prefix handling, pin positions)."""
    nL, nR = len(s["left"]), len(s["right"])
    n = max(nL, nR, 1)
    top = 2.54 * math.ceil((n - 1) / 2)
    hw, pl = s["hw"], s["pl"]
    pins, pos = [], {}
    def pin(num, pname, et, x, y, ang):
        hide_n = "(hide yes)" if s.get("hide") else ""
        pins.append('(pin %s line (at %.2f %.2f %d) (length %.2f) (name "%s" (effects (font (size 1.27 1.27)) %s)) '
                    '(number "%s" (effects (font (size 1.27 1.27)) %s)))' % (et, x, y, ang, pl, pname, hide_n, num, hide_n))
        pos.setdefault(num, []).append((x, y))
    for i, (num, pname, et) in enumerate(s["left"]):
        pin(num, pname, et, -(hw + pl), top - 2.54 * i, 0)
    for i, (num, pname, et) in enumerate(s["right"]):
        pin(num, pname, et, hw + pl, top - 2.54 * i, 180)
    bot = top - 2.54 * (n - 1)
    kind = s.get("kind")
    if kind == "R":
        gfx = '(rectangle (start -1.27 0.76) (end 1.27 -0.76) (stroke (width 0.254) (type default)) (fill (type none)))'
    elif kind == "C":
        gfx = ('(polyline (pts (xy -0.4 1.52) (xy -0.4 -1.52)) (stroke (width 0.4) (type default)) (fill (type none)))'
               '(polyline (pts (xy 0.4 1.52) (xy 0.4 -1.52)) (stroke (width 0.4) (type default)) (fill (type none)))'
               '(polyline (pts (xy -1.27 0) (xy -0.4 0)) (stroke (width 0) (type default)) (fill (type none)))'
               '(polyline (pts (xy 1.27 0) (xy 0.4 0)) (stroke (width 0) (type default)) (fill (type none)))')
    else:
        gfx = ('(rectangle (start %.2f %.2f) (end %.2f %.2f) (stroke (width 0.254) (type default)) (fill (type background)))'
               % (-hw, top + 2.54, hw, bot - 2.54))
    power = "(power)" if s.get("power") else ""
    inb = "no" if s.get("power") else "yes"
    hidep = "(hide yes)"
    txt = ('(symbol "%s" %s (pin_names (offset 0.5)) (exclude_from_sim no) (in_bom %s) (on_board %s)\n'
           '  (property "Reference" "%s" (at 0 %.2f 0) (effects (font (size 1.27 1.27))))\n'
           '  (property "Value" "%s" (at 0 %.2f 0) (effects (font (size 1.27 1.27))))\n'
           '  (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) %s))\n'
           '  (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) %s))\n'
           '  (property "Description" "" (at 0 0 0) (effects (font (size 1.27 1.27)) %s))\n'
           '  (symbol "%s_0_1" %s)\n  (symbol "%s_1_1" %s)\n)'
           % ("%s", power, inb, inb, s["ref"], top + 4.5, name, bot - 4.5, hidep, hidep, hidep,
              name, gfx, name, "\n    ".join(pins)))
    return txt, pos, top, bot

SYMTXT, SYMPOS, SYMEXT = {}, {}, {}
for n_, s_ in SYMS.items():
    t, p, top, bot = sym_body(n_, s_)
    SYMTXT[n_], SYMPOS[n_], SYMEXT[n_] = t, p, (top, bot)

def write_symlib():
    with open(os.path.join(PRJ, D.LIB + ".kicad_sym"), "w") as f:
        f.write('(kicad_symbol_lib (version 20231120) (generator "steval_vl53l9_gen") (generator_version "1.0")\n')
        for n in SYMS:
            f.write(SYMTXT[n] % n + "\n")
        f.write(")\n")

# ============================================================ footprints =====
def fp_header(name, descr, attr="smd"):
    return ('(footprint "%s" (version 20240108) (generator "steval_vl53l9_gen") (layer "F.Cu")\n (descr "%s")\n (attr %s)\n'
            % (name, descr, attr))
def fp_text(ref_y, val_y, name):
    return (' (property "Reference" "REF**" (at 0 %.2f 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
            ' (property "Value" "%s" (at 0 %.2f 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
            ' (fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
            % (ref_y, name, val_y))
def rect(x1, y1, x2, y2, layer, w=0.1):
    return ' (fp_rect (start %.4f %.4f) (end %.4f %.4f) (stroke (width %.2f) (type solid)) (fill none) (layer "%s"))\n' % (x1, y1, x2, y2, w, layer)
def line(x1, y1, x2, y2, layer, w=0.12):
    return ' (fp_line (start %.4f %.4f) (end %.4f %.4f) (stroke (width %.2f) (type solid)) (layer "%s"))\n' % (x1, y1, x2, y2, w, layer)
def dot(x, y, r, layer):
    return ' (fp_circle (center %.4f %.4f) (end %.4f %.4f) (stroke (width 0.1) (type solid)) (fill solid) (layer "%s"))\n' % (x, y, x + r, y, layer)
def smd(num, x, y, w, h, shape="rect", extra=""):
    rr = ' (roundrect_rratio 0.15)' if shape == "roundrect" else ""
    return ' (pad "%s" smd %s (at %.4f %.4f) (size %.4f %.4f) (layers "F.Cu" "F.Paste" "F.Mask")%s %s)\n' % (num, shape, x, y, w, h, rr, extra)

def fp_vl53l9cx():
    name = "ST_VL53L9CX_LGA-42_12.6x5.9mm"
    s = fp_header(name, "ST VL53L9CX 3D dToF lidar module, optical LGA, 42 pads, land pattern per DS14879 Rev 9 "
                        "Figure 30 (solder pattern, view through top of module). Module 12.83 x 6.10 x 4.64 mm")
    s += fp_text(-4.3, 4.3, name)
    def colx(c):
        if c == 1: return 5.5525
        if c == 12: return -5.5525
        return 4.275 - (c - 2) * 0.95
    for row, y in (("A", 2.39), ("E", -2.39)):
        for c in range(1, 13):
            w = 1.255 if c in (1, 12) else 0.6
            s += smd("%s%d" % (row, c), colx(c), y, w, 0.88)
    for row, y in (("B", 1.125), ("C", 0.0), ("D", -1.125)):
        for c in (1, 12):
            s += smd("%s%d" % (row, c), colx(c), y, 1.255, 0.6)
    for row, y in (("B", 0.7205), ("D", -0.7045)):       # 0.092 / 0.108 mm offsets from centre line
        for c in range(4, 10):
            s += smd("%s%d" % (row, c), 3.02 - (c - 4) * 1.208, y, 1.008, 1.225)
    s += rect(-6.415, -3.05, 6.415, 3.05, "F.Fab")                 # module outline 12.83 x 6.10
    s += rect(-6.3, -2.95, 6.3, 2.95, "Dwgs.User")                 # substrate 12.60 x 5.90
    s += rect(-6.67, -3.3, 6.67, 3.3, "F.CrtYd", 0.05)
    for sx in (-1, 1):
        s += line(sx * 6.55, -3.18, sx * 6.55, 3.18, "F.SilkS")
    s += dot(6.3, 3.75, 0.25, "F.SilkS")                           # pad A1 marker
    s += dot(5.9, 2.55, 0.2, "F.Fab")
    # optical centres (Rx 4.216 mm left of module centre, Tx 2.950 mm right)
    for cx in (-4.216, 2.95):
        s += line(cx - 0.5, 0, cx + 0.5, 0, "Dwgs.User", 0.05) + line(cx, -0.5, cx, 0.5, "Dwgs.User", 0.05)
    s += ' (model "${KIPRJMOD}/3dmodels/VL53L9CX.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    return name, s

def fp_tqfn14():
    name = "Diodes_TQFN-14_ZB_3.5x3.5mm_P0.5mm"
    s = fp_header(name, "Diodes/Pericom 14-TQFN (ZB14) 3.5x3.5mm, 0.5mm pitch, EP 2.05x2.05mm, per DS40161 Rev 4-2 PD-2154")
    s += fp_text(-2.9, 2.9, name)
    L, Wd, cx = 0.85, 0.25, 1.6
    pads = {1: (-0.75, -cx, "v"), 14: (0.75, -cx, "v"), 7: (-0.75, cx, "v"), 8: (0.75, cx, "v")}
    for i, n in enumerate((2, 3, 4, 5, 6)):
        pads[n] = (-cx, -1.0 + 0.5 * i, "h")
    for i, n in enumerate((13, 12, 11, 10, 9)):
        pads[n] = (cx, -1.0 + 0.5 * i, "h")
    for n in sorted(pads):
        x, y, o = pads[n]
        s += smd(str(n), x, y, L if o == "h" else Wd, Wd if o == "h" else L, "roundrect")
    s += smd("15", 0, 0, 2.05, 2.05)
    s += rect(-1.75, -1.75, 1.75, 1.75, "F.Fab") + rect(-2.18, -2.18, 2.18, 2.18, "F.CrtYd", 0.05)
    s += line(-1.75, -1.75, -1.2, -1.75, "F.Fab") + dot(-1.3, -2.45, 0.15, "F.SilkS")
    for sx in (-1, 1):
        for sy in (-1, 1):
            s += line(sx * 1.86, sy * 1.86, sx * 1.86, sy * 1.4, "F.SilkS") + line(sx * 1.86, sy * 1.86, sx * 1.15, sy * 1.86, "F.SilkS")
    s += ' (model "${KIPRJMOD}/3dmodels/TQFN-14_ZB_3.5x3.5.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    return name, s

def fp_wlcsp8():
    name = "ST_WLCSP-8_M24C64_CT_1.073x0.959mm"
    s = fp_header(name, "ST thin WLCSP8 (CT) 1.073x0.959mm, 0.4mm staggered pitch, per DS6638 Rev 38 Figure 31 / Table 4 (top view)")
    s += fp_text(-1.5, 1.5, name)
    balls = {"A1": (1, 0), "A3": (3, 0), "A5": (5, 0), "B2": (2, 1), "B4": (4, 1), "C1": (1, 2), "C3": (3, 2), "C5": (5, 2)}
    for n, (c, r) in balls.items():
        s += smd(n, (c - 3) * 0.2, (r - 1) * 0.3465, 0.18, 0.18, "circle", "(solder_mask_margin 0.03)")
    s += rect(-0.5365, -0.4795, 0.5365, 0.4795, "F.Fab") + rect(-0.8, -0.75, 0.8, 0.75, "F.CrtYd", 0.05)
    s += dot(-0.95, -0.55, 0.1, "F.SilkS") + dot(-0.4, -0.35, 0.05, "F.Fab")
    s += ' (model "${KIPRJMOD}/3dmodels/WLCSP-8_M24C64_CT.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n)\n'
    return name, s

def fp_mh():
    name = "MountingHole_2.2mm_M2_Pad_D3.6mm"
    s = fp_header(name, "Mounting hole 2.2mm (M2), plated, pad 3.6mm", "exclude_from_pos_files exclude_from_bom")
    s += fp_text(-2.6, 2.6, name)
    s += ' (pad "1" thru_hole circle (at 0 0) (size 3.6 3.6) (drill 2.2) (layers "*.Cu" "*.Mask"))\n'
    s += ' (fp_circle (center 0 0) (end 2.0 0) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))\n)\n'
    return name, s

STD_FPS = {
    "R_0402_1005Metric": "Resistor_SMD", "C_0402_1005Metric": "Capacitor_SMD", "SOT-23-5": "Package_TO_SOT_SMD",
    "Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal": "Connector_FFC-FPC",
    "PinHeader_1x08_P2.54mm_Vertical": "Connector_PinHeader_2.54mm",
    "PinHeader_1x03_P1.27mm_Vertical": "Connector_PinHeader_1.27mm",
    "Oscillator_SMD_ECS_2520MV-xxx-xx-4Pin_2.5x2.0mm": "Oscillator",
    "TestPoint_Pad_D1.0mm": "TestPoint", "Fiducial_1mm_Mask2mm": "Fiducial",
}

def write_fplib():
    pretty = os.path.join(PRJ, D.LIB + ".pretty")
    shutil.rmtree(pretty, ignore_errors=True)
    os.makedirs(pretty)
    for n, lib in STD_FPS.items():
        shutil.copy(os.path.join(STD, lib + ".pretty", n + ".kicad_mod"), pretty)
    # ST numbers the FPC shell tabs 23 and 24; KiCad's stock footprint calls both "MP"
    fpc = os.path.join(pretty, "Hirose_FH12-22S-0.5SH_1x22-1MP_P0.50mm_Horizontal.kicad_mod")
    t = open(fpc).read()
    assert t.count('(pad "MP"') == 2
    t = t.replace('(pad "MP"', '(pad "23"', 1).replace('(pad "MP"', '(pad "24"', 1)
    open(fpc, "w").write(t)
    # test point: courtyard = pad + 0.25 mm (stock footprint uses +0.5 mm, too wide next to the module)
    tp = os.path.join(pretty, "TestPoint_Pad_D1.0mm.kicad_mod")
    t = open(tp).read()
    a = '(center 0 0)\n\t\t(end 1 0)'
    assert t.count(a) == 1
    open(tp, "w").write(t.replace(a, '(center 0 0)\n\t\t(end 0.75 0)'))
    for gen in (fp_vl53l9cx, fp_tqfn14, fp_wlcsp8, fp_mh):
        n, s = gen()
        with open(os.path.join(pretty, n + ".kicad_mod"), "w") as f:
            f.write(s)
        fp = pcbnew.FootprintLoad(pretty, n)          # round-trip through KiCad to normalise format
        assert fp is not None, n
        pcbnew.FootprintSave(pretty, fp)
    with open(os.path.join(PRJ, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "STEVAL-VL53L9 reconstruction footprints"))\n)\n' % (D.LIB, D.LIB))
    with open(os.path.join(PRJ, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "STEVAL-VL53L9 reconstruction symbols"))\n)\n' % (D.LIB, D.LIB))

# ============================================================= schematic =====
SCH_POS = {  # ref -> (x, y) on a 2.54 mm grid, A2 sheet
    "J1": (76.2, 101.6), "J2": (76.2, 190.5), "J3": (76.2, 231.14), "C1": (71.12, 259.08),
    "U5": (185.42, 71.12), "C12": (259.08, 66.04), "C13": (259.08, 73.66), "C14": (259.08, 81.28), "R20": (259.08, 58.42),
    "U6": (185.42, 116.84), "C15": (259.08, 111.76), "C17": (259.08, 119.38), "C19": (259.08, 127.0),
    "U7": (185.42, 162.56), "C16": (259.08, 157.48), "C18": (259.08, 165.1), "C20": (259.08, 172.72),
    "U1": (187.96, 238.76), "R7": (269.24, 226.06), "R8": (269.24, 233.68), "R9": (269.24, 241.3),
    "C2": (269.24, 248.92), "C3": (269.24, 256.54),
    "TP1": (335.28, 226.06), "TP2": (335.28, 233.68), "TP3": (335.28, 241.3), "TP4": (335.28, 248.92),
    "U2": (187.96, 304.8), "C4": (269.24, 297.18), "C5": (269.24, 304.8),
    "TP5": (335.28, 297.18), "TP6": (335.28, 304.8),
    "U3": (439.42, 111.76), "C6": (533.4, 60.96), "C7": (533.4, 68.58), "C8": (533.4, 76.2), "C9": (533.4, 83.82),
    "C10": (533.4, 91.44), "R17": (533.4, 106.68), "R18": (533.4, 114.3), "R23": (533.4, 129.54),
    "Y1": (429.26, 226.06), "C21": (497.84, 220.98), "R24": (497.84, 228.6), "R25": (497.84, 236.22),
    "U4": (429.26, 289.56), "C11": (497.84, 276.86), "R1": (497.84, 284.48), "R2": (497.84, 292.1),
    "R3": (497.84, 299.72), "R4": (497.84, 307.34), "R5": (543.56, 292.1), "R6": (543.56, 299.72), "R10": (543.56, 307.34),
    "MP2": (76.2, 304.8), "MP3": (76.2, 314.96), "MP4": (76.2, 325.12), "MP5": (76.2, 335.28),
}
FLAGS = [("#FLG01", "P3V3", (76.2, 276.86)), ("#FLG02", "GND", (76.2, 284.48)), ("#FLG03", "HOST_IOVDD", (76.2, 292.1))]
TEXTS = [
    (40, 40, 3.0, "CONNECTORS  (ST sch. sheet 2/6)"), (150, 45, 3.0, "POWER SUPPLIES  (ST sch. sheet 3/6) - 3V3 supplied from flex connector / header"),
    (150, 212, 3.0, "LEVEL SHIFTERS  HOST_IOVDD <--> 1.8 V  (ST sch. sheet 4/6)"),
    (390, 45, 3.0, "SENSOR  (ST sch. sheet 5/6)   I2C 7-bit address 0x29"),
    (390, 205, 3.0, "OSCILLATOR - R25 fitted: OE low, oscillator disabled, AP_CLK from host via R23"),
    (390, 262, 3.0, "EEPROM  I2C 7-bit address 0x55 (1010 E2 E1 E0 = 1010 101)"),
    (40, 296, 2.0, "Mounting holes: isolated plated pads (ASSUMED)"),
    (390, 180, 1.6, "U3 pin naming: ST board schematic shows E3=VHV, E5=VPP, E12=ATEST0 (all open);\n"
                    "datasheet DS14879 Rev 9 Table 6 lists E3=RSVD1 (do not connect), E5=VSS, E12=RSVD2 (do not connect).\n"
                    "This reconstruction follows the board schematic and leaves E3, E5 and E12 open.\n"
                    "Thermal pads are B4-B9 and D4-D9 per datasheet (the ST schematic symbol labels the second row C4-C9)."),
    (40, 350, 1.6, "J3: fit jumper Harwin M50-1900005 on 1-2 (HOST_IOVDD = 3V3, default) or 2-3 (HOST_IOVDD = 1V8).\n"
                   "Parts marked DNP are not fitted per ST BOM Rev 2: R1 R3 R5 R10 R17 R18."),
]

def r2(v): return round(v + 1e-9, 2)

def build_sch():
    out = []
    lib_syms = "\n".join(SYMTXT[n] % ("%s:%s" % (D.LIB, n)) for n in SYMS)
    items = []
    used_nc = 0
    def place(ref, symname, x, y, value, props, pins, dnp=False, in_bom=True, on_board=True):
        nonlocal used_nc
        s = SYMS[symname]
        top, bot = SYMEXT[symname]
        hidden = "(hide yes)"
        ptxt = ""
        for k, v in props.items():
            ptxt += '  (property "%s" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27)) %s))\n' % (k, v.replace('"', "'"), x, y, hidden)
        small = symname in ("R", "C")
        ry, vy = (y - 2.3, y + 2.6) if small else (y - top - 4.6, y - bot + 4.6)
        pin_u = "".join('  (pin "%s" (uuid "%s"))\n' % (num, uid(ref, "pin", num, i))
                        for num, pp in SYMPOS[symname].items() for i in range(len(pp)))
        items.append('(symbol (lib_id "%s:%s") (at %.2f %.2f 0) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp %s) (uuid "%s")\n'
                     '  (property "Reference" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27))))\n'
                     '  (property "Value" "%s" (at %.2f %.2f 0) (effects (font (size %s))))\n%s%s'
                     '  (instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n)'
                     % (D.LIB, symname, x, y, "yes" if in_bom else "no", "yes" if on_board else "no", "yes" if dnp else "no",
                        uid("sym", ref), ref, x, ry, value, x, vy,
                        "1.0 1.0" if small else "1.27 1.27", ptxt, pin_u, D.PROJECT, ROOT, ref))
        for num, plist in SYMPOS[symname].items():
            net = pins.get(num, "??")
            for (px, py) in plist:
                ax, ay = r2(x + px), r2(y - py)
                left = px < 0
                if net is None:
                    items.append('(no_connect (at %.2f %.2f) (uuid "%s"))' % (ax, ay, uid("nc", ref, num)))
                    continue
                assert net != "??", (ref, num)
                L = 2.54 * math.ceil((len(net) * 1.3 + 2.0) / 2.54)
                x2 = r2(ax - L) if left else r2(ax + L)
                items.append('(wire (pts (xy %.2f %.2f) (xy %.2f %.2f)) (stroke (width 0) (type default)) (uuid "%s"))'
                             % (ax, ay, x2, ay, uid("w", ref, num)))
                items.append('(label "%s" (at %.2f %.2f %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
                             % (net, x2, ay, 0 if left else 180, "left" if left else "right", uid("l", ref, num)))
    for ref, c in D.COMP.items():
        x, y = SCH_POS[ref]
        props = {"Footprint": "%s:%s" % (D.LIB, c["fp"]), "Datasheet": "", "Description": c["desc"],
                 "MPN": c["mpn"], "Manufacturer": c["mfr"]}
        place(ref, c["sym"], x, y, c["value"], props, c["pins"], dnp=c["dnp"], in_bom=c.get("bom", True))
    for ref, net, (x, y) in FLAGS:
        place(ref, "PWR_FLAG", x, y, "PWR_FLAG", {"Footprint": "", "Datasheet": "", "Description": "ERC power flag"},
              {"1": net}, in_bom=False, on_board=False)
    for i, (x, y, sz, t) in enumerate(TEXTS):
        items.append('(text "%s" (exclude_from_sim no) (at %.2f %.2f 0) (effects (font (size %.1f %.1f)) (justify left bottom)) (uuid "%s"))'
                     % (t.replace("\n", "\\n"), x, y, sz, sz, uid("t", i)))
    sch = ('(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0")\n (uuid "%s")\n (paper "A2")\n'
           ' (title_block (title "STEVAL-VL53L9 reconstruction (PCB4600 Rev A equivalent)") (date "2026-12-07") (rev "R1")\n'
           '  (company "Independent reconstruction - not an STMicroelectronics document")\n'
           '  (comment 1 "Source: ST STEVAL-VL53L9 schematic diagrams Rev 1, BOM Rev 2, DB5805 Rev 2")\n'
           '  (comment 2 "For evaluation / prototype use only. No licence to ST IP is implied."))\n'
           ' (lib_symbols\n%s\n )\n%s\n (sheet_instances (path "/" (page "1")))\n)\n' % (ROOT, lib_syms, "\n".join(items)))
    with open(os.path.join(PRJ, D.PROJECT + ".kicad_sch"), "w") as f:
        f.write(sch)

# =============================================================== project =====
def write_pro():
    classes = [
        dict(name="Default", clearance=0.127, track_width=0.15, via_diameter=0.5, via_drill=0.25,
             microvia_diameter=0.3, microvia_drill=0.1, diff_pair_width=0.2, diff_pair_gap=0.15,
             diff_pair_via_gap=0.25, bus_width=12, wire_width=6, line_style=0,
             pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)"),
        dict(name="Power", clearance=0.127, track_width=0.3, via_diameter=0.5, via_drill=0.25,
             diff_pair_width=0.2, diff_pair_gap=0.15, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)"),
        dict(name="MIPI", clearance=0.127, track_width=0.2, via_diameter=0.5, via_drill=0.25,
             diff_pair_width=0.2, diff_pair_gap=0.15, pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)"),
    ]
    patterns = [dict(netclass=k, pattern="/" + n) for k, v in D.NETCLASS.items() for n in v]
    pro = {
        "board": {"design_settings": {
            "defaults": {"board_outline_line_width": 0.1, "copper_line_width": 0.2, "silk_line_width": 0.12,
                         "silk_text_size_h": 0.8, "silk_text_size_v": 0.8, "silk_text_thickness": 0.12},
            "rules": {"min_clearance": 0.1, "min_track_width": 0.1, "min_via_diameter": 0.45,
                      "min_via_annular_width": 0.1, "min_through_hole_diameter": 0.2, "min_hole_clearance": 0.2,
                      "min_hole_to_hole": 0.25, "min_copper_edge_clearance": 0.2, "min_connection": 0.0,
                      "min_silk_clearance": 0.0, "min_text_height": 0.5, "min_text_thickness": 0.08,
                      "solder_mask_to_copper_clearance": 0.0, "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1,
                      "use_height_for_length_calcs": True},
            "rule_severities": {"lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore",
                                "silk_overlap": "warning", "silk_over_copper": "warning", "silk_edge_clearance": "warning",
                                "text_height": "warning", "text_thickness": "warning"},
            "track_widths": [0.0, 0.15, 0.2, 0.3], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.5, "drill": 0.25}],
            "diff_pair_dimensions": [{"gap": 0.0, "via_gap": 0.0, "width": 0.0}, {"gap": 0.15, "via_gap": 0.25, "width": 0.2}],
        }},
        "erc": {"rule_severities": {"lib_symbol_issues": "ignore", "lib_symbol_mismatch": "ignore",
                                    "footprint_link_issues": "ignore", "endpoint_off_grid": "ignore"}},
        "meta": {"filename": D.PROJECT + ".kicad_pro", "version": 1},
        "net_settings": {"classes": classes, "meta": {"version": 3}, "net_colors": None,
                         "netclass_assignments": None, "netclass_patterns": patterns},
        "libraries": {"pinned_footprint_libs": [D.LIB], "pinned_symbol_libs": [D.LIB]},
        "sheets": [[ROOT, "Root"]],
        "text_variables": {},
    }
    with open(os.path.join(PRJ, D.PROJECT + ".kicad_pro"), "w") as f:
        json.dump(pro, f, indent=2)

if __name__ == "__main__":
    os.makedirs(PRJ, exist_ok=True)
    write_symlib(); write_fplib(); build_sch(); write_pro()
    print("generated in", PRJ)
