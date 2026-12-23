"""Small things of Tallow Row: lamps, signs, goods, laundry. Each adds itself to a kit.Part in that part's local space (front = -y)."""
from parts import *
import parts as K

N = [0]
def sock(p, kind, at, r=(0, 0, 0), **x): N[0] += 1; p.socket(f'SKT_{kind}_{N[0]:02d}', at, r, **x)
CORE = dict(amber=AMBER, green=GREEN, magenta=MAGENTA, violet=VIOLET)
DEEP = dict(amber=AMBER_DEEP, green=GREEN_DEEP, magenta='#D52C8C', violet='#6B3FD0')

def lantern(p, at, col='amber', kind='cage', light=None, hang=0.35, s=1.0, hook=True):
    """at = middle of the glass. kind: cage (iron, four bars), jar (bottle glass in a net of wire), drum (tin with a slit)."""
    x, y, z = at; g = K.light(CORE[col], 0.9)
    if kind == 'cage':
        turn(p, [(0.001, -0.17), (0.10, -0.15), (0.135, 0.0), (0.10, 0.15), (0.001, 0.17)], 'glow', 7, at=at, tint=g, scale=(s, s, s))
        for i in range(4): a = math.radians(45 + 90 * i); c, q = math.cos(a) * s, math.sin(a) * s; p.tube([(x + c * 0.13, y + q * 0.13, z - 0.21 * s), (x + c * 0.18, y + q * 0.18, z), (x + c * 0.12, y + q * 0.12, z + 0.21 * s)], 0.014 * s, 'metal_dark', seg=4, caps=False)
        turn(p, [(0.05, -0.29), (0.16, -0.26, 1), (0.17, -0.21, 1), (0.10, -0.19)], 'metal_dark', 8, at=at, scale=(s, s, s)); turn(p, [(0.13, 0.17), (0.25, 0.19, 1), (0.23, 0.23), (0.09, 0.36), (0.05, 0.42, 1), (0.0, 0.43)], 'metal_rust', 8, at=at, scale=(s, s, s), tint=(0.5, 0.5, 0.55)); top = 0.42 * s
    elif kind == 'jar':
        turn(p, [(0.001, -0.15), (0.11, -0.14), (0.14, -0.02), (0.11, 0.09), (0.07, 0.13)], 'glow', 8, at=at, tint=g, scale=(s, s, s)); turn(p, [(0.085, 0.12), (0.10, 0.13, 1), (0.10, 0.19, 1), (0.0, 0.20)], 'metal_dark', 8, at=at, scale=(s, s, s)); ring(p, at, (0, 0, 1), 0.135 * s, 0.02, 0.015, seg=8, mat='rope'); top = 0.2 * s
    else:
        turn(p, [(0.0, -0.2), (0.13, -0.2, 1), (0.13, -0.08, 1)], 'metal_rust', 9, at=at, scale=(s, s, s), tint=(0.6, 0.6, 0.6)); turn(p, [(0.115, -0.09), (0.125, 0.0), (0.115, 0.09)], 'glow', 9, at=at, tint=g, scale=(s, s, s), cap=False); turn(p, [(0.13, 0.08, 1), (0.13, 0.17, 1), (0.05, 0.26), (0.0, 0.27)], 'metal_rust', 9, at=at, scale=(s, s, s), tint=(0.6, 0.6, 0.6)); top = 0.26 * s
    if hang: chain(p, (x, y, z + top), (x, y, z + top + hang), 0, 0.075, 0.010)
    if light: sock(p, f'light_{col}', (x, y, z), radius=light[0], intensity=light[1])
    return p

def candle_rack(p, a, b, n=12, length=(0.28, 0.48)):
    """Pole with bundles of dipped candles, hanging by their wicks."""
    a, b = np.array(a, float), np.array(b, float); beam(p, [a, b], 0.06, 0.06, tint=OLD, ends=(1, 1), sag=0.03, c=0.01)
    r = p.r
    for i in range(n):
        q = a + (b - a) * (i + 0.5 + r.uniform(-0.15, 0.15)) / n; q[2] -= 0.03
        for k in range(3):
            o = q + (r.uniform(-0.035, 0.035), (k - 1) * 0.085, 0); L = r.uniform(*length); c = [fine('#F2E2B8'), fine('#E8C98C'), fine('#D98A5A'), fine('#EAD9BE')][int(r.integers(4))]
            p.tube([o + (0, 0, 0.02), o - (0, 0, 0.12)], 0.006, 'rope', seg=3, caps=False); turn(p, [(0.0, -0.12 - L), (0.030, -0.10 - L), (0.034, -0.2 - L * 0.4), (0.018, -0.125), (0.0, -0.12)], 'stone_trim', 8, at=tuple(o), tint=c, calm=(0.4, 0.2, 0.3, 0.3))
    return p

