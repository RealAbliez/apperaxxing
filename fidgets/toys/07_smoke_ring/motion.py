from fidgetkit import *
SECONDS = 4
V = chosen(__file__); N, R, RB = int(V["beads"]), V["ring_r"], V["bead_r"]
def roll(t): return 360 / 7 * keys(t, [(0, 0), (.2, 0), (1.5, 3), (2, 3), (3.3, 6), (4, 6)])
def place(t):
    out = {}
    for i in range(N):
        a = (i + .5) * 360 / N; out["bead%s[%d]" % ("_b" if i % 2 else "", i // 2)] = rot([0, 0, 1], a) @ move(R) @ rot([0, 1, 0], roll(t))
    return out
def fingers(t):                                       # two fingers push the outside down; the inside comes up through the hole
    out = []
    a = math.radians(-60); s = keys(t, [(0, 50), (.2, 50), (1.5, -45), (2, 50), (3.3, -45), (4, 50)]); far = keys(t, [(0, 0), (1.5, 0), (1.75, 9), (2, 0), (3.3, 0), (3.65, 9), (4, 0)])
    for q in (-90, 90):
        a = math.radians(q); b = math.radians(s); r = RB - .4 + far; d = R + r * math.cos(b); out.append({"name": "f%d" % q, "tip": [d * math.cos(a), d * math.sin(a), r * math.sin(b)], "dir": [-math.cos(a), -math.sin(a), -.3], "r": 7})
    return out
