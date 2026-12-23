"""Life along the walls: stair to the wall-walk, gardener's lean-to, wall spout, benches, planters, hand-cart.   python blender/castles/court_life.py -> castles/court_life.glb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from court_lib import *  # noqa: F403

W_ = HC['walls']; T2 = 1.7; TOP = 14.0; CLAY = (0.93, 0.60, 0.46); OLD = (1.0, 1.0, 1.0)


def frame_of(a, b): a, b = np.array([a[0], -a[1], 0.0]), np.array([b[0], -b[1], 0.0]); d = b - a; L = float(np.linalg.norm(d)); return kit.mat4(a, (0, 0, math.degrees(math.atan2(d[1], d[0])))), L
MW, LW = frame_of(W_[3]['to'], W_[3]['from']); LW += 1.0                          # same frames as walls.py: x along the wall, +y into the courtyard
ME, LE = frame_of((W_[1]['from'][0] - 1.4, W_[1]['from'][1] + 0.2), W_[1]['to'])
inner = lambda M, x, out=0.0, z=0.0: M @ P.at((x, T2 + out, z), 180)               # a place on the courtyard face, local -Y looks into the courtyard


def ball(p, m, r, mat=TRIM, z=0.0): n = 20 if r > 0.2 else 8; t = np.linspace(-1.25, math.pi / 2, 7 if r > 0.2 else 4); p.lathe([(r * 0.62, z), (r * 0.62, z + r * 0.12)] + [(max(r * math.cos(a), 0), z + r * 1.05 + r * math.sin(a)) for a in t], mat=mat, seg=n, bevel=0, m=m)


def pot(p, m, r=0.28, h=0.36, col=CLAY, kind='flower', n=[0]):
    g = p.r; p.lathe([(r * 0.68, 0), (r * 0.92, h * 0.72), (r * 1.08, h * 0.77), (r * 1.10, h), (r * 0.90, h), (r * 0.88, h * 0.88)], mat=TRIM, seg=9, bevel=0.012, m=m, tint=tuple(np.array(col) * g.uniform(0.88, 1.0))); p.lathe([(r * 0.90, h * 0.90), (0, h * 0.96)], mat='moss', seg=9, bevel=0, m=m, tint=(0.62, 0.50, 0.46))
    if kind: n[0] += 1; p.socket(f'SKT_plant_{kind}_p{n[0]:02d}', P.pt(m, (0, 0, h * 0.93)), scale=r * 2.2)


# ------------------------------------------------------------------ stair to the wall-walk
def wallstair(q):
    p = kit.Part('t', 51); g = p.r; h = TOP / 68; tr = 0.285; x3 = LW - 3.6; x2 = x3 - 34 * tr; x1 = x2 - 2.3; x0 = x1 - 34 * tr; xe = LW - 0.55; yi, yo = T2 + 2.35, T2 + 2.95; H = TOP / 2; up = 1.0
    ST = [(0.40, 0.0), (-0.035, 0.0), (-0.035, -0.065), (0.02, -0.085), (0.02, -0.225)]
    for f, xa, za in ((0, x0, 0.0), (1, x2, H)):
        for i in range(34): bar(p, ST, yi - T2 + 0.35, PAVE, 0.028, 0.03, kit.mat4((xa + i * tr + g.uniform(-0.01, 0.01), (yi + T2 - 0.3) / 2, za + (i + 1) * h + g.normal(0, 0.005))) @ spin(-90), tint(g), seg=1, ends=(False, False), skip=(2, 3), wear=0.12, mid=2 if i < 16 or f else 1, bow=-0.034)
    for a, b, z in ((x1 - 0.02, x2 + 0.05, H), (x3 - 0.02, xe, TOP)):
        n = int(round((b - a) / 0.75)); [flag(p, rect(a + (b - a) * i / n, T2 - 0.2 + w * 1.28, (b - a) / n, 1.28), z, tint(g), 0.1) for i in range(n) for w in (0, 1)]
    line = [(xe, TOP), (x3, TOP), (x2, H), (x1, H), (x0, 0.0), (x0 - 0.35, 0.0)]; o = np.array([(x0 - 0.35, -0.4), (xe, -0.4)] + [(x, z + up) for x, z in line]); dx, ax = (x1 + x2) / 2, x3 - 1.9                     # door under the landing, open arch under the upper flight
    D = P.arch(1.75, 3.1, 1.2, 6); A = P.arch(3.3, 5.6, 2.5, 7); mD, mA = P.at((dx, yo, 0), 180), P.at((ax, yo, 0), 180); hD = P.door(p, mD, 1.35, 2.7); hole = lambda O, x: ccw(P.shift(O, (-x, 0)))
    out = lambda U, V, D_: np.c_[-U, yo + D_ + 0.30 * np.clip(1 - V / 3.5, 0, 1) ** 1.6, V]; moss = lambda V: np.clip(0.75 - V[:, 2] / 4 + 0.6 * kit.noise(V * 0.5, 7), 0, 0.8)
    WIN = []                                                                      # small lit windows climb with the flight: somebody uses the room under the stair
    for x, z, hh in ((x2 + 1.55, 4.0, 2.2), (x2 + 3.15, 5.15, 2.2), (x1 - 2.3, 1.75, 1.7)): WIN.append((x, z, P.window(p, P.at((x, yo + (0.02 if z > 3 else 0.12), z), 180), 0.62, hh, 'lancet', sill=True)))
    dz = (TOP - H) / (x3 - x2)
    for (xa, za), (xb, zb) in (((x0 + 0.2, 0.0), (x1 - 0.42, H)), ((x2 + 0.42, H), (x3 - 0.42, TOP))):      # moulding that rises under the parapet
        for i in range(6): u0, u1 = i / 6, (i + 1) / 6; za_, zb_ = za + (zb - za) * u0, za + (zb - za) * u1; xa_, xb_ = xa + (xb - xa) * u0, xa + (xb - xa) * u1; L = math.hypot(xb_ - xa_, zb_ - za_); c, s = (xb_ - xa_) / L, (zb_ - za_) / L; bar(p, [(yo - 0.05, -0.20), (yo + 0.10, -0.18), (yo + 0.17, -0.06), (yo + 0.17, 0.05), (yo - 0.05, 0.14)], L - 0.012, TRIM, 0.025, 0.03, frame(((xa_ + xb_) / 2, 0, (za_ + zb_) / 2 - 0.12), (c, 0, s), (0, 1, 0), (-s, 0, c)), tint(g, 0.05), seg=1)
    for xa, xb, z in ((x1 + 0.42, x2 - 0.42, H - 0.12), (x3 + 0.42, xe, TOP - 0.12)): bar(p, [(yo - 0.05, -0.20), (yo + 0.10, -0.18), (yo + 0.17, -0.06), (yo + 0.17, 0.05), (yo - 0.05, 0.14)], xb - xa, TRIM, 0.025, 0.03, kit.mat4(((xa + xb) / 2, 0, z)), tint(g, 0.05), seg=1)
    NI = [(x3 - 3.35, 7.72, 1.12, 2.75), (x3 + 1.20, 7.72, 1.30, 3.95)]; WALL_HOLES = []; SY = H + 0.38
    for x, z, w_, h_ in NI:                                                        # carved arch, a shell of shade, a stone foot with a small urn
        O = P.arch(w_, h_, w_ * 0.95, 6); mN = P.at((x, yo, z), 180); WALL_HOLES.append(ccw(P.shift(O, (-x, z)))); P.reveal(p, O, -0.03, 0.44, mN, TRIM, tint=(0.94, 0.92, 0.97)); wall(p, lambda U, V, D_: np.c_[-U, yo - 0.43 + D_, V], ccw(rect(-x - w_ / 2 - 0.05, z - 0.05, w_ + 0.1, h_ + 0.1)), (), IVORY, 1.5, (g.uniform(0, 3), 0), tint=(0.86, 0.82, 0.92))
        P.moulding(p, P.arch_curve(w_ + 0.02, h_, w_ * 0.95, 6, base=0.05), P.HOOD, TRIM, mN, s=1.25, bevel=0.0); r3 = w_ * 0.30; P.plate(p, P.arch(w_, w_ * 1.12, w_ * 0.95, 6), [P.lobes(r3, 3, 4, z=w_ * 0.46)], thick=0.12, y=0.12, mat=TRIM, bevel=0.028, m=mN @ kit.mat4((0, 0, h_ - w_ * 1.12)))
        bar(p, [(0.30, -0.02), (-0.16, -0.02), (-0.22, 0.05), (-0.22, 0.15), (-0.12, 0.22), (0.30, 0.22)], w_ + 0.46, TRIM, 0.03, 0.04, mN @ kit.mat4((0, 0, -0.12)), tint(g, 0.05), seg=1); [bar(p, [(0.05, -0.42), (-0.05, -0.42), (-0.10, -0.24), (-0.17, -0.10), (0.05, -0.10)], 0.17, TRIM, 0.02, 0.0, mN @ kit.mat4((s * w_ * 0.36, 0, 0)), seg=1, caps=True) for s in (-1, 1)]
        k = w_ / 1.2; p.lathe([(0.15, 0), (0.16, 0.05), (0.07, 0.12), (0.09, 0.18), (0.21, 0.34), (0.25, 0.50), (0.17, 0.62), (0.22, 0.68), (0.20, 0.72), (0.0, 0.72)], mat=TRIM, seg=10, bevel=0, m=mN @ kit.mat4((0, 0.17, 0.10), s=1.2 * k)); p.socket(f'SKT_plant_flower_niche{int(x * 10) % 97}', P.pt(mN, (0, 0.17, 0.10 + 0.86 * k)), scale=0.45)
    mR = P.at((x3 - 1.02, yo, 9.85), 180); P.plate(p, P.circle(0.98, 26), thick=0.20, y=-0.07, mat=TRIM, bevel=0.05, m=mR, tint=(0.97, 0.96, 1.0)); P.plate(p, P.circle(1.16, 26), [P.circle(0.92, 26)], thick=0.30, y=-0.17, mat=TRIM, bevel=0.05, m=mR); P.emblem(p, mR @ kit.mat4((0, -0.10, -0.10)), 1.15, TRIM, thick=0.14, sun=True, detail=1)      # the crown over the sun, in plain stone
    x = x2 + 1.55                                                                  # string course: level, carved, one stone chipped; the flight rises out of it
    while x < xe - 0.05:
        L = g.uniform(1.3, 2.0); L = xe - x if xe - x - L < 0.8 else L; bar(p, [(yo - 0.05, -0.20), (yo + 0.07, -0.20), (yo + 0.10, -0.10), (yo + 0.19, -0.03), (yo + 0.19, 0.08), (yo + 0.06, 0.17), (yo - 0.05, 0.19)], L - 0.012, TRIM, 0.025, 0.035, kit.mat4((x + L / 2, 0, SY + g.uniform(-0.008, 0.008))), tint(g, 0.07), seg=1); x += L
    P.lantern_bracket(p, P.at((ax - 2.72, yo + 0.02, 3.75), 180), 0.72, 0.80, name='SKT_light_amber_stairarch', radius=6.0, intensity=1.0)
    frames = lambda u, v, a, b: any(abs(u + a / 2 + x) < w_ / 2 + 0.55 + a / 2 and z - 0.55 < v + b and v < z + h_ + 0.6 for x, z, w_, h_ in [(x, z, 0.62, 2.2) for x, z, _ in WIN] + NI + [(x3 - 1.02, 8.7, 1.4, 2.0)]) or abs(v + b / 2 - SY) < 0.45
    near = lambda u, v: min([math.hypot(-u - x, v - z) for x, z in ((dx, 1.6), (ax, 2.8))] + [9])
    wall(p, out, ccw(o * [-1, 1]), [hole(hD, dx), hole(A, ax)] + [ccw(P.shift(w_, (-x, z))) for x, z, w_ in WIN] + WALL_HOLES, IVORY, 1.0, (0.7, 0.0), 0.03, lambda u, v, a, b: 0 if frames(u, v, a, b) else 0.55 if v < 0.9 else 0.45 if near(u + a / 2, v) < 2.9 else 0.05, (0.03, 0.08), 0.04, wear=moss)
    back = np.array([(x0 - 0.35, -0.4), (x0 - 0.35, up), (x0, up), (x1, H + up), (x2, H + up), (x3, TOP + up), (xe, TOP + up), (xe, TOP - 0.3), (x3, TOP - 0.3), (x2, H - 0.3), (x1, H - 0.3), (x0 + 0.4, -0.4)]); wall(p, lambda U, V, D_: np.c_[U, yi - D_, V], ccw(back), (), IVORY, 1.4, (1.7, 0), wear=0.1)
    P.reveal(p, A, -0.3, 1.5, mA, IVORY, tint=(0.9, 0.88, 0.95), wear=0.2); P.wedges(p, P.arch_curve(3.25, 5.575, 2.48, 7, jambs=False), 0.55, -0.135, 0.45, mA, size=0.62, key=1.25, keyout=0.08); wall(p, lambda U, V, D_: np.c_[-U, yo - 1.45 + D_, V], ccw(rect(-ax - 1.9, -0.3, 3.8, 6.2)), (), IVORY, 1.6, (0, 0), tint=(0.80, 0.77, 0.86), wear=moss)
    for s in (-1, 1): p.block((0.7, 0.5, 0.32), at=(s * 1.9, 0.02, 2.95), m=mA, mat=TRIM, bevel=0.06)
    # copings that follow the flights, posts where they turn
    for (xa, za), (xb, zb) in zip(line[::-1][1:-1], line[::-1][2:]):
        L = math.hypot(xb - xa, zb - za); a = math.atan2(zb - za, xb - xa); n = max(1, int(round(L / 1.45))); c, s = math.cos(a), math.sin(a)
        for i in range(n): t = (i + 0.5) / n; bar(p, [(yo + 0.13, -0.02), (yo + 0.13, 0.15), (yo - 0.12, 0.27), (yi + 0.12, 0.27), (yi - 0.10, 0.15), (yi - 0.10, -0.02)], L / n - 0.014, TRIM, 0.035, 0.05, frame((xa + (xb - xa) * t, 0, za + (zb - za) * t + up), (c, 0, s), (0, 1, 0), (-s, 0, c)), tint(g, 0.06), seg=1, skip=())
    sq = lambda w: [(-w, -w), (w, -w), (w, w), (-w, w)]
    for x, z, k in ((x0 - 0.30, 0.0, 2), (x1, H, 0), (x2, H, 1), (x3, TOP, 0), (xe - 0.1, TOP, 1)):
        m = kit.mat4((x, (yi + yo) / 2 + 0.02, z)); prism(p, sq(0.42), -0.5 if z else -0.3, up + 0.42, TRIM, 0.06, 0.03, m=m, tint=tint(g, 0.05), seg=1); cap(0.56, 0.22, int(x * 7) % 50, k != 1).carve(p, (TRIM, 'rock_cliff'), 210, 0.034, m @ kit.mat4((0, 0, up + 0.385)), (tint(g, 0.08), (0.95, 0.90, 0.92)), wear=lambda V, N: np.clip(N[:, 2], 0, 1) ** 2 * np.clip(0.10 + 0.8 * kit.noise(V * 1.6, 5), 0, 0.6))
        if k == 2: lamp_post(p, m @ kit.mat4((0, 0, up + 0.60)), 'SKT_light_amber_wallstair')
        elif k == 1: ball(p, m, 0.27, z=up + 0.60)
    end = np.array([(T2 + 0.4 + 0.0, -0.4), (yo, -0.4), (yo, up), (T2 + 2.35, up), (T2 + 2.35, 0.0)]); wall(p, lambda U, V, D_: np.c_[x0 - 0.35 - D_, -U, V], ccw(np.array([(yi - 0.05, -0.4), (yo, -0.4), (yo, up), (yi - 0.05, up)]) * [-1, 1]), (), IVORY, 1.2)
    for i, x in enumerate((ax - 0.9, ax + 0.1, ax + 1.0)): barrel(p, kit.mat4((x, yo - 0.75 - 0.2 * (i % 2), 0.0), (0, 0, 40 * i)), 0.36 + 0.03 * i, 0.95)
    P.lantern_bracket(p, P.at((dx - 1.7, yo + 0.12, 3.3), 180), 0.7, 0.75, name='SKT_light_amber_stairdoor', radius=6.0, intensity=1.0)
    p.socket('SKT_ivy_root_wallstair', (x1 - 1.6, yo + 0.35, 0.0)); [p.socket(f'SKT_plant_{k}_ws{i}', (x, yo + 0.55, 0.0)) for i, (k, x) in enumerate((('fern', x1 - 3), ('grass', x2 + 1.8), ('fern', x3 + 1.0), ('flower', x0 + 2)))]
    for i, (xa, za, xb, zb) in enumerate(((x0, 0, x1, H), (x1, H, x2, H), (x2, H, x3, TOP), (x3, TOP, xe, TOP))): p.collider_mesh(f'COL_WallStair{i}', [(x, y, z) for y in (T2 - 0.2, yi) for x, z in ((xa, za), (xb, zb), (xb, za - 1.2), (xa, za - 1.2))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)]); p.collider_mesh(f'COL_WallStairRail{i}', [(x, y, z) for y in (yi, yo) for x, z in ((xa, za + 1.3), (xb, zb + 1.3), (xb, -0.4), (xa, -0.4))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
    q.merge(p, MW, vary=False)


def lamp_post(p, m, name):
    p.lathe([(0.20, 0), (0.22, 0.08), (0.12, 0.16), (0.15, 0.26), (0.07, 0.36), (0.06, 0.85), (0.11, 0.92), (0.05, 0.98)], mat=GOLD, seg=8, bevel=0, m=m); q = np.asarray(m) @ kit.mat4((0, 0, 1.92)); P.lantern(p, q, 0.95, name=name, radius=6.0, intensity=1.0)


def barrel(p, m, r=0.36, h=0.95):
    z = np.linspace(0, h, 6); p.lathe([(0.0, 0.02)] + [(r * (0.84 + 0.16 * math.sin(math.pi * t / h)), t) for t in z] + [(r * 0.76, h), (r * 0.75, h - 0.06), (0, h - 0.06)], mat='wood_plank', seg=12, bevel=0, m=m, tint=OLD)
    for t in (0.14, 0.36, 0.64, 0.86): rr = r * (0.84 + 0.16 * math.sin(math.pi * t)) + 0.012; p.lathe([(rr - 0.02, h * t - 0.035), (rr, h * t - 0.035), (rr, h * t + 0.035), (rr - 0.02, h * t + 0.035)], mat='metal_dark', seg=12, bevel=0, m=m)


# ------------------------------------------------------------------ gardener's lean-to on the east wall
def beam(p, a, b, w=0.20, t=0.20, **k): p.plank(a, b, w, t, mat='wood_beam', bevel=0.025, tint=(1, 1, 1), **k)

def log(p, a, d, r, L): e = np.asarray(d, float); a = np.asarray(a, float); p.tube([a, a + e * L], r, 'bark', seg=7, caps=False); f = kit.look_along(e); t = np.linspace(0, 2 * np.pi, 7, endpoint=False); V = a + np.outer(np.cos(t), f[:, 1]) * r + np.outer(np.sin(t), f[:, 2]) * r; p.mesh(V, [tuple(range(7))[::-1]], 'wood_beam', [(0.3 + math.cos(x) * r, 0.15 + math.sin(x) * r * 0.8) for x in t[::-1]], tint=(1.0, 0.90, 0.74))


def leanto(q):
    p = kit.Part('t', 52); g = p.r; hw, dp, zb, zf = 2.45, 2.5, 3.55, 2.45                  # half width, depth, back and front height of the roof
    for x, y in ((-hw + 0.15, -dp + 0.2), (hw - 0.15, -dp + 0.2), (0.35, -dp + 0.2)):
        prism(p, [(x - 0.24, y - 0.24), (x + 0.24, y - 0.24), (x + 0.24, y + 0.24), (x - 0.24, y + 0.24)], -0.2, 0.30, TRIM, 0.05, 0.05, tint=tint(g), seg=1); beam(p, (x, y, 0.28), (x + g.uniform(-0.04, 0.04), y, zf - 0.08), 0.23, 0.23, up=(0, 1, 0))
        for s in (-1, 1):
            if abs(x + s * 0.7) < hw: beam(p, (x, y, zf - 0.80), (x + s * 0.62, y, zf - 0.14), 0.13, 0.13, up=(0, 1, 0))
    beam(p, (-hw - 0.25, -dp + 0.2, zf), (hw + 0.25, -dp + 0.2, zf + 0.03), 0.22, 0.24, bow=-0.03); beam(p, (-hw - 0.1, -0.12, zb), (hw + 0.1, -0.12, zb), 0.2, 0.22)
    for x in np.linspace(-hw, hw, 6): beam(p, (x, -0.02, zb + 0.16), (x, -dp - 0.22, zf + 0.10), 0.12, 0.14)
    P.slates_plane(p, (-hw - 0.35, -dp - 0.42, zf + 0.16), (hw + 0.35, -dp - 0.42, zf + 0.12), (hw + 0.30, 0.30, zb + 0.42), (-hw - 0.30, 0.30, zb + 0.42), scale=1.15, rows=(1, 2), lift=(0.05, 0.10), sag=0.10, ragged=0.05, missing=0.05, wear=lambda V: np.clip(0.30 + 0.7 * kit.noise(V * 0.9, 3), 0, 0.7))
    p.sweep([(-0.02, 0.0), (0.22, -0.02), (0.22, 0.10), (0.02, 0.22)], [(-hw - 0.35, 0.12, zb + 0.36), (0, 0.12, zb + 0.34), (hw + 0.35, 0.12, zb + 0.38)], 'metal_dark', bevel=0.02) if False else None
    for i in range(7): z = 0.18 + i * 0.27; p.plank((hw - 0.12, -0.05, z), (hw - 0.14 + g.uniform(-0.02, 0.02), -dp + 0.25, z + g.uniform(-0.03, 0.03)), 0.25, 0.05, up=(1, 0, 0), tint=OLD) if i < 6 else None    # boarded side towards the wind
    r = 0.115; z = 0.12                                                            # firewood
    for row in range(7):
        x = -hw + 0.42 + (r if row % 2 else 0)
        while x < 0.05: rr = r * g.uniform(0.85, 1.12); log(p, (x + g.uniform(-0.01, 0.01), -1.35 + g.uniform(-0.08, 0.08), z), (g.uniform(-0.03, 0.03), 1, 0), rr, 1.1); x += 2 * r + 0.006
        z += r * 1.76
    for x in (-hw + 0.28, 0.14): beam(p, (x, -1.2, 0), (x, -1.2, 1.55), 0.11, 0.11, up=(0, 1, 0))
    p.plank((0.45, -0.62, 0.92), (hw - 0.25, -0.62, 0.94), 0.62, 0.08, tint=OLD); [beam(p, (x, y, 0), (x, y, 0.90), 0.10, 0.10, up=(0, 1, 0)) for x in (0.55, hw - 0.4) for y in (-0.85, -0.4)]     # potting bench
    for x, s in ((0.72, 0.8), (1.18, 1.0), (1.62, 0.7), (1.95, 0.85)): pot(p, kit.mat4((x, -0.62 + g.uniform(-0.1, 0.1), 0.98), s=s), 0.17, 0.24, kind='flower' if s > 0.75 else None)
    for x, y, s in ((0.8, -1.5, 1.1), (1.35, -1.65, 1.0), (1.05, -1.15, 1.25)): pot(p, kit.mat4((x, y, 0.0), s=s), 0.22, 0.30, kind='flower' if y < -1.4 else None)
    barrel(p, kit.mat4((hw + 0.55, -0.75, 0)), 0.40, 1.02); P.lantern(p, kit.mat4((0.35, -dp + 0.12, zf - 0.22)), 0.55, name='SKT_light_amber_leanto', radius=6.0, intensity=1.0)
    p.plank((-0.2, -0.16, 0.2), (0.12, -0.10, 2.0), 0.05, 0.05, mat='wood_beam'); p.hexa([(-0.30, -0.20, 0.02), (-0.06, -0.20, 0.02), (-0.06, -0.16, 0.02), (-0.30, -0.16, 0.02), (-0.33, -0.19, 0.34), (-0.05, -0.19, 0.34), (-0.05, -0.15, 0.34), (-0.33, -0.15, 0.34)], 'metal_dark', bevel=0.01)
    p.socket('SKT_ivy_stop_leanto', (0, -0.3, 1.9), radius=2.7); p.collider('COL_LeanTo', (2 * hw, dp, 3.4), (0, -dp / 2, 0)); q.merge(p, inner(ME, 5.5, 0.30), vary=False)


def spout(q):
    """A carved face of the sun in the wall breathes water into a stone trough."""
    p = kit.Part('t', 53); g = p.r; O = P.arch(1.9, 2.9, 1.4, 7); P.plate(p, O, thick=0.30, y=-0.16, mat=TRIM, bevel=0.06, tint=(0.95, 0.94, 0.97)); P.moulding(p, P.arch_curve(1.9, 2.9, 1.4, 7), P.HOOD, TRIM, y=-0.16, s=1.2); P.sun_disc(p, kit.mat4((0, -0.20, 1.85)), 0.46, 10, 1)
    p.tube([(0, -0.10, 1.42), (0, -0.42, 1.40), (0, -0.52, 1.33)], [0.07, 0.065, 0.06], GOLD, seg=8); w, d, h = 1.05, 0.95, 0.78; o = [(-w, -d - 0.1), (w, -d - 0.1), (w, -0.10), (-w, -0.10)]
    for a, b, c, e in ((-w, w, -d - 0.1, -d + 0.12), (-w, w, -0.30, -0.08), (-w, -w + 0.22, -d + 0.10, -0.28), (w - 0.22, w, -d + 0.10, -0.28)): prism(p, [(a, c), (b, c), (b, e), (a, e)], -0.1, h + g.uniform(-0.01, 0.01), TRIM, 0.05, 0.05, tint=tint(g), seg=1)
    p.block((2 * w + 0.35, d + 0.30, 0.22), at=(0, -d / 2 - 0.10, -0.08), mat=TRIM, bevel=0.06); V = [(-w + 0.2, -d + 0.1, h - 0.12), (w - 0.2, -d + 0.1, h - 0.12), (w - 0.2, -0.28, h - 0.12), (-w + 0.2, -0.28, h - 0.12)]; q[1].mesh(V, [(0, 1, 2, 3)], 'water', [(v[0], v[1]) for v in V], m=inner(ME, 15.0, 0.28))
    p.socket('SKT_drip_spout_01', (0, -0.52, 1.28), fall=0.62); p.socket('SKT_plant_fern_spout', (1.35, -0.4, 0)); p.socket('SKT_plant_moss_spout', (-1.3, -0.5, 0)); p.socket('SKT_ivy_stop_spout', (0, 0, 1.5), radius=1.6); p.collider('COL_Trough', (2 * w, d, h), (0, -d / 2 - 0.1, 0)); finish_paint(p, moss_up(0.35, 0.05, 4, (1.6, 0.6))); q[0].merge(p, inner(ME, 15.0, 0.28), vary=False)


def bench(p, at, az, w=2.2):
    g = p.r; m = P.at((*at, 0), az)
    for s in (-1, 1): p.solid([(s * w * 0.36 + a, y, z) for a in (-0.16, 0.16) for y, z in ((-0.26, 0.0), (0.24, 0.0), (0.24, 0.42), (-0.32, 0.42), (-0.16, 0.22))], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9)], TRIM, bevel=0.035, m=m, tint=tint(g))
    prism(p, [(-w / 2, -0.36), (w / 2, -0.36), (w / 2, 0.30), (-w / 2, 0.30)], 0.42, 0.62, TRIM, 0.06, 0.06, bottom=True, m=m, tint=tint(g, 0.05), jitter=0.015, seg=2, wear=0.05); p.collider('COL_Bench', (w, 0.7, 0.62), (*at, 0), (0, 0, az))


def planter(p, at, az, s=1.0, k=0):
    """Square stone tub, panelled, on four balls: the big topiary stands in it."""
    g = p.r; m = P.at((*at, 0), az + g.normal(0, 2), s=s); q = lambda a: [(-a, -a), (a, -a), (a, a), (-a, a)]
    for x in (-0.42, 0.42):
        for y in (-0.42, 0.42): ball(p, m @ kit.mat4((x, y, -0.04)), 0.13)
    prism(p, q(0.56), 0.16, 0.90, TRIM, 0.06, 0.04, bottom=True, m=m, tint=tint(g, 0.06), taper=1.10, seg=1); prism(p, q(0.70), 0.88, 1.04, TRIM, 0.07, 0.06, bottom=True, m=m, tint=tint(g, 0.05), seg=2); prism(p, q(0.52), 1.0, 1.07, 'moss', 0.05, 0.03, m=m, tint=(0.70, 0.58, 0.50), seg=1)
    for i in range(4): P.plate(p, P.rect(0.72, 0.40, 0, 0.32), [P.lobes(0.13, 4, 3, z=0.52)], thick=0.05, y=-0.625, mat=TRIM, bevel=0.02, m=m @ spin(90 * i))
    p.socket(f'SKT_plant_topiary_{k:02d}', P.pt(m, (0, 0, 1.05)), scale=1.6 * s); p.collider('COL_Planter', (1.4 * s, 1.4 * s, 1.1 * s), (*at, 0), (0, 0, az))


def cart(p, at, az):
    """Two-wheeled hand-cart, resting on its handles' legs, full of flower pots."""
    g = p.r; t = kit.Part('t', 55); R = 0.52
    for s in (-1, 1):
        x = s * 0.62; a = np.linspace(0, 2 * np.pi, 15)[:-1]; t.sweep([(-0.05, -0.05), (0.05, -0.05), (0.05, 0.05), (-0.05, 0.05)], np.stack([np.full(14, x), np.cos(a) * (R - 0.05), R + np.sin(a) * (R - 0.05)], 1), 'wood_beam', bevel=0.012, up=(1, 0, 0), closed_profile=True, closed_path=True, tint=(1, 1, 1))
        for b in np.arange(4) * math.pi / 4 + 0.2: d = np.array([0, math.cos(b), math.sin(b)]) * (R - 0.08); t.plank(np.array([x, 0, R]) - d, np.array([x, 0, R]) + d, 0.07, 0.05, mat='wood_beam', up=(1, 0, 0), bevel=0.01, tint=OLD)
        t.lathe([(0, -0.10), (0.10, -0.10), (0.12, 0), (0.10, 0.10), (0, 0.10)], at=(x, 0, R), r=(0, 90, 0), mat='metal_dark', seg=8, bevel=0); t.plank((s * 0.44, 0.80, 0.66), (s * 0.40, -1.75, 0.80), 0.09, 0.10, mat='wood_beam', bevel=0.02, tint=OLD); t.plank((s * 0.42, -0.95, 0.72), (s * 0.42, -1.02, 0.0), 0.08, 0.08, mat='wood_beam', up=(0, 1, 0), bevel=0.015, tint=OLD)
    t.plank((-0.68, 0, R), (0.68, 0, R), 0.08, 0.08, mat='metal_dark')
    for i in range(6): y = -0.72 + i * 0.29; t.plank((-0.52, y, 0.76), (0.52, y + g.uniform(-0.02, 0.02), 0.76), 0.275, 0.05, tint=OLD)
    for s in (-1, 1): [t.plank((s * 0.50, -0.86, z), (s * (0.52 + 0.04 * j), 0.86, z), 0.17, 0.045, up=(1, 0, 0), tint=OLD) for j, z in enumerate((0.88, 1.06))]; [t.plank((s * 0.545, y, 0.72), (s * 0.56, y, 1.18), 0.06, 0.05, mat='wood_beam', up=(0, 1, 0), tint=OLD) for y in (-0.7, 0.05, 0.75)]
    t.plank((-0.5, 0.86, 0.96), (0.5, 0.86, 0.96), 0.30, 0.045, up=(0, 1, 0), tint=OLD)
    for x, y, r in ((-0.26, 0.56, 0.20), (0.24, 0.58, 0.23), (-0.24, 0.10, 0.24), (0.26, 0.10, 0.19), (-0.05, -0.32, 0.22), (0.28, -0.42, 0.17), (-0.33, -0.55, 0.16)): pot(t, kit.mat4((x, y, 0.79), (g.normal(0, 2), g.normal(0, 2), 0)), r, r * 1.35)
    t.deform(lambda v: v @ kit.rot(x=3.0).T); t.collider('COL_Cart', (1.4, 2.0, 1.2), (0, 0, 0)); p.merge(t, P.at((*at, 0.0), az), vary=False); pot(p, P.at((*(np.array(at) + [1.3, 0.5]), 0)), 0.24, 0.32); pot(p, P.at((*(np.array(at) + [1.75, 0.05]), 0)), 0.19, 0.26)


