#!/usr/bin/env python3
"""Numbers for 06_simulations: extracted from the routed board + closed-form estimates.
These are hand-formula calculations, NOT field-solver or SPICE simulations."""
import math, os, sys
import pcbnew
import design as D
from gen_pcb import PCB, netname

OUT = os.path.join(os.path.dirname(PCB), "..", "..", "06_simulations", "computed_numbers.txt")
b = pcbnew.LoadBoard(PCB)
RHO, T_CU = 1.72e-8, 35e-6            # ohm*m, 1 oz copper (ASSUMED finished thickness)
lines = []
def out(s=""):
    lines.append(s); print(s)

stats = {}
for t in b.GetTracks():
    s = stats.setdefault(t.GetNetname(), dict(len={}, wmin=9, vias=0, r=0.0))
    if t.Type() == pcbnew.PCB_VIA_T:
        s["vias"] += 1
        continue
    L = pcbnew.ToMM(t.GetLength()); w = pcbnew.ToMM(t.GetWidth())
    ln = b.GetLayerName(t.GetLayer())
    s["len"][ln] = s["len"].get(ln, 0) + L
    s["wmin"] = min(s["wmin"], w)
    s["r"] += RHO * (L * 1e-3) / (w * 1e-3 * T_CU)

out("# Extracted from " + os.path.basename(PCB))
out("net, total track length mm (per layer), min width mm, vias, series R if all segments were in series (mOhm, upper bound)")
for n in sorted(stats):
    s = stats[n]
    if n == netname("GND"):
        continue
    out(f"{n:18s} {sum(s['len'].values()):7.2f}  {dict((k, round(v, 2)) for k, v in s['len'].items())}  w>={s['wmin']:.2f}  vias={s['vias']}  R<={s['r'] * 1e3:.0f}")

out()
out("# MIPI pairs")
for pair in ("MIPI_D0", "MIPI_CLK"):
    ln = [sum(stats[netname(pair + x)]["len"].values()) for x in ("_N", "_P")]
    skew_mm = abs(ln[0] - ln[1])
    out(f"{pair}: N {ln[0]:.3f} mm, P {ln[1]:.3f} mm, intra-pair mismatch {skew_mm:.3f} mm = {skew_mm * 6.8:.1f} ps at 6.8 ps/mm (ASSUMED er_eff 4.2)")
d0 = sum(sum(stats[netname('MIPI_D0' + x)]['len'].values()) for x in ('_N', '_P')) / 2
ck = sum(sum(stats[netname('MIPI_CLK' + x)]['len'].values()) for x in ('_N', '_P')) / 2
out(f"data-to-clock length difference {abs(d0 - ck):.2f} mm = {abs(d0 - ck) * 6.8:.0f} ps")

out()
out("# Differential impedance estimate (IPC-2141 microstrip + edge-coupling correction; accuracy about +-10 %)")
h, w, s_, t, er = 0.21, 0.20, 0.15, 0.035, 4.3
z0 = 87 / math.sqrt(er + 1.41) * math.log(5.98 * h / (0.8 * w + t))
zd = 2 * z0 * (1 - 0.48 * math.exp(-0.96 * s_ / h))
out(f"h={h} w={w} s={s_} t={t} er={er} (all ASSUMED): Z0={z0:.1f} ohm, Zdiff={zd:.1f} ohm")

out()
out("# Current capacity, IPC-2221 (10 K rise): I = k * dT^0.44 * A^0.725, k=0.048 outer / 0.024 inner, A in mil^2")
for wmm in (0.15, 0.25):
    A = (wmm / 0.0254) * (35 / 25.4)
    out(f"w={wmm} mm, 35 um: outer {0.048 * 10 ** 0.44 * A ** 0.725:.2f} A, inner {0.024 * 10 ** 0.44 * A ** 0.725:.2f} A")

out()
out("# LDO dissipation, worst case from VL53L9CX datasheet maximum ranging currents; RthJA 160 K/W (LDK130 SOT23-5)")
for name, vo, i in (("U5 2V8", 2.8, 0.040), ("U6 1V8", 1.8, 0.010), ("U7 1V2", 1.2, 0.120)):
    p = (3.3 - vo) * i
    out(f"{name}: ({3.3}-{vo}) V * {i * 1e3:.0f} mA = {p * 1e3:.0f} mW -> +{p * 160:.0f} K (sensor load only)")
out("3V3 input worst case: 250 (VBAT_LDD) + 250 (VBAT_RX) + 40 + 10 + 120 = 670 mA (datasheet maxima, sum)")
open(OUT, "w").write("\n".join(lines) + "\n")