def coil(p, at, R=0.24, n=4, r=0.035):
    """Coiled rope lying flat."""
    a = np.linspace(0, n * 2 * math.pi, n * 9 + 1); P = np.stack([np.cos(a) * R * (1 - 0.05 * (a // (2 * math.pi) % 2)), np.sin(a) * R, a / (2 * math.pi) * r * 1.7 + r], 1) + at; p.tube(P, r, 'rope', seg=5, tint=(0.8, 0.76, 0.7)); return p

def basket(p, at, R=0.24, h=0.26, tint=(0.95, 0.85, 0.65), m=None, handle=False):
    turn(p, [(R * 0.78, 0), (R * 0.82, 0.02, 1), (R * 0.97, h * 0.6), (R, h, 1), (R * 0.9, h, 1), (R * 0.72, 0.04)], 'rope', 10, at=at, tint=tint, m=m, cap=False)
    ring(p, np.array(at) + (0, 0, h), (0, 0, 1), R * 0.96, 0.04, 0.03, 'rope', 10, tint=tint)
    if handle: x, y, z = at; p.tube([(x - R, y, z + h), (x - R * 0.6, y, z + h + R * 0.9), (x + R * 0.6, y, z + h + R * 0.9), (x + R, y, z + h)], 0.018, 'rope', seg=5, tint=tint)
    return p

def pulley(p, at, drop=4.0):
    """Beam with a wheel, rope and basket. at = wall end of the beam."""
    x, y, z = at; beam(p, [(x, y + 0.5, z), (x, y - 0.95, z + 0.05)], 0.15, 0.17, tint=OLD, ends=(0, 1)); turn(p, [(0.03, -0.04), (0.15, -0.045, 1), (0.12, 0), (0.15, 0.045, 1), (0.03, 0.04)], 'metal_dark', 10, at=(x, y - 0.75, z - 0.22), r=(0, 90, 0)); p.tube([(x, y - 0.75, z), (x, y - 0.75, z - 0.24)], 0.02, 'metal_dark', seg=4)
    rope(p, (x, y - 0.89, z - 0.2), (x + 0.05, y - 0.90, z - drop), 0.0, 0.014, 4); rope(p, (x, y - 0.61, z - 0.2), (x + 0.2, y - 0.3, z - drop * 0.9), 0.1, 0.014, 6); basket(p, (x + 0.05, y - 0.90, z - drop - 0.52), 0.26, 0.3, handle=True); return p

def neon(p, pts, col, r=0.022, glass=True, k=1.0, pegs=None):
    """Glowing tube; pegs = y of the board behind it."""
    p.tube(np.asarray(pts, float), r, 'glow', seg=5, tint=K.light(CORE[col], k)); return p

def moth_sign(p, at):
    """Magenta tube bent into a night moth over an iron plate, on a bracket across the alley."""
    x, y, z = at; board = Patch((x, y + 0.5, z - 0.62), (x, y - 0.9, z - 0.62), (x, y - 0.9, z + 0.62), (x, y + 0.5, z + 0.62))
    for s in (-1, 1):
        f = lambda q: np.array([(x + s * 0.07, y - 0.2 + a, z + b) for a, b in q]); out = [(0.0, 0.05), (0.10, 0.22), (0.34, 0.50), (0.58, 0.48), (0.60, 0.18), (0.40, 0.0), (0.12, -0.04), (0.30, -0.14), (0.36, -0.36), (0.22, -0.48), (0.05, -0.22), (0.0, -0.05)]
        for m in (-1, 1): neon(p, f([(a * m, b) for a, b in [tuple(q) for q in smooth_path(np.array(out), 3)[:, :2]]] if False else [(a * m, b) for a, b in _sm(out)]), 'magenta', 0.022)
        neon(p, f([(0, 0.2), (0.0, -0.34)]), 'magenta', 0.03)
        for m in (-1, 1): neon(p, f([(0.02 * m, 0.2), (0.07 * m, 0.34), (0.17 * m, 0.42)]), 'magenta', 0.014)
    turn(p, [(0.0, -0.02), (0.78, -0.02, 1), (0.78, 0.02, 1), (0.0, 0.02)], 'metal_dark', 18, at=(x, y - 0.2, z), r=(0, 90, 0), tint=(0.5, 0.5, 0.6), scale=(1, 1, 1)); beam(p, [(x, y + 1.0, z + 0.86), (x, y - 1.05, z + 0.90)], 0.07, 0.07, 'metal_dark', c=0.01, ends=(1, 1)); [chain(p, (x, y - 0.2 + d, z + 0.86), (x, y - 0.2 + d, z + 0.55), 0, 0.07, 0.01) for d in (-0.5, 0.5)]
    sock(p, 'light_magenta', (x, y - 0.4, z - 0.1), radius=6.5, intensity=0.9); return p

def _sm(q, n=4): a = np.array([(u, v, 0) for u, v in q], float); return [tuple(v[:2]) for v in smooth_path(a, n)]

def tin(p, at, R=0.11, h=0.2, mat='metal_rust', tint=(0.7, 0.7, 0.75), seg=9, m=None, open_=True):
    turn(p, [(R * 0.92, 0), (R * 0.95, 0.01, 1), (R, h * 0.5), (R * 1.02, h, 1), (R * 0.9, h, 1), (R * 0.86, h * 0.7), (0.0, h * 0.68)] if open_ else [(R * 0.92, 0), (R, 0.012, 1), (R, h - 0.012, 1), (R * 0.9, h), (0, h)], mat, seg, at=at, tint=tint, m=m, cap=False); return p

LEAF = ((0.62, 0.85, 0.55), (0.45, 0.72, 0.55), (0.75, 0.85, 0.42))
def sprig(p, at, n=9, L=0.32, droop=0.5, seed=0, tint=LEAF[0], w=0.055):
    """A few fat painted leaves (moss texture), both sides."""
    r = rng(seed + 100); at = np.array(at, float)
    for i in range(n):
        a = i * 2.4 + r.uniform(-0.4, 0.4); l = L * r.uniform(0.6, 1.15); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]) * w * r.uniform(0.8, 1.4); up = r.uniform(0.55, 1.1)
        c = [at + d * l * t * (0.55 + 0.6 * t) + (0, 0, l * (up * t * 1.5 - droop * 1.9 * t * t)) for t in (0, 0.35, 0.72, 1.0)]; V = [c[0] - s * 0.3, c[0] + s * 0.3, c[1] - s, c[1] + s, c[2] - s * 0.8, c[2] + s * 0.8, c[3]]; k = c[1] * 0 + (0, 0, 0.012)
        V = np.array(V + [v - k for v in V]); F = [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)]; F += [tuple(x + 7 for x in f[::-1]) for f in F]; o = r.uniform(0, 2, 2); uv = [(0, 0), (.05, 0), (0, .12), (.08, .12), (0, .24), (.08, .24), (.04, .32)] * 2
        p.mesh(V, F, 'moss', [tuple(np.array(uv[x]) + o) for f in F for x in f], np.array([0, 0, .7, .7, .6, .6, 1] * 2), tint=tuple(np.array(tint) * r.uniform(0.75, 1.1)))
    return p

def tin_plant(p, at, k=0, s=1.0): tin(p, at, 0.12 * s, 0.2 * s, tint=((0.7, 0.75, 0.8), (0.9, 0.6, 0.5), (0.5, 0.7, 0.75))[k % 3]); return sprig(p, np.array(at) + (0, 0, 0.13 * s), 10, 0.36 * s, (0.5, 0.75, 0.35)[k % 3], k, LEAF[k % 3], 0.05 * s)

def barrel(p, at, s=1.0, turn_=0.0, lid=False, tint=(0.8, 0.8, 0.82), lay=False):
    x, y, z = at; r = (90, 0, turn_) if lay else (p.r.uniform(-1.5, 1.5), p.r.uniform(-1.5, 1.5), turn_); q = Part_('b', p)
    n = 11
    for i in range(n):  # staves
        a0, a1 = i / n * 2 * math.pi + 0.012, (i + 1) / n * 2 * math.pi - 0.012; V, F, U, E = [], [], [], []; o = p.r.uniform(0, 2); rows = [(0.29, 0.0), (0.335, 0.22), (0.36, 0.45), (0.335, 0.68), (0.29, 0.9)]
        for R, h in rows: V += [(R * math.cos(a), R * math.sin(a), h) for a in (a0, a1)]
        for j in range(4): F.append((j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2)); U += [(rows[j][1] + o, i * 0.25), (rows[j][1] + o, i * 0.25 + 0.2), (rows[j + 1][1] + o, i * 0.25 + 0.2), (rows[j + 1][1] + o, i * 0.25)]
        V += [(0.24 * math.cos(a), 0.24 * math.sin(a), 0.9) for a in (a0, a1)] + [(0.25 * math.cos(a), 0.25 * math.sin(a), 0.80) for a in (a0, a1)]; F += [(8, 9, 11, 10), (10, 11, 13, 12)]; U += [(0, 0), (0, .2), (.05, .2), (.05, 0)] * 2
        q.mesh(V, F, 'wood_plank', U, [0] * 8 + [1, 1] + [0] * 4, tint=shade(tint, p.r))
    turn(q, [(0.0, 0.83), (0.27, 0.83)], 'wood_plank', 11, cap=False, tint=(0.5, 0.5, 0.55))
    for h, R in ((0.10, 0.312), (0.28, 0.345), (0.63, 0.345), (0.81, 0.312)): ring(q, (0, 0, h), (0, 0, 1), R, 0.055, 0.012, 'metal_rust', 11, tint=(0.55, 0.55, 0.6))
    p.merge(q, mat4((x, y, z - 0.02), r, s)); p.collider('Barrel', (0.65 * s, 0.65 * s, 0.9 * s), (x, y, z)); return p

def Part_(n, p): return kit.Part(n, int(p.r.integers(1e6)))


# ------------------------------------------------------------------ containers and goods
def crate(p, at, size=(0.62, 0.45, 0.30), r=(0, 0, 0), tint=OLD, open_=True, slats=3):
    """Slatted box."""
    w, d, h = size; q = Part_('c', p); t = 0.02
    for s in (-1, 1):
        for i in range(slats): z = h * (i + 0.08) / slats; b = h / slats * 0.84; box(q, (w, t, b), (0, s * (d / 2 - t / 2), z), mat='wood_plank', c=0.006, tint=shade(tint, p.r)); box(q, (t, d - 2 * t, b), (s * (w / 2 - t / 2), 0, z), mat='wood_plank', c=0.006, tint=shade(tint, p.r), grain='y')
        for k in (-1, 1): box(q, (0.05, 0.05, h * 0.98), (s * (w / 2 - 0.04), k * (d / 2 - 0.045), 0), mat='wood_plank', c=0.006, tint=shade(tint, p.r), skip='bt')
    box(q, (w - 0.02, d - 0.02, 0.02), (0, 0, 0.01), mat='wood_plank', c=0.004, tint=tuple(np.array(tint) * 0.6), skip='flrk')
    if not open_:
        for i in range(3): box(q, (w, d / 3 - 0.01, t), (0, (i - 1) * d / 3, h), mat='wood_plank', c=0.006, tint=shade(tint, p.r))
    p.merge(q, mat4(at, r)); return p

def sack(p, at, s=1.0, full=True, tint='#B59A6E', goods=None):
    """Slumped sack: fat foot, creased sides, an open rolled rim or a tied ear."""
    c = cloth(tint); prof = [(0.19, 0.0), (0.285, 0.035), (0.31, 0.13), (0.285, 0.26), (0.235, 0.36), (0.205, 0.42)] + ([(0.235, 0.455, 1), (0.245, 0.49, 1), (0.215, 0.50, 1), (0.18, 0.45)] if goods else [(0.12, 0.47), (0.05, 0.51), (0.045, 0.54), (0.12, 0.62, 1), (0.10, 0.65), (0.0, 0.58)])
    q = Part_('s', p); turn(q, prof, 'cloth_patch', 15, tint=c, cap=False); r = p.r; k = r.uniform(0, 6)
    def slump(V): a = np.arctan2(V[:, 1], V[:, 0]); h = V[:, 2]; f = 1 + 0.055 * np.sin(5 * a + k + h * 4) * np.clip(h * 6, 0, 1) + 0.10 * noise(V * 3.4 + k, 3); return np.stack([V[:, 0] * f * 1.1 + 0.10 * h * h, V[:, 1] * f * 0.92, h * (1 + 0.10 * np.sin(a + k) * np.clip(h * 3, 0, 1))], 1)
    q.deform(slump)
    if goods:
        for i in range(16): a = i * 2.4; R = 0.045 * math.sqrt(i) + 0.01; turn(q, [(0.0, 0.0), (0.045, 0.02), (0.04, 0.05), (0.0, 0.07)], 'stone_trim', 7, at=(R * math.cos(a) + 0.02, R * math.sin(a) * 0.9, 0.44 + 0.05 * (1 - R / 0.2)), tint=shade(fine(goods), r, 0.2), calm=(0.4, 0.2, 0.3, 0.3), cap=False)
    else: ring(q, (0.025, 0, 0.525), (0, 0, 1), 0.05, 0.03, 0.02, 'rope', 7)
    q.W = [w * 0 for w in q.W]; p.merge(q, mat4(at, (r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0, 360)), s)); return p

