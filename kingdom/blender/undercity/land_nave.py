"""The old nave: colossal pointed ribs over the main street, most of them broken, a piece of vault with its boss, fallen drums,
and the leaning wall with the empty rose window behind the hand.   python blender/undercity/land_nave.py  ->  undercity/land_nave.glb
"""
import math, sys, time
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit
import land_kit as lk, land_plan as lp, parts as pt, land_fallen as fallen
from land_kit import bar, lantern, lamp_line, ribbons, socket, U
T0 = time.time(); kit.reset(); ARCH = U['arch']; OLD = (0.94, 0.97, 1.0); objs = []
def part(n, seed): p = kit.Part(n, seed=seed); objs.append(p); return p
def moss(p, k=0.5):
    """Damp and moss: at the feet and on everything that looks up. Only for old stone."""
    ok = {s for f, s in zip(p.fm, p.fs) if f == 'stone_ruin'}
    for i, V in enumerate(p.V):
        if i in ok: z = V[:, 2]; top = (z > z.mean()) * 0.42; p.W[i] = np.clip(k * np.maximum(top, np.clip(1 - z / 3.5, 0, 1) * 0.9) * (0.6 + 0.7 * kit.noise(V / 3.1, 5)) + 0.0, 0, 0.8)
    return p

def rib(p, C, out, thick, depth, step=1.3, c=0.09, ragged=(0, 0), taper=1.0, jit=0.035, mat='stone_ruin'):
    """A curve of wedge stones. C = centre line, out(i) = radial direction per point is found from the curve, `out` = depth direction. ragged = metres of steps at start / end."""
    Q = kit.resample(np.asarray(C, float), step); n = len(Q); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; D = np.asarray(out, float); D /= np.linalg.norm(D); N = np.cross(T, D); N /= np.linalg.norm(N, axis=1)[:, None]; r = p.r
    for i in range(n - 1):
        f = i / max(n - 2, 1); s = 1 + (taper - 1) * f; th, de = thick / 2 * s * r.uniform(0.97, 1.05), depth / 2 * s * r.uniform(0.96, 1.05); g = 0.012; a, b = Q[i] + T[i] * g, Q[i + 1] - T[i + 1] * g; j = r.normal(0, jit, (8, 3)); q = []
        for o, t in ((a, i), (b, i + 1)): q += [o - N[t] * th - D * de, o + N[t] * th - D * de, o + N[t] * th + D * de, o - N[t] * th + D * de]
        q = np.array(q) + j
        if ragged[1] and i == n - 2: q[4:] = q[:4] + (q[4:] - q[:4]) * r.uniform(0.25, 1.0, (4, 1))
        v = np.dot(np.cross(q[1] - q[0], q[3] - q[0]), q[4] - q[0]); q = q if v > 0 else q[[0, 3, 2, 1, 4, 7, 6, 5]]
        pt.hexa(p, q, mat, c, tint=pt.shade(OLD, r, 0.10))

