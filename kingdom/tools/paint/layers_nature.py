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


def facets(c, D, n, sep, angles, light, dark, amt=.24, op=.62, L=(1.1, 2.3), W=(.26, .40), k=(4, 7)):
    """Flat planes, one step lighter or darker: a few broad parallel strokes of different length that close up to one plane."""
    r = c.r; s = c.size
    for px, py in scatter(c, n, sep):
        a0 = r.choice(angles) + r.normal(0, 6); q = np.radians(a0); m = r.integers(*k); wd = r.uniform(*W); o = (np.arange(m) - (m - 1) / 2) * wd * .60; ln = r.uniform(*L) * np.interp(np.linspace(0, 1, m), [0, .4, 1], [.55, 1, .7]) * r.uniform(.75, 1.2, m); sh = np.linspace(-.35, .35, m) * r.uniform(-1, 1)
        fx, fy = px - np.sin(q) * o + np.cos(q) * sh, py + np.cos(q) * o + np.sin(q) * sh; up = r.random() < .5
        C = mix(c.at(D, fx, fy).mean(0)[None].repeat(m, 0), light if up else dark, amt); c.paint(fx % s, fy % s, a0 + r.normal(0, 4, m), ln, np.full(m, wd), jitter(r, C, .006, .003), op=op, dry=.12, rag=.32, soft=4, bristles=18, h=.6, streak=.010)


def ledges(c, tops, widths, lean=.42, wob=.30, seed=5):
    """Rock split into slanted beds, every bed cut into tall facets by leaning cuts. Returns facet ids, bed ids, 0..1 up inside the bed, and a turn per facet: -1 looks away from the light, +1 towards it."""
    r = np.random.default_rng(c.seed * 17 + seed); s = c.size; T = np.asarray(tops, float) * s; nb = len(T)
    kx = np.linspace(0, s, 17)[:-1] + r.uniform(-.16, .16, 16); out = np.zeros((c.n, c.n), np.int32); bed = np.zeros_like(out); f = np.zeros((c.n, c.n), F); hang = []; first = 0; turn = []
    for b in range(nb): hang.append(np.interp(c.x, np.r_[kx, kx[0] + s], np.r_[z := np.cumsum(r.normal(0, .30, 16)) * .5, z[0]] - z.mean(), period=s) * wob * 2)         # every bed has its own stepped upper edge
    for b in range(nb):
        lo, hi = T[b] + hang[b], (T[b + 1] if b + 1 < nb else T[0] + s) + hang[(b + 1) % nb]; y = (c.y - lo) % s; h = (hi - lo) % s; m = y < h; g = np.where(m, y / np.maximum(h, .1), 0)
        w = []
        while sum(w) < s: w.append(r.uniform(*widths))
        w = np.array(w) * s / sum(w); x0 = np.cumsum(w) - w[0] + r.uniform(0, s); k = len(w); ln = r.uniform(-lean, lean, k); idx = np.zeros((c.n, c.n), int) - 1; best = np.full((c.n, c.n), 99., F)
        for a in range(k):                                                                                                                        # the nearest cut on the left decides
            d = (c.x - (x0[a] + ln[a] * (g - .5) * (hi - lo).mean()) + .05 * c.noise(.9, 70 + a, 2)) % s; q = d < best; best[q] = d[q]; idx[q] = a
        out[m] = first + idx[m]; bed[m] = b; f[m] = g[m]; first += k; t = np.where(np.arange(k) % 2, 1., -1.) * r.uniform(.35, 1., k); turn.append(np.where(r.random(k) < .25, 0, t))
    return out, bed, f, np.concatenate(turn).astype(F)


