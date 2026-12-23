"""Paints the leaf atlas.   /opt/kingdom/venv/bin/python tools/flora/atlas.py [--cells leaf0,fern_a | all] [--jobs 3] [--encode]

Every cell is one card: root at the bottom centre (v = 0), growing up. Hanging things are painted growing up too, but lit from below,
because their card is turned upside down in the scene. Results: .build/flora/cells/<name>.npy (cache), .build/flora/leaves.png (row 0 = v 0),
.build/flora/leaves_preview.jpg to look at, tools/flora/atlas.json with the place of every cell (pixels), read by the card tools and the module.
"""
import argparse, json, math, os, subprocess, sys, time
os.environ.setdefault('NUMBA_NUM_THREADS', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from leafbrush import Cell, F, Ramp, bleed, hexc, mix

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); OUT = os.path.join(ROOT, '.build', 'flora')
SIZE = 2048

# ------------------------------------------------------------------ colours (style guide 2.1, foliage, moss, accents)
TREE = Ramp((0, '#1F4745'), (.20, '#2B5641'), (.38, '#417341'), (.55, '#64923D'), (.76, '#93B047'), (1, '#CBD55F'))
IVY = Ramp((0, '#1D4244'), (.22, '#27503E'), (.42, '#346541'), (.62, '#4F8145'), (.82, '#7BA24A'), (1, '#A6C062'))
TEAL = Ramp((0, '#2F6B72'), (.35, '#4F9A98'), (.65, '#8CC6BA'), (1, '#D8EDDF'))
FERN = Ramp((0, '#1F4745'), (.25, '#2C5A40'), (.5, '#4C8440'), (.72, '#7DA545'), (1, '#BFCF5C'))
GRASS = Ramp((0, '#2A5743'), (.25, '#3F7442'), (.5, '#668F3E'), (.75, '#98B14A'), (1, '#D3D671'))
MOSS = Ramp((0, '#2F4A36'), (.3, '#4C6B38'), (.6, '#6F8438'), (.85, '#A8B34A'), (1, '#C8CC6A'))
GOLD = Ramp((0, '#7A6A30'), (.4, '#B08A3A'), (.7, '#D9AC52'), (1, '#F3D684'))
CORAL = Ramp((0, '#7C3B40'), (.35, '#B5564C'), (.65, '#E58A6B'), (1, '#F9C4A0'))
BUTTER = Ramp((0, '#A8823A'), (.35, '#DDB24E'), (.65, '#F6D27A'), (1, '#FDF0C2'))
LILAC = Ramp((0, '#5B4A82'), (.35, '#8268AE'), (.65, '#A58BC9'), (1, '#D9C9EC'))
WHITE = Ramp((0, '#8F8AA6'), (.35, '#C9C3C4'), (.65, '#EFE2C4'), (1, '#FFFAEC'))
FUNGUS = Ramp((0, '#4A3A36'), (.35, '#8A6A4A'), (.65, '#C49A66'), (1, '#F0D9A8'))
CAP = Ramp((0, '#5A3238'), (.35, '#96483E'), (.65, '#C9775A'), (1, '#EFBE94'))
UP, DOWN = 112.0, -68.0                                                       # where the light comes from, for standing and for hanging cards


# ------------------------------------------------------------------ canopy clusters
def twigs(c, col='#8A6B4E', dark='#46363A', n=5, reach=.30, at=(.5, .5), start=0.0):
    for i in range(n):
        a = math.radians(start + i * 360 / n + c.r.normal(0, 14)); m = (at[0] + math.cos(a) * reach * .5 + c.r.normal(0, .02), at[1] + math.sin(a) * reach * .5 + c.r.normal(0, .02))
        c.twig([at, m, (at[0] + math.cos(a) * reach, at[1] + math.sin(a) * reach)], .016, .006, col, dark)

