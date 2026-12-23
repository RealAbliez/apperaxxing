"""The houses of Tallow Row. Every function returns a kit.Part in local space (front line at y = 0, facing -y) and is placed by its plot number.

house() stacks storeys from wall recipes; each house below is written by hand: owner, trade, one calm wall, one busy spot.
x of openings is metres from the middle of the wall, seen from outside.
"""
from parts import *
import props as pr

TEAL, WINE, SAND, BLUE = (0.42, 0.62, 0.62), (0.62, 0.36, 0.38), (0.86, 0.80, 0.68), (0.46, 0.56, 0.70)      # old paint on boards
WARM = (0.80, 0.74, 0.68); PLAS = (0.66, 0.72, 0.80); PLAS_D = (0.46, 0.52, 0.60); RUST = (0.50, 0.50, 0.56); RUST_D = (0.34, 0.37, 0.44); ROOF = (0.62, 0.68, 0.78)

def win(x, v, w=0.95, h=1.1, lit=None, sh=(), **k): return dict(t='win', x=x, v=v, w=w, h=h, lit=lit, sh=sh, k=k)
def door(x, w=0.95, h=2.05, v=0.02, **k): return dict(t='door', x=x, v=v, w=w, h=h, k=k)
def hole(x, v, w, h): return dict(t='hole', x=x, v=v, w=w, h=h)

def wall(p, P, kind, opens=(), wounds=(), tint=COOL, **k):
    """One wall: skin with holes, dark backing, then the openings."""
    H = [(P.W / 2 + o['x'] - o['w'] / 2, o['v'] if o['t'] != 'door' else 0.0, P.W / 2 + o['x'] + o['w'] / 2, o['v'] + o['h']) for o in opens]
    if kind == 'flat': quad(p, P.q, [(0, 0), (P.W, 0), (P.W, P.H), (0, P.H)], 'wood_plank', tint=tuple(np.array(tint) * 0.55)); return
    backing(p, P, H, -0.09 if kind == 'plaster' else -0.05)
    if kind == 'v': planks(p, P, 'v', holes=H, tint=tint, **k)
    elif kind == 'u': planks(p, P, 'u', holes=H, tint=tint, lap=k.pop('lap', 0.05), **k)
    elif kind == 'sheet': sheets(p, P, holes=H, tint=tint, **k)
    elif kind == 'corr': corrugated(p, P, holes=H, tint=tint, **k)
    elif kind == 'plaster': plastered(p, P, H, wounds, tint=tint, **k)
    elif kind == 'brick': stones(p, P, 'brick_soot', holes=H, tint=tint, **k)
    elif kind == 'stone': stones(p, P, 'stone_ruin', holes=H, tint=tint, relief=0.6, depth=(0.03, 0.09), c=0.035, **k)
    for o in opens:
        m = P.frame(P.W / 2 + o['x'], o['v'])
        if o['t'] == 'win': window(p, m, o['w'], o['h'], o['lit'], shutters=o['sh'], **o['k'])
        elif o['t'] == 'door': globals_door(p, m, o['w'], o['h'], **o['k'])

import parts as _parts
globals_door = _parts.door

def soffit(p, S, below=None):
    """Boards under a floor, and the joists that carry it."""
    a, b, c, d = S.lo; quad(p, [d, c, b, a], [(0, 0), (S.x1 - S.x0, 0), (S.x1 - S.x0, S.y1 - S.y0), (0, S.y1 - S.y0)], 'wood_plank', tint=(0.40, 0.42, 0.46))

