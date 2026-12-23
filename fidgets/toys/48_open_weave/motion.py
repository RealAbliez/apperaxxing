from fidgetkit import *
SECONDS = 4.5
V = chosen(__file__); H, CC = V["tile"] / 2, V["tile"] / 2 - V["ear"] - .25; MOST = math.atan(CC / H)
KIND = {(0, 0): ('corner_a', 0), (0, 1): ('edge_b', 270), (0, 2): ('edge_a', 270), (0, 3): ('corner_b', 270), (1, 0): ('edge_b', 0), (1, 1): ('inner_a', 0), (1, 2): ('inner_b', 0), (1, 3): ('edge_a', 180), (2, 0): ('edge_a', 0), (2, 1): ('inner_b', 0), (2, 2): ('inner_a', 0), (2, 3): ('edge_b', 180), (3, 0): ('corner_b', 90), (3, 1): ('edge_a', 90), (3, 2): ('edge_b', 90), (3, 3): ('corner_a', 180)}
def turn(t): return MOST * keys(t, [(0, 0), (.3, 0), (1.8, 1), (2.3, 1), (4, 0), (4.5, 0)])
def pitch(q): return 2 * (H * math.cos(q) + CC * math.sin(q))
def place(t):                                          # neighbours turn opposite ways, and the hinge between them fixes the spacing
    q = turn(t); p = pitch(q); out = {}; seen = {}
    for i in range(4):
        for j in range(4):
            n, a = KIND[(i, j)]; k = seen.get(n, 0); seen[n] = k + 1; many = sum(1 for x in KIND.values() if x[0] == n) > 1; out[n + ("[%d]" % k if many else "")] = move((i - 1.5) * p, (j - 1.5) * p) @ rot([0, 0, 1], math.degrees(q) * (1 if (i + j) % 2 == 0 else -1)) @ rot([0, 0, 1], a)
    return out
def fingers(t): p = pitch(turn(t)); x = 1.5 * p + H * .4; return [{"name": n, "tip": [s * x, y * p, 7.8], "dir": [-s * .25, .3, -1], "r": 7} for n, s, y in (("right", 1, -.5), ("left", -1, .5))]
