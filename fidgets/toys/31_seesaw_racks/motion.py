from fidgetkit import *
SECONDS = 4
V = chosen(__file__); R = V["m"] * V["z"] / 2; T = V["stroke"]
def slide(t): return T / 2 * keys(t, [(0, 0), (.6, 1), (1, 1), (2, -1), (2.4, -1), (3.4, 1), (3.6, 1), (4, 0)])
def place(t): u = slide(t); return {"left_bar": move(-u), "right_bar": move(u), "pinion": rot([0, 0, 1], math.degrees(u / R))}
def fingers(t):
    u = slide(t); x = T + 2.2 * V["m"] + 2.3 + 2.6 + 2.6 + T / 2 + 7; y = R + 1.2 * V["m"] + 3.6 + 2.7; y = y / 2 + .3
    return [{"name": "first", "tip": [x - u, y, 6], "dir": [-1, -.15, -.12], "r": 7}, {"name": "second", "tip": [x + u, -y, 6], "dir": [-1, .15, -.12], "r": 7}]
