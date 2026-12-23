"""The gatehouse between ivy tower and east turret -> castles/gatehouse.glb. Local frame: x from the middle of the gate, y = 0 the south front, +y north."""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/castles']
import parts as P, kit, numpy as np, math
from parts import GOLD, TRIM, IVORY
t0 = time.time(); kit.reset(); g = P.LAYOUT['heroCastle']['gate']; W, H, D, TOP = g['width'], g['height'], g['depth'], g['top'] + .3; X0, Y0 = g['pos'][0], -(g['pos'][2] + D / 2)
p = kit.Part('CAS_Gatehouse', 31); c = kit.Part('CAS_Gatehouse_Cloth', 32); S = P.at((0, 0, 0), 0); N = P.at((0, D, 0), 180); B = 7.2; r = p.r
NZ = np.array([.78, .725, .83])      # courtyard front above the band: a middle to dark violet ivory, so that arch, frieze and frames stand out light
wear = lambda u, v: np.clip(.6 * np.clip(1 - np.asarray(v) / 3.5, 0, 1) ** 1.4 * (.7 + .6 * kit.noise(np.c_[np.asarray(u) * .4, np.asarray(v) * .3, np.zeros(len(v))], 3)), 0, .8)
wearN = lambda u, v: np.clip(wear(u, v) * 1.2 + .22 * np.clip(kit.noise(np.c_[np.asarray(u) * .35, np.asarray(v) * .2, np.zeros(len(v))], 8) + .3, 0, 1), 0, .85)
def wall(m, holes, z0, z1, relief, wr, y=0.12, x=B, seed=0):
    sf = lambda u, v, d: (np.c_[np.asarray(u, float), y - np.asarray(d, float) - .05 * np.clip(1 - np.asarray(v) / 6, 0, 1) * 6, np.asarray(v, float), np.ones(len(np.atleast_1d(u)))] @ np.asarray(m).T)[:, :3]
    tn = P.wash(sf, 40 + int(seed * 9), (13.6, z1, 15.7), inner=(lambda q: np.ones(len(q))) if seed else None, runs=(-x, x, 3.0), size=7, zones=((5.0, 60, NZ),) if seed else ()); P.skin(p, sf, (-x, x), (z0, z1), holes, cols=tn.cols, wear=wr, wander=.03, uv0=(0, seed), tint=tn); av = P.patches(p, sf, (-x + .2, x - .2), (max(z0, -1), z1 - .5), 21 + int(seed * 9), holes, margin=.5, wear=wr, tint=tn); P.stones(p, sf, (-x, x), (z0, z1), relief, depth=(.03, .085), holes=holes, margin=.34, bevel=.05, uv0=(0, seed), wear=wr, tint=tn, avoid=av)
near = lambda c0, hs: lambda u, v: np.maximum(.28 * c0(u, v), max((.45 * np.clip(1.4 - np.hypot(np.maximum(np.abs(u - (h.min(0)[0] + h.max(0)[0]) / 2) - np.ptp(h[:, 0]) / 2, 0), np.maximum(np.abs(v - (h.min(0)[1] + h.max(0)[1]) / 2) - np.ptp(h[:, 1]) / 2, 0)), 0, 1) for h in hs), key=lambda a: a.sum()))

