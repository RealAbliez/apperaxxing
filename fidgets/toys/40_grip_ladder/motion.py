from fidgetkit import *
SECONDS = 5
V = chosen(__file__); G = V["gap"]; T1, T2, T3 = V["t1"], V["t2"], V["t3"]; B1 = 26.0; B2 = B1 - (G + T1) / 2 - .6; B3 = B2 - (G + T2) / 2 - .6; Y2 = .6 - (G + T1) / 2; Y3 = Y2 - (G + T2) / 2 + .6; A1 = 31; A2 = A1 - G - T1 - 3.4; A3 = A2 - G - T2 - 3.4
G1 = (B1 - T1) - (Y2 + B2); G2 = (Y2 + B2 - T2) - (Y3 + B3); LAST = .55 * G
def squeeze(t):                                        # a short pause as each gap closes, so the three steps can be seen
    return keys(t, [(0, 0), (.3, 0), (1, G1), (1.3, G1), (2, G1 + G2), (2.3, G1 + G2), (2.8, G1 + G2 + LAST), (3.1, G1 + G2 + LAST), (4.6, 0), (5, 0)])
def deform(body, v, t):
    D = squeeze(t); w = v.copy(); x, y = v[:, 0], v[:, 1]; q = lambda a, b, c: np.hypot(x / a, (y - c) / b); e1, e2, e3 = q(A1, B1, 0), q(A2, B2, Y2), q(A3, B3, Y3); pad = np.abs(y) > B1 - 1.3
    ring = np.where((e1 > 1 - T1 / B1 - .012) | pad, 0, np.where((e2 > 1 - T2 / B2 - .012) & (e2 < 1.012), 1, 2)); near = (y < -B1 + T1 + .9) & (np.abs(x) < 6); ring[near & ~pad] = 0
    for k, (a, b, c, d) in enumerate(((A1, B1, 0, D), (A2, B2, Y2, max(0, D - G1)), (A3, B3, Y3, max(0, D - G1 - G2)))):
        m = ring == k; u = np.clip((y[m] - c) / b, -1, 1); s = np.clip(x[m] / a, -1, 1); w[m, 1] -= d * (.5 + .5 * np.sin(np.pi / 2 * u)); w[m, 0] += .42 * d * np.sign(s) * np.sin(np.pi / 2 * np.abs(s)) ** 2 * np.cos(np.pi / 2 * u) ** 2
    return w
def root(t): return move(0, squeeze(t) / 2, 0)
def fingers(t): d = squeeze(t); z = V["tall"] / 2; return [{"name": "thumb", "tip": [0, B1 + 2.1 - d / 2, z], "dir": [0, -1, -.1], "r": 7}, {"name": "first", "tip": [-7, -B1 - 2.2 + d / 2, z], "dir": [.1, 1, -.1], "r": 6.5}, {"name": "second", "tip": [7, -B1 - 2.2 + d / 2, z], "dir": [-.1, 1, -.1], "r": 6.5}]
