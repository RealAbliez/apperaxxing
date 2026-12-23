"""Caelhold: ivory stone, trim, paving, slate and gold. One function per texture layer; each returns (canvas, output options)."""
from common import *


def masonry(name, seed, bases, w, light, dark, crev, drift=(), grad=(.42, .40), rad=(.02, .055), wob=.010, chips=.10, under='#7b6a74', under2='#a08a7a',
            st=((.17, .085, .42, .13, 10, .9, 1.0, .45), (.21, .10, .40, .12, 16, .75, .85, .6)), jw=(.012, .030), jop=(.30, .85), miss=.18, bottom=(.03, .055), top=(.014, .028),
            topn=(1, 3), leftn=(1, 2), topop=(.55, .95), pil=(.035, .02), ang=0, basej=(.014, .003, .08), before=None, spread2=0, laid=.45, slant=0., heart=0., hatch=None, streak=.022, cut=None, j=(.016, .0045)):
    """Painted stones on the cells of patterns.json. st = stroke passes (dx, dy, L, W, spread, opacity, inside, thickness)."""
    c = Canvas(size(name), seed=seed); r = c.r; t = c.cells(cells(name), radius=rad, wobble=wob, chips=chips); c.t = t
    base = jitter(r, pick(r, t.n, bases, w), *basej); D = base[t.id]
    mid = np.stack([t.C[:, 0] + t.C[:, 2] / 2, t.C[:, 1] + t.C[:, 3] / 2], 1)
    for i, (col, amt, per) in enumerate(drift):                              # hue drifts from stone to stone, never inside one stone: patches in a stone look like camouflage
        q = c.noise(per, 20 + i, 2); D = mix(D, col, amt * sstep(.12, .85, .85 * c.at(q, mid[:, 0], mid[:, 1])[t.id] + .15 * q))
    b = t.b + c.noise(.5, 3) * .08 + slant * (.5 - t.a); D = mix(D, light, grad[0] * sstep(.45, 1.05, b)); D = mix(D, dark, grad[1] * sstep(.45, -.1, b)); D = mix(D, dark, heart * sstep(.06, .26, t.sd)); c.base = base
    if cut: D = planes(c, t, D, light, dark, **cut)
    A = np.broadcast_to(np.asarray(ang, F), (t.n,)) + r.normal(0, spread2, t.n); A = A[t.id].astype(F)
    c.fill(under); wash(c, mix(np.broadcast_to(hexc(under), D.shape), under2, .5 + .5 * c.noise(.6, 9)), c.size / 18, c.size / 40, c.size / 8, c.size / 33, op=.7)
    c.under(D, laid, sstep(.004, .016, t.sd))
    if before: before(c, t, D)
    for dx, dy, L, W, sp, op, ins, h in st: form(c, D, dx, dy, L, W, ang=A, spread=sp, op=op, inside=ins, h=h, hatch=hatch, streak=streak, j=j)
    edges(c, t, 'bottom', shade(base, -.10, 1.15), W=bottom, inset=.004, op=(.25, .5), dry=(.2, .5), spread=2.5)
    edges(c, t, 'right', shade(base, -.09, 1.1), W=(bottom[0] * .8, bottom[1] * .9), inset=.004, count=(1, 2), op=(.2, .45), spread=3)
    joints(c, t, np.stack([hexc(x) for x in crev]), W=jw, op=jop, miss=miss)
    edges(c, t, 'top', mix(shade(base, .09), light, .6), W=top, inset=.010, count=topn, op=topop)
    edges(c, t, 'left', mix(shade(base, .08), light, .5), W=(top[0] * .9, top[1] * .85), inset=.010, count=leftn, op=(.4, .85))
    c.M += pillow(t, *pil); c.cav = sstep(-.012, .028, t.sd); return number(c, t), t


