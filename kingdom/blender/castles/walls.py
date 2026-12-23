"""Curtain walls -> castles/wall_east.glb, castles/wall_west.glb.   python walls.py [east|west]
Local frame of a wall: x along it (seen from outside, left to right), y = -1.7 the outer face, +1.7 the courtyard face, z = 0 the courtyard."""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/castles']
import parts as P, kit, numpy as np, math
from parts import GOLD, TRIM, IVORY
T2, HW = 1.7, 14.0
ZP = 3.15                    # top of the plinth: below it the outer face slopes out broadly, a thick moulding closes it
bat = lambda v: .20 * np.clip((ZP + .25 - np.asarray(v, float)) / .3, 0, 1) + 1.15 * np.clip(1 - np.asarray(v, float) / ZP, 0, 2.2) ** 1.15
batI = lambda v: .45 * np.clip(1 - np.asarray(v, float) / 3.0, 0, 2.0) ** 1.5

def rnd_arch(w, h, z0, n=9): a = np.linspace(0, math.pi, n + 1); return np.vstack([[(-w / 2, z0), (w / 2, z0)], np.stack([np.cos(a) * w / 2, h - w / 2 + np.sin(a) * w / 2], 1)])

class Wall:
    def __init__(s, name, A, B, seed):
        s.A, s.B = np.array([A[0], -A[1], 0.]), np.array([B[0], -B[1], 0.]); s.L = float(np.linalg.norm(s.B - s.A)); d = (s.B - s.A) / s.L; s.az = math.degrees(math.atan2(d[1], d[0])); s.p = kit.Part(name, seed); s.c = kit.Part(name + '_Cloth', seed + 1); s.r = kit.rng(seed + 3); s.ho, s.hi = [], []; s.lamps = 0; s.stops = 0; s.nocut = []
    def o(s, x, z=0., out=0.): return P.at((x, -T2 - float(bat(z)) - out, z), 0)
    def i(s, x, z=0., out=0.): return P.at((x, T2 + float(batI(z)) + out, z), 180)          # local x of the courtyard face runs the other way
    def cut_o(s, x, z, q): s.ho.append(P.shift(q, (x, z)))
    def cut_i(s, x, z, q): s.hi.append(P.shift(q, (s.L - x, z)))
    def lamp(s, x, z, sc=.9): s.lamps += 1; P.lantern_bracket(s.p, s.i(x, z), .9, sc, name=f'SKT_light_amber_{s.lamps:02d}', radius=6, intensity=1.0)
    def stop(s, x, y, z, r): s.stops += 1; s.p.socket(f'SKT_ivy_stop_{s.stops:02d}', (x, y, z), radius=r)
    def blind(s, x, w=2.5, z0=3.6, h=7.4, slit=False):
        """Shallow pointed recess on the outer face."""
        O = P.arch(w, h, w * .95, 6); y = .34; m = s.o(x, z0 + 1.5); m[2, 3] = z0; s.cut_o(x, z0, O); P.wedges(s.p, P.arch_curve(w, h, w * .95, 6, jambs=False), .42, -.07, .30, m, size=.62, key=1.25, keyout=.05); P.reveal(s.p, P.offset(O, .02), -.02 - float(bat(z0)), y, m, tint=(.94, .92, .98))
        for q in (-1, 1): s.p.block((.62, .42, .30), at=(q * (w / 2 + .15), .0, h - w * .95 - .28), m=m, mat=TRIM, bevel=.06)
        hole = []
        if slit: k = P.window(s.p, P.mul(m, (0, y - .02, h * .30)), .44, 2.1, 'slot', detail=1); hole = [P.shift(k, (0, h * .30))]
        P.panel(s.p, P.offset(O, .04), y, m, hole, wear=.10, tint=(1.02, .99, 1.02))
        s.p.block((w + .5, .55, .26), at=(0, .02 - float(bat(z0)) * .5, -.24), m=m, mat=TRIM, bevel=.07, wear=.4); s.stop(x, -T2, z0 + h * .5, w * .62)

    def quoins(s, x, z, w=.44, h=2.2):
        """A few larger, lighter stones left and right of an arrow slit, long and short in turn."""
        m = s.o(x, z); zz = -.35; k = int(s.r.integers(2))
        while zz < h + .3:
            hh = s.r.uniform(.70, .92)
            for q in (-1, 1): ww = (1.15, .66)[(k + (q > 0)) % 2] * s.r.uniform(.92, 1.1); P.plate(s.p, P.rect(ww, hh - .02, q * (w / 2 + .30 + ww / 2), zz), y=-.10 - s.r.uniform(0, .04), thick=.3, bevel=.06, m=m)
            zz += hh; k += 1
        s.p.block((w + 2.3, .5, .5), at=(0, .08, h + .42), m=m, mat=TRIM, bevel=.07); s.ho.append(P.rect(w + 2.2, h + 1.6, x, z - .5))      # last: only keeps other stones away, taken out again before the wall is cut
        s.nocut.append(len(s.ho) - 1)

    def mend(s, x0, x1, z0, z1, seed=5):
        """A breach that was closed later: bigger, cooler stones with a ragged edge, a few still proud of the wall."""
        r = kit.rng(seed); p = s.p; z = z0; n = int(round((z1 - z0) / .78)); e0 = e1 = 0.
        for i in range(n):
            hh = (z1 - z0) / n; a = x0 + r.uniform(-.1, .75) + .5 * abs(i / (n - 1) - .5); b = x1 - r.uniform(-.1, .75) - .5 * abs(i / (n - 1) - .5); k = max(2, int(round((b - a) / 1.35))); t = np.linspace(a, b, k + 1); t[1:-1] += r.uniform(-.2, .2, k - 1)
            for j in range(k): c = (t[j] + t[j + 1]) / 2; P.plate(p, P.rect(t[j + 1] - t[j] - .025, hh - .025, c, 0), y=-.07 - r.uniform(0, .07), thick=.3, mat=IVORY, bevel=.055, m=s.o(c, z + i * hh) @ kit.mat4((-c, 0, 0)), tint=np.array([.90, .895, .955]) * r.uniform(.93, 1.06), uv=None)
        s.ho.append(P.rect(x1 - x0 + .3, z1 - z0 + .2, (x0 + x1) / 2, z0 - .1)); s.nocut.append(len(s.ho) - 1)

    def turret(s, x, r=1.4, top=22.4, seed=3):
        """Slim stair turret on the outer edge of the wall-walk: corbelled foot outside, door on the walk, pointed slate hat with a gold tip."""
        p = s.p; c = (x, -T2 - .15, 0); M = kit.mat4(c); ze = 19.2; prof = [(.35, 9.2), (.62, 9.8), (.62, 10.1), (1.02, 10.9), (1.02, 11.2), (r + .08, 12.1), (r + .16, 12.4), (r + .02, 12.7)]; P.ring(p, prof, seg=16, bevel=.05, m=M)
        N = 8.; a0 = math.pi * .25; sf = lambda u, v, d: np.stack([c[0] + np.cos(a0 + np.asarray(u) / N * 2 * math.pi) * (r + np.asarray(d)), c[1] + np.sin(a0 + np.asarray(u) / N * 2 * math.pi) * (r + np.asarray(d)), np.asarray(v, float)], -1); az = lambda A: ((A - 90 - 45) % 360) / 360 * N; H = []
        for A, z, w, h, kind in ((180, HW, .86, 2.15, 'slot'), (148, 17.0, .42, 1.35, 'slot'), (222, 17.0, .42, 1.35, 'slot'), (20, 17.0, .42, 1.4, 'slot'), (-60, 14.6, .42, 1.6, 'slot')): m = P.mul(M, (math.sin(math.radians(A)) * (r - (.17 if w > .6 else .08)), -math.cos(math.radians(A)) * (r - (.17 if w > .6 else .08)), z), (0, 0, A)); q = P.window(p, m, w, h, kind, frame=.26); H.append(P.shift(q, (az(A), z)))
        tn = P.wash(sf, 77, (ze,), inner=lambda q: np.clip((q[:, 1] - c[1]) / r + .4, 0, 1)); P.skin(p, sf, (0, N), (12.5, ze + .5), H, step=(.8, 1.3), closed=True, tint=tn); av = P.patches(p, sf, (0, N), (12.8, ze - .5), 9, H, large=.5, plain=.3, closed=True, margin=.32, tint=tn)
        P.ring(p, [(r - .05, 16.42), (r + .16, 16.45), (r + .20, 16.60), (r + .05, 16.76), (r - .05, 16.76)], seg=16, bevel=.03, m=M); n = 9
        for i in range(n): A = 360 / n * i + 10; P.corbel(p, P.mul(M, (math.sin(math.radians(A)) * (r - .02), -math.cos(math.radians(A)) * (r - .02), ze - .05), (0, 0, A)), .36, .36, .62, detail=1)
        P.ring(p, [(r - .1, ze - .08), (r + .40, ze - .06), (r + .46, ze + .10), (r + .34, ze + .30), (r + .30, ze + .62), (r - .1, ze + .62)], seg=18, bevel=.04, m=M)
        q = kit.Part('TurretRoof', seed); Hr = top - ze - .5; k = kit.smooth_path(np.array([(r * 1.62, 0, 0), (r * 1.18, .11 * Hr, 0), (r * .78, .30 * Hr, 0), (r * .44, .57 * Hr, 0), (r * .16, .86 * Hr, 0), (.06, Hr, 0)]), 6)[:, :2]; P.slates_round(q, k, z0=ze + .5, scale=1.05, seg=(8, 22), lift=(.06, .11)); q.lathe([(r * 1.62 - .2, ze + .36), (r * 1.62 + .04, ze + .34), (r * 1.62 + .15, ze + .46), (r * 1.62 + .06, ze + .60)], mat=GOLD, seg=20, bevel=.02); q.lathe([(r + .2, ze + .5), (r * 1.62 - .08, ze + .40)], mat='wood_beam', seg=18, bevel=0); P.finial(q, P.at((0, 0, top - .1)), .62)
        b = lambda v: v + np.c_[-.30 * np.clip((v[:, 2] - ze) / Hr, 0, 1.4) ** 2.2, np.zeros((len(v), 2))]; q.deform(b); p.merge(q, M, vary=False); p.collider('StairTurret', (2 * r, 2 * r, 9), (c[0], c[1], 12.4)); s.stop(x, -T2, 14.5, 3.0)

    def pennant(s, x, z0=15.6, h=5.6, l=4.2, y=-T2 - .2, way=-1):
        """Pole behind the battlements with a long two-tailed streamer."""
        p = s.p; p.tube([(x, y, z0 - .3), (x + .03, y, z0 + h * .5), (x - .04, y, z0 + h)], [.085, .075, .055], 'wood_beam', seg=6); p.lathe([(.06, 0), (.16, .05), (.17, .20), (.08, .30), (0, .55)], at=(x - .04, y, z0 + h - .05), mat=GOLD, seg=8, bevel=0); p.lathe([(.14, 0), (.16, .12), (.10, .22)], at=(x, y, z0 + .35), mat=GOLD, seg=8, bevel=0)
        n = 14; V, W, F, U = [], [], [], []; zt = z0 + h - .35
        for i in range(n + 1):
            t = i / n; hh = 1.15 * (1 - .72 * t); dy = .34 * math.sin(t * 6.4 + .5) * t ** .6; sag = .55 * t ** 1.6 + .12 * math.sin(t * 7)
            for j in range(4): k = j / 3; V.append((x + way * (.07 + l * t * (1 - .10 * (t > .95) * (j in (1, 2)))), y + dy + .05 * k, zt - sag - hh * k - .12 * t)); W.append(.75 * t ** 1.2); U.append((.02 + .30 * k, .10 + .22 * t))
        for i in range(n):
            for j in range(3): a = i * 4 + j; F.append((a, a + 1, a + 5, a + 4) if way < 0 else (a, a + 4, a + 5, a + 1))
        s.c.mesh(V, F, 'cloth_royal', [U[i] for f in F for i in f], wear=np.array(W), rnd=.6)

    def gallery(s, x0, x1):
        """Slate roof over the wall-walk on the courtyard side: posts on the parapet, struts from corbels in the wall, a boarded underside."""
        p, r = s.p, s.r; ze, zr, zb = 16.75, 18.75, 17.65; ye, yr, yb = T2 + 1.15, -.55, -1.35; n = int(round((x1 - x0) / 2.7)); X = np.linspace(x0 + .35, x1 - .35, n + 1); W = 'wood_beam'; tn = (1.0, .90, .86)
        P.slates_plane(p, (x1, ye, ze), (x0, ye, ze), (x0, yr, zr), (x1, yr, zr), scale=1.15, sag=.10, lift=(.06, .12)); P.slates_plane(p, (x0, yb, zb), (x1, yb, zb), (x1, yr, zr), (x0, yr, zr), scale=1.15, sag=.05)
        for a, b in (((x0, ye, ze), (x1, ye, ze)), ((x0, yb, zb), (x1, yb, zb))):      # boards under the slates
            q = np.array([a, b, (b[0], yr, zr), (a[0], yr, zr)]) - [0, 0, .09]; L = np.linalg.norm(q[2] - q[1]); f = (0, 1, 2, 3) if b[1] < 0 else (3, 2, 1, 0); f = f[::-1]; uv = np.array([(0, 0), (x1 - x0, 0), (x1 - x0, L), (0, L)]); p.mesh(q, [f], 'wood_plank', [uv[i] for i in f], tint=(.80, .70, .70))
        p.sweep([(.16, -.14), (.10, .06), (0, .12), (-.10, .06), (-.16, -.14)], np.stack([np.linspace(x0, x1, 6), np.full(6, yr), zr + .05 - .10 * np.sin(np.linspace(0, math.pi, 6))], 1), GOLD, bevel=.02)
        p.plank((x0, ye - .22, ze - .16), (x1, ye - .22, ze - .16), .24, .26, W, bevel=.03, tint=tn); p.plank((x0, ye + .03, ze - .02), (x1, ye + .03, ze - .02), .07, .20, GOLD, bevel=.015)
        for i, x in enumerate(X):
            x += r.uniform(-.06, .06); p.block((.28, .28, ze - 15.2), at=(x, T2 - .12, 15.22), mat=W, bevel=.03, tint=tn); p.block((.24, .24, 4.3), at=(x, -.95, HW - .02), mat=W, bevel=.03, tint=tn); p.collider(f'GalleryPost{i}', (.3, .3, 3), (x, -.95, HW))
            for a, b in (((x, ye - .02, ze - .10), (x, yr, zr - .32)), ((x, yb + .05, zb - .22), (x, yr, zr - .32))): p.plank(a, b, .20, .20, W, up=(1, 0, 0), bevel=.03, tint=tn)
            P.corbel(p, s.i(x, 13.35, -.02), .42, .55, .85, detail=1); k = kit.smooth_path([(x, T2 + .42, 13.32), (x, T2 + .56, 14.6), (x, ye - .16, ze - .22)], 3); p.sweep([(-.11, -.12), (.11, -.12), (.11, .12), (-.11, .12)], k, W, bevel=.03, up=(1, 0, 0), closed_profile=True, caps=True, tint=tn)
            for q in (-1, 1): x0 < x + q * 1.0 < x1 and p.plank((x, T2 - .12, ze - 1.0), (x + q * .85, T2 - .12, ze - .10), .17, .17, W, up=(0, 1, 0), bevel=.025, tint=tn)

    def bay(s, x, z, w=3.7, out=1.45, seed=4, name='SKT_light_amber'):
        """Small balcony on the courtyard side: pointed door with coloured glass, slate canopy, two lanterns, the royal cloth over the rail."""
        p = s.p; m = s.i(x, z, -float(batI(z))); P.balcony(p, m, w=w, out=out, h=1.05, brackets=3); s.cut_i(x, z, P.window(p, P.mul(m, (0, -.02, .02)), 1.5, 3.5, 'double', sill=False, gold=True, tint=P.LIT)); s.stop(x, T2 + .6, z + 1.0, 3.0)
        h = 4.25; P.gable_roof(p, P.mul(m, (0, -1.15, h)), 2.7, 1.25, 1.35, over=.22, scale=1.0, sag=.03); P.plate(p, [(-1.42, -.10), (1.42, -.10), (0, 1.32)], [P.circle(.22, 10, 0, .42)], thick=.14, y=-1.18, mat='wood_beam', bevel=.03, m=P.mul(m, (0, 0, h)), back=True, tint=(1, .9, .86)); P.finial(p, P.mul(m, (0, -1.28, h + 1.42)), .36, crown=False)
        for k in (-1, 1):
            c = kit.smooth_path([(k * 1.36, .05, h - 1.15), (k * 1.36, -.42, h - .85), (k * 1.36, -1.12, h - .12)], 3); p.sweep([(-.10, -.10), (.10, -.10), (.10, .10), (-.10, .10)], c, 'wood_beam', bevel=.025, up=(1, 0, 0), closed_profile=True, caps=True, m=m, tint=(1, .9, .86)); p.plank(P.pt(m, (k * 1.36, .1, h - .10)), P.pt(m, (k * 1.36, -1.2, h - .10)), .2, .2, 'wood_beam', bevel=.025, tint=(1, .9, .86))
        P.banner(s.c, p, P.mul(m, (0, -out * .90 - .16, .66)), 1.55, 3.7, nx=6, nz=12, seed=seed, out=.17)

    def build(s, open_=(0, 0), butt=(), buttI=(), missing=(), broken=(), patch=None, culvert=None, spouts=()):
        p, L = s.p, s.L; a, b = np.array([0, -T2, 0.]), np.array([L, -T2, 0.]); ai, bi = np.array([L, T2, 0.]), np.array([0, T2, 0.]); zt = HW + .15
        moss = lambda k, base: lambda u, v: np.clip((base * np.clip(1 - np.asarray(v) / 4.5, 0, 1) ** 1.3 + .30 * np.clip((np.asarray(v) - 12) / 2, 0, 1) + sum(.55 * np.exp(-((np.asarray(u) - q) / .8) ** 2) * np.clip(np.asarray(v) / 12, .3, 1) for q in k)) * (.6 + .75 * kit.noise(np.c_[np.asarray(u) * .3, np.asarray(v) * .22, np.zeros(len(v))], 6)), 0, .9)
        if culvert:
            w, h, zb = 3.6, 2.25, -.95; O = rnd_arch(w, h, zb); s.cut_o(culvert, 0, O); s.cut_i(culvert, 0, O); y0, y1 = -T2 - 1.40, T2 + .55; m = P.at((culvert, 0, 0), 0)
            P.reveal(p, P.offset(O, .02), y0, y1, m, mat=IVORY, tint=(.66, .68, .74), wear=.85); C = np.vstack([[(-w / 2, zb)], O[2:][::-1], [(w / 2, zb)]])
            for mm, y in ((m, y0 - .12), (P.at((culvert, 0, 0), 180), -y1 - .10)): P.wedges(p, C, .62, y, .75, mm, size=.62, key=1.25, keyout=.10, wear=.45)
            for i in range(6): x = -1.45 + .58 * i; p.plank((culvert + x, y0 + .55, zb), (culvert + x, y0 + .55, h - w / 2 + math.sqrt(max((w / 2) ** 2 - x * x, 0)) + .05), .11, .11, mat='metal_dark', up=(0, -1, 0), bevel=.02)
            for z in (.1, 1.15): p.plank((culvert - 1.85, y0 + .48, z), (culvert + 1.85, y0 + .48, z), .12, .08, mat='metal_dark', up=(0, -1, 0), bevel=.02)
            for k, x in enumerate((-1.3, 1.5)): p.socket(f'SKT_plant_fern_{k + 1:02d}', (culvert + x * 1.5, y0 - .1, .2))
        tint = None
        if patch: u0, u1, v0, v1 = patch; tint = lambda u, v: 1 + np.outer((np.asarray(u) > u0) & (np.asarray(u) < u1) & (np.asarray(v) > v0) & (np.asarray(v) < v1), [.10, .09, .06])
        for sf, holes, wr, sd, tp in ((P.flat(a, b, batter=bat), s.ho, moss(spouts, .7), 0., tint), (P.flat(ai, bi, batter=batI), s.hi, moss([L - q for q in spouts], .85), 1.7, None)):
            court = sd > 0; keepoff = holes; holes = holes if court else [h for i, h in enumerate(holes) if i not in s.nocut]; ws = P.wash(sf, 5 + int(L) + court, (11.6, zt), tone=(1, 1, 1) if court else (.90, .875, .865) if L > 50.5 and s.A[0] < -50 else (.97, .955, .95), inner=(lambda q: np.ones(len(q))) if court else None, runs=(1, L - 1, 3.6), zones=((5.0, 11.95, (.80, .755, .85)),) if court else ()); tn = ws if tp is None else (lambda u, v, a=ws, b=tp: a(u, v) * b(u, v))
            P.skin(p, sf, (0, L), (-3.2, zt), holes, cols=ws.cols, step=(1.5, 1.4), wear=wr, wander=.05, uv0=(sd, sd), tint=tn); c = P.clump(int(s.r.integers(999)), 3.4, .1, .5); xs = [(h[:, 0].min(), h[:, 0].max(), h[:, 1].min(), h[:, 1].max()) for h in holes]
            def rel(u, v):
                q = .24 * c(u, v) + .22 * np.clip(1 - v / 3.5, 0, 1)
                for a0, a1, b0, b1 in xs: q = np.maximum(q, .35 * np.clip(1.3 - np.hypot(np.maximum(np.maximum(a0 - u, u - a1), 0), np.maximum(np.maximum(b0 - v, v - b1), 0)), 0, 1))
                return q
            av = P.patches(p, sf, (0, L), (-.8 if court else ZP + .4, 11.4 if court else 11.5), 30 + int(L) + 7 * court, keepoff, margin=.55, wear=wr, tint=tn, **(dict(plain=.42, large=.26) if court else dict(plain=.50, large=.20)))
            P.stones(p, sf, (0, L), (-.8, 13.0), rel, avoid=av, depth=(.03, .075), holes=keepoff, margin=.42, bevel=.045, uv0=(sd, sd), wear=wr, tint=tn)
        ground = lambda m: (m.__setitem__((2, 3), 0.0), m)[1]
        for x, h in butt: P.buttress(p, ground(s.o(x, 5.2)), 1.5 + s.r.uniform(-.12, .15), 1.95, h, stages=(.40, .76), foot=3.2, wear=.6)
        for x in buttI if butt else (): P.buttress(p, ground(s.i(x, 4)), 1.05, .75, 11.6, stages=(.5,), foot=3.2, wear=.25)
        if culvert is None: P.band_course(p, a + [0, -.06, ZP - .1], b + [0, -.06, ZP - .1], h=.52, out=.22)
        else: P.band_course(p, a + [0, -.06, ZP - .1], b + [0, -.06, ZP - .1], h=.52, out=.22)
        # head of the wall: corbel table and battlements outside, moulding and plain parapet inside
        P.string_course(p, a + [0, 0, 11.55], b + [0, 0, 11.55], .20, .36, gold=True); n = int(L / 1.62); P.corbels(p, a + [0, 0, zt], b + [0, 0, zt], n, out=.62, h=.95, w=.44, detail=1, top=.26)
        q = [(-.05, 0), (.70, .0), (.80, .10), (.80, .22), (.66, .32), (-.05, .32)]; p.sweep(q, np.linspace(a, b, int(L / 3)) + [0, 0, zt - .02], TRIM, bevel=.04)
        P.merlons(p, a + [.2, -.22, zt - .30], b + [-.2, -.22, zt - .30], w=1.45, gap=1.05, h=1.55, d=.72, wall=1.40, missing=missing, broken=broken)
        P.band_course(p, ai + [0, 0, 4.5], bi + [0, 0, 4.5]); P.string_course(p, ai + [0, 0, 11.9], bi + [0, 0, 11.9], .22, .40); P.string_course(p, ai + [0, 0, zt - .32], bi + [0, 0, zt - .32], .34, .44)
        x0, x1 = open_[0], L - open_[1]; k = int(round((x1 - x0) / 2.3))
        for i in range(k): w = (x1 - x0) / k; p.block((w - .014, .46, .92), at=(x0 + w * (i + .5), T2 - .12, zt - .02), bevel=.05, seg=1, wear=.15); 
        p.sweep([(.33, 0), (.36, .13), (.22, .24), (-.22, .24), (-.36, .13), (-.33, 0)], np.linspace([x0, T2 - .12, zt + .86], [x1, T2 - .12, zt + .86], k + 1), TRIM, bevel=.03, caps=True)
        for x in (x0, x1):
            if 1 < x < L - 1: p.block((.62, .62, 1.35), at=(x, T2 - .12, zt - .02), mat=TRIM, bevel=.06); p.block((.8, .8, .2), at=(x, T2 - .12, zt + 1.3), mat=TRIM, bevel=.06); p.blob(.26, (x, T2 - .12, zt + 1.68), TRIM, sub=2, noise_amp=0)
        fl = lambda u, v, d: np.stack([np.asarray(u, float), np.asarray(v, float), HW + np.asarray(d, float)], -1); P.skin(p, fl, (0, L), (-T2, T2), mat='paving_ivory', step=(2, .85), wear=lambda u, v: .5 * np.clip(np.abs(v) - .8, 0, 1) * (1 + kit.noise(np.c_[np.asarray(u) * .6, np.asarray(v), np.zeros(len(v))], 2)))
        for x in spouts: P.gargoyle(p, P.mul(s.o(x, 13.35), (0, -.18, 0)), .72); P.gargoyle(p, P.mul(s.i(x + 3.1, 13.2), (0, -.10, 0)), .55)
        # collision
        if culvert: p.collider('WallA', (culvert - 1.8, 4.6, HW), ((culvert - 1.8) / 2, -.2, -.6)); p.collider('WallB', (L - culvert - 1.8, 4.6, HW), ((L + culvert + 1.8) / 2, -.2, -.6)); p.collider('WallC', (3.8, 4.6, HW - 1.6), (culvert, -.2, 1.5)); p.collider('WallGrate', (3.6, .3, 3), (culvert, -2, -.95))
        else: p.collider('Wall', (L, 4.6, HW + .6), (L / 2, -.2, -.6))
        p.collider('WalkFloor', (L, 3.4, .5), (L / 2, 0, HW - .5)); p.collider('ParapetOut', (L, .7, 2.4), (L / 2, -T2 - .2, HW)); p.collider('ParapetIn', (x1 - x0, .5, 1.2), ((x0 + x1) / 2, T2 - .12, HW)); return s
    def done(s, file):
        p = s.p; sag = int(s.r.integers(1e5)); p.deform(lambda v: v + np.c_[np.zeros(len(v)), .10 * kit.noise(np.c_[v[:, 0] / 9, np.zeros(len(v)), np.zeros(len(v))], sag), np.clip(v[:, 2] / 14, 0, 1) * .16 * kit.noise(np.c_[v[:, 0] / 8, np.zeros(len(v)), np.ones(len(v))], sag + 1)]); p.wobble(.045, 6.0, sag)
        q = kit.Part(p.name, 5); q.merge(p, kit.mat4(s.A, (0, 0, s.az)), vary=False); k = kit.Part(s.c.name, 6); k.merge(s.c, kit.mat4(s.A, (0, 0, s.az)), vary=False); k.build(); print(p.name, 'tris', sum(len(f) - 2 for f in q.F)); P.sunside(q, **P.NEAR); q.build(); kit.finish(); kit.save('blender/' + file.replace('.glb', '.blend')); kit.export(file)

