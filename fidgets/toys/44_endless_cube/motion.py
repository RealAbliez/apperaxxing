from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
import foldcube as K
SECONDS = 9
V = chosen(__file__); E = V["size"] / 2; KINDS = K.frames()
def phase(t): i = min(5, int(t / 1.5)); return i + float(smooth((t - 1.5 * i - .12) / 1.2))
def place(t):
    f = phase(t); Ms = K.poses(f); back = K.turn(np.array([0, 1.0, 0]), -math.pi * f / 6, np.array([0, 0, -2.0])); n = {1: 0, -1: 0}; out = {}; Ms = [back @ m for m in Ms]      # six folds leave the block half turned over, so it's turned back a little at a time
    mid = np.mean([(m @ np.r_[c, 1])[:3] for m, c in zip(Ms, K.C)], axis=0)
    for m, c, (s, R) in zip(Ms, K.C, KINDS):
        A = np.eye(4); A[:3, :3] = m[:3, :3] @ R; A[:3, 3] = ((m @ np.r_[c, 1])[:3] - mid) * E + [0, 0, 2.6 * E]; out["%s_cube[%d]" % ("sun" if s > 0 else "sea", n[s])] = A; n[s] += 1
    return out
def fingers(t):
    P = place(t); q = sorted(P.values(), key=lambda a: a[0, 3]); return [{"name": n, "tip": (a[:3, 3] + np.array([s * E * 1.02, 0, 0])).tolist(), "dir": [-s, .15, .1], "r": 7} for n, a, s in (("left", q[0], -1), ("right", q[-1], 1))]
