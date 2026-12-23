"""The head of a royal castle tower that fell from the island and came to rest in the old rose wall behind the hand.
Built standing (z along the tower, 0 = torn foot), then leaned: `place()` gives the matrix. Used by land_nave.py, which leaves the gap in the wall.
"""
import math, sys
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit, land_kit as lk, parts as pt
from land_kit import bar
FOOT, NECK = np.array([17.6, -58.4, 0.3]), np.array([8.7, -56.4, 20.4]); LEN = float(np.linalg.norm(NECK - FOOT)); R0 = 3.05
IVORY = (0.36, 0.355, 0.36); TRIM = (0.38, 0.37, 0.365); GOLD = (0.66, 0.60, 0.52); DARK = (0.055, 0.065, 0.095)
TAU = 2 * math.pi; wrap = lambda a: (a + math.pi) % TAU - math.pi; rad = lambda z: R0 * (1 + 0.10 * max(0, 1 - z / 5) ** 2)

def place():
    """Local z along the tower; local -y looks south to the main street."""
    z = (NECK - FOOT) / LEN; y = np.array([0.10, 1.0, 0]); y -= z * (y @ z); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)

def tower(p):
    r = p.r; WIN, WZ, WW, WH = -1.50, LEN - 7.6, 1.55, 3.7          # the window looks to the street
    n, ch = 15, 1.0; nz = int(round(LEN / ch)); ch = LEN / nz; f = lambda q, R, z: (R * math.cos(q), R * math.sin(q), z)
    tear = lambda a: 1.6 + 1.3 * math.sin(a * 2 + 0.4) + 0.9 * math.sin(a * 5 + 1.3) + 5.5 * math.exp(-(wrap(a + 1.15) / 0.62) ** 2)      # a wide bite on the street side
    win = lambda a, z: abs(wrap(a - WIN)) * R0 < WW / 2 + 0.36 and WZ - 0.4 < z < WZ + WH - 0.1; there = lambda a, z: z > tear(a) and not win(a, z)
    for j in range(nz):          # level courses, each stone its own tone
        z0, z1 = j * ch, (j + 1) * ch; zm = (z0 + z1) / 2; off = 0.5 * (j % 2) + r.uniform(-0.08, 0.08); band = r.uniform(0.92, 1.06); W = TAU / n
        for i in range(n):
            a, b = (i + off) * W, (i + 1 + off) * W; m = (a + b) / 2
            for s, e in (((a, m), (m, b)) if win(a, zm) != win(b, zm) else ((a, b),)):
                c = (s + e) / 2
                if not there(c, zm): continue
                edge = any(not there(c + da, zm + dz) for da, dz in ((W, 0), (-W, 0), (0, ch), (0, -ch))); big = r.random() < 0.22; t = r.uniform(0.0, 0.07) + (0.10 if big else 0); g = 0.012; zz = z0 + (r.uniform(0, 0.45) * ch if edge and zm < 8 and not there(c, zm - ch) else 0)
                C = [f(s + g, rad(zz) + t, zz), f(e - g, rad(zz) + t, zz), f(e - g, rad(zz) - 0.75, zz), f(s + g, rad(zz) - 0.75, zz), f(s + g, rad(z1) + t, z1 - 0.02), f(e - g, rad(z1) + t, z1 - 0.02), f(e - g, rad(z1) - 0.75, z1 - 0.02), f(s + g, rad(z1) - 0.75, z1 - 0.02)]
                if math.sin(c) > 0.30 and not edge: lk.quadbox(p, C, 'stone_ivory', pt.shade(tuple(np.array(IVORY) * band), r, 0.13), 'kbtlr'); continue      # the far side: plain faces
                pt.hexa(p, C, 'stone_ivory', 0.07, skip='' if edge else 'k', tint=pt.shade(tuple(np.array(IVORY) * band * (1.13 if big else 1)), r, 0.13))
    p.lathe([(rad(0) - 0.8, 0.9), (R0 - 0.8, LEN)][::-1], (0, 0, 0), 'stone_ivory', seg=14, bevel=0, tint=DARK); p.lathe([(0.02, 3.2), (R0 - 0.7, 3.2)], (0, 0, 0), 'wood_plank', seg=14, bevel=0, tint=(0.3, 0.28, 0.3))
    ring = lambda z, h, d, mat, tint, seg=22: p.lathe([(rad(z) - 0.1, z), (rad(z) + d, z + h * 0.18), (rad(z) + d, z + h * 0.82), (rad(z) - 0.1, z + h)], (0, 0, 0), mat, seg=seg, bevel=0.05, tint=tint)
    ring(LEN - 9.6, 0.55, 0.26, 'stone_trim', TRIM); ring(LEN - 2.15, 0.42, 0.22, 'gold_aged', GOLD)
    # ---- the window: stone jambs and arch, the gold moulding is left on one side and over the point
    rr = R0 + 0.12; C = kit.pointed_arch(WW, WW * 0.95, 5); C = np.vstack([[(-WW / 2, -(WH - WW * 0.95))], C, [(WW / 2, -(WH - WW * 0.95))]]); C[:, 1] += WZ + WH - WW * 0.95; on = lambda x, z, d=0.0: np.array(f(WIN + x / rr, rr + d, z))
    p.mesh([on(x, z, -0.42) for x, z in C], [tuple(range(len(C)))], 'glass_window', [((x / WW + 0.5) * 0.999, (z - WZ) / WH) for x, z in C], None, (0.07, 0.11, 0.13), 0.5)
    for i, (s0, s1) in enumerate(zip(C[:-1], C[1:])):
        out = lambda q: q + 0.26 * np.array([np.sign(q[0]) * (1 if i in (0, len(C) - 2) else 0.75), 0 if i in (0, len(C) - 2) else 0.65]); a, b = out(s0), out(s1); k = 3 if i in (0, len(C) - 2) else 1
        for h in range(k): u0, u1 = a + (b - a) * h / k, a + (b - a) * (h + 0.97) / k; bar(p, on(*u0, 0.02), on(*u1, 0.02), 0.56, 0.52, 'stone_trim', TRIM, up=f(WIN, 1, 0), c=0.06)
        if i < len(C) - 3 and i != 1: bar(p, on(*s0, 0.12), on(*s1, 0.12), 0.20, 0.34, 'gold_aged', (0.85, 0.76, 0.64), up=f(WIN, 1, 0), c=0.04)
    bar(p, on(-WW / 2 - 0.6, WZ - 0.12, 0.1), on(WW / 2 + 0.6, WZ - 0.12, 0.1), 0.62, 0.42, 'stone_trim', TRIM, up=f(WIN, 1, 0), c=0.06); bar(p, on(0, WZ, -0.22), on(0, WZ + WH * 0.55, -0.22), 0.16, 0.2, 'stone_trim', TRIM, up=f(WIN, 1, 0))
    # ---- crown: corbels, gallery, a few merlons
    for i in range(15):
        a = i / 15 * TAU
        if i in (4, 9): continue
        pt.box(p, (0.62, 1.0, 1.25), mat='stone_trim', c=0.07, taper=(1, 1.45), tint=pt.shade(TRIM, r), m=kit.mat4(f(a, R0 + 0.30, LEN - 1.55), (0, 0, math.degrees(a) + 90)))
    RC = R0 + 0.98
    for i in range(15):
        a, b = i / 15 * TAU + 0.01, (i + 1) / 15 * TAU - 0.01
        if i in (6, 7): continue                                         # torn out of the gallery
        q = [f(s, R, z) for z in (LEN - 0.32, LEN + 0.62) for s, R in ((a, RC), (b, RC), (b, RC - 1.7), (a, RC - 1.7))]; pt.hexa(p, np.array(q) + r.uniform(-0.03, 0.03, (8, 3)), 'stone_trim', 0.08, tint=pt.shade(TRIM, r))
    # ---- witch's hat of teal slates: high on one side, torn open on the other, dark inside, bare rafters
    H, m, ns, Z0 = 12.5, 13, 18, LEN + 0.55; prof = lambda t: (RC + 0.62) * ((1 - t) ** 1.25 * 0.90 + 0.10 * (1 - t)) + 0.05; tip = lambda t: np.array([-1.0 * t ** 2, -0.3 * t ** 2, 0])
    keep = lambda a, t: t < 0.27 + 0.40 * (0.5 + 0.5 * math.cos(a - 2.75)) ** 1.5 + 0.05 * math.sin(a * 7) and not (abs(wrap(a + 0.75)) < 0.30 and 0.08 < t)
    g = lambda q, R, z, t: np.array(f(q, R, z)) + tip(t)
    for j in range(m):
        t0, t1 = j / m, min((j + 1.15) / m, 1)
        for i in range(ns):
            a, b = (i + 0.5 * (j % 2)) * TAU / ns, (i + 1 + 0.5 * (j % 2)) * TAU / ns
            if not keep((a + b) / 2, (t0 + t1) / 2): continue
            u, d = 0.13 + r.uniform(-0.03, 0.05), r.uniform(-0.12, 0.10); z0 = Z0 + H * t0 - 0.12 + d; V = [g(a, prof(t0) + u, z0, t0), g(b, prof(t0) + u, z0, t0), g(b, prof(t1), Z0 + H * t1, t1), g(a, prof(t1), Z0 + H * t1, t1), g(a, prof(t0) - 0.12, z0, t0), g(b, prof(t0) - 0.12, z0, t0)]
            w0, w1, h = prof(t0) * TAU / ns, prof(t1) * TAU / ns, H / m * 1.15; o = r.uniform(0, 3, 2); UV = [o + (-w0 / 2, 0), o + (w0 / 2, 0), o + (w1 / 2, h), o + (-w1 / 2, h), o + (-w0 / 2, -0.2), o + (w0 / 2, -0.2), o + (w0 / 2, 0), o + (-w0 / 2, 0)]
            p.mesh(V, [(0, 1, 2, 3), (4, 5, 1, 0)], 'slate_teal', UV, [0.9, 0.9, 0, 0, 0, 0], pt.shade((0.27, 0.37, 0.38), r, 0.24), r.random(), 0.0); q = [V[0], V[1], V[2], V[3]]; p.mesh([v - np.array(f((a + b) / 2, 0.14, 0)) for v in q], [(3, 2, 1, 0)], 'wood_plank', [(x[0], x[1]) for x in (UV[3], UV[2], UV[1], UV[0])], None, (0.16, 0.17, 0.22), 0.5)
    p.lathe([(RC + 0.72, Z0 - 0.16), (RC + 0.80, Z0 - 0.02), (RC + 0.72, Z0 + 0.14), (RC + 0.5, Z0 + 0.14)], (0, 0, 0), 'gold_aged', seg=22, bevel=0.0, arc=(20, 290), tint=GOLD)
    p.lathe([(0.02, Z0 + 0.04), (RC - 0.2, Z0 + 0.04)], (0, 0, 0), 'wood_plank', seg=12, bevel=0, tint=(0.22, 0.22, 0.26))
    for a, t in ((-1.45, 0.50), (-0.85, 0.58), (-0.2, 0.44), (2.75, 0.74)): c = np.array(f(a, 1, 0)); bar(p, c * (prof(0.03) - 0.22) + (0, 0, Z0 + 0.3), c * (prof(t) - 0.16) + (0, 0, Z0 + H * t) + tip(t), 0.42, 0.36, up=tuple(c), tint=(0.42, 0.40, 0.42))
    for z, a0, a1 in ((0.30, -1.5, -0.25),): bar(p, np.array(f(a0, prof(z) - 0.3, Z0 + H * z)) + tip(z), np.array(f(a1, prof(z) - 0.3, Z0 + H * z)) + tip(z), 0.2, 0.2, tint=(0.55, 0.5, 0.5))
    # ---- lean it, then moss on everything that looks up
    M = place(); p.deform(lambda V: V @ M.T + FOOT); ax = M[:, 2]
    for i, V in enumerate(p.V):
        q = V - FOOT; o = q - np.outer(q @ ax, ax); up = o[:, 2] / np.maximum(np.linalg.norm(o, axis=1), 0.3); nn = kit.noise(V / 1.9, 7); p.W[i] = np.clip(0.80 * np.clip(up * 1.1 + 0.75 * nn - 0.05, 0, 1) + 0.55 * np.clip(1 - V[:, 2] / 4, 0, 1), 0, 0.75) if p.fm[0] is not None else p.W[i]
    c = FOOT + (NECK - FOOT) * 0.18; p.collider('FallenTower', (6.4, 6.4, 13), tuple(c - (0, 0, 5)), (0, 0, 0))
    for _ in range(12):          # what broke off
        a, d, s = r.uniform(-2.9, 0.4), r.uniform(3.2, 5.6), r.uniform(0.45, 1.15); x, y = FOOT[0] - 0.5 + d * math.cos(a), FOOT[1] + 0.4 + d * 0.75 * math.sin(a)
        p.block((s * 1.4, s, s * 0.8), (x, y, G(x, -y) - 0.12), (*r.uniform(-20, 20, 2), r.uniform(0, 180)), 'stone_ivory', bevel=0.07, jitter=0.06, tint=pt.shade(IVORY, r), single=True, wear=0.4)
    return p

import land_plan as lp
G = lambda x, z: float(lp.level(x, z))
def under(x):
    """Height of the wall that still stands under the tower at x (world), so that the tower rests in a saddle of broken courses."""
    t = (FOOT[0] - x) / (FOOT[0] - NECK[0]); s = abs((NECK - FOOT)[0]) / LEN; return FOOT[2] + t * (NECK - FOOT)[2] - R0 / s + 0.55
