#!/usr/bin/env python3
"""Cleans film frames with their neighbours.  python3 tools/clean.py IN_DIR OUT_DIR [--span 2] [--h 4.5] [--from a --to b] [--jobs 4]
IN_DIR holds the NNNN.png of ONE shot (nothing is ever mixed across a cut). For each neighbour: find how every block moved, slide the neighbour into place,
and average it in only where small patches agree. The film's noise moves evenly from frame to frame (moveNoise), so a few frames together are smooth,
while rain, lamps and edges that differ keep the frame's own pixels. Finished frames are skipped, so it can be stopped and started again."""
import argparse, os, sys; from concurrent.futures import ProcessPoolExecutor
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ[k] = '1'
import numpy as np; from PIL import Image
F = np.float32; W3 = np.array([.3, .59, .11], F); B = 16

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(F)
def box(a, r):
    """mean over (2r+1)^2, edges repeated"""
    n = 2 * r + 1; p = np.pad(a, r + 1, mode='edge').astype(np.float64); c = p.cumsum(0).cumsum(1); return ((c[n:-1, n:-1] - c[:-n - 1, n:-1] - c[n:-1, :-n - 1] + c[:-n - 1, :-n - 1]) / (n * n)).astype(F)
def shifted(a, dx, dy): return np.roll(a, (dy, dx), (0, 1)) if abs(dx) + abs(dy) else a
def cells(a, k): h, w = a.shape; return a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))

def motion(a, b):
    """per block of B px: where the content of a's block lies in b (dx, dy), sub-pixel. Coarse at quarter size, then refined."""
    qa, qb = cells(a, 4), cells(b, 4); R = 7; sh = [(x, y) for y in range(-R, R + 1) for x in range(-R, R + 1)]; k = B // 4; best = None
    ga, gb = qa - box(qa, 6) * .5, qb - box(qb, 6) * .5  # half of the slow brightness removed: haze must not lead the search
    cost = np.stack([cells(box(np.abs(ga - shifted(gb, -x, -y)), 3), k) + .02 * (x * x + y * y) ** .5 for x, y in sh]); i = cost.argmin(0); s = np.array(sh, F); mx, my = s[i, 0] * 4, s[i, 1] * 4
    fa, fb = box(a, 1), box(b, 1); H, W = a.shape; yy, xx = np.mgrid[:H, :W]
    up = lambda m: np.repeat(np.repeat(m, B, 0), B, 1)[:H, :W]
    def full(m): m = up(m); return np.pad(m, ((0, H - m.shape[0]), (0, W - m.shape[1])), mode='edge')
    ox, oy = full(mx).astype(int), full(my).astype(int); r = 3; c2 = np.empty((2 * r + 1, 2 * r + 1) + mx.shape, F)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            d = np.abs(fa - fb[np.clip(yy + oy + y, 0, H - 1), np.clip(xx + ox + x, 0, W - 1)]); c2[y + r, x + r] = cells(box(d, 6), B)[:mx.shape[0], :mx.shape[1]] + .01 * (abs(x) + abs(y))
    n = 2 * r + 1; j = c2.reshape(n * n, *mx.shape).argmin(0); jy, jx = j // n, j % n; I, J = np.mgrid[:mx.shape[0], :mx.shape[1]]
    def para(l, m, h): den = l - 2 * m + h; return np.where(den > 1e-4, np.clip(.5 * (l - h) / np.maximum(den, 1e-4), -.5, .5), 0)
    m = c2[jy, jx, I, J]; sx = np.where((jx > 0) & (jx < n - 1), para(c2[jy, np.maximum(jx - 1, 0), I, J], m, c2[jy, np.minimum(jx + 1, n - 1), I, J]), 0); sy = np.where((jy > 0) & (jy < n - 1), para(c2[np.maximum(jy - 1, 0), jx, I, J], m, c2[np.minimum(jy + 1, n - 1), jx, I, J]), 0)
    return mx + jx - r + sx, my + jy - r + sy