def bucket(p, at, s=1.0, tint=(0.75, 0.76, 0.8), water=False, r=(0, 0, 0)):
    q = Part_('b', p); turn(q, [(0.11, 0.0), (0.115, 0.012, 1), (0.155, 0.26), (0.165, 0.28, 1), (0.150, 0.28, 1), (0.112, 0.05), (0, 0.05)], 'metal_rust', 11, tint=tint, cap=False); q.tube([(-0.16, 0, 0.25), (-0.13, 0.02, 0.38), (0, 0.03, 0.43), (0.13, 0.02, 0.38), (0.16, 0, 0.25)], 0.010, 'metal_dark', seg=4); p.merge(q, mat4(at, r, s)); return p

def broom(p, foot, head, tint='#C9B27C'):
    a, b = np.array(foot, float), np.array(head, float); d = unit(b - a); p.tube([a + d * 0.3, b], 0.016, 'wood_plank', seg=5, tint=OLD); M = np.eye(4); M[:3, :3] = kit.look_along(d) @ rot(0, 90, 0); M[:3, 3] = a; turn(p, [(0.13, 0.0), (0.10, 0.18), (0.045, 0.34, 1), (0.03, 0.40)], 'rope', 8, m=M, tint=(1.0, 0.9, 0.7), scale=(1.4, 0.6, 1)); return p