def house(W, D, floors, name='UND_House', seed=1, roof=None, plinth=0.32, wob=0.045, lean=None, timber=OLD, collide=True, n_joists=None):
    """floors: dicts with h, over, sides, grow, skew and walls f r l k = (kind, dict of wall() arguments); mids, rails, braces for the timber frame."""
    p = kit.Part(name, seed=seed); S = None; stack = []
    for i, f in enumerate(floors):
        g = f.get('grow', (0.03, 0.03, 0.05, 0.0)); s = f.get('skew', 0.05)
        S = Storey(-W / 2, W / 2, 0, D, 0, f['h'], g, skew=s, seed=seed + i) if S is None else S.above(f['h'], f.get('over', 0.4), f.get('sides', (0.1, 0.1)), f.get('back', 0.0), g, skew=s, seed=seed + i)
        stack.append(S)
        if i:
            soffit(p, S); reach = f.get('over', 0.4) + 0.25
            joists(p, S.lo[0], S.lo[1], (0, -1, 0), reach, n_joists or max(4, int(W / 0.95)), tint=timber) if f.get('joists', True) else None
        for k in 'frlk':
            q = f.get(k, ('v', dict(tint=(0.60, 0.67, 0.74), width=(0.34, 0.48)))); a = {'width': (0.29, 0.40), **q[1]} if k in 'rl' and q[0] in 'uv' else q[1]; wall(p, S.walls[k], q[0], **a)      # side walls: calmer, broader boards
        frame(p, S, walls=f.get('fw', 'frl'), tint=timber, mids=f.get('mids', {}), rails=f.get('rails', {}), braces=f.get('braces', {}), post=f.get('post', 0.22))
    if plinth:
        S0 = stack[0]; doors = [o for o in floors[0].get('f', ('', {}))[1].get('opens', ()) if o['t'] == 'door']
        for k in 'frl':
            P = S0.walls[k]; u = -0.12
            while u < P.W + 0.1:
                w = min(p.r.uniform(0.55, 1.25), P.W + 0.15 - u); c = u + w / 2 - P.W / 2
                if w > 0.2 and not (k == 'f' and any(abs(c - o['x']) < o['w'] / 2 + w / 2 - 0.05 for o in doors)): box(p, (w - 0.02, 0.36, plinth + p.r.uniform(-0.06, 0.06) + 0.3), mat='stone_ruin', c=0.035, jitter=0.02, skip='bk', tint=shade((0.8, 0.84, 0.9), p.r), m=P.frame(u + w / 2, -0.3, -0.02) @ mat4(r=(0, 0, 0)), wear=0.5)
                u += w
    p.stack = stack
    if roof: p.roof = roof(p, stack[-1])
    if collide:
        z = 0
        for S in stack: lo, hi = np.minimum(S.lo, S.hi).min(0), np.maximum(S.lo, S.hi).max(0); p.collider('House', (hi[0] - lo[0], hi[1] - lo[1], S.h), ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, S.lo[:, 2].mean() - 0.3))
    p.lean_ = lean; return p

def close(p, wob=0.045, seed=5, grm=1.2):
    """Last step of every house: damp foot, gentle crookedness, the lean of the whole stack."""
    grime(p, height=grm); p.wobble(wob, 4.0, seed)
    if p.lean_: p.lean(*p.lean_[:2], curve=p.lean_[2] if len(p.lean_) > 2 else 1.0)
    return p

def prop_beam(p, foot, head, w=0.2, tint=OLD): beam(p, [foot, head], w, w * 1.1, tint=shade(tint, p.r), side=0.04, ends=(1, 1)); box(p, (0.42, 0.42, 0.14), (foot[0], foot[1], foot[2] - 0.06), mat='stone_ruin', c=0.03, tint=(0.8, 0.8, 0.9)); return p

def dormer(p, x, y, z, w=1.2, h=1.1, d=1.4, lit=None, tint=COOL):
    """Little roof window. Front towards -y."""
    S = Storey(x - w / 2, x + w / 2, y, y + d, z, h, (0.03, 0.03, 0.06, 0), 0.02, seed=3); wall(p, S.front, 'v', [win(0, 0.2, w * 0.55, h * 0.66, lit, grid=(2, 2), frame=0.08)], tint=tint); wall(p, S.left, 'v', tint=tint); wall(p, S.right, 'v', tint=tint); gable(p, S, 0.5, 'y', (0.18, 0.2), 0.02, 'sheets', tint=RUST, rafters=0, wall_tint=tint, infill=(1, 0)); return p