def grow(m, H, W):
    """block motion to pixels: nearest block in the middle, blended near the seams"""
    P = np.pad(m, 1, mode='edge'); f = lambda n, k: np.clip((np.arange(n) + .5) / B - .5, -1, k); y, x = f(H, m.shape[0] - 1 + .999), f(W, m.shape[1] - 1 + .999); y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int); s = lambda t: np.clip((t - .5) * 2 + .5, 0, 1); ty, tx = s(y - y0)[:, None], s(x - x0)[None]
    g = lambda a, b: P[np.clip(y0 + 1 + a, 0, P.shape[0] - 1)][:, np.clip(x0 + 1 + b, 0, P.shape[1] - 1)]; return ((g(0, 0) * (1 - tx) + g(0, 1) * tx) * (1 - ty) + (g(1, 0) * (1 - tx) + g(1, 1) * tx) * ty).astype(F)
def warp(c, mx, my):
    H, W, _ = c.shape; yy, xx = np.mgrid[:H, :W].astype(F); x, y = np.clip(xx + mx, 0, W - 1.001), np.clip(yy + my, 0, H - 1.001); x0, y0 = x.astype(int), y.astype(int); tx, ty = (x - x0)[..., None], (y - y0)[..., None]
    return (c[y0, x0] * (1 - tx) + c[y0, x0 + 1] * tx) * (1 - ty) + (c[y0 + 1, x0] * (1 - tx) + c[y0 + 1, x0 + 1] * tx) * ty

def clean(f, D, O, span, h, dbg=False):
    P = lambda i: f'{D}/{i:04d}.png'; A = load(P(f)); a = A @ W3; H, W = a.shape; S = A.copy(); w = np.ones((H, W), F)
    sat = box(A[..., 1] + A[..., 2] * .6 - A[..., 0] * 1.6, 3); keep = 1 - .8 * np.clip((sat - 40) / 50, 0, 1)  # the whale is made of moving points of light (the only turquoise in the film): leave its sparkle alone
    for d in [k for s in range(1, span + 1) for k in (-s, s)]:
        if not os.path.exists(P(f + d)): continue
        C = load(P(f + d)); mx, my = motion(a, C @ W3); V = warp(C, grow(mx, H, W), grow(my, H, W)); e = V - A
        p = np.maximum(np.abs(box(e @ W3, 2)), .7 * np.sqrt((np.stack([box(e[..., k], 2) for k in range(3)]) ** 2).mean(0)))  # patches must agree on average: noise does, rain and moved edges do not
        q = np.sqrt(box((e @ W3) ** 2, 1)); g = np.exp(-(p / h) ** 2 - (q / (h * 4)) ** 2) * keep; S += V * g[..., None]; w += g
    R = np.clip(S / w[..., None] + .5, 0, 255).astype(np.uint8); t = f'{O}/{f:04d}.tmp'; Image.fromarray(R).save(t, format='PNG', compress_level=3); os.replace(t, f'{O}/{f:04d}.png'); return f, float(w.mean())

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('src'); p.add_argument('out'); p.add_argument('--span', type=int, default=2); p.add_argument('--h', type=float, default=4.5); p.add_argument('--from', dest='a', type=int, default=0); p.add_argument('--to', dest='b', type=int, default=9999); p.add_argument('--jobs', type=int, default=4); o = p.parse_args()
    os.makedirs(o.out, exist_ok=True); L = sorted(int(n[:4]) for n in os.listdir(o.src) if n[:4].isdigit() and n.endswith('.png')); L = [f for f in L if o.a <= f <= o.b and not os.path.exists(f'{o.out}/{f:04d}.png')]
    with ProcessPoolExecutor(o.jobs) as ex:
        for r in [ex.submit(clean, f, o.src, o.out, o.span, o.h) for f in L]: f, m = r.result(); print(f, 'frames used %.2f' % m, flush=True)