if __name__ == '__main__':
    kit.reset(); S, H, G, wat = kit.Part('CRT_WallStair', 41), kit.Part('CRT_LeanTo', 42), kit.Part('CRT_Garden', 43), kit.Part('CRT_LifeWater', 44); wallstair(S); leanto(H); spout((H, wat))
    for a in (-28, 208): c = FOUNT + 7.75 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); bench(G, c, a - 90)
    bench(G, (-13.0, -60.6), 172, 2.0)
    for i, (x, z, s) in enumerate(((-9.7, 59.4, 1.05), (-26.6, 54.0, 1.0), (-8.7, 43.0, 1.15), (10.4, 44.8, 1.15), (-30.6, 47.4, 1.0))): planter(G, (x, -z), 8 * i, s, i)
    cart(G, (-5.2, -56.8), 62)
    finish_paint(S, moss_up(0.16, 0, 6)); finish_paint(G, moss_up(0.14, 0, 6, (0.5, 0.45)))
    gone = cull((S, H, G), ('wall_west', 'wall_east', 'corner_tower', 'court_ground'), reach=0.40, share=0.10)
    for q in (S, H, G, wat): q.build()
    kit.finish(rays=40, dist=3.5, occluders=[gone]); kit.save('blender/castles/court_life.blend'); kit.export('castles/court_life.glb')