# ================================================================== west side
def W0():
    """Firewood seller. Two quiet, dark storeys at the edge of the picture."""
    p = house(8.6, 5, [dict(h=3.0, f=('v', dict(opens=[door(1.6, tint=TEAL, hatch=AMBER), win(-1.8, 1.0, 1.1, 1.05, None, [(-1, 170), (1, 20)])], tint=(0.46, 0.54, 0.62), odd=[(OLD, 0.12)])), r=('v', dict(tint=(0.42, 0.5, 0.58))), braces={'r': [((0.3, 0.4), (3.4, 2.5))]}),
        dict(h=2.7, over=0.5, f=('plaster', dict(opens=[win(1.5, 0.85, 1.0, 1.1, AMBER, [(1, 165)])], wounds=[rag(rng(4), 1.8, 1.1, 0.8, 0.45)], tint=PLAS_D)), r=('u', dict(tint=(0.44, 0.52, 0.6))), mids={'f': [4.3]})], 'UND_House_W0', 11, lambda p, S: gable(p, S, 2.2, 'x', skin='shingles', skin2='sheets', tint=ROOF, wall_tint=COOL))
    return close(p)

def W2():
    """The candle maker: racks of hanging candles, warm timber, an awning, wax on everything."""
    p = house(8.2, 5, [dict(h=3.0, f=('v', dict(opens=[door(2.5, tint=WINE, hatch=AMBER, side=-1), win(-0.9, 0.95, 2.1, 1.25, AMBER, [], grid=(5, 3))], tint=(0.62, 0.62, 0.62), odd=[(WARM, 0.2), (DARK, 0.08)])), mids={'f': [5.4]}, braces={'l': [((0.4, 0.4), (3.0, 2.6))]}),
        dict(h=2.7, over=0.45, sides=(0.05, 0.05), f=('plaster', dict(opens=[win(1.9, 0.8, 0.95, 1.15, AMBER, [(-1, 160), (1, 172)], paint=TEAL), win(-2.2, 0.8, 0.95, 1.15, None, [(-1, 12), (1, 8)], paint=TEAL)], wounds=[rag(rng(8), 3.9, 0.75, 0.75, 0.4, 12)], tint=PLAS)), l=('u', dict(tint=(0.5, 0.56, 0.62))), braces={'f': [((0.3, 0.3), (1.2, 2.3)), ((7.9, 0.3), (7.1, 2.3))]}),
        dict(h=2.6, over=0.5, sides=(0.1, 0.1), f=('u', dict(opens=[win(-0.6, 0.75, 1.0, 1.1, None, [(-1, 165), (1, 140)])], tint=(0.52, 0.56, 0.60), odd=[(SAND, 0.08)])), l=('u', dict(tint=(0.46, 0.52, 0.58))), mids={'f': [5.6]})], 'UND_House_W2', 22, lambda p, S: gable(p, S, 2.5, 'y', (0.5, 0.65), skin='shingles', skin2='sheets', tint=ROOF, wall='planks', wall_tint=(0.5, 0.56, 0.6), tip=0.3))
    for x in (-3.9, 0.9, 3.9): knee(p, (x, -0.10, 1.9), (x, -0.5, 2.95))
    for x in (-3.8, 3.8): knee(p, (x, -0.55, 4.75), (x, -1.05, 5.7), w=0.15)
    a = leanto(p, (-3.3, -0.12, 2.75), (1.5, -0.12, 2.75), 1.35, 0.55, 'planks', tint=(0.56, 0.6, 0.62)); [prop_strut(p, (x, -0.08, 1.75), (x, -1.18, 2.22)) for x in (-3.0, 1.2)]
    pr.candle_rack(p, (-2.9, -1.05, 2.05), (1.1, -1.05, 2.05), n=15); pr.candle_rack(p, (-2.7, -0.62, 2.12), (0.9, -0.62, 2.12), n=12)
    for x, y, z, t in ((-2.8, -1.05, 2.05, 2.36), (1.0, -1.05, 2.05, 2.36), (-2.6, -0.62, 2.12, 2.52), (0.8, -0.62, 2.12, 2.52)): p.tube([(x, y, z), (x, y, t)], 0.013, 'rope', seg=4)
    pr.lantern(p, (3.7, -0.62, 2.35), 'amber', 'cage', light=(8.0, 1.2)); return p

