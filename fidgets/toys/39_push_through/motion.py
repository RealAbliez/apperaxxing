from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import spiral_place
SECONDS = 4
V = chosen(__file__); D = 12
def push(t): return D * keys(t, [(0, 0), (.2, 0), (1, -1), (1.3, -1), (2, 0), (2.2, 0), (3, 1), (3.3, 1), (3.9, 0), (4, 0)])
def deform(body, v, t):
    d = push(t); u, g = spiral_place(v, 9, 27, V["wrap"], int(V["arms"])); L = math.radians(V["wrap"]) * 18; q = 1 - u; w = v.copy(); arm = (u > 0) & (u < 1); lean = np.where(arm, d * 6 * q * (1 - q) / L, 0)
    w[:, 2] += d * q * q * (3 - 2 * q); w[:, :2] += g * (lean * (v[:, 2] - V["arm_t"] / 2) / np.sqrt(1 + lean ** 2))[:, None]; return w
def fingers(t):
    d = push(t); a = keys(t, [(0, 1), (1.9, 1), (2.15, 0), (3.95, 0), (4, 1)]); return [{"name": "thumb", "tip": [0, 0, 5 + d + 30 * (1 - a)], "dir": [.1, .3, -1], "r": 7}, {"name": "finger", "tip": [0, 0, d - .1 - 30 * a], "dir": [.1, .3, 1], "r": 7}]
def root(t): return move(0, 0, 24)
