"""Park Street viaduct: Park Street is carried on a stone arch over Frog Lane / Frogmore Street.
The terrain survey only knows the lower street, so the deck profile is interpolated between the two abutments."""
import numpy as np, shapely, shapely.ops
from shapely import LineString, Polygon
from geom import MB, lines
S0, S1, OUT, CROSS, HALF = 7., 59., 9.9, 31.2, 4.2     # start and end along the street, half width of the deck, position and half width of the arch


class Viaduct:
    def __init__(s, D, raw, B):
        r = next((r for r in D['segment'] if (r.get('name') or '') == 'Park Street' and any(q['value'] for q in (r['level_rules'] or []))), None); s.ok = r is not None
        if not s.ok: return
        s.raw, s.id, l = raw, id(r), r['geom']; s.line = l; at = lambda t: np.asarray(l.interpolate(t).coords[0]); a, b = at(14.), at(48.); s.u = (b - a) / np.hypot(*(b - a)); s.n = np.array((-s.u[1], s.u[0])); s.at = at
        s.B = B; s.V = shapely.ops.substring(l, S0, S1).buffer(OUT, cap_style=2, join_style=2).difference(B.buffer(.01)); s.V = max(getattr(s.V, 'geoms', [s.V]), key=lambda g: g.area); s.zz = raw([at(S0), at(S1)]); s.wide = s.V.buffer(.7); [shapely.prepare(g) for g in (s.V, s.wide)]
        sides = [l.offset_curve(sg * OUT) for sg in (1, -1)]; s.side = [shapely.ops.substring(q, S0 * q.length / l.length, S1 * q.length / l.length) for q in sides]; s.open = shapely.union_all([q.difference(B.buffer(.4)) for q in s.side]); s.mask = s.open.buffer(.9, cap_style=2)

    def deck(s, P):
        P = np.atleast_2d(np.asarray(P, float)); t = (shapely.line_locate_point(s.line, shapely.points(P[:, :2])) - S0) / (S1 - S0); t = np.clip(t, 0, 1); w = np.clip(np.minimum(t, 1 - t) * (S1 - S0) / 5., 0, 1); return (s.zz[0] * (1 - t) + s.zz[1] * t) * w + s.raw(P) * (1 - w)     # eased into the ground at both ends

    def field(s):
        """height field for everything that stands on the upper street"""
        if not s.ok: return s.raw
        def f(P):
            P = np.atleast_2d(np.asarray(P, float)); z = s.raw(P); k = shapely.contains_xy(s.wide, P[:, 0], P[:, 1])
            if k.any(): z = np.array(z); z[k] = s.deck(P[k])
            return z
        return f

    def split(s, g):
        if not s.ok: return [(g, s.raw)]
        near = s.V.buffer(3.); parts = [(g.difference(near), s.raw)] + [(q, s.raw) for q in _cells(g.intersection(near).difference(s.V))] + [(q, s.deck) for q in _cells(g.intersection(s.V))]; return parts

    def mesh(s):
        """abutments, arch, spandrels, parapets and the lower street beneath"""
        m = MB(); c = s.at(CROSS); u, n = s.u, s.n; W = np.linspace(-HALF, HALF, 21); W1 = (1, 1, 1); z0 = float(s.raw([c])[0]); crown = float(s.deck([c])[0]) - .85; spring = crown - 1.7; h = spring + 1.7 * np.sqrt(np.maximum(0, 1 - (W / HALF) ** 2)); P = lambda w, o: c + u * w + n * o
        low = Polygon([P(-HALF, -OUT - .1), P(HALF, -OUT - .1), P(HALF, OUT + .1), P(-HALF, OUT + .1)]); lane = Polygon([P(-2.7, -OUT - .1), P(2.7, -OUT - .1), P(2.7, OUT + .1), P(-2.7, OUT + .1)])
        for g, mat, dz in ((lane, 'asphalt', -.10), (low.difference(lane), 'paving', .0)): [m.poly(shapely.orient_polygons(q), lambda XY: s.raw(XY) + dz, mat) for q in getattr(shapely.segmentize(g, 3.), 'geoms', [shapely.segmentize(g, 3.)])]
        q3 = lambda p, z: (float(p[0]), float(p[1]), float(z)); arc = np.concatenate([[0], np.cumsum(np.hypot(np.diff(W), np.diff(h)))])
        for i in range(20): m.face([q3(P(W[i], -OUT), h[i]), q3(P(W[i + 1], -OUT), h[i + 1]), q3(P(W[i + 1], OUT), h[i + 1]), q3(P(W[i], OUT), h[i])], 'rubble', (.8, .8, .8), [(-OUT, arc[i]), (-OUT, arc[i + 1]), (OUT, arc[i + 1]), (OUT, arc[i])])
        for w in (-HALF, HALF): m.face([q3(P(w, -OUT), z0 - .8), q3(P(w, OUT), z0 - .8), q3(P(w, OUT), spring), q3(P(w, -OUT), spring)], 'rubble', (.85, .85, .85), [(0, 0), (2 * OUT, 0), (2 * OUT, spring - z0 + .8), (0, spring - z0 + .8)])
        for sg in (1, -1):
            for i in range(20):     # spandrel and voussoirs
                a, b = P(W[i], sg * OUT), P(W[i + 1], sg * OUT); m.face([q3(a, h[i]), q3(b, h[i + 1]), q3(b, s.deck([b])[0]), q3(a, s.deck([a])[0])], 'rubble', W1, [(W[i], h[i]), (W[i + 1], h[i + 1]), (W[i + 1], s.deck([b])[0]), (W[i], s.deck([a])[0])])
            for t in np.linspace(.02, np.pi - .02, 24)[:-1]:
                d = (np.pi - .04) / 23 - .008; q = [(-np.cos(x) * (HALF + k), spring + np.sin(x) * (1.7 + k)) for x, k in ((t, 0), (t + d, 0), (t + d, .5), (t, .5))]; f = [q3(P(w, sg * (OUT + .06)), z) for w, z in q]; e = [q3(P(w, sg * (OUT - .1)), z) for w, z in q]; m.face(f, 'ashlar'); [m.face([f[i], f[(i + 1) % 4], e[(i + 1) % 4], e[i]], 'ashlar') for i in range(4)]
        for l in lines(s.open):
            C = np.asarray(shapely.segmentize(l, 1.2).coords)[:, :2]; run = 0.
            for a, b in zip(C[:-1], C[1:]):
                L = np.hypot(*(b - a)); v = (b - a) / (L + 1e-9); mid = (a + b) / 2; za, zb = s.deck([a, b]); ra, rb = s.raw([a, b]); w = (mid - c) @ u; run += L
                if L < .05: continue
                for p, q, zp, zq, rp, rq in _clip(a, b, za, zb, ra, rb, c, u): m.face([q3(p, rp - .6), q3(q, rq - .6), q3(q, zq), q3(p, zp)], 'rubble', W1, [((p - c) @ u, rp - .6), ((q - c) @ u, rq - .6), ((q - c) @ u, zq), ((p - c) @ u, zp)])
                if min(za - ra, zb - rb) > .45: zm = (za + zb) / 2; m.box(mid, v, zm - .35, zm - .12, L + .02, .62, 'ashlar'); m.box(mid, v, zm - .12, zm + 1.0, L + .02, .38, 'ashlar'); m.box(mid, v, zm + 1.0, zm + 1.16, L + .02, .52, 'ashlar')
        return m.data()


