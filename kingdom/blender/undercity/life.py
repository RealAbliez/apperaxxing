"""What ties the houses together: washing, cables, pipes, stairs, tanks, signs, and everything people left in front of their doors."""
from parts import *
import houses as H, props as pr
def at(plot_, q): return tuple((H.at_plot(plot_) @ np.array((*q, 1.0)))[:3])
def sub(p, plot_, fn, seed=1): q = kit.Part('q', seed); fn(q); p.merge(q, H.at_plot(plot_), vary=False); return p
C5 = ('#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95')

def cable(p, a, b, sag=0.5, r=0.02): p.tube([np.array(a) + (np.array(b) - np.array(a)) * t - np.array((0, 0, 4 * sag * t * (1 - t))) for t in np.linspace(0, 1, 11)], r, 'metal_dark', seg=4, caps=False, tint=(0.5, 0.5, 0.55))

def south():
    p = kit.Part('UND_LifeSouth', 401)
    # washing between the candle maker and the washerwoman, and between the rope walker and the den
    pr.line(p, at('W2', (2.6, -0.5, 5.35)), at('E2', (-2.7, -0.4, 5.5)), [(0.12, 0.95, 1.15, C5[3], 'sheet'), (0.36, 0.62, 0.72, C5[1], 'shirt'), (0.54, 0.45, 0.85, C5[4], 'trousers'), (0.70, 0.62, 0.70, C5[0], 'shirt')], 0.30, seed=3)
    pr.line(p, at('W2', (-1.2, -1.0, 7.0)), at('E2', (1.4, -0.75, 7.6)), [(0.30, 0.6, 0.72, C5[2], 'shirt'), (0.52, 1.0, 0.9, C5[1], 'sheet'), (0.80, 0.15, 0.32, C5[0], 'sock'), (0.86, 0.15, 0.32, C5[3], 'sock')], 0.25, seed=13)
    for a, b, s in ((('W2', (3.9, -0.9, 7.3)), ('E3', (3.6, -0.7, 8.2)), 0.6), (('W2', (-3.9, -0.2, 3.1)), ('E2', (3.6, -0.2, 4.2)), 0.5), (('E1', (-4.2, -0.5, 5.6)), ('W2', (-3.8, -0.9, 8.1)), 0.9), (('E1', (4.2, -0.5, 5.9)), ('E2', (3.9, 0.2, 5.9)), 0.5)): cable(p, at(*a), at(*b), s)
    def w0(q):
        for i in range(26): pr_log(q, (-3.3 + (i % 9) * 0.27 + 0.13 * (i // 9 % 2), -0.42, 0.14 + (i // 9) * 0.24), 0.13)
        q.collider('Logs', (2.8, 0.8, 0.8), (-2.2, -0.42, 0)); pr.barrel(q, (3.6, -0.5, 0), 1.0); pr.crate(q, (3.0, -0.4, -0.03), (0.6, 0.5, 0.4), open_=False)
    sub(p, 'W0', w0, 2)
    def e0(q):
        pr.hang_net(q, (-0.4, -0.12, 2.6), (3.9, -0.12, 2.75), 1.5); pr.coil(q, (0.2, -0.5, 0.0), 0.3, 4, 0.04); pr.crate(q, (3.5, -0.45, -0.03), (0.7, 0.5, 0.36)); pr.sign(q, (-3.0, -0.45, 5.2), (0, 0))
    sub(p, 'E0', e0, 3)
    def e1(q):
        pr.sign(q, (-3.95, -0.05, 2.75), (2, 2), size=0.70); pipe(q, [(-4.1, -0.62, 5.7), (-4.1, -0.62, 3.6), (-4.14, -0.16, 3.0), (-4.14, -0.16, -0.1)], 0.075, 'metal_dark', tint=COOL)
        pipe(q, [(4.15, -0.65, 6.1), (4.15, -0.65, 3.5), (3.9, -0.2, 2.95), (3.9, -0.2, 0.5), (3.9, -0.55, 0.12)], 0.08, 'metal_rust', tint=(0.55, 0.56, 0.62)); pr.sock(q, 'drip_pipe', (3.9, -0.6, 0.12)); pr.sock(q, 'plant_fern', (3.75, -0.25, 0.05)); pr.sock(q, 'light_window', (1.0, -0.75, 1.6), radius=6.5, intensity=0.75)
        for x, k in ((2.3, 0), (2.62, 1), (2.9, 2)): pr.tin_plant(q, (x, -0.66, 3.90), k, 1.0)
        gutter(q, (-4.6, -1.13, 5.62), (4.6, -1.13, 5.66), 0.10, tint=COOL)
    sub(p, 'E1', e1, 4)
    def w2(q):
        pr.sign(q, (-3.85, -0.15, 2.72), (1, 1), size=0.72)
        box(q, (1.5, 0.42, 0.07), (-1.7, -0.55, 0.46), mat='wood_plank', tint=(0.75, 0.76, 0.8)); [box(q, (0.09, 0.36, 0.46), (x, -0.55, 0), mat='wood_plank', tint=OLD) for x in (-2.3, -1.1)]
        turn(q, [(0.20, 0), (0.23, 0.02, 1), (0.25, 0.30), (0.27, 0.32, 1), (0.23, 0.32, 1), (0.2, 0.25), (0, 0.25)], 'metal_dark', 12, at=(-2.0, -0.55, 0.53), cap=False); turn(q, [(0, 0.27), (0.21, 0.27)], 'stone_trim', 10, at=(-2.0, -0.55, 0.53), tint=fine('#E8C98C'), calm=pr.SMOOTH, cap=False)
        for i in range(5): turn(q, [(0.05, 0), (0.05, 0.12 + 0.03 * (i % 3)), (0, 0.13 + 0.03 * (i % 3))], 'stone_trim', 8, at=(-1.45 + i * 0.12, -0.5 - 0.06 * (i % 2), 0.53), tint=fine(('#EAD9BE', '#D98A5A', '#E8C98C')[i % 3]), calm=pr.SMOOTH)
        pr.barrel(q, (0.75, -0.42, -0.02), 0.9); pr.bucket(q, (1.3, -0.5, -0.03)); pr.broom(q, (3.35, -0.3, 0.0), (3.55, -0.08, 1.5)); pr.crate(q, (3.6, -0.42, -0.03), (0.55, 0.42, 0.34), (0, 0, 10))
        for x, k in ((1.62, 0), (1.95, 2), (2.24, 1)): pr.tin_plant(q, (x, -0.66, 3.83), k)
        pr.sock(q, 'light_window', (-0.9, -0.7, 1.5), radius=5.0, intensity=0.5); pr.sock(q, 'plant_fern', (-3.9, -0.2, 0.05)); pr.vane(q, (0.3, -0.9, 10.55), 0, 35)
    sub(p, 'W2', w2, 5)
    def e2(q):
        pr.sign(q, (3.75, -0.2, 2.9), (0, 3), size=0.66); pr.barrel(q, (-3.2, -0.45, -0.02), 1.0); pr.barrel(q, (-2.5, -0.40, -0.02), 0.86); pr.bucket(q, (-3.2, -0.45, 0.88), 0.9)
        turn(q, [(0.42, 0.10), (0.46, 0.12, 1), (0.52, 0.52), (0.55, 0.54, 1), (0.50, 0.54, 1), (0.42, 0.3), (0, 0.3)], 'wood_plank', 14, at=(0.4, -0.72, -0.08), tint=(0.8, 0.8, 0.84), cap=False); [ring(q, (0.4, -0.72, z), (0, 0, 1), R, 0.05, 0.012, 'metal_rust', 14, tint=(0.55, 0.55, 0.6)) for z, R in ((0.12, 0.475), (0.36, 0.515))]; turn(q, [(0, 0.0), (0.47, 0.0)], 'cloth_patch', 12, at=(0.4, -0.72, 0.36), tint=cloth('#9FB5B0'), calm=CALM, cap=False); q.W[-1][:] = 0; box(q, (0.34, 0.03, 0.62), (0.62, -0.62, 0.25), (22, 0, 14), mat='wood_plank', tint=(0.95, 0.9, 0.8)); q.collider('Tub', (1.0, 1.0, 0.5), (0.4, -0.72, 0))
        pipe(q, [(-3.7, -0.75, 8.4), (-3.7, -0.75, 6.2), (-3.7, -0.35, 5.5), (-3.7, -0.35, 3.3), (-3.72, -0.12, 2.8), (-3.72, -0.12, -0.1)], 0.085, 'metal_dark', tint=COOL); pr.valve(q, (-3.72, -0.22, 1.3))
        for x, k in ((0.3, 1), (0.62, 0), (0.95, 2)): pr.tin_plant(q, (x, -1.02, 6.46), k)
        q.collider('Barrels', (1.4, 0.7, 0.9), (-2.85, -0.4, 0)); pr.sock(q, 'light_amber', (1.6, -0.9, 4.4), radius=4.5, intensity=0.35)
    sub(p, 'E2', e2, 6); return p

def pr_log(q, a, R): turn(q, [(0, -0.42), (R * 0.93, -0.42), (R, -0.40, 1), (R, 0.40, 1), (R * 0.93, 0.42), (0, 0.42)], 'wood_beam', 7, at=a, r=(90 + q.r.uniform(-3, 3), 0, q.r.uniform(-3, 3)), tint=shade((0.9, 0.85, 0.8), q.r, 0.2), uv='v', cap=False)

def north():
    p = kit.Part('UND_LifeNorth', 402); V = '#5F6F95'
    pr.line(p, at('W3', (1.5, -0.55, 5.0)), at('E3', (-1.6, -0.45, 5.3)), [(0.10, 0.62, 0.72, C5[4], 'shirt'), (0.30, 0.95, 1.05, C5[0], 'sheet'), (0.62, 0.5, 0.86, C5[3], 'trousers'), (0.80, 0.55, 0.66, C5[2], 'shirt')], 0.28, seed=33)
    for a, b, s in ((('W3', (-3.5, -1.5, 8.2)), ('E3', (3.6, -0.9, 9.0)), 0.5), (('W3', (3.7, -1.8, 10.3)), ('E4x', (-3.0, -0.4, 7.4)), 0.7), (('W4', (2.6, -0.55, 3.0)), ('E5', (3.6, -0.5, 5.2)), 0.45), (('W5', (-3.6, -0.5, 2.9)), ('E5', (3.0, -0.5, 5.3)), 0.4), (('W6', (0, -0.6, 3.6)), ('E6', (0.5, -0.6, 4.0)), 0.4)):
        cable(p, at(*a) if a[0] != 'E4x' else shop(a[1]), at(*b) if b[0] != 'E4x' else shop(b[1]), s)
    def w3(q):
        pr.sign(q, (-3.75, -0.15, 2.65), (1, 3), size=0.66); pr.crate(q, (3.2, -0.5, -0.03), (0.7, 0.5, 0.42), (0, 0, 7), open_=False); pr.coil(q, (3.2, -0.5, 0.40), 0.26, 3); pr.barrel(q, (-1.35, -0.42, -0.02), 0.95); pr.bucket(q, (0.2, -0.45, -0.03), 0.95)
        for i in range(4): pr.hang_coil(q, (0.2 + i * 0.62, -0.14, 2.62), 0.20)
        pr.vane(q, (2.2, -1.2, 12.7), 0, -25); pr.sock(q, 'light_window', (2.2, -1.1, 4.3), radius=5.0, intensity=0.4); pr.sock(q, 'plant_moss', (0, -0.6, 2.9)); pr.birdcage(q, (0.65, -1.95, 5.55), 1.0); beam(q, [(0.65, -1.0, 6.17), (0.65, -2.1, 6.2)], 0.05, 0.06, 'metal_dark', c=0.008)
    sub(p, 'W3', w3, 7)
    def e3(q):
        pr.sign(q, (3.75, -0.1, 2.55), (3, 2), size=0.66); pr.crate(q, (0.2, -0.45, -0.03), (0.7, 0.5, 0.36), (0, 0, -6)); pr.crate(q, (0.25, -0.43, 0.34), (0.55, 0.42, 0.3), (0, 0, 9), open_=False); pr.tin_plant(q, (0.3, -0.45, 0.66), 0, 1.2)
        for i in range(9): pr.jar(q, (0.95 + i * 0.16, -0.26, 1.06), 0.2, 0.055, ('#FF9AD0', '#C9A6FF', '#FFB45A')[i % 3], 0.14)
        pr.lantern(q, (-2.2, -0.75, 2.55), 'amber', 'jar', light=(5.0, 0.5), hang=0.2); pr.valve(q, (3.0, -0.42, 1.25)); pr.valve(q, (3.38, -0.38, 1.6)); pr.sock(q, 'steam_joint', (3.2, -0.7, 3.1)); pr.sock(q, 'spark_box', (-3.6, -0.9, 6.4)); pr.sock(q, 'drip_pipes', (3.5, -0.7, 3.0)); pr.sock(q, 'light_violet', (-4.6, 0.6, 2.0), radius=5.0, intensity=0.8); neon_tube(q, (-4.35, 0.5, 2.3))
    sub(p, 'E3', e3, 8)
    def w4(q):  # outside stair up to the pier of the arch, 21 steps, and the bridge keeper's landing
        a, b = (3.35, -0.62, -0.02), (-2.75, -0.62, 4.35); stairs(q, a, b, 0.9, 21, tint=(0.72, 0.74, 0.78)); P = Patch((-4.35, -1.15, 4.36), (-2.7, -1.15, 4.36), (-2.7, 0.75, 4.36), (-4.35, 0.75, 4.36)); deck(q, P, tint=(0.7, 0.72, 0.76))
        for x, y in ((-4.2, -1.0), (-2.85, -1.0), (-4.2, 0.6)): beam(q, [(x, y, -0.2), (x, y, 4.3)], 0.17, 0.17, tint=OLD, side=0.03)
        for y in (-1.0, 0.6): beam(q, [(-4.45, y, 4.22), (-2.6, y, 4.22)], 0.15, 0.18, tint=OLD, ends=(1, 1))
        beam(q, [(-2.85, -1.0, 2.9), (-4.2, -1.0, 4.1)], 0.10, 0.11, tint=OLD); rail(q, [(-2.7, -1.1, 4.4), (-4.3, -1.1, 4.4)], 0.9); r1 = [(3.3, -1.06, 0.1), (0.3, -1.06, 2.2), (-2.7, -1.06, 4.4)]; rail(q, r1, 0.88, every=1.15)
        ladder(q, (-4.0, 0.45, 4.36), (-4.35, 0.35, 7.6), 0.44); v = np.array([(3.6, -1.1, 0), (3.6, -0.15, 0), (-2.7, -0.15, 0), (-2.7, -1.1, 0), (-2.7, -1.1, 4.36), (-2.7, -0.15, 4.36)]); q.collider_mesh('Stair', v, [(0, 3, 2, 1), (0, 1, 5, 4), (0, 4, 3), (1, 2, 5), (2, 3, 4, 5)]); q.collider('Landing', (1.7, 1.9, 0.12), (-3.52, -0.2, 4.26))
        pr.tin_plant(q, (-2.9, -0.95, 4.42), 0, 1.3); pr.lantern(q, (-2.95, -1.35, 3.55), 'amber', 'cage', light=(6.0, 0.55), hang=0.3); pr.barrel(q, (1.7, -0.45, -0.02), 0.9); pr.crate(q, (0.9, -0.5, -0.03), (0.6, 0.5, 0.4), open_=False); pr.sign(q, (3.05, 0.2, 2.5), (0, 1), size=0.6)
        pipe(q, [(2.95, -0.2, -0.1), (2.95, -0.2, 2.35), (2.4, -0.2, 2.62), (-1.0, -0.22, 2.66)], 0.06, 'metal_dark', tint=COOL); pr.vane(q, (2.6, 2.3, 4.35), 0, 60)
    sub(p, 'W4', w4, 9)
    def w5(q):
        pr.tank(q, (-2.9, 5.2, 0), 1.0, 1.5, legs=1.9); pr.tank(q, (3.0, -0.35, 0), 0.55, 1.0, (0.55, 0.62, 0.68), legs=0.55); pipe(q, [(-2.9, 4.2, 2.3), (-2.9, 3.3, 3.75), (-2.9, 0.1, 3.0), (-2.9, -0.65, 2.55), (-2.9, -0.65, 0.75), (-2.9, -0.95, 0.7)], 0.085, 'metal_rust', tint=(0.65, 0.66, 0.72)); pr.valve(q, (-2.9, -0.75, 1.1)); pr.bucket(q, (-2.9, -0.98, -0.02), 1.1); pr.sock(q, 'drip_tap', (-2.9, -0.98, 0.66)); pr.bucket(q, (-0.2, -0.45, -0.02), 1.0, (0.6, 0.75, 0.8)); pr.bucket(q, (0.15, -0.5, -0.02), 0.9); pr.barrel(q, (-0.9, -0.45, -0.02), 1.0)
        pr.sign(q, (-3.7, 0.0, 2.45), (0, 0), size=0.6); pr.sock(q, 'plant_fern', (-3.4, -0.3, 0.05)); pr.sock(q, 'plant_mushroom', (3.8, -0.2, 0.05)); q.collider('Tank', (1.4, 1.2, 1.8), (3.0, -0.35, 0)); q.collider('Tank', (2.2, 2.2, 4.2), (-2.9, 5.2, 0)); pr.vane(q, (3.2, 2.2, 3.7), 0, 10)
        turn(q, [(0.13, -0.8), (0.13, 0.9), (0.17, 0.94, 1), (0.17, 1.0, 1), (0.0, 1.0)], 'metal_rust', 9, at=(1.6, 2.9, 3.4), tint=(0.5, 0.5, 0.56), cap=False); turn(q, [(0.0, 0.34), (0.26, 0.14, 1), (0.25, 0.12), (0, 0.18)], 'metal_rust', 9, at=(1.6, 2.9, 4.4), cap=False); pr.sock(q, 'smoke_pipe', (1.6, 2.9, 4.9))
    sub(p, 'W5', w5, 10)
    def w6(q):
        pr.sign(q, (3.5, 0.1, 2.5), (3, 3), size=0.66); [pr.fish(q, (-0.6 + i * 0.2, -0.42, 2.05), 0.4, ('#8FA5A0', '#A89878')[i % 2], 90) for i in range(6)]; beam(q, [(-0.9, -0.42, 2.15), (0.7, -0.42, 2.18)], 0.05, 0.05, tint=OLD, ends=(1, 1)); [beam(q, [(x, -0.05, 2.2), (x, -0.5, 2.2)], 0.05, 0.06, tint=OLD, ends=(0, 1)) for x in (-0.8, 0.6)]; pr.barrel(q, (2.9, -0.45, -0.02)); pr.barrel(q, (3.5, -0.4, -0.02), 0.85); pr.lantern(q, (-3.2, -0.55, 2.3), 'amber', 'cage', light=(6.5, 0.6)); beam(q, [(-3.2, -0.02, 2.78), (-3.2, -0.65, 2.8)], 0.06, 0.07, 'metal_dark', c=0.01); pr.sock(q, 'smoke_hood', (0, 2.5, 5.0)); q.collider('Barrels', (1.4, 0.8, 0.9), (3.2, -0.4, 0))
        turn(q, [(0.30, -0.9), (0.26, 0.5), (0.32, 0.55, 1), (0.32, 0.64, 1), (0.0, 0.64)], 'brick_soot', 9, at=(1.4, 2.6, 4.4), tint=(0.7, 0.76, 0.86), cap=False)
    sub(p, 'W6', w6, 11)
    def e5(q):
        pr.tank(q, (-1.2, -0.05, 2.9), 0.0001, 0.1, legs=0, lid=False, gauge=False) if False else None; pr.tank(q, (-5.0, 2.0, 0), 0.95, 2.6, (0.55, 0.60, 0.66), legs=0.7); q.collider('Tank', (2.1, 2.1, 4), (-5.0, 2.0, 0)); pr.sign(q, (3.8, -0.1, 2.75), (1, 2), size=0.66)
        pipe(q, [(-5.0, 1.0, 1.3), (-5.0, -0.35, 1.3), (-3.3, -0.35, 1.3), (-3.3, -0.35, 2.55), (3.2, -0.38, 2.62), (3.7, -0.38, 2.1), (3.7, -0.38, -0.1)], 0.10, 'metal_dark', tint=COOL); pr.valve(q, (-3.3, -0.45, 1.7)); pipe(q, [(-3.75, -0.62, 5.4), (-3.75, -0.62, 3.2), (-3.75, -0.2, 2.8), (-3.75, -0.2, -0.1)], 0.07, 'metal_rust', tint=(0.6, 0.6, 0.66)); pr.barrel(q, (0.6, -0.5, -0.02)); pr.barrel(q, (1.25, -0.42, -0.02), 0.85); pr.sack(q, (0.95, -0.95, -0.03), 0.9); pr.lantern(q, (2.4, -0.75, 2.62), 'amber', 'cage', light=(5.5, 0.45), hang=0.2); pr.sock(q, 'steam_valve', (-3.3, -0.55, 1.8)); pr.sock(q, 'plant_fern', (-3.6, -0.3, 0.05))
        for x, k in ((1.0, 0), (1.3, 1), (1.62, 2)): pr.tin_plant(q, (x, -0.68, 3.78), k)
    sub(p, 'E5', e5, 12)
    def e6(q):
        pr.sign(q, (3.5, -0.05, 2.6), (1, 2), size=0.66); box(q, (2.6, 0.7, 0.08), (1.0, -0.42, 0.80), mat='wood_plank', tint=(0.75, 0.74, 0.76)); [beam(q, [(x, -0.65, -0.1), (x, -0.62, 0.8)], 0.11, 0.11, tint=OLD) for x in (-0.15, 2.15)]; pr.bucket(q, (0.2, -0.4, 0.88), 0.7); pr.tin(q, (0.65, -0.45, 0.88)); pr.tin(q, (0.9, -0.4, 0.88), 0.08, 0.14, tint=(0.9, 0.6, 0.5)); pr.birdcage(q, (1.7, -0.45, 0.88), 0.95); pr.sock(q, 'light_window', (1.0, -0.9, 1.5), radius=6.0, intensity=0.55); pr.sock(q, 'sound_hammer', (1, 1, 1.5)); pr.sock(q, 'spark_bench', (0.8, 0.6, 1.2)); pr.crate(q, (3.0, -0.45, -0.03), (0.66, 0.5, 0.42), open_=False)
        q.collider('Bench', (2.7, 0.8, 0.9), (1.0, -0.42, 0)); pr.vane(q, (-1.8, 2.4, 4.7), 0, 40)
    sub(p, 'E6', e6, 13); return p

import alchemy
def shop(q): return tuple((alchemy.at_shop() @ np.array((*q, 1.0)))[:3])
def neon_tube(q, a): x, y, z = a; q.tube([(x, y, z - 0.45), (x, y, z + 0.45)], 0.035, 'glow', seg=6, tint=light(VIOLET, 0.8)); [ring(q, (x, y, z + s * 0.45), (0, 0, 1), 0.035, 0.08, 0.02, 'metal_dark', 7) for s in (-1, 1)]; box(q, (0.05, 0.12, 1.1), (x + 0.07, y, z - 0.55), mat='metal_dark', c=0.01)
