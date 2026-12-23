from fidgetkit import *
SECONDS = 5
V = chosen(__file__); N, L = int(V["pairs"]), V["arm"]; F = math.pi / N; RI = 8.7 / (2 * math.sin(F)); RC0 = RI * math.cos(F) + math.sqrt(L * L - (RI * math.sin(F)) ** 2); RC1 = math.sqrt(L * L - 4.35 ** 2) / math.sin(F)
def grow(t): return RC0 + (RC1 - RC0) * keys(t, [(0, 0), (.3, 0), (2.1, 1), (2.6, 1), (4.5, 0), (5, 0)])
def outer(rc): return rc * math.cos(F) + math.sqrt(max(0, L * L - (rc * math.sin(F)) ** 2))
def lean(rc): r = outer(rc); return math.degrees(math.atan2(r * math.sin(F), r * math.cos(F) - rc))
def place(t):                                          # every joint stays on its own spoke, so one number moves the whole ring
    rc = grow(t); q = lean(rc) - lean(RC0); out = {}
    for k in range(N):
        A = rot([0, 0, 1], 360 * k / N); out["under[%d]" % k] = A @ move(rc) @ rot([0, 0, 1], q) @ move(-RC0); out["over[%d]" % k] = A @ move(rc) @ rot([0, 0, 1], -q) @ move(-RC0)
    return out
def fingers(t): r = outer(grow(t)) * math.cos(0) + 4; return [{"name": "right", "tip": [r, 0, 9.5], "dir": [-.3, .1, -1], "r": 7}, {"name": "left", "tip": [-r, 0, 9.5], "dir": [.3, .1, -1], "r": 7}]