def cluster(seed, rings, L=.27, W=.62, droop=14, tilt=0.0, warm=0.0, sector=(0, 360), at=(.5, .5), hue=0.0, stem=0, light=UP):
    """Leaves around one shoot, painted from the back to the front. rings = [(how many, distance of the stalks, tone)]."""
    c = Cell(384 if L > .2 else 256, 1, seed); r = c.r
    if stem: twigs(c, n=stem, at=at, start=r.uniform(0, 90))
    for k, (n, rad, tone) in enumerate(rings):
        full = sector[1] - sector[0] >= 359; span = sector[1] - sector[0]; a0 = r.uniform(0, 360 / n) + sector[0]
        for i in r.permutation(n):
            a = a0 + (i + (0 if full else .2)) * span / n + r.normal(0, 200 / n / 3.0); q = math.radians(a); l = L * r.uniform(.78, 1.20) * (1 - .05 * k); rr = rad * r.uniform(.72, 1.18)
            x, y = at[0] + math.cos(q) * rr, at[1] + math.sin(q) * rr + k * .012; f = math.sin(q); cs = math.cos(q); ang = a - droop * cs + tilt * r.normal(0, 1)
            m = .055 + l; x = min(max(x, .03), .97); ex, ey = x + math.cos(math.radians(ang)) * l, y + math.sin(math.radians(ang)) * l                 # stay on the card
            if not (.02 < ex < .98 and .02 < ey < .98): l *= .72; ex, ey = x + math.cos(math.radians(ang)) * l, y + math.sin(math.radians(ang)) * l
            if not (.015 < ex < .985 and .015 < ey < .985): continue
            w = r.random(); ramp, t, h = TREE, tone + .11 * f + r.normal(0, .055), hue + r.normal(0, .009)
            if w < warm * .45: ramp, t = CORAL, .45 + tone * .3
            elif w < warm: ramp, t = GOLD, .40 + tone * .4
            c.leaf(x, y, ang, l, l * W * r.uniform(.86, 1.12), ramp, t, hue=h if ramp is TREE else 0, bend=r.uniform(-.10, .10), curl=-.12 * cs + r.normal(0, .03), shape=(.58, .74), fold=r.uniform(.12, .45), contrast=.17, light=light, shadow=.40 if k else .22, strokes=6)
    return c

def leaf0(): return cluster(11, [(11, .20, .22), (10, .15, .38), (8, .08, .54), (5, .015, .70)], stem=5)
def leaf1(): return cluster(12, [(12, .22, .24), (9, .14, .42), (8, .08, .56), (4, .02, .72)], stem=5)
def leaf2(): return cluster(13, [(10, .21, .22), (10, .15, .36), (7, .09, .52), (5, .02, .66)], L=.25, stem=5, hue=-.006)
def leaf3(): return cluster(14, [(9, .30, .30), (8, .22, .44), (7, .14, .58), (5, .06, .74)], L=.28, sector=(8, 172), at=(.5, .14), droop=6, stem=0, hue=.004)
def leaf4(): return cluster(15, [(9, .34, .32), (9, .24, .46), (6, .15, .60), (4, .05, .76)], L=.26, sector=(14, 166), at=(.5, .12), droop=4, stem=0, hue=.006)
def leaf7(): return cluster(18, [(11, .20, .28), (10, .14, .44), (8, .08, .58), (5, .015, .72)], warm=.42, stem=5)

def leaf5():
    """Leaves that hang: used turned upside down below the canopy, so the light comes from below."""
    return cluster(16, [(8, .30, .16), (8, .22, .26), (6, .13, .36), (4, .05, .46)], L=.29, W=.54, sector=(18, 162), at=(.5, .10), droop=-8, light=DOWN, hue=-.008)

def leaf6():
    """An open twig for the outline: stem, seven to ten leaves, much sky."""
    c = Cell(384, 1, 17); r = c.r; P = np.array([(.5, .02), (.47, .26), (.53, .52), (.50, .74)]); c.twig(P, .020, .008, '#8A6B4E', '#46363A'); T = [(.18, -1), (.30, 1), (.45, -1), (.57, 1), (.72, -1), (.82, 1), (.97, 0)]
    for k, (t, s) in enumerate(T):
        x, y = np.interp(t, np.linspace(0, 1, 4), P[:, 0]), np.interp(t, np.linspace(0, 1, 4), P[:, 1]); a = 90 - s * r.uniform(48, 70) if s else 86; l = .27 * r.uniform(.85, 1.15)
        for j in range(2 if s and k < 5 else 1): c.leaf(x, y, a + (r.normal(0, 8) if not j else -s * 30), l * (1 - .2 * j), l * .60, TREE, .42 + .06 * k + .1 * j, hue=r.normal(0, .008), bend=r.uniform(-.1, .1), curl=-.10 * s, shape=(.58, .74), fold=r.uniform(.15, .4), light=UP, shadow=.3, strokes=6)
    return c


