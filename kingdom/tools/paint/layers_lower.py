"""The Lees: old-kingdom stone, cobbles, timber, rust, plaster, scrap. One function per texture layer; each returns (canvas, output options)."""
from common import *
from layers_upper import masonry


def rows_cells(size_, heights, lo, hi, seed):
    """Staggered rows of cells for layers that bring their own layout (cobbles)."""
    r = np.random.default_rng(seed); s = size_ / sum(heights); y = 0; out = []
    for h in heights:
        n = max(2, round(size_ / r.uniform(lo, hi))); w = r.uniform(.72, 1.35, n); w *= size_ / w.sum(); x = r.uniform(0, size_)
        for a in w: out.append([x % size_, y, a, h * s]); x += a
        y += h * s
    return np.array(out)

def stone_ruin():
    c, t = masonry('stone_ruin', 17, ['#566268', '#606E71', '#4B575E', '#67757A', '#585C69', '#5A6A62'], [4, 2.4, 2.4, 1.4, 1.5, 1.3], '#8E9A95', '#343D45', ['#1E2530', '#252c38', '#1d2a30'],
                   drift=[('#7D8A80', .30, 2.0), ('#4A4C62', .45, 1.9), ('#4D6A62', .35, 1.5)], grad=(.34, .42), rad=(.05, .13), wob=.022, chips=.30, under='#232b35', under2='#2f3a40',
                   st=((.23, .13, .62, .19, 14, .92, 1.0, .5), (.30, .16, .52, .17, 17, .6, .92, .65)), jw=(.018, .048), jop=(.45, .95), miss=.10, bottom=(.05, .09), top=(.018, .038), topop=(.5, .9), pil=(.075, .045), basej=(.012, .003, .08), slant=.35, heart=.08, laid=.7)
    r = c.r; m = np.clip(sstep(.05, -.01, t.sd) * .8 + sstep(.40, .0, t.b) * .5, 0, 1) * sstep(.05, .7, c.noise(1.1, 41, 2)); dabs(c, '#476B4C', .06, .10, .045, 0, 70, op=.7, where=m, j=(.035, .008), h=.8); dabs(c, '#7FA05A', .11, .07, .03, 0, 70, op=.6, where=m * .8, j=(.03, .008), h=.9)
    x, y = c.spots(.80, .7); v = c.at(c.noise(1.2, 44, 2), x, y) > .15; n = v.sum(); c.paint(x[v], y[v], 90 + r.normal(0, 3, n), r.uniform(.4, 1.0, n), r.uniform(.03, .10, n), jitter(r, pick(r, n, ['#2b3440', '#39444a', '#7c8a86'], [3, 2, 1]), .015), op=r.uniform(.10, .24, n), dry=.6, rag=.8, soft=4)
    cracks(c, [(*r.uniform(0, 5, 2), r.uniform(0, 180)) for _ in range(7)], '#1E2530', '#8E9A95', W=.016, length=(.4, 1.3), depth=.006); return c, dict(lo=.13)

def cobble_wet():
    """Worn river stones of very different sizes, set in dark mud. Wet lights only on some of them."""
    c = Canvas(size('cobble_wet'), seed=19); r = c.r; t = pebbles(c, 300, 1.18); n = t.n; low = c.noise(1.3, 2, 2); A = (t.r.normal(0, 26, n))[t.id].astype(F)
    base = jitter(r, pick(r, n, ['#465054', '#515B5D', '#3B434B', '#5B6664', '#4A4A5C', '#504E4A', '#455650'], [4, 3, 3, 1.8, 1.3, 1.3, 1.2]), .022, .003, .10); D = base[t.id]; D = mix(D, '#6D7674', .16 * sstep(.1, .8, low)); D = mix(D, '#2B3140', .20 * sstep(.1, .8, -low))
    H = pillow(t, .080, .042, .55); b = t.b + .10 * (.5 - t.a); D = mix(D, '#838F8B', .46 * sstep(.52, 1.02, b)); D = mix(D, '#242B33', .52 * sstep(.44, .02, b)); D = mix(D, '#20262e', .60 * sstep(.016, -.002, t.sd))
    c.fill('#272a31'); wash(c, mix(np.broadcast_to(hexc('#24272e'), D.shape), '#3b3835', .5 + .5 * c.noise(.5, 9)), .12, .08, .3, .09, op=.8); c.under(D, .75, sstep(.0, .010, t.sd))
    form(c, D, .060, .052, .17, .062, ang=A, spread=16, op=.95, inside=1, h=.45); form(c, D, .075, .060, .12, .042, ang=A, spread=24, op=.65, inside=1, h=.6)
    for i in r.permutation(n):                                                                # wet light on a few broad backs, a dull reflection of the wall opposite on others
        x, y, w, h = t.C[i]; k = r.random()
        if k < .34: c.paint((x + w * r.uniform(.36, .56)) % 4, (y + h * r.uniform(.68, .80)) % 4, r.normal(0, 10), w * r.uniform(.26, .52), r.uniform(.016, .036), jitter(r, pick(r, 1, ['#A9BAB6', '#8FA3A6', '#B4B6A6'], [2, 2, 1]), .02), op=r.uniform(.40, .82), dry=.35, rag=.7, bend=-.16, clip=np.array([i]), h=.9, bristles=5, soft=2)
        elif k < .60: c.paint((x + w * r.uniform(.40, .60)) % 4, (y + h * r.uniform(.60, .78)) % 4, r.normal(0, 14), w * r.uniform(.40, .70), h * r.uniform(.16, .28), jitter(r, mix(base[i], '#8b9896', .42)[None], .015), op=r.uniform(.35, .6), dry=.4, rag=.7, bend=-.12, clip=np.array([i]), h=.7, bristles=7, soft=2.5)
        if r.random() < .35: c.paint((x + w * r.uniform(.42, .58)) % 4, (y + h * .16) % 4, r.normal(0, 8), w * r.uniform(.30, .55), .016, jitter(r, pick(r, 1, ['#56646b', '#5d5a72'], [2, 1]), .015), op=r.uniform(.3, .6), dry=.4, bend=.16, clip=np.array([i]), h=.6, bristles=4)
    c.use(None); g = sstep(.002, -.010, t.sd) * sstep(.30, .75, c.noise(.8, 7, 2)); growth(c, g, '#22302e', '#3f5b48', '#5f7a52', L=(.05, .09), W=(.020, .032), ang=0, spread=80, top=.05)
    c.M += H; c.cav = sstep(-.010, .036, t.sd); return number(c, t), dict(lo=.12)

