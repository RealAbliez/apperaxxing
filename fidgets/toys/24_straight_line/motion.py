from fidgetkit import *
SECONDS = 4
V = chosen(__file__); R = V["m"] * V["z"] / 2; OUT = 2 * R + 1.25 * V["m"] + 4.2
def turn(t): return 360 * 2 * t / 4
def place(t):
    a = turn(t); c = math.radians(a); return {"wheel": rot([0, 0, 1], a), "gear": move(R * math.cos(c), R * math.sin(c)) @ rot([0, 0, 1], -a)}
def fingers(t):
    a = turn(t); q = a % 60; u = q if q < 46 else 46 * (60 - q) / 14; b = math.radians(-105 + u); f = OUT + 1 + (0 if q < 46 else 5 * math.sin(math.pi * (q - 46) / 14))
    return [{"name": "thumb", "tip": [2 * R * math.cos(math.radians(a)), 0, 23.6], "dir": [0, .3, -1], "r": 6.5}, {"name": "drive", "tip": [f * math.cos(b), f * math.sin(b), 2.6], "dir": [-math.cos(b), -math.sin(b), .1], "r": 7}]
