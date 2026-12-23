from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from meadow import field
SECONDS = 5
V = chosen(__file__); S = np.array(field(V["pitch"], V["high"]))
def thumb(t): a = 2 * math.pi * t / 5; return np.array([21 * math.cos(a), 9 * math.sin(2 * a)]), np.array([-21 * math.sin(a), 18 * math.cos(2 * a)])
_near = {}
def deform(body, v, t):
    if len(v) not in _near: _near[len(v)] = np.argmin(((v[:, None, :2] - S[None, :, :2]) ** 2).sum(2), 1)
    k = _near[len(v)]; p, g = thumb(t); g = g / (np.linalg.norm(g) + 1e-9); q = S[:, :2] - p; d2 = (q ** 2).sum(1); push = .52 * S[:, 2:3] * np.exp(-d2 / 95)[:, None] * (g * .75 + q / 9)       # stalks lean away from the thumb and along its stroke
    h = np.clip(v[:, 2] - 8.3, 0, None); u = h / S[k, 2]; s = u * u * (3 - u) / 2; w = v.copy(); off = push[k]; w[:, :2] += off * s[:, None]; w[:, 2] -= .6 * (off ** 2).sum(1) / S[k, 2] * s; return w
def fingers(t): p, g = thumb(t); return [{"name": "thumb", "tip": [float(p[0]), float(p[1]), 8 + V["high"] * .62], "dir": [.15, .5, -1], "r": 7.5}]
