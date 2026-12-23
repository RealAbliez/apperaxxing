"""Great hall, second terrace and the towers behind the gate -> castles/sky_hall.glb, sky_keep.glb, sky_east.glb, sky_west.glb.
python skyline.py [hall|keep|east|west ...]      World = hero anchor: Blender x = X, y = -Z, z = Y - 300."""
import sys, time; sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/castles']
import towers as T, parts as P, kit, numpy as np, math
from parts import GOLD, TRIM, IVORY, at, mul, pt
P.FAR = True; AIR = np.array([[.90, .91, .97], [.70, .745, .865]])      # everything here stands 50 to 120 m behind the gate: a cooler, greyer ivory. First row in half-tone, second in full sun, where the bright end of the grade would swallow a small step
_solid = kit.Part.solid; SUN = np.array(P.LAYOUT['sun']['toSun'], float)[[0, 2, 1]] * [1, -1, 1]; SUN /= np.linalg.norm(SUN)
def air(p):
    """Colour of distance on all stone of a finished part, by the way each point faces the sun."""
    V = np.vstack(p.V); N = np.zeros_like(V); st = np.zeros(len(V), bool)
    for f, m in zip(p.F, p.fm):
        q = V[list(f)]; N[list(f)] += np.cross(q[1] - q[0], q[2] - q[0]) if len(f) == 3 else np.cross(q[2] - q[0], q[3] - q[1])
        if m.startswith('stone'): st[list(f)] = True
    k = np.clip((N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]) @ SUN * 1.9, 0, 1)[:, None]; c = np.where(st[:, None], AIR[0] * (1 - k) + AIR[1] * k, 1.0); n = np.cumsum([len(t) for t in p.T])[:-1]; p.T = [np.asarray(t) * a for t, a in zip(p.T, np.split(c, n))]
def solid(s, *a, **k): k['seg'] = 1; return _solid(s, *a, **k)
kit.Part.solid = solid
HC = P.LAYOUT['heroCastle']; TW = {t['id']: t for t in HC['towers']}
moss = lambda z0, h=4., k=.5: lambda u, v: np.clip(k * np.clip(1 - (np.asarray(v) - z0) / h, 0, 1) * (.7 + .7 * kit.noise(np.c_[np.asarray(u) * .3, np.asarray(v) * .2, np.zeros(len(v))], 4)), 0, .8)

def SC(p, a, b, *k, **q): return P.string_course(p, a, b, *k, step=5.5, **q)

def face(p, m, x, z, holes=(), y=0.0, step=(2.0, 2.2), relief=.0, wear=None, uv0=(0, 0)):
    """Flat wall in the frame m from x[0]..x[1], z[0]..z[1], set back by y."""
    M = np.asarray(m); sf = lambda u, v, d: (np.c_[np.asarray(u, float), y - np.asarray(d, float), np.asarray(v, float), np.ones(len(np.atleast_1d(u)))] @ M.T)[:, :3]
    tn = P.wash(sf, int(p.r.integers(99)), (z[1],), amount=.30, size=17, foot=.7); P.skin(p, sf, x, z, list(holes), step=step, wear=wear, wander=.05, uv0=uv0, tint=tn)
    if relief: c = P.clump(int(p.r.integers(999)), 3.5, .1, .5); P.stones(p, sf, x, z, lambda u, v: relief * .55 * c(u, v), depth=(.05, .14), holes=list(holes), margin=.4, bevel=.06, uv0=uv0, wear=wear, tint=tn)

