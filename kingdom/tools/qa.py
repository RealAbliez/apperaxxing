"""Craft check for raw models: stretched paint, pieces that touch nothing, double faces that will flicker, inside-out or broken geometry.

    /opt/kingdom/venv/bin/python tools/qa.py .build/castles/corner_tower.glb [.build/castles/gatehouse.glb ...] [--top 6]

Files given together are judged together, so pieces of one may rest on pieces of the other. Positions are three.js metres relative to the model's
anchor (x, y up, z). It finds candidates, not verdicts: look at the spot before you change anything (rubble may float on purpose)."""
import math, sys, time
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from trimesh.ray.ray_pyembree import RayMeshIntersector

FREE_UV = ('rock_cliff', 'bone_plaster', 'glow', 'glass', 'cloth_royal', 'door_royal', 'stone_frieze', 'sign_atlas', 'water', 'leaf', 'moss')


def load(paths):
    V, F, U, mat, names, n = [], [], [], [], [], 0
    for path in paths:
        s = trimesh.load(path, process=False, force='scene')
        for node in s.graph.nodes_geometry:
            M, g = s.graph[node]; m = s.geometry[g]
            if not hasattr(m, 'faces') or node.startswith('COL_') or g.startswith('COL_') or not len(m.faces): continue
            name = getattr(getattr(m.visual, 'material', None), 'name', '') or '?'; uv = getattr(m.visual, 'uv', None)
            if name not in names: names.append(name)
            V.append(trimesh.transform_points(m.vertices, M)); F.append(np.asarray(m.faces) + n); U.append(np.zeros((len(m.vertices), 2)) if uv is None else np.asarray(uv)); mat.append(np.full(len(m.faces), names.index(name))); n += len(m.vertices)
    return np.vstack(V), np.vstack(F), np.vstack(U), np.concatenate(mat), names


def spots(P, w, top, text=None):
    """The heaviest places, one per 1.5 m cell."""
    if not len(P): return ''
    key = np.floor(P / 1.5).astype(int); u, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); s = np.bincount(inv, w); out = []
    for i in np.argsort(-s)[:top]: k = np.nonzero(inv == i)[0]; c = np.average(P[k], axis=0, weights=w[k] + 1e-9); out.append(f'({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f})' + (f' {text(k)}' if text else ''))
    return '; '.join(out)


