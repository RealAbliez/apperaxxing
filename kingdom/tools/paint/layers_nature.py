"""Rock, hammered gold, grass, bark and moss. One function per texture layer; each returns (canvas, output options)."""
from common import *


def wrapped(P, s): return np.vstack([P + [i * s, j * s] for i in (-1, 0, 1) for j in (-1, 0, 1)])

def carve(c, pts, tilt, amp, stretch=(1.0, 1.0), pen=.12, near=6, rank=2, seed=0, wander=.05):
    """Rock cut by flat, tilted planes. Every point lies on the second highest of the planes around it, so ridges and creases are straight and crisp.
    Returns height (m), the number of the plane, and the slope (du, dv) of each plane."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(c.seed * 17 + seed); s = c.size; n = len(pts); a = r.uniform(0, 2 * np.pi, n); g = np.tan(np.radians(r.uniform(*tilt, n))); G = np.stack([np.cos(a) * g, np.sin(a) * g], 1).astype(F); z = r.uniform(-amp, amp, n)
    P = wrapped(pts, s); q = np.stack([(c.x + c.noise(.9, 61 + seed, 3) * wander).ravel(), (c.y + c.noise(.9, 62 + seed, 3) * wander).ravel()], 1); d, i = cKDTree(P / stretch).query(q / stretch, k=near)
    j = i % n; v = z[j] + ((q[:, None] - P[i]) * G[j]).sum(-1) - pen * d ** 2; k = np.argsort(-v, 1)[:, rank - 1]; w = np.arange(len(q))
    return v[w, k].reshape(c.n, c.n).astype(F), j[w, k].reshape(c.n, c.n).astype(np.int32), G

def along(c, a, metres):
    """Direction (degrees) of the contour lines of a map: strokes laid like this follow an edge."""
    b = c.blur(a.astype(F), metres); gy = np.roll(b, -1, 0) - np.roll(b, 1, 0); gx = np.roll(b, -1, 1) - np.roll(b, 1, 1); return (np.degrees(np.arctan2(gy, gx)) + 90).astype(F)

def tidy(c, ids, smallest):
    """Give splinters smaller than `smallest` square metres to the label next to them, so planes stay large and calm."""
    from scipy import ndimage
    n = c.n; lim = smallest * c.ppm ** 2
    for sh in (0, n // 2):                                                                         # twice with a shift, so splinters across the tile border are caught too
        q = np.roll(ids, (sh, sh), (0, 1)); u, k = np.unique(q, return_inverse=True); k = k.reshape(q.shape) + 1; bad = np.zeros_like(q, bool)
        for lab, box in enumerate(ndimage.find_objects(k), 1):
            comp, m = ndimage.label(k[box] == lab); area = np.bincount(comp.ravel()); area[0] = 1 << 30; edge = [box[0].start == 0, box[0].stop == n, box[1].start == 0, box[1].stop == n]; touch = set()
            for e, line in zip(edge, (comp[0], comp[-1], comp[:, 0], comp[:, -1])): touch |= set(np.unique(line)) if e else set()
            small = [i for i in range(1, m + 1) if area[i] < lim and i not in touch]; bad[box] |= np.isin(comp, small)
        if bad.any(): iy, ix = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True); q = q[iy, ix]
        ids = np.roll(q, (-sh, -sh), (0, 1))
    return ids

def borders(c, ids, shortest=.25, step=.07):
    """Every border between two neighbouring labels as one smooth polyline (metres), with its two labels."""
    n = c.n; out = {}
    for dy, dx in ((0, 1), (1, 0)):
        b = np.roll(ids, (-dy, -dx), (0, 1)); yy, xx = np.nonzero(ids != b); lo, hi = np.minimum(ids, b)[yy, xx], np.maximum(ids, b)[yy, xx]
        for key, px, py in zip(lo.astype(np.int64) * 100000 + hi, (xx + .5 + dx * .5) / c.ppm, (yy + .5 + dy * .5) / c.ppm): out.setdefault(int(key), []).append((px, py))
    lines = []
    for key, P in out.items():
        if len(P) < 8: continue
        P = np.array(P); P = P[0] + (P - P[0] + c.size / 2) % c.size - c.size / 2; m = P.mean(0); q = P - m; ax = np.linalg.svd(q, full_matrices=False)[2][0]; t = q @ ax; L = t.max() - t.min()
        if L < shortest: continue
        k = max(2, int(L / step)); e = np.linspace(t.min(), t.max(), k + 1); w = np.clip(np.digitize(t, e) - 1, 0, k - 1); N = np.array([-ax[1], ax[0]]); o = q @ N; have = [i for i in range(k) if (w == i).any()]
        Q = np.array([m + ax * t[w == i].mean() + N * np.median(o[w == i]) for i in have])
        for _ in range(2): Q = np.stack([np.convolve(np.pad(Q[:, a], 1, mode='edge'), [.25, .5, .25], 'valid') for a in (0, 1)], 1)
        if np.linalg.norm(np.diff(Q, axis=0), axis=1).sum() > 1.22 * np.linalg.norm(Q[-1] - Q[0]): continue                # folds back on itself: no clean edge
        lines.append((Q, key // 100000, key % 100000))
    return lines

def strokes(c, x, y, ang, L, W, cols, weights, op, spread=8, j=(.018, .004), **k):
    """Free strokes from a weighted palette; L, W, op are ranges."""
    r = c.r; n = len(x)
    if not n: return c
    k.setdefault('dry', r.uniform(.25, .6, n)); k.setdefault('rag', .7); k.setdefault('bristles', 6)
    return c.paint(x, y, ang + r.normal(0, spread, n), r.uniform(*L, n), r.uniform(*W, n), jitter(r, pick(r, n, cols, weights), *j), op=r.uniform(*op, n), bend=r.uniform(-.10, .10, n), **k)


def rock_cliff():
    c = Canvas(size('rock_cliff'), seed=22); r = c.r; s = c.size
    H1, k1, G1 = carve(c, scatter(c, 32, 1.15), (16, 38), .17, (1.45, 1.0), pen=.16, seed=1, wander=.04); H2, k2, G2 = carve(c, scatter(c, 72, .75), (10, 30), .05, (1.6, 1.0), pen=.3, seed=2, wander=.03)
    some = c.noise(2.2, 3, 2) > .34; H = H1 + (H2 - H2.mean()) * .8 * c.blur(some.astype(F), .05); ids = tidy(c, k1 * 256 + np.where(some, k2 + 1, 0), .11); k1, k2 = ids // 256, np.maximum(ids % 256 - 1, 0); some = ids % 256 > 0
    T = -(G1[k1] * [-.42, .80]).sum(-1) * 1.35 - (G2[k2] * [-.42, .80]).sum(-1) * .8 * some; T = np.tanh(T * 1.2).astype(F)                                      # one tone per plane: lighter where it faces up
    base = jitter(r, pick(r, len(G1), ['#9C8674', '#A8917B', '#927D70', '#9B827C', '#A78E72', '#8F8286'], [4, 2.4, 2.2, 1.6, 1.4, 1.2]), .010, .004, .10); D = base[k1]
    D = mix(D, '#C2A184', .26 * sstep(.15, .85, c.noise(2.6, 6, 2))); D = mix(D, '#84798C', .32 * sstep(.15, .85, c.noise(2.3, 7, 2))); D = mix(D, '#CDB899', .60 * np.clip(T, 0, 1)); D = mix(D, '#6A5A64', .62 * np.clip(-T, 0, 1))
    con = H - c.blur(H, .08); D = mix(D, '#544757', .50 * sstep(.006, .040, -con)); D = mix(D, '#D6C2A2', .30 * sstep(.006, .035, con))
    turn = np.random.default_rng(5).normal(0, 9, 4096); A = np.degrees(np.arctan2(-G1[k1][..., 0], G1[k1][..., 1])); A = ((A + 90) % 180 - 90); A = (np.clip(A, -48, 48) + turn[(k1 * 7 + k2 * some) % 4096]).astype(F)   # strokes lie along their plane
    c.fill('#6A5A5F'); sd = c.use_ids(ids); wash(c, D, .24, .15, .85, .26, ang=A, spread=7, op=.95, h=.4)
    form(c, D, .18, .10, .62, .17, ang=A, spread=6, op=.93, inside=.95, h=.55, two=.3); form(c, D, .20, .12, .44, .10, ang=A, spread=10, op=.70, inside=.88, h=.7)
    TT = {}                                                                                      # ridges and creases: one confident line each, broken, light above and dark below
    for i in np.unique(ids): TT[int(i)] = float(np.median(T[ids == i])) if (ids == i).sum() > 30 else 0.
    up = np.array([-.42, .80])
    for P, a_, b_ in borders(c, ids, .30):
        if len(P) < 3: continue
        P = np.stack([np.convolve(np.pad(P[:, k], 1, mode='edge'), [.25, .5, .25], 'valid') for k in (0, 1)], 1); mid = P[len(P) // 2]; h = float(c.at(con, *mid)); L = np.linalg.norm(P[-1] - P[0]); d = (P[-1] - P[0]) / (L + 1e-6); N = np.array([-d[1], d[0]]); N = N if N @ up > 0 else -N
        taper = np.interp(np.linspace(0, 1, len(P)), [0, .2, .6, 1], [.4, 1, .7, .12]); P, taper = (P[::-1], taper) if r.random() < .5 else (P, taper)
        if h < -.009 and r.random() < .72: c.line(P + N * r.normal(0, .008), taper * r.uniform(.05, .11), jitter(r, pick(r, 1, ['#41394B', '#4f4250', '#3f3d54', '#5a4a52'], [3, 2, 1.2, 1.2]), .015)[0], op=r.uniform(.45, .78), h=.1, dry=.35, rag=.7, step=.40, bristles=7)
        elif h > .005 and r.random() < .74:
            i0 = r.integers(0, max(1, len(P) // 3)); i1 = max(i0 + 3, len(P) - r.integers(0, max(1, len(P) // 3))); lit = abs(d[0]) > .45
            c.line((P - N * (.018 if lit else -.006))[i0:i1], taper[i0:i1] * r.uniform(.035, .075), jitter(r, pick(r, 1, ['#DCC8A8', '#CDB899', '#E2CDA9', '#D3B9A0'], [2, 3, 1, 1.2]), .015)[0], op=r.uniform(.5, .85) * (1 if lit else .6), h=.9, dry=.4, rag=.7, step=.30, bristles=6)
    for _ in range(5):                                                                            # a few long shelves: shadow line, lit lip under it, never right across
        y0, x0, L = r.uniform(0, s), r.uniform(0, s), r.uniform(1.2, 2.5); t = np.linspace(0, 1, int(L / .1)); P = np.stack([x0 + t * L, y0 + .22 * np.interp(t, np.linspace(0, 1, 6), r.normal(0, .5, 6)) + .12 * t], 1); w = np.interp(t, [0, .15, .8, 1], [.2, 1, .8, .15])
        c.line(P, w * r.uniform(.055, .095), jitter(r, hexc('#4b4152')[None], .015)[0], op=.66, h=.08, dry=.3, rag=.6, step=.42, bristles=7); c.line(P + [0.05, -.085], w * r.uniform(.05, .08), jitter(r, hexc('#D8C4A4')[None], .015)[0], op=.62, h=.9, dry=.5, rag=.8, step=.36, bristles=6)
        q = (P * c.ppm).astype(np.float32); mask = np.zeros((c.n, c.n), F); import cv2
        for ox in (-c.n, 0, c.n):
            for oy in (-c.n, 0, c.n): cv2.polylines(mask, [np.round((q + [ox, oy]) * 8).astype(np.int32)], False, 1.0, 9, cv2.LINE_AA, 3)
        c.M -= c.blur(mask, .03) * .035; c.cav *= 1 - .6 * np.clip(c.blur(mask, .02), 0, 1)
    x, y = c.spots(.62, .5); m = (c.at(sd, x, y) > .10) & (r.random(len(x)) < .5); strokes(c, x[m], y[m], c.at(A, x, y)[m], (.3, .7), (.06, .12), ['#C79F86', '#8B84A0', '#C9B07E', '#9A8F8C'], [1.2, 1.4, 1, 1], (.14, .32), 12, h=.6)   # colour flecks on calm planes
    c.M += c.blur(H, .018) * .42; c.cav *= 1 - .7 * sstep(.006, .050, -con); return c, {}


def gold_aged():
    """Old hammered gold: small flat facets with one tone each, bright ridges, umber patina and verdigris where water stands."""
    c = Canvas(size('gold_aged'), seed=14); r = c.r; H, k, G = carve(c, scatter(c, 120, .15), (4, 15), .012, (1.7, 1.0), pen=.5, seed=1, wander=.02); ids = tidy(c, k, .006); k = ids; a = c.noise(.75, 1, 2, 2.2)
    T = np.tanh(-(G[k] * [-.35, .85]).sum(-1) * 5.0).astype(F); v = T * .62 + a * .55; D = np.broadcast_to(hexc('#C08F3C'), (c.n, c.n, 3))
    D = mix(D, '#DBAC50', .85 * sstep(.04, .34, v)); D = mix(D, '#F2CC72', .80 * sstep(.42, .80, v)); D = mix(D, '#A06E32', .85 * sstep(-.04, -.34, v)); D = mix(D, '#7A502C', .85 * sstep(-.42, -.80, v)); D = mix(D, '#B87440', .36 * sstep(.2, .8, c.noise(.7, 3, 2)))
    wet = sstep(.26, .62, c.noise(.40, 9, 2, 1.5)) * sstep(.40, -.20, v); D = mix(D, '#6C9A82', .66 * wet)
    c.fill('#8d6231'); sd = c.use_ids(ids); wash(c, D, .10, .05, .34, .085, spread=8, op=.95, h=.4, j=(.012, .003)); form(c, D, .055, .036, .17, .046, spread=9, op=.90, inside=.88, h=.55, two=.3, j=(.013, .003)); form(c, D, .07, .040, .13, .028, spread=13, op=.60, inside=.8, h=.7, j=(.016, .003))
    con = H - c.blur(H, .02)
    for P, _, _ in borders(c, ids, .07, .02):
        if len(P) < 3: continue
        mid = P[len(P) // 2]; h = float(c.at(con, *mid)); d = P[-1] - P[0]; flat_ = abs(d[0]) > abs(d[1]) * .8; t = np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, 1], [.3, 1, .9, .2]); g = float(c.at(wet, *mid))
        if h > .0006 and r.random() < (.62 if flat_ else .28): c.line(P + [-.002, -.004], t * r.uniform(.010, .020), jitter(r, pick(r, 1, ['#FBE3A2', '#F6D27A', '#FFF0C0'], [3, 3, 1]), .012)[0], op=r.uniform(.55, .92) * (1 - .6 * g), h=.95, dry=.35, rag=.6, step=.10, bristles=4)
        elif h < -.0006 and r.random() < .55: c.line(P, t * r.uniform(.012, .024), jitter(r, pick(r, 1, ['#6A4530', '#7A4E2B', '#5E4640'], [2, 2, 1]), .012)[0], op=r.uniform(.40, .75), h=.1, dry=.3, rag=.6, step=.10, bristles=5)
    x, y = c.spots(.060, .045); m = c.at(wet, x, y) > r.uniform(.35, 1.2, len(x)); n = m.sum(); c.paint(x[m], y[m], r.normal(0, 24, n), r.uniform(.06, .15, n), r.uniform(.026, .052, n), jitter(r, pick(r, n, ['#5F9A88', '#79AF99', '#4F8678'], [3, 1.4, 1.2]), .014, .004), op=r.uniform(.40, .75, n), dry=.3, rag=.6, soft=2.2, h=.8, bristles=6)
    x, y = c.spots(.34, .20); q = c.at(v, x, y); m = q > .28; n = m.sum(); c.paint(x[m], y[m], r.normal(0, 5, n), r.uniform(.10, .26, n), r.uniform(.014, .028, n), jitter(r, hexc('#FFEDB6')[None].repeat(n, 0), .012, .003), op=r.uniform(.5, .85, n), dry=.5, rag=.7, h=1., bristles=5)
    c.M += c.blur(H, .006) * .55; c.cav = np.clip(1 - .5 * sstep(.35, .85, -v) - 60 * np.clip(-con, 0, .006), .2, 1); return c, dict(lo=.12, hi=.92)


def turf():
    """Broad calm patches of green, painted with short soft strokes; tufts stand only in clusters."""
    c = Canvas(size('turf'), seed=33); r = c.r; s = c.size; big, mid = c.noise(1.9, 1, 2), c.noise(.8, 2, 2); v = big * .56 + mid * .42 - .06
    D = np.broadcast_to(hexc('#5F8D3B'), (c.n, c.n, 3)); D = mix(D, '#80A444', .85 * sstep(.06, .30, v)); D = mix(D, '#A2B64F', .75 * sstep(.42, .62, v)); D = mix(D, '#4A7B42', .85 * sstep(-.08, -.30, v)); D = mix(D, '#376A4C', .80 * sstep(-.42, -.62, v))
    D = mix(D, '#A79F5A', .45 * sstep(.35, .75, c.noise(1.3, 3, 2))); D = mix(D, '#4C8A52', .30 * sstep(.35, .8, c.noise(1.5, 4, 2))); A = (90 + 70 * c.noise(1.7, 5, 2)).astype(F)
    c.fill('#3f6f43'); wash(c, D, .13, .11, .42, .15, ang=A, spread=18, op=.92, h=.4, j=(.014, .004)); form(c, D, .085, .075, .24, .070, ang=A, spread=22, op=.70, inside=0, h=.55, j=(.016, .005))
    lawn = sstep(-.25, .25, c.noise(.9, 6, 2)); x, y = c.spots(.075, .06); m = c.at(lawn, x, y) > r.random(len(x)); n = m.sum(); C = c.at(D, x, y)[m]; up = r.random(n) < .5             # loose short blades over the calm ground, close in tone
    c.paint(x[m], y[m], c.at(A, x, y)[m] + r.normal(0, 16, n), r.uniform(.09, .20, n), r.uniform(.014, .028, n), jitter(r, np.where(up[:, None], mix(C, '#B9C94F', .30), mix(C, '#2F5C3D', .32)), .014, .004), op=r.uniform(.45, .8, n), dry=.35, rag=.5, bristles=4, taper=.6, bend=r.uniform(-.2, .2, n), h=.7)
    P = scatter(c, 26, .66); T = []                                                                       # clusters of three to seven tufts
    for px, py in P:
        k = r.integers(3, 8); a = r.uniform(0, 2 * np.pi, k); d = .20 * np.sqrt(r.random(k)); T += [(px + d_ * math.cos(a_) * 1.35, py + d_ * math.sin(a_), r.uniform(.65, 1.2)) for a_, d_ in zip(a, d)]
    T = np.array(T); T = T[np.argsort(-T[:, 1])]; n = len(T); fx, fy = np.repeat(T[:, 0], 2), np.repeat(T[:, 1], 2)
    c.paint(fx % s, (fy + .02) % s, r.normal(0, 12, 2 * n), r.uniform(.20, .34, 2 * n), r.uniform(.07, .12, 2 * n), jitter(r, mix(c.at(D, fx, fy), '#2b5a44', .60), .014, .004), op=.62, dry=.2, rag=.5, soft=4, h=.2)
    S = []
    for i, (px, py, z) in enumerate(T):
        k = r.integers(7, 12); f = np.linspace(-1, 1, k) + r.normal(0, .10, k); f = f[r.permutation(k)]; L = .23 * z * (1 - .30 * np.abs(f)) * r.uniform(.75, 1.15, k); an = 90 + r.normal(0, 7) - f * 44; q = np.radians(an)
        S.append(np.stack([px + np.cos(q) * L * .5 + f * .018, py + np.sin(q) * L * .5, an, L, r.uniform(.017, .032, k) * z, np.linspace(-1, 1, k) + r.normal(0, .3, k), np.full(k, i), f], 1))
    S = np.concatenate(S); ti = S[:, 6].astype(int); C = c.at(D, T[ti, 0], T[ti, 1]); C = np.where(S[:, 5:6] < -.35, mix(C, '#2b5e44', .42), np.where(S[:, 5:6] > .35, mix(C, '#BECB58', .36), mix(C, '#86AA48', .22)))
    c.paint(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], jitter(r, C, .018, .005), mix(C, '#D2DC78', .22), op=.92, dry=.3, rag=.5, h=r.uniform(.4, .95, len(S)), bristles=4, taper=.78, bend=S[:, 7] * -.10, streak=.02)
    x, y = c.spots(.42, .4); m = r.random(len(x)) < .5; strokes(c, x[m], y[m], c.at(A, x, y)[m], (.08, .20), (.014, .026), ['#CDBE74', '#D8D27E', '#B7A85E'], [2, 1, 1.5], (.5, .85), 25, taper=.6, bristles=4, h=.8)   # a few dry blades
    c.M += (c.blur(c.h, .016) - .4) * .016; l = c.blur(c.rgb @ np.array([.3, .6, .1], F), .012); c.cav = np.clip(sstep(.20, .40, l), .25, 1); return c, dict(lo=.15)


def bark():
    c = Canvas(size('bark'), seed=41); r = c.r; k = 13; ph = c.x / c.size * k + 1.25 * c.noise(1.1, 1, 2, .32) + .34 * c.noise(.5, 2, 1, .35); f = np.abs((ph % 1) * 2 - 1); brk = c.noise(.46, 3, 2, .55); H = (sstep(.05, .75, f) * (.70 + .30 * brk)) * .055; rib = np.floor(ph).astype(int) % k
    D = jitter(r, pick(r, k, ['#73594A', '#7F6552', '#69514A', '#7A6258'], [3, 2, 2, 1.5]), .012)[rib]; D = mix(D, '#927459', .50 * sstep(.0, .8, c.noise(.8, 4, 2, .4))); D = mix(D, '#5A4648', .55 * sstep(.0, .8, c.noise(.7, 5, 2, .4))); D = mix(D, '#7D6B78', .40 * sstep(.2, .9, c.noise(.9, 6, 2, .5)))
    D, ang, ao = relief(c, H, D, '#AE9072', '#54413E', '#463540', .75, .6, .95, ao=.03, up=(-.9, .3)); b = c.blur(ph, .05); g = np.degrees(np.arctan2(1.0, -np.gradient(b, 1 / c.ppm, axis=0) / np.maximum(np.gradient(b, 1 / c.ppm, axis=1), 2.0))).astype(F); g = np.clip(g, 62, 118); c.fill('#46363A')
    wash(c, D, .07, .13, .46, .080, ang=g, spread=4, op=.94, h=.4); form(c, D, .052, .11, .32, .042, ang=g, spread=6, op=.82, inside=0, h=.6)
    v = sstep(.28, .62, c.noise(.75, 8, 2, .75)) * sstep(.10, .45, f); L1 = mix(D, '#7F8A5A', .72); x, y = c.spots(.062, .075); m = c.at(v, x, y) > r.uniform(.25, .8, len(x)); n = m.sum()                                  # lichen: soft patches first, a few light touches in their middle
    c.paint(x[m], y[m], c.at(g, x, y)[m] + r.normal(0, 26, n), r.uniform(.09, .20, n), r.uniform(.045, .085, n), jitter(r, c.at(L1, x, y)[m], .014, .004), op=r.uniform(.45, .75, n), dry=.35, rag=.6, h=.7, soft=2.5)
    v2 = sstep(.55, .85, c.noise(.75, 8, 2, .75)) * sstep(.45, .8, f); m = c.at(v2, x, y) > r.uniform(.4, 1.3, len(x)); strokes(c, x[m], y[m], c.at(g, x, y)[m], (.05, .13), (.026, .050), ['#A2AA7A', '#949E70'], [1, 2], (.45, .75), 28, h=.9)
    x, y = c.spots(.05, .16); q = c.at(f, x, y); m = q < .16; strokes(c, x[m], y[m], c.at(g, x, y)[m], (.16, .50), (.014, .034), ['#3b2d36', '#46363A', '#3a3345'], [2, 2, 1.2], (.55, .9), 4, j=(.014, .004), bristles=4, h=.05)
    m = (q > .80) & (r.random(len(q)) < .62); strokes(c, x[m] - .008, y[m], c.at(g, x, y)[m], (.10, .34), (.011, .026), ['#BD9F7C', '#A98B6C', '#C6A98C', '#B3978A'], [2, 2, 1, 1], (.45, .85), 4, j=(.018, .004), bristles=4, h=.9)
    c.M += H * .55; c.cav = sstep(.02, .42, f); return c, dict(lo=.14)


def moss():
    """Velvet blanket: broad patches of three greens, low billows that melt into each other, deep gaps in a few places only."""
    c = Canvas(size('moss'), seed=53); r = c.r; n1, n2 = c.noise(.66, 1, 2, 1.25), c.noise(.30, 2, 1, 1.2); gap, a, b = c.noise(1.1, 3, 2), c.noise(1.05, 5, 2), c.noise(.8, 6, 2)
    f1, f2 = np.abs(n1), np.abs(n2); open_ = sstep(-.15, .40, gap); H = c.blur(np.clip(f1 * 1.6, 0, 1) ** .75 * .065 + np.clip(f2 * 1.8, 0, 1) ** .8 * .022, .010); l = np.clip(H / .075, 0, 1)
    D = np.broadcast_to(hexc('#6A7E39'), (c.n, c.n, 3)); D = mix(D, '#8C9E45', .75 * sstep(.04, .45, a)); D = mix(D, '#4F6E40', .75 * sstep(.04, .45, -a)); D = mix(D, '#7F8B45', .40 * sstep(.1, .6, b)); D = mix(D, '#5C8048', .35 * sstep(.1, .6, -b))
    D, _, ao = relief(c, H, D, '#A2AE4D', '#4A6640', '#38553B', .42, .44, .55, ao=.04, up=(-.42, .90)); crease = sstep(.13, .015, f1) * open_; D = mix(D, '#35523a', .74 * crease); D = mix(D, '#A6B250', .30 * sstep(.62, 1.0, l) * sstep(-.1, .5, b))
    A = (90 + 42 * c.noise(.62, 7, 2)).astype(F); c.fill('#4a6640').under(D, .7); wash(c, D, .075, .065, .19, .085, ang=A, spread=20, op=.95, h=.4, j=(.010, .003)); form(c, D, .050, .045, .105, .044, ang=A, spread=22, op=.80, inside=0, h=.65, j=(.011, .003)); form(c, D, .060, .052, .070, .026, ang=A, spread=28, op=.58, inside=0, h=.8, j=(.013, .004))
    top = sstep(.60, .95, l) * sstep(.0, .5, b) * sstep(-.3, .3, a); x, y = c.spots(.052, .046); m = c.at(top, x, y) > r.uniform(.15, 1.3, len(x)); n = m.sum(); C = mix(c.at(D, x, y)[m], '#BAC45E', r.uniform(.25, .55, n))
    c.paint(x[m], y[m] + .008, c.at(A, x, y)[m] + r.normal(0, 24, n), r.uniform(.05, .12, n), r.uniform(.026, .048, n), jitter(r, C, .010, .003), op=r.uniform(.35, .65, n), dry=.3, rag=.6, soft=2.4, h=.95, bristles=6)
    c.M += H * .65; c.cav = np.clip(1 - .72 * crease - .30 * ao, .1, 1); return c, dict(lo=.15)
