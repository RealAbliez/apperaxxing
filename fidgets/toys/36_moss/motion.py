from fidgetkit import *
SECONDS = 5
V = chosen(__file__); R = V["ball_r"]; SQ = json.loads(Path(__file__).with_name("optimum.json").read_text())["best"]["squash_percent"] / 100
def squeeze(t): return SQ * keys(t, [(0, 0), (.3, 0), (1.3, 1), (1.8, 1), (4.4, 0, "out"), (5, 0)])
def deform(body, v, t):                                # flat where the fingers press, and hardly any bulge, because the lattice folds into its own holes
    e = squeeze(t); w = v.copy(); x = v[:, 0]; lim = R * (1 - e); a = np.abs(x); g = np.where(a > 0, np.minimum(a * (1 - .55 * e), lim - 1.2 * np.exp(-np.maximum(a - lim * .6, 0) / 9)), 0); w[:, 0] = np.sign(x) * np.where(e > 1e-6, a + (g - a) * min(1, e / .05), a); w[:, 1] *= 1 + .10 * e; w[:, 2] *= 1 + .08 * e; return w
def fingers(t):
    x = R * (1 - squeeze(t)) + .3 - 1.2 * min(1, squeeze(t) / .05) * .2; return [{"name": n, "tip": [s * x, y, z], "dir": [-s, 0, -.12], "r": 9} for n, s, y, z in (("thumb", 1, 0, R - 4), ("finger", -1, 9, R - 2), ("middle", -1, -9, R - 6))]
