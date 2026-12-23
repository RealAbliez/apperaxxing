"""Cheap but painterly building parts for everything that is seen from 15 m to 300 m: crooked stacked houses, lanterns, ropes, old masonry.

A house is planned first (plan_house) and then built in any level of detail (build_house), so near and far versions always agree.
Local space: metres, z up, the front faces -y, the foot is at z = 0 (walls go 1 m into the ground).
"""
import math, sys
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib'); sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/undercity')
import numpy as np
import kit
from kit import mat4, rot, rng
import parts as pt
from parts import Patch, lin, tone, light, pane, unit

LAY = pt.LAY; U = LAY['undercity']
AMBERS = ['#FFC070', '#FFB050', '#FFD08A', '#FF9A3C', '#FFDCA0']
OTHER = {'green': '#7CF08A', 'magenta': '#F060B0', 'violet': '#A880F0'}
WALLS = [('wood_plank', '#6A5142'), ('wood_plank', '#5B4B48'), ('wood_plank', '#7A5C44'), ('plaster_grime', '#A08F78'), ('plaster_grime', '#8A7A72'), ('plaster_grime', '#7F8478'), ('metal_rust', '#8C5434'), ('metal_rust', '#6E5048'), ('brick_soot', '#7A5A50')]
ROOFS = [('shingle_scrap', '#6A5650'), ('shingle_scrap', '#4F5A60'), ('shingle_scrap', '#7C6048'), ('shingle_scrap', '#5C4A5C'), ('metal_rust', '#9A5A36'), ('metal_rust', '#7A6458'), ('metal_rust', '#5F7A72')]
WOOD = (0.62, 0.64, 0.70)

def tn(mat, h): return tuple(np.clip(np.asarray(lin(h)) / np.asarray(lin(pt.BASE.get(mat, '#808080'))), 0.05, 1.0))


# ------------------------------------------------------------------ small helpers
def sheet(p, P, mat, tint, nu=None, nv=None, d=0.0, area=None, wear=0.0, turn=None, edge=0.0, G=None, uv0=None, rnd=None):
    """Plain painted surface on a patch, UV in metres. turn = grain runs up the wall."""
    a0, b0, a1, b1 = area or (0, 0, P.W, P.H); w, h = a1 - a0, b1 - b0; nu = nu or max(1, int(round(w / 2.4))); nv = nv or max(1, int(round(h / 1.8))); u, v = np.meshgrid(np.linspace(a0, a1, nu + 1), np.linspace(b0, b1, nv + 1)); V = P(u.ravel(), v.ravel(), d)
    turn = mat in ('wood_plank', 'wood_beam') if turn is None else turn; o = p.r.uniform(0, 4, 2) if uv0 is None else np.asarray(uv0); q = np.stack([u.ravel(), v.ravel()], 1) - (a0, b0) + o; q = q[:, ::-1] if turn else q; F, UV = [], []
    for j in range(nv):
        for i in range(nu): k = j * (nu + 1) + i; f = (k, k + 1, k + nu + 2, k + nu + 1); F.append(f); UV += [q[x] for x in f]
    g = np.full(len(V), edge) if G is None else G(u.ravel() / P.W, v.ravel() / P.H); p.mesh(V, F, mat, UV, g, tint, p.r.random() if rnd is None else rnd, wear); return p

def quadbox(p, c8, mat, tint=(1, 1, 1), skip='b', G=0.0, wear=0.0):
    """Six plain faces, 2 triangles each: for the far version and for things thinner than a pixel."""
    C = np.asarray(c8, float); F, UV = [], []
    for n, (q, ax) in pt._BOX.items():
        if n in skip: continue
        P = C[list(q)]; w, h = np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[3] - P[0]); F.append(q); o = p.r.uniform(0, 3, 2); r = np.array([(0, 0), (w, 0), (w, h), (0, h)]); UV += list((r if w >= h else r[:, ::-1]) + o)
    p.mesh(C, F, mat, UV, np.full(8, G), tint, p.r.random(), wear); return p

def corners(x, y, z0, z1, X=None, Y=None, o=(0, 0), O=None):
    X = x if X is None else X; Y = y if Y is None else Y; O = o if O is None else O
    return np.array([(o[0] - x, o[1] - y, z0), (o[0] + x, o[1] - y, z0), (o[0] + x, o[1] + y, z0), (o[0] - x, o[1] + y, z0), (O[0] - X, O[1] - Y, z1), (O[0] + X, O[1] - Y, z1), (O[0] + X, O[1] + Y, z1), (O[0] - X, O[1] + Y, z1)], float)

def bar(p, a, b, w, h=None, mat='wood_beam', tint=WOOD, up=(0, 0, 1), c=0.022, skip='', lod=0):
    """Straight squared timber from a to b with a painted edge."""
    a, b = np.asarray(a, float), np.asarray(b, float); h = w if h is None else h; M = kit.look_along(b - a, up); L = np.linalg.norm(b - a); C = corners(L / 2, w / 2, -h / 2, h / 2) + p.r.uniform(-1, 1, (8, 3)) * 0.012; m = np.eye(4); m[:3, :3] = M; m[:3, 3] = (a + b) / 2
    if lod: return quadbox(p, C @ M.T + (a + b) / 2, mat, tint, skip, 0.25)
    return pt.hexa(p, C, mat, c, 'x', skip, m, tint=pt.shade(tint, p.r))


# ------------------------------------------------------------------ lamps and lines
def lantern(p, at, col='#FFB860', size=0.5, k=1.0, cap=True):
    """Fat little lamp: glowing body, iron hood. 34 triangles."""
    x, y, z = at; s = size / 2; pt.quad; C = corners(s * 0.55, s * 0.55, z - size, z - 0.12 * size, s * 0.8, s * 0.8, (x, y)); quadbox(p, C, 'glow', light(col, k), 't')
    if cap: quadbox(p, corners(s * 1.05, s * 1.05, z - 0.14 * size, z + 0.22 * size, s * 0.2, s * 0.2, (x, y)), 'metal_dark', (0.8, 0.8, 0.8), '', 0.4)
    if size >= 0.5: cage(p, at, size)
    return p

