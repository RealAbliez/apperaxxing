"""Shared painting habits: how stones, planks and tiles get their light, joints, edges, cracks and chips."""
import json, math, os
import numpy as np
from engine import Canvas, Cells, F, hexc, jitter, mix, shade, sstep

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PATTERNS = json.load(open(os.path.join(ROOT, 'blender', 'lib', 'patterns.json')))

def size(name): return PATTERNS[name]['size']
def cells(name): return PATTERNS[name]['cells']

def pick(r, n, colours, weights):
    """n random colours from a weighted palette."""
    w = np.asarray(weights, float); return np.stack([hexc(c) for c in colours])[r.choice(len(colours), n, p=w / w.sum())]

def wash(c, D, dx, dy, L, W, ang=0, spread=20, op=0.5, j=(0.018, 0.005), **k):
    """Big loose strokes that take their colour from design D and ignore the joints."""
    x, y = c.spots(dx, dy); n = len(x); r = c.r; a = c.at(ang, x, y) if np.ndim(ang) else ang
    return c.paint(x, y, a + r.normal(0, spread, n), L * r.uniform(.7, 1.35, n), W * r.uniform(.7, 1.35, n), jitter(r, c.at(D, x, y), *j), op=op, bend=r.uniform(-.12, .12, n), **k)

def form(c, D, dx, dy, L, W, ang=0, spread=12, op=0.8, j=(0.016, 0.0045), inside=0.8, two=0.5, hatch=None, **k):
    """Medium strokes that model each cell. `hatch` = angles to choose from per stroke, as with a flat brush. `inside` = share of strokes clipped to their own cell. `two` = how far the second brush colour reads ahead."""
    x, y = c.spots(dx, dy); n = len(x); r = c.r; a = (c.at(ang, x, y) if np.ndim(ang) else ang) + r.normal(0, spread, n); a = a + 180 * (r.random(n) < .5) + (0 if hatch is None else r.choice(hatch, n))
    W_ = W * r.uniform(.65, 1.4, n); q = np.radians(a); x2, y2 = x - np.sin(q) * W_ * two, y + np.cos(q) * W_ * two; c1 = jitter(r, c.at(D, x, y), *j); c2 = mix(c1, c.at(D, x2, y2), 0.5)
    k.setdefault('dry', r.uniform(.15, .6, n))
    cl = np.where(r.random(n) < inside, c.at(c.ids, x, y), -1); return c.paint(x, y, a, L * r.uniform(.65, 1.4, n), W_, c1, c2, op=op, bend=r.uniform(-.10, .10, n), clip=cl, **k)

def edges(c, t, side, col, W=(0.012, 0.022), inset=0.012, count=(1, 3), cover=(0.18, 0.55), op=(0.45, 0.9), dry=(0.3, 0.7), j=(0.02, 0.004), keep=None, spread=1.5, clip=True, h=0.6):
    """Broken strokes just inside one side of every cell. side: 'top' (v high), 'bottom', 'left', 'right'. Never a full outline."""
    r = c.r; P = [[] for _ in range(6)]; ids = []
    for i, (x, y, w, hh) in enumerate(t.C):
        if keep is not None and not keep[i]: continue
        Ls = w if side in ('top', 'bottom') else hh
        for _ in range(r.integers(count[0], count[1] + 1)):
            f = r.uniform(*cover); s = r.uniform(f / 2 * .8, 1 - f / 2 * .8); wd = r.uniform(*W); d = inset + wd / 2 + abs(r.normal(0, .003)); flip = 180 * (r.random() < .5)
            q = {'top': (x + s * w, y + hh - d, 0), 'bottom': (x + s * w, y + d, 0), 'left': (x + d, y + s * hh, 90), 'right': (x + w - d, y + s * hh, 90)}[side]
            for l, v in zip(P, (q[0], q[1], q[2] + r.normal(0, spread) + flip, f * Ls, wd, r.uniform(*op))): l.append(v)
            ids.append(i)
    if not ids: return c
    n = len(ids); X, Y, A, L, W_, O = (np.array(p) for p in P); C = hexc(col); C = C[np.array(ids)] if C.ndim == 2 else np.broadcast_to(C, (n, 3))
    return c.paint(X % c.size, Y % c.size, A, L, W_, jitter(r, C, *j), op=O, dry=r.uniform(*dry, n), rag=.6, h=h, bristles=4, clip=np.array(ids) if clip else None, bend=r.uniform(-.02, .02, n), streak=.02, clipsoft=1.0)

