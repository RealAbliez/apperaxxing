from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import spiral_place
SECONDS = 5
V = chosen(__file__); MID = [0, 0, 9]
def lean(t):                                           # out one way and let go, then once round the rim and home
    return 20 * keys(t, [(0, 0), (.2, 0), (.8, 1), (1, 1), (1.25, -.12, "out"), (1.5, 0), (2.1, 1), (4.2, 1), (4.8, 0), (5, 0)]), (20 if t < 1.6 else 20 + 360 * keys(t, [(1.6, 0), (2, 0), (4.4, 1), (5, 1)]))
def tilt(t): a, q = lean(t); q = math.radians(q); return rot([-math.sin(q), math.cos(q), 0], a, MID)
def place(t): M = tilt(t); return {"stick": M, "cap": M}
def deform(body, v, t):
    if body != "spider": return v
    M = tilt(t); u, _ = spiral_place(v, 8.6, 19, V["wrap"], int(V["arms"])); q = 1 - u; q = (q * q * (3 - 2 * q))[:, None]; return v + q * ((v @ M[:3, :3].T + M[:3, 3]) - v)
def fingers(t): M = tilt(t); p = M @ np.array([0, 0, 29.4, 1]); return [{"name": "thumb", "tip": p[:3].tolist(), "dir": (M[:3, :3] @ np.array([.05, .2, -1])).tolist(), "r": 8}]
