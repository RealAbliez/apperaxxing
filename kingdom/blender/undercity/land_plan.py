"""The plan of the town: lanes, squares, canal, ground height, plots for houses, lamps. Pure numpy; world coordinates (x, z), z to the south.

    python blender/undercity/land_plan.py     draws the plan into shots/tmp/landmarks/plan.png
"""
import math, sys
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit
from parts import LAY
U = LAY['undercity']; sm = lambda p: kit.resample(kit.smooth_path(p, 10), 1.0)
STREET, ALLEY = sm(U['street']['points']), sm(U['alley']['points']); BX, BZ = U['basin']['center']; HAND = np.array([U['bearer']['pos'][0], U['bearer']['pos'][2]]); POOL = np.array([U['pool']['pos'][0], U['pool']['pos'][2]]); SPIRE = np.array([U['fallenSpire']['pos'][0], U['fallenSpire']['pos'][2]])
LANES = [  # (points, width, how busy 0..1)
    ([(-2, 170), (-20, 173), (-38, 166), (-58, 171), (-82, 163), (-110, 169), (-142, 160)], 3.4, 1.0),
    ([(-16, 117), (-26, 122), (-44, 117), (-62, 123), (-84, 112), (-112, 117), (-142, 104)], 3.2, 0.9),
    ([(3, 211), (-14, 207), (-34, 196), (-41, 181), (-38, 166), (-30, 146), (-26, 122), (-31, 102), (-36, 86), (-31, 65), (-12, 51), (10, 50), (30, 60), (44, 74)], 3.2, 0.8),
    ([(-60, 222), (-75, 197), (-82, 163), (-77, 138), (-84, 112), (-78, 88), (-66, 62), (-40, 40), (-8, 27), (26, 30), (58, 46)], 2.8, 0.55),
    ([(3, 213), (24, 217), (43, 207), (52, 190), (55, 168), (49, 148), (47, 130), (57, 112), (54, 94), (44, 74)], 3.2, 0.9),
    ([(43, 207), (72, 214), (92, 194), (97, 168), (90, 142), (93, 116), (85, 92), (68, 66), (58, 46)], 2.8, 0.55),
    ([(55, 168), (74, 172), (97, 168), (124, 176), (152, 169)], 2.8, 0.6),
    ([(47, 130), (68, 127), (90, 142), (118, 134), (148, 141)], 2.8, 0.6),
    ([(22, 216), (17, 200), (15, 184), (17, 168), (15, 156)], 2.4, 0.5),
    ([(4, 222), (6, 244), (-3, 264), (4, 292)], 3.4, 0.8),
    ([(-60, 222), (-38, 250), (-3, 264), (36, 254), (72, 214)], 2.8, 0.5),
    ([(-12, 51), (-15, 27), (-6, 2)], 2.6, 0.45), ([(30, 60), (40, 38), (34, 8)], 2.6, 0.45),
    ([(-41, 181), (-54, 196), (-75, 197), (-104, 208)], 2.4, 0.45), ([(-36, 86), (-56, 92), (-78, 88), (-108, 74)], 2.4, 0.45), ([(57, 112), (74, 108), (93, 116), (122, 104)], 2.4, 0.45)]
LANES = [(sm(p), w, b) for p, w, b in LANES]
SQUARES = [(-38, 166, 8.5, 'amber'), (55, 168, 8, 'amber'), (3, 213, 8.5, 'amber'), (-84, 112, 7.5, 'magenta'), (57, 112, 7.5, 'green'), (-3, 264, 8, 'amber'), (-31, 65, 7, 'amber'), (90, 142, 7, 'magenta'), (-75, 197, 7, 'green')]
CANAL = sm([(27, 97), (39, 87), (54, 81), (74, 80), (98, 88), (116, 106), (128, 128), (150, 142)]); CANAL2 = sm([(27, 97), (24, 76), (10, 62), (-10, 60), (-28, 54), (-52, 62), (-64, 80), (-68, 100), (-60, 112), (-62, 132), (-60, 150), (-70, 168), (-92, 184), (-112, 196)])
CW = 5.4
rows_ = lambda P: np.asarray(P, float).reshape(-1, 2)

def dist(P, L):
    """Distance from points (N,2) to a finely sampled path."""
    P = rows_(P); d = np.full(len(P), 1e9)
    for i in range(0, len(L), 200): d = np.minimum(d, np.min(np.linalg.norm(P[:, None] - L[None, i:i + 200], axis=2), axis=1))
    return d