SMOOTH = (0.4, 0.2, 0.3, 0.3); PANE = (0.39, 0.31, 0.22, 0.16)
def veg(p, at, kind, s=1.0):
    r = p.r; x = (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 360)); q = Part_('v', p)
    if kind == 'squash':
        turn(q, [(0.0, 0.0), (0.06, 0.004), (0.098, 0.03), (0.107, 0.058), (0.092, 0.088), (0.052, 0.104), (0.018, 0.096), (0.0, 0.09)], 'stone_trim', 20, tint=fine(('#D08A45', '#C9973F', '#B8683A')[int(r.integers(3))]), calm=SMOOTH, cap=False); V = q.V[-1]; a = np.arctan2(V[:, 1], V[:, 0]); V[:, :2] *= (1 + 0.07 * np.cos(a * 5))[:, None]; q.tube([(0, 0, 0.09), (0.012, 0, 0.14)], 0.012, 'wood_plank', seg=4)
    elif kind == 'turnip': turn(q, [(0.0, -0.09), (0.012, -0.05), (0.05, 0.0), (0.062, 0.045), (0.03, 0.085), (0.0, 0.09)], 'stone_trim', 11, tint=fine('#A5667A'), calm=SMOOTH, cap=False); sprig(q, (0, 0, 0.08), 4, 0.16, 0.2, int(r.integers(99)), LEAF[1], 0.022)
    elif kind == 'root': P = [(0, 0, 0), (0.015, 0.005, 0.10), (-0.01, 0.01, 0.20), (0.01, 0, 0.29)]; q.tube(P, [0.030, 0.036, 0.024, 0.006], 'stone_trim', seg=6, tint=fine(('#C98A5A', '#D9C49A', '#8E6A9A')[int(r.integers(3))])); x = (90 + r.uniform(-8, 8), r.uniform(-10, 10), r.uniform(-25, 25))
    elif kind == 'shroom': turn(q, [(0.022, 0.0), (0.018, 0.07), (0.075, 0.062, 1), (0.066, 0.095), (0.03, 0.125), (0, 0.13)], 'stone_trim', 8, tint=fine(('#C9705A', '#7E9C93', '#D9C49A')[int(r.integers(3))]), calm=SMOOTH, cap=False)
    elif kind == 'cabbage':
        turn(q, [(0.0, 0.0), (0.07, 0.02), (0.095, 0.075), (0.088, 0.11), (0.06, 0.145), (0.0, 0.16)], 'moss', 12, tint=(0.62, 0.86, 0.60), cap=False); V = q.V[-1]; V *= (1 + 0.16 * noise(V * 16, 2))[:, None]
    else: turn(q, [(0.0, 0.0), (0.045, 0.012), (0.056, 0.05), (0.036, 0.095), (0.0, 0.11)], 'stone_trim', 10, tint=fine(('#E8D8B6', '#9FBFB5', '#D9B98C')[int(r.integers(3))]), calm=SMOOTH, cap=False)
    p.merge(q, mat4(at, x, s * r.uniform(0.88, 1.15))); return p

def fish(p, at, L=0.42, tint='#8FA5A0', yaw=0.0):
    """Dried fish, hanging by the tail."""
    q = Part_('f', p); turn(q, [(0.0, -L), (0.035, -L * 0.88), (0.062, -L * 0.6), (0.045, -L * 0.3), (0.014, -L * 0.1), (0.012, 0.0)], 'copper_green', 7, tint=tone(tint, 'copper_green'), scale=(1, 0.35, 1), cap=False)
    V = np.array([(-0.012, 0, -0.05), (0.012, 0, -0.05), (0.075, 0.004, 0.06), (0.0, 0, 0.02), (-0.075, -0.004, 0.06)]); F = [(0, 1, 3), (1, 2, 3), (0, 3, 4)]; q.mesh(V, F + [f[::-1] for f in F], 'copper_green', [(0, 0)] * 18, tint=tone(tint, 'copper_green')); q.tube([(0, 0, 0.02), (0, 0, 0.12)], 0.006, 'rope', seg=3, caps=False); p.merge(q, mat4(at, (p.r.uniform(-6, 6), p.r.uniform(-4, 4), yaw))); return p

def scales(p, at, s=1.0):
    q = Part_('sc', p); turn(q, [(0.12, 0), (0.13, 0.02, 1), (0.05, 0.05), (0.018, 0.10), (0.016, 0.46), (0.03, 0.48, 1), (0, 0.51)], 'gold_aged', 8, tint=(0.8, 0.75, 0.7), cap=False); beam(q, [(-0.27, 0, 0.47), (0.27, 0, 0.42)], 0.02, 0.03, 'gold_aged', c=0.005, step=9)
    for x, z in ((-0.26, 0.47), (0.26, 0.42)):
        turn(q, [(0.0, 0.0), (0.09, 0.015), (0.125, 0.045, 1), (0.115, 0.045, 1), (0.0, 0.012)], 'gold_aged', 9, at=(x, 0, z - 0.30), tint=(0.8, 0.75, 0.7), cap=False); [q.tube([(x, 0, z), (x + 0.115 * math.cos(a), 0.115 * math.sin(a), z - 0.255)], 0.004, 'metal_dark', seg=3, caps=False) for a in (0.5, 2.6, 4.7)]
    p.merge(q, mat4(at, (0, 0, p.r.uniform(-30, 30)), s)); return p

