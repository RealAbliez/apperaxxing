"""Closed loop of quarter bends joined by swivels. Its centre line is a closed polygon of equal sides that turns a right angle at every corner; three-fold symmetry leaves two free motions."""
import math, numpy as np
from scipy.optimize import brentq
N = 12


def swing(z, s):
    z = np.asarray(z, float); q = np.sqrt(np.maximum(1 - z ** 2, 1e-9)); c = -z * np.roll(z, -1) / (q * np.roll(q, -1)); return None if np.abs(c).max() >= .995 else np.array(s) * np.arccos(c), q


def polygon(z, s):
    w, q = swing(z, s); a = np.concatenate([[0], np.cumsum(w[:3])]); d = np.stack([q * np.cos(a), q * np.sin(a), z], 1); D = []
    for k in range(3):
        c, n = math.cos(2 * math.pi * k / 3), math.sin(2 * math.pi * k / 3); D.append(d @ np.array([[c, n, 0], [-n, c, 0], [0, 0, 1]]))
    D = np.concatenate(D); P = np.concatenate([[np.zeros(3)], np.cumsum(D, 0)[:-1]]); return P - P.mean(0), D          # corner i sits between side i - 1 and side i


def close(a, b, s, guess, m):
    """Third rise that closes the loop, near `guess`."""
    def f(c):
        w = swing([a, b, c, -a - b - c], s)[0] if max(abs(c), abs(a + b + c)) < .97 else None
        return np.nan if w is None else w.sum() - m
    for reach in (.02, .12, .004):                    # near the end of the range the root sits close to where the loop can't close, so look finely too
        g = np.linspace(guess - reach, guess + reach, 25); v = [f(x) for x in g]; r = [brentq(f, g[i], g[i + 1]) for i in range(24) if np.isfinite(v[i]) and np.isfinite(v[i + 1]) and v[i] * v[i + 1] <= 0]
        if r: return min(r, key=lambda x: abs(x - guess))


def gap(P, D, R):
    """Least distance between the centre lines of bends that aren't neighbours, in units where a side is 2 R."""
    P = P * 2 * R; t = np.linspace(0, math.pi / 2, 9); A = []
    for i in range(N): x, y = D[i - 1], D[i]; A.append(P[i] + R * ((-1 + np.sin(t))[:, None] * x + (1 - np.cos(t))[:, None] * y))
    A = np.array(A); best = 99
    for i in range(4):
        for j in range(N):
            if (j - i) % N in (0, 1, N - 1): continue
            best = min(best, np.sqrt(((A[i][:, None] - A[j][None]) ** 2).sum(2)).min())
    return best


SPOTS = [(-.11126757967243872, .4777710619320169, .48419658569688595), (.39214095266605675, -.6166801595653657, .581287017781968), (-.5790001268474121, -.3004509931197641, .9405093786021657)]; HAND = (1, 1, 1, -1)
_path = {}
def shape(u):
    """Loop shape at u = 0 to 2: from the first spot through the second to the third. Returns corners (sides of length 1) and directions."""
    if not _path:                                      # follow the closing condition in small steps, so it never jumps to another branch
        c = SPOTS[0][2]
        for k in range(161):
            v = k / 80; n = min(1, int(v)); f = v - n; a, b = [SPOTS[n][i] * (1 - f) + SPOTS[n + 1][i] * f for i in (0, 1)]; c = close(a, b, HAND, c, 2 * math.pi / 3); _path[k] = (a, b, c)
    k = min(159, int(u * 80)); f = u * 80 - k; p, q = _path[k], _path[k + 1]; a, b = p[0] * (1 - f) + q[0] * f, p[1] * (1 - f) + q[1] * f; c = close(a, b, HAND, p[2] * (1 - f) + q[2] * f, 2 * math.pi / 3); return polygon([a, b, c, -a - b - c], HAND)
