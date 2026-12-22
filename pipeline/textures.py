"""Generate the tileable PBR texture set (albedo / normal / roughness).

Every texture is procedural, seamless and sized in real metres, so UVs across
the model are simply metres.  Usage: textures.py OUT_DIR [name ...]
"""
import sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

# name -> size in metres that one repeat covers (u, v)
SIZE = dict(brick=(2.025, 2.025), brick_buff=(2.025, 2.025), ashlar=(3.6, 3.6), rubble=(3.0, 3.0),
            render=(4.0, 4.0), concrete=(4.8, 4.8), cladding=(3.0, 3.0), pantile=(2.4, 2.4),
            slate=(2.4, 2.4), membrane=(6.0, 6.0), seam=(3.0, 3.0), asphalt=(5.0, 5.0),
            paving=(3.6, 3.6), setts=(2.0, 2.0), gravel=(3.0, 3.0), grass=(5.0, 5.0),
            quay=(4.8, 4.8), rustic=(3.6, 3.6), stucco=(3.6, 3.6), tactile=(1.6, 1.6), timber=(2.4, 2.4), mud=(8.0, 8.0), bark=(1.0, 2.0))


def noise(n, scale, seed, octaves=5, gain=.5):
    """Seamless fractal noise in 0..1; `scale` = features per tile."""
    rng = np.random.default_rng(seed)
    out = np.zeros((n, n)); a = 1.
    for o in range(octaves):
        s = scale * 2 ** o
        if s > n / 2: break
        g = gaussian_filter(rng.standard_normal((n, n)), n / s / 2.5, mode='wrap')
        out += a * g / g.std(); a *= gain
    out = (out - out.mean()) / out.std()
    return np.clip(.5 + out * .18, 0, 1)


def grid(n):
    v, u = np.mgrid[0:n, 0:n] / n
    return u, 1 - v - 1 / n


def blocks(n, cols, rows, joint, seed, offset=.5, jitter=0., bevel=1.5):
    """Coursed blocks. joint in tile fraction. returns height 0..1, id-random, mortar mask."""
    u, v = grid(n)
    if jitter:
        u = (u + (noise(n, 6, seed + 9) - .5) * jitter) % 1; v = (v + (noise(n, 6, seed + 8) - .5) * jitter) % 1
    r = np.floor(v * rows).astype(int) % rows
    uu = (u * cols + (r % 2) * offset) % cols
    c = np.floor(uu).astype(int) % cols
    fu, fv = uu % 1, (v * rows) % 1
    d = np.minimum(np.minimum(fu, 1 - fu) / cols, np.minimum(fv, 1 - fv) / rows)
    h = np.clip((d - joint / 2) / (joint * bevel), 0, 1)
    rnd = np.random.default_rng(seed).random((rows, cols, 4))[r, c]
    return h, rnd, 1 - np.clip((d - joint / 2) / (joint * .35), 0, 1)