# ------------------------------------------------------------------ ivy
def ivy_leaf(c, x, y, ang, L, tone, hue=0.0, lobes=5, light=UP, shadow=.3, veins=.85, ramp=IVY, wide=1.0, rim=.9):
    """Three or five lobes that share one stalk. ang = where the tip points."""
    r = c.r; J = [(0, 1.0, .80)]; J = [(-124, .56, .74), (124, .56, .74)] * (lobes == 5) + [(-60, .84, .66), (60, .84, .66)] + J; L = L * .86; h = hue + r.normal(0, .004); k = 0
    for a, l, w in J:
        s = 1 if a > 0 else -1 if a < 0 else 0; l_ = L * l * r.uniform(.93, 1.07); toward = math.sin(math.radians(light - (ang + a)))
        c.leaf(x, y, ang + a * wide + r.normal(0, 3), l_, l_ * w * r.uniform(.95, 1.08), ramp, tone + .05 * math.cos(math.radians(light - ang - a)) + r.normal(0, .018), hue=h, bend=.07 * s, curl=-.03 * s, shape=(.44, .98), fold=.10, contrast=.13, rim=rim, midrib=veins, strokes=4, shadow=shadow if k == 0 else shadow * .45, light=light, wob=.16); k += 1
    return c

def ivy0(): c = Cell(256, 1, 21); return ivy_leaf(c, .50, .33, 90, .72, .50, lobes=5)
def ivy1(): c = Cell(256, 1, 22); return ivy_leaf(c, .50, .27, 88, .77, .58, .002, lobes=5, wide=.94)
def ivy2(): c = Cell(256, 1, 23); return ivy_leaf(c, .49, .34, 93, .70, .42, -.006, lobes=5, wide=1.05)
def ivy3(): c = Cell(256, 1, 24); return ivy_leaf(c, .51, .20, 90, .80, .68, .002, lobes=3, wide=.86)

def patch(seed, tone, n=26, ring=.40):
    """A mass of ivy flat on the wall: leaves overlap like tiles, tips down. Its card hangs, so 'up' in the painting is down on the wall."""
    c = Cell(384, 1, seed); r = c.r; P = []
    for _ in range(4000):
        q = r.uniform(-1, 1, 2)
        if q @ q < 1 and all(np.hypot(*(q - p)) > .30 for p in P): P.append(q)
        if len(P) >= n: break
    P = np.array(P); P = P[np.argsort(-P[:, 1])]                               # leaves nearer to the root lie on top
    for i, (a, b) in enumerate(P): f = np.hypot(a, b); ivy_leaf(c, .5 + a * ring * .86, .44 + b * ring * .86, 90 - a * 46 + r.normal(0, 13), .20 * r.uniform(.85, 1.2), tone - .10 * f + r.normal(0, .07) - .06 * b, r.normal(0, .006), lobes=5 if r.random() < .55 else 3, light=DOWN, shadow=.45, veins=.5)
    return c
def ivy_mass0(): return patch(25, .40)
def ivy_mass1(): return patch(26, .52, n=20, ring=.36)

def strand(seed, tone, n=15, small=.45):
    """A hanging shoot: thick leaves near its root, small light ones at the tip."""
    c = Cell(512, .5, seed); r = c.r; t = np.linspace(0, 1, 7); X = .25 + np.cumsum(r.normal(0, .022, 7)) * np.linspace(.3, 1, 7); X -= (X[-1] - .25) * t * .5; Y = .02 + t * .88; c.twig(np.stack([X, Y], 1), .012, .005, '#93785A', '#4B3B3A')
    for i in range(n):
        f = (i + .3) / n; x, y = np.interp(f, t, X), np.interp(f, t, Y); s = 1 if i % 2 else -1; k = (1.15 - small * f) * r.uniform(.85, 1.2); a = 90 - s * r.uniform(48, 96) * (1 - .35 * f); q = math.radians(a); d = .055 * k * r.uniform(.5, 1.2)
        ex, ey = x + math.cos(q) * d, y + math.sin(q) * d; c.twig([(x, y), (ex, ey)], .006, .004, '#8CA44C', '#3C6A40')
        ivy_leaf(c, ex, ey, a + s * r.uniform(5, 30), .155 * k, tone + .16 * f + r.normal(0, .06), r.normal(0, .007), lobes=3 if r.random() < .35 else 5, light=DOWN, shadow=.35, veins=.6)
        if r.random() < .55: ivy_leaf(c, x, y + .01, 90 + s * r.uniform(0, 24), .115 * k, tone - .06 + .16 * f, r.normal(0, .007), lobes=5, light=DOWN, shadow=.35, veins=.6)
    ivy_leaf(c, X[-1], Y[-1] - .01, 90, .10, tone + .25, .006, lobes=3, light=DOWN, wide=.8); return c
def strand0(): return strand(27, .48)
def strand1(): return strand(28, .56, n=12, small=.35)


