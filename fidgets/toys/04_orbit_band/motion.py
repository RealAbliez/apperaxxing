from fidgetkit import *
SECONDS = 5
def place(t): return {"band": rot([0, 0, 1], angle(t))}
def angle(t): return keys(t, [(0, 0), (.3, 0), (1.5, 90), (1.9, 90), (3.1, 180), (3.5, 180), (4.7, 270), (5, 270)])
def fingers(t):                                       # the thumb strokes the band on, lifts, and goes back for the next stroke
    a = keys(t, [(0, -60), (.3, -60), (1.5, 30), (1.9, -60), (3.1, 30), (3.5, -60), (4.7, 30), (5, -60)]); q = t % 1.6; lift = keys(t, [(0, 0), (1.5, 0), (1.7, 7), (1.9, 0), (3.1, 0), (3.3, 7), (3.5, 0), (4.7, 0), (4.85, 7), (5, 0)])
    r = 14.1 + lift; a = math.radians(a); return [{"name": "thumb", "tip": [r * math.cos(a), r * math.sin(a), 4.5], "dir": [-math.cos(a), -math.sin(a), 0], "r": 7}]
