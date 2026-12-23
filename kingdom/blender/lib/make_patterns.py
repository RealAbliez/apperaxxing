"""Writes patterns.json: where every painted stone, plank and tile sits inside its texture.

The paint engine paints exactly these cells, and kit.py maps modelled stones onto them, so painted edges always
line up with modelled edges. All numbers are metres in UV space (u right, v up). Cells wrap around the tile border.
Run: /opt/kingdom/venv/bin/python make_patterns.py      (deterministic; only the lead changes this file)
"""
import json, os, random

def courses(size, heights, lo, hi, seed, stagger=True):
    r = random.Random(seed); s = size / sum(heights); y = 0.0; out = []; prev = []
    for h in heights:
        h *= s
        for _ in range(400):
            n = max(2, round(size / r.uniform(lo, hi))); w = [r.uniform(0.7, 1.3) for _ in range(n)]; k = size / sum(w); w = [a * k for a in w]
            x = r.uniform(0, size); xs = []; c = x
            for a in w: xs.append(c % size); c += a
            gap = min((min(abs(a - b), size - abs(a - b)) for a in xs for b in prev), default=9)
            if not stagger or gap > lo * 0.2: break
        prev = xs
        for a, b in zip(xs, w): out.append([round(a, 4), round(y, 4), round(b, 4), round(h, 4)])
        y += h
    return out

def rows(size, n, joints, seed):
    """Planks: rows in v that run along u, each cut into `joints` pieces."""
    r = random.Random(seed); h = size / n; out = []
    for i in range(n):
        k = joints if isinstance(joints, int) else r.choice(joints); x = r.uniform(0, size); w = [r.uniform(0.75, 1.25) for _ in range(max(k, 1))]; s = size / sum(w)
        for a in w: out.append([round(x % size, 4), round(i * h, 4), round(a * s, 4), round(h, 4)]); x += a * s
    return out

def scales(size, nrow, ncol):
    h, w = size / nrow, size / ncol
    return [[round(((c + (0.5 if i % 2 else 0)) * w) % size, 4), round(i * h, 4), round(w, 4), round(h, 4)] for i in range(nrow) for c in range(ncol)]

P = {
    # name: tile size in metres, how kit.py maps solids onto cells, cells
    'stone_ivory':  dict(size=4.0, fit='block', cells=courses(4.0, [0.42, 0.55, 0.47, 0.60, 0.45, 0.52, 0.56, 0.43], 0.62, 1.15, 3)),
    'stone_trim':   dict(size=4.0, fit='row', cells=courses(4.0, [0.9, 1.1, 0.8, 1.2], 1.3, 2.2, 5)),
    'stone_frieze': dict(size=1.0, fit='row', cells=[[0, 0, 1.0, 1.0]]),
    'paving_ivory': dict(size=4.0, fit='block', cells=courses(4.0, [0.75, 0.95, 0.62, 0.88, 0.80], 0.7, 1.35, 11)),
    'slate_teal':   dict(size=3.0, fit='row', cells=scales(3.0, 10, 11)),
    'gold_aged':    dict(size=2.0, fit='free', cells=[]),
    'rock_cliff':   dict(size=8.0, fit='free', cells=[]),
    'turf':         dict(size=5.0, fit='free', cells=[]),
    'bark':         dict(size=2.5, fit='free', cells=[]),
    'cloth_royal':  dict(size=1.0, fit='free', cells=[]),
    'stone_ruin':   dict(size=5.0, fit='block', cells=courses(5.0, [1.05, 0.85, 1.15, 0.95, 1.0], 1.3, 2.4, 17)),
    'cobble_wet':   dict(size=4.0, fit='free', cells=[]),
    'mud':          dict(size=4.0, fit='free', cells=[]),
    'wood_plank':   dict(size=2.5, fit='row', cells=rows(2.5, 10, [1, 1, 2], 19)),
    'wood_beam':    dict(size=2.5, fit='row', cells=rows(2.5, 8, 1, 23)),
    'metal_rust':   dict(size=2.5, fit='block', cells=courses(2.5, [0.8, 1.0, 0.7], 0.6, 1.2, 29)),
    'metal_dark':   dict(size=2.0, fit='free', cells=[]),
    'plaster_grime': dict(size=4.0, fit='free', cells=[]),
    'shingle_scrap': dict(size=2.5, fit='row', cells=courses(2.5, [1, 1.1, 0.9, 1, 1.05, 0.95, 1.1, 0.9], 0.24, 0.46, 31, False)),
    'cloth_patch':  dict(size=2.0, fit='free', cells=[]),
    'rope':         dict(size=1.0, fit='free', cells=[]),
    'moss':         dict(size=2.5, fit='free', cells=[]),
    'door_royal':   dict(size=2.0, fit='row', cells=rows(2.0, 8, 1, 37)),
    'bone_plaster': dict(size=8.0, fit='free', cells=[]),
    'sign_atlas':   dict(size=2.0, fit='free', cells=[[x * 0.5, y * 0.5, 0.5, 0.5] for y in range(4) for x in range(4)]),
    'glass_stained': dict(size=1.0, fit='free', cells=[]),
    'brick_soot':   dict(size=2.5, fit='block', cells=courses(2.5, [1] * 10, 0.36, 0.62, 41)),
    'copper_green': dict(size=2.0, fit='free', cells=[]),
    'glass_window': dict(size=1.0, fit='free', cells=[]),
}

if __name__ == '__main__':
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patterns.json')
    with open(path, 'w') as f:
        f.write('{\n' + ',\n'.join(f'  "{k}": {json.dumps(v)}' for k, v in P.items()) + '\n}\n')
    print(path, {k: len(v['cells']) for k, v in P.items() if v['cells']})