def joints(c, t, col, W=(0.012, 0.030), op=(0.35, 0.9), miss=0.18, L=(0.12, 0.45), j=(0.02, 0.006), h=0.05):
    """Dark, saturated strokes along the borders between cells: uneven, sometimes missing."""
    r = c.r; P = []
    for x, y, w, hh in t.C:
        for x0, y0, dx, dy, Ls in ((x, y, 1, 0, w), (x, y, 0, 1, hh)):
            s = r.uniform(0, .1)
            while s < Ls:
                l = min(r.uniform(*L), Ls - s + .01)
                if r.random() > miss: P.append((x0 + dx * (s + l / 2), y0 + dy * (s + l / 2), 90 * dy + r.normal(0, 1.2), l * 1.04, r.uniform(*W), r.uniform(*op)))
                s += l * .92
    P = np.array(P); n = len(P); C = hexc(col); C = C[r.integers(0, len(C), n)] if C.ndim == 2 else np.broadcast_to(C, (n, 3))
    return c.paint(P[:, 0] % c.size, P[:, 1] % c.size, P[:, 2], P[:, 3], P[:, 4], jitter(r, C, *j), op=P[:, 5], dry=.25, rag=.5, h=h, bristles=4, streak=.012)

def crack_path(r, x, y, ang, length, step=0.05, turn=22):
    """A nervous, mostly straight line with a few kinks."""
    P = [(x, y)]; a = ang; d = 0
    while d < length:
        s = step * r.uniform(.6, 1.6); a = ang + (a - ang) * .5 + r.normal(0, turn) + (r.choice([-1, 1]) * 35 if r.random() < .14 else 0)
        P.append((P[-1][0] + math.cos(math.radians(a)) * s, P[-1][1] + math.sin(math.radians(a)) * s)); d += s
    return np.array(P)

def planes(c, t, D, light, dark, k=.22, soft=.035, count=2, per=1.0):
    """Dressed stone is cut in broad flat planes: straight borders through every stone, one side a little lighter, the other a little darker."""
    r = c.r; s = c.size
    for i in range(count):
        a = np.radians(r.choice([28, -32, 58, -64, 12], t.n) + r.normal(0, 7, t.n)); o = r.uniform(-.24, .24, t.n) * np.minimum(t.C[:, 2], t.C[:, 3]); on = (r.random(t.n) < per) * k * r.uniform(.5, 1., t.n)
        px = (c.x - (t.C[:, 0] + t.C[:, 2] / 2)[t.id] + s / 2) % s - s / 2; py = (c.y - (t.C[:, 1] + t.C[:, 3] / 2)[t.id] + s / 2) % s - s / 2
        q = py * np.cos(a)[t.id] - px * np.sin(a)[t.id] - o[t.id] + c.noise(.35, 60 + i) * .02; D = mix(D, light, on[t.id] * sstep(-soft, soft, q)); D = mix(D, dark, .7 * on[t.id] * sstep(soft, -soft, q))
    return D

def pits(c, t, per, dark, light):
    """A few chips in dressed stone: a dark dab with a light lower lip. per = share of stones that have one."""
    r = c.r; i = np.flatnonzero(r.random(t.n) < per); n = len(i); x = t.C[i, 0] + t.C[i, 2] * r.uniform(.15, .85, n); y = t.C[i, 1] + t.C[i, 3] * r.uniform(.2, .85, n); a = r.normal(8, 20, n); L = r.uniform(.035, .085, n); W = L * r.uniform(.35, .55, n)
    c.paint(x % c.size, (y - W * .6) % c.size, a, L * 1.1, W * .6, jitter(r, np.broadcast_to(hexc(light), (n, 3)), .01), op=.7, dry=.3, rag=.5, bristles=4, clip=i, h=.8, streak=.008); return c.paint(x % c.size, y % c.size, a, L, W, jitter(r, np.broadcast_to(hexc(dark), (n, 3)), .01), op=.62, dry=.2, rag=.5, bristles=5, clip=i, h=.1, streak=.008)

