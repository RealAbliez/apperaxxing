from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from meander import shape
SECONDS = 8
def way(t): return 2 * keys(t, [(0, 0), (.2, 0), (3.8, 1), (4.2, 1), (7.8, 0), (8, 0)])
def place(t):
    P, D = shape(way(t)); out = {}
    for i in range(12): M = np.eye(4); M[:3, 0] = D[i - 1]; M[:3, 1] = D[i]; M[:3, 2] = np.cross(D[i - 1], D[i]); M[:3, 3] = P[i] * 26 + [0, 0, 24]; out["%s[%d]" % ("yellow" if i % 2 == 0 else "blue", i // 2)] = M
    return out
def fingers(t):
    P, D = shape(way(t)); out = []
    for n, i in (("one", 0), ("two", 6)): p = P[i] * 26; q = p + 13 * .29 * (D[i] - D[i - 1]); r = q / (np.linalg.norm(q) + 1e-9); out.append({"name": n, "tip": (q + r * 7.6 + [0, 0, 24]).tolist(), "dir": (-r).tolist(), "r": 6.5})
    return out
