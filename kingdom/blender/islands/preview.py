"""Fast look at raw triangles without exporting anything: sun, shadow, violet shade, open sky. For judging shapes only.

    import preview
    preview.sheet('shots/tmp/islands/a.jpg', [(V, T, 'rock'), (V2, T2, 'turf')], ['hero', 's_down', (pos, look, fov)])
Meshes are in Blender metres relative to an anchor (default: the hero anchor); cameras come from layout.json or are given in three.js metres."""
import json, math, os, sys, time
import cv2
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LAYOUT = json.load(open(os.path.join(ROOT, 'src', 'world', 'layout.json')))
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)])
ALBEDO = {'rock': lin('#A8937F'), 'turf': lin('#6E9A40'), 'bark': lin('#73594A'), 'stone': lin('#DCCBA8'), 'iron': lin('#5B5A5C'), 'water': lin('#CFE8E6'), 'gold': lin('#C9973F')}
SUN = np.array([-0.9, -0.3, 0.31]); SUN /= np.linalg.norm(SUN)


def _smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def camera(c):
    if isinstance(c, str): q = LAYOUT['cameras'][c]; return q['pos'], q['look'], q['fov']
    return c

def render(meshes, cam, size=(960, 540), anchor=(0, 300, 0), flat=False, ao=6, edges=True):
    W, H = size; pos, look, fov = camera(cam); b = lambda p: np.array([p[0] - anchor[0], -(p[2] - anchor[2]), p[1] - anchor[1]], float); P, L = b(pos), b(look)
    tri = np.concatenate([np.asarray(m[0])[np.asarray(m[1])] for m in meshes]).astype(np.float32); kind = np.concatenate([np.full(len(m[1]), i) for i, m in enumerate(meshes)]); FN = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); FN /= np.linalg.norm(FN, axis=1)[:, None] + 1e-12
    alb = np.array([ALBEDO.get(m[2] if len(m) > 2 else 'rock', ALBEDO['rock']) for m in meshes]); sc = EmbreeScene(); TriangleMesh(sc, tri); tone = np.concatenate([np.asarray(m[3], float) if len(m) > 3 else np.ones((len(m[1]), 3)) for m in meshes])
    f = L - P; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f); t = math.tan(math.radians(fov) / 2); X, Y = np.meshgrid((np.arange(W) + 0.5) / W * 2 - 1, 1 - (np.arange(H) + 0.5) / H * 2)
    D = f + X[..., None] * t * W / H * r + Y[..., None] * t * u; D /= np.linalg.norm(D, axis=2)[..., None]; D = D.reshape(-1, 3).astype(np.float32); O = np.broadcast_to(P.astype(np.float32), D.shape).copy(); h = sc.run(O, D, output=1); hit = h['primID'] >= 0
    sky = np.array([0.36, 0.55, 0.55]) * (1 - _smooth(-0.1, 0.5, D[:, 2:3])) * 1.15 + np.array([0.17, 0.36, 0.42]) * _smooth(-0.1, 0.5, D[:, 2:3]); low = _smooth(0.0, -0.12, D[:, 2:3]); sky = sky * (1 - low) + low * np.array([0.42, 0.33, 0.50]); deep = _smooth(-0.35, -0.8, D[:, 2:3]); sky = sky * (1 - deep) + deep * np.array([0.03, 0.075, 0.085])
    if flat: img = np.where(hit[:, None], 0.02, 0.8) * np.ones(3)
    else:
        img = sky.copy(); i = np.nonzero(hit)[0]; pr = h['primID'][i]; N = FN[pr]; Q = O[i] + D[i] * h['tfar'][i, None]; back = np.sum(N * D[i], 1) > 0; N = np.where(back[:, None], -N, N); Q = Q + N * 0.05; ndl = N @ SUN; sh = sc.run(Q.astype(np.float32), np.broadcast_to(SUN.astype(np.float32), Q.shape).copy(), query='OCCLUDED') < 0
        lit = (_smooth(-0.08, 0.10, ndl) * 0.56 + _smooth(0.34, 0.60, ndl) * 0.44) * sh; g = np.random.default_rng(1); occ = np.ones(len(i))
        if ao:
            occ[:] = 0; T1 = np.cross(N, np.where(np.abs(N[:, 2:]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])); T1 /= np.linalg.norm(T1, axis=1)[:, None]; B1 = np.cross(N, T1)
            for _ in range(ao): a, e = g.uniform(0, 6.283, len(i)), g.uniform(0, 1, len(i)); s = np.sqrt(e); d = T1 * (s * np.cos(a))[:, None] + B1 * (s * np.sin(a))[:, None] + N * np.sqrt(1 - e)[:, None]; k = sc.run(Q.astype(np.float32), d.astype(np.float32), query='DISTANCE'); occ += np.clip(1 - k / 14, 0, 1)
            m = np.zeros(W * H, np.float32); w = m.copy(); m[i] = 1 - occ / ao; w[i] = 1; m, w = [cv2.GaussianBlur(q.reshape(H, W), (0, 0), 2.2).ravel() for q in (m, w)]; occ = np.clip(m[i] / (w[i] + 1e-6), 0, 1)
        up, dn, side = np.maximum(N[:, 2:], 0), np.maximum(-N[:, 2:], 0), 1 - np.abs(N[:, 2:]); amb = up * [0.52, 0.58, 0.68] + side * [0.43, 0.40, 0.53] + dn * [0.45, 0.35, 0.29]; shade = 1 - _smooth(0, 0.45, lit)[:, None]; hue = lin('#6D6C9A'); hue = hue / (hue @ [0.2126, 0.7152, 0.0722]); la = amb @ [0.2126, 0.7152, 0.0722]
        amb = amb * (1 - 0.36 * shade) + 0.36 * shade * la[:, None] * hue; o = occ[:, None]; amb = amb * (lin('#6D6C9A') * 0.62 * (1 - o) + o); A = alb[kind[pr]] * tone[pr]; c = A * (np.array([1.16, 1.02, 0.60]) * lit[:, None] * 1.0 + amb)
        z = h['tfar'][i]; hz = 1 - np.exp(-z * 0.0009)[:, None]; c = c * (1 - hz) + hz * np.array([0.42, 0.40, 0.48]); img[i] = c
    img = (np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(H, W, 3); return img[..., ::-1]

def sheet(path, meshes, cams, cols=2, **k):
    t = time.time(); path = path if os.path.isabs(path) else os.path.join(ROOT, path); os.makedirs(os.path.dirname(path), exist_ok=True); I = [render(meshes, c, **k) for c in cams]
    while len(I) % cols: I.append(np.zeros_like(I[0]))
    cv2.imwrite(path, np.vstack([np.hstack(I[i:i + cols]) for i in range(0, len(I), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(f'[preview] {path} {time.time() - t:.1f}s')