def prop_strut(p, a, b, w=0.10, tint=OLD): return beam(p, [a, b], w, w, tint=shade(tint, p.r), ends=(2, 2), c=0.012, step=9)

def W3():
    """Rope walker's tower: four storeys, each further out, held up by raking beams. The box window is somebody's whole bedroom."""
    lap = (0.42, 0.50, 0.60)
    p = house(8.0, 5, [dict(h=2.9, f=('sheet', dict(opens=[door(-2.4, tint=BLUE), hole(1.2, 0.7, 2.4, 1.5)], tint=RUST_D, odd=[(RUST, 0.3), (TEAL, 0.12)])), r=('sheet', dict(tint=RUST_D)), mids={'f': [2.7]}),
        dict(h=2.7, over=0.42, sides=(0.0, 0.1), f=('v', dict(opens=[win(2.2, 0.8, 0.95, 1.1, AMBER, [(1, 160)]), win(0.6, 0.9, 0.6, 0.8, None, grid=(2, 2))], tint=lap, odd=[(OLD, 0.12)])), r=('v', dict(tint=lap)), braces={'f': [((0.4, 0.3), (2.6, 2.3))]}),
        dict(h=2.6, over=0.38, sides=(0.1, 0.0), f=('plaster', dict(opens=[win(-2.5, 0.8, 0.9, 1.1, None, [(-1, 170), (1, 60)], paint=WINE)], wounds=[rag(rng(3), 6.4, 1.6, 0.8, 0.42, 11)], tint=PLAS_D)), r=('u', dict(tint=lap)), mids={'f': [4.4]}),
        dict(h=2.6, over=0.38, sides=(0.1, 0.15), f=('u', dict(opens=[win(0.4, 0.7, 1.15, 1.2, AMBER, [(-1, 172)])], tint=lap, odd=[(BLUE, 0.1)])), r=('u', dict(tint=lap)), l=('u', dict(tint=lap)), braces={'f': [((7.8, 0.3), (6.3, 2.2))]})], 'UND_House_W3', 33, lambda p, S: gable(p, S, 2.2, 'x', (0.6, 0.45), skin='sheets', tint=RUST_D, wall_tint=lap, tip=0.5), lean=(-1.0, (0, -1), 1.3))
    P = p.stack[0].front; sh = Patch(*[P(u, v, -0.7) for u, v in ((3.9, 0.6), (6.5, 0.6), (6.5, 2.3), (3.9, 2.3))]); backing(p, sh, d=0, tint=(0.3, 0.26, 0.24)); box(p, (2.7, 0.9, 0.10), (1.2, -0.05, 0.64), mat='wood_plank', tint=WARM)   # the open workshop hatch
    for x in (0.05, 2.35): quad(p, [(x, -0.02, 0.6), (x, 0.7, 0.6), (x, 0.7, 2.3), (x, -0.02, 2.3)][::1 if x < 1 else -1], [(0, 0), (1, 0), (1, 1), (0, 1)], 'wood_plank', tint=(0.3, 0.3, 0.32))
    quad(p, [(0, 0.0, 2.24), (0, 0.72, 2.24), (2.4, 0.72, 2.24), (2.4, 0, 2.24)], [(0, 0), (1, 0), (1, 1), (0, 1)], 'wood_plank', tint=(0.3, 0.3, 0.32)); beam(p, [(-0.1, -0.03, 2.27), (2.6, -0.03, 2.27)], 0.2, 0.2, ends=(1, 1), tint=OLD)
    for i in range(3): pr.coil(p, (0.55 + i * 0.7, 0.30, 0.74), 0.24 - 0.02 * i, 3 + i % 2)
    pr.lantern(p, (1.2, 0.1, 2.16), 'amber', 'jar', light=(7.0, 1.0))
    for x, y, z in ((-3.7, -1.35, 5.45), (3.7, -1.0, 5.45)): prop_beam(p, (x, -0.62 if x > 0 else -0.55, 0.0), (x * 1.0, y + 0.32, z), 0.21)
    for x in (-3.4, 0.4, 3.6): knee(p, (x, -1.12, 7.2), (x, -1.7, 8.15), w=0.16)
    bx = Storey(0.9, 2.7, -1.75, -0.9, 6.15, 1.75, (0.05, 0.05, 0.10, 0), 0.03, seed=9); soffit(p, bx); wall(p, bx.front, 'v', [win(0, 0.35, 1.1, 1.05, AMBER, grid=(4, 3), frame=0.09)], tint=TEAL); wall(p, bx.left, 'v', [], tint=TEAL); wall(p, bx.right, 'v', [], tint=TEAL); frame(p, bx, post=0.13, plate=0.12, sill=0.12, walls='frl', proud=0.04); leanto(p, (0.75, -1.05, 8.25), (2.85, -1.05, 8.25), 1.05, 0.38, 'sheets', tint=RUST, beams=False)
    for x in (1.1, 2.5): knee(p, (x, -0.95, 5.3), (x, -1.55, 6.15), w=0.13)
    ladder(p, (-3.2, -1.15, 0.0), (-3.35, -0.62, 2.9)); return p

