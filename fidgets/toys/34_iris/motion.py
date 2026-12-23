from fidgetkit import *
SECONDS = 4
V = chosen(__file__); N, S, H = int(V["leaves"]), V["open_r"], V["pin_r"]; Q = math.atan(S / 2 / H)
def twist(t): return Q * keys(t, [(0, -1), (.2, -1), (1.7, 1), (2.2, 1), (3.7, -1), (4, -1)])
def place(t):                                          # a peg in a straight guide and a radial slot: it slides H tan(twist)
    s = S / 2 + H * math.tan(twist(t)); out = {"rim": rot([0, 0, 1], -math.degrees(twist(t)))}
    for k in range(N): out["leaf[%d]" % k] = out["peg[%d]" % k] = rot([0, 0, 1], 360 * k / N) @ move(s)
    return out
def fingers(t):
    a = -math.degrees(twist(t)); out = []
    for n, q in (("thumb", -60), ("finger", 120)): d = math.radians(q + a); out.append({"name": n, "tip": [(H + 12) * math.cos(d), (H + 12) * math.sin(d), 7.5], "dir": [-math.cos(d), -math.sin(d), -.3], "r": 7})
    return out
