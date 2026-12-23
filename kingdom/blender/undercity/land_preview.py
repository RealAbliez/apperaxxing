"""Quick clay pictures of a mesh while sculpting, without the browser: gap light, soft shade, edge light, flat silhouette."""
import math
import cv2
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

SUN = np.array([-0.305, -0.636, 0.71]); SUN /= np.linalg.norm(SUN)


def view(V, T, az=0.0, el=6.0, dist=1.0, look=None, fov=32.0, size=(420, 620), G=None, rays=10, flat=False, eye=None, vcol=None):
    """One picture (h, w, 3) in 0..255. az 0 = seen from the front (-Y), 90 = from +X. eye overrides az / el / dist."""
    w, h = size; V = np.asarray(V, float); T = np.asarray(T); sc = EmbreeScene(); TriangleMesh(sc, V[T].astype(np.float32)); lo, hi = V.min(0), V.max(0)
    c = (lo + hi) / 2 if look is None else np.asarray(look, float); a, e = math.radians(az), math.radians(el)
    if eye is None: r = np.linalg.norm(hi - lo) / 2 / math.tan(math.radians(fov) / 2) * dist * 0.92; eye = c + r * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    eye = np.asarray(eye, float); f = c - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.0]) if abs(f[2]) < 0.99 else np.array([1.0, 0, 0]); s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f); t = math.tan(math.radians(fov) / 2)
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h * 2); D = f + X[..., None] * t * w / h * s + Y[..., None] * t * u; D = D.reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]; O = np.broadcast_to(eye, D.shape)
    q = sc.run(O.astype(np.float32), D.astype(np.float32), output=True); hit = q['primID'] >= 0; img = np.full((w * h, 3), 58.0); img[:, 1] += 12; img[:, 0] += 14
    if flat: img[:] = 235; img[hit] = 12; return img.reshape(h, w, 3)
    i = np.nonzero(hit)[0]; tr = T[q['primID'][i]]; A, B, C = V[tr[:, 0]], V[tr[:, 1]], V[tr[:, 2]]; N = np.cross(B - A, C - A); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; P = O[i] + D[i] * q['tfar'][i][:, None]; N[np.sum(N * D[i], 1) > 0] *= -1; P = P + N * 0.04
    sh = sc.run(P.astype(np.float32), np.broadcast_to(SUN, P.shape).astype(np.float32)) < 0; lam = np.clip(N @ SUN, 0, 1) * sh; occ = np.zeros(len(P)); rg = np.random.default_rng(0)
    for _ in range(rays):
        d = rg.normal(size=P.shape); d /= np.linalg.norm(d, axis=1)[:, None]; d += N * 1.01; d /= np.linalg.norm(d, axis=1)[:, None]; z = sc.run(P.astype(np.float32), d.astype(np.float32), query='DISTANCE'); occ += np.clip(1 - z / 9.0, 0, 1) ** 0.7
    ao = 1 - occ / max(rays, 1); sky = 0.55 + 0.45 * N[:, 2]; base = np.array([0.62, 0.66, 0.64]); col = base * (lam[:, None] * np.array([0.62, 0.86, 1.0]) * 1.05 + (0.18 + 0.34 * sky * ao)[:, None] * np.array([1.0, 0.92, 0.70]))
    if vcol is not None or G is not None:
        uu, vv = q['u'][i], q['v'][i]; W = np.stack([1 - uu - vv, uu, vv], 1)
        if vcol is not None: col *= np.einsum('ij,ijk->ik', W, np.asarray(vcol)[tr])[:, ::-1]
        if G is not None: g = np.sum(W * np.asarray(G)[tr], 1); col += (np.clip(g - 0.35, 0, 1) * 0.42)[:, None] * (0.35 + 0.65 * ao)[:, None]
    img[i] = np.clip(col, 0, 1) ** (1 / 1.9) * 255; return img.reshape(h, w, 3)


def sheet(path, V, T, views, **k):
    """views = list of dicts for view(); all go side by side into one jpg."""
    ims = [view(V, T, **{**k, **v}) for v in views]; h = max(i.shape[0] for i in ims); ims = [np.pad(i, ((0, h - i.shape[0]), (0, 4), (0, 0))) for i in ims]; cv2.imwrite(path, np.hstack(ims).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); return path