def hall():
    kit.reset(); p = kit.Part('CAS_Hall', 71); c = kit.Part('CAS_Hall_Cloth', 72); h = HC['hall']; W, HT, DP = h['size']; hx, z0, hz = h['pos']; x0, x1 = hx - W / 2, hx + W / 2; yf, yb = -hz - DP / 2, -hz + DP / 2; ze = z0 + HT; po = HC['portal']; px, _, pz = po['pos']; F = at((px, -pz, z0), 0)
    BH = 40.8; w2 = 8.0
    # ---- west front of the hall: portal, gallery, rose in a deep arch, gable
    ho = [P.arch_order(p, F, po['width'], po['height'], orders=3, step=.55, depth=.55, size=.8, key=1.5, keyout=.25, gold=(0, 1), detail=2, thick_in=.8)]
    for s in (-1, 1):
        for i in range(4): a = .02 + 2.5 * i / 4; b = a + .61; q = sorted((s * a, s * b)); f = lambda x: 8 - 4.3 + P._arch_y(5.0, 4.3, x); P.plate(p, [(q[0], 0), (q[1], 0), (q[1], f(q[1]) - .02), (q[0], f(q[0]) - .02)], y=1.75, thick=.16, mat='door_royal', bevel=.03, m=F, uv=lambda t, q=q, i=i: np.stack([np.atleast_2d(t)[:, 1] * .8 + i * .37, .25 * (i % 4) + (np.atleast_2d(t)[:, 0] - q[0]) / .61 * .25], 1).squeeze())
        for z in (1.1, 3.6): p.block((2.1, .10, .24), at=(s * 1.25, 1.70, z), m=F, mat=GOLD, bevel=.03)
        p.tube(np.stack([s * .45 + .2 * np.sin(np.linspace(0, 6.283, 9)), np.full(9, 1.60), 2.6 + .2 * np.cos(np.linspace(0, 6.283, 9))], 1), .05, GOLD, seg=5, caps=False, m=F)
        q = mul(F, (s * 5.0, -.7, 0)); p.block((1.3, 1.3, 9.0), m=q, mat=TRIM, taper=(.92, .92), bevel=.09); P.pinnacle(p, mul(q, (0, 0, 8.9)), 1.1, 6.2, crockets=2); P.lantern_bracket(p, mul(q, (0, -.62, 5.2)), 1.0, 1.1, name=f'SKT_light_amber_{1 if s < 0 else 2:02d}', radius=11, intensity=1.4)
        P.banner(c, p, mul(F, (s * 6.95, -.05, 11.6)), 1.7, 7.6, nx=6, nz=14, out=.8, seed=5 + s)
    P.gable(p, mul(F, (0, -1.25, 8.3)), 8.6, 6.6, .9, crockets=5, finial_s=1.4, hole=[P.circle(1.0, 14, 0, 2.6)]); P.rose(p, mul(F, (0, -1.2, 10.9)), .95, 6, frame=.34, rim=True, detail=1); P.keystone(p, mul(F, (0, .0, 9.45)), 1.4, 1.9, .5) if False else None
    zg = 13.0; A, Hh = 12.4, 23.0; ho.append(P.shift(P.arch(A, Hh, 10.2, 9, .05), (0, zg))); C = P.arch_curve(A, Hh, 10.2, 11, .05, base=0); mR = mul(F, (0, 0, zg))
    P.wedges(p, C, .95, -.16, .6, mR, size=1.15, key=1.35, keyout=.2, bevel=.07); P.moulding(p, P._outer(P.arch_curve(A, Hh, 10.2, 11, .05, jambs=False), 1.05), m=mR, s=1.7, y=-.02); P.moulding(p, P._outer(C, -.16), [(x * .17, y * .17) for x, y in P.ROLL], GOLD, mR, y=.42, bevel=0); P.reveal(p, P.offset(P.arch(A, Hh, 10.2, 9, .05), .03), .3, 1.3, mR)
    zr = 24.6; hr = [P.shift(P.rose(p, mul(F, (0, 1.15, zr)), 5.35, 12, frame=.62, detail=2, tint=(2.4, 1.9, 1.2)), (0, zr))]
    for i in range(5): x = -4.6 + 2.3 * i; hr.append(P.shift(P.window(p, mul(F, (x, 1.15, zg + .9)), 1.35, 3.9, 'lancet', detail=1, sill=False), (x, zg + .9)))
    for s in (-1, 1): hr.append(P.shift(P.window(p, mul(F, (s * 1.5, 1.15, zr + 6.6)), .9, 2.3, 'lancet', detail=1, sill=False), (s * 1.5, zr + 6.6)))
    face(p, F, (-A / 2 - .1, A / 2 + .1), (zg - .1, zg + Hh), hr, y=1.15, step=(1.4, 1.4))
    a, b = pt(F, (-6.6, .0, zg)), pt(F, (6.6, .0, zg)); P.corbels(p, a, b, 9, out=1.15, h=1.1, w=.55, detail=1, top=.28); p.block((13.6, 1.5, .34), at=(0, -.45, zg - .08), m=F, mat=TRIM, bevel=.07); P.balustrade(p, pt(F, (-6.6, -.9, zg + .22)), pt(F, (6.6, -.9, zg + .22)), 1.15, .36, bay=2.2, detail=1)
    for i in range(6): x = -5.5 + 2.2 * i; ho.append(P.shift(P.window(p, mul(F, (x, 0, 37.4)), .85, 2.5, 'lancet', detail=1, sill=False), (x, 37.4)))
    face(p, F, (-w2, w2), (-1, BH), ho, step=(1.6, 1.6), relief=.28, wear=moss(0, 3, .4))
    SC(p, pt(F, (-w2, 0, 36.55)), pt(F, (w2, 0, 36.55)), .34, .5, gold=True); SC(p, pt(F, (-w2, 0, BH - .3)), pt(F, (w2, 0, BH - .3)), .5, .65, gold=True)
    ro = P.rose(p, mul(F, (0, 0, BH + 3.7)), 1.7, 8, frame=.5, detail=1); P.gable(p, mul(F, (0, 0, BH + .2)), 15.6, 11.6, 1.1, crockets=4, coping=.8, hole=[P.shift(ro, (0, 3.5))], finial_s=2.3); P.emblem(p, mul(F, (0, -.18, BH + 7.6)), 1.6, thick=.2)
    for s in (-1, 1): q = mul(F, (s * 8.35, .3, 0)); P.buttress(p, q, 2.3, 2.5, 36.5, stages=(.33, .62, .84), detail=2, shrink=.80, foot=1.0, wear=.3); P.pinnacle(p, mul(q, (0, -.8, 35.6)), 2.0, 14.5 if s < 0 else 13.0, crockets=3)
    for s in (-1, 1): a, b = ((w2, 0, 0), (w2, 7, 0)) if s > 0 else ((-w2, 7, 0), (-w2, 0, 0)); P.skin(p, P.flat(pt(F, a), pt(F, b)), (0, 7), (-1, BH + .2), step=(2.4, 2.4))
    P.gable_roof(p, mul(F, (0, .9, BH + .1)), 15.2, 17.5, 11.2, over=.6, scale=1.9)
    # ---- body
    S = at((0, yf, z0), 0); wins = [-15.4, -10.9, 11.0, 15.4, 19.7]; hs = []
    for i, x in enumerate(wins): hs.append(P.shift(P.window(p, mul(S, (x, 0, 8.5)), 2.5, 17.5, 'double', detail=1, rise=3.4, tint=(1.9, 1.5, .95)), (x, 8.5))); hs.append(P.shift(P.window(p, mul(S, (x, 0, 2.6)), 1.0, 3.0, 'lancet', detail=1), (x, 2.6))); P.moulding(p, P._outer(P.arch_curve(2.5, 17.5, 3.4, 6, jambs=False), .5), m=mul(S, (x, 0, 8.5)), s=1.5)
    for xa, xb in ((x0, -7.9), (7.9, x1)): face(p, S, (xa, xb), (-1, HT), [q for q in hs if xa < q[:, 0].mean() < xb], relief=.16, wear=moss(0, 4)); SC(p, pt(S, (xa, 0, 7.3)), pt(S, (xb, 0, 7.3)), .3, .45); SC(p, pt(S, (xa, 0, HT - 1.2)), pt(S, (xb, 0, HT - 1.2)), .5, .7, gold=True); P.corbels(p, pt(S, (xa, 0, HT + .3)), pt(S, (xb, 0, HT + .3)), int((xb - xa) / 1.9), out=.9, h=1.0, w=.6, detail=1); P.balustrade(p, pt(S, (xa, -.62, HT + .3)), pt(S, (xb, -.62, HT + .3)), 1.3, .4, bay=2.2, detail=0)
    for x in (-17.9, -13.15, 13.2, 17.55, 21.9): q = mul(S, (x, .1, 0)); P.buttress(p, q, 1.5, 2.3, HT - 3.5, stages=(.35, .7), detail=1, shrink=.72, wear=.4); P.pinnacle(p, mul(q, (0, -.95, HT - 4.4)), 1.15, 8.0 + (x % 1.7), crockets=0, detail=1)
    Wm = at((x0, -hz, z0), -90); hw = []
    for x, z, ww, hh in ((-5.6, 9, 2.5, 13.5), (0, 9, 2.9, 17.5), (5.6, 9, 2.5, 13.5)): hw.append(P.shift(P.window(p, mul(Wm, (x, 0, z)), ww, hh, 'double', detail=1, rise=3.4), (x, z))); P.moulding(p, P._outer(P.arch_curve(ww, hh, 3.4, 6, jambs=False), .5), m=mul(Wm, (x, 0, z)), s=1.5)
    face(p, Wm, (-DP / 2, DP / 2), (-1, HT), hw, relief=.2, wear=moss(0, 4)); SC(p, pt(Wm, (-DP / 2, 0, 7.3)), pt(Wm, (DP / 2, 0, 7.3)), .3, .45); SC(p, pt(Wm, (-DP / 2, 0, HT - .5)), pt(Wm, (DP / 2, 0, HT - .5)), .5, .7, gold=True)
    rw = P.rose(p, mul(Wm, (0, 0, HT + 5.2)), 2.1, 8, frame=.55, detail=1); P.gable(p, mul(Wm, (0, 0, HT + .1)), DP, h['roof'] + .4, 1.0, crockets=4, coping=.8, detail=1, hole=[P.shift(rw, (0, 5.1))], finial_s=1.9)
    for x in (-8.3, -2.8, 2.8, 8.3, 10.8): P.buttress(p, mul(Wm, (x, .1, 0)), 1.3, 1.9, HT - 6 if abs(x) < 10 else HT - 2, stages=(.4, .75), detail=1, wear=.3)
    Em = at((x1, -hz, z0), 90); face(p, Em, (-DP / 2, DP / 2), (-1, HT), relief=.0); P.gable(p, mul(Em, (0, 0, HT + .1)), DP, h['roof'] + .4, 1.0, crockets=0, coping=.8, detail=1, finial_s=1.6); SC(p, pt(Em, (-DP / 2, 0, HT - .5)), pt(Em, (DP / 2, 0, HT - .5)), .5, .7)
    Nm = at((hx, yb, z0), 180); face(p, Nm, (-W / 2, W / 2), (-1, HT), step=(3, 3)); SC(p, pt(Nm, (-W / 2, 0, HT - .5)), pt(Nm, (W / 2, 0, HT - .5)), .5, .7)
    P.gable_roof(p, mul(Wm, (0, 1.0, HT + .1)), DP - .4, W - 2, h['roof'], over=.9, scale=2.1, sag=.25)
    for x in (-14.2, 12.4, 17.6): P.dormer(p, at((x, yf + 2.6, ze + 3.4), 0), 2.0, 3.0, back=3.2, detail=1)
    # ---- second terrace: retaining wall and floor
    poly = np.array([(x, -z) for x, z in HC['terraces'][2]['poly']], float); zb, zt = HC['terraces'][1]['y'] - 1.0, z0; n = len(poly); ld = (-5.6, 9.6)
    for i in range(n):
        a, b = np.r_[poly[i], 0], np.r_[poly[(i + 1) % n], 0]; L = np.linalg.norm(b - a); az = math.degrees(math.atan2(*(b - a)[1::-1])); m = at(a, az); near = i in (0, 1, 6); hl = []
        if i == 0:
            for x in (4.2, 9.0, 13.8, 42.2, 47.0, 51.8): O = P.arch(2.9, 6.6, 2.7, 6); q = mul(m, (x, -.55, zb + 1.6)); hl.append(P.shift(O, (x, zb + 1.6))); P.wedges(p, P.arch_curve(2.9, 6.6, 2.7, 6), .5, -.12, .4, q, size=.8, bevel=.06); P.reveal(p, P.offset(O, .02), 0, .9, q); P.panel(p, P.offset(O, .05), .85, q)
        face(p, m, (0, L), (zb, zt - .1), hl, y=-.55 if i == 0 else -.5, relief=.16 if near else 0, step=(2.4, 2.4), wear=moss(zb, 5, .7)); up = lambda z, y=-.5: (pt(m, (0, y, z)), pt(m, (L, y, z)))
        SC(p, *up(zt - 1.5), .3, .45); SC(p, *up(zt - .35), .45, .5, gold=near)
        segs = [(0, L)] if i else [(0, ld[0] - poly[0][0]), (ld[1] - poly[0][0], L)]
        for s0, s1 in segs: P.balustrade(p, pt(m, (s0, -.55, zt)), pt(m, (s1, -.55, zt)), 1.2, .42, bay=2.4, detail=1 if i == 0 else 0, posts=i in (0, 1, 6)); p.collider(f'TerraceRail_{i}_{int(s0)}', (s1 - s0, .5, 1.3), pt(m, ((s0 + s1) / 2, -.55, zt)), (0, 0, az))
        for k in range(1, max(2, int(L / 9.6))): x = L * k / max(2, int(L / 9.6)); w = a + (b - a) * x / L; ld[0] - 1 < w[0] < ld[1] + 1 and i == 0 or P.buttress(p, mul(m, (x, -.5, zb)), 1.5, 1.5, zt - zb - 1.9, stages=(.55,), detail=1, foot=0, wear=.6)
        p.block((1.7, 1.7, zt - zb + 1.7), at=pt(m, (0, -.45, zb)), r=(0, 0, az), mat=IVORY, bevel=.1); p.block((2.0, 2.0, .35), at=pt(m, (0, -.45, zt + 1.6)), r=(0, 0, az), mat=TRIM, bevel=.08); p.lathe([(.55, 0), (.75, .5), (.5, .95), (0, 1.1)], at=pt(m, (0, -.45, zt + 1.95)), mat=GOLD if near else TRIM, seg=10, bevel=0)
    x = np.arange(-34, 40, 3.5); G = np.array([(a, b) for a in x for b in np.arange(-10, 50, 3.5)]); G = G[P.inside(G, poly) & (P.edge_dist(G, poly) > 1.2)]; B = P.dense(poly, 3.5); Q, Tn = P._cdt(np.vstack([G, B]), [list(range(len(G), len(G) + len(B)))]); Tn = Tn[P.inside(Q[Tn].mean(1), poly)]; e = Q[Tn]; ar = (e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 2, 0] - e[:, 0, 0]) * (e[:, 1, 1] - e[:, 0, 1]); Tn[ar < 0] = Tn[ar < 0][:, ::-1]; p.mesh(np.c_[Q, np.full(len(Q), zt)], Tn.tolist(), 'paving_ivory', Q[Tn].reshape(-1, 2), wear=np.clip(1 - P.edge_dist(Q, poly) / 4, 0, .5))
    p.collider_mesh('Terrace2', np.vstack([np.c_[poly, np.full(n, zb)], np.c_[poly, np.full(n, zt)]]), [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]); p.collider('Hall', (W, DP, HT + 8), (hx, -hz, z0)); p.collider('HallFront', (18, 6, BH), (px, -pz + 3, z0))
    sd = 7; p.wobble(.06, 8, sd); c.wobble(.06, 8, sd); done(p, c, 'castles/sky_hall.glb')

