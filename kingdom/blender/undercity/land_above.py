"""What the town looks like from the island: a map of the light in the streets and of the sun that falls through the gap.

    python blender/undercity/land_above.py        (after land_city.py data, 20 s)
-> land_above.png   RGB = sqrt(light / RANGE) one metre above the street, with houses in the way
-> land_sun.png     R = sunlight on the ground with the shadow of the Bearer, G = how built-up the place is, B = up to which height (20 m = 1) a place lies in the shadow of its neighbours
Both cover SIZE x SIZE metres around the middle of the basin; row 0 = north. The engine only uses them when the camera is above the town.
"""
import json, math, sys
sys.path[:0] = ['/home/user/apperaxxing/kingdom/blender/lib', '/home/user/apperaxxing/kingdom/blender/undercity']
import numpy as np, cv2, trimesh, numba as nb
import kit, land_plan as lp, land_kit as lk
OUT = '/home/user/apperaxxing/kingdom/public/assets/undercity/'; RAW = '/home/user/apperaxxing/kingdom/.build/undercity/'
SIZE, N, RANGE = 300.0, 1024, 4.0; X0, Z0 = lp.BX - SIZE / 2, 130 - SIZE / 2; S = N / SIZE; px = lambda P: (np.asarray(P, float) - (X0, Z0)) * S
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)])
CORE = dict(amber=lin('#FFD08A'), green=lin('#C6FF8A'), magenta=lin('#FF9AD0')); FALL = dict(amber=lin('#FF8E32'), green=lin('#35D06A'), magenta=lin('#D52C8C'))
LAY = kit.__dict__.get('LAYOUT') or json.load(open('/home/user/apperaxxing/kingdom/src/world/layout.json')); SH = LAY['shafts']

@nb.njit(parallel=True, cache=True)
def splat(occ, X, Y, R, seed):
    """Light of one lamp of soft size: how much of it reaches each pixel around it (0..1, no falloff)."""
    n = int(R) + 2; x0, y0 = int(X) - n, int(Y) - n; out = np.zeros((2 * n, 2 * n), np.float32); H, W = occ.shape
    for j in nb.prange(2 * n):
        for i in range(2 * n):
            x, y = x0 + i, y0 + j
            if x < 0 or y < 0 or x >= W or y >= H: continue
            d = math.hypot(x - X, y - Y)
            if d > R: continue
            s = 0.0
            for k in range(6):
                a = k * 1.047 + seed; ax, ay = X + math.cos(a) * 3.4, Y + math.sin(a) * 3.4; m = max(2, int(d)); ok = 1.0
                for q in range(m):
                    f = q / m; u, v = int(ax + (x - ax) * f), int(ay + (y - ay) * f)
                    if 0 <= u < W and 0 <= v < H and occ[v, u] and q > 3: ok = 0.0; break
                s += ok
            out[j, i] = s / 6
    return x0, y0, out

@nb.njit(parallel=True, cache=True)
def shadow_height(hgt, who, dx, dz, slope, reach):
    """How high the shadow of other houses reaches at every pixel. (dx, dz) = one pixel towards the light, slope = metres the ray climbs per pixel."""
    H, W = hgt.shape; out = np.zeros((H, W), np.float32)
    for j in nb.prange(H):
        for i in range(W):
            m = 0.0
            for k in range(1, reach):
                u, v = int(i + dx * k + 0.5), int(j + dz * k + 0.5)
                if u < 0 or v < 0 or u >= W or v >= H: break
                if who[v, u] == who[j, i]: continue
                q = hgt[v, u] - k * slope
                if q > m: m = q
            out[j, i] = m
    return out

