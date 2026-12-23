from fidgetkit import *
SECONDS = 8
V = chosen(__file__); A, H, P = V["dome_r"], V["dome_h"], 2 * V["dome_r"] + 4.6; B = (A * A + H * H) / (2 * H); C7 = [(0, 0)] + [(P * math.cos(math.radians(60 * k)), P * math.sin(math.radians(60 * k))) for k in range(1, 7)]
MIRROR = [0, 2, 1, 6, 5, 4, 3]                          # which dome lies where dome k was, once the pad is turned over left to right
ORDER = [5, 4, 3, 0, 6, 1, 2]
def when(half, k): return 4 * half + .15 + .42 * ORDER.index(k if half == 0 else MIRROR[k])
def state(k, t):                                       # 1 up, -1 popped through. In the second half the pad is turned over, so the same thumb pops them back
    a, b = when(0, k), when(1, k); return keys(t, [(0, 1), (a, 1), (a + .16, .55, "in"), (a + .22, -1.06, "out"), (a + .3, -1), (b, -1), (b + .16, -.55, "in"), (b + .22, 1.06, "out"), (b + .3, 1), (8, 1)])
def flip(t): return keys(t, [(0, 0), (3.15, 0), (3.95, 180), (7.15, 180), (7.95, 360), (8, 360)])
def root(t): return move(0, 0, 14 + 14 * math.sin(math.radians(flip(t))) ** 2) @ rot([0, 1, 0], flip(t))
def place(t): return {}
def deform(body, v, t):
    w = v.copy()
    for k, (x, y) in enumerate(C7):
        r = np.hypot(v[:, 0] - x, v[:, 1] - y); m = (r < A + .02) ; mid = H - B + np.sqrt(np.maximum(B * B - r * r, 0)); s = state(k, t); w[m, 2] = mid[m] * s + (v[m, 2] - mid[m])
    return w
def fingers(t):
    half = int(t >= 4); u = t - 4 * half - .15; pts = [C7[k] for k in ORDER]; i = min(6, max(0, int(u / .42))); f = min(1, max(0, (u - .42 * i - .28) / .14)); p = np.array(pts[i]) * (1 - f) + np.array(pts[min(6, i + 1)]) * f; k = ORDER[i] if half == 0 else MIRROR[ORDER[i]]
    if t % 4 > 3.1: g = smooth((t % 4 - 3.1) / .9); p = np.array(pts[6]) * (1 - g) + np.array(pts[0]) * g
    s = state(k, t) * (1 if half == 0 else -1); z = 14 + (H * s if f == 0 else H * (-1 * (1 - f) + f) + 5 * math.sin(math.pi * f)); z += 26 * math.sin(math.pi * min(1, max(0, (t % 4 - 3.05) / .95)))
    return [{"name": "thumb", "tip": [p[0], p[1], z + .3], "dir": [.1, .35, -1], "r": 6.5}]