def jar(p, at, h=0.24, R=0.075, col='#7DF0C0', k=0.30):
    turn(p, [(0.0, 0), (R * 0.95, 0.005), (R, h * 0.5), (R * 0.9, h * 0.82), (R * 0.62, h * 0.9)], 'glass_window', 8, at=at, tint=K.pane(col, 0.55 + k), calm=PANE, cap=False); turn(p, [(R * 0.7, h * 0.88), (R * 0.75, h * 0.9, 1), (R * 0.72, h * 1.02, 1), (0, h * 1.04)], 'metal_rust', 8, at=at, tint=(0.6, 0.6, 0.65), cap=False); return p

def sign(p, at, cell, r=(0, 0, 0), size=0.72, bracket=0.55, tint=(0.95, 0.95, 0.95)):
    """Painted picture sign hanging from an iron arm. at = wall end of the arm; the arm runs along local -y, the board faces +-x."""
    q = Part_('sg', p); s = size; y0 = -0.16; u, v = cell[0] * 0.5, cell[1] * 0.5; w = s / 2; yc = y0 - w; z0 = -0.16 - s
    for d, o in ((0.025, 1), (-0.025, -1)):
        c = [(d, yc + o * -w, z0), (d, yc + o * w, z0), (d, yc + o * w, z0 + s), (d, yc + o * -w, z0 + s)]; quad(q, c, [(u + .01, v + .01), (u + .49, v + .01), (u + .49, v + .49), (u + .01, v + .49)], 'sign_atlas', tint=tint)
    for z in (z0 - 0.02, z0 + s - 0.02): box(q, (0.075, s + 0.10, 0.055), (0, yc, z), mat='wood_beam', c=0.010, grain='y', tint=OLD)
    for y in (yc - w - 0.02, yc + w + 0.02): box(q, (0.07, 0.05, s), (0, y, z0), mat='wood_beam', c=0.010, tint=OLD)
    beam(q, [(0, 0.08, 0), (0, yc - w - 0.12, 0.03)], 0.045, 0.055, 'metal_dark', c=0.008, ends=(0, 1)); q.tube([(0, 0.02, -0.42), (0, -0.16, -0.18), (0, -0.40, 0.0)], 0.016, 'metal_dark', seg=5)
    for y in (yc - w * 0.7, yc + w * 0.7): chain(q, (0, y, 0.0), (0, y, z0 + s + 0.03), 0, 0.06, 0.009)
    p.merge(q, mat4(at, r)); return p

def tank(p, at, R=0.85, h=1.5, tint=(0.62, 0.62, 0.68), legs=1.0, lid=True, mat='metal_rust', gauge=True):
    """Water tank on a trestle. at = ground point."""
    x, y, z = at; r = p.r
    if legs:
        for a in range(4): c, s = math.cos(math.radians(45 + 90 * a)) * R * 0.95, math.sin(math.radians(45 + 90 * a)) * R * 0.95; beam(p, [(x + c * 1.12, y + s * 1.12, z - 0.1), (x + c * 0.96, y + s * 0.96, z + legs)], 0.17, 0.17, tint=OLD)
        for k in (-1, 1): beam(p, [(x - R * 1.05, y + k * R * 0.62, z + legs + 0.02), (x + R * 1.05, y + k * R * 0.62, z + legs + 0.02)], 0.17, 0.18, tint=OLD, ends=(1, 1)); beam(p, [(x - R * 0.72, y + k * R * 0.72, z + 0.15), (x + R * 0.7, y + k * R * 0.7, z + legs - 0.1)], 0.09, 0.10, tint=OLD, ends=(1, 1))
        for i in range(5): beam(p, [(x - R * 0.9 + i * R * 0.45, y - R, z + legs + 0.13), (x - R * 0.9 + i * R * 0.45, y + R, z + legs + 0.13)], 0.24, 0.05, 'wood_plank', tint=shade(OLD, r), ends=(2, 2), step=9)
    b = z + legs + (0.16 if legs else 0); turn(p, [(R * 0.97, 0.0), (R, 0.03, 1), (R * 1.01, h * 0.33), (R, h * 0.66), (R, h - 0.02, 1), (R * 0.98, h)], mat, 18, at=(x, y, b), tint=tint, cap=not lid)
    for f in (0.06, 0.36, 0.68, 0.95): ring(p, (x, y, b + h * f), (0, 0, 1), R * 1.0, 0.09, 0.025, 'metal_dark', 18)
    if lid: turn(p, [(R * 1.07, 0.0), (R * 1.10, 0.03, 1), (R * 0.6, 0.26), (0.12, 0.42), (0.10, 0.5, 1), (0, 0.52)], 'metal_rust', 16, at=(x, y, b + h), tint=tuple(np.array(tint) * 0.85), cap=False)
    if gauge: p.tube([(x + 0.1, y - R - 0.05, b + 0.2), (x + 0.1, y - R - 0.05, b + h * 0.85)], 0.022, 'glass_window', seg=5, tint=K.pane('#4FC09A', 0.7), uv_scale=0.0001); p.UV[-1] = np.array(p.UV[-1]) * 0 + (0.5, 0.4); [ring(p, (x + 0.1, y - R - 0.05, b + q), (0, 0, 1), 0.022, 0.06, 0.02, 'gold_aged', 7) for q in (0.2, h * 0.85)]
    return p

def valve(p, at, r=(90, 0, 0), R=0.11):
    q = Part_('va', p); q.tube([(math.cos(a) * R, math.sin(a) * R, 0.10) for a in np.linspace(0, 2 * math.pi, 11)], 0.014, 'metal_rust', seg=5, caps=False, tint=(0.95, 0.6, 0.5)); [q.tube([(0, 0, 0.10), (math.cos(a) * R, math.sin(a) * R, 0.10)], 0.010, 'metal_rust', seg=4, caps=False, tint=(0.95, 0.6, 0.5)) for a in (0, 2.09, 4.19)]; q.tube([(0, 0, -0.02), (0, 0, 0.12)], 0.02, 'metal_dark', seg=5); p.merge(q, mat4(at, r)); return p