def pier(p, x, y, h, w=3.2, full=True, stump=0.0):
    """Compound pier: square core of big blocks, a round shaft on every face, stepped foot, spreading capital."""
    r = p.r; z = -1.2; o = lambda a: p.r.uniform(-a, a)
    for ww, hh in ((w * 1.55, 1.9), (w * 1.38, 0.75), (w * 1.2, 0.5)): pt.hexa(p, lk.corners(ww / 2, ww / 2, z, z + hh, ww / 2 - 0.10, ww / 2 - 0.10, (x, y)) + r.uniform(-0.05, 0.05, (8, 3)), 'stone_ruin', 0.12, tint=pt.shade(OLD, r)); z += hh - 0.02
    z0 = z; top = h - (1.7 if full else 0); k = 0; core = w * 0.44
    while z < top - 0.3:
        hh = min(r.uniform(1.0, 1.45), top - z); s = 1 - 0.10 * (z - z0) / max(h, 1); a = core * s; m = r.uniform(-0.35, 0.35); worn = 0.0 if full or z < top - 2.6 else 0.5
        for sd in (-1, 1):
            if worn and r.random() < 0.35: continue
            q = lk.corners(a, a, z, z + hh * (r.uniform(0.5, 1) if worn else 1), a * 0.995, a * 0.995)
            if k % 2: q[[0, 3, 4, 7], 0] = m if sd > 0 else -a; q[[1, 2, 5, 6], 0] = a if sd > 0 else m
            else: q[[0, 1, 4, 5], 1] = m if sd > 0 else -a; q[[2, 3, 6, 7], 1] = a if sd > 0 else m
            pt.hexa(p, q + (x, y, 0) + r.uniform(-0.03, 0.03, (8, 3)), 'stone_ruin', 0.08, skip='' if worn else 'bt', tint=pt.shade(OLD, r, 0.12))
        z += hh; k += 1
    for i in range(4):   # shafts
        a = i * math.pi / 2; e = core * 1.02; q = np.array([x + math.cos(a) * e, y + math.sin(a) * e]); zt = top - (0 if full else r.uniform(0.5, 4)); n = max(2, int((zt - z0) / 3.2)); zs = np.linspace(z0 - 0.05, zt, n + 1)
        for u, v in zip(zs[:-1], zs[1:]): p.lathe([(0.56, u), (0.56, u + 0.25), (0.48, u + 0.35), (0.46, v)], (q[0], q[1], 0), 'stone_ruin', seg=10, bevel=0, tint=pt.shade(OLD, r))
    if full:
        for (a, b, hh) in ((0.98, 1.16, 0.55), (1.18, 1.42, 0.55), (1.46, 1.46, 0.45)): pt.hexa(p, lk.corners(a * w / 2, a * w / 2, z - 0.02, z + hh, b * w / 2, b * w / 2, (x, y)) + r.uniform(-0.03, 0.03, (8, 3)), 'stone_ruin', 0.09, tint=pt.shade(OLD, r)); z += hh
    p.collider('Pier', (w * 1.4, w * 1.4, h + 1), (x, y, -1)); return z

def half(S, h, H, cx, y, side, reach=1.0):
    """Half of a pointed arch: from the pier at cx + side * S up to the crown."""
    C = kit.pointed_arch(2 * S, H - h - 1.1, 16); C = C[:17] if side < 0 else C[16:][::-1]; C = C[:max(3, int(round(len(C) * reach)))]; return np.stack([cx + C[:, 0], np.full(len(C), y), h + C[:, 1]], 1)

YD = (0, 1, 0); crowns = {}
for a in U['naveArches']:
    S, H, x, y = a.get('halfSpan', ARCH['halfSpan']), a.get('height', ARCH['height']), a['x'], -a['z']; thin = S / ARCH['halfSpan']; whole = a['broken'] == 'none'; w = ARCH['pier'] * (0.8 if thin < 0.8 else 1.0); tk = 1.9 * (0.82 if thin < 0.8 else 1)
    for side in (-1, 1):
        gone = (a['broken'] == 'left' and side < 0) or (a['broken'] == 'right' and side > 0); p = part(f"UND_Nave_{int(a['z'])}_{'W' if side < 0 else 'E'}", int(a['z']) + side); h = H * (0.52 if not gone else 0.26)
        if a['z'] >= 210 and side > 0: reach = 1.0
        zt = pier(p, x + side * S, y, h, w, not gone)
        if gone: moss(p); continue
        reach = 1.0 if whole else (0.62 if side < 0 else 0.5) if a['broken'] == 'top' else 0.80
        C = half(S, zt - 0.1, H, x, y, side, reach); rib(p, C, YD, tk, 2.5 * w / 3.2, 1.25 if thin > 0.8 else 1.05, 0.10, (0, not whole)); N_ = C + np.array([0, 0, 0]); rib(p, C[1:] * 1.0 + np.array([-side * 0.0, 0, 0]), YD, tk + 0.55, 0.95, 1.7, 0.08, (0, not whole))   # a second, narrower and deeper order
        # shoulder of wall that is still standing behind the arch
        for i in range(5 if not whole else 4): zz = zt + i * 1.25; xo = np.interp(zz, C[:, 2], C[:, 0]) + side * (tk / 2 + 0.75 - 0.1 * i); wd = max(0.7, (S * side + x + side * 1.6 - xo) * side); pt.hexa(p, lk.corners(wd / 2, 0.95, zz - 0.02, zz + 1.24, wd / 2 * p.r.uniform(0.8, 1), 0.92, (xo + side * wd / 2 - side * 0.3, y)) + p.r.uniform(-0.05, 0.05, (8, 3)), 'stone_ruin', 0.09, tint=pt.shade(OLD, p.r))
        moss(p); crowns[(a['z'], side)] = C
    if whole:   # keystone, cut as a drop with a ring for the lamp
        p = objs[-1]; pt.hexa(p, lk.corners(0.55, 1.45, H - 2.55, H + 0.25, 0.95, 1.5, (x, y)), 'stone_ruin', 0.10, tint=OLD)

