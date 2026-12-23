#!/usr/bin/env python3
"""
Paints the wrapping tile for the surface of the cloud sea, seen from straight above. Like the puffs it carries form, not colour:
R,G = surface direction east / north, B = how much sun gets there (creases and cast shadows are low), A = height.

  /opt/kingdom/venv/bin/python tools/atmosphere/paint_sea.py [--px 2048]
Writes .build/atmosphere/sea.png, and the heights alone as public/assets/atmosphere/sea_height.bin (256 x 256 bytes, row 0 = north).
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

S = 16.0      # tile size in painter's units; the engine stretches it to layout size
PAD = 3.0


def spread(rng, n, gap):
    """Points on the wrapping tile that keep their distance."""
    pts = []
    for _ in range(4000):
        p = rng.uniform(0, S, 2)
        if all(np.hypot(*((p - q + S / 2) % S - S / 2)) > gap for q in pts): pts.append(p)
        if len(pts) == n: break
    return np.array(pts)


def swell(rng):
    """Cauliflower mounds of very different size with smaller heads around their crowns."""
    big = []
    for i, (x, y) in enumerate(spread(rng, 17, 2.6)):
        r = rng.uniform(1.7, 2.3) if i > 5 else rng.uniform(2.5, 3.2); big.append((x, y, r, rng.uniform(-0.9, 0.3) + (0.5 if i < 4 else 0), 1))
    floor = [(x, y, 3.3, -3.1, 1) for x in np.arange(1, S, 2) for y in np.arange(1, S, 2)]
    mid, small = [], []
    for x, y, r, z, _ in big:
        for _i in range(rng.integers(7, 12)):
            a = rng.random() * 6.28; d = r * rng.uniform(0.25, 1.0); q = r * rng.uniform(0.26, 0.52)
            mid.append((x + np.cos(a) * d, y + np.sin(a) * d, q, z + np.sqrt(max(r * r - d * d, 0)) * 0.92 - q * 0.45, 2))
    for x, y, r, z, _ in mid:
        for _i in range(rng.integers(1, 5)):
            a = rng.random() * 6.28; d = r * rng.uniform(0.3, 0.95); q = r * rng.uniform(0.3, 0.55)
            small.append((x + np.cos(a) * d, y + np.sin(a) * d, q, z + np.sqrt(max(r * r - d * d, 0)) * 0.9 - q * 0.4, 3))
    out = []
    for x, y, r, z, l in big + floor + mid + small:   # wrap: repeat whatever reaches into the margin
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                X, Y = x % S + ox - S / 2, y % S + oy - S / 2
                if max(abs(X), abs(Y)) < S / 2 + PAD + r: out.append((X, Y, r, z, l))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--px', type=int, default=2048); ap.add_argument('--seed', type=int, default=9); a = ap.parse_args(); t0 = time.time()
    rng = np.random.default_rng(a.seed); st = B.make_stamps(); ppd = 32.0; half = S / 2 + PAD
    # wrapping wobble and packed puffs would need care; a wide margin and a blend across the seam is simpler and invisible
    R = C.Relief(swell(rng), ppd, half, -half, -half, 2 * half, k=3.2, warp=0.0, seed=3, bumps=None)
    m = int(PAD * ppd); W = int(S * ppd)
    hh = np.zeros((W, W), np.float32)
    for cell, amp in ((1.6, 0.26), (0.8, 0.13)):
        n = int(round(S / cell)); f = lambda lo, hi: np.tile(rng.uniform(lo, hi, (n, n)).astype(np.float32), (1, 1))
        wob = [np.real(np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (W, W))) * np.exp(-((np.hypot(*np.meshgrid(np.fft.fftfreq(W) * S * ppd, np.fft.fftfreq(W) * S * ppd))) / (S / (cell * 1.6))) ** 2))) for _ in range(2)]
        wob = [(w / w.std() * cell * ppd * 0.16).astype(np.float32) for w in wob]
        hh += C._puffs(f(0.1, 0.9), f(0.1, 0.9), f(0.6, 1.05), n, n, W, W, cell * ppd, wob[0], wob[1]) * amp * cell
    crop = lambda q: q[m:m + W, m:m + W]
    big_h = crop(R.h); crown = np.clip((big_h + 1.2) / 2.6, 0.15, 1.0)   # calm valleys, lively crowns
    hh = hh * crown; wrap = lambda q: np.pad(q, 8, mode='wrap')
    gx = cv2.Sobel(wrap(hh), cv2.CV_32F, 1, 0) [8:-8, 8:-8] / 8 * ppd; gy = -cv2.Sobel(wrap(hh), cv2.CV_32F, 0, 1)[8:-8, 8:-8] / 8 * ppd
    n0 = crop(R.n); nz = np.maximum(n0[..., 2], 0.22); sx, sy = n0[..., 0] / nz - gx, n0[..., 1] / nz - gy; l = np.sqrt(sx * sx + sy * sy + 1)
    n = np.stack([sx / l, sy / l, 1 / l], -1); big = crop(R.big); h = big_h + hh
    # sunlight across the tile, wrapped by padding
    sun = P._s; el = np.deg2rad(27.0); f = np.cos(el) / np.hypot(sun[0], sun[2]); L = np.array([sun[0] * f, -sun[2] * f, np.sin(el)], np.float32); q = 5 * int(ppd)
    hp = np.pad(h, q, mode='wrap').astype(np.float32); one = np.ones(hp.shape[1], np.float32)
    sh = C._shade_march(hp, np.ones_like(hp), one * L[0], np.float32(L[1]), one * L[2], ppd, 4.8, 26); sh = cv2.GaussianBlur(sh, (0, 0), 0.13 * ppd)[q:-q, q:-q]
    g = lambda im, s: cv2.GaussianBlur(np.pad(im, [(q, q), (q, q)] + [(0, 0)] * (im.ndim - 2), mode='wrap').astype(np.float32), (0, 0), s)[q:-q, q:-q]
    dip = np.clip(g(h, 1.0 * ppd) - h, 0, 3); light = np.clip(sh * (1.0 - 0.55 * dip) * (0.72 + 0.28 * crown), 0, 1)
    N = big * 0.42 + n * 0.58; N /= np.linalg.norm(N, axis=-1, keepdims=True)
    lo, hi = np.percentile(h, 0.5), np.percentile(h, 99.8); height = np.clip((h - lo) / (hi - lo), 0, 1); print('height range in units', round(float(hi - lo), 2))
    col = np.stack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, light], -1).astype(np.float32)

    # strokes: directions follow the form
    ang = np.deg2rad(20.0); aa = np.arctan2(n[..., 1], n[..., 0]) + np.pi / 2; wgt = np.hypot(n[..., 0], n[..., 1]) ** 1.5
    vx = g(np.cos(2 * aa) * wgt + np.cos(2 * ang) * 0.12, 0.25 * ppd); vy = g(np.sin(2 * aa) * wgt + np.sin(2 * ang) * 0.12, 0.25 * ppd); ang = np.degrees(0.5 * np.arctan2(vy, vx))
    probe = np.clip(N @ L * 1.15 + 0.05, 0, 1) * light; e = g(probe, 0.09 * ppd); busy = g(np.hypot(cv2.Sobel(e, cv2.CV_32F, 1, 0), cv2.Sobel(e, cv2.CV_32F, 0, 1)) * ppd / 14, 0.1 * ppd)
    cv = np.zeros((a.px, a.px, 5), np.float32)
    small = cv2.resize(col, (a.px, a.px), interpolation=cv2.INTER_LINEAR); cv[..., :3] = small; cv[..., 3] = 1
    for Ln, Wd, gap, op, kind, where in [(4.2, 1.7, 0.5, 1.0, 'flat', None), (2.6, 0.95, 0.6, 0.95, 'flat', None), (1.55, 0.54, 0.72, 0.92, 'dab', (0.03, 0.16)), (0.95, 0.30, 0.82, 0.9, 'dab', (0.10, 0.30))]:
        k = int(round(S / (Wd * gap))); X, Y = np.meshgrid(np.arange(k), np.arange(k)); x = ((X.ravel() + 0.5 + rng.uniform(-.45, .45, k * k)) * S / k) % S; y = ((Y.ravel() + 0.5 + rng.uniform(-.45, .45, k * k)) * S / k) % S
        i, j = (y * ppd).astype(int) % W, (x * ppd).astype(int) % W; keep = np.ones(len(x), bool) if where is None else rng.random(len(x)) < B.smooth(where[0], where[1], busy[i, j])
        x, y, i, j = x[keep], y[keep], i[keep], j[keep]; c = g(col, max(0.6, Wd * ppd * 0.30))[i, j]; nn = len(x)
        c = c + np.concatenate([rng.normal(0, 0.028, (nn, 2)), rng.normal(0, 0.05, (nn, 1))], 1)
        T = B.strokes(x, y, ang[i, j] + rng.normal(0, 11, nn), Ln * rng.uniform(.65, 1.3, nn), Wd * rng.uniform(.7, 1.25, nn), np.clip(c, 0, 1), op * rng.uniform(.85, 1, nn), kind, bend=rng.normal(0, .45, nn), streak=0.022, rng=rng)
        B.paint_tile(cv, T[np.argsort(h[i, j] + probe[i, j] * 1.5 + rng.normal(0, 0.4, nn))].astype(np.float32), st, S, B.NO_MASK, True)
    c = np.clip(cv[..., :3] / np.maximum(cv[..., 3:4], 1e-3), 0, 1); alpha = cv2.resize(height.astype(np.float32), (a.px, a.px), interpolation=cv2.INTER_LINEAR)[..., None]
    cv2.imwrite(f'{ROOT}/.build/atmosphere/sea.png', (np.concatenate([c[..., ::-1], alpha], -1) * 255 + 0.5).astype(np.uint8))
    soft = g(height, 0.22 * ppd); np.clip(cv2.resize(soft, (256, 256), interpolation=cv2.INTER_AREA) * 255 + 0.5, 0, 255).astype(np.uint8).tofile(f'{ROOT}/public/assets/atmosphere/sea_height.bin')
    # preview from above, 2 x 2 tiles
    nxy = c[..., :2] * 2 - 1; nzz = np.sqrt(np.clip(1 - (nxy ** 2).sum(-1), 0, 1)); lit = np.clip((nxy[..., 0] * L[0] + nxy[..., 1] * L[1] + nzz * L[2] + 0.12) / 1.12, 0, 1) * c[..., 2] * 1.15 + 0.10
    v = P.mix(P.mix(P.mix(np.broadcast_to(P.DEEP, c.shape), P.SHADE, B.smooth(0.05, 0.2, lit)), P.HALF, B.smooth(0.27, 0.42, lit)), P.LIT, B.smooth(0.52, 0.7, lit))
    v = np.tile(cv2.resize(v, (900, 900), interpolation=cv2.INTER_AREA), (2, 2, 1))[:1100, :1500]; cv2.imwrite(f'{P.PREVIEW}/sea.jpg', (np.clip(v[..., ::-1], 0, 1) * 255).astype(np.uint8)); print(f'done {time.time() - t0:.1f}s')


if __name__ == '__main__':
    main()
