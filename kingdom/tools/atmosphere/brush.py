"""
Stroke painter for the sky and the clouds.

A stroke has one colour and is laid down with a bristle stamp: ragged ends, dry tail, streaks of slightly different value.
Strokes live on the sphere (azimuth, elevation) or on a flat wrapping tile, so the same stroke lands undistorted on every map.
Canvas: float32 (h, w, 5) = premultiplied r, g, b, coverage, paint height. Colours are sRGB 0..1, because paint mixes like that.
"""
import numpy as np
import numba as nb

D2R = np.pi / 180.0

# ------------------------------------------------------------------ stamps

@nb.njit(cache=True)
def _stamp(seed, w, h, n, dry, ragged, soft, taper):
    """One brush mark, w along the stroke, h across. Returns alpha, streak value (-1..1), ridge height."""
    np.random.seed(seed)
    acc = np.zeros((h, w), np.float32); val = np.zeros((h, w), np.float32); hgt = np.zeros((h, w), np.float32)
    bow = (np.random.random() - 0.5) * 0.10
    for b in range(n):
        v0 = (b + np.random.random()) / n * 2.0 - 1.0
        edge = abs(v0) ** 3
        s0 = -1.0 + np.random.random() ** 1.6 * ragged * (0.55 + 0.7 * edge) + taper * edge * 0.35
        s1 = 1.0 - np.random.random() ** 1.3 * ragged * (1.2 + 0.7 * edge) - taper * edge * 0.55
        load = 0.55 + 0.45 * np.random.random()
        shade = np.random.random() * 2.0 - 1.0
        thick = (0.8 + 1.4 * np.random.random()) / n
        ph1, ph2, ph3 = np.random.random() * 6.28, np.random.random() * 6.28, np.random.random() * 6.28
        f1, f2 = 2.0 + 3.0 * np.random.random(), 6.0 + 9.0 * np.random.random()
        for x in range(w):
            u = (x + 0.5) / w * 2.0 - 1.0
            if u < s0 or u > s1: continue
            run = (u - s0) / max(s1 - s0, 1e-3)
            ends = min(1.0, run * 14.0) * min(1.0, (1.0 - run) * 7.0)
            # the brush runs dry towards the end of the stroke
            streak = 0.5 + 0.28 * np.sin(u * f1 + ph1) + 0.22 * np.sin(u * f2 + ph2)
            dryness = dry * run ** 1.5
            a = load * ends * min(1.0, max(0.0, (streak - dryness) * 4.0 + (1.0 - dry) * 1.2))
            if a <= 0.0: continue
            v = v0 + bow * (1.0 - u * u) + 0.012 * np.sin(u * 5.0 + ph3)
            cy = (v * 0.5 + 0.5) * h; rad = max(1.0, thick * h * 0.9)
            y0 = max(0, int(cy - rad * 2.5)); y1 = min(h - 1, int(cy + rad * 2.5))
            for y in range(y0, y1 + 1):
                d = (y + 0.5 - cy) / rad
                k = a * np.exp(-d * d)
                acc[y, x] += k; val[y, x] += k * shade
    for y in range(h):
        t = abs((y + 0.5) / h * 2.0 - 1.0)
        fade = min(1.0, (1.0 - t) / soft)
        fade = fade * fade * (3.0 - 2.0 * fade)
        for x in range(w):
            s = acc[y, x]
            if s > 0.0: val[y, x] /= s
            a = (1.0 - np.exp(-s * 1.9)) * fade
            acc[y, x] = a
            hgt[y, x] = a * (0.55 + 0.45 * t ** 4 + 0.3 * val[y, x])
    return acc, val, hgt


STAMP_W, STAMP_H, PER_KIND = 256, 80, 12
KINDS = ('flat', 'dry', 'soft', 'dab')


