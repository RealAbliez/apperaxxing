from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from kresling import turn_for
SECONDS = 4
V = chosen(__file__); H, Q0, N, R = V["high"], math.radians(V["twist"]), int(V["sides"]), V["drum_r"]; LOW = .4
def high(t): return H * (1 - (1 - LOW) * keys(t, [(0, 0), (.3, 0), (1.3, 1), (1.9, 1), (3.3, 0), (4, 0)]))
def turn(h): return turn_for(h, H, Q0, R, N)[0]
def place(t): h = high(t); return {"cap": move(0, 0, h - H) @ rot([0, 0, 1], math.degrees(turn(h) - turn(H)))}
def deform(body, v, t):
    if body != "drum": return v
    h = high(t); q = turn(h) - turn(H); u = np.clip((v[:, 2] - 8) / H, 0, 1); w = v.copy(); c, s = math.cos(q), math.sin(q); x, y = v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c      # panels stay flat: every point moves along with its two ends
    w[:, 0] = v[:, 0] * (1 - u) + x * u; w[:, 1] = v[:, 1] * (1 - u) + y * u; w[:, 2] = v[:, 2] - u * (H - h); return w
def fingers(t): h = high(t); return [{"name": "palm", "tip": [0, 0, 15 + h], "dir": [.1, .3, -1], "r": 10}]
