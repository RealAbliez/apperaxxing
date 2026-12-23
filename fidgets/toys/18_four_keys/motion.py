from fidgetkit import *
SECONDS = 4
V = chosen(__file__); L, TR, UNDER = V["leaf_len"], V["travel"], 3.4 + V["travel"]; XS, YS = [-27.3, -9.1, 9.1, 27.3], [0, 4, 5, 1]
def press(k, t):                                       # a roll across the hand, little finger first, twice; then a slow squeeze
    f = lambda t0, a, b: keys(t, [(t0, 0), (t0 + a, 1), (t0 + a + b, 1), (t0 + 2 * a + b, 0)]); return min(1, f(.1 + .2 * k, .14, .05) + f(1.3 + .2 * (3 - k), .14, .05) + f(2.6, .35, .3)) * TR
def bend(k, v, d):
    w = v.copy(); y = 18 + YS[k] - 4.5 - v[:, 1]; s = np.clip(y / L, 0, 1); slope = 1.5 * d / L; z = d * s * s * (3 - s) / 2 + slope * np.maximum(y - L, 0); a = d / L * (3 * s - 1.5 * s * s); c = UNDER + .5
    w[:, 2] = c + (v[:, 2] - c) * np.cos(a) - z; w[:, 1] = v[:, 1] - (v[:, 2] - c) * np.sin(a); return w
def place(t): return {}
def deform(body, v, t): return bend(int(body[-1]) - 1, v, press(int(body[-1]) - 1, t)) if body.startswith("key") else v
def fingers(t):
    out = []
    for k in range(4):
        d = press(k, t); p = bend(k, np.array([[XS[k], 18 + YS[k] - 4.5 - L - 5, UNDER + 5.6]]), d)[0]; up = 0 if d > .02 else 1.2; out.append({"name": "f%d" % k, "tip": [p[0], p[1], p[2] + up], "dir": [0, .75, -.8], "r": 6.5})
    return out