def stone_ivory():
    c, t = masonry('stone_ivory', 3, ['#DCCBA8', '#E2D2AE', '#D3BF9B', '#DEC4A4', '#CDBFAC', '#DDCBA0'], [4, 2.5, 2, 1.5, 1.4, 1.2], '#EFDDBB', '#AE9379', ['#6A5C6E', '#75606a', '#5f546c'],
                   drift=[('#EAD7A6', .26, 1.5), ('#B9AFB6', .42, 1.6), ('#E0BD9E', .28, 1.1)], basej=(.014, .0022, .07), laid=.60,
                   st=((.15, .09, .34, .14, 9, .9, 1.0, .5), (.20, .11, .30, .13, 10, .75, .9, .7)), under='#7b6a74', hatch=[14, -30, 40], streak=.011, j=(.012, .003), cut=dict(k=.20))
    r = c.r; x, y = c.spots(.34, .22); m = (r.random(len(x)) < .55) & (c.at(t.sd, x, y) > .05); n = m.sum()                   # a few confident dabs of half-tone and butter inside the stones
    c.paint(x[m], y[m], r.normal(0, 16, n), r.uniform(.22, .46, n), r.uniform(.07, .13, n), jitter(r, mix(c.base[c.at(t.id, x, y)[m].astype(int)], pick(r, n, ['#BFA582', '#C7AFA0', '#F0DDB4', '#B9AFB6'], [3, 1.5, 2, 1]), .24), .010, .003), op=r.uniform(.4, .75, n), dry=.45, rag=.8, clip=c.at(c.ids, x, y)[m], bristles=9, h=.8)
    cracks(c, [(*r.uniform(0, 4, 2), r.choice([20, 70, 110, 160]) + r.normal(0, 12)) for _ in range(6)], '#6A5C6E', '#F3E4C6')
    return c, {}

def stone_trim():
    c, t = masonry('stone_trim', 5, ['#E8D8B6', '#EDE0C2', '#E2D0AE', '#E6D2B6', '#DDD3C0'], [4, 2, 2, 1, 1], '#FBF0D8', '#C9B190', ['#7A6877', '#8a7680', '#6d6070'],
                   drift=[('#F0E0B4', .25, 1.6), ('#C9C3C4', .38, 1.7), ('#E8C9AC', .22, 1.2)], grad=(.35, .30), rad=(.015, .035), wob=.006, chips=.05, under='#a08d8c', under2='#b8a490',
                   st=((.17, .10, .36, .16, 8, .9, 1.0, .4), (.24, .15, .32, .15, 9, .6, .95, .5)), jw=(.012, .024), jop=(.3, .7), miss=.22, pil=(.03, .012), basej=(.010, .003, .06), laid=.80, hatch=[22, -34, 58], streak=.009, j=(.010, .0025), cut=dict(k=.26, count=2),
                   top=(.022, .040), topop=(.6, .95), leftn=(1, 2), bottom=(.03, .055))
    pits(c, t, .45, '#A8927F', '#FBF0D8'); return c, {}

def paving_ivory():
    """Flagstones: every slab one tone out of four, a light upper left edge, a slightly darker heart, few scratches."""
    c, t = masonry('paving_ivory', 11, ['#CDBD9D', '#C0AF90', '#B2A187', '#C4B093'], [3, 3, 2, 2], '#E6D7B6', '#93836F', ['#5B5560', '#5B5560', '#615c62', '#66596a'],
                   drift=[('#D3BF94', .20, 1.7), ('#A39A9E', .26, 1.5)], grad=(.26, .16), rad=(.03, .08), wob=.012, chips=.16, under='#5d5660', under2='#6f6a5c',
                   st=((.17, .11, .36, .17, 9, .9, 1.0, .45), (.26, .16, .32, .15, 10, .5, .95, .6)), jw=(.014, .034), jop=(.45, .9), miss=.08, bottom=(.03, .06), top=(.022, .042), topn=(2, 3), leftn=(2, 3), topop=(.6, .95), pil=(.05, .022),
                   spread2=20, laid=.85, basej=(.006, .002, .05), slant=.55, heart=.15, hatch=[0, 48, -40], streak=.010, j=(.011, .003), cut=dict(k=.24, count=2))
    pits(c, t, .5, '#8A7A70', '#E6D7B6')
    r = c.r; m = sstep(.020, -.01, t.sd) * sstep(.05, .6, c.noise(.9, 41, 2)); dabs(c, '#6F8438', .045, .075, .035, 0, 80, op=.8, where=m, j=(.05, .012), h=.8); dabs(c, '#A8B34A', .07, .05, .022, 0, 80, op=.7, where=m, j=(.04, .012), h=.9)
    cracks(c, [(*r.uniform(0, 4, 2), r.uniform(0, 180)) for _ in range(3)], '#5B5560', '#E3D3B2', W=.012, length=(.3, .8)); return c, {}