def make_stamps(seed=3):
    """(kind * PER_KIND, h, w, 3): flat = loaded brush, dry = broken, soft = blending brush, dab = short round-ended touch."""
    p = {'flat': (54, 0.42, 0.20, 0.10, 0.25), 'dry': (40, 0.95, 0.42, 0.10, 0.35), 'soft': (46, 0.30, 0.55, 0.75, 0.9), 'dab': (44, 0.22, 0.16, 0.12, 0.85)}
    out = np.zeros((len(KINDS) * PER_KIND, STAMP_H, STAMP_W, 3), np.float32)
    for i, k in enumerate(KINDS):
        n, dry, ragged, soft, taper = p[k]
        for j in range(PER_KIND):
            out[i * PER_KIND + j] = np.stack(_stamp(seed + i * 100 + j, STAMP_W, STAMP_H, n, dry, ragged, soft, taper), -1)
    return out


# ------------------------------------------------------------------ strokes

# columns: 0 azimuth/x, 1 elevation/y, 2 angle, 3 half length, 4 half width, 5 bend, 6..8 colour, 9 opacity, 10 stamp, 11 streak contrast, 12 flip
STROKE = 13


def strokes(x, y, angle, length, width, colour, opacity=1.0, kind='flat', bend=0.0, streak=0.05, rng=None):
    """Pack arrays into a stroke table. Angles in degrees, sizes are full length and width in the unit of x and y."""
    n = len(x); s = np.zeros((n, STROKE), np.float32)
    rng = rng or np.random.default_rng(1)
    s[:, 0] = x; s[:, 1] = y; s[:, 2] = np.asarray(angle) * D2R
    s[:, 3] = np.asarray(length) * 0.5; s[:, 4] = np.asarray(width) * 0.5; s[:, 5] = bend
    s[:, 6:9] = colour; s[:, 9] = opacity
    s[:, 10] = KINDS.index(kind) * PER_KIND + rng.integers(0, PER_KIND, n)
    s[:, 11] = streak; s[:, 12] = rng.integers(0, 4, n)
    return s


@nb.njit(cache=True, fastmath=True, inline='always')
def _lay(px, st, k, u, v, s, dens):
    """Blend one pixel of a stroke. u along, v across, both -1..1."""
    fl = int(s[12])
    if fl & 1: v = -v
    if fl & 2: u = -u
    H, W = st.shape[1], st.shape[2]
    fx = (u * 0.5 + 0.5) * W - 0.5; fy = (v * 0.5 + 0.5) * H - 0.5
    x0 = int(np.floor(fx)); y0 = int(np.floor(fy)); ax = fx - x0; ay = fy - y0
    x1 = min(max(x0 + 1, 0), W - 1); y1 = min(max(y0 + 1, 0), H - 1); x0 = min(max(x0, 0), W - 1); y0 = min(max(y0, 0), H - 1)
    w00 = (1 - ax) * (1 - ay); w10 = ax * (1 - ay); w01 = (1 - ax) * ay; w11 = ax * ay
    a = (st[k, y0, x0, 0] * w00 + st[k, y0, x1, 0] * w10 + st[k, y1, x0, 0] * w01 + st[k, y1, x1, 0] * w11) * s[9] * dens
    if a <= 0.002: return
    t = st[k, y0, x0, 1] * w00 + st[k, y0, x1, 1] * w10 + st[k, y1, x0, 1] * w01 + st[k, y1, x1, 1] * w11
    h = st[k, y0, x0, 2] * w00 + st[k, y0, x1, 2] * w10 + st[k, y1, x0, 2] * w01 + st[k, y1, x1, 2] * w11
    m = 1.0 + t * s[11]; q = 1.0 - a
    px[0] = px[0] * q + s[6] * m * a; px[1] = px[1] * q + s[7] * m * a; px[2] = px[2] * q + s[8] * m * a
    px[3] = px[3] * q + a; px[4] = px[4] * q + h * s[9] * dens