def cage(p, at, size):
    """Iron corner bars, a belt and a foot for lamps that are seen from close by."""
    x, y, z = at; s = size / 2; b, t = s * 0.55 + 0.012, s * 0.8 + 0.012; z0, z1 = z - size, z - 0.12 * size; w = 0.022 + size * 0.02; e = lambda h: b + (t - b) * h
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): quadbox(p, corners(w, w, z0 - 0.02, z1 + 0.02, w, w, (x + i * b, y + j * b), (x + i * t, y + j * t)), 'metal_dark', (0.9, 0.9, 0.9), 'bt', 0.5)
    quadbox(p, corners(b + 0.03, b + 0.03, z0 - 0.07, z0 + 0.015, o=(x, y)), 'metal_dark', (0.8, 0.8, 0.8), '', 0.5); h = 0.56; r = e(h); zz = z0 + (z1 - z0) * h
    for i, j in ((0, -1), (1, 0), (0, 1), (-1, 0)): quadbox(p, corners(r + w if i == 0 else w * 0.8, r + w if j == 0 else w * 0.8, zz - w * 0.8, zz + w * 0.8, o=(x + i * r, y + j * r)), 'metal_dark', (0.9, 0.9, 0.9), '', 0.5)
    return p

def lamp_line(p, a, b, sag=1.2, every=2.4, r=0.035, cols=('#FFB860',), size=0.42, light_every=3, name='string', intensity=0.8, radius=6.0, n=12):
    """Rope with lanterns. Every few lanterns there is one baked light."""
    P = pt.rope(p, a, b, sag, r, n, seg=4); q = kit.resample(P, every)[1:-1]
    for i, o in enumerate(q):
        c = cols[int(p.r.integers(len(cols)))]; lantern(p, o - (0, 0, 0.1), c, size * p.r.uniform(0.85, 1.2))
        if light_every and i % light_every == light_every // 2: socket(p, o - (0, 0, 0.5), 'amber', radius, intensity)
    return P

_N = [0]
def socket(p, at, colour='amber', radius=7.0, intensity=1.0, kind='light'):
    _N[0] += 1; p.socket(f'SKT_{kind}_{colour}_{_N[0]:03d}', at, **({'radius': float(radius), 'intensity': float(intensity)} if kind == 'light' else {}))

def ribbons(p, a, b, sag=1.0, every=0.9, size=(0.45, 1.1), cols=('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95'), r=0.03):
    """Prayer ribbons on a rope: cloth with sway in Paint.A."""
    P = pt.rope(p, a, b, sag, r, 12, seg=4); q = kit.resample(P, every)
    for i in range(1, len(q) - 1):
        t = unit(q[i + 1] - q[i - 1]); w, h = size[0] * p.r.uniform(0.7, 1.2), size[1] * p.r.uniform(0.6, 1.4); s = np.array([t[0], t[1], 0]) * w / 2; o = q[i]; d = np.array([0, 0, -h]); tw = np.array([-t[1], t[0], 0]) * p.r.uniform(-0.25, 0.25)
        V = [o - s + d + tw, o + s + d + tw * 0.4, o + s + d * 0.5, o + s, o - s, o - s + d * 0.5 + tw * 0.5]; u0 = p.r.uniform(0, 3, 2); p.mesh(V, [(0, 1, 2, 5), (5, 2, 3, 4)], 'cloth_patch', [u0 + x for x in ((0, 0), (w, 0), (w, h / 2), (0, h / 2), (0, h / 2), (w, h / 2), (w, h), (0, h))], [0] * 6, pt.cloth(cols[int(p.r.integers(len(cols)))]), p.r.random(), [1, 1, 0.5, 0, 0, 0.5])
    return P


# ------------------------------------------------------------------ old masonry
def ring_course(p, ro, ri, z0, z1, n, at=(0, 0), start=0.0, miss=(), jit=0.05, batter=0.97, mat='stone_ruin', tint=(1, 1, 1), bevel=0.09, arc=360.0, wear=0.0):
    """One course of big blocks around a centre. miss = indices left out."""
    A = np.radians(start + np.linspace(0, arc, n + 1)); out = []
    for i in range(n):
        if i in miss: continue
        a, b = A[i] + 0.004, A[i + 1] - 0.004; j = p.r.normal(0, jit, 8); f = lambda a, r, z: (at[0] + r * math.cos(a), at[1] + r * math.sin(a), z); dz = p.r.normal(0, jit * 0.6, 2)
        c = [f(a, ro + j[0], z0), f(b, ro + j[1], z0), f(b, ri, z0), f(a, ri, z0), f(a, ro * batter + j[2], z1 + dz[0]), f(b, ro * batter + j[3], z1 + dz[1]), f(b, ri, z1 + dz[1]), f(a, ri, z1 + dz[0])]
        # bottom ring must run counter-clockwise seen from above: outer a, outer b, inner b, inner a
        p.hexa(c, mat, bevel=bevel, seg=1, tint=pt.shade(tint, p.r, 0.08), wear=wear); out.append((a + b) / 2)
    return out


