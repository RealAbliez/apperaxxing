from fidgetkit import *
SECONDS = 5
V = chosen(__file__); N = 5; T = V["air"] / math.tan(math.radians(V["taper"])) - .12
def push(t): return keys(t, [(0, 0), (.3, 0), (2.1, 1), (2.75, 1), (4.5, 0), (5, 0)]) * N * T
def lift(k, t):                                        # going up the middle leads and each shell catches the next; coming back the middle sinks into its neighbour first
    up = t < 2.4; j = N - k; s = push(t)
    if k == 0: return 0.0
    if up: return max(0.0, s - j * T)
    return min((N - j) * T, s) if True else 0
def place(t): return {"shell_%d" % k: move(0, 0, lift(k, t)) for k in range(1, N + 1)}
def fingers(t):
    z = lift(N, t); under = keys(t, [(0, 1), (2.2, 1), (2.6, 0), (4.6, 0), (4.95, 1), (5, 1)]); H = V["high"]
    return [{"name": "push", "tip": [0, 0, z - .1 - 24 * (1 - under)], "dir": [0, 0, 1], "r": 8}, {"name": "back", "tip": [0, 0, H + z - 1.6 + 26 * keys(t, [(0, 1), (2.2, 1), (2.7, 0), (4.5, 0), (4.95, 1), (5, 1)])], "dir": [.1, .25, -1], "r": 8}]
def root(t): return move(0, 0, 26)