def done(p, c, file, **k):
    print(p.name, 'tris', sum(len(f) - 2 for f in p.F)); air(p); p.build(); c.build(); kit.finish(dist=7.0); kit.save('blender/' + file.replace('.glb', '.blend')); kit.export(file)

def crown_top(t, roof):
    """Eight flying ribs under a pinnacle; a gold sun hangs in the middle."""
    p, r = t.p, t.r; z0 = t.h - .6; k = roof * .62
    for i in range(8):
        a = (i + .5) / 8 * 2 * math.pi; c, s = math.cos(a), math.sin(a); R = np.array([1.17, 1.36, 1.40, 1.26, .98, .60, .10]) * r; Z = np.array([-.6, k * .14, k * .32, k * .55, k * .76, k * .92, k * 1.0]) + z0
        q = kit.smooth_path(np.c_[c * R, s * R, Z], 2); p.sweep([(-.62, -.5), (.62, -.5), (.62, .28), (.26, .62), (-.26, .62), (-.62, .28)], q, TRIM, bevel=.12, up=(c, s, 0), closed_profile=True, scale=np.linspace(1.15, .72, len(q)))
        n = np.array([c, s, 0]); g = kit.smooth_path(np.c_[c * (R + .72), s * (R + .72), Z + .1], 2); p.tube(g[:-2], .14, GOLD, seg=4, caps=False)
        for j in range(3, len(q) - 2, 2): T_ = q[j + 1] - q[j - 1]; T_ /= np.linalg.norm(T_); o = np.cross(T_, np.cross(n, T_)); f = q[j] + o * .75; p.tube([f - o * .3, f + o * .55 + T_ * .15, f + o * .95 + T_ * .75, f + o * .55 + T_ * 1.15], [.36, .30, .36, .16], TRIM, seg=5)
        q = at((c * r * 1.24, s * r * 1.24, z0 - .3), math.degrees(math.atan2(c, -s))); P.pinnacle(p, q, 1.6, r * 1.35, detail=1, crockets=0)
    p.lathe([(r * .30, z0 + k - 1.6), (r * .46, z0 + k - .4), (r * .46, z0 + k + .5), (r * .34, z0 + k + .9)], mat=TRIM, seg=12, bevel=.08); p.lathe([(r * .43, z0 + k + .5), (r * .50, z0 + k + .65), (r * .43, z0 + k + .95)], mat=GOLD, seg=12, bevel=.04)
    pr = kit.smooth_path(np.c_[np.array([(.47, 0), (.33, .16), (.21, .40), (.10, .72), (.035, 1.0)]) * [r, roof - k - 1.2], np.zeros(5)], 5)[:, :2]; P.slates_round(p, pr, z0=z0 + k + .8, scale=1.9, seg=(6, 16), lift=(.10, .16)); P.finial(p, at((0, 0, z0 + roof - .6)), 2.0)
    zs = z0 + roof * .30; q = at((0, 0, zs), 0); p.lathe([(0, -.42 * r), (.28 * r, -.30 * r), (.40 * r, 0), (.28 * r, .30 * r), (0, .42 * r)], at=(0, 0, zs), mat=GOLD, seg=14, bevel=.0); p.lathe([(0, -.2 * r), (.2 * r, 0), (0, .2 * r)], at=(0, 0, zs), mat='glow', seg=8, bevel=0, tint=(1, .8, .45)) if False else None
    for i in range(12): a = i / 12 * 2 * math.pi; u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); P.plate(p, [u * r * .38 - v * .45, u * r * (.74 if i % 2 else .60), u * r * .38 + v * .45], thick=.3, y=-.15, mat=GOLD, bevel=.06, m=q, back=True)
    p.tube([(0, 0, zs + .4 * r), (0, 0, z0 + k - .5)], .13, GOLD, seg=5, caps=False)

