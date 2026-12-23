"""Exact outlines that several toys share between their drawing, their search and their film."""
import math, numpy as np


def heart(deg, strong, weak, wide):
    """A double beat over one turn: a strong smooth pulse, 12 degrees of rest, a softer one three quarters as wide, then rest."""
    q = deg % 360; f = lambda u: 64 * u ** 3 * (1 - u) ** 3 if 0 < u < 1 else 0.0
    return strong * f(q / wide) + weak * f((q - wide - 12) / (.75 * wide))


def offset_loop(r0, strong, weak, wide, side, n=240):
    """The pin's path in the wheel, moved `side` mm outward along its normal. The wheel turns clockwise under a pin on +y."""
    a = np.arange(n) * 2 * math.pi / n; r = np.array([r0 + heart(math.degrees(x), strong, weak, wide) for x in a]); P = np.stack([r * np.cos(a + math.pi / 2), r * np.sin(a + math.pi / 2)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; return P + side * np.stack([T[:, 1], -T[:, 0]], 1)


def oval_gear(a, e, N=21, pressure=25, backlash=.3, per=700):
    """An oval gear about its focus: an oval blank with a straight rack rolled round it, subtracting as it goes. Its near end points to +x."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    t = np.linspace(0, 2 * math.pi, 7201); r = a * (1 - e * e) / (1 + e * np.cos(t)); X, Y = r * np.cos(t), r * np.sin(t); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); L = s[-1]; p = L / N; m = p / math.pi
    blank = Polygon(np.stack([X[:-1:12], Y[:-1:12]], 1)).buffer(m * .95, 32); k = math.tan(math.radians(pressure)); w0 = p / 4 + backlash / 2; lo, hi = -1.2 * m, 1.6 * m; cuts = []
    for i in range(per):
        q = L * i / per; f = np.interp(q, s, t); x, y = np.interp(q, s, X), np.interp(q, s, Y); g = np.array([np.interp((q + .02) % L, s, X) - np.interp((q - .02) % L, s, X), np.interp((q + .02) % L, s, Y) - np.interp((q - .02) % L, s, Y)]); g /= np.linalg.norm(g); n = np.array([g[1], -g[0]])
        c = (round(q / p - .5) + .5) * p                  # a cutter tooth sits at every half pitch, so the gear has a tooth at its near end
        for cc in (c - p, c, c + p):
            u = cc - q; cuts.append(Polygon([[x, y] + g * (u + sx * (w0 + h * k)) + n * h for sx, h in ((-1, lo), (1, lo), (1, hi), (-1, hi))]))
    g = blank.difference(unary_union(cuts)); g = max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g; g = g.buffer(-.12).buffer(.24).buffer(-.12).simplify(.012); return list(g.exterior.coords)[:-1]


def cycloid_disc(N, R, r, e, n=720):
    """Lobed disc for N pins of radius r (with its clearance) on circle R, for a disc whose centre stands e to the +x side."""
    f = np.arange(n) * 2 * math.pi / n; q = np.arctan2(np.sin((1 - N) * f), R / (e * N) - np.cos((1 - N) * f))
    return np.stack([R * np.cos(f) - r * np.cos(f + q) - e * np.cos(N * f), -R * np.sin(f) + r * np.sin(f + q) + e * np.sin(N * f)], 1)


def star(r, wave, lobes, grow=0.0, n=180):
    """A soft many-lobed star, moved `grow` outward along its normal."""
    a = np.arange(n) * 2 * math.pi / n; q = r + wave * np.cos(lobes * a); P = np.stack([q * np.cos(a), q * np.sin(a)], 1); T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    return P + grow * np.stack([T[:, 1], -T[:, 0]], 1)


def maze(pitch, a0=100, sweep=(318, -300, 285)):
    """Pieces of a one-way path: three rings joined by round turns, ending at the centre. Returns (start, [(end, centre, 'ccw' or 'cw')], points)."""
    R = [3 * pitch, 2 * pitch, pitch]; at = lambda r, a: np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a))]); a = a0; p = at(R[0], a); start = p; seg = []; pts = [p]
    def arc(c, a1, a2, r):
        for q in np.linspace(a1, a2, max(3, int(abs(math.radians(a2 - a1)) * r / .25)))[1:]: pts.append(c + at(r, q))
    for k, s in enumerate(sweep):
        e = a + s; seg.append((at(R[k], e), np.zeros(2), "ccw" if s > 0 else "cw")); arc(np.zeros(2), a, e, R[k]); r2 = R[k + 1] if k < 2 else 0.0; c = at((R[k] + r2) / 2, e); h = (R[k] - r2) / 2
        seg.append((at(r2, e), c, "ccw" if s > 0 else "cw")); arc(c, e, e + (180 if s > 0 else -180), h); a = e
    return start, seg, np.array(pts)


def spiral(r0, r1, wrap, w, k=0, n=3, bury=.8, steps=90):
    """Outline of spiral arm k of n: from the hub (r0) to the rim (r1) while turning `wrap` degrees, w wide."""
    e = bury / (r1 - r0); u = np.linspace(-e, 1 + e, steps); a = np.radians(wrap) * u + 2 * math.pi * k / n; r = r0 + (r1 - r0) * u; P = np.stack([r * np.cos(a), r * np.sin(a)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1) * w / 2
    return np.r_[P + N, (P - N)[::-1]]


def spiral_place(v, r0, r1, wrap, n):
    """For points on a disc with spiral arms: how far along its arm each one is (0 at the hub, 1 at the rim), and the arm's direction there."""
    r = np.hypot(v[:, 0], v[:, 1]); a = np.arctan2(v[:, 1], v[:, 0]); W = math.radians(wrap); best = np.full(len(v), 9.0); u = np.clip((r - r0) / (r1 - r0), 0, 1)
    out = u.copy()
    for k in range(n):
        for m in range(-2, int(wrap / 360) + 4):
            f = (a - 2 * math.pi * k / n + 2 * math.pi * m) / W; d = np.abs(r0 + (r1 - r0) * f - r); ok = (f > -.05) & (f < 1.05) & (d < best); best[ok] = d[ok]; out[ok] = f[ok]
    out = np.clip(out, 0, 1); out[r <= r0] = 0; out[r >= r1] = 1; g = (r1 - r0) / W; t = np.stack([g * np.cos(a) - r * np.sin(a), g * np.sin(a) + r * np.cos(a)], 1); return out, t / np.linalg.norm(t, axis=1)[:, None]
