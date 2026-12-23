"""Hand-painted-look tileable texture library for Skymere.

Every layer is close to neutral so the world can tint it with vertex colour.
Writes textures/<name>.webp (albedo) and textures/<name>_n.webp (normal.x, normal.y, roughness).

    python tools/textures.py textures [name ...]
"""
import sys, os
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from numba import njit, prange

S = 1024
Y, X = np.mgrid[0:S, 0:S].astype(np.float32) / S


def rng(seed):
    return np.random.default_rng(seed)


def blur(a, s):
    if a.ndim == 3:
        return np.stack([blur(a[..., i], s) for i in range(a.shape[2])], -1)
    return ndi.gaussian_filter(a, s, mode='wrap')


def norm(a):
    lo, hi = np.percentile(a, .5), np.percentile(a, 99.5)
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)


def noise(seed, freq, octaves=5, gain=.5, aniso=(1, 1)):
    """Tileable fractal value noise in 0..1 made from wrapped smooth lattices."""
    r = rng(seed)
    out = np.zeros((S, S), np.float32)
    amp = 1
    fx, fy = freq * aniso[0], freq * aniso[1]
    for _ in range(octaves):
        nx, ny = max(1, int(round(fx))), max(1, int(round(fy)))
        if max(nx, ny) > S // 2:
            break
        g = r.random((ny, nx)).astype(np.float32)
        c = np.stack([Y * ny, X * nx])
        out += amp * ndi.map_coordinates(g, c, order=3, mode='grid-wrap')
        amp *= gain
        fx *= 2
        fy *= 2
    return norm(out)


def warp(img, dx, dy):
    c = np.stack([(Y * S + dy) % S, (X * S + dx) % S])
    if img.ndim == 3:
        return np.stack([ndi.map_coordinates(img[..., i], c, order=1, mode='grid-wrap') for i in range(img.shape[2])], -1)
    return ndi.map_coordinates(img, c, order=1, mode='grid-wrap')


@njit(parallel=True, fastmath=True)
def _kuwahara(a, r):
    h, w, _ = a.shape
    out = np.empty_like(a)
    for y in prange(h):
        for x in range(w):
            best = 1e9
            for q in range(4):
                sx = -r if q % 2 == 0 else 0
                sy = -r if q < 2 else 0
                m = np.zeros(3)
                m2 = 0.
                n = 0
                for j in range(sy, sy + r + 1):
                    for i in range(sx, sx + r + 1):
                        p = a[(y + j) % h, (x + i) % w]
                        l = 0.
                        for k in range(3):
                            m[k] += p[k]
                            l += p[k]
                        m2 += l * l
                        n += 1
                s = (m[0] + m[1] + m[2])
                v = m2 / n - (s / n) ** 2
                if v < best:
                    best = v
                    for k in range(3):
                        out[y, x, k] = m[k] / n
    return out


def painterly(a, r=5):
    """Kuwahara filter: turns noise into flat brush dabs with crisp edges."""
    return _kuwahara(a.astype(np.float32), r)


def hsv_shift(rgb, dh, ds, dv):
    """Cheap hue shift between warm (dh>0) and cool (dh<0), arrays allowed."""
    lum = rgb.mean(-1, keepdims=True)
    out = lum + (rgb - lum) * (1 + np.expand_dims(ds, -1))
    warm = np.array([.10, .015, -.12], np.float32)
    return np.clip(out * (1 + np.expand_dims(dv, -1)) * (1 + np.expand_dims(dh, -1) * warm * 1.8), 0, 1)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def curvature(h, s=2.5):
    """Positive on ridges, negative in creases: the source of painted edge light."""
    return h - blur(h, s)


def normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = 1 / np.sqrt(dx * dx + dy * dy + 1)
    return -dx * n, dy * n   # image y runs down, texture v runs up


def save(out, name, alb, h, rough, strength=6., alpha=None, mean=None, q=88):
    alb = np.clip(alb, 0, 1)
    if mean is not None:
        lin = alb ** 2.2
        alb = np.clip(lin * (mean / lin.mean()), 0, 1) ** (1 / 2.2)
    a = (alb * 255 + .5).astype(np.uint8)
    if alpha is not None:
        im = Image.fromarray(np.dstack([a, (np.clip(alpha, 0, 1) * 255).astype(np.uint8)]), 'RGBA')
    else:
        im = Image.fromarray(a)
    im.save(f'{out}/{name}.webp', quality=q, method=6)
    nx, ny = normal(h, strength)
    p = np.dstack([nx * .5 + .5, ny * .5 + .5, np.clip(np.broadcast_to(np.asarray(rough, np.float32), h.shape), 0, 1)])
    Image.fromarray((p * 255 + .5).astype(np.uint8)).save(f'{out}/{name}_n.webp', quality=q + 4, method=6)
    print(name, os.path.getsize(f'{out}/{name}.webp') // 1024, os.path.getsize(f'{out}/{name}_n.webp') // 1024, 'KB')


# ---------------------------------------------------------------- block layouts
def courses(seed, rows, cols, hvar=.25, wvar=.3, gap=.006, rad=.018, wob=.004, wobf=9):
    """Coursed masonry. Returns signed distance to block edge (positive inside), id, local u, v."""
    r = rng(seed)
    hs = 1 + r.uniform(-hvar, hvar, rows)
    ys = np.concatenate([[0], np.cumsum(hs / hs.sum())])
    x = (X + (noise(seed + 50, wobf, 3) - .5) * wob * 2) % 1
    y = (Y + (noise(seed + 51, wobf, 3) - .5) * wob * 2) % 1
    d = np.full((S, S), -1, np.float32)
    ident = np.zeros((S, S), np.int32)
    lu = np.zeros((S, S), np.float32)
    lv = np.zeros((S, S), np.float32)
    row = np.clip(np.searchsorted(ys, y.ravel(), 'right').reshape(S, S) - 1, 0, rows - 1)
    k = 0
    for i in range(rows):
        m = row == i
        n = cols if np.isscalar(cols) else r.integers(cols[0], cols[1] + 1)
        ws = 1 + r.uniform(-wvar, wvar, n)
        xs = np.concatenate([[0], np.cumsum(ws / ws.sum())])
        off = (i % 2) * .5 / n + r.uniform(-.12, .12) / n
        xx = (x[m] + off) % 1
        c = np.clip(np.searchsorted(xs, xx, 'right') - 1, 0, n - 1)
        x0, x1 = xs[c], xs[c + 1]
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 - gap
        cy, hh = (ys[i] + ys[i + 1]) / 2, (ys[i + 1] - ys[i]) / 2 - gap
        qx, qy = np.abs(xx - cx) - hw + rad, np.abs(y[m] - cy) - hh + rad
        sd = rad - (np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0))
        d[m] = sd
        ident[m] = k + c
        lu[m] = (xx - cx) / hw
        lv[m] = (y[m] - cy) / hh
        k += n
    return d, ident, lu, lv, k


