"""Painted grass blades as real little splinters (three sides, so they look right from everywhere): tufts that stand on an edge, fringes that hang over it.
Material turf; in the engine they are drawn with the swaying cloth program, Paint.A = how much a point moves."""
import numpy as np
import bpy, kit

unit = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)

def blades(part, B, D, L, W, F, N, root, tip, sway=0.1, bend=None, light=0.0, form='full'):
    """B foot, D direction, L length, W width, F the side it faces, N normal used for the light, root and tip = tint (all n x ..). bend = offset of the tip."""
    n = len(B); D, F = unit(D), unit(F); S = unit(np.cross(D, F)); F = np.cross(S, D); L, W = np.asarray(L)[:, None], np.asarray(W)[:, None]; bend = np.zeros((n, 3)) if bend is None else bend
    ring = lambda c, k: [c + S * W * 0.5 * k, c + F * W * 0.30 * k, c - S * W * 0.5 * k]
    P = np.stack(ring(B, 1.0) + ring(B + D * L * 0.45 + bend * 0.25, 0.85) + [B + D * L + bend], 1)   # 7 points
    f = np.array({'full': [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (3, 4, 6), (4, 5, 6), (2, 0, 3), (2, 3, 5), (5, 3, 6)], 'spike': [(0, 1, 6), (1, 2, 6), (2, 0, 6)], 'flat': [(0, 2, 5), (0, 5, 3), (3, 5, 6)]}[form]); k = len(f)
    T = (f[None] + np.arange(n)[:, None, None] * 7).reshape(-1, 3); V = P.reshape(-1, 3)
    q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); out = np.einsum('ij,ij->i', q, np.repeat(F, k, 0) if form == 'flat' else V[T].mean(1) - np.repeat(P.mean(1), k, 0)); T[out < 0] = T[out < 0][:, ::-1]
    t = np.array([0, 0, 0, .45, .45, .45, 1.0])[None, :, None]; tint = root[:, None] * (1 - t) + tip[:, None] * t; uv = np.stack([np.repeat(B[:, :1] + B[:, 2:], 7, 1), B[:, 1:2] + t[..., 0] * L], 2).reshape(-1, 2)
    used, T2 = np.unique(T, return_inverse=True); T2 = T2.reshape(T.shape)
    part.mesh(V[used], T2.tolist(), 'turf', uv[T].reshape(-1, 2), (np.repeat(light * np.ones(n), 7) * np.tile(t.ravel(), n))[used], (1, 1, 1), np.repeat(part.r.random(n), k), (np.repeat(sway * np.ones(n), 7) * np.tile(t.ravel() ** 1.5, n))[used], None, tint.reshape(-1, 3)[used])
    part.normals = getattr(part, 'normals', []) + [np.repeat(unit(N), 7, 0)[used]]; part.shade = getattr(part, 'shade', []) + [np.tile([.55, .55, .55, .85, .85, .85, 1.0], n)[used]]; return part

def build(part):
    """Like part.build(), but the light sees one soft tuft instead of single splinters. Call it after kit.finish()."""
    o = part.build(); me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.normals_split_custom_set_from_vertices(np.vstack(part.normals).tolist())
    L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); a = me.color_attributes['Paint'].data; c = np.empty(len(L) * 4, np.float32); a.foreach_get('color', c); c = c.reshape(-1, 4); c[:, 0] = np.concatenate(part.shade)[L]; a.foreach_set('color', c.ravel()); print(f'[grass] {part.name}: {len(me.polygons):,} tris'); return o

