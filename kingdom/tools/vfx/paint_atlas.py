"""Paints the small effect atlas: 4 x 4 cells of 256 px. R = painted value, G = coverage, B = how long a spot lasts while the puff dissolves.
Row 0-1: eight smoke dabs. Row 2: halo, halo, splash ring, broken ring. Row 3: spark, drop, bubble, mote.
    /opt/kingdom/venv/bin/python tools/vfx/paint_atlas.py && node tools/atmosphere/encode.mjs .build/vfx/atlas.png public/assets/vfx/atlas.ktx2 --mode uastc --linear --rdo 1.0
"""
import sys, pathlib
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'paint'))
from engine import Canvas, sstep

N = 512
def cell(seed): c = Canvas(2.0, seed=seed, n=N); c.fill([0.5, 0, 0]); return c
def rgb(v, k, b): v = np.asarray(v, np.float32); return np.stack([np.clip(v, 0, 1), np.broadcast_to(k, v.shape), np.clip(np.broadcast_to(b, v.shape), 0, 1)], -1).astype(np.float32)
def done(c, blur=0.0):
    a = c.rgb.copy(); r = np.hypot(c.x - 1, c.y - 1); a[..., 1] *= 1 - sstep(0.86, 0.97, r); a[..., 2] *= 1 - sstep(0.88, 0.99, r)
    if blur: a = cv2.GaussianBlur(a, (0, 0), blur * N / 2)
    return cv2.resize(a, (256, 256), interpolation=cv2.INTER_AREA)

def smoke(seed, tall=1.0, wisp=0.5):
    """A clump of rolling lobes. Every stroke runs around its lobe and is lighter towards the upper left."""
    c = cell(seed); r = c.r; k = r.integers(4, 6); a = np.arange(k) * 6.283 / k + r.uniform(0, 6.28); d = r.uniform(0.26, 0.44, k)
    L = np.stack([1 + np.cos(a) * d, 1 + np.sin(a) * d * tall, r.uniform(0.26, 0.40, k)], 1); L = np.vstack([L[L[:, 1] > 1], [[1, .98, 0.46]], L[L[:, 1] <= 1]]); m = len(L)
    def lay(n, grow, Ln, W, op, dry, pick, per=1.0):
        for i in range(m):      # lobe after lobe, the lower ones overlap the upper ones
            n_ = int(n * (L[i, 2] / 0.35) ** 2 * per); q = np.sqrt(r.random(n_)) * grow; o = np.argsort(-q); q = q[o]; t = r.uniform(0, 6.283, n_); x = L[i, 0] + np.cos(t) * q * L[i, 2]; y = L[i, 1] + np.sin(t) * q * L[i, 2]
            nx, ny = np.cos(t) * q, np.sin(t) * q; form = 0.44 + 0.46 * (nx * -0.42 + ny * 0.88); v = form * 0.7 + 0.3 * np.round(form * 3.5) / 3.5 + r.normal(0, 0.035, n_) + (y - 1) * 0.16
            R = np.hypot(x - 1, y - 1); last = 1.08 - R * 1.02 + r.normal(0, 0.09, n_)
            c.paint(x, y, np.degrees(t) + 90 + r.normal(0, 12, n_), r.uniform(*Ln, n_), r.uniform(*W, n_), rgb(v, pick, last), op=op, dry=dry, rag=0.8, bristles=9, bend=0.22 * np.minimum(q, 1), soft=3.0)
    lay(7, 1.22, (0.34, 0.66), (0.06, 0.16), 0.32 * wisp + 0.1, 0.75, 0.75)      # dry wisps first, outside
    lay(26, 0.95, (0.26, 0.56), (0.13, 0.26), 0.78, 0.35, 1.0)
    lay(9, 0.95, (0.18, 0.40), (0.06, 0.13), 0.55, 0.5, 1.0)
    a = done(c, 0.0035); soft = cv2.GaussianBlur(a, (0, 0), 7); a[..., 1] = a[..., 1] * 0.55 + a[..., 1] * soft[..., 1] * 0.55; a[..., 0] = a[..., 0] * 0.72 + soft[..., 0] * 0.28; return a

def halo(seed):
    """Light in the air: rings of short curved strokes that grow fainter outwards."""
    c = cell(seed); r = c.r; R = np.hypot(c.x - 1, c.y - 1); g = lambda q: np.exp(-(q * 2.35) ** 1.35)
    c.rgb[..., 0] = g(R); c.rgb[..., 1] = 1; c.rgb[..., 2] = 0
    for n, W, L, op, j in ((150, (.10, .20), (.28, .60), .60, .10), (170, (.04, .09), (.18, .42), .50, .16)):
        q = np.sqrt(r.random(n)) * 0.92; t = r.uniform(0, 6.283, n); v = g(q) * (1 + r.normal(0, j * 1.3, n)) + r.normal(0, 0.012, n)
        c.paint(1 + np.cos(t) * q, 1 + np.sin(t) * q, np.degrees(t) + 90 + r.normal(0, 14, n), r.uniform(*L, n) * (0.45 + q), r.uniform(*W, n), rgb(v, 1.0, 0.0), op=op, dry=0.5, rag=0.7, bend=0.3 * np.minimum(1, q * 2), soft=3)
    a = done(c, 0.006); y, x = np.mgrid[0:256, 0:256] / 127.5 - 1; a[..., 0] *= 1 - sstep(0.55, 0.97, np.hypot(x, y)); return a

