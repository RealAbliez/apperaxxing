"""Everturn: which count and proportions let a ring of hinged tetrahedra turn right through itself with the smallest
hole left in the middle, and never touch? Exact kinematics (everturn_kin.py), real blunted bodies with real hinge
barrels, on a tight, a usual and a loose printer. Run: python3 optimize.py  (writes optimum.json)."""
import itertools, json, math
from pathlib import Path
import numpy as np
from everturn_kin import hinges

GAP, WALL, KEY_W, KEY_Z = 0.25, 1.2, 9.0, 4.2        # hinge clearance a side, least wall, butterfly key: full width and half height
RHO, WALLS, INFILL = 1.27e-3, 1.2, 0.25              # PETG g/mm3, skin of three lines, infill
PRINTERS = dict(tight=0.10, usual=0.05, loose=-0.05) # how far each printed surface lands outside its drawing, mm
TURN = np.arange(0, 91, 3.0)                         # the other three quarters are mirror images of this one


def body(n, h, hinge_len, barrel_r, seam, r_mid=3.0):
    """Points on one tetrahedron: (along hinge 0, along hinge 1, from hinge 0 to hinge 1), and the two barrels."""
    L = 2 * h / math.tan(2 * math.pi / n); g = math.atan(L / 2 / h); i = seam / 2 / math.cos(g); pts = []       # L: faces of neighbours meet parallel when shut
    for t in np.linspace(0, h, 25):
        A, B = L / 2 * (1 - t / h) - i, L / 2 * t / h - i; A, B = min(A, hinge_len / 2), min(B, hinge_len / 2)
        if min(A, B) < 0.8: continue
        r = min(r_mid, A - .1, B - .1)
        for sx, sy, q in itertools.product((-1, 1), (-1, 1), np.radians([0, 30, 60, 90])): pts.append((sx * (A - r + r * math.cos(q)), sy * (B - r + r * math.sin(q)), t))
    bar = []
    for sx, q in itertools.product((-1, 1), np.radians(np.arange(0, 360, 20))):                                  # barrel ends, rims rounded by 1 mm
        for d, r in ((0, barrel_r - 1), (0.3, barrel_r - .3), (1, barrel_r), (0, 0)): bar.append((sx * (hinge_len / 2 - d), r * math.cos(q), r * math.sin(q)))
    bar = np.array(bar); return np.array(pts), bar, np.stack([bar[:, 1], bar[:, 0], h + bar[:, 2]], 1), L, i


def score(n, h, hinge_len, pin_d, seam):
    head_d = pin_d + 1.3; barrel_r = round(head_d / 2 + 0.2 + WALL, 2); P, b0, b1, L, i = body(n, h, hinge_len, barrel_r, seam); f = 2 * math.pi / n
    n1 = np.array([math.sin(f), -math.cos(f), 0]); face = tip = 1e9; hole, wide, tall = 1e9, 0, 0
    for a in TURN:
        (p0, u0), (p1, u1) = hinges(a, n, h); R = np.stack([u0, u1, (p1 - p0) / h], 1); W, B0, B1 = P @ R.T + p0, b0 @ R.T + p0, b1 @ R.T + p0
        # mirror planes: a neighbour is this body's reflection, so the gap between them is twice the distance to the plane
        face = min(face, 2 * W[:, 1].min(), 2 * (W @ n1).min()); tip = min(tip, 2 * (B0 @ n1).min(), 2 * B1[:, 1].min())
        for q in (W, B0, B1): r = np.hypot(q[:, 0], q[:, 1]); hole = min(hole, 2 * r.min()); wide = max(wide, 2 * r.max()); tall = max(tall, np.ptp(q[:, 2]))
    t = np.linspace(0, h, 200); A, B = np.clip(np.minimum(L / 2 * (1 - t / h) - i, hinge_len / 2), 0, None), np.clip(np.minimum(L / 2 * t / h - i, hinge_len / 2), 0, None)
    V = np.trapezoid(4 * A * B, t) + 2 * hinge_len / 2 * math.pi * barrel_r ** 2; S = np.trapezoid(4 * (A + B), t) / math.cos(math.atan(L / 2 / h)) + 2 * hinge_len * math.pi * barrel_r
    mass = n * RHO * (S * WALLS * (1 - INFILL) + V * INFILL)
    keywall = (L / 4 * (1 - KEY_Z / (h / 2)) - i - KEY_W / 2) * math.cos(math.atan(L / 2 / h)); knuckle = (hinge_len - 0.9) / 4; slop = math.degrees(math.atan(2 * (2 * GAP + 0.1) / hinge_len))
    grow = PRINTERS["tight"]; ok = [face - 2 * grow >= 0.5, tip - 2 * grow >= 0.5, keywall >= WALL, knuckle >= 7.0, wide <= 88, mass <= 48, (pin_d - 0.9) / 2 >= 1.2, slop <= 2.4, hole > 0]
    return dict(ok=all(ok), fail=ok, share=100 * hole / wide, hole=hole, width=wide, height=tall, face=face, tip=tip, barrel_r=barrel_r, mass=mass, keywall=keywall, knuckle=knuckle, slop=slop, L=L)


def main():
    best, N, F = None, 0, 0
    for n, h, ln, pin, seam in itertools.product((6, 8, 10), np.arange(20, 37, 1.0), np.arange(24, 37, 1.0), (3.0, 3.4, 3.8), (0.7, 0.9, 1.2)):
        s = score(n, h, ln, pin, seam); N += 1
        if s["ok"]: F += 1; best = min(best or (s["share"], (n, h, ln, pin, seam)), (s["share"], (n, h, ln, pin, seam)))
    n, h, ln, pin, seam = best[1]
    for h, ln in itertools.product(np.arange(h - 1, h + 1.01, .25), np.arange(ln - 1, ln + 1.01, .1)):           # finer, round the winner
        s = score(n, h, ln, pin, seam); N += 1
        if s["ok"]: F += 1; best = min(best, (s["share"], (n, h, round(float(ln), 2), pin, seam)))
    return best, N, F


if __name__ == "__main__":
    best, N, F = main(); print(N, F, best); s = score(*best[1]); print(s)
    for d in ((8, 22, 22 * 2 ** .5, 3.4, .9), (6, 30, 30, 3.4, .9), (8, 22, 36, 3.4, .9)): q = score(*d); print(d, {k: (round(v, 2) if not isinstance(v, (list, bool)) else v) for k, v in q.items()})