def pools():
    """[(x, z, radius m, strength, colour)]: about thirty places where people meet. They are what the eye finds from three hundred metres."""
    r = kit.rng(33); P = [(x, z, 15 if c == 'amber' else 13, 2.3 if c == 'amber' else 1.3, c) for x, z, R, c in lp.SQUARES]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(lp.STREET, axis=0), axis=1))]
    for i, q in enumerate(np.arange(4, d[-1], 11.5)): P.append((np.interp(q, d, lp.STREET[:, 0]) + r.uniform(-1, 1), np.interp(q, d, lp.STREET[:, 1]), r.uniform(9, 13), (2.6 if i % 2 else 1.3) * r.uniform(0.85, 1.2), 'amber'))
    for l, w, b in lp.LANES:
        if b < 0.6: continue
        for x, z in kit.resample(l, 5.0):
            if math.hypot(x - lp.BX, z - 130) > 98 or min(math.hypot(x - p[0], z - p[1]) for p in P) < 26 or lp.dist([(x, z)], lp.ALLEY)[0] < 12: continue
            P.append((x, z, r.uniform(8, 12), r.uniform(1.5, 2.6), 'amber'))
    return P

def main():
    plan = json.load(open(OUT + 'land_city.json')); import land_city_plan as lc
    occ = np.zeros((N, N), np.uint8)
    hgt, who = np.zeros((N, N), np.float32), np.zeros((N, N), np.int32)
    for ih, (v, x, y, z, yaw, s) in enumerate(plan['houses']):
        c, sn = math.cos(yaw), math.sin(yaw)
        for P, wx, wy, wa in lk.wings(lc.PLAN[v]):
            w, d = P['F'][0]['x'], P['F'][0]['y']; ca, sa = math.cos(math.radians(wa)), math.sin(math.radians(wa)); C = [((wx + a * w * ca - b * d * sa) * s, (wy + a * w * sa + b * d * ca) * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = np.round(px([(x + a * c - b * sn, z - a * sn - b * c) for a, b in C])).astype(np.int32)
            cv2.fillPoly(occ, [Q], 1); h_ = (P['z'] + P['rise'] * 0.55) * s + y; q = np.zeros((N, N), np.uint8); x0, y0 = np.maximum(Q.min(0) - 1, 0); x1, y1 = Q.max(0) + 2; sub = q[y0:y1, x0:x1]; cv2.fillPoly(sub, [Q - (x0, y0)], 1); hgt[y0:y1, x0:x1] = np.where(sub > 0, np.maximum(hgt[y0:y1, x0:x1], h_), hgt[y0:y1, x0:x1]); who[y0:y1, x0:x1] = np.where(sub > 0, ih + 1, who[y0:y1, x0:x1])
    lp.refine()
    for x, z, yaw, _ in lp.market(): c, sn = math.cos(yaw), math.sin(yaw); cv2.fillPoly(occ, [np.round(px([(x + a * 1.5 * c + b * 0.8 * sn, z - a * 1.5 * sn + b * 0.8 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])).astype(np.int32)], 1)
    g = np.stack(np.meshgrid((np.arange(N) + 0.5) / S + X0, (np.arange(N) + 0.5) / S + Z0), -1); da = lp.dist(g[280:780, 500:720].reshape(-1, 2), lp.ALLEY).reshape(500, 220); zz = g[280:780, 500:720, 1]
    occ[280:780, 500:720] |= ((da > 2.4) & (da < 8) & (zz > 122) & (zz < 188)).astype(np.uint8)          # Tallow Row
    L = np.zeros((N, N, 3), np.float32); PO = pools()
    def add(x, z, R, k, c, i, soft):
        X, Y = px((x, z)); x0, y0, v = splat(occ, X, Y, R * S, i * 1.7); n = v.shape[0]; yy, xx = np.mgrid[0:n, 0:n]; d = np.hypot(xx + x0 - X, yy + y0 - Y) / S; f = v * k / (1 + (d / soft) ** 2) * np.clip(1 - d / R, 0, 1) ** 1.3
        m = np.clip(f / 3.2, 0, 1)[..., None]; col = f[..., None] * (FALL[c] * (1 - m) + CORE[c] * m); a, b = max(0, -y0), max(0, -x0); e, h = min(n, N - y0), min(n, N - x0)
        if e > a and h > b: L[y0 + a:y0 + e, x0 + b:x0 + h] += col[a:e, b:h]
    for i, (x, y, z, c, k, R, yaw) in enumerate(plan['lamps']): add(x + 0.55 * math.sin(yaw), z + 0.55 * math.cos(yaw), 7.5, 0.55 * k, c, i, 1.5)
    for i, (x, z, R, k, c) in enumerate(PO): add(x, z, R, k, c, i, 0.36 * R)
    hx, hz = lp.HAND; [add(hx + 15 * math.cos(a), hz + 15 * math.sin(a), 8, 0.7, 'amber', i, 2.0) for i, a in enumerate(np.radians((35, 90, 145, 200, 250, 300)))]
    add(hx + 0.6, hz + 5.5, 13, 1.3, 'green', 3, 3.5)
    L = cv2.GaussianBlur(L, (0, 0), 1.0)
    # ---- the sun through the gap in the clouds: patches on the ground, and the Bearer's shadow across the biggest one
    sun = np.zeros((N, N), np.float32); top, bot = np.array(SH[0]['top'], float), np.array(SH[0]['bottom'], float); D = np.array([0.08, -1, -1.35]);   # a little steeper and straighter than the beam itself, so that the open hand reads
    mid = np.array([hx, hz]) + np.array([1.0, -33.0]); t = np.array([D[0], D[2]]) / math.hypot(D[0], D[2]); n_ = np.array([-t[1], t[0]])
    q = g - mid; ns = kit.noise(np.stack([g[..., 0].ravel() / 9, g[..., 1].ravel() / 9, 0 * g[..., 0].ravel()], 1), 5).reshape(N, N); e = np.hypot((q @ t) / 36, (q @ n_) / 25) + ns * 0.18; sun = np.clip((1.04 - e) / 0.16, 0, 1)
    for s_ in SH[1:]: b = np.array(s_['bottom'])[[0, 2]]; e = np.linalg.norm(g - b, axis=-1) / (s_['r1'] * 1.25) + ns * 0.3; sun = np.maximum(sun, np.clip((1.05 - e) / 0.25, 0, 1) * 0.8)
    sc = trimesh.load(RAW + 'land_bearer.glb'); shade = np.zeros((N * 2, N * 2), np.uint8)
    for name, m in sc.geometry.items():
        for node in sc.graph.geometry_nodes[name]:
            if node.startswith(('COL', 'SKT')) or 'Pool' in node: continue
            V = trimesh.transform_points(m.vertices, sc.graph[node][0]); P = np.round(px(np.stack([V[:, 0] + D[0] * V[:, 1], V[:, 2] + D[2] * V[:, 1]], 1)) * 2).astype(np.int32); print(node, len(m.faces), V.min(0).round(1), V.max(0).round(1))
            keep = V[m.faces][:, :, 1].min(1) > 1.0
            for f in P[m.faces[keep]]: cv2.fillConvexPoly(shade, f, 255)
    shade = cv2.GaussianBlur(cv2.resize(shade, (N, N), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), 0.8); sun *= 1 - shade * 0.94
    built = np.clip(cv2.GaussianBlur(occ.astype(np.float32), (0, 0), 3.2) * 1.6, 0, 1)
    l = np.array([-0.50, 0.60]); q_ = math.hypot(*l); low = cv2.GaussianBlur(shadow_height(hgt, who, l[0] / q_, l[1] / q_, 0.95 / S, 90), (0, 0), 0.9) / 20.0      # the soft light of the opening comes from the south-west
    enc = lambda a: np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    cv2.imwrite(OUT + 'land_above.png', enc(np.sqrt(np.clip(L / RANGE, 0, 1)))[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); cv2.imwrite(OUT + 'land_sun.png', np.stack([enc(low), enc(built), enc(sun)], -1), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    json.dump([[round(float(v), 2) if not isinstance(v, str) else v for v in p] for p in PO], open(OUT + 'land_pools.json', 'w'), separators=(',', ':')); print('pools', len(PO), 'light max', L.max())
    a = enc(np.sqrt(np.clip(L / RANGE, 0, 1)))[..., ::-1].copy(); a[occ > 0] = (70, 60, 50); b = np.stack([enc(built * 0.4)] * 2 + [enc(sun)], -1); cv2.imwrite('/home/user/apperaxxing/kingdom/shots/tmp/landmarks/r1/map.jpg', np.hstack([a, b]))

if __name__ == '__main__': main()
