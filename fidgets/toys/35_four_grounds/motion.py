from fidgetkit import *
SECONDS = 9
def root(t): return rot([0, 0, 1], -360 * keys(t, [(0, 0), (6.4, 1), (9, 1)]))
def fingers(t):
    a = math.radians(20 + 360 * keys(t, [(0, 0), (6.4, 1), (9, 1)])); w = keys(t, [(0, 0), (6.4, 0), (7, 1), (8.4, 1), (9, 0)]); s = .5 + .5 * math.sin(2 * math.pi * t * .75); R = 1 + .07 * math.cos(a - .6) + .035 * math.cos(2 * a + 1.1); q = .92 + .42 * s; r = math.sin(q) ** .82
    p = np.array([29 * R * r * math.cos(a), 22.5 * R * r * math.sin(a), 9.5 + 10.5 * max(0, math.cos(q)) ** (1 / .82) + .6]); d = np.array([-.55 * math.cos(a), -.55 * math.sin(a), -1]); u = 2 * math.pi * (t - 6.4) / 1.3; b = np.array([-1.5 + 4 * math.cos(u), 4 * math.sin(u), 17.6]); p = p * (1 - w) + b * w + np.array([0, 0, 5 * math.sin(math.pi * w)]); d = d * (1 - w) + np.array([-.2, .3, -1]) * w
    M = root(t)[:3, :3]; return [{"name": "finger", "tip": (M @ p).tolist(), "dir": (M @ d).tolist(), "r": 7}]