# ------------------------------------------------------------------ ferns, broad leaves, grass
def frond(seed, n=46, lean=.10, tone=.50, wide=.42, hue=0.0, curl=1.0):
    """A fern frond: leaflets overlap and alternate, the midrib bows and rolls up at the tip."""
    c = Cell(512, .5, seed); r = c.r; t = np.linspace(0, 1, 60); a = math.radians(90 + 260 * lean) - np.cumsum(np.interp(t, [0, .5, .86, 1], [lean * 6, lean * 9, 4 * curl * np.sign(lean), 17 * curl * np.sign(lean)])) / 60
    ds = .93 / 60; X = np.r_[0, np.cumsum(np.cos(a) * ds)][:60]; Y = np.r_[0, np.cumsum(np.sin(a) * ds)][:60] + .012; X += .25 - (X.min() + X.max()) / 2; c.twig(np.stack([X, Y], 1)[::3], .012, .004, '#8FA457', '#3A5A3C'); S = []
    for i in range(n):
        f = .07 + .90 * (i / (n - 1)) ** .95; s = 1 if i % 2 else -1; l = wide * .5 * min(1, f / .26) ** .75 * (1 - f) ** .72 * 1.28 + .012; S.append((f, s, l))
    for f, s, l in S:
        x, y, q = np.interp(f, t, X), np.interp(f, t, Y), math.degrees(np.interp(f, t, a)); lit = .07 if s < 0 else -.05
        c.leaf(x, y, q - s * (76 - 30 * f + r.normal(0, 4)), l * r.uniform(.90, 1.10), (.030 + .15 * l) * r.uniform(.9, 1.1), FERN, tone - .10 + .34 * f + lit + r.normal(0, .045), hue + r.normal(0, .006), bend=-.05 * s, curl=.13 * s, shape=(.36, .66), fold=.22, contrast=.15, rim=.8, midrib=.35, strokes=3, shadow=.42, light=UP)
    return c
def fern0(): return frond(31)
def fern1(): return frond(32, n=38, lean=-.05, tone=.42, wide=.46, hue=-.006, curl=.7)

def broad():
    """Big plain leaves for shade and water edges."""
    c = Cell(512, .5, 33); r = c.r
    for a, l, w, t in ((128, .50, .17, .26), (55, .52, .17, .30), (108, .74, .19, .40), (74, .80, .19, .46), (140, .34, .15, .42), (40, .36, .15, .46), (92, .60, .20, .60)):
        c.leaf(.25 + r.normal(0, .015), .015, a, l, w, FERN, t, hue=-.008, bend=.05 * (1 if a < 90 else -1), curl=-.14 * (1 if a < 90 else -1), shape=(.95, .62), fold=.3, contrast=.18, strokes=8, shadow=.4, midrib=.8)
    return c

def tuft(seed, px, aspect, n, spread, L, W, tone, hue=0.0, base=.10, curl=.35, seedheads=0):
    """Bent blades from one foot, painted from the back (dark) to the front (light)."""
    c = Cell(px, aspect, seed); r = c.r; k = np.linspace(-1, 1, n) + r.normal(0, .12, n); z = np.argsort(np.abs(k) * -.6 + r.uniform(0, 1, n))
    for j, i in enumerate(z):
        f = k[i]; q = j / max(n - 1, 1); l = L * (1 - .28 * abs(f)) * r.uniform(.78, 1.10); a = 90 - f * spread + r.normal(0, 4)
        c.leaf(aspect * .5 + f * base * aspect, .012, a, l, W * r.uniform(.8, 1.2), GRASS, tone - .16 + .34 * q + r.normal(0, .05), hue + r.normal(0, .009), bend=.02 * f, curl=-curl * f * r.uniform(.5, 1.3), shape=(.16, .85), fold=.28, contrast=.15, rim=.85, midrib=.15, strokes=4, shadow=.35, light=UP, skew=.05)
    for _ in range(seedheads):
        f = r.uniform(-.6, .6); a = 90 - f * spread * .8; q = math.radians(a); l = L * r.uniform(.85, 1.0); x, y = aspect * .5 + f * base * aspect, .012; ex, ey = x + math.cos(q) * l * .82, y + math.sin(q) * l * .82; c.twig([(x, y), (ex, ey)], .006, .004, '#B7B468', '#6F8438')
        for i in range(7): c.leaf(ex + math.cos(q) * i * .014, ey + math.sin(q) * i * .014, a + (24 if i % 2 else -24), .045, .017, GOLD, .55 + r.normal(0, .08), shape=(.5, .8), strokes=1, shadow=.1, midrib=0, contrast=.1)
    return c
def grass_long0(): return tuft(41, 512, .5, 15, 17, .93, .040, .50, base=.08, curl=.17)
def grass_long1(): return tuft(42, 512, .5, 13, 18, .90, .042, .54, hue=.006, base=.08, curl=.18, seedheads=4)
def grass_mid0(): return tuft(43, 256, 1.0, 14, 30, .95, .095, .52, base=.13, curl=.24)
def grass_mid1(): return tuft(44, 256, 1.0, 12, 34, .92, .105, .46, hue=-.008, base=.14, curl=.24)
def grass_low0(): return tuft(45, 256, 1.0, 13, 48, .74, .135, .54, base=.22, curl=.2)
def grass_low1(): return tuft(46, 256, 1.0, 11, 52, .70, .15, .60, hue=.008, base=.22, curl=.2)

