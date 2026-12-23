"""The covered footbridge over Tallow Row, 14 m from the first look down the alley: the clear middle layer of that picture.
It hangs on beams and knees in the south walls of the candle maker (W2) and the washerwoman (E2). Local x = along the bridge (east), front = south."""
from parts import *
import props as pr

CX = spot(1, 172.2, 0)[0]; Z0 = 172.42                                   # three.js x and z of its middle
def at_walk(): return mat4((CX + 0.10, -Z0, 0))
PALE, SAIL = '#D9CBA6', '#C9B27C'
LIT = (0.92, 0.90, 0.88); GREY = (0.80, 0.84, 0.90)

def chair(p, m, tint=fine('#8FBDB2')):
    """Kitchen chair with a tall slatted back, painted once in teal. Seat 0.46 m, back 1.02 m, front = -y."""
    b = lambda a, c, w, h, **k: beam(p, [(m @ np.array((*q, 1)))[:3] for q in (a, c)], w, h, 'stone_trim', c=0.008, ends=(0, 0), step=9, tint=shade(tint, p.r, 0.12), up=tuple(m[:3, 1]), **k)
    for x in (-0.20, 0.20): b((x, -0.19, 0), (x, -0.18, 0.44), 0.048, 0.048); b((x * 1.05, 0.22, 0), (x, 0.19, 0.46), 0.048, 0.048); b((x, 0.19, 0.44), (x * 1.08, 0.27, 1.02), 0.048, 0.048)
    box(p, (0.47, 0.45, 0.060), (0, 0, 0.44), mat='cloth_patch', c=0.014, m=m, tint=cloth('#A5667A')); b((-0.21, 0.27, 0.99), (0.21, 0.27, 0.99), 0.09, 0.035); b((-0.20, 0.215, 0.60), (0.20, 0.215, 0.60), 0.055, 0.03); [b((x, 0.21, 0.60), (x, 0.265, 0.97), 0.055, 0.02) for x in (-0.10, 0.0, 0.10)]; b((-0.2, -0.185, 0.20), (0.2, -0.185, 0.20), 0.035, 0.03); return p

