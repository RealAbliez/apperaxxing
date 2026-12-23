from fidgetkit import *
SECONDS = 6
V = chosen(__file__); P = V["pitch"]; START = {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1), 5: (1, 1), 6: (2, 1), 7: (0, 2), 8: (1, 2)}
def _plan():                                           # the empty square walks three times round the back right corner, and every tile is home again
    at = dict(START); gap = (2, 2); out = []
    for d in [(0, -1), (-1, 0), (0, 1), (1, 0)] * 3:
        c = (gap[0] + d[0], gap[1] + d[1]); k = next(i for i, q in at.items() if q == c); out.append((k, c, gap)); at[k] = gap; gap = c
    return out
MOVES = _plan(); STEP = 5.4 / len(MOVES)
def where(k, t):
    p = np.array(START[k], float)
    for i, (j, a, b) in enumerate(MOVES):
        if j == k: u = smooth((t - .3 - i * STEP) / (STEP * .6)); p = np.array(a) * (1 - u) + np.array(b) * u if u > 0 else p
    return p
def place(t): return {"tile_%d" % k: move((where(k, t)[0] - 1) * P, (where(k, t)[1] - 1) * P) for k in range(1, 9)}
def fingers(t):
    i = min(len(MOVES) - 1, max(0, int((t - .3) / STEP))); k = MOVES[i][0]; n = MOVES[(i + 1) % len(MOVES)][0]; u = float(smooth(((t - .3 - i * STEP) / STEP - .62) / .36)) if t > .3 else 0; p = where(k, t) * (1 - u) + where(n, t) * u; first = where(MOVES[0][0], 0)
    return [{"name": "thumb", "tip": [(p[0] - 1) * P, (p[1] - 1) * P, 10.6 + 5 * math.sin(math.pi * u)], "dir": [.1, .4, -1], "r": 6.5}]
