#!/usr/bin/env python3
"""Stage 2 of the PCB build: grid maze router (A*) for everything that
gen_pcb.py did not route by hand, ground fan-out vias, zone fill.

Routing layers: F.Cu, B.Cu and - at a cost penalty - In2.Cu.  In1.Cu stays a
solid, uncut ground plane (reference for the MIPI pairs and the sensor);
In2.Cu is a ground plane that may carry a few tracks (kept clear under the
back-side MIPI segments).
The result is checked afterwards by KiCad's own DRC - this router only has to
produce a legal candidate, it is not trusted.
"""
import heapq, math, os, sys
import numpy as np
import pcbnew
import design as D
from gen_kicad import PRJ, write_pro
from gen_pcb import OX, OY, PCB, V, mm, netname

G = 0.05                                   # grid pitch, mm
NX = NY = int(round(D.BOARD_W / G)) + 1
CLR = 0.13                                 # routing clearance (net class 0.127)
W_SIG, W_PWR, VIA_D, VIA_DRILL = 0.15, 0.25, 0.5, 0.25
R = {"sig": W_SIG / 2 + CLR + 0.001, "pwr": W_PWR / 2 + CLR + 0.001, "via": VIA_D / 2 + CLR + 0.001}
EDGE = 0.35
VIA_COST = 45.0
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In2_Cu)
NL = len(LAYERS)
ALL = tuple(range(NL))
LCOST = (1.0, 1.0, 1.6)

def cell(x, y): return int(round(x / G)), int(round(y / G))

class Occ:
    """Per (class, layer) raster: 0 free, id>0 one net, -1 several nets."""
    def __init__(self):
        self.a = {(c, l): np.zeros((NY, NX), np.int32) for c in R for l in ALL}
        self.novia = np.zeros((NY, NX), bool)
        for arr in self.a.values():
            e = int(math.ceil(EDGE / G))
            arr[:e, :] = -1; arr[-e:, :] = -1; arr[:, :e] = -1; arr[:, -e:] = -1
    def _mark(self, arr, sl, mask, nid):
        cur = arr[sl]
        new = np.where(cur == 0, nid, np.where(cur == nid, nid, -1))
        arr[sl] = np.where(mask, new, cur)
    def _win(self, x1, y1, x2, y2):
        ix1, iy1 = max(0, int(math.floor(x1 / G))), max(0, int(math.floor(y1 / G)))
        ix2, iy2 = min(NX - 1, int(math.ceil(x2 / G))), min(NY - 1, int(math.ceil(y2 / G)))
        sl = (slice(iy1, iy2 + 1), slice(ix1, ix2 + 1))
        ys, xs = np.mgrid[iy1:iy2 + 1, ix1:ix2 + 1]
        return sl, xs * G, ys * G
    def rect(self, x1, y1, x2, y2, layers, nid):
        for c, r in R.items():
            sl, xs, ys = self._win(x1 - r, y1 - r, x2 + r, y2 + r)
            dx = np.maximum(np.maximum(x1 - xs, xs - x2), 0); dy = np.maximum(np.maximum(y1 - ys, ys - y2), 0)
            m = dx * dx + dy * dy <= r * r
            for l in layers:
                self._mark(self.a[(c, l)], sl, m, nid)
    def seg(self, x1, y1, x2, y2, w, layers, nid):
        for c, r in R.items():
            rr = r + w / 2
            sl, xs, ys = self._win(min(x1, x2) - rr, min(y1, y2) - rr, max(x1, x2) + rr, max(y1, y2) + rr)
            vx, vy = x2 - x1, y2 - y1
            L2 = vx * vx + vy * vy
            t = np.clip(((xs - x1) * vx + (ys - y1) * vy) / L2, 0, 1) if L2 > 0 else np.zeros_like(xs)
            d2 = (xs - (x1 + t * vx)) ** 2 + (ys - (y1 + t * vy)) ** 2
            m = d2 <= rr * rr
            for l in layers:
                self._mark(self.a[(c, l)], sl, m, nid)
    def block_via(self, x1, y1, x2, y2, margin):
        sl, xs, ys = self._win(x1 - margin, y1 - margin, x2 + margin, y2 + margin)
        self.novia[sl] |= (xs >= x1 - margin) & (xs <= x2 + margin) & (ys >= y1 - margin) & (ys <= y2 + margin)

