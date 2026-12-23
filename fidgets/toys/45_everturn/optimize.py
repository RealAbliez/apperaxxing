"""Everturn: how many tetrahedra, and of what proportions, turn right through their own middle with the smallest hole
left at the tightest moment, and never touch?  Exact kinematics (everturn_kin.py), the real hinge hardware, and the
worst printer the brief allows.  Run: python3 optimize.py   (writes optimum.json)

No-clash rule used below.  Neighbours are mirror images across the upright plane through the hinge they share, so a body
that stays on its own side of both of its mirror planes, all the way round, can never meet a neighbour.  Only the hinge
hardware may cross, and it runs in its own trough."""
import itertools, json, math
from pathlib import Path
import numpy as np
from everturn_kin import hinges

PLAY, END, WALL = 0.25, 0.30, 1.2                   # pin in barrel, a side; barrel to nose, a side; least wall, mm
HOOK, FIT, SLIT = 0.5, 0.10, 0.9                    # the pin's head and barbs over its shank, a side; head in its recess, a side; slit
SINK, FLOOR, NECK = 1.2, 2.4, 4.6                   # nose: recess for the head, wall that the pin hangs in, width of its neck
TRIM = 5.7                                          # the neighbour's tips are cut back this far from the axis, to pass the neck
GROW = 0.10                                         # a tight printer: each surface this far proud
RHO, SKIN, INFILL = 1.27e-3, 1.2, 0.25              # PETG g/mm3, three lines of wall, infill
PULL, YIELD, LAYERS = 60.0, 45.0, 28.0              # a hard two-handed tug on one hinge, N; PETG in the layers and across them, MPa
TURN = np.arange(0, 91, 3.0)                        # degrees; the other three quarters mirror this one


def sizes(n, h, reach, pin_d, seam):
    """Everything the CAD derives from the five numbers, by the same formulas."""
    l = h / math.tan(2 * math.pi / n); tg = l / h; g = math.atan(tg); s = seam / 2 / math.cos(g); hh = pin_d / 2 - 0.3
    bore = pin_d / 2 + PLAY; barrel = bore + 1.65; nose = pin_d / 2 + HOOK + FIT + 1.5; half = reach - SINK - FLOOR - END
    return dict(l=l, tg=tg, g=g, s=s, hh=hh, bore=bore, barrel=barrel, nose=nose, half=half)


def outline(n, h, reach, z):
    """Points on one tetrahedron: x along hinge 0, y along hinge 1, z from one to the other. Body, noses, barrel."""
    l, tg, s, r, b, half = (z[k] for k in ("l", "tg", "s", "nose", "barrel", "half")); P = []
    for t in np.linspace(0, h, 33):
        A, B = (h - t) * tg - s, t * tg - s
        if min(A, B) <= 0: continue
        for u in np.linspace(-1, 1, 9):
            for x, y in ((A, u * B), (-A, u * B), (u * A, B), (u * A, -B)):
                far0, far1 = abs(x) > half, abs(y) > half
                if (far0 and math.hypot(y, t) < TRIM) or (far1 and math.hypot(x, h - t) < TRIM): continue
                P.append((x, y, t))
    body = np.array(P); q = np.radians(np.arange(0, 360, 15)); N = []
    for sy, a in itertools.product((-1, 1), q):                                                   # noses at hinge 1, rims rounded by 1 mm
        for d, rr in ((0, r - 1), (.3, r - .3), (1, r), (SINK + FLOOR, r), (0, 0)):
            y = reach - d; t = max(h + rr * math.sin(a), (y + s) / tg); N.append((rr * math.cos(a), sy * y, t))   # cut off by the tetrahedron's own face
    B0 = np.array([(sx * half, b * math.cos(a), b * math.sin(a)) for sx in (-1, 1) for a in q])
    return body, np.array(N), B0


def score(n, h, reach, pin_d, seam, full=False):
    z = sizes(n, h, reach, pin_d, seam); l, tg, s, hh, bore, barrel, half = (z[k] for k in ("l", "tg", "s", "hh", "bore", "barrel", "half"))
    lip = (l - reach - s) / tg - hh - FIT                                      # wall between the pin's head and the face below it, at the very tip
    prong = (pin_d - SLIT) / 2; arm = FLOOR / 2 + END + 1.5; bend = PULL / 2 * arm / (2 * prong * (2 * hh) ** 2 / 6)
    deep = (h - 4) * tg - s - (half + END); neck = PULL / 2 * 4 / max(deep * NECK ** 2 / 6, 1e-6)                  # nose bent sideways at its neck
    tilt = math.degrees(math.atan(PLAY / max(half, 1e-6)))                     # how far the pin can lean in the barrel
    seat = h / 2 - max(barrel * 1.03 + .3, bore + WALL) - 1.2                  # depth left for the filler's snap stem
    gap = seam - 2 * GROW - 2 * PLAY                                           # faces when shut, tight printer, both hinges pushed to the end of their play
    ok = [lip >= WALL - 1e-9, prong >= WALL, bend <= YIELD / 2, neck <= LAYERS / 2, tilt <= 1.25, seat >= 7.0, gap >= 0.2 - 1e-9, reach < l - s]
    if not all(ok) and not full: return dict(ok=False)
    f = 2 * math.pi / n; n1 = np.array([math.sin(f), -math.cos(f), 0]); body, N, B0 = outline(n, h, reach, z); hole, wide, tall, face, nose = 1e9, 0, 0, 1e9, 1e9
    for a in TURN:
        (p0, u0), (p1, u1) = hinges(a, n, h); R = np.stack([u0, u1, (p1 - p0) / h], 1); W, M, B = body @ R.T + p0, N @ R.T + p0, B0 @ R.T + p0
        face = min(face, 2 * W[:, 1].min(), 2 * (W @ n1).min()); nose = min(nose, 2 * M[:, 1].min(), 2 * (B @ n1).min())
        for q in (W, M, B): r = np.hypot(q[:, 0], q[:, 1]); hole = min(hole, 2 * r.min()); wide = max(wide, 2 * r.max())
        tall = max(tall, 2 * max(np.abs(q[:, 2]).max() for q in (W, M, B)))
    V = (2 * l) ** 2 * h / 6 * (1 - 2 * s / l); S = 4 * l * math.hypot(h, l); mass = n * RHO * ((S * SKIN * 1.7) * (1 - INFILL) + V * INFILL)
    ok += [wide <= 88, mass <= 55, face - 2 * GROW >= 0.5, nose - 2 * GROW >= 0.5]
    return dict(ok=all(ok), share=100 * hole / wide, hole=hole, width=wide, height=tall, mass=mass, face=face, nose=nose, lip=lip, prong=prong, bend=bend, neck=neck, tilt=tilt, seat=seat, half=half, l=l)


