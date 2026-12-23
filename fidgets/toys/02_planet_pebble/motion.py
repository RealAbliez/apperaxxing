from fidgetkit import *
SECONDS = 6
V = chosen(__file__); M = V["m"]; TOTAL = 2 * 360 * 4 / 4        # carrier goes half way round: every planet lands on another's place
def sun(t): return TOTAL * keys(t, [(0, 0), (.4, 0), (5.6, 1), (6, 1)])
def place(t):
    s = sun(t); c = s / 4; p = c * (1 - 3); P = {"sun": rot([0, 0, 1], s)}
    for k in range(4): P["planet[%d]" % k] = rot([0, 0, 1], c) @ move(12 * M * math.cos(math.pi / 2 * k), 12 * M * math.sin(math.pi / 2 * k)) @ rot([0, 0, 1], p - c + 165 + 180 * k)
    return P
def fingers(t):
    a = math.radians(sun(t)); return [{"name": "thumb", "tip": [2 * math.cos(a), 2 * math.sin(a), 17.4], "dir": [.2 * math.cos(a), .2 * math.sin(a), -1], "r": 7}]