# ------------------------------------------------------------------ houses
def plan_house(seed, w=5.0, d=5.0, floors=3, roof=None, wall=None, roofmat=None, stone=False, lit=0.35, extras=(), rise=None, axis=None, lean=None, out=0.35, h0=2.9, h=2.65, green=0.07, magenta=0.07, blind='', row=False):
    """Everything about a house that both levels of detail must agree on. blind = sides without windows (l r k)."""
    r = rng(seed); H = dict(seed=seed, w=w, d=d, F=[], row=row, extras=set(extras), roof=roof or ('gable', 'gable', 'gable', 'shed', 'barrel')[int(r.integers(5))], axis=axis or 'xy'[int(r.integers(2))], rise=rise or r.uniform(1.6, 3.0), lean=(lean if lean is not None else r.uniform(1.5, 5.0), r.uniform(0, 6.28)), roofmat=ROOFS[int(r.integers(len(ROOFS)))] if roofmat is None else roofmat)
    z, o = 0.0, np.zeros(2); W, D = w, d; base = wall or WALLS[int(r.integers(len(WALLS)))]
    for i in range(floors):
        hh = (h0 if i == 0 else h) * r.uniform(0.95, 1.1); wm = ('stone_ruin', '#6A757A') if stone and i == 0 else (base if r.random() < 0.6 else WALLS[int(r.integers(len(WALLS)))]); f = dict(z0=z, z1=z + hh, o=o.copy(), x=W / 2, y=D / 2, sx=r.uniform(-0.02, 0.10), sy=r.uniform(-0.02, 0.10), wall=wm, win=[], yaw=0)
        for side, L in (('f', W), ('r', D), ('k', W), ('l', D)):
            if side in blind: continue
            n = int(L / 2.0) if side == 'f' else int(L / 2.6); door = side == 'f' and i == 0; slots = [(k + 0.5) / n * L + r.uniform(-0.18, 0.18) for k in range(n)]; dk = int(r.integers(n)) if door else -1
            if door: f['door'] = slots[dk]
            for k, u in enumerate(slots):
                if k == dk or r.random() < (0.12 if side == 'f' else 0.35): continue
                q = r.random(); c = AMBERS[int(r.integers(5))] if q > green + magenta else OTHER['green'] if q < green else OTHER['magenta']; f['win'].append((side, u, 0.95 + r.uniform(-0.1, 0.15), r.uniform(0.7, 1.15), r.uniform(0.95, 1.35), c if r.random() < lit * (1.25 if side == 'f' else 0.8) else None))
        if row: f['sx'] = 0.0
        H['F'].append(f); z += hh; o = o + (r.uniform(-0.25, 0.25), -out * r.uniform(0.3, 1.2) * 0.5); W += r.uniform(0.1, 0.45); D += out * r.uniform(0.4, 1.2)
        if row: o[0] = 0.0; W = w
    H['z'], H['o'], H['W'], H['D'] = z, o, W - (0.0 if row else 0.25), D - 0.2; H['chim'] = (r.uniform(-0.32, 0.32), r.uniform(-0.3, 0.3), r.uniform(1.4, 2.6), 'brick_soot' if r.random() < 0.55 else 'metal_dark'); H['flip'] = r.random() < 0.5; return H

def _walls(f):
    x, y, X, Y, z0, z1, (a, b) = f['x'], f['y'], f['x'] + f['sx'], f['y'] + f['sy'], f['z0'], f['z1'], f['o']; lo, hi = z0 - (1.0 if z0 == 0 else 0.0), z1
    B = [(a - x, b - y, lo), (a + x, b - y, lo), (a + x, b + y, lo), (a - x, b + y, lo)]; T = [(a - X, b - Y, hi), (a + X, b - Y, hi), (a + X, b + Y, hi), (a - X, b + Y, hi)]
    return {k: Patch(B[i], B[(i + 1) % 4], T[(i + 1) % 4], T[i]) for i, k in enumerate('frkl')}

def _window(p, P, u, v, w, h, col, lod):
    c = pane(col, 1.0) if col else (0.10, 0.13, 0.16); uv = [(0, 0), (1, 0), (1, 1), (0, 1)]; q = lambda k, d: P(np.array([u - w / 2 - k, u + w / 2 + k, u + w / 2 + k, u - w / 2 - k]), np.array([v - k, v - k, v + h + k, v + h + k]), d)
    if lod: p.mesh(q(0.05, 0.03), [(0, 1, 2, 3)], 'glass_window', uv, None, c, p.r.random()); return
    t = 0.13; V = np.vstack([q(t, -0.03), q(t, 0.10), q(0, 0.10), q(0, 0.02)]); F = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 12 + (i + 1) % 4, 12 + i) for i in range(4)]; o = p.r.uniform(0, 3, 2); UV = []
    for g in range(3):
        for i in range(4): L = (w if i % 2 == 0 else h) + 2 * t; UV += [o + (0, 0.13 * g), o + (L, 0.13 * g), o + (L, 0.13 * g + 0.13), o + (0, 0.13 * g + 0.13)]
    p.mesh(V, F, 'wood_beam', UV, np.repeat([0, 1.0, 0.1, 0], 4), pt.shade(WOOD, p.r), p.r.random()); p.mesh(q(0, 0.03), [(0, 1, 2, 3)], 'glass_window', uv, None, c, p.r.random())

def _slope(p, bl, br, tr, tl, mat, tint, sag, lod, thick=0.13):
    """Roof slope with a sagging middle, a visible edge and a dark underside. bl..tl seen from above, eave first."""
    P = Patch(bl, br, tr, tl); n = 1 if lod else max(2, int(round(P.W / 1.7))); mv = 1 if lod else 2; warp = lambda V: V; g = lambda a, b: np.where(b < 0.02, 0.9, 0.0)
    if not lod and sag: c0 = P.q[:, :2].mean(0); P.bulge = 0; e = unit(P.q[1] - P.q[0]); m = (P.q[0] + P.q[1]) / 2; L = P.W / 2; P.warp = lambda V, m=m, e=e, L=L: V - np.array([0, 0, 1.0]) * (sag * np.clip(1 - (((V - m) @ e) / L) ** 2, 0, 1))[:, None]
    sheet(p, P, mat, tint, n, mv, G=g, turn=False); u = np.linspace(0, P.W, n + 1)
    # eave and gable edges as one strip, then the underside
    ring_ = [(x, 0) for x in u] + [(P.W, y) for y in np.linspace(0, P.H, mv + 1)[1:]] + [(x, P.H) for x in u[::-1][1:]] + [(0, y) for y in np.linspace(P.H, 0, mv + 1)[1:-1]]; R = np.array(ring_); A, B = P(R[:, 0], R[:, 1], 0.0), P(R[:, 0], R[:, 1], -thick); k = len(R); F = [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(k)]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([A, A[:1]]), axis=0), axis=1))]; o = p.r.uniform(0, 3)
    p.mesh(np.vstack([A, B]), F, 'wood_beam', [x for i in range(k) for x in ((L[i], o), (L[i + 1], o), (L[i + 1], o + thick), (L[i], o + thick))], np.r_[np.ones(k) * 0.8, np.zeros(k)], WOOD, p.r.random())
    if not lod: Q = Patch(P.q[1], P.q[0], P.q[3], P.q[2]); Q.warp = P.warp; sheet(p, Q, 'wood_plank', (0.35, 0.38, 0.45), n, 1, d=thick, turn=True)
    return P