def mud():
    """Trodden wet earth: broad smooth smears, ruts with a dull shine, no fibres."""
    c = Canvas(size('mud'), seed=23); r = c.r; H = c.noise(.95, 1, 2, 1.8) * .036 + c.noise(.36, 2, 2, 2.2) * .012; D = np.broadcast_to(hexc('#454244'), (c.n, c.n, 3)); D = mix(D, '#5F564F', .65 * sstep(.0, .7, c.noise(1.3, 3, 2))); D = mix(D, '#333B47', .60 * sstep(.0, .7, c.noise(1.1, 4, 2))); D = mix(D, '#4d5a50', .35 * sstep(.15, .8, c.noise(.9, 5, 2)))
    D, ang, ao = relief(c, H, D, '#77807C', '#2C2F3A', '#23262f', .55, .55, .7, scale=1.5, ao=.06); A = (16 * c.noise(1.6, 7, 2)).astype(F); c.fill('#2A3038').under(D, .6); wash(c, D, .17, .10, .60, .17, ang=A, spread=9, op=.95, h=.4); form(c, D, .15, .085, .42, .105, ang=A, spread=11, op=.75, inside=0, h=.55)
    con = H - c.blur(H, .09); x, y = c.spots(.17, .10); q = (c.at(con, x, y) > .005) & (r.random(len(x)) < .55); n = q.sum(); c.paint(x[q], y[q], c.at(A, x, y)[q] + r.normal(0, 6, n), r.uniform(.16, .46, n), r.uniform(.022, .050, n), jitter(r, pick(r, n, ['#8D9A98', '#7A8488', '#968f80'], [2, 2, 1]), .015), op=r.uniform(.30, .62, n), dry=.5, rag=.7, soft=2.4, h=.9, bristles=7); c.M += H; c.cav = 1 - .6 * ao; return c, dict(lo=.12)