def slate_teal():
    name = 'slate_teal'; c = Canvas(size(name), seed=7); r = c.r; C = np.array(cells(name), F); n = len(C); s = c.size                 # +v runs DOWN the roof
    down, W2 = C[0, 3], C[0, 2]; lap = .055; w1, w2 = c.noise(.35, 1, 2) * .010, c.noise(.3, 2, 2) * .010
    order = np.full((c.n, c.n), -1, np.int32); sd = np.full((c.n, c.n), -9., F); A = np.zeros_like(sd); B = np.zeros_like(sd); jw = r.uniform(-.012, .012, (n, 3))
    for ring in range(2):                                                                      # each slate is a tongue; the row above lies on top of the next one
        for i, (x, y, w, h) in enumerate(C):
            px = (c.x + w1 - (x + w / 2) - jw[i, 0] * .4 + s / 2) % s - s / 2; py = (c.y + w2 - y + s / 2) % s - s / 2; hw = w / 2 - .006 + jw[i, 1] * .35; L = h + lap + jw[i, 2]; ry = .105
            q = np.where(py > L - ry, np.sqrt((px / hw) ** 2 + (np.maximum(py - (L - ry), 0) / ry) ** 2), np.abs(px) / hw); d = np.minimum((1 - q) * hw, py + .3)
            top = (py > -.02) & (d > 0); better = top & ((order < 0) | (py > B * h))                # keep the slate whose start is further up the roof
            order[better] = i; sd[better] = d[better]; A[better] = px[better] / hw; B[better] = py[better] / h
        break
    t = Cells(); t.C, t.n, t.r = C, n, r; ids = order; t.id = np.maximum(ids, 0); dd = c.use_ids(ids); number(c, t)
    base = jitter(r, pick(r, n, ['#3F8283', '#4B9190', '#356F74', '#4A7F88', '#4A6A84', '#5C9C93', '#3C7478'], [4, 2.4, 2.2, 1.6, 1.1, 1.2, 2]), .016, .004, .10); D = base[t.id]
    D = mix(D, '#7FBDB2', .20 * sstep(.1, .9, c.noise(1.3, 5, 2))); D = mix(D, '#4A4F77', .42 * sstep(.1, .9, c.noise(1.2, 6, 2))); D = mix(D, '#6E9A7C', .22 * sstep(.3, .9, c.noise(.9, 7, 2)))
    D = mix(D, '#1F4650', .72 * sstep(.62, .12, B)); D = mix(D, '#7FBDB2', .34 * sstep(.55, 1.15, B)); c.fill('#24545C').under(D, .5)
    form(c, D, .055, .055, .19, .052, ang=90, spread=9, op=.95, inside=1., h=.4, dry=.15); form(c, D, .075, .07, .17, .044, ang=90, spread=15, op=.7, inside=.93, h=.6)
    rim = (np.abs(dd) < .012); lip = np.array([(C[i, 0] + C[i, 2] / 2, C[i, 1] + C[i, 3] + lap) for i in range(n)]); th = np.linspace(-1, 1, 9)
    for i in r.permutation(n):                                                                # shadow under the lip first, then the broken light on it
        x, y = lip[i]; hw = W2 / 2 - .012; arc = lambda k, o: np.stack([x + jw[i, 0] * .4 + th * hw * k, y + jw[i, 2] - .105 * (1 - np.sqrt(np.clip(1 - (th * .985) ** 2, 0, 1))) + o], 1)
        c.line(arc(1.0, .010) % 1e9, .017, shade(hexc('#173B47')[None], r.normal(0, .02))[0], op=.8, h=.0, step=.05)
        a, b = sorted(r.choice(9, 2, replace=False)); b = min(8, max(b, a + 3)); q = arc(.93, -.017)[a:b + 1]
        if len(q) > 1: c.line(q, r.uniform(.010, .018), jitter(r, mix(base[i], '#9CD0C2', r.uniform(.45, .8))[None], .02)[0], op=r.uniform(.6, .95), h=.75, dry=.35, step=.06)
    dabs(c, '#7F8A5A', .30, .07, .035, 0, 60, op=.55, where=sstep(.4, .8, c.noise(.8, 9, 2)), j=(.03, .01)); wash(c, mix(D, '#4A4F77', .45), .5, .4, .7, .12, ang=90, spread=12, op=.10)
    c.M += (sstep(0, .02, dd) * .012 + np.clip(B, 0, 1.2) * .012) * (ids >= 0); c.cav = sstep(.0, .022, dd) * sstep(-.05, .32, B); return c, dict(lo=.12)