@nb.njit(cache=True, parallel=True, fastmath=True)
def paint_band(canvas, S, st, e_top, e_bot, mask):
    """Paint on a full-circle panorama. S in degrees. mask (h, w) or (1, 1): local density, clips strokes softly."""
    H, W = canvas.shape[0], canvas.shape[1]
    slabs = 32
    ppd = W / 360.0
    sinA = np.empty(W, np.float32); cosA = np.empty(W, np.float32)
    for i in range(W):
        a = (i + 0.5) / W * 2 * np.pi; sinA[i] = np.sin(a); cosA[i] = np.cos(a)
    use_mask = mask.shape[0] == H
    for b in nb.prange(slabs):
        bx0 = b * W // slabs; bx1 = (b + 1) * W // slabs
        for n in range(S.shape[0]):
            s = S[n]
            e = s[1] * D2R; a = s[0] * D2R; L = s[3] * D2R; w = s[4] * D2R
            R = (s[3] + s[4] * (1.0 + abs(s[5]))) * 1.02
            y0 = int(np.floor((e_top - (s[1] + R)) * ppd)); y1 = int(np.ceil((e_top - (s[1] - R)) * ppd))
            if y1 < 0 or y0 >= H: continue
            y0 = max(y0, 0); y1 = min(y1, H - 1)
            cm = np.cos(min(89.0, abs(s[1]) + R) * D2R)
            rx = min(180.0, R / max(cm, 0.02)) * ppd
            xc = s[0] * ppd
            ce, se, ca, sa = np.cos(e), np.sin(e), np.cos(a), np.sin(a)
            # centre, east and up at the stroke's centre; azimuth 0 = north (-z), 90 = east (+x)
            cx, cy, cz = ce * sa, se, -ce * ca
            Ex, Ez = ca, sa
            Ux, Uy, Uz = -se * sa, ce, se * ca
            ct, sn = np.cos(s[2]), np.sin(s[2])
            Tx, Ty, Tz = ct * Ex + sn * Ux, sn * Uy, ct * Ez + sn * Uz
            Bx, By, Bz = -sn * Ex + ct * Ux, ct * Uy, -sn * Ez + ct * Uz
            k = int(s[10])
            for wrap in (-W, 0, W):
                x0 = max(bx0, int(np.floor(xc - rx)) + wrap); x1 = min(bx1 - 1, int(np.ceil(xc + rx)) + wrap)
                if x1 < x0: continue
                for y in range(y0, y1 + 1):
                    el = (e_top - (y + 0.5) / ppd) * D2R
                    c, si = np.cos(el), np.sin(el)
                    for x in range(x0, x1 + 1):
                        dx, dz = c * sinA[x], -c * cosA[x]
                        g = dx * cx + si * cy + dz * cz
                        if g < 0.2: continue
                        u = (dx * Tx + si * Ty + dz * Tz) / (g * L)
                        if u < -1.0 or u > 1.0: continue
                        v = (dx * Bx + si * By + dz * Bz) / (g * w) - s[5] * (u * u - 0.33)
                        if v < -1.0 or v > 1.0: continue
                        d = mask[y, x] if use_mask else 1.0
                        if d > 0.0: _lay(canvas[y, x], st, k, u, v, s, d)


@nb.njit(cache=True, parallel=True, fastmath=True)
def paint_cap(canvas, S, st, radius_deg):
    """Same strokes on a square map around the zenith (equidistant). +x of the map = east, up on the map = north."""
    N = canvas.shape[0]; slabs = 16
    for b in nb.prange(slabs):
        by0 = b * N // slabs; by1 = (b + 1) * N // slabs
        for n in range(S.shape[0]):
            s = S[n]
            R = (s[3] + s[4] * (1.0 + abs(s[5]))) * 1.05
            z = 90.0 - s[1]
            if z - R > radius_deg * 1.42: continue
            e = s[1] * D2R; a = s[0] * D2R; L = s[3] * D2R; w = s[4] * D2R
            ce, se, ca, sa = np.cos(e), np.sin(e), np.cos(a), np.sin(a)
            px = (sa * z / radius_deg * 0.5 + 0.5) * N; py = (-ca * z / radius_deg * 0.5 + 0.5) * N
            rp = R / radius_deg * 0.5 * N * 1.4
            y0 = max(by0, int(py - rp)); y1 = min(by1 - 1, int(py + rp) + 1); x0 = max(0, int(px - rp)); x1 = min(N - 1, int(px + rp) + 1)
            if y1 < y0 or x1 < x0: continue
            cx, cy, cz = ce * sa, se, -ce * ca
            Ex, Ez = ca, sa
            Ux, Uy, Uz = -se * sa, ce, se * ca
            ct, sn = np.cos(s[2]), np.sin(s[2])
            Tx, Ty, Tz = ct * Ex + sn * Ux, sn * Uy, ct * Ez + sn * Uz
            Bx, By, Bz = -sn * Ex + ct * Ux, ct * Uy, -sn * Ez + ct * Uz
            k = int(s[10])
            for y in range(y0, y1 + 1):
                qy = ((y + 0.5) / N * 2 - 1) * radius_deg
                for x in range(x0, x1 + 1):
                    qx = ((x + 0.5) / N * 2 - 1) * radius_deg
                    r = np.sqrt(qx * qx + qy * qy) + 1e-6; zr = r * D2R; sz = np.sin(zr)
                    dx, dy, dz = qx / r * sz, np.cos(zr), qy / r * sz
                    g = dx * cx + dy * cy + dz * cz
                    if g < 0.2: continue
                    u = (dx * Tx + dy * Ty + dz * Tz) / (g * L)
                    if u < -1.0 or u > 1.0: continue
                    v = (dx * Bx + dy * By + dz * Bz) / (g * w) - s[5] * (u * u - 0.33)
                    if v < -1.0 or v > 1.0: continue
                    _lay(canvas[y, x], st, k, u, v, s, 1.0)


