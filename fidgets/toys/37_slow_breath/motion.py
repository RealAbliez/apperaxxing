from fidgetkit import *
SECONDS = 6.5
V = chosen(__file__); A = V["fold"]; Z0, ZT = 11.6, 11.6 + 4 * A; RN = V["plug_r"] + 1.43; TAU = 1.667; LOW = .36
def high(t):                                           # pressed flat in half a second; the refill follows the leak's own curve
    if t < .3: return 1.0
    if t < .9: return 1 - (1 - LOW) * float(smooth((t - .3) / .6))
    if t < 1.2: return LOW
    x = math.exp(-(t - 1.2) / TAU); e = math.exp(-5.2 / TAU); return 1 - (1 - LOW) * max(0, (x - e * min(1, (t - 1.2) / 5.2)))
def deform(body, v, t):
    if body != "bellows": return v
    s = high(t); w = v.copy(); z = v[:, 2]; h = np.clip((z - Z0) / A, 0, 4); r = np.hypot(v[:, 0], v[:, 1]); tri = np.abs((h + 1) % 2 - 1); wide = A * math.sqrt(max(0, 2 - s * s)) - A; m = z > Z0; nr = r + np.where(m & (r > 5) & (z <= ZT + .3), (tri - .5) * wide + wide * .5 * np.clip((ZT - z) / A, 0, 1) * np.clip((z - Z0) / A, 0, 1), 0)
    k = np.where(r > 0, nr / np.maximum(r, 1e-6), 1); w[:, 0] *= k; w[:, 1] *= k; w[:, 2] = np.where(z > ZT, z - (ZT - Z0) * (1 - s), np.where(m, Z0 + (z - Z0) * s, z)); return w
def fingers(t):
    z = Z0 + (ZT - Z0) * high(t) + 1.9; off = keys(t, [(0, 0), (1.2, 0), (1.8, 1), (6, 1), (6.5, 0)]); return [{"name": "palm", "tip": [0, 0, z + 22 * off], "dir": [.1, .3, -1], "r": 11}]