def grain_layer(name, seed, bases, w, light, dark, crev, knots=8, beam=False):
    """Boards along U: long grain strokes, cracks along the grain, lit upper edge, dark gap below."""
    c = Canvas(size(name), seed=seed); r = c.r; t = c.cells(cells(name), radius=(.006, .016), wobble=.007, chips=.08, chip=(.02, .05)); n = t.n; base = jitter(r, pick(r, n, bases, w), .022, .004, .10); D = base[t.id]; asp = 7.0
    lens = np.zeros((c.n, c.n), F); yk = c.y.copy()
    for _ in range(knots):                                                                    # grain bends around knots
        i = r.integers(n); x, y, ww, h = t.C[i]; kx, ky = x + r.uniform(.1, .9) * ww, y + h * r.uniform(.35, .65); dx = (c.x - kx + c.size / 2) % c.size - c.size / 2; dy = (c.y - ky + c.size / 2) % c.size - c.size / 2; f = np.exp(-(dx / .13) ** 2 - (dy / .055) ** 2) * (t.id == i); lens = np.maximum(lens, f); yk -= np.sign(dy) * f * .028 * np.exp(-np.abs(dy) / .05)
    g = c.warp(c.noise(.055, 1, 2, asp), 0, yk - c.y); g2 = c.warp(c.noise(.13, 2, 2, asp * .8), 0, yk - c.y); D = mix(D, light, .42 * sstep(.05, .9, g2)); D = mix(D, dark, .50 * sstep(.05, .9, -g2)); D = mix(D, dark, .35 * sstep(.2, .9, -g)); D = mix(D, '#6b6a70', .22 * sstep(.2, .9, c.noise(.8, 5, 2, 2))); D = mix(D, crev, .75 * sstep(.35, .95, lens))
    b = t.b; D = mix(D, light, .28 * sstep(.6, 1.05, b)); D = mix(D, dark, .38 * sstep(.35, -.05, b)); A = np.degrees(np.arctan(np.gradient(c.blur(yk - c.y, .01), 1 / c.ppm, axis=1))) * -1.0; c.fill(crev)
    k = 1.25 if beam else 1.0; form(c, D, .15, .030 * k, .55, .040 * k, ang=A, spread=1.6, op=.96, inside=1, h=.45); form(c, D, .11, .026 * k, .34, .022 * k, ang=A, spread=2.6, op=.75, inside=1, h=.6, dry=.5)
    x, y = c.spots(.14, .034); q = c.at(g, x, y); a = c.at(A, x, y); m = q < -.05; nn = m.sum(); c.paint(x[m], y[m], a[m] + r.normal(0, 1.4, nn), r.uniform(.12, .60, nn), r.uniform(.006, .013, nn), jitter(r, mix(c.at(D, x, y)[m], crev, .72), .015), op=r.uniform(.35, .85, nn), dry=.35, rag=.8, h=.05, bristles=3, clip=c.at(t.id, x, y)[m])
    m = q > .15; nn = m.sum(); c.paint(x[m], y[m], a[m] + r.normal(0, 1.6, nn), r.uniform(.10, .42, nn), r.uniform(.007, .015, nn), jitter(r, mix(c.at(D, x, y)[m], light, .7), .02), op=r.uniform(.35, .8, nn), dry=.6, rag=.8, h=.85, bristles=3, clip=c.at(t.id, x, y)[m])
    edges(c, t, 'bottom', dark, W=(.014, .028), inset=.002, op=(.35, .8), count=(2, 4)); joints(c, t, np.stack([hexc(crev), shade(hexc(crev)[None], .03)[0]]), W=(.010, .022), op=(.6, .98), miss=.05); edges(c, t, 'top', shade(hexc(light)[None], .05)[0], W=(.008, .016), inset=.006, count=(2, 5), cover=(.08, .32), op=(.45, .9)); edges(c, t, 'left', light, W=(.008, .016), inset=.008, count=(0, 1), op=(.4, .8))
    c.M += pillow(t, .022, .012, .45) + g * .0012; c.cav = np.clip(sstep(-.006, .018, t.sd), 0, 1) * (1 - .45 * sstep(.35, .95, lens)); return number(c, t), t, D, A

def wood_plank():
    c, t, D, A = grain_layer('wood_plank', 29, ['#64493A', '#70543F', '#583F35', '#7A6048', '#5E5048', '#6A4A3C'], [4, 2.5, 2.4, 1.4, 1.6, 1.3], '#A07C58', '#3A2B2A', '#211A1F'); r = c.r
    for (x, y, w, h) in t.C:                                                                  # rusty nail pairs at board ends
        for ex in (.05, w - .05):
            for v in (.27, .73): cx, cy = x + ex + r.normal(0, .006), y + h * v; c.paint(cx, cy - .02, 90, .07, .022, '#5a3026', op=.45, dry=.5, rag=.6); c.paint(cx, cy, 0, .024, .022, '#2a2024', op=.95, dry=0, rag=.1, taper=.7, h=.7); c.paint(cx - .003, cy + .004, 20, .012, .007, '#b9825a', op=.9, dry=.1, rag=.1, h=.9)
    return c, dict(lo=.12)

def wood_beam():
    """Hewn beams: broad shallow axe facets in groups, long splits along the grain."""
    c, t, D, A = grain_layer('wood_beam', 31, ['#4E382F', '#5A4236', '#443129', '#604A3C', '#4C423F'], [4, 2.4, 2.2, 1.3, 1.5], '#94714F', '#2E2223', '#1d171c', knots=6, beam=True); r = c.r; hewn = sstep(.05, .5, c.noise(.8, 11, 2))
    x, y = c.spots(.16, .12); k = c.at(hewn, x, y) > r.uniform(.2, .9, len(x)); m = k.sum(); c.paint(x[k], y[k], r.normal(74, 7, m), r.uniform(.12, .21, m), r.uniform(.060, .110, m), jitter(r, mix(c.at(D, x, y)[k], pick(r, m, ['#A07C58', '#2E2223'], [3, 2]), .20), .010), op=r.uniform(.28, .50, m), dry=.4, rag=.7, bend=.16, h=.7, clip=c.at(t.id, x, y)[k], bristles=9, soft=2.6)
    splits(c, t, '#1a151a', '#8a6a4c', count=(0, 2), length=(.35, 1.1), W=.010); return c, dict(lo=.12)

def rivets(c, x, y, R, dark, base, light, H):
    r = c.r; n = len(x); c.paint(x + R * .25, y - R * .45, 0, R * 3.2, R * 2.8, dark, op=.55, dry=0, rag=.05, taper=.9, soft=3, h=.1); c.paint(x, y, r.normal(0, 20, n), R * 2.1, R * 2.0, jitter(r, np.broadcast_to(hexc(base), (n, 3)), .02), op=1, dry=0, rag=.1, taper=.75, h=.8, bristles=4); c.paint(x - R * .3, y + R * .38, r.normal(10, 14, n), R * 1.0, R * .55, jitter(r, np.broadcast_to(hexc(light), (n, 3)), .03), op=.9, dry=.1, rag=.2, h=1, bristles=3)
    for a, b in zip(x, y): d = np.hypot((c.x - a + c.size / 2) % c.size - c.size / 2, (c.y - b + c.size / 2) % c.size - c.size / 2); H = np.maximum(H, (.012 + np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)) * R * .7) * (d < R))
    return H

