"""E4, the alchemy shop: closes the view. Everything green in the alley comes from here."""
from parts import *
import houses as H, props as pr
CU = (0.85, 0.80, 0.70)

def flask(p, at, R=0.1, h=0.3, col='#8CFF7A', kind=0, glow=0.5):
    """Bottle: 0 round flask, 1 straight, 2 squat jar. Glass is painted as light."""
    t = pane(col, 0.62 + glow)
    if kind == 0: turn(p, [(0.0, 0.0), (R * 0.75, 0.02), (R, R * 0.9), (R * 0.7, R * 1.7), (R * 0.26, R * 2.0), (R * 0.24, h)], 'glass_window', 8, at=at, calm=pr.PANE, tint=t, cap=False)
    elif kind == 1: turn(p, [(0.0, 0.0), (R * 0.8, 0.0), (R * 0.82, h * 0.62), (R * 0.35, h * 0.76), (R * 0.33, h)], 'glass_window', 7, at=at, calm=pr.PANE, tint=t, cap=False)
    else: turn(p, [(0.0, 0.0), (R * 0.95, 0.01), (R * 1.05, h * 0.5), (R * 0.9, h * 0.86), (R * 0.7, h * 0.92)], 'glass_window', 8, at=at, calm=pr.PANE, tint=t, cap=False)
    x, y, z = at; c = {0: 0.3, 1: 0.4, 2: 0.8}[kind] * R; turn(p, [(c, h - 0.02), (c * 1.15, h, 1), (c * 1.05, h + 0.05), (0, h + 0.055)], 'wood_plank', 7, at=at, tint=(0.8, 0.7, 0.6), cap=False); return p

def column(p, at, R=0.34, z1=5.6, col=GREEN, deep='#4BE07A'):
    """Glass column in iron hoops, liquid glowing inside, brass cap."""
    x, y, z = at; h = z1 - z; n = max(3, int(h / 1.1))
    turn(p, [(R * 0.86, 0.12), (R * 0.90, h * 0.3), (R * 0.88, h * 0.7), (R * 0.84, h - 0.15)], 'glass_window', 12, at=at, calm=pr.PANE, tint=pane(deep, 1.0), cap=False); turn(p, [(R * 0.30, 0.1), (R * 0.32, h - 0.1)], 'glow', 6, at=(x, y - R * 0.62, z), tint=light(col, 0.62), cap=False)
    for i in range(n + 1): ring(p, (x, y, z + 0.12 + (h - 0.24) * i / n), (0, 0, 1), R * 0.92, 0.10, 0.06, 'metal_dark', 12)
    for i in range(4): a = math.radians(45 + 90 * i); p.tube([(x + math.cos(a) * R * 1.02, y + math.sin(a) * R * 1.02, z), (x + math.cos(a) * R * 1.02, y + math.sin(a) * R * 1.02, z + h)], 0.026, 'metal_dark', seg=5)
    turn(p, [(R * 1.35, -0.16), (R * 1.35, -0.02, 1), (R * 1.0, 0.14)], 'copper_green', 12, at=at, tint=CU); turn(p, [(R * 1.05, h - 0.12), (R * 1.25, h, 1), (R * 0.95, h + 0.2), (R * 0.35, h + 0.5), (R * 0.3, h + 0.62, 1)], 'copper_green', 12, at=at, tint=CU); return p

def still(p, at, R=0.95):
    """Copper still: belly, swan neck, coil."""
    x, y, z = at; turn(p, [(R * 0.72, 0.0), (R * 0.80, 0.08, 1), (R, 0.55), (R * 0.97, 0.95), (R * 1.03, 1.0, 1), (R * 1.03, 1.08, 1), (R * 0.93, 1.12), (R * 0.72, 1.5), (R * 0.34, 1.8), (R * 0.27, 2.1), (R * 0.36, 2.16, 1), (R * 0.36, 2.26, 1), (R * 0.24, 2.3)], 'copper_green', 18, at=at, tint=CU); return p

def drip(p, x, y, s, a, l):
    """Green that ran over the rim and down the staves: a tapering tongue with a fat drop at its end."""
    q = [(0.27, 0.86), (0.325, 0.89), (0.355, 0.78), (0.385, 0.5 + l * 0.2), (0.375, 0.24 + l * 0.6), (0.36, 0.17 + l * 0.6)]; p.tube([(x + math.cos(a + 0.05 * math.sin(i * 2.0)) * R * s, y + math.sin(a + 0.05 * math.sin(i * 2.0)) * R * s, h * s) for i, (R, h) in enumerate(q)], [0.032, 0.034, 0.026, 0.017, 0.028, 0.010], 'glass_window', seg=6, tint=pane(GREEN_DEEP, 0.62)); F = p.fm; n = len(F) - 1; uv = p.UV[-1]; p.UV[-1] = np.array(uv) * 0 + (0.5, 0.4)

