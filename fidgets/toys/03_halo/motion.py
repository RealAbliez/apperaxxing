from fidgetkit import *
SECONDS = 6
X, Y = [1, 0, 0], [0, 1, 0]; H = [0, 0, chosen(__file__)["tall"] / 2]
def place(t):
    a = keys(t, [(0, 0), (.3, 0), (3.3, 360), (6, 360)]); b = keys(t, [(0, 0), (1, 0), (4.4, 360), (6, 360)]); c = keys(t, [(0, 0), (1.6, 0), (5.7, 720), (6, 720)])
    A = rot(X, a, H); B = A @ rot(Y, b, H); return {"ring_b": A, "ring_c": B, "core": B @ rot(X, c, H)}
def fingers(t):
    z = keys(t, [(0, 12), (.3, 10.2), (.75, 1, "in"), (1.1, 12), (5.4, 20), (6, 12)]); y = keys(t, [(0, 23), (.3, 23), (.75, 24), (1.1, 38), (5.4, 34), (6, 23)])
    return [{"name": "finger", "tip": [0, y, z], "dir": [0, -.25, -1], "r": 7}]
