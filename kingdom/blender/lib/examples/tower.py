"""Working example: round tower with relief stones, corbels, stepped slates, one stained-glass window and a banner with sway weights."""
import sys, math, time
sys.path.insert(0, '/home/user/apperaxxing/kingdom/blender/lib')
import numpy as np, kit
t0 = time.time(); kit.reset()
R, H = 4.0, 14.0
def prof(z): return R * (1.0 + 0.32 * np.clip(1 - z / 5.0, 0, 1) ** 2)
def surf(u, v, d):
    r = prof(v) + d; a = u / R - math.pi / 2; return np.stack([np.cos(a) * r, np.sin(a) * r, v], -1)
p = kit.Part('CAS_ExampleTower', seed=4)
circ = 2 * math.pi * R; n4 = round(circ / 8) * 8; s = circ / n4   # closed wall: UV length a multiple of 8 m, so the painting meets without a seam
def surf4(u, v, d): return surf(u * s, v, d)
win = lambda u, v, w, h: (n4 * 0.5 - 1.2 < u + w and u < n4 * 0.5 + 1.2 and 5 < v + h and v < 10.5)
p.field(surf4, (0, n4), (0, H), relief=0.16, depth=(0.04, 0.11), skip=win)
# corbel ring, gallery, merlons
for i in range(16):
    a = i / 16 * 2 * math.pi; m = kit.mat4((math.cos(a) * (R + 0.35), math.sin(a) * (R + 0.35), H - 1.2), (0, 0, math.degrees(a) + 90))
    p.block((0.55, 0.9, 1.0), mat='stone_trim', m=m, taper=(1.0, 1.5), bevel=0.07)
p.lathe([(R + 0.1, H - 0.3), (R + 0.95, H - 0.2), (R + 1.0, H + 0.35), (R + 0.3, H + 0.4)], mat='stone_trim', seg=32)
for i in range(12):
    if i == 4: continue
    a = i / 12 * 2 * math.pi; m = kit.mat4((math.cos(a) * (R + 0.65), math.sin(a) * (R + 0.65), H + 0.35), (0, 0, math.degrees(a) + 90)); p.block((1.25, 0.55, 1.6), m=m, bevel=0.08)
p.lathe([(R + 1.12, H - 0.05), (R + 1.2, H + 0.05), (R + 1.12, H + 0.17)], mat='gold_aged', seg=32, bevel=0.03)
# stepped slate roof
z, r0, rows = H + 1.0, R + 0.55, 14
for i in range(rows):
    f, g = i / rows, (i + 1) / rows; q = lambda x: r0 * (1 - x) ** 1.35 + 0.05
    p.lathe([(q(f) + 0.10, z + f * 11), (q(g) + 0.02, z + g * 11 + 0.05)], mat='slate_teal', seg=28, bevel=0, vflip=True, wobble=0.02)
p.lathe([(0.05, z + 10.8), (0.4, z + 11.2), (0.12, z + 11.6), (0.32, z + 12.0), (0.0, z + 13.2)], mat='gold_aged', seg=12)
# window facing -Y: reveal, glass, voussoirs, sill
W, S, Y = 1.5, 3.0, -(prof(np.array(7.0)) + 0.08); arch = kit.pointed_arch(W, 1.5, 8)
L = np.vstack([[(-W / 2, 0)], arch + [0, S], [(W / 2, 0)]]) + [0, 5.6]
glass = [(x, Y + 0.32, zz) for x, zz in L]; lo, hi = L.min(0), L.max(0)
p.mesh(np.array(glass), [tuple(range(len(L)))[::-1]], 'glass_stained', [((x - lo[0]) / (hi[0] - lo[0]), (zz - lo[1]) / (hi[1] - lo[1])) for x, zz in L][::-1])
p.voussoirs(np.array(arch + [0, S + 5.6]), 0.42, 0.55, y=Y - 0.12)
for sx in (-1, 1): p.block((0.4, 0.55, S), at=(sx * (W / 2 + 0.2), Y + 0.15, 5.6), mat='stone_trim')
p.block((2.7, 0.85, 0.35), at=(0, Y + 0.0, 5.25), mat='stone_trim', bevel=0.08)
# banner with sway weights
b = kit.Part('CAS_ExampleBanner', seed=2); nx, nz, bw, bh = 6, 14, 1.8, 5.2
V = np.array([(bw * (i / nx - 0.5), Y - 0.55 - 0.12 * math.sin(i / nx * math.pi * 3) * (j / nz), 10.6 - bh * j / nz) for j in range(nz + 1) for i in range(nx + 1)]) + [2.6, 0.4, 0]
F, U = [], []
for j in range(nz):
    for i in range(nx):
        a = j * (nx + 1) + i; f = (a, a + nx + 1, a + nx + 2, a + 1); F.append(f); U += [((k % (nx + 1)) / nx, 1 - (k // (nx + 1)) / nz) for k in f]
b.mesh(V, F, 'cloth_royal', U, wear=np.array([j / nz for j in range(nz + 1) for i in range(nx + 1)]))
p.tube([(1.5, Y - 0.15, 10.65), (3.7, Y - 0.15, 10.65)], 0.07, 'gold_aged', seg=8)
p.wobble(0.03, 4.0); p.lean(1.5, toward=(1, 0))
p.socket('SKT_light_amber_01', (0, Y - 0.6, 4.4)); p.collider('COL_Tower', (2 * R, 2 * R, H))
p.build(); b.build(); kit.finish(ground=0.0); print('tris', p.tris + b.tris, 'built', round(time.time() - t0, 1), 's')
kit.export('test/example_tower.glb'); print('total', round(time.time() - t0, 1), 's')
