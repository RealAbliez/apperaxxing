"""Brush engine: paints a wrapping canvas with thousands of single brush strokes, the way a person would.

    from engine import Canvas, hexc, mix
    c = Canvas(4.0, seed=3)                         # a 4 x 4 m tile, 1024 x 1024
    c.fill('#6A5C6E')
    c.paint(x, y, ang, L, W, colour, op=.8)         # arrays or numbers; metres and degrees

Space: metres, u right, v UP. Row 0 of every array is v = 0, so arrays go to the GPU as they are (previews are flipped).
Colours are sRGB 0..1 and are mixed in sRGB, because that behaves like paint. Every stroke has ONE colour (plus a second one
on the other half of the brush), its own bristles, a blunt start and a ragged, dry tail, and it leaves a thin layer of paint.
"""
import math
import cv2
import numba as nb
import numpy as np

cv2.setNumThreads(1)
F = np.float32


# ------------------------------------------------------------------ colour
def hexc(h):
    if not isinstance(h, str): return np.asarray(h, F)
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], F) / 255

def lin(c): c = np.asarray(c, F); return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
def unlin(c): c = np.maximum(np.asarray(c, F), 0); return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)

_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], F)
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]], F)
_N2 = np.array([[1, 0.3963377774, 0.2158037573], [1, -0.1055613458, -0.0638541728], [1, -0.0894841775, -1.2914855480]], F)
_N1 = np.array([[4.0767416621, -3.3077115913, 0.2309699292], [-1.2684380046, 2.6097574011, -0.3413193965], [-0.0041960863, -0.7034186147, 1.7076147010]], F)
def oklab(c): return np.cbrt(np.maximum(lin(c) @ _M1.T, 0)) @ _M2.T
def unoklab(l): return np.clip(unlin(((np.asarray(l, F) @ _N2.T) ** 3) @ _N1.T), 0, 1)

def mix(a, b, t):
    """Blend two colours or colour maps. b may be a hex string; t a number or a map."""
    a, b = hexc(a), hexc(b); t = np.asarray(t, F)
    if t.ndim and t.ndim == max(a.ndim, b.ndim) - 1 or (t.ndim and a.ndim == b.ndim == 1): t = t[..., None]
    return (a + (b - a) * t).astype(F)

def jitter(r, c, L=0.02, h=0.005, cr=0.10):
    """Vary colours like freshly mixed paint: lightness, a small push in hue, and chroma."""
    lab = oklab(c); n = lab.shape[:-1]; g = lambda s: np.clip(r.standard_normal(n), -1.7, 1.7) * s          # no outliers: one neon tile ruins a roof
    lab = lab + np.stack([g(L), g(h), g(h)], -1).astype(F)
    k = 1 + g(cr).astype(F); lab[..., 1] *= k; lab[..., 2] *= k
    return unoklab(lab)

def shade(c, dL=0.0, chroma=1.0):
    """Darker or lighter in OKLab with a chroma factor: never grey, never muddy."""
    lab = oklab(c).copy(); lab[..., 0] += dL; lab[..., 1:] *= chroma; return unoklab(lab)