def garden_top(t, roof):
    p, r, h = t.p, t.r, t.h; R = r * 1.15; ze = t.zp + 3.4
    for i in range(12): a = 30 * i; P.plate(p, P.rect(.8, 3.4), thick=.7, bevel=.07, m=at((math.sin(math.radians(a)) * R, -math.cos(math.radians(a)) * R, t.zp), a), back=True) if i % 3 != 1 else None
    p.lathe([(r * 1.08, ze), (r * 1.26, ze + .1), (r * 1.30, ze + .55), (r * 1.10, ze + .7), (r * .95, ze + .6), (r * .95, ze)], mat=TRIM, seg=24, bevel=.05); p.lathe([(r * 1.28, ze + .2), (r * 1.35, ze + .32), (r * 1.29, ze + .48)], mat=GOLD, seg=24, bevel=0); p.lathe([(R, t.zp - .4), (0, t.zp - .3)], mat='turf', seg=16, bevel=0)
    for k, (x, y, q) in enumerate(((-.42, .12, 1.0), (.40, -.30, .8))): p.socket(f'SKT_plant_tree_{k + 1:02d}', (x * r, y * r, t.zp - .15), scale=q, height=round(r * 1.25 * q, 1))
    p.socket('SKT_plant_flower_01', (0, 0, t.zp))