def metal_rust():
    c = Canvas(size('metal_rust'), seed=37); r = c.r; t = c.cells(cells('metal_rust'), radius=(.012, .03), wobble=.006, chips=.12, chip=(.03, .08)); n = t.n; kind = r.permutation(np.arange(n) % 3); pal = {0: ['#8C4A2A', '#7E4630', '#99562F'], 1: ['#6d4a3e', '#5f4038', '#74503c'], 2: ['#5a6a66', '#526660', '#6a6a5e']}; base = np.stack([hexc(r.choice(pal[k])) for k in kind]); D = jitter(r, base, .015)[t.id]
    rn = c.noise(.55, 1, 3); D = mix(D, '#C0713A', .75 * sstep(.05, .75, rn)); D = mix(D, '#55302B', .75 * sstep(.05, .75, -rn)); D = mix(D, '#D08748', .5 * sstep(.45, .95, c.noise(.32, 2, 2))); near = sstep(.12, .0, t.sd); D = mix(D, '#A85A2C', near * .55); D = mix(D, '#4a2b2b', .5 * sstep(.30, -.02, t.b)); D = mix(D, '#5b4458', .3 * sstep(.2, .9, c.noise(.8, 4, 2)))
    D = planes(c, t, D, '#C97A42', '#74402E', k=.24, soft=.05, count=2)                          # beaten sheets: every sheet bends in two or three flat planes
    ver = sstep(.24, .78, c.noise(.62, 6, 2, .6) + .34 * (t.b - .5)); D = mix(D, '#55796E', .62 * ver)                  # verdigris runs down from the upper seams
    c.fill('#2a1f24').under(D, .7, sstep(.0, .012, t.sd)); form(c, D, .14, .09, .36, .15, ang=0, spread=9, op=.95, inside=1, h=.45, hatch=[18, -30, 62], streak=.011, j=(.012, .003)); form(c, D, .20, .14, .30, .13, ang=90, spread=10, op=.55, inside=.98, h=.6, hatch=[0, 24, -20], streak=.011, j=(.012, .003))
    x, y = c.spots(.22, .30); v = c.at(rn, x, y); m = (v > -.1) & (r.random(len(x)) < .34); k = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 4, k), r.uniform(.24, .52, k), r.uniform(.050, .100, k), jitter(r, mix(c.at(D, x, y)[m], pick(r, k, ['#D08748', '#6a3426', '#B5652F', '#4a2a2a'], [2, 2, 2, 1.4]), .55), .012), op=r.uniform(.3, .6, k), dry=.5, rag=.8, clip=c.at(t.id, x, y)[m], bristles=9, soft=2, h=.6)
    growth(c, ver * sstep(-.2, .5, c.noise(.21, 8, 2, .5)), '#33484a', '#4C8779', '#7DAE9A', L=(.16, .36), W=(.055, .105), ang=89, spread=7, clip='cell', body=.50, top=.06)
    edges(c, t, 'bottom', '#321f24', W=(.018, .034), inset=.0, op=(.5, .9), count=(2, 3)); edges(c, t, 'right', '#3a2428', W=(.014, .026), inset=.0, op=(.4, .8)); joints(c, t, np.stack([hexc('#211820'), hexc('#2c1e22')]), W=(.012, .026), op=(.6, .98), miss=.04); edges(c, t, 'top', '#E0A468', W=(.014, .026), inset=.006, count=(1, 3), cover=(.14, .42), op=(.5, .95)); edges(c, t, 'left', '#CF9058', W=(.008, .016), inset=.006, count=(1, 3), cover=(.08, .35), op=(.4, .85))
    H = pillow(t, .018, .012, .8) + rn * .004; X_, Y_ = [], []
    for (x, y, w, h) in t.C:
        for k in np.arange(.075, w - .05, .15): X_ += [x + k] * 2; Y_ += [y + .05, y + h - .05]
        for k in np.arange(.20, h - .15, .16): X_ += [x + .05, x + w - .05]; Y_ += [y + k] * 2
    X_, Y_ = np.array(X_), np.array(Y_); c.M += rivets(c, X_ % c.size, Y_ % c.size, .017, '#2a1b20', '#7a4630', '#E3A56A', H); c.cav = sstep(-.005, .016, t.sd); return number(c, t), dict(lo=.12)