def leaves(part, B, D, L, W, N, tint, sway, light=0.0):
    """Small folded leaves, two triangles each: B foot, D direction, N the side they show. sway = weight of the stem where they sit."""
    n = len(B); D = unit(D); S = unit(np.cross(D, N)); L, W = np.asarray(L)[:, None], np.asarray(W)[:, None]; up = unit(np.cross(S, D)); P = np.stack([B, B + D * L * 0.42 + S * W * 0.5 - up * W * 0.16, B + D * L, B + D * L * 0.42 - S * W * 0.5 - up * W * 0.16], 1); V = P.reshape(-1, 3)
    T = (np.array([(0, 1, 2), (0, 2, 3)])[None] + np.arange(n)[:, None, None] * 4).reshape(-1, 3); q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); bad = np.einsum('ij,ij->i', q, np.repeat(N, 2, 0)) < 0; T[bad] = T[bad][:, ::-1]; t = np.array([0, .6, 1.0, .6]); k = tint[:, None] * np.array([.72, .92, 1.0, .92])[None, :, None]
    part.mesh(V, T.tolist(), 'turf', (np.c_[V[:, 0] + V[:, 1], V[:, 2]])[T].reshape(-1, 2), np.repeat(light * np.ones(n), 4) * np.tile(t, n), (1, 1, 1), np.repeat(part.r.random(n), 2), np.repeat(np.asarray(sway) * np.ones(n), 4) + np.tile(t, n) * 0.05, None, np.clip(k.reshape(-1, 3), 0, 1)); part.normals = getattr(part, 'normals', []) + [np.repeat(unit(N), 4, 0)]; part.shade = getattr(part, 'shade', []) + [np.tile([.6, .9, 1.0, .9], n)]; return part

def vine(leaf, stem, P, size=0.45, per=7.0, wide=0.34, seed=1, stiff=1.0, light=0.5, out=None):
    """A leafy vine along the path P (from its root to its free end)."""
    g = kit.rng(seed); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = d[-1]; w = lambda s: np.clip(s / 11, 0, 1) ** 1.4 * 0.8 * stiff; seg = 4
    stem.tube(P, 0.05 * size / 0.45 * (1 - 0.6 * d / L) + 0.015, 'bark', seg=seg, caps=False, vtint=np.full((len(P) * seg, 3), [0.62, 0.66, 0.50]), wear=np.repeat(w(d), seg), rnd=g.random())
    n = int(L * per); s = np.sort(g.uniform(0, 1, n)) ** 0.92 * L; B = np.stack([np.interp(s, d, P[:, k]) for k in range(3)], 1); taper = np.interp(s / L, [0, 0.25, 0.8, 1.0], [0.85, 1.0, 0.72, 0.42]); a = g.uniform(0, 6.283, n); R = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    if out is not None: R = unit(R + out * 0.7)
    D = R * g.uniform(0.35, 1.1, (n, 1)) - [0, 0, 1] * g.uniform(0.35, 1.1, (n, 1)); N = unit(R * 0.9 + [0, 0, 0.75]); C = GREEN[g.choice(4, n, p=[.45, .3, .13, .12])] * g.uniform(0.80, 1.0, (n, 1)) * np.interp(s / L, [0, 1], [1.0, 0.86])[:, None]
    leaves(leaf, B + R * (wide * taper * g.uniform(0.0, 0.7, n))[:, None], D, size * taper * g.uniform(0.7, 1.25, n), size * 0.78 * taper * g.uniform(0.75, 1.2, n), N, C, w(s), light * (g.random(n) < 0.35))

GREEN = np.array([[1.0, 0.97, 0.84], [0.86, 0.92, 0.92], [1.0, 0.92, 0.58], [0.68, 0.82, 0.88]])   # Tint is stored as 0..1; brighter tips come from the edge light (Paint.G)

