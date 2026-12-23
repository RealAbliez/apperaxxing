"""First terrace: blind arcade, balustrade, floor; great stair and upper flight.   python blender/castles/court_terrace.py -> castles/court_terrace.glb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from court_lib import *  # noqa: F403

T1 = HC['terraces'][1]; Z1 = float(T1['y']); POLY = np.array([(x, -z) for x, z in T1['poly']], float); EDGE = POLY[0][1]; XW, XE = POLY[0][0], POLY[1][0]; Z2 = float(HC['terraces'][2]['y'])
SX, SW = STAIR['x'], STAIR['width']; CH = 1.35; S0, S1 = SX - SW / 2 - CH, SX + SW / 2 + CH
FACE = EDGE - 0.35                                                               # front of the retaining wall
STEP = lambda y0, z0: [(y0 + 0.40, z0), (y0 - 0.035, z0), (y0 - 0.035, z0 - 0.065), (y0 + 0.02, z0 - 0.085), (y0 + 0.02, z0 - 0.215)]


def steps(p, x0, x1, y0, y1, z0, n, rise, flare=0, slab=(1.6, 2.9), plain=False):
    g = p.r; d = (y1 - y0) / n; h = rise / n
    for i in range(n):
        e = 0.42 * max(0, flare - i); a, b = x0 - e, x1 + e; x = a; off = g.uniform(0.4, 1)
        while x < b - 0.05:
            L = g.uniform(*slab) * (off if x == a else 1); L = b - x if b - x - L < 0.9 else L; mid = abs((x + L / 2 - (x0 + x1) / 2) / ((x1 - x0) / 2)); s = g.normal(0, 0.006)
            bar(p, STEP(0, 0), L - 0.008, PAVE, 0.028, 0.03, kit.mat4((x + L / 2, y0 + i * d + g.uniform(-0.012, 0.012), z0 + (i + 1) * h + s), (0, g.normal(0, 0.15), 0)), tint(g, 0.10, (1, 1, 1) if mid < 0.5 else (0.94, 0.93, 0.96)), seg=1, skip=(2, 3), caps=False, ends=(False, False) if plain else (True, True), mid=0 if plain or mid > 0.8 or i > 14 else 1, bow=-0.022, wear=0.35 * ramp(mid, 0.72, 1.0)); x += L
        if e:                                                                     # returns of the wide bottom steps
            for s, xx in ((-1, a), (1, b)): prism(p, ccw([(xx + s * 0.012, y0 + i * d + 0.045), (xx - s * 0.5, y0 + i * d + 0.045), (xx - s * 0.5, y0 + i * d + 1.6), (xx + s * 0.012, y0 + i * d + 1.6)]), z0 - 0.2, z0 + (i + 1) * h - 0.022, PAVE, 0.03, 0.03, tint=tint(g), seg=1)


def urn(p, at, s=1.0, k=0):
    """Fat stone planter on a foot; the earth sits just under the rim."""
    g = p.r; m = kit.mat4(at, (g.normal(0, 0.8), g.normal(0, 0.8), g.uniform(0, 90)), s)
    p.lathe([(0.34, 0.0), (0.36, 0.10), (0.22, 0.20), (0.20, 0.28), (0.34, 0.38), (0.52, 0.58), (0.60, 0.82), (0.66, 0.96), (0.67, 1.06), (0.56, 1.08), (0.52, 0.98)], mat=TRIM, seg=16 if s > 0.9 else 12, bevel=0.0, m=m)
    p.lathe([(0.605, 0.72), (0.635, 0.75), (0.635, 0.83), (0.61, 0.86)], mat=GOLD, seg=16 if s > 0.9 else 12, bevel=0.0, m=m); p.lathe([(0.55, 0.985), (0.3, 1.03), (0.0, 1.06)], mat='moss', seg=12, bevel=0, m=m, tint=(0.72, 0.62, 0.55))
    p.socket(f'SKT_plant_{"topiary" if k % 2 == 0 else "flower"}_{int(g.integers(1e5))}', P.pt(m, (0, 0, 1.03)), scale=1.1 * s)


def arcade(p, x0, x1, lamps=(), wells=()):
    """Retaining wall with blind arches between flat piers."""
    g = p.r; L = x1 - x0; n = int(round(L / 3.75)); w = L / n; surf = lambda D0: (lambda U, V, D: np.c_[U, FACE - D - D0, V]); A = P.arch(w - 1.35, 5.1, 2.1, n=7, z=0.42); H = [P.shift(A, (x0 + w * (i + 0.5), 0)) for i in range(n)]
    wall(p, surf(0), ccw(rect(x0, -0.35, L, 6.7)), [ccw(P.offset(h, 0.05)) for h in H], IVORY, 1.2, (g.uniform(0, 4), 0.35), 0.015, lambda u, v, a, b: 0.10, (0.03, 0.06), 0.03)
    for i in range(n):
        c = x0 + w * (i + 0.5); m = kit.mat4((c, FACE, 0)); hw = w / 2 - 0.5
        wall(p, surf(-0.52), ccw(rect(c - hw, 0.3, 2 * hw, 5.4)), (), IVORY, 1.3, (g.uniform(0, 4), 0.35), 0.015, lambda u, v, a, b: 0.22, (0.03, 0.07), 0.03, (0.93, 0.91, 0.96), wear=lambda V: np.clip(0.55 - V[:, 2] * 0.22 + 0.5 * kit.noise(V * 0.8, 4), 0, 0.8))
        P.reveal(p, A, -0.02, 0.54, m, IVORY); C = P.arch_curve(w - 1.35, 5.1 - 0.42, 2.1, 7, base=0) + [0, 0.42]; P.moulding(p, C, P.HOOD, TRIM, m, s=1.15, bevel=0.0); bar(p, STEP(-0.1, 0), w - 1.3, TRIM, 0.03, 0.03, kit.mat4((c, FACE, 0.52)), tint(g), seg=1)
        P.plate(p, P.offset(P.lobes(0.30, 3, 4, z=4.55 - 0.9), 0.0), thick=0.10, y=0.45, mat=TRIM, bevel=0.03, m=m) if i % 2 else P.emblem(p, m @ kit.mat4((0, 0.42, 3.35)), 0.9, TRIM, thick=0.12, sun=False, detail=1)
    for i in range(n + 1):
        c = x0 + w * i; hw = 0.36 if 0 < i < n else 0.30; c += 0.22 if i == 0 else -0.22 if i == n else 0; m = kit.mat4((c, FACE, 0)); y = 0.30; r_ = lambda a, o: [(-a, -o), (a, -o), (a, 0.05), (-a, 0.05)]
        prism(p, r_(hw + 0.12, y + 0.14), -0.35, 0.62, TRIM, 0.05, 0.08, m=m, tint=tint(g), seg=1, drop=(2,)); z = 0.60
        for k in range(2): h = (5.55 - 0.60) / 2; prism(p, r_(hw + g.uniform(-0.01, 0.015), y + g.uniform(-0.01, 0.015)), z, z + h, IVORY, 0.045, 0.02, m=m, tint=tint(g), seg=1, drop=(2,)); z += h
        prism(p, r_(hw + 0.07, y + 0.08), 5.52, 5.78, TRIM, 0.05, 0.05, bottom=True, m=m, seg=1, drop=(2,)); prism(p, r_(hw + 0.16, y + 0.18), 5.76, 6.06, TRIM, 0.05, 0.06, bottom=True, m=m, seg=1, drop=(2,))
        if i in lamps: P.lantern_bracket(p, m @ kit.mat4((0, -y, 3.9)), 0.8, 0.85, name=f'SKT_light_amber_arc{int(g.integers(1e5))}', radius=6.0, intensity=1.0)
        if i % 3 == 1: p.socket(f'SKT_ivy_root_t{int(g.integers(1e5))}', (c + 0.5, FACE - 0.1, 0.0))
        p.socket(f'SKT_plant_{["fern", "grass", "flower"][i % 3]}_t{int(g.integers(1e5))}', (c + 0.7, FACE - 0.35, 0.0))
    x = x0
    while x < x1 - 0.05:                                                          # cornice in long stones, then the paved edge that carries the balustrade
        l = g.uniform(2.0, 3.2); l = x1 - x if x1 - x - l < 1.2 else l; t = tint(g, 0.06); M = kit.mat4((x + l / 2, FACE, g.uniform(-0.008, 0.008)))
        bar(p, [(0.05, 6.98), (-0.50, 6.98), (-0.58, 6.90), (-0.58, 6.74), (-0.44, 6.62), (-0.40, 6.44), (-0.24, 6.32), (-0.20, 6.10), (0.05, 6.04)], l - 0.014, TRIM, 0.03, 0.035, M, t, seg=1); x += l
    p.collider('COL_TerraceWall', (L, 1.0, 8.2), ((x0 + x1) / 2, EDGE + 0.25, 0))


def rail(p, x0, x1, near):
    """Balustrade on the edge; full detail only where the visitor stands."""
    n = max(1, int(round((x1 - x0) / 5.7))); X = np.linspace(x0, x1, n + 1)
    for a, b in zip(X[:-1], X[1:]):
        c = (a + b) / 2; P.balustrade(p, (a, FACE + 0.02, Z1 - 0.03), (b, FACE + 0.02, Z1 - 0.03), 1.05, 0.36, detail=2 if near[0] < c < near[1] else 1, bay=1.9, ends=(False, False))
    for i, x in enumerate(X):                                                     # heavy posts, some with a planter
        g = p.r; m = kit.mat4((x + (0.3 if i == 0 else -0.3 if i == n else 0), FACE + 0.02, Z1 - 0.05)); sq = lambda w: [(-w, -w), (w, -w), (w, w), (-w, w)]; prism(p, sq(0.36), 0, 1.16, TRIM, 0.06, 0.03, m=m, tint=tint(g, 0.06), seg=1); prism(p, sq(0.46), 1.12, 1.34, TRIM, 0.06, 0.07, bottom=True, m=m, tint=tint(g, 0.05), seg=1)
        if i % 2 == 0 and near[0] - 12 < x < near[1] + 12: urn(p, P.pt(m, (0, 0, 1.33)), 0.62, i // 2)
        else: ball(p, m, 0.27, z=1.32)


VIEW = (-20.2, -9.2)                                                              # the low place in the balustrade where people sit and look over the courtyard

def seat(p, x0, x1):
    """A broad, low wall to sit on, worn by centuries of doing just that."""
    g = p.r; x = x0 + 0.3; y = FACE + 0.02; b = x1 - 0.3; i = 0
    while x < b - 0.05:
        L = g.uniform(0.95, 1.25); L = b - x if b - x - L < 0.7 else L; prism(p, rect(x + 0.006, y - 0.22, L - 0.012, 0.50), Z1 - 0.05, Z1 + 0.28, IVORY, 0.04, 0.03, tint=tint(g), seg=1); mid = x + L / 2; eye = -18.6 < mid < -12.4
        i += 1; S = carved(L - 0.018, 0.40, 0.225, int(g.integers(1e6)), corner=(g.choice([-1, 1]), g.choice([-1, 1])) if i % 3 == 0 else None, chips=int(i % 3 == 1), crack=i % 4 == 2, voxel=0.016)
        S.carve(p, (TRIM, 'rock_cliff'), 400 if eye else 110, 0.024, kit.mat4((mid, y + 0.03, Z1 + 0.27), (g.normal(0, 0.9), g.normal(0, 0.5), g.normal(0, 0.8))), (tuple(np.array([(0.78, 0.725, 0.71), (0.66, 0.60, 0.575), (0.64, 0.61, 0.70)][i % 3]) * tint(g, 0.05)), (0.62, 0.57, 0.60)), wear=lambda V, N, mid=mid, L=L: np.clip(N[:, 2], 0, 1) * np.clip(0.6 * np.exp(-(L / 2 - np.abs(V[:, 0] - mid)) / 0.07) + 0.05 * kit.noise(V * 1.5, 12), 0, 0.6)); x += L
    p.collider('COL_Seat', (x1 - x0, 0.7, 0.48), ((x0 + x1) / 2, y, Z1))


def ball(p, m, r, mat=TRIM, z=0.0): t = np.linspace(-1.25, math.pi / 2, 6); p.lathe([(r * 0.62, z), (r * 0.62, z + r * 0.12)] + [(max(r * math.cos(a), 0), z + r * 1.05 + r * math.sin(a)) for a in t], mat=mat, seg=16, bevel=0, m=m)


def great(p):
    """The great stair: solid stepped cheeks with planters."""
    g = p.r; n = int(round(STAIR['rise'] / 0.2)); y0, y1 = -STAIR['z0'], -STAIR['z1']; steps(p, SX - SW / 2 - 0.02, SX + SW / 2 + 0.02, y0, y1, STAIR['y'], n, STAIR['rise'], flare=4)
    m0 = 5; Y = np.linspace(y0 + 1.15, EDGE - 0.4, m0 + 1); zs = lambda y: Z1 * np.clip((y - y0) / (y1 - y0), 0, 1)
    for s in (-1, 1):
        x0, x1 = (S0, SX - SW / 2) if s < 0 else (SX + SW / 2, S1); cx = (x0 + x1) / 2
        for i in range(m0):
            a, b = Y[i], Y[i + 1] + (0.5 if i == m0 - 1 else 0.0); top = float(zs(Y[i + 1])) + 0.42 + (0.55 if i == 0 else 0); w = CH / 2 - 0.05
            prism(p, [(cx - w, a + 0.01), (cx + w, a + 0.01), (cx + w, b + 0.06), (cx - w, b + 0.06)], -0.35, top, IVORY, 0.06, 0.04, tint=tint(g, 0.06), seg=2)
            prism(p, [(cx - w - 0.10, a - 0.10), (cx + w + 0.10, a - 0.10), (cx + w + 0.10, a + 0.12), (cx - w - 0.10, a + 0.12)], -0.35, 0.34 + (0 if i == 0 else top - 1.35), TRIM, 0.05, 0.06, tint=tint(g, 0.05), seg=1) if i == 0 else None
            prism(p, [(cx - w - 0.12, a - 0.13), (cx + w + 0.12, a - 0.13), (cx + w + 0.12, b - 0.02), (cx - w - 0.12, b - 0.02)], top - 0.02, top + 0.26, TRIM, 0.06, 0.08, bottom=True, tint=tint(g, 0.05), seg=2)
            if i % 2 == 0: urn(p, (cx, (a + b) / 2 - 0.1, top + 0.25), 1.0 + (0.12 if i == 0 else 0), i // 2)
            p.collider(f'COL_Cheek{i}{s}', (CH, b - a, top + 0.5), (cx, (a + b) / 2, -0.3))
        P.lantern_bracket(p, kit.mat4((cx - s * 0.62, (Y[1] + Y[2]) / 2, 2.3), (0, 0, 90 * -s)), 0.4, 0.55) if False else None
    p.collider_mesh('COL_GreatStair', [(x, y, z) for x in (SX - SW / 2, SX + SW / 2) for y, z in ((y0, 0), (y1, Z1), (y1, -1), (y0, -1))], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)])


def floor(p):
    g = p.r; ground(p, np.array([(XW + 0.4, FACE + 0.1), (S0 + 0.1, FACE + 0.1), (S0 + 0.1, -STAIR['z1'] + 0.02), (S1 - 0.1, -STAIR['z1'] + 0.02), (S1 - 0.1, FACE + 0.1), (XE - 0.3, FACE + 0.1), (XE, -26.6), (SX + 8, -26.4), (SX + 7, -24.8), (SX - 6, -24.8), (SX - 7, -26.4), (XW, -26.6)]), Z1 - 0.06, step=1.6)
    turf = POLY.copy(); turf[0] += [0.5, 0.4]; turf[1] += [-0.5, 0.4]; surf = lambda U, V, D: np.c_[U, V, Z1 - 0.115 + D * 3]; wall(p, surf, ccw(turf), (), 'turf', 3.2, wander=0.010)
    k = -STAIR['z1'] + 0.03; trim = lambda o: o
    for y, w, xa, xb in ((-28.85, 2.05, XW + 0.6, S0 + 0.05), (-28.85, 2.05, S1 - 0.05, XE - 0.6)): path(p, [(xa, y - 0.55), (xb, y - 0.55)], w, across=(0.9, 1.1), course=(1.0, 1.7) if xa < S0 else (1.5, 2.2), ragged=0.0, z=Z1, drop=0)
    path(p, [(XW + 0.8, -27.45), (XE - 0.8, -27.43)], 1.88, across=(0.8, 1.0), course=(1.3, 2.1), ragged=0.03, z=Z1, drop=0.0); path(p, [(S0 + 0.1, -28.62), (S1 - 0.1, -28.72)], 0.60, across=(0.7, 0.8), course=(1.0, 1.8), ragged=0.0, z=Z1, drop=0)
    path(p, [(SX - 6.5, -25.73), (SX + 8, -25.73)], 1.48, across=(0.75, 0.9), course=(0.9, 1.7), ragged=0.10, z=Z1, drop=0.02)
    N_ = [POLY[0], (SX - SW / 2, EDGE), (SX - SW / 2, -STAIR['z1']), (SX + SW / 2, -STAIR['z1']), (SX + SW / 2, EDGE)] + list(POLY[1:]); n = len(N_); p.collider_mesh('COL_Terrace', [(x, y, z) for z in (Z1, Z1 - 1) for x, y in N_], [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)])


def sides(p):
    """Plain retaining walls on the other sides of the terrace."""
    n = len(POLY)
    for i in range(1, n):
        a, b = POLY[i], POLY[(i + 1) % n]; L = np.linalg.norm(b - a); d = (b - a) / L; nn = np.array([d[1], -d[0]]); mid = (a + b) / 2
        if nn @ (mid - POLY.mean(0)) < 0: nn = -nn; a, b, d = b, a, -d
        surf = lambda U, V, D, a=a, d=d, nn=nn: np.c_[a[0] + d[0] * U + nn[0] * D, a[1] + d[1] * U + nn[1] * D, V]; wall(p, surf, rect(0, -0.4, L, Z1 + 0.35), (), IVORY, 3.0, relief=None)
        P.string_course(p, (*(a + nn * 0.02), Z1 - 0.36), (*(b + nn * 0.02), Z1 - 0.36), 0.30, 0.44, step=4.0)


def upper(p):
    """Second flight: a solid block of stone with sloping parapets, and the landing before the portal."""
    g = p.r; x, w = FLIGHT['x'], FLIGHT['width']; y0, y1, z0 = -FLIGHT['z0'], -FLIGHT['z1'], float(FLIGHT['y']); n = int(round(FLIGHT['rise'] / 0.2)); steps(p, x - w / 2, x + w / 2, y0, y1, z0, n, FLIGHT['rise'], flare=2, slab=(2.6, 4.2), plain=True); top = z0 + FLIGHT['rise']; yb = -HC['portal']['pos'][2] + 0.2; LW = 7.5; T = 0.75
    ang = math.degrees(math.atan2(FLIGHT['rise'], y1 - y0)); sl = math.hypot(FLIGHT['rise'], y1 - y0)
    for s in (-1, 1):
        xo, xi = x + s * (w / 2 + T), x + s * w / 2; out = np.array([(y0 - 0.5, z0 - 0.3), (y1, z0 - 0.3), (y1, top + 0.75), (y1 - 0.4, top + 0.75), (y0 - 0.1, z0 + 0.95), (y0 - 0.5, z0 + 0.95)])
        f = (lambda U, V, D, s=s, xo=xo: np.c_[xo + s * D, s * U, V]); q = out * [s, 1]; wall(p, f, ccw(q), (), IVORY, 1.5, (g.uniform(0, 4), 0), relief=lambda u, v, a, b: 0.16)
        f = (lambda U, V, D, s=s, xi=xi: np.c_[xi - s * D, -s * U, V]); q = out * [-s, 1]; wall(p, f, ccw(q), (), IVORY, 1.8, (g.uniform(0, 4), 0))
        k = 7
        for i in range(k):
            L = (sl + 0.1) / k; t = (i + 0.5) / k; bar(p, [(xo * s - x * s + 0.10, -0.02), (xo * s - x * s + 0.10, 0.17), (xo * s - x * s - 0.12, 0.29), (xi * s - x * s + 0.12, 0.29), (xi * s - x * s - 0.10, 0.17), (xi * s - x * s - 0.10, -0.02)], L - 0.014, TRIM, 0.035, 0.05, frame((x, y0 - 0.25 + (y1 - y0) * t, z0 + 0.95 + FLIGHT['rise'] * t), *(np.array([(0, math.cos(math.radians(ang)), math.sin(math.radians(ang))), (-1, 0, 0), (0, -math.sin(math.radians(ang)), math.cos(math.radians(ang)))]) if s < 0 else np.array([(0, -math.cos(math.radians(ang)), -math.sin(math.radians(ang))), (1, 0, 0), (0, -math.sin(math.radians(ang)), math.cos(math.radians(ang)))]))), tint(g, 0.05), seg=1)
        m = kit.mat4((x + s * (w / 2 + T / 2), y0 - 0.5, z0)); sq = lambda a: [(-a, -a), (a, -a), (a, a), (-a, a)]; prism(p, sq(0.62), -0.3, 1.5, TRIM, 0.07, 0.05, m=m, tint=tint(g, 0.05)); prism(p, sq(0.76), 1.46, 1.74, TRIM, 0.07, 0.09, bottom=True, m=m); urn(p, P.pt(m, (0, 0, 1.73)), 1.15, 0)
        # landing: front and side walls, balustrade, lanterns
        a, b = sorted((x + s * (w / 2 + T - 0.02), x + s * LW)); wall(p, lambda U, V, D: np.c_[U, y1 - D, V], rect(a, z0 - 0.3, b - a, top - z0 + 0.25), (), IVORY, 1.6, relief=lambda u, v, c, d: 0.15); xs = x + s * LW; wall(p, lambda U, V, D, s=s: np.c_[xs + s * D, s * U, V], ccw(np.array([(s * y1, z0 - 0.3), (s * yb, z0 - 0.3), (s * yb, top - 0.05), (s * y1, top - 0.05)])), (), IVORY, 1.6, relief=lambda u, v, c, d: 0.15)
        P.string_course(p, (a, y1 + 0.02, top - 0.42), (b, y1 + 0.02, top - 0.42), 0.26, 0.42); P.balustrade(p, (a + 0.3, y1 + 0.2, top - 0.008), (b - 0.02, y1 + 0.2, top), 1.05, 0.34, detail=1); e0, e1 = ((xs - s * 0.2, y1 + 0.52, top + 0.012), (xs - s * 0.2, yb, top + 0.012)); P.balustrade(p, e0, e1, 1.05, 0.34, detail=1)
        p.collider(f'COL_Flight{s}', (T, y1 - y0 + 1, 0.1), (x + s * (w / 2 + T / 2), (y0 + y1) / 2, z0)) if False else None
    m = kit.Part('t', 5); path(p, [(x - LW + 0.1, (y1 + yb) / 2 + 0.05), (x + LW - 0.1, (y1 + yb) / 2 + 0.05)], yb - y1 - 0.12, across=(1.0, 1.3), course=(1.3, 2.0), ragged=0.0, z=top, drop=0); ground(p, rect(x - LW, y1 + 0.05, 2 * LW, yb - y1), top - 0.06, step=2.0)
    for s_ in (-1, 1): xr = x + s_ * (w / 2 + T / 2); p.collider_mesh('COL_FlightRail', [(a, y, z) for a in (xr - T / 2, xr + T / 2) for y, z in ((y0 - 0.5, z0 + 1.1), (y1, top + 1.1), (y1, z0 - 1), (y0 - 0.5, z0 - 1))], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)])
    p.collider_mesh('COL_UpperFlight', [(a, y, z) for a in (x - w / 2, x + w / 2) for y, z in ((y0, z0), (y1, top), (y1, z0 - 1), (y0, z0 - 1))], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3), (7, 6, 5, 4)]); p.collider('COL_Landing', (2 * LW, yb - y1, 1), (x, (y1 + yb) / 2, top - 1))


kit.reset(); W, E, G, F, S, U_ = (kit.Part('CRT_' + n, 30 + i) for i, n in enumerate(('ArcadeWest', 'ArcadeEast', 'GreatStair', 'TerraceFloor', 'TerraceSides', 'UpperFlight')))
arcade(W, XW, S0, lamps=(3, 8)); P.FAR = True; arcade(E, S1, XE, lamps=(1, 6)); P.FAR = False; rail(W, XW + 0.2, VIEW[0], (-30, -19)); rail(W, VIEW[1], S0, (-9, -4)); seat(W, *VIEW); rail(E, S1 - 0.0, XE - 0.2, (0, 0)); great(G); floor(F); sides(S); upper(U_)
_m = moss_up(0.16, 0.0, 8, (1.1, 0.5)); _seat = lambda V: (V[:, 0] > VIEW[0]) & (V[:, 0] < VIEW[1]) & (V[:, 2] > Z1 + 0.22) & (np.abs(V[:, 1] - FACE) < 0.6)      # the seat is polished by those who sit on it: moss only in its joints
for q in (W, E, G, F, S, U_): finish_paint(q, lambda V, N, X: np.where(_seat(V), X, _m(V, N, X))) if q in (W, E, G) else finish_paint(q, moss_up(0.14, 0.0, 9))
gone = cull((W, E, G, F, S, U_), ('sky_hall', 'court_ground'), reach=0.45, share=0.12)
for q in (W, E, G, F, S, U_): q.build()
kit.finish(rays=36, dist=4.0, occluders=[gone]); kit.save('blender/castles/court_terrace.blend'); kit.export('castles/court_terrace.glb')