def metal_dark():
    c = Canvas(size('metal_dark'), seed=43); r = c.r; a = c.noise(.6, 1, 2, 2.4); D = np.broadcast_to(hexc('#3B454C'), (c.n, c.n, 3)); D = mix(D, '#5C6A70', .6 * sstep(.05, .85, a)); D = mix(D, '#262D36', .7 * sstep(.05, .85, -a)); D = mix(D, '#4A4660', .35 * sstep(.2, .9, c.noise(.5, 2, 2))); rust = sstep(.34, .90, c.noise(.42, 3, 2)); D = mix(D, '#67443C', rust * .85)
    c.M += (c.noise(.11, 4, 1, 1.5) + c.noise(.2, 5, 1, 1.6)) * .0022; c.fill('#232A32'); wash(c, D, .11, .06, .36, .085, spread=9, op=.95, h=.45); form(c, D, .09, .05, .24, .05, spread=13, op=.75, inside=0, h=.6)
    x, y = c.spots(.15, .09); v = c.at(a, x, y); m = (v > .15) & (r.random(len(x)) < .34); n = m.sum(); c.paint(x[m], y[m], r.normal(0, 4, n), r.uniform(.20, .55, n), r.uniform(.016, .040, n), jitter(r, pick(r, n, ['#8A989B', '#6F7C80', '#7d8a94'], [1, 2, 1]), .015), op=r.uniform(.35, .70, n), dry=.5, rag=.8, soft=2, h=.85, bristles=6)
    growth(c, rust, '#33282f', '#7B4A38', '#A06B48', L=(.07, .17), W=(.030, .055), ang=0, spread=16, body=.46, top=.02); c.cav = 1 - .4 * sstep(.1, .9, -a); return c, dict(lo=.12)

def copper_green():
    """Copper under a soft green skin: verdigris runs down in broad veils, bare metal glows through where hands and rain keep it clean."""
    c = Canvas(size('copper_green'), seed=47); r = c.r; a = c.noise(.62, 1, 2, .8); run = c.noise(.20, 2, 2, .16); v = sstep(-.22, .34, a + .34 * run + .08); bare = 1 - v; D = np.broadcast_to(hexc('#8E5639'), (c.n, c.n, 3)); D = mix(D, '#C08050', .6 * sstep(.05, .8, c.noise(.4, 3, 2, 2))); D = mix(D, '#5C3B38', .6 * sstep(.05, .8, -c.noise(.4, 3, 2, 2)))
    G = np.broadcast_to(hexc('#4E8F80'), D.shape); G = mix(G, '#79B099', .65 * sstep(.0, .7, c.noise(.42, 4, 2, .5))); G = mix(G, '#34696A', .65 * sstep(.0, .7, -c.noise(.42, 4, 2, .5))); D = mix(D, G, v); lip = np.exp(-((v - .42) / .24) ** 2); D = mix(D, '#5b5a4c', .45 * lip)
    c.fill('#4d4a44').under(D, .7); wash(c, D, .13, .13, .40, .15, ang=90, spread=14, op=.95, h=.45); form(c, D, .13, .17, .40, .105, ang=90, spread=8, op=.70, inside=0, h=.6, j=(.010, .003))
    x, y = c.spots(.24, .34); q = c.at(v, x, y); m = (q > .7) & (r.random(len(x)) < .55); n = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 3, n), r.uniform(.35, .75, n), r.uniform(.06, .12, n), jitter(r, pick(r, n, ['#93C2AA', '#3F7F79', '#6CAA94', '#376a6b'], [2, 2, 2, 1]), .012), op=r.uniform(.25, .52, n), dry=.55, rag=.8, soft=2.6, h=.7, bristles=8)
    x, y = c.spots(.26, .20); m = (c.at(v, x, y) < .25) & (r.random(len(x)) < .4); n = m.sum(); c.paint(x[m], y[m], r.normal(0, 6, n), r.uniform(.20, .40, n), r.uniform(.045, .085, n), jitter(r, pick(r, n, ['#C98F62', '#B87648'], [1, 2]), .012), op=r.uniform(.30, .55, n), dry=.5, rag=.7, soft=2, h=.85, bristles=6)
    c.M += v * .003 + c.noise(.16, 6, 1) * .002; c.cav = 1 - .3 * lip; return c, dict(lo=.14)