# ---- a piece of vault between z = 196 and 178 with its boss still hanging
v = part('UND_NaveVault', 31); B = np.array([-0.4, -187.0, 21.6]); zc = 13.2
for sx, sz, f in ((-1, 196, 1.0), (1, 178, 1.0), (-1, 178, 0.55), (1, 196, 0.3)):
    a = next(q for q in U['naveArches'] if q['z'] == sz); A = np.array([a['x'] + sx * 11.5, -sz, zc]); t = np.linspace(0, 1, 14)[:, None]; C = A + (B - A) * t; C[:, 2] = zc + (B[2] - zc) * np.sin(t[:, 0] * math.pi / 2) ** 0.85; C = C[:max(4, int(14 * f))]; d = B - A; rib(v, C, np.array([-d[1], d[0], 0]), 1.2, 1.0, 1.15, 0.07, (0, f < 1))
v.lathe([(0.2, -2.0), (0.75, -1.5), (1.0, -0.9), (1.45, -0.5), (1.45, 0.3), (0.9, 0.7), (0.4, 0.8)], tuple(B - (0, 0, 0.3)), 'stone_ruin', seg=10, bevel=0.06, tint=OLD)
for i in range(11):   # a web of vault stones that did not fall
    u, w_ = v.r.uniform(0.15, 0.8), v.r.uniform(-0.5, 0.5); A = np.array([-12.0, -196 + 9 * u + w_ * 3, zc]); o = A + (B - A) * u; o[2] = zc + (B[2] - zc) * math.sin(u * math.pi / 2) ** 0.85 + 0.75; v.block((1.7, 1.3, 0.5), tuple(o), (v.r.uniform(-8, 8), -35 * (1 - u), 20), 'stone_ruin', bevel=0.07, jitter=0.06, single=True, tint=OLD)
lantern(v, tuple(B - (0, 0, 2.9)), '#FFC070', 0.9); pt.rope(v, B - (0, 0, 2.2), B - (0, 0, 2.9), 0, 0.04, 3); socket(v, tuple(B - (0, 0, 3.6)), 'amber', 11, 1.4); moss(v, 0.3)

# ---- fallen things beside the complete arch: drums, blocks, a broken capital. Low, so every finger stays visible
d = part('UND_NaveFallen', 41); r = d.r
def drum(x, z, R, L, yaw, lying=True, sink=0.25):
    q = kit.Part('d', seed=int(r.integers(1e6))); n = 22; pr = [(R * 0.93, 0), (R, 0.08), (R, L - 0.10), (R * 0.92, L), (0.02, L + 0.02)]; q.lathe(pr, (0, 0, 0), 'stone_ruin', seg=n, bevel=0.05, tint=pt.shade(OLD, r)); q.mesh([(R * 0.93 * math.cos(a), R * 0.93 * math.sin(a), 0) for a in np.arange(n) / n * 6.2832], [tuple(range(n))[::-1]], 'stone_ruin', [(math.cos(a) + 1, math.sin(a) + 1) for a in np.arange(n) / n * 6.2832][::-1], None, OLD)
    q.V[0] *= 1 + 0.02 * kit.noise(q.V[0] * 1.3, 4)[:, None]; m = kit.mat4((x, -z, R - sink if lying else -sink), (90, 0, yaw) if lying else (r.uniform(-5, 5), r.uniform(-5, 5), yaw)); d.merge(q, m); d.collider('Drum', (2 * R, L if lying else 2 * R, 2 * R if lying else L), (x, -z, -sink), (0, 0, yaw))
