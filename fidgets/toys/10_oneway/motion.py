from fidgetkit import *
SECONDS = 4
V = chosen(__file__); N, H, PL = int(V["teeth"]), V["tooth_h"], V["pawl_len"]; R = 18.4; MID = R - H - 1.6; SWEEP = math.degrees(PL / MID); NUDGE = 120 / N
def turn(t):                                           # four strokes of the thumb, clockwise, two teeth each
    k, u = divmod(t, 1.0); return -360 / N * 2 * (min(k, 4) + (keys(u, [(0, 0), (.1, 0), (.62, 1), (1, 1)]) if k < 4 else 0))
def lift(j, w):                                        # how far the ramp pushes pawl j in: it climbs, then drops off the tooth
    u = (((120 + NUDGE) * j + .35 - w) * N / 360) % 1; return max(0, H * (u / 1.05 if u > .05 else u * 0) - .12)
def place(t): return {"wheel": rot([0, 0, 1], turn(t))}
def deform(body, v, t):
    if body != "core": return v
    w = v.copy(); r = np.hypot(v[:, 0], v[:, 1]); a = np.degrees(np.arctan2(v[:, 1], v[:, 0]))
    for j in range(3):
        d = (a - (120 + NUDGE) * j + 180) % 360 - 180; m = (r > MID - V["pawl_t"] / 2 - .3) & (r < R) & (d > -1) & (d < SWEEP - .5) & (np.abs(v[:, 2] - 5.05) > -1)
        s = np.clip((SWEEP - d) / SWEEP, 0, 1); q = lift(j, turn(t)) * s * s * (3 - s) / 2; w[m, :2] *= (1 - q[m] / r[m])[:, None]
    return w
def fingers(t):
    u = t % 1; a = math.radians(keys(u, [(0, -62), (.1, -62), (.62, -92), (1, -62)])); out = keys(u, [(0, 0), (.62, 0), (.8, 6), (1, 0)]); r = 25 + out
    return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), 6.3], "dir": [-math.cos(a), -math.sin(a), -.15], "r": 8}]
