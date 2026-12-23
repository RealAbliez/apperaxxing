"""What ties the houses together: washing, cables, pipes, stairs, tanks, signs, and everything people left in front of their doors."""
from parts import *
import houses as H, props as pr
def at(plot_, q): return tuple((H.at_plot(plot_) @ np.array((*q, 1.0)))[:3])
def sub(p, plot_, fn, seed=1): q = kit.Part('q', seed); fn(q); p.merge(q, H.at_plot(plot_), vary=False); return p
C5 = ('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95')

def cable(p, a, b, sag=0.5, r=0.017): p.tube([np.array(a) + (np.array(b) - np.array(a)) * t - np.array((0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 13)], r, 'metal_dark', seg=5, caps=False, tint=(0.5, 0.5, 0.55))
def anchor(p, end, foot):
    """Iron arm from the wall (foot = the nearest point on it) to the end of a cable, with a glazed insulator on top."""
    e, f = np.array(end, float), np.array(foot, float); d = e - f; n = np.linalg.norm(d); d = d / n if n > 0.03 else np.array((0, 0, 1.0)); q = e - (0, 0, 0.10)
    beam(p, [f - d * 0.10 - (0, 0, 0.10), q + d * 0.05], 0.05, 0.06, 'metal_dark', c=0.008, ends=(0, 1), step=9, tint=(0.8, 0.8, 0.85)); beam(p, [f - d * 0.06 - (0, 0, 0.34), q - (0, 0, 0.02)], 0.035, 0.04, 'metal_dark', c=0.006, ends=(0, 0), step=9, tint=(0.8, 0.8, 0.85)) if n > 0.22 else None
    turn(p, [(0.030, -0.09), (0.055, -0.07), (0.030, -0.035, 1), (0.055, -0.012), (0.050, 0.03), (0.0, 0.045)], 'stone_trim', 8, at=tuple(e), tint=fine('#7E9C93'), calm=pr.SMOOTH)
def strung(p, a, fa, b, fb, sag): cable(p, a, b, sag); anchor(p, a, fa); anchor(p, b, fb)

def south():
    p = kit.Part('UND_LifeSouth', 401)
    # washing between the candle maker and the washerwoman, and between the rope walker and the den
    pr.line(p, at('W2', (2.6, -0.95, 7.75)), at('E2', (-2.7, -0.65, 7.95)), [(0.12, 0.95, 1.15, C5[3], 'sheet'), (0.36, 0.62, 0.72, C5[1], 'shirt'), (0.54, 0.45, 0.85, C5[4], 'trousers'), (0.70, 0.62, 0.70, C5[0], 'shirt')], 0.30, seed=3)
    for a, fa, b, fb, sg in ((('W2', (3.9, -1.18, 7.3)), (3.9, -1.06, 7.3), ('E3', (3.6, -1.05, 8.2)), (3.65, -0.82, 8.1), 0.45), (('E1', (-4.2, -0.62, 5.6)), (-4.25, -0.50, 5.6), ('W2', (-3.8, -1.22, 8.1)), (-3.8, -1.08, 8.1), 0.7), (('E1', (4.2, -0.62, 5.9)), (4.2, -0.51, 5.9), ('E2', (3.9, 0.12, 5.9)), (3.99, 0.21, 5.8), 0.4)): strung(p, at(*a), at(a[0], fa), at(*b), at(b[0], fb), sg)
    def w0(q):
        for i in range(26): pr_log(q, (-3.3 + (i % 9) * 0.27 + 0.13 * (i // 9 % 2), -0.42, 0.10 + (i // 9) * 0.225), 0.13)
        q.collider('Logs', (2.8, 0.8, 0.8), (-2.2, -0.42, 0)); pr.barrel(q, (3.6, -0.5, 0), 1.0); pr.crate(q, (3.0, -0.4, -0.03), (0.6, 0.5, 0.4), open_=False)
        pr.lantern(q, (0.55, -0.52, 2.18), 'amber', 'cage', light=(4.4, 0.34), hang=0.24, s=0.9); beam(q, [(0.55, -0.02, 2.60), (0.55, -0.62, 2.63)], 0.05, 0.06, 'metal_dark', c=0.008, ends=(0, 1), step=9)
    sub(p, 'W0', w0, 2)
    def e0(q):
        pr.hang_net(q, (-0.4, -0.12, 2.6), (3.9, -0.12, 2.75), 1.5); pr.coil(q, (0.2, -0.5, 0.0), 0.3, 4, 0.04); pr.crate(q, (3.5, -0.45, -0.03), (0.7, 0.5, 0.36)); pr.sign(q, (-3.0, -0.45, 5.2), (0, 0))
        pr.lantern(q, (-0.72, -0.50, 2.10), 'amber', 'drum', light=(4.2, 0.32), hang=0.16); beam(q, [(-0.72, -0.02, 2.62), (-0.72, -0.60, 2.65)], 0.05, 0.06, 'metal_dark', c=0.008, ends=(0, 1), step=9); pr.sock(q, 'light_window', (-1.6, -1.25, 4.2), radius=3.6, intensity=0.22)
    sub(p, 'E0', e0, 3)
    def e1(q):
        pr.sign(q, (-3.95, -0.05, 2.75), (2, 2), size=0.70); pipe(q, [(-4.1, -0.62, 5.7), (-4.1, -0.62, 3.6), (-4.14, -0.16, 3.0), (-4.14, -0.16, -0.1)], 0.075, 'metal_dark', tint=COOL)
        pipe(q, [(4.15, -0.65, 6.1), (4.15, -0.65, 3.5), (3.9, -0.2, 2.95), (3.9, -0.2, 0.5), (3.9, -0.55, 0.12)], 0.08, 'metal_rust', tint=(0.55, 0.56, 0.62)); pr.sock(q, 'drip_pipe', (3.9, -0.6, 0.12)); pr.sock(q, 'plant_fern', (3.75, -0.25, 0.05)); pr.sock(q, 'light_window', (1.0, -0.75, 1.6), radius=7.8, intensity=1.31)
        for x, k in ((2.3, 0), (2.62, 1), (2.9, 2)): pr.tin_plant(q, (x, -0.66, 3.90), k, 1.0)
        # by the rain pipe: what the cooper left when the light went
        pr.crate(q, (4.28, -0.92, -0.03), (0.66, 0.50, 0.38), (0, 0, 14), open_=False, tint=(0.95, 0.93, 0.90)); pr.coil(q, (4.62, -1.62, -0.02), 0.25, 3, 0.036); pr.mallet(q, (4.10, -1.42, 0.06), (4.20, -1.10, 0.62)); pr.bottle(q, (4.36, -0.98, 0.375), 0.30, 0.062, '#8A62DC', 0.24); pr.tin(q, (4.12, -0.86, 0.375), 0.07, 0.12, tint=(0.75, 0.70, 0.68))
        q.collider('Crate', (0.7, 0.6, 0.5), (4.28, -0.92, 0)); gutter(q, (-4.6, -1.13, 5.62), (4.6, -1.13, 5.66), 0.10, tint=COOL)
    sub(p, 'E1', e1, 4)
    def w2(q):
        pr.sign(q, (-3.85, -0.12, 3.62), (1, 1), size=0.72)
        box(q, (1.5, 0.42, 0.07), (-1.7, -0.55, 0.46), mat='wood_plank', tint=(0.75, 0.76, 0.8)); [box(q, (0.09, 0.36, 0.46), (x, -0.55, 0), mat='wood_plank', tint=OLD) for x in (-2.3, -1.1)]
        turn(q, [(0.20, 0), (0.23, 0.02, 1), (0.25, 0.30), (0.27, 0.32, 1), (0.23, 0.32, 1), (0.2, 0.25), (0, 0.25)], 'metal_dark', 12, at=(-2.0, -0.55, 0.53), cap=False); turn(q, [(0, 0.27), (0.21, 0.27)], 'stone_trim', 10, at=(-2.0, -0.55, 0.53), tint=fine('#E8C98C'), calm=pr.SMOOTH, cap=False)
        for i in range(5): turn(q, [(0.05, 0), (0.05, 0.12 + 0.03 * (i % 3)), (0, 0.13 + 0.03 * (i % 3))], 'stone_trim', 8, at=(-1.45 + i * 0.12, -0.5 - 0.06 * (i % 2), 0.53), tint=fine(('#EAD9BE', '#D98A5A', '#E8C98C')[i % 3]), calm=pr.SMOOTH)
        pr.barrel(q, (0.75, -0.42, -0.02), 0.9); pr.bucket(q, (1.3, -0.5, -0.03)); pr.broom(q, (3.35, -0.3, 0.0), (3.55, -0.08, 1.5)); pr.crate(q, (3.6, -0.42, -0.03), (0.55, 0.42, 0.34), (0, 0, 10))
        for x, k in ((1.62, 0), (1.95, 2), (2.24, 1)): pr.tin_plant(q, (x, -0.66, 3.83), k)
        pr.sock(q, 'light_window', (-0.9, -0.7, 1.5), radius=6.0, intensity=0.88); pr.vane(q, (0.3, -0.9, 10.55), 0, 35)
        booth(q); pr.cart(q, mat4((0.95, -1.62, 0.0), (0, 0, 8))); q.collider('Cart', (1.5, 1.0, 1.2), (0.95, -1.62, 0))
    sub(p, 'W2', w2, 5)
    def e2(q):
        pr.board(q, (0.75, -0.09, 1.75), (0, 3), 0.62); pr.barrel(q, (-3.2, -0.45, -0.02), 1.0); pr.barrel(q, (-2.5, -0.40, -0.02), 0.86); pr.bucket(q, (-3.2, -0.45, 0.81), 0.9)
        turn(q, [(0.42, 0.10), (0.46, 0.12, 1), (0.52, 0.52), (0.55, 0.54, 1), (0.50, 0.54, 1), (0.42, 0.3), (0, 0.3)], 'wood_plank', 14, at=(0.4, -0.72, -0.08), tint=(0.8, 0.8, 0.84), cap=False); [ring(q, (0.4, -0.72, z), (0, 0, 1), R, 0.05, 0.012, 'metal_rust', 14, tint=(0.55, 0.55, 0.6)) for z, R in ((0.12, 0.475), (0.36, 0.515))]; turn(q, [(0, 0.0), (0.47, 0.0)], 'cloth_patch', 12, at=(0.4, -0.72, 0.36), tint=cloth('#9FB5B0'), calm=CALM, cap=False); q.W[-1][:] = 0; box(q, (0.34, 0.03, 0.62), (0.62, -0.62, 0.25), (22, 0, 14), mat='wood_plank', tint=(0.95, 0.9, 0.8)); q.collider('Tub', (1.0, 1.0, 0.5), (0.4, -0.72, 0))
        pipe(q, [(-3.7, -0.75, 8.4), (-3.7, -0.75, 6.2), (-3.7, -0.35, 5.5), (-3.7, -0.35, 3.3), (-3.72, -0.12, 2.8), (-3.72, -0.12, -0.1)], 0.085, 'metal_dark', tint=COOL); pr.valve(q, (-3.72, -0.22, 1.3))
        for x, k in ((0.3, 1), (0.62, 0), (0.95, 2)): pr.tin_plant(q, (x, -1.02, 6.46), k)
        q.collider('Barrels', (1.4, 0.7, 0.9), (-2.85, -0.4, 0)); pr.lantern(q, (1.6, -0.95, 4.42), 'amber', 'cage', light=(5.4, 0.61), hang=0.28, s=0.9); beam(q, [(1.6, -0.22, 5.10), (1.6, -1.05, 5.13)], 0.05, 0.06, 'metal_dark', c=0.008, ends=(0, 1), step=9); beam(q, [(1.6, -0.24, 4.98), (1.6, -0.72, 5.10)], 0.03, 0.035, 'metal_dark', c=0.006, ends=(0, 0), step=9)
    sub(p, 'E2', e2, 6); drum(p); return p

def drum(p):
    """Left of the head, in the dark: the stump of a fluted old-kingdom column, broken at the height of a table. Quiet; its worn top catches the cool light from the gap."""
    from kit import rot
    def one(m, R, h, seed, cols=(1.35, 1.6, 1.75)):
        r = kit.rng(seed); n = 60; a = np.arange(n) / n * 2 * math.pi; fl = 1 - 0.12 * np.abs(np.sin(a * 6)) ** 0.8; bite = 1 - 0.16 * np.exp(-((a - 3.9) / 0.30) ** 2) - 0.10 * np.exp(-((a - 5.2) / 0.16) ** 2); top = h - 0.20 * np.exp(-((a - 3.9) / 0.42) ** 2) - 0.10 * np.exp(-((a - 5.2) / 0.2) ** 2) + 0.012 * np.sin(3 * a)
        rows, E = [], []
        for f, z, e in ((1.0, 0.0, 0.0), (1.0, 0.45, 0.0), (1.0, None, 0.35), (0.965, 0, 1.0), (0.90, 0.005, 0.2), (0.72, 0.0, 0.0), (0.70, -0.035, 0.0), (0.30, -0.035, 0.0)):
            k = (fl if f > 0.95 else 1) * (bite if (z is None or f < 1) and f > 0.8 else 1); zz = np.full(n, z * h) if f == 1 and z is not None else top - 0.05 if z is None else top * (1 if f > 0.8 else 0) + (h if f <= 0.8 else 0) + z; rows.append(np.stack([np.cos(a) * R * f * k, np.sin(a) * R * f * k, zz], 1)); E += [e] * n
        E[2 * n:3 * n] = 0.35 + 0.65 * (np.abs(np.sin(a * 6)) < 0.05); E[:2 * n] = [0.95 * (abs(math.sin(x * 6)) < 0.05) for x in a] * 2; V = np.vstack(rows + [[(0, 0, h - 0.035)]]); q = len(rows); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(q - 1) for i in range(n)] + [((q - 1) * n + i, (q - 1) * n + (i + 1) % n, q * n) for i in range(n)]
        side = [(2.0 + i / n * 2 * math.pi * R, V[j * n + i][2]) for j in range(3) for i in range(n + 1)]
        uv = []
        for f in F:
            lo = min(f) // n
            if lo < 3: i = f[0] % n; uv += [(i / n * 2 * math.pi * R, V[f[0]][2]), ((i + 1) / n * 2 * math.pi * R, V[f[1]][2]), ((i + 1) / n * 2 * math.pi * R, V[f[2]][2] + (0.05 if lo == 2 else 0)), (i / n * 2 * math.pi * R, V[f[3]][2] + (0.05 if lo == 2 else 0))]
            else: uv += [(4.88 + V[k][0] * 0.55 / R, 2.47 + V[k][1] * 0.45 / R) for k in f]
        c = np.where(np.arange(len(V)) >= 3 * n, 1.0, 0.55)[:, None] * np.array(cols); c[:3 * n] *= np.tile(1.35 - 0.75 * np.abs(np.sin(a * 6)), 3)[:, None]; p.mesh(V, F, 'stone_ruin', uv, np.array(E + [0.0]), wear=np.where(np.arange(len(V)) < n, 0.6, 0.0), vtint=np.minimum(c, 1.75) / 1.75, tint=(1.0, 1.0, 1.0), m=m)
    one(DRUM, 0.64, 1.15, 3)
    p.block((0.62, 0.44, 0.34), at=(27.92, -178.05, -0.02), r=(6, -9, 34), mat='stone_ruin', bevel=0.05, jitter=0.05, tint=(0.62, 0.70, 0.78), single=True)      # the piece that broke off
DRUM = mat4((27.02, -177.36, -0.12), (5, -7, 30))

def booth(q):
    """The candle maker's dipping booth: a glazed box in front of the south corner of the shop. Its lit window looks straight down the alley to the camera of s_alley, he stands behind it at the vat."""
    r = q.r; x0, x1, y0, y1, h = -4.14, -3.36, -1.12, -0.06, 2.30; W = y1 - y0; g = (0.66, 0.68, 0.72); S = Patch((x0, y1, 0), (x0, y0, 0), (x0, y0, h), (x0, y1, h)); E = Patch((x0, y0, 0), (x1, y0, 0), (x1, y0, h - 0.06), (x0, y0, h - 0.06)); N = Patch((x1, y0, 0), (x1, y1, 0), (x1, y1, h), (x1, y0, h))
    for P, holes in ((S, [(0.10, 0.86, W - 0.10, 2.10)]), (E, [(0.16, 0.95, 0.64, 1.85)]), (N, [])): backing(q, P, holes, d=-0.03); planks(q, P, 'v', width=(0.15, 0.24), holes=holes, tint=g, odd=[(H.TEAL, 0.2)], ends=0.02)
    H.wall(q, E, 'v', [H.win(0.01, 0.95, 0.46, 0.88, AMBER, grid=(2, 3), frame=0.07)], tint=g) if False else pr_window(q, E.frame(0.40, 0.95), 0.46, 0.88, (2, 3))
    m = S.frame(W / 2, 0.86); window(q, m, W - 0.22, 1.22, AMBER, (2, 2), part=(0.395, 0.31, 0.605, 0.465), frame=0.08, deep=0.10, sill=True, tint=(0.92, 0.88, 0.84), paint=None)
    pr.figure(q, m @ mat4((-0.10, 0.092, 0.0)), 'work', 1.12, side=0.024); f = m @ mat4((0.30, 0.088, 0.0)); turn(q, [(0.12, 0), (0.15, 0.24, 1), (0.13, 0.25), (0, 0.25)], 'metal_dark', 8, m=f, scale=(1, 0.2, 1), tint=(0.5, 0.36, 0.3))
    for i in range(5): X = -0.36 + 0.17 * i; turn(q, [(0, -0.26), (0.018, -0.24), (0.021, -0.04), (0, 0)], 'metal_dark', 5, m=m @ mat4((X, 0.080, 1.20 - 0.02 * (i % 2))), scale=(1, 0.4, 1), tint=(0.62, 0.42, 0.32), cap=False)      # dipped candles drying over his head
    for x, y in ((x0, y0), (x1, y0), (x0, y1)): beam(q, [(x, y, -0.15), (x, y, h + 0.04)], 0.12, 0.12, up=(0, -1, 0), tint=shade(OLD, r), ends=(0, 0), step=9)
    for y in (y0, y1): beam(q, [(x0 - 0.10, y, h), (x1 + 0.10, y, h)], 0.12, 0.13, tint=shade(OLD, r), ends=(1, 1), step=9)
    R = Patch((x0 - 0.22, y0 - 0.24, h + 0.02), (x1 + 0.16, y0 - 0.24, h + 0.02), (x1 + 0.16, y1 + 0.02, h + 0.44), (x0 - 0.22, y1 + 0.02, h + 0.44)); backing(q, R, d=-0.01); sheets(q, R, (0.62, 0.7), tint=(0.50, 0.52, 0.60), t=0.02); U = Patch(R.q[1], R.q[0], R.q[3], R.q[2]); backing(q, U, d=0.02, tint=(0.4, 0.36, 0.34)); plate(q, S, [[(0.0, h), (W, h), (0.0, h + 0.40)]], 0.03, 'metal_rust', grid=0, tint=(0.42, 0.44, 0.52))
    pr.sock(q, 'light_window', (x0 - 0.75, (y0 + y1) / 2 - 0.1, 1.35), radius=4.2, intensity=0.62); q.collider('Booth', (0.9, 1.2, 2.4), ((x0 + x1) / 2, (y0 + y1) / 2, 0))
def pr_window(q, m, w, h, grid): window(q, m, w, h, AMBER, grid, frame=0.065, deep=0.07, sill=False, tint=(0.92, 0.88, 0.84))

def pr_log(q, a, R): turn(q, [(0, -0.42), (R * 0.93, -0.42), (R, -0.40, 1), (R, 0.40, 1), (R * 0.93, 0.42), (0, 0.42)], 'wood_beam', 7, at=a, r=(90 + q.r.uniform(-3, 3), 0, q.r.uniform(-3, 3)), tint=shade((0.9, 0.85, 0.8), q.r, 0.2), uv='v', cap=False)

def north():
    p = kit.Part('UND_LifeNorth', 402); V = '#5F6F95'
    pr.line(p, at('W6', (-1.5, -0.5, 3.75)), at('E6', (2.2, -0.45, 3.9)), [(0.10, 0.62, 0.72, C5[4], 'shirt'), (0.30, 0.95, 1.05, C5[0], 'sheet'), (0.62, 0.5, 0.86, C5[3], 'trousers'), (0.80, 0.55, 0.66, C5[2], 'shirt')], 0.28, seed=33)
    A = lambda n, q: shop(q) if n == 'E4x' else at(n, q)
    for a, fa, b, fb, sg in ((('W3', (-3.5, -1.64, 8.2)), (-3.44, -1.50, 8.2), ('E3', (3.6, -1.32, 9.0)), (3.6, -1.18, 9.0), 0.4), (('W3', (3.7, -1.88, 10.35)), (3.7, -1.74, 10.35), ('E4x', (-2.96, -0.64, 7.4)), (-2.96, -0.50, 7.4), 0.6)): strung(p, A(*a), A(a[0], fa), A(*b), A(b[0], fb), sg)
    # two lines from roof to roof, on real poles
    def pole(n, foot, top, stays=()):
        beam(p, [at(n, foot), at(n, top)], 0.085, 0.085, tint=OLD, up=(1, 0, 0), ends=(0, 2), step=9); x, y, z = top; ring(p, at(n, (x, y, z - 0.12)), (0, 0, 1), 0.05, 0.05, 0.012, 'metal_dark', 7)
        for q, h in stays: beam(p, [at(n, q), at(n, (x, y, h))], 0.05, 0.06, 'metal_dark', c=0.008, ends=(0, 0), step=9)
        turn(p, [(0.030, 0.0), (0.055, 0.02), (0.030, 0.055, 1), (0.055, 0.08), (0.050, 0.12), (0.0, 0.135)], 'stone_trim', 8, at=at(n, (x, y, z)), tint=fine('#7E9C93'), calm=pr.SMOOTH)
    pole('W4', (2.6, 2.3, 3.6), (2.62, 2.28, 5.25), [((1.9, 2.3, 4.05), 4.75)]); pole('E5', (3.35, -1.05, 4.6), (3.30, -1.10, 6.25), [((3.35, -0.30, 4.95), 4.95), ((3.33, -0.40, 5.45), 5.6)]); cable(p, at('W4', (2.62, 2.28, 5.32)), at('E5', (3.30, -1.10, 6.32)), 0.10)
    pole('W6', (0.1, -0.52, 2.2), (0.1, -0.72, 4.05), [((0.1, -0.02, 2.45), 2.45), ((0.1, -0.4, 3.55), 3.6)]); pole('E6', (0.5, -0.52, 2.0), (0.5, -0.66, 4.3), [((0.5, 0.02, 2.3), 2.3), ((0.5, -0.1, 2.75), 2.8)]); cable(p, at('W6', (0.1, -0.72, 4.12)), at('E6', (0.5, -0.66, 4.37)), 0.30)
    def w3(q):
        pr.sign(q, (-3.75, -0.15, 2.65), (1, 3), size=0.66); pr.crate(q, (3.2, -0.5, -0.03), (0.7, 0.5, 0.42), (0, 0, 7), open_=False); pr.coil(q, (3.2, -0.5, 0.40), 0.26, 3); pr.chest(q, (-3.45, -1.35, -0.03), (0.62, 0.50, 0.42), (0, 0, 9)); pr.chest(q, (-3.42, -1.32, 0.395), (0.50, 0.42, 0.32), (0, 0, -12)); pr.lantern(q, (-2.86, -1.30, 0.24), 'amber', 'cage', light=(5.2, 0.72), hang=0.0, s=0.8, hook=False); pr.barrel(q, (-1.35, -0.42, -0.02), 0.95); pr.bucket(q, (0.2, -0.45, -0.03), 0.95)
        for i in range(4): pr.hang_coil(q, (0.2 + i * 0.62, -0.14, 2.62), 0.20)
        pr.vane(q, (2.2, -1.2, 12.35), 0, -25); pr.sock(q, 'light_window', (2.2, -1.1, 4.3), radius=6.0, intensity=0.70); pr.sock(q, 'plant_moss', (0, -0.6, 2.9)); pr.birdcage(q, (0.65, -1.95, 5.55), 1.0); beam(q, [(0.65, -1.0, 6.17), (0.65, -2.1, 6.2)], 0.05, 0.06, 'metal_dark', c=0.008)
    sub(p, 'W3', w3, 7)
    def e3(q):
        pr.board(q, (-0.75, -0.09, 1.55), (3, 2), 0.62); pr.crate(q, (0.2, -0.45, -0.03), (0.7, 0.5, 0.36), (0, 0, -6)); pr.crate(q, (0.25, -0.43, 0.34), (0.55, 0.42, 0.3), (0, 0, 9), open_=False); pr.tin_plant(q, (0.3, -0.45, 0.66), 0, 1.2)
        for i in range(9): pr.jar(q, (0.95 + i * 0.16, -0.26, 1.06), 0.2, 0.055, ('#FF9AD0', '#C9A6FF', '#FFB45A')[i % 3], 0.14)
        pr.lantern(q, (-2.2, -0.75, 2.55), 'amber', 'jar', light=(6.0, 0.88), hang=0.2); pr.valve(q, (3.0, -0.42, 1.25)); pr.valve(q, (3.38, -0.38, 1.6)); pr.sock(q, 'steam_joint', (3.2, -0.7, 3.1)); pr.sock(q, 'spark_box', (-3.6, -0.9, 6.4)); pr.sock(q, 'drip_pipes', (3.5, -0.7, 3.0)); pr.sock(q, 'light_violet', (-4.6, 0.6, 2.0), radius=5.0, intensity=0.8); neon_tube(q, (-4.35, 0.5, 2.3))
    sub(p, 'E3', e3, 8)
    def w4(q):  # outside stair up to the pier of the arch, 21 steps, and the bridge keeper's landing
        a, b = (3.35, -0.62, -0.02), (-2.75, -0.62, 4.35); stairs(q, a, b, 0.9, 21, tint=(0.72, 0.74, 0.78)); P = Patch((-4.35, -1.15, 4.36), (-2.7, -1.15, 4.36), (-2.7, 0.75, 4.36), (-4.35, 0.75, 4.36)); deck(q, P, tint=(0.7, 0.72, 0.76))
        for x, y in ((-4.2, -1.0), (-2.85, -1.0), (-4.2, 0.6)): beam(q, [(x, y, -0.2), (x, y, 4.3)], 0.17, 0.17, tint=OLD, side=0.03)
        for y in (-1.0, 0.6): beam(q, [(-4.45, y, 4.22), (-2.6, y, 4.22)], 0.15, 0.18, tint=OLD, ends=(1, 1))
        rail(q, [(-2.7, -1.1, 4.4), (-4.3, -1.1, 4.4)], 0.9); r1 = [(3.3, -1.06, 0.1), (-2.7, -1.06, 4.4)]; tops = []
        for k in (0.03, 0.30, 0.68, 1.0): a_ = np.array(r1[0]) + (np.array(r1[1]) - np.array(r1[0])) * k; beam(q, [a_ - (0, 0, 0.10), a_ + (0.02, -0.02, 0.92)], 0.042, 0.042, 'metal_dark', up=(1, 0, 0), c=0.01, ends=(0, 1), step=9); tops.append(a_ + (0.02, -0.02, 0.86))      # thin iron posts and a rope: this rail stands right in front of the view up to the island
        for a_, b_ in zip(tops[:-1], tops[1:]): pr.rope(q, a_, b_, 0.07, 0.014, 7, 'metal_dark', 5, (0.55, 0.55, 0.60))
        ladder(q, (-4.0, 0.45, 4.36), (-4.35, 0.35, 7.6), 0.44); v = np.array([(3.6, -1.1, 0), (3.6, -0.15, 0), (-2.7, -0.15, 0), (-2.7, -1.1, 0), (-2.7, -1.1, 4.36), (-2.7, -0.15, 4.36)]); q.collider_mesh('Stair', v, [(0, 3, 2, 1), (0, 1, 5, 4), (0, 4, 3), (1, 2, 5), (2, 3, 4, 5)]); q.collider('Landing', (1.7, 1.9, 0.12), (-3.52, -0.2, 4.26))
        pr.tin_plant(q, (-2.9, -0.95, 4.42), 0, 1.3); pr.lantern(q, (-2.95, -1.35, 3.55), 'amber', 'cage', light=(7.2, 0.96), hang=0.3); pr.barrel(q, (1.7, -0.45, -0.02), 0.9); pr.crate(q, (0.9, -0.5, -0.03), (0.6, 0.5, 0.4), open_=False); pr.sign(q, (3.05, 0.2, 2.5), (0, 1), size=0.6)
        pipe(q, [(2.95, -0.2, -0.1), (2.95, -0.2, 2.35), (2.4, -0.2, 2.62), (-1.0, -0.22, 2.66)], 0.06, 'metal_dark', tint=COOL); pr.vane(q, (2.6, 2.3, 4.35), 0, 60)
    sub(p, 'W4', w4, 9)
    def w5(q):
        pr.tank(q, (-2.9, 5.2, 0), 1.0, 1.5, legs=1.9); pr.tank(q, (3.0, -0.35, 0), 0.55, 1.0, (0.55, 0.62, 0.68), legs=0.55); pipe(q, [(-2.9, 4.2, 2.3), (-2.9, 3.3, 3.75), (-2.9, 0.1, 3.0), (-2.9, -0.65, 2.55), (-2.9, -0.65, 0.75), (-2.9, -0.95, 0.7)], 0.085, 'metal_rust', tint=(0.65, 0.66, 0.72)); pr.valve(q, (-2.9, -0.75, 1.1)); pr.bucket(q, (-2.9, -0.98, -0.02), 1.1); pr.sock(q, 'drip_tap', (-2.9, -0.98, 0.66)); pr.bucket(q, (-0.2, -0.45, -0.02), 1.0, (0.6, 0.75, 0.8)); pr.bucket(q, (0.15, -0.5, -0.02), 0.9); pr.barrel(q, (-0.9, -0.45, -0.02), 1.0)
        pr.sign(q, (-3.7, 0.0, 2.45), (0, 0), size=0.6); pr.lantern(q, (0.75, -0.5, 2.0), 'amber', 'drum', light=(6.0, 0.88), hang=0.12); pr.sock(q, 'plant_fern', (-3.4, -0.3, 0.05)); pr.sock(q, 'plant_mushroom', (3.8, -0.2, 0.05)); q.collider('Tank', (1.4, 1.2, 1.8), (3.0, -0.35, 0)); q.collider('Tank', (2.2, 2.2, 4.2), (-2.9, 5.2, 0)); pr.vane(q, (3.2, 2.2, 3.7), 0, 10)
        turn(q, [(0.13, -0.8), (0.13, 0.9), (0.17, 0.94, 1), (0.17, 1.0, 1), (0.0, 1.0)], 'metal_rust', 9, at=(1.6, 2.9, 3.4), tint=(0.5, 0.5, 0.56), cap=False); pr.cowl(q, (1.6, 2.9, 4.4)); pr.sock(q, 'smoke_pipe', (1.6, 2.9, 4.9))
    sub(p, 'W5', w5, 10)
    def w6(q):
        pr.sign(q, (3.5, 0.1, 2.5), (3, 3), size=0.66); [pr.fish(q, (-0.6 + i * 0.2, -0.42, 2.05), 0.4, ('#8FA5A0', '#A89878')[i % 2], 90) for i in range(6)]; beam(q, [(-0.9, -0.42, 2.15), (0.7, -0.42, 2.18)], 0.05, 0.05, tint=OLD, ends=(1, 1)); [beam(q, [(x, -0.05, 2.2), (x, -0.5, 2.2)], 0.05, 0.06, tint=OLD, ends=(0, 1)) for x in (-0.8, 0.6)]; pr.barrel(q, (2.9, -0.45, -0.02)); pr.barrel(q, (3.5, -0.4, -0.02), 0.85); pr.lantern(q, (-3.2, -0.55, 2.3), 'amber', 'cage', light=(7.8, 1.05)); beam(q, [(-3.2, -0.02, 2.78), (-3.2, -0.65, 2.8)], 0.06, 0.07, 'metal_dark', c=0.01); pr.sock(q, 'smoke_hood', (0, 2.5, 5.0)); q.collider('Barrels', (1.4, 0.8, 0.9), (3.2, -0.4, 0))
        turn(q, [(0.30, -0.9), (0.26, 0.5), (0.32, 0.55, 1), (0.32, 0.64, 1), (0.0, 0.64)], 'brick_soot', 9, at=(1.4, 2.6, 4.4), tint=(0.7, 0.76, 0.86), cap=False)
    sub(p, 'W6', w6, 11)
    def e5(q):
        pr.tank(q, (-1.2, -0.05, 2.9), 0.0001, 0.1, legs=0, lid=False, gauge=False) if False else None; pr.tank(q, (-5.0, 2.0, 0), 0.95, 2.6, (0.55, 0.60, 0.66), legs=0.7); q.collider('Tank', (2.1, 2.1, 4), (-5.0, 2.0, 0)); pr.sign(q, (3.8, -0.1, 2.75), (1, 2), size=0.66, tint=(0.55, 0.58, 0.62))
        pipe(q, [(-5.0, 1.0, 1.3), (-5.0, -0.35, 1.3), (-3.3, -0.35, 1.3), (-3.3, -0.35, 2.55), (3.2, -0.38, 2.62), (3.7, -0.38, 2.1), (3.7, -0.38, -0.1)], 0.10, 'metal_dark', tint=COOL); pr.valve(q, (-3.3, -0.45, 1.7)); pipe(q, [(-3.75, -0.62, 5.4), (-3.75, -0.62, 3.2), (-3.75, -0.2, 2.8), (-3.75, -0.2, -0.1)], 0.07, 'metal_rust', tint=(0.6, 0.6, 0.66)); pr.barrel(q, (0.6, -0.5, -0.02)); pr.barrel(q, (1.25, -0.42, -0.02), 0.85); pr.sack(q, (0.95, -0.95, -0.03), 0.9); pr.lantern(q, (2.4, -0.62, 2.45), 'amber', 'cage', light=(6.6, 0.79), hang=0.2); pr.sock(q, 'steam_valve', (-3.3, -0.55, 1.8)); pr.sock(q, 'plant_fern', (-3.6, -0.3, 0.05))
        for x, k in ((1.0, 0), (1.3, 1), (1.62, 2)): pr.tin_plant(q, (x, -0.68, 3.78), k)
    sub(p, 'E5', e5, 12)
    def e6(q):
        pr.sign(q, (3.5, -0.05, 2.6), (1, 2), size=0.66); box(q, (2.6, 0.7, 0.08), (1.0, -0.42, 0.80), mat='wood_plank', tint=(0.75, 0.74, 0.76)); [beam(q, [(x, -0.65, -0.1), (x, -0.62, 0.8)], 0.11, 0.11, tint=OLD) for x in (-0.15, 2.15)]; pr.bucket(q, (0.2, -0.4, 0.88), 0.7); pr.tin(q, (0.65, -0.45, 0.88)); pr.tin(q, (0.9, -0.4, 0.88), 0.08, 0.14, tint=(0.9, 0.6, 0.5)); pr.birdcage(q, (1.7, -0.45, 0.88), 0.95); pr.sock(q, 'light_window', (1.0, -0.9, 1.5), radius=7.2, intensity=0.96); pr.sock(q, 'sound_hammer', (1, 1, 1.5)); pr.sock(q, 'spark_bench', (0.8, 0.6, 1.2)); pr.crate(q, (3.0, -0.45, -0.03), (0.66, 0.5, 0.42), open_=False)
        q.collider('Bench', (2.7, 0.8, 0.9), (1.0, -0.42, 0)); pr.vane(q, (-1.8, 2.4, 4.7), 0, 40)
    sub(p, 'E6', e6, 13); return p

import alchemy
def shop(q): return tuple((alchemy.at_shop() @ np.array((*q, 1.0)))[:3])
def neon_tube(q, a): x, y, z = a; q.tube([(x, y, z - 0.45), (x, y, z + 0.45)], 0.035, 'glow', seg=6, tint=light(VIOLET, 0.8)); [ring(q, (x, y, z + s * 0.45), (0, 0, 1), 0.035, 0.08, 0.02, 'metal_dark', 7) for s in (-1, 1)]; box(q, (0.05, 0.12, 1.1), (x + 0.07, y, z - 0.55), mat='metal_dark', c=0.01)