for a in ((7.6, 137.5, 1.35, 2.1, 25), (9.9, 139.6, 1.3, 1.9, 70), (8.4, 151.5, 1.45, 2.2, -20), (-8.2, 136.5, 1.3, 2.0, 60), (-10.6, 146.6, 1.5, 2.3, 10), (-7.4, 148.9, 1.2, 1.4, 0, False), (11.4, 147.2, 1.4, 1.5, 0, False), (17, 100, 1.4, 2.2, 40), (-19.5, 98, 1.4, 2, 15), (-22, 101.5, 1.3, 1.5, 0, False)): drum(*a)
for x, z in ((6.8, 154.6), (10.6, 153.2), (12, 143), (-9.0, 140.0), (-12, 142), (-6.9, 151.6), (9.0, 145.4), (-11.8, 150.2), (13.0, 136.5), (18.5, 104), (15, 97.5), (-17, 103.5), (-24, 97)):
    s = r.uniform(0.8, 1.7); d.block((s * 1.3, s, s * 0.85), (x, -z, -0.2), (r.uniform(-16, 16), r.uniform(-16, 16), r.uniform(0, 180)), 'stone_ruin', bevel=0.09, jitter=0.09, single=True, tint=pt.shade(OLD, r))
    for _ in range(3): q = r.uniform(0.25, 0.55); d.block((q * 1.3, q, q * 0.9), (x + r.uniform(-1.6, 1.6), -z + r.uniform(-1.6, 1.6), -0.08), tuple(r.uniform(-20, 20, 2)) + (r.uniform(0, 180),), 'stone_ruin', bevel=0.05, jitter=0.05, single=True, tint=pt.shade(OLD, r))
q = kit.Part('cap', seed=5); [pt.hexa(q, lk.corners(a * 1.6, a * 1.6, z0, z0 + 0.55, b * 1.6, b * 1.6), 'stone_ruin', 0.09, tint=OLD) for a, b, z0 in ((0.98, 1.16, 0), (1.18, 1.42, 0.55), (1.46, 1.46, 1.1))]; d.merge(q, kit.mat4((-10.2, -138.2, 1.35), (108, 14, 30)))
C = half(6, 0, 11, 0, 0, 1, 0.5); q = kit.Part('arc', seed=6); rib(q, C, YD, 1.5, 1.8, 1.1, 0.09, (0, 1)); d.merge(q, kit.mat4((16.6, -155.0, 0.35), (-82, 0, 118)) @ kit.mat4((-6, 0, 0))); moss(d, 0.7)

# ---- the leaning wall with the empty rose window
w = part('UND_RoseWall', 51); r = w.r; OLD = (0.48, 0.53, 0.58); WW, HH, TH, cu, ch = 27.0, 25.0, 2.2, 1.7, 1.25; nx, nz = int(round(WW / cu)), int(round(HH / ch)); RC = np.array([0.4, 14.6]); RR = 5.4
top = lambda x: min(25 - 0.10 * abs(x - 1) ** 1.45 - (5.5 if x < -8.5 else 0) + 1.4 * math.sin(x * 1.7), 99 if x < 4.6 else fallen.under(x + 0.4) - (4.6 if x < 9 else 0.6)); cell = lambda i, j: ((i + 0.5) * cu - WW / 2 + (0.35 if j % 2 else -0.35), (j + 0.5) * ch - 1); full = lambda i, j: 0 <= i < nx and 0 <= j < nz and cell(i, j)[1] < top(cell(i, j)[0]) and math.hypot(*(np.array(cell(i, j)) - RC)) > RR + 0.45 and not (abs(cell(i, j)[0] + 9.2) < 1.3 and 1 < cell(i, j)[1] < 9) and not (abs(cell(i, j)[0] - 9.6) < 1.3 and 1 < cell(i, j)[1] < 8.5)
for i in range(nx):
    for j in range(nz):
        if not full(i, j): continue
        x, z = cell(i, j); edge = not all(full(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1))) and z > -0.5; skip = '' if edge else 'btlr'
        t = TH / 2 * (1 + 0.25 * max(0, 1 - z / 9)) + r.uniform(-0.05, 0.10) * (1.6 if edge else 1); b = lk.corners(cu / 2 - 0.006, t, z - ch / 2, z + ch / 2 * (r.uniform(0.6, 1) if edge and z > 16 else 1), o=(x, 0)); pt.hexa(w, b + r.uniform(-0.02, 0.02, (8, 3)), 'stone_ruin', 0.07, skip=skip, tint=pt.shade(OLD, r, 0.13))