@nb.njit(cache=True, parallel=True, fastmath=True)
def paint_tile(canvas, S, st, size, mask, wrap):
    """Flat square map of `size` units with y down. wrap: strokes leaving one side come back on the other."""
    H, W = canvas.shape[0], canvas.shape[1]; slabs = 16; pp = W / size
    use_mask = mask.shape[0] == H
    for b in nb.prange(slabs):
        by0 = b * H // slabs; by1 = (b + 1) * H // slabs
        for n in range(S.shape[0]):
            s = S[n]; L, w = s[3] * pp, s[4] * pp
            R = L + w * (1 + abs(s[5]))
            ct, sn = np.cos(s[2]), np.sin(s[2]); k = int(s[10])
            for oy in ((-H, 0, H) if wrap else (0, 0, 0)):
                cy = s[1] * pp + oy
                y0 = max(by0, int(cy - R)); y1 = min(by1 - 1, int(cy + R) + 1)
                if y1 < y0: continue
                for ox in ((-W, 0, W) if wrap else (0, 0, 0)):
                    cx = s[0] * pp + ox
                    x0 = max(0, int(cx - R)); x1 = min(W - 1, int(cx + R) + 1)
                    for y in range(y0, y1 + 1):
                        qy = y + 0.5 - cy
                        for x in range(x0, x1 + 1):
                            qx = x + 0.5 - cx
                            u = (qx * ct - qy * sn) / L
                            if u < -1.0 or u > 1.0: continue
                            v = (qx * sn + qy * ct) / w - s[5] * (u * u - 0.33)
                            if v < -1.0 or v > 1.0: continue
                            d = mask[y, x] if use_mask else 1.0
                            if d > 0.0: _lay(canvas[y, x], st, k, u, v, s, d)
                    if not wrap: break
                if not wrap: break


NO_MASK = np.ones((1, 1), np.float32)

# ------------------------------------------------------------------ colour helpers

def rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def luma(c):
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


def mix(a, b, t):
    t = np.asarray(t)[..., None]; return a * (1 - t) + b * t


def smooth(a, b, x):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def jitter(c, rng, hue=0.02, value=0.02, sat=0.05):
    """Small painterly variation: value, saturation and a warm-cool shift per stroke."""
    n = len(c); l = luma(c)[:, None]
    c = l + (c - l) * (1 + rng.normal(0, sat, (n, 1)))
    c = c * (1 + rng.normal(0, value, (n, 1)))
    w = rng.normal(0, hue, (n, 1)); c = c + w * np.array([1.0, 0.1, -1.0], np.float32)
    g = rng.normal(0, hue * 0.5, (n, 1)); return np.clip(c + g * np.array([-0.5, 1.0, -0.5], np.float32), 0, 1).astype(np.float32)
