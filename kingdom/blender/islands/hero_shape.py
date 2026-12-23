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
body_coast = Outline([p for p in COAST if p not in ((-6, 75.5), (-3.5, 81), (3, 84.5), (9.5, 82.5), (12.5, 77))], CENTRE)  # the tree ledge is a rock of its own (hero_south.py)
TOWER = np.array([-33.0, -62.0])  # Blender x, y of the ivy tower; its foot stands in a recess of the cliff
OUTCROPS = [(-49, 61.5, 1.0), (-66.5, 48.5, 1.25), (-76.5, 28.5, 1.1), (-86, 7, 0.8), (34, 67.6, 0.8), (55.0, 58.0, 1.1), (77, 16, 1.2), (-72, -44, 1.3), (-24, -72, 1.2), (30, -76, 1.1), (76, -36, 1.2), (11.2, 75.4, 0.55), (-6.6, 73.2, 0.5)]  # three.js x, z, size: real rocks that stand in the lawn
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
    bump = sum(0.55 * q * np.exp(-((x - ox) ** 2 + (y + oz) ** 2) / (3.4 * q) ** 2) for ox, oz, q in OUTCROPS); stream = 0.55 * np.exp(-((x - 22) / 2.3) ** 4) * smooth(-61.0, -63.5, y) * (y > -72)
    return bump * a ** 0.5 - stream - 0.10 + a * (roll + 0.15) + 0.9 * np.exp(-((x + 86) ** 2 + (y + 4) ** 2) / 70) - 0.02 * (1 - a) * (1 + noise(P / 6, 13))

def lip_step(P): x, z = P[:, 0], -P[:, 1]; return np.where((z > 5) & (x < 62), np.where(z > 45, 0.42, 0.6), 1.2)
def lip_amount(P): x, z = P[:, 0], -P[:, 1]; w = 1 - np.exp(-((x - 22) ** 2 + (z - 68) ** 2) / 9.0) * 1.1; w *= 1 - 0.85 * smooth(5.5, 3.5, np.abs(x + 20)) * (z > 60); w *= 1 - smooth(8.5, 5.5, np.hypot(x + 33, z - 62)); return np.clip(w, 0, 1)

def clip_top(s, gap=0.75):
    """Keeps the rock under the lawn, and opens the recess in which the ivy tower stands."""
    X, Y = s.lo[0] + np.arange(s.D.shape[0]) * s.h, s.lo[1] + np.arange(s.D.shape[1]) * s.h; gx, gy = np.meshgrid(X, Y, indexing='ij'); top = top_height(gx.ravel(), gy.ravel()).reshape(gx.shape) - gap; k0 = int((-9 - s.lo[2]) / s.h); z = s.lo[2] + np.arange(k0, s.D.shape[2]) * s.h
    s.D[:, :, k0:] = np.maximum(s.D[:, :, k0:], z[None, None] - top[:, :, None])
    out = lawn_coast.inside(gx.ravel(), gy.ravel()).reshape(gx.shape); out[np.hypot(gx - TOWER[0], gy - TOWER[1]) < 16] = -99; out[(np.abs(gx - 22) < 4.6) & (gy < -55)] = -99; near = np.abs(out) < 8  # under the grass lip the rock steps back, so that the lip can hang over it
    s.D[:, :, k0:][near] = np.maximum(s.D[:, :, k0:][near], (out[near][:, None] + 0.35 - 0.85 * np.maximum(top[near][:, None] - z[None] - 1.0, 0)) * 0.76)

def recess(s, depth=9.5, r=14.0):
    X, Y, Z = [s.lo[i] + np.arange(s.D.shape[i]) * s.h for i in range(3)]; gx, gy = np.meshgrid(X, Y, indexing='ij'); d = np.maximum.reduce([np.hypot(gx - TOWER[0], gy - TOWER[1]) - r, gy + np.where(gx < -38, 66.6, 63.0), gx + 27.0]); floor = -depth + 0.12 * (gx + 33) + 1.2 * np.sign(np.sin(gx * 0.9 + 1.0))
    s.D = np.maximum(s.D, -np.maximum(d[:, :, None], floor[:, :, None] - Z[None, None])).astype(s.D.dtype)