def plaster_grime():
    c = Canvas(size('plaster_grime'), seed=53); r = c.r; a, b = c.noise(1.1, 1, 2), c.noise(.8, 2, 2, .5); D = np.broadcast_to(hexc('#85786A'), (c.n, c.n, 3)); D = mix(D, '#A5957C', .75 * sstep(-.1, .75, a)); D = mix(D, '#67605F', .7 * sstep(.05, .8, -a)); D = mix(D, '#8A6E5A', .4 * sstep(.2, .9, b)); D = mix(D, '#5C6468', .4 * sstep(.2, .9, -b)); D = mix(D, '#B9A88A', .4 * sstep(.4, .95, c.noise(.6, 3, 2)))
    P = c.noise(.95, 5, 3) + .25 * c.noise(.22, 6, 2); hole = P > .52; sd = dist(c, hole)                                # plaster has fallen off in a few places: brick shows
    Bc = rows_cells(4.0, np.ones(30), .24, .30, 3); bt = c.cells(Bc, radius=(.008, .02), wobble=.006, chips=0); bricks = jitter(r, pick(r, bt.n, ['#6A4038', '#7a4a3c', '#583a38', '#6f5346'], [3, 2, 2, 1]), .02)[bt.id]; bricks = mix(bricks, '#2c2430', sstep(.008, -.004, bt.sd)); bricks = mix(bricks, '#2f2630', .65 * sstep(.05, .0, sd))
    c.use_ids(hole.astype(int)); c.fill('#544C50'); D2 = np.where(hole[..., None], bricks, D); wash(c, D, .19, .12, .55, .19, ang=30 * c.noise(1.4, 8), spread=30, op=.95, h=.45, clip=None); form(c, D, .16, .10, .40, .12, ang=40 * c.noise(1.2, 7), spread=28, op=.7, inside=0, h=.65)
    x, y = c.spots(.055, .034); m = c.at(hole, x, y); k = m.sum(); c.paint(x[m], y[m], r.normal(0, 5, k), r.uniform(.08, .17, k), r.uniform(.035, .055, k), jitter(r, c.at(bricks, x, y)[m], .018), op=.95, dry=.2, h=.2, clip=np.ones(k), bristles=6)
    x, y = c.spots(.022); q = c.at(sd, x, y); gy, gx = np.gradient(c.blur(sd, .012)); up = c.at(-gy, x, y); A = np.degrees(np.arctan2(c.at(gy, x, y), c.at(gx, x, y))) + 90
    m = (q > -.004) & (q < .026) & (up > 0) & (r.random(len(x)) < .8); k = m.sum(); c.paint(x[m], y[m], A[m], r.uniform(.05, .14, k), r.uniform(.016, .032, k), jitter(r, hexc('#2f2832')[None].repeat(k, 0), .02), op=.8, dry=.2, h=.05, bristles=4)
    m = (q < -.004) & (q > -.022) & (r.random(len(x)) < .36); k = m.sum(); c.paint(x[m], y[m], A[m], r.uniform(.05, .15, k), r.uniform(.010, .022, k), jitter(r, hexc('#C0AF92')[None].repeat(k, 0), .02), op=r.uniform(.35, .8, k), dry=.4, h=.9, bristles=4)
    x, y = c.spots(.24, .5); m = c.at(b, x, y) > .0; k = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 2.5, k), r.uniform(.35, 1.1, k), r.uniform(.03, .11, k), jitter(r, pick(r, k, ['#4a4448', '#5a5048', '#3f4446', '#6a5a4c'], [2, 2, 1, 1]), .015), op=r.uniform(.12, .34, k), dry=.6, rag=.9, soft=4)
    cracks(c, [(*r.uniform(0, 4, 2), r.uniform(0, 180)) for _ in range(9)], '#343141', '#B9A88A', W=.011, length=(.4, 1.3), depth=.004); c.M += np.where(hole, 0, .011); c.M = c.blur(c.M, .010) + np.where(hole, sstep(-.004, .012, bt.sd) * .01, 0); c.cav *= 1 - .55 * sstep(.05, .0, np.abs(sd - .01)) * hole; return c, dict(lo=.13)

def shingle_scrap():
    """Odd shingles of wood, tin and rusty plate. +v runs DOWN the slope."""
    name = 'shingle_scrap'; c = Canvas(size(name), seed=59); r = c.r; C = np.array(cells(name), F); C[:, 1] -= .012; t = c.cells(C, radius=(.008, .03), wobble=.012, chips=.35, chip=(.02, .06)); n = t.n; kind = r.choice(3, n, p=[.62, .20, .18]); pal = [['#54443F', '#64493A', '#4a3b38', '#6b5a4c', '#5b5350'], ['#8C4A2A', '#7a4430', '#9a5a34'], ['#4f6468', '#5d6f6c', '#46545c']]; base = jitter(r, np.stack([hexc(r.choice(pal[k])) for k in kind]), .022); D = base[t.id]
    g = c.noise(.06, 1, 2, .14); D = mix(D, '#A07C58', .30 * sstep(.1, .9, g)); D = mix(D, '#2a2226', .40 * sstep(.1, .9, -g)); D = mix(D, '#1f1b22', .75 * sstep(.38, .0, t.b)); D = mix(D, '#A08468', .25 * sstep(.6, 1.05, t.b)); D = mix(D, '#476B4C', .35 * sstep(.35, .9, c.noise(.7, 3, 2)))
    v = sstep(.22, .72, c.noise(.75, 9, 2) + .35 * (.4 - t.b)); D = mix(D, '#56704a', .55 * v); c.fill('#1c1920').under(D, .60, sstep(.002, .012, t.sd)); form(c, D, .045, .08, .23, .042, ang=90, spread=4, op=.96, inside=1, h=.45); form(c, D, .05, .08, .17, .022, ang=90, spread=6, op=.7, inside=1, h=.6, dry=.45); x, y = c.spots(.045, .11); q = c.at(g, x, y); m = q < -.1; k = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 2, k), r.uniform(.08, .24, k), r.uniform(.006, .013, k), jitter(r, hexc('#241d22')[None].repeat(k, 0), .02), op=r.uniform(.4, .85, k), dry=.3, rag=.7, h=.05, clip=c.at(t.id, x, y)[m], bristles=3)
    joints(c, t, np.stack([hexc('#17151b'), hexc('#211a1f')]), W=(.010, .024), op=(.6, .98), miss=.05); edges(c, t, 'top', mix(shade(base, .16), '#C7A67E', .45), W=(.010, .020), inset=.004, count=(1, 3), cover=(.25, .7), op=(.55, .95)); edges(c, t, 'left', mix(shade(base, .10), '#A07C58', .4), W=(.007, .013), inset=.005, count=(0, 2), op=(.35, .8))
    growth(c, v * sstep(.5, .1, t.b), '#24352f', '#56784A', '#86A25C', L=(.05, .12), W=(.026, .050), ang=0, spread=50, body=.66, top=.10); H = pillow(t, .014, .010, .9) + np.clip(t.b, 0, 1) * .014; c.M += H; c.cav = sstep(-.004, .016, t.sd) * sstep(-.05, .30, t.b); return number(c, t), dict(lo=.11)