def _roof(p, H, lod):
    r = rng(H['seed'] + 7); z, (a, b), x, y, mat, tint = H['z'], H['o'], H['W'] / 2, H['D'] / 2, H['roofmat'][0], tn(*H['roofmat']); rise, over = H['rise'], 0.5; row = H.get('row'); ox = 0.07 if row and H['axis'] == 'x' else over; oy = 0.07 if row and H['axis'] == 'y' else over; sag = r.uniform(0.08, 0.28); f = H['F'][-1]; wall, wt = f['wall'][0], tn(*f['wall'])
    if wall == 'stone_ruin': wall, wt = 'wood_plank', tn('wood_plank', '#5B4B48')
    skins = []
    if H['roof'] == 'gable':
        ax = H['axis'] == 'x'; M = np.eye(3) if ax else rot(0, 0, 90); X, Y = (x, y) if ax else (y, x); g = lambda u, v, w: np.array([a, b, 0]) + M @ np.array([u, v, w]); s = r.uniform(-0.25, 0.25) * Y; dz = r.uniform(-0.3, 0.3)
        for sd in (-1, 1):
            e = Y + oy; k = (Y + oy) / Y; zl = z - rise * (k - 1) * 0.8; L, R = -X - ox, X + ox
            q = (g(L, -e, zl), g(R, -e, zl), g(R, s, z + rise + dz), g(L, s, z + rise - dz)) if sd < 0 else (g(R, e, zl), g(L, e, zl), g(L, s, z + rise - dz), g(R, s, z + rise + dz)); skins.append(_slope(p, *q, mat, tint if sd < 0 or r.random() < 0.7 else tn('metal_rust', '#8A6048') if mat == 'metal_rust' else tuple(np.array(tint) * 0.85), sag, lod))
        for sd in (-1, 1):   # gable walls
            e = X - 0.04; V = [g(sd * e, -Y * sd * -1 * -1, z - 0.1), g(sd * e, Y * sd, z - 0.1), g(sd * e, s, z + rise + dz * sd - 0.1)]; V = [g(sd * e, -Y * sd, z - 0.1), V[1], V[2]]; o = p.r.uniform(0, 3, 2); p.mesh(V, [(0, 1, 2)], wall, [o + (0, 0), o + ((0, 2 * Y) if wall == 'wood_plank' else (2 * Y, 0)), o + ((rise, Y) if wall == 'wood_plank' else (Y, rise))], None, wt, p.r.random())
            if not lod and rise > 2.0 and Y > 1.9: S = Patch(g(sd * (e + 0.02), -Y * sd, z - 0.1), g(sd * (e + 0.02), Y * sd, z - 0.1), g(sd * (e + 0.02), Y * sd, z + rise), g(sd * (e + 0.02), -Y * sd, z + rise)); _window(p, S, Y + s * sd * -0.0, 0.45, 0.6, 0.7, AMBERS[0] if r.random() < 0.4 else None, 0)
        if not lod: bar(p, g(-X - ox - 0.05, s, z + rise - dz + 0.02), g(X + ox + 0.05, s, z + rise + dz + 0.02), 0.30, 0.16, 'metal_dark' if mat == 'metal_rust' else 'wood_beam')
        else: quadbox(p, _bar8(g(-X - ox, s, z + rise - dz), g(X + ox, s, z + rise + dz), 0.36, 0.2), 'stone_ruin', (1.25, 1.25, 1.2), 'blr')
    elif H['roof'] == 'shed':
        k = 1 if H['flip'] else -1; e = over; hi, lo = z + rise * 0.8, z + 0.15; q = [np.array((a - x - e, b - y - e, lo)), np.array((a + x + e, b - y - e, lo)), np.array((a + x + e, b + y + e, hi)), np.array((a - x - e, b + y + e, hi))]
        if k > 0: q = [np.array((2 * a - v[0], 2 * b - v[1], v[2])) for v in q]
        skins.append(_slope(p, *q, mat, tint, sag, lod)); s = -k; yb = b + y * s * 1.0
        top = lambda yy: lo + (hi - lo) * ((yy - b) * s + y + e) / (2 * (y + e)) - 0.13
        V = [(a - x, b - y, z - 0.05), (a + x, b - y, z - 0.05), (a + x, b + y, z - 0.05), (a - x, b + y, z - 0.05)]; V = np.array(V + [(v[0], v[1], top(v[1])) for v in V]); F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; UV = []
        for f_ in F: w_ = np.linalg.norm(V[f_[1]] - V[f_[0]]); o = p.r.uniform(0, 3, 2); r2 = [(0, 0), (w_, 0), (w_, V[f_[2]][2] - z), (0, V[f_[3]][2] - z)]; UV += [o + (t[::-1] if wall == 'wood_plank' else t) for t in r2]
        p.mesh(V, F, wall, UV, None, wt, p.r.random())
    elif H['roof'] == 'barrel':
        n = 4 if lod else 9; m = 1 if lod else 3; A = np.linspace(0, np.pi, n + 1); L = np.linspace(-1, 1, m + 1) * (y + 0.35); X = x + 0.3; V = [(a - X * math.cos(t), b + l, z - 0.1 + rise * 0.75 * math.sin(t)) for l in L for t in A]; F, UV = [], []
        for i in range(m):
            for j in range(n): k = i * (n + 1) + j; F.append((k, k + 1, k + n + 2, k + n + 1)); c = X * math.pi / n * 0.9; UV += [(L[i], j * c), (L[i], j * c + c), (L[i + 1], j * c + c), (L[i + 1], j * c)]
        p.mesh(V, F, mat, UV, np.tile([1 if i in (0, m) and not lod else 0.12 for i in range(m + 1)], (n + 1, 1)).T.ravel(), tint, p.r.random())
        for l, fl in ((L[0], 1), (L[-1], -1)): V = [(a - X * math.cos(t), b + l * 0.93, z - 0.1 + rise * 0.75 * math.sin(t)) for t in A]; q = tuple(range(n + 1)); q = q[::-1] if fl > 0 else q; p.mesh(V, [q], wall, [(V[i][0] - a + 3, V[i][2] - z + 1) if wall != 'wood_plank' else (V[i][2] - z + 1, V[i][0] - a + 3) for i in q], None, wt, p.r.random())
    elif H['roof'] == 'cone':
        n = 6 if lod else 9; R = math.hypot(x, y) * 0.92 + 0.35; tip = np.array((a + r.uniform(-0.5, 0.5), b + r.uniform(-0.5, 0.5), z + rise * 1.7)); lv = [(1.0, -0.25), (0.62, 0.36), (0.30, 0.72)] if not lod else [(1.0, -0.2)]; V, F, UV = [], [], []
        for f0, t in lv: V += [(a + (R * math.cos(q)) * f0 + (tip[0] - a) * max(t, 0), b + R * math.sin(q) * f0 + (tip[1] - b) * max(t, 0), z + t * rise * 1.7 if t > 0 else z + t) for q in np.arange(n) / n * 2 * math.pi]
        V.append(tuple(tip))
        for l in range(len(lv)):
            for i in range(n):
                j = (i + 1) % n; w0, w1 = 2 * R * math.pi / n * lv[l][0], 0
                if l < len(lv) - 1: w1 = 2 * R * math.pi / n * lv[l + 1][0]; F.append((l * n + i, l * n + j, l * n + n + j, l * n + n + i)); s_ = 1.2; UV += [(i * 1.3 - w0 / 2, l * s_), (i * 1.3 + w0 / 2, l * s_), (i * 1.3 + w1 / 2, l * s_ + s_), (i * 1.3 - w1 / 2, l * s_ + s_)]
                else: F.append((l * n + i, l * n + j, len(V) - 1)); UV += [(i * 1.3 - w0 / 2, l * 1.2), (i * 1.3 + w0 / 2, l * 1.2), (i * 1.3, l * 1.2 + 1.4)]
        p.mesh(V, F, mat, UV, np.r_[np.ones(n) * 0.9, np.zeros(len(V) - n)], tint, p.r.random())
        p.mesh([V[i] for i in range(n)], [tuple(range(n))[::-1]], 'wood_plank', [(V[i][0] - a, V[i][1] - b) for i in range(n)][::-1], None, (0.35, 0.38, 0.45), p.r.random())
    else:   # flat: a yard on the roof
        q = [(a - x - 0.25, b - y - 0.25, z + 0.12), (a + x + 0.25, b - y - 0.25, z + 0.12), (a + x + 0.25, b + y + 0.25, z + 0.12), (a - x - 0.25, b + y + 0.25, z + 0.12)]; skins.append(_slope(p, *[np.array(v) for v in q], 'wood_plank', (0.6, 0.62, 0.68), 0.05, lod, 0.2))
        if not lod:
            for i in range(4): A, B = np.array(q[i]) * 0.97 + np.array([a, b, z]) * 0.03, np.array(q[(i + 1) % 4]) * 0.97 + np.array([a, b, z]) * 0.03; bar(p, A + (0, 0, 0.9), B + (0, 0, 0.9), 0.09); bar(p, A - (0, 0, 0.1), A + (0, 0, 1.0), 0.11, up=(1, 0, 0)); bar(p, (A + B) / 2 - (0, 0, 0.1), (A + B) / 2 + (0, 0, 0.95), 0.09, up=(1, 0, 0))
        k = 1 if H['flip'] else -1; n = 6 if lod else 10; tx, ty = a + x * 0.45 * k, b + y * 0.35; T = [(1.0, 0.5), (1.06, 1.3), (1.0, 2.1), (0.15, 2.8)] if not lod else [(1.05, 0.5), (1.05, 2.0), (0.2, 2.7)]; p.lathe([(u, v + z) for u, v in T[:-1]], (tx, ty, 0), 'metal_rust' if H['flip'] else 'wood_plank', seg=n, bevel=0, tint=(0.75, 0.75, 0.8)); p.lathe([(T[-2][0] + 0.12, T[-2][1] + z - 0.05), (0.02, T[-1][1] + z)], (tx, ty, 0), 'stone_ruin', seg=n, bevel=0, tint=(1.15, 1.15, 1.1))
        if not lod: [bar(p, (tx + i * 0.6, ty + j * 0.6, z), (tx + i * 0.6, ty + j * 0.6, z + 0.6), 0.12, up=(1, 0, 0)) for i in (-1, 1) for j in (-1, 1)]
    return skins

