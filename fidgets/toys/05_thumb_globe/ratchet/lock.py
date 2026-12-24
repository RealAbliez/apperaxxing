"""Adds the ramped lock and the clicking ratchet to the plain pod and collar, and cuts a short test ring from the pod.
   python3 lock.py BLANKS_DIR OUT_DIR
Angles are seen from above, anticlockwise positive. The collar drops in at 40 degrees and is turned clockwise, towards 0."""
import sys, numpy as np, trimesh, manifold3d as md
B, O = sys.argv[1], sys.argv[2]
FOOT, NECK, BORE = -5.7, 20.5, 21.25
REACH, EDGE = 2.0, 1.2                       # lugs: how far they stand out and how tall they are at the outer edge; 45 degree tops
HALF, TRAVEL, S = 12.0, 40.0, 0.07           # half a lug, how far it turns, and how steep the ramp is (mm for each degree)
TIGHT = 5.0                                  # drawn sizes pull tight here. A big print does so sooner, a small one later
LEAF_R, LEAF_T, LEAF_H, TIP = 20.5, 1.0, 2.7, 21.72      # clicking arm: outer radius, thickness, height, and reach of its bump
BUMP_R, NOTCH_R, STEP = 2.5, 2.65, 10.0      # the bump, the notches it falls into, and degrees between clicks
def load(f): m = trimesh.load(f); m.merge_vertices(); return md.Manifold(md.Mesh(np.asarray(m.vertices, 'f4'), np.asarray(m.faces, 'u4')))
def sweep(poly, a0, a1, rise=0.0, zero=0.0, n=None):
    """Turns an (r, z) outline from angle a0 to a1, climbing `rise` mm for each degree past `zero`."""
    n = n or max(2, int(abs(a1 - a0) / 1.5) + 1); A = np.linspace(a0, a1, n); k = len(poly); V, F = [], []
    for a in A: c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); V += [(r * c, r * s, z + (rise * (a - zero) if up else 0)) for r, z, up in poly]
    for i in range(n - 1):
        for j in range(k): p, q = i * k + j, i * k + (j + 1) % k; F += [(p, q + k, q), (p, p + k, q + k)]
    e = (n - 1) * k; F += [(0, j, j + 1) for j in range(1, k - 1)] + [(e, e + j + 1, e + j) for j in range(1, k - 1)]
    m = md.Manifold(md.Mesh(np.array(V, 'f4'), np.array(F, 'u4')))
    if m.volume() < 0: m = md.Manifold(md.Mesh(np.array(V, 'f4'), np.array(F, 'u4')[:, ::-1]))
    assert m.status() == md.Error.NoError, m.status(); return m