def masonry(n, size, seed, rows, lengths, joint, wobble=0., split=0., round_=.02, bond=None):
    """Walling with varied course heights and stone lengths (metres). rows/lengths = (min, max).
    Returns edge height 0..1, per-stone randoms, mortar mask."""
    rng = np.random.default_rng(seed); u, v = grid(n); U, V = u * size, v * size
    if wobble: U = (U + (noise(n, 14, seed + 21, 3) - .5) * wobble * 2) % size; V = (V + (noise(n, 11, seed + 22, 3) - .5) * wobble * 2) % size
    h = rng.uniform(*rows, 400); k = max(1, int(np.argmin(np.abs(np.cumsum(h) - size)))) + 1; h = h[:k] * size / h[:k].sum(); vb = np.concatenate([[0], np.cumsum(h)]); row = np.clip(np.searchsorted(vb, V, side='right') - 1, 0, k - 1)
    D = np.zeros((n, n)); R = np.zeros((n, n, 4))
    for r in range(k):
        m = row == r
        if not m.any(): continue
        if bond: b_ = np.tile(bond, int(round(size / sum(bond)))); off = (r % 2) * (bond[0] / 2 if bond[0] == bond[1] else (bond[0] + bond[1]) / 2)
        else: b_ = rng.uniform(*lengths, 400); q = max(1, int(np.argmin(np.abs(np.cumsum(b_) - size)))) + 1; b_ = b_[:q]; off = rng.uniform(0, size)
        b_ = b_ * size / b_.sum(); ub = np.concatenate([[0], np.cumsum(b_)]); x = (U[m] + off) % size; c = np.clip(np.searchsorted(ub, x, side='right') - 1, 0, len(b_) - 1); lo, hi = vb[r], vb[r + 1]; y = V[m]; dy = np.minimum(y - lo, hi - y); rnd = rng.random((len(b_) * 2, 4)); idx = c.copy()
        if split:   # some stones are two thinner ones on top of each other
            sp = rng.random(len(b_)) < split; fr = rng.uniform(.38, .62, len(b_)); ys = lo + (hi - lo) * fr[c]; two = sp[c]; dy = np.where(two, np.minimum(dy, np.abs(y - ys)), dy); idx = np.where(two & (y > ys), c + len(b_), c)
        dx = np.minimum(x - ub[c], ub[c + 1] - x); a, b = np.maximum(round_ - dx, 0), np.maximum(round_ - dy, 0); D[m] = np.where((dx < round_) & (dy < round_), round_ - np.hypot(a, b), np.minimum(dx, dy)); R[m] = rnd[idx]
    return np.clip((D - joint / 2) / (joint * 1.6), 0, 1), R, 1 - np.clip((D - joint / 2) / (joint * .5), 0, 1)


def voronoi(n, k, seed, stretch=1.):
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed); g = int(np.sqrt(k))
    p = (np.stack(np.meshgrid(np.arange(g), np.arange(int(g * stretch))), -1).reshape(-1, 2) + rng.random((g * int(g * stretch), 2)) * .8 + .1) / [g, int(g * stretch)]
    q = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); ids = np.tile(np.arange(len(p)), 9)
    u, v = grid(n); s = np.array([1, stretch])
    d, i = cKDTree(q * s).query(np.stack([u.ravel(), v.ravel()], 1) * s, k=2, workers=1)
    e = (d[:, 1] - d[:, 0]).reshape(n, n)
    return e * g, rng.random((len(p), 4))[ids[i[:, 0]]].reshape(n, n, 4)


def lerp(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]


