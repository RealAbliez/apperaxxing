from fidgetkit import *
SECONDS = 6
V = chosen(__file__); T, L, D = V["arm_t"], V["arm_len"], V["notch"]; BORE = 11.4; MID = BORE - D - .9 - T / 2; SWEEP = math.degrees(L / MID); STOPS = [12, 10, 8, 6]
def turns(k, t):                                       # each ring in turn clicks on by two stops
    u = t - 1.4 * k - .1; p = 360 / STOPS[k]; return p * keys(u, [(0, 0), (.42, .5, "in"), (.5, 1, "out"), (.62, 1), (1.04, 1.5, "in"), (1.12, 2, "out")])
def press(k, t):                                       # the bump rides out of its notch and back in
    p = 360 / STOPS[k]; a = (turns(k, t) + p / 2) % p - p / 2; x = abs(math.radians(a)) * BORE; w = math.sqrt(1.6 ** 2 - (1.6 - D) ** 2); return (D - .17) * float(smooth(x / max(.6, w - .55)))
def place(t): return {"ring_%d" % (k + 1): rot([0, 0, 1], turns(k, t)) for k in range(4)}
def deform(body, v, t):
    if body != "core": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
    for k in range(4):
        d = (a - 90 * k + 180) % 360 - 180; m = (r > MID - T / 2 - .25) & (d > -8) & (d < SWEEP - .5) & (r < BORE + D); s = np.clip((SWEEP - d) / SWEEP, 0, 1.1)
        q = press(k, t) * s * s * (3 - s) / 2; w[m, :2] *= (1 - q[m] / r[m])[:, None]
    return w
def fingers(t):
    k = min(3, max(0, int((t - .1) / 1.4))); u = t - 1.4 * k - .1; a = math.radians(-75 + keys(u, [(-.1, 0), (0, 0), (1.12, 50), (1.2, 50), (1.4, 0)])); lo = [6.4, 13.7, 21, 28.3, 6.4]; z = keys(t, [(0, 6.4)] + [q for i in range(4) for q in ((1.25 + 1.4 * i, lo[i]), (1.48 + 1.4 * i, lo[i + 1]))] + [(6, 6.4)]); r = 17 + keys(u, [(0, 0), (1.12, 0), (1.27, 5), (1.38, 0)])
    return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), z], "dir": [-math.cos(a), -math.sin(a), -.1], "r": 7}]
