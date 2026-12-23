#!/usr/bin/env python3
"""
Paints the cloud atlas for the cloud sea and the drifting clouds. The engine lights it, so what the brush lays down is not colour
but FORM: every stroke carries one surface direction. R,G = direction right / up, B = openness (creases are low), A = coverage.

  /opt/kingdom/venv/bin/python tools/atmosphere/paint_puffs.py [--px 512]      -> .build/atmosphere/puffs.png
Layout (units of one cell, 8 x 4): rows 0-1: eight rolling mounds, 2 x 1 cells each. Row 2: eight round heads seen from above, 1 x 1.
Row 3: four torn wisps, 2 x 1.
"""
import argparse
import os
import sys
import time

import cv2
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools/atmosphere'))
import brush as B       # noqa: E402
import clouds as C      # noqa: E402
import paint_sky as P   # noqa: E402

U = 10.0  # one cell is 10 x 10 units


def mound(rng, kind):
    """Rolling hill of cloud, 20 wide and up to 8.5 high, base below the picture."""
    n = int(rng.integers(4, 7)); xs = np.linspace(4.2, 15.8, n) + rng.normal(0, 0.7, n); lead = rng.integers(1, n - 1); out = []
    for i, x in enumerate(xs):
        edge = 1 - (abs(x - 10) / 8.5) ** 2.2
        h = (rng.uniform(3.2, 5.0) + (2.6 if i == lead else 0) * (1 if kind % 2 == 0 else 0.4)) * max(edge, 0.35)
        w = rng.uniform(3.4, 5.6) * (0.8 + 0.3 * edge)
        out += [(a, b, c, d + rng.uniform(-1, 1.5), e) for a, b, c, d, e in C.turret(rng, x, -1.6, h + 1.6, w, rng.normal(0, 0.12), rng.uniform(0.8, 1.3), 1.0)]
    return out


def head(rng):
    """A cloud from above: one or two big masses, three or four shoulders, a few buds. Few lobes, or it turns into cauliflower."""
    a0 = rng.random() * 6.28; big = [(5 + 0.7 * np.cos(a0), 5 + 0.7 * np.sin(a0), rng.uniform(2.3, 2.7), 0.7, 1)]
    for k in range(int(rng.integers(3, 5))):
        a = a0 + 2.2 + k * rng.uniform(1.0, 1.5); r = rng.uniform(1.5, 2.3); big.append((5 + np.cos(a) * r, 5 + np.sin(a) * r, rng.uniform(1.3, 2.0), rng.uniform(-0.7, 0.1), 1))
    mid = []
    for x, y, r, z, _ in big:
        for _i in range(1 + int(rng.random() < 0.4)):
            a = rng.random() * 6.28; d = r * rng.uniform(0.55, 0.95); mid.append((x + np.cos(a) * d, y + np.sin(a) * d, r * rng.uniform(0.38, 0.55), z + rng.uniform(0.2, 0.5) * r, 2))
    return big + mid