def _bar8(a, b, w, h):
    a, b = np.asarray(a, float), np.asarray(b, float); return corners(np.linalg.norm(b - a) / 2, w / 2, -h / 2, h / 2) @ kit.look_along(b - a, (0, 0, 1)).T + (a + b) / 2

def roof_z(H, u, v):
    """Height of the roof above the wall top at (u, v) from the roof's middle, or None where it is not a plain slope."""
    if H['roof'] == 'gable': return H['rise'] * (1 - abs(v if H['axis'] == 'x' else u) / ((H['D'] if H['axis'] == 'x' else H['W']) / 2))
    if H['roof'] == 'flat': return 0.12
    return None

def dormer(p, H, u, sd, lod, col=None, w=1.5):
    """Small gabled window on the slope of an x-gable, u metres from the middle, on side sd (-1 = front)."""
    a, b = H['o']; Y = H['D'] / 2; v = 0.62 * Y; z0 = H['z'] + roof_z(H, u, v) - 0.1; zt = z0 + 1.25; back = 0.12 * Y; y0, y1 = b + sd * v, b + sd * back; C = np.array([(a + u - w / 2, min(y0, y1), z0), (a + u + w / 2, min(y0, y1), z0), (a + u + w / 2, max(y0, y1), z0), (a + u - w / 2, max(y0, y1), z0)] * 1); C = np.vstack([C, C + (0, 0, zt - z0)])
    quadbox(p, C, 'wood_plank', tn('wood_plank', '#6A5142'), 'bt'); e = sd * 0.3; r_ = 0.75
    for s in (-1, 1):
        q = [np.array(k, float) for k in ((a + u + s * (w / 2 + 0.2), y0 + e, zt - 0.1), (a + u + s * (w / 2 + 0.2), y1, zt - 0.1), (a + u, y1, zt + r_), (a + u, y0 + e, zt + r_))]; q = q if (s > 0) == (sd < 0) else [q[1], q[0], q[3], q[2]]; _slope(p, *q, H['roofmat'][0], tn(*H['roofmat']), 0, 1, 0.1)
    G = [np.array(k, float) for k in ((a + u - w / 2, y0 + sd * 0.01, zt), (a + u + w / 2, y0 + sd * 0.01, zt), (a + u, y0 + sd * 0.01, zt + r_))]; G = G if sd < 0 else [G[1], G[0], G[2]]; p.mesh(G, [(0, 1, 2)], 'wood_plank', [(0, 0), (w, 0), (w / 2, r_)], None, tn('wood_plank', '#6A5142'))
    P = Patch(*[np.array(k, float) for k in ((a + u - sd * -1 * -w / 2 * -1 * -1, y0, z0), (a + u + w / 2 * (1 if sd < 0 else -1), y0, z0), (a + u + w / 2 * (1 if sd < 0 else -1), y0, zt), (a + u - w / 2 * (1 if sd < 0 else -1), y0, zt))]) if False else Patch(*[np.array((a + u + w / 2 * m * (1 if sd < 0 else -1), y0, h), float) for m, h in ((-1, z0), (1, z0), (1, zt), (-1, zt))]); _window(p, P, w / 2, 0.35, 0.75, 0.75, col, lod)

