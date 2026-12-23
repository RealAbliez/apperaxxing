"""A closed racetrack and a train of beads on it, spaced by straight-line gaps as real beads are."""
import math, numpy as np
def spot(s, R, L):                                     # point on the racetrack at arc length s, starting at the middle of the top straight, going round to the left
    P = 2 * L + 2 * math.pi * R; s = s % P
    if s < L / 2: return np.array([-s, R])
    s -= L / 2
    if s < math.pi * R: a = math.pi / 2 + s / R; return np.array([-L / 2 + R * math.cos(a), R * math.sin(a)])
    s -= math.pi * R
    if s < L: return np.array([-L / 2 + s, -R])
    s -= L
    if s < math.pi * R: a = -math.pi / 2 + s / R; return np.array([L / 2 + R * math.cos(a), R * math.sin(a)])
    return np.array([L / 2 - (s - math.pi * R), R])
def train(s0, n, R, L):                                # n beads with equal straight-line gaps all round, found by secant steps; returns the arc places and the gap
    P = 2 * L + 2 * math.pi * R; at = lambda s: tuple(map(float, spot(s, R, L)))
    def walk(c):
        s = s0; out = [s]; p = at(s)
        for _ in range(n):
            q = s + c
            for _ in range(7):                         # straight-line distance grows almost one for one with arc length
                b = at(q); e = c - math.hypot(b[0] - p[0], b[1] - p[1]); q += e
                if abs(e) < 1e-7: break
            s = q; p = at(s); out.append(s)
        return out
    a, b = P / n * .97, P / n; fa, fb = walk(a)[-1] - s0 - P, walk(b)[-1] - s0 - P
    for _ in range(12):
        if abs(fb) < 1e-6 or fa == fb: break
        a, b, fa = b, b - fb * (b - a) / (fb - fa), fb; fb = walk(b)[-1] - s0 - P
    return walk(b)[:n], b