def paint_cell(rng, st, balls, w, h, px, round_=False):
    """One cloud on its own canvas: big strokes for the masses, small ones only where the form turns."""
    ppd = 26.0
    R = C.Relief(balls, ppd, h, 0.0, 0.0, w, k=3.5, warp=0.42, seed=int(rng.integers(1e6)), bumps=((2.2, 0.45), (0.9, 0.10)) if round_ else ((2.0, 0.50), (0.9, 0.20)))
    big = 0.66 if round_ else 0.50   # how much the large form rules over the small one
    N = R.big * big + R.n * (1 - big); N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-4)
    open_ = np.clip(0.80 - R.dip * 0.55 + 0.10 * R.n[..., 1], 0.0, 1.0)
    col = np.stack([N[..., 0] * 0.5 + 0.5, N[..., 1] * 0.5 + 0.5, open_], -1).astype(np.float32)
    ang = P.direction(R.n[..., 0], R.n[..., 1], np.hypot(R.n[..., 0], R.n[..., 1]) ** 1.5 * R.cov, 12, 0.26 * ppd)
    # contrast of the light we expect decides where small strokes go
    probe = np.clip(N @ np.array([-0.6, 0.62, 0.35], np.float32), 0, 1) * open_ * R.cov
    g = cv2.GaussianBlur(probe.astype(np.float32), (0, 0), 0.09 * ppd); busy = cv2.GaussianBlur(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) * ppd / 14.0, (0, 0), 0.10 * ppd)
    d = P.Design(col, R.cov, ang, ppd, h, 0.0, probe * 1.5 + R.h * 0.15); d.busy = busy; d.lit = probe
    H, W = int(h / U * px), int(w / U * px); cv = np.zeros((H, W, 5), np.float32)
    crisp = np.clip((cv2.GaussianBlur(R.cov, (0, 0), 0.05 * ppd) - 0.30) * 2.5, 0, 1); wide = cv2.GaussianBlur(R.cov, (0, 0), 0.45 * ppd)
    lose = np.clip(C.field(rng, *R.cov.shape, 4 * ppd, 2) * 1.4 + 0.10 - probe * 0.9, 0, 1)
    mask = cv2.resize(crisp * (1 - lose) + np.clip((wide - 0.2) * 1.4, 0, 1) * lose, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
    for L, Wd, gap, op, kind, where in [(3.4, 1.45, 0.5, 1.0, 'flat', None), (2.1, 0.80, 0.6, 0.95, 'flat', None), (1.25, 0.46, 0.7, 0.93, 'dab', (0.03, 0.15)), (0.75, 0.25, 0.8, 0.9, 'dab', (0.16, 0.45))]:
        p = P.grid(rng, Wd * gap, 0, w, 0, h); x, y = p[:, 0], p[:, 1]; i, j = d.idx(x, y); keep = d.a[i, j] > 0.5
        if where: keep &= rng.random(len(x)) < B.smooth(where[0], where[1], busy[i, j])
        x, y, i, j = x[keep], y[keep], i[keep], j[keep]; n = len(x)
        if not n: continue
        c = d.colour(x, y, Wd) + np.concatenate([rng.normal(0, 0.030, (n, 2)), rng.normal(0, 0.045, (n, 1))], 1)
        S = B.strokes(x, h - y, ang[i, j] + rng.normal(0, 11, n), L * rng.uniform(0.65, 1.3, n), Wd * rng.uniform(0.7, 1.25, n), np.clip(c, 0, 1), op * rng.uniform(0.85, 1, n), kind, bend=rng.normal(0, 0.45, n), streak=0.022, rng=rng)
        S = S[np.argsort(d.rank[i, j] + rng.normal(0, 0.3, n))]; free = rng.random(n) < (0.12 if Wd < 0.6 else 0.0)
        B.paint_tile(cv, S[~free].astype(np.float32), st, w, mask, False)
        if free.any(): B.paint_tile(cv, S[free].astype(np.float32), st, w, B.NO_MASK, False)
    return cv


def wisp(rng, st, px):
    """Torn vapour: long dry sweeps that thin out towards the ends."""
    w, h = 2 * U, U; cv = np.zeros((int(h / U * px), int(w / U * px), 5), np.float32); base = rng.uniform(-8, 8); n = 90
    t = rng.normal(0, 0.42, n); x = 10 + t * 8; curve = 1.4 * np.sin(t * 1.7 + rng.random() * 6); y = 5 + curve + rng.normal(0, 0.95, n) * np.clip(1.1 - np.abs(t), 0.2, 1)
    ang = base + np.degrees(np.arctan(1.4 * 1.7 / 8 * np.cos(t * 1.7))) + rng.normal(0, 8, n)
    up = np.clip((y - 5 - curve) / 1.6, -1, 1); c = np.stack([0.5 + rng.normal(0, 0.10, n), 0.60 + 0.24 * up, np.clip(0.78 + 0.1 * up + rng.normal(0, 0.06, n), 0, 1)], 1)
    L = rng.uniform(2.5, 7.5, n) * np.clip(1.15 - np.abs(t), 0.35, 1); W = rng.uniform(0.35, 1.3, n)
    for k, op in (('soft', 0.55), ('dry', 0.85)):
        m = rng.random(n) < (0.55 if k == 'soft' else 0.8)
        B.paint_tile(cv, B.strokes(x[m], h - y[m], ang[m], L[m], W[m] * (1.5 if k == 'soft' else 1.0), np.clip(c[m], 0, 1), op, k, bend=rng.normal(0, 0.8, m.sum()), streak=0.02, rng=rng).astype(np.float32), st, w, B.NO_MASK, False)
    return cv


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--px', type=int, default=512); ap.add_argument('--seed', type=int, default=4); a = ap.parse_args(); t0 = time.time()
    st = B.make_stamps(); rng = np.random.default_rng(a.seed); px = a.px; atlas = np.zeros((4 * px, 8 * px, 5), np.float32)
    for i in range(8): atlas[(i // 4) * px:(i // 4 + 1) * px, (i % 4) * 2 * px:(i % 4 + 1) * 2 * px] = paint_cell(rng, st, mound(rng, i), 2 * U, U, px)
    print(f'mounds {time.time() - t0:.1f}s', flush=True)
    for i in range(8): atlas[2 * px:3 * px, i * px:(i + 1) * px] = paint_cell(rng, st, head(rng), U, U, px, True)
    for i in range(4): atlas[3 * px:4 * px, i * 2 * px:(i + 1) * 2 * px] = wisp(rng, st, px)
    alpha = np.clip(atlas[..., 3:4], 0, 1); c = atlas[..., :3] / np.maximum(alpha, 1e-3)
    # carry the form outwards under the transparent parts, so filtering never pulls in black
    low = cv2.resize(atlas[..., :4], None, fx=1 / 16, fy=1 / 16, interpolation=cv2.INTER_AREA); low = cv2.GaussianBlur(low, (0, 0), 3); fill = cv2.resize(low[..., :3] / np.maximum(low[..., 3:4], 1e-3), (atlas.shape[1], atlas.shape[0]), interpolation=cv2.INTER_LINEAR)
    k = np.clip(alpha * 4, 0, 1); c = c * k + np.clip(fill, 0, 1) * (1 - k); c = np.where(low.max() > 0, c, 0.5)
    os.makedirs(f'{ROOT}/.build/atmosphere', exist_ok=True)
    cv2.imwrite(f'{ROOT}/.build/atmosphere/puffs.png', (np.clip(np.concatenate([c[..., ::-1], alpha], -1), 0, 1) * 255 + 0.5).astype(np.uint8))
    # preview lit from the upper left
    n = c[..., :2] * 2 - 1; nz = np.sqrt(np.clip(1 - (n ** 2).sum(-1), 0, 1)); lit = np.clip(n[..., 0] * -0.62 + n[..., 1] * 0.60 + nz * 0.40 + 0.12, 0, 1) / 1.12 * 0.86 + 0.17 * (0.5 + 0.5 * n[..., 1]) - (0.8 - c[..., 2]) * 0.35
    v = P.mix(P.mix(P.mix(np.broadcast_to(P.DEEP, c.shape), P.SHADE, B.smooth(0.02, 0.2, lit)), P.HALF, B.smooth(0.27, 0.42, lit)), P.LIT, B.smooth(0.52, 0.7, lit))
    v = P.mix(np.broadcast_to(B.rgb('#7FA9B0'), v.shape), v, alpha[..., 0]); os.makedirs(P.PREVIEW, exist_ok=True)
    cv2.imwrite(f'{P.PREVIEW}/puffs.jpg', cv2.resize((np.clip(v[..., ::-1], 0, 1) * 255).astype(np.uint8), (2048, 1024), interpolation=cv2.INTER_AREA)); print(f'done {time.time() - t0:.1f}s')


if __name__ == '__main__':
    main()
