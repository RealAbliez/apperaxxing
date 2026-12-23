from fidgetkit import *
SECONDS = 4
V = chosen(__file__); HALF, H, DEEP = V["span"] / 2, V["rise"], V["deep"]
def travel(t):                                         # 0 up, 1 down: pushed slowly to the middle, then it jumps ahead of the finger
    return keys(t, [(0, 0), (.35, 0), (1.05, .46, "in"), (1.12, 1.03, "out"), (1.2, 1), (2.3, 1), (3.0, .54, "in"), (3.07, -.03, "out"), (3.15, 0), (4, 0)])
def line(x, q):                                        # leaf height at x: first buckling mode, with the fifth mode keeping its length on the way through
    c = 1 - 2 * q; s = min(1, max(-1, c)); a5 = (s - s * math.sqrt(max(0, 10 - 9 * s * s))) / 10; a1 = c - a5; X = (x + HALF) / (2 * HALF)
    return H / 2 * (a1 * (1 - np.cos(2 * math.pi * X)) + a5 * (1 - np.cos(6 * math.pi * X)) - 1)
def place(t): return {}
def deform(body, v, t):
    w = v.copy(); q = travel(t); x = np.clip(np.abs(v[:, 0]), 6.5, HALF); m = (np.abs(v[:, 0]) < HALF + .01) & (np.abs(v[:, 1]) < 11.5); shape = lambda u: line(np.maximum(u, 0), q) - line(np.maximum(u, 0), 0)
    g = (x - 6.5) / (HALF - 6.5) * HALF; w[m, 1] += shape(g)[m]; return w
def fingers(t):
    q = travel(t); s = keys(t, [(0, 1), (1.2, 1), (1.9, -1), (3.2, -1), (3.9, 1), (4, 1)]); y = H / 2 - 2 * H * q; return [{"name": "thumb", "tip": [0, y + 2.6 * s, DEEP + 4.6], "dir": [.1, -.55 * s, -1], "r": 7}]