def ground(x, z, carve=True, wide=False):
    """groundHeight of the blockout, plus the canal, the pool and a dip under the alley (its own floor is modelled elsewhere)."""
    P = np.stack([np.ravel(x), np.ravel(z)], 1).astype(float); r = np.hypot(P[:, 0] - BX, P[:, 1] - BZ); t = np.clip((r - U['basin']['inner']) / (U['basin']['outer'] - U['basin']['inner']), 0, 1); da = dist(P, ALLEY)
    lane = np.minimum(np.minimum(dist(P, STREET) - 5, da - 3), np.hypot(P[:, 0] - HAND[0], P[:, 1] - HAND[1]) - U['bearer']['plazaRadius']); h = t * t * (3 - 2 * t) * U['basin']['rim'] + np.clip(lane / 14, 0, 1) * (np.sin(P[:, 0] * 0.11) * np.cos(P[:, 1] * 0.09) * 1.6 + 1.2)
    far = np.where(r > 104)[0]      # beyond the town the slope rolls in soft heaps, except under the lanes
    if len(far):
        q = np.c_[P[far] / 34, np.zeros(len(far))]; off = np.min([dist(P[far], l) for l, _, _ in LANES], axis=0); h[far] += np.clip((r[far] - 104) / 40, 0, 1) * np.clip((off - 3) / 12, 0, 1) * (2.6 * kit.noise(q, 3) + 1.1 * kit.noise(q * 2, 9))
    if carve:
        c = np.minimum(np.minimum(dist(P, CANAL), dist(P, CANAL2)) - CW / 2, np.hypot(P[:, 0] - POOL[0], P[:, 1] - POOL[1]) - U['pool']['radius'] + 0.5); h = h - 3.0 * (np.clip((1.3 - c) / 0.4, 0, 1) if wide else np.clip(0.5 - c / 1.6, 0, 1));   # wide: the basin mesh, whose edge hides under the quays
        h -= 0.35 * np.clip((7.5 - da) / 2.5, 0, 1)
    return h.reshape(np.shape(x))
# ---- second pass: what came later keeps its room. The lots are drawn first, on the old lines, so the town does not change everywhere; then lanes and canal bend around it.
FEET = [np.array([c['from'][0], c['from'][2]], float) for c in LAY['chains']]      # the anchors of the giant chains, 11 x 11 m
DIAL = (0.5, 37.5, 17.0)       # the square behind the hand: open ground for its shadow
def bend(L, keep, reach=22.0):
    """Push a path out of the circles around the chain feet."""
    P = kit.resample(L, 0.15)
    for f in FEET:
        d = P - f; q = np.linalg.norm(d, axis=1); m = q < reach
        if q.min() < keep: P[m] = f + d[m] / np.maximum(q[m], 1e-6)[:, None] * (keep + q[m] * (reach - keep) / reach)[:, None]
    for _ in range(12): P[8:-8] = (P[:-16] + P[8:-8] * 2 + P[16:]) / 4
    return kit.resample(P, 1.0)
RING = (0.0, 150.0, 121.0)     # the broken ring wall of the old city: the town stays inside it, a few shanties lean against the outside
def ring_open(a):
    """Is the ring wall gone at this angle (radians, x = cos, z = sin)?"""
    p = np.array([RING[0] + RING[2] * math.cos(a), RING[1] + RING[2] * math.sin(a)]); q = math.degrees(a) % 360
    if min(dist([p], l)[0] - w / 2 for l, w, _ in LANES) < 2.6 or min(dist([p], CANAL)[0], dist([p], CANAL2)[0]) < CW / 2 + 2.6: return True
    return any(x < q < y for x, y in ((14, 21), (62, 68), (97, 128), (152, 170), (196, 214), (262, 292), (318, 330)))
OLD = [(l, w, b) for l, w, b in LANES]
def refine():
    """Bend lanes and canal. Call it after plots()."""
    global CANAL, CANAL2
    LANES[:] = [(bend(l, 7.6 + w / 2), w, b) for l, w, b in OLD]; CANAL, CANAL2 = bend(CANAL, 7.0 + CW / 2), bend(CANAL2, 7.0 + CW / 2)
def bridges():
    """[(centre, direction, width)] where a lane meets the canal."""
    out = []
    for l, w_, _ in LANES:
        for C in (CANAL, CANAL2):
            d = dist(l, C); near = np.where(d < 1.2)[0]
            for g in np.split(near, np.where(np.diff(near) > 6)[0] + 1) if len(near) else []:
                i = int(g[np.argmin(d[g])]); t = l[min(i + 3, len(l) - 1)] - l[max(i - 3, 0)]
                if any(np.linalg.norm(l[i] - o[0]) < 7 for o in out) or np.hypot(*(l[i] - POOL)) < U['pool']['radius'] + 4: continue
                out.append((l[i], t / np.linalg.norm(t), w_))
    return out
