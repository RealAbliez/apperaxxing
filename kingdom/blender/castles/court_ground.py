"""Courtyard floor and fountain.   python blender/castles/court_ground.py -> castles/court_ground.glb"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from court_lib import *  # noqa: F403


def bez(a, b, c, d, n=24): t = np.linspace(0, 1, n)[:, None]; a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d)); return a * (1 - t) ** 3 + 3 * b * t * (1 - t) ** 2 + 3 * c * t * t * (1 - t) + d * t ** 3


FOOT = np.array([STAIR['x'], -(STAIR['z0'] + 0.35)], float)
MAIN = bez(DISC + [2.5, 1.5], DISC + [9, 5.5], FOOT + [-6.5, -8.5], FOOT + [-0.2, 0.0])
WESTPATH = bez(FOUNT + [-7.5, -1.0], FOUNT + [-12, -2.0], (-38, -39.5), (-42.6, -35.2))


EYE_ = np.array([LAY['cameras']['s_court']['pos'][0], -LAY['cameras']['s_court']['pos'][2]])      # the visitor on the terrace, for whom the emblem is drawn

def inlay(p, top=0.0):
    """Open crown with three points over half a sun, let into the dark field: every piece lies in one plane, 1 cm proud, with a dark groove round it. In plan it is
    drawn out along the line of sight from the terrace, so that from there it has its true shape."""
    away = DISC - EYE_; away /= np.linalg.norm(away); lay = np.eye(4); lay[:3, 0], lay[:3, 1], lay[:3, 2] = (away[1], -away[0], 0), (0, 0, -1), (*away, 0)
    def piece(q, t=(1, 1, 1)):
        q = P.ccw(np.array(q, float) - [0, 0.42]); lay[:3, 3] = (*DISC, top + 0.006); P.plate(p, P.offset(q, 0.07), thick=0.05, mat=PAVE, bevel=0.004, m=lay.copy(), tint=(0.10, 0.08, 0.14)); lay[:3, 3] = (*DISC, top + 0.014); P.plate(p, q, thick=0.06, mat=GOLD, bevel=0.016, m=lay.copy(), tint=t)
    side = np.array([(1.42, 0.50), (1.56, 1.10), (1.98, 2.50), (1.45, 1.92), (0.86, 1.36), (0.45, 2.02), (0.0, 3.05)]); piece(np.vstack([side, (side[:-1] * [-1, 1])[::-1]]))
    piece([(-1.40, 0.0), (1.40, 0.0), (1.42, 0.34), (-1.42, 0.34)]); oval = lambda x, y, r, n=14: P.circle(1, n) * [r, r * 1.6] + [x, y]
    for x, y in ((-2.06, 2.92), (2.06, 2.92), (0, 3.50)): piece(oval(x, y, 0.17))
    arc = lambda r, a, b, n=13: np.stack([np.cos(np.radians(np.linspace(a, b, n))) * r, np.sin(np.radians(np.linspace(a, b, n))) * r * 1.6 - 2.45], 1)
    piece(arc(0.72, 0, 180)); piece(np.vstack([arc(1.16, 0, 180, 17), arc(0.93, 0, 180, 17)[::-1]]))
    for a in (12, 34, 146, 168): piece([arc(1.36, a - 6, a - 6, 1)[0], arc(1.90, a, a, 1)[0], arc(1.36, a + 6, a + 6, 1)[0]])


def brushed(p):
    """Calm gold: every piece shows a small part of the painting, much enlarged and turned its own way, so that no fine strokes run through the crown."""
    g = kit.rng(5); turn = {}
    for i, (s, m) in enumerate(zip(p.fs, p.fm)):
        if m != GOLD: continue
        if s not in turn: a = g.uniform(0, 6.28); turn[s] = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]) * 0.42
        p.UV[i] = np.asarray(p.UV[i], float).reshape(-1, 2) @ turn[s].T


def paving(p):
    g = p.r; av = [(DISC, DISC_R), (FOUNT, PLACE_R)]
    apron = [(GATE + [-4.6, 0.1]), (GATE + [4.6, 0.1]), (GATE + [6.2, 4.4]), (GATE + [-5.4, 4.4])]
    ground(p, apron, -0.014); ground(p, circle(DISC, DISC_R - 0.1), -0.017, col=(0.36, 0.31, 0.33), wear=0.1); ground(p, circle(FOUNT, PLACE_R - 0.18, 48), -0.0125)
    C = kit.resample(MAIN, 1.0); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Q = np.stack([T[:, 1], -T[:, 0]], 1); W_ = lambda f: (6.6 + 0.8 * f + 5.4 * np.maximum(0, f - 0.72) ** 1.2 * 3) / 2 - 0.25; f_ = np.linspace(0, 1, len(C))[:, None]; earth(p, np.vstack([C + Q * W_(f_), (C - Q * W_(f_))[::-1]]))
    path(p, [GATE + [0, -0.02], GATE + [0.3, 6.0]], lambda f: 8.6 + 3.4 * f, avoid=av[:1])
    path(p, MAIN, lambda f: 6.6 + 0.8 * f + 5.4 * max(0, f - 0.72) ** 1.2 * 3, avoid=av, across=(0.95, 1.7), course=(0.8, 1.3), sunk=True, gone=0.055, ragged=0.24)
    a, b = DISC + [-0.6, 3.6], FOUNT + [0.6, -7.2]; earth(p, [a + [-2, 0], a + [2, 0], b + [2, 0], b + [-2, 0]]); path(p, [a, b], 4.4, avoid=av, sunk=True, gone=0.04); path(p, [GATE + [-4.0, 4.0], GATE + [-6.6, 2.0], GATE + [-8.6, -1.4]], 1.7, across=(0.9, 1.7), ragged=0.1, sunk=True)
    # stepping stones towards the wall stair: each lies alone in the grass
    S = kit.resample(WESTPATH, 0.98)
    for i, c in enumerate(S[:-1]):
        if np.linalg.norm(c - FOUNT) < PLACE_R + 0.75: continue
        d = S[i + 1] - c; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); r = g.uniform(0.46, 0.58); w = g.uniform(0.75, 1.1); a = np.sort(g.uniform(0, 1, 7) * 0.5 + np.arange(7)) * 2 * np.pi / 7.2; o = c + np.outer(np.cos(a) * r, d) + np.outer(np.sin(a) * w, n) + n * g.uniform(-0.15, 0.15); flag(p, o, float(lawn(c)[0]) + 0.018, slabtone(g, c), 0.0, var=0.004)
    # the disc in front of the gate: dark rim, gold line, pale rays, crown and sun
    dark, pale, honey = (0.52, 0.49, 0.62), (1, 1, 1), (0.98, 0.80, 0.50)
    ring(p, DISC, 4.42, DISC_R - 0.02, 26, 0.1, dark, 0.14); ring(p, DISC, 4.22, 4.42, 20, 0.3, honey, 0.10, gap=0.012, cutp=0.2, b=0.02)
    ring(p, DISC, 3.42, 4.22, 18, 0.0, pale, 0.06); ring(p, DISC, 3.27, 3.42, 16, 0.2, dark, 0.1, gap=0.010, cutp=0.2, b=0.02)
    #                                                                              the dark field is ground flat, so that the gold can lie in it
    ground(p, circle(DISC, 3.34, 40), -0.012, col=(0.15, 0.12, 0.19), wear=0.0)
    ring(p, DISC, 2.1, 3.27, 13, 0.12, (0.25, 0.225, 0.44), 0.14, tilt=(0, 0), cutp=0.3, flat=True); ring(p, DISC, 0.0, 2.1, 7, 0.4, (0.28, 0.25, 0.47), 0.14, tilt=(0, 0), cutp=0.3, flat=True)
    # round place: rings that get calmer outwards, the last one ragged
    r = 5.0; R_ = [5.0, 5.75, 6.55, 7.4, 8.05, PLACE_R + 0.05]
    for i, (a, b) in enumerate(zip(R_[:-1], R_[1:])): n = int(2 * math.pi * (a + b) / 2 / (1.0 + 0.1 * i)); ring(p, FOUNT, a, b, n, g.uniform(0, 1), dark if i == 3 else pale, 0.16 if i != 3 else 0.12, skip=(lambda c: g.random() < 0.05) if i == 4 else None)


def fountain(p, wat):
    """Eight-sided basin, a stem of three scalloped bowls, a gold crown."""
    g = p.r; m = kit.mat4((*FOUNT, 0)); r = HC['fountain']['radius']; oc = lambda R, z: np.c_[octagon(R), np.full(8, z)]; E = lambda *a: np.array(a)
    for i in range(8):                                                            # two steps of separate stones round the basin, walls, copings
        f = math.radians(i * 45 + 45); fm = m @ kit.mat4(r=(0, 0, i * 45 + 90 + 45)); w = lambda R: 2 * R * math.tan(math.pi / 8)
        for R0, R1, z in ((r - 0.15, r + 0.62, 0.17), (r - 0.25, r + 0.24, 0.32)):
            for s in (-1, 1): a = w(R1) / 2; b = w(R0) / 2; q = [(0.006 if s > 0 else -0.006, -R1), (s * a, -R1), (s * b, -R0), (0.006 if s > 0 else -0.006, -R0)]; prism(p, ccw(q), -0.15, z + g.uniform(-0.012, 0.012), TRIM if z > 0.2 else PAVE, 0.03, 0.05, m=fm, tint=tint(g), seg=1)
        a = w(r) / 2; q = r - 0.02; prism(p, [(-a * 0.99, -q), (a * 0.99, -q), (a * 0.88, -q + 0.5), (-a * 0.88, -q + 0.5)], 0.25, 1.02, IVORY, 0.03, 0.03, m=fm, tint=tint(g, 0.06), seg=1)
        h = P.lobes(0.20, 4, 4, x=0, z=0.62); P.plate(p, P.rect(2.72, 0.50, 0, 0.40), [h], thick=0.12, y=-q - 0.07, mat=TRIM, bevel=0.03, m=fm)
        P.plate(p, P.circle(0.115, 12, 0, 0.62), thick=0.10, y=-q - 0.05, mat=GOLD, bevel=0.03, m=fm)
        for s in (-1, 1): a1, a0 = w(r + 0.20) / 2 - 0.20, w(r - 0.62) / 2; q = [(0.005 * s, -r - 0.20), (s * a1, -r - 0.20), (s * a0, -r + 0.62), (0.005 * s, -r + 0.62)]; prism(p, ccw(q), 1.0, 1.24 + g.uniform(-0.01, 0.012), TRIM, 0.05, 0.07, bottom=True, m=fm, tint=tint(g, 0.06), seg=2, slope=(0, -0.03))
        cm = m @ kit.mat4(r=(0, 0, i * 45 + 22.5 + 90 + 45)); c = (r) / math.cos(math.pi / 8); sq = lambda W, y=c: [(-W, -y - W), (W, -y - W), (W, -y + W), (-W, -y + W)]
        prism(p, sq(0.27, c - 0.10), 0.05, 1.36, TRIM, 0.06, 0.05, m=cm, tint=tint(g, 0.05), seg=1); prism(p, sq(0.35, c - 0.10), 1.30, 1.50, TRIM, 0.06, 0.06, bottom=True, m=cm, seg=1); p.lathe([(0.15, 1.48), (0.15, 1.52)] + [(max(0.235 * math.cos(q), 0), 1.72 + 0.235 * math.sin(q)) for q in np.linspace(-1.0, math.pi / 2, 7)], at=(0, -c + 0.10, 0), mat=GOLD if i % 2 else TRIM, seg=14, bevel=0, m=cm)
    loft(p, [oc(r - 0.55, 1.05), oc(r - 0.55, 0.30), oc(r - 0.60, 0.24), oc(0.4, 0.22)], IVORY, None, m=m, tint=(0.72, 0.80, 0.80), wear=0.45, flip=False)
    def bowl(R, z, depth, lobes=12, foot=0.35):                                   # scalloped shell: outside, lip, inside
        n = lobes * (4 if R > 1 else 3); a = np.linspace(0, 2 * np.pi, n, endpoint=False); sc = np.abs(np.sin(a * lobes / 2)) ** 0.7; q = lambda rr, h, k: np.stack([np.cos(a) * rr * (1 + k * (sc - 0.6)), np.sin(a) * rr * (1 + k * (sc - 0.6)), np.full(n, h) + 0.05 * R * k * 3 * (sc - 0.6)], 1)
        rings = [q(foot, z - depth, 0), q(foot * 1.25, z - depth * 0.92, 0.02), q(R * 0.55, z - depth * 0.72, 0.09), q(R * 0.84, z - depth * 0.42, 0.12), q(R * 0.97, z - depth * 0.12, 0.10), q(R * 1.03, z - 0.02, 0.09), q(R * 1.02, z + 0.05, 0.09), q(R * 0.95, z + 0.04, 0.09), q(R * 0.88, z - depth * 0.12, 0.08), q(R * 0.6, z - depth * 0.42, 0.03), q(0.1, z - depth * 0.5, 0)]
        loft(p, rings, TRIM, [0, 0.4, 0, 0, 0.1, 0.8, 1.0, 0.7, 0, 0, 0], m=m, wear=lambda V: np.clip(0.35 + 0.5 * kit.noise(V * 1.4, 31), 0, 0.6) * (V[:, 2] < z - depth * 0.05))
        disc = q(R * 0.92, z - 0.035, 0.08); c = [(0, 0, z - 0.03)]; wat.mesh(np.vstack([disc, c]), [(i, (i + 1) % n, n) for i in range(n)], 'water', [(v[0], v[1]) for i in range(n) for v in (disc[i], disc[(i + 1) % n], c[0])], None, m=m)
    p.lathe([(1.30, 0.2), (1.30, 0.42), (1.12, 0.52), (1.18, 0.66), (0.86, 0.80), (0.66, 1.10), (0.60, 1.35)], mat=TRIM, seg=16, bevel=0.05, m=m); p.lathe([(0.60, 1.30), (0.76, 1.38), (0.76, 1.50), (0.60, 1.58)], mat=GOLD, seg=16, bevel=0.03, m=m)
    bowl(2.15, 2.42, 0.85, 14, 0.58); p.lathe([(0.52, 1.95), (0.56, 2.30), (0.62, 2.44), (0.44, 2.60), (0.34, 2.95), (0.44, 3.10)], mat=TRIM, seg=14, bevel=0.03, m=m); p.lathe([(0.40, 3.05), (0.50, 3.10), (0.50, 3.18), (0.38, 3.24)], mat=GOLD, seg=14, bevel=0.02, m=m)
    bowl(1.32, 3.72, 0.55, 12, 0.36); p.lathe([(0.32, 3.4), (0.36, 3.66), (0.40, 3.74), (0.28, 3.88), (0.21, 4.18), (0.28, 4.30)], mat=TRIM, seg=12, bevel=0.03, m=m)
    bowl(0.74, 4.68, 0.40, 10, 0.24); p.lathe([(0.20, 4.4), (0.22, 4.66), (0.26, 4.76), (0.15, 4.86), (0.12, 5.02), (0.19, 5.08)], mat=TRIM, seg=10, bevel=0.02, m=m)
    n = 24; a = np.linspace(0, 2 * np.pi, n, endpoint=False); up = np.array([0.0, 0.18, 0.50, 0.18])[np.arange(n) % 4]; rr = lambda q, h, k=1.0: np.stack([np.cos(a) * q, np.sin(a) * q, h + up * k * 0.55], 1)   # the crown: an open ring with six points
    loft(p, [rr(0.24, 5.04, 0), rr(0.31, 5.10, 0), rr(0.30, 5.20, 0), rr(0.35, 5.30), rr(0.31, 5.31), rr(0.25, 5.12, 0)], GOLD, [0.5, 1, 0.3, 1, 0.8, 0], m=m)
    for i in range(6): t = a[2 + 4 * i]; p.lathe([(0, 0), (0.05, 0.03), (0.055, 0.08), (0.03, 0.13), (0, 0.15)], at=(math.cos(t) * 0.35, math.sin(t) * 0.35, 5.56), mat=GOLD, seg=6, bevel=0, m=m)
    s = oc(r - 0.56, 0.93); k = 8; wat.mesh(np.vstack([s, [(0, 0, 0.93)]]), [(i, (i + 1) % k, k) for i in range(k)], 'water', [(v[0], v[1]) for i in range(k) for v in (s[i], s[(i + 1) % k], (0, 0))], None, m=m)
    for i in range(8): t = math.radians(45 * i + 10); p.socket(f'SKT_drip_fountain_{i}', P.pt(m, (math.cos(t) * 2.12, math.sin(t) * 2.12, 2.36)), fall=1.4)
    p.socket('SKT_mist_fountain_01', P.pt(m, (0, 0, 1.2))); p.socket('SKT_sound_waterfall_fountain', P.pt(m, (0, 0, 1.2)), radius=16.0); p.collider('COL_Fountain', (2 * r, 2 * r, 1.3), (*FOUNT, 0), (0, 0, 0))
    for i in range(6): t = math.radians(60 * i + 20); p.socket(f'SKT_plant_{["fern", "grass", "moss"][i % 3]}_f{i}', P.pt(m, (math.cos(t) * 5.0, math.sin(t) * 5.0, 0.02)), scale=0.8)


kit.reset(); a, b, c = kit.Part('CRT_Paving', 21), kit.Part('CRT_Fountain', 22), kit.Part('CRT_Water', 23)
paving(a); fountain(b, c); p0 = np.array([*DISC, 0])
_m = moss_up(0.16, 0, 3); finish_paint(a, lambda V, N, X: np.where(np.linalg.norm(V[:, :2] - DISC, axis=1) < 3.35, X * 0.0, _m(V, N, X)));      # the emblem is kept clean
finish_paint(b, moss_up(0.16, 0.02, 8, (1.0, 0.45))); gone = cull((a, b), reach=0.4, share=0.12); gold = kit.Part('t', 24); inlay(gold); brushed(gold); a.merge(gold, vary=False)      # after the cull: it would take the stones under the gold for hidden ones
for q in (a, b, c): print(q.name, q.tris); q.build()
kit.finish(rays=40, dist=4.0, occluders=[gone]); kit.save('blender/castles/court_ground.blend'); kit.export('castles/court_ground.glb')