A = np.radians(np.linspace(62, 334, 32)); ring = np.stack([RC[0] + (RR + 0.1) * np.cos(A), 0 * A, RC[1] + (RR + 0.1) * np.sin(A)], 1); rib(w, ring, YD, 1.1, 2.9, 1.3, 0.08); ring2 = np.stack([RC[0] + (RR - 0.75) * np.cos(A), 0 * A, RC[1] + (RR - 0.75) * np.sin(A)], 1); rib(w, ring2, YD, 0.7, 1.1, 1.2, 0.07)
for i, f in enumerate((0.0, 0.0, 0.0, 0.3, 1.0, 1.0, 0.25, 0.0, 0.4, 0.2, 0.0, 0.6)):   # what is left of the tracery
    if f: a = i * math.pi / 6 + 0.13; e = np.array([math.cos(a), 0, math.sin(a)]); c = np.array([RC[0], 0, RC[1]]); rib(w, np.array([c + e * (RR - 1.0), c + e * (RR - 1.0 - (RR - 2.7) * f)]), YD, 0.42, 0.7, 0.9, 0.05, (0, f < 1))
g = np.linspace(-0.5, 2.8, 12); rib(w, np.stack([RC[0] + 1.6 * np.cos(g), 0 * g, RC[1] + 1.6 * np.sin(g)], 1), YD, 0.42, 0.7, 0.8, 0.05, (0, 1))
for x in (-12.4, -5.9, 7.2, 12.0):   # buttresses towards the street; the eastern ones broke under the tower
    n = 9 if x == -5.9 else 6 if x < 0 else 5 if x < 8 else 3
    for k in range(n): z = k * 1.5 - 1; pt.hexa(w, lk.corners(0.95, 1.0 - 0.05 * k, z, z + 1.5, 0.93, 1.0 - 0.05 * (k + 1), (x, -TH / 2 - 0.75 + 0.05 * k)) + r.uniform(-0.03, 0.03, (8, 3)), 'stone_ruin', 0.09, skip='k' if k < n - 1 else '', tint=pt.shade(OLD, r))
for x, z in ((-7, 3.0), (-3.5, 4.2), (4, 3.6), (8, 5.2), (0.5, 5), (-10.5, 4.4), (11.5, 3.4)): s = r.uniform(1.0, 1.9); w.block((s * 1.3, s, s), (x, -z, -0.3), tuple(r.uniform(-20, 20, 2)) + (r.uniform(0, 180),), 'stone_ruin', bevel=0.09, jitter=0.1, single=True, tint=pt.shade(OLD, r))
w.collider('RoseWall', (WW, TH + 1.5, 12), (0, 0, -1)); moss(w, 0.55)
# a lit nest in the rose: somebody lives in the window
h = kit.Part('nest', seed=77); lk.build_house(h, lk.plan_house(77, 3.0, 2.8, 1, 'gable', h0=2.2, lit=1, rise=1.6, axis='y', lean=2, wall=('wood_plank', '#6A5142'), roofmat=('metal_rust', '#7A6458'))); w.merge(h, kit.mat4((-0.6, -0.4, RC[1] - RR + 1.05))); socket(w, (-0.6, -2.6, RC[1] - RR + 2.4), 'amber', 8, 1.2); w.deform(lambda V: V @ kit.rot(-4.5, 0, 0).T); w.deform(lambda V: V @ kit.rot(0, 0, 6).T + np.array([0, -55.6, 0]))