def rock_cliff():
    """Chiselled cliff paint. Three slanted beds of unequal height, each cut into tall facets of 1 to 3 m, each facet in ONE close tone: towards the light or away from it.
    A torn light upper edge, a calm middle with visible diagonal strokes, a darker foot. Value follows the facet and nothing else: soft patches read as camouflage.
    Facets are never outlined, or they turn into crazy paving."""
    c = Canvas(size('rock_cliff'), seed=22); r = c.r; s = c.size; n = c.n
    ids, bed, f, turn = ledges(c, (.02, .47, .69), (1.6, 4.6), wob=.62); k = len(turn); t = turn[ids]
    tone = jitter(r, pick(r, k, ['#A08C79', '#A5927C', '#9B897C'], [3, 2, 2]), .006, .002); D = tone[ids]; D = mix(D, '#C6B293', .34 * np.clip(t, 0, 1)); D = mix(D, '#76666C', .34 * np.clip(-t, 0, 1))
    hem = 1 + .5 * c.noise(.9, 11, 2); up, foot = sstep(.86, 1.0, f + .04 * hem), sstep(.42, .0, f * hem)
    D = mix(D, '#CDB899', .30 * up); D = mix(D, '#6A5A5F', .34 * foot)
    A = np.where(turn > 0, r.uniform(48, 64, k), r.uniform(-62, -46, k)).astype(F)[ids]                                                                # strokes lean with the facet
    c.fill('#8f7d72').under(D, .95); c.use_ids(ids)
    form(c, D, .34, .20, 1.05, .34, ang=A, spread=6, op=.92, inside=.93, h=.4, j=(.009, .003), bristles=16, soft=2.4, two=.2)
    form(c, D, .38, .25, .85, .20, ang=A, spread=9, op=.60, inside=.86, h=.6, j=(.019, .004), bristles=12, soft=2.0, two=.2, dry=.5)             # the strokes one is meant to see
    x, y = c.spots(.66, .52); m = r.random(len(x)) < .45; nn = m.sum()                                                                          # a few loose colour touches
    c.paint(x[m], y[m], c.at(A, x, y)[m] + r.normal(0, 8, nn), r.uniform(.35, .85, nn), r.uniform(.09, .18, nn), jitter(r, mix(c.at(D, x, y)[m], pick(r, nn, ['#B99A84', '#8B84A0', '#BBA685', '#9C9484'], [1.2, 1.2, 1, 1]), .30), .008, .003), op=r.uniform(.3, .55, nn), dry=.5, rag=.8, soft=2, bristles=9, h=.7)
    for Q, _, _ in borders(c, bed * 1000 + ids, .40, .10):
        if Q[-1, 0] < Q[0, 0]: Q = Q[::-1]
        d = Q[-1] - Q[0]; L = np.linalg.norm(d); m = len(Q); q = np.linspace(0, 1, m)
        if abs(d[1]) < .75 * L:                                                                                                                  # upper edge of a bed: a shadow line that thins out, broken light under it
            if r.random() < .42: c.line(Q + [0, .03], np.interp(q, [0, .4, 1], [.2, 1, .2]) * r.uniform(.05, .10), jitter(r, hexc('#66565F')[None], .01)[0], op=r.uniform(.30, .55), h=.05, dry=.4, rag=.7, step=.34, bristles=6)
            if r.random() < .55:
                a = r.uniform(0, .4); b = min(1, a + r.uniform(.35, .7)); w = (q >= a) & (q <= b)
                if w.sum() > 2: c.line(Q[w] - [0, .055], np.interp(q[w], [a, (a + b) / 2, b], [.4, 1.1, .3]) * r.uniform(.05, .085), jitter(r, pick(r, 1, ['#DCC8A4', '#CDB899', '#D3BBA0'], [2, 2, 1]), .01)[0], op=r.uniform(.5, .8), h=.9, dry=.45, rag=.7, step=.36, bristles=7)
        elif r.random() < .28 and m > 6:                                                                                                         # leaning cut: mostly only a change of tone
            a = r.integers(0, m // 2); c.line(Q[a:a + m // 2] + [.03, 0], np.linspace(.055, .02, len(Q[a:a + m // 2])), '#CDB899', op=.45, h=.9, dry=.5, rag=.7, step=.36, bristles=6)
    c.M += c.blur((t * .5 + .5) * .012 + sstep(.0, .06, f) * sstep(1.0, .95, f) * .018, .025); c.cav = np.clip(1 - .22 * sstep(.10, .0, f), 0, 1) * np.ones((n, n), F); return c, dict(lo=.20)


def gold_aged():
    """Old hammered gold: small flat facets with one tone each, bright ridges, umber patina and verdigris where water stands."""
    c = Canvas(size('gold_aged'), seed=14); r = c.r; H, k, G = carve(c, scatter(c, 120, .15), (4, 15), .012, (1.7, 1.0), pen=.5, seed=1, wander=.02); ids = tidy(c, k, .006); k = ids; a = c.noise(.75, 1, 2, 2.2)
    T = np.tanh(-(G[k] * [-.35, .85]).sum(-1) * 5.0).astype(F); v = T * .62 + a * .55; D = np.broadcast_to(hexc('#C08F3C'), (c.n, c.n, 3))
    D = mix(D, '#DBAC50', .85 * sstep(.04, .34, v)); D = mix(D, '#F2CC72', .80 * sstep(.42, .80, v)); D = mix(D, '#A06E32', .85 * sstep(-.04, -.34, v)); D = mix(D, '#7A502C', .85 * sstep(-.42, -.80, v)); D = mix(D, '#B87440', .36 * sstep(.2, .8, c.noise(.7, 3, 2)))
    wet = sstep(.34, .80, c.noise(.62, 9, 2, 1.4)) * sstep(.45, -.10, v); D = mix(D, '#8C9A66', .62 * wet)
    c.fill('#8d6231'); sd = c.use_ids(ids); wash(c, D, .10, .05, .34, .085, spread=8, op=.95, h=.4, j=(.012, .003)); form(c, D, .055, .036, .17, .046, spread=9, op=.90, inside=.88, h=.55, two=.3, j=(.013, .003)); form(c, D, .07, .040, .13, .028, spread=13, op=.60, inside=.8, h=.7, j=(.016, .003))
    con = H - c.blur(H, .02)
    for P, _, _ in borders(c, ids, .10, .02):
        if len(P) < 3: continue
        mid = P[len(P) // 2]; h = float(c.at(con, *mid)); d = P[-1] - P[0]; flat_ = abs(d[0]) > abs(d[1]) * .8; t = np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, 1], [.3, 1, .9, .2]); g = float(c.at(wet, *mid))
        if h > .0006 and r.random() < (.20 if flat_ else .03): c.line(P + [-.002, -.004], t * r.uniform(.010, .020), jitter(r, pick(r, 1, ['#FBE3A2', '#F6D27A', '#FFF0C0'], [3, 3, 1]), .012)[0], op=r.uniform(.55, .92) * (1 - .6 * g), h=.95, dry=.35, rag=.6, step=.10, bristles=4)
        elif h < -.0006 and r.random() < .10: c.line(P, t * r.uniform(.012, .024), jitter(r, pick(r, 1, ['#6A4530', '#7A4E2B', '#5E4640'], [2, 2, 1]), .012)[0], op=r.uniform(.40, .75), h=.1, dry=.3, rag=.6, step=.10, bristles=5)
    growth(c, wet, '#6E6B45', '#71A08A', '#9CC0A4', L=(.10, .20), W=(.050, .095), ang=12, spread=22, soft=7, thin=.62, body=.6)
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
    c = Canvas(size('bark'), seed=41); r = c.r; k = 13; ph = c.x / c.size * k + 1.0 * c.noise(1.5, 1, 1, .30) + .22 * c.noise(.6, 2, 1, .35); f = np.abs((ph % 1) * 2 - 1); brk = c.noise(.46, 3, 2, .55); H = (sstep(.05, .75, f) * (.70 + .30 * brk)) * .055; rib = np.floor(ph).astype(int) % k
    D = jitter(r, pick(r, k, ['#73594A', '#7F6552', '#69514A', '#7A6258'], [3, 2, 2, 1.5]), .012)[rib]; D = mix(D, '#927459', .50 * sstep(.0, .8, c.noise(.8, 4, 2, .4))); D = mix(D, '#5A4648', .55 * sstep(.0, .8, c.noise(.7, 5, 2, .4))); D = mix(D, '#7D6B78', .40 * sstep(.2, .9, c.noise(.9, 6, 2, .5)))
    D, ang, ao = relief(c, H, D, '#A2866B', '#5C4843', '#503F48', .50, .38, .58, ao=.03, up=(-.9, .3)); b = c.blur(ph, .05); g = np.degrees(np.arctan2(1.0, -np.gradient(b, 1 / c.ppm, axis=0) / np.maximum(np.gradient(b, 1 / c.ppm, axis=1), 2.0))).astype(F); g = np.clip(g, 62, 118); c.fill('#46363A')
    wash(c, D, .07, .13, .46, .080, ang=g, spread=4, op=.94, h=.4); form(c, D, .052, .11, .32, .042, ang=g, spread=6, op=.82, inside=0, h=.6)
    v = sstep(.22, .62, c.noise(.85, 18, 2, .55)) * sstep(.12, .50, f); growth(c, v, '#56513F', '#7F8460', '#A3A681', L=(.09, .19), W=(.045, .085), ang=g, spread=20, body=.62, soft=6, thin=.72)          # lichen on the ribs
    x, y = c.spots(.05, .16); q = c.at(f, x, y); m = q < .16; strokes(c, x[m], y[m], c.at(g, x, y)[m], (.16, .50), (.014, .034), ['#493a42', '#504043', '#48404f'], [2, 2, 1.2], (.40, .70), 4, j=(.014, .004), bristles=4, h=.05)
    m = (q > .80) & (r.random(len(q)) < .42); strokes(c, x[m] - .008, y[m], c.at(g, x, y)[m], (.10, .34), (.011, .026), ['#A98D70', '#9C8066', '#B0967C', '#A0887E'], [2, 2, 1, 1], (.40, .70), 4, j=(.018, .004), bristles=4, h=.9)
    c.M += H * .36; c.cav = .35 + .65 * sstep(.02, .42, f); return c, dict(lo=.18)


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