# ---------------------------------------------------------------- south front
hs = [P.arch_order(p, S, W, H, orders=3, step=.55, depth=.60, size=.80, key=1.0, keyout=.05, gold=(1,), thick_in=.95)]
hood = P.arch_curve(W, H, min(W * .86, H * .6), 12, .05, grow=3 * .55 + .16, jambs=False); P.moulding(p, hood, m=S, s=1.35, y=.02)
for q in hood[[0, -1]]: P.gargoyle(p, P.at((q[0], .15, q[1] - .1), 0), .62)
P.keystone(p, P.at((0, .05, 12.15), 0), 1.75, 2.35, .72)
for a, b in ((-6.0, -1.25), (1.25, 6.0)): P.frieze(p, (a, .12, 13.78), (b, .12, 13.78), .85, .10)
zg = 15.72; P.corbels(p, (-6.0, .12, zg), (6.0, .12, zg), 9, out=1.05, h=1.0, w=.46, top=.26)
for i in range(6): p.block((2.02, 1.35, .30), at=(-5.05 + i * 2.02, -.38, zg - .02), mat=TRIM, bevel=.06)
P.moulding(p, [(-6.1, zg - .08), (6.1, zg - .08)], [(x * .075, y * .075) for x, y in P.ROLL], GOLD, m=S, y=-1.05, bevel=0)
P.balustrade(p, (-6.0, -.84, zg + .26), (6.0, -.84, zg + .26), .80, .30, bay=2.0)
for x, h, k in ((-2.8, 2.65, 'lancet'), (0, 2.85, 'lancet'), (2.8, 2.65, 'lancet')): hs.append(P.shift(P.window(p, P.at((x, .10, zg + .62), 0), 1.45, h, k, gold=True, frame=.30, tint=P.LIT), (x, zg + .62)))
wall(S, hs, -3, TOP, near(P.clump(5, 3, .1, .5), hs), wear)
P.string_course(p, (-6.5, .12, TOP - .32), (6.5, .12, TOP - .32), .42, .55, gold=True)
GH, GW = 7.6, 12.6; zr = 2.55; ro = P.rose(p, P.at((0, .10, TOP + zr), 0), 1.42, 8, frame=.42, tint=P.LIT); P.gable(p, P.at((0, .10, TOP + .15), 0), GW, GH, .8, crockets=3, coping=.68, hole=[P.shift(ro, (0, zr - .15))], finial_s=1.25)
P.emblem(p, P.at((0, -.07, TOP + 5.2), 0), 1.35, thick=.2)
for s in (-1, 1):       # slim piers that lean towards each other, with pinnacles
    q = P.at((s * 6.45, .10, 0), 0, roll=-s * .9); P.buttress(p, q, 1.25, 1.75, 17.4, stages=(.34, .72), top='slope', shrink=.80, foot=3.2, wear=.45); P.pinnacle(p, P.mul(q, (0, -.42, 16.6)), 1.05, 7.2 if s < 0 else 6.4, crockets=4)
    P.lantern_bracket(p, P.mul(q, (0, -1.62, 5.1)), 1.0, 1.0, name=f'SKT_light_amber_{1 if s < 0 else 2:02d}', radius=6, intensity=1.0)
P.banner(c, p, P.at((-6.30, -1.22, 12.3), 0), 1.05, 4.6, seed=3, out=.35, nx=6, nz=14) if False else None

