"""Whole towers, put together from parts.py. A tower is built upright at the origin (z = 0 courtyard), then leant and moved.

    t = Tower(r=6.6, h=40, seed=3, detail=2, foot=-14)
    t.window(-38, 14, 2.0, 4.6, 'double'); t.stairs(...); t.shaft(); t.crown(); t.roof('witch', 23); t.place(part, cloth, (x, y, z), lean=1.2)

az = compass direction as in parts.at: 0 south, 90 east, 180 north, -90 west.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts as P
import kit
import numpy as np
from scipy.interpolate import PchipInterpolator
GOLD, TRIM, IVORY, SLATE = P.GOLD, P.TRIM, P.IVORY, P.SLATE
SEAM = 135.0                                                     # the painting of round walls starts at the north-east
WOODTINT = (1.25, 1.12, 1.10)

ROOFS = {   # radius / r, height / roof: same proportions as the approved blockout
    'witch': [(1.42, 0.0), (1.10, 0.10), (0.80, 0.25), (0.53, 0.45), (0.31, 0.66), (0.13, 0.88), (0.045, 1.0)],
    'needle': [(1.36, 0.0), (0.92, 0.075), (0.66, 0.2), (0.42, 0.42), (0.21, 0.70), (0.04, 1.0)],
    'helm': [(1.42, 0.0), (1.22, 0.10), (1.05, 0.22), (0.90, 0.34)],
    'ogee': [(1.36, 0.0), (1.40, 0.05), (1.36, 0.14), (1.18, 0.26), (0.84, 0.37), (0.48, 0.48), (0.26, 0.60), (0.12, 0.78), (0.035, 1.0)],
}


class Tower:
    def __init__(s, r, h, seed=0, detail=2, foot=-3.0, zc=None, over=1.28, belly=0.0):
        s.r, s.h, s.detail, s.foot, s.over = r, h, detail, foot, over; s.p = kit.Part('T', seed=seed); s.cloth = kit.Part('C', seed=seed + 1); s.rng = kit.rng(seed + 5)
        s.zc = h - (0.42 + 0.68 * r) if zc is None else zc                                  # where the crown starts to swell
        s.zt = max(h - 2.75 if detail > 1 else h * .925, s.zc + 1.2)                        # top of the corbels
        k = min(foot, -1.0); z = [k, 0, h * .05, h * .1, h * .2, h * .3, h * .62, s.zc]; f = [1.36 + (0.05 if k < -5 else 0), 1.32, 1.22, 1.13, 1.04, 1.0, 0.92, 0.95]; s._R = PchipInterpolator(z, np.array(f) * r)
        s.open, s.bands = [], []; s.zones = (); s.big = None; s.tone, s.court = (1, 1, 1), detail > 1                   # factor on the wall colour; does its north side look into the courtyard?

    # ---- where things are
    def R(s, z): return s._R(np.clip(z, min(s.foot, -1.0), s.zc))
    def m(s, az, z, out=0.0, tilt=True):
        a = math.radians(az); R = float(s.R(z)) + out; t = math.degrees(math.atan(float(s._R.derivative()(np.clip(z, 0.1, s.zc))))) if tilt else 0.0
        return P.at((math.sin(a) * R, -math.cos(a) * R, z), az, tilt=-t)
    def cut(s, az, z, outline): s.open.append((az, z, np.asarray(outline)))

    # ---- openings and things on the shaft
    def window(s, az, z, w=1.2, h=3.0, kind='lancet', **k):
        k.setdefault('tint', P.LIT if 95 < az % 360 < 265 else (1.7, 1.4, .95)); half = w / 2 + (0.34 if kind != 'slot' else 0.1); R = float(s.R(z + h / 2)); m = s.m(az, z, 0.75 * (R - math.sqrt(R * R - half * half))); s.cut(az, z, P.window(s.p, m, w, h, kind, detail=k.pop('detail', s.detail), **k)); return m
    def door(s, az, z, w=1.3, h=2.7, **k): m = s.m(az, z, 0.06, tilt=False); s.cut(az, z, P.door(s.p, m, w, h, detail=s.detail, **k)); return m
    def slots(s, zs, az0, step=62, w=0.42, h=2.0, skip=(), jit=6):
        for i, z in enumerate(zs):
            az = az0 + step * i + s.rng.uniform(-jit, jit)
            if i not in skip: s.window(az, z, w, h, 'slot')
    def banner(s, az, z, w, h, **k): P.banner(s.cloth, s.p, s.m(az, z, 0.05, tilt=False), w, h, seed=int(s.rng.integers(99)), **k)

    # ---- the wall
    def shaft(s, bands=((0.17, 'plain'), (0.52, 'gold')), relief=1.0, wear=None, calm=()):
        """Wall in sections between the bands. calm = (az, half width in degrees, z0, z1) patches without raised stones (ivy grows there)."""
        p, r = s.p, s.r; hi = s.zt + .4; zs = [s.foot] + [b[0] * s.h if b[0] < 1.5 else b[0] for b in bands] + [hi]; step = (1.25, 1.25) if s.detail > 1 else (1.9, 3.2)
        for i, (z0, z1) in enumerate(zip(zs[:-1], zs[1:])):
            rm = float(np.mean(s.R(np.linspace(z0, z1, 9)))); N = max(8, round(2 * math.pi * rm / 8) * 8); a0 = math.radians(SEAM - 90)
            def surf(u, v, d, N=N): a = a0 + np.asarray(u) / N * 2 * math.pi; R = s.R(v) + d; return np.stack([np.cos(a) * R, np.sin(a) * R, np.asarray(v, float)], -1)
            holes = []
            for az, z, o in s.open:
                if z + o[:, 1].max() < z0 or z + o[:, 1].min() > z1: continue
                u0 = ((az - SEAM) % 360) / 360 * N; holes.append(np.c_[u0 + np.arcsin(np.clip(o[:, 0] / float(s.R(z)), -.95, .95)) * N / (2 * math.pi), z + o[:, 1]])
            def wr(u, v):
                az = SEAM + np.asarray(u) / N * 360; north = np.clip(np.cos(np.radians(az - 165)) * 1.1 - 0.25, 0, 1); v = np.asarray(v, float); w = 0.55 * np.clip(1 - v / 4.5, 0, 1) ** 1.3 + north * (0.30 + 0.35 * np.clip(1 - v / 12, 0, 1)); w += 0.20 * np.clip((v - s.zc + 1.5) / 1.5, 0, 1); w = .30 * np.clip(1 - v / 3.0, 0, 1) if P.FAR else w
                return np.clip(w * (0.65 + 0.6 * kit.noise(np.c_[np.cos(np.radians(az)) * r * .3, np.sin(np.radians(az)) * r * .3, v * .18], 5)), 0, .9)
            wf = wear or wr; inner = (lambda q: np.clip(q[:, 1] / np.maximum(np.hypot(q[:, 0], q[:, 1]), .1) * 1.8 + .35, 0, 1)) if s.court else None
            tn = P.wash(surf, 17 + int(s.r * 10), [zs[i + 1]] + [z + o[:, 1].min() for az, z, o in s.open if z0 < z < z1][:3], tone=s.tone, inner=inner, zones=s.zones, runs=(0, N, 5.5) if s.detail > 1 else None, **({} if s.detail > 1 else dict(amount=.30, size=17, foot=.7))); P.skin(p, surf, (0, N), (z0, z1), holes, step=step, cols=tn.cols, closed=True, wear=wf, tint=tn, wander=0.035, uv0=(0, i * 1.7))
            if s.detail > 1:
                c = P.clump(int(s.rng.integers(999)), 3.2, 0.12, 0.5)
                def rel(u, v):
                    az = SEAM + np.asarray(u) / N * 360; v = np.asarray(v, float); q = 0.22 * c(u, v) + 0.24 * np.clip(1 - v / 5, 0, 1) + 0.35 * np.clip((v - s.zc + 2.4) / 2.0, 0, 1)
                    for h in holes: x, z = (h.min(0) + h.max(0)) / 2; hw = (h.max(0) - h.min(0)) / 2; dx = np.maximum(np.abs(np.asarray(u) - x) - hw[0], 0); dz = np.maximum(np.abs(v - z) - hw[1], 0); q = np.maximum(q, 0.5 * np.clip(1.5 - np.hypot(dx, dz), 0, 1))
                    for a, w, c0, c1 in calm: q = np.where((np.abs((az - a + 180) % 360 - 180) < w) & (v > c0) & (v < c1), q * 0.25, q)
                    return q * relief
                av = P.patches(p, surf, (0, N), (max(z0, -4) + .3, z1 - .3), s.big + i, holes, closed=True, margin=.48, wear=wf, tint=tn, uv0=(0, 0)) if s.big is not None else None
                P.stones(p, surf, (0, N), (max(z0, -4), z1), rel, avoid=av, depth=(0.03, 0.09), holes=holes, margin=0.30, bevel=0.05, uv0=(0, i * 1.7), closed=True, wear=wf, tint=tn)
        for z, kind in bands: s.band(z * s.h if z < 1.5 else z, kind)

    def band(s, z, kind='plain', h=None):
        p = s.p; R = float(s.R(z)); sg = 36 if s.detail > 1 else 18; b = 0.05 if s.detail > 1 else 0.0; q = 0.5 if s.detail > 1 else 0.65
        if kind == 'carved':
            H = 1.0; s.frieze(R + (0.17 if P.FAR else 0.10), z, H, sg)
            for zz, k in ((z - 0.22, 1), (z + H - 0.03, 1.25)): R2 = float(s.R(zz)); P.ring(p, [(R2 - .1, zz), (R2 + .22 * k, zz + .04), (R2 + .30 * k, zz + .15), (R2 + .16, zz + .26), (R2 - .1, zz + .30)], seg=sg, bevel=b * .7)
        elif kind == 'broad' and P.FAR:      # one band that still reads as a band from 200 m
            H = 1.25; R1 = float(s.R(z + H)); P.ring(p, [(R - .1, z), (R + .22, z), (R + .30, z + .12), (R1 + .28, z + H - .42), (R1 + .52, z + H - .30), (R1 + .52, z + H), (R1 - .1, z + H + .34)], seg=24, bevel=.07)
        elif kind == 'broad':      # pale dressed stone with a drip lip: hides a value step of the wall
            R1 = float(s.R(z + .8)); P.ring(p, [(R - .1, z), (R + .13, z), (R + .19, z + .07), (R1 + .17, z + .60), (R1 + .36, z + .70), (R1 + .36, z + .84), (R1 + .2, z + .95), (R1 - .1, z + 1.0)], seg=sg, bevel=b * .8)
        else:
            P.ring(p, [(R - .15, z - q * .5), (R + .12, z - q * .5), (R + .30, z - q * .1), (R + .30, z + q * .22), (R + .10, z + q * .5), (R - .15, z + q * .62)], seg=sg, bevel=b)
            if kind == 'gold': P.ring(p, [(R + .06, z - q * .5 - .20), (R + .19, z - q * .5 - .13), (R + .19, z - q * .5 - .03), (R + .06, z - q * .5 + .03)], mat=GOLD, seg=sg, bevel=b * .4)
    def frieze(s, R, z, H=1.0, seg=44, R1=None):
        n = seg; a = np.linspace(0, 2 * math.pi, n + 1); rep = round(2 * math.pi * R / H); R1 = R if R1 is None else R1; Q = [0.0, .22, .5, .78, 1.0]; V = np.vstack([np.c_[np.cos(a) * (R + (R1 - R) * t), np.sin(a) * (R + (R1 - R) * t), np.full(n + 1, z + H * t)] for t in Q]); F, U = [], []; N = n + 1
        for j in range(4):
            for i in range(n): F.append((j * N + i, j * N + i + 1, j * N + N + i + 1, j * N + N + i)); U += [(rep * i / n, Q[j]), (rep * (i + 1) / n, Q[j]), (rep * (i + 1) / n, Q[j + 1]), (rep * i / n, Q[j + 1])]
        s.p.mesh(V, F, 'stone_frieze', U)

    # ---- the crown
    def crown(s, n=None, broken=None, missing=None, merl=1.7, roofed=True, frieze=True, band=IVORY):
        """Corbels, small arches, gallery, battlements. Merlons stand between z = h - 1.9 and h - 0.2; the roof sits above on a drum."""
        p, r, h, d = s.p, s.r, s.h, s.detail; rs = float(s.R(s.zc)); Rc = r * s.over; n = n or (int(np.clip(round(2 * math.pi * Rc / 2.6), 12 if not P.FAR else 10, 18 if not P.FAR else 14)) if d else 10); zt = s.zt; hc = zt - s.zc; out = Rc - rs; w = min(0.9, 2 * math.pi * rs / n * 0.42); sg = max(n * 2, 36) if d > 1 else 20
        for i in range(n): a = 360 / n * (i + .5); P.corbel(p, P.at((math.sin(math.radians(a)) * (rs - .05), -math.cos(math.radians(a)) * (rs - .05), zt), a), w * s.rng.uniform(.95, 1.05), out - .02, hc * s.rng.uniform(.94, 1.03), d)
        ch = 2 * Rc * math.sin(math.pi / n); wb = min(w * Rc / rs * .8, ch * .5); rise = min((ch - wb) * .62, hc * .62); top = 0.45
        for i in range(n if d else 0):      # little arches, bent to the round
            a = 360 / n * i; arc = kit.pointed_arch(ch - wb, rise, 4 if d > 1 else 2, .05); Q = np.vstack([[(ch / 2, top), (-ch / 2, top), (-ch / 2, -rise)], arc + [0, -rise], [(ch / 2, -rise)]]); Q = Q[np.r_[True, np.linalg.norm(np.diff(Q, axis=0), axis=1) > 1e-4]]
            P.plate(p, Q, thick=.42, bevel=.05 if d > 1 else 0, m=P.at((math.sin(math.radians(a)) * Rc, -math.cos(math.radians(a)) * Rc, zt), a), bow=lambda x, z: Rc - np.sqrt(np.maximum(Rc * Rc - x * x, 0)))
        if not d: P.ring(p, [(rs + out * .75, zt - .6), (Rc, zt - .1), (Rc, zt + top)], seg=sg, bevel=0)
        p.lathe([(rs - .3, zt + .1), (Rc - .3, zt + .1)], mat=TRIM, seg=sg, bevel=0, tint=(.8, .76, .86))     # soffit of the gallery
        z = zt + top; zp = h - 1.55 if d > 1 else h - .4 if not roofed else h - .9
        P.ring(p, [(Rc - .2, z - .06), (Rc + .16, z - .04), (Rc + .22, z + .10), (Rc + .04, z + .22), (Rc - .2, z + .22)], seg=sg, bevel=.04 if d > 1 else 0)
        P.ring(p, [(Rc - .02, z + .20), (Rc + .15, z + .22), (Rc + .17, z + .34), (Rc + .02, z + .40)], mat=GOLD, seg=sg, bevel=.02 if d > 1 else 0); z += .36
        if d > 1 and frieze and zp - z > .6: s.frieze(Rc + .02, z, zp - z, sg)
        else: P.ring(p, [(Rc + .01, z), (Rc + .01, zp)], mat=band, seg=sg, bevel=0); p.E[-1] = -np.ones(len(p.E[-1]))      # both edges lie in mouldings: no baked shade
        P.ring(p, [(Rc - .1, zp - .08), (Rc + .20, zp - .04), (Rc + .24, zp + .10), (Rc + .1, zp + .2), (Rc - .75, zp + .2), (Rc - .75, zp - 1.2)], seg=sg, bevel=.04 if d > 1 else 0); zp += .18; s.zp, s.Rc = zp, Rc
        k = max(8, int(round(2 * math.pi * Rc / (2.75 if d > 1 else 3.2)))); wm = 2 * math.pi * Rc / k * .60
        for i in range(k):
            a = 360 / k * (i + .3); q = P.at((math.sin(math.radians(a)) * (Rc - .28), -math.cos(math.radians(a)) * (Rc - .28), zp), a, roll=s.rng.uniform(-1, 1))
            if missing is not None and i in np.atleast_1d(missing): p.block((wm * .8, .6, .35), m=q, bevel=.08 if d > 1 else 0); continue
            P.merlon(p, q, wm * s.rng.uniform(.94, 1.04), .78, merl * s.rng.uniform(.96, 1.04), broken is not None and i in np.atleast_1d(broken), d)
        p.lathe([(Rc - .6, zp - .35), (r * .3, zp - .3)], mat='paving_ivory', seg=sg, bevel=0) if False else p.lathe([(Rc - .5, zp - .3), (0, zp - .25)], mat='paving_ivory', seg=sg, bevel=0); s.k = k
        return s

    # ---- roofs
    def roof(s, kind='witch', roof=20.0, bend=2.5, toward=(1, -.4), dormers=(), finial=1.0, ribs=0, scale=None, over=None, drum=True, wear=None):
        """Roof whose tip ends at h - 0.6 + roof. dormers = (azimuth, height fraction, width)."""
        d, r = s.detail, s.r; q = kit.Part('R', seed=int(s.rng.integers(9999))); ze = (s.zp + 1.95 if d > 1 else s.zp + 1.75) if drum else s.zp - .2; Hr = s.h - .6 + roof - ze; pr = np.array(ROOFS[kind]) * [r, Hr]; k = 1.0 if over is None else over / ROOFS[kind][0][0]; f = np.clip(1 - pr[:, 1] / (Hr * .3), 0, 1); pr[:, 0] *= 1 + (k - 1) * f
        prof = kit.smooth_path(np.c_[pr, np.zeros(len(pr))], 7)[:, :2]; prof[:, 0] = np.maximum(prof[:, 0], .06); Re = prof[0, 0]; sc = scale or (1.25 if d > 1 else 1.9 if d else 2.6); sg = 48 if d > 1 else 24; sides = 8 if kind == 'helm' else None; rad = lambda z: float(np.interp(z, prof[:, 1], prof[:, 0]))
        seg = (10, 44) if d > 1 else (6, 18); wf = wear or (lambda V: np.clip(.55 * (.25 + V[:, 1] / (r * 1.4)) * np.clip(1 - (V[:, 2] - ze) / Hr * 1.6, 0, 1), 0, .7))
        P.slates_round(q, prof, z0=ze, scale=sc, seg=seg, sides=sides, wear=wf, rows=(2, 3), lift=(.07, .15) if d > 1 else (.12, .2), ragged=.05, missing=.04 if d > 1 else .02)
        if kind == 'helm':                                                                                       # lantern storey and a second, smaller hat
            z1 = Hr * .34; Ra = r * .62; zb = ze + z1; hb = Hr * .20; q.lathe([(Ra * 1.5, zb - .3), (Ra * 1.5, zb + .2), (Ra * 1.1, zb + .5)], mat=TRIM, seg=8, bevel=.0); q.lathe([(Ra, zb), (Ra * .97, zb + hb)], mat=IVORY, seg=8, bevel=0)
            for i in range(8): P.window(q, P.at((math.sin(i * math.pi / 4) * Ra * .93, -math.cos(i * math.pi / 4) * Ra * .93, zb + .9), i * 45), Ra * .42, hb * .66, 'lancet', detail=0)
            t2 = np.array([(1.5, 0), (1.1, .12), (.72, .34), (.36, .62), (.08, 1.0)]) * [Ra, Hr * .46]; pf2 = kit.smooth_path(np.c_[t2, np.zeros(5)], 6)[:, :2]; P.slates_round(q, pf2, z0=zb + hb, scale=sc, seg=seg, sides=8, ragged=0, missing=0); q.lathe([(Ra * 1.1, zb + hb - .3), (Ra * 1.58, zb + hb - .12), (Ra * 1.58, zb + hb + .1), (Ra * 1.3, zb + hb + .16)], mat=GOLD, seg=8, bevel=0, r=(0, 0, 0))
            q.lathe([(r * .9, zb - .35), (r * .98, zb - .2), (r * .92, zb + .1)], mat=GOLD, seg=8, bevel=0)
        for i in range(ribs):
            a = (i + .5) / ribs * 2 * math.pi; z = np.linspace(0, Hr * .97, 12 if d < 2 else 20); x = np.array([rad(c) for c in z]) + .06; q.tube(np.c_[np.cos(a) * x, np.sin(a) * x, z + ze], np.linspace(.13, .06, len(z)) * (1 if d > 1 else 1.4), GOLD, seg=5 if d > 1 else 4)
        rg = [(Re - .22, ze - .20), (Re + .04, ze - .22), (Re + .20, ze - .06), (Re + .19, ze + .13), (Re + .06, ze + .14)]; q.lathe(rg, mat=GOLD, seg=8 if sides else sg, bevel=.035 if d > 1 else 0)
        rd = s.Rc - 1.5 if d > 1 else s.Rc - .9; rd = max(rd, r * .6)
        q.lathe([(rd - .1, ze - .1 + (Re - rd) * .26), (Re - .10, ze - .14)], mat='wood_beam', seg=8 if sides else sg, bevel=0, tint=WOODTINT)      # boarded underside of the eave
        if drum:
            q.lathe([(rd, s.zp - .4), (rd, ze + .6)], mat=IVORY, seg=sg, bevel=0, tint=(.86, .82, .90)); nb = max(8, s.k)
            for i in range(nb if d > 1 else 0):
                a = 360 / nb * i + 4; m = P.at((math.sin(math.radians(a)) * rd, -math.cos(math.radians(a)) * rd, 0), a); q.plank(P.pt(m, (0, .05, ze - 1.0)), P.pt(m, (0, -(Re - rd) * .82, ze - .12)), .24, .24, mat='wood_beam', bevel=.03, tint=WOODTINT)
        for az, fz, w in dormers:
            z = fz * Hr; R = rad(z); hd = w * 1.45; back = max(R - rad(z + hd * .62 + w * .9), .6) + .5; P.dormer(q, P.at((math.sin(math.radians(az)) * (R + .10), -math.cos(math.radians(az)) * (R + .10), ze + z + .15), az), w, hd, back=back, detail=min(d, 2))
        P.finial(q, P.at((0, 0, ze + Hr - .12)), finial * (.9 + .02 * r), crown=d > 0)
        t = np.asarray(toward, float); t /= np.linalg.norm(t); b = math.tan(math.radians(bend)) * Hr
        def bendf(v): f = np.clip((v[:, 2] - ze) / Hr, 0, 1.3); o = v.copy(); o[:, :2] += np.outer(b * f ** 2.4 - .35 * b * np.sin(np.clip(f, 0, 1) * math.pi) * f, t); return o
        q.deform(bendf); s.p.merge(q, vary=False); s.tip = ze + Hr; return s

    # ---- done
    def collider(s, name): 
        a = np.arange(8) * math.pi / 4 + math.pi / 8; L = [(s.foot, float(s.R(s.foot))), (s.h * .12, float(s.R(s.h * .1))), (s.h, s.r * 1.05)]; V = np.vstack([np.c_[np.cos(a) * R, np.sin(a) * R, np.full(8, z)] for z, R in L]); F = [tuple(range(8))[::-1], tuple(range(16, 24))] + [(k * 8 + i, k * 8 + (i + 1) % 8, k * 8 + 8 + (i + 1) % 8, k * 8 + 8 + i) for k in range(2) for i in range(8)]; s.p.collider_mesh(name, V, F)
    def place(s, part, cloth, pos, lean=0.0, toward=(1, -.4), wobble=0.05):
        if wobble: sd = int(s.rng.integers(1e6)); s.p.wobble(wobble, 6.0, sd); s.cloth.V and s.cloth.wobble(wobble, 6.0, sd)
        t = np.asarray(toward, float); t /= np.linalg.norm(t); k = math.tan(math.radians(lean))
        def f(v): o = np.asarray(v, float).copy(); o[:, :2] += np.outer(np.maximum(v[:, 2], 0) * k, t); return o
        for q, to in ((s.p, part), (s.cloth, cloth)):
            if q.V or q.sockets: q.deform(f); to.merge(q, kit.mat4(pos), vary=False)
        return s
