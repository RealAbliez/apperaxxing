from fidgetkit import *
SECONDS = 6
Z = [0, 0, 1]
def wheels(t):                                         # both together, then against each other, then only the lower one
    low = keys(t, [(0, 0), (.2, 0), (1.8, 180), (2.1, 180), (3.7, 360), (4.0, 360), (5.7, 720), (6, 720)]); high = keys(t, [(0, 0), (.2, 0), (1.8, 180), (2.1, 180), (3.7, 0), (6, 0)]); return low, high
def place(t):
    a, b = wheels(t); c = (a + b) / 2; s = a - c; C = rot(Z, c); R = np.eye(4); R[:3, :3] = np.array([[0, 0, -1], [1, 0, 0], [0, -1, 0.]]); L = np.eye(4); L[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.]])
    return {"low": rot(Z, a), "high": rot(Z, b), "cage": C, "spider[0]": C @ R @ rot(Z, SIGN * s), "spider[1]": C @ L @ rot(Z, SIGN * s), "pin[0]": C @ R, "pin[1]": C @ L}
SIGN = -1
V = chosen(__file__); F = V["m"] * V["z"] / 2 - .15; RW = V["m"] * V["z"] / 2 + 9.5
def fingers(t):
    out = []; a, b = wheels(t)
    for n, w, z, q in (("low", a, -F - 4.4, -95), ("high", b, F + 4.4, -55)):
        d = math.radians(q + 24 * math.sin(math.radians(w * 2))); out.append({"name": n, "tip": [(RW + .2) * math.cos(d), (RW + .2) * math.sin(d), z], "dir": [-math.cos(d), -math.sin(d), 0], "r": 6.5})
    return out
