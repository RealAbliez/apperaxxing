#!/usr/bin/env python3
"""
Paints the sky panorama of Caelhold with brush strokes. Nothing here is a filter: every mark is one stroke with one colour.

  /opt/kingdom/venv/bin/python tools/atmosphere/paint_sky.py --layer far  --w 4096      draft of the far sky
  ... --layer mid | wisp | all   --w 8192                                               final size
Writes .build/atmosphere/<layer>_band.png, far_cap.png (zenith) and previews in shots/tmp/atmosphere/paint/.

Azimuth: 0 = north (behind the hero castle seen from the south), 90 = east, clockwise. Elevation in degrees. Colours are display sRGB.
"""
import argparse
import json
import os
import sys
import time

import cv2
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools/atmosphere'))
import brush as B          # noqa: E402
import clouds as C         # noqa: E402

rgb, mix, smooth = B.rgb, B.mix, B.smooth
E_TOP, E_BOT = 56.0, -8.0          # visible band; everything above comes from the cap
CAP = 44.0                         # radius of the zenith map in degrees
LAYOUT = json.load(open(f'{ROOT}/src/world/layout.json'))
_s = np.array(LAYOUT['sun']['toSun'], float); _s /= np.linalg.norm(_s)
SUN_AZ = float(np.degrees(np.arctan2(_s[0], -_s[2])) % 360); SUN_EL = float(np.degrees(np.arcsin(_s[1])))

# ---- palette (style guide 2.1)
ZENITH, MID, HORIZON, GLOW = rgb('#4C8CA0'), rgb('#A8CBC2'), rgb('#FBD8A0'), rgb('#FFE9B8')
LIT, HALF, SHADE, DEEP = rgb('#FFF0D6'), rgb('#EBC1A2'), rgb('#A894B6'), rgb('#6C7DA0')


def wrapdeg(a):
    return (np.asarray(a) + 180.0) % 360.0 - 180.0


def sun_dist(az, el):
    a, e, a0, e0 = np.deg2rad(az), np.deg2rad(el), np.deg2rad(SUN_AZ), np.deg2rad(SUN_EL)
    return np.degrees(np.arccos(np.clip(np.sin(e) * np.sin(e0) + np.cos(e) * np.cos(e0) * np.cos(a - a0), -1, 1)))


def haze(az):
    """Colour of the air right at the horizon: gold under the sun, dusty rose-lilac on the far side."""
    d = np.abs(wrapdeg(np.asarray(az, float) - SUN_AZ))
    c = mix(np.broadcast_to(rgb('#FFDFA6'), d.shape + (3,)), rgb('#F3C79C'), smooth(8, 55, d))
    c = mix(c, rgb('#CFAEB4'), smooth(48, 105, d))
    return mix(c, rgb('#C6A5B8'), smooth(120, 175, d)).astype(np.float32)


def sky(az, el):
    """Smooth colour design of the clear sky. Darker and cooler away from the sun, so sunlit stone stands out against it."""
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    sa = np.abs(wrapdeg(az - SUN_AZ)); away = smooth(35, 125, sa)
    low = mix(np.broadcast_to(rgb('#F6DCAE'), az.shape + (3,)), rgb('#B9B9BC'), away)
    mid = mix(np.broadcast_to(rgb('#BFD3BF'), az.shape + (3,)), rgb('#86AFB3'), away)
    top = mix(np.broadcast_to(rgb('#6FA7AE'), az.shape + (3,)), rgb('#4F8EA1'), away)
    c = mix(haze(az), low, smooth(0.5, 8, el))
    c = mix(c, mid, smooth(6, 21, el))
    c = mix(c, top, smooth(20, 54, el))
    c = mix(c, rgb('#43809A'), smooth(55, 90, el) * 0.7)
    d = sun_dist(az, el)
    c = mix(c, rgb('#FBD9A2'), 0.80 * np.exp(-(d / 21.0) ** 1.5))
    c = mix(c, rgb('#FFEFC6'), 0.90 * np.exp(-(d / 8.5) ** 1.6))
    return c.astype(np.float32)


# ------------------------------------------------------------------ helpers for placing strokes