def _cells(g, k=2.):
    b = g.bounds; X, Y = np.meshgrid(np.arange(np.floor(b[0] / k), np.floor(b[2] / k) + 1) * k, np.arange(np.floor(b[1] / k), np.floor(b[3] / k) + 1) * k) if not g.is_empty else (np.zeros(0), np.zeros(0)); return [q for q in shapely.intersection(g, shapely.box(X.ravel(), Y.ravel(), X.ravel() + k, Y.ravel() + k)) if not q.is_empty]


def _clip(a, b, za, zb, ra, rb, c, u):
    """parts of wall segment a-b that lie outside the arch opening"""
    wa, wb = (a - c) @ u, (b - c) @ u; out = []; lo, hi = (0., 1.)
    if abs(wb - wa) < 1e-6: return [(a, b, za, zb, ra, rb)]
    t = sorted(((-HALF - wa) / (wb - wa), (HALF - wa) / (wb - wa)))
    for x0, x1 in ((lo, min(hi, t[0])), (max(lo, t[1]), hi)):
        if x1 - x0 > 1e-4: f = lambda p, q, x: p + (q - p) * x; out.append((f(a, b, x0), f(a, b, x1), f(za, zb, x0), f(za, zb, x1), f(ra, rb, x0), f(ra, rb, x1)))
    return out
