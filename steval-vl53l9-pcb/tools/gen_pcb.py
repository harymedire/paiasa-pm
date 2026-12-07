#!/usr/bin/env python3
"""Stage 1 of the PCB build: placement, outline, zones, thermal vias, MIPI pairs.

Output: 05_pcb_layout/steval-vl53l9/steval-vl53l9.kicad_pcb (unrouted except for
the hand-defined differential pairs); tools/route.py completes the routing.
Run with the interpreter that can import pcbnew (KiCad 9).
"""
import math, os, sys
import pcbnew
import design as D
from gen_kicad import PRJ, uid, write_pro

OX, OY = 100.0, 100.0            # board origin offset on the KiCad sheet
PRETTY = os.path.join(PRJ, D.LIB + ".pretty")
PCB = os.path.join(PRJ, D.PROJECT + ".kicad_pcb")
mm = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(mm(x + OX), mm(y + OY))
def netname(n): return "/" + n

def padpos(fp):
    out = {}
    for p in fp.Pads():
        out.setdefault(p.GetNumber(), []).append((pcbnew.ToMM(p.GetPosition().x) - OX, pcbnew.ToMM(p.GetPosition().y) - OY))
    return out

def build():
    b = pcbnew.CreateEmptyBoard()
    b.SetCopperLayerCount(4)
    ds = b.GetDesignSettings()
    ds.SetBoardThickness(mm(1.6))
    nets = {}
    for n in sorted(D.nets()):
        ni = pcbnew.NETINFO_ITEM(b, netname(n))
        b.Add(ni); nets[n] = ni

    # single-pin "unconnected-(...)" nets exactly as eeschema names them (keeps schematic parity clean)
    import re
    unconn = {}
    nettxt = open(os.path.join(PRJ, "..", "..", "03_schematic", D.PROJECT + ".net")).read()
    for m in re.finditer(r'\(net \(code "?\d+"?\) \(name "(unconnected-[^"]*)"\)(.*?)(?=\(net \(code|\Z)', nettxt, re.S):
        ni = pcbnew.NETINFO_ITEM(b, m.group(1)); b.Add(ni)
        for r_, p_ in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)):
            unconn[(r_, p_)] = ni

    fps = {}
    def load(ref):
        c = D.COMP[ref]
        fp = pcbnew.FootprintLoad(PRETTY, c["fp"])
        assert fp is not None, c["fp"]
        fp.SetFPID(pcbnew.LIB_ID(D.LIB, c["fp"]))
        fp.SetReference(ref); fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + uid("sym", ref)))
        if c["dnp"]:
            fp.SetDNP(True)
        if not c.get("bom", True):
            fp.SetExcludedFromBOM(True)
        for p in fp.Pads():
            net = c["pins"].get(p.GetNumber())
            if net:
                p.SetNet(nets[net])
            elif (ref, p.GetNumber()) in unconn:
                p.SetNet(unconn[(ref, p.GetNumber())])
        return fp

    def cost(fp, ref):
        c = D.COMP[ref]; tot = 0.0
        for p in fp.Pads():
            net = c["pins"].get(p.GetNumber())
            if not net or net == "GND":
                continue
            best = None
            for oref, ofp in fps.items():
                if oref == ref:
                    continue
                for q in ofp.Pads():
                    if q.GetNetname() == netname(net):
                        d = math.hypot(p.GetPosition().x - q.GetPosition().x, p.GetPosition().y - q.GetPosition().y)
                        best = d if best is None else min(best, d)
            tot += pcbnew.ToMM(best) if best is not None else 0.0
        return tot

    def place(ref):
        x, y, side, hint = D.PLACE[ref]
        if ref in fps:
            fp = fps[ref]
        else:
            fp = load(ref)
            b.Add(fp)
            fp.SetPosition(V(x, y))
            if side == "B":
                fp.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        best = None
        for rot in (0, 90, 180, 270):
            fp.SetOrientationDegrees(rot)
            fp.SetPosition(V(x, y))
            pp = padpos(fp)
            if isinstance(hint, dict):
                err = sum(math.hypot(pp[k][0][0] - tx, pp[k][0][1] - ty) for k, (tx, ty) in hint.items())
                # anchor on hinted pads: shift so the mean hinted-pad error is zero
                k0 = next(iter(hint))                      # anchor on the first hinted pad
                dx, dy = hint[k0][0] - pp[k0][0][0], hint[k0][1] - pp[k0][0][1]
                err = sum(math.hypot(pp[k][0][0] + dx - tx, pp[k][0][1] + dy - ty) for k, (tx, ty) in hint.items())
                cand = (err, rot, dx, dy)
            else:
                if hint in ("h", "v"):
                    (x1, y1), (x2, y2) = pp["1"][0], pp["2"][0]
                    horiz = abs(x1 - x2) > abs(y1 - y2)
                    if horiz != (hint == "h"):
                        continue
                cand = (cost(fp, ref), rot, 0.0, 0.0)
            if best is None or cand[0] < best[0] - 1e-6:
                best = cand
        fp.SetOrientationDegrees(best[1])
        fp.SetPosition(V(x + best[2], y + best[3]))
        fps[ref] = fp
        return best

    order = [r for r in D.PLACE if isinstance(D.PLACE[r][3], dict)]
    order += [r for r in ("U1", "U2", "U4", "Y1")]
    rest = [r for r in D.PLACE if r not in order]
    log = []
    for r in order + rest:
        log.append((r, place(r)))
    # second pass for the heuristic parts now that everything is on the board
    for r in rest + ["U1", "U2", "U4", "Y1"]:
        log.append((r, place(r)))

    # reference text: small, kept inside courtyard area
    for ref, fp in fps.items():
        t = fp.Reference()
        t.SetTextSize(pcbnew.VECTOR2I(mm(0.5), mm(0.5))); t.SetTextThickness(mm(0.08))
        fp.Value().SetVisible(False)
        # dense board: designators of small passives / test points are on the Fab layer (assembly drawing) only
        if ref[0] in "RC" or ref.startswith("TP"):
            t.SetVisible(False)

    # fiducials, both sides
    for i, (x, y) in enumerate(D.FIDUCIALS):
        for side in "FB":
            fp = pcbnew.FootprintLoad(PRETTY, "Fiducial_1mm_Mask2mm")
            fp.SetFPID(pcbnew.LIB_ID(D.LIB, "Fiducial_1mm_Mask2mm"))
            fp.SetReference("FID%d" % (2 * i + 1 + (side == "B"))); fp.SetValue("Fiducial")
            fp.SetBoardOnly(True)
            fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
            b.Add(fp); fp.SetPosition(V(x, y))
            if side == "B":
                fp.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

    # outline
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(V(0, 0)); s.SetEnd(V(D.BOARD_W, D.BOARD_H)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)

    # ground zones on all four layers
    for layer in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets["GND"])
        o = z.Outline(); o.NewOutline()
        for (x, y) in ((0, 0), (D.BOARD_W, 0), (D.BOARD_W, D.BOARD_H), (0, D.BOARD_H)):
            o.Append(mm(x + OX), mm(y + OY))
        z.SetLocalClearance(mm(0.2)); z.SetMinThickness(mm(0.15))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
        z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetAssignedPriority(0)
        b.Add(z)

    def via(x, y, net, locked=False):
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(mm(0.25))
        v.SetWidth(pcbnew.F_Cu, mm(0.5)); v.SetNet(nets[net]); v.SetLocked(locked)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); b.Add(v)
    def track(pts, net, layer, w, locked=True):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(mm(w))
            t.SetLayer(layer); t.SetNet(nets[net]); t.SetLocked(locked); b.Add(t)

    # thermal vias: one per module thermal pad (via-in-pad, to be filled & capped - see DFM report)
    u3 = padpos(fps["U3"])
    for row in "BD":
        for c in range(4, 10):
            x, y = u3["%s%d" % (row, c)][0]
            via(x, y, "GND")
    # exposed copper window on the back under the module (as on the original, 7.4 x 2.6 mm)
    w = pcbnew.PCB_SHAPE(b); w.SetShape(pcbnew.SHAPE_T_RECT); w.SetStart(V(11.3, 13.7)); w.SetEnd(V(18.7, 16.3))
    w.SetLayer(pcbnew.B_Mask); w.SetWidth(0); w.SetFilled(True); b.Add(w)

    # MIPI CSI-2 differential pairs (0.2 mm / 0.15 mm gap, 0.35 mm pitch), top layer then short bottom stubs
    j1 = padpos(fps["J1"])
    def pair(nN, nP, padN, padP, pinN, pinP, yN, yP):
        (xn0, y0), (xp0, _) = u3[padN][0], u3[padP][0]
        (xN, yJ), (xPj, _) = j1[pinN][0], j1[pinP][0]
        assert xn0 < xp0 and xPj < xN, "pair geometry assumption violated"
        d = 0.35
        # N: west pad -> southern horizontal -> west vertical at xN
        track([(xn0, y0), (xn0, yN - d), (xn0 + d, yN), (xN - d, yN), (xN, yN + d), (xN, 22.0)], nN, pcbnew.F_Cu, 0.2)
        via(xN, 22.0, nN, True)
        track([(xN, 22.0), (xN, yJ)], nN, pcbnew.B_Cu, 0.2)
        # P: east pad -> northern horizontal -> east vertical, diverge, via, bottom jog west to its pin
        xv = xN + 0.65
        track([(xp0, y0), (xp0, yP - d), (xp0 + d, yP), (xN, yP), (xN + d, yP + d), (xN + d, 20.2), (xv, 20.5), (xv, 20.9)],
              nP, pcbnew.F_Cu, 0.2)
        via(xv, 20.9, nP, True)
        track([(xv, 20.9), (xPj + 0.3, 20.9), (xPj, 21.2), (xPj, yJ)], nP, pcbnew.B_Cu, 0.2)
    pair("MIPI_D0_N", "MIPI_D0_P", "A6", "A5", "2", "3", 18.60, 18.25)
    pair("MIPI_CLK_N", "MIPI_CLK_P", "A9", "A8", "8", "9", 19.75, 19.40)

    # silkscreen
    def text(s_, x, y, layer, size=0.8, th=0.12, ang=0):
        t = pcbnew.PCB_TEXT(b); t.SetText(s_); t.SetPosition(V(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(th))
        t.SetTextAngleDegrees(ang)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        b.Add(t); return t
    text("VL53L9CX EVAL - RECONSTRUCTION", 15.0, 2.0, pcbnew.F_SilkS, 0.55)
    text("FOR EVALUATION ONLY\nNOT AN ST PRODUCT", 14.0, 8.3, pcbnew.F_SilkS, 0.75)
    text("PCB4600A-EQ R1", 15.0, 28.4, pcbnew.F_SilkS, 0.8)
    text("LABEL 10x3MM", 3.3, 20.0, pcbnew.F_Fab, 0.7, 0.1, 90)
    lb = pcbnew.PCB_SHAPE(b); lb.SetShape(pcbnew.SHAPE_T_RECT); lb.SetStart(V(0.9, 11.0)); lb.SetEnd(V(3.9, 21.0))
    lb.SetLayer(pcbnew.F_Fab); lb.SetWidth(mm(0.1)); b.Add(lb)
    j2 = padpos(fps["J2"])
    for pin, lab in (("1", "GND"), ("2", "SDA"), ("3", "SCL"), ("4", "APCK"), ("5", "XSHT"), ("6", "INTR"), ("7", "SYNC"), ("8", "3V3")):
        x, y = j2[pin][0]
        text(lab, x, y - 2.1, pcbnew.B_SilkS, 0.6, 0.1)
    text("3V3-IOVDD-1V8", 24.2, 9.9, pcbnew.B_SilkS, 0.5, 0.08)

    pcbnew.SaveBoard(PCB, b)
    write_pro()                                # SaveBoard rewrites the project file with defaults
    return log, fps

if __name__ == "__main__":
    log, fps = build()
    for r, (c, rot, dx, dy) in log:
        if abs(dx) + abs(dy) > 0.02 or r in ("J1", "J2", "J3", "U3"):
            print("%-4s rot %3d  residual %.3f  shift (%.2f, %.2f)" % (r, rot, c, dx, dy))
    print("saved", PCB)