# ---------------------------------------------------------------- courtyard front
hn = [P.arch_order(p, N, W, H, orders=2, step=.55, depth=.55, size=.80, key=1.5, keyout=.28, gold=(0,), thick_in=.55)]
hood = P.arch_curve(W, H, min(W * .86, H * .6), 12, .05, grow=2 * .55 + .16, jambs=False); P.moulding(p, hood, m=N, s=1.3, y=.02)
for q in hood[[0, -1]]: p.block((.55, .5, .5), at=(q[0], -.12, q[1] - .42), m=N, mat=TRIM, bevel=.10)
za = 14.0; a, b = P.pt(N, (-6.6, .12, za)), P.pt(N, (6.6, .12, za)); P.corbels(p, a, b, 8, out=1.55, h=1.35, w=.52, top=.28)
for i in range(7): p.block((1.86, 1.85, .30), at=(-5.58 + i * 1.86, -.65, za - .30), m=N, mat='paving_ivory', bevel=.05)
P.balustrade(p, P.pt(N, (-6.6, -1.32, za - .02)), P.pt(N, (6.6, -1.32, za - .02)), 1.05, .32, bay=1.9, wear=.25)
hn.append(P.shift(P.window(p, P.at(P.pt(N, (-4.45, .10, za + .06)), 180), 1.6, 3.7, 'double', sill=False, gold=True, tint=P.LIT), (-4.45, za + .06)))      # glazed door to the gallery
hn.append(P.shift(P.window(p, P.at(P.pt(N, (3.75, .10, za + .75)), 180), 1.9, 3.9, 'double', gold=True, tint=P.LIT), (3.75, za + .75)))
P.sun_disc(p, P.at(P.pt(N, (-.35, .10, za + 3.0)), 180), 1.42)
wall(N, hn, -3, TOP, near(P.clump(9, 3, .1, .5), hn), wearN, seed=1.3)
P.string_course(p, P.pt(N, (-6.5, .12, TOP - .32)), P.pt(N, (6.5, .12, TOP - .32)), .42, .55)
rn = P.rose(p, P.at(P.pt(N, (0, .10, TOP + 2.5)), 180), 1.05, 6, frame=.34, tint=P.LIT); P.gable(p, P.at(P.pt(N, (0, .10, TOP + .15)), 180), GW, GH, .8, crockets=3, coping=.66, bud=.8, hole=[P.shift(rn, (0, 2.35))], finial_s=1.0, tint=lambda u, v: np.repeat([[.90, .855, .945]], len(np.atleast_1d(u)), 0))
C_ = P.arch_curve(W, H, min(W * .86, H * .6), 12, .05, grow=2 * .55 + .42, jambs=False); zf = 11.22; xf = float(np.interp(zf + .95, C_[len(C_) // 2:, 1][::-1], C_[len(C_) // 2:, 0][::-1]))      # carved band under the gallery, left and right of the arch
xl = float(np.interp(zf, C_[len(C_) // 2:, 1][::-1], C_[len(C_) // 2:, 0][::-1])); print('frieze from', round(xf, 2), round(xl, 2))
for a, b in ((-6.9, -xl), (xl, 6.9)): P.frieze(p, P.pt(N, (a, .12, zf)), P.pt(N, (b, .12, zf)), .95, .08); [p.E.__setitem__(i, -np.ones(len(p.E[i]))) for i in (-3,)]
for a, b in ((-7.15, -5.35), (5.35, 7.15)): P.band_course(p, P.pt(N, (a, .12, 4.5)), P.pt(N, (b, .12, 4.5)))
for i, (x, z) in enumerate(((-5.35, 5.6), (5.35, 5.6))): P.lantern_bracket(p, P.at(P.pt(N, (x, .1, z)), 180), .95, .95, name=f'SKT_light_amber_{3 + i:02d}', radius=6, intensity=1.0)
for x in (-2.9, 1.75): P.lantern_bracket(p, P.at(P.pt(N, (x, .1, za + 3.0 if x < 0 else za + 1.9)), 180), .6, .6, name=f'SKT_light_amber_{7 if x < 0 else 8:02d}', radius=4, intensity=.7) if x > 0 else None
P.gable_roof(p, P.at((0, .85, TOP + .15), 0), GW - .5, D - 1.7, GH - .35, over=.55, scale=1.3)
for s in (-1, 1):       # flanks, mostly hidden in the towers
    a, b = ((B, .15, 0), (B, D - .15, 0)) if s > 0 else ((-B, D - .15, 0), (-B, .15, 0)); P.skin(p, P.flat(a, b), (0, D - .3), (-3, TOP), step=(2, 2))
    for i in range(20): k = i % 2; p.block((.62 if k else .95, .95 if k else .62, .955), at=(s * (B + .06 - (.31 if k else .475)), D - .06 - (.475 if k else .31), i * .965 - .1), mat=TRIM, bevel=.05, seg=1)
    P.string_course(p, np.array(a) + [0, 0, TOP - .3], np.array(b) + [0, 0, TOP - .3], .3, .5)

# ---------------------------------------------------------------- passage: vault with ribs, portcullis, gates, lanterns, floor
ya, yb = 2.05, D - 1.08; wv, hv = W + .95, H + .42; C = kit.resample(P.arch_curve(wv, hv, wv * .82, 10, .05), .8); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; Tn = np.gradient(C, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
def vs(u, v, d): x, z = np.interp(v, L, C[:, 0]), np.interp(v, L, C[:, 1]); tx, tz = np.interp(v, L, Tn[:, 0]), np.interp(v, L, Tn[:, 1]); return np.stack([x + tz * d, ya + np.asarray(u), z - tx * d], -1)
vt = lambda u, v: np.repeat(np.interp(np.minimum(v, L[-1] - np.asarray(v)), [0, 7, 12], [1, .93, .80])[:, None], 3, 1) * [1, .97, 1.04]
P.skin(p, vs, (0, yb - ya), (0, L[-1]), tint=vt, wear=lambda u, v: .5 * np.clip(1 - np.minimum(v, L[-1] - v) / 2.5, 0, 1)); P.stones(p, vs, (0, yb - ya), (0, L[-1]), .22, margin=.2, bevel=.045)
rib = P.arch_curve(W + .02, H - .02, W * .86 * .98, 9, .05)
for y in (ya + .02, yb - .42): P.wedges(p, P.arch_curve(W + .05, H, W * .86, 9, .05), .52, y, .42, S, size=.85, bevel=.05)
for s in (-1, 1):
    k = P.arch_curve(wv - .25, hv - .10, wv * .80, 10, .05, base=5.0); f = (k[:, 0] / (wv - .25) + .5); p.sweep([(x * .16, y * .16) for x, y in P.ROLL], np.c_[k[:, 0], (ya + .4) + (yb - ya - .85) * (f if s > 0 else 1 - f), k[:, 1]], TRIM, bevel=0)
    for f in (0, 1): p.block((.55, .55, .5), at=(s * (wv / 2 - .2), ya + .42 + f * (yb - ya - .85), 4.62), mat=TRIM, bevel=.09, taper=(1.25, 1.25))
p.lathe([(0, -.42), (.22, -.36), (.38, -.2), (.42, 0), (.3, .12)], at=(0, (ya + yb) / 2 - .02, hv - .15), mat=GOLD, seg=10, bevel=.02)
yp = ya + .28; zp = 8.05
for i in range(11): x = -3.95 + .79 * i; z0 = zp - (.10 if i % 2 else .0); p.plank((x, yp, z0), (x, yp, 12.0 - abs(x) * .8), .15, .15, mat='metal_dark', up=(0, -1, 0), bevel=.03); p.lathe([(.12, 0), (.13, -.12), (.10, -.2), (0, -.62)][::-1], at=(x, yp, z0 + .05), mat=GOLD, seg=6, bevel=0)
for i, z in enumerate((zp + .42, zp + 1.32, zp + 2.22, zp + 3.1)): e = min(4.1, 1.2 + (12.3 - z) * 1.05); p.plank((-e, yp - .09, z), (e, yp - .09, z + .02), .16, .10, mat='metal_dark', up=(0, -1, 0), bevel=.03)
for s in (-1, 1):       # two leaves, folded back against the wall
    w, h = 3.55, 8.4; lz = lambda q: h - 3.4 + 3.4 * math.sin(math.pi / 2 * min(1, q / w)) ** .9; q = P.at((s * 3.98, ya + .60, .06), -90 * s + s * -6.0) if False else np.asarray(kit.mat4((s * 3.92, ya + .62, .06), (0, 0, 90 + s * 6.5)))   # local x runs north along the leaf
    face = np.eye(4) if s < 0 else np.diag([1, -1, 1, 1.0]); M = q @ face      # local -y looks into the passage
    for i in range(6):
        a, b = w * i / 6 + .008, w * (i + 1) / 6 - .008; k = 5; row = int(r.integers(8)); pts = np.array([(a, 0), (b, 0)] + [(x, lz(x)) for x in np.linspace(b, a, 3)]); P.plate(p, pts, y=r.uniform(-.015, .015), thick=.20, mat='door_royal', bevel=.03, back=True, m=M, uv=lambda q, a=a, w1=b - a, row=row: np.stack([np.atleast_2d(q)[:, 1] + row * .37, .25 * row + (np.atleast_2d(q)[:, 0] - a) / w1 * .25], 1).squeeze())
    for z, l in ((.9, 1.0), (3.1, 1.0), (5.3, 1.0)):
        P.plate(p, [(0, z - .13), (w * .74, z - .11), (w * .84, z - .30), (w * .97, z), (w * .84, z + .30), (w * .74, z + .11), (0, z + .13)], y=-.09, thick=.10, mat=GOLD, bevel=.025, m=M)
        for x in np.linspace(.25, w * .7, 5): p.blob(.075, (x, -.10, z), GOLD, sub=1, noise_amp=0, m=M)
    t = np.linspace(0, 2 * math.pi, 11); p.tube(np.stack([w * .82 + .19 * np.sin(t), np.full(11, -.16), 2.15 + .19 * np.cos(t)], 1), .04, GOLD, seg=6, caps=False, m=M); p.blob(.10, (w * .82, -.10, 2.36), GOLD, sub=1, noise_amp=0, m=M)
    P.lantern_bracket(p, P.at((s * (wv / 2 - .02), yb - .72, 6.2), -90 * s), .85, 1.0, name=f'SKT_light_amber_{5 if s < 0 else 6:02d}', radius=12, intensity=2.4)
fl = lambda u, v, d: np.stack([np.asarray(u, float), np.asarray(v, float), -.03 + np.asarray(d, float)], -1); P.skin(p, fl, (-4.4, 4.4), (0.0, D), mat='paving_ivory', step=(1.5, 1.5), wear=lambda u, v: .75 * np.clip((np.abs(u) - 2.8) / 1.2, 0, 1), wander=.015); P.stones(p, fl, (-4.4, 4.4), (0.02, D - .02), 1.0, depth=(.025, .05), bevel=.03, mat='paving_ivory', margin=0, wear=lambda u, v: .6 * np.clip((np.abs(u) - 2.6) / 1.2, 0, 1))
for y in (.10, D - .10): p.block((W + 1.2, .5, 1.6), at=(0, y + (.15 if y < 1 else -.15), -1.72), mat=TRIM, bevel=.06)

for s in (-1, 1): p.collider(f'GatePier_{"W" if s < 0 else "E"}', (3.4, D, TOP), (s * (3.8 + 1.7), D / 2, -.5)); p.collider(f'GateLeaf_{"W" if s < 0 else "E"}', (.55, 3.6, 8), (s * 3.75, 4.4, 0))
p.collider('GateFloor', (W + .4, D, 1), (0, D / 2, -1)); p.collider('GateTop', (2 * B, D, 6), (0, D / 2, 11.5)); p.collider('GateRail', (13.2, .35, 1.1), (0, D + 1.32, za)); p.collider('GateWalk', (13.2, 1.7, .4), (0, D + .7, za - .4))
for i, (x, y, z, rr) in enumerate(((0, 0, 6, 6.3), (0, -.5, 17.2, 4.6), (0, 0, 22, 1.9), (0, D, 6, 5.6), (4.5, D, 15.4, 1.8), (.3, D, 17, 2.0), (-3.75, D, 16.8, 2.2))): p.socket(f'SKT_ivy_stop_{i + 1:02d}', (x, y, z), radius=rr)
p.socket('SKT_ivy_root_01', (6.0, -1.9, 0)); p.socket('SKT_ivy_root_02', (6.3, D + .3, 0)); sd = 77
out = kit.Part('CAS_Gatehouse', 33); p.wobble(.045, 6.0, sd); out.merge(p, kit.mat4((X0, Y0, 0)), vary=False); print('tris', sum(len(f) - 2 for f in out.F), round(time.time() - t0, 1))
P.sunside(out, **P.NEAR); out.build(); kit.finish(dist=5.0); kit.save('blender/castles/gatehouse.blend'); kit.export('castles/gatehouse.glb'); print('total', round(time.time() - t0, 1))
