from fidgetkit import *
SECONDS = 4
V = chosen(__file__); A, E = V["half_long"], V["ecc"]
_t = np.linspace(0, 2 * math.pi, 3601); _r = A * (1 - E * E) / (1 + E * np.cos(_t)); _s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_r * np.cos(_t)), np.diff(_r * np.sin(_t))))])
def driven(deg):                                       # equal lengths of outline roll past, so the angle comes from the oval's arc length
    n, q = divmod(deg, 360); s = np.interp(math.radians(q), _t, _s); b = np.interp(_s[-1] / 2 - s if s <= _s[-1] / 2 else 1.5 * _s[-1] - s, _s, _t); return 360 * n + (180 - math.degrees(b) if s <= _s[-1] / 2 else 540 - math.degrees(b))
def place(t): q = 360 * 2 * t / 4; return {"driver": rot([0, 0, 1], q), "driven": move(2 * A) @ rot([0, 0, 1], -driven(q))}
def fingers(t):
    d = A * (1 + E) - 7.6; a = math.radians(720 * t / 4 + 180); b = math.radians(180 - driven(720 * t / 4)); return [{"name": "finger", "tip": [d * math.cos(a), d * math.sin(a), 13.1], "dir": [.1, .3, -1], "r": 6}, {"name": "rest", "tip": [2 * A + d * math.cos(b), d * math.sin(b), 11.1], "dir": [.1, .3, -1], "r": 6}]