def E4():
    p = H.house(8.0, 6.0, [dict(h=4.35, f=('plaster', dict(opens=[H.hole(-0.9, 1.10, 2.85, 2.85), H.door(2.45, 1.05, 2.15, tint=H.TEAL, hatch=GREEN)], wounds=[rag(rng(3), 5.35, 3.35, 0.7, 0.4, 12), rag(rng(6), 0.75, 0.95, 0.5, 0.42, 11)], tint=H.PLAS_D)), l=('brick', dict(tint=(0.98, 1.02, 1.08), wear=0.15, opens=[H.win(0.55, 2.55, 0.9, 1.1, AMBER, [], grid=(3, 4), paint=H.TEAL)])), r=('brick', dict(tint=(0.62, 0.70, 0.80))), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), mids={'f': [5.05]}, braces={'f': [((0.25, 0.3), (1.3, 1.5)), ((7.8, 2.6), (6.9, 4.1))]}),
        dict(h=2.95, over=0.35, sides=(-0.55, 0.15), f=('v', dict(opens=[H.win(-2.0, 0.8, 1.0, 1.2, GREEN, [(1, 165)], grid=(3, 4))], tint=(0.44, 0.54, 0.58), odd=[(H.TEAL, 0.14)])), l=('v', dict(tint=(0.66, 0.76, 0.80), opens=[H.win(1.45, 0.9, 0.9, 1.0, GREEN, grid=(2, 3))])), r=('sheet', dict(tint=H.RUST_D)), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), mids={'f': [3.6]})], 'UND_House_E4', 144, lambda p, S: gable(p, S, 2.7, 'y', (0.55, 0.7), 0.16, skin='sheets', skin2='shingles', tint=H.RUST_D, wall='planks', wall_tint=(0.44, 0.52, 0.56), tip=-0.5))
    r = p.r; P = p.stack[0].front; c = np.array((P.W / 2 - 0.9, 1.10 + 1.42)); R = 1.36
    # round window: ring of cut stones and wood, iron bars, a green room behind it
    M = P.frame(c[0], c[1]); A = np.linspace(0, 2 * math.pi, 41)[:-1]
    sq = lambda a: np.stack([c[0] + np.clip(np.cos(a) * 9, -1.46, 1.46) * 1.0, c[1] + np.clip(np.sin(a) * 9, -1.46, 1.46)], 1)
    b = np.array([(-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)]) + c; plate(p, P, [b, np.stack([c[0] + np.cos(A) * R, c[1] + np.sin(A) * R], 1)], 0.05, 'plaster_grime', tint=(0.40, 0.46, 0.54), d=0.01, grid=0)
    for i in range(14): a = i / 14 * 2 * math.pi + 0.1; w = 2 * math.pi * (R + 0.1) / 14; m = M @ mat4((math.cos(a) * (R + 0.10), 0.02, math.sin(a) * (R + 0.10)), (0, -math.degrees(a) + 90, 0)); box(p, (w * 0.985, 0.42, 0.34 * r.uniform(0.92, 1.12)), centre=True, mat='stone_ruin', c=0.04, jitter=0.015, taper=(1.12, 1.0), m=m, tint=shade((0.78, 0.84, 0.9), r))
    for i in range(24):  # reveal
        a0, a1 = i / 24 * 2 * math.pi, (i + 1) / 24 * 2 * math.pi; q = [M @ np.array((math.cos(a) * R * 0.99, y, math.sin(a) * R * 0.99, 1)) for a, y in ((a0, -0.02), (a1, -0.02), (a1, 0.8), (a0, 0.8))]; quad(p, [v[:3] for v in q][::-1], [(0, 0), (0.35, 0), (0.35, 0.8), (0, 0.8)], 'wood_plank', tint=(0.34, 0.42, 0.36))
    X = lambda x, y, z: tuple((M @ np.array((x, y, z, 1)))[:3])
    quad(p, [X(-1.5, 0.95, -1.5), X(1.5, 0.95, -1.5), X(1.5, 0.95, 1.5), X(-1.5, 0.95, 1.5)], [(0.37, 0.30), (0.63, 0.30), (0.63, 0.48), (0.37, 0.48)], 'glass_window', tint=pane('#1FA552', 0.75))
    for x, R0, z0, z1 in ((-0.72, 0.30, -1.25, 0.55), (0.10, 0.36, -1.35, 0.95), (0.88, 0.26, -1.2, 0.35)): o = X(x, 0.62, z0); column(p, o, R0, o[2] + z1 - z0)
    for a in (0, 90): u = np.array((math.cos(math.radians(a + 8)), 0, math.sin(math.radians(a + 8)))) * R; beam(p, [X(*(-u + (0, 0.10, 0))), X(*(u + (0, 0.10, 0)))], 0.11, 0.09, 'metal_dark', up=tuple(M[:3, 1]), c=0.015, ends=(0, 0), step=9)
    p.tube([X(math.cos(a) * 0.55, 0.06, math.sin(a) * 0.55) for a in np.linspace(0, 2 * math.pi, 21)], 0.05, 'metal_dark', seg=6, caps=False)
    pr.sock(p, 'light_green', X(-0.2, -1.1, 0.1), radius=11.0, intensity=1.9); pr.sock(p, 'bubble_vat', X(0.1, 0.6, 0.0)); pr.sock(p, 'sound_steam', X(1, -0.5, 0))
    # the great column on the corner: seen through the arch from far away
    cx, cy = -3.62, -0.72; q = Patch((cx - 0.7, cy - 0.75, 4.42), (0.1, cy - 0.75, 4.42), (0.1, 0.0, 4.42), (cx - 0.7, 0.0, 4.42)); deck(p, q, tint=(0.6, 0.66, 0.68))
    for x in (cx - 0.5, -1.9, -0.1): beam(p, [(x, 0.3, 4.30), (x, cy - 0.78, 4.30)], 0.17, 0.19, ends=(0, 1)); knee(p, (x, -0.08, 3.05), (x, cy - 0.5, 4.2), w=0.15)
    column(p, (cx, cy, 4.62), 0.40, 9.3); column(p, (cx + 0.88, cy + 0.05, 4.62), 0.24, 7.1)
    pipe(p, [(cx, cy, 9.9), (cx, cy, 10.6), (cx + 1.0, cy + 0.6, 10.7), (cx + 1.4, 1.2, 9.6)], 0.09, 'copper_green', tint=CU); pipe(p, [(cx + 0.88, cy + 0.05, 7.7), (cx + 0.88, cy + 0.05, 8.1), (cx + 0.05, cy + 0.42, 8.3)], 0.06, 'copper_green', tint=CU)
    for z in (6.2, 8.4): beam(p, [(cx + 0.45, 0.2, z), (cx - 0.05, cy + 0.35, z)], 0.07, 0.10, 'metal_dark', ends=(0, 0), step=9)
    pr.sock(p, 'light_green', (cx - 0.5, cy - 0.9, 7.0), radius=10.0, intensity=1.3); pr.sock(p, 'light_green', (-2.2, -4.6, 2.6), radius=9.0, intensity=0.9); pr.sock(p, 'steam_column', (cx, cy, 10.75))
    rail(p, [(cx - 0.6, cy - 0.68, 4.48), (0.0, cy - 0.68, 4.48)], 0.8, tint=OLD, every=0.95)
    # balcony on the other side: the still
    q = Patch((0.75, -1.75, 4.42), (3.95, -1.75, 4.42), (3.95, 0.0, 4.42), (0.75, 0.0, 4.42)); deck(p, q, tint=(0.6, 0.66, 0.68))
    for x in (0.9, 2.3, 3.8): beam(p, [(x, 0.3, 4.28), (x, -1.8, 4.28)], 0.18, 0.2, ends=(0, 1)); knee(p, (x, -0.08, 2.9), (x, -1.3, 4.18), w=0.17)
    still(p, (2.55, -0.85, 4.52), 0.78); pipe(p, [(2.55, -0.85, 6.3), (2.55, -0.85, 7.0), (1.35, -0.95, 6.75), (1.35, -0.95, 5.9)], 0.085, 'copper_green', tint=CU)
    a = np.linspace(0, 5 * 2 * math.pi, 56); p.tube(np.stack([1.35 + np.cos(a) * 0.27, -0.95 + np.sin(a) * 0.27, 5.9 - a / a[-1] * 1.0], 1), 0.045, 'copper_green', seg=6, tint=CU); turn(p, [(0.36, 0), (0.38, 0.02, 1), (0.40, 0.42, 1), (0.36, 0.42), (0.34, 0.3), (0, 0.3)], 'wood_plank', 11, at=(1.35, -0.95, 4.52), cap=False); turn(p, [(0.0, 0.31), (0.33, 0.31)], 'glow', 11, at=(1.35, -0.95, 4.52), tint=light(GREEN_DEEP, 0.6), cap=False)
    rail(p, [(0.85, -1.68, 4.48), (3.85, -1.68, 4.48), (3.85, -0.2, 4.48)], 0.85, tint=OLD); box(p, (0.5, 0.4, 0.1), (3.35, -1.1, 4.5), mat='wood_plank')
    # chimney
    ch = kit.Part('ch', 5); w0, w1, zz = 0.62, 0.48, 14.2; v = [(-w0, -w0, -0.5), (w0, -w0, -0.5), (w0, w0, -0.5), (-w0, w0, -0.5), (-w1, -w1, zz), (w1, -w1, zz), (w1, w1, zz), (-w1, w1, zz)]
    for i in range(4): j = (i + 1) % 4; stones(ch, Patch(v[i], v[j], v[4 + j], v[4 + i]), 'brick_soot', relief=0.22, tint=(0.66, 0.72, 0.82), only=lambda u, z: 6 < z)
    for z, w in ((zz - 0.75, 0.62), (zz - 0.05, 0.60)): box(ch, (w * 2, w * 2, 0.24), (0, 0, z), mat='brick_soot', c=0.03, tint=(0.62, 0.68, 0.78))
    for x in (-0.22, 0.22): turn(ch, [(0.17, 0), (0.18, 0.02, 1), (0.15, 0.7), (0.19, 0.74, 1), (0.18, 0.8, 1), (0.13, 0.8)], 'metal_rust', 9, at=(x, 0, zz + 0.15), tint=(0.6, 0.6, 0.65), cap=False)
    ring_ = [ring(ch, (0, 0, z), (0, 0, 1), 0.80, 0.09, 0.03, 'metal_dark', 4) for z in ()]; pr.sock(ch, 'smoke_chimney', (0, 0, zz + 1.1)); p.merge(ch, mat4((3.05, 3.6, 0), (0, 4.5, 0)), vary=False)
    # sign: a tube bent into a bottle, on an iron arm beside the window
    sx, sy, sz = -3.95, -1.55, 3.05; beam(p, [(sx, 0.1, sz + 0.86), (sx, sy - 0.55, sz + 0.90)], 0.07, 0.08, 'metal_dark', c=0.01, ends=(0, 1)); p.tube([(sx, 0.0, sz + 0.2), (sx, -0.6, sz + 0.55), (sx, -1.0, sz + 0.86)], 0.022, 'metal_dark', seg=5)
    out = [(-0.12, 0.62), (-0.12, 0.30), (-0.34, 0.02), (-0.42, -0.30), (-0.26, -0.54), (0.0, -0.58), (0.26, -0.54), (0.42, -0.30), (0.34, 0.02), (0.12, 0.30), (0.12, 0.62)]
    for s in (-1, 1):
        f = lambda q: [(sx + s * 0.05, sy + u, sz + v) for u, v in q]; pr.neon(p, f(pr._sm(out)), 'green', 0.030); pr.neon(p, f([(-0.18, 0.66), (0.18, 0.66)]), 'green', 0.032); pr.neon(p, f(pr._sm([(-0.36, -0.18), (-0.18, -0.10), (0.0, -0.20), (0.18, -0.12), (0.36, -0.18)])), 'green', 0.022)
        for u, v, R1 in ((-0.12, -0.34, 0.06), (0.12, -0.38, 0.045), (0.02, 0.05, 0.05)): pr.neon(p, f([(u + math.cos(a) * R1, v + math.sin(a) * R1) for a in np.linspace(0, 2 * math.pi, 9)]), 'green', 0.014)
    box(p, (0.05, 1.05, 1.5), (sx, sy, sz - 0.72), mat='metal_dark', c=0.012, tint=(0.5, 0.6, 0.6)); [chain(p, (sx, sy + d, sz + 0.86), (sx, sy + d, sz + 0.74), 0, 0.07, 0.01) for d in (-0.4, 0.4)]
    # bottles on a shelf under the window and beside the door
    cols = ['#8CFF7A', '#C6FF8A', '#5FE0B0', '#FFD08A', '#7DF0C0', '#A8E05A', '#C9A6FF']
    on(p, P, (1.0, 0.98), (4.9, 0.98), 0.10, 0.34, mat='wood_plank', tint=OLD, ends=(1, 1))
    for i in range(13): flask(p, tuple(P(1.2 + i * 0.29, 1.03, 0.16 + 0.04 * (i % 2))), 0.075 + 0.02 * (i % 3 == 0), r.uniform(0.2, 0.36), cols[int(r.integers(7))], int(r.integers(3)), 0.32)
    for v in (2.62, 3.2):
        on(p, P, (6.9, v), (7.9, v), 0.05, 0.26, mat='wood_plank', tint=OLD, ends=(1, 1))
        for i in range(4): flask(p, tuple(P(7.0 + i * 0.25, v + 0.025, 0.13)), 0.07, r.uniform(0.2, 0.3), cols[int(r.integers(7))], int(r.integers(3)), 0.28)
    # barrels with green drips, vent, step lamp
    for x, y, s, g in ((-3.2, -0.75, 1.0, 1), (-3.95, -0.45, 0.92, 0), (-3.55, -1.35, 0.8, 1), (3.75, -0.65, 1.0, 0)):
        pr.barrel(p, (x, y, 0), s, r.uniform(0, 90))
        if g: turn(p, [(0.0, 0.0), (0.27 * s, 0.0)], 'glass_window', 10, at=(x, y, 0.845 * s), calm=pr.PANE, tint=pane(GREEN_DEEP, 1.0), cap=False); [drip(p, x, y, s, a, l) for a, l in ((-1.9, 0.35), (-1.3, 0.5), (-2.5, 0.2))]
    pipe(p, [(3.4, -0.25, -0.1), (3.4, -0.25, 1.4), (4.25, -0.25, 1.9), (4.25, -0.25, 6.2), (3.7, 0.8, 7.2)], 0.13, 'metal_rust', tint=(0.6, 0.62, 0.66)); pr.sock(p, 'steam_vent', (-2.6, -1.6, 0.1)); box(p, (0.8, 0.6, 0.08), (-2.55, -1.6, 0.0), mat='metal_dark', c=0.02); [box(p, (0.05, 0.5, 0.03), (-2.85 + i * 0.12, -1.6, 0.08), mat='metal_rust', c=0.008, tint=(0.5, 0.5, 0.5)) for i in range(6)]
    # the alchemist's bedroom: a lit box window on the west side, seen from the turn of the alley when you look up to the island
    b = kit.Part('bay', 6); bx = Storey(-0.58, 0.58, -0.62, 0.06, 0, 1.42, (0.03, 0.03, 0.05, 0), 0.02, seed=5); H.soffit(b, bx); H.wall(b, bx.front, 'v', [H.win(0, 0.20, 0.86, 1.08, AMBER, grid=(3, 4), frame=0.08)], tint=H.TEAL)
    H.wall(b, bx.right, 'v', [H.win(-0.02, 0.24, 0.38, 1.0, AMBER, grid=(2, 4), frame=0.07)], tint=H.TEAL); H.wall(b, bx.left, 'v', [], tint=H.TEAL); frame(b, bx, post=0.11, plate=0.10, sill=0.12, walls='frl', proud=0.03)
    leanto(b, (-0.72, 0.02, 1.86), (0.72, 0.02, 1.86), 0.86, 0.36, 'sheets', tint=H.RUST, beams=False); [knee(b, (x, 0.04, -0.72), (x, -0.45, -0.02), w=0.12, bend=0.14) for x in (-0.42, 0.42)]
    p.merge(b, mat4((-3.55, 3.55, 5.02), (0, 0, -90)), vary=False)
    pr.sock(p, 'light_window', (-4.75, 2.45, 3.0), radius=5.0, intensity=0.55); pr.sock(p, 'light_window', (-4.45, 2.75, 5.6), radius=4.2, intensity=0.45)
    pr.sock(p, 'light_amber', (2.45, -1.2, 2.5), radius=4.0, intensity=0.4); pr.lantern(p, (3.35, -0.45, 2.45), 'amber', 'jar', hang=0.2); pr.sock(p, 'drip_pipe', (4.25, -0.4, 2.0)); pr.sock(p, 'plant_mushroom', (-3.9, -0.15, 0.1)); return p

def at_shop(): return mat4((36.4, -143.6, 0), (0, 0, math.degrees(-0.3))) @ mat4((0, -3.0, 0))