def search():
    best, N, F = (1e9, None), 0, 0; seen = set()
    def go(*d):
        nonlocal best, N, F
        d = (d[0],) + tuple(round(float(q), 2) for q in d[1:])
        if d in seen: return
        seen.add(d); s = score(*d); N += 1
        if s["ok"]: F += 1; best = min(best, (s["share"], d))
    even = lambda q: round(q / .05) * .05                                       # reach in steps of 0.05, as drawn
    for n, h, pin, seam in itertools.product((6, 8, 10), np.arange(20, 36.1, 0.5), (3.4, 3.6, 3.8, 4.0), (0.7, 0.9, 1.1, 1.3)):
        for back in np.arange(1.8, 4.9, .15): go(n, h, even(h / math.tan(2 * math.pi / n) - back), pin, seam)
    n, h, reach, pin, seam = best[1]
    for h, reach, pin in itertools.product(np.arange(h - 1, h + 1.01, .1), np.arange(reach - .8, reach + .81, .05), (pin - .1, pin, pin + .1)): go(n, h, even(reach), pin, seam)
    return best[1], N, F


def main():
    d, N, F = search(); s = score(*d, full=True); n, h, reach, pin, seam = d; r2 = lambda q: round(float(q), 2)
    base = (8, 22.0, 15.55, 3.8, 0.9); b = score(*base, full=True)               # eight regular tetrahedra, the usual paper ring, in the same width
    eight = 2 * (seam / 2 / math.cos(math.pi / 4) + pin / 2 - .3 + FIT + WALL)   # least hole eight could leave with the same pin and walls
    out = dict(objective="Hole left in the middle at the tightest moment of the turn, % of the ring's width (minimise)",
        model="Exact closed-ring kinematics of n hinged tetrahedra (every hinge square to the next). Blunted bodies and the real hinge hardware are placed at 31 steps of a quarter turn; each must stay on its own side of the mirror planes it shares with its neighbours. Pin bending, neck bending and lean in the barrel are worked out for a 60 N tug, PETG.",
        variables=[dict(name="Tetrahedra in the ring", param="tetra.part:bodies", range=[6, 10], chosen=n, unit=""), dict(name="Hinge to hinge", param="tetra.part:link", range=[20, 36], chosen=h, unit="mm"),
            dict(name="Middle of hinge to nose tip", param="tetra.part:reach", range=[r2(20 / math.tan(math.pi / 3) - 4.8), 36], chosen=reach, unit="mm"), dict(name="Pin diameter", param="tetra.part:pin_d", range=[3.4, 4.0], chosen=pin, unit="mm"),
            dict(name="Seam between shut faces", param="tetra.part:seam", range=[0.7, 1.3], chosen=seam, unit="mm")],
        constraints=["bodies and noses stay 0.5 mm or more apart on a tight printer (each surface 0.1 proud), through the whole turn", "shut faces still 0.2 mm apart on a tight printer with the hinge play taken up", "widest circle round the ring <= 88 mm", "walls round the pin's ends >= 1.2 mm; each prong of the pin >= 1.2 mm",
            "60 N tug: pin <= 22.5 MPa, nose neck <= 14 MPa across layers", "pin leans <= 1.25 deg in its barrel", "7 mm or more of depth for the filler's snap stem", "mass <= 55 g"],
        candidates=N, feasible=F, unit="% of width", better="lower",
        best=dict(metric=r2(s["share"]), hole_mm=r2(s["hole"]), widest_mm=r2(s["width"]), face_gap_mm=r2(s["face"]), pin_stress_MPa=r2(s["bend"]), neck_stress_MPa=r2(s["neck"]), pin_lean_deg=r2(s["tilt"]), least_hole_with_eight_mm=r2(eight)),
        baseline=dict(what="Eight regular tetrahedra, same hinges", metric=r2(b["share"]), hole_mm=r2(b["hole"]), widest_mm=r2(b["width"])),
        limits="Rigid bodies: hinge play lets the real ring sag by a few tenths, friction is not modelled, and six is also favoured because six square hinges have exactly one way to move while eight are floppy, which the score does not count.")
    (Path(__file__).parent / "optimum.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out["best"]), json.dumps(out["baseline"]), N, F, d); return d, s


if __name__ == "__main__": main()
