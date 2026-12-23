from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from race import train, spot
SECONDS = 6
V = chosen(__file__); R, L = V["turn_r"], V["run"]; P = 2 * L + 2 * math.pi * R; N = int(P / (2 * V["foot"] + .12))
def lead(t): return P * keys(t, [(0, 0), (.1, 0), (5.9, 1), (6, 1)])
def place(t): s = train(lead(t), N, R, L)[0]; return {("driver" if k == 0 else "bead[%d]" % (k - 1)): move(*spot(q, R, L), 0) for k, q in enumerate(s)}
def fingers(t): p = spot(lead(t), R, L); return [{"name": "finger", "tip": [float(p[0]), float(p[1]), 14.7], "dir": [.1, .35, -1], "r": 6.5}]