def broken_top(t, roof):
    p, r, h = t.p, t.r, t.h
    for i in range(14):
        a = i / 14 * 360; k = 1.2 + 5.6 * max(0, math.sin(math.radians(a) * .5 + .4)) ** 3 + p.r.uniform(0, 1.3); w = 2 * math.pi * r / 14 + .02; q = at((math.sin(math.radians(a)) * r * .98, -math.cos(math.radians(a)) * r * .98, h - 2.2), a); k2 = k * p.r.uniform(.6, 1.0); y = .55; p.hexa(np.array([(-w / 2, -y, 0), (w / 2, -y, 0), (w / 2, y, 0), (-w / 2, y, 0), (-w / 2, -y, k + 2.2), (w / 2, -y, k2 + 2.2), (w / 2, y, k2 + 2.0), (-w / 2, y, k + 2.0)]), IVORY, bevel=.10, m=q, wear=.2)
    p.lathe([(r * .97, h - 1.9), (r * .5, h - 1.2), (0, h - 1.0)], mat='turf', seg=14, bevel=0); p.socket('SKT_plant_tree_01', (-.8, .2, h - 1.1), scale=1.1, height=round(r * 1.5, 1))

def tower(p, c, id, seed, wins, bands=((.2, 'plain'), (.62, 'gold')), relief=0, slots=6, az0=0, dormers=(), ribs=0, banners=(), bend=2.5, detail=1, scale=None):
    """One layout tower. wins = (az, height fraction, w, h, kind)."""
    D = TW[id]; r, h = D['r'], D['h']; t = T.Tower(r, h, seed, detail, foot=-1.5 if D['pos'][1] else -3.5)
    for az, f, w, hh, k in wins: t.window(az, f * h, w, hh, k)
    n = int((h * .84 - 5) / 6.2); t.slots([5 + 6.2 * i for i in range(n)], az0, w=.75, h=2.6)
    for az, f, w, hh in banners: t.banner(az, f * h, w, hh, nx=5, nz=10, out=.7)
    t.shaft(bands=bands); top = D['top']; q = top in ('crown', 'garden', 'broken')
    if top != 'broken': t.crown(roofed=not q, merl=1.5)
    if top == 'crown': crown_top(t, D['roof'])
    elif top == 'garden': garden_top(t, D['roof'])
    elif top == 'broken': broken_top(t, D['roof'])
    else: t.roof(top, D['roof'], bend=bend, toward=(math.cos(seed), math.sin(seed)), dormers=dormers, ribs=ribs, finial=1.3, scale=scale)
    t.collider(id); x, y, z = D['pos']; b = sum(len(f) - 2 for f in t.p.F); t.place(p, c, (x, -z, y), D['lean'], wobble=.07); print(' ', id, b); return t

