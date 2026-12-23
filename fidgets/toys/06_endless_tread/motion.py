from fidgetkit import *
SECONDS = 5
V = chosen(__file__); N, P, RD = int(V["n"]), V["pitch"], V["drum_r"]; R = RD + 2.75; L = (N * P - 2 * math.pi * R) / 2 + .25; PER = 2 * L + 2 * math.pi * R
def path(s):                                           # hinge line's loop, clockwise seen from the front: along the top to +x, round, and back below
    s %= PER
    if s < L: return np.array([-L / 2 + s, R])
    s -= L
    if s < math.pi * R: a = math.pi / 2 - s / R; return np.array([L / 2 + R * math.cos(a), R * math.sin(a)])
    s -= math.pi * R
    if s < L: return np.array([L / 2 - s, -R])
    a = -math.pi / 2 - (s - L) / R; return np.array([-L / 2 + R * math.cos(a), R * math.sin(a)])
def hinges(s0):                                        # each slat is rigid: step round by true chords, sharing the belt's slack out evenly
    s = [s0]
    for _ in range(N):
        a = path(s[-1]); lo, hi = P * .9, P * 1.12
        for _ in range(40):
            q = (lo + hi) / 2; lo, hi = (q, hi) if np.linalg.norm(path(s[-1] + q) - a) < P else (lo, q)
        s.append(s[-1] + q)
    e = PER - (s[-1] - s0); return [path(x + e * i / N) for i, x in enumerate(s)]
def drive(t): return P * keys(t, [(0, 0), (.25, 0), (1.35, 3), (1.75, 3), (2.85, 6), (3.25, 6), (4.35, 9), (5, 9)])
def place(t):
    d = drive(t); H = hinges(d); out = {}
    for i in range(N):
        a, b = H[i], H[i + 1]; q = b - a; out["slat[%d]" % i] = move(a[0], 0, a[1]) @ rot([0, 1, 0], -math.degrees(math.atan2(q[1], q[0])))
    for k, x in enumerate((-L / 2, L / 2)): out["drum[%d]" % k] = move(x, 0, 0) @ rot([0, 1, 0], math.degrees(d / RD))
    return out
def fingers(t):
    x = keys(t, [(0, -14), (.25, -14), (1.35, 13), (1.75, -14), (2.85, 13), (3.25, -14), (4.35, 13), (5, -14)]); z = keys(t, [(0, 0), (1.35, 0), (1.55, 8), (1.75, 0), (2.85, 0), (3.05, 8), (3.25, 0), (4.35, 0), (4.68, 8), (5, 0)])
    return [{"name": "thumb", "tip": [x, 0, R + 5.3 + z], "dir": [.35, 0, -1], "r": 8}]