def tidy(out, VAR):
    """Take away the houses that stand in the way of a chain, a bridge end, a bent lane or the shadow of the hand."""
    BR = bridges(); keep = []; C = np.vstack([CANAL, CANAL2])
    for h in out:
        v, x, y, z, yaw, s = h; V = VAR[v]; b = (x, z, yaw, (V['w'] / 2 + 0.35) * s, (V['d'] / 2 + 0.55) * s)
        P = np.array([(x + a * b[3] * math.cos(yaw) + c * b[4] * math.sin(yaw), z - a * b[3] * math.sin(yaw) + c * b[4] * math.cos(yaw)) for a in (-1, -0.5, 0, 0.5, 1) for c in (-1, -0.5, 0, 0.5, 1)])
        bad = any(_sat(b, (f[0], f[1], 0.0, 6.3, 6.3)) for f in FEET) or any(_sat(b, (o[0], o[1], math.atan2(-t[1], t[0]), 8.6, w / 2 + 0.5)) for o, t, w in BR)
        bad |= dist(P, C).min() < CW / 2 + 0.1 or (min(math.hypot(x - f[0], z - f[1]) for f in FEET) < 28 and any(dist(P, l).min() < w / 2 - 0.25 for l, w, _ in LANES)) or np.hypot((P[:, 0] - DIAL[0]) / 1.1, P[:, 1] - DIAL[1]).min() < DIAL[2] - 1.0
        if not bad: keep.append(h)
    print('tidy: removed', len(out) - len(keep), 'houses, bridges', len(BR)); return keep

def market():
    """[(x, z, yaw, number)]: stalls in a loose ring on every square, backs to the houses. Call it after refine()."""
    out = []
    for k, (x, z, R, c) in enumerate(SQUARES):
        r = kit.rng(300 + k); n = 8
        for i in range(n):
            a = (i + r.uniform(-0.18, 0.18)) / n * 2 * math.pi + k; q = R * r.uniform(0.60, 0.70); X, Z = x + math.cos(a) * q, z + math.sin(a) * q
            if min(dist([(X, Z)], l)[0] - w / 2 for l, w, _ in LANES + [(STREET, 7.6, 1)]) < 0.75 or r.random() < 0.12: continue
            out.append((X, Z, math.pi / 2 - a + math.pi + r.uniform(-0.3, 0.3), 200 + k * 10 + i))      # the counter looks to the middle
    return out

def level(x, z): return float(ground(np.array([x]), np.array([z]), False)[0])

def _sat(a, b, gap=0.0):
    """Do two turned rectangles (x, z, yaw, half w, half d) overlap?"""
    for q in (a, b):
        c, s = math.cos(q[2]), math.sin(q[2])
        for ax in ((c, -s), (s, c)):
            dd = abs((b[0] - a[0]) * ax[0] + (b[1] - a[1]) * ax[1]); e = 0
            for r in (a, b): cr, sr = math.cos(r[2]), math.sin(r[2]); e += r[3] * abs(cr * ax[0] - sr * ax[1]) + r[4] * abs(sr * ax[0] + cr * ax[1])
            if dd > e + gap: return False
    return True