def blade(seed, tone):
    c = Cell(384, 1 / 6, seed); c.leaf(1 / 12, .01, 90, .97, .115, GRASS, tone, bend=.0, curl=.01, shape=(.10, .80), fold=.12, contrast=.16, rim=.9, midrib=.5, strokes=7, shadow=0, light=150, skew=.02); return c
def blade0(): return blade(47, .52)
def blade1(): return blade(48, .60)


# ------------------------------------------------------------------ flowers
def stalks(c, n, h=(.45, .8), spread=.30, leaves=5, tone=.42, base=.10):
    """Stems and foliage for a small group of flowers. Returns the flower heads (x, y, stem angle), the highest last."""
    r = c.r; H = []
    for i in range(leaves): f = r.uniform(-1, 1); c.leaf(.5 * c.aspect + f * .10, .012, 90 - f * 62, r.uniform(.24, .42), .07, FERN, tone + r.normal(0, .08), r.normal(0, .006), curl=-.25 * f, shape=(.4, .8), strokes=3, shadow=.3, light=UP)
    for i in range(n):
        f = (i - (n - 1) / 2) / max((n - 1) / 2, 1) + r.normal(0, .12); y = r.uniform(*h); x = .5 * c.aspect + f * spread; x0 = .5 * c.aspect + f * base * .6; c.twig([(x0, .01), ((x0 + x) / 2 + r.normal(0, .015), y * .55), (x, y)], .013, .009, '#8CA44C', '#3C6A40'); H.append((x, y, math.degrees(math.atan2(y * .5, (x - x0)))))
        if r.random() < .8: s = r.choice([-1, 1]); t = r.uniform(.25, .55); c.leaf(x0 + (x - x0) * t, y * t, 90 - s * 52, .17, .055, FERN, tone + .1, shape=(.4, .8), curl=-.1 * s, strokes=2, shadow=.2, light=UP)
    return sorted(H, key=lambda p: p[1])

def bloom(c, x, y, R, ramp, tone, petals=6, squash=.62, turn=0.0, heart=None, wide=.9, face=0.0):
    """An open flower seen from the side and a little from above. The far petals first."""
    r = c.r; a0 = r.uniform(0, 360 / petals); A = sorted([(a0 + i * 360 / petals) % 360 for i in range(petals)], key=lambda a: -math.sin(math.radians(a)))
    for a in A:
        q = math.radians(a); dx, dy = math.cos(q) * R, math.sin(q) * R * squash + R * .10; l = math.hypot(dx, dy); far = math.sin(q)
        c.leaf(x, y, math.degrees(math.atan2(dy, dx)) + turn, l * r.uniform(.92, 1.08), R * wide * r.uniform(.9, 1.1), ramp, tone + .10 * -far + r.normal(0, .05), shape=(.62, .40), fold=.08, contrast=.18, rim=.7, midrib=.25, strokes=4, shadow=.25, light=UP, wob=.2)
    if heart: c.leaf(x - R * .24, y + R * .04, 0, R * .5, R * .42, heart, .55, shape=(.5, .5), fold=.0, contrast=.2, strokes=3, shadow=.3, midrib=0, light=UP)

def poppy(seed, n):
    """Coral cups."""
    c = Cell(256, 1, seed); r = c.r
    for x, y, a in stalks(c, n, (.42, .80), .30):
        R = r.uniform(.105, .135)
        for q, l, w, t in ((150, .9, .75, .42), (30, .9, .75, .46), (112, 1.15, .85, .56), (66, 1.15, .85, .60), (90, 1.0, 1.0, .72)): c.leaf(x, y - R * .35, q + r.normal(0, 5), R * l * 1.25, R * w * 1.05, CORAL, t + r.normal(0, .04), shape=(.62, .34), fold=.06, contrast=.18, strokes=4, shadow=.28, light=UP, midrib=.15, wob=.22)
    return c
def flower_coral0(): return poppy(51, 3)
def flower_coral1(): return poppy(52, 5)

def daisy(seed, n, ramp, heart, R=(.085, .115), petals=8, wide=.55):
    c = Cell(256, 1, seed)
    for x, y, a in stalks(c, n, (.38, .84), .32): bloom(c, x, y, c.r.uniform(*R), ramp, .62, petals, heart=heart, wide=wide)
    return c