def keep():
    kit.reset(); p = kit.Part('CAS_SkyKeep', 81); c = kit.Part('CAS_SkyKeep_Cloth', 82)
    tower(p, c, 'keepW', 3, ((-20, .80, 1.8, 5.2, 'double'), (-62, .62, 1.3, 4.4, 'lancet'), (18, .60, 1.3, 4.4, 'lancet'), (-40, .40, 1.8, 5.4, 'double'), (30, .82, 1.3, 4.0, 'lancet'), (-75, .82, 1.3, 4.0, 'lancet')), bands=((.17, 'plain'), (.54, 'carved'), (.76, 'gold')), dormers=((-25, .07, 2.1), (55, .08, 2.0), (-85, .12, 1.8)), banners=((-2, .76, 2.6, 11),))
    big = [(a, .74, 1.9, 9.0, 'double') for a in (-74, -37, 0, 37, 74)] + [(a, .50, 1.6, 6.0, 'double') for a in (-55, -15, 25)] + [(-35, .30, 1.6, 5.4, 'double'), (10, .30, 1.6, 5.4, 'double')]
    tower(p, c, 'crown', 5, big, bands=((.16, 'plain'), (.44, 'gold'), (.68, 'carved'), (.88, 'gold')), az0=20); tower(p, c, 'crownS', 8, ((-20, .86, .9, 3.4, 'lancet'), (30, .86, .9, 3.4, 'lancet')), bands=((.3, 'gold'), (.6, 'plain'), (.82, 'gold')), dormers=((-15, .05, 1.2),), ribs=0, bend=4)
    tower(p, c, 'north', 9, ((-20, .7, 1.4, 4.6, 'lancet'),), dormers=()); done(p, c, 'castles/sky_keep.glb')