def voronoi(seed, n, jitter_rows=None, metric=(1, 1), relax=2):
    """Periodic voronoi: f1, edge distance, id."""
    r = rng(seed)
    p = r.random((n, 2))
    m = np.array(metric, float)
    q = np.stack([X.ravel(), Y.ravel()], 1)
    for _ in range(relax):   # Lloyd steps on a coarse grid
        g = np.stack(np.meshgrid(np.arange(128) / 128, np.arange(128) / 128), -1).reshape(-1, 2)
        t = cKDTree(p % 1 * m, boxsize=m)
        _, i = t.query(g * m)
        for j in range(n):
            s = g[i == j]
            if len(s):
                dlt = (s - p[j] + .5) % 1 - .5
                p[j] = (p[j] + dlt.mean(0)) % 1
    t = cKDTree(p % 1 * m, boxsize=m)
    dd, ii = t.query(q * m, k=3)
    a, b = p[ii[:, 0]], p[ii[:, 1]]
    ab = ((b - a + .5) % 1 - .5) * m
    qa = ((q - a + .5) % 1 - .5) * m
    L = np.linalg.norm(ab, axis=1) + 1e-9
    edge = L / 2 - (qa * ab).sum(1) / L
    c, e = p[ii[:, 0]], p[ii[:, 2]]
    ac = ((e - c + .5) % 1 - .5) * m
    L2 = np.linalg.norm(ac, axis=1) + 1e-9
    edge = np.minimum(edge, L2 / 2 - (qa * ac).sum(1) / L2)
    return dd[:, 0].reshape(S, S), edge.reshape(S, S).astype(np.float32), ii[:, 0].reshape(S, S), p


def perid(ident, n, seed, lo=-1, hi=1):
    return rng(seed).uniform(lo, hi, n).astype(np.float32)[ident]


