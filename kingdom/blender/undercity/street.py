"""Ground of Tallow Row: wavy cobbles, gutter, old paving slabs, planks, puddle sheets."""
from parts import *

def frame_at():
    P = K_PATH; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; return P, T
from parts import _PATH as K_PATH

def height(x, z, t):
    """three.js x, z and distance from the centre line (west positive)."""
    q = np.stack([np.asarray(x, float), np.asarray(z, float), 0 * np.asarray(x, float)], 1); a = np.abs(t)
    return -0.05 * (1 - np.clip(a / 2.2, 0, 1) ** 2) - 0.075 * np.exp(-(t + 0.15) ** 2 / 0.05) + 0.045 * noise(q * 0.45, 7) + 0.02 * noise(q * 1.3, 9)

def ground():
    p = kit.Part('UND_Ground', 7); P, T = frame_at(); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P0 = P[0] - T[0] * 6; P1 = P[-1] + T[-1] * 6
    s = np.linspace(-6, d[-1] + 6, 190); X = np.stack([np.interp(s, np.r_[-6, d, d[-1] + 6], np.r_[P0[i], P[:, i], P1[i]]) for i in (0, 2)], 1); Tn = np.gradient(X, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; Nn = np.stack([Tn[:, 1], -Tn[:, 0]], 1)
    t = np.r_[-9, -7, -5.5, np.linspace(-4.4, -0.8, 11), np.linspace(-0.6, 0.35, 9), np.linspace(0.6, 4.4, 12), 5.5, 7, 9]; V = X[:, None] + Nn[:, None] * t[None, :, None]; tt = np.broadcast_to(t, V.shape[:2]).ravel(); V = V.reshape(-1, 2); h = height(V[:, 0], V[:, 1], tt); W = np.stack([V[:, 0], -V[:, 1], h], 1); n = len(t)
    F = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(s) - 1) for j in range(n - 1)]; A = W[list(F[0])]; F = F if np.cross(A[1] - A[0], A[2] - A[0])[2] > 0 else [f[::-1] for f in F]
    UV = np.stack([np.repeat(s, n), tt], 1); p.mesh(W, F, 'cobble_wet', [tuple(UV[i]) for f in F for i in f], tint=(0.9, 0.94, 1.0), rnd=0.5, wear=np.clip(0.45 * np.exp(-((np.abs(tt) - 2.6) / 0.9) ** 2) + 0.35 * np.exp(-(tt + 0.15) ** 2 / 0.08), 0, 1))
    p.collider('Ground', (26, 82, 1.0), (32, -154, -1.03)); return p