def east():
    kit.reset(); p = kit.Part('CAS_SkyEast', 91); c = kit.Part('CAS_SkyEast_Cloth', 92)
    tower(p, c, 'se', 13, ((-28, .60, 1.5, 4.6, 'double'), (12, .34, 1.2, 3.8, 'lancet'), (-65, .36, 1.2, 3.8, 'lancet'), (-150, .5, 1.3, 4, 'lancet')), ribs=8, dormers=((-30, .10, 1.8),), bands=((.2, 'plain'), (.52, 'carved')), banners=((8, .80, 2.0, 7.5),), relief=1)
    tower(p, c, 'keepE', 14, ((-25, .66, 1.6, 5, 'double'), (20, .5, 1.2, 4, 'lancet'), (-70, .5, 1.2, 4, 'lancet')), bands=((.24, 'plain'), (.62, 'gold'))); tower(p, c, 'east', 15, ((-30, .6, 1.3, 4, 'lancet'),), bands=((.3, 'plain'), (.7, 'plain')))
    low_wall(p, (50, 53), (62, 0), 1); low_wall(p, (62, -12), (20, -62), 2); done(p, c, 'castles/sky_east.glb')
def west():
    kit.reset(); p = kit.Part('CAS_SkyWest', 95); c = kit.Part('CAS_SkyWest_Cloth', 96)
    tower(p, c, 'west', 17, ((-45, .52, 1.5, 4.6, 'double'), (-5, .34, 1.1, 3.6, 'lancet'), (-95, .4, 1.1, 3.6, 'lancet'), (140, .4, 1.2, 3.6, 'lancet')), ribs=8, dormers=((-40, .10, 1.7),), bands=((.24, 'plain'), (.76, 'gold')), banners=((-68, .80, 1.8, 6.2),))
    tower(p, c, 'chapel', 18, ((-30, .72, 1.2, 4.6, 'lancet'), (30, .72, 1.2, 4.6, 'lancet'), (-80, .72, 1.2, 4.6, 'lancet'), (0, .42, 1.2, 4.0, 'lancet')), bands=((.2, 'plain'), (.62, 'gold')), dormers=((-20, .05, 1.4), (70, .05, 1.4)), bend=3.5); low_wall(p, (-60, 3), (-32, -58), 3); done(p, c, 'castles/sky_west.glb')