def make(name, n=2048):
    S = abs(hash(name)) % 1000 if False else sum(map(ord, name))
    fine, mid, big = noise(n, 180, S + 1, 3), noise(n, 24, S + 2), noise(n, 4, S + 3)
    rough = .85; depth = .004
    if name in ('brick', 'brick_buff'):
        h, r, m = masonry(n, 2.025, S, (.075, .075), None, .009, .0016, round_=.004, bond=(.225, .1125) if name == 'brick' else (.225, .225))
        a, b, c = ((.33, .135, .085), (.215, .085, .062), (.42, .215, .135)) if name == 'brick' else ((.58, .43, .27), (.46, .33, .2), (.66, .52, .35))
        col = lerp(a, b, r[..., 0] ** 1.5); col = lerp(col, c, np.clip(r[..., 1] - .6, 0, 1) * 1.6)
        col = col * (.78 + .44 * mid[..., None]) * (.85 + .3 * fine[..., None])
        col = lerp(col, np.array((.34, .30, .25)) * (.8 + .4 * fine[..., None]), m)
        H = h * .8 + fine * .25 + mid * .15; depth = .007; rough = .82 + .12 * fine
    elif name in ('ashlar', 'rustic', 'stucco'):
        h, r, m = masonry(n, 3.6, S, (.30, .30), (.55, .95), .006, round_=.004) if name == 'ashlar' else masonry(n, 3.6, S, (.40, .40), (.75, 1.05), .034, round_=.012)
        col = lerp((.63, .525, .365), (.52, .42, .285), r[..., 0]); col = lerp(col, (.36, .31, .24), np.clip(big - .5, 0, 1) * .9)
        col = col * (.84 + .32 * mid[..., None]) * (.93 + .14 * fine[..., None]); col = lerp(col, col * .6, m)
        H = h * .55 + mid * .25 + fine * .15; depth = .005; rough = .8 + .1 * mid
        if name != 'ashlar': H = h ** .7 * .92 + mid * .05 + fine * .03; depth = .030
        if name == 'stucco': col = np.ones((n, n, 3)) * (.86 + .06 * mid + .05 * fine)[..., None] * (1 - .35 * m[..., None])
    elif name in ('rubble', 'quay'):
        if name == 'rubble':
            h, r, m = masonry(n, 3.0, S, (.10, .23), (.13, .52), .012, .012, .30, .022)
        else: h, r, m = masonry(n, 4.8, S, (.26, .44), (.45, 1.25), .013, .008, .06, .025)
        col = lerp((.255, .215, .19), (.345, .275, .225), r[..., 0]); col = lerp(col, (.215, .205, .20), np.clip(r[..., 1] * 1.6 - .8, 0, 1)); col = lerp(col, (.33, .215, .165), np.clip(r[..., 3] * 3 - 2.4, 0, 1))
        col = col * (.65 + .7 * mid[..., None]) * (.85 + .3 * fine[..., None]); col = lerp(col, (.34, .31, .27), m * .8)
        H = h * .55 + mid * .55 * h + r[..., 2] * .3 * h; depth = .016; rough = .88 + .06 * fine
    elif name == 'render':
        col = np.ones((n, n, 3)) * (.9 + .05 * mid + .04 * fine - .10 * np.clip(big - .55, 0, 1))[..., None]
        H = fine * .5 + mid * .4; depth = .0025; rough = .78 + .12 * fine
    elif name == 'concrete':
        u, v = grid(n); j = np.minimum(np.minimum((u * 2) % 1, 1 - (u * 2) % 1), np.minimum((v * 2) % 1, 1 - (v * 2) % 1)); m = 1 - np.clip((j - .003) / .003, 0, 1)
        st = noise(n, 5, S + 7)
        col = np.array((.47, .455, .42)) * (.8 + .28 * mid + .16 * fine + .12 * (st - .5))[..., None]; col = lerp(col, col * .45, m)
        H = (1 - m) * .8 + fine * .2; depth = .006; rough = .8 + .1 * mid
    elif name == 'cladding':
        u, v = grid(n); j = np.minimum(np.minimum((u * 2) % 1, 1 - (u * 2) % 1) / 2, np.minimum((v * 4) % 1, 1 - (v * 4) % 1) / 4); m = 1 - np.clip((j - .0015) / .001, 0, 1)
        r = np.random.default_rng(S).random((4, 2))[np.floor(v * 4).astype(int) % 4, np.floor(u * 2).astype(int) % 2]
        col = np.ones((n, n, 3)) * (.80 + .05 * r + .03 * big)[..., None]; col = lerp(col, col * .2, m); H = 1 - m; depth = .006; rough = .38 + .1 * mid
    elif name == 'pantile':
        u, v = grid(n); cols, rows = 10, 8; r_ = np.floor(v * rows).astype(int); c_ = np.floor(u * cols).astype(int)
        r = np.random.default_rng(S).random((rows, cols, 4))[r_ % rows, c_ % cols]; fu, fv = (u * cols) % 1, (v * rows) % 1
        prof = np.where(fu < .42, np.clip(np.sin(np.pi * np.minimum(fu, .42) / .42), 0, 1) ** .7, .06); H = prof * .62 + (1 - fv) * .38
        col = lerp((.46, .19, .10), (.33, .125, .075), r[..., 0]); col = lerp(col, (.50, .29, .19), np.clip(r[..., 1] - .55, 0, 1))
        moss = np.clip((mid * .6 + big * .4 - .55) * 5, 0, 1); col = lerp(col, (.20, .185, .12), moss * .55)
        col = col * (.78 + .4 * fine[..., None]); col *= (1 - .55 * np.clip((fv - .93) / .07, 0, 1))[..., None]; depth = .06; rough = .85
    elif name == 'slate':
        u, v = grid(n); cols, rows = 8, 12; r_ = np.floor(v * rows).astype(int); uu = (u * cols + (r_ % 2) * .5) % cols
        r = np.random.default_rng(S).random((rows, cols, 4))[r_ % rows, np.floor(uu).astype(int) % cols]; fu, fv = uu % 1, (v * rows) % 1
        gap = 1 - np.clip((np.minimum(fu, 1 - fu) - .012) / .012, 0, 1); H = (1 - fv) * .6 + r[..., 2] * .25 + fine * .1 - gap * .4
        col = lerp((.135, .14, .155), (.20, .195, .205), r[..., 0]); col = lerp(col, (.18, .15, .16), np.clip(r[..., 1] - .7, 0, 1) * 2)
        col = col * (.8 + .4 * mid[..., None]); col *= (1 - .6 * np.maximum(gap, np.clip((fv - .95) / .05, 0, 1)))[..., None]; depth = .014; rough = .55 + .25 * mid
    elif name == 'membrane':
        u, v = grid(n); s = np.minimum((u * 6) % 1, 1 - (u * 6) % 1); m = 1 - np.clip((s - .015) / .01, 0, 1)
        pud = np.clip((big - .55) * 6, 0, 1); col = np.array((.30, .30, .295)) * (.72 + .35 * mid + .2 * fine)[..., None]; col = lerp(col, col * .6, pud * .8)
        H = fine * .3 + m * .5; depth = .005; rough = .85 - .3 * pud
    elif name == 'seam':
        u, v = grid(n); s = np.minimum((u * 6) % 1, 1 - (u * 6) % 1); m = 1 - np.clip((s - .03) / .015, 0, 1)
        col = np.array((.50, .52, .53)) * (.85 + .2 * mid + .06 * fine)[..., None]; H = m; depth = .025; rough = .42 + .2 * mid
    elif name == 'asphalt':
        e, r = voronoi(n, 110000, S); col = np.array((.165, .163, .160)) * (.62 + .38 * r[..., 0] + 1.5 * np.clip(r[..., 3] - .90, 0, 1) * 6 * .45 + .30 * mid)[..., None]
        crack = np.abs(noise(n, 7, S + 5, 6, .6) - .5); ck = (1 - np.clip(crack / .0035, 0, 1)) * (noise(n, 3, S + 6) > .58)
        patch = np.clip((noise(n, 3, S + 11, 2) - .62) * 60, 0, 1); col = lerp(col, col * .72, patch * .6); col = lerp(col, col * .4, ck)
        H = np.clip(e * 2, 0, 1) * .5 + r[..., 1] * .3 - ck * .6; depth = .006; rough = .88 - .1 * mid
    elif name == 'paving':
        h, r, m = blocks(n, 4, 6, .0028, S, bevel=1.2)
        col = lerp((.36, .335, .30), (.27, .26, .25), r[..., 0]); col = lerp(col, (.38, .31, .26), np.clip(r[..., 1] - .65, 0, 1) * 1.5)
        gum = (noise(n, 90, S + 4, 1) > .86); col = col * (.8 + .3 * mid + .14 * fine)[..., None]; col = lerp(col, col * .72, np.clip(gum + 0., 0, 1) * .5); col = lerp(col, col * .45, m)
        H = h * .6 + r[..., 2] * .15 + fine * .12; depth = .006; rough = .78 + .1 * mid
    elif name == 'tactile':     # blister paving for crossings, 400 mm slabs
        u, v = grid(n); fu, fv = (u * 24) % 1 - .5, (v * 24) % 1 - .5; bl = np.clip((.36 - np.hypot(fu, fv)) / .10, 0, 1); j = np.minimum(np.minimum((u * 4) % 1, 1 - (u * 4) % 1), np.minimum((v * 4) % 1, 1 - (v * 4) % 1)); m = 1 - np.clip((j - .008) / .006, 0, 1)
        col = np.array((.46, .38, .25)) * (.72 + .3 * mid + .14 * fine + .10 * bl)[..., None]; col = lerp(col, col * .45, m); H = bl * .8 + (1 - m) * .2; depth = .007; rough = .82
    elif name == 'setts':
        h, r, m = masonry(n, 2.0, S, (.10, .125), (.13, .24), .011, .005, round_=.018)
        col = lerp((.25, .24, .235), (.34, .30, .27), r[..., 0]) * (.75 + .3 * mid + .2 * fine)[..., None]; col = lerp(col, (.13, .12, .10), m)
        H = h ** .6 * .85 + r[..., 2] * .15; depth = .016; rough = .72 + .15 * mid
    elif name == 'gravel':
        e, r = voronoi(n, 22000, S); col = lerp((.50, .41, .29), (.36, .30, .23), r[..., 0]) * (.75 + .5 * r[..., 1] * .6 + .25 * mid)[..., None]
        H = np.clip(e * 2, 0, 1) * .7 + r[..., 2] * .3; depth = .010; rough = .93
    elif name == 'grass':
        bl = noise(n, 330, S + 5, 2, .7); col = lerp((.075, .135, .03), (.16, .21, .06), np.clip(bl * 1.3 - .15, 0, 1)); col = lerp(col, (.23, .22, .10), np.clip(mid * .6 + big * .7 - .72, 0, 1) * 1.6)
        col = col * (.75 + .5 * mid[..., None]); H = bl; depth = .03; rough = .95
    elif name == 'timber':
        u, v = grid(n); k = np.floor(u * 12).astype(int); r = np.random.default_rng(S).random((12, 4))[k % 12]; fu = (u * 12) % 1; gap = 1 - np.clip((np.minimum(fu, 1 - fu) - .03) / .03, 0, 1)
        gr = gaussian_filter(np.random.default_rng(S + 1).standard_normal((n, n)), (n / 14, 1.6), mode='wrap'); gr = np.clip(.5 + gr / gr.std() * .2, 0, 1)
        col = lerp((.36, .27, .19), (.25, .19, .14), r[..., 0]) * (.65 + .7 * gr)[..., None]; col = lerp(col, col * .2, gap); H = (1 - gap) * .7 + gr * .3; depth = .008; rough = .75
    elif name == 'mud':
        col = lerp((.24, .185, .125), (.16, .125, .09), mid) * (.8 + .4 * fine[..., None]); H = mid * .7 + fine * .3; depth = .08; rough = .45 + .4 * big
    elif name == 'bark':
        gr = gaussian_filter(np.random.default_rng(S).standard_normal((n, n)), (n / 40, n / 160), mode='wrap'); gr = np.clip(.5 + gr / gr.std() * .25, 0, 1)
        col = lerp((.15, .125, .095), (.33, .30, .24), gr * .6 + mid * .4); H = gr; depth = .03; rough = .92
    su, sv = SIZE[name]; H = np.asarray(H) * depth
    dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * su / n); dy = (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * sv / n)
    N = np.stack([-dx, -dy, np.ones_like(dx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    srgb = np.clip(col, 0, 1); srgb = np.where(srgb <= .0031308, srgb * 12.92, 1.055 * srgb ** (1 / 2.4) - .055)
    R = np.broadcast_to(np.clip(rough, 0, 1), (n, n))
    out = lambda a: Image.fromarray((a * 255 + .5).astype(np.uint8))
    return out(srgb), out(N * .5 + .5), out(R)


def job(a):
    d, name = a
    c, nr, r = make(name)
    c.save(f'{d}/{name}_albedo.jpg', quality=90); nr.save(f'{d}/{name}_normal.jpg', quality=92, subsampling=0)
    r.resize((1024, 1024), Image.LANCZOS).save(f'{d}/{name}_rough.jpg', quality=88)
    return name


if __name__ == '__main__':
    d = sys.argv[1]; os.makedirs(d, exist_ok=True); names = sys.argv[2:] or list(SIZE)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(job, [(d, k) for k in names]): print(x, flush=True)
