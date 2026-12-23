"""Heavy hand-dressed masonry for everything the visitor can touch: blocks with fat worn edges, coping slabs, broken ends in chiselled planes.
Every stone has ONE tone and the calm inside of one painted stone, turned by 0, 90, 180 or 270 degrees and a little more, so that no brush stroke runs along
a row of blocks and nothing looks like a plank. A wall follows two plan lines (outer, inner) and may have gaps: there the courses end toothed."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from broken import *  # noqa: F403

LIGHT, MIDDLE, COOL = (1.0, 0.985, 0.95), (0.88, 0.835, 0.80), (0.72, 0.695, 0.86)      # #E8D8B8, #CDB998, #AFA3A6 on stone_ivory
TONES = (LIGHT, MIDDLE, COOL); CALM = {0: (1, 5, 12, 16, 30, 33), 1: (14, 15, 17, 25, 27, 32, 36), 2: (2, 7, 13, 24, 29)}      # painted stones without cracks that suit each tone
HEART = []      # mortar of all walls: merge(HEART) into the part after cull(), which would take it for hidden
CORE = (0.84, 0.77, 0.76); JOINT = (0.42, 0.36, 0.52)                                 # fresh break; mortar in the joints (#6A5C6E)
FACE = {0: (1, 2), 1: (0, 2), 2: (0, 1)}


def calm(w, h, g, tone=0, far=False):
    """2x2 matrix and offset: face metres (centred) -> UV inside one calm painted stone, turned at random. Paint is enlarged evenly, never stretched."""
    C = np.array(kit.PATTERNS['stone_ivory']['cells']); best = []
    for i in CALM[tone]:
        cw, ch = C[i][2] - 0.11, C[i][3] - 0.10
        for q in range(4):
            a = math.radians(90 * q + g.uniform(-11, 11)); c, s = abs(math.cos(a)), abs(math.sin(a)); f = min(cw / (w * c + h * s), ch / (w * s + h * c), 1.0); best.append((f + g.uniform(0, 0.55), f, a, i))
    _, f, a, i = max(best); f *= 0.98; c, s = math.cos(a), math.sin(a); W, H = (w * abs(c) + h * abs(s)) * f, (w * abs(s) + h * abs(c)) * f; x, y, cw, ch = C[i]
    o = np.array([x + cw / 2 + g.uniform(-0.5, 0.5) * max(cw - 0.11 - W, 0), y + ch / 2 + g.uniform(-0.5, 0.5) * max(ch - 0.10 - H, 0)]); return np.array([[c, -s], [s, c]]) * f, o


def fracture(d, at, g, n=4, spread=0.13):
    """n planes of a break that looks along d: one big one, the others lean away around it."""
    d = np.asarray(d, float); d /= np.linalg.norm(d); u = np.cross(d, [0.21, 0.35, 0.91]); u /= np.linalg.norm(u); v = np.cross(d, u); at = np.asarray(at, float); a0 = g.uniform(0, 6.28); out = []
    t = d + (u * g.uniform(-1, 1) + v * g.uniform(-1, 1)) * 0.20; t /= np.linalg.norm(t); out.append((t, t @ at))
    for i in range(n - 1): a = a0 + 6.283 * (i + g.uniform(-0.25, 0.25)) / (n - 1); r = u * math.cos(a) + v * math.sin(a); t = d + r * g.uniform(0.45, 1.0); t /= np.linalg.norm(t); out.append((t, t @ (at + r * spread * g.uniform(0.5, 1.4))))
    return out


def mass(p, size, warp=None, b=0.08, tone=0, breaks=(), chips=0, cuts=((), (), ()), g=None, m=None, wear=0.0, dark=(), foot=None, ridge=0.0, shade=1.0, rough=0.007, core=CORE, plain=False):
    """One stone, centred on the origin. warp(V) puts it in its place. breaks = [(n, d)]: planes behind which it is gone; chips = corners knocked off.
    cuts = extra lines on the faces per axis. dark = axes whose faces lie in a joint. foot = (z, metres): the dark, damp foot of a wall."""
    g = p.r if g is None else g; h = np.asarray(size, float) / 2; b = min(b, h.min() * 0.62); ax = [np.unique(np.round(np.r_[-h[i], -h[i] + b, h[i] - b, h[i], np.asarray(cuts[i], float)], 5)) for i in range(3)]; F = []
    def put(P): q = np.clip(P, -(h - b), h - b); d = P - q; l = np.linalg.norm(d, axis=-1, keepdims=True); return q + d / np.maximum(l, 1e-9) * np.where(l > 1e-9, b, 0)
    for a in range(3):
        u, v = FACE[a]
        if a in dark and not breaks and not chips: continue      # inside a joint only the mortar heart shows
        for s in (-1, 1):
            if plain and a == 1 and s < 0 and not breaks and not chips: y = put(np.array([[ax[0][1], -h[1], -h[2]]]))[0]; X_, Z_ = h[0] - b * 0.293, h[2] - b * 0.293; F.append((np.array([(-X_, y[1], -Z_), (X_, y[1], -Z_), (X_, y[1], Z_), (-X_, y[1], Z_)]), 3)); continue      # nobody comes near this side: one flat quad
            for i in range(len(ax[u]) - 1):
                for j in range(len(ax[v]) - 1):
                    Q = np.zeros((4, 3)); Q[:, a] = s * h[a]; Q[:, u] = ax[u][[i, i + 1, i + 1, i]]; Q[:, v] = ax[v][[j, j, j + 1, j + 1]]; Q = put(Q); F.append((Q if np.cross(Q[2] - Q[0], Q[3] - Q[1])[a] * s > 0 else Q[::-1], 0))
    for i in range(chips):                                                 # a corner went, in two planes
        k = g.choice([-1.0, 1.0], 3); k[2] = 1.0 if g.random() < 0.75 else -1.0; at = k * (h - b * 0.30); n = k * g.uniform(0.45, 1.0, 3); n /= np.linalg.norm(n); at = at - n * g.uniform(0.035, 0.075); t = n + g.normal(size=3) * 0.42; t /= np.linalg.norm(t); breaks = list(breaks) + [(n, n @ at), (t, t @ at + 0.012)]
    for n, d in breaks: F = clip(F, n, d, 1)
    F = [(P[np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > 0.004], l) for P, l in F]; F = [(P, l) for P, l in F if len(P) > 2]
    def shape(V):                                                          # hand work: edges worn unevenly, faces never quite flat
        q = np.clip(V, -(h - b), h - b); d = V - q; e = np.sort(np.abs(d), axis=1)[:, ::-1] / b; crest = np.clip(e[:, 1] / np.maximum(e[:, 0], 1e-6), 0, 1) * (e[:, 0] > 0.3); o = sd
        W = V - d * (crest * np.clip(0.10 + 0.55 * kit.noise(V * 2.3 + o, 5), -0.10, 0.42))[:, None]; W = W + np.stack([kit.noise(V * 1.6 + o + 9 * i, 6) for i in range(3)], 1) * rough
        if ridge: W[:, 2] -= ridge * np.abs(V[:, 1]) / h[1] * (V[:, 2] > 0)
        return W, crest
    sd = g.uniform(0, 50, 3); base = np.array(TONES[tone]) * shade * (1 - g.uniform(0, 0.07) * np.array([0.6, 1.0, 1.4])); rnd = g.random(); maps = {}
    def lay(P, a, s, l):
        u, v = FACE[a]
        if (a, s, l) not in maps: maps[(a, s, l)] = calm(2 * h[u], 2 * h[v], g, tone if not l else 1)
        A, o = maps[(a, s, l)]; return np.stack([P[:, u], P[:, v]], 1) @ A.T + o
    out = warp or (lambda V: V)
    for l in (0, 1):
        V, I, U, E, T, at = [], [], [], [], [], {}
        for P, k in F:
            if k % 3 != l: continue
            n = np.cross(P[2] - P[0], P[(3 if len(P) > 3 else 1)] - P[1]) if len(P) > 3 else np.cross(P[1] - P[0], P[2] - P[0]); a = int(np.argmax(np.abs(n))); s = n[a] > 0; W, cr = shape(P)
            if k == 3: k0 = len(V); V += list(W - (W - P) * 0.5); E += [0.0] * 4; I.append(tuple(range(k0, k0 + 4))); U.append(lay(P, a, s, 0)); T.append(np.ones(3)); continue
            if l == 0:                                                     # dressed faces share their corners: soft edges
                idx = []
                for q, w, c in zip(P, W, cr):
                    key = tuple(np.round(q, 3))
                    if key not in at: at[key] = len(V); V.append(w); E.append(c)
                    idx.append(at[key])
                if len(set(idx)) < 3: continue
                I.append(tuple(idx)); U.append(lay(P, a, s, 0)); T.append(np.array((0.66, 0.60, 0.72)) if a in dark else np.ones(3))
            else:                                                          # a chiselled plane stands alone, with a light rim
                c = W.mean(0); r = np.linalg.norm(W - c, axis=1); k0 = len(V); m_ = len(P); inn = c + (W - c) * np.clip(1 - 0.028 / np.maximum(r, 1e-3), 0.25, 0.94)[:, None]; pin = P.mean(0) + (P - P.mean(0)) * np.clip(1 - 0.028 / np.maximum(r, 1e-3), 0.25, 0.94)[:, None]
                V += list(W) + list(inn); E += [0.85] * m_ + [0.0] * m_; I.append(tuple(range(k0 + m_, k0 + 2 * m_))); uo, ui = lay(P, a, s, 1), lay(pin, a, s, 1); U.append(ui); tone_ = np.array(core) * g.uniform(0.84, 1.0); T.append(tone_)
                for i in range(m_): j = (i + 1) % m_; I.append((k0 + i, k0 + j, k0 + m_ + j, k0 + m_ + i)); U.append(np.array([uo[i], uo[j], ui[j], ui[i]])); T.append(tone_)
        if not I: continue
        V = np.array(V); X = out(V); vt = np.ones((len(V), 3))
        if foot is not None: f = np.clip(1 - (X[:, 2] - foot[0]) / foot[1], 0, 1)[:, None]; vt = 1 - f * (1 - np.array([0.60, 0.55, 0.66]))
        p.mesh(X, I, 'stone_ivory', np.vstack(U), np.array(E), [tuple(np.clip(base * t, 0, 1)) for t in T], rnd, wear(X) if callable(wear) else wear, m, vt)
    return p


# ------------------------------------------------------------------ walls along two plan lines
def offset_open(P_, d):
    """Open plan line moved to its right hand side by d, corners mitred."""
    P_ = np.asarray(P_, float); e = np.diff(P_, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; N = np.stack([e[:, 1], -e[:, 0]], 1); out = [P_[0] + N[0] * d]
    for a, b, q in zip(N[:-1], N[1:], P_[1:-1]): k = (a + b) / 2; out.append(q + k * d / max(k @ k, 0.2))
    return np.array(out + [P_[-1] + N[-1] * d])


class Line:
    """Outer line O (outside on the right hand when you walk along it) and inner line I with the same number of points; l = metres along the middle."""
    def __init__(self, O, I): self.O, self.I = np.asarray(O, float), np.asarray(I, float); M = (self.O + self.I) / 2; self.l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(M, axis=0), axis=1))]; self.L = self.l[-1]
    def grow(self, d): q = Line(self.O, self.I); q.O, q.I = offset_open(self.O, d), offset_open(self.I, -d); return q
    def at(self, l): return [np.array([np.interp(l, self.l, A[:, j]) for j in (0, 1)]) for A in (self.O, self.I)]
    def warp(self, a, b, z, size, tilt=(0, 0, 0)):
        """Local block (x along, y from outside to inside, z up) -> plan; tilt = small rise along x and y, metres to stick out."""
        (o0, i0), (o1, i1) = self.at(a), self.at(b); h = np.asarray(size, float) / 2
        def f(V): u = (V[:, 0] / h[0] + 1) / 2; v = (V[:, 1] / h[1] + 1) / 2; P_ = o0 * ((1 - u) * (1 - v))[:, None] + o1 * (u * (1 - v))[:, None] + i1 * (u * v)[:, None] + i0 * ((1 - u) * v)[:, None]; n = (o0 + o1 - i0 - i1) / 2; n = n / np.linalg.norm(n); return np.c_[P_ + n * tilt[2], z + V[:, 2] + V[:, 0] * tilt[0] + V[:, 1] * tilt[1]]
        return f


def joints(line, lo, hi, g, avoid=(), near=0.13, first=1.0):
    """Joints of one course: every corner of the plan has one, none stands above a joint of the course below."""
    out = [line.l[0]]
    for a, b in zip(line.l[:-1], line.l[1:]):
        for t in range(60):
            n = max(1, int(round((b - a) / g.uniform(lo, hi)))); e = np.linspace(a, b, n + 1); e[1:-1] += g.uniform(-0.11, 0.11, n - 1)
            if n > 1 and first != 1.0: e[1:-1] += (b - a) / n * (first - 1) * np.linspace(1, 0.4, n - 1)
            if all(abs(x - y) > near for x in e[1:-1] for y in avoid) and (np.diff(e).min() > lo * 0.62 or n == 1): break
        out += list(e[1:])
    return np.array(out)


def courses(p, line, m, seed, gaps=(), z0=-0.10, top=0.86, cope=0.25, joint=0.004, tones=None, chip=0.30, coping=(0.90, 1.30), moss=None, over=0.075, near=None):
    """Two courses of blocks and a row of coping slabs. gaps = [((a, b) below, (a, b) above, (a, b) coping)] along the line: there the wall is broken. near = (l0, l1): only there the outer side is modelled in full."""
    g = kit.rng(seed); H = [(z0, 0.42), (0.42, top)]; T = 0.60; prev = []; k = int(g.integers(3)); solid_ = ([], [], [])      # what really stands in each course: the mortar must not look out of a break
    def tone():                                                            # neighbours never match, half of the stones are light
        nonlocal k; o = [i for i in range(3) if i != k]; w = np.array([0.50, 0.32, 0.18])[o]; k = int(g.choice(o, p=w / w.sum())); return k
    def run(L_, a, b, z, size_z, y, row, **kw):
        lo, hi = a + joint / 2, b - joint / 2; bl = br = None
        for q in gaps:
            c, d = q[row]
            if c < hi and d > lo:
                if c > lo and d >= hi: br = c
                elif d < hi and c <= lo: bl = d
                elif c <= lo and d >= hi: return
                else: br, bl = (c, None) if c - lo > hi - d else (None, d)
        if (br is not None and br - lo < 0.20) or (bl is not None and hi - bl < 0.20): return
        a_, b_ = (lo if bl is None else max(lo, bl - 0.10)), (hi if br is None else min(hi, br + 0.10)); s = (b_ - a_, y, size_z); br_ = []
        for d_, e in ((1, br), (-1, bl)):
            if e is not None: br_ += fracture((d_, g.uniform(-0.25, 0.25), g.uniform(-0.05, 0.30)), (d_ * (s[0] / 2 - 0.11), 0, 0), g, int(g.integers(4, 7)), 0.15)
        solid_[row].append((a if bl is None else bl + 0.34, b if br is None else br - 0.34))
        mass(p, s, L_.warp(a_, b_, z, s, (g.normal(0, 0.004), g.normal(0, 0.006), g.uniform(-0.010, 0.012))), g.uniform(0.055, 0.078), tone(), br_, int(g.random() < chip and not br_), m=m, g=g, plain=near is None or not near[0] < (a + b) / 2 < near[1], **kw)
    for row, (a, b) in enumerate(H):
        J = joints(line, 0.62, 0.90, g, prev, first=1.0 if row else 1.25); prev = J[1:-1]
        for x0, x1 in zip(J[:-1], J[1:]): run(line, x0, x1, (a + b) / 2, b - a - joint, T, row, dark=(0, 2), cuts=((), (), (0.12 - (b + a) / 2 + 0.02,)) if not row else ((), (), ()), foot=(-0.01, 0.16) if not row else None, wear=0.0)
    big = line.grow(over); J = joints(line, *coping, g, prev, 0.08)
    for x0, x1 in zip(J[:-1], J[1:]): run(big, x0, x1, top + cope / 2 + g.uniform(-0.004, 0.006), cope, T + 2 * over, 2, dark=(0,), cuts=((), (0.0,), ()), ridge=0.022, wear=moss or 0.0)
    #                                                                        mortar: a recessed heart behind the joints, also between the copings
    for row, (z_, z1) in enumerate(((z0, 0.42), (0.42, top - 0.02), (top - 0.02, top + cope - 0.05))):
        S = []; thin = line.grow(over - 0.045 if row == 2 else -0.042)
        for a, b in solid_[row]:
            if b - a < 0.05: continue
            if S and abs(S[-1][1] - a) < 1e-6 and not any(abs(a - x) < 1e-6 for x in line.l): S[-1][1] = b
            else: S.append([a, b])
        for a, b in S: (o0, i0), (o1, i1) = thin.at(a), thin.at(b); HEART.append((p, P_ccw([o0, o1, i1, i0]), z_, z1, m))


def hearts():
    for p, o, a, b, m in HEART: prism(p, o, a, b, 'stone_ivory', 0, 0.01, m=m, tint=JOINT, seg=1, wear=0.0)
    HEART.clear()


def P_ccw(P_): P_ = np.asarray(P_, float); x, y = P_[:, 0], P_[:, 1]; return P_ if np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)) > 0 else P_[::-1]


def fallen(p, size, at, r, tone, seed, m, breaks=((1, 0, 0),), b=0.085, **k):
    """A block that fell out of the wall: it keeps its worn edges on one side and ends in a break on the other."""
    g = kit.rng(seed); h = np.asarray(size, float) / 2; B_ = []
    for d in breaks: d = np.asarray(d, float); B_ += fracture(d, d / np.linalg.norm(d) * (np.abs(d / np.linalg.norm(d)) @ h - 0.12), g, 5, 0.14)
    return mass(p, size, None, b, tone, B_, 1, m=np.asarray(m) @ kit.mat4(at, r), g=g, **k)


def post(p, m, w, z0, z1, n, seed, dark=(2,), taper=0.96):
    """Pedestal of n heavy stones, each with its own tone and worn edges, on a mortar heart."""
    g = kit.rng(seed); z = z0; k = int(g.integers(3)); H = (z1 - z0) / n; w_ = w * taper - 0.045; HEART.append((p, [(w_, -w_), (w_, w_), (-w_, w_), (-w_, -w_)], z0, z1 - 0.03, m))
    for i in range(n):
        q = 2 * w * (1 - (1 - taper) * i / max(n - 1, 1)) + g.uniform(-0.012, 0.012); k = (k + int(g.integers(1, 3))) % 3 if i else 0; c = kit.mat4((g.normal(0, 0.005), g.normal(0, 0.005), z + H / 2), (0, 0, g.normal(0, 0.7)))
        mass(p, (q, q, H - 0.022), None, g.uniform(0.06, 0.085), k, chips=int(g.random() < 0.5), m=np.asarray(m) @ c, g=g, dark=dark, foot=None); z += H


if __name__ == '__main__':                                                 # --view castles/dev/masonry.glb
    kit.reset(); p = kit.Part('DEV', 3); L = Line([(5.0, 3.62), (0.3, 3.62), (-0.4, 4.52), (-2.24, 4.52)], [(5.0, 3.02), (-0.2, 3.02), (-0.66, 3.98), (-1.98, 3.98)]); c = L.l[1]
    courses(p, L, kit.mat4((0, -3.3, 0)), 5, [((c - .2, c + .7), (c - .45, c + 1.0), (c - .7, c + 1.15))]); post(p, kit.mat4((-3.3, 0.9, 0)), 0.46, -0.1, 1.42, 3, 4)
    fallen(p, (0.8, 0.56, 0.44), (0.5, -1.1, 0.22), (0, 0, 35), 0, 7, np.eye(4)); fallen(p, (0.6, 0.5, 0.4), (-0.6, -0.9, 0.2), (3, -8, -20), 1, 8, np.eye(4)); fallen(p, (0.66, 0.52, 0.42), (0.1, 0.35, 0.25), (14, -10, 60), 2, 9, np.eye(4))
    hearts(); print(p.tris); p.build(); kit.finish(dist=1.5, ground=0.0); kit.export('castles/dev/masonry.glb')
