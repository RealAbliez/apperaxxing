"""Broken and chipped stones for the bridge and the courtyard, cut from a distance field (blender/lib/sculpt.py): real breaks, cracks and hollows,
not only flat cuts. A cut face keeps one clean painted stone; where it is torn, the rock shows (rock_cliff)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_lib import *  # noqa: F403
import sculpt  # noqa: E402

VOX = 0.022


def facets(P, seed, scale=0.42):
    """-1..1, made of flat pieces only: a torn face that breaks along planes, big ones first."""
    g = kit.rng(seed); out = np.zeros(len(P))
    for k, (a, s) in enumerate(((0.62, 1.0), (0.38, 0.52))):
        for _ in range(2): d = g.normal(size=3); d /= np.linalg.norm(d); t = P @ d / (scale * s * g.uniform(0.8, 1.2)) + g.random() * 4; out += a / 2 * (np.abs(np.mod(t, 2) - 1) * 2 - 1)
    return out


def one_stone(mat, w, h, r):
    """UV rectangle inside ONE painted stone, whatever the size of the face, so that no painted joint crosses a real stone."""
    return kit.cell_rect(mat, w, h, r) if mat not in SINGLE else pick_cell(mat, w, h, r)


class Broken(sculpt.Sculpt):
    """A sculpture that remembers where it was torn, so that those faces get rock instead of the painted stone."""
    def __init__(self, lo, hi, voxel=VOX): super().__init__(lo, hi, voxel); self.tears = []; i = np.indices(self.D.shape).reshape(3, -1).T; self.P = self.lo + i * self.h

    def tear(self, n, d, amp=0.10, seed=0, scale=0.42, at=(0, 0, 0), core=True):
        """Everything beyond n.(p - at) = d broke off; the break wanders by amp metres."""
        n = np.asarray(n, float); n /= np.linalg.norm(n); at = np.asarray(at, float); f = lambda P: (P - at) @ n - d - 1.35 * amp * facets(P, seed, scale)
        self.D = np.maximum(self.D, f(self.P).reshape(self.D.shape).astype(np.float32)); self.tears.append(f) if core else None; return self

    def crack(self, path, r=0.022): P = np.asarray(path, float); return self.tube(P, r, op='cut', k=0.006)

    def carve(self, p, mats=('stone_ivory', 'rock_cliff'), tris=300, edge=0.05, m=None, tints=((1, 1, 1), (1, 1, 1)), wear=0.0, focus=None, grain=0, single=True, cell=None, angle=28.0, rnd=None):
        t = kit.Part('t', int(p.r.integers(1e6))); self.add_to(t, mats[0], tris, edge=edge, angle=angle, push=0.35, focus=focus); V = np.vstack(t.V); F = np.array(t.F); C = V[F].mean(1); FN = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); FN /= np.linalg.norm(FN, axis=1)[:, None] + 1e-12
        torn = np.zeros(len(F), bool)
        for f in self.tears: torn |= np.abs(f(C)) < self.h * 1.3
        E = np.concatenate(t.E); lo, hi = V.min(0), V.max(0); size = hi - lo; ax = np.argmax(np.abs(FN), 1); g = grain; r0 = p.r.random() if rnd is None else rnd; M = np.eye(4) if m is None else np.asarray(m)
        N = np.zeros_like(V); np.add.at(N, F.ravel(), np.repeat(FN, 3, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
        for l in (0, 1):
            k = np.nonzero(torn == bool(l))[0]
            if not len(k): continue
            U = np.zeros((len(k), 3, 2)); mat = mats[l]
            for a in range(3):
                q = np.nonzero(ax[k] == a)[0]
                if not len(q): continue
                ua = g if a != g else (g + 1) % 3; va = 3 - a - ua
                for s in (False, True):
                    o = q[(FN[k[q], a] >= 0) == s]
                    if not len(o): continue
                    x, y, w, h = kit.cell_rect(mat, size[ua], size[va], p.r, single=single) if l or (cell is None and not single) else one_stone(mat, size[ua], size[va], p.r) if cell is None else cell; P = V[F[k[o]]]; U[o] = np.stack([x + (P[..., ua] - lo[ua]) / size[ua] * w, y + (P[..., va] - lo[va]) / size[va] * h], -1)
            used, inv = np.unique(F[k], return_inverse=True); w_ = wear(V[used] @ M[:3, :3].T + M[:3, 3], N[used] @ M[:3, :3].T) if callable(wear) else wear
            p.mesh(V[used], inv.reshape(-1, 3).tolist(), mat, U.reshape(-1, 2), E[used], tints[l], np.array(t.fr)[k] * 0.35 + r0 * 0.65 if l else r0, w_, m)
        return p


# ------------------------------------------------------------------ copings and caps with a carved profile
def coping(L, w=0.40, h=0.26, seed=0, chips=1, crack=False, ends=(0, 0), roll=0.055):
    """Saddle-backed coping with a roll along both edges, lying on z = 0, centred on y = 0, L metres along x. ends: 1 = that end is broken off."""
    g = kit.rng(900 + seed); S = Broken((-L / 2 - 0.06, -w - 0.12, -0.06), (L / 2 + 0.06, w + 0.12, h + 0.08)); a = (h - 0.13) / w; N = [(0, 0, -1), (0, 1, 0), (0, -1, 0), (0, a, 1), (0, -a, 1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)]; e = L / 2
    S.convex(N, [0.0, w - 0.02, w - 0.02, 0.115 + a * w, 0.115 + a * w, h, e, e], ((-e, -w, 0), (e, w, h)), round=0.035)
    for s in (-1, 1): S.tube([(-e, s * (w - 0.01), 0.055), (e, s * (w - 0.01), 0.055)], roll, k=0.012); S.tube([(-L, s * (w - 0.045), 0.135), (L, s * (w - 0.045), 0.135)], 0.022, op='cut', k=0.012)
    S.plane((1, 0, 0), e, k=0.03); S.plane((-1, 0, 0), e, k=0.03)
    for i in range(chips):
        s = g.choice([-1, 1]); x = g.uniform(-0.36, 0.36) * L if i else g.choice([-1, 1]) * (e - g.uniform(0.0, 0.12)); S_ = np.array([(np.sign(x) * g.uniform(0.2, 0.9)) if not i else g.uniform(-0.25, 0.25), s, g.uniform(0.25, 0.7)]); S.ellipsoid((x, s * (w + 0.06), g.uniform(0.04, 0.12)), (g.uniform(0.11, 0.20), 0.13, 0.12), r=(g.uniform(-30, 30), 0, g.uniform(-25, 25)), op='cut', k=0.0) if i % 2 else S.tear(S_, w * abs(S_[1]) * 0.0 + (np.array([x, s * w, 0.10]) @ (S_ / np.linalg.norm(S_))) - g.uniform(0.05, 0.10), 0.035, seed + i, 0.22)
    if ends[0]: S.tear((-1, g.uniform(-0.3, 0.3), 0.35), e - 0.16, 0.09, seed + 5, 0.36)
    if ends[1]: S.tear((1, g.uniform(-0.3, 0.3), 0.35), e - 0.16, 0.09, seed + 6, 0.36)
    if crack: x = g.uniform(-0.2, 0.2) * L; c = [(x + g.uniform(-0.06, 0.06) + 0.05 * i, y, 0.115 + a * (w - abs(y)) if abs(y) < w - 0.05 else 0.07) for i, y in enumerate(np.linspace(-w - 0.03, w + 0.03, 6))]; S.crack(np.array(c) - [0, 0, 0.004], 0.021)
    return S


def carved(L, w=0.42, h=0.27, seed=0, corner=None, chips=0, crack=False, ends=(0, 0), voxel=0.017):
    """Coping for the eye: drip, hollow, a fat roll along both edges with a groove behind it, and a low ridge between them. L metres along x, on z = 0,
    centred on y = 0. corner = (end, side): that corner was knocked off. ends: 1 = that end is torn."""
    g = kit.rng(1900 + seed); e = L / 2; S = Broken((-e - 0.06, -w - 0.08, -0.05), (e + 0.06, w + 0.08, h + 0.07), voxel); a = 0.20; t = w - 0.13
    S.convex([(0, 0, -1), (0, 1, 0), (0, -1, 0), (0, a, 1), (0, -a, 1), (1, 0, 0), (-1, 0, 0)], [0, w - 0.035, w - 0.035, h, h, e, e], ((-e, -w, 0), (e, w, h)), round=0.02)
    for s in (-1, 1):
        S.tube([(-L, s * (w + 0.012), 0.082), (L, s * (w + 0.012), 0.082)], 0.036, op='cut', k=0.008); S.tube([(-e, s * (w - 0.052), 0.168), (e, s * (w - 0.052), 0.168)], 0.070, k=0.0)
        S.tube([(-L, s * (t - 0.012), h - a * t + 0.006), (L, s * (t - 0.012), h - a * t + 0.006)], 0.027, op='cut', k=0.006)
    S.plane((1, 0, 0), e, k=0.05); S.plane((-1, 0, 0), e, k=0.05)
    if corner is not None: S.tear((corner[0], corner[1] * 0.85, 0.75), 0.0, 0.035, seed, 0.20, at=(corner[0] * (e - 0.13), corner[1] * (w - 0.10), h - 0.10))
    for i in range(chips): s = g.choice([-1, 1]); x = g.uniform(-0.3, 0.3) * L; S.tear((g.uniform(-0.25, 0.25), s, 0.6), 0.0, 0.03, seed + 9 + i, 0.14, at=(x, s * (w - 0.055), 0.215)) if False else S.ellipsoid((x, s * (w + 0.035), 0.20), (g.uniform(0.10, 0.17), 0.085, 0.10), r=(g.uniform(-25, 25), 0, g.uniform(-15, 15)), op='cut', k=0.0)
    if ends[0]: S.tear((-1, g.uniform(-0.3, 0.3), 0.35), e - 0.14, 0.07, seed + 5, 0.30)
    if ends[1]: S.tear((1, g.uniform(-0.3, 0.3), 0.35), e - 0.14, 0.07, seed + 6, 0.30)
    if crack: x = g.uniform(-0.2, 0.2) * L; y = np.linspace(-w - 0.02, w + 0.02, 8); S.crack(np.c_[x + g.uniform(-0.04, 0.04, 8) + 0.12 * y, y, h - a * np.abs(y) - 0.002], 0.018)
    return S


def cap(w=0.56, h=0.26, seed=0, chip=True, dome=0.10):
    """Square cap of a post, seen from above: a drip roll, a hollow, a low pyramid with a boss; one corner has gone."""
    g = kit.rng(700 + seed); S = Broken((-w - 0.10, -w - 0.10, -0.05), (w + 0.10, w + 0.10, h + dome + 0.10)); a = dome / w
    S.slab((0, 0, 0.055), (2 * w, 2 * w, 0.11), round=0.035); S.slab((0, 0, h / 2), (2 * w - 0.16, 2 * w - 0.16, h), taper=0.97, round=0.03, k=0.02)
    v = w - 0.14; S.convex([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (a, 0, 1), (-a, 0, 1), (0, a, 1), (0, -a, 1), (0, 0, -1)], [v, v, v, v] + [h + dome] * 4 + [-h + 0.05], ((-v, -v, h - 0.06), (v, v, h + dome)), round=0.02, k=0.015)
    q = w - 0.045
    for A, B in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): S.tube([(A[0] * q, A[1] * q, 0.125), (B[0] * q, B[1] * q, 0.125)], 0.024, op='cut', k=0.012)
    if chip: s = g.choice([-1, 1], 2); S.tear((s[0], s[1] * g.uniform(0.6, 1.2), 0.75), 0.0, 0.05, seed, 0.25, at=(s[0] * (w - 0.17), s[1] * (w - 0.17), h - 0.05))
    return S


if __name__ == '__main__':                                                        # contact sheet of the parts: --view castles/dev/broken.glb
    kit.reset(); p = kit.Part('DEV', 1); moss = lambda V, N: np.clip(N[:, 2], 0, 1) ** 3 * np.clip(0.25 + 0.7 * kit.noise(V * 1.3, 3), 0, 0.6)
    for i, (L, c, k, e) in enumerate(((1.5, 1, False, (0, 0)), (1.7, 2, True, (0, 0)), (1.2, 2, False, (1, 0)), (1.6, 3, True, (0, 1)))): coping(L, seed=i, chips=c, crack=k, ends=e).carve(p, ('stone_trim', 'rock_cliff'), 420, 0.035, kit.mat4((i % 2 * 2.0, -(i // 2) * 1.3, 0)), wear=moss)
    for i in range(2): cap(seed=i).carve(p, ('stone_trim', 'rock_cliff'), 420, 0.035, kit.mat4((i * 1.6, 1.4, 0)), wear=moss)
    p.build(); kit.finish(dist=1.5); kit.export('castles/dev/broken.glb')