def cloth_patch():
    """Faded, mended cloth. Kept pale and nearly neutral, because Tint brings the colour."""
    c = Canvas(size('cloth_patch'), seed=67); r = c.r; f = c.noise(.30, 1, 2, .22); D = np.broadcast_to(hexc('#D3C7B2'), (c.n, c.n, 3)); D = mix(D, '#EDE4D2', .7 * sstep(.0, .85, f)); D = mix(D, '#9C908C', .65 * sstep(.0, .85, -f)); D = mix(D, '#C4B49C', .4 * sstep(.2, .9, c.noise(.6, 2, 2))); D = mix(D, '#A8A6AE', .35 * sstep(.2, .9, -c.noise(.6, 2, 2))); c.fill('#a89c8e'); wash(c, D, .07, .09, .30, .075, ang=88, spread=8, op=.95, h=.4); form(c, D, .06, .08, .22, .038, ang=88, spread=11, op=.75, inside=0, h=.6, dry=.45)
    P = scatter(c, 7, .55); M = c.M
    for i, (px, py) in enumerate(P):
        w, h, a = r.uniform(.13, .22), r.uniform(.12, .20), np.radians(r.normal(0, 9)); dx = (c.x - px + 1) % 2 - 1; dy = (c.y - py + 1) % 2 - 1; u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a); wob = c.noise(.2, 9, 2) * .008; m = (np.abs(u) + wob < w) & (np.abs(v) + wob < h); col = pick(r, 1, ['#B9A58C', '#E8DCC4', '#A7A29E', '#CDB49A'], [2, 1, 2, 1])[0]; c.use_ids(m.astype(int)); G = mix(np.broadcast_to(col, D.shape), shade(col[None], -.09)[0], .6 * sstep(-.2, .8, f)); x, y = c.spots(.035); q = c.at(m, x, y); k = q.sum(); c.paint(x[q], y[q], np.degrees(a) + r.normal(0, 8, k), r.uniform(.07, .17, k), r.uniform(.022, .042, k), jitter(r, c.at(G, x, y)[q], .015), op=.95, dry=.3, clip=np.ones(k), h=.7, bristles=6)
        ed = [(-w, -h), (w, -h), (w, h), (-w, h)]; R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        for k in range(4):
            p, q = np.array(ed[k]), np.array(ed[(k + 1) % 4]); L = np.linalg.norm(q - p); s = np.arange(.02, L - .01, .042); e = (q - p) / L; pts = (p + np.outer(s, e)) @ R.T + [px, py]; ang = np.degrees(np.arctan2(e[1], e[0]) + a) + 90; c.paint((pts[:, 0]) % 2, (pts[:, 1]) % 2, ang + r.normal(0, 12, len(s)), r.uniform(.030, .044, len(s)), .009, '#5b4a48', op=.85, dry=.1, h=.9, bristles=3)
        M = np.where(m, M + .004, M)
    c.M = c.blur(M, .004) + f * .006; c.cav = 1 - .25 * sstep(.2, .9, -f); return c, {}

def rope():
    """Twisted strands. U runs along the rope, the lay of the strands is about 40 degrees."""
    c = Canvas(size('rope'), seed=71); r = c.r; k = 18; ph = (c.x * k + c.y * k * .9 + .10 * c.noise(.12, 1, 2)) % 1; f = 1 - np.abs(ph * 2 - 1); ph0 = np.floor(c.x * k + c.y * k * .9).astype(int) % k; D = pick(r, k, ['#8A7250', '#9A8260', '#7b6446', '#a08a68'], [3, 2, 2, 1])[ph0]; D = mix(D, '#C9B27C', .65 * sstep(.5, .95, f)); D = mix(D, '#3f3029', .85 * sstep(.38, .02, f)); D = mix(D, '#6a5a50', .3 * sstep(.1, .9, c.noise(.3, 3, 2))); A = np.degrees(np.arctan2(-1, .9)); c.fill('#3a2b2a')
    form(c, D, .024, .008, .075, .012, ang=A, spread=6, op=.95, inside=0, h=.5); x, y = c.spots(.018); q = c.at(f, x, y); m = (q > .55) & (r.random(len(x)) < .55); n = m.sum(); c.paint(x[m], y[m], A + r.normal(8, 7, n), r.uniform(.02, .055, n), r.uniform(.003, .006, n), jitter(r, pick(r, n, ['#D9C492', '#C9B27C', '#6a5340'], [2, 2, 1.4]), .02), op=r.uniform(.5, .9, n), dry=.4, h=.9, bristles=3)
    m = (q < .16) & (r.random(len(x)) < .8); n = m.sum(); c.paint(x[m], y[m], A + r.normal(0, 4, n), r.uniform(.03, .08, n), r.uniform(.004, .009, n), '#2a2023', op=r.uniform(.5, .9, n), dry=.2, h=.05, bristles=3); c.M += np.sqrt(np.clip(f, 0, 1)) * .010; c.cav = sstep(.0, .4, f); return c, dict(lo=.13)