def cracks(c, starts, dark, light, W=0.010, length=(0.25, 0.7), depth=0.0035, op=0.75, fork=0.4, **path):
    """Cracks with a light lower lip; also cut into the sculpted height and the cavity map."""
    r = c.r; mask = np.zeros((c.n, c.n), F); import cv2
    for x, y, a in starts:
        L = r.uniform(*length); paths = [crack_path(r, x, y, a, L, **path)]
        if r.random() < fork: q = paths[0][len(paths[0]) // 2]; paths.append(crack_path(r, q[0], q[1], a + r.choice([-1, 1]) * r.uniform(30, 60), L * .45, **path))
        for i, P in enumerate(paths):
            w = W * (1.0 if i == 0 else .7) * np.interp(np.linspace(0, 1, len(P)), [0, .25, 1], [.6, 1.2, .3]); c.line(P + [W * .3, -W * .9], w * .8, jitter(r, hexc(light)[None], .02)[0], op=op * .5, h=.6); c.line(P, w, jitter(r, hexc(dark)[None], .015)[0], op=op, h=.0)
            q = (P * c.ppm).astype(np.float32)
            for ox in (-c.n, 0, c.n):
                for oy in (-c.n, 0, c.n): cv2.polylines(mask, [np.round((q + [ox, oy]) * 8).astype(np.int32)], False, 1.0, max(1, int(round(W * c.ppm * .9))), cv2.LINE_AA, 3)
    m = c.blur(mask, .005); c.M -= m * depth; c.cav *= 1 - .75 * np.clip(m, 0, 1); return c

def rifts(c, angles, dark, light, W=.10, length=(1.6, 2.6), op=.55):
    """Long splits in natural rock: broad and torn, a dark side and a lit side, never forked like a twig."""
    r = c.r; s = c.size
    for a in angles:
        P = crack_path(r, r.uniform(0, s), r.uniform(0, s), a, r.uniform(*length), step=.42, turn=17); w = np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], [.5, 1.2, .15]) * r.uniform(.8, 1.2, len(P)) * W
        c.line(P + [W * .9, -W * .3], w * .9, light, op=op * .7, h=.7, dry=.4, rag=.7, step=.5, bristles=7); c.line(P, w, dark, op=op, h=.05, dry=.25, rag=.6, step=.5, bristles=7)
    return c

def number(c, t):
    """Write a number per cell into the data map. The shader uses it to give every stone in every repeat its own tone, warmth and tilt.
    0 = no cell, else 1 + number (0..62) + 63 * (cell began in the tile to the left) + 126 * (cell began in the tile below)."""
    C = np.asarray(t.C, F); i = np.maximum(t.id, 0); s = c.size; fl = []
    for k, p in ((0, c.x), (1, c.y)):
        m = (C[:, k] + C[:, k + 2] / 2)[i]; fl.append(np.floor((m + (p - m + s / 2) % s - s / 2) / s) == 1)
    num = np.random.default_rng(c.seed).permutation(len(C)) % 63; c.code = np.where(t.id >= 0, 1 + num[i] + 63 * fl[0] + 126 * fl[1], 0).astype(np.uint8); return c

def pillow(t, edge=0.035, depth=0.02, rnd=0.35, power=1.0):
    """Sculpted height of rounded stones: metres. Each stone sits a little higher or lower than its neighbours."""
    q = np.clip((t.sd + .006) / edge, 0, 1); q = np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)) ** power; return q * depth * (1 + (t.r.uniform(-1, 1, t.n).astype(F) * rnd)[t.id] * (t.sd > 0))


# ------------------------------------------------------------------ organic surfaces
def relief(c, H, D, light, dark, crev, kl=0.5, kd=0.5, kc=0.7, scale=1.0, ao=0.06, up=(-0.45, 0.9)):
    """Turn a sculpted height (metres) into painted light and shade plus a stroke direction that follows the form."""
    d = 2 / c.ppm; gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / d * scale; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / d * scale
    l = -(gx * up[0] + gy * up[1]); l = l / np.sqrt(1 + gx * gx + gy * gy); a = np.clip((c.blur(H, ao) - H) / ao * 2.2 * scale, 0, 1)
    D = mix(D, light, np.clip(l * 1.4, 0, 1) * kl); D = mix(D, dark, np.clip(-l * 1.4, 0, 1) * kd); D = mix(D, crev, a * kc)
    return D, np.degrees(np.arctan2(c.blur(gy, .02), c.blur(gx, .02))) + 90, a

