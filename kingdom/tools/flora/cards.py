"""Cards: the one primitive of all plants, and the compact file the engine reads.

A card stands on `at`, grows `size` metres along `grow`, and its painted side looks along `face`. World space is three.js (Y up, Z south).
    c = Cards(); c.add(at, grow, face, size, 'leaf0', normal=N, occ=..., sun=..., ...); write('flora/tree.bin', [Group('canopy', 'card', c, chunk=0)])

File: 'FLO1', length of the JSON, JSON (groups, chunks), then per chunk 28 bytes per card in seven attributes, see WRITE below.
Cards of a chunk are in random order: drawing only the first part of them thins the plants evenly.
"""
import json, os, struct
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
ATLAS = json.load(open(f'{HERE}/atlas.json')); CELLS = list(ATLAS['cells']); INDEX = {n: i for i, n in enumerate(CELLS)}
ASPECT = np.array([ATLAS['cells'][n][2] / ATLAS['cells'][n][3] for n in CELLS])
LAYOUT = json.load(open(f'{ROOT}/src/world/layout.json'))
SUN = np.array(LAYOUT['sun']['toSun'], float); SUN /= np.linalg.norm(SUN)
MAX_SIZE, MAX_EXIT = 8.0, 24.0
FIELDS = ('at', 'grow', 'face', 'normal', 'size', 'width', 'bend', 'fold', 'occ', 'sun', 'exit', 'sway', 'tint', 'cell', 'warm')

def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

def oct_encode(v):
    """Unit vectors to two numbers in 0..1."""
    v = unit(v); p = v[:, :2] / np.abs(v).sum(1, keepdims=True); w = v[:, 2:] < 0
    q = np.where(w, (1 - np.abs(p[:, ::-1])) * np.where(p >= 0, 1, -1), p); return q * .5 + .5


class Cards:
    def __init__(self): self.d = {k: [] for k in FIELDS}; self.n = 0

    def add(self, at, grow, face, size, cell, normal=None, width=1.0, bend=0.0, fold=0.0, occ=1.0, sun=1.0, exit=0.0, sway=1.0, tint=(1, 1, 1), warm=0.0):
        """Every value may be one for all or one per card. bend: how far the tip leans back (-1..1), fold: 0 flat .. 1 deep V, width: factor on the painted width,
        occ: open sky 0..1, sun: how much sun comes through the own crown, exit: metres to leave the crown towards the sun, sway: 0 stiff .. 1, warm: autumn tone."""
        at = np.atleast_2d(np.asarray(at, float)); n = len(at); f = lambda a, k=1: np.broadcast_to(np.asarray(a, float), (n, k) if k > 1 else (n,)).copy()
        c = np.array([INDEX[x] for x in cell]) if not isinstance(cell, str) else np.full(n, INDEX[cell]); g, fc = unit(f(grow, 3)), unit(f(face, 3))
        for k, v in zip(FIELDS, (at, g, fc, unit(f(fc if normal is None else normal, 3)), f(size), f(width), f(bend), f(fold), f(occ), f(sun), f(exit), f(sway), f(tint, 3), c, f(warm))): self.d[k].append(v)
        self.n += n; return self

    def all(self): return {k: (np.concatenate(v) if v else np.zeros((0, 3) if k in ('at', 'grow', 'face', 'normal', 'tint') else 0)) for k, v in self.d.items()}

    def extend(self, other, m=None, scale=1.0, tint=None, turn=0.0, move=(0, 0, 0)):
        """Copy another set of cards, turned around Y (radians), scaled and moved."""
        a = other.all(); c, s = np.cos(turn), np.sin(turn); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        for k, v in a.items():
            if k in ('grow', 'face', 'normal'): v = v @ R.T
            if k == 'at': v = v @ R.T * scale + np.asarray(move)
            if k in ('size', 'exit'): v = v * scale
            if k == 'tint' and tint is not None: v = v * np.asarray(tint)
            self.d[k].append(v)
        self.n += other.n; return self


class Group:
    """Cards that are drawn alike. look = canopy | ivy | ground, grid = quad | card | leaf | long, chunk = edge length of the culling boxes in metres (0 = one chunk)."""
    def __init__(self, look, grid, cards, chunk=0.0, order=None): self.look, self.grid, self.cards, self.chunk, self.order = look, grid, cards, chunk, order