OLD = (0.94, 0.97, 1.0); fallen.tower(part('UND_NaveFallenTower', 52))

# ---- stumps of the outer aisles, behind the rows of houses
s = part('UND_NaveAisle', 61); r = s.r
for x, z, L, H_, yaw in ((-22.5, 214, 7, 9, 4), (-21, 188, 9, 12, -3), (24.5, 207, 6, 7, 5), (-20.5, 131, 6, 6.5, 6), (21.8, 219, 5, 11, -4)):
    n, m = int(L / 1.8), int(H_ / 1.25); tp = [m - int(abs(i - n * 0.4) * r.uniform(0.6, 1.6)) for i in range(n)]
    for i in range(n):
        for j in range(max(tp[i], 1)): e = j >= tp[i] - 1 or i in (0, n - 1); q = lk.corners(0.89, 0.95 + r.uniform(-0.05, 0.1), j * 1.25 - 1, j * 1.25 + 0.25, o=(i * 1.8 - L / 2 + (0.4 if j % 2 else 0), 0)); M = kit.mat4((x, -z, lp.level(x, z)), (0, 0, 90 + yaw)); pt.hexa(s, q + r.uniform(-0.03, 0.03, (8, 3)), 'stone_ruin', 0.08, skip='' if e else 'btlr', m=M, tint=pt.shade(OLD, r, 0.12))
moss(s)

# ---- people: lamps at the complete arch, a hut on the haunch at z = 124, ropes
q = part('UND_NaveLife', 71); a = U['naveArches'][4]; x, y = a['x'], -a['z']; k = np.array([x, y + 1.9 * 0 - 0.0, 16.3])
for sd in (-1, 1):
    X = x + sd * (6.2 - 1.75); bar(q, (X + sd * 0.4, y - 1.2, 5.1), (X - sd * 0.55, y - 1.2, 5.25), 0.14); lantern(q, (X - sd * 0.45, y - 1.2, 4.95), '#FFC070', 0.62); socket(q, (X - sd * 0.6, y - 1.3, 4.2), 'amber', 7.5, 1.0)
c = crowns[(124, 1)]; o = c[int(len(c) * 0.45)]; h = kit.Part('perch', seed=78); lk.build_house(h, lk.plan_house(78, 3.2, 2.9, 1, 'gable', h0=2.3, lit=1, rise=1.7, axis='x', lean=3, wall=('metal_rust', '#8C5434'), roofmat=('shingle_scrap', '#4F5A60')))
zt = 24 * 0.52 + 0.9; Xp = -1.5 + 11.5; q.merge(h, kit.mat4((Xp + 0.9, -124, zt + 6.3)));  [bar(q, (Xp + 0.9 + a_, -124 + b_, zt + 6.35), (Xp + 0.3 + a_ * 0.3, -124 + b_ * 0.8, zt + 2.6), 0.24) for a_ in (-1.4, 1.4) for b_ in (-1.3, 1.3)]; [bar(q, (Xp - 1.2, -124 + e, zt + 6.3), (Xp + 3.0, -124 + e, zt + 6.3), 0.38, 0.14, 'wood_plank') for e in np.arange(-1.9, 1.91, 0.42)]
socket(q, (Xp - 0.5, -126, zt + 7.6), 'amber', 7, 1.0); pt.ladder(q, (Xp + 2.0, -126.4, 0), (Xp + 1.9, -125.9, zt + 6.2), 0.6, every=0.6, tint=lk.WOOD)
# no rope across this arch: the air between the piers and the hand stays empty

for p in objs: p.build(); print(p.name, p.tris, end='  ')
print('\nall', sum(p.tris for p in objs)); kit.finish(dist=6.0, rays=40, ground=-0.05); kit.export('undercity/land_nave.glb'); print('total', round(time.time() - T0, 1), 's')
