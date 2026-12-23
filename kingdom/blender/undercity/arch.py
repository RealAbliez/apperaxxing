"""The broken old-kingdom arch over the alley, the rope bridge between its stumps, and what people hung on it."""
from parts import *
import props as pr

CX, CZ = spot(1, 151.4, 0)[:2]          # centre of the alley at the arch
RUIN = (0.82, 0.88, 0.94)

def pier(p, x, top, r, side, w=2.7, d=2.7, broken=True):
    """Square core of big courses with a round shaft on the inner side. side = +1 when the alley is on the +x side."""
    z = -0.6; k = 0
    while z < top:
        h = r.uniform(0.85, 1.15) if z > 0.4 else 1.0; base = 1.16 if k == 0 else 1.07 if k == 1 else 1.0; W, D = w * base, d * base; last = z + h >= top
        cut = [r.uniform(0.38, 0.62), r.uniform(0.38, 0.62)]
        for i, (a, b) in enumerate(((0, cut[0]), (cut[0], 1))):
            for j, (c, e) in enumerate(((0, cut[1]), (cut[1], 1))):
                if last and broken and r.random() < 0.45: continue
                hh = h * (r.uniform(0.45, 1.0) if last and broken else 1.0)
                p.block(((b - a) * W - 0.015, (e - c) * D - 0.015, hh - 0.012), at=(x + (-0.5 + (a + b) / 2) * W, (-0.5 + (c + e) / 2) * D, z), r=(0, 0, r.uniform(-0.8, 0.8)), mat='stone_ruin', bevel=0.075, jitter=0.03, tint=shade(RUIN, r, 0.10), wear=0.35 if k < 2 else 0.1)
        z += h; k += 1
    R = 0.55; xi = x + side * (w / 2 + 0.18)
    if side > 0 or top > 5: p.lathe([(R * 1.5, -0.5), (R * 1.5, 0.45), (R * 1.25, 0.62), (R * 1.3, 0.8), (R, 1.0), (R * 0.97, min(top, 6.2) - 0.75), (R * 1.12, min(top, 6.2) - 0.65), (R * 1.05, min(top, 6.2) - 0.5), (R * 1.55, min(top, 6.2) - 0.05), (R * 1.55, min(top, 6.2) + 0.25)], at=(xi, 0, 0), mat='stone_ruin', seg=16, bevel=0.05, tint=RUIN)
    return p

def rib(p, pts, size, depth, r, tint=RUIN, y=0.0, gap=0.02, seg=1.15, ragged=True):
    """Big wedge stones along a curve in the XZ plane, centred on y."""
    P = kit.resample(smooth_path(np.array(pts, float), 12), seg); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 2], 0 * T[:, 0], T[:, 0]], 1)
    for i in range(len(P) - 1):
        k = 1.0; o = r.uniform(-0.05, 0.05, 2); s = size * r.uniform(0.94, 1.06) / 2; dd = depth * r.uniform(0.95, 1.05) / 2; a, b = P[i] + T[i] * gap / 2, P[i + 1] - T[i + 1] * gap / 2; last = i == len(P) - 2 and ragged
        q = [a - N[i] * s, a + N[i] * s, b + N[i + 1] * s, b - N[i + 1] * s]
        if last: q[2] = q[2] - T[i] * 0.55; q[3] = q[3] + T[i] * 0.1 - N[i] * 0.0
        q = np.array(q) + N[i] * o[0]; f, g = q.copy(), q.copy(); f[:, 1] = y - dd + o[1]; g[:, 1] = y + dd + o[1]
        lo, hi = [f[0], f[3], g[3], g[0]], [f[1], f[2], g[2], g[1]]; c8 = np.array(lo + hi); e = np.cross(c8[1] - c8[0], c8[3] - c8[0]) @ (c8[4] - c8[0]); c8 = c8 if e > 0 else c8[[1, 0, 3, 2, 5, 4, 7, 6]]
        p.hexa(c8, 'stone_ruin', bevel=0.075, tint=shade(tint, r, 0.10), wear=0.15)
    return p

