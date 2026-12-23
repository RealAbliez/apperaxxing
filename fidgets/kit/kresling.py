"""Kresling column: how its twist follows its height."""
import math, numpy as np
def turn_for(h, h0, q0, R, n):                         # the twist, in radians, at height h that stretches the two kinds of crease least
    b = lambda q, h: math.sqrt(h * h + 2 * R * R * (1 - math.cos(q))); a = 2 * math.pi / n; b0, c0 = b(q0, h0), b(q0 + a, h0); cost = lambda q: (b(q, h) / b0 - 1) ** 2 + (b(q + a, h) / c0 - 1) ** 2
    lo, hi = q0 - .2, math.pi - a; g = .618
    qs = np.linspace(lo, hi, 60); k = int(np.argmin([cost(q) for q in qs])); lo, hi = qs[max(0, k - 1)], qs[min(59, k + 1)]
    for _ in range(40):
        x, y = hi - g * (hi - lo), lo + g * (hi - lo)
        if cost(x) < cost(y): hi = y
        else: lo = x
    q = (lo + hi) / 2; return q, max(abs(b(q, h) / b0 - 1), abs(b(q + a, h) / c0 - 1))