class Canvas:
    """One layer: band plus optional zenith cap."""

    def __init__(self, W, stamps, cap=True, opaque=True):
        self.W = W; self.ppd = W / 360.0; self.st = stamps
        self.band = np.zeros((int(round((E_TOP - E_BOT) * self.ppd)) // 4 * 4, W, 5), np.float32)
        self.cap = np.zeros((W // 8, W // 8, 5), np.float32) if cap else None
        if opaque: self.band[..., 3] = 1
        if opaque and cap: self.cap[..., 3] = 1

    def put(self, S, mask=B.NO_MASK):
        S = S.astype(np.float32)
        lo = S[S[:, 1] - S[:, 3] - S[:, 4] < E_TOP]
        if len(lo): B.paint_band(self.band, lo, self.st, E_TOP, E_BOT, mask)
        if self.cap is not None:
            hi = S[S[:, 1] + S[:, 3] + S[:, 4] > 90 - CAP * 1.42]
            if len(hi): B.paint_cap(self.cap, hi, self.st, CAP)


def grid(rng, step, x0, x1, y0, y1, jit=0.9):
    """Jittered points, evenly spread on the sphere."""
    pts = []
    for y in np.arange(y0 + step / 2, y1, step):
        n = max(1, int(round((x1 - x0) * np.cos(np.deg2rad(min(abs(y), 89))) / step)))
        x = x0 + (np.arange(n) + 0.5 + rng.uniform(-0.5, 0.5, n) * jit) * (x1 - x0) / n
        pts.append(np.stack([x, y + rng.uniform(-0.5, 0.5, n) * step * jit], 1))
    p = np.concatenate(pts); rng.shuffle(p); return p


class Design:
    """Colour, coverage and stroke direction for one mass, sampled at ppd pixels per degree on x0..x0+width."""

    def __init__(self, colour, cover, angle, ppd, y_top, x0=0.0, rank=None):
        self.c, self.a, self.ang, self.ppd, self.y_top, self.x0, self.rank = colour, cover, angle, ppd, y_top, x0, rank
        self.blur = {}

    def idx(self, x, y):
        H, W = self.a.shape
        return np.clip(((self.y_top - y) * self.ppd).astype(int), 0, H - 1), (((x - self.x0) * self.ppd).astype(int)) % W

    def colour(self, x, y, size):
        """Colour averaged over the brush, so a big brush mixes and a small one is precise."""
        key = round(size, 2)
        if key not in self.blur:
            s = max(0.6, size * self.ppd * 0.33); a = cv2.GaussianBlur(self.a, (0, 0), s)
            self.blur[key] = cv2.GaussianBlur(self.c * self.a[..., None], (0, 0), s) / np.maximum(a, 1e-3)[..., None]
        i, j = self.idx(x, y); return self.blur[key][i, j]


def direction(nx, ny, weight, base, sigma):
    """Stroke angle field: follow the roundness of the form where there is one, else a calm base direction. Degrees."""
    a = np.arctan2(ny, nx) + np.pi / 2; b = np.deg2rad(base)
    vx = np.cos(2 * a) * weight + np.cos(2 * b) * 0.22; vy = np.sin(2 * a) * weight + np.sin(2 * b) * 0.22
    vx = cv2.GaussianBlur(vx.astype(np.float32), (0, 0), sigma); vy = cv2.GaussianBlur(vy.astype(np.float32), (0, 0), sigma)
    return np.degrees(0.5 * np.arctan2(vy, vx))


def paint_mass(cv, rng, d, x0, x1, y0, y1, passes, lost=0.35):
    """Big to small. Each pass: (length, width, spacing, opacity, kind, where) with where(i, j) -> keep probability or None.
    Outlines are crisp where the light falls and get lost here and there on the shaded side."""
    ppd = d.ppd; H, W = d.a.shape
    crisp = np.clip((cv2.GaussianBlur(d.a, (0, 0), 0.07 * ppd) - 0.30) * 2.5, 0, 1)
    wide = cv2.GaussianBlur(d.a, (0, 0), 0.55 * ppd); soft = np.clip((wide - 0.15) * 1.35, 0, 1)
    el = d.y_top - (np.arange(H) + 0.5) / ppd; base = smooth(-1.6, 1.0, el)[:, None]
    where_soft = np.clip(C.field(rng, H, W, 5 * ppd, 2) * 1.6 + lost * 2 - 0.9 - d.lit * 0.9, 0, 1)
    mask = full_mask(cv, d, (crisp * (1 - where_soft) + soft * where_soft) * base)
    for L, Wd, gap, op, kind, where in passes:
        p = grid(rng, Wd * gap, x0, x1, y0, y1); x, y = p[:, 0], p[:, 1]
        i, j = d.idx(x, y); keep = d.a[i, j] > 0.5
        if where is not None: keep &= rng.random(len(x)) < where(i, j)
        x, y, i, j = x[keep], y[keep], i[keep], j[keep]
        if not len(x): continue
        n = len(x); col = B.jitter(d.colour(x, y, Wd), rng, 0.012, 0.016, 0.07)
        ang = d.ang[i, j] + rng.normal(0, 10, n)
        order = np.argsort(d.rank[i, j] + rng.normal(0, 0.35, n)) if d.rank is not None else np.arange(n)
        S = B.strokes(x, y, ang, L * rng.uniform(0.65, 1.3, n), Wd * rng.uniform(0.7, 1.25, n), col, op * rng.uniform(0.8, 1.0, n), kind, bend=rng.normal(0, 0.45, n), streak=0.035, rng=rng)[order]
        free = rng.random(n) < (0.0 if Wd > 0.8 else 0.10)   # a few small strokes may leave the outline
        cv.put(S[~free], mask)
        if free.any(): cv.put(S[free])


def full_mask(cv, d, m):
    """Bring a design-sized mask to the canvas."""
    H, W = cv.band.shape[:2]
    y = (np.arange(H) + 0.5) / cv.ppd; yy = (y - (E_TOP - d.y_top)) * d.ppd - 0.5
    x = ((np.arange(W) + 0.5) / cv.ppd - d.x0) % 360.0 * d.ppd - 0.5
    mx, my = np.meshgrid(x.astype(np.float32), yy.astype(np.float32))
    return cv2.remap(m.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


# ------------------------------------------------------------------ far sky

def paint_clear_sky(cv, rng):
    az = (np.arange(cv.W) + 0.5) / cv.ppd; el = E_TOP - (np.arange(cv.band.shape[0]) + 0.5) / cv.ppd
    cv.band[..., :3] = sky(az[None], el[:, None])
    if cv.cap is not None:
        N = cv.cap.shape[0]; q = ((np.arange(N) + 0.5) / N * 2 - 1) * CAP; X, Y = np.meshgrid(q, q)
        cv.cap[..., :3] = sky(np.degrees(np.arctan2(X, -Y)) % 360, 90 - np.hypot(X, Y))
    # broad, loose, criss-crossing washes; calmer to the north, sweeping around the sun in the west
    for L, W, gap, op, kind, hv, vv in [(30, 8.0, 0.42, 0.75, 'soft', 0.022, 0.020), (17, 4.4, 0.55, 0.62, 'soft', 0.022, 0.017), (12, 2.6, 0.75, 0.55, 'flat', 0.018, 0.013), (7.5, 1.35, 1.7, 0.42, 'dry', 0.018, 0.014)]:
        p = grid(rng, W * gap, 0, 360, E_BOT - 3, 90); x, y = p[:, 0], p[:, 1]; n = len(x)
        d = sun_dist(x, y); s = np.exp(-(d / 34.0) ** 2)
        radial = np.degrees(np.arctan2(y - SUN_EL, wrapdeg(x - SUN_AZ) * np.cos(np.deg2rad(y)))) + 90
        calm = 7 + 13 * np.sin(np.deg2rad(x * 2 + 40)) + 9 * np.sin(np.deg2rad(x * 5 + y * 4))
        calm = calm * smooth(1, 14, y)
        v = np.cos(np.deg2rad(2 * calm)) * (1 - s) + np.cos(np.deg2rad(2 * radial)) * s; w = np.sin(np.deg2rad(2 * calm)) * (1 - s) + np.sin(np.deg2rad(2 * radial)) * s
        ang = np.degrees(0.5 * np.arctan2(w, v)) + rng.normal(0, 9 + 9 * smooth(8, 30, y), n)
        c = B.jitter(sky(x, y + rng.normal(0, W * 0.35, n)), rng, hv, vv, 0.06)
        near = smooth(3, 13, d)  # keep the sun's core clean
        cv.put(B.strokes(x, y, ang, L * rng.uniform(0.6, 1.25, n) * (0.35 + 0.65 * near), W * rng.uniform(0.7, 1.25, n) * (0.5 + 0.5 * near), c, op * rng.uniform(0.7, 1, n), kind, bend=rng.normal(0, 0.5, n), streak=0.022, rng=rng))


def paint_cirrus(cv, rng):
    """High thin ice clouds: long dry sweeps that fan out from the sun."""
    fams = [(300, 34, 40, 0.5), (335, 40, 26, 0.32), (215, 38, 36, 0.5), (175, 30, 30, 0.4), (120, 36, 34, 0.42), (70, 41, 30, 0.34), (20, 47, 26, 0.26), (262, 47, 40, 0.5), (150, 58, 60, 0.34), (320, 66, 80, 0.34), (60, 70, 90, 0.3)]
    for ax, ey, length, op in fams:
        n = 26
        t = rng.normal(0, 1, n); x = ax + t * length * 0.34 + rng.normal(0, 3, n); base = rng.normal(0, 2.2, n)
        toward = np.degrees(np.arctan2(ey - SUN_EL, wrapdeg(ax - SUN_AZ))) if abs(wrapdeg(ax - SUN_AZ)) > 25 else 20
        toward = (toward + 90) % 180 - 90; toward = np.clip(toward, -24, 24)
        y = ey + base + np.tan(np.deg2rad(toward)) * (x - ax) * 0.8
        warm = np.exp(-(sun_dist(x, y) / 60) ** 2)
        c = mix(mix(sky(x, y), np.array([0.86, 0.80, 0.82], np.float32), 0.55), rgb('#FFE9C8'), 0.30 + 0.5 * warm)
        L = length * rng.uniform(0.35, 1.0, n); W = rng.uniform(0.7, 2.6, n)
        cv.put(B.strokes(x, y, toward + rng.normal(0, 5, n), L, W, B.jitter(c, rng, 0.012, 0.012), op * rng.uniform(0.45, 1, n), 'dry', bend=rng.normal(0, 0.9, n), streak=0.03, rng=rng))
        m = n // 2
        cv.put(B.strokes(x[:m], y[:m] - 0.6, toward + rng.normal(0, 4, m), L[:m] * 0.8, W[:m] * 2.2, B.jitter(c[:m], rng, 0.012, 0.012), op * 0.45, 'soft', bend=rng.normal(0, 0.6, m), streak=0.02, rng=rng))


def cloud_colours(rng, R, lit, az, el, ppd, haze_k, haze_h, warm=1.0):
    """Four values: deep, shade, half-tone, light, each with its own drift of hue, then air in front."""
    H, W = lit.shape
    drift = C.field(rng, H, W, 6 * ppd, 3, 0.5); drift2 = C.field(rng, H, W, 3 * ppd, 2, 0.5)
    L = lit + drift2 * 0.05
    deep = mix(np.broadcast_to(DEEP, (H, W, 3)), rgb('#7F74A6'), np.clip(0.5 + drift, 0, 1))
    shade = mix(np.broadcast_to(SHADE, (H, W, 3)), rgb('#B79AB0'), np.clip(drift * 1.4, 0, 1)); shade = mix(shade, rgb('#9593BC'), np.clip(-drift * 1.4, 0, 1))
    half = mix(np.broadcast_to(HALF, (H, W, 3)), rgb('#E0AFAE'), np.clip(drift2 * 1.2, 0, 1)); half = mix(half, rgb('#EFCBA0'), np.clip(-drift2 * 1.2, 0, 1))
    light = mix(np.broadcast_to(LIT, (H, W, 3)), rgb('#FFE6BE'), np.clip(0.4 + drift, 0, 1))
    c = mix(deep, shade, smooth(0.02, 0.20, L)); c = mix(c, half, smooth(0.27, 0.42, L)); c = mix(c, light, smooth(0.52, 0.70, L))
    # warm light bounced up from the bright cloud sea
    c = mix(c, c * np.array([1.07, 0.98, 0.93], np.float32), smooth(0.2, 0.9, -R.n[..., 1]) * 0.6)
    a = haze_k * np.exp(-np.maximum(el[:, None] + 1.0, 0) / haze_h) + (1 - np.exp(-0.0 * el[:, None]))
    return mix(c, haze(az)[None], np.clip(a, 0, 1)).astype(np.float32)


def bank_design(rng, balls, ppd, y_top, y_bot, sun_el, mask=None, floor=0.0, big=0.4, haze_k=0.8, haze_h=3.5, air=0.0, base=14.0, warp=0.5, x0=0.0, width=360.0, rim=0.0, k=3.5, peak=1.0, bumps=((2.6, 0.62), (1.1, 0.34))):
    """mask(az, el, relief) scales direct light: used to put a bank into the shadow of clouds behind us. peak < 1: no blazing whites."""
    R = C.Relief(balls, ppd, y_top, y_bot, x0, width, k=k, warp=warp, seed=int(rng.integers(1e6)), bumps=bumps)
    H, W = R.h.shape; az = x0 + (np.arange(W) + 0.5) / ppd; el = y_top - (np.arange(H) + 0.5) / ppd
    lit, nl = R.sun(SUN_AZ, sun_el, big=big)
    if mask is not None: lit = lit * mask(az[None], el[:, None], R)
    amb = 0.5 + 0.5 * R.n[..., 1]
    lit = lit * 0.86 + 0.17 * amb + floor - R.dip * 0.15
    if rim > 0:  # silhouettes against the sun: a thin burning edge
        e = cv2.GaussianBlur(R.cov, (0, 0), 0.40 * ppd); edge = smooth(0.95, 0.60, e) * R.cov
        toward = np.exp(-(np.abs(wrapdeg(az - SUN_AZ)) / 66.0) ** 2)[None]
        lit = lit + edge * toward * rim * smooth(-0.45, 0.4, R.n[..., 1])
    lit = np.where(lit > 0.5, 0.5 + (lit - 0.5) * peak, lit)
    col = cloud_colours(rng, R, lit, az, el, ppd, haze_k, haze_h)
    if air > 0: col = mix(col, sky(az[None], np.maximum(el[:, None], 1.0)), np.full(lit.shape, air, np.float32))
    ang = direction(R.n[..., 0], R.n[..., 1], np.hypot(R.n[..., 0], R.n[..., 1]) ** 1.5 * R.cov, base, 0.28 * ppd)
    g = cv2.GaussianBlur(B.luma(col) * R.cov, (0, 0), 0.10 * ppd); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
    d = Design(col.astype(np.float32), R.cov, ang, ppd, y_top, x0, lit * 1.6 + R.h * 0.12); d.lit = lit; d.R = R
    d.busy = cv2.GaussianBlur(np.hypot(gx, gy) * ppd / 14.0, (0, 0), 0.12 * ppd)  # where small strokes are worth it
    return d


def cloud_passes(d, s=1.0):
    busy = d.busy
    return [
        (4.8 * s, 1.95 * s, 0.50, 1.0, 'flat', None),
        (2.9 * s, 1.08 * s, 0.60, 0.95, 'flat', None),
        (1.75 * s, 0.60 * s, 0.72, 0.92, 'dab', lambda i, j: smooth(0.03, 0.17, busy[i, j])),
        (1.05 * s, 0.33 * s, 0.80, 0.90, 'dab', lambda i, j: smooth(0.10, 0.34, busy[i, j])),
    ]


def towers(rng, spec, y0, detail=1.0):
    """spec: (azimuth, height, width, lean, nearness, crown bulge)."""
    out = []
    for x, h, w, lean, z, crown in spec: out += [(a, b, c, q + z, l) for a, b, c, q, l in C.turret(rng, x, y0, h, w, lean, crown, detail)]
    return out


def mass(cv, rng, ppd, balls, x0, x1, top, bottom=-3.0, size=1.0, **kw):
    d = bank_design(rng, balls, ppd, top, bottom, x0=x0, width=x1 - x0, **kw)
    paint_mass(cv, rng, d, x0, x1, bottom, top, cloud_passes(d, size)); return d


def paint_far(cv, rng, ppd, log):
    paint_clear_sky(cv, rng); log('clear sky')
    paint_cirrus(cv, rng); log('cirrus')
    # a low broken line of distant clouds all the way round
    crest = [(a, 1.3 + 1.0 * np.sin(np.deg2rad(a * 3 + 20)) + 0.8 * np.sin(np.deg2rad(a * 7 + 80))) for a in range(0, 361, 6)]
    mass(cv, rng, ppd, C.bank(rng, crest, -0.6, (1.6, 3.4), 0.8), 0, 360, 7, -2, 0.55, sun_el=28, floor=0.04, haze_k=0.7, haze_h=5.0, air=0.25, base=2, warp=0.3, rim=0.5, bumps=((1.2, 0.5),)); log('horizon line')
    banks(cv, rng, ppd, log)


def banks(cv, rng, ppd, log):
    # --- east and south-east: the far side of the sky, tall towers in full evening light
    mass(cv, rng, ppd, towers(rng, [(88, 6, 6, 0, 0, 1), (97, 13, 9, .05, 1, 1.2), (108, 9, 7, 0, 2, 1), (121, 19, 12, .06, 0, 1.4), (133, 12, 9, 0, 2, 1.1), (143, 7, 7, 0, 1, 1), (151, 4, 5, 0, 0, 1)], -1.5), 74, 164, 27, sun_el=38, haze_k=0.75, haze_h=4.0, air=0.10); log('east')
    # --- south: side-lit from the right
    mass(cv, rng, ppd, towers(rng, [(160, 7, 7, 0, 0, 1), (171, 14.5, 10, -.05, 1, 1.3), (182, 9, 8, 0, 2, 1), (193, 11.5, 8, -.05, 0, 1.2), (203, 6, 7, 0, 1, 1), (212, 3.5, 5, 0, 0, 1)], -1.5), 146, 226, 23, sun_el=34, haze_k=0.8, haze_h=4.0, air=0.08, rim=0.35); log('south')
    # --- west: low dark bars with burning edges in front of the glow
    mass(cv, rng, ppd, towers(rng, [(222, 3.0, 5, 0, 0, 1), (230, 5.2, 7, 0, 1, 1), (239, 3.4, 6, 0, 0, 1), (262, 3.6, 6, 0, 0, 1), (270, 6.4, 7, 0, 1, 1.1), (278, 4.6, 6, 0, 2, 1)], -1.5, 0.9), 212, 292, 12, sun_el=20, floor=0.10, haze_k=0.9, haze_h=3.0, air=0.22, rim=1.0); log('west')
    # --- north-west: big heads against the light
    mass(cv, rng, ppd, towers(rng, [(283, 8, 7, 0, 1, 1), (293, 13.5, 9.5, .06, 0, 1.35), (303, 9.5, 8, 0, 2, 1.1), (312, 6.5, 7, 0, 1, 1), (320, 3.6, 5, 0, 0, 1)], -1.5), 268, 332, 21, sun_el=30, floor=0.03, haze_k=0.8, haze_h=3.6, air=0.08, rim=0.75); log('north-west')
    # --- north: the Great Bank behind the castle. In shadow; only its two heads catch the sun, the saddle between them stays calm
    def shadowed(az, el, R):
        c = np.interp(az[0], [-50, -20, -8, 0, 10, 22, 32, 42, 52, 64, 90], [3, 6, 7.5, 9.5, 12, 12, 11, 8.5, 9, 8, 3])
        return 0.12 + 0.88 * smooth(-2.2, 2.6, el - c[None] + 1.1 * np.sin(np.deg2rad(az * 11 + el * 9)))
    mass(cv, rng, ppd, towers(rng, [(-31, 6, 6.5, .05, 0, 1), (-21, 9, 7.5, .08, 1, 1.1), (-9, 12.6, 9, .10, 0, 1.4), (1, 9.4, 7.5, 0, 2, 1), (30, 9.2, 8, 0, 1, 1), (42, 14.2, 10, -.05, 0, 1.4), (53, 10.2, 8, -.08, 2, 1.1), (63, 7, 7, 0, 1, 1), (73, 4, 6, 0, 0, 1)], -1.5),
         -50, 90, 22, sun_el=36, mask=shadowed, floor=0.05, haze_k=0.6, haze_h=3.5, air=0.16, peak=0.75); log('great bank, far')
    mass(cv, rng, ppd, towers(rng, [(-16, 5.5, 8, 0, 0, 1), (-4, 7.0, 9, 0, 1, 1), (8, 7.8, 9, 0, 0, 1.1), (19, 7.2, 9, 0, 1, 1), (31, 6.4, 9, 0, 0, 1), (44, 7.4, 9, 0, 1, 1), (57, 5.4, 8, 0, 0, 1), (68, 3.2, 7, 0, 0, 1)], -1.5),
         -34, 82, 14, sun_el=36, mask=lambda az, el, R: 0.16 + 0.5 * smooth(5.5, 8.5, el), floor=0.04, haze_k=0.6, haze_h=3.0, air=0.05, peak=0.7); log('great bank, near')


PREVIEW = f'{ROOT}/shots/tmp/atmosphere/paint'


def save(cv, name, opaque=True):
    os.makedirs(f'{ROOT}/.build/atmosphere', exist_ok=True); os.makedirs(PREVIEW, exist_ok=True)
    for part, img in (('band', cv.band), ('cap', cv.cap)):
        if img is None: continue
        c = np.clip(img[..., :3] / np.maximum(img[..., 3:4], 1e-3), 0, 1); a = np.clip(img[..., 3:4], 0, 1)
        out = np.concatenate([c[..., ::-1], a], -1) if not opaque else c[..., ::-1]
        dither = np.random.default_rng(0).random(out.shape[:2], np.float32)[..., None] - 0.5
        cv2.imwrite(f'{ROOT}/.build/atmosphere/{name}_{part}.png', np.clip(out * 255 + dither * (0.9 if opaque else 0.0) + 0.5, 0, 255).astype(np.uint8))


def air_map(name='far', size=96):
    """Blurred sky for the fog: whole sphere, equal-area around the zenith, x = east, y = south. Raw sRGB bytes."""
    band = cv2.imread(f'{ROOT}/.build/atmosphere/{name}_band.png')[..., ::-1].astype(np.float32); cap = cv2.imread(f'{ROOT}/.build/atmosphere/{name}_cap.png')[..., ::-1].astype(np.float32)
    small = cv2.resize(band, (720, 128), interpolation=cv2.INTER_AREA); pad = np.concatenate([small[:, -90:], small, small[:, :90]], 1)
    small = cv2.GaussianBlur(pad, (0, 0), 9.0, sigmaY=4.0)[:, 90:-90]; cap = cv2.GaussianBlur(cv2.resize(cap, (128, 128), interpolation=cv2.INTER_AREA), (0, 0), 6)
    q = (np.arange(size) + 0.5) / size * 2 - 1; X, Z = np.meshgrid(q, q); r = np.minimum(np.hypot(X, Z), 1.0)
    dy = 1 - 2 * r * r; el = np.degrees(np.arcsin(np.clip(dy, -1, 1))); az = np.degrees(np.arctan2(X, -Z)) % 360
    e = np.clip(el, -1.0, 55.0)
    lo = cv2.remap(np.concatenate([small, small[:, :1]], 1), (az * 2 - 0.0).astype(np.float32), ((E_TOP - e) * 2 - 0.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    z = 90 - el; hi = cv2.remap(cap, ((X / np.maximum(r, 1e-4) * z / CAP * .5 + .5) * 128 - .5).astype(np.float32), ((Z / np.maximum(r, 1e-4) * z / CAP * .5 + .5) * 128 - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    c = lo * (1 - smooth(46, 54, el))[..., None] + hi * smooth(46, 54, el)[..., None]
    # looking down, the air takes the violet of the cloud valleys
    c = c * (1 - 0.35 * smooth(-4, -40, el)[..., None]) + np.array([150, 138, 178], np.float32) * 0.35 * smooth(-4, -40, el)[..., None]
    os.makedirs(f'{ROOT}/public/assets/atmosphere', exist_ok=True)
    np.clip(c + 0.5, 0, 255).astype(np.uint8).tofile(f'{ROOT}/public/assets/atmosphere/air.bin')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--layer', default='far'); ap.add_argument('--w', type=int, default=4096); ap.add_argument('--seed', type=int, default=11)
    a = ap.parse_args(); t0 = time.time()
    log = lambda m: print(f'{time.time() - t0:6.1f}s  {m}', flush=True)
    st = B.make_stamps(); rng = np.random.default_rng(a.seed); ppd = 12.0
    if a.layer in ('far', 'all'):
        cv = Canvas(a.w, st); paint_far(cv, rng, ppd, log); save(cv, 'far'); air_map(); log('saved')


if __name__ == '__main__':
    main()
