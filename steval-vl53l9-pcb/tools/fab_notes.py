#!/usr/bin/env python3
"""Add fabrication-drawing content (dimensions, notes) on User.Drawings of the routed board.
No copper is touched.  Idempotent: previous User.Drawings items are removed first."""
import pcbnew
from gen_kicad import write_pro
from gen_pcb import OX, OY, PCB, V, mm
import design as D

b = pcbnew.LoadBoard(PCB)
b.GetDesignSettings().SetAuxOrigin(V(0, D.BOARD_W))    # data origin: bottom-left corner (top view)
mh = sorted((pcbnew.ToMM(fp.GetPosition().x) - OX, pcbnew.ToMM(fp.GetPosition().y) - OY)
            for fp in b.GetFootprints() if fp.GetReference().startswith("MP"))
L = pcbnew.Dwgs_User
for d in list(b.GetDrawings()):
    if d.GetLayer() == L:
        b.Remove(d)

def dim(x1, y1, x2, y2, off):
    d = pcbnew.PCB_DIM_ALIGNED(b, pcbnew.PCB_DIM_ALIGNED_T)
    d.SetLayer(L); d.SetStart(V(x1, y1)); d.SetEnd(V(x2, y2)); d.SetHeight(mm(off))
    d.SetUnits(pcbnew.EDA_UNITS_MM); d.SetPrecision(pcbnew.DIM_PRECISION_X_XX)
    d.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); d.SetTextThickness(mm(0.15))
    d.Update(); b.Add(d)

W = D.BOARD_W
dim(0, 0, W, 0, -4.0)
dim(0, 0, 0, W, 4.0)
notes = [
    "PCB4600A-EQ R1  -  FABRICATION DRAWING (view from top side)",
    "1. Outline 30.00 x 30.00 mm +/-0.15. Thickness 1.6 mm +/-10 %. 4 layers, FR-4 Tg>=150.",
    "2. Copper 35 um all layers. Finish ENIG. Solder mask both sides. White legend.",
    "3. Layer order: F.Cu / In1.Cu (GND) / In2.Cu (GND+routing) / B.Cu. See PCB_Stackup_Specification.md.",
    "4. Diff. pairs 0.20/0.15 mm on F.Cu and B.Cu: 100 ohm +/-10 % (fabricator to adjust).",
    "5. Vias 0.5/0.25 mm tented. The 12 vias inside U3 thermal pads: resin filled and capped (IPC-4761 VII).",
    "6. 100 % electrical test to IPC-D-356 netlist. IPC-6012 class 2.",
    "7. Outline and hole positions reconstructed from photographs (+/-0.5 mm vs. original board).",
    "8. No fabricator marks on copper. NOT AN ST PRODUCT.",
    "9. Mounting holes 4 x 2.20 mm plated, pad 3.6 mm, isolated; centres (x right, y down from top-left corner, mm): "
    + ", ".join("(%.2f, %.2f)" % p for p in mh) + ".",
    "10. Origin of Gerber, drill and placement data: bottom-left board corner in top view.",
]
t = pcbnew.PCB_TEXT(b); t.SetText("\n".join(notes)); t.SetLayer(L); t.SetPosition(V(-8.0, W + 6.0))
t.SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9))); t.SetTextThickness(mm(0.12))
t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP)
b.Add(t)
pcbnew.SaveBoard(PCB, b)
write_pro()
print("fab notes added; mounting holes at", [(round(x, 2), round(y, 2)) for x, y in mh])