def sstep(a, b, x): t = np.clip((np.asarray(x, F) - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the brush
@nb.njit(inline='always', fastmath=True)
def _hsh(i, s):
    n = (i * 374761393 + s * 668265263) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0

@nb.njit(inline='always', fastmath=True)
def _vn(x, s):
    i = math.floor(x); f = x - i; f = f * f * (3 - 2 * f); i = int(i)
    return _hsh(i, s) * (1 - f) + _hsh(i + 1, s) * f

@nb.njit(inline='always', fastmath=True)
def _ss(a, b, x):
    t = (x - a) / (b - a)
    if t <= 0: return 0.0
    if t >= 1: return 1.0
    return t * t * (3 - 2 * t)

# stroke columns
X, Y, ANG, HL, HW, BEND, R1, G1, B1, R2, G2, B2, OP, DRY, RAG, HGT, BR, SEED, CLIP, TAPER, STREAK, SOFT, PICK, CLIPSOFT = range(24)
NCOL = 24

@nb.njit(fastmath=True, cache=True, error_model='numpy')
def _paint(rgb, H, S, ids, sd, has_ids):
    n = rgb.shape[0]; pc = np.zeros((40, 3), np.float32)
    for i in range(S.shape[0]):
        s = S[i]; x0, y0 = s[X], s[Y]; ca, sa = math.cos(s[ANG]), math.sin(s[ANG]); hl, hw = max(s[HL], 0.6), max(s[HW], 0.6)
        op, dry, rag, nbr, sid, clip = s[OP], s[DRY], s[RAG], s[BR], int(s[SEED]), int(s[CLIP]); bend = s[BEND] * hl; soft = max(s[SOFT], 0.9); pick = s[PICK]
        if pick > 0:                                   # wet brush: every bristle drags along the paint it finds at its start
            m = min(39, int(nbr) + 1)
            for j in range(m + 1):
                w = (j / m * 2 - 1) * hw * 0.9; px = x0 - ca * hl * 0.85 - sa * w; py = y0 - sa * hl * 0.85 + ca * w
                a = int(math.floor(py)) % n; b = int(math.floor(px)) % n; pc[j, 0] = rgb[a, b, 0]; pc[j, 1] = rgb[a, b, 1]; pc[j, 2] = rgb[a, b, 2]
        ex = abs(ca) * hl + abs(sa) * (hw + abs(bend)) + 2; ey = abs(sa) * hl + abs(ca) * (hw + abs(bend)) + 2
        for yy in range(int(math.floor(y0 - ey)), int(math.ceil(y0 + ey)) + 1):
            yi = yy % n; dy = yy + 0.5 - y0
            for xx in range(int(math.floor(x0 - ex)), int(math.ceil(x0 + ex)) + 1):
                dx = xx + 0.5 - x0; u = (dx * ca + dy * sa) / hl
                if u < -1.02 or u > 1.02: continue
                v = -dx * sa + dy * ca - bend * (u * u - 0.33)
                pw = 1.0 - s[TAPER] * abs(u) ** 2.2; pw *= 0.93 + 0.14 * _vn(u * 2.3 + 7.1, sid + 11); w = v / (hw * pw)
                if w < -1.05 or w > 1.05: continue
                q = (w * 0.5 + 0.5) * nbr + _vn(u * 1.7, sid + 5) * 0.55
                B = _vn(q, sid)                                                                # shade of this bristle
                e0 = -1 + rag * 0.42 * _vn(q * 1.1 + 3.3, sid + 1) + 0.10 * w * w; e1 = 1 - rag * 1.15 * _vn(q * 0.9, sid + 2) ** 1.5 - 0.06 * w * w
                a = _ss(e0, e0 + 0.03 + 1.6 / hl, u) * (1 - _ss(e1 - 0.05 - 1.6 / hl - 0.10 * dry, e1, u))
                if a <= 0.002: continue
                d = (1 - abs(w)) * hw * pw; a *= _ss(0.0, soft, d)
                run = (u * 0.5 + 0.5); g = _vn(q * 1.6 + 1.7, sid + 3)                          # the brush runs dry: some bristles give out first
                a *= 1 - _ss(-0.10, 0.22, dry * (0.25 + 1.05 * run * run) - 0.18 - g * 0.92)
                if a <= 0.002: continue
                xi = xx % n
                if clip >= 0 and has_ids:
                    if ids[yi, xi] != clip: continue
                    a *= _ss(-0.5, max(s[CLIPSOFT], 0.6), sd[yi, xi])
                a *= op * (0.90 + 0.10 * B)
                if a <= 0.002: continue
                t = min(1.0, max(0.0, w * 0.62 + 0.5 + (B - 0.5) * 0.7)); k = (B - 0.5) * s[STREAK] * 2
                c0 = s[R1] + (s[R2] - s[R1]) * t + k; c1 = s[G1] + (s[G2] - s[G1]) * t + k; c2 = s[B1] + (s[B2] - s[B1]) * t + k * 0.92
                if pick > 0:
                    z = (w * 0.5 + 0.5) * m; j = min(max(int(z), 0), m - 1); f = min(max(z - j, 0.0), 1.0); p = pick * (0.45 + 0.55 * run)
                    c0 += (pc[j, 0] + (pc[j + 1, 0] - pc[j, 0]) * f - c0) * p; c1 += (pc[j, 1] + (pc[j + 1, 1] - pc[j, 1]) * f - c1) * p; c2 += (pc[j, 2] + (pc[j + 1, 2] - pc[j, 2]) * f - c2) * p
                rgb[yi, xi, 0] += (c0 - rgb[yi, xi, 0]) * a; rgb[yi, xi, 1] += (c1 - rgb[yi, xi, 1]) * a; rgb[yi, xi, 2] += (c2 - rgb[yi, xi, 2]) * a
                aw = abs(w); ridge = _ss(0.50, 0.86, aw) * (1 - _ss(0.90, 1.03, aw)) + 0.7 * _ss(-0.70, -0.92, u) * (1 - _ss(-0.94, -1.0, u))
                hh = s[HGT] * (0.45 + 0.42 * B + 0.55 * ridge); H[yi, xi] += (hh - H[yi, xi] * 0.82) * a


# ------------------------------------------------------------------ maps
@nb.njit(fastmath=True, cache=True, error_model='numpy')
def _cells(n, ppm, C, rad, chip, w1, w2, wob):
    """Rounded, slightly wobbly rectangles. Returns the id of the best cell, the signed distance to its outline (m, + inside) and 0..1 local coordinates."""
    ids = np.full((n, n), -1, np.int32); sd = np.full((n, n), -9.0, np.float32); la = np.zeros((n, n), np.float32); lb = np.zeros((n, n), np.float32); pad = 0.05
    for k in range(C.shape[0]):
        x, y, w, h = C[k, 0], C[k, 1], C[k, 2], C[k, 3]; cx, cy = x + w / 2, y + h / 2
        for yy in range(int((y - pad) * ppm), int((y + h + pad) * ppm) + 1):
            yi = yy % n
            for xx in range(int((x - pad) * ppm), int((x + w + pad) * ppm) + 1):
                xi = xx % n; px = (xx + 0.5) / ppm - cx + w1[yi, xi] * wob; py = (yy + 0.5) / ppm - cy + w2[yi, xi] * wob
                c = (0 if px < 0 else 1) + (0 if py < 0 else 2); r = rad[k, c]
                qx = abs(px) - w / 2 + r; qy = abs(py) - h / 2 + r
                d = -(math.sqrt(max(qx, 0.0) ** 2 + max(qy, 0.0) ** 2) + min(max(qx, qy), 0.0) - r)
                if chip[k, c] > 0: d = min(d, (chip[k, c] * 0.7 - (qx + qy - r * 2 + chip[k, c]) * 0.7071) if False else ((w / 2 - abs(px)) + (h / 2 - abs(py)) - chip[k, c]) * 0.7071)
                if d > sd[yi, xi]: sd[yi, xi] = d; ids[yi, xi] = k; la[yi, xi] = (px + w / 2) / w; lb[yi, xi] = (py + h / 2) / h
    return ids, sd, la, lb


class Cells:
    pass


class Canvas:
    """A square, wrapping canvas of `size` metres with paint (rgb), paint thickness (h) and a sculpted height in metres (M)."""

    def __init__(self, size, seed=1, n=1024, wrap=True):
        self.size, self.n, self.ppm = float(size), n, n / float(size); self.r = np.random.default_rng(seed); self.seed = seed
        self.rgb = np.zeros((n, n, 3), F); self.h = np.zeros((n, n), F); self.M = np.zeros((n, n), F); self.cav = np.ones((n, n), F)
        self.ids = np.full((n, n), -1, np.int32); self.sd = np.full((n, n), 9.0, F); self.count = 0; self.code = np.zeros((n, n), np.uint8)
        g = (np.arange(n, dtype=F) + 0.5) / self.ppm; self.x, self.y = np.meshgrid(g, g)

    # ---- low-frequency fields, always wrapping
    def noise(self, period, seed=0, octaves=1, aspect=1.0):
        """Smooth wrapping noise, about -1..1. period = size of its bumps in metres; aspect > 1 stretches them along u."""
        out = np.zeros((self.n, self.n), F); amp = 1.0; tot = 0.0
        for o in range(octaves):
            ky = max(1, int(round(self.size / period * 2 ** o))); kx = max(1, int(round(self.size / (period * aspect) * 2 ** o)))
            q = np.random.default_rng(self.seed * 7919 + seed * 131 + o).uniform(-1, 1, (ky, kx)).astype(F)
            q = np.pad(q, 3, mode='wrap'); sx, sy = self.n / kx, self.n / ky
            mx = (np.arange(self.n, dtype=F) + 0.5) / sx - 0.5 + 3; my = (np.arange(self.n, dtype=F) + 0.5) / sy - 0.5 + 3
            out += amp * cv2.remap(q, *np.meshgrid(mx, my), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
        return np.clip(out / tot * 1.25, -1, 1)

    def blur(self, a, metres):
        s = metres * self.ppm; k = int(s * 3) * 2 + 1; p = min(k // 2 + 1, self.n); b = cv2.GaussianBlur(np.pad(a, [(p, p), (p, p)] + [(0, 0)] * (a.ndim - 2), mode='wrap'), (k, k), s); return b[p:-p, p:-p]

    def warp(self, a, dx, dy, nearest=False):
        """Read map a at positions shifted by dx, dy metres (wrapping)."""
        u = ((self.x + dx) * self.ppm - 0.5) % self.n; v = ((self.y + dy) * self.ppm - 0.5) % self.n; b = np.pad(a, [(1, 2), (1, 2)] + [(0, 0)] * (a.ndim - 2), mode='wrap')
        return cv2.remap(b, (u + 1).astype(F), (v + 1).astype(F), cv2.INTER_NEAREST if nearest else cv2.INTER_LINEAR)

    def at(self, a, x, y):
        """Value of a map at points in metres."""
        return a[(np.floor(np.asarray(y) * self.ppm).astype(int)) % self.n, (np.floor(np.asarray(x) * self.ppm).astype(int)) % self.n]

    def cells(self, C, radius=(0.02, 0.05), wobble=0.008, chips=0.12, chip=(0.04, 0.09), wobble_scale=0.35, seed=5):
        """Lay out painted stones / planks / tiles. Returns id, sd (metres, + inside), a, b (0..1 across and up), and per-cell arrays."""
        C = np.asarray(C, F); k = len(C); r = np.random.default_rng(self.seed * 31 + seed); t = Cells(); lim = np.minimum(C[:, 2], C[:, 3])[:, None] * 0.45
        rad = np.minimum(r.uniform(*radius, (k, 4)), lim).astype(F); cp = np.where(r.random((k, 4)) < chips, r.uniform(*chip, (k, 4)), 0).astype(F)
        t.id, t.sd, t.a, t.b = _cells(self.n, self.ppm, C, rad, cp, self.noise(wobble_scale, seed + 1, 2), self.noise(wobble_scale, seed + 2, 2), wobble)
        t.C, t.n, t.r = C, k, r; self.use(t); return t

    def use(self, t):
        """Strokes with clip='cell' stay inside these cells from now on."""
        self.ids, self.sd = (np.full((self.n, self.n), -1, np.int32), np.full((self.n, self.n), 9.0, F)) if t is None else (t.id.astype(np.int32), (t.sd * self.ppm).astype(F))

    def use_ids(self, ids, wrap=True):
        """Clip strokes to any label map (ids >= 0). The distance to the nearest other label is computed here."""
        ids = ids.astype(np.int32); q = np.pad(ids, 64, mode='wrap' if wrap else 'edge'); e = np.zeros_like(q, bool)
        e[:, 1:] |= q[:, 1:] != q[:, :-1]; e[1:] |= q[1:] != q[:-1]; e[:, :-1] |= q[:, 1:] != q[:, :-1]; e[:-1] |= q[1:] != q[:-1]
        d = cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 5)[64:-64, 64:-64]; self.ids, self.sd = ids, d.astype(F); return self.sd / self.ppm

    # ---- painting
    def fill(self, c): self.rgb[:] = hexc(c); return self
    def under(self, D, amount=0.6, mask=None):
        """Underpainting: lay design D in thinly, so gaps between strokes show the right colour and not a dark hole."""
        self.rgb = mix(self.rgb, D, np.full((self.n, self.n), amount, F) if mask is None else amount * np.asarray(mask, F)); return self

    def spots(self, dx, dy=None, jit=0.5, seed=None):
        """Evenly scattered stroke centres over the whole tile, in random order. dx, dy = spacing in metres."""
        dy = dy or dx; r = self.r if seed is None else np.random.default_rng(seed); nx, ny = max(1, round(self.size / dx)), max(1, round(self.size / dy)); X_, Y_ = np.meshgrid(np.arange(nx), np.arange(ny)); X_ = X_ + 0.5 * (Y_ % 2)
        x = (X_.ravel() + 0.5 + r.uniform(-jit, jit, nx * ny)) * self.size / nx; y = (Y_.ravel() + 0.5 + r.uniform(-jit, jit, nx * ny)) * self.size / ny; p = r.permutation(nx * ny); return x[p] % self.size, y[p] % self.size

    def paint(self, x, y, ang, L, W, col, col2=None, op=0.85, dry=0.35, rag=0.45, h=0.5, bristles=11, clip=None, taper=0.18, streak=0.022, soft=1.3, pick=0.0, bend=0.0, clipsoft=1.4, order=None):
        """Lay strokes down in the order given. x, y centre (m); ang degrees; L, W full length and width (m); col (N,3) sRGB.
        clip: None, 'cell' (stay inside the cell under the centre) or an array of cell ids (-1 = free)."""
        x = np.atleast_1d(np.asarray(x, F)); n = len(x); S = np.zeros((n, NCOL), F); p = self.ppm
        S[:, X], S[:, Y] = x * p, np.asarray(y, F) * p; S[:, ANG] = np.radians(np.asarray(ang, F)); S[:, HL], S[:, HW] = np.asarray(L, F) * p / 2, np.asarray(W, F) * p / 2
        c = np.broadcast_to(hexc(col), (n, 3)); S[:, R1:R1 + 3] = c; S[:, R2:R2 + 3] = c if col2 is None else np.broadcast_to(hexc(col2), (n, 3))
        for k, v in ((OP, op), (DRY, dry), (RAG, rag), (HGT, h), (BR, bristles), (TAPER, taper), (STREAK, streak), (SOFT, soft), (PICK, pick), (BEND, bend), (CLIPSOFT, clipsoft)): S[:, k] = v
        S[:, SEED] = self.r.integers(1, 1 << 20, n); S[:, CLIP] = -1
        if isinstance(clip, str): S[:, CLIP] = self.at(self.ids, x, y)
        elif clip is not None: S[:, CLIP] = clip
        if order is not None: S = S[order]
        _paint(self.rgb, self.h, S, self.ids, self.sd, True); self.count += n; return self

    def line(self, P, W, col, op=0.8, step=None, **k):
        """A long thin mark along a polyline (N,2), drawn as overlapping strokes. W may be a list: width along the line."""
        P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; W = np.full(len(P), W) if np.ndim(W) == 0 else np.asarray(W, float); st = step or max(0.05, float(np.max(W)) * 3)
        m = max(1, int(round(d[-1] / st))); t = np.linspace(0, d[-1], m + 1); q = np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1); w = np.interp((t[1:] + t[:-1]) / 2, d, W); a, b = q[:-1], q[1:]; e = b - a
        k.setdefault('dry', 0.12); k.setdefault('rag', 0.2); k.setdefault('bristles', 4); k.setdefault('h', 0.2)
        return self.paint((a[:, 0] + b[:, 0]) / 2, (a[:, 1] + b[:, 1]) / 2, np.degrees(np.arctan2(e[:, 1], e[:, 0])), np.linalg.norm(e, axis=1) * 1.35, np.maximum(w, 0.004), col, op=op, taper=0.05, **k)

    # ---- finishing
    def normal(self, sculpt=1.0, paint=0.0035):
        """Tangent-space normal xy (-1..1) from the sculpted height (metres) and the thickness of the paint (paint = metres at h = 1)."""
        z = self.M * sculpt + self.blur(self.h, 0.6 / self.ppm) * paint; d = 2 / self.ppm
        return -(np.roll(z, -1, 1) - np.roll(z, 1, 1)) / d, -(np.roll(z, -1, 0) - np.roll(z, 1, 0)) / d

    def result(self, lo=0.16, hi=0.88, sculpt=1.0, paint=0.0035, nscale=0.5):
        """(albedo, data) as uint8 RGBA. Luminance is eased into lo..hi (style guide 5.8). data = cavity, stone number (see common.number), slope xy."""
        c = np.clip(self.rgb, 0, 1); l = unlin(lin(c) @ np.array([0.2126, 0.7152, 0.0722], F)); k = np.ones_like(l)
        k = np.where(l < lo + 0.06, (lo + 0.06 - 0.06 * np.tanh((lo + 0.06 - l) / 0.06)) / np.maximum(l, 1e-3), k); k = np.where(l > hi - 0.06, (hi - 0.06 + 0.06 * np.tanh((l - hi + 0.06) / 0.06)) / np.maximum(l, 1e-3), k)
        a = np.clip(c * k[..., None], 0, 1); nx, ny = self.normal(sculpt, paint); d = np.stack([np.clip(self.cav, 0, 1), self.code / 255., np.clip(nx * nscale * 0.5 + 0.5, 0, 1), np.clip(ny * nscale * 0.5 + 0.5, 0, 1)], -1)
        u8 = lambda q: np.round(np.clip(q, 0, 1) * 255).astype(np.uint8); return np.dstack([u8(a), np.full((self.n, self.n), 255, np.uint8)]), u8(d)
