"""The hero island's plan: coast line, guide profile and blade tiers. Used by all hero scripts."""
import numpy as np
import rock
from rock import Outline, Rock, smooth, unit, widths

CENTRE = (0, -10)          # three.js x, z
# coast, three.js (x, z), starting in the west and walking over the south
COAST = [(-93, -2), (-91.5, 9), (-90, 17), (-84, 25), (-78.5, 33), (-78, 43), (-71, 51), (-61, 55), (-53, 62), (-46, 66.5), (-41, 71), (-33, 74), (-25.5, 71.5), (-20, 70.5), (-14, 71),
         (-8.5, 71.5), (-6, 75.5), (-3.5, 81), (3, 84.5), (9.5, 82.5), (12.5, 77), (14.5, 71.5), (18.5, 68.6), (22, 67.8), (25.5, 68.6), (31, 71.5), (40, 70.5), (48, 68), (56, 65), (63, 58), (66.5, 49),
         (74, 41), (81, 33), (83, 23), (84.5, 13), (86.5, 6), (90.5, 0), (93, -8), (90, -18), (82.5, -27), (80, -38), (74, -49), (63, -57), (56, -67), (47, -78), (37, -83), (25, -81), (12, -87),
         (-3, -89), (-17, -83), (-30, -80), (-43, -77), (-54, -67), (-66, -60), (-74, -48), (-80, -37), (-89, -27), (-92, -14)]
coast = Outline(COAST, CENTRE)
C0 = np.array([0.0, 10.0])  # Blender x, y of the centre
TIPS = [((9.0, -8.0), 178.0), ((-52.0, -6.0), 128.0), ((57.0, 1.0), 104.0)]  # Blender x, y and depth of the three points

# ---- the lawn: same coast, but it stops at the ivy tower and at the stream
from kit import noise
WALL = np.array([(-28, 63), (-26, 69.5), (-14, 69.5), (-6, 68), (43, 61), (50, 62), (54, 54), (64, 0), (68, -8), (62, -14), (22, -64), (10, -64), (-34, -60), (-62, 3), (-66, 8), (-62, 15), (-40, 57), (-42, 62), (-36, 70)], float)
wall_line = Outline([tuple(p) for p in np.repeat(WALL, 1, 0)], CENTRE)
LAWN = [p for p in COAST if p not in ((-41, 71), (-33, 74), (-25.5, 71.5))]
i = LAWN.index((-46, 66.5)); LAWN[i + 1:i + 1] = [(-41.5, 66.5), (-37, 64), (-29.5, 64), (-25.5, 68)]
lawn_coast = Outline(LAWN, CENTRE)

def top_height(x, y):
    """Height of the lawn (0 = courtyard level): flat inside the walls, gently rolling outside, higher where a bridge will land."""
    x, y = np.asarray(x, float), np.asarray(y, float); out = wall_line.inside(x, y); a = smooth(1.5, 13, out); P = np.c_[x, y, np.zeros_like(x)]; roll = noise(P / 23, 11) * 0.75 + noise(P / 10, 12) * 0.28
    return -0.10 + a * (roll + 0.15) + 0.9 * np.exp(-((x + 86) ** 2 + (y + 4) ** 2) / 70) - 0.02 * (1 - a) * (1 + noise(P / 6, 13))

def lip_step(P): x, z = P[:, 0], -P[:, 1]; return np.where((z > 5) & (x < 62), np.where(z > 45, 0.42, 0.6), 1.2)
def lip_amount(P): x, z = P[:, 0], -P[:, 1]; w = 1 - np.exp(-((x - 22) ** 2 + (z - 68) ** 2) / 9.0) * 1.1; w *= 1 - 0.85 * smooth(5.5, 3.5, np.abs(x + 20)) * (z > 60); w *= 1 - smooth(8.5, 5.5, np.hypot(x + 33, z - 62)); return np.clip(w, 0, 1)