W = P.LAYOUT['heroCastle']['walls']
def east():
    kit.reset(); A0 = (W[1]['from'][0] - 1.4, W[1]['from'][1] + .2); w = Wall('CAS_WallEast', A0, W[1]['to'], 51); L = w.L; f = lambda X: (X - A0[0]) / (W[1]['to'][0] - A0[0]) * L; cv = f(22)
    # what s_hero sees, from the gate to the tower: calm wall behind the tree | water gate between two banners | two pairs of blind arches | a mended breach
    B = [6.6, 14.4, 22.6, cv + 7.0]
    for x, sl in ((3.6, 0), (9.1, 1), (12.0, 0), (cv + 10.0, 1), (cv + 13.0, 0)): w.blind(x, 2.35, 3.75, 6.7, slit=bool(sl))
    for x, z in ((cv - .1, 5.7),): w.cut_o(x, z, P.window(w.p, w.o(x, z), .50, 2.2, 'slot')); w.quoins(x, z)
    w.mend(cv + 15.2, cv + 18.9, 4.4, 10.9)
    for x, z, h, sd in ((cv - 4.5, 12.5, 6.4, 21), (cv + 4.35, 12.2, 6.0, 25)): P.banner(w.c, w.p, w.o(x, z), 1.9, h, nx=6, nz=14, seed=sd, out=.50); w.stop(x, -T2 - .4, z - 1.6, 2.2); w.stop(x, -T2 - .4, z - 4.6, 2.2)
    for x in B:
        for z in (2.5, 5.5, 8.5): w.stop(x, -T2 - 2.0, z, 1.15)
    BI = [17.2, cv - 3.4, cv + 4.0, L - 8]
    for x, z, ww, h, k in ((12.6, 6.0, 1.9, 4.2, 'double'), (4.9, 7.0, 1.0, 3.0, 'lancet'), (21.0, 7.2, 1.0, 3.0, 'lancet'), (cv + .2, 6.05, 1.9, 4.2, 'double'), (L - 11, 6.4, 1.0, 3.2, 'lancet')): w.cut_i(x, z, P.window(w.p, w.i(x, z), ww, h, k, gold=k == 'double', tint=P.LIT)); w.stop(x, T2, z + h / 2, 1.2 + ww * .6)
    w.cut_i(12.6, 0, P.door(w.p, w.i(12.6, .0, .05), 1.4, 2.8)); w.stop(12.6, T2, 1.5, 1.7); w.cut_i(cv + 8.0, 0, P.door(w.p, w.i(cv + 8.0, .0, .05), 1.4, 2.8))
    for x, z in ((10.6, 3.9), (19.2, 4.2), (cv - 2.4, 4.4), (cv + 6.0, 4.0)): w.lamp(x, z)
    w.bay(8.9, 6.7); w.gallery(9.6, 20.6)
    w.build(butt=[(x, h) for x, h in zip(B, (10.6, 11.2, 10.2, 10.9))], buttI=BI, missing=(3, 17), broken=(2, 9, 16), patch=(cv + 14.8, cv + 19.2, 10.9, 14.2), culvert=cv, spouts=(10.5, cv + 9.9))
    for k, x in enumerate((1.6, 15.8, cv - 2.9)): w.p.socket(f'SKT_ivy_root_{k + 1:02d}', (x, -T2 - .9, 0))
    for k, x in enumerate((6.8, 23.5)): w.p.socket(f'SKT_ivy_root_{k + 4:02d}', (x, T2 + .5, 0))
    w.done('castles/wall_east.glb')
