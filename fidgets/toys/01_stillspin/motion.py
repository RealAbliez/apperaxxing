from fidgetkit import *
SECONDS = 6
V = chosen(__file__); R, A = V["pitch_r"], V["roller_r"]
TURN = 2 * 360 * 2 * R / (R + A)                    # the rollers go round exactly twice, so the last frame matches the first
def rim(t):                                         # a flick, then a long glide to rest
    u = min(max((t - .5) / 5.1, 0), 1); return TURN * (1 - (1 - u) ** 2.4)
def place(t):
    q = rim(t); c = q * (R + A) / (2 * R); s = q * (R + A) / (2 * A); P = {"rim": rot([0, 0, 1], q)}      # rolling without slip on both races
    for k in range(10): P["roller[%d]" % k] = rot([0, 0, 1], c) @ move(R * math.cos(math.radians(36 * k)), R * math.sin(math.radians(36 * k))) @ rot([0, 0, 1], s - c + 36 * k)
    return P
def fingers(t):
    a = math.radians(keys(t, [(0, -70), (.42, -70), (.68, -15, "in"), (1.1, 0, "out"), (5.2, -70), (6, -70)])); r = keys(t, [(0, 38), (.42, 30.3), (.68, 30.3), (1, 44), (5.2, 44), (6, 38)])
    return [{"name": "thumb", "tip": [0, 0, 14.4], "dir": [0, .25, -1], "r": 8}, {"name": "flick", "tip": [r * math.cos(a), r * math.sin(a), 6], "dir": [-math.cos(a), -math.sin(a), -.25], "r": 7}]
