from fidgetkit import *
SECONDS = 4
V = chosen(__file__); N, E = int(V["pins"]), V["wobble"]
def whirl(t): return 360 * 4 * t / 4
def place(t):                                          # one wobble for each whirl, and one lobe back
    a = whirl(t); c = math.radians(a); s = -a / (N - 1); return {"hub": rot([0, 0, 1], a), "disc": move(E * math.cos(c), E * math.sin(c)) @ rot([0, 0, 1], s), "cover": rot([0, 0, 1], s)}
def fingers(t): a = math.radians(whirl(t) + 180); return [{"name": "finger", "tip": [11.5 * math.cos(a), 11.5 * math.sin(a), 16.4], "dir": [.1, .3, -1], "r": 6}]
