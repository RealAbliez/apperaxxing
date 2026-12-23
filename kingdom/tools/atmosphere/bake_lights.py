#!/usr/bin/env python3
"""
Bakes all small lights of the undercity, with soft occlusion and one coloured bounce, into a 3D texture for the engine.

  /opt/kingdom/venv/bin/python tools/atmosphere/bake_lights.py                      all of .build/undercity/*.glb
  /opt/kingdom/venv/bin/python tools/atmosphere/bake_lights.py a.glb b.glb          only these files
  The houses, lamps and windows of public/assets/undercity/land_city.json are added when it exists (--plan "" leaves them out).
  options: --box x0,z0,x1,z1 (only lamps in here; the streets one can walk through)  --out public/assets/atmosphere/lights.bin  --cell 0.5  --rays 6  --max 3.4 (million voxels; the cell grows to fit)

Reads raw GLBs in place (anchor 0,0,0). Lights are nodes called SKT_light_<colour>_<nn> with extras radius and intensity; the
colours come from src/core/lights.ts. COL_ meshes are ignored. Run it again whenever the geometry or a lamp has changed.
Lights that are placed in the engine but missing here still work: the engine adds them at start-up, without occlusion.

File: 'KLIT', uint32 length of the JSON header, header, gzip( rgba bytes: sqrt(light / range), sky visibility | rgb bytes: main direction ).
"""
import argparse
import glob
import gzip
import json
import os
import re
import struct
import sys
import time

import numba as nb
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom
from scipy.spatial import cKDTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
RANGE = 6.0            # must match lightvolume.ts
LAMP = 0.42            # nothing closer than this to a light casts a shadow: that is the lantern itself
# linear reflectance for the bounce, by material name
ALBEDO = {'stone_ruin': (.10, .13, .14), 'bone_plaster': (.36, .34, .28), 'cobble_wet': (.06, .07, .08), 'mud': (.06, .055, .05), 'wood_plank': (.16, .09, .06), 'wood_beam': (.13, .07, .05),
          'metal_rust': (.26, .08, .03), 'metal_dark': (.05, .06, .07), 'copper_green': (.05, .17, .13), 'brick_soot': (.16, .08, .06), 'plaster_grime': (.26, .20, .15), 'shingle_scrap': (.12, .08, .06),
          'cloth_patch': (.28, .20, .14), 'moss': (.10, .15, .05), 'sign_atlas': (.28, .20, .12), 'glass_window': (.2, .15, .1)}


def srgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def light_colours():
    src = open(f'{ROOT}/src/core/lights.ts').read(); block = src[src.index('LIGHT_COLORS'):]; block = block[:block.index('};')]
    return {k: srgb(v) for k, v in re.findall(r"(\w+): '(#[0-9A-Fa-f]{6})'", block)}


# ------------------------------------------------------------------ reading GLBs

