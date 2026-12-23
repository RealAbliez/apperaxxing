"""Leaf painter: every leaf, petal and blade is one curved shape filled with a few brush strokes that follow it.

A cell is painted back to front on an RGBA canvas at twice the final size. Units: 1 = height of the cell, x to the right, y UP
(row 0 = bottom, like v in the engine). Colours are sRGB 0..1 and are mixed in sRGB, because that behaves like paint.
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
def mix(a, b, t): a, b = oklab(hexc(a)), oklab(hexc(b)); return unoklab(a + (b - a) * t)

class Ramp:
    """Colour as a function of tone 0 (deep shade) .. 1 (full light), interpolated in OKLab."""
    def __init__(self, *stops): self.t = np.array([s[0] for s in stops], float); self.c = np.stack([oklab(hexc(s[1])) for s in stops])
    def __call__(self, t, hue=0.0, chroma=1.0):
        """hue > 0 pushes towards yellow, < 0 towards blue-green."""
        l = np.array([np.interp(t, self.t, self.c[:, k]) for k in range(3)], float); l[1] = l[1] * chroma + hue * 0.35; l[2] = l[2] * chroma + hue
        return unoklab(l)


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

# leaf parameters
PX, PY, ANG, LEN, WID, BEND, CURL, SA, SB, FL, FR, WOB, SEED, SOFT, MIDW, TIPW, LIT = range(17)
NP = 17

@nb.njit(inline='always', fastmath=True)
def _local(P, x, y, ca, sa, nrm):
    """Along the leaf 0..1, across -1..1, and how many pixels inside the outline."""
    L = P[LEN]; dx, dy = x - P[PX], y - P[PY]; t = (dx * ca + dy * sa) / L; q = (-dx * sa + dy * ca) / L; c = min(max(t, 0.0), 1.0)
    ym = P[BEND] * 4 * c * (1 - c) + P[CURL] * c * c * c; s = P[BEND] * 4 * (1 - 2 * c) + 3 * P[CURL] * c * c; v = (q - ym) / math.sqrt(1 + s * s)
    pr = (max(c, 1e-5) ** P[SA]) * (max(1 - c, 1e-5) ** P[SB]) * nrm; pr = max(pr, P[TIPW] * (1 - c) if c < 0.5 else P[TIPW])
    w = 0.5 * P[WID] * pr * (P[FL] if v > 0 else P[FR]) * (1 + P[WOB] * (_vn(c * 5.0 + 3.1, int(P[SEED])) - 0.5)) / L
    d = (w - abs(v)) * L; over = max(-t, t - 1.0) * L
    if over > 0: d = min(d, -over)
    return t, v / max(w, 1e-6), d

@nb.njit(fastmath=True, cache=True)
def _shadow(C, A, P, ox, oy, blur, amount, tint):
    """Soft shade under a leaf, only on paint that is already there."""
    h, w = A.shape; Q = P.copy(); Q[PX] += ox; Q[PY] += oy; ca, sa = math.cos(P[ANG]), math.sin(P[ANG]); r = P[LEN] * (1.1 + abs(P[BEND]) + abs(P[CURL])) + blur * 2 + P[WID]
    m = P[SA] / (P[SA] + P[SB]); nrm = 1 / ((m ** P[SA]) * ((1 - m) ** P[SB]))
    for yy in range(max(0, int(Q[PY] - r)), min(h, int(Q[PY] + r) + 1)):
        for xx in range(max(0, int(Q[PX] - r)), min(w, int(Q[PX] + r) + 1)):
            if A[yy, xx] < 0.02: continue
            t, q, d = _local(Q, xx + 0.5, yy + 0.5, ca, sa, nrm); a = _ss(-blur, blur * 0.7, d) * amount
            if a <= 0.003: continue
            for k in range(3): C[yy, xx, k] *= 1 - a * (1 - tint[k])

@nb.njit(fastmath=True, cache=True)
def _leaf(C, A, P, col, K, line):
    """col: rows = light half, dark half, base, rim, midrib. K: strokes (along, across, half length, half width, skew, r, g, b, opacity). line = (rim, midrib) strength."""
    h, w = A.shape; ca, sa = math.cos(P[ANG]), math.sin(P[ANG]); sd = int(P[SEED]); r = P[LEN] * (1.1 + abs(P[BEND]) + abs(P[CURL])) + P[WID]; soft = max(P[SOFT], 1.0)
    m = P[SA] / (P[SA] + P[SB]); nrm = 1 / ((m ** P[SA]) * ((1 - m) ** P[SB])); c = np.zeros(3)
    for yy in range(max(0, int(P[PY] - r)), min(h, int(P[PY] + r) + 1)):
        for xx in range(max(0, int(P[PX] - r)), min(w, int(P[PX] + r) + 1)):
            t, q, d = _local(P, xx + 0.5, yy + 0.5, ca, sa, nrm)
            if d <= -0.5: continue
            a = min(1.0, (d + 0.5) / soft); q *= P[LIT]                                                           # q > 0 is the half that faces the light
            br = _vn((q * 0.5 + 0.5) * 9 + _vn(t * 2.2, sd + 5) * 0.8, sd + 1); side = 1 if q > 0 else 0          # bristles run along the leaf
            mid = _ss(-0.10, 0.10, q + (br - 0.5) * 0.16)
            for k in range(3): c[k] = col[1, k] + (col[0, k] - col[1, k]) * mid
            f = _ss(0.42, 0.0, t + (br - 0.5) * 0.18)                                                             # cooler and darker at the stalk
            for k in range(3): c[k] += (col[2, k] - c[k]) * f * 0.75
            for i in range(K.shape[0]):                                                                           # the strokes
                u = t - K[i, 0] - abs(q) * K[i, 4]; e = (q - K[i, 1]) / K[i, 3]
                if abs(e) > 1.05: continue
                b2 = _vn((e * 0.5 + 0.5) * 5 + 1.7, sd + 20 + i); hl = K[i, 2] * (0.72 + 0.5 * b2)
                s = _ss(1.0, 0.70, abs(e)) * _ss(hl, hl - 0.10, abs(u)) * K[i, 8] * (0.80 + 0.2 * b2)
                if s <= 0.003: continue
                for k in range(3): c[k] += (K[i, 5 + k] - c[k]) * s
            sh = (br - 0.5) * 0.045
            for k in range(3): c[k] += sh
            if line[1] > 0:                                                                                      # midrib, broken
                g = _ss(P[MIDW] * 1.6, P[MIDW] * 0.4, abs(q) * (d + 1) / max(1 - abs(q), 0.05)) * line[1] * _ss(0.96, 0.55, t) * _ss(0.18, 0.5, _vn(t * 4.0 + 9.0, sd + 7) + 0.25)
                for k in range(3): c[k] += (col[4, k] - c[k]) * g
            if line[0] > 0 and q > 0:                                                                            # light catches the upper rim, broken
                g = _ss(0.60, 0.86, q) * line[0] * _ss(0.22, 0.52, _vn(t * 3.4 + 4.2, sd + 9)) * _ss(0.05, 0.3, t)
                for k in range(3): c[k] += (col[3, k] - c[k]) * g
            for k in range(3): C[yy, xx, k] = min(max(c[k], 0.0), 1.0) * a + C[yy, xx, k] * (1 - a)
            A[yy, xx] = a + A[yy, xx] * (1 - a)


class Cell:
    """One painted card. aspect = width / height; px = final height in pixels. FIT shrinks a drawing towards its foot until it ends inside the cell."""
    FIT = 1.0

    def __init__(self, px, aspect=1.0, seed=1, ss=2):
        self.ss, self.n = ss, px * ss; self.w = int(round(px * aspect)) * ss; self.aspect = aspect; self.r = np.random.default_rng(seed)
        self.C = np.zeros((self.n, self.w, 3), F); self.A = np.zeros((self.n, self.w), F)

    def leaf(self, x, y, ang, L, W, ramp, tone, hue=0.0, bend=0.0, curl=0.0, shape=(0.62, 0.86), fold=0.3, contrast=0.16, rim=0.75, midrib=0.5, strokes=5, shadow=0.35, wob=0.10, soft=1.4, light=None, chroma=1.0, tip=0.0, skew=0.30):
        """A leaf from its stalk (x, y) towards `ang` degrees. fold = how much the half turned away is narrower and darker. light = direction the light comes from (degrees)."""
        r, n = self.r, self.n; k = Cell.FIT; x, y, L, W = self.aspect / 2 + (x - self.aspect / 2) * k, y * k, L * k, W * k; P = np.zeros(NP); a = math.radians(ang); P[PX], P[PY], P[ANG], P[LEN], P[WID] = x * n, y * n, a, L * n, W * n; P[BEND], P[CURL] = bend, curl; P[SA], P[SB] = shape
        lit = 1.0 if light is None else (1.0 if math.sin(math.radians(light) - a) >= 0 else -1.0)                   # which half faces the light
        P[WOB], P[SEED], P[SOFT], P[MIDW], P[TIPW] = wob, r.integers(1, 1 << 20), soft, 1.1 * self.ss, tip
        P[LIT] = lit; P[FL], P[FR] = (1.0, 1.0 - fold) if lit > 0 else (1.0 - fold, 1.0)
        self._put(P, ramp, tone, hue, contrast, rim, midrib, strokes, shadow, chroma, skew); return self

    def _put(self, P, ramp, tone, hue, contrast, rim, midrib, strokes, shadow, chroma, skew):
        r = self.r
        if shadow > 0: o = P[WID] * 0.14; _shadow(self.C, self.A, P, o * 0.6, -o, P[WID] * 0.16 + 2, shadow, np.array([0.42, 0.60, 0.72]))
        c = lambda t, h=0.0: ramp(np.clip(t, 0, 1), hue + h, chroma)
        col = np.stack([c(tone + contrast * 0.5), c(tone - contrast * 0.5, -0.004), c(tone - contrast * 1.0, -0.006), c(tone + contrast * 1.5, 0.006), c(tone + contrast * 1.1, 0.004)]).astype(float)
        K = []
        for _ in range(strokes):
            q = r.uniform(-0.8, 0.85); base = tone + (contrast * 0.5 if q > 0 else -contrast * 0.5); k = c(base + r.normal(0.02, contrast * 0.42), r.normal(0, 0.006))
            K.append((r.uniform(0.25, 0.75), q, r.uniform(0.16, 0.34), r.uniform(0.16, 0.34), skew * r.uniform(0.6, 1.3), *k, r.uniform(0.5, 0.9)))
        _leaf(self.C, self.A, P, col, np.array(K, float).reshape(-1, 9), np.array([rim, midrib], float))

    def twig(self, pts, w0, w1, col, dark):
        """Thin stem along points, two tones."""
        P = (np.asarray(pts, float) - [self.aspect / 2, 0]) * Cell.FIT * self.n + [self.aspect / 2 * self.n, 0]; s = 16; m = len(P)
        for q, off, k in ((hexc(dark), 0.0, 1.0), (hexc(col), 0.22, 0.6)):
            M = np.zeros((self.n, self.w), np.uint8)
            for i in range(m - 1):
                f = i / max(m - 2, 1); w = max(1.0, (w0 + (w1 - w0) * f) * self.n * k); a, b = P[i] + [0, off * w], P[i + 1] + [0, off * w]
                cv2.line(M, tuple(np.round(a * s).astype(int).tolist()), tuple(np.round(b * s).astype(int).tolist()), 255, max(1, int(round(w))), cv2.LINE_AA, 4)
            a = (M.astype(F) / 255)[..., None]; self.C = q * a + self.C * (1 - a); self.A = a[..., 0] + self.A * (1 - a[..., 0])
        return self

    def result(self):
        """Straight-alpha sRGB (h, w, 4) at final size."""
        C = cv2.resize(self.C, (self.w // self.ss, self.n // self.ss), interpolation=cv2.INTER_AREA); A = cv2.resize(self.A, (self.w // self.ss, self.n // self.ss), interpolation=cv2.INTER_AREA)
        return np.dstack([np.where(A[..., None] > 1e-4, C / np.maximum(A[..., None], 1e-4), 0), A]).astype(F)


def bleed(img, steps=64):
    """Carry the colour of the nearest leaf outwards below the transparent area, so no dark or light fringe appears."""
    from scipy import ndimage as ndi
    a = img[..., 3]; solid = a > 0.6
    if not solid.any(): return img
    _, idx = ndi.distance_transform_edt(~solid, return_indices=True); near = img[idx[0], idx[1], :3]; near = cv2.GaussianBlur(near, (0, 0), 3); k = np.clip((a - 0.3) / 0.5, 0, 1)[..., None]
    out = img.copy(); out[..., :3] = img[..., :3] * k + near * (1 - k); return out
