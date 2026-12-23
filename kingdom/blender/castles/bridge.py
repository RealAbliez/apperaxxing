"""The gate bridge: four spans, one gap, piers that come apart in the air.   python blender/castles/bridge.py -> castles/bridge.glb

Everything is modelled straight in the bridge frame (s away from the gate, q east, h above the deck) and bent into place at the very end."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from broken import *  # noqa: F403
import parts as P  # noqa: E402

N = BR['spans']; SPAN = LEN / N; PIER = [SPAN * i for i in range(N + 1)]; G0, G1 = GAP; CLEAR = BR['width'] / 2
HALF, RISE, SPRING, RING = SPAN / 2 - 1.5, 5.1, -7.2, 0.82       # arch: half opening, height, spring line, thickness of the ring
WALL, OUT = 3.30, 3.62                                            # spandrel face, outer face of the parapet
IVORY, TRIM, PAVE, GOLD = 'stone_ivory', 'stone_trim', 'paving_ivory', 'gold_aged'
ARCH = arch_curve(HALF, RISE, 0.55, 14) + [0, SPRING]
kit.reset(); R = kit.rng(7)
CENTRE = [(i + 0.5) * SPAN for i in range(N)]


def side(k):
    """Rotation that turns a piece made for the east side (k = 1) into one for the west side (k = -1). Along the wall use k * s."""
    return spin(0 if k > 0 else 180)


def stonetint(g, a=0.10):
    """Every stone leans a little towards butter, rose or lavender."""
    h = [(1.0, 0.97, 0.90), (1.0, 0.94, 0.92), (0.94, 0.93, 1.0), (1.0, 1.0, 0.98)][g.integers(4)]; v = 1 - g.uniform(0, a); return tuple(1 - (1 - v * c) * 0.9 for c in h)


def soffit(s):
    """Height of the arch soffit at s (nan over a pier)."""
    i = min(int(s / SPAN), N - 1); return float(np.interp(s - CENTRE[i], ARCH[:, 0], ARCH[:, 1], left=np.nan, right=np.nan))


# ------------------------------------------------------------------ arches
def archivolt(p, c, k, gone):
    """Two carved lines that run without a break along the arch: a fat roll on the inner edge and a hood on the outer one. They make the ring read as one rib from afar."""
    C = kit.resample(ARCH, 1.0); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; M = np.stack([-T[:, 1], T[:, 0]], 1); keep = np.ones(len(C), bool) if gone is None else (c + C[:, 0] < gone[0]) | (c + C[:, 0] > gone[1])
    for prof, mid in (([(-0.075, -0.30), (-0.11, -0.02), (-0.03, 0.13), (0.10, 0.17), (0.21, 0.11), (0.23, -0.04)], 0.0), ([(-0.09, -0.04), (-0.08, 0.17), (0.02, 0.27), (0.16, 0.24), (0.20, 0.10), (0.20, -0.06)], RING * 1.02)):
        if k < 0: continue                                                 # the weather side is only ever seen from far away: plain wedge stones
        A = np.array(prof); E = np.array([0.1, 0.7, 1.0, 0.8, 0.2, 0.0]) if mid == 0 else np.array([0, 0.3, 1.0, 0.7, 0.1, 0.0]); n = len(A)
        for run in np.split(np.arange(len(C)), np.nonzero(np.diff(keep.astype(int)))[0] + 1):
            if not keep[run[0]] or len(run) < 2: continue
            R_ = [np.c_[np.full(n, c) + C[i, 0] + M[i, 0] * (mid + A[:, 0]), k * (WALL + 0.08 + A[:, 1]), C[i, 1] + M[i, 1] * (mid + A[:, 0])] for i in run]
            loft(p, R_, TRIM, [E] * len(R_), closed=False, caps=(gone is not None,) * 2, flip=k < 0, tint=(1.0, 0.985, 0.955))
    F = kit.resample(ARCH, 0.05); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F, axis=0), axis=1))]; T = np.gradient(F, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N_ = np.stack([-T[:, 1], T[:, 0]], 1); n = 11; e = d[-1] * np.arange(n + 1) / n; at = lambda A, u: np.interp(u, d, A)
    def surf(U, V, D): U = -k * U; return np.c_[c + at(F[:, 0], U) + at(N_[:, 0], U) * V, k * (WALL + D), at(F[:, 1], U) + at(N_[:, 1], U) * V]
    for j in range(n):                                                     # the wedge stones between the two lines, each a real stone with its own tone
        a, b_ = e[j] + 0.008, e[j + 1] - 0.008; s = c + at(F[:, 0], (a + b_) / 2)
        if gone is not None and gone[0] - 0.2 < s < gone[1] + 0.2: continue
        m = (a + b_) / 2; v0, v1 = (0.22, 0.74) if k > 0 else (0.03, 0.86); o = np.array([(a, v0), (m, v0), (b_, v0), (b_, v1), (m, v1), (a, v1)]); stone(p, ccw(o * [-k, 1]), surf, p.r.uniform(0.10, 0.13), 0.0, TRIM, 0.035, tuple(np.array(stonetint(p.r, 0.05)) * (0.96 if j % 2 else 0.88)), 0.0, swap=False)


def ribs(p, i):
    """Three ribs of wedge stones and the vault between them. Over the gap each rib ends somewhere else."""
    c = CENTRE[i]; broken = PIER[i] < G0 < PIER[i + 1]
    for q0, q1, size, seg, cut in ((WALL - 0.80, WALL + 0.02, 1.30, 3, (0.35, 0.10)), (-0.48, 0.48, 1.45, 1, (-0.35, 0.75)), (-WALL - 0.02, -WALL + 0.80, 1.30, 3, (0.95, -0.35))):
        C = kit.resample(ARCH, size); n = len(C) - 1; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; M = np.stack([-T[:, 1], T[:, 0]], 1); mid = int(np.argmin(np.abs((C[:-1, 0] + C[1:, 0]) / 2)))
        for k in range(n):
            s = c + (C[k, 0] + C[k + 1, 0]) / 2; key = k == mid and seg == 3 and not broken
            if broken and G0 + cut[0] < s < G1 - cut[1]: continue
            g = -0.004; a, b = C[k] + T[k] * g, C[k + 1] - T[k + 1] * g; t = RING * (1.22 if key else 1 + p.r.uniform(-0.03, 0.07)); e = (0.10 if key else 0) + p.r.uniform(0, 0.03); a0 = a - (M[k] * 0.14 if key else 0); b0 = b - (M[k + 1] * 0.14 if key else 0)
            y0, y1 = q0 - (e if q0 < -1 else 0), q1 + (e if q0 > 1 else 0); u, v = a + M[k] * t, b + M[k + 1] * t; z = lambda w, y: (c + w[0], y, w[1])
            p.hexa([z(a0, y0), z(b0, y0), z(b0, y1), z(a0, y1), z(u, y0), z(v, y0), z(v, y1), z(u, y1)], TRIM, bevel=0.05, seg=1, tint=stonetint(p.r, 0.04), skip_faces=() if broken and G0 - 1.8 < s < G1 + 1.8 else (1,))
        if seg == 3: archivolt(p, c, 1 if q0 > 0 else -1, (G0 + cut[0] - 0.12, G1 - cut[1] + 0.12) if broken else None)
    V, F, U = [], [], []; C = offset_curve(kit.resample(ARCH, 0.9), 0.24); m = 5; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    for a in C: V += [(c + a[0], q, a[1]) for q in np.linspace(-WALL + 0.5, WALL - 0.5, m)]
    for k in range(len(C) - 1):
        s = c + (C[k, 0] + C[k + 1, 0]) / 2
        if broken and G0 - 0.1 < s < G1 + 0.2: continue
        for j in range(m - 1): f = (k * m + j, k * m + j + 1, (k + 1) * m + j + 1, (k + 1) * m + j); F.append(f); U += [(d[x // m], V[x][1]) for x in f]
    V = np.array(V); V[:, 2] += kit.noise(V * 0.8, 5) * 0.03; p.mesh(V, F, IVORY, U, None, (0.93, 0.91, 0.95))


# ------------------------------------------------------------------ side walls with a round opening over every pier
EYE = (0.98, -4.35)

def spandrel(p, i):
    s0 = PIER[i]; lo = CENTRE[i - 1] if i else -1.4; hi = CENTRE[i] if i < N else LEN + 1.4; top = -0.30; right = i == 2; left = i == 3
    X = offset_curve(ARCH, RING * 0.6)
    outl = [(lo, top)]
    if i: outl += [(CENTRE[i - 1] + x, y) for x, y in X if x > 0.02]
    else: outl += [(lo, SPRING - 0.2)]
    if i < N: outl += [(CENTRE[i] + x, y) for x, y in X if x < -0.02]
    else: outl += [(hi, SPRING - 0.2)]
    outl += [(hi, top)]; outl = np.array(outl)
    if i: outl = np.vstack([outl[:1], [(CENTRE[i - 1], X[:, 1].max())], outl[1:]])
    if i < N: outl = np.vstack([outl[:-1], [(CENTRE[i], X[:, 1].max())], outl[-1:]])
    if right: outl = clip2(outl, (1, 0), G0 - 0.55)                       # the torn stones take over from here
    if left:                                                               # this side of the gap keeps the crown of the broken arch and a little more
        more = [(CENTRE[2] + x, float(np.interp(x, X[:, 0], X[:, 1]))) for x in np.linspace(-0.03, G1 + 0.5 - CENTRE[2], 4)]; outl = np.vstack([[(G1 + 0.5, top)], more[::-1], outl[1:]])
    a = np.linspace(0, 2 * np.pi, 20, endpoint=False); hole = np.stack([s0 + np.cos(a) * (EYE[0] + 0.12), EYE[1] + np.sin(a) * (EYE[0] + 0.12)], 1); holes = [hole] if 0 < i < N else []
    for k in (1, -1):
        surf = lambda U, V, D, k=k: np.c_[-k * U, k * (WALL + D), V]; f = (lambda Q: np.c_[-Q[:, 0], Q[:, 1]][::-1]) if k > 0 else (lambda Q: np.asarray(Q))
        def rel(u, v, w, h, k=k):
            s = -k * (u + w / 2); d = abs(s - s0); y = v + h / 2; e = math.hypot(s - s0, y - EYE[1])
            return 0.85 if d < 2.2 and y < -5.6 else 0.7 if e < 2.0 else 0.55 if min(abs(s - G0), abs(s - G1)) < 1.8 else 0.09
        wall(p, surf, ccw(f(outl)), [ccw(f(h)) for h in holes], IVORY, 1.0, (R.uniform(0, 4), 0.0), 0.02, rel, (0.03, 0.09), 0.03, (1, 1, 1))
        if holes:                                                          # ring of wedge stones
            n = 9; r0, r1 = EYE[0] - 0.04, EYE[0] + 0.42
            for j in range(n):
                t0, t1 = (2 * np.pi * (j + o) / n + 0.3 for o in (0.012, 0.988)); z = lambda r, t, q: (s0 + math.cos(t) * r, q, EYE[1] + math.sin(t) * r); e = R.uniform(0.09, 0.14); y = (WALL - 0.3, WALL + e) if k > 0 else (-WALL - e, -WALL + 0.3)
                p.hexa([z(r0, t1, y[0]), z(r0, t0, y[0]), z(r0, t0, y[1]), z(r0, t1, y[1]), z(r1, t1, y[0]), z(r1, t0, y[0]), z(r1, t0, y[1]), z(r1, t1, y[1])], TRIM, bevel=0.045, seg=1, tint=stonetint(p.r, 0.07))
    if holes:                                                              # tunnel through the pier
        r = EYE[0]; n = 14; V, F, U = [], [], []
        for q in np.linspace(-WALL + 0.2, WALL - 0.2, 4): V += [(s0 + math.cos(t) * r, q, EYE[1] + math.sin(t) * r) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)]
        for b in range(3):
            for j in range(n): x = (j + 1) % n; f = (b * n + j, b * n + x, (b + 1) * n + x, (b + 1) * n + j); F.append(f); U += [(0.45 * (j + (o in (1, 2))), V[v][1]) for o, v in enumerate(f)]
        V = np.array(V); p.mesh(V, F, IVORY, U, None, (0.95, 0.92, 0.96))


def clip2(P_, n, d):
    """Cut a polygon with a straight line: keeps n.x <= d."""
    n = np.asarray(n, float); out = []; s = P_ @ n - d
    for i in range(len(P_)):
        a, b, sa, sb = P_[i], P_[(i + 1) % len(P_)], s[i], s[(i + 1) % len(P_)]
        if sa <= 0: out.append(a)
        if sa * sb < 0: out.append(a + (b - a) * sa / (sa - sb))
    return np.array(out)

def ccw(P_): x, y = P_[:, 0], P_[:, 1]; return P_ if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) > 0 else P_[::-1]


# ------------------------------------------------------------------ torn edges at the gap
def tornstone(p, size, m, d, seed):
    """One stone of the broken wall. Its outer end is torn, about one in three still has its old cut face there and only lost a corner."""
    g = kit.rng(seed); x, y, z = size; S = Broken((-x / 2 - 0.1, -y / 2 - 0.08, -z / 2 - 0.08), (x / 2 + 0.1, y / 2 + 0.08, z / 2 + 0.08), 0.032); S.slab((0, 0, 0), size, round=0.05)
    if g.random() < 0.68: S.tear((d, g.uniform(-0.45, 0.45), g.uniform(-0.45, 0.35)), x * g.uniform(0.28, 0.42), 0.17, seed, 0.40)
    else: S.tear((d, g.choice([-1, 1]) * g.uniform(0.6, 1.4), g.uniform(-1, 1)), 0.0, 0.09, seed, 0.30, at=(d * (x / 2 - 0.12), 0, 0))
    S.carve(p, (IVORY, 'rock_cliff'), 88, 0.05, m, (stonetint(g), (1.0, 0.95, 0.94)), angle=30)


def torn(p, edge, d):
    """The wall of separate stones you see where the bridge broke off. d = +1: the gap lies towards +s."""
    g = p.r; bottom = soffit(edge + d * 0.1) + 0.32; z = -0.22; row = 0
    while z > bottom:
        h = g.uniform(0.46, 0.66); h = z - bottom if z - bottom - h < 0.3 else h; q = -WALL - 0.05; first = True
        while q < WALL - 0.05:
            w = g.uniform(0.85, 1.5) * (0.6 if first and row % 2 else 1); w = WALL + 0.05 - q if WALL - q - w < 0.5 else w; first = False
            reach = d * (0.30 * math.sin(q * 1.3 + row * 0.9 + (0 if d > 0 else 2)) + g.uniform(-0.25, 0.30)) - d * (0.10 * row if d > 0 else 0.0); L = g.uniform(1.0, 1.5)
            x = edge + reach - d * L / 2; tornstone(p, (L, w - 0.025, h - 0.02), kit.mat4((x, q + w / 2, z - h / 2), g.normal(0, 1.1, 3)), d, int(g.integers(1e6))); q += w
        z -= h; row += 1


# ------------------------------------------------------------------ piers that come apart
PH = [0.95, 0.90, 0.92, 0.88, 0.84, 0.80, 0.76, 0.72, 0.66, 0.60, 0.52]      # heights of the courses of a pier; its tip hangs 0.7 m below the last one
TIP = SPRING - 0.3 - sum(PH) - 0.4
TONE = np.array([(1, 1, 0.99), (0.90, 0.85, 0.78), (0.80, 0.78, 0.88), (0.72, 0.67, 0.68)])

def pier(p, i, full=True):
    """Impost, then course under course, each a little smaller: an upturned stepped spire on a solid heart. Nine stones are missing, the others sit tight."""
    s0 = PIER[i]; g = kit.rng(100 + i); z = SPRING
    for k in (1, -1):                                                      # impost moulding on the four sides
        prof = [(WALL - 0.1, -0.34), (WALL + 0.06, -0.34), (WALL + 0.10, -0.20), (WALL + 0.27, -0.10), (WALL + 0.27, 0.10), (WALL + 0.10, 0.16)]
        bar(p, prof, 3.46, TRIM, m=kit.mat4((s0, 0, SPRING)) @ side(k), r=0.04, seg=1)
        prof = [(1.35, -0.34), (1.52, -0.34), (1.56, -0.20), (1.72, -0.10), (1.72, 0.08), (1.45, 0.16)]
        bar(p, prof, 2 * WALL + 0.52, TRIM, m=kit.mat4((s0, 0, SPRING)) @ spin(90 if k < 0 else -90), r=0.04, seg=1)
    n = len(PH) if full else 4; bend = g.uniform(-0.18, 0.18, 2); turn = g.choice([-1, 1]) * 7.0
    dim = lambda t: (1.50 * (1 - t) ** 0.62 + 0.16, (WALL - 0.02) * (1 - t) ** 0.86 + 0.22)                       # half sizes along the bridge and across it
    top = SPRING - 0.3; deep = sum(PH)
    if full:                                                               # the heart of the pier: rough masonry in one piece, down to a point under the last course
        R_ = []; lv = [0.0, 0.14, 0.28, 0.42, 0.56, 0.69, 0.81, 0.91, 1.0, 1.085]; a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        for j, t in enumerate(lv):
            hs, hq = dim(min(t, 0.985)); k = 0.86 if t < 0.95 else 0.80 if t < 1.05 else 0.16; hs, hq = max(hs * k - 0.10, 0.10), max(hq * k - 0.12, 0.10); u = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.55; v = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.55; w = 1 + (g.uniform(-0.05, 0.05, 14) if j else 0)
            R_.append(np.c_[s0 + bend[0] * t * t + u * hs * w, bend[1] * t * t + v * hq * w, np.full(14, SPRING - 0.1 - deep * t) - (g.uniform(-0.12, 0.12, 14) if 0 < j < 9 else 0)])
        loft(p, R_[::-1], 'rock_cliff', [0.5] + [g.choice([0.0, 0.35], 14) for _ in R_[1:]], caps=(True, False), tint=(0.93, 0.86, 0.86))
    todo = []
    for L in range(n):
        t = L / (len(PH) - 1) if full else L * 0.08; h = PH[L]; hs, hq = dim(t * 0.97); hs, hq = hs * g.uniform(0.97, 1.03), hq * g.uniform(0.975, 1.02); ns = 2 if hs > 0.72 else 1; nq = max(1, int(round(2 * hq / 1.55)))
        off = (0.16 if L % 2 else -0.16) if nq > 1 else 0; qs = np.linspace(-hq, hq, nq + 1) + np.r_[0, np.full(max(nq - 1, 0), off) + g.uniform(-0.10, 0.10, max(nq - 1, 0)), 0]
        for a in range(ns):
            split = g.uniform(-0.12, 0.12) + 0.10 * (-1) ** L if ns == 2 else 0; x0, x1 = ((-hs, split), (split, hs))[a] if ns == 2 else (-hs, hs)
            for b in range(nq): todo.append((L, t, x0, x1, qs[b], qs[b + 1], z - h / 2, h, b in (0, nq - 1)))
        z -= h
        if L in (1, 4) and full: p.socket(f'SKT_drip_pier_{i}{L}', (s0, 0, z - 0.2))
    free = [k for k, q in enumerate(todo) if 2 <= q[0] < n - 1]; w = np.array([(1.0 if todo[k][8] else 0.35) * (0.5 + todo[k][1]) for k in free]) if full else None; lost = []
    while full and len(lost) < 9 and len(w) and w.sum() > 0:               # nine stones have dropped out, never two beside each other
        k = free[int(g.choice(len(free), p=w / w.sum()))]; lost.append(k); q = todo[k]
        for j, o in enumerate(free): w[j] = 0 if o == k or (abs(todo[o][6] - q[6]) < 1.0 and min(todo[o][3], q[3]) - max(todo[o][2], q[2]) > -0.1 and min(todo[o][5], q[5]) - max(todo[o][4], q[4]) > 0.1) or (todo[o][0] == q[0] and w[j] < 9) else w[j]
        if w.sum() == 0: w = np.array([0.0 if o in lost else 1.0 for o in free]) if len(lost) < 9 else w
    for k, (L, t, x0, x1, q0, q1, zc, h, side_) in enumerate(todo):
        if k in lost: continue
        yaw = turn * t ** 1.5; m = kit.rot(z=yaw); pos = m @ np.array([(x0 + x1) / 2, (q0 + q1) / 2, 0]); loose = max(t - 0.25, 0); out = [(np.sign(pos[0]) * g.random(), np.sign(pos[1]) * g.random(), -0.8)] if side_ and L > 2 and g.random() < 0.10 + 0.25 * t else []
        push = np.array([np.sign(pos[0]), np.sign(pos[1])]) * g.uniform(0, 0.012, 2) * (L > 0)
        chunk(p, (x1 - x0 - 0.022, q1 - q0 - 0.022, h - 0.018), (s0 + bend[0] * t * t + pos[0] + push[0], bend[1] * t * t + pos[1] + push[1], zc), g.normal(0, 1, 3) * [1.2 * loose, 1.2 * loose, 1.2 * loose] + [0, 0, yaw], chips=int(g.random() < 0.3), broken=out, bevel=0.055, seg=1, tints=(tuple(np.array(stonetint(g, 0.07)) * TONE[int(g.choice(4, p=(0.4, 0.3, 0.2, 0.1)))]), (0.95, 0.89, 0.88)), rng=g)


# ------------------------------------------------------------------ deck
def flags(p, s0, s1, torn0=0.0, torn1=0.0):
    """Hand-laid flagstones in wandering courses, a paler path in the middle, edges sunken and mossy."""
    g = p.r; q = np.linspace(-3.2, 3.2, 9); nq = len(q); ns = int((s1 - s0) / 0.8) + 1; S = np.linspace(s0 + 1.1 * torn0, s1 - 1.1 * torn1, ns); V = np.array([(s, b, -0.055 - 0.05 * abs(b / 3) ** 3) for s in S for b in q]); F = [(i * nq + j, (i + 1) * nq + j, (i + 1) * nq + j + 1, i * nq + j + 1) for i in range(ns - 1) for j in range(nq - 1)]
    p.mesh(V, F, PAVE, [(V[x][0], V[x][1]) for f in F for x in f], None, (0.60, 0.56, 0.62), None, 0.25 + 0.6 * ramp(np.abs(V[:, 1]) + kit.noise(V * 0.7, 3) * 0.8, 1.2, 2.8))
    cuts = [s0]
    while cuts[-1] < s1 - 0.5: cuts.append(cuts[-1] + g.uniform(0.70, 1.20))
    cuts[-1] = s1; line = lambda k, y: cuts[k] + (0 if k in (0, len(cuts) - 1) else 1) * (0.10 * math.sin(y * 0.9 + k * 1.7) + 0.05 * math.sin(y * 2.3 + k * 4.1)) + (torn0 * (math.sin(y * 2.1) * 0.5 + 0.3) if k == 0 else torn1 * (math.sin(y * 1.7 + 1) * 0.5 - 0.3) if k == len(cuts) - 1 else 0)
    surf = lambda U, V, D: np.c_[U, V, D - 0.055 * np.abs(V / 3) ** 3 - 0.012 * np.exp(-(V / 0.8) ** 2)]; prev = []
    for k in range(len(cuts) - 1):
        while True:
            e = [-3.04]
            mids = [-1.12 + g.uniform(-0.12, 0.12), 1.12 + g.uniform(-0.12, 0.12)] if g.random() < 0.75 else [g.uniform(-0.4, 0.4)]
            for t in mids + [3.04]:
                n = max(1, int(round((t - e[-1]) / g.uniform(0.75, 1.35)))); a = e[-1]; e += [a + (t - a) * (j + 1) / n + (g.uniform(-0.12, 0.12) if j < n - 1 else 0) for j in range(n)]
            if not prev or min(abs(x - y) for x in e[1:-1] for y in prev[1:-1]) > 0.09 or g.random() < 0.04: break
        prev = e
        for a, b in zip(e[:-1], e[1:]):
            sk = g.uniform(-0.05, 0.05, 2); o = [(line(k, a), a), (line(k + 1, a), a + sk[0])]; mid = (a + b) / 2
            if b - a > 1.0: o += [(line(k + 1, mid), mid)]
            o += [(line(k + 1, b), b + sk[1]), (line(k, b), b)]
            if b - a > 1.0: o += [(line(k, mid), mid)]
            o = ccw(np.array(o)); path = abs(mid) < 1.1; edge = ramp(abs(mid), 1.5, 3.0); j = g.uniform(0.010, 0.026); o = cut_corners(inset(o, j), g, 0.03, 0.10, 0.30); z = g.uniform(-0.014, 0.014); lift = g.random() < 0.035 and not path
            base = np.array(stonetint(g, 0.10)); t = base * (1.0 if path else 0.90) * (1 if path else [0.97, 0.95, 1.0]) * (1 - 0.05 * edge)
            tl = (g.uniform(0.03, 0.06) * g.choice([-1, 1]), g.uniform(-0.05, 0.05)) if lift else tuple(g.normal(0, 0.006, 2)); end = k in (0, len(cuts) - 2)
            stone(p, o, surf, z + (0.03 if lift else 0), -0.24 if end and (torn0 or torn1) else -0.12, PAVE, 0.028, tuple(np.clip(t, 0, 1)), 0.0, tl, rings=2)


# ------------------------------------------------------------------ parapets
def NEAR(k, s):
    """Copings that are seen from close by: beside the camera s_bridge and on both sides of the gap."""
    return s > 44.2 or G0 - 2.6 < s < G1 + 3.4


def joint(M, L, seed, green=0.35):
    """Moss that sits in the joints of a coping and runs a little way along it, more on some stones than on others."""
    inv = np.linalg.inv(M); k = kit.rng(seed).uniform(0.15, 1.0, 2)
    def f(V, N): x = V @ inv[0, :3] + inv[0, 3]; n = kit.noise(V * 1.9, seed % 97); return np.clip(N[:, 2], 0, 1) * np.clip(np.where(x > 0, k[0], k[1]) * np.exp(-(L / 2 - np.abs(x)) / 0.16) + green * n - 0.06, 0, 0.85)
    return f


NTH = [0]; COPE = np.array([(0.96, 0.94, 0.90), (0.80, 0.755, 0.71), (0.68, 0.65, 0.76)])      # honey, straw and lavender: neighbours never match

def parapet(p, k, s0, s1, ends=(True, True), broken=(False, False), missing=0.08, ruin=(), cope=()):
    """Solid parapet of big blocks with a saddle-backed coping. ruin = (from, to): only the footing is left there."""
    g = p.r; m = side(k); a, b = sorted((k * s0, k * s1)); f0, f1 = (sorted((k * ruin[0], k * ruin[1])) if ruin else (1e9, 1e9)); x = a; inn, out = CLEAR + 0.02, OUT
    foot = lambda V: 0.0
    while x < b - 0.05:
        L = g.uniform(1.25, 2.1); L = b - x if b - x - L < 0.7 else L; r = [(x - 0.002, inn + g.uniform(-0.012, 0.012)), (x + L + 0.002, inn + g.uniform(-0.012, 0.012)), (x + L + 0.002, out + g.uniform(-0.012, 0.012)), (x - 0.002, out + g.uniform(-0.012, 0.012))]; mid = x + L / 2
        if f0 < mid < f1: prism(p, r, -0.12, g.uniform(0.07, 0.20), IVORY, 0.05, 0.05, m=m, tint=stonetint(g), slope=(g.uniform(-0.05, 0.05), g.uniform(-0.08, 0.08)), seg=1)
        elif (f0 - 1.6 < mid < f1 + 1.6): prism(p, r, -0.12, g.uniform(0.42, 0.62), IVORY, 0.05, 0.05, m=m, tint=stonetint(g), slope=(g.uniform(-0.1, 0.1), g.uniform(-0.08, 0.08)), seg=1)
        elif L > 1.45 and g.random() < 0.62 and s1 - s0 > 4:                       # pierced stone: the sun draws a quatrefoil on the deck
            P.FAR = s1 < G0 - 3; P.plate(p, P.rect(L + 0.004, 0.98, 0, -0.12), [P.lobes(0.30, 4, 8 if k > 0 and k * mid > 44 and k * mid < 49 else 4, z=0.42)], thick=out - inn, y=0, mat=IVORY, bevel=0.035, m=m @ kit.mat4((mid, out, 0), (0, 0, 180)) if False else m @ kit.mat4((mid, inn, 0)), back=True, tint=stonetint(g, 0.06)); P.FAR = False
        else:
            prism(p, r, -0.12, 0.86, IVORY, 0.045, 0.03, m=m, tint=stonetint(g), seg=1, top=True)
            if L > 1.2 and NEAR(k, k * mid) and not (k > 0 and k * mid > 44): P.plate(p, P.rect(L - 0.30, 0.56, 0, 0.12), [P.lobes(0.19, 4, 4, z=0.40)], thick=0.09, y=-0.055, mat=TRIM, bevel=0.028, m=m @ kit.mat4((mid, inn, 0)), tint=stonetint(g, 0.10))     # carved panel, blind quatrefoil
        x += L
    x = a - 0.02; cope = list(cope)
    while x < b - 0.05:
        L = cope.pop(0) if cope else g.uniform(0.95, 1.75) if not NEAR(k, k * (x + 0.6)) else g.uniform(0.9, 1.35); L = b + 0.02 - x if b - x - L < 0.55 else L; mid = x + L / 2; near = f0 - 1.3 < mid < f1 + 1.3
        if not near and (g.random() > missing or (NEAR(k, k * mid) and missing < 1)):
            if NEAR(k, k * mid) or NEAR(k, k * (x + L)) or NEAR(k, k * x):          # where visitors come close: carved profile, chips, a crack, moss in the joints
                seed = int(g.integers(1e6)); nth = NTH[0]; NTH[0] += 1; eye = 44.0 < k * mid < 48.6; first = mid - L / 2 < a + 0.05
                S = carved(L - 0.018, 0.42, g.uniform(0.255, 0.285), seed, corner=(g.choice([-1, 1]), -1 if g.random() < 0.6 else 1) if nth % 3 == 1 else None, chips=int(nth % 4 == 2), crack=nth % 4 == 3, ends=(int(first and k > 0 and eye), 0))
                S.carve(p, (IVORY, 'rock_cliff'), 480 if eye else 155, 0.026, m @ kit.mat4((mid, (inn + out) / 2, 0.852), g.normal(0, 1, 3) * [0.9, 0.5, 0.8]), (tuple(COPE[(nth + 1) % 3] * np.array(stonetint(g, 0.05))), (1.0, 0.95, 0.92)), wear=joint(m @ kit.mat4((mid, 0, 0)), L, seed, 0.10 if k > 0 and k * mid > 44 else 0.30)); x += L; continue
            h = g.uniform(0.20, 0.27); prof = [(out - 0.05, 0.0), (out + 0.11, 0.0), (out + 0.11, 0.09), (out + 0.06, 0.12), (out - 0.12, h), (inn + 0.12, h), (inn - 0.06, 0.12), (inn - 0.11, 0.09), (inn - 0.11, 0.0), (inn + 0.05, 0.0)]
            bar(p, prof, L - 0.02, TRIM, 0.03, 0.04, m @ kit.mat4((mid, 0, 0.855), g.normal(0, 1, 3) * [0.7, 0.5, 0.5]), stonetint(g, 0.08), seg=1)
        x += L


def ledge(p, k, s0, s1):
    """Under the parapet: a slab course on corbels, and a string course on the wall."""
    g = p.r; m = side(k); a, b = sorted((k * s0, k * s1)); x = a
    while x < b - 0.05:
        L = g.uniform(1.6, 2.6); L = b - x if b - x - L < 0.9 else L
        bar(p, [(WALL - 0.1, -0.34), (OUT + 0.02, -0.34), (OUT + 0.10, -0.26), (OUT + 0.10, -0.06), (OUT + 0.02, 0.01), (CLEAR + 0.2, 0.01)], L - 0.015, TRIM, 0.03, 0.035, m @ kit.mat4((x + L / 2, 0, g.uniform(-0.01, 0.01))), stonetint(g, 0.07), seg=1); x += L
    n = max(1, int(round((b - a) / 1.28)))
    for i in range(n):
        x = a + (b - a) * (i + 0.5) / n + g.uniform(-0.03, 0.03); bar(p, [(WALL - 0.05, -1.10), (WALL + 0.07, -1.10), (WALL + 0.12, -0.92), (WALL + 0.17, -0.80), (WALL + 0.33, -0.66), (WALL + 0.35, -0.33)], 0.48 * g.uniform(0.94, 1.06), TRIM, 0.03, 0.0, m @ kit.mat4((x, 0, 0)), stonetint(g, 0.07), seg=1, skip=(1, 3))
    x = a
    while x < b - 0.05: L = g.uniform(2.0, 3.0); L = b - x if b - x - L < 1.1 else L; bar(p, [(WALL - 0.05, -1.32), (WALL + 0.10, -1.32), (WALL + 0.17, -1.24), (WALL + 0.17, -1.14), (WALL - 0.02, -1.06)], L - 0.004, TRIM, 0.025, 0.025, m @ kit.mat4((x + L / 2, 0, 0)), stonetint(g, 0.05), seg=1, ends=(False, False), caps=False); x += L


# ------------------------------------------------------------------ bays over the piers
BAY = np.array([(1.62, OUT - 0.06), (0.92, 4.52), (-0.92, 4.52), (-1.62, OUT - 0.06)])           # outer outline, counter-clockwise from above on the east side

def baycoping(p, poly, m, seed, chip=False, crack=False, tris=220):
    """Coping of a bay: any plan, a drip roll below, a hollow, a softly raised back; broken at the outer corner if asked."""
    g = kit.rng(seed); c = poly.mean(0); Q = poly - c; lo, hi = Q.min(0) - 0.12, Q.max(0) + 0.12; h = g.uniform(0.23, 0.27); S = Broken((*lo, -0.06), (*hi, h + 0.08), 0.024); e = np.roll(Q, -1, 0) - Q; N = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]; d = np.sum(N * Q, 1); box = ((*lo, 0), (*hi, h))
    long = [i for i in range(len(Q)) if np.linalg.norm(e[i]) > 0.75 * max(np.linalg.norm(x) for x in e)]; n3 = lambda z: [(a, b, z) for a, b in N]
    S.convex(n3(0) + [(0, 0, 1), (0, 0, -1)], [*d, 0.10, 0.0], box, round=0.035); S.convex(n3(0) + [(N[i][0] * 0.22, N[i][1] * 0.22, 1) for i in long] + [(0, 0, 1), (0, 0, -1)], [*(d - [0.05 if i in long else 0.0 for i in range(len(Q))])] + [h - 0.05 + 0.22 * (d[i] - 0.10) for i in long] + [h, 0.0], box, round=0.03, k=0.012)
    for i in long:                                                         # the same fat roll and groove as on the straight copings
        A, B_, u = Q[i], Q[(i + 1) % len(Q)], e[i] / np.linalg.norm(e[i]); S.tube([(*(A - N[i] * 0.055 + u * 0.03), 0.150), (*(B_ - N[i] * 0.055 - u * 0.03), 0.150)], 0.066); S.tube([(*(A - N[i] * 0.142 - u), h - 0.045), (*(B_ - N[i] * 0.142 + u), h - 0.045)], 0.026, op='cut', k=0.006)
    if chip: w = Q[np.argmax(Q @ np.array([g.uniform(-0.5, 0.5), 1.0]))]; S.tear((*(w / np.linalg.norm(w)), g.uniform(0.2, 0.8)), 0.0, 0.06, seed, 0.25, at=(*(w * 0.80), 0.12))
    if crack: a, b = Q[long[0]] * 0.45 + Q[(long[0] + 1) % len(Q)] * 0.55, Q[long[-1]] * 0.6 + Q[(long[-1] + 1) % len(Q)] * 0.4; t = np.linspace(-0.05, 1.05, 7)[:, None]; S.crack(np.c_[a + (b - a) * t + g.uniform(-0.035, 0.035, (7, 2)), np.r_[0.10, 0.14, h, h, h, 0.14, 0.10]], 0.022)
    ax = int(np.ptp(Q[:, 1]) > np.ptp(Q[:, 0])); S.carve(p, (IVORY, 'rock_cliff'), tris, 0.034, m @ kit.mat4((*c, 0)), (stonetint(g, 0.16), (1.0, 0.95, 0.92)), wear=lambda V, N_: np.clip(N_[:, 2], 0, 1) ** 2 * np.clip(0.12 + 0.75 * kit.noise(V * 1.4, 17), 0, 0.65), grain=ax)


def postcap(p, m, w, z, h=0.24, seed=0, chip=False, tris=150):
    cap(w, h, seed, chip).carve(p, (TRIM, 'rock_cliff'), tris, 0.034, np.asarray(m) @ kit.mat4((0, 0, z)), (stonetint(kit.rng(seed), 0.12), (1.0, 0.95, 0.92)), wear=lambda V, N_: np.clip(N_[:, 2], 0, 1) ** 2 * np.clip(0.10 + 0.8 * kit.noise(V * 1.6, 5 + seed), 0, 0.7))


def endpost(p, k):
    """Where the parapet stops: a square post with a carved face on every open side, a chipped cap and a ball."""
    m = kit.mat4((LEN - 0.62, 0, 0)) @ side(k) @ kit.mat4((0, 3.36, 0)); q = 0.46; prism(p, [(q, -q), (q, q), (-q, q), (-q, -q)], -0.5, 1.22, IVORY, 0.06, 0.04, m=m, tint=stonetint(p.r, 0.06), seg=1); prism(p, [(q + .1, -q - .1), (q + .1, q + .1), (-q - .1, q + .1), (-q - .1, -q - .1)], -0.5, 0.16, TRIM, 0.06, 0.06, m=m, tint=stonetint(p.r, 0.06), seg=1)
    for a in (0, 90 * k): P.plate(p, P.rect(0.74, 0.86, 0, 0.26), [P.arch(0.42, 0.62, 0.26, 4) + [0, 0.38]], thick=0.07, y=-q - 0.06, mat=TRIM, bevel=0.025, m=m @ spin(a)); P.plate(p, P.lobes(0.13, 4, 3, z=0.66), thick=0.05, y=-q - 0.035, mat=TRIM, bevel=0.02, m=m @ spin(a))
    postcap(p, m, q + 0.13, 1.20, 0.22, 31 + k, True, 260); p.lathe([(0.17, 1.46), (0.15, 1.54)] + [(max(0.27 * math.cos(t), 0), 1.78 + 0.27 * math.sin(t)) for t in np.linspace(-1.0, math.pi / 2, 7)], mat=TRIM, seg=20, bevel=0, m=m)


def breach(p, m, O, I):
    """The bay whose parapet fell into the void: courses that step down to the footing and up again, and four of its stones still lying there, all lower than the coping."""
    g = kit.rng(4242); H = 0.292; seg = np.linalg.norm(np.diff(O, axis=0), axis=1); at0 = np.r_[0, np.cumsum(seg)] / seg.sum()
    height = lambda f: np.interp(f, [0, 0.10, 0.20, 0.34, 0.60, 0.78, 0.86, 1.0], [2.9, 2.6, 1.6, 0.9, 0.75, 1.4, 2.6, 3.0])
    P_ = lambda f, w: np.array([np.interp(f, at0, O[:, j] * (1 - w) + I[:, j] * w) for j in (0, 1)])
    for c in range(3):
        cuts = [0.0]
        for a, b in zip(at0[:-1], at0[1:]): n = max(1, int(round((b - a) * seg.sum() / 0.62))); e = np.linspace(a, b, n + 1)[1:]; e[:-1] += g.uniform(-0.03, 0.03, n - 1) + (0.045 if c % 2 else -0.045); cuts += list(e)
        for a, b in zip(cuts[:-1], cuts[1:]):
            if height((a + b) / 2) < c + 0.35: continue
            d = 0.012 / seg.sum(); lone = height((a + b) / 2) < c + 1.3; o = g.uniform(-0.03, 0.03) * (1 + lone); q = np.array([P_(a + d, o * 0.6), P_(b - d, o * 0.6), P_(b - d, 1 + o * 0.6), P_(a + d, 1 + o * 0.6)]); q = (q - q.mean(0)) @ kit.rot(z=g.normal(0, 3.5 if lone else 0.6))[:2, :2].T + q.mean(0)
            prism(p, ccw(q), -0.10 + c * H + (0.05 if not c else 0.004), -0.05 + (c + 1) * H + g.uniform(-0.012, 0.012), IVORY, 0.055, 0.05, m=m, tint=tuple(COPE[int(g.integers(3))] * np.array(stonetint(g, 0.05))), seg=2, slope=tuple(g.normal(0, 0.03 if lone else 0.008, 2)), wear=0.22 if lone else 0.05)
    # what fell: a coping with its roll, two parapet blocks with fat worn edges, one small one that went as far as the deck
    carved(0.86, 0.40, 0.26, 77, corner=(1, -1), ends=(1, 0)).carve(p, (TRIM, 'rock_cliff'), 480, 0.03, m @ kit.mat4((0.10, 3.42, -0.03), (4, -5, 62)), (tuple(COPE[1]), (1, 0.95, 0.92)), wear=0.1)
    for (x, y, z), r, s, col, sd in (((-0.50, 3.98, 0.40), (-9, 13, 14), (0.84, 0.54, 0.34), 0, 5), ((-0.72, 3.22, 0.13), (3, 5, -28), (0.62, 0.50, 0.36), 2, 6), ((1.02, 2.62, 0.12), (4, -3, 38), (0.56, 0.44, 0.32), 1, 9)):
        S = Broken((-s[0] / 2 - 0.05, -s[1] / 2 - 0.05, -s[2] / 2 - 0.05), (s[0] / 2 + 0.05, s[1] / 2 + 0.05, s[2] / 2 + 0.05), 0.020); S.slab((0, 0, 0), s, round=0.075); v = kit.rng(sd).choice([-1, 1], 2); S.tear((v[0], v[1] * 0.8, 0.9), 0.0, 0.045, sd, 0.24, at=(v[0] * (s[0] / 2 - 0.13), v[1] * (s[1] / 2 - 0.11), s[2] / 2 - 0.09))
        S.carve(p, (IVORY, 'rock_cliff'), 230, 0.05, m @ kit.mat4((x, y, z), r), (tuple(COPE[col]), (1, 0.95, 0.92)), wear=lambda V, N_: np.clip(N_[:, 2], 0, 1) * np.clip(0.10 + 0.6 * kit.noise(V * 2, 3), 0, 0.5))


def bay(p, i, k, lamp):
    g = p.r; s0 = PIER[i]; m = kit.mat4((s0, 0, 0)) @ side(k); B_ = BAY
    grow = lambda d, z: np.c_[B_ + np.array([(d * 1.0, 0), (d * 0.45, d), (-d * 0.45, d), (-d * 1.0, 0)]), np.full(4, z)]
    levels = [(0.015, 0.004), (0.095, 0.0), (0.12, -0.30), (0.02, -0.38), (-0.10, -0.62), (-0.16, -0.70), (-0.30, -0.74), (-0.34, -1.02), (-0.44, -1.12), (-0.60, -1.16), (-0.66, -1.44), (-0.80, -1.58), (-0.92, -2.05)]
    rings = []
    for d, z in levels: q = grow(d, z); q[:, 1] = np.maximum(q[:, 1], WALL - 0.02); q[[0, 3], 1] = WALL - 0.05; rings.append(q)
    edge = [0.0, 0.8, 0.9, 0.2, 0.2, 0.9, 0.2, 0.2, 0.9, 0.2, 0.2, 0.7, 0.0]
    loft(p, rings[::-1], TRIM, edge[::-1], closed=False, m=m)
    q0 = grow(0.10, 0.0); p.mesh(np.vstack([q0[:, :3], [(-1.7, CLEAR + 0.10, 0), (1.7, CLEAR + 0.10, 0)]]) - [0, 0, 0.075], [(0, 1, 2, 3, 4, 5)], PAVE, [(x, y) for x, y, _ in np.vstack([q0, [(-1.7, 3, 0), (1.7, 3, 0)]])], None, (0.7, 0.66, 0.7), None, 0.7, m)
    surf = lambda U, V, D: np.c_[U, V, D - 0.05]
    for a, b in ((-1.36, -0.46), (-0.44, 0.42), (0.44, 1.36)):
        o = clip2(clip2(np.array([(a, 3.06), (b, 3.06), (b, 4.04), (a, 4.04)]), (0.79, 0.61), 3.02), (-0.79, 0.61), 3.02); tmp = kit.Part('t', int(g.integers(1e6))); stone(tmp, inset(ccw(o), 0.015), surf, g.uniform(-0.01, 0.015), -0.1, PAVE, 0.028, stonetint(g), 0.1); p.merge(tmp, m)
    inner = np.array([(1.62 - 0.50, CLEAR + 0.02), (0.66, 3.98), (-0.66, 3.98), (-1.62 + 0.50, CLEAR + 0.02)]); O = grow(0, 0)[:, :2]; O[0] += [0.02, 0]; O[3] -= [0.02, 0]
    if i == 3 and k > 0: breach(p, m, O, inner); return
    for a in range(3):
        quad = [O[a], O[a + 1], inner[a + 1], inner[a]]; prism(p, ccw(np.array(quad)), -0.10, 0.86, IVORY, 0.04, 0.03, m=m, tint=stonetint(g), seg=1)
        n = (O[a + 1] - O[a]); n = np.array([n[1], -n[0]]) / np.linalg.norm(n); quad = [O[a] + n * 0.10, O[a + 1] + n * 0.10, inner[a + 1] - n * 0.10, inner[a] - n * 0.10]; quad = np.array(quad); parts_ = 2
        for b in range(parts_):                                                    # two or three copings per side, one of them chipped
            u0, u1 = b / parts_ + (0.004 if b else 0), (b + 1) / parts_ - (0.004 if b < parts_ - 1 else 0); piece = ccw(np.array([quad[0] + (quad[1] - quad[0]) * u0, quad[0] + (quad[1] - quad[0]) * u1, quad[3] + (quad[2] - quad[3]) * u1, quad[3] + (quad[2] - quad[3]) * u0])); prism(p, piece, 0.855, 1.10 + g.uniform(-0.025, 0.02), TRIM, 0.05, 0.06, m=m, tint=stonetint(g, 0.12), seg=1, slope=tuple(g.normal(0, 0.012, 2)), wear=0.12) if i == 1 else baycoping(p, piece, m @ kit.mat4((0, 0, 0.853), (0, 0, g.normal(0, 0.4))), int(g.integers(1e6)), chip=(a + b + i) % 3 == 0, crack=(a * 2 + b + i) % 5 == 1, tris=150 if i > 2 else 110)
    q = m @ kit.mat4((0, 4.20, 0)); W = 0.46
    sq = lambda w: [(w, -w), (w, w), (-w, w), (-w, -w)]
    prism(p, sq(W), -0.1, 1.42 if lamp else 1.30, TRIM, 0.07, 0.05, m=q, taper=0.94, tint=stonetint(g, 0.05)); postcap(p, q, W + 0.12, 1.36 if lamp else 1.24, 0.21, i * 2 + (k > 0), i != 1 or k > 0)
    if not lamp: prism(p, sq(0.32), 1.44, 1.60, TRIM, 0.05, 0.04, m=q); p.lathe([(0.16, 1.58), (0.13, 1.70), (0.30, 1.84), (0.36, 2.04), (0.28, 2.24), (0.10, 2.34), (0.0, 2.36)], mat=TRIM, seg=12, bevel=0.03, m=q); return
    prism(p, sq(0.30), 1.56, 1.74, TRIM, 0.05, 0.05, m=q)
    p.lathe([(0.23, 1.70), (0.24, 1.80), (0.15, 1.88), (0.19, 1.98), (0.10, 2.08), (0.075, 2.30), (0.07, 2.62), (0.12, 2.68), (0.12, 2.74), (0.06, 2.80)], mat=GOLD, seg=12, bevel=0.0, m=q)
    lamp_head(p, q @ kit.mat4((0, 0, 2.76)), 1.05, f'SKT_light_amber_bridge{i}{"ew"[k < 0]}')


def lamp_head(p, m, s, name):
    """Six-sided gold lantern that stands on a post: a cup, a glowing core behind ribs, a swept roof with a crown of points."""
    q = np.asarray(m) @ kit.mat4(s=s); p.lathe([(0.06, 0.0), (0.12, 0.03), (0.24, 0.12), (0.29, 0.17), (0.27, 0.22), (0.10, 0.23)], mat=GOLD, seg=6, bevel=0, m=q)
    p.lathe([(0.10, 0.84), (0.33, 0.83), (0.41, 0.88), (0.39, 0.93), (0.20, 1.10), (0.10, 1.26), (0.045, 1.36), (0.085, 1.42), (0.045, 1.50), (0.0, 1.62)], mat=GOLD, seg=6, bevel=0, m=q)
    for i in range(6): a = math.radians(60 * i); c, d = math.cos(a), math.sin(a); p.tube([(c * 0.25, d * 0.25, 0.19), (c * 0.315, d * 0.315, 0.52), (c * 0.33, d * 0.33, 0.87)], 0.030, GOLD, seg=5, caps=False, m=q); p.lathe([(0.0, 0), (0.05, 0.03), (0.035, 0.09), (0.0, 0.17)], at=(c * 0.37, d * 0.37, 0.90), mat=GOLD, seg=5, bevel=0, m=q)
    p.lathe([(0.0, 0.23), (0.17, 0.28), (0.215, 0.48), (0.17, 0.70), (0.0, 0.84)], mat='glow', seg=8, bevel=0, tint=(1.0, 0.72, 0.36), m=q); p.socket(name, P.pt(q, (0, 0, 0.5)), radius=8.5, intensity=1.0)


# ------------------------------------------------------------------ gate end: posts with tall banner poles
def pole(p, cloth, k, s, h=9.6):
    g = p.r; m = kit.mat4((s, 0, 0)) @ side(k) @ kit.mat4((0, 3.52, 0)); sq = lambda w: [(w, -w), (w, w), (-w, w), (-w, -w)]
    prism(p, sq(0.74), -1.5, 0.30, TRIM, 0.08, 0.07, m=m, bottom=True); prism(p, sq(0.60), 0.26, 1.52, IVORY, 0.07, 0.05, m=m, taper=0.95); postcap(p, m, 0.72, 1.46, 0.24, 11 + k, True, 260)
    p.lathe([(0.34, 1.72), (0.36, 1.90), (0.20, 2.02), (0.25, 2.16), (0.14, 2.30)], mat=GOLD, seg=10, bevel=0.02, m=m); L = g.uniform(-0.12, 0.12)
    p.tube([(0, 0, 1.9), (0.02, L * 0.4, h * 0.5), (0.05, L, h)], [0.11, 0.095, 0.075], 'wood_beam', seg=8, m=m)
    for z in (h * 0.42, h * 0.72): p.lathe([(0.10, z - 0.08), (0.15, z - 0.04), (0.15, z + 0.06), (0.10, z + 0.10)], at=(0.02, L * z / h, 0), mat=GOLD, seg=8, bevel=0, m=m)
    top = m @ kit.mat4((0.05, L, h)); P.finial(p, top, 0.9)
    P.banner(cloth, p, kit.mat4((*P.pt(m, (0.05, L, h - 0.25)),), (0, 0, 90)), 1.75, 5.6, out=0.42, seed=3 + k, nx=8, nz=18)


# ------------------------------------------------------------------ assemble
def colliders(p, s0, s1):
    n = max(2, int((s1 - s0) / 1.5)); S = np.linspace(s0, s1, n + 1); V, F = [], []
    for s in S: V += [(s, -3.05, 0), (s, 3.05, 0), (s, 3.05, -0.6), (s, -3.05, -0.6)]
    for i in range(n):
        a, b = 4 * i, 4 * i + 4; F += [(a, b, b + 1, a + 1), (a + 3, a + 2, b + 2, b + 3), (a, a + 3, b + 3, b), (a + 1, b + 1, b + 2, a + 2)]
    F += [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]; p.collider_mesh('COL_BridgeDeck', V, F)


def build():
    _parts.clear()
    north, south, cloth = kit.Part('BRG_North', 11), kit.Part('BRG_South', 12), kit.Part('BRG_Banners', 13); half = lambda i: north if i <= 2 else south
    for i in range(N + 1): spandrel(half(i), i); pier(half(i), i, 0 < i < N)
    for i in range(2): ribs(north, i)
    tmp = kit.Part('t', 14); ribs(tmp, 2); split(tmp, north, south, (G0 + G1) / 2); ribs(south, 3)
    torn(north, G0, 1); torn(south, G1, -1); flags(north, -0.02, G0, 0, 0.5); flags(south, G1, LEN + 0.02, 0.5, 0)
    fall = (G1 + 0.05, G1 + 2.7); w = 1.62
    for k in (1, -1):
        end = PIER[2] + w; ledge(north, k, 2.7, G0 - 0.45); ledge(south, k, G1 + 0.40, LEN)
        parapet(north, k, 2.4, PIER[1] - w); parapet(north, k, PIER[1] + w, PIER[2] - w); parapet(north, k, end, G0 - (0.25 if k > 0 else 0.55), missing=1.0 if k < 0 else 0.0)
        parapet(south, k, G1 + (0.35 if k > 0 else 0.10), PIER[3] - w, ruin=fall if k < 0 else ()); parapet(south, k, PIER[3] + w, LEN - 1.05, cope=(1.0, 1.22, 0.98, 1.28) if k > 0 else ()); endpost(south, k)
        for i in (1, 2, 3): bay(half(i), i, k, lamp=(i, k) not in ((3, 1), (1, -1)))
        pole(north, cloth, k, 1.7)
    colliders(north, -0.1, G0); colliders(south, G1, LEN + 0.1)
    for p, a, b in ((north, 1.0, G0 - 0.4), (south, G1 + 0.4, LEN)):
        for k in (1, -1): x0, x1 = (a, b) if (k > 0 or p is north) else (G1 + 2.8, b); p.collider(f'COL_Parapet{k}', (x1 - x0, 0.6, 1.8), ((x0 + x1) / 2, k * 3.3, -0.3))
    g = kit.rng(77); part = lambda s: north if s < (G0 + G1) / 2 else south
    for i, (s, q) in enumerate(((2.9, 3.45), (2.9, -3.45), (PIER[1] + 1.9, 3.45), (PIER[3] + 1.9, -3.45), (LEN - 0.6, 3.45), (LEN - 0.6, -3.45))): part(s).socket(f'SKT_ivy_root_br{i}', (s, q, -0.6))
    for i, s in enumerate((5.5, 10.4, 17.3, 23.0, 26.4, 31.2, 35.4, 39.0, 45.5, 50.2, 54.0)): k = 1 if i % 2 else -1; part(s).socket(f'SKT_plant_{["fern", "grass", "flower", "moss"][i % 4]}_br{i}', (s + g.uniform(-0.5, 0.5), k * 2.88, -0.04), scale=0.8)   # at the feet of the parapets, never on the pale path
    return north, south, cloth


def split(src, a, b, at):
    """Send every shell of a part to one of two parts, by its place along the bridge."""
    V = np.vstack(src.V); off = np.r_[0, np.cumsum([len(v) for v in src.V])]; own = np.array([np.searchsorted(off, f[0], 'right') - 1 for f in src.F]); n = np.array([len(f) for f in src.F]); st = np.r_[0, np.cumsum(n)]; UV = np.vstack([np.asarray(u, float).reshape(-1, 2) for u in src.UV])
    for f, o, m_, r, t, i in zip(src.F, own, src.fm, src.fr, src.ft, range(len(n))):
        c = V[list(f)].mean(0); dst = a if c[0] < at else b; key = (id(dst), o)
        if key not in _parts: _parts[key] = [dst, o, [], []]
        _parts[key][2].append((f, m_, r, t)); _parts[key][3].append(UV[st[i]:st[i + 1]])
    for dst, o, fs, uv in _parts.values():
        used = sorted({i for f in fs for i in f[0]}); at_ = {x: i for i, x in enumerate(used)}; loc = np.array(used) - off[o]
        dst.mesh(src.V[o][loc], [tuple(at_[i] for i in f[0]) for f in fs], fs[0][1], np.vstack(uv), src.E[o][loc], fs[0][3], fs[0][2], src.W[o][loc])
_parts = {}


def moss(V, N_, W):
    """Where green grows: joints and edges of the deck, feet of the parapet, ledges, tops of the hanging stones, more on the shaded east side."""
    q, h = V[:, 1], V[:, 2]; up = np.clip(N_[:, 2], 0, 1); n = kit.noise(V * 0.45, 21) * 0.5 + kit.noise(V * 1.3, 22) * 0.25; east = 0.12 * np.sign(q)
    low = ramp(-h, 6.0, 9.0) * up ** 3 * 0.42; led = up * ((h < -0.2) & (h > -5.9)) * 0.5; foot = ramp(np.abs(q), 2.3, 3.0) * (np.abs(q) < 3.75) * (h > -0.3) * np.clip(1 - h / 0.45, 0, 1) * 0.75; cope = (h > 0.8) * (np.abs(q) < 4.7) * 0.10 * up; foot = foot + cope; under = ramp(-h, 6.8, 8.6) * 0.22 + ((h < -0.9) & (h > -2.2)) * 0.12
    foot = foot * (1 - 0.8 * (np.abs(V[:, 0] - PIER[3]) < 2.0) * (q > 2.7) * (h > -0.02))
    return np.maximum(W, np.clip(low + led + foot + under + east + n, 0, 0.9) * (low + led + foot + under > 0.04))


if __name__ == '__main__':
    parts = build()
    for p in parts[:2]: finish_paint(p, moss)
    gone = cull(parts[:2], reach=0.5, share=0.22)
    for p in parts: p.deform(place); print(p.name, p.tris); p.build()
    V = np.array([v.co for v in gone.data.vertices]); gone.data.vertices.foreach_set('co', place(V).astype(np.float32).ravel())
    kit.finish(rays=40, occluders=[gone]); kit.save('blender/castles/bridge.blend'); kit.export('castles/bridge.glb')
