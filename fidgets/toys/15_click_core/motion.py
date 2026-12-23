from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from latch import sizes, state, HALF
from shapes import spiral_place
SECONDS = 5
V = chosen(__file__); G = sizes(V); OUT = G["B"]; IN = G["z0"] + G["k"] * HALF; DOWN = G["z0"] - G["k"] * HALF - .35
def edge(t): return keys(t, [(0, OUT), (.3, OUT), (.95, DOWN), (1.3, DOWN), (1.7, IN), (2.5, IN), (2.95, DOWN), (3.3, DOWN), (3.95, OUT), (5, OUT)])
from scipy.optimize import brentq
FREE = brentq(lambda t: edge(t) - IN - .001, 3.3, 3.95)     # when the rising button lets the ring go
def ring(t):                                           # the ring slips half a step at the bottom of each press, and the other half as the button comes back
    B = edge(t); n = 0; u = 0.0
    for s in (1.0, 1.7, 3.0, FREE):                   # the four slips
        if t >= s + .12: n += 1
        elif t > s: u = float(smooth((t - s) / .12)); break
        else: break
    a, z = state(B, n, G)
    if u > 0: q = HALF * (n + u); c = min(G["z0"] + G["k"] * (q % 22.5), B + G["k"] * ((q - HALF) % 22.5)); a, z = q, (min(z, c) if u < 1 else c)
    return a, z
def place(t): a, z = ring(t); return {"button": move(0, 0, edge(t) - OUT), "cam": move(0, 0, z - G["top"] - .03) @ rot([0, 0, 1], a)}
def deform(body, v, t):
    if body != "spring": return v
    d = ring(t)[1] - G["top"] - V["preload"] - .05; u, g = spiral_place(v, 5, 15.6, 330, 3); w = v.copy(); u = np.minimum(u / .9, 1); w[:, 2] += d * u * u * (3 - 2 * u); return w     # the last tenth of each arm merges into the stiff rim
def fingers(t): return [{"name": "thumb", "tip": [0, 0, G["cap"] - 1.1 + edge(t) - OUT], "dir": [.1, .3, -1], "r": 9}]
