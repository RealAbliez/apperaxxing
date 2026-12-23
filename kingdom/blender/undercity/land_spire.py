"""The fallen spire: the top of a Caelhold tower that broke off long ago and came down across the roofs. People live in it now.
    python blender/undercity/land_spire.py  ->  undercity/land_spire.glb
Built standing on the origin (z = along the tower), then laid down: the tip points up and to the north-east.
"""
import math, sys, time
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np
import kit
import land_kit as lk, land_plan as lp, parts as pt
from land_kit import bar, lantern, lamp_line, ribbons, socket, U
from parts import light, pane
T0 = time.time(); kit.reset(); S = U['fallenSpire']; IVORY = (0.66, 0.68, 0.74); TRIM = (0.72, 0.72, 0.76); R0, L0 = 4.3, 13.0
p = kit.Part('UND_FallenSpire', seed=21); r = p.r
# ---- shaft: panels of painted ashlar with raised stones, a torn lower end, a hole in the flank with a room behind it
n = 26; A = np.arange(n) / n * 2 * math.pi; rad = lambda z: R0 * (1 - 0.012 * z); tear = 1.9 + 1.5 * np.sin(A * 3 + 0.6) + r.uniform(-0.7, 0.7, n); hole = lambda a, z: ((a - 4.35 + math.pi) % (2 * math.pi) - math.pi) ** 2 / 0.20 + (z - 6.6) ** 2 / 3.6 < 1
zs = np.arange(0, L0 + 0.1, 1.0)
for i in range(n):
    for z0, z1 in zip(zs[:-1], zs[1:]):
        a, b = A[i], A[i] + 2 * math.pi / n
        if z1 < tear[i] or hole((a + b) / 2, (z0 + z1) / 2): continue
        lo = max(z0, tear[i]); edge = lo > z0 or z0 - 1 < tear[i] or any(hole((a + b) / 2 + da, (z0 + z1) / 2 + dz) for da, dz in ((0.25, 0), (-0.25, 0), (0, 1), (0, -1))); raised = edge or (i in (4, 5, 14, 20) and r.random() < 0.8) or r.random() < 0.10; t = (0.10 if raised else 0) + r.uniform(0, 0.05); f = lambda q, R, z: (R * math.cos(q), R * math.sin(q), z)
        C = [f(a, rad(lo) + t, lo), f(b, rad(lo) + t, lo), f(b, rad(lo) - 0.8, lo), f(a, rad(lo) - 0.8, lo), f(a, rad(z1) + t, z1), f(b, rad(z1) + t, z1), f(b, rad(z1) - 0.8, z1), f(a, rad(z1) - 0.8, z1)]; pt.hexa(p, C, 'stone_ivory', 0.05 if raised else 0.012, skip='' if edge else 'btlr', tint=pt.shade(IVORY, r, 0.08), wear=0.35 if math.sin(a) > 0.2 else 0.12)
