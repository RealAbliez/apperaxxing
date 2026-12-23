"""Market stall in front of E1. Local space of the E1 plot: the shop front is y = 0, the alley is -y, +x is south (towards the camera of s_alley)."""
from parts import *
import props as pr
STRIPES = ('#A5667A', '#C9B27C', '#8E5A6E', '#C2A878', '#A5667A', '#7E9C93', '#C9B27C', '#9A5F72')

def awning(p, r, x0=-2.65, x1=2.55, yb=-0.22, zb=2.92, yf=-3.0, zf=2.18):
    """Sewn from strips, sagging between the poles, with a scalloped hem that moves in the wind."""
    n = len(STRIPES); X = np.linspace(x0, x1, n + 1) + np.r_[0, r.uniform(-0.05, 0.05, n - 1), 0]; f = lambda x, t: np.array((x, yb + (yf - yb) * t, zb + (zf - zb) * t - 0.20 * math.sin(math.pi * t) * (0.35 + 0.65 * abs(math.sin(math.pi * (x - x0) / (x1 - x0) * 2))) + 0.03 * math.sin(x * 3.1)))
    for i in range(n):
        a, b = X[i], X[i + 1]; nu, nv = 3, 7; V, uv, W, G = [], [], [], []; o = r.uniform(0, 2, 2)
        for j in range(nv + 1):
            for k in range(nu + 1): t = j / nv; x = a + (b - a) * k / nu; V.append(f(x, t) + (0, 0, 0.012 * (i % 2))); uv.append((x + o[0], t * 2.9 + o[1])); W.append(0.10 * math.sin(math.pi * t)); G.append(0.0)
        for j, (dz, wd) in enumerate(((0.10, 0.25), (0.22, 0.45), (0.31, 0.7))):
            for k in range(nu + 1): x = a + (b - a) * (0.5 + (k / nu - 0.5) * (1 - 0.18 * j)); s = math.sin(math.pi * k / nu); V.append(f(x, 1.0) + (0, -0.02 - 0.012 * j, -dz * (0.55 + 0.45 * s))); uv.append((x + o[0], 2.9 + dz + o[1])); W.append(wd); G.append(0.9 if j == 2 else 0.0)
        m = nu + 1; F = [(j * m + k, (j + 1) * m + k, (j + 1) * m + k + 1, j * m + k + 1) for j in range(nv + 3) for k in range(nu)]; p.mesh(np.array(V), F, 'cloth_patch', [uv[q] for c in F for q in c], np.array(G), tint=shade(cloth(STRIPES[i]), r, 0.08), wear=np.array(W))
    return f

def slate(p, m, w=0.58, h=0.40):
    """Slate in a wooden frame, front = -y. Chalk: a turnip, a fish, tallies. No letters, no figures."""
    m = np.asarray(m); box(p, (w, 0.022, h), (0, 0, 0), mat='metal_dark', c=0.004, m=m, tint=(0.42, 0.47, 0.52))
    for x in (-1, 1): box(p, (0.045, 0.045, h + 0.07), (x * (w / 2 + 0.008), 0, -0.035), mat='wood_plank', c=0.008, m=m, tint=(1.0, 0.94, 0.86))
    for z in (-0.035, h - 0.012): box(p, (w + 0.09, 0.040, 0.045), (0, 0, z), mat='wood_plank', c=0.008, m=m, tint=(1.0, 0.94, 0.86))
    def chalk(q, t=0.0085):
        q = np.array(q, float); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], 1) * (t * (0.8 + 0.4 * p.r.random(len(q))))[:, None]; V = np.concatenate([q + n, q - n]); k = len(q); p.mesh(np.c_[V[:, 0], np.full(2 * k, -0.0145), V[:, 1]], [(i + k, i + k + 1, i + 1, i) for i in range(k - 1)], 'stone_trim', [(0.4, 0.2)] * (4 * (k - 1)), tint=fine('#E8E2D2'), m=m)
    c = lambda x, z, a, b, t0=0, t1=360, n=14: [(x + a * math.cos(math.radians(t)), z + b * math.sin(math.radians(t))) for t in np.linspace(t0, t1, n)]
    chalk(c(-0.16, 0.265, 0.062, 0.055)); chalk([(-0.16, 0.21), (-0.155, 0.175)]); [chalk([(-0.16, 0.32), (-0.16 + x, 0.365)]) for x in (-0.045, 0.0, 0.045)]
    chalk(c(-0.165, 0.055, 0.085, 0.075, 20, 160)); chalk(c(-0.165, 0.107, 0.085, 0.075, 200, 340)); chalk([(-0.085, 0.081), (-0.035, 0.115), (-0.035, 0.048), (-0.085, 0.081)])
    for z, n in ((0.225, 5), (0.045, 3)): [chalk([(0.055 + i * 0.042, z), (0.062 + i * 0.042, z + 0.105)], 0.0095) for i in range(min(n, 4))]; chalk([(0.03, z + 0.02), (0.225, z + 0.085)], 0.0095) if n > 4 else None
    return p

