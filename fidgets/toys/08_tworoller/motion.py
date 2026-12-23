from fidgetkit import *
SECONDS = 6
V = chosen(__file__); R, D, r = V["disc_r"], V["spacing"], 2.0; c = D / 2
def _lines(n=361):                                     # every line the hull can rest on: (point, direction, outward normal)
    lim = math.acos(R / (R + D)); out = []
    for side in (1, -1):
        for k in range(n - 1):
            f = lim + (2 * math.pi - 2 * lim) * (k + .5) / (n - 1); f = f if side > 0 else 2 * math.pi - f; P = np.array([-c + R * math.cos(f), 0, R * math.sin(f)])
            q = math.acos(max(-1, min(1, R * math.cos(f) / (R - D * math.cos(f))))) * side; Q = np.array([c + R * math.cos(q), R * math.sin(q), 0])
            T = np.array([-math.sin(f), 0, math.cos(f)]); N = np.cross(Q - P, T); N /= np.linalg.norm(N); out.append((P, Q, N if N @ P > 0 else -N))
    return out
L = _lines(); W = []; M = np.eye(4)
def _turn(axis, a, p): return rot(axis, math.degrees(a), p)
_P, _Q, _N = L[180]; _u = (_Q - _P) / np.linalg.norm(_Q - _P); B = np.array([_u, np.cross(-_N, _u) * 1.0, -_N]); START = np.eye(4); START[:3, :3] = B
START[:3, 3] = [0, 0, r + _N @ _P]                      # rests on the desk along its first line
def _roll(i0, i1):
    W = {i0: START.copy()}; M = START.copy(); step = 1 if i1 > i0 else -1; m = len(L)
    for i in range(i0, i1, step):                      # turn about each touching line in turn: rolling without slip or twist
        (P, Q, N), (P2, Q2, N2) = L[i % m], L[(i + step) % m]; ax = np.cross(N2, N); s = np.linalg.norm(ax)
        if s > 1e-9: M = M @ _turn(ax / s, math.asin(min(1, s)), (P + Q + P2 + Q2) / 4 + r * (N + N2) / 2)
        W[i + step] = M.copy()
    return W
WAY = {**_roll(180, -190), **_roll(180, 550)}
MID = (WAY[-188][:3, 3] + WAY[548][:3, 3]) / 2
def root(t):
    x = keys(t, [(0, 0), (.3, 0), (1.7, 365, "inout"), (4.3, -365, "inout"), (5.7, 0, "inout"), (6, 0)]) + 180; i = int(math.floor(x)); f = x - i; A, B2 = WAY[i], WAY[i + 1]; K = A * (1 - f) + B2 * f
    U, _, Vt = np.linalg.svd(K[:3, :3]); K = K.copy(); K[:3, :3] = U @ Vt; K[:3, 3] -= [MID[0], MID[1], 0]; return K
def place(t): return {}
def fingers(t):
    p = root(min(t, .3))[:3, 3]; d = keys(t, [(0, 30), (.3, 21), (.62, 21), (1.0, 60), (5, 60), (6, 30)]); q = root(t)[:3, 3]; w = root(.8)[:3, 3] - p; w /= np.linalg.norm(w); k = q if t < .62 else root(.62)[:3, 3]
    return [{"name": "finger", "tip": [k[0] - w[0] * d, k[1] - w[1] * d, 24 + max(0, d - 21) * .5], "dir": [w[0], w[1], -.7], "r": 7}]