def worley(c, pts, stretch=(1, 1)):
    """Distance to the nearest and second nearest wrapped point, and the id of the nearest. pts (N,2) in metres."""
    from scipy.spatial import cKDTree
    s = c.size; p = np.vstack([pts + [i * s, j * s] for i in (-1, 0, 1) for j in (-1, 0, 1)]) / stretch; t = cKDTree(p); d, i = t.query(np.stack([c.x.ravel(), c.y.ravel()], 1) / stretch, k=2)
    return d[:, 0].reshape(c.n, c.n).astype(F), d[:, 1].reshape(c.n, c.n).astype(F), (i[:, 0] % len(pts)).reshape(c.n, c.n)

def scatter(c, n, sep):
    """n random wrapped points that keep `sep` metres apart (best effort)."""
    P = []; s = c.size
    for _ in range(n * 40):
        q = c.r.uniform(0, s, 2)
        if all(np.hypot(*(np.minimum(np.abs(q - p), s - np.abs(q - p)))) > sep for p in P): P.append(q)
        if len(P) >= n: break
    return np.array(P)

def dabs(c, D, sp, L, W, ang, spread=25, op=0.85, j=(0.02, 0.005), clip=None, where=None, **k):
    """Short free dabs coloured by design D, optionally only where a mask is above 0.5."""
    x, y = c.spots(sp); r = c.r
    if where is not None: m = c.at(where, x, y) > r.uniform(.25, .75, len(x)); x, y = x[m], y[m]
    n = len(x)
    if not n: return c
    a = (c.at(ang, x, y) if np.ndim(ang) else ang) + r.normal(0, spread, n); k.setdefault('dry', r.uniform(.1, .5, n)); C = c.at(D, x, y) if np.ndim(D) == 3 else np.broadcast_to(hexc(D), (n, 3))
    return c.paint(x, y, a, L * r.uniform(.6, 1.4, n), W * r.uniform(.6, 1.4, n), jitter(r, C, *j), op=op, clip=c.at(c.ids, x, y) if clip == 'cell' else None, bend=r.uniform(-.15, .15, n), **k)

def growth(c, w, dark, mid, light, L=(.08, .19), W=(.035, .070), ang=90, spread=26, clip=None, body=.72, top=.30, h=.75, soft=2.6, thin=1.0):
    """Moss, lichen, verdigris, rust: something that creeps over a surface. A dark lower rim, dabs that melt into each other, a few light ones on top.
    w = mask 0..1 in the painting. Mix the design with `mid` under the same mask first, so the strokes below already carry the colour."""
    r = c.r; sp = (W[0] + W[1]) / 2
    def lay(mask, col, sx, scale, op, hh, dl):
        x, y = c.spots(sx, sx * .85); m = c.at(mask, x, y) > r.uniform(.30, .75, len(x)); n = int(m.sum())
        if not n: return
        x, y = x[m], y[m]; a = (c.at(ang, x, y) if np.ndim(ang) else ang) + r.normal(0, spread, n)
        c.paint(x, y, a, r.uniform(*L, n) * scale, r.uniform(*W, n) * scale, jitter(r, mix(c.at(c.rgb, x, y), col, r.uniform(dl, 1., n)), .012, .004), op=r.uniform(*op, n) * thin, dry=r.uniform(.2, .5, n), rag=.6, soft=soft, h=hh, bristles=7, clip=c.at(c.ids, x, y) if clip == 'cell' else None, bend=r.uniform(-.15, .15, n))
    lay(np.clip(c.warp(w, 0, sp * .9) - w * .8, 0, 1) * 1.6, dark, sp * .9, .9, (.35, .70), .2, .7)
    lay(w * (body + .28), mid, sp * .95, 1., (.45, .80), h, .55)
    lay(w * sstep(.45, 1., w) * (.45 + top), light, sp * 1.5, .75, (.40, .75), min(1., h + .2), .45); return c

