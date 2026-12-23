from fidgetkit import *
SECONDS = 4
E = chosen(__file__)["crank"]
def spin(t): return 720 * keys(t, [(0, 0), (4, 1, "linear")])
def place(t): a = spin(t); return {"wheel": rot([0, 0, 1], a), "bar": move(E * math.cos(math.radians(a)) - E)}
def fingers(t):
    a = math.radians(spin(t)); x = E * math.cos(a); k = chosen(__file__); far = 24 + E + .5 + 6.1
    return [{"name": "thumb", "tip": [4.6 * math.cos(a), 4.6 * math.sin(a), 15.6], "dir": [.1, .3, -1], "r": 6.5}, {"name": "right", "tip": [far + x + .2, 0, 7.6], "dir": [-1, 0, -.1], "r": 7}, {"name": "left", "tip": [-far + x - .2, 0, 7.6], "dir": [1, 0, -.1], "r": 7}]