def west():
    kit.reset(); a, b = np.array(W[3]['to'], float), np.array(W[3]['from'], float); d = (b - a) / np.linalg.norm(b - a); w = Wall('CAS_WallWest', a, b + d * 1.0, 61); L = w.L
    B = [7.4, 16.2, 24.2, 33.0, 41.6]
    for x, sl in ((4.6, 0), (10.4, 0), (13.3, 1), (18.9, 1), (21.7, 0), (27.0, 0), (30.2, 1), (36.0, 1), (38.9, 0), (44.4, 0)): w.blind(x, 2.35 if x != 27.0 else 2.5, 3.7, 7.0 if x < 30 else 6.8, slit=bool(sl))
    BI = [6.8, 14.8, 23.4]
    for x, z, ww, h, k in ((L - 11.2, 9.0, 1.0, 2.7, 'lancet'), (L - 18.6, 7.0, 1.9, 4.2, 'double'), (L - 28.6, 6.6, 1.0, 3.1, 'lancet'), (11, 6.4, 1.9, 4.2, 'double'), (18.2, 7.2, 1.0, 3.0, 'lancet')): w.cut_i(x, z, P.window(w.p, w.i(x, z), ww, h, k, gold=k == 'double', tint=P.LIT)); w.stop(x, T2, z + h / 2, 1.2 + ww * .6)
    w.cut_i(L - 28.6, 0, P.door(w.p, w.i(L - 28.6, 0, .05), 1.5, 2.9)); w.stop(L - 28.6, T2, 1.5, 1.8)
    for x, z in ((L - 13.4, 8.9), (L - 20.9, 6.0), (L - 26.6, 4.0), (13.5, 4.2)): w.lamp(x, z)
    P.banner(w.c, w.p, w.i(L - 14.9, 13.2, .02), 1.5, 4.6, nx=6, nz=14, seed=9, out=.55); P.relief(w.p, w.i(L - 23.6, 7.4), s=1.0) if False else None
    w.turret(L - 5.8); w.pennant(L - 9.5, h=5.2, l=3.5)
    w.build(open_=(0, 9.0), butt=[(x, h) for x, h in zip(B, (10.4, 11.0, 10.3, 11.1, 10.6))], buttI=BI, missing=(6,), broken=(7, 14), patch=(13.5, 18.0, 9.2, 14.2), spouts=(11.8, 34.4))
    for k, x in enumerate((L - 4.2, 25.6)): w.p.socket(f'SKT_ivy_root_{k + 1:02d}', (x, -T2 - .9, 0))
    for k, x in enumerate((L - 15.5, 5.0)): w.p.socket(f'SKT_ivy_root_{k + 3:02d}', (x, T2 + .5, 0))
    w.done('castles/wall_west.glb')
if __name__ == '__main__':
    for k in sys.argv[1:] or ['east', 'west']: t0 = time.time(); globals()[k](); print(k, round(time.time() - t0, 1), 's')