def along(part, V, w, density, size=1.0, seed=1, stand=1.0, hang=1.0, near=None):
    """Dresses a lip. V = rows of points (row, column, 3) of the lip from turf.lawn, w = amount per column, density(points) = tufts per metre,
    near(points) = True where blades are bent and have all their sides."""
    g = kit.rng(seed); m, n = V.shape[:2]; E = V[6]; step = np.linalg.norm(np.roll(E, -1, 0) - E, axis=1); up = np.array([0, 0, 1.0]); O = unit((V[6] - V[3]) * [1, 1, 0])
    def at(row, col): r0 = np.floor(row).astype(int); f = (row - r0)[:, None]; c0 = np.floor(col).astype(int) % n; c1 = (c0 + 1) % n; h = (col - np.floor(col))[:, None]; q = lambda r: V[r, c0] * (1 - h) + V[r, c1] * h; return q(r0) * (1 - f) + q(np.minimum(r0 + 1, m - 1)) * f, O[c0]
    def spots(k): rate = density(E) * step * k * np.clip(w, 0, 1); c = np.r_[0, np.cumsum(rate)]; q = np.arange(g.uniform(0, 1), c[-1], 1.0) + 0; q = np.clip(q + g.uniform(-0.38, 0.38, len(q)), 0, c[-1] - 1e-6); return np.interp(q, c, np.arange(n + 1))
    # standing tufts: a fan of 4-7 blades, short ones outside
    if stand > 0:
        q = spots(stand); k = g.integers(4, 8, len(q)); i = np.repeat(np.arange(len(q)), k); big = np.clip(g.normal(1.0, 0.28, len(q)), 0.5, 1.7); kind = g.choice(3, len(q), p=[.5, .25, .25]); foot, out = at(g.uniform(2.6, 5.3, len(q)), q); a = g.uniform(0, 6.283, len(i)); r = g.random(len(i)) ** 0.7; d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); lean = 0.25 + 0.55 * r
        B = foot[i] + d * r[:, None] * 0.13 * size - up * 0.05 * size; D = up + d * lean[:, None] + out[i] * g.uniform(0.1, 0.5, len(i))[:, None]; L = size * big[i] * (0.46 - 0.17 * r) * g.uniform(0.75, 1.15, len(i)); C = GREEN[kind][i] * g.uniform(0.92, 1.08, (len(i), 1))
        full = np.zeros(len(i), bool) if near is None else near(B); W = size * g.uniform(0.055, 0.10, len(i)); H = d + 1e-3; N = up * 1.3 + d * 0.35 + out[i] * 0.4; bend = (out[i] * 0.10 + d * 0.12 - up * 0.10) * L[:, None]; e = g.uniform(0.3, 1.0, len(i))
        for q2, form in ((full, 'full'), (~full, 'spike')):
            if q2.any(): blades(part, B[q2], D[q2], L[q2], W[q2] * (1 if form == 'full' else 1.25), H[q2], N[q2], C[q2] * 0.66, C[q2], 0.10, bend[q2], e[q2], form)
    # fringe: locks of grass that lie over the edge, in three rows like shingles. The blades of a lock run together at the tip
    for row, ln, k, shade in ((4.9, 0.50, 0.75, 1.0), (6.4, 0.50, 0.8, 0.86), (7.8, 0.62, 1.1, 0.70)):
        q = spots(hang * k); m5 = g.integers(3, 7, len(q)); i = np.repeat(np.arange(len(q)), m5); x = g.uniform(-1, 1, len(i)); big = np.where(g.random(len(q)) < 0.18, g.uniform(1.4, 2.1, len(q)), g.uniform(0.5, 1.15, len(q))); foot, out = at(np.clip(row + g.uniform(-0.3, 0.3, len(q)), 0, m - 4)[i], q[i]); side = np.cross(up, out); wide = 0.20 * size * big[i] ** 0.5
        B = foot + side * (x * wide)[:, None] + out * (size * g.uniform(0.0, 0.07, len(i)))[:, None] + up * (0.05 * size * (1 - np.abs(x)))[:, None]; L = size * ln * big[i] * (1 - 0.45 * np.abs(x) ** 1.3) * g.uniform(0.8, 1.15, len(i)); swing = g.normal(0, 0.16, len(q))[i]; D = -up + out * (0.5 if row < 5 else 0.16) + side * (0.35 * x + swing)[:, None]; bend = side * (-0.75 * x * wide)[:, None] - up * 0.10 * L[:, None] - out * (0.12 * L)[:, None]
        C = GREEN[g.choice(4, len(q), p=[.45, .3, .12, .13])][i] * shade * g.uniform(0.86, 1.0, (len(i), 1)); blades(part, B, D, L, size * g.uniform(0.07, 0.13, len(i)), out, out + up * 0.75 + side * (0.5 * x)[:, None], C * 0.78, C, 0.06, bend, g.uniform(-0.3, 1.0, len(i)).clip(0) * (shade > 0.8), 'flat')
    return part