def flower_butter0(): return daisy(53, 4, BUTTER, GOLD)
def flower_butter1(): return daisy(54, 6, BUTTER, GOLD, (.07, .095), 6)
def flower_white0(): return daisy(57, 7, WHITE, BUTTER, (.09, .12), 7, .75)

def flower_teal0(): return daisy(58, 7, TEAL, BUTTER, (.105, .13), 5, .95)
def flower_teal1(): return daisy(59, 9, TEAL, WHITE, (.09, .115), 5, .95)

def flower_lilac0():
    """Bells along upright spikes."""
    c = Cell(512, .5, 55); r = c.r
    for i in range(6): f = r.uniform(-1, 1); c.leaf(.25 + f * .03, .012, 90 - f * 48, r.uniform(.24, .40), .055, FERN, .40 + r.normal(0, .07), curl=-.2 * f, shape=(.4, .8), strokes=3, shadow=.3, light=UP)
    for f, h in ((-1, .66), (1, .74), (0, .95)):
        x0, x1 = .25 + f * .02, .25 + f * .105; c.twig([(x0, .01), ((x0 + x1) / 2, h * .5), (x1, h)], .009, .004, '#8CA44C', '#3C6A40'); m = int(17 * h)
        for i in range(m):
            t = .36 + .62 * i / m; x, y = x0 + (x1 - x0) * t, h * t; s = -1 if i % 2 else 1; k = 1.05 - .62 * (i / m); c.leaf(x, y, 90 - s * r.uniform(66, 104), .062 * k, .052 * k, LILAC, .46 + .22 * (i / m) + r.normal(0, .07) + (.05 if s < 0 else 0), shape=(.62, .38), curl=-.18 * s, fold=.1, contrast=.2, strokes=3, shadow=.25, midrib=.1, light=UP)
    return c


# ------------------------------------------------------------------ moss, fungi, ground cover
def cushion(seed, tone=.5, n=130, w=.44, h=.62):
    """A mound of small soft dabs: dark foot, light crown."""
    c = Cell(256, 1, seed); r = c.r; P = []
    for _ in range(n): x = r.uniform(-1, 1); top = math.sqrt(max(0, 1 - x * x)) * (1 + .12 * math.sin(x * 5 + seed)); P.append((x, r.uniform(0, 1) ** .8 * top, top))
    P.sort(key=lambda p: -p[1])
    for x, y, top in P[::1]:
        e = y / max(top, .05); a = 90 - x * 70 * (.4 + .6 * e) + r.normal(0, 18); c.leaf(.5 + x * w, .015 + y * h, a, .15 * r.uniform(.7, 1.2), .11 * r.uniform(.8, 1.2), MOSS, tone - .34 + .50 * y + .10 * e + r.normal(0, .05) - .10 * x, r.normal(0, .005), shape=(.55, .45), fold=.1, contrast=.10, rim=.5, midrib=0, strokes=2, shadow=.22, light=UP)
    return c
def moss0(): return cushion(61)
def moss1(): return cushion(62, .56, 90, .40, .40)

def cover():
    """Low creeping leaves seen from above, for flat cards in corners and joints."""
    c = Cell(256, 1, 63); r = c.r; P = []
    for _ in range(3000):
        q = r.uniform(-1, 1, 2); m = 1 + .22 * math.sin(3 * math.atan2(q[1], q[0]) + 1)
        if q @ q < m * m * .85 and all(np.hypot(*(q - p)) > .17 for p in P): P.append(q)
    P = sorted(P, key=lambda p: -np.hypot(*p))
    for a, b in P: f = math.hypot(a, b); q = math.degrees(math.atan2(b, a)) + r.normal(0, 40); c.leaf(.5 + a * .42, .5 + b * .42, q, .105 * (1.15 - .4 * f) * r.uniform(.8, 1.2), .085 * (1.1 - .4 * f), FERN, .60 - .28 * f + r.normal(0, .07), r.normal(0, .007), shape=(.6, .42), fold=.15, contrast=.16, strokes=3, shadow=.35, midrib=.4, light=UP)
    return c

def cap(c, x, y, R, h, ramp, tone, stem=WHITE):
    """A small mushroom: stalk, underside, domed cap."""
    r = c.r; c.leaf(x, y, 90 + r.normal(0, 4), h * 1.1, R * .62, stem, .42, shape=(.06, .10), fold=.25, contrast=.22, strokes=3, shadow=.3, midrib=0, light=UP, rim=.4); t = y + h
    c.leaf(x - R, t, 0, 2 * R, R * .62, stem, .22, shape=(.5, .5), fold=.0, contrast=.12, strokes=2, shadow=.3, midrib=0, light=UP, rim=0)
    for k, (dy, s, dt) in enumerate(((.20, 1.0, -.12), (.40, .86, .04), (.58, .62, .18))): c.leaf(x - R * s, t + R * dy, 0, 2 * R * s, R * (1.0 - .18 * k) * s, ramp, tone + dt, shape=(.46, .46), fold=.0, contrast=.16, strokes=4, shadow=.0, midrib=0, light=UP, rim=.5 if k == 2 else 0)