def node_matrix(n):
    if n.matrix: return np.array(n.matrix, float).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.rotation or (0, 0, 0, 1)
    M[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    M[:3, :3] = M[:3, :3] * np.array(n.scale or (1, 1, 1)); M[:3, 3] = n.translation or (0, 0, 0); return M


def read_glb(path, colours):
    """World-space triangles, their reflectance, and the lights."""
    import pygltflib
    return read_nodes(pygltflib.GLTF2().load(path), colours)


def read_nodes(g, colours):
    blob = g.binary_blob(); tris, alb, lights = [], [], []
    kinds = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def data(i):
        a = g.accessors[i]; v = g.bufferViews[a.bufferView]; k = kinds[a.componentType]; n = width[a.type]; o = (v.byteOffset or 0) + (a.byteOffset or 0); step = v.byteStride or 0
        if step and step != n * np.dtype(k).itemsize:
            raw = np.frombuffer(blob, np.uint8, count=step * (a.count - 1) + n * np.dtype(k).itemsize, offset=o); idx = np.arange(a.count)[:, None] * step + np.arange(n * np.dtype(k).itemsize)
            return raw[idx].copy().view(k).reshape(a.count, n)
        return np.frombuffer(blob, k, count=a.count * n, offset=o).reshape(a.count, n)

    def walk(i, parent):
        n = g.nodes[i]; M = parent @ node_matrix(n); name = n.name or ''
        if name.startswith('COL_'): return
        m = re.match(r'SKT_light_([a-z]+)', name)
        if m:
            e = n.extras or {}; s = float(np.cbrt(abs(np.linalg.det(M[:3, :3]))))
            lights.append((*M[:3, 3], *colours.get(m[1], colours['amber']), float(e.get('radius', 7)) * s, float(e.get('intensity', 1)) * s))
        if n.mesh is not None:
            for p in g.meshes[n.mesh].primitives:
                if p.mode not in (None, 4): continue
                v = data(p.attributes.POSITION).astype(np.float64) @ M[:3, :3].T + M[:3, 3]; f = data(p.indices).ravel().astype(int) if p.indices is not None else np.arange(len(v))
                mat = (g.materials[p.material].name or '').split('.')[0] if p.material is not None else ''
                if mat == 'glow': continue
                t = v[f].reshape(-1, 3, 3); tris.append(t); alb.append(np.broadcast_to(np.array(ALBEDO.get(mat, (.14, .12, .11))), (len(t), 3)))
        for c in n.children or []: walk(c, M)

    for i in g.scenes[g.scene or 0].nodes: walk(i, np.eye(4))
    return (np.concatenate(tris) if tris else np.zeros((0, 3, 3))), (np.concatenate(alb) if alb else np.zeros((0, 3))), lights


def read_plan(path, houses, colours):
    """The city that landmarks.ts builds at start-up: simple houses as shade, street lamps and windows as light. Offsets as in lamps() there."""
    import pygltflib
    plan = json.load(open(path)); g = pygltflib.GLTF2().load(houses); part = {}
    for i, n in enumerate(g.nodes):
        m = re.match(r'H(\d+)_FAR$', n.name or '')
        if m:
            keep = g.scenes[g.scene or 0].nodes; g.scenes[g.scene or 0].nodes = [i]; part[int(m[1])] = read_nodes(g, colours)[:2]; g.scenes[g.scene or 0].nodes = keep
    tris, alb = [], []
    for v, x, y, z, yaw, s in plan['houses']:
        if int(v) not in part: continue
        t, a = part[int(v)]; c, k = np.cos(yaw), np.sin(yaw); tris.append(t @ (np.array([[c, 0, k], [0, 1, 0], [-k, 0, c]]).T * s) + np.array([x, y, z])); alb.append(a)
    L = [(x + np.sin(w) * 0.55, y + 2.7, z + np.cos(w) * 0.55, *colours[c], r, k) for x, y, z, c, k, r, w in plan['lamps']]
    L += [(x, y, z, *colours['window' if c == 'amber' else c], 5.5, 0.7) for x, y, z, c in plan['windows']]
    return (np.concatenate(tris) if tris else np.zeros((0, 3, 3))), (np.concatenate(alb) if alb else np.zeros((0, 3))), L


# ------------------------------------------------------------------ rays

class Rays:
    def __init__(self, tri):
        from embreex import rtcore_scene as rs
        from embreex.mesh_construction import TriangleMesh
        self.scene = rs.EmbreeScene(); self.mesh = TriangleMesh(self.scene, tri.astype(np.float32)); self.count = 0

    def blocked(self, o, d, far):
        """True where something lies between the origin and far."""
        if not len(o): return np.zeros(0, bool)
        self.count += len(o); return np.asarray(self.scene.run(o.astype(np.float32), d.astype(np.float32), dists=np.maximum(far, 1e-3).astype(np.float32), query='OCCLUDED')) != -1

    def hit(self, o, d, far):
        """Distance (far if nothing) and triangle (-1 if nothing)."""
        self.count += len(o); r = self.scene.run(o.astype(np.float32), d.astype(np.float32), dists=np.full(len(o), far, np.float32), output=True); return np.asarray(r['tfar']), np.asarray(r['primID'])


def sphere(n, rng):
    """Even directions, turned at random."""
    i = np.arange(n) + 0.5; z = 1 - 2 * i / n; a = np.pi * (1 + 5 ** 0.5) * i; r = np.sqrt(1 - z * z); q, _ = np.linalg.qr(rng.normal(size=(3, 3)))
    return np.stack([r * np.cos(a), r * np.sin(a), z], 1) @ q


def falloff(d, R, k):
    return np.clip(1 - (d / R) ** 2, 0, 1) ** 2 * k / (0.6 + d * d * 0.16)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='*'); ap.add_argument('--out', default=f'{ROOT}/public/assets/atmosphere/lights.bin'); ap.add_argument('--cell', type=float, default=0.5)
    ap.add_argument('--rays', type=int, default=6); ap.add_argument('--max', type=float, default=3.4); ap.add_argument('--box', default='-17,86,50,228'); ap.add_argument('--plan', default=f'{ROOT}/public/assets/undercity/land_city.json'); ap.add_argument('--bounce', type=float, default=1.0); a = ap.parse_args(); t0 = time.time()
    log = lambda m: print(f'{time.time() - t0:5.1f}s  {m}', flush=True)
    files = a.files or sorted(f for f in glob.glob(f'{ROOT}/.build/undercity/*.glb') if not f.endswith('land_houses.glb')); colours = light_colours(); tris, alb, lights = [], [], []
    for f in files:
        if f.endswith('.npz'): z = np.load(f); t, c, l = z['tri'], z['albedo'], [tuple(x) for x in z['lights']]   # for tests
        else: t, c, l = read_glb(f, colours)
        tris.append(t); alb.append(c); lights += l; log(f'{os.path.basename(f)}: {len(t)} triangles, {len(l)} lights')
    houses = f'{ROOT}/.build/undercity/land_houses.glb'
    if a.plan and os.path.exists(a.plan) and os.path.exists(houses):
        t, c, l = read_plan(a.plan, houses, colours); tris.append(t); alb.append(c); lights += l; log(f'city plan: {len(t)} triangles, {len(l)} lights')
    x0, z0, x1, z1 = map(float, a.box.split(',')); lights = [l for l in lights if x0 < l[0] < x1 and z0 < l[2] < z1]
    if not lights: sys.exit('No SKT_light_ sockets found: nothing to bake.')
    tri = np.concatenate(tris); alb = np.concatenate(alb); L = np.array(lights, float); rng = np.random.default_rng(5); rays = Rays(tri)

    # ---- grid around the lights
    reach = np.minimum(L[:, 6], 7.0)[:, None]; lo = (L[:, :3] - reach).min(0); hi = (L[:, :3] + reach).max(0); lo[1] = max(lo[1], tri[..., 1].min() - 0.5 if len(tri) else lo[1])
    cell = a.cell
    while np.prod(np.ceil((hi - lo) / cell)) > a.max * 1e6: cell *= 1.1
    dim = (np.ceil((hi - lo) / cell / 2) * 2).astype(int); nx, ny, nz = dim; log(f'grid {nx} x {ny} x {nz}, cell {cell:.2f} m, {np.prod(dim) / 1e6:.2f} M voxels, {len(L)} lights')
    ax = [lo[k] + (np.arange(dim[k]) + 0.5) * cell for k in range(3)]
    P = np.stack(np.meshgrid(ax[2], ax[1], ax[0], indexing='ij'), -1)[..., ::-1].reshape(-1, 3)          # order z, y, x like the texture
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(normal, axis=1) * 0.5; normal /= np.maximum(area[:, None] * 2, 1e-9)

    # ---- which voxels are inside something: most of the first surfaces they see are back sides
    near = np.zeros(len(P), bool); reachable = cKDTree(L[:, :3]).query(P, distance_upper_bound=float(L[:, 6].max()))[0] < np.inf; near[reachable] = True
    idx = np.flatnonzero(near); back = np.zeros(len(idx)); D = sphere(8, rng)
    for d in D:
        t, h = rays.hit(P[idx], np.broadcast_to(d, (len(idx), 3)), 12.0); back += (h >= 0) & ((normal[np.maximum(h, 0)] @ d) > 0)
    solid = np.zeros(len(P), bool); solid[idx[back >= 4]] = True; log(f'{solid.sum() / len(P) * 100:.0f} % of the voxels are inside something')

    # ---- direct light, several rays per lamp so edges are soft
    rgb = np.zeros((len(P), 3)); vec = np.zeros((len(P), 3)); tree = cKDTree(P); jit = sphere(a.rays, rng) * 0.24
    for x, y, z, r, g, b, R, k in L:
        q = np.array([x, y, z]); i = np.asarray(tree.query_ball_point(q, R), int); i = i[~solid[i]]
        if not len(i): continue
        seen = np.zeros(len(i))
        for j in jit:
            d = q + j - P[i]; m = np.linalg.norm(d, axis=1); seen += ~rays.blocked(P[i], d / m[:, None], m - LAMP)
        d = q - P[i]; m = np.linalg.norm(d, axis=1); w = falloff(m, R, k) * seen / a.rays; c = np.array([r, g, b]); rgb[i] += w[:, None] * c; vec[i] += d / np.maximum(m, 0.3)[:, None] * (w * (c @ [.3, .6, .1]))[:, None]
    log(f'direct light, {rays.count / 1e6:.1f} M rays so far')

    # ---- one bounce: light every surface near a lamp, then let coarse voxels look around
    gather = np.zeros((len(P), 3))
    if a.bounce > 0 and len(tri):
        mid = tri.mean(1); close = np.all((mid > lo - 2) & (mid < hi + 2), axis=1); ids = np.flatnonzero(close & (area > 1e-6)); p = area[ids] / area[ids].sum(); pick = rng.choice(ids, size=60000, p=p); u, v = rng.random((2, len(pick))); s = np.sqrt(u)
        sp = tri[pick, 0] * (1 - s)[:, None] + tri[pick, 1] * (s * (1 - v))[:, None] + tri[pick, 2] * (s * v)[:, None]; sn = normal[pick]; E = np.zeros((len(sp), 3)); st = cKDTree(sp)
        for x, y, z, r, g, b, R, k in L:
            q = np.array([x, y, z]); i = np.asarray(st.query_ball_point(q, R), int)
            if not len(i): continue
            d = q - sp[i]; m = np.linalg.norm(d, axis=1); d /= m[:, None]; cos = (sn[i] * d).sum(1); f = cos > 0; i, d, m, cos = i[f], d[f], m[f], cos[f]
            vis = ~rays.blocked(sp[i] + sn[i] * 0.03, d, m - LAMP); E[i] += (falloff(m, R, k) * cos * vis)[:, None] * np.array([r, g, b])
        out = E * alb[pick]; half = dim // 2; c2 = [lo[k] + (np.arange(half[k]) + 0.5) * cell * 2 for k in range(3)]; Q = np.stack(np.meshgrid(c2[2], c2[1], c2[0], indexing='ij'), -1)[..., ::-1].reshape(-1, 3)
        lit = np.flatnonzero(cKDTree(L[:, :3]).query(Q, distance_upper_bound=float(L[:, 6].max()) + 3)[0] < np.inf); acc = np.zeros((len(Q), 3)); way = np.zeros((len(Q), 3)); D = sphere(36, rng)
        for d in D:
            t, h = rays.hit(Q[lit], np.broadcast_to(d, (len(lit), 3)), 14.0); f = (h >= 0) & ((normal[np.maximum(h, 0)] @ d) < 0); k = lit[f]
            if not len(k): continue
            _, nn = st.query(Q[k] + d * t[f][:, None], k=4, workers=-1); e = out[nn].mean(1); acc[k] += e; way[k] += d * (e @ [.3, .6, .1])[:, None]
        s = 2.4 * a.bounce / len(D); up = lambda q: zoom(q.reshape(half[2], half[1], half[0], 3), (2, 2, 2, 1), order=1, mode='nearest', grid_mode=True).reshape(-1, 3)
        gather = up(acc * s); vec += up(way * s); log(f'bounce, {rays.count / 1e6:.1f} M rays so far')
    rgb += gather

    # ---- how much of the opening in the clouds is visible
    lay = json.load(open(f'{ROOT}/src/world/layout.json'))['levels']; c, r0, top = lay['cloudHole']['center'], lay['cloudHole']['radius'], lay['cloudTop']
    half = dim // 2; c2 = [lo[k] + (np.arange(half[k]) + 0.5) * cell * 2 for k in range(3)]; Q = np.stack(np.meshgrid(c2[2], c2[1], c2[0], indexing='ij'), -1)[..., ::-1].reshape(-1, 3); sky = np.zeros(len(Q)); full = np.zeros(len(Q)); n = 28
    for i in range(n):
        t, q = 2.39996 * i, r0 * np.sqrt((i + 0.5) / n); goal = np.array([c[0] + np.cos(t) * q, top, c[1] + np.sin(t) * q]); d = goal - Q; m = np.linalg.norm(d, axis=1); d /= m[:, None]; w = np.maximum(d[:, 1], 0); full += w; sky += w * ~rays.blocked(Q, d, m)
    sky = zoom((sky / np.maximum(full, 1e-6)).reshape(half[2], half[1], half[0]), 2, order=1, mode='nearest', grid_mode=True); log(f'sky visibility, {rays.count / 1e6:.1f} M rays in all')

    # ---- walls must not bleed black or light: solid voxels take the value of the nearest open one, then a light blur over open ones only
    shape = (nz, ny, nx); solid = solid.reshape(shape); near = distance_transform_edt(solid, return_distances=False, return_indices=True) if solid.any() else None; open_ = (~solid).astype(float)
    def clean(q):
        q = q.reshape(shape + (-1,)); w = gaussian_filter(open_, 0.55); out = np.stack([gaussian_filter(q[..., k] * open_, 0.55) / np.maximum(w, 1e-3) for k in range(q.shape[-1])], -1)
        return out[near[0], near[1], near[2]] if near is not None else out
    rgb = clean(rgb); vec = clean(vec); sky = clean(sky)[..., 0]
    vec = vec / np.maximum((rgb @ [.3, .6, .1])[..., None], 1e-4); colour = np.concatenate([np.sqrt(np.clip(rgb / RANGE, 0, 1)), np.clip(0.10 + 0.90 * sky, 0, 1)[..., None]], -1)
    body = (colour * 255 + 0.5).astype(np.uint8).tobytes() + (np.clip(vec, -1, 1) * 127.5 + 127.5).astype(np.uint8).tobytes()
    head = json.dumps({'min': lo.round(3).tolist(), 'size': (dim * cell).round(3).tolist(), 'dim': dim.tolist(), 'range': RANGE, 'lights': L[:, :3].round(3).tolist()}, separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); packed = gzip.compress(body, 6)
    with open(a.out, 'wb') as f: f.write(b'KLIT' + struct.pack('<I', len(head)) + head + packed)
    log(f'{a.out}: {os.path.getsize(a.out) / 1024:.0f} KB, {len(body) / 1e6:.1f} MB in memory')


if __name__ == '__main__':
    main()
