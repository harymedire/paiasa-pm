#!/usr/bin/env python3
"""Simplified STEP bodies for parts without a KiCad library model (needs cadquery).

Dimensions: VL53L9CX from DS14879 Rev 9 Figures 23/24; TQFN-14 (ZB) from DS40161
PD-2154; WLCSP8 (CT) from DS6638 Rev 38 Table 27. Envelope models only - optical
apertures are indicated, internal detail is not reproduced.
"""
import os
import cadquery as cq
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "05_pcb_layout", "steval-vl53l9", "3dmodels")
os.makedirs(OUT, exist_ok=True)

def save(body_colors, name):
    asm = cq.Assembly()
    for i, (body, col) in enumerate(body_colors):
        asm.add(body, name="%s_%d" % (name, i), color=cq.Color(*col))
    asm.save(os.path.join(OUT, name + ".step"))

# VL53L9CX: substrate 12.60 x 5.90 x 0.41, cap 12.83 x 6.10, total height 4.64
sub = cq.Workplane("XY").box(12.60, 5.90, 0.41, centered=(True, True, False))
cap = cq.Workplane("XY").workplane(offset=0.41).box(12.83, 6.10, 4.64 - 0.41, centered=(True, True, False))
cap = cap.faces(">Z").workplane().center(-4.216, 0).rect(2.6, 2.6).cutBlind(-0.6)          # Rx aperture (SPAD + lens)
cap = cap.faces(">Z").workplane().center(2.95, 0).rect(2.2, 3.4).cutBlind(-0.6)            # Tx aperture (2 VCSEL + lenses)
rx = cq.Workplane("XY").workplane(offset=4.64 - 0.6).center(-4.216, 0).box(2.6, 2.6, 0.15, centered=(True, True, False))
tx = cq.Workplane("XY").workplane(offset=4.64 - 0.6).center(2.95, 0).box(2.2, 3.4, 0.15, centered=(True, True, False))
save([(sub, (0.55, 0.35, 0.1)), (cap, (0.12, 0.12, 0.12)), (rx, (0.5, 0.15, 0.6)), (tx, (0.75, 0.55, 0.15))], "VL53L9CX")

body = cq.Workplane("XY").workplane(offset=0.02).box(3.5, 3.5, 0.83, centered=(True, True, False))
save([(body, (0.15, 0.15, 0.15))], "TQFN-14_ZB_3.5x3.5")
die = cq.Workplane("XY").workplane(offset=0.115).box(1.073, 0.959, 0.2, centered=(True, True, False))
save([(die, (0.25, 0.25, 0.3))], "WLCSP-8_M24C64_CT")
print(sorted(os.listdir(OUT)))