def three(m): return m + m.rotate((0, 0, 120)) + m.rotate((0, 0, 240))
def post(r, rad, ang, z0, z1, n=48): return md.Manifold.cylinder(z1 - z0, rad, rad, n).translate((r * np.cos(np.radians(ang)), r * np.sin(np.radians(ang)), z0))
OUT = NECK + REACH                           # 22.5
# --- collar ---
collar = load(B + '/crown.stl')
# thinner neck behind each arm, closing at 45 degrees into the seat above
room = sweep([(18.2, FOOT - 1, 0), (24, FOOT - 1, 0), (24, 0.0, 0), (20.5, -0.9, 0), (18.2, -3.2, 0)], 17.5, 78)
collar -= three(room)
# lug, centred on angle 0. Its top is a 45 degree cone that climbs with the ramp; first layers are cut back.
lug = sweep([(19.5, FOOT, 0), (OUT - 0.5, FOOT, 0), (OUT, FOOT + 0.5, 0), (OUT, FOOT + EDGE, 1), (19.5, FOOT + EDGE + OUT - 19.5, 1)], -HALF, HALF, S)
collar += three(lug)
arm = sweep([(LEAF_R - LEAF_T, FOOT, 0), (LEAF_R, FOOT, 0), (LEAF_R, FOOT + LEAF_H, 0), (LEAF_R - LEAF_T, FOOT + LEAF_H, 0)], 11, 63)
web = sweep([(17.6, FOOT, 0), (LEAF_R, FOOT, 0), (LEAF_R, FOOT + LEAF_H, 0), (17.6, FOOT + LEAF_H, 0)], 11, 18.5)
bump = post(TIP - BUMP_R, BUMP_R, 60, FOOT, FOOT + LEAF_H) - post(0, LEAF_R - LEAF_T, 0, FOOT - 1, FOOT + 5, 180)
heel = sweep([(LEAF_R, FOOT - 1, 0), (25, FOOT - 1, 0), (25, FOOT + 0.5 + 25 - TIP, 0), (TIP - 0.5, FOOT, 0), (LEAF_R, FOOT - 0.4, 0)], 45, 75)
collar += three(arm + web + (bump - heel))
# --- pod ---
FLOOR, GR = FOOT - 0.8, OUT + 0.75           # 23.25
pod = load(B + '/pod.stl')
roof = FOOT + EDGE - S * TIGHT - 0.75         # height of the roof at GR when a lug's own ramp point is at angle 0
groove = sweep([(15, FLOOR, 0), (GR, FLOOR, 0), (GR, roof, 1), (21.15, roof + GR - 21.15, 1), (15, roof + GR - 21.15, 1)], -HALF - 1.5, TRAVEL + HALF + 3.5, S)
door = sweep([(15, FLOOR, 0), (GR, FLOOR, 0), (GR, 8, 0), (15, 8, 0)], TRAVEL - HALF - 3.5, TRAVEL + HALF + 3.5)
pod -= three(groove) + three(door)
clicks = [TRAVEL + 60 - i * STEP for i in range(5)]              # 100 is where it drops in, then 90, 80, 70, 60
nn = md.Manifold()
for c in clicks: nn += post(TIP - BUMP_R, NOTCH_R + (0.35 if c == clicks[0] else 0), c, FLOOR, 8)
pod -= three(nn)
ring = pod ^ md.Manifold.cylinder(30, 60, 60, 64).translate((0, 0, -9.7)) ^ (md.Manifold.cylinder(40, 25.3, 25.3, 180).translate((0, 0, -20)))
def save(m, n):
    m = m.simplify(0.002); q = m.to_mesh(); t = trimesh.Trimesh(np.asarray(q.vert_properties[:, :3], float), q.tri_verts, process=False); print(n, m.status(), 'pieces', len(m.decompose()), t.bounds.round(2).tolist(), 'watertight', t.is_watertight, 'volume', round(t.volume)); t.export(f'{O}/{n}.stl'); return t
XML = '<?xml version="1.0" encoding="UTF-8"?>\n'
def write(f, items):
    """items: (name, mesh, x, y of the lower left corner on the bed)"""
    import zipfile; ob, it = '', ''
    for k, (n, t, x, y) in enumerate(items, 1):
        v = t.vertices - t.bounds[0] + [x, y, 0]; ob += '<object id="%d" name="%s" type="model"><mesh><vertices>%s</vertices><triangles>%s</triangles></mesh></object>' % (k, n, ''.join('<vertex x="%.5f" y="%.5f" z="%.5f"/>' % tuple(a) for a in v), ''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(a) for a in t.faces)); it += '<item objectid="%d"/>' % k
    with zipfile.ZipFile(f, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr('[Content_Types].xml', XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', XML + '<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>%s</resources><build>%s</build></model>' % (ob, it))
c, p, r = save(collar, 'collar'), save(pod, 'pod_new'), save(ring, 'ring')
write('1-print-first-collar-and-test-ring.3mf', [('New collar', c, 55, 85), ('Test ring', r, 112, 85)]); write('2-new-pod.3mf', [('New pod', p, 78, 84)])