def walk():
    p = kit.Part('UND_Walk', 517); r = p.r; L = 2.95; W = 0.56; z = 4.95; WALL = 0.80            # half length, half width, floor, y of the walls behind
    top = lambda x: z + 0.10 * (1 - (x / L) ** 2)                          # it was built level and has crept upwards in the middle
    # carried by: two beams per side that come out of the wall, each with a knee
    for x in (-2.75, -2.15, 2.10, 2.80):
        beam(p, [(x, WALL + 0.35, z - 0.42), (x, -W - 0.24, z - 0.40)], 0.19, 0.21, tint=shade(OLD, r), ends=(0, 1)); knee(p, (x, WALL - 0.02, z - 1.55), (x, -W * 0.55, z - 0.42), w=0.17, bend=0.22, tint=OLD)
    for x in (-2.45, 2.45): beam(p, [(x - 0.55, WALL - 0.05, z - 1.45), (x + 0.55, WALL - 0.05, z - 1.42)], 0.16, 0.22, tint=OLD, ends=(1, 1))
    X = np.linspace(-L, L, 7)
    for y in (-W + 0.10, W - 0.10): beam(p, [(x, y, top(x) - 0.17) for x in X], 0.17, 0.24, tint=shade(GREY, r), ends=(1, 1))
    n = 25
    for i in range(n):
        if i == 15: continue
        x = -L + (i + 0.5) * 2 * L / n; box(p, (2 * L / n - 0.012, 2 * W + r.uniform(0.10, 0.26), 0.055), (x, r.uniform(-0.03, 0.03), top(x) - 0.05), (r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)), mat='wood_plank', c=0.012, grain='y', tint=shade(LIT, r, 0.18))
    # posts, rails, braces; the front has boards up to the knee in two bays, the back stays open so the sky shows through
    PX = (-2.86, -1.46, -0.02, 1.40, 2.86); H = 2.02
    for y in (-W, W):
        for x in PX: beam(p, [(x + r.uniform(-.02, .02), y, top(x) - 0.30), (x + r.uniform(-.05, .05), y * 1.03, top(x) + H)], 0.13, 0.13, up=(1, 0, 0), tint=shade(GREY, r), ends=(1, 0), side=0.02)
        for a, b in zip(PX[:-1], PX[1:]):
            beam(p, [(a, y * 1.10, top(a) + 0.95), (b, y * 1.10, top(b) + 0.93)], 0.09, 0.12, tint=shade(LIT, r), ends=(1, 1), step=9)
            k = 0.38; beam(p, [(a + 0.03, y, top(a) + H - k), (a + k, y, top(a) + H - 0.04)], 0.09, 0.10, up=(0, 1, 0), tint=shade(OLD, r), ends=(0, 0), step=9); beam(p, [(b - 0.03, y, top(b) + H - k), (b - k, y, top(b) + H - 0.04)], 0.09, 0.10, up=(0, 1, 0), tint=shade(OLD, r), ends=(0, 0), step=9)
        beam(p, [(x * 1.03, y, top(x) + H) for x in X], 0.13, 0.15, tint=shade(GREY, r), ends=(1, 1))
    for a, b in ((PX[0], PX[1]), (PX[3], PX[4])):
        m = int((b - a) / 0.21)
        for i in range(m): x = a + (i + 0.5) * (b - a) / m; h = r.uniform(0.66, 0.84); box(p, ((b - a) / m - 0.015, 0.035, h), (x, -W - 0.055, top(x) - 0.06), (0, r.uniform(-2, 2), 0), mat='wood_plank', c=0.010, tint=shade(LIT if i % 4 else (0.55, 0.78, 0.76), r, 0.16))
    # roof: old shingles with a sag, two sheets of tin where it leaked
    S = Storey(-L, L, -W - 0.02, W + 0.02, z + H - 0.02, 0.12, (0.0, 0.0, 0.0, 0.0), 0.02, seed=8); gable(p, S, 0.62, 'x', (0.34, 0.24), 0.10, skin='shingles', skin2='sheets', tint=(0.86, 0.92, 1.02), wall_tint=GREY, rafters=0.62, tip=0.05, boards_tint=LIT)
    # life: pale washing over the rail, a rug, lamp below and lamp inside
    f = -W * 1.10 - 0.075
    pr.hanging(p, ((-1.36, f, top(-1.3) + 1.02), (-0.50, f, top(-.4) + 1.01)), 0.86, 1.16, PALE, 0.75, 2, 3); pr.hanging(p, ((-0.42, f, top(0) + 1.01), (-0.08, f, top(0) + 1.01)), 0.34, 0.80, '#7E9C93', 0.75, 2, 6); pr.hanging(p, ((0.68, f, top(.4) + 1.01), (1.34, f, top(1.2) + 1.00)), 0.66, 1.02, SAIL, 0.75, 3, 9)
    for a, b in ((-1.38, -0.48), (-0.44, -0.06), (0.66, 1.36)): p.tube([(a, f + 0.02, top(a) + 1.03), (b, f + 0.02, top(b) + 1.02)], 0.022, 'rope', seg=5)
    chair(p, mat4((0.34, -0.12, top(0.34)), (0, 0, -24)))                   # somebody sits here in the evening
    pr.tin_plant(p, (2.0, -W * 1.10, top(2.0) + 1.0), 0, 1.0); pr.tin_plant(p, (-2.2, -W * 1.10, top(2.2) + 1.0), 2, 0.95)
    pr.lantern(p, (1.62, -W + 0.06, z - 0.98), 'amber', 'cage', light=(7.5, 0.95), hang=0.30); pr.lantern(p, (-0.72, 0.05, z + 1.42), 'amber', 'jar', light=(4.6, 0.62), hang=0.36)
    pr.sock(p, 'sound_creak', (0, 0, z)); pr.sock(p, 'plant_moss', (0.6, -W - 0.2, z + H + 0.2)); p.collider('Walk', (2 * L, 1.2, 0.2), (0, 0, z - 0.2)); return p