def main():
    a = sys.argv[1:]; top = int(a[a.index('--top') + 1]) if '--top' in a else 6; paths = [x for x in a if x.endswith('.glb')]; t0 = time.time(); V, F, U, mat, names = load(paths)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; cr = np.cross(B - A, C - A); two = np.linalg.norm(cr, axis=1); area = two / 2; N = cr / np.maximum(two, 1e-20)[:, None]; cen = (A + B + C) / 3; good = area > 1e-9
    size = V.max(0) - V.min(0); print(f'{len(F):,} triangles, {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} m, {len(names)} materials: ' + ', '.join(f'{n} {np.sum(mat == i):,}' for i, n in enumerate(names)))
    if not np.isfinite(V).all(): print('  BROKEN  not-a-number positions')
    if (~good).sum() > 0.002 * len(F): print(f'  slivers   {(~good).sum():,} triangles without area')
    # --- paint stretch: 1 metre of surface must be about 1 metre of texture in both directions
    e = np.linalg.norm(B - A, axis=1); x = np.sum((C - A) * (B - A), 1) / np.maximum(e, 1e-12); y = two / np.maximum(e, 1e-12); du, dv = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]
    j1 = du / np.maximum(e, 1e-9)[:, None]; j2 = (dv - j1 * x[:, None]) / np.maximum(y, 1e-9)[:, None]; p, q, r = np.sum(j1 * j1, 1), np.sum(j2 * j2, 1), np.sum(j1 * j2, 1); d = np.sqrt(np.maximum((p - q) ** 2 / 4 + r * r, 0)); hi, lo = np.sqrt((p + q) / 2 + d), np.sqrt(np.maximum((p + q) / 2 - d, 0))
    wide = two / np.maximum(e + np.linalg.norm(C - B, axis=1) + np.linalg.norm(A - C, axis=1), 1e-9) > 0.07  # the narrow sides of raised stones may smear a little
    for i, n in enumerate(names):
        if n.startswith(FREE_UV): continue
        m = (mat == i) & good; total = area[m].sum(); bad = m & ((hi > 1.6) | (lo < 0.6)) & wide
        if area[bad].sum() > 0.02 * total and area[bad].sum() > 0.05: print(f'  stretch   {n}: {100 * area[bad].sum() / total:.0f} % of its area is squeezed or stretched (scale {np.median(lo[bad]):.2f} to {np.median(hi[bad]):.2f}). ' + spots(cen[bad], area[bad], top))
        flat = m & (hi < 1e-5) & (area > 1e-4)
        if area[flat].sum() > 0.01 * total: print(f'  no paint  {n}: {100 * area[flat].sum() / total:.0f} % has no texture coordinates')
    # --- connected pieces
    _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel(); T = w[F]; nv = w.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (nv, nv))); comp = lab[T[:, 0]]; _, comp = np.unique(comp, return_inverse=True); comp = comp.ravel(); nc = comp.max() + 1
    vol = np.bincount(comp, np.sum(A * np.cross(B, C), 1) / 6); edges = np.sort(np.stack([T, np.roll(T, -1, 1)], 2).reshape(-1, 2), 1); ue, ei, cnt = np.unique(edges, axis=0, return_inverse=True, return_counts=True); openc = np.bincount(np.repeat(comp, 3), cnt[ei.ravel()] != 2, nc) == 0; ca = np.bincount(comp, area)
    inv = openc & (vol < -1e-6); order = np.argsort(comp, kind='stable'); first = np.searchsorted(comp[order], np.arange(nc)); mid = np.stack([np.bincount(comp, cen[:, k] * area) for k in range(3)], 1) / np.maximum(ca, 1e-12)[:, None]; nm = lambda c: names[mat[order[first[c]]]]
    if inv.any(): print(f'  inside out {inv.sum()} closed pieces: ' + spots(mid[inv], ca[inv], top, lambda k: nm(np.nonzero(inv)[0][k[0]])))
    ray = RayMeshIntersector(trimesh.Trimesh(V, F, process=False)); rng = np.random.default_rng(1)
    # --- double faces: another surface within 3 mm, facing the same way, of a different piece
    n = min(400_000, int(area.sum() / 0.02) + len(F)); pick = np.r_[np.arange(len(F)), rng.choice(len(F), n, p=area / area.sum())]; b = rng.dirichlet((1, 1, 1), len(pick)); b[:len(F)] = 1 / 3; b = b * 0.94 + 0.02; P = np.einsum('ij,ijk->ik', b, V[F[pick]]); ok = good[pick]; pick, P = pick[ok], P[ok]
    tri, ri, loc = ray.intersects_id(P + N[pick] * 0.02, -N[pick], multiple_hits=True, max_hits=4, return_locations=True); src = pick[ri]; dist = np.sum((P[ri] - loc) * N[src], 1); z = (tri != src) & (comp[tri] != comp[src]) & (np.abs(dist) < 0.003) & (np.sum(N[tri] * N[src], 1) > 0.995)
    if z.any():
        hit = np.unique(ri[z]); share = len(hit) / len(P); wt = np.ones(z.sum()) * 0.02; print(f'  flicker   about {z.sum() * area.sum() / max(n, 1):.2f} m2 of double faces less than 3 mm apart ({share * 100:.2f} % of samples): ' + spots(loc[z], wt, top, lambda k: f'{names[mat[src[z][k[0]]]]} on {names[mat[tri[z][k[0]]]]}'))
    # --- pieces that touch nothing: rays along edges and short rays from corners must meet another piece
    es = np.unique(np.c_[np.repeat(comp, 3), edges], axis=0); s = rng.permutation(len(es)); es = es[s]; o = np.argsort(es[:, 0], kind='stable'); es = es[o]; rank = np.arange(len(es)) - np.searchsorted(es[:, 0], es[:, 0]); es = es[rank < 160]; at = np.zeros((nv, 3)); at[w] = V; g1, g2 = at[es[:, 1]], at[es[:, 2]]; D = g2 - g1; L = np.linalg.norm(D, axis=1); k = L > 1e-6
    O, X, R, S = [g1[k] - D[k] / L[k, None] * 0.03], [D[k] / L[k, None]], [L[k] + 0.06], [es[k, 0]]
    for ax in range(3):
        for sg in (-1, 1): v = np.zeros((k.sum(), 3)); v[:, ax] = sg; O.append(g1[k]); X.append(v); R.append(np.full(k.sum(), 0.08)); S.append(es[k, 0])
    O, X, R, S = np.vstack(O), np.vstack(X), np.concatenate(R), np.concatenate(S); tri, ri, loc = ray.intersects_id(O, X, multiple_hits=True, max_hits=6, return_locations=True); touch = (np.linalg.norm(loc - O[ri], axis=1) < R[ri]) & (comp[tri] != S[ri]); i, j = S[ri][touch], comp[tri][touch]
    ng, grp = connected_components(coo_matrix((np.ones(len(i)), (i, j)), (nc, nc)), directed=False); ga = np.bincount(grp, ca, ng); main_g = np.argmax(ga); loose = np.nonzero(grp != main_g)[0]; g = np.unique(grp[loose])
    if len(g):
        gc = np.array([np.average(mid[grp == q], axis=0, weights=ca[grp == q] + 1e-9) for q in g]); print(f'  loose     {len(g)} groups touch nothing of the main body ({len(loose)} pieces, {ga[g].sum():.1f} m2): ' + spots(gc, ga[g], top, lambda k: nm(np.nonzero(grp == g[k[0]])[0][0]) + f' {ga[g[k[0]]]:.2f} m2'))
    print(f'  checked in {time.time() - t0:.1f} s')


main()
