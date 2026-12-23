from fidgetkit import *
SECONDS = 4
V = chosen(__file__); A, N, R = V["lift"], int(V["pins"]), V["ring_r"]; T = math.atan(A / R); M = 7.6 + A
def spin(t): return 360 * 2 * t / 4
def lift(q):                                           # height of a round-footed pin on the tilted track at angle q from its high side
    c = math.cos(math.radians(q)); e = 1.4 * math.sqrt(1) + 2.3; return M + A * c + (2.3 / math.cos(T) - 2.3) + 1.4 * math.tan(T) + .02
def place(t):
    w = spin(t); out = {"rotor": rot([0, 0, 1], w)}
    for k in range(N): q = 360 * k / N; out["pin[%d]" % k] = move(R * math.cos(math.radians(q)), R * math.sin(math.radians(q)), lift(q - w))
    return out
def fingers(t):
    a = math.radians(spin(t) - 60); b = math.radians(spin(t) % 90 - 100) ; r = 27 + (0 if spin(t) % 90 < 70 else 5 * math.sin(math.pi * (spin(t) % 90 - 70) / 20)); b = math.radians((spin(t) % 90 if spin(t) % 90 < 70 else 70 * (90 - spin(t) % 90) / 20) - 110)
    return [{"name": "finger", "tip": [r * math.cos(b), r * math.sin(b), 3.4], "dir": [-math.cos(b), -math.sin(b), .1], "r": 7}]