p.lathe([(R0 - 0.85, 0.5), (R0 - 0.9, L0)][::-1], (0, 0, 0), 'stone_ivory', seg=16, bevel=0, tint=(0.30, 0.31, 0.38))     # the inside, dark
for z, d in ((5.0, 0.35), (10.4, 0.4)): p.lathe([(rad(z) - 0.1, z - 0.3), (rad(z) + d * 0.7, z - 0.22), (rad(z) + d, z), (rad(z) + d * 0.6, z + 0.25), (rad(z) - 0.1, z + 0.35)], (0, 0, 0), 'stone_trim', seg=26, bevel=0.05, tint=TRIM)
# ---- crown: corbels, gallery ring, half of its merlons, then the witch's hat of teal slate
for i in range(18): a = i / 18 * 2 * math.pi; c = np.array([math.cos(a), math.sin(a)]); m = kit.mat4((c[0] * (rad(L0) + 0.35), c[1] * (rad(L0) + 0.35), L0 - 0.75), (0, 0, math.degrees(a) + 90)); pt.box(p, (0.6, 1.0, 1.0), mat='stone_trim', c=0.06, taper=(1, 1.3), tint=TRIM, m=m) if r.random() < 0.88 else None
RC = rad(L0) + 0.95; p.lathe([(RC - 0.5, L0 + 0.1), (RC, L0 + 0.2), (RC + 0.1, L0 + 0.75), (RC - 0.2, L0 + 0.95), (RC - 0.9, L0 + 0.95)], (0, 0, 0), 'stone_trim', seg=26, bevel=0.06, tint=TRIM)
H = 15.5; prof = lambda t: (RC + 0.75) * ((1 - t) ** 1.35 * 0.93 + 0.07 * (1 - t)) + 0.10; m_ = 13; ns = 22; gap = lambda a, t: ((a - 4.75 + math.pi) % (2 * math.pi) - math.pi) ** 2 / 0.16 + (t - 0.30) ** 2 / 0.022 < 1
tip = lambda t: np.array([0.9 * t ** 2.2, 0.5 * t ** 2, 0])
for j in range(m_):    # every row of slates overlaps the one below it
    t0, t1 = j / m_, (j + 1.12) / m_; t1 = min(t1, 1.0)
    for i in range(ns):
        a, b = 2 * math.pi * i / ns, 2 * math.pi * (i + 1) / ns
        if gap((a + b) / 2, (t0 + t1) / 2): continue
        f = lambda q, R, z, t: np.array([R * math.cos(q), R * math.sin(q), z]) + tip(t); u = 0.10 + r.uniform(-0.03, 0.05); V = [f(a, prof(t0) + u, L0 + 0.8 + H * t0 - 0.12, t0), f(b, prof(t0) + u, L0 + 0.8 + H * t0 - 0.12, t0), f(b, prof(t1), L0 + 0.8 + H * t1, t1), f(a, prof(t1), L0 + 0.8 + H * t1, t1), f(a, prof(t0) - 0.12, L0 + 0.8 + H * t0 - 0.12, t0), f(b, prof(t0) - 0.12, L0 + 0.8 + H * t0 - 0.12, t0)]
        w0, w1, h = prof(t0) * 2 * math.pi / ns, prof(t1) * 2 * math.pi / ns, H / m_ * 1.1; o = r.uniform(0, 3, 2); UV = [o + (-w0 / 2, 0), o + (w0 / 2, 0), o + (w1 / 2, h), o + (-w1 / 2, h), o + (-w0 / 2, -0.2), o + (w0 / 2, -0.2), o + (w0 / 2, 0), o + (-w0 / 2, 0)]; p.mesh(V, [(0, 1, 2, 3), (4, 5, 1, 0)], 'slate_teal', UV, [0.9, 0.9, 0, 0, 0, 0], pt.shade((0.72, 0.76, 0.80), r, 0.15), r.random(), 0.3 if math.sin(a) > 0.3 else 0.08)
p.lathe([(prof(0) - 0.15, L0 + 0.75), (0.6, L0 + 0.8 + H * 0.75)][::-1], (0, 0, 0), 'wood_plank', seg=14, bevel=0, tint=(0.35, 0.36, 0.42))
for a in np.linspace(4.2, 5.3, 6): c = np.array([math.cos(a), math.sin(a), 0]); bar(p, c * (prof(0.1) - 0.12) + (0, 0, L0 + 0.8 + H * 0.10), c * (prof(0.55) - 0.12) + (0, 0, L0 + 0.8 + H * 0.55), 0.18, 0.16, up=tuple(c))
E_ = tip(1) + (0, 0, L0 + 0.8 + H); p.lathe([(0.30, -0.6), (0.34, 0), (0.16, 0.25), (0.42, 0.7), (0.42, 0.95), (0.14, 1.3), (0.10, 2.4), (0.02, 3.4)], tuple(E_), 'gold_aged', seg=9, bevel=0.03, tint=(0.75, 0.72, 0.70), r=(0, 24, 0))
# ---- windows of the old tower, lit by the new people
for a, z in ((3.75, 8.2), (5.3, 7.6), (4.9, 3.6), (3.4, 11.4), (5.6, 11.6)):
    M = kit.mat4((math.cos(a) * (rad(z) + 0.06), math.sin(a) * (rad(z) + 0.06), z), (0, 0, math.degrees(a) + 90)); C = kit.pointed_arch(0.95, 0.9, 5); C = np.vstack([[(-0.475, -1.4)], C, [(0.475, -1.4)]]); V = [(x, -0.07, y) for x, y in C]; p.mesh(V, [tuple(range(len(V)))[::-1]], 'glass_window', [(x / 0.95 + 0.5, (y + 1.4) / 2.3) for x, y in C][::-1], None, pane('#FFC070', 1.0), 0.5, m=M)
    for s0, s1 in zip(C[:-1], C[1:]): bar(p, (M @ np.array([s0[0], -0.05, s0[1], 1]))[:3], (M @ np.array([s1[0], -0.05, s1[1], 1]))[:3], 0.26, 0.26, 'stone_trim', TRIM, up=tuple(M[:3, 1]), c=0.05)
sun = lambda a, R, z: np.array([R * math.cos(a), R * math.sin(a), z])
lantern(p, tuple(sun(4.35, 3.0, 6.9)), '#FFB050', 0.8, cap=False); socket(p, tuple(sun(4.35, 4.6, 6.6)), 'amber', 9, 1.5); socket(p, tuple(sun(4.75, 5.2, L0 + 5)), 'amber', 8, 1.2); lantern(p, tuple(sun(4.75, 2.6, L0 + 5.2)), '#FFB050', 0.8, cap=False)