def bone_plaster():
    """Weathered colossal statues: broad calm planes, water stains, a few long cracks."""
    c = Canvas(size('bone_plaster'), seed=73); r = c.r; a, b = c.noise(2.6, 1, 2), c.noise(1.5, 2, 2); D = np.broadcast_to(hexc('#7D8984'), (c.n, c.n, 3)); D = mix(D, '#949D92', .5 * sstep(.0, .8, a)); D = mix(D, '#6C7A7C', .5 * sstep(.0, .8, -a)); D = mix(D, '#8C8778', .22 * sstep(.2, .9, b)); D = mix(D, '#666C7C', .24 * sstep(.2, .9, -b)); D = mix(D, '#66806F', .20 * sstep(.35, .9, c.noise(1.1, 3, 2))); c.fill('#4d5a60').under(D, .8); ang = 13 * c.noise(3.5, 5) + 86
    wash(c, D, .38, .60, 1.7, .50, ang=ang, spread=9, op=.95, h=.4, bristles=16, soft=2.5, streak=.010); form(c, D, .34, .50, 1.0, .30, ang=ang, spread=11, op=.60, inside=0, h=.55, bristles=14, soft=2.2, hatch=[0, 26, -30], streak=.010); x, y = c.spots(.55, .9); m = c.at(b, x, y) < .1; n = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 3, n), r.uniform(.6, 2.0, n), r.uniform(.05, .20, n), jitter(r, pick(r, n, ['#3f4b52', '#4c5a5a', '#9aa294', '#3d4456'], [3, 2, 1, 1]), .015), op=r.uniform(.10, .24, n), dry=.6, rag=.9, soft=5)
    x, y = c.spots(.8, .9); m = (c.at(a, x, y) > .05) & (r.random(len(x)) < .45); n = m.sum(); c.paint(x[m], y[m], c.at(ang, x, y)[m] + r.normal(0, 9, n), r.uniform(.8, 1.8, n), r.uniform(.22, .42, n), jitter(r, pick(r, n, ['#B9BCA8', '#A9AE9E', '#B3A992'], [1, 2, 1]), .010), op=r.uniform(.20, .42, n), dry=.45, rag=.7, soft=5, h=.8, bristles=12, streak=.010)
    from layers_nature import facets                      # chiselled planes: carved stone, not clay
    facets(c, D, 14, 1.5, [18, -34, 52, -62, 86, 72], '#B4B8A6', '#46535C', .13, .58, (1.0, 2.0), (.30, .46), (3, 6)); x, y = c.spots(.7, .6); m = r.random(len(x)) < .5; n = m.sum()
    c.paint(x[m], y[m], r.choice([24, -30, 64, -70], n) + r.normal(0, 8, n), r.uniform(.28, .7, n), r.uniform(.09, .18, n), jitter(r, mix(c.at(D, x, y)[m], pick(r, n, ['#C2C3AE', '#3F4B54', '#8C7F72'], [2, 2, 1]), .24), .012), op=r.uniform(.22, .42, n), dry=.45, rag=.8, soft=4, bristles=9, h=.8, streak=.010)
    rifts(c, (70, 96, 124), '#414B54', '#A3A898', W=.085, op=.5); c.M += c.noise(1.2, 8, 3) * .02; return c, dict(lo=.14)

def brick_soot():
    c, t = masonry('brick_soot', 79, ['#6A4038', '#754839', '#5C3A38', '#7E5442', '#584045', '#6B4A46'], [4, 2.4, 2.4, 1.3, 1.5, 1.2], '#A07060', '#38262C', ['#241d25', '#2c242c', '#1f1c24'], drift=[('#8C5A3E', .40, .9), ('#3a3340', .62, 1.1), ('#6f5a5a', .3, .8)], grad=(.30, .45), rad=(.012, .03), wob=.010, chips=.22, under='#29212a', under2='#3d343a',
                   st=((.085, .05, .22, .075, 8, .95, 1.0, .45), (.10, .055, .17, .05, 14, .7, .92, .6)), jw=(.014, .030), jop=(.6, .95), miss=.05, bottom=(.018, .035), top=(.009, .018), topn=(1, 2), topop=(.4, .85), pil=(.025, .016), basej=(.022, .004, .10))
    r = c.r; s = sstep(.1, .8, c.noise(.9, 41, 2, .6)); x, y = c.spots(.10, .13); m = (c.at(s, x, y) > r.random(len(x)) * .9); n = m.sum(); c.paint(x[m], y[m], 90 + r.normal(0, 14, n), r.uniform(.15, .45, n), r.uniform(.04, .11, n), jitter(r, pick(r, n, ['#241f28', '#2d2830'], [1, 1]), .01), op=r.uniform(.15, .42, n), dry=.6, rag=.8, soft=4); return c, dict(lo=.11)