def build_any(p, H, lod=0):
    """A plain house, a cluster of wings, or a special building."""
    if 'make' in H: return H['make'](p, H, lod)
    if 'wings' not in H: return build_house(p, H, lod)
    for W, x, y, yaw in H['wings']: q = kit.Part('w', seed=W['seed']); build_house(q, W, lod); p.merge(q, kit.mat4((x, y, 0), (0, 0, yaw)), vary=False)
    for W, u, sd in H.get('dormers', ()): q = kit.Part('w', seed=int(abs(u) * 10) + 3); dormer(q, H['wings'][W][0], u, sd, lod, AMBERS[int(abs(u * 7)) % 5] if int(abs(u * 13)) % 3 else None); p.merge(q, kit.mat4((*H['wings'][W][1:3], 0), (0, 0, H['wings'][W][3])), vary=False)
    if 'extra' in H: H['extra'](p, H, lod)
    return p

def wings(H):
    """[(plan, x, y, yaw degrees)] of any house."""
    return H['wings'] if 'wings' in H else [(H, 0.0, 0.0, 0.0)]

def bath(p, H, lod):
    """The bath of the quarter: a drum of old stone under a round copper roof with a lantern on top. Steam and light come out of the slits."""
    R = H['R']; n = 12 if lod else 24; z = 4.6; b = 0 if lod else 0.03; cu = tn('copper_green', '#5F9A88')
    p.lathe([(R + 0.45, -1.2), (R + 0.4, 0.9), (R + 0.02, 1.15), (R - 0.12, z - 0.3), (R + 0.45, z)], mat='stone_ruin', seg=n, bevel=b, tint=(1, 1.03, 1.03))
    p.lathe([(R + 0.5, z - 0.05), (R + 0.42, z + 0.3), (R * 0.93, z + 1.5), (R * 0.74, z + 2.7), (R * 0.48, z + 3.5), (R * 0.27, z + 3.85)], mat='copper_green', seg=n, bevel=0, tint=(0.95, 1, 1))
    for a in np.radians(np.arange(0, 360, 45) + 10):   # ribs on the dome
        q = [np.array([math.cos(a) * r_, math.sin(a) * r_, z + h]) for r_, h in ((R + 0.45, 0.28), (R * 0.94, 1.55), (R * 0.75, 2.76), (R * 0.28, 3.95))]
        for u, v in zip(q[:-1], q[1:]): quadbox(p, _bar8(u, v, 0.34, 0.24), 'stone_ruin', (1.3, 1.3, 1.25), 'blr')
    r_ = R * 0.27; p.lathe([(r_, z + 3.6), (r_, z + 4.9)], mat='glow', seg=8, bevel=0, tint=light('#FFC070', 0.55)); p.lathe([(r_ + 0.45, z + 4.85), (r_ + 0.35, z + 5.0), (0.12, z + 6.3)], mat='copper_green', seg=8, bevel=0)
    for a in np.arange(8) * math.pi / 4: quadbox(p, corners(0.12, 0.12, z + 3.6, z + 4.95, o=(math.cos(a) * r_ * 1.02, math.sin(a) * r_ * 1.02)), 'stone_ruin', (1.1, 1.1, 1.1), 'bt')
    for k, a in enumerate(np.radians(np.arange(0, 360, 45) + 32)):   # tall slits in the drum
        d, t = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); c = d * (R + 0.06); P = Patch(*[c + t * s * 0.6 + np.array([0, 0, h]) for s, h in ((-1, 0), (1, 0), (1, z), (-1, z))]); _window(p, P, 0.6, 1.7, 0.7, 1.7, AMBERS[k % 5] if k % 3 else None, lod)
    for W, x, y, yaw in H['annex']: q = kit.Part('w', seed=W['seed']); build_house(q, W, lod); p.merge(q, kit.mat4((x, y, 0), (0, 0, yaw)), vary=False)
    return p

