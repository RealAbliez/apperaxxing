from fidgetkit import *
SECONDS = 6
V = chosen(__file__); R = V["belly"]; PERIOD = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["period_s"]
def lean(t):                                           # tip as a vector, degrees: pushed over, let go, then a slow swinging circle that dies away
    if t < .8: return np.array([keys(t, [(0, 0), (.15, 0), (.8, 42)]), 0.])
    u = t - .8; w = 2 * math.pi / PERIOD; d = math.exp(-u / 1.15) * keys(u, [(0, 1), (3.9, 1), (5.0, 0)]); return 42 * d * np.array([math.cos(w * u), .45 * math.sin(w * u) * min(1, u * 3)])
def root(t):
    a = lean(t); q = np.linalg.norm(a)
    if q < 1e-6: return np.eye(4)
    d = a / q; return move(R * math.radians(a[0]), R * math.radians(a[1])) @ rot([-d[1], d[0], 0], q, [0, 0, R])      # rolls on its round belly without slipping
def place(t): return {}
def fingers(t):
    if t < .8 or t > 5.6: k = root(t if t < 1 else 0); p = k @ np.array([-3, 0, V["tall"] - .9, 1]); return [{"name": "finger", "tip": p[:3].tolist(), "dir": (k[:3, :3] @ np.array([.75, 0, -.65])).tolist(), "r": 7}]
    p = root(.7999) @ np.array([-3, 0, V["tall"] - .9, 1]); u = keys(t, [(.8, 0), (1.3, 1, "out"), (4.6, 1), (5.6, 0)]); b = np.array([-3, 0, V["tall"] - .9]); p = (p[:3] * keys(t, [(.8, 1), (1.3, 1), (4.6, 0)]) + b * keys(t, [(.8, 0), (1.3, 0), (4.6, 1)])) + np.array([-34, 0, 26]) * u
    return [{"name": "finger", "tip": p.tolist(), "dir": [.75, 0, -.65], "r": 7}]