def birdcage(p, at, s=1.0):
    q = Part_('bc', p); turn(q, [(0.0, 0), (0.17, 0.0, 1), (0.17, 0.03, 1), (0, 0.035)], 'gold_aged', 10, tint=(0.7, 0.68, 0.65), cap=False); [q.tube([(0.16 * math.cos(a), 0.16 * math.sin(a), 0.02), (0.165 * math.cos(a), 0.165 * math.sin(a), 0.26), (0.10 * math.cos(a), 0.10 * math.sin(a), 0.38), (0, 0, 0.43)], 0.006, 'gold_aged', seg=3, caps=False, tint=(0.8, 0.75, 0.7)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]]
    q.tube([(-0.12, 0, 0.16), (0.12, 0, 0.16)], 0.008, 'wood_plank', seg=4); turn(q, [(0, 0.17), (0.035, 0.20), (0.03, 0.25), (0.0, 0.28)], 'stone_trim', 6, tint=fine('#7E9C93'), calm=SMOOTH, cap=False); q.tube([(0, 0, 0.42), (0, 0, 0.62)], 0.006, 'metal_dark', seg=4); p.merge(q, mat4(at, (0, 0, 0), s)); return p

def vane(p, at, kind=0, yaw=20):
    """Wind vane cut from sheet: 0 eel, 1 snail-like curl."""
    q = Part_('wv', p); q.tube([(0, 0, -0.3), (0, 0, 0.75)], 0.022, 'metal_dark', seg=5); P = Patch((-0.5, 0, 0.6), (0.5, 0, 0.6), (0.5, 0, 1.1), (-0.5, 0, 1.1)); out = [(0.0, 0.18), (0.14, 0.10), (0.40, 0.16), (0.62, 0.10), (0.86, 0.02), (0.80, 0.16), (1.0, 0.20), (0.84, 0.26), (0.62, 0.24), (0.42, 0.32), (0.16, 0.30)]
    plate(q, P, [out], 0.012, 'metal_rust', c=0.006, back=0.0, grid=0, both=True, tint=(0.6, 0.6, 0.65)); p.merge(q, mat4(at, (3, 0, yaw))); return p


# ------------------------------------------------------------------ cloth and lines
def hanging(p, P, w, h, tint, sway=0.8, folds=2, seed=0, kind='sheet', nx=6, ny=5):
    """Cloth hanging from the two points P[0] -> P[1] (its upper corners). Paint.A is the sway weight."""
    a, b = np.array(P[0], float), np.array(P[1], float); d = unit((b - a) * (1, 1, 0)); n = np.cross(d, (0, 0, 1)); r = rng(seed + 5); ph = r.uniform(0, 6); L = np.linalg.norm(b - a); ox, oy = (CALM[0], CALM[1]) if r.random() < 0.45 and w < 0.8 else r.uniform(0, 2, 2)
    def strip(u0, u1, v0, v1, top=None, nx=nx, ny=ny, flare=0.0):
        U, V = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); u = u0 + (u1 - u0) * U; v = v0 + (v1 - v0) * V; x = u + (u - (u0 + u1) / 2) * flare * V; pos = a + np.multiply.outer(x, d) + np.multiply.outer(x / max(L, 1e-6), np.array((0, 0, b[2] - a[2]))) + np.multiply.outer(v, (0, 0, -1.0)); amp = 0.05 * (0.3 + V); pos = pos + (np.sin(u * folds * 6.28 / max(w, .1) + ph) * amp + 0.03 * np.sin(v * 5 + ph))[..., None] * n
        m = nx + 1; F = [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(ny) for i in range(nx)]; uv = np.stack([u + ox, oy - v], -1).reshape(-1, 2); G = np.zeros(U.shape); G[-1] = 0.8; p.mesh(pos.reshape(-1, 3), F, 'cloth_patch', [tuple(uv[i]) for f in F for i in f], G.ravel(), tint=cloth(tint), wear=(np.clip(v / max(h, .1), 0, 1) ** 1.4 * sway).ravel())
    if kind == 'sheet': strip(0, w, 0, h)
    elif kind == 'shirt': strip(w * 0.22, w * 0.78, 0, h, nx=4, flare=0.12); strip(0.0, w * 0.25, 0.02, h * 0.62, nx=2, ny=3); strip(w * 0.75, w, 0.02, h * 0.62, nx=2, ny=3)
    elif kind == 'trousers': strip(0, w, 0, h * 0.3, nx=4, ny=2); strip(0, w * 0.47, h * 0.28, h, nx=2, ny=4); strip(w * 0.53, w, h * 0.28, h, nx=2, ny=4)
    elif kind == 'sock': strip(0, w, 0, h, nx=2, ny=3)
    return p

def line(p, a, b, items, sag=0.35, rad=0.014, seed=0, pegs=True):
    """Washing line. items: (position 0..1, width, height, colour, kind)."""
    P = rope(p, a, b, sag, rad, 15); at = lambda t: np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)]); L = np.linalg.norm(np.array(b) - np.array(a))
    for i, (t, w, h, c, k) in enumerate(items):
        q0, q1 = at(t), at(min(1, t + w / L)); hanging(p, (q0, q1), w, h, c, seed=seed + i, kind=k)
        if pegs:
            for q in ((q0 * 0.88 + q1 * 0.12), (q0 * 0.12 + q1 * 0.88)): box(p, (0.022, 0.022, 0.10), tuple(q - (0, 0, 0.055)), mat='wood_plank', c=0.004, tint=(1, 0.95, 0.85))
    return p

def hang_coil(p, at, R=0.2):
    a = np.linspace(0, 3 * 2 * math.pi, 28); x, y, z = at; p.tube(np.stack([x + np.sin(a) * R * 0.75, y + 0.02 * a / 6.28, z - R * 1.1 - np.cos(a) * R * 1.15], 1), 0.026, 'rope', seg=4, tint=(0.8, 0.76, 0.7)); return p

