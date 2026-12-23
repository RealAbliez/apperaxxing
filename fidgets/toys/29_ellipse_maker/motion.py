from fidgetkit import *
SECONDS = 4
V = chosen(__file__); D = V["reach"]
def turn(t): return 360 * 2 * t / 4
def place(t):                                          # one pin stays on each slot, always D apart, so the arm's end draws an ellipse
    a = math.radians(turn(t)); return {"slider[0]": move(D * math.cos(a)), "slider[1]": move(0, -D * math.sin(a)) @ rot([0, 0, 1], 90), "arm": move(D * math.cos(a)) @ rot([0, 0, 1], turn(t))}
def fingers(t): a = math.radians(turn(t)); return [{"name": "finger", "tip": [(D + 20) * math.cos(a), 20 * math.sin(a), 11.5], "dir": [.1, .35, -1], "r": 7}]