def low_wall(p, A, B, seed):
    """Curtain wall on the far side of the island: outer face, battlements, buttresses. A to B with the outside on the right hand of a walker (z points south)."""
    a, b = np.array([A[0], -A[1], 0.]), np.array([B[0], -B[1], 0.]); mid = (a + b) / 2; d = (b - a) / np.linalg.norm(b - a); a, b = (a, b) if np.cross(d, [0, 0, 1]) @ mid > 0 else (b, a); L = np.linalg.norm(b - a); m = at((a + b) / 2, math.degrees(math.atan2((b - a)[1], (b - a)[0]))); h = 14.2
    face(p, m, (-L / 2, L / 2), (-3.5, h), y=-1.7, step=(3, 3), wear=moss(0, 4)); face(p, mul(m, (0, 0, 0), (0, 0, 180)), (-L / 2, L / 2), (-3.5, h), y=-1.7, step=(3, 3), wear=moss(0, 4)); up = lambda z, y=-1.7: (pt(m, (-L / 2, y, z)), pt(m, (L / 2, y, z)))
    SC(p, *up(12.2), .5, .6); P.merlons(p, *up(h, -1.5), w=1.6, gap=1.2, h=1.6, d=.7, wall=.9, detail=1, missing=(5,), broken=(6,), sill=False); p.block((L, 3.4, .3), at=(0, 0, h - .2), m=m, mat='paving_ivory', bevel=0); P.balustrade(p, *up(h, 1.5)[::-1], 1.0, .4, bay=3, detail=0, posts=False)
    n = int(L / 8.5)
    for i in range(1, n): P.buttress(p, mul(m, (-L / 2 + L * i / n, -1.7, 0)), 1.6, 1.7, 10.8, stages=(.5,), detail=1, foot=3.4, wear=.5)
    p.collider(f'LowWall_{seed}', (L, 3.6, 15), (a + b) / 2 - [0, 0, .5], (0, 0, math.degrees(math.atan2(d[1], d[0]))))

if __name__ == '__main__':
    for k in sys.argv[1:] or ['hall', 'keep', 'east', 'west']: t0 = time.time(); globals()[k](); print(k, round(time.time() - t0, 1), 's')
