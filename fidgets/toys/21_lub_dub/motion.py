from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import heart
SECONDS = 4
V = chosen(__file__)
def spin(t): return 720 * t / 4
def push(t): return heart((spin(t)) % 360, V["strong"], V["weak"], V["wide"])
def place(t): return {"wheel": rot([0, 0, 1], -spin(t)), "slider": move(0, push(t))}
def fingers(t):
    a = math.radians(-spin(t) - 90); return [{"name": "thumb", "tip": [11.4 * math.cos(a), 11.4 * math.sin(a), 11.9], "dir": [.1, .3, -1], "r": 6.5}, {"name": "feel", "tip": [0, 33.6 + push(t), 8.4], "dir": [0, -1, -.15], "r": 7.5}]