def W4():
    """The bridge keeper. One low storey, an outside stair, a platform."""
    p = house(6.2, 4.6, [dict(h=2.7, f=('plaster', dict(opens=[door(-2.0, tint=SAND, hatch=AMBER), win(-0.55, 0.9, 0.9, 1.05, AMBER, [], paint=WINE)], wounds=[rag(rng(12), 5.2, 1.3, 0.5, 0.6)], tint=PLAS)), r=('v', dict(tint=(0.62, 0.70, 0.76), opens=[win(0.2, 0.95, 0.8, 0.9, None, [(-1, 20)])])), l=('v', dict(tint=(0.62, 0.70, 0.76))), braces={'r': [((0.3, 0.3), (1.6, 2.3))]})], 'UND_House_W4', 44, lambda p, S: gable(p, S, 1.5, 'x', (0.55, 0.35), skin='shingles', skin2='sheets', tint=ROOF, wall_tint=(0.5, 0.56, 0.62)))
    return p

def W5():
    """Water seller: low shed, two tanks on trestles."""
    p = house(8.0, 4.4, [dict(h=2.4, f=('corr', dict(opens=[door(1.7, tint=TEAL), win(-1.7, 0.9, 1.3, 0.8, None, [], grid=(3, 2))], tint=(0.52, 0.56, 0.64))), r=('v', dict(tint=(0.68, 0.74, 0.80))), l=('v', dict(tint=(0.68, 0.74, 0.80))), k=('v', dict(tint=(0.62, 0.70, 0.78), width=(0.3, 0.42))), fw='frlk')], 'UND_House_W5', 55, lambda p, S: gable(p, S, 1.25, 'x', (0.5, 0.4), skin='sheets', skin2='shingles', tint=RUST, wall_tint=(0.5, 0.56, 0.6)))
    return p

def W6():
    """Eel smoker: boards and a smoke hood."""
    p = house(8.0, 4.6, [dict(h=2.6, f=('u', dict(opens=[door(-2.2, tint=OLD, hatch=AMBER), win(1.4, 0.95, 1.2, 0.95, AMBER, [(1, 165)])], tint=(0.68, 0.74, 0.80), odd=[(WARM, 0.12)])), r=('u', dict(tint=(0.66, 0.72, 0.78))), l=('u', dict(tint=(0.66, 0.72, 0.78))), k=('v', dict(tint=(0.62, 0.70, 0.78), width=(0.3, 0.42))), fw='frlk')], 'UND_House_W6', 66, lambda p, S: gable(p, S, 1.5, 'y', (0.45, 0.5), skin='shingles', skin2='sheets', tint=ROOF, wall_tint=(0.5, 0.56, 0.6)))
    return p


