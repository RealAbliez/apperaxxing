from fidgetkit import *
SECONDS = 7
V = chosen(__file__); P = V["pitch"]; ZP = 1.2 + V["air"] + V["bar"] / 2; MOST = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["bend_deg"] - 1.5
def folds(t):                                          # how far each of the five seams is bent, along x first and then along y
    a = keys(t, [(0, 0), (.2, 0), (1.3, 1), (2.6, 1), (3.4, 0), (7, 0)]); b = keys(t, [(0, 0), (3.5, 0), (4.6, 1), (5.8, 1), (6.7, 0), (7, 0)]); w = 2 * math.pi * t / 1.75
    return [MOST * a * (.62 + .38 * math.sin(w - k)) for k in range(5)], [MOST * b * (.62 + .38 * math.sin(w - k)) for k in range(5)]
def strip(q):                                          # six tiles hinged at their bars: turns and middles in the bending plane
    a = [0.0]
    for x in q: a.append(a[-1] + x)
    m = (a[0] + a[-1]) / 2; a = [x - m for x in a]; c = [np.zeros(2)]
    for i in range(1, 6): u, v = [np.array([math.cos(math.radians(x)), -math.sin(math.radians(x))]) for x in (a[i - 1], a[i])]; c.append(c[-1] + (u + v) * P / 2)
    c = np.array(c); return a, c - c.mean(0)
def place(t):
    qx, qy = folds(t); out = {}; bx = max(map(abs, qx)) >= max(map(abs, qy)); a, c = strip(qx if bx else qy)
    for i in range(6):
        for j in range(6):
            k = i if bx else j; s = ((j if bx else i) - 2.5) * P; at = [c[k, 0], s, c[k, 1]] if bx else [s, c[k, 0], c[k, 1]]
            out["link[%d]" % (6 * i + j)] = move(at[0], at[1], at[2] + 20) @ (rot([0, 1, 0], a[k]) if bx else rot([1, 0, 0], -a[k])) @ move(0, 0, -ZP)
    return out
def fingers(t): qx, qy = folds(t); bx = max(map(abs, qx)) >= max(map(abs, qy)); a, c = strip(qx if bx else qy); z = 20 + c[:, 1].max() - ZP - .6; return [{"name": "finger", "tip": [0, 0, z], "dir": [.75, 0, .4] if not bx else [0, -.75, .4], "r": 7.5}]