def hang_net(p, a, b, drop=1.4, n=11, m=5):
    """Fishing net hung up to dry."""
    a, b = np.array(a, float), np.array(b, float); q = lambda u, v: a + (b - a) * u - np.array((0, 0, drop * v * (0.75 + 0.35 * math.sin(u * 9.0)) + 0.1 * math.sin(math.pi * u))) + np.array((0, -0.05 - 0.06 * math.sin(u * 14 + v * 2), 0))
    p.tube([q(i / 10, 0) for i in range(11)], 0.022, 'rope', seg=4)
    for i in range(-m, n + 1):
        for s in (1, -1):
            P = [q((i + (j if s > 0 else m - j)) / n, j / m) for j in range(m + 1) if 0 <= (i + (j if s > 0 else m - j)) <= n]
            if len(P) > 1: p.tube(P, 0.009, 'rope', seg=3, caps=False, tint=(0.6, 0.66, 0.66))
    for i in range(6): turn(p, [(0, -0.05), (0.05, 0), (0, 0.05)], 'stone_trim', 6, at=tuple(q(i / 5, 0.03)), tint=fine('#C98A5A'), calm=SMOOTH)
    return p

def board(p, at, cell, size=0.62, tint=(0.8, 0.8, 0.8)):
    """Picture sign nailed flat to a wall."""
    x, y, z = at; w = size / 2; u, v = cell[0] * 0.5, cell[1] * 0.5; quad(p, [(x - w, y - 0.05, z), (x + w, y - 0.05, z), (x + w, y - 0.05, z + size), (x - w, y - 0.05, z + size)], [(u + .01, v + .01), (u + .49, v + .01), (u + .49, v + .49), (u + .01, v + .49)], 'sign_atlas', tint=tint)
    for d in (-0.03, size - 0.03): box(p, (size + 0.12, 0.10, 0.06), (x, y - 0.03, z + d), (0, p.r.uniform(-1.5, 1.5), 0), mat='wood_beam', c=0.01, tint=OLD)
    for d in (-w - 0.02, w + 0.02): box(p, (0.055, 0.09, size), (x + d, y - 0.03, z), mat='wood_beam', c=0.01, tint=OLD)
    return p

def cowl(p, at, R=0.26, gap=0.12, mat='metal_rust', tint=(0.6, 0.6, 0.65)):
    """Rain hat on a stove pipe, on three pins. at = top of the pipe."""
    x, y, z = at; turn(p, [(0.0, gap + 0.05), (R * 0.96, gap), (R, gap + 0.025, 1), (R * 0.5, gap + 0.13), (0.0, gap + 0.20)], mat, 10, at=at, tint=tint, cap=False)
    for a in (0.3, 2.4, 4.5): p.tube([(x + R * 0.45 * math.cos(a), y + R * 0.45 * math.sin(a), z - 0.12), (x + R * 0.6 * math.cos(a), y + R * 0.6 * math.sin(a), z + gap + 0.03)], 0.012, 'metal_dark', seg=4)
    return p


# ------------------------------------------------------------------ people, only as painted shapes behind lit glass
FIGURES = dict(  # outlines in metres, feet line at 0, counter-clockwise
    work=[(-0.27, 0.0), (0.23, 0.0), (0.24, 0.20), (0.21, 0.36), (0.34, 0.31), (0.50, 0.33), (0.60, 0.39), (0.58, 0.45), (0.48, 0.42), (0.36, 0.42), (0.25, 0.53), (0.17, 0.60), (0.18, 0.65), (0.25, 0.66), (0.26, 0.72), (0.30, 0.755), (0.265, 0.80), (0.29, 0.83), (0.19, 0.855), (0.17, 0.92), (0.06, 0.955), (-0.05, 0.92), (-0.09, 0.83), (-0.15, 0.80), (-0.17, 0.74), (-0.12, 0.70), (-0.04, 0.70), (-0.05, 0.62), (-0.17, 0.55), (-0.26, 0.40), (-0.30, 0.20)],
    reach=[(-0.26, 0.0), (0.24, 0.0), (0.25, 0.30), (0.24, 0.50), (0.31, 0.62), (0.40, 0.80), (0.47, 0.98), (0.46, 1.08), (0.40, 1.07), (0.38, 0.98), (0.29, 0.82), (0.20, 0.70), (0.11, 0.70), (0.10, 0.76), (0.15, 0.80), (0.17, 0.88), (0.24, 0.93), (0.12, 0.97), (0.10, 1.05), (-0.02, 1.08), (-0.12, 1.03), (-0.14, 0.94), (-0.12, 0.84), (-0.07, 0.77), (-0.09, 0.70), (-0.22, 0.64), (-0.29, 0.50), (-0.33, 0.26), (-0.31, 0.08)],
    lean=[(-0.38, 0.0), (0.36, 0.0), (0.37, 0.07), (0.24, 0.12), (0.27, 0.30), (0.22, 0.44), (0.08, 0.50), (0.07, 0.55), (0.14, 0.62), (0.15, 0.74), (0.09, 0.83), (0.02, 0.86), (0.03, 0.93), (-0.04, 0.95), (-0.08, 0.89), (-0.06, 0.85), (-0.13, 0.78), (-0.14, 0.64), (-0.07, 0.55), (-0.08, 0.50), (-0.22, 0.44), (-0.28, 0.30), (-0.25, 0.12), (-0.39, 0.07)])
def figure(p, at, kind, s=1.0, flip=False, rim='#A8481A', ink=(0.36, 0.25, 0.23), side=0.018):
    """Somebody between the lamp and the window: a dark shape with a thin warm edge on the side of the light. at = matrix or point, 1 cm in front of the glass, front = -y."""
    m = np.asarray(at, float) if np.ndim(at) == 2 else mat4(at); Q = np.array(FIGURES[kind], float) * s; Q[:, 0] *= -1 if flip else 1; Q = Q[::-1] if flip else Q; T = geometry.tessellate_polygon([[(x, z, 0) for x, z in Q]])
    F = [tuple(f) if K._area(Q[list(f)]) > 0 else tuple(f)[::-1] for f in T]
    for y, off, c in ((0.0, (0, 0), rim), (-0.006, (side, -0.6 * side), ink)): X = Q + off; X[:, 1] = np.where(Q[:, 1] < 0.02, Q[:, 1], X[:, 1]); p.mesh(np.c_[X[:, 0], np.full(len(X), y), X[:, 1]], F, 'glass_window' if c == rim else 'metal_dark', [(0.40 + 0.18 * (X[i, 0] / s + 0.5), 0.31 + 0.13 * X[i, 1] / s) for f in F for i in f], tint=K.pane(c, 0.9) if c == rim else c, m=m)
    return p

