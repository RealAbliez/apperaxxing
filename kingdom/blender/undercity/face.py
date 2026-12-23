"""W1, the Face: head of an old-kingdom statue, sunk to the chin. Its open mouth is a front door, a shack sits on its brow like a hat."""
from parts import *
import sculpt, props as pr, houses as H

TILT = mat4((0, 0, 0), (-11, 0, 0))
def T(q): q = np.asarray(q, float); return TILT[:3, :3] @ q + TILT[:3, 3]

def head(p, tris=17000, voxel=0.055):
    s = sculpt.Sculpt((-3.9, -4.4, -1.6), (3.9, 4.2, 8.4), voxel); S = lambda *pts: [[(x * k, y, z) for x, y, z in pts] for k in (-1, 1)]
    s.ellipsoid((0, 0.55, 4.6), (2.72, 3.15, 3.55)); s.ellipsoid((0, -0.75, 1.5), (2.16, 1.95, 2.9), k=0.9); s.slab((0, -1.35, -0.2), (3.0, 2.6, 2.4), taper=1.15, round=0.8, k=0.7)
    s.ellipsoid((0, -1.45, 5.9), (2.0, 1.45, 1.3), k=0.8)                                                   # forehead
    for k in (-1, 1): s.ellipsoid((k * 1.42, -1.72, 3.18), (0.92, 0.86, 0.82), r=(0, k * 20, 0), k=0.55); s.ellipsoid((k * 1.25, -2.0, 1.55), (0.7, 0.8, 1.15), r=(0, -k * 12, 0), k=0.6)
    for k in (-1, 1): s.ellipsoid((k * 1.18, -3.02, 4.52), (0.92, 0.56, 0.46), r=(0, k * 6, 0), op='cut', k=0.45)   # shallow sockets, melted into brow and cheek
    for a in S((0.26, -2.98, 4.86), (0.62, -3.00, 5.20), (1.30, -2.78, 5.34), (2.02, -2.10, 5.02)): s.limb(a, [0.22, 0.24, 0.22, 0.12], k=0.30)   # brows, one line with the bridge of the nose
    for k in (-1, 1): s.ellipsoid((k * 1.20, -1.98, 4.52), (0.80, 0.68, 0.40), r=(0, k * 6, 0), k=0.10)          # closed lids: wide and calm
    for a in S((0.46, -2.60, 4.38), (0.80, -2.74, 4.21), (1.22, -2.74, 4.15), (1.64, -2.52, 4.22), (1.98, -2.16, 4.44)): s.limb(a, [0.04, 0.07, 0.085, 0.07, 0.03], op='cut', k=0.02)
    for a in S((0.50, -2.66, 4.30), (0.82, -2.79, 4.11), (1.22, -2.78, 4.05), (1.62, -2.56, 4.12)): s.limb(a, [0.04, 0.085, 0.09, 0.04], k=0.08)        # lashes, one fat stroke
    for a in S((0.48, -2.74, 4.76), (0.85, -2.80, 4.91), (1.35, -2.66, 4.94), (1.90, -2.18, 4.74)): s.limb(a, [0.03, 0.055, 0.055, 0.02], op='cut', k=0.06)  # fold above the lid
    s.limb([(0, -2.80, 5.20), (0.02, -3.12, 4.45), (0.03, -3.46, 3.65), (0.0, -3.52, 3.26)], [0.29, 0.27, 0.33, 0.30], k=0.28, squash=((1, 0, 0), 0.86))   # nose
    for k in (-1, 1): s.ellipsoid((k * 0.31, -3.06, 3.17), (0.22, 0.38, 0.20), k=0.24); s.ellipsoid((k * 0.21, -3.34, 2.90), (0.10, 0.20, 0.13), op='cut', k=0.05); s.limb([(k * 0.50, -2.86, 3.22), (k * 0.86, -2.72, 2.74), (k * 1.08, -2.50, 2.30)], [0.03, 0.08, 0.04], op='cut', k=0.22)
    s.slab((0.26, -4.06, 3.42), (1.6, 0.9, 1.5), r=(24, 10, 18), op='cut', k=0.03)                            # tip knocked off
    s.limb([(0, -2.98, 2.88), (0, -2.92, 2.62)], [0.14, 0.10], op='cut', k=0.1)
    # mouth: lips first, then the doorway through them
    ring_ = [(-1.02, -2.42, 1.42), (-0.86, -2.70, 2.02), (-0.36, -2.98, 2.46), (0.0, -3.00, 2.38), (0.36, -2.98, 2.46), (0.86, -2.70, 2.02), (1.02, -2.42, 1.42), (0.92, -2.55, 0.55), (0.5, -2.86, 0.06), (0, -2.96, -0.02), (-0.5, -2.86, 0.06), (-0.92, -2.55, 0.55), (-1.02, -2.42, 1.42)]
    s.limb(ring_, [0.12, 0.15, 0.22, 0.18, 0.22, 0.15, 0.12, 0.18, 0.27, 0.30, 0.27, 0.18, 0.12], steps=5, k=0.20)
    s.slab((0, -1.6, 1.2), (1.50, 4.6, 2.05), round=0.55, taper=0.82, op='cut', k=0.06); s.ellipsoid((0, -0.7, 1.1), (1.5, 1.5, 1.55), op='cut', k=0.1); s.slab((0, -2.0, 0.42), (1.35, 3.0, 0.9), op='cut', k=0.04)
    # ears, band and hair
    for k in (-1, 1): s.ellipsoid((k * 2.70, 0.35, 4.15), (0.30, 0.62, 0.98), r=(-10, 0, k * 14), k=0.12); s.ellipsoid((k * 2.98, 0.22, 4.25), (0.17, 0.34, 0.62), r=(-10, 0, k * 14), op='cut', k=0.06); s.ellipsoid((k * 2.86, 0.0, 3.05), (0.24, 0.24, 0.42), k=0.05)
    hx = lambda a, z, f=1.0: (math.sin(a) * 2.72 * f, 0.45 - math.cos(a) * 3.12 * f, z)
    s.tube([hx(a, 6.42 - 0.35 * abs(math.sin(a)), 0.94) for a in np.radians(np.linspace(-125, 125, 25))], 0.30, k=0.05, squash=((0, 0, 1), 0.95)); s.tube([hx(a, 6.78 - 0.35 * abs(math.sin(a)), 0.92) for a in np.radians(np.linspace(-125, 125, 25))], 0.12, op='cut', k=0.05); s.tube([hx(a, 6.12 - 0.35 * abs(math.sin(a)), 0.99) for a in np.radians(np.linspace(-125, 125, 25))], 0.10, op='cut', k=0.05)
    for k in (-1, 1):
        for i in range(5): y = -0.9 + i * 0.75; s.limb([(k * (2.05 + 0.10 * i), y - 0.25, 6.2), (k * (2.70 + 0.02 * i), y + 0.15, 5.3), (k * (2.62), y + 0.75, 4.2 - 0.25 * i), (k * 2.3, y + 1.1, 2.6)], [0.26, 0.36, 0.38, 0.3], k=0.06) if i > 1 or True and i > 0 else None
        s.limb([(k * 2.55, 1.10, 3.9), (k * 2.78, 0.98, 2.4), (k * 2.92, 0.72, 0.8), (k * 3.0, 0.42, -1.0)], [0.26, 0.34, 0.36, 0.33], k=0.1)
        for i in range(13): z = 3.7 - i * 0.375; g = i / 12; s.limb([(k * (2.62 + 0.36 * g) + 0.33 * (-1) ** i, 0.86 - 0.62 * g ** 1.4, z + 0.17), (k * (2.66 + 0.36 * g) + 0.10 * (-1) ** i, 0.72 - 0.62 * g ** 1.4, z), (k * (2.66 + 0.36 * g) - 0.22 * (-1) ** i, 0.80 - 0.62 * g ** 1.4, z - 0.26)], [0.20, 0.29, 0.16], k=0.025)         # braid behind the ear, down to the ground
    # damage: broken cheek on the street side, chipped jaw, one long crack
    s.plane((-0.86, -0.36, -0.36), 0, at=(-2.02, -1.72, 2.55), k=0.02) if False else None
    n = unit((-0.86, -0.50, -0.02)); base = np.degrees(math.atan2(n[1], n[0]))                                  # cheek: plates of plaster fell off, deep, angular, down to the rough core
    for (y, z, w, h, d, t) in ((-1.15, 2.25, 1.55, 1.25, 0.24, 12), (-0.90, 1.35, 1.15, 1.45, 0.20, -24), (-1.35, 1.85, 0.75, 0.85, 0.34, 38), (-0.45, 2.75, 0.8, 0.7, 0.16, 44), (-1.20, 0.55, 0.7, 0.9, 0.18, 6)):
        q = np.array([-2.30, y, z]); q = q + n * (1.0 - d); s.slab(q, (2.0, w, h), r=(t, 0, base), op='cut', k=0.015)
    s.slab((2.25, -2.3, 0.35), (1.1, 1.2, 1.3), r=(20, -30, -35), op='cut', k=0.02)
    s.tube([(-0.62, -2.95, 6.30), (-0.78, -3.02, 5.72), (-1.05, -2.96, 5.35), (-0.98, -2.95, 4.85), (-1.42, -2.86, 4.35), (-1.36, -2.76, 3.80), (-1.72, -2.52, 3.20), (-1.82, -2.40, 2.85)], [0.03, 0.05, 0.075, 0.05, 0.05, 0.075, 0.08, 0.09], op='cut', k=0.02); s.tube([(-1.36, -2.76, 3.80), (-1.05, -2.92, 3.45), (-1.0, -2.82, 3.05)], [0.05, 0.04, 0.02], op='cut', k=0.02); s.tube([(1.2, -2.7, 5.4), (1.5, -2.5, 5.9), (1.42, -2.4, 6.3)], [0.03, 0.05, 0.04], op='cut', k=0.02)
    s.displace(lambda P: 0.045 * sculpt.swell(P, 1.5, 3) + 0.02 * sculpt.swell(P, 0.5, 5), 0.07)
    damp = lambda P, N, cav: np.clip(0.75 * cav + 0.75 * np.clip(1 - (P[:, 2] + 0.2) / 1.6, 0, 1) + 0.35 * np.clip(N[:, 2] - 0.55, 0, 1), 0, 0.85)
    foc = lambda P: np.clip(1.3 - np.linalg.norm((P - (0, -3, 3.2)) / (2.3, 1.6, 3.4), axis=1), 0, 1)
    s.add_to(p, 'bone_plaster', tris=tris, edge=0.055, angle=30, ridge=0.30, wear=damp, focus=foc, m=TILT, tint=(0.66, 0.74, 0.80)); return p