# ================================================================== east side
def E0():
    """Net mender. Dark sheets below, boards above."""
    p = house(8.6, 5, [dict(h=3.0, f=('sheet', dict(opens=[door(-1.8, tint=(0.80, 0.52, 0.42), hatch=AMBER), win(1.8, 1.0, 1.2, 0.95, None)], tint=RUST_D, odd=[(RUST, 0.2)])), l=('sheet', dict(tint=RUST_D))),
        dict(h=2.8, over=0.5, f=('u', dict(opens=[win(-1.6, 0.8, 1.0, 1.1, pane('#FFB057', 0.82), [(-1, 170), (1, 15)])], tint=(0.44, 0.52, 0.6))), l=('u', dict(tint=(0.44, 0.52, 0.6))))], 'UND_House_E0', 71, lambda p, S: gable(p, S, 2.0, 'x', skin='sheets', tint=RUST_D, wall_tint=COOL))
    return p

def E1():
    """The grocer behind the market stall: one wide amber window, a big calm plaster wall above it."""
    p = house(8.6, 5, [dict(h=3.1, f=('v', dict(opens=[win(1.0, 0.85, 2.5, 1.45, pane('#FFA646', 0.80), [], grid=(5, 3), frame=0.15), door(-2.9, tint=WINE, hatch=AMBER)], tint=(0.52, 0.56, 0.60), odd=[(OLD, 0.15), (TEAL, 0.06)])), mids={'f': [2.3, 7.2]}),
        dict(h=2.8, over=0.45, f=('plaster', dict(opens=[win(-1.9, 0.85, 1.05, 1.15, None, [(-1, 168), (1, 28)], paint=TEAL), win(2.6, 0.85, 1.05, 1.15, AMBER, [(-1, 20), (1, 160)], paint=TEAL)], wounds=[rag(rng(21), 4.7, 0.62, 0.95, 0.34, 13), rag(rng(5), 0.95, 2.05, 0.36, 0.28, 9)], tint=PLAS)), braces={'f': [((0.25, 0.3), (1.0, 2.4)), ((8.5, 0.3), (7.8, 2.4))]})], 'UND_House_E1', 81, lambda p, S: gable(p, S, 2.3, 'x', (0.6, 0.4), skin='shingles', skin2='sheets', tint=ROOF, wall_tint=COOL))
    for x in (-4.0, -1.9, 3.0, 4.1): knee(p, (x, -0.10, 2.0), (x, -0.5, 3.05))
    for i, (x, h, R) in enumerate(((-0.08, 0.34, 0.10), (0.14, 0.24, 0.09), (0.36, 0.44, 0.07), (0.62, 0.20, 0.12), (1.38, 0.30, 0.11), (1.66, 0.46, 0.08), (1.90, 0.22, 0.10), (2.08, 0.36, 0.07))): turn(p, [(R * 0.9, 0), (R, h * 0.5), (R * 0.8, h * 0.8), (R * 0.4, h * 0.86), (R * 0.45, h, 1), (0, h)], 'metal_dark', 8, at=(x, 0.035, 0.90), tint=(0.35, 0.30, 0.28), scale=(1, 0.35, 1))
    pr.figure(p, (1.27, 0.066, 0.86), 'reach', 0.94, flip=True); S = p.stack[1].front; pr.figure(p, S.frame(S.W / 2 + 2.52, 0.86, -0.076), 'lean', 0.90)
    pr.hanging(p, ((-0.22, 0.05, 2.28), (0.62, 0.05, 2.28)), 0.84, 0.52, '#8A4A3A', 0.0, 4, 3); pr.hanging(p, ((1.42, 0.05, 2.28), (2.22, 0.05, 2.28)), 0.80, 0.44, '#8A4A3A', 0.0, 4, 5)
    return p