def cart(p, m, load=True, tint=(0.80, 0.80, 0.82)):
    """Two-wheeled hand cart resting on its leg. Local x = its length, handles towards -x."""
    q = Part_('ct', p); r = p.r; R = 0.40; tl = -5; B = mat4((0, 0, 0.52), (0, tl, 0)); b = kit.Part('cb', 3)
    for y in (-0.33, 0.33): beam(b, [(-1.45, y, -0.03), (0.72, y, 0.0)], 0.065, 0.085, tint=shade(tint, r), ends=(1, 1), step=9, c=0.012)
    for i in range(5): box(b, (0.26, 0.80, 0.03), (-0.52 + i * 0.27, 0, 0.045), mat='wood_plank', c=0.008, grain='y', tint=shade(tint, r, 0.2))
    for y in (-0.40, 0.40):
        for i in range(2): box(b, (1.36, 0.028, 0.115), (0.02, y, 0.08 + i * 0.13), (0, r.uniform(-1.5, 1.5), 0), mat='wood_plank', c=0.007, tint=shade(tint, r, 0.2))
        for x in (-0.55, 0.05, 0.62): box(b, (0.05, 0.05, 0.40), (x, y * 1.06, -0.02), mat='wood_plank', c=0.008, tint=shade(tint, r), skip='bt')
    box(b, (0.028, 0.80, 0.24), (0.68, 0, 0.08), mat='wood_plank', c=0.007, grain='y', tint=shade(tint, r)); q.merge(b, B, vary=False)
    for y in (-0.52, 0.52):
        a = np.linspace(0, 2 * math.pi, 15); C = np.array((0.12, y, R)); q.tube([C + (R * 0.92 * math.cos(t), 0, R * 0.92 * math.sin(t)) for t in a], 0.040, 'wood_beam', seg=5, caps=False, tint=shade(tint, r)); ring(q, C, (0, 1, 0), R * 0.965, 0.05, 0.022, 'metal_dark', 14); turn(q, [(0.0, -0.09), (0.07, -0.09), (0.085, -0.05, 1), (0.085, 0.05, 1), (0.07, 0.09), (0, 0.09)], 'wood_beam', 8, at=tuple(C), r=(90, 0, 0), tint=tint)
        for i in range(7): t = i / 7 * 2 * math.pi + 0.3; beam(q, [C + (0.06 * math.cos(t), 0, 0.06 * math.sin(t)), C + (R * 0.92 * math.cos(t), 0, R * 0.92 * math.sin(t))], 0.034, 0.045, up=(0, 1, 0), tint=shade(tint, r), ends=(0, 0), step=9, c=0.008)
    q.tube([(0.12, -0.56, R), (0.12, 0.56, R)], 0.028, 'metal_dark', seg=6); beam(q, [(-0.70, 0.0, 0.46), (-0.76, 0.0, 0.0)], 0.06, 0.06, tint=tint, ends=(0, 2), step=9)
    if load: sack(q, (0.36, 0.12, 0.62), 0.78, tint='#9C8A6C'); chest(q, (-0.20, -0.06, 0.58), (0.52, 0.46, 0.32), (0, tl, 6)); chest(q, (-0.17, -0.02, 0.905), (0.42, 0.36, 0.24), (0, tl, -10))
    p.merge(q, m); return p

def chest(p, at, size=(0.5, 0.4, 0.3), r=(0, 0, 0), tint=OLD):
    """Closed crate for the distance: boards as whole boxes, two battens. A fifth of crate()."""
    w, d, h = size; q = Part_('ch', p); [box(q, (w, d, h / 2 - 0.004), (0, 0, i * h / 2), mat='wood_plank', c=0.009, tint=shade(tint, p.r, 0.2), skip='b' if i else 'bt') for i in (0, 1)]
    for x in (-w * 0.38, w * 0.38): box(q, (0.06, d + 0.03, h + 0.012), (x, 0, 0), mat='wood_plank', c=0.007, tint=shade(tint, p.r), skip='brl')
    p.merge(q, mat4(at, r)); return p

def mallet(p, head, foot, tint=OLD):
    """Cooper's mallet leaning on something: head at the ground end."""
    a, b = np.array(head, float), np.array(foot, float); d = unit(b - a); p.tube([a - d * 0.05, b], 0.017, 'wood_plank', seg=6, tint=(1, 0.95, 0.9)); M = np.eye(4); M[:3, :3] = kit.look_along(np.cross(d, (0, 0, 1)), d) @ rot(0, 90, 0); M[:3, 3] = a
    turn(p, [(0.0, -0.13), (0.062, -0.13), (0.070, -0.115, 1), (0.074, 0.0), (0.070, 0.115, 1), (0.062, 0.13), (0, 0.13)], 'wood_beam', 10, m=M, tint=(1, 0.95, 0.88), cap=False); [ring(p, a + M[:3, 2] * k, M[:3, 2], 0.070, 0.022, 0.006, 'metal_dark', 10) for k in (-0.085, 0.085)]; return p

def bottle(p, at, h=0.30, R=0.062, col='#C9A6FF', k=0.35):
    """Corked bottle with a faintly glowing liquid."""
    turn(p, [(0.0, 0), (R * 0.95, 0.004), (R, h * 0.10), (R, h * 0.36)], 'glow', 10, at=at, tint=K.light(col, k), cap=False); turn(p, [(R, h * 0.36), (R, h * 0.44), (R * 0.72, h * 0.61), (R * 0.32, h * 0.70), (R * 0.30, h * 0.90), (R * 0.42, h * 0.92, 1), (R * 0.40, h * 0.96, 1)], 'glass_window', 10, at=at, tint=K.pane('#4A3F78', 0.7), calm=PANE, cap=False); turn(p, [(R * 0.27, h * 0.94), (R * 0.30, h * 1.05, 1), (0, h * 1.06)], 'wood_plank', 7, at=at, tint=(1, 0.9, 0.8), cap=False); return p