def splits(c, t, dark, light, count=(0, 2), length=(.25, .8), W=.009, depth=.006, op=.8):
    """Long cracks that follow the grain (along U), as dry timber has them."""
    r = c.r; import cv2; mask = np.zeros((c.n, c.n), F)
    for x, y, w, h in t.C:
        for _ in range(r.integers(count[0], count[1] + 1)):
            L = min(r.uniform(*length), w * .8); k = max(5, int(L / .05)); x0, y0 = x + r.uniform(.04, .96) * max(w - L, .01), y + h * r.uniform(.22, .78); q = np.linspace(0, 1, k)
            P = np.stack([x0 + q * L, y0 + np.cumsum(r.normal(0, .0022, k)) + q * L * r.normal(0, .02)], 1); ww = W * np.interp(q, [0, .3, .6, 1], [.25, 1.2, .9, .2]); c.line(P + [0, -W * .85], ww * .8, light, op=op * .45, h=.8); c.line(P, ww, dark, op=op, h=0.)
            z = (P * c.ppm).astype(np.float32)
            for ox in (-c.n, 0, c.n):
                for oy in (-c.n, 0, c.n): cv2.polylines(mask, [np.round((z + [ox, oy]) * 8).astype(np.int32)], False, 1., max(1, int(round(W * c.ppm * .9))), cv2.LINE_AA, 3)
    m = c.blur(mask, .004); c.M -= m * depth; c.cav *= 1 - .75 * np.clip(m, 0, 1); return c

def pebbles(c, n, stretch=1.2, gap=.012, round_=.018, drop=.14, seed=3):
    """Irregular rounded stones that fill the tile without rows: relaxed random points, exact distance to the border, soft corners. Returns Cells."""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(c.seed * 17 + seed); s = c.size; st = np.array([stretch, 1.0]); ny = int(round(math.sqrt(n * stretch))); nx = int(round(n / ny)); X, Y = np.meshgrid(np.arange(nx), np.arange(ny)); P = np.stack([(X + .5 * (Y % 2) + r.uniform(-.34, .34, X.shape)) * s / nx, (Y + r.uniform(-.30, .30, X.shape)) * s / ny], -1).reshape(-1, 2) % s; P = P[r.random(len(P)) > drop]
    tree = lambda P: cKDTree(np.vstack([P + [i * s, j * s] for i in (-1, 0, 1) for j in (-1, 0, 1)]) / st); g = (np.arange(200) + .5) * s / 200; G = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    for _ in range(3):                                                                        # move every stone towards the middle of its own ground
        i = tree(P).query(G / st)[1] % len(P); d = (G - P[i] + s / 2) % s - s / 2; m = np.maximum(np.bincount(i, minlength=len(P)), 1); P = (P + .7 * np.stack([np.bincount(i, d[:, k], len(P)) / m for k in (0, 1)], 1)) % s
    k = len(P); wx, wy = c.noise(.22, 71, 2) * .020, c.noise(.22, 72, 2) * .020; Q = np.stack([(c.x + wx).ravel(), (c.y + wy).ravel()], 1) / st; T = tree(P); d, i = T.query(Q, k=6); A = T.data; e = np.zeros(len(Q))
    for j in range(1, 6): b = (d[:, j] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(A[i[:, j]] - A[i[:, 0]], axis=1) + 1e-9); e += np.exp(-b / round_)
    t = Cells(); t.sd = (-round_ * np.log(e)).reshape(c.n, c.n).astype(F) - gap; t.id = (i[:, 0] % k).reshape(c.n, c.n).astype(np.int32); area = np.bincount(t.id.ravel(), minlength=k) / c.ppm ** 2; h = np.sqrt(area / stretch); w = area / h
    t.C = np.stack([P[:, 0] - w / 2, P[:, 1] - h / 2, w, h], 1).astype(F); t.n, t.r = k, r; q = (np.stack([c.x, c.y], -1) - P[t.id] + s / 2) % s - s / 2; t.a, t.b = (q[..., 0] / w[t.id] + .5).astype(F), (q[..., 1] / h[t.id] + .5).astype(F); c.use(t); return t

def poly(c, *polys, holes=()):
    """Mask of polygons given in metres."""
    import cv2
    m = np.zeros((c.n, c.n), np.uint8)
    for p in polys: cv2.fillPoly(m, [np.round(np.asarray(p) * c.ppm * 16).astype(np.int32)], 1, cv2.LINE_8, 4)
    for p in holes: cv2.fillPoly(m, [np.round(np.asarray(p) * c.ppm * 16).astype(np.int32)], 0, cv2.LINE_8, 4)
    return m.astype(bool)

def dist(c, m):
    """Signed distance (m) to a mask outline, + inside."""
    import cv2
    a = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5); b = cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5); return ((a - b) / c.ppm).astype(F)
