from fidgetkit import *
SECONDS = 5
V = chosen(__file__); H, LEAD = V["tall"], V["lead"]; TOP = H - 11.4; MID = (H + 11) / 2; FALL = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["fall_s"] * 1.8      # shown at a little over half speed, so the spin can be seen
def flip(t): return keys(t, [(0, 0), (.3, 0), (.95, 180), (2.8, 180), (3.45, 360), (5, 360)])
def slide(t):                                          # it lets go once the column is well past level, then speeds up steadily to the end
    a, b = (t - .72) / FALL, (t - 3.22) / FALL; return TOP * (min(1, max(0, a)) ** 2 - min(1, max(0, b)) ** 2)
def root(t): return move(0, 0, 6 * math.sin(math.radians(flip(t))) ** 2) @ rot([1, 0, 0], flip(t), [0, 0, MID])
def place(t): z = slide(t); return {"nut": move(0, 0, 5.2 + z) @ rot([0, 0, 1], 360 * z / LEAD)}
def fingers(t):
    M = root(t); out = []
    for n, z in (("low", 2.6), ("high", H + 8)):
        p = M @ np.array([0, z, 0, 1]); p = M @ np.array([-24.2, 0, z, 1]); d = M[:3, :3] @ np.array([1, 0, 0]); out.append({"name": n, "tip": p[:3].tolist(), "dir": d.tolist(), "r": 7})
    return out
