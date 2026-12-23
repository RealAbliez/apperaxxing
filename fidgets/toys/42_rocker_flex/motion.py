"""Stillwave rocks. One body: the base stays, the pad turns, and each leaf takes the shape that the beam solver in optimize.py finds."""
from fidgetkit import *
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("stillwave_beams", Path(__file__).with_name("optimize.py")); beams = importlib.util.module_from_spec(_s); _s.loader.exec_module(beams)
SECONDS = 6.5
LEAF, THICK, LEAN, WAIST = 31.0, 0.8, math.radians(42.5), 5.0        # rocker.part
R0 = LEAF / 2; ROOT_Z = R0 * math.cos(LEAN); DISH_Z = ROOT_Z + 3.2; DISH_R = (14.5 ** 2 + 2.4 ** 2) / (2 * 2.4)
FULL = 17.95                                                         # the leg lands at 18
LEG_LOW = (R0 + 3 + .9 + 1.3) * math.sin(math.radians(48))          # the legs' level ends
ANG = np.array([math.pi / 2 - LEAN, math.pi / 2 + LEAN])            # leaf 0 leans right going up, leaf 1 leans left


def _table():
    """Leaf shapes and the pad's drift for every whole degree of rock to the left, pushed by a thumb 9.5 mm off centre."""
    P, D = [], []; s = np.linspace(-R0, R0, 37)
    for d in range(0, 20):
        if d == 0: P.append(np.array([[s * math.cos(a), s * math.sin(a), 0 * s + a] for a in ANG])); D.append([0, 0]); continue
        x = beams.solve(LEAF, THICK, LEAN, WAIST, math.radians(d), "thumb", a=beams.REACH, h=DISH_Z, trace=True)
        P.append(np.array([[[float(q[k][0]) for q in path] for k in range(3)] for path in x["paths"]])); D.append(x["shift"][0])
    return s, np.array(P), np.array(D)
_S, _P, _D = _table()


def shape(deg):
    """Both leaves' lines (x, z, slope along s) and the pad's drift at this rock; to the right is the mirror image."""
    a = min(abs(deg), 18.99); i = int(a); f = a - i; P = _P[i] * (1 - f) + _P[i + 1] * f; D = _D[i] * (1 - f) + _D[i + 1] * f
    if deg < 0: P = P[::-1].copy(); P[:, 0] *= -1; P[:, 2] = math.pi - P[:, 2]; D = D * [-1, 1]
    return P, D


def turned(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); D = shape(deg)[1]; q = np.array(p, float)
    x, z = q[..., 0].copy(), q[..., 2].copy(); q[..., 0] = c * x - s * z + D[0]; q[..., 2] = s * x + c * z + D[1]; return q


def regions(v):
    """0 base, 1 pad, 2 leaf leaning right, 3 leaf leaning left."""
    x, z = v[:, 0], v[:, 2]; r = np.hypot(x, z); a = np.degrees(np.arctan2(z, np.abs(x))); out = np.zeros(len(v), int)
    out[(r < 22.25) & ((z > 0) | ((r > 18.95) & (z > -LEG_LOW - .2)))] = 1
    n = np.abs(np.outer(z, np.cos(ANG)) - np.outer(x, np.sin(ANG))); near = (r < R0 - .03) & (np.abs(z) < ROOT_Z - 1e-3)
    # where the two cross, the front leaf is the one in front of the middle plane
    k = np.where(np.abs(n[:, 0] - n[:, 1]) < 1.6, (v[:, 1] < .5).astype(int), np.argmin(n, axis=1)); out[near] = 2 + k[near]; return out


def bent(v, deg):
    w = v.copy(); g = regions(v); P, _ = shape(deg); m = g == 1; w[m] = turned(v[m], deg)
    for k in (0, 1):
        m = g == 2 + k; c, s = math.cos(ANG[k]), math.sin(ANG[k]); along = v[m, 0] * c + v[m, 2] * s; off = v[m, 2] * c - v[m, 0] * s
        X, Z, A = (np.interp(along, _S, P[k][j]) for j in range(3)); w[m, 0] = X - off * np.sin(A); w[m, 2] = Z + off * np.cos(A)
    return w


def rock(t):
    """Degrees, left side down when positive: two full rocks to the stops, quicker small ones, then let go."""
    return keys(t, [(0, 0), (.25, 0), (.85, FULL, "inout"), (1.0, FULL), (1.75, -FULL, "inout"), (1.9, -FULL), (2.55, 12, "inout"), (3.05, -12, "inout"), (3.55, 12, "inout"), (4.05, -12, "inout"), (4.3, -12),
                    (4.42, 2.2, "out"), (4.54, -1.0, "inout"), (4.66, 0, "inout"), (SECONDS, 0)])


def joints(t): return {}
def deform(body, v, t): return bent(v, rock(t))


def fingers(t):
    """The thumb rolls across the dish and always presses the side that's going down. Near the end it lets go."""
    deg = rock(t); up = keys(t, [(0, 0), (4.28, 0), (4.62, 1, "out"), (5.2, 1), (6.0, 0, "inout"), (SECONDS, 0)])
    ride = keys(t, [(0, 1), (4.28, 1), (4.34, 0, "linear"), (6.0, 0), (6.05, 1, "linear"), (SECONDS, 1)])
    side = keys(t, [(0, 0), (4.3, 0), (4.31, 1, "linear"), (5.2, 1), (6.0, 0, "inout"), (SECONDS, 0)])        # after letting go, it drifts back to the middle
    d = deg if ride > 0 else 0.0
    if 4.3 <= t < 6.02: d = -12.0 * side
    u = -beams.REACH * d / FULL; tip = turned(np.array([u, 0, DISH_Z + DISH_R - math.sqrt(DISH_R ** 2 - u * u)]), d if t < 4.3 or t >= 6.02 else -12.0 * side)
    lean = math.radians(d) * .7; tip = tip + [0, 3 * up, 15 * up]
    return [{"name": "thumb", "tip": tip.tolist(), "dir": [-math.sin(-lean) * 1.0, -.42, -math.cos(lean)], "r": 8}]
