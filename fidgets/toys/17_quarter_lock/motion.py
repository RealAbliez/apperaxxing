from fidgetkit import *
SECONDS = 5
V = chosen(__file__); DROP, WRAP = V["drop"], V["wrap"]; PRESS = DROP + .45; PRE = .95 - .05 + 0 * DROP
def down(t):                                           # pressed, turned, then the spring lifts it into the next pocket
    return keys(t, [(0, 0), (.3, 0), (.65, PRESS), (1.3, PRESS), (1.42, 0, "out"), (2.5, 0), (2.85, PRESS), (3.5, PRESS), (3.62, 0, "out"), (5, 0)])
def twist(t): return keys(t, [(0, 0), (.7, 0), (1.28, 90), (2.9, 90), (3.48, 0), (5, 0)])
def place(t): return {"top": move(0, 0, -down(t)) @ rot([0, 0, 1], twist(t))}
def deform(body, v, t):
    if body != "spring": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); s = np.clip((r - 11.1) / 4.2, 0, 1); w[:, 2] -= down(t) * s * s * (3 - 2 * s); return w
def fingers(t):
    a = math.radians(twist(t)); z = 2.6 + PRESS + .5 + V["arm_t"] + PRESS + .4 + DROP + 5 - down(t); out = []
    for k, q in enumerate((35, 215)): b = math.radians(q) + a; out.append({"name": "f%d" % k, "tip": [20 * math.cos(b), 15 * math.sin(b) if False else 17 * math.sin(b), z], "dir": [-.25 * math.cos(b), -.25 * math.sin(b), -1], "r": 6.5})
    return out
