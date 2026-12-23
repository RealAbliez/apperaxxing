from fidgetkit import *
import sys; sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from shapes import maze
SECONDS = 7
V = chosen(__file__); _, _, P = maze(V["pitch"], sweep=(320, -250, 180)); CUM = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
def at(t): s = CUM[-1] * keys(t, [(0, 0), (.2, 0), (3.3, 1), (3.7, 1), (6.8, 0), (7, 0)]); return float(np.interp(s, CUM, P[:, 0])), float(np.interp(s, CUM, P[:, 1]))
def place(t): x, y = at(t); return {"button": move(x, y, 0)}
def fingers(t): x, y = at(t); return [{"name": "finger", "tip": [x, y, 10.6], "dir": [.1, .35, -1], "r": 6.5}]