def arch():
    p = kit.Part('UND_Arch', 151); r = rng(12); wx, ex = -4.45, 4.45
    pier(p, wx, 7.3, r, 1); pier(p, ex, 5.7, r, -1)
    out = [(wx + 0.25, 0, 6.5), (wx + 0.55, 0, 8.6), (wx + 1.55, 0, 10.7), (wx + 3.1, 0, 12.2), (0.75, 0, 13.35)]; rib(p, out, 1.45, 2.0, r)
    rib(p, [(x + 0.52 * (0.4 if i == 0 else 1.0), 0, z - 0.95 * (0.2 + 0.2 * i)) for i, (x, _, z) in enumerate(out[:-1])] + [(-0.35, 0, 12.15)], 0.62, 1.05, r, tint=(0.72, 0.78, 0.86), seg=0.85)
    rib(p, [(ex - 0.2, 0, 5.4), (ex - 0.45, 0, 7.3), (ex - 1.25, 0, 9.2)], 1.45, 2.0, r); rib(p, [(ex - 0.75, 0, 5.2), (ex - 1.05, 0, 6.9), (ex - 1.45, 0, 7.9)], 0.62, 1.05, r, tint=(0.72, 0.78, 0.86), seg=0.85)
    # stubs of the vault ribs, north and south, and a few fallen stones
    for x, z, sg, l in ((wx - 0.2, 6.6, -1, 2.4), (wx - 0.3, 6.7, 1, 3.0), (ex + 0.2, 5.1, 1, 1.9)):
        P = [np.array((x + (0.35 * t * (1 if x < 0 else -1)), sg * (0.9 + l * t), z + 2.2 * t - 0.9 * t * t)) for t in np.linspace(0, 1, 4)]
        for a, b in zip(P[:-1], P[1:]): beam(p, [a, b - (b - a) * 0.03], 0.62, 0.78, 'stone_ruin', c=0.06, tint=shade(RUIN, r), ends=(1, 1), step=9, rough=0.03)
    for x, y, z, s, a in ((-2.55, -1.75, 0.0, (1.1, 0.8, 0.62), 25), (3.4, 2.25, 0.0, (1.3, 0.9, 0.7), -20), (2.95, 1.45, 0.02, (0.6, 0.5, 0.4), 50)): p.block(s, at=(x, y, z - 0.12), r=(r.uniform(-9, 9), r.uniform(-9, 9), a), mat='stone_ruin', bevel=0.08, jitter=0.05, tint=RUIN, wear=0.5)
    # shrine: somebody keeps candles in a niche of the west pier
    x0 = wx + 1.35 + 0.02; box(p, (0.85, 0.5, 0.10), (wx - 0.2, -1.55, 1.15), mat='stone_ruin', c=0.03, tint=RUIN); leanto(p, (wx - 0.75, -1.38, 2.35), (wx + 0.35, -1.38, 2.35), 0.55, 0.28, 'sheets', tint=(0.5, 0.5, 0.55), beams=False)
    for i in range(6): q = (wx - 0.5 + i * 0.12, -1.62 + 0.07 * (i % 3), 1.25); h = r.uniform(0.08, 0.24); turn(p, [(0.035, 0), (0.032, h), (0.0, h + 0.005)], 'stone_trim', 7, at=q, tint=fine('#EAD6A8'), calm=(0.4, 0.2, 0.3, 0.3)); turn(p, [(0.0, 0), (0.016, 0.02), (0.0, 0.07)], 'glow', 5, at=(q[0], q[1], q[2] + h), tint=light(AMBER, 0.9))
    pr.sock(p, 'light_amber', (wx - 0.15, -1.85, 1.6), radius=4.5, intensity=0.45)
    for x, y in ((wx + 0.9, -1.0), (ex - 0.8, 1.0)): pr.sock(p, 'plant_fern', (x, y, 0.1)); 
    pr.sock(p, 'plant_moss', (wx + 1.6, 0, 11.4)); pr.sock(p, 'plant_grass', (ex, 0.2, 5.9)); pr.sock(p, 'drip_arch', (-0.4, 0.2, 11.6)); pr.sock(p, 'sound_drip', (0, 0, 3))
    for x, t in ((wx, 7.6), (ex, 6.0)): p.collider('Pier', (3.1, 3.0, t), (x, 0, -0.3))
    bridge(p, r, wx, ex); return p

