"""The brush map every shader shares: overlapping dabs, each with one random value per channel.
R threshold that breaks up light edges, G value variation, BA tilt of the dab. Linear, wrapping, one tile = 2.4 m close up."""
from common import *


def brush_map(n=1024, seed=7):
    out = np.zeros((n, n, 4), F)
    for k in range(2):                                              # the same strokes twice: RGB first, then the fourth channel
        c = Canvas(1.0, seed=seed, n=n); r = c.r; c.rgb[:] = .5
        for dx, dy, L, W, sp, op in ((.060, .034, .25, .080, 18, 1.), (.066, .036, .21, .066, 22, .97), (.085, .048, .17, .050, 28, .97)):
            x, y = c.spots(dx, dy); m = len(x); ang = 18 * c.at(c.noise(.35, 3), x, y); v = r.random((m, 4)).astype(F); v[:, 2:] = np.clip(.5 + r.normal(0, .24, (m, 2)), 0, 1); a = ang + r.normal(0, sp, m) + 180 * (r.random(m) < .5)
            kw = dict(op=op, dry=r.uniform(.05, .45, m), rag=r.uniform(.25, .65, m), bristles=r.integers(6, 10, m), streak=.045, soft=1.1, bend=r.uniform(-.14, .14, m)); q = v[:, :3] if k == 0 else np.repeat(v[:, 3:], 3, 1)
            c.paint(x, y, a, L * r.uniform(.6, 1.4, m), W * r.uniform(.6, 1.5, m), q, **kw)
        if k == 0: out[..., :3] = c.rgb
        else: out[..., 3] = c.rgb[..., 0]
    for ch in (0, 1):                                               # equal share of every value, so a threshold cuts exactly that much area
        f = out[..., ch].ravel(); o = np.empty(f.size, F); o[np.argsort(f, kind='stable')] = np.linspace(0, 1, f.size, dtype=F); out[..., ch] = o.reshape(n, n) * .85 + out[..., ch] * .15
    return np.round(np.clip(out, 0, 1) * 255).astype(np.uint8)