def herbs(p, at):
    """A tied bunch hanging head down: stems, a red string, a fan of grey-green leaves."""
    x, y, z = at; p.tube([(x, y, z), (x, y, z - 0.16)], 0.009, 'rope', seg=4, tint=(0.9, 0.85, 0.75)); r = p.r
    for i in range(6): a = i * 1.05; p.tube([(x + 0.035 * math.cos(a), y + 0.035 * math.sin(a), z - 0.11), (x, y, z - 0.21), (x + 0.03 * math.cos(a + 3), y + 0.03 * math.sin(a + 3), z - 0.32)], 0.008, 'wood_plank', seg=3, caps=False, tint=(0.8, 0.9, 0.6))
    ring(p, (x, y, z - 0.20), (0, 0, 1), 0.022, 0.04, 0.016, 'cloth_patch', 8, tint=cloth('#A5484A'))
    for i in range(22):
        a = i * 2.4; s = 0.25 + 0.75 * (i / 21); d = np.array((math.cos(a), math.sin(a), 0)); o = np.array((x, y, z - 0.26 - 0.26 * (1 - s))) + d * 0.02; l = r.uniform(0.15, 0.21); t = d * 0.55 * s + (0, 0, -1.0); t /= np.linalg.norm(t); b = np.cross(t, (d[1], -d[0], 0.2)); b /= np.linalg.norm(b); b = np.cross(t, b); V = np.array([o, o + t * l * 0.45 + b * 0.034, o + t * l, o + t * l * 0.45 - b * 0.034]); V2 = V + np.cross(b, t) * 0.004; F = [(0, 1, 2, 3)]; uv = [(0, 0), (.06, .08), (0, .18), (-.06, .08)]
        for q, f in ((V, (0, 1, 2, 3)), (V2, (3, 2, 1, 0))): p.mesh(q, [f], 'moss', [uv[k] for k in f], np.array((0, 0.6, 1, 0.6)), tint=tuple(np.array((0.78, 0.92, 0.72) if i % 3 else (0.80, 0.70, 0.88)) * r.uniform(0.8, 1.1)))
    return p

def cut_root(p, at):
    """A beet cut in two, the pale cut faces look at the street; one slice lies in front of it."""
    x, y, z = at; box(p, (0.40, 0.30, 0.030), (x - 0.02, y + 0.02, z), (0, 0, 8), mat='wood_plank', c=0.008, tint=(1.0, 0.92, 0.80)); z += 0.03
    for dx, dy, s, yaw in ((0.06, -0.04, 1.0, 8), (-0.09, 0.09, 0.9, -24)):
        m = mat4((x + dx, y + dy, z + 0.072 * s), (0, 0, 90 + yaw), s); turn(p, [(0.0, -0.074), (0.050, -0.055), (0.080, 0.0), (0.056, 0.055), (0.018, 0.078), (0.010, 0.13), (0, 0.13)], 'stone_trim', 12, m=m @ mat4((0, 0.0, 0)), arc=(0, 180), tint=fine('#8E4A66'), calm=pr.SMOOTH, cap=False)
        q = [(0.0, -0.074), (0.050, -0.055), (0.080, 0.0), (0.056, 0.055), (0.018, 0.078)]; O = q + [(-a, b) for a, b in q[::-1][:-1]]
        for k, (sc, col) in enumerate(((1.0, '#A5667A'), (0.86, '#EBC9B4'), (0.50, '#C98A8A'), (0.36, '#EBC9B4'))): V = np.array([(a * sc, -0.004 * (k + 1), b * sc) for a, b in O]); p.mesh(V, [tuple(range(len(V)))], 'stone_trim', [(0.4 + a, 0.2 + b) for a, b in O], tint=fine(col), m=m)
    turn(p, [(0, 0), (0.066, 0.0), (0.070, 0.008), (0.064, 0.015), (0, 0.015)], 'cloth_patch', 12, at=(x + 0.13, y + 0.06, z), tint=cloth('#D6B8A4'), calm=CALM, cap=False)      # not stone_trim: moss grows on level stone; return p