def bridge(p, r, wx, ex):
    """Planks on two ropes, south side of the arch, from bracket to bracket."""
    y = -2.15; a, b = np.array((wx + 1.0, y, 6.55)), np.array((ex - 0.9, y, 6.15)); W = 0.95; n = 27; sag = 0.55
    for x, z, s in ((wx + 0.1, 6.55, 1), (ex - 0.05, 6.15, -1)):  # brackets on the piers
        P = Patch((x - 1.0, y - 0.62, z), (x + 1.0, y - 0.62, z), (x + 1.0, -1.25, z), (x - 1.0, -1.25, z)); deck(p, P, tint=(0.7, 0.72, 0.76), along='v', width=(0.18, 0.27))
        for q in (-0.75, 0.75): beam(p, [(x + q, -1.1, z - 0.12), (x + q, y - 0.6, z - 0.12)], 0.15, 0.17, ends=(1, 1), tint=OLD); knee(p, (x + q, -1.3, z - 1.4), (x + q, y - 0.35, z - 0.2), w=0.14)
        for yy in (y - 0.5, y + 0.5): beam(p, [(x + s * 0.9, yy, z - 0.1), (x + s * 0.9, yy, z + 1.2)], 0.13, 0.13, ends=(1, 1), tint=OLD)
    t = np.linspace(0, 1, n); C = a + (b - a) * t[:, None] - np.array((0, 0, 1.0)) * (sag * 4 * t * (1 - t))[:, None]
    for i in range(n):
        if i in (9, 18): continue
        T = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]; tilt = math.degrees(math.atan2(T[2], T[0])); box(p, (0.20 * r.uniform(0.85, 1.1), W * r.uniform(0.94, 1.1), 0.045), C[i], (r.uniform(-3, 3), -tilt + r.uniform(-4, 4), r.uniform(-4, 4)), mat='wood_plank', c=0.01, grain='y', tint=shade((0.72, 0.74, 0.78), r, 0.2))
    for sy in (-1, 1):
        o = np.array((0, sy * W * 0.46, 0)); p.tube(C + o - (0, 0, 0.03), 0.028, 'rope', seg=5, caps=False, tint=(0.75, 0.74, 0.72)); H = C + o * 1.06 + np.array((0, 0, 1.0)) * (0.95 - 0.12 * np.sin(np.pi * t))[:, None]; p.tube(H, 0.030, 'rope', seg=5, caps=False, tint=(0.75, 0.74, 0.72))
        for i in range(1, n - 1, 2): p.tube([C[i] + o, H[i]], 0.013, 'rope', seg=4, caps=False, tint=(0.75, 0.74, 0.72))
    for i in range(6): A, B = C[i * n // 6], C[min((i + 1) * n // 6, n - 1)]; p.collider('Bridge', (abs(B[0] - A[0]) + 0.05, W, 0.12), tuple((A + B) / 2 - (0, 0, 0.06)), (0, -math.degrees(math.atan2(B[2] - A[2], B[0] - A[0])), 0))
    pr.lantern(p, (-1.0, y, 5.22), 'amber', 'drum', light=(6.0, 0.45), hang=0.45); pr.sock(p, 'sound_creak', (0, y, 6))

def at_arch(): return mat4((CX, -CZ, 0))