def route_board(strategy=0, save=True, first=(), pre=(), prefan=()):
    import random
    b = pcbnew.LoadBoard(PCB)
    occ = Occ()
    ids = {}
    def nid_of(name):
        if name not in ids:
            ids[name] = len(ids) + 1
        return ids[name]
    pads_by_net = {}
    anon = [100000]
    for fp in b.GetFootprints():
        for p in fp.Pads():
            bb = p.GetBoundingBox()
            x1, y1 = pcbnew.ToMM(bb.GetLeft()) - OX, pcbnew.ToMM(bb.GetTop()) - OY
            x2, y2 = pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY
            layers = [i for i, l in enumerate(LAYERS) if p.IsOnLayer(l)]
            if not layers:
                continue
            nn = p.GetNetname()
            if nn:
                nid = nid_of(nn)
            else:
                anon[0] += 1; nid = anon[0]
            occ.rect(x1, y1, x2, y2, layers, nid)
            tht = p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
            occ.block_via(x1, y1, x2, y2, VIA_D / 2 + (0.2 if tht else 0.05))
            if fp.GetReference().startswith("FID"):
                cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
                occ.rect(cx - 1.0, cy - 1.0, cx + 1.0, cy + 1.0, layers, nid)
            if nn:
                pc = p.GetPosition()
                pads_by_net.setdefault(nn, []).append(dict(ref=fp.GetReference(), num=p.GetNumber(), box=(x1, y1, x2, y2),
                                                           layers=layers, c=(pcbnew.ToMM(pc.x) - OX, pcbnew.ToMM(pc.y) - OY), tht=tht))
    for t in b.GetTracks():
        nid = nid_of(t.GetNetname())
        if t.Type() == pcbnew.PCB_VIA_T:
            x, y = pcbnew.ToMM(t.GetPosition().x) - OX, pcbnew.ToMM(t.GetPosition().y) - OY
            occ.seg(x, y, x, y, VIA_D, ALL, nid)
            occ.block_via(x, y, x, y, VIA_D + 0.13)
        else:
            x1, y1 = pcbnew.ToMM(t.GetStart().x) - OX, pcbnew.ToMM(t.GetStart().y) - OY
            x2, y2 = pcbnew.ToMM(t.GetEnd().x) - OX, pcbnew.ToMM(t.GetEnd().y) - OY
            occ.seg(x1, y1, x2, y2, pcbnew.ToMM(t.GetWidth()), [LAYERS.index(t.GetLayer())], nid)
            if t.GetLayer() == pcbnew.B_Cu and t.GetNetname().startswith("/MIPI"):
                occ.seg(x1, y1, x2, y2, 0.8, [2], nid)      # keep the In2 reference plane uncut under the pair
    # exposed copper window on the back: no foreign tracks / vias there
    occ.rect(11.3, 13.7, 18.7, 16.3, [1], nid_of(netname("GND")))
    occ.block_via(11.3 - 0.3, 13.7 - 0.3, 18.7 + 0.3, 16.3 + 0.3, 0.0)

    gnd = b.FindNet(netname("GND"))
    new_tracks, new_vias = [], []
    escapes = []                                # indices of TQFN escape stubs in new_tracks
    # straight escape stubs for the 0.5 mm pitch TQFN pins so neighbours cannot wall each other in
    for fp in b.GetFootprints():
        if fp.GetReference() not in ("U1", "U2"):
            continue
        fx, fy = pcbnew.ToMM(fp.GetPosition().x) - OX, pcbnew.ToMM(fp.GetPosition().y) - OY
        for p in fp.Pads():
            if not p.GetNetname() or p.GetNumber() == "15":
                continue
            px, py = pcbnew.ToMM(p.GetPosition().x) - OX, pcbnew.ToMM(p.GetPosition().y) - OY
            dx, dy = px - fx, py - fy
            ux, uy = (math.copysign(1, dx), 0) if abs(dx) > abs(dy) else (0, math.copysign(1, dy))
            ex, ey = px + ux * 0.75, py + uy * 0.75
            nid = nid_of(p.GetNetname())
            ok = all(occ.a[("sig", 1)][cell(px + ux * k * G, py + uy * k * G)[::-1]] in (0, nid) for k in range(0, 16))
            if ok:
                escapes.append(len(new_tracks))
                new_tracks.append((px, py, ex, ey, 1, W_SIG, p.GetNet()))
                occ.seg(px, py, ex, ey, W_SIG, [1], nid)

    def pad_cells(pad, layer_filter=None):
        x1, y1, x2, y2 = pad["box"]
        s = 0.02
        cs = []
        for iy in range(int(math.ceil((y1 + s) / G)), int(math.floor((y2 - s) / G)) + 1):
            for ix in range(int(math.ceil((x1 + s) / G)), int(math.floor((x2 - s) / G)) + 1):
                for l in pad["layers"]:
                    cs.append((l, ix, iy))
        if not cs:
            ix, iy = cell(*pad["c"])
            cs = [(l, ix, iy) for l in pad["layers"]]
        return cs

    def astar(sources, targets, nid, cls, want_via_at_end=False, maxexp=350_000):
        """sources/targets: sets of (layer, ix, iy). Returns list of nodes or None."""
        arr = tuple(occ.a[(cls, l)] for l in ALL)
        avs = tuple(occ.a[("via", l)] for l in ALL)
        def free(l, ix, iy):
            v = arr[l][iy, ix]
            return v == 0 or v == nid
        def via_ok(ix, iy):
            if occ.novia[iy, ix]:
                return False
            return all(a[iy, ix] in (0, nid) for a in avs)
        tset = set(targets)
        if tset and not want_via_at_end:
            tx = sum(t[1] for t in tset) / len(tset); ty = sum(t[2] for t in tset) / len(tset)
            rad = max(max(abs(t[1] - tx), abs(t[2] - ty)) for t in tset)
        def h(ix, iy):
            if not tset or want_via_at_end:
                return 0.0
            dx, dy = abs(ix - tx), abs(iy - ty)
            return max(0.0, max(dx, dy) + 0.414 * min(dx, dy) - 1.5 * rad)
        best = {}
        prev = {}
        pq = []
        for s in sources:
            best[s] = 0.0
            heapq.heappush(pq, (h(s[1], s[2]), 0.0, s))
        exp = 0
        while pq:
            f, g, n = heapq.heappop(pq)
            if g > best.get(n, 1e18):
                continue
            l, ix, iy = n
            if (want_via_at_end and g > 0 and (via_ok(ix, iy) or (l, ix, iy) in tset)) or (not want_via_at_end and n in tset):
                path = [n]
                while n in prev:
                    n = prev[n]; path.append(n)
                return path[::-1]
            exp += 1
            if exp > maxexp:
                return None
            for dx, dy, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
                jx, jy = ix + dx, iy + dy
                if not (0 <= jx < NX and 0 <= jy < NY) or not free(l, jx, jy):
                    continue
                if dx and dy and not (free(l, jx, iy) and free(l, ix, jy)):
                    continue
                m = (l, jx, jy); ng = g + c * LCOST[l]
                if ng < best.get(m, 1e18):
                    best[m] = ng; prev[m] = n
                    heapq.heappush(pq, (ng + h(jx, jy), ng, m))
            if not want_via_at_end and via_ok(ix, iy):
                for l2 in ALL:
                    if l2 == l or not free(l2, ix, iy):
                        continue
                    m = (l2, ix, iy); ng = g + VIA_COST
                    if ng < best.get(m, 1e18):
                        best[m] = ng; prev[m] = n
                        heapq.heappush(pq, (ng + h(ix, iy), ng, m))
        return None

    def commit(path, netinfo, nid, w):
        """Turn a node path into tracks/vias, update occupancy. Returns set of nodes."""
        i = 0
        while i < len(path) - 1:
            l, x0, y0 = path[i]
            if path[i + 1][0] != l:
                x, y = x0 * G, y0 * G
                new_vias.append((x, y, netinfo))
                occ.seg(x, y, x, y, VIA_D, ALL, nid); occ.block_via(x, y, x, y, VIA_D + 0.13)
                i += 1; continue
            j = i + 1
            d = (path[j][1] - x0, path[j][2] - y0)
            while j + 1 < len(path) and path[j + 1][0] == l and (path[j + 1][1] - path[j][1], path[j + 1][2] - path[j][2]) == d:
                j += 1
            x1, y1 = path[j][1] * G, path[j][2] * G
            new_tracks.append((x0 * G, y0 * G, x1, y1, l, w, netinfo))
            occ.seg(x0 * G, y0 * G, x1, y1, w, [l], nid)
            i = j
        return set(path)

    def stub(pad, node, netinfo, w):
        l, ix, iy = node
        x, y = ix * G, iy * G
        if abs(x - pad["c"][0]) + abs(y - pad["c"][1]) > 1e-6 and l in pad["layers"]:
            x1, y1, x2, y2 = pad["box"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                new_tracks.append((x, y, pad["c"][0], pad["c"][1], l, min(w, x2 - x1, y2 - y1), netinfo))

    failures = []
    links = {}                                  # (net, ref, num) -> [(partner pad, path cells)]
    power_set = {netname(n) for n in D.NETCLASS["Power"]}
    for (nn, ref, num) in pre:
        pads = pads_by_net[nn]
        p = next(q for q in pads if q["ref"] == ref and q["num"] == num)
        others = [q for q in pads if q is not p]
        nid = nid_of(nn); netinfo = b.FindNet(nn)
        others.sort(key=lambda o: abs(o["c"][0] - p["c"][0]) + abs(o["c"][1] - p["c"][1]))
        path, ww = None, W_SIG
        for o in others[:3]:                    # nearest pads, one at a time (keeps the A* heuristic sharp)
            tcells = pad_cells(o)
            if nn in power_set:
                path, ww = astar(set(pad_cells(p)), tcells, nid, "pwr"), W_PWR
            if path is None:
                path, ww = astar(set(pad_cells(p)), tcells, nid, "sig"), W_SIG
            if path is not None:
                break
        if path is None:
            print("  pre-route failed:", nn, ref, num)
            continue
        q = next(o for o in others if path[-1] in set(pad_cells(o)))
        cells = commit(path, netinfo, nid, ww)
        stub(p, path[0], netinfo, ww); stub(q, path[-1], netinfo, ww)
        links.setdefault((nn, p["ref"], p["num"]), []).append((q, cells))
        links.setdefault((nn, q["ref"], q["num"]), []).append((p, cells))

    def route_net(nn, cls, w):
        pads = pads_by_net[nn]
        netinfo = b.FindNet(nn); nid = nid_of(nn)
        # pads already joined by pre-routed copper (MIPI) are skipped
        if nn.startswith("/MIPI"):
            return
        pads = sorted(pads, key=lambda p: (not p["tht"], -(p["box"][2] - p["box"][0]) * (p["box"][3] - p["box"][1])))
        tree = set(pad_cells(pads[0]))
        todo = pads[1:]
        retried = set()
        def absorb(pad):                        # pull pre-routed partners of `pad` into the tree
            stack = [pad]
            while stack:
                x = stack.pop()
                for (q, cells) in links.pop((nn, x["ref"], x["num"]), []):
                    tree.update(cells); tree.update(pad_cells(q))
                    if any(q is t for t in todo):
                        todo[:] = [t for t in todo if t is not q]
                    stack.append(q)
        absorb(pads[0])
        while todo:
            def dist(p):
                return min(abs(p["c"][0] - n[1] * G) + abs(p["c"][1] - n[2] * G) for n in list(tree)[::max(1, len(tree) // 400)])
            todo.sort(key=dist)
            p = todo.pop(0)
            tcells = pad_cells(p)
            path = astar(tree, tcells, nid, cls)
            if path is None and cls == "pwr":
                path = astar(tree, tcells, nid, "sig"); ww = W_SIG
            else:
                ww = w
            if path is None:
                key = (p["ref"], p["num"])
                if key not in retried and todo:
                    retried.add(key); todo.append(p)       # try again once the tree has grown
                else:
                    failures.append((nn, p["ref"], p["num"]))
                continue
            tree |= commit(path, netinfo, nid, ww)
            stub(p, path[-1], netinfo, ww)
            for q in pads:
                if path[0] in set(pad_cells(q)):
                    stub(q, path[0], netinfo, ww)
            tree |= set(tcells)
            absorb(p)

    # ground fan-out: every SMD ground pad gets a track to a new via or to an existing ground via / THT pad.
    # Pass 1 (before signal routing): only pads that reach a via within 1.5 mm.  Pass 2 (after): the rest.
    gid = nid_of(netname("GND"))
    gnd_pts = set()                             # cells where the planes are already reachable
    for p in pads_by_net[netname("GND")]:
        if p["tht"]:
            ix, iy = cell(*p["c"])
            gnd_pts.update((l, ix, iy) for l in (0, 1))
    def add_gnd_pt(x, y):
        ix, iy = cell(x, y)
        gnd_pts.update((l, ix, iy) for l in (0, 1))
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() == netname("GND"):
            add_gnd_pt(pcbnew.ToMM(t.GetPosition().x) - OX, pcbnew.ToMM(t.GetPosition().y) - OY)
    fanned = set()
    def fanout(maxlen, maxexp, report, only=None):
        missing = []
        for p in pads_by_net[netname("GND")]:
            key = (p["ref"], p["num"])
            if (only is not None and key not in only) or key in fanned or p["tht"] or (p["ref"] == "U3" and p["num"][0] in "BD" and p["num"][1:] in "456789"):
                continue
            path, w = None, W_PWR
            for cls, ww in (("pwr", W_PWR), ("sig", W_SIG)):
                path = astar(set(pad_cells(p)), gnd_pts, gid, cls, want_via_at_end=True, maxexp=maxexp); w = ww
                if path is not None:
                    break
            if path is None or len(path) * G > maxlen:
                missing.append(key)
                if report:
                    print("  no ground fan-out for", p["ref"], p["num"])
                continue
            fanned.add(key)
            commit(path, gnd, gid, w)
            stub(p, path[0], gnd, w)
            l, ix, iy = path[-1]
            x, y = ix * G, iy * G
            if (l, ix, iy) not in gnd_pts:
                new_vias.append((x, y, gnd)); occ.seg(x, y, x, y, VIA_D, ALL, gid); occ.block_via(x, y, x, y, VIA_D + 0.13)
                add_gnd_pt(x, y)
        return missing

    fanout(8.0, 120000, False, set(prefan))   # pads that could not be fanned out on the previous pass go first

    def hpwl(nn):
        xs = [p["c"][0] for p in pads_by_net[nn]]; ys = [p["c"][1] for p in pads_by_net[nn]]
        return (max(xs) - min(xs)) + (max(ys) - min(ys))
    power = [netname(n) for n in D.NETCLASS["Power"] if n != "GND"]
    sig = sorted([n for n in pads_by_net if n not in power and n != netname("GND") and len(pads_by_net[n]) > 1], key=hpwl)
    jobs = [(nn, "sig", W_SIG) for nn in sig] + [(nn, "pwr", W_PWR) for nn in sorted(power, key=hpwl)]
    if strategy == 1:
        jobs = jobs[len(sig):] + jobs[:len(sig)]
    elif strategy >= 2:
        random.Random(strategy).shuffle(jobs)
    jobs.sort(key=lambda j: first.index(j[0]) if j[0] in first else len(first))   # stable: promoted nets first
    for nn, cls, w in jobs:
        route_net(nn, cls, w)

    nofan = fanout(8.0, 120000, True)

    # trim / drop TQFN escape stubs that no route ended on
    for k in escapes:
        px, py, ex, ey, l, w, ni = new_tracks[k]
        far = 0.0
        for m, (x1, y1, x2, y2, l2, w2, ni2) in enumerate(new_tracks):
            if m == k or l2 != l or ni2.GetNetCode() != ni.GetNetCode():
                continue
            for (x, y) in ((x1, y1), (x2, y2)):
                tpar = ((x - px) * (ex - px) + (y - py) * (ey - py)) / 0.75 ** 2
                dperp = abs((x - px) * (ey - py) - (y - py) * (ex - px)) / 0.75
                if dperp < 1e-4 and -1e-6 <= tpar <= 1 + 1e-6:
                    far = max(far, tpar)
        for (x, y, ni2) in new_vias:
            if ni2.GetNetCode() == ni.GetNetCode():
                tpar = ((x - px) * (ex - px) + (y - py) * (ey - py)) / 0.75 ** 2
                dperp = abs((x - px) * (ey - py) - (y - py) * (ex - px)) / 0.75
                if dperp < 1e-4 and -1e-6 <= tpar <= 1 + 1e-6:
                    far = max(far, tpar)
        new_tracks[k] = (px, py, px + (ex - px) * far, py + (ey - py) * far, l, w, ni)

    for (x1, y1, x2, y2, l, w, ni) in new_tracks:
        if abs(x1 - x2) + abs(y1 - y2) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2)); t.SetWidth(mm(w)); t.SetLayer(LAYERS[l]); t.SetNet(ni); b.Add(t)
    for (x, y, ni) in new_vias:
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(mm(VIA_DRILL)); v.SetWidth(pcbnew.F_Cu, mm(VIA_D))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(ni); b.Add(v)
    print("strategy", strategy, "tracks:", len(new_tracks), "vias:", len(new_vias), "gnd pads w/o fan-out via:", len(nofan),
          "FAILED:", failures if failures else "none", flush=True)
    if save:
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pcbnew.SaveBoard(PCB + ".routed", b)
    length = sum(math.hypot(x2 - x1, y2 - y1) for (x1, y1, x2, y2, l, w, ni) in new_tracks)
    return len(failures) + len(nofan), len(new_vias), length, [f[0] for f in failures], failures, nofan

if __name__ == "__main__":
    # rip-up-and-retry at connection level: a pad that could not be reached is pre-routed to its nearest
    # same-net pad (ground pads: fanned out) before everything else on the next pass
    pre, prefan, res = [], [], None
    for it in range(10):
        res = route_board(0, save=True, pre=tuple(pre), prefan=tuple(prefan))
        print("pass", it, "failures:", res[4], "no ground fan-out:", res[5], flush=True)
        if res[0] == 0:
            break
        for f in res[4]:
            if f in pre:
                pre.remove(f)
            pre.insert(0, f)
        prefan += [k for k in res[5] if k not in prefan]
    os.replace(PCB + ".routed", PCB)
    write_pro()
    print("pre-routed connections:", pre, "pre-fanned ground pads:", prefan, "->", res[:3])
    sys.exit(0 if res[0] == 0 else 1)