def E2():
    """The washerwoman: plaster and patches, shutters, a pulley with a basket."""
    p = house(7.8, 5, [dict(h=3.0, f=('plaster', dict(opens=[door(2.2, tint=TEAL), win(-1.3, 1.0, 1.0, 1.05, None, [(-1, 15), (1, 6)], paint=WINE)], wounds=[rag(rng(31), 4.4, 0.8, 0.6, 0.5, 11)], tint=PLAS_D)), r=('v', dict(tint=(0.42, 0.5, 0.58))), mids={'l': [2.9]}),
        dict(h=2.8, over=0.3, f=('v', dict(opens=[win(-1.8, 0.8, 0.95, 1.15, None, [(-1, 170), (1, 165)], paint=SAND), win(1.6, 0.8, 0.95, 1.15, AMBER, [(1, 158)], paint=SAND)], tint=(0.48, 0.54, 0.6), odd=[(OLD, 0.15)])), r=('v', dict(tint=(0.56, 0.62, 0.68), opens=[win(-1.35, 0.40, 0.72, 0.92, AMBER, [(1, 150)], grid=(2, 3), paint=TEAL)])), mids={'f': [3.9], 'l': [2.6]}),
        dict(h=2.6, over=0.32, f=('plaster', dict(opens=[win(0.5, 0.8, 1.05, 1.1, AMBER, [(-1, 165), (1, 150)], paint=TEAL)], wounds=[rag(rng(41), 1.5, 1.6, 0.6, 0.4)], tint=PLAS)), r=('u', dict(tint=(0.44, 0.52, 0.6))), braces={'f': [((0.3, 0.3), (1.0, 2.2)), ((7.6, 0.3), (6.8, 2.2))]})], 'UND_House_E2', 92, lambda p, S: gable(p, S, 2.6, 'y', (0.5, 0.6), skin='sheets', skin2='shingles', tint=RUST, wall='planks', wall_tint=(0.46, 0.52, 0.58), tip=-0.3))
    for x in (-3.6, 0.6, 3.6): knee(p, (x, -0.10, 1.9), (x, -0.45, 2.95))
    pr.pulley(p, (2.5, -0.62, 8.9), drop=2.3); return p

def E3():
    """The den with the moth sign: rust sheets, four storeys leaning over the alley."""
    p = house(8.2, 5, [dict(h=2.9, f=('sheet', dict(opens=[door(-2.2, tint=(0.62, 0.34, 0.5)), win(1.6, 1.05, 1.3, 0.85, None, grid=(3, 2))], tint=RUST_D, odd=[(RUST, 0.25), (BLUE, 0.12)])), l=('sheet', dict(tint=RUST_D)), mids={'f': [2.9]}),
        dict(h=2.8, over=0.26, f=('sheet', dict(opens=[win(-1.9, 0.9, 0.9, 1.05, None, [(-1, 20), (1, 160)], paint=OLD)], tint=RUST, odd=[(RUST_D, 0.35), (TEAL, 0.12)])), l=('v', dict(tint=(0.42, 0.5, 0.58))), mids={'f': [5.2]}),
        dict(h=2.7, over=0.26, f=('v', dict(opens=[win(1.6, 0.8, 0.95, 1.1, '#FF9AD0', [(1, 165)], paint=BLUE)], tint=(0.44, 0.5, 0.58), odd=[(OLD, 0.12)])), l=('corr', dict(tint=RUST_D)), braces={'f': [((0.3, 0.3), (2.4, 2.2))]}),
        dict(h=2.6, over=0.26, f=('corr', dict(opens=[win(-1.5, 0.75, 1.1, 1.1, AMBER, [(-1, 165)])], tint=RUST_D)), r=('corr', dict(tint=RUST_D)), l=('u', dict(tint=(0.44, 0.52, 0.6), opens=[win(0.4, 0.8, 0.9, 1.0, AMBER, [(1, 160)])])), mids={'f': [4.6]})], 'UND_House_E3', 103, lambda p, S: gable(p, S, 1.9, 'x', (0.5, 0.45), skin='corrugated', tint=RUST_D, wall_tint=(0.44, 0.52, 0.6)), lean=(2.0, (0, -1), 1.2))
    for x in (-3.8, 0.7, 3.8): knee(p, (x, -0.12, 1.95), (x, -0.4, 2.85))
    for x, r, c in ((3.0, 0.13, COOL), (3.38, 0.085, (0.8, 0.6, 0.5)), (3.68, 0.10, OLD)): pipe(p, [(x, -0.28, -0.1), (x, -0.30, 2.5), (x, -0.62, 3.1), (x, -0.70, 8.4), (x - 0.5, -1.25, 8.9), (x - 0.5, -1.32, 12.0 - x * 0.4)], r, 'metal_dark' if r > 0.09 else 'metal_rust', tint=c)
    pr.moth_sign(p, (-0.9, -1.35, 6.7)); return p