def zone(P):
    """0 = can be seen from both sides, 1 = only from inside the courtyard, 2 = only from outside the walls. P in the world. index.ts hides the wrong side."""
    x, y, z = (np.asarray(P, float) - np.array(LAYOUT['anchors']['hero'], float)).T; ins = (z < np.interp(x, [-60, -36, -28, -6, 47, 62], [8, 57, 62, 65, 56, 0])) & (x > np.interp(z, [-60, 8, 57], [-32, -60, -36])) & (x < 60) & (z > -60)
    return np.where(ins, np.where((y < 9) & ((x < -38) | (x > -8)), 1, 0), np.where((y < 11) & (y > -40) & (z > 8) & (np.abs(x + 18) > 7.5) & (np.hypot(x, z) < 110), 2, 0))

def by_zone(groups):
    """Splits groups in three, so that everything behind the walls can stay out of the picture."""
    out = []
    for g in groups:
        a = g.cards.all(); k = zone(a['at']) if g.cards.n else np.zeros(0)
        for i in range(3):
            m = k == i; q = Cards(); q.n = int(m.sum()); q.d = {n: [v[m]] for n, v in a.items()}; h = Group(g.look, g.grid, q, g.chunk); h.zone = i; out.append(h)
    return out


def write(path, groups, seed=1):
    r = np.random.default_rng(seed); head, blob, at, total = [], [], 0, 0
    for g in groups:
        a = g.cards.all(); n = g.cards.n
        if not n: continue
        key = np.zeros((n, 3), int) if g.chunk <= 0 else np.floor(a['at'] / g.chunk).astype(int); _, idx = np.unique(key, axis=0, return_inverse=True); idx = idx.ravel(); ch = []
        for k in range(idx.max() + 1):
            i = np.nonzero(idx == k)[0]; i = i[r.permutation(len(i))] if g.order is None else i[np.argsort(g.order[i])]; m = len(i); P = a['at'][i]; lo = P.min(0) - 1e-3; sz = np.maximum(P.max(0) + 1e-3 - lo, 1e-2)
            reach = a['size'][i].max() * 1.25; cen = lo + sz / 2; rad = np.max(np.linalg.norm(P - cen, axis=1)) + reach; u8 = lambda v: np.round(np.clip(v, 0, 1) * 255).astype(np.uint8); C = a['cell'][i].astype(np.uint8)
            pos = np.round(np.c_[(P - lo) / sz, a['size'][i] / MAX_SIZE].clip(0, 1) * 65535).astype(np.uint16); assert a['size'][i].max() < MAX_SIZE
            parts = [pos, u8(np.c_[oct_encode(a['grow'][i]), oct_encode(a['face'][i])]), u8(np.c_[oct_encode(a['normal'][i]), a['occ'][i], a['sun'][i]]), np.c_[u8(a['tint'][i] / 2), C],
                     u8(np.c_[a['width'][i] / 2, a['bend'][i] * .5 + .5, a['fold'][i], (np.arange(m) + r.random(m)) / m]), u8(np.c_[a['sway'][i], a['exit'][i] / MAX_EXIT, a['warm'][i], r.random(m)])]
            raw = b''.join(p.tobytes() for p in parts); ch.append({'n': m, 'at': at, 'box': [round(float(v), 4) for v in (*lo, *sz)], 'ball': [round(float(v), 3) for v in (*cen, rad)]}); blob.append(raw); at += len(raw); total += m
        head.append({'look': g.look, 'grid': g.grid, 'zone': getattr(g, 'zone', 0), 'chunks': ch})
    J = json.dumps({'cells': [[v / ATLAS['size'] for v in ATLAS['cells'][n]] for n in CELLS], 'maxSize': MAX_SIZE, 'maxExit': MAX_EXIT, 'groups': head}, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 8)
    out = os.path.join(ROOT, 'public', 'assets', path); os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f: f.write(b'FLO1' + struct.pack('<I', len(J)) + J + b''.join(blob))
    print(f'[cards] {path}: {total:,} cards in {sum(len(h["chunks"]) for h in head)} chunks, {os.path.getsize(out) / 1024:.0f} KB')