# ---- lay it down
tilt = 90 - S['tilt']; dx, dz = math.cos(0.7), -math.sin(0.7); yaw = math.degrees(math.atan2(-dz, dx)); at = np.array([S['pos'][0] - dx * 7, -(S['pos'][2] - dz * 7), 0.9]); M = kit.rot(0, 0, yaw) @ kit.rot(0, tilt, 0); spun = kit.rot(0, 0, 12); p.deform(lambda V: V @ spun.T @ M.T + at)
P = lambda a, R, z: M @ spun @ sun(a, R, z) + at; g = lambda x, y: lp.level(x, -y)
# ---- what holds it, and who lives there
q = kit.Part('UND_SpireLife', seed=22); r = q.r; ax = M @ np.array([0, 0, 1.0]); side = np.array([-ax[1], ax[0], 0]); side /= np.linalg.norm(side)
for z in (9.5, 14.5, 19.5, 24):   # crutches under the hanging half
    c = M @ np.array([0, 0, z]) + at; w = 4.2 if z < 14 else max(1.0, prof((z - L0 - 0.8) / H)); low = c - M @ np.array([-1.0, 0, 0]) * 0 - np.array([0, 0, w / max(ax[2], 0.6) * 0.98])
    for s in (-1, 1): f = c + side * s * (w + 2.2); foot = np.array([f[0], f[1], g(f[0], f[1]) - 0.5]); bar(q, foot, low + side * s * w * 0.35 + (0, 0, 0.3), 0.55, 0.55, up=(1, 0, 0), c=0.04); bar(q, foot + (low - foot) * 0.45, (foot + (low - foot) * 0.45) * (1, 1, 1) - side * s * (w + 2) * 1.05, 0.3, 0.34, c=0.03)
def hut(seed, x, y, z, yaw_, w, d, fl, **k): h = kit.Part(f'h{seed}', seed=seed); lk.build_house(h, lk.plan_house(seed, w, d, fl, lit=0.8, green=0, magenta=0, **k)); q.merge(h, kit.mat4((x, y, z), (0, 0, yaw_)))
for i, (a, o, s, fl) in enumerate(((-3.5, 7.8, 1, 2), (4.5, 8.2, 1, 2), (12.5, 7.4, 1, 1), (1.0, 8.0, -1, 2), (9.0, 8.4, -1, 3))): c = at + np.array([dx, -dz, 0]) * a + side * o * s; hut(601 + i, c[0], c[1], g(c[0], c[1]) + 0.1, math.degrees(math.atan2(side[1] * s, side[0] * s)) + 90 + 180 * 0, 4.6, 4.4, fl, h=2.4, extras=('leanto',) if i % 2 else ('pipe',))
c = P(math.pi, rad(9), 9.0); hut(611, c[0], c[1], c[2] - 0.6, yaw - 90, 3.4, 3.0, 1, roof='gable', axis='y', rise=1.8)   # one sits on its back like a rider
for i in range(16): a, d = r.uniform(0, 6.28), r.uniform(4.2, 8.5); x, y = at[0] - dx * 1.5 + d * math.cos(a), at[1] + dz * 1.5 + d * math.sin(a); s = r.uniform(0.5, 1.5); q.block((s * 1.4, s, s * 0.8), (x, y, g(x, y) - 0.15), tuple(r.uniform(-20, 20, 2)) + (r.uniform(0, 180),), 'stone_ivory', bevel=0.07, jitter=0.06, tint=IVORY, single=True, wear=0.4)
e = P(4.7, prof(0.55), L0 + H * 0.55); lamp_line(q, e, at + side * -11 + np.array([dx, -dz, 0]) * 4 + (0, 0, 5.4), 2.2, 1.8, light_every=4, intensity=0.8); lamp_line(q, e, at + side * 10.5 + np.array([dx, -dz, 0]) * 15 + (0, 0, 5.0), 2.0, 1.8, light_every=4, intensity=0.8)
for o_, a_ in ((-11, 4), (10.5, 15)): b = at + side * o_ + np.array([dx, -dz, 0]) * a_; bar(q, (b[0], b[1], g(b[0], b[1]) - 0.5), (b[0], b[1], b[2] + 4.7), 0.24, up=(1, 0, 0))
q.collider('SpireBody', (12, 9, 9), tuple(at + (dx * 3, -dz * 3, -1)), (0, 0, yaw))
for o in (p, q): o.build(); print(o.name, o.tris)
kit.finish(dist=5.0, rays=40); kit.export('undercity/land_spire.glb'); print('total', round(time.time() - T0, 1), 's')