def ring(seed, gaps):
    c = cell(seed); r = c.r
    for q, W, op, n in ((0.74, 0.085, .85, 26), (0.66, 0.05, .55, 20), (0.42, 0.05, .40, 12)):
        t = np.arange(n) * 6.283 / n + r.normal(0, .06, n); keep = r.random(n) > gaps; t = t[keep]; m = len(t)
        c.paint(1 + np.cos(t) * q, 1 + np.sin(t) * q, np.degrees(t) + 90 + r.normal(0, 5, m), q * r.uniform(.28, .5, m), W * r.uniform(.6, 1.2, m), rgb(0.55 + 0.4 * np.sin(t) + r.normal(0, .06, m), 1.0, r.uniform(.3, 1, m)), op=op, dry=.4, rag=.6, soft=1.6)
    return done(c, 0.002)

def small(kind, seed):
    c = cell(seed); r = c.r; R = np.hypot(c.x - 1, c.y - 1)
    if kind == 'spark':      # bright head on the right, dry tail to the left
        for W, op, v, L in ((0.34, .35, .5, 1.5), (0.20, .8, .75, 1.35), (0.09, .95, 1., 1.0)): c.paint([1.08], [1.0], [180.0], [L], [W], rgb([v], 1.0, 1.0), op=op, dry=.55, rag=.9, taper=.25, soft=4)
    if kind == 'drop':       # tail up (v = 1), belly down
        q = np.clip((c.y - 0.2) / 1.6, 0, 1); w = 0.30 * np.sqrt(np.clip(q * 4, 0, 1)) * (1 - q) ** 1.25 + 0.012; d = np.abs(c.x - 1) / w; m = (1 - sstep(.75, 1.1, d)) * sstep(0, .03, q) * (1 - sstep(.93, 1, q))
        c.rgb[..., 0] = 0.30 + 0.5 * sstep(0.2, 0.9, (c.x - 1) / w * 0.5 + 0.5) * (1 - q); c.rgb[..., 1] = m * (0.55 + 0.45 * sstep(.35, .9, d)); c.rgb[..., 2] = 1
        c.paint([0.93], [0.52], [100.0], [0.30], [0.07], rgb([1.0], 1.0, 1.0), op=.95, soft=2)
    if kind == 'bubble':
        t = np.linspace(0, 6.283, 22)[:-1]; c.rgb[..., 1] = 0.16 * (1 - sstep(.66, .72, R)); c.rgb[..., 0] = 0.4
        c.paint(1 + np.cos(t) * .68, 1 + np.sin(t) * .68, np.degrees(t) + 90, .34, .10, rgb(0.5 + 0.35 * np.sin(t + .6), 1.0, 1.0), op=.8, dry=.3, soft=2)
        c.paint([0.72, 1.26], [1.30, 0.66], [40.0, 45.0], [0.34, .22], [0.13, .07], rgb([1.0, .8], 1.0, 1.0), op=.95, bend=-.2, soft=2)
    if kind == 'mote':
        c.rgb[..., 0] = np.exp(-(R * 3.4) ** 2); c.rgb[..., 1] = 1; c.rgb[..., 2] = 1; n = 9; t = r.uniform(0, 180, n)
        c.paint(1 + r.normal(0, .05, n), 1 + r.normal(0, .05, n), t, r.uniform(.35, .75, n), r.uniform(.12, .22, n), rgb(r.uniform(.55, 1, n), 1.0, 1.0), op=.5, dry=.4, soft=3)
        c.rgb[..., 0] *= 1 - sstep(.3, .8, R)
    return done(c, 0.0025)

cells = [smoke(11), smoke(12), smoke(13, .8), smoke(14, 1.15), smoke(15, 1.2, .9), smoke(16, .7, .9), smoke(17), smoke(18, 1.1),
         halo(21), halo(22), ring(31, .08), ring(32, .32), small('spark', 41), small('drop', 42), small('bubble', 43), small('mote', 44)]
A = np.vstack([np.hstack(cells[i * 4:i * 4 + 4]) for i in range(4)]); u = np.round(np.clip(A, 0, 1) * 255).astype(np.uint8)
out = pathlib.Path('.build/vfx'); out.mkdir(parents=True, exist_ok=True); Image.fromarray(np.dstack([u, np.full(u.shape[:2], 255, np.uint8)])).save(out / 'atlas.png')
# preview, upright: value on a dark ground, coverage on the right
p = A[::-1]; Image.fromarray(np.round(np.hstack([p[..., 0] * p[..., 1] + 0.12 * (1 - p[..., 1]), np.clip(p[..., 1] * p[..., 2] * 1.6, 0, 1)]).clip(0, 1) * 255).astype(np.uint8)).resize((1400, 700)).save(out / 'preview.png')