def W1():
    p = kit.Part('UND_Face_W1', 171); r = p.r; head(p)
    # the door in the mouth: frame, open leaf, light behind the teeth
    # the lit room: lighter at the lamp, deep amber at the floor, with the things of the house standing dark before it
    V, F, U, C = [], [], [], []; zs = (-0.2, 0.5, 1.1, 1.7, 2.6); cs = ('#B8480F', '#E86F1C', '#FF9A3C', '#FFC274', '#FFB057')
    for z, c in zip(zs, cs): V += [T((-1.3, -0.52 + 0.06 * z, z)), T((1.3, -0.52 + 0.06 * z, z))]; U += [(0.37, 0.30 + 0.06 * z), (0.63, 0.30 + 0.06 * z)]; C += [pane(c, 0.95)] * 2
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)]; p.mesh(np.array(V), F, 'glass_window', [U[i] for f in F for i in f], vtint=np.array(C))
    ink = (0.55, 0.30, 0.20); box(p, (1.2, 0.2, 0.05), T((-0.1, -0.68, 1.08)), (-11, 0, 0), mat='wood_plank', tint=ink)
    for x, h, R in ((-0.55, 0.22, 0.07), (-0.38, 0.15, 0.08), (-0.17, 0.27, 0.05), (0.02, 0.17, 0.075), (0.22, 0.24, 0.06)): turn(p, [(R * 0.9, 0), (R, h * 0.5), (R * 0.5, h * 0.8), (R * 0.55, h, 1), (0, h)], 'metal_dark', 8, at=T((x, -0.70, 1.13)), tint=(0.7, 0.4, 0.3))
    pr.hanging(p, (T((-0.72, -0.8, 1.9)), T((-0.36, -0.8, 1.9))), 0.36, 0.75, '#7A3A34', 0.0, 3, 4); p.tube([T((0.12, -0.8, 2.2)), T((0.12, -0.8, 1.72))], 0.012, 'metal_dark', seg=4); turn(p, [(0.0, 0.0), (0.09, 0.0), (0.12, 0.02, 1), (0.03, 0.13), (0, 0.14)], 'metal_dark', 9, at=T((0.12, -0.8, 1.60)), tint=(0.8, 0.5, 0.4), cap=False)
    for i in range(6): x = -0.55 + i * 0.22; w = 0.20; box(p, (w, 0.22, 0.30 + r.uniform(-0.05, 0.05)), T((x, -2.62 + 0.16 * abs(x) ** 2, 1.90 - 0.12 * abs(x))), (-11 + r.uniform(-4, 4), r.uniform(-5, 5), 0), mat='bone_plaster', c=0.035, taper=(1.05, 1.0), tint=(0.9, 0.88, 0.8)) if i != 3 else None
    door(p, mat4((0.0, -1.95, 0.12), (0, 0, 3)), 0.92, 1.72, tint=(0.80, 0.52, 0.40), frame_tint=OLD, frame=0.15, ajar=-66, hatch=AMBER, step=False, side=1, dark=False)
    quad(p, [T((-1.2, -1.7, 0.02)), T((1.2, -1.7, 0.02)), T((1.2, -0.5, 0.02)), T((-1.2, -0.5, 0.02))], [(0, 0), (2.4, 0), (2.4, 1.2), (0, 1.2)], 'wood_plank', tint=(1.0, 0.7, 0.45)); H.pr.coil(p, T((0.55, -0.8, 0.05)), 0.16, 3); box(p, (0.5, 0.35, 0.42), T((-0.62, -0.95, 0.03)), mat='wood_plank', tint=(0.6, 0.4, 0.3)); turn(p, [(0.10, 0), (0.12, 0.2), (0.06, 0.28), (0.07, 0.34, 1), (0, 0.34)], 'metal_dark', 8, at=T((-0.6, -0.95, 0.46)))
    # two steps and a landing on the lower lip
    for i, (y, z, w) in enumerate(((-3.0, -0.02, 1.35), (-3.45, -0.20, 1.6), (-3.92, -0.38, 1.9))): box(p, (w, 0.62, 0.30), (0.02 * i, y, z - 0.10), (0, r.uniform(-1.5, 1.5), r.uniform(-4, 4)), mat='stone_ruin', c=0.04, tint=(0.8, 0.84, 0.88), single=None) if False else p.block((w, 0.62, 0.30), at=(0.04 * i, y, z - 0.10), r=(0, r.uniform(-1.5, 1.5), r.uniform(-4, 4)), mat='stone_ruin', bevel=0.045, tint=(0.8, 0.84, 0.88))
    pr.lantern(p, (1.18, -3.28, 2.02), 'amber', 'cage', light=(7.0, 0.7), hang=0.22, s=1.05); p.tube([T((1.05, -2.35, 2.75)), T((1.12, -2.9, 2.95)), (1.18, -3.28, 2.68)], 0.028, 'metal_dark', seg=6)
    pr.sock(p, 'light_window', (-0.1, -2.5, 1.1), radius=4.5, intensity=0.6)
    for x, k in ((-0.98, 0), (-0.72, 1), (0.86, 2)): pr.tin_plant(p, T((x, -2.92 + 0.35 * abs(x), 0.36)), k)
    # the hat: a shack on the brow, tilted a little the other way
    q = H.house(4.7, 3.7, [dict(h=2.35, f=('v', dict(opens=[H.win(0.9, 0.7, 0.95, 0.95, AMBER, [(-1, 165), (1, 150)], paint=H.TEAL)], tint=(0.52, 0.58, 0.62), odd=[(WARM_, 0.2), (H.BLUE, 0.1)])), r=('v', dict(tint=(0.46, 0.52, 0.6))), l=('v', dict(tint=(0.50, 0.56, 0.62), opens=[H.win(0.2, 0.75, 0.7, 0.8, AMBER, [(1, 160)], grid=(2, 3))])), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), grow=(0.12, 0.10, 0.14, 0.05), braces={'f': [((0.3, 0.25), (1.6, 2.0))]})], 'hat', 18, lambda p, S: gable(p, S, 1.75, 'x', (0.6, 0.5), 0.16, skin='shingles', tint=H.ROOF, wall_tint=(0.5, 0.56, 0.62), tip=0.2), plinth=0, collide=False)
    q.wobble(0.05, 3.0); M = mat4((0.15, -1.55, 6.35), (0, 3.5, 8)); p.merge(q, M, vary=False)
    for x in (-2.1, -0.7, 0.9, 2.1): beam(p, [(x, -2.55, 6.35 - 0.02 * x), (x, 2.3, 6.30)], 0.22, 0.24, tint=OLD, ends=(1, 1))
    beam(p, [(-2.6, -2.25, 6.16), (2.6, -2.2, 6.05)], 0.22, 0.22, tint=OLD, ends=(1, 1))
    for x, a in ((-2.0, -2.62), (2.0, -2.35)): knee(p, (x * 1.12, -1.75, 5.05), (x, -2.35, 6.1), w=0.16)
    pipe(p, [(-2.55, 1.6, 3.2), (-3.05, 1.2, 4.6), (-3.05, 0.9, 7.0), (-2.75, 0.8, 9.6)], 0.15, 'metal_rust', 10, tint=(0.62, 0.62, 0.66)); pr.cowl(p, (-2.75, 0.8, 9.6), 0.34)
    pr.sock(p, 'smoke_stove', (-2.75, 0.8, 10.05)); pr.sock(p, 'sound_creak', (0, -2, 7)); pr.sock(p, 'ivy_stop', T((0.2, -3.0, 3.9)), radius=3.4); pr.sock(p, 'ivy_stop', (0, -3.2, 1.2), radius=2.4); pr.sock(p, 'drip_brow', T((0.6, -3.3, 5.0))); pr.sock(p, 'plant_fern', T((-2.3, -1.9, 0.5)), r=(0, 0, -40)); pr.sock(p, 'plant_moss', T((-2.0, -2.2, 2.9)))
    p.collider('Face', (5.4, 5.2, 7.5), (0, 0.45, -0.5)); p.collider('Hat', (5.0, 4.2, 4.0), (0.15, 0.3, 6.4)); return p
WARM_ = (0.80, 0.74, 0.68)
