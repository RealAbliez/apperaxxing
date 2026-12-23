"""Six rolls of the thumb. Each turns the ball 74 degrees with no slip; the thumb then lifts and goes back for the next.
Each roll lies within the clean stroke that optimize.py finds for its heading. Rolls alternate between two headings 68 degrees apart. Two such turns make one of 120 degrees, so six bring the ball home exactly."""
from fidgetkit import *

SECONDS = 7.2
R = 33 / 2
BEAT, ROLL = SECONDS / 6, 0.66                                  # one roll and return; the part of it with the thumb down, in seconds
TURN, START = 74.0, -18.0                                       # degrees of ball, and where the thumb lands before the top
APART = math.degrees(math.acos((math.cos(math.radians(TURN / 2)) ** 2 - 0.5) / math.sin(math.radians(TURN / 2)) ** 2))
HEADINGS = (-25.0, -25.0 - APART)                               # towards the tail, then towards the front
THUMB = 8.5
FIRST = rot([1, 0, 0], 38) @ rot([0, 0, 1], 25)                 # how the ball lies at the start: seam in view
DOTS, KEY = rot([1, 0, 0], 180), rot([1, 0, 0], 90)             # the other half and the key, as they sit in the ball


def head(i): a = math.radians(HEADINGS[i % 2]); return np.array([math.cos(a), math.sin(a), 0])
def about(i): return np.cross([0, 0, 1.0], head(i))             # turning about this carries the top of the ball along the heading


def rolled(t):
    """Which roll we're in, how far it is (0 to 1), and the seconds since it began."""
    i = min(int(t / BEAT + 1e-9), 5); s = t - i * BEAT; return i, float(smooth(s / ROLL)), s


def ball(t):
    i, f, _ = rolled(t); Q = FIRST
    for k in range(i): Q = rot(about(k), TURN) @ Q
    return rot(about(i), TURN * f) @ Q


def joints(t): return {}


def place(t):
    Q = ball(t); return {"ridges": Q, "dots": Q @ DOTS, "key": Q @ KEY}


def touch(i, tilt):
    """Point on the ball at this tilt along heading i, and the thumb's own axis there."""
    a = math.radians(tilt); n = math.sin(a) * head(i) + math.cos(a) * np.array([0, 0, 1.0]); lean = np.array([0.35, 0.75, 1.0]) + 0.75 * n
    return n, lean / np.linalg.norm(lean)


def fingers(t):
    i, f, s = rolled(t)
    if s <= ROLL: n, ax = touch(i, START + TURN * f); lift = -0.5     # the pad gives a little
    else:                                                       # up, over and back to the next landing place
        u = float(smooth((s - ROLL) / (BEAT - ROLL))); n0, a0 = touch(i, START + TURN); n1, a1 = touch(i + 1, START)
        n = (1 - u) * n0 + u * n1; n /= np.linalg.norm(n); ax = (1 - u) * a0 + u * a1; ax /= np.linalg.norm(ax); lift = -0.5 + 9 * math.sin(math.pi * u) ** 1.2
    tip = (R + THUMB + lift) * n - THUMB * ax                   # the round pad, not its axis, is what meets the ball
    return [{"name": "thumb", "tip": tip.tolist(), "dir": (-ax).tolist(), "r": THUMB}]