def build_house(p, H, lod=0):
    r = rng(H['seed'] + 3)
    for i, f in enumerate(H['F']):
        W = _walls(f); mat, col = f['wall']; t = tn(mat, col) if mat != 'stone_ruin' else (0.9, 0.95, 1.0); base = 1.0 if i == 0 else 0.0
        for k in 'frkl':
            wear = 0.0
            if lod: sheet(p, W[k], mat, t, 1, 1, wear=0.15)
            else:
                P = W[k]; nv = 3 if i == 0 else 2; nu = max(1, int(round(P.W / 2.6))); w_ = np.repeat(np.linspace(0.75 if i == 0 else 0.25, 0.0, nv + 1), nu + 1); sheet(p, P, mat, t, nu, nv, wear=w_)
        for (side, u, v, w, h, c) in f['win']: _window(p, W[side], u, v + base, w, h, c, lod)
        if 'door' in f:
            P = W['f']; u, w, h = f['door'], 1.0, 2.05; dc = ('#6f8f8a', '#8a5a44', '#5F6F95', '#8a7a50')[int(r.integers(4))]
            if lod: sheet(p, P, 'wood_plank', tn('wood_plank', dc), 1, 1, 0.03, (u - w / 2, base, u + w / 2, base + h), turn=True)
            else:
                sheet(p, P, 'wood_plank', tn('wood_plank', dc), 1, 1, 0.03, (u - w / 2, base - 0.1, u + w / 2, base + h), turn=True)
                for s in (-1, 1): bar(p, P(u + s * (w / 2 + 0.08), base - 0.3, 0.04), P(u + s * (w / 2 + 0.08), base + h + 0.1, 0.04), 0.18, 0.16, up=P.n)
                bar(p, P(u - w / 2 - 0.25, base + h + 0.1, 0.06), P(u + w / 2 + 0.25, base + h + 0.1, 0.06), 0.2, 0.2, up=P.n)
                a_ = [P(u - w * 0.85, base + h + 0.75, 0.0), P(u + w * 0.85, base + h + 0.75, 0.0)]; o_ = P.n * 0.95 - (0, 0, 0.42); _slope(p, a_[0] + o_, a_[1] + o_, a_[1], a_[0], 'metal_rust' if r.random() < 0.5 else 'shingle_scrap', (0.8, 0.8, 0.85), 0.03, 0, 0.06)
        if not lod:
            x, y, X, Y, (a, b), z0, z1 = f['x'], f['y'], f['x'] + f['sx'], f['y'] + f['sy'], f['o'], f['z0'], f['z1']
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                if mat == 'stone_ruin' : 
                    pt.hexa(p, corners(0.42, 0.42, z0 - 0.8, z1 - 0.1, 0.36, 0.36, (a + sx * (x - 0.2), b + sy * (y - 0.2)), (a + sx * (X - 0.2), b + sy * (Y - 0.2))), 'stone_ruin', 0.07, skip='bt', tint=(0.95, 1, 1)); continue
                bar(p, (a + sx * (x - 0.05), b + sy * (y - 0.05), z0 - (0.8 if i == 0 else 0)), (a + sx * (X - 0.05), b + sy * (Y - 0.05), z1), 0.24, 0.24, up=(0, 1, 0), skip='rl')
            for A, B, u in (((-1, -1), (1, -1), 0), ((1, -1), (1, 1), 1), ((1, 1), (-1, 1), 0), ((-1, 1), (-1, -1), 1)): e = 0.16; bar(p, (a + A[0] * (X + (e if not u else 0.02)), b + A[1] * (Y + (e if u else 0.02)), z1 - 0.08), (a + B[0] * (X + (e if not u else 0.02)), b + B[1] * (Y + (e if u else 0.02)), z1 - 0.08), 0.22, 0.26)
            if i and i < 3:   # struts carry the overhang
                g = H['F'][i - 1]
                for s in (-0.8, 0.8): bar(p, (a + s * x, g['o'][1] - g['y'] - 0.02, z0 - 1.0), (a + s * x, b - y - 0.02, z0 - 0.12), 0.15, 0.15, up=(1, 0, 0), skip='rl')
    skins = _roof(p, H, lod); cx, cy, ch, cm = H['chim']; a, b = H['o'] + np.array([cx * H['W'], cy * H['D']]); z = H['z']; top = z + H['rise'] * 0.55 + ch
    if cm == 'brick_soot':
        e = 0.5 if lod else 0.42; C = corners(e, e, z - 0.2, top, e - 0.1, e - 0.1, (a, b), (a + 0.12, b)); ((lambda p, C, m, t, s: quadbox(p, C, m, t, s, 1.0)) if lod else lambda p, C, m, t, s: pt.hexa(p, C, m, 0.05, skip=s, tint=t))(p, C, 'stone_ruin' if lod else cm, (0.8, 0.8, 0.85), 'b')
        if not lod: pt.hexa(p, corners(0.45, 0.45, top - 0.35, top - 0.12, o=(a + 0.12, b)), 'stone_ruin', 0.05); p.lathe([(0.17, top - 0.1), (0.15, top + 0.5), (0.26, top + 0.55), (0.05, top + 0.8)], (a + 0.12, b, 0), 'metal_dark', seg=7, bevel=0)
    else:
        if lod: quadbox(p, corners(0.3, 0.3, z, top, o=(a, b)), 'stone_ruin', (0.8, 0.8, 0.85), 'b', 1.0)
        else: p.tube([(a, b, z - 0.2), (a, b, top - 0.5), (a + 0.12, b, top), (a + 0.1, b, top + 0.6)], [0.17, 0.17, 0.17, 0.17], cm, seg=7); p.lathe([(0.34, top + 0.55), (0.05, top + 0.85)], (a + 0.1, b, 0), 'metal_rust', seg=7, bevel=0)
    if lod and roof_z(H, 0, 0) is not None:   # painted shadow of the chimney, only for the view from far above
        u0, v0 = cx * H['W'], cy * H['D']; du = 1.15 if u0 < 0 else -1.15; sp = [(u0, v0 - 0.5), (u0 + du, v0 - 0.4), (u0 + du, v0 + 0.5), (u0, v0 + 0.5)]; sp = sp if du > 0 else sp[::-1]; ro = [roof_z(H, *q) for q in sp]
        if H['roof'] == 'flat' or H['axis'] == 'x' or u0 * (u0 + du) > 0: p.mesh([(H['o'][0] + q[0], H['o'][1] + q[1], z + max(h, 0) + 0.10) for q, h in zip(sp, ro)], [(0, 1, 2, 3)], H['roofmat'][0] if H['roof'] != 'flat' else 'wood_plank', sp, None, (0.02, 0.02, 0.02), 0.5)
    if 'leanto' in H['extras']:
        f = H['F'][0]; s = 1 if H['flip'] else -1; x0 = f['o'][0] + s * f['x']; w, d, hh = 1.9, f['y'] * 1.3, 2.1; C = corners(w / 2, d / 2, -1, hh, w / 2 - 0.05, d / 2, (x0 + s * w / 2 * 0.9, 0.3))
        quadbox(p, C, 'wood_plank' if lod else 'metal_rust', (0.6, 0.62, 0.7), 'bt'); q = [np.array(v, float) for v in ((x0 + s * (w + 0.35), 0.3 - s * (d / 2 + 0.3), hh - 0.1), (x0 + s * (w + 0.35), 0.3 + s * (d / 2 + 0.3), hh - 0.1), (x0, 0.3 + s * (d / 2 + 0.3), hh + 1.0), (x0, 0.3 - s * (d / 2 + 0.3), hh + 1.0))]; _slope(p, *q, 'metal_rust', (0.8, 0.75, 0.75), 0.06, lod, 0.08)
    if 'stairs' in H['extras'] and len(H['F']) > 1:
        f = H['F'][0]; s = -1 if H['flip'] else 1; x0 = f['o'][0] + s * (f['x'] + 0.62); z1 = f['z1']
        if lod: quadbox(p, np.array([(x0 - 0.5, f['y'], -0.2), (x0 + 0.5, f['y'], -0.2), (x0 + 0.5, f['y'] + 0.2, -0.2), (x0 - 0.5, f['y'] + 0.2, -0.2), (x0 - 0.5, -f['y'] + 0.6, z1), (x0 + 0.5, -f['y'] + 0.6, z1), (x0 + 0.5, -f['y'] + 1.0, z1), (x0 - 0.5, -f['y'] + 1.0, z1)]), 'wood_plank', WOOD, '')
        else:
            pt.stairs(p, (x0, f['y'] + 0.4, 0), (x0, -f['y'] + 1.3, z1), 0.95, n=9, tint=WOOD); pt.box(p, (1.2, 1.5, 0.12), (x0, -f['y'] + 0.6, z1 - 0.12), mat='wood_plank', tint=WOOD, c=0.02)
            for sy in (0.0, 1.2): bar(p, (x0 + s * 0.5, -f['y'] + sy, -2.0), (x0 + s * 0.5, -f['y'] + sy, z1 + 0.9), 0.13, up=(1, 0, 0))
            bar(p, (x0 + s * 0.5, -f['y'], z1 + 0.85), (x0 + s * 0.5, f['y'] + 0.2, 0.95), 0.09)
    if 'pipe' in H['extras'] and not lod:
        f = H['F'][-1]; s = 1 if H['flip'] else -1; x0 = f['o'][0] + s * (f['x'] + 0.32); y0 = f['o'][1] - f['y'] * 0.2; p.tube([(x0, y0, -0.5), (x0, y0, H['z'] - 0.7), (x0 - s * 0.3, y0, H['z'] - 0.2), (x0 - s * 0.5, y0, H['z'] + 1.2)], 0.13, 'copper_green' if r.random() < 0.5 else 'metal_dark', seg=6)
        for zc in np.arange(1.0, H['z'] - 1, 2.2): p.lathe([(0.19, zc), (0.19, zc + 0.16)], (x0, y0, 0), 'metal_rust', seg=6, bevel=0)
    if 'tarp' in H['extras']:
        f = H['F'][0]; y0 = f['o'][1] - f['y'] - 0.02; w = f['x'] * 0.95; c = ('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C')[H['seed'] % 4]; q = [np.array(v, float) for v in ((-w, y0 - 1.7, 2.15), (w, y0 - 1.7, 2.25), (w, y0, 2.85), (-w, y0, 2.8))]; P = Patch(*q); P.warp = lambda V: V - np.array([0, 0, 0.18]) * np.sin((V[:, :1] + w) / (2 * w) * np.pi * 3) ** 2
        n = 1 if lod else 6; u, v = np.meshgrid(np.linspace(0, P.W, n + 1), np.linspace(0, P.H, 2)); V = P(u.ravel(), v.ravel()); F = [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]; uv = np.stack([u.ravel(), v.ravel()], 1); p.mesh(V, F, 'cloth_patch', [uv[j] for f_ in F for j in f_], None, pt.cloth(c), 0.5, 0.0)
        if not lod: [bar(p, (s * (w - 0.1), y0 - 1.6, -1.4), (s * (w - 0.1), y0 - 1.6, 2.25), 0.1, up=(1, 0, 0)) for s in (-1, 1)]
    deg, to = H['lean']; p.lean(deg, (math.cos(to), math.sin(to)), base=0.4, curve=1.15); return p