def mushroom0():
    c = Cell(256, 1, 64)
    for x, R, h in ((.34, .115, .26), (.68, .10, .20), (.52, .165, .46), (.24, .07, .12), (.80, .06, .10)): cap(c, x, .02, R, h, CAP, .55)
    return c
def mushroom1():
    c = Cell(256, 1, 65)
    for x, R, h in ((.40, .10, .40), (.62, .12, .54), (.28, .075, .22), (.76, .08, .26), (.50, .07, .16)): cap(c, x, .02, R, h, FUNGUS, .62)
    return c

def shelf(seed, n, ramp=FUNGUS):
    """Bracket fungi on a wall, seen from the front: overlapping half-discs with a pale rim."""
    c = Cell(256, 1, seed); r = c.r; P = sorted([(r.uniform(.24, .76), .12 + .74 * (i + .5) / n + r.normal(0, .02), r.uniform(.13, .24)) for i in range(n)], key=lambda p: p[1])
    for x, y, R in P:
        c.leaf(x - R, y - R * .10, 0, 2 * R, R * .62, ramp, .10, shape=(.5, .5), fold=0, contrast=.1, strokes=2, shadow=.45, midrib=0, light=UP, rim=0)
        for s, dt, dy in ((1, .34, .0), (.80, .50, .05), (.58, .40, .09)): c.leaf(x - R * s, y + R * dy, 0, 2 * R * s, R * .66 * s, ramp, dt + .16 + r.normal(0, .03), shape=(.48, .48), fold=.25, contrast=.18, strokes=5, shadow=.10, midrib=0, light=-80 if s == 1 else UP, rim=.9 if s == 1 else .3)
    return c
def shelf0(): return shelf(66, 5)
def shelf1(): return shelf(67, 7)


def box(seed, tone):
    """Clipped shrub: many small round leaves, close together."""
    return cluster(seed, [(20, .33, tone - .16), (17, .25, tone - .05), (13, .16, tone + .06), (8, .08, tone + .18), (3, .02, tone + .26)], L=.135, W=.74, hue=-.004, droop=10)
def box0(): return box(71, .42)
def box1(): return box(72, .50)

def lawn0():
    """Very short grass and clover with three small daisies: breaks up the mown lawn."""
    c = tuft(73, 256, 1.0, 15, 58, .48, .10, .60, hue=.004, base=.28, curl=.16); r = c.r
    for x, y in ((.30, .26), (.55, .36), (.74, .22)): bloom(c, x, y, .055, WHITE, .66, 8, heart=BUTTER, wide=.6)
    return c
def heather():
    """A low cushion full of small lilac flowers, for edges and joints."""
    c = Cell(256, 1, 74); r = c.r; P = []
    for _ in range(120): x = r.uniform(-1, 1); P.append((x, r.uniform(0, 1) ** .7 * math.sqrt(1 - x * x)))
    for x, y in sorted(P, key=lambda p: -p[1]):
        w = r.random() < .15 + .55 * y; c.leaf(.5 + x * .36, .02 + y * .42, 90 - x * 60 + r.normal(0, 22), .13 * r.uniform(.8, 1.2) if not w else .085, .05 if not w else .075, LILAC if w else FERN, .34 + .36 * y + r.normal(0, .07), 0, shape=(.5, .55), contrast=.16, strokes=2, shadow=.3, midrib=.2, light=UP)
    return c