def knife(p, at):
    """Stuck upright in the table: broad blade, dark handle with two rivets."""
    m = mat4(at, (0, 0, 74)) @ mat4((0, 0, 0), (0, 14, 0)); B = [(0.0, -0.03), (0.034, 0.02), (0.040, 0.15), (-0.018, 0.15), (-0.016, 0.03)]
    for y, f in ((-0.004, 1), (0.004, -1)): V = np.array([(a, y, b) for a, b in B]); p.mesh(V, [tuple(range(5))[::f]], 'metal_dark', [(a, b) for a, b in B][::f], np.array((0, 1, 1, 0, 0)), tint=(1.6, 1.65, 1.7), m=m)
    box(p, (0.052, 0.030, 0.13), (0.008, 0, 0.15), mat='wood_plank', c=0.010, m=m, tint=(0.95, 0.72, 0.60)); [turn(p, [(0.007, 0), (0, 0.004)], 'gold_aged', 6, m=m @ mat4((0.008, -0.015, zz), (90, 0, 0)), cap=False) for zz in (0.19, 0.24)]; return p

def stall():
    p = kit.Part('UND_Stall', 77); r = p.r; W0 = (0.72, 0.74, 0.78); f = awning(p, r)
    for x, y, h in ((-2.5, -2.88, 2.24), (0.05, -2.92, 2.2), (2.42, -2.86, 2.22)):
        beam(p, [(x + r.uniform(-.05, .05), y + 0.04, -0.15), (x, y, h)], 0.13, 0.13, tint=shade(OLD, r), side=r.uniform(-0.04, 0.04)); beam(p, [(x, -0.05, 2.86), (x, y - 0.12, h + 0.0)], 0.08, 0.10, tint=shade(OLD, r), ends=(0, 1), sag=0.05); prop_ = beam(p, [(x, y + 0.02, h - 0.62), (x, y + 0.55, h + 0.10)], 0.07, 0.07, tint=OLD, ends=(1, 1), step=9)
    beam(p, [(-2.75, -2.90, 2.17), (2.7, -2.88, 2.15)], 0.10, 0.11, tint=OLD, ends=(1, 1), sag=0.03)
    # counter: old doors on barrels, a front of mixed boards
    P = Patch((-2.2, -2.38, 0.0), (2.2, -2.38, 0.0), (2.2, -2.34, 0.80), (-2.2, -2.34, 0.80)); backing(p, P, d=-0.06); planks(p, P, 'v', width=(0.16, 0.34), tint=(0.60, 0.62, 0.66), odd=[(H_TEAL, 0.14), ((0.62, 0.36, 0.38), 0.12), ((0.86, 0.80, 0.68), 0.10)], miss=0.05, ends=0.035)
    S = Patch((2.2, -2.38, 0), (2.2, -1.25, 0), (2.2, -1.25, 0.8), (2.2, -2.34, 0.8)); backing(p, S, d=-0.05); planks(p, S, 'u', width=(0.2, 0.3), tint=(0.60, 0.62, 0.66), ends=0.02); S = Patch((-2.2, -1.25, 0), (-2.2, -2.38, 0), (-2.2, -2.34, 0.8), (-2.2, -1.25, 0.8)); planks(p, S, 'u', width=(0.2, 0.3), tint=(0.60, 0.62, 0.66), ends=0.02)
    for i, y in enumerate((-2.20, -1.86, -1.52)): beam(p, [(-2.32 + r.uniform(-.06, .06), y, 0.84 + 0.004 * i), (2.34 + r.uniform(-.06, .06), y, 0.84)], 0.33, 0.055, 'wood_plank', tint=shade(W0, r), ends=(1, 1))
    # sloped crates with goods, front row
    goods = [('squash', 9, 1.25), ('turnip', 14, 1.15), ('root', 15, 1.1), ('shroom', 15, 1.15), ('cabbage', 7, 1.35), ('egg', 14, 1.05)]
    for i, (k, n, s) in enumerate(goods):
        x = -1.86 + i * 0.735; M = mat4((x, -2.34, 1.00), (20 + r.uniform(-2, 2), 0, r.uniform(-3, 3))); q = kit.Part('cr', i); pr.crate(q, (0, 0, 0), (0.68, 0.52, 0.17), tint=shade((0.8, 0.76, 0.7), r), slats=2)
        cols = max(2, int(round(math.sqrt(n * 1.3)))); rows = max(2, int(math.ceil(n / cols)))
        for j in range(n): c, w = j % cols, j // cols; pr.veg(q, (-0.27 + 0.54 * (c + 0.5) / cols + r.uniform(-0.02, 0.02), -0.19 + 0.38 * (w + 0.5) / rows + r.uniform(-0.015, 0.015), 0.045 + 0.02 * r.random() + 0.012 * w), k, s)
        p.merge(q, M, vary=False); box(p, (0.6, 0.06, 0.12), (x, -2.12, 0.87), mat='wood_plank', tint=OLD)
    # back of the counter: scales, jars with small glowing things, a pile of tins, baskets
    pr.scales(p, (0.55, -1.66, 0.87), 1.15)
    for i, (x, c, k) in enumerate(((-1.75, '#7DF0C0', 0.20), (-1.52, '#FFB45A', 0.30), (-1.30, '#7DF0C0', 0.16), (-1.10, '#C9A6FF', 0.16), (1.55, '#FFB45A', 0.26), (1.80, '#8CFF7A', 0.16))): pr.jar(p, (x, -1.60 + 0.05 * (i % 2), 0.87), 0.20 + 0.05 * (i % 3), 0.07 + 0.012 * (i % 2), c, k)
    for x, y, z in ((-0.55, -1.6, 0.87), (-0.32, -1.56, 0.87), (-0.44, -1.58, 1.07)): pr.tin(p, (x, y, z), 0.10, 0.19, tint=[(0.6, 0.8, 0.85), (0.9, 0.6, 0.45), (0.85, 0.8, 0.6)][int(r.integers(3))], open_=False)
    pr.basket(p, (1.15, -1.62, 0.87), 0.19, 0.17); [pr.veg(p, (1.15 + 0.09 * math.cos(a), -1.62 + 0.09 * math.sin(a), 1.0), 'egg') for a in range(0, 6)]
    # hanging row: fish, bundles, a lamp, a birdcage
    for i, x in enumerate((-2.2, -2.02, -1.85, -1.66, -1.48)): pr.fish(p, (x, -2.86, 2.05 - 0.02 * (i % 2)), r.uniform(0.34, 0.46), ('#8FA5A0', '#A89878', '#7E9C93')[i % 3], 90 + r.uniform(-30, 30))
    for x, c in ((-1.12, '#E8D8B6'), (-0.93, '#A5667A'), (1.0, '#C98A5A')):
        p.tube([(x, -2.86, 2.16), (x, -2.86, 1.62)], 0.008, 'rope', seg=3)
        for j in range(8): a = j * 2.4; turn(p, [(0, 0), (0.030, 0.015), (0.034, 0.04), (0.0, 0.085)], 'stone_trim', 6, at=(x + 0.03 * math.cos(a), -2.86 + 0.03 * math.sin(a), 1.62 + j * 0.045), tint=fine(c), calm=pr.SMOOTH, cap=False)
    pr.lantern(p, (0.0, -1.95, 2.02), 'amber', 'cage', light=(7.5, 1.4), hang=0.28, s=1.0); pr.lantern(p, (2.05, -2.55, 1.88), 'amber', 'jar', hang=0.16); pr.birdcage(p, (1.55, -2.55, 1.62), 0.9)
    # what the seller works with, at the end the visitor sees first: price slate with chalk marks, herbs drying, a knife stuck in the table beside a cut root
    slate(p, mat4((2.47, -1.62, 1.50), (0, 0, 90)) @ mat4((0, 0, 0), (4, -3, 0))); [p.tube([(2.46, -1.62 + k * 0.19, 1.90), (2.40, -1.62 + k * 0.16, 2.44)], 0.010, 'rope', seg=4, tint=(0.9, 0.85, 0.75)) for k in (-1, 1)]
    herbs(p, (2.44, -0.80, 2.42)); cut_root(p, (2.12, -1.98, 0.87)); knife(p, (2.16, -1.62, 0.87))
    # at the foot: baskets, sacks, crates, a bucket with eels, a stool
    for x, y, s, g in ((2.62, -1.95, 1.05, '#C9A25A'), (2.70, -1.42, 0.95, None), (2.55, -2.52, 0.8, '#A9533E')): pr.sack(p, (x, y, -0.03), s, goods=g, tint=('#B59A6E', '#9C8A6C', '#A8906A')[int(r.integers(3))])
    pr.basket(p, (-2.62, -2.32, -0.03), 0.30, 0.36, handle=True); [pr.veg(p, (-2.62 + 0.13 * math.cos(a * 1.05), -2.32 + 0.13 * math.sin(a * 1.05), 0.30), 'cabbage', 1.2) for a in range(5)]
    pr.crate(p, (-2.75, -1.6, -0.03), (0.6, 0.45, 0.34), (0, 0, 12), open_=False); pr.crate(p, (-2.72, -1.62, 0.33), (0.52, 0.42, 0.30), (0, 0, -9)); pr.bucket(p, (1.45, -2.72, -0.04), 1.1); pr.bucket(p, (1.86, -2.78, -0.04), 0.9, (0.6, 0.75, 0.8)); pr.broom(p, (3.35, -0.35, 0.0), (3.55, -0.08, 1.55))
    pr.barrel(p, (3.55, -0.75, -0.02), 1.0, 20); pr.tin_plant(p, (3.55, -0.75, 0.80), 2, 1.5)
    p.collider('Counter', (4.6, 1.35, 1.1), (0, -1.85, 0)); pr.sock(p, 'sound_crowd', (0, -2, 1.5))
    grime(p, height=0.7); return p
H_TEAL = (0.42, 0.62, 0.62)
