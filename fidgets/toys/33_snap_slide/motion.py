from fidgetkit import *
SECONDS = 5
V = chosen(__file__); P, A, L = V["pitch"], V["bite"], V["span"]; STOPS = [0, 1, 2, 1, 0, -1, -2, -1, 0]
def slide(t):                                          # the thumb pushes slowly up each notch, and the leaves throw it into the next
    x = 0
    for i, (a, b) in enumerate(zip(STOPS, STOPS[1:])):
        u = min(1, max(0, (t - .15 - i * .6) / .5)); x += (b - a) * (.5 * smooth(u / .7) if u < .7 else .5 + .5 * smooth((u - .7) / .3))
    return P * x
def lift(t): x = slide(t); return A / 2 * (1 - math.cos(2 * math.pi * x / P))
def place(t): m = move(slide(t)); return {"slider": m, "key": m}
def deform(body, v, t):
    if body != "base": return v
    w = v.copy(); y = np.abs(v[:, 1]); m = (np.abs(v[:, 0]) < L / 2) & (y < 4 + V["leaf"] + .05) & (y > 2.7) & (v[:, 2] < V["tall"] + .01); u = np.abs(v[m, 0]) / (L / 2); w[m, 1] += np.sign(v[m, 1]) * lift(t) * (1 - 3 * u ** 2 + 2 * u ** 3); return w
def fingers(t): return [{"name": "thumb", "tip": [slide(t), 0, 11.6], "dir": [.1, .4, -1], "r": 8}]
