from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from contact2d import follow
SECONDS = 4
V = chosen(__file__); N, A, P = int(V["teeth"]), V["depth"], V["pivot"]; HALF = (N // 4 - .5) * 180 / N; RE = V["reach"]
_w = Polygon([((13.4 + A * math.cos(N * a)) * math.cos(a), (13.4 + A * math.cos(N * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24 * N, endpoint=False)])
_a = unary_union([Point(s * RE * math.sin(math.radians(HALF)), RE * math.cos(math.radians(HALF))).buffer(1.6) for s in (1, -1)])
_ang = np.arange(0, 3 * 360 / N + .01, .25); _q = follow(_w, _a, (0, P), _ang); _k = int(round(360 / N / .25)); _tab = _q[_k:2 * _k + 1]       # one settled tooth
def wheel(t): return 360 / N * keys(t, [(0, 0), (4, 6)] if False else [(0, 0), (4, 6, "linear")])
def place(t):
    w = wheel(t); return {"wheel": rot([0, 0, 1], w), "anchor": rot([0, 0, 1], float(np.interp((w % (360 / N)) / .25, range(len(_tab)), _tab)), [0, P, 0])}
def fingers(t):
    a = math.radians(wheel(t) - 90); k = place(t)["anchor"] @ np.array([0, P + 18.6, 7, 1]); return [{"name": "finger", "tip": [8.6 * math.cos(a), 8.6 * math.sin(a), 13.1], "dir": [.15, .25, -1], "r": 6}, {"name": "tap", "tip": [k[0] * .3, P + 19.3, 7], "dir": [0, -1, -.25], "r": 7}]