def plots(VAR):
    """VAR = list of dicts w, d, floors, tags. Returns [(variant, x, y, z, yaw, scale)]. yaw turns the front (+Z in three.js) towards the lane."""
    r = kit.rng(20); out, boxes, grid = [], [], {}
    every = [(STREET, 7.6)] + [(l, w) for l, w, _ in LANES]
    # two kinds of view must stay open: along the street to the hand, and from the alley (s_up) to the hand
    eye = np.array([30.6, 145.6]); vd = HAND + (3, 0) - eye; vl = np.linalg.norm(vd); vd /= vl
    def cap(x, z):
        q = np.array([x, z]) - eye; t = q @ vd; off = abs(q[0] * vd[1] - q[1] * vd[0]); c = 9
        if 0 < t < vl and off < 5 + t * 0.12: c = 1 if t < 40 else 2
        if np.hypot(x - HAND[0], z - HAND[1]) < 34 and z > 84: c = min(c, 2)
        return c
    def free(b, own=None, gap=0.1):
        p = np.array([(b[0] + sx * b[3] * math.cos(b[2]) + sy * b[4] * math.sin(b[2]), b[1] - sx * b[3] * math.sin(b[2]) + sy * b[4] * math.cos(b[2])) for sx in np.linspace(-1, 1, 3 if b[3] < 3.3 else 7) for sy in np.linspace(-1, 1, 3 if b[4] < 3.4 else 7)]); xs, zs = p[:, 0], p[:, 1]
        a = dist(p, ALLEY)[(zs > 114) & (zs < 200)]
        if len(a) and a.min() < 9.6: return False
        if min(dist(p, CANAL).min(), dist(p, CANAL2).min()) < CW / 2 + 0.6 or np.hypot(xs - POOL[0], zs - POOL[1]).min() < U['pool']['radius'] + 1.2 or np.hypot(xs - HAND[0], zs - HAND[1]).min() < U['bearer']['plazaRadius'] + 0.6: return False
        for i, (l, w) in enumerate(every):
            if dist(p, l).min() < w / 2 + (0.1 if i == own else 0.3): return False
        if abs(np.hypot(xs - RING[0], zs - RING[1]) - RING[2]).min() < 3.2: return False
        for q in SQUARES:
            if np.hypot(xs - q[0], zs - q[1]).min() < q[2] - 0.8: return False
        # the fallen spire lies here, and the nave stands beside the street
        c, s = math.cos(0.7), math.sin(0.7); lx, lz = (xs - SPIRE[0]) * c - (zs - SPIRE[1]) * s, (xs - SPIRE[0]) * s + (zs - SPIRE[1]) * c
        if ((np.abs(lz) < 6.5) & (lx > -10) & (lx < 28)).any(): return False
        if ((xs < 0) & (zs > 132) & (zs < 153) & (xs > -13)).any() or ((xs > 0) & (zs > 133) & (zs < 158) & (xs < 13)).any(): return False
        for a in U['naveArches']:
            hs = a.get('halfSpan', U['arch']['halfSpan'])
            for sd in (-1, 1):
                if _sat(b, (a['x'] + sd * hs, a['z'], 0.0, 1.5, 1.6)): return False
        if xs.min() < 15 and xs.max() > -15 and zs.min() < 58 and zs.max() > 46 and abs(b[1] - 55) < 5: return False
        k = (int(b[0] // 12), int(b[1] // 12))
        return not any(_sat(b, boxes[j], gap) for i in (-1, 0, 1) for jj in (-1, 0, 1) for j in grid.get((k[0] + i, k[1] + jj), ()))
    def put(v, x, z, yaw, s, h=None):
        V = VAR[v]; b = (x, z, yaw, (V['w'] / 2 + 0.15) * s, (V['d'] / 2 + 0.2) * s); y = min(level(x + sx * b[3], z + sz * b[4]) for sx in (-0.7, 0.7) for sz in (-0.7, 0.7)) + 0.15 if h is None else h
        grid.setdefault((int(x // 12), int(z // 12)), []).append(len(boxes)); boxes.append(b); out.append((v, x, y, z, yaw, s))
    def pick(lo, hi, want=None):
        c = [i for i, V in enumerate(VAR) if lo <= V['floors'] <= hi and V.get('tag', 'old') == 'old']; return int(c[int(r.integers(len(c)))]) if c else None
    def walk(L, w, own, lo, hi, skip, set_=0.25, main=False):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; last = [-1, -1]
        for side in (-1, 1):
            q = r.uniform(1, 4)
            while q < d[-1] - 3:
                x, z = np.interp(q, d, L[:, 0]), np.interp(q, d, L[:, 1]); rad = math.hypot(x - BX, z - BZ); h2 = hi if rad < 95 else max(lo, hi - 1 - int((rad - 95) / 40)); c = cap(x + 0, z)
                if main: c = min(c, 9 if z > 158.5 else 2 if z > 152 and side > 0 else (2 if z < 122 else 1 if side < 0 else 2) if z < 134 else 9)
                lo2 = 1 if c < lo else lo; v = pick(lo2, min(h2, c))
                for _ in range(4):
                    if v == last[0] or v == last[1]: v = pick(lo2, min(h2, c))
                if v is None or r.random() < skip * (1 + max(0, rad - 100) / 60): q += r.uniform(2, 5); continue
                V = VAR[v]; s = r.uniform(0.94, 1.06); m = min(q + V['w'] * s / 2, d[-1]); x, z = np.interp(m, d, L[:, 0]), np.interp(m, d, L[:, 1]); e = 1.5; t = np.array([np.interp(m + e, d, L[:, 0]) - np.interp(m - e, d, L[:, 0]), np.interp(m + e, d, L[:, 1]) - np.interp(m - e, d, L[:, 1])]); t /= np.linalg.norm(t) + 1e-9
                o = w / 2 + V['d'] * s / 2 + set_ + r.uniform(0.0, 0.7); X, Z = x + t[1] * o * side, z - t[0] * o * side; yaw = math.atan2(-t[1] * side, t[0] * side) + r.normal(0, 0.05)
                if cap(X, Z) < V['floors'] or not free((X, Z, yaw, (V['w'] / 2 + 0.1) * s, V['d'] / 2 * s), own): q += 1.1; continue
                put(v, X, Z, yaw, s); last = [v, last[0]]; q += V['w'] * s + r.uniform(0.2, 0.7)
    walk(STREET, 7.6, 0, 2, 4, 0.03, 0.55, True)
    # the main street is a closed row: whatever still fits into a gap goes there, narrow houses last
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(STREET, axis=0), axis=1))]; at_ = lambda q: np.array([np.interp(q, d, STREET[:, 0]), np.interp(q, d, STREET[:, 1])])
    for v in sorted((i for i, V in enumerate(VAR) if V.get('tag', 'old') == 'old'), key=lambda i: -VAR[i]['w']):
        V = VAR[v]
        for side in (-1, 1):
            for q in np.arange(1, d[-1] - 1, 0.7):
                for back in (0.55, 1.6, 3.0):
                    c = at_(q); t = at_(min(q + 1.5, d[-1])) - at_(q - 1.0); t /= np.linalg.norm(t); o = 3.8 + V['d'] / 2 + back; X, Z = c[0] + t[1] * o * side, c[1] - t[0] * o * side; yaw = math.atan2(-t[1] * side, t[0] * side)
                    top = 9 if Z > 158.5 else 2 if Z > 152 or Z < 134 else 1
                    if V['floors'] <= min(top, cap(X, Z)) and free((X, Z, yaw, V['w'] / 2, V['d'] / 2), 0): put(v, X, Z, yaw, 0.97); break
    n0 = len(out); rad = lambda x, z: math.hypot(x - RING[0], z - RING[1]); T = {t: [i for i, V in enumerate(VAR) if V.get('tag', 'old') == t] for t in ('old', 'row', 'mid', 'big', 'shed')}; kind = {}
    face = lambda ox, oz: math.atan2(-ox, -oz)      # the front looks against the outward direction
    fits = lambda v, x, z, yaw, s=1.0, own=None, gap=0.1: cap(x, z) >= VAR[v]['floors'] and free((x, z, yaw, VAR[v]['w'] / 2 * s, VAR[v]['d'] / 2 * s), own, gap)
    def lane(i):
        l, w, busy = LANES[i]; return l, w, busy, np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]
    def spot(i, q, side, off):
        """Point beside lane i at length q, off metres from its edge, with the outward direction."""
        l, w, _, d = lane(i); g = lambda u: np.array([np.interp(u, d, l[:, 0]), np.interp(u, d, l[:, 1])]); t = g(min(q + 1.5, d[-1])) - g(max(q - 1.5, 0)); t /= np.linalg.norm(t) + 1e-9; o = np.array([t[1], -t[0]]) * side; return g(q) + o * (w / 2 + off), o
    # 1. the big houses take the corners of the squares and a place every fifty metres along the lanes
    turn = 0; want = 52; big = []
    def try_big(x, z, yaw, own=None, only=None):
        nonlocal turn
        for k in range(len(T['big'])):
            v = T['big'][(turn + k) % len(T['big'])]
            if only is not None and v != T['big'][only]: continue
            if min([math.hypot(x - a, z - b) for a, b, c in big if c == v] + [1e9]) < 34 or min([math.hypot(x - a, z - b) for a, b, c in big] + [1e9]) < 15: continue
            if rad(x, z) < RING[2] - 6 and fits(v, x, z, yaw, 1.0, own): put(v, x, z, yaw, r.uniform(0.96, 1.05)); big.append((x, z, v)); turn += 1; return True
        return False
    for x, z, R, c in SQUARES:
        n = 0; k_ = SQUARES.index((x, z, R, c))
        for a in np.arange(36) / 36 * 6.283:      # a bath or a tenement first: they need the most room
            if n < 1 and try_big(x + math.cos(a) * (R + 7.0), z + math.sin(a) * (R + 7.0), face(math.cos(a), math.sin(a)), None, 3 if k_ % 3 == 1 else 2): n += 1
        for a in np.arange(18) / 18 * 6.283 + r.uniform(0, 1):
            if n < 2 and try_big(x + math.cos(a) * (R + 6.6), z + math.sin(a) * (R + 6.6), face(math.cos(a), math.sin(a))): n += 1
    for i in range(len(LANES)):
        L_ = lane(i)[3][-1]
        for side in (-1, 1):
            q = r.uniform(6, 40)
            while q < L_ - 8:
                p, o = spot(i, q, side, 6.4)
                if len(big) < want and try_big(*p, face(*o) + r.normal(0, 0.03), i + 1): q += r.uniform(38, 60)
                else: q += 2.5
    n1 = len(out)
    # 2. rows of three to five with shared walls, front corner to front corner, each house a little turned towards the lane
    rows = 0
    for i in range(len(LANES)):
        L_ = lane(i)[3][-1]
        for side in (-1, 1):
            q = r.uniform(1.5, 6)
            while q < L_ - 10:
                n = int(r.integers(3, 6)); C0, _ = spot(i, q, side, 0.45); run = []; u = q; last = -1; S_ = float(r.choice([0.98, 1.0, 1.25])) if dist([C0], ALLEY)[0] > 20 else 1.0
                for k in range(n):
                    c = [v for v in T['row'] if v != last and VAR[v]['floors'] <= (4 if rad(*C0) < 80 else 3 if rad(*C0) < 100 else 2)]; v = c[int(r.integers(len(c)))]; s = S_ * r.uniform(0.98, 1.03); W = VAR[v]['w'] * s
                    if u + W > L_ - 1: break
                    C1, _ = spot(i, u + W, side, 0.45); t = (C1 - C0) / (np.linalg.norm(C1 - C0) + 1e-9); o = np.array([t[1], -t[0]]) * side; back = r.choice([0.0, 0.0, 0.18, 0.4]); m = C0 + t * W / 2 + o * (VAR[v]['d'] * s / 2 + back)
                    if rad(*m) > RING[2] + 12 or not fits(v, *m, face(*o), s, i + 1): break
                    run.append((v, *m, face(*o), s)); C0 = C0 + t * (W - 0.06); u += W; last = v
                if len(run) >= 3 and r.random() < 0.93:
                    for h in run: put(*h[:3], h[3], h[4])
                    rows += 1; q = u + r.choice([1.4, 2.2, 3.2, 9.0, 13.0], p=[0.28, 0.26, 0.2, 0.16, 0.1])
                else: q += 1.7
    n2 = len(out)
    # 3. single houses in what is left along the lanes, small, middle-sized or a third bigger
    def single(x, z, far): 
        c = T['mid'] if r.random() < 0.62 and far < 112 else T['old']; c = [v for v in c if VAR[v]['floors'] <= min(cap(x, z), 5 if far < 60 else 4 if far < 85 else 2 if far < 108 else 1)]; return c[int(r.integers(len(c)))] if c else None
    for i in range(len(LANES)):
        L_ = lane(i)[3][-1]
        for side in (-1, 1):
            q = r.uniform(1, 4)
            while q < L_ - 2:
                p, _ = spot(i, q, side, 3.0); v = single(*p, rad(*p))
                if v is not None:
                    s = r.uniform(1.2, 1.32) if v < 14 and r.random() < 0.8 and dist([p], ALLEY)[0] > 24 and dist([p], STREET)[0] > 22 else r.uniform(0.94, 1.05); p, o = spot(i, q, side, VAR[v]['d'] * s / 2 + r.uniform(0.3, 1.4)); yaw = face(*o) + r.normal(0, 0.05)
                    if rad(*p) < 138 and fits(v, *p, yaw, s, i + 1): put(v, *p, yaw, s); q += VAR[v]['w'] * s + r.uniform(0.6, 3.0); continue
                q += 1.3
    n3 = len(out)
    # 4. second rows behind the first: they stand back to back with it or around small yards, thinning out towards the wall
    paths = np.vstack([l for l, w, b in LANES]); tang = np.vstack([np.gradient(l, axis=0) for l, w, b in LANES])
    for _ in range(2600):      # rows in the second line
        a, q = r.uniform(0, 6.283), math.sqrt(r.random()) * 108; p = np.array([RING[0] + math.cos(a) * q, RING[1] + math.sin(a) * q]); k = int(np.argmin(np.linalg.norm(paths - p, axis=1))); t = tang[k] / np.linalg.norm(tang[k]); o = p - paths[k]; sd = 1 if o @ np.array([t[1], -t[0]]) > 0 else -1; o = np.array([t[1], -t[0]]) * sd; run = []; bend_ = r.uniform(-0.06, 0.06); last = -1
        for _k in range(int(r.integers(3, 5))):
            c = [v for v in T['row'] if v != last and VAR[v]['floors'] <= (3 if q < 80 else 2)]; v = c[int(r.integers(len(c)))]; W = VAR[v]['w']; m = p + t * W / 2 + o * r.choice([0, 0, 0.3])
            if not fits(v, *m, face(*o), 1.0, None, 0.7): break
            run.append((v, *m, face(*o), 1.0)); p = p + t * (W - 0.06); last = v; c_, s_ = math.cos(bend_), math.sin(bend_); t = np.array([t[0] * c_ - t[1] * s_, t[0] * s_ + t[1] * c_]); o = np.array([o[0] * c_ - o[1] * s_, o[0] * s_ + o[1] * c_])
        if len(run) >= 3: rows += 1; n2 += len(run); [put(*h) for h in run]
    for _ in range(9000):
        a, q = r.uniform(0, 6.283), math.sqrt(r.random()) * 152; x, z = RING[0] + math.cos(a) * q, RING[1] + math.sin(a) * q
        if q > 112 and r.random() > (0.10 if q < 132 else 0.0): continue
        k = int(np.argmin((paths[:, 0] - x) ** 2 + (paths[:, 1] - z) ** 2)); t = tang[k]; yaw = math.atan2(-t[1], t[0]) + int(r.integers(4)) * math.pi / 2 + r.normal(0, 0.07); v = single(x, z, q)
        if v is None: continue
        s = r.uniform(1.18, 1.32) if v < 14 and r.random() < 0.8 and q < 112 and dist([(x, z)], ALLEY)[0] > 24 and dist([(x, z)], STREET)[0] > 22 else r.uniform(0.92, 1.05)
        if fits(v, x, z, yaw, s, None, 0.7): put(v, x, z, yaw, s)
    n4 = len(out)
    # 5. sheds against backs and sides
    for h in list(out[n0:n4]):
        v, x, y, z, yaw, s = h
        if r.random() > 0.5: continue
        V = VAR[v]; w = T['shed'][int(r.integers(len(T['shed'])))]; S = VAR[w]; f = np.array([math.sin(yaw), math.cos(yaw)]); e = np.array([math.cos(yaw), -math.sin(yaw)]); side = r.random() < 0.35 and V.get('tag') != 'row'
        if side: k = 1 if r.random() < 0.5 else -1; p = np.array([x, z]) + e * k * (V['w'] * s / 2 + S['d'] / 2 + 0.12) + f * r.uniform(-1, 1); yy = math.atan2(e[0] * k, e[1] * k)
        else: p = np.array([x, z]) - f * (V['d'] * s / 2 + S['d'] / 2 + 0.12) + e * r.uniform(-0.8, 0.8); yy = yaw + math.pi
        if fits(w, *p, yy, 0.94, None, -0.32) and rad(*p) < 134: put(w, *p, yy, 1.0, min(y, level(*p) + 0.15))
    N = n4; bigs = sum(VAR[h[0]].get('tag') == 'big' for h in out); mids = sum(VAR[h[0]].get('tag') == 'mid' or h[5] > 1.15 for h in out)
    print(f'houses {N}: street {n0}, big {bigs} ({100 * bigs // N} %), a third bigger {mids} ({100 * mids // N} %), {n2 - n1} in {rows} rows ({100 * (n2 - n1) // N} %), sheds {len(out) - n4}'); return out, boxes

def yards(H, VAR, n=170):
    """[(x, z, free radius, angle of the lane)]: open places between the houses, for washing, trees and awnings. Call it after tidy()."""
    r = kit.rng(91); B = np.array([(h[1], h[3], h[4], VAR[h[0]]['w'] / 2 * h[5], VAR[h[0]]['d'] / 2 * h[5]) for h in H]); out = []; every = [(STREET, 11.0), (ALLEY, 26.0)] + [(l, w) for l, w, _ in LANES]
    for _ in range(9000):
        a, q = r.uniform(0, 6.283), math.sqrt(r.random()) * 114; x, z = RING[0] + math.cos(a) * q, RING[1] + math.sin(a) * q
        if out and min((x - o[0]) ** 2 + (z - o[1]) ** 2 for o in out) < 36: continue
        c, s = np.cos(B[:, 2]), np.sin(B[:, 2]); dx, dz = x - B[:, 0], z - B[:, 1]; u, v = np.abs(dx * c - dz * s) - B[:, 3], np.abs(dx * s + dz * c) - B[:, 4]; R = np.where((u < 0) & (v < 0), -1, np.hypot(np.maximum(u, 0), np.maximum(v, 0))).min()
        if R < 1.7: continue
        R = min([R] + [dist([(x, z)], l)[0] - w / 2 - 0.3 for l, w in every] + [dist([(x, z)], C)[0] - CW / 2 - 2.6 for C in (CANAL, CANAL2)] + [math.hypot(x - q_[0], z - q_[1]) - q_[2] for q_ in SQUARES] + [math.hypot(x - f[0], z - f[1]) - 9 for f in FEET] + [np.hypot(*(np.array([x, z]) - POOL)) - 13, np.hypot(*(np.array([x, z]) - HAND)) - 23, math.hypot(x - DIAL[0], z - DIAL[1]) - 18])
        lx, lz = (x - SPIRE[0]) * math.cos(0.7) - (z - SPIRE[1]) * math.sin(0.7), (x - SPIRE[0]) * math.sin(0.7) + (z - SPIRE[1]) * math.cos(0.7)
        if R < 1.7 or (abs(lz) < 9 and -13 < lx < 31) or (abs(x) < 19 and z > 98) or (abs(x) < 20 and z < 62): continue
        k = int(np.argmin(np.hypot(dx, dz))); out.append((x, z, min(R, 5.0), B[k, 2]))
        if len(out) >= n: break
    print('yards', len(out)); return out

def lamps():
    """[(x, y, z, colour, strength, radius, kind)]: lamp posts along the street and lanes. kind 0 = post, 1 = square."""
    r = kit.rng(5); out = []
    def along(L, w, step, k, col, rad):
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; q = r.uniform(2, step); side = 1
        while q < d[-1] - 1:
            x, z = np.interp(q, d, L[:, 0]), np.interp(q, d, L[:, 1]); i = min(len(L) - 2, int(np.searchsorted(d, q))); t = L[i + 1] - L[i]; t /= np.linalg.norm(t); X, Z = x + t[1] * side * (w / 2 - 0.15), z - t[0] * side * (w / 2 - 0.15); far = math.hypot(x - BX, z - BZ)
            if r.random() > max(0, far - 105) / 60 and dist([(X, Z)], ALLEY)[0] > 9 and np.hypot(X - HAND[0], Z - HAND[1]) > 21:
                c = col
                for s in SQUARES:
                    if s[3] != 'amber' and math.hypot(X - s[0], Z - s[1]) < 19: c = s[3]
                out.append((X, level(X, Z), Z, c, k * r.uniform(0.75, 1.25), rad, math.atan2(-t[1] * side, t[0] * side)))
            q += step * r.uniform(0.75, 1.3); side = -side
    keepL = LANES[:]; LANES[:] = OLD
    along(STREET, 7.6, 6.6, 0.85, 'amber', 8)
    for l, w, b in LANES: along(l, w, 8.5 + 7 * (1 - b), 0.55 + 0.65 * b, 'amber', 7.5)
    for x, z, R, c in SQUARES:
        for a in np.arange(3) * 2.094 + r.uniform(0, 2): X, Z = x + math.cos(a) * R * 0.7, z + math.sin(a) * R * 0.7; out.append((X, level(X, Z), Z, c, 1.0 if c == 'amber' else 1.5, 9, a))
    for a in np.radians(np.arange(20, 360, 40)): X, Z = HAND + 19.0 * np.array([math.cos(a), math.sin(a)]); out.append((X, level(X, Z), Z, 'amber', 0.8, 7, a)) if abs(X + 3.5) > 6 or Z < 80 else None
    LANES[:] = keepL; res = []
    for x, y, z, c, k, rad, a in out:   # lamps follow the bent lanes
        for f in FEET:
            d = np.array([x, z]) - f; q = np.linalg.norm(d)
            if q < 9.4: x, z = f + d / max(q, 1e-6) * (9.4 + 0.2 * q)
        if dist([(x, z)], np.vstack([CANAL, CANAL2]))[0] > CW / 2 + 0.3: res.append((x, level(x, z), z, c, k, rad, a))
    return res

if __name__ == '__main__':
    import cv2
    from land_city_plan import VAR, PLAN
    H, B = plots(VAR); refine(); H = tidy(H, VAR); Y = yards(H, VAR); im = np.full((1100, 1100, 3), 40, np.uint8); k = 3.4; q = lambda x, z: (int(550 + (x - BX) * k), int(550 + (z - 150) * k))
    for L, w in [(CANAL, CW), (CANAL2, CW)]: cv2.polylines(im, [np.array([q(*p) for p in L])], 0, (120, 90, 20), int(CW * k))
    for l, w in [(STREET, 7.6), (ALLEY, 4)] + [(l, w) for l, w, _ in LANES]: cv2.polylines(im, [np.array([q(*p) for p in l])], 0, (90, 110, 120), int(w * k))
    for v, x, y, z, yaw, s in H:
        V = VAR[v]; c, sn = math.cos(yaw), math.sin(yaw); a, d = V['w'] / 2 * s, V['d'] / 2 * s; col = dict(old=(110, 110, 110), row=(90, 140, 200), mid=(170, 190, 120), big=(230, 230, 240), shed=(80, 70, 90))[V.get('tag', 'old')]; P = np.array([q(x + i * a * c + j * d * sn, z - i * a * sn + j * d * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); cv2.fillPoly(im, [P], col); cv2.polylines(im, [P], 1, (30, 30, 30), 1)
    for x, z, R, a in Y: cv2.circle(im, q(x, z), int(R * k), (60, 130, 70), 1)
    for a in np.radians(np.arange(0, 360, 1.5)): cv2.circle(im, q(RING[0] + RING[2] * math.cos(a), RING[1] + RING[2] * math.sin(a)), 5, (200, 120, 160), -1) if not ring_open(a) else None
    for l in lamps(): cv2.circle(im, q(l[0], l[2]), 2, dict(amber=(60, 160, 255), green=(90, 255, 90), magenta=(200, 60, 255))[l[3]], -1)
    cv2.circle(im, q(*HAND), 24, (200, 220, 220), -1); cv2.circle(im, q(*POOL), 26, (150, 120, 40), -1); cv2.imwrite('/home/user/apperaxxing/kingdom/shots/tmp/landmarks/plan.png', im)