# ------------------------------------------------------------------ where everything lies on the sheet
def layout():
    T = {}
    names = ['leaf0', 'leaf1', 'leaf2', 'leaf3', 'leaf4', 'leaf5', 'leaf6', 'leaf7', 'ivy_mass0', 'ivy_mass1']
    for i, n in enumerate(names): T[n] = (i % 5 * 384, i // 5 * 384, 384, 384)
    T['blade0'], T['blade1'] = (1920, 0, 64, 384), (1984, 0, 64, 384)
    for i, n in enumerate(['fern0', 'fern1', 'strand0', 'strand1', 'grass_long0', 'grass_long1', 'broad', 'flower_lilac0']): T[n] = (i * 256, 768, 256, 512)
    small = ['ivy0', 'ivy1', 'ivy2', 'ivy3', 'grass_mid0', 'grass_mid1', 'grass_low0', 'grass_low1', 'flower_coral0', 'flower_coral1', 'flower_butter0', 'flower_butter1', 'flower_white0', 'cover', 'moss0', 'moss1', 'mushroom0', 'mushroom1', 'flower_teal0', 'flower_teal1', 'box0', 'box1', 'lawn0', 'heather']
    for i, n in enumerate(small): T[n] = (i % 8 * 256, 1280 + i // 8 * 256, 256, 256)
    return T

def one(name):
    t = time.time(); Cell.FIT = 1.0
    for _ in range(9):                                                         # nothing may be cut off at the border of its cell
        img = globals()[name]().result(); a = img[..., 3]
        if max(a[:, :3].max(), a[:, -3:].max(), a[-3:].max()) < .15: break
        Cell.FIT *= .93
    np.save(f'{OUT}/cells/{name}.npy', img.astype(np.float16)); return f'{name:15s} {time.time() - t:4.1f}s  covers {np.mean(img[..., 3] > .5):.0%}'

def assemble():
    T = layout(); S = np.zeros((SIZE, SIZE, 4), F)
    for n, (x, y, w, h) in T.items():
        p = f'{OUT}/cells/{n}.npy'
        if not os.path.exists(p): print('missing', n); continue
        c = np.load(p).astype(F); assert c.shape[:2] == (h, w), (n, c.shape, w, h); c[:3, :, 3] *= np.linspace(.4, 1, 3)[:, None]; c[-2:, :, 3] = 0; c[:, :2, 3] = 0; c[:, -2:, 3] = 0; S[y:y + h, x:x + w] = bleed(c)
    u8 = np.round(np.clip(S, 0, 1) * 255).astype(np.uint8); cv2.imwrite(f'{OUT}/leaves.png', u8[..., [2, 1, 0, 3]]); a = S[..., 3:]; bg = np.array([.62, .60, .66], F); p = S[..., :3] * a + bg * (1 - a); cv2.imwrite(f'{OUT}/leaves_preview.jpg', np.round(p[::-1, :, ::-1] * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    mips(S, T); json.dump({'size': SIZE, 'cells': {n: list(v) for n, v in T.items()}}, open(f'{HERE}/atlas.json', 'w'), indent=0); return T


def mips(S, T):
    """Every level half the size. Alpha is scaled per cell so that as much stays visible as in the full picture: distant trees do not get thin."""
    d = f'{OUT}/mips'; os.makedirs(d, exist_ok=True); [os.remove(f'{d}/{f}') for f in os.listdir(d)]; full = {n: np.mean(S[y:y + h, x:x + w, 3] > .5) for n, (x, y, w, h) in T.items()}; L = S.copy(); i = 0
    while True:
        cv2.imwrite(f'{d}/{i:02d}.png', np.round(np.clip(L, 0, 1) * 255).astype(np.uint8)[..., [2, 1, 0, 3]]); n = L.shape[0]
        if n == 1: return
        q = L.reshape(n // 2, 2, n // 2, 2, 4); a = q[..., 3:] + .02; c = (q[..., :3] * a).sum((1, 3)) / a.sum((1, 3)); al = q[..., 3].mean((1, 3)); L = np.dstack([c, al]); i += 1
        if i < 3: b = cv2.GaussianBlur(L[..., :3], (0, 0), 1.0); L[..., :3] = np.clip(L[..., :3] + .25 * (L[..., :3] - b), 0, 1)                   # strokes stay crisp when they shrink
        for k, (x, y, w, h) in T.items():
            s = 2 ** i; sl = np.s_[y // s:max(y // s + 1, (y + h) // s), x // s:max(x // s + 1, (x + w) // s), 3]; A = L[sl]; lo, hi = .5, 4.0
            for _ in range(14): m = (lo + hi) / 2; cov = np.mean(np.clip((A * m - .5) * 3 + .5, 0, 1)); lo, hi = (m, hi) if cov < full[k] else (lo, m)
            L[sl] = np.clip(A * m, 0, 1)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--cells', default='all'); ap.add_argument('--jobs', type=int, default=2); ap.add_argument('--encode', action='store_true'); a = ap.parse_args()
    names = list(layout()) if a.cells == 'all' else [n for n in layout() if any(n.startswith(q) for q in a.cells.split(','))]; os.makedirs(f'{OUT}/cells', exist_ok=True); t0 = time.time()
    if names and a.cells != 'none':
        with ProcessPoolExecutor(min(a.jobs, len(names))) as ex:
            for line in ex.map(one, names): print(line, flush=True)
    assemble(); print(f'atlas in {time.time() - t0:.0f}s')
    if a.encode: subprocess.run(['node', os.path.join(HERE, 'encode.mjs')], check=True)