def lerp(a, b, t):
    if np.ndim(t) == 2:
        t = t[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def paint_stone(d, ident, n, seed, lv, base, mortar, bevel, contrast=1., speckle=1., warm=.35):
    """Shared recipe: block body, chiselled face, bright worn edges, dark creases."""
    face = noise(seed + 1, 7, 5)
    chisel = noise(seed + 2, 34, 3, aniso=(1.0, .35))
    pits = smooth(.80, .93, noise(seed + 3, 40, 2))
    inside = smooth(0, bevel, d)
    tiltx, tilty = perid(ident, n, seed + 4), perid(ident, n, seed + 5)
    h = inside * (.72 + .12 * perid(ident, n, seed + 6)) + inside * (face - .5) * .22 + inside * (chisel - .5) * .06 * contrast
    h += inside * (tilty * lv * .06) - pits * inside * .06
    alb = np.ones((S, S, 3), np.float32) * np.array(base, np.float32)
    dv = perid(ident, n, seed + 7) * .13 * contrast + (face - .5) * .30 * contrast + (chisel - .5) * .12 * contrast
    dh = perid(ident, n, seed + 8) * warm + (noise(seed + 9, 3, 3) - .5) * warm
    alb = hsv_shift(alb, dh, np.zeros_like(dv), dv)
    alb *= (1 - .10 * lv[..., None] * 1)                 # soft top-lit gradient inside each block
    alb = painterly(alb + (noise(seed + 10, 60, 2) - .5)[..., None] * .09, 6)
    alb *= (1 - .2 * pits * speckle)[..., None]
    edge = np.exp(-((d - bevel * .75) / (bevel * .55)) ** 2) * smooth(.25, .7, noise(seed + 11, 14, 3))
    up = smooth(-.2, -1, lv) * .8 + .35
    alb = alb + (edge * up * .20)[..., None] * np.array([1.0, .97, .88])
    crease = 1 - smooth(-.002, bevel * .8, d)
    alb = lerp(alb, np.array(mortar, np.float32) * (0.8 + .4 * noise(seed + 12, 30, 3))[..., None], smooth(.0, 1, crease) * .92)
    rough = .82 - .12 * edge + .1 * crease - .08 * (face - .5)
    return alb, h, rough


# ---------------------------------------------------------------- layers
def ashlar(o):
    d, i, u, v, n = courses(11, 7, (4, 5), .22, .28, .0045, .012, .0035)
    a, h, r = paint_stone(d, i, n, 100, v, (.80, .775, .735), (.42, .38, .38), .014)
    crack = smooth(.018, .004, np.abs(noise(131, 4, 5) - .5)) * smooth(.62, .8, noise(132, 3, 2))
    a *= (1 - .45 * crack)[..., None]
    save(o, 'stone', a, h - crack * .25, r, 9, mean=.50)


def rubble(o):
    f, e, i, p = voronoi(21, 58, metric=(1, 1.45))
    e = e + (noise(23, 26, 3) - .5) * .012
    lv = ((Y - p[i][..., 1] + .5) % 1 - .5) * 10
    a, h, r = paint_stone(e - .006, i, 58, 200, np.clip(lv, -1, 1), (.70, .675, .65), (.30, .275, .29), .022, 1.35, warm=.5)
    save(o, 'rubble', a, h, r, 11, mean=.38)


def brick(o):
    d, i, u, v, n = courses(31, 14, 6, .06, .10, .0042, .007, .0028, 12)
    a, h, r = paint_stone(d, i, n, 300, v, (.76, .72, .69), (.62, .58, .55), .008, 1.5, .6, .5)
    save(o, 'brick', a, h, r, 7, mean=.42)


def marble(o):
    d, i, u, v, n = courses(41, 4, 2, 0, 0, .0016, .003, 0)
    n1 = noise(42, 3, 6)
    w = (noise(43, 4, 5) - .5) * 160
    w2 = (noise(44, 4, 5) - .5) * 160
    vein = np.exp(-np.abs(warp(n1, w, w2) - .5) * 42)
    fine = np.exp(-np.abs(warp(noise(45, 6, 5), w2, w) - .5) * 70) * .5
    a = np.ones((S, S, 3), np.float32) * np.array([.93, .915, .885])
    a = hsv_shift(a, perid(i, n, 46) * .22, np.zeros((S, S)), perid(i, n, 47) * .045 + (n1 - .5) * .07)
    a = lerp(a, [.66, .60, .64], np.clip(vein * .55 + fine * .35, 0, .75))
    a = lerp(a, [.86, .70, .42], np.clip(vein ** 4 * .8, 0, 1) * smooth(.55, .75, noise(48, 3, 2)))
    a = painterly(a, 3)
    ed = smooth(0, .005, d)
    a = a * (.62 + .38 * ed)[..., None] + (np.exp(-((d - .006) / .003) ** 2) * .06)[..., None]
    save(o, 'marble', a, ed + n1 * .03, .30 + .18 * vein + .3 * (1 - ed), 4, mean=.68)


def plaster(o):
    st = noise(51, 5, 5, aniso=(1.6, .8))
    tr = noise(52, 22, 4, aniso=(1.0, .45))
    a = np.ones((S, S, 3), np.float32) * np.array([.88, .855, .80])
    a = hsv_shift(a, (noise(53, 3, 3) - .5) * .8, np.zeros((S, S)), (st - .5) * .20 + (tr - .5) * .15)
    a = painterly(a + (noise(54, 70, 2) - .5)[..., None] * .06, 7)
    crack = smooth(.012, .002, np.abs(warp(noise(55, 5, 4), (tr - .5) * 40, (st - .5) * 40) - .5)) * smooth(.58, .72, noise(56, 3, 2))
    chip = smooth(.80, .84, noise(57, 6, 4))
    a *= (1 - .42 * crack)[..., None]
    a = lerp(a, np.array([.62, .55, .49]) * (.85 + .3 * tr)[..., None], chip * .85)
    rim = np.clip(curvature(chip, 4), -1, 1)
    a = a - (np.clip(rim, 0, 1) * .25)[..., None] + (np.clip(-rim, 0, 1) * .16)[..., None]
    h = tr * .35 + st * .3 - crack * .35 - chip * .55
    save(o, 'plaster', a, h, .88 - .06 * st, 4.5, mean=.66)


def wood(o, name, seed, n, gap, tone, nails=True, across=True, mean=.36):
    """Planks run along v; u crosses them."""
    r = rng(seed)
    x = (X + (noise(seed + 1, 3, 3, aniso=(1, .7)) - .5) * .010) % 1
    ws = 1 + r.uniform(-.3, .3, n)
    xs = np.concatenate([[0], np.cumsum(ws / ws.sum())])
    c = np.clip(np.searchsorted(xs, x.ravel(), 'right').reshape(S, S) - 1, 0, n - 1)
    d = np.minimum(x - xs[c], xs[c + 1] - x)
    ident = c.copy()
    cnt = n
    vv = np.ones((S, S), np.float32)
    if across:   # butt joints, one or two per plank
        for j in range(n):
            m = c == j
            cut = r.random()
            y = (Y[m] - cut) % 1
            two = r.random() < .5
            if two:
                y2 = np.minimum(y % .5, .5 - y % .5)
                ident[m] = np.where(y > .5, cnt, j)
                cnt += 1
            else:
                y2 = np.minimum(y, 1 - y)
            vv[m] = y2
            d[m] = np.minimum(d[m], y2)
    d = d - gap
    phase = perid(ident, cnt, seed + 2, 0, 200)
    lane = noise(seed + 3, 5, 4, aniso=(5.5, .5))
    fine = noise(seed + 4, 30, 3, aniso=(3.2, .11))
    knots = np.zeros((S, S), np.float32)
    kx = np.zeros((S, S), np.float32)
    for _ in range(int(n * 1.3)):
        px, py = r.random(2)
        ddx = ((X - px + .5) % 1 - .5) * 1.0
        ddy = ((Y - py + .5) % 1 - .5) * .42
        q = np.hypot(ddx, ddy)
        knots += np.exp(-(q / .010) ** 2)
        kx += np.exp(-(q / .035) ** 2)
    ring = .5 + .5 * np.sin((lane * 9 + kx * 5 + phase) * 6.283)
    body = smooth(0, .010, d)
    a = np.ones((S, S, 3), np.float32) * np.array(tone, np.float32)
    dv = perid(ident, cnt, seed + 5) * .20 + (ring - .5) * .26 + (fine - .5) * .28
    a = hsv_shift(a, perid(ident, cnt, seed + 6) * .5 + (lane - .5) * .5, np.zeros_like(dv), dv)
    a = painterly(a, 4)
    a *= (1 - .55 * np.clip(knots, 0, 1))[..., None]
    edge = np.exp(-((d - .008) / .005) ** 2) * smooth(.3, .7, noise(seed + 7, 9, 3))
    a = a + (edge * .17)[..., None] * np.array([1, .9, .72])
    a = lerp(a, [.12, .085, .075], (1 - smooth(-.002, .006, d)) * .93)
    h = body * .7 + body * (ring - .5) * .12 + body * (fine - .5) * .16 - np.clip(knots, 0, 1) * .15 + perid(ident, cnt, seed + 8) * .06 * body
    rough = .78 - .1 * edge
    if nails and across:
        nail = smooth(.0052, .0035, np.hypot(vv - .018, (x - (xs[c] + xs[c + 1]) / 2)))
        a = lerp(a, [.24, .23, .26], nail)
        h += nail * .22
        rough -= nail * .3
    save(o, name, a, h, rough, 7, mean=mean)


def scales(o):
    """Overlapping U-shaped roof slates, 10 rows x 8."""
    rows, cols = 12, 8
    r = rng(61)
    h = np.zeros((S, S), np.float32)
    ident = np.zeros((S, S), np.int32)
    prox = np.full((S, S), 1.0, np.float32)
    loc = np.zeros((S, S), np.float32)
    wx = (noise(62, 8, 3) - .5) * .006
    wy = (noise(63, 8, 3) - .5) * .006
    x0, y0 = (X + wx) % 1, (Y + wy) % 1
    best = np.full((S, S), -1, np.float32)
    for k in range(rows):
        for ox in range(cols):
            cx = (ox + (k % 2) * .5 + .5 + r.uniform(-.05, .05)) / cols
            cy = (k + .5) / rows
            jy = r.uniform(-.09, .09) / rows
            dx = ((x0 - cx + .5) % 1 - .5) * cols            # -.5 .. .5 across
            dy = ((y0 - cy - jy + .5) % 1 - .5) * rows        # down the slope
            w = .49
            body = np.where(dy < .28, w - np.abs(dx), w - np.hypot(dx, (dy - .28) * .72))
            m = (body > 0) & (dy > -1.05) & (dy < 1.0)
            lift = .45 + dy * .42                             # lower end sits higher
            z = np.where(m, lift, -1)
            top = z > best
            best = np.where(top, z, best)
            ident = np.where(top & m, k * cols + ox, ident)
            prox = np.where(top & m, body, prox)
            loc = np.where(top & m, dy, loc)
    n = rows * cols
    body = smooth(0, .07, prox)
    grain = noise(64, 30, 3, aniso=(2.4, .5))
    a = np.ones((S, S, 3), np.float32) * np.array([.72, .71, .73])
    a = hsv_shift(a, perid(ident, n, 65) * .55, np.zeros((S, S)), perid(ident, n, 66) * .22 + (grain - .5) * .22 + (noise(67, 4, 4) - .5) * .2)
    a = painterly(a, 5)
    a *= (np.clip(.60 + .52 * smooth(-.75, .45, loc), 0, 1.15))[..., None]       # shade under the row above
    ed = np.exp(-((prox - .055) / .035) ** 2) * smooth(-.1, .5, loc)
    a += (ed * .22 * smooth(.2, .6, noise(68, 12, 3)))[..., None]
    a *= (.35 + .65 * smooth(-.01, .035, prox))[..., None]
    h = np.clip(best, 0, 1) * .8 + body * .16 + (grain - .5) * .05
    save(o, 'scales', a, h, .56 + .2 * (1 - body) + .12 * (grain - .5), 9, mean=.36)


def shingles(o):
    rows, seed = 9, 71
    r = rng(seed)
    y = (Y + (noise(72, 6, 3) - .5) * .008) % 1
    x = (X + (noise(73, 6, 3) - .5) * .008) % 1
    row = np.floor(y * rows).astype(int) % rows
    fy = (y * rows) % 1
    ident = np.zeros((S, S), np.int32)
    prox = np.zeros((S, S), np.float32)
    drop = np.zeros((S, S), np.float32)
    k = 0
    for i in range(rows):
        m = row == i
        n = int(r.integers(8, 11))
        ws = 1 + r.uniform(-.3, .3, n)
        xs = np.concatenate([[0], np.cumsum(ws / ws.sum())])
        xx = (x[m] + r.random()) % 1
        c = np.clip(np.searchsorted(xs, xx, 'right') - 1, 0, n - 1)
        ln = r.uniform(.80, .99, n)[c]
        side = np.minimum(xx - xs[c], xs[c + 1] - xx) * rows
        prox[m] = np.minimum(side - .02, ln - fy[m])
        drop[m] = ln
        ident[m] = k + c
        k += n
    body = smooth(0, .05, prox)
    grain = noise(74, 26, 4, aniso=(3, .32))
    a = np.ones((S, S, 3), np.float32) * np.array([.74, .71, .69])
    a = hsv_shift(a, perid(ident, k, 75) * .6, np.zeros((S, S)), perid(ident, k, 76) * .24 + (grain - .5) * .34)
    a = painterly(a, 5)
    a *= (.52 + .55 * smooth(0, .75, fy))[..., None]
    ed = np.exp(-((prox - .05) / .035) ** 2) * smooth(.3, .8, fy)
    a += (ed * .2 * smooth(.2, .6, noise(77, 12, 3)))[..., None] * np.array([1, .95, .85])
    a *= (.28 + .72 * smooth(-.03, .03, prox))[..., None]
    h = body * (.35 + .45 * fy) + (grain - .5) * .1 * body + perid(ident, k, 78) * .06 * body
    save(o, 'shingles', a, h, .78, 9, mean=.36)


def cobble(o):
    f, e, i, p = voronoi(81, 110, relax=5)
    lv = np.clip(((Y - p[i][..., 1] + .5) % 1 - .5) * 16, -1, 1)
    e = e + (noise(82, 24, 2) - .5) * .006
    a, h, r = paint_stone(e - .004, i, 110, 800, lv * .4, (.72, .70, .69), (.27, .26, .25), .02, 1.1, .5, .45)
    dome = np.sqrt(np.clip(e / .05, 0, 1))
    moss = smooth(.55, .75, noise(83, 4, 4)) * (1 - smooth(0, .02, e - .004))
    a = lerp(a, [.34, .40, .22], moss * .8)
    save(o, 'cobble', a, h * .45 + dome * .5, r - .12, 10, mean=.36)


def rock(o):
    """Layered, faceted cliff: big planes, strata, painted ledge light."""
    wx, wy = (noise(91, 3, 5) - .5) * 210, (noise(92, 3, 5) - .5) * 150
    f, e, i, p = voronoi(93, 26, metric=(1.7, 1), relax=1)
    f2, e2, i2, p2 = voronoi(94, 90, metric=(1.8, 1), relax=1)
    tilt = (perid(i, 26, 95) * ((X - p[i][..., 0] + .5) % 1 - .5) + perid(i, 26, 96) * ((Y - p[i][..., 1] + .5) % 1 - .5)) * 3
    tilt2 = (perid(i2, 90, 97) * ((X - p2[i2][..., 0] + .5) % 1 - .5) + perid(i2, 90, 98) * ((Y - p2[i2][..., 1] + .5) % 1 - .5)) * 4
    big = tilt + perid(i, 26, 99) * .22 + smooth(0, .05, e) * .3
    small = tilt2 + perid(i2, 90, 90) * .10 + smooth(0, .02, e2) * .14
    h = warp(norm(big) * .8 + norm(small) * .35, wx, wy)
    strata = noise(191, 9, 4, aniso=(.35, 2.4))
    h = norm(h + strata * .28 + noise(192, 12, 5) * .22)
    tone = blur(h, 1.5)
    a = lerp([.40, .385, .43], [.80, .765, .72], smooth(.1, .9, tone))
    a = hsv_shift(a, (noise(193, 3, 4) - .5) * 1.1 + (strata - .5) * .4, np.zeros((S, S)), (noise(194, 20, 4) - .5) * .28)
    a = painterly(a, 7)
    dy = np.roll(h, 3, 0) - np.roll(h, -3, 0)             # faces that look up catch light
    a += (np.clip(-dy, 0, .2) * 1.5)[..., None] * np.array([1, .95, .84]) - (np.clip(dy, 0, .2) * 1.1)[..., None]
    c = curvature(h, 6)
    a += (np.clip(c, 0, .2) * 1.0)[..., None] - (np.clip(-c, 0, .2) * 1.7)[..., None]
    save(o, 'rock', a, h, .86 - .1 * h, 14, mean=.34)


def strokes(seed, n, L, W, col_a, col_b, base, angle=0, spread=.5):
    """Dense short painted blades, drawn wrapped at 1x."""
    r = rng(seed)
    im = Image.fromarray((np.ones((S, S, 3)) * np.array(base) * 255).astype(np.uint8))
    hm = Image.new('L', (S, S), 40)
    d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
    clump = noise(seed + 1, 6, 4)
    for k in range(n):
        x, y = r.uniform(0, S, 2)
        t = k / n
        a = angle + r.normal(0, spread) - np.pi / 2
        l = L * r.uniform(.6, 1.4)
        w = W * r.uniform(.6, 1.3)
        q = np.clip(clump[int(y), int(x)] * .75 + r.uniform(-.15, .35) * (0.4 + t), 0, 1)
        c = np.array(col_a) * (1 - q) + np.array(col_b) * q
        c = tuple(int(v) for v in np.clip(c * (.72 + .4 * t) * 255, 0, 255))
        ex, ey = x + np.cos(a) * l, y + np.sin(a) * l
        px, py = -np.sin(a) * w, np.cos(a) * w
        mx, my = (x + ex) / 2 + px * .8, (y + ey) / 2 + py * .8
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -L * 2 < x + ox < S + L * 2 and -L * 2 < y + oy < S + L * 2:
                    pts = [(x + ox - px, y + oy - py), (mx + ox - px * .7, my + oy - py * .7), (ex + ox, ey + oy), (mx + ox + px * .7, my + oy + py * .7), (x + ox + px, y + oy + py)]
                    d.polygon(pts, fill=c)
                    dh.polygon(pts, fill=int(60 + 190 * t))
    return np.asarray(im, np.float32) / 255, np.asarray(hm, np.float32) / 255


def grass(o):
    a, h = strokes(1010, 15000, 34, 4.2, (.36, .47, .24), (.82, .86, .46), (.24, .31, .20), 0, .75)
    a = hsv_shift(a, (noise(1011, 3, 4) - .5) * 1.0, np.zeros((S, S)), (noise(1012, 4, 4) - .5) * .36)
    save(o, 'grass', painterly(a, 2), blur(h, 1) * .7 + noise(1013, 5, 4) * .5, .88 - .1 * h, 5, mean=.40)


def thatch(o):
    a, h = strokes(1020, 11000, 90, 3.4, (.50, .40, .27), (.93, .82, .56), (.30, .23, .17), np.pi, .13)
    band = (Y * 4) % 1
    a *= (.62 + .5 * smooth(0, .5, band))[..., None]
    save(o, 'thatch', painterly(a, 2), blur(h, 1) * .7 + band * .8, .92, 6, mean=.42)


def metal(o):
    f, e, i, p = voronoi(121, 210, relax=3)
    dent = norm(-f)
    sc = noise(122, 40, 3, aniso=(.25, 2.5))
    pat = noise(123, 4, 5)
    a = np.ones((S, S, 3), np.float32) * .86
    a = hsv_shift(a, (pat - .5) * .9, np.zeros((S, S)), (dent - .5) * .16 + (sc - .5) * .12 + (pat - .5) * .28)
    a = painterly(a, 4)
    save(o, 'metal', a, dent * .5 + pat * .3 + sc * .05, .34 + .26 * (1 - pat) + .1 * (sc - .5), 3.2, mean=.62)


def scroll_lines(n=4, SS=2):
    """Interlaced scrollwork drawn once and mirrored so it tiles and reads as ornament."""
    H = S * SS // 2
    im = Image.new('L', (H, H), 0)
    d = ImageDraw.Draw(im)

    def curve(pts, w0, w1):
        for k, (x, y) in enumerate(pts):
            w = (w0 + (w1 - w0) * k / len(pts)) * SS
            d.ellipse([x * H - w, y * H - w, x * H + w, y * H + w], fill=255)

    def spiral(cx, cy, r0, turns, a0, sgn, w0=11, w1=5):
        t = np.linspace(0, 1, 900)
        r = r0 * (1 - t) ** .85 + .004
        a = a0 + sgn * t * turns * 6.283
        curve(np.stack([cx + np.cos(a) * r, cy + np.sin(a) * r], 1), w0, w1)
        d.ellipse([cx * H - 20 * SS, cy * H - 20 * SS, cx * H + 20 * SS, cy * H + 20 * SS], fill=255)
    spiral(.36, .36, .27, 1.6, .8, 1)
    spiral(.74, .70, .21, 1.5, 3.9, -1)
    spiral(.76, .24, .15, 1.3, 2.4, 1, 9, 4)
    spiral(.22, .78, .15, 1.3, 5.4, -1, 9, 4)
    t = np.linspace(0, 1, 1500)
    curve(np.stack([t, .5 + .43 * np.sin(t * 6.283 + .7) * (1 - .25 * t)], 1), 9, 9)

    def leafs(x, y, a, L):
        for s in np.linspace(0, 1, 90):
            w = np.sin(s * np.pi) ** .8 * L * .30 * H
            cx, cy = (x + np.cos(a) * s * L) * H, (y + np.sin(a) * s * L) * H
            d.ellipse([cx - w, cy - w, cx + w, cy + w], fill=255)
    for x, y, a, L in [(.60, .46, -.6, .15), (.42, .66, 2.2, .14), (.12, .52, 1.9, .13), (.90, .50, -1.2, .14), (.52, .12, .3, .14), (.5, .9, -2.7, .14), (.06, .2, -1.3, .13), (.95, .88, 1.2, .1)]:
        leafs(x, y, a, L)
    im = im.resize((S // 2, S // 2), Image.LANCZOS)
    q = np.asarray(im, np.float32) / 255
    q = np.block([[q, q[:, ::-1]], [q[::-1], q[::-1, ::-1]]])
    return q


def filigree(o):
    m = scroll_lines() > .5
    dist = ndi.distance_transform_edt(np.tile(m, (2, 2)))[S // 2:S // 2 + S, S // 2:S // 2 + S] if False else ndi.distance_transform_edt(m)
    round_ = np.sqrt(np.clip(dist / 11, 0, 1))
    bed = noise(141, 30, 3)
    h = round_ * .9 + bed * .05
    a = lerp([.36, .32, .33], [.93, .90, .84], smooth(0, .5, round_))
    a = hsv_shift(a, (noise(142, 4, 3) - .5) * .5, np.zeros((S, S)), (noise(143, 12, 4) - .5) * .25)
    a += (np.exp(-((round_ - .75) / .18) ** 2) * .10)[..., None]
    sh = np.clip(blur(m.astype(np.float32), 7) - m, 0, 1)
    a *= (1 - .6 * sh)[..., None]
    save(o, 'filigree', painterly(a, 2), h, .30 + .45 * (1 - round_), 9, mean=.50)


def cloth(o):
    fold = noise(151, 3, 4, aniso=(2.2, .4))
    wv = (np.sin(X * 6.283 * 128) * np.sin(Y * 6.283 * 128))
    a = np.ones((S, S, 3), np.float32) * .84
    a = hsv_shift(a, (noise(152, 3, 3) - .5) * .6, np.zeros((S, S)), (fold - .5) * .38 + (noise(153, 16, 3) - .5) * .14)
    a = painterly(a, 6) * (1 + wv * .035)[..., None]
    save(o, 'cloth', a, fold * .9 + wv * .018, .86 - .1 * fold, 5, mean=.56)


def crystal(o):
    f, e, i, p = voronoi(161, 22, metric=(1.8, 1), relax=1)
    g = (perid(i, 22, 162) * ((X - p[i][..., 0] + .5) % 1 - .5) + perid(i, 22, 163) * ((Y - p[i][..., 1] + .5) % 1 - .5)) * 3
    st = warp(noise(164, 6, 5, aniso=(.6, 1.6)), (noise(165, 4, 3) - .5) * 120, 0)
    h = norm(g + perid(i, 22, 166) * .25)
    a = np.ones((S, S, 3), np.float32) * .70
    a = hsv_shift(a, -(st - .5) * .8, np.zeros((S, S)), (h - .5) * .35 + (st - .5) * .5)
    a = painterly(a, 6)
    a += (np.exp(-np.abs(e) / .006) * .35)[..., None] + (smooth(.75, .95, st) * .2)[..., None]
    save(o, 'crystal', a, h, .12 + .2 * (1 - st), 5, mean=.5)


def glass(o):
    """Diamond quarrels in lead, neutral so vertex colour sets the glow."""
    nx, ny = 6, 4
    u, v = X * nx + Y * ny, X * nx - Y * ny
    d = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1))
    ident = (np.floor(u).astype(int) * 7 + np.floor(v).astype(int) * 13) % 61
    sw = noise(171, 9, 4)
    a = np.ones((S, S, 3), np.float32) * .82
    a = hsv_shift(a, perid(ident, 61, 172) * .7, np.zeros((S, S)), perid(ident, 61, 173) * .24 + (sw - .5) * .3)
    a = painterly(a, 4)
    lead = 1 - smooth(.035, .06, d)
    a = lerp(a, [.10, .09, .10], lead)
    h = smooth(.10, .02, d) * .6 + perid(ident, 61, 174) * .06 * (u % 1) + sw * .06
    save(o, 'glass', a, h, .12 + .5 * lead + .08 * sw, 6, mean=.44)


def stained(o):
    f, e, i, p = voronoi(181, 95, relax=2)
    r = rng(182)
    pal = np.array([[.95, .30, .28], [.98, .72, .25], [.28, .55, .98], [.30, .85, .80], [.70, .36, .95], [.98, .92, .72], [.95, .48, .66], [.35, .80, .42]])
    c = pal[r.integers(0, len(pal), 95)][i].astype(np.float32)
    c = c * .62 + .38
    sw = noise(183, 12, 4)
    c = c * (.78 + .4 * sw)[..., None] * (1 + perid(i, 95, 184) * .16)[..., None]
    lead = 1 - smooth(.0035, .0075, e)
    c = lerp(painterly(c, 4), [.07, .06, .08], lead)
    save(o, 'stained', c, smooth(.016, .004, e) * .6 + sw * .1, .15 + .5 * lead, 6, mean=.42)


def dirt(o):
    b = noise(201, 5, 6)
    peb_f, e, i, p = voronoi(202, 160, relax=0)
    keep = perid(i, 160, 203, 0, 1) > .62
    rad = perid(i, 160, 204, .010, .024)
    peb = smooth(rad, rad * .55, peb_f) * keep
    a = lerp([.58, .50, .42], [.84, .77, .66], b)
    a = hsv_shift(a, (noise(205, 4, 3) - .5) * .7, np.zeros((S, S)), (noise(206, 26, 4) - .5) * .22)
    a = painterly(a, 6)
    a = lerp(a, np.array([.84, .81, .77]) * (.85 + .3 * perid(i, 160, 207, 0, 1))[..., None], peb * .8)
    a *= (1 - .3 * np.clip(blur(peb, 5) - peb, 0, 1))[..., None]
    save(o, 'dirt', a, b * .5 + peb * .5 + noise(208, 30, 3) * .1, .92 - .15 * peb, 6, mean=.42)


def bark(o):
    w = (noise(211, 4, 4, aniso=(1, .5)) - .5)
    x = X + w * .12
    rid = np.abs(np.sin((x * 9 + noise(212, 3, 3, aniso=(1.2, .8)) * 1.6) * np.pi))
    rid = rid ** .7
    br = noise(213, 10, 4, aniso=(1.6, .6))
    crackh = smooth(.35, .6, noise(214, 9, 3, aniso=(1, 1.5)))
    h = norm(rid * (.6 + .4 * crackh) + br * .5)
    a = lerp([.26, .21, .21], [.80, .72, .62], smooth(.05, 1, h))
    a = hsv_shift(a, (noise(215, 3, 4) - .5) * .9, np.zeros((S, S)), (br - .5) * .2)
    a = painterly(a, 5) + (np.clip(curvature(h, 5), 0, .3) * .7)[..., None]
    save(o, 'bark', a, h, .86, 12, mean=.32)


def plain(o):
    a = np.ones((S, S, 3), np.float32) * .84
    s = noise(221, 6, 5)
    a = hsv_shift(a, (noise(222, 3, 3) - .5) * .5, np.zeros((S, S)), (s - .5) * .18)
    save(o, 'plain', painterly(a, 6), s * .3, .6 + .15 * (s - .5), 2, mean=.62)


def lava(o):
    f, e, i, p = voronoi(231, 34, relax=1)
    w = noise(232, 6, 5)
    e = warp(e, (w - .5) * 60, (noise(233, 6, 4) - .5) * 60)
    hot = 1 - smooth(.004, .055, e)
    a = lerp([.10, .07, .09], [1, .92, .65], hot) * (.8 + .4 * w)[..., None]
    save(o, 'lava', a, smooth(0, .06, e) + w * .2, .85 - .4 * hot, 8, mean=None)


def leaf(o):
    """Foliage card with alpha: sprigs of painted leaves radiating from the middle, with an open, ragged edge."""
    r = rng(243)
    SS = 2
    im = Image.new('RGBA', (S * SS, S * SS), (90, 100, 70, 0))
    hm = Image.new('L', (S * SS, S * SS), 128)
    d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm)
    leaves = []
    for q in range(17):                                   # sprigs
        a0 = q / 17 * 6.283 + r.uniform(-.2, .2)
        ln = r.uniform(.24, .47)
        bend = r.uniform(-.9, .9)
        n = int(ln * 34)
        for k in range(n):
            t = (k + .6) / n
            a = a0 + bend * t * .6
            p = (.5 + np.cos(a) * ln * t, .5 + np.sin(a) * ln * t)
            for sd in (-1, 1):
                leaves.append((t * ln, p[0], p[1], a + sd * r.uniform(.5, 1.15), r.uniform(.070, .108) * (1.1 - .45 * t)))
    for _ in range(46):
        q, rad = r.uniform(0, 6.283), r.random() ** .7 * .17
        leaves.append((-.1 + rad * .3, .5 + np.cos(q) * rad, .5 + np.sin(q) * rad, r.uniform(0, 6.283), r.uniform(.07, .11)))
    leaves.sort(key=lambda l: -l[0] + r.uniform(-.10, .10))
    N = len(leaves)
    for k, (_, cx, cy, a, L) in enumerate(leaves):
        t = k / N
        W = L * r.uniform(.25, .35)
        lum = .50 + .44 * t + r.uniform(-.10, .10) - .16 * (cy - .5)
        hue = r.uniform(-1, 1)
        col = np.array([.90 + .10 * hue, .93, .70 - .16 * hue]) * lum
        s_ = np.linspace(0, 1, 12)
        wd = np.sin(s_ ** .8 * np.pi) ** .9 * W
        bx, by = cx + np.cos(a) * s_ * L, cy + np.sin(a) * s_ * L
        nx, ny = -np.sin(a), np.cos(a)
        P = lambda x, y: [tuple(v) for v in np.stack([x, y], 1) * S * SS]
        up, dn, mid = P(bx + nx * wd, by + ny * wd), P(bx - nx * wd, by - ny * wd), P(bx, by)
        c8 = lambda q: tuple(int(v) for v in np.clip(np.array(q) * 255, 0, 255)) + (255,)
        lit = 1 if ny < 0 else -1
        d.polygon(up + mid[::-1], fill=c8(col * (1 + .13 * lit)))
        d.polygon(dn + mid[::-1], fill=c8(col * (1 - .13 * lit)))
        d.line(mid[1:-1], fill=c8(col * 1.22), width=3)
        dh.polygon(up + dn[::-1], fill=int(70 + 170 * t))
    im = im.resize((S, S), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    al = a[..., 3]
    rgb = a[..., :3]
    m = al > .5                                          # bleed colour outwards so mips stay clean
    idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = rgb[idx[0], idx[1]]
    h = np.asarray(hm.resize((S, S), Image.LANCZOS), np.float32) / 255
    lin = rgb ** 2.2
    rgb = np.clip(lin * (.44 / lin[m].mean()), 0, 1) ** (1 / 2.2)
    save(o, 'leaf', rgb, blur(h, 1.2), np.full((S, S), .7), 5, alpha=al)


ALL = {f.__name__: f for f in [ashlar, rubble, brick, marble, plaster, scales, shingles, cobble, rock, grass, metal, filigree, cloth, crystal, glass, stained, dirt, bark, plain, lava, leaf, thatch]}
ALL['planks'] = lambda o: wood(o, 'planks', 400, 7, .0035, (.76, .63, .50))
ALL['timber'] = lambda o: wood(o, 'timber', 430, 3, -.001, (.72, .60, .50), nails=False, across=False)

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(ALL)
    if len(names) == 1:
        ALL[names[0]](out)
    else:   # one process per layer, a few at a time
        from concurrent.futures import ThreadPoolExecutor
        import subprocess
        run = lambda k: subprocess.run([sys.executable, __file__, out, k], check=True)
        with ThreadPoolExecutor(max(1, (os.cpu_count() or 2))) as ex:
            list(ex.map(run, names))