def E5():
    """Tank keeper: bricks below, rust above, one big tank."""
    p = house(8.0, 5, [dict(h=3.0, f=('brick', dict(opens=[door(2.4, tint=TEAL), win(-1.2, 1.0, 1.5, 1.0, None, grid=(4, 2))], tint=(0.75, 0.8, 0.9))), r=('brick', dict(tint=(0.50, 0.58, 0.70))), l=('brick', dict(tint=(0.7, 0.76, 0.86)))),
        dict(h=2.4, over=0.4, f=('sheet', dict(opens=[win(1.4, 0.7, 1.0, 1.05, None, [(1, 165)])], tint=RUST, odd=[(TEAL, 0.15), (RUST_D, 0.3)])), r=('sheet', dict(tint=(0.23, 0.23, 0.27), size=(0.64, 0.80), clean=3, vary=0.16, slip=0.03)), l=('u', dict(tint=(0.46, 0.54, 0.6))), mids={'f': [3.2]}, k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))))], 'UND_House_E5', 111, lambda p, S: gable(p, S, 1.7, 'y', (0.5, 0.6), skin='shingles', skin2='sheets', tint=ROOF, wall_tint=(0.46, 0.52, 0.58)))
    return p

def E6():
    """The tinker's open workshop front."""
    p = house(7.4, 4.8, [dict(h=2.8, f=('v', dict(opens=[door(-2.4, tint=WINE), win(1.0, 0.9, 2.4, 1.2, AMBER, [], grid=(5, 3))], tint=(0.52, 0.58, 0.62), odd=[(WARM, 0.12)])), l=('v', dict(tint=(0.46, 0.54, 0.6))), k=('v', dict(tint=(0.4, 0.48, 0.56), width=(0.3, 0.42))), fw='frlk')], 'UND_House_E6', 121, lambda p, S: gable(p, S, 1.8, 'x', (0.6, 0.4), skin='sheets', tint=RUST_D, wall_tint=(0.5, 0.56, 0.6)))
    return p

# side (1 west, -1 east), z south end, z north end, set back, extra turn in degrees
PLOTS = dict(W0=(1, 192, 183.4, 1.0, 0), W2=(1, 171.6, 163.4, 0, 0), W3=(1, 162.6, 154, 0, 0), W4=(1, 148.6, 142.4, 0.5, 0), W5=(1, 141, 133, 0.8, 0), W6=(1, 132, 124, 1.0, 0), E0=(-1, 192, 183.4, 1.0, 0), E1=(-1, 181.4, 172.8, 2.2, 0), E2=(-1, 171.6, 163.8, 0, 0), E3=(-1, 163, 154.8, 0, 0), E5=(-1, 138.5, 130.5, 0.9, 0), E6=(-1, 129.5, 122, 0.9, 0))
def at_plot(name): s, a, b, st, turn = PLOTS[name]; return plot(s, (a + b) / 2, 2.1 + st, turn)
