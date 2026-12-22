"""Procedural buildings from surveyed footprints. Usage: buildings.py DATA_DIR
Writes DATA_DIR/buildings.pkl : list of dict(name, mesh, windows, origin) + shop signs."""
import sys, pickle, zlib, collections, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np, shapely
from shapely import STRtree, Point, LineString, Polygon, box
from geom import *

# nominal window/door unit sizes (metres) -- the units themselves are modelled in units.py
WIN = dict(sash66=(1.05, 1.85), sash22=(1.0, 1.75), case=(1.35, 1.25), tall=(1.1, 2.1), panel=(1.5, 3.0), arch=(1.2, 2.2), lancet=(1.4, 4.0), shop=(3.0, 3.0),
           door=(1.1, 2.7), gdoor=(2.0, 2.6), dormer=(1.3, 1.5), bay=(2.3, 2.4), balcony=(3.0, 1.1), roller=(3.6, 3.4), ribbon=(2.4, 1.5), louvre=(2.4, 1.2), pot=(.3, .7), ac=(1.6, 1.2), awning=(3.0, 1.0), solar=(1.7, 1.0))
import ornament
assert not set(WIN) & set(ornament.SIZE); WIN.update(ornament.SIZE)
WT = {k: i for i, k in enumerate(WIN)}

PASTEL = [(.93, .86, .70), (.86, .66, .52), (.62, .74, .80), (.92, .80, .55), (.80, .55, .50), (.70, .80, .68), (.95, .93, .88), (.88, .74, .78), (.55, .65, .75), (.95, .95, .93), (.90, .70, .40), (.72, .45, .42), (.60, .72, .62)]
CREAMS = [(.93, .90, .82), (.88, .84, .74), (.95, .94, .90), (.84, .80, .72), (.90, .88, .84), (.80, .78, .74)]
stone = lambda t, l: tuple(np.clip(1 + l + np.array((t[0], .2 * t[0] + .15 * t[1], -t[0])), .7, 1.25))     # natural variation: warm to cool, never green or pink
SHOPC = [(.03, .05, .09), (.05, .12, .08), (.25, .03, .04), (.02, .02, .02), (.55, .53, .48), (.10, .10, .11), (.30, .20, .10), (.04, .16, .24), (.13, .17, .11), (.65, .65, .62), (.17, .04, .08), (.08, .22, .22)]
W1 = (1, 1, 1)
S = lambda **k: k
STYLES = dict(
    georgian_stone=S(wall='ashlar', trim='ashlar', win='sash66', bay=2.6, fh=3.3, gfh=3.7, sill=.75, para='cornice', roof='hidden', rear='rubble', surround=1, course=1),
    georgian_brick=S(wall='brick', trim='ashlar', win='sash66', bay=2.7, fh=3.4, gfh=3.7, sill=.75, para='cornice', roof='hidden', rear='brick', surround=1, course=1),
    georgian_render=S(wall='render', trim='render', win='sash66', bay=2.6, fh=3.1, gfh=3.3, sill=.75, para='cornice', roof='gable', rear='render', surround=1, course=0),
    victorian_terrace=S(wall='render', trim='ashlar', win='sash22', bay=2.6, fh=2.95, gfh=3.0, sill=.75, para='eaves', roof='gable', rear='render', surround=1, course=0),
    victorian_villa=S(wall='rubble', trim='ashlar', win='sash22', bay=2.8, fh=3.2, gfh=3.4, sill=.75, para='eaves', roof='hip', rear='rubble', surround=1, course=1),
    victorian_commercial=S(wall='ashlar', trim='ashlar', win='arch', bay=2.4, fh=3.7, gfh=4.2, sill=.8, para='cornice', roof='hidden', rear='brick', surround=1, course=1),
    warehouse=S(wall='brick', trim='brick_buff', win='arch', bay=3.0, fh=3.4, gfh=3.8, sill=.7, para='plain', roof='gable', rear='brick', surround=1, course=1),
    retail50=S(wall='ashlar', trim='concrete', win='case', bay=2.4, fh=3.5, gfh=4.3, sill=1.0, para='plain', roof='flat', rear='brick', surround=0, course=1),
    office60=S(wall='concrete', trim='concrete', win='ribbon', bay=2.6, fh=3.3, gfh=3.9, sill=.95, para='plain', roof='flat', rear='concrete', surround=0, course=1),
    office_modern=S(wall='cladding', trim='cladding', win='tall', bay=1.6, fh=3.7, gfh=4.4, sill=.5, para='plain', roof='flat', rear='cladding', surround=0, course=0, wh=2.7, ww=1.25),
    office_glass=S(wall='cladding', trim='cladding', win='panel', bay=1.55, fh=3.7, gfh=4.4, sill=.18, para='plain', roof='flat', rear='cladding', surround=0, course=0, wh=3.3, ww=1.47),
    flats_modern=S(wall='brick', trim='cladding', win='tall', bay=3.1, fh=2.95, gfh=3.4, sill=.2, para='plain', roof='flat', rear='brick', surround=0, course=0, balc=1, ww=1.5, wh=2.25),
    flats60=S(wall='brick', trim='concrete', win='case', bay=2.9, fh=2.75, gfh=2.9, sill=.95, para='plain', roof='flat', rear='brick', surround=0, course=1, ww=1.8),
    house_modern=S(wall='brick', trim='concrete', win='case', bay=2.9, fh=2.6, gfh=2.6, sill=.95, para='eaves', roof='gable', rear='brick', surround=0, course=0),
    container=S(wall='seam', trim='metal', win='tall', bay=3.0, fh=2.7, gfh=2.7, sill=.15, para='plain', roof='flat', rear='seam', surround=0, course=0, ww=2.2, wh=2.2),
    shed=S(wall='seam', trim='metal', win='ribbon', bay=6., fh=5., gfh=5.5, sill=3.2, para='eaves', roof='gable', rear='seam', surround=0, course=0, wh=1.1),
    garage=S(wall='render', trim='concrete', win='case', bay=99., fh=2.6, gfh=2.6, sill=1., para='plain', roof='flat', rear='render', surround=0, course=0),
    carpark=S(wall='concrete', trim='concrete', win='louvre', bay=2.7, fh=3.0, gfh=3.2, sill=1.1, para='plain', roof='flat', rear='concrete', surround=0, course=0, ww=2.45, wh=1.5),
    church=S(wall='rubble', trim='ashlar', win='lancet', bay=4.2, fh=9., gfh=9., sill=2.2, para='eaves', roof='gable', rear='rubble', surround=1, course=0),
    tudor=S(wall='render', trim='timber', win='case', bay=1.9, fh=2.7, gfh=2.9, sill=.95, para='eaves', roof='gable', rear='render', surround=0, course=0, tint=(.90, .87, .78)),
    civic=S(wall='ashlar', trim='ashlar', win='tall', bay=2.9, fh=3.9, gfh=4.3, sill=.8, para='cornice', roof='hidden', rear='ashlar', surround=1, course=1))

# hand-assigned styles / corrections for well known buildings (name -> overrides)
KNOWN = {
    'Bristol City Hall': S(style='civic', wall='brick', tint=(1.05, 1.0, .95), floors=5, h=15.5, roof='mansard', rmat='seam', rtint=(.34, .36, .38), pil=0), 'Wills Memorial Building': S(style='civic', wall='ashlar', win='lancet', floors=2, h=15, ww=1.6, wh=4.6, sill=1.2, bay=3.4),
    'Bristol Royal Infirmary': S(style='office60'), "BRI Queen's Building": S(style='office60', floors=8), 'BRI King Edward Building': S(style='georgian_brick', floors=5),
    'The Galleries': S(style='retail50', wall='brick', floors=3), 'Horizon': S(style='office_modern', floors=5), 'Marks & Spencer': S(style='retail50'), 'Primark': S(style='retail50', floors=4),
    'Debenhams': S(style='retail50', floors=5), 'Corn Exchange': S(style='civic', floors=3), 'Bristol Crown Court': S(style='civic', wall='ashlar'), 'Central Library': S(style='civic', floors=4),
    'Bristol Hippodrome': S(style='victorian_commercial', floors=4, wall='brick'), 'Bristol Old Vic': S(style='civic', floors=3), 'Bristol Beacon': S(style='victorian_commercial', wall='brick_buff', floors=4),
    'Majestic Hotel': S(style='office60'), 'Bristol Tower': S(style='office60', wall='cladding', tint=(.82, .84, .86), floors=16, fh=3.0), 'Beacon Tower': S(style='office60', floors=14),
    'Castlemead': S(style='office60', floors=18, wall='brick_buff', fh=3.5), 'Bristol Marriott Royal Hotel': S(style='georgian_stone', floors=5), 'M Shed': S(style='shed', floors=2, wall='cladding', tint=(.60, .63, .66), h=11.5, win='panel', bay=3.4, fh=5.2, gfh=6., sill=.5, ww=2.7, wh=3.9, known_flat=1),
    'We The Curious': S(style='shed', wall='rubble', h=11.0, win='panel', known_flat=1), 'Arnolfini': S(style='warehouse', wall='rubble', floors=5, h=19.0), 'The Granary': S(style='warehouse', floors=9, wall='brick', h=30),
    'Central Telephone Exchange': S(style='office60', floors=5), 'Bush House': S(style='warehouse', wall='rubble'), 'Bristol Cathedral Choir School': S(style='victorian_villa', floors=3),
    'Bristol Aquarium': S(style='shed', wall='cladding', h=11, win='panel', known_flat=1), 'Bristol Bus & Coach Station': S(style='office_glass', floors=2),
    'L Shed': S(style='shed', floors=2, h=9.8, wall='brick', win='case', tint=(.95, .92, .9)), 'Transit Shed W': S(style='shed', h=9.5, win='gdoor', wall='brick_buff'), "Canon's House": S(style='civic', floors=4, wall='ashlar', win='panel'), 'Lloyds Banking Group': S(style='civic', floors=4, wall='ashlar'),
    'The Llandoger Trow': S(style='tudor', floors=3), 'Christ Church': S(style='church', wall='ashlar'), 'St Nicholas': S(style='church', wall='ashlar', h=15), 'Watershed': S(style='shed', h=9.5, wall='brick_buff', win='gdoor'),
    'One Glass Wharf': S(style='office_glass'), 'Two Glass Wharf': S(style='office_glass'), 'Bristol City Museum & Art Gallery': S(style='civic', floors=3), 'Cabot Circus Car Park': S(style='carpark'), 'The Exchange': S(style='civic')}
KNOWN.update({
    'Victoria Rooms': S(style='civic', floors=2, h=14., portico=(8, 4.2, 9.2), face=(.45, -.89)), 'Royal West of England Academy Of Art': S(style='civic', floors=2, h=15.), "St. George's": S(style='civic', floors=2, h=12., portico=(4, 3.4, 8.)), 'The Commercial Rooms': S(style='civic', floors=2, h=10., portico=(4, 2.6, 6.8)),
    'The General': S(shop=0, style='victorian_villa', floors=5, wall='rubble', win='arch'), 'The Passenger Shed': S(style='warehouse', wall='rubble', floors=2, h=17.), 'Engine Shed': S(style='victorian_villa', wall='rubble', floors=3), 'Bristol & Exeter House': S(style='victorian_villa', wall='ashlar', floors=3),
    'Royal Fort House': S(style='georgian_stone', floors=3), 'YHA Bristol': S(style='warehouse', floors=6), 'Mud Dock': S(style='warehouse', floors=2), 'V-Shed': S(style='shed', h=9.5, wall='brick_buff', win='gdoor'), 'Las Iguanas': S(style='shed', h=9.5, wall='brick_buff', win='gdoor'), 'Riverstation': S(style='office_glass', floors=2),
    'The Fleece': S(style='warehouse', wall='rubble', floors=3), 'The Louisiana': S(style='georgian_render', floors=3), 'The Ship Inn': S(style='georgian_render', floors=3), 'Merchant Venturers Building': S(style='office_modern', wall='brick'), 'Unite House': S(style='office60', wall='brick'), 'The Island': S(style='georgian_stone', floors=4),
    'Clayton Hotel': S(style='civic', wall='ashlar', floors=6), 'The Bridewell Police Station': S(style='civic', floors=4), 'The Courtrooms': S(style='victorian_commercial', floors=3), 'The Red Lodge Museum': S(style='georgian_render', wall='rubble', floors=3), 'The Hatchet Inn': S(style='tudor'), "St Nicholas with Burton's Almshouse": S(style='tudor'),
    'Spike Island': S(style='office60', wall='render', floors=3), 'Hotel Du Vin': S(style='warehouse', wall='rubble', floors=4), 'Zero Degrees': S(style='warehouse', floors=3), 'Bristol Grammar School Juniors & Infants School': S(style='victorian_villa', floors=3), 'The Covered Market': S(style='civic', floors=2), 'The Glass Arcade': S(style='civic', floors=2),
    'Trenchard Street': S(style='carpark', floors=9), 'BRI Old Building': S(style='civic', floors=4), "Bengough's Almshouses": S(style='georgian_brick', floors=2), "Colston's Almshouses": S(style='georgian_stone', wall='rubble', floors=2), 'Saint Mary-le-Port Church': S(style='church', wall='rubble'), "Brown's": S(style='victorian_commercial', wall='rubble', floors=3)})
SKIP = {'John King', 'Pyronaut', 'Mayflower', 'Cabot Tower', 'Bristol Cathedral', 'St Mary Redcliffe', 'SS Great Britain', 'Matthew', 'Planetarium @Bristol', "St Peter's Church", 'The Cenotaph'}

# published heights (m) for towers whose survey record has only a floor count or a wrong figure: (x, y, floors, height, name or None)
TOWERS = [(833, 387, 18, 80., 'Castlemead'), (40, -113, 17, 61., None), (35, -120, 16, 57., None), (-14, 121, 15, 63., None), (155, 390, 17, 63., None), (245, 366, 16, 49., None)]

G = {}


def init(d):
    P = pickle.load(open(d + '/local.pkl', 'rb')); t = np.load(d + '/terrain.npz'); G['zf'] = Field(t['xs'], t['ys'], t['land'].astype(float)); D = P['D']; G['D'] = D
    from viaduct import Viaduct; G['zf'] = Viaduct(D, G['zf'], shapely.union_all([r['geom'] for r in D['building'] if polys(r['geom']) and (r.get('level') or 0) >= 0 and r['class'] != 'roof' and r['geom'].distance(shapely.Point(-285, -20)) < 60])).field()
    if os.path.exists(d + '/dsm.npz'):
        q = np.load(d + '/dsm.npz'); G['dsm'] = q
    B = [r for r in D['building'] if polys(r['geom']) and not r['is_underground'] and r['geom'].within(box(-HX, -HY, HX, HY)) and (r.get('level') or 0) >= 0]
    from landmarks import afloat
    boats = {q[0]['id'] for q in afloat(D, P['water'])}; B = [r for r in B if r['id'] not in boats and not (r['class'] == 'roof' and r['geom'].area > 5000)]
    by = {r['id']: r for r in B}; parts = collections.defaultdict(list)
    for p in D['building_part']:
        if p['building_id'] in by and polys(p['geom']) and p['name'] != 'Wills Memorial Tower': parts[p['building_id']].append(p)
    out = []
    for r in B:
        ps = parts.get(r['id'], []); r['is_part'] = False
        cov = shapely.union_all([p['geom'] for p in ps]).area / r['geom'].area if ps else 0
        if ps and r['name'] not in SKIP:
            for p in ps:
                q = dict(p); q['name'] = r['name']; q['class'] = r['class']; q['subtype'] = r['subtype']; q['is_part'] = True; q['height'] = p['height'] or (None if p['num_floors'] else r['height']); q['num_floors'] = p['num_floors'] or r['num_floors']; out.append(q)
            if cov < .97:
                rest = r['geom'].difference(shapely.union_all([p['geom'] for p in ps]).buffer(.05)).buffer(-.3).buffer(.3)
                if rest.area > 12: q = dict(r); q['geom'] = rest; q['height'] = min(r['height'] or 99, 12.) if cov > .3 else r['height']; out.append(q)
        else: out.append(r)
    for r in out:   # modelled heights far too low for the surveyed floor count lose to the floor count
        if (r['num_floors'] or 0) >= 4 and r['height'] and r['height'] < r['num_floors'] * 2.6: r['height'] = None
    for x, y, fl, h, nm in TOWERS:
        near = min((r for r in out if (r['num_floors'] or 0) > 9), key=lambda r: r['geom'].centroid.distance(Point(x, y))); assert near['geom'].centroid.distance(Point(x, y)) < 6, (x, y)
        near['height'] = h; near['num_floors'] = fl; near['name'] = nm or near['name']; near['tower'] = True
    min((r for r in out if r['geom'].area > 60), key=lambda r: r['geom'].distance(Point(268.2, -224.2)))['name'] = 'The Granary'
    L = []
    for r in out:
        for g in polys(r['geom']):
            if g.area < 6: continue
            q = dict(r); q['geom'] = shapely.orient_polygons(g.simplify(.12)); L.append(q)
    G['B'] = L; G['tree'] = STRtree([r['geom'] for r in L])
    roads = [r for r in D['segment'] if r['subtype'] == 'road' and r['class'] in ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'pedestrian', 'living_street', 'unknown')]
    G['roads'] = roads; G['rtree'] = STRtree([r['geom'] for r in roads])
    ways = [r['geom'] for r in D['segment'] if r['subtype'] == 'road' and r['class'] in ('service', 'footway')]; G['wtree'] = STRtree(ways); G['ways'] = ways
    G['plaza'] = shapely.union_all([r['geom'] for r in D['land_use'] if r['class'] in ('pedestrian', 'plaza')]); shapely.prepare(G['plaza'])
    # known floor counts, for estimating untagged neighbours
    C = np.array([r['geom'].centroid.coords[0] for r in L]); G['C'] = C; f = np.array([r['num_floors'] or ((r['height'] or 0) / 3.4) for r in L], float); a = np.array([r['geom'].area for r in L])
    k = f > 0; G['fk'] = (C[k], f[k], a[k])
    shops = [p for p in D['place'] if p['name'] and (p.get('confidence') or 0) > .5]
    G['places'] = shops; G['ptree'] = STRtree([p['geom'] for p in shops])


def zone(x, y):
    if y < -845 and x < 420: return 'southville'
    if 60 < x < 290 and -450 < y < -215: return 'queensq'
    if 395 < x < 760 and 325 < y < 640: return 'broadmead'
    if x >= 760 and 380 < y < 680: return 'cabotcircus'
    if -720 < x < -115 and -560 < y < -290: return 'harbourside'
    if x < -640 and y < -560: return 'spike'
    if -400 < x < 120 and -845 < y < -600: return 'wapping'
    if x > 640 and -520 < y < 170: return 'templequay'
    if 330 < x and -930 < y < 0: return 'redcliffe'
    if x < -790 and -330 < y < 330: return 'cliftonwood'
    if -520 < x < -230 and -60 < y < 330: return 'parkst'
    if y > 520 and x < 60: return 'kingsdown'
    if y > 690: return 'stpauls'
    if 95 < x < 420 and -10 < y < 340: return 'oldcity'
    return 'centre'


def classify(r, rng):
    g = r['geom']; A = g.area; x, y = g.centroid.coords[0]; z = zone(x, y); c = r['class'] or ''; st = r['subtype'] or ''; fl = r['num_floors']; H = r['height']; n = r['name'] or ''
    if n in KNOWN and A > 60 and KNOWN[n]['style'] in STYLES: return KNOWN[n]['style'], dict(KNOWN[n])
    pick = lambda *a: a[int(rng.random() * len(a)) % len(a)]
    tall = (fl or 0) >= 7 or (H or 0) > 24
    if c in ('kiosk', 'hut'): return 'container', dict(floors=1, h=3.0, tint=(.16, .24, .22))
    if c in ('garage', 'garages', 'shed', 'outbuilding', 'service', 'carport') or A < 22: return 'garage', {}
    if c in ('church', 'chapel', 'cathedral', 'mosque', 'religious') or st == 'religious': return 'church', dict(wall=pick('rubble', 'rubble', 'ashlar'))
    if c == 'parking': return 'carpark', {}
    if c in ('industrial', 'warehouse', 'hangar', 'storage_tank'): return ('warehouse' if z in ('redcliffe', 'centre', 'oldcity', 'queensq') and A < 1500 else 'shed'), {}
    if c in ('kiosk', 'hut', 'cabin', 'pavilion', 'container', 'houseboat'): return 'garage', dict(wall='timber')
    if z == 'wapping' and c == 'retail' and A < 120: return 'container', dict(floors=2, tint=pick((.75, .16, .10), (.15, .30, .42), (.85, .62, .12), (.18, .38, .28), (.80, .80, .78), (.10, .11, .12)))
    m = r.get('facade_material')
    if m == 'glass': return 'office_glass', {}
    if z == 'southville': return ('victorian_terrace', dict(wall=pick('render', 'render', 'rubble', 'brick'), bayw=1)) if A < 260 else pick(('flats_modern', {}), ('house_modern', {}))
    if z == 'queensq': return pick(('georgian_brick', {}), ('georgian_brick', {}), ('georgian_stone', {}), ('georgian_render', {})) if not tall else ('office60', dict(wall='brick'))
    if z == 'cliftonwood': return ('georgian_render', dict(tint=pick(*PASTEL))) if A < 330 else pick(('flats_modern', dict(wall='render')), ('victorian_villa', {}), ('flats60', {}))
    if z in ('broadmead', 'cabotcircus'):
        if tall: return pick(('office_modern', {}), ('flats_modern', {}))
        return ('retail50', dict(wall=pick('ashlar', 'ashlar', 'brick', 'concrete', 'brick_buff'), win=pick('case', 'tall', 'ribbon'))) if z == 'broadmead' or A < 500 else ('office_glass', {})
    if z in ('harbourside', 'wapping', 'spike'):
        if A < 200 and (fl or 3) <= 3: return pick(('house_modern', {}), ('warehouse', {}))
        return pick(('flats_modern', dict(wall='brick')), ('flats_modern', dict(wall='render', tint=(.93, .92, .88))), ('flats_modern', dict(wall='brick_buff')), ('office_modern', dict(tint=(.55, .57, .6))), ('flats_modern', dict(wall='cladding', tint=(.45, .47, .5))))
    if z in ('templequay', 'redcliffe'):
        if A < 170 and not tall: return pick(('georgian_brick', {}), ('house_modern', {}), ('georgian_render', {}))
        if c in ('apartments', 'residential') or st == 'residential': return pick(('flats60', {}), ('flats_modern', {}), ('flats_modern', dict(wall='brick_buff'))) if not (y < -640) else ('flats60', dict(wall=pick('brick', 'brick_buff')))
        return pick(('office_modern', dict(tint=(.8, .8, .78))), ('office_glass', {}), ('office_modern', dict(wall='brick')), ('office_modern', dict(wall='ashlar')), ('flats_modern', {}), ('office60', dict(wall='brick')))
    if z == 'parkst': return ('georgian_stone', {}) if A < 420 and not tall else pick(('civic', {}), ('office60', {}), ('georgian_stone', {}))
    if z in ('kingsdown', 'stpauls'):
        if A < 300 and not tall: return pick(('georgian_render', dict(tint=pick(*CREAMS, *PASTEL[:5]))), ('georgian_brick', {}), ('victorian_villa', {}), ('victorian_terrace', dict(wall='rubble', bayw=1))) if y < 880 or z == 'stpauls' else ('victorian_villa', {})
        return pick(('office60', {}), ('flats60', {}), ('office_modern', dict(wall='brick')), ('flats_modern', {}), ('civic', {})) if A > 500 else pick(('flats60', {}), ('georgian_brick', {}), ('flats_modern', {}))
    if tall: return pick(('office60', {}), ('office60', dict(wall='brick')), ('office_modern', dict(wall='ashlar')), ('flats_modern', {}))
    if A > 1100: return pick(('office_modern', dict(wall='ashlar')), ('office60', {}), ('victorian_commercial', {}), ('office_modern', dict(wall='brick')))
    return pick(('victorian_commercial', {}), ('victorian_commercial', dict(wall='brick')), ('georgian_stone', {}), ('georgian_brick', {}), ('georgian_render', dict(tint=pick(*CREAMS))), ('warehouse', {}), ('office60', {}) if A > 350 else ('georgian_stone', {}))


def merge(P, tol=4.):
    """drop near-collinear vertices so facades stay continuous"""
    P = [np.array(p) for p in P]; i = 0
    while len(P) > 3 and i < len(P):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = b - a, c - b; lu, lv = np.hypot(*u), np.hypot(*v)
        if lu < .05 or (abs(np.degrees(np.arctan2(u[0] * v[1] - u[1] * v[0], u @ v))) < tol and min(lu, lv) < 60 and abs(u[0] * v[1] - u[1] * v[0]) / (lu + lv) < .12): P.pop(i); i = max(0, i - 1)
        else: i += 1
    return P


def lidar(g, z0):
    """roof statistics from a surface model when one is available"""
    if 'dsm' not in G: return None
    q = G['dsm']; x0, y0, d, Z = float(q['x0']), float(q['y0']), float(q['d']), q['z']; b = g.bounds
    i0, i1, j0, j1 = int((b[0] - x0) / d), int((b[2] - x0) / d) + 2, int((b[1] - y0) / d), int((b[3] - y0) / d) + 2
    X, Y = np.meshgrid(x0 + (np.arange(i0, i1) + .5) * d, y0 + (np.arange(j0, j1) + .5) * d); s = Z[j0:j1, i0:i1]
    if s.shape != X.shape: return None
    inn = g.buffer(-1.) if g.area > 40 else g; m = shapely.contains_xy(inn, X, Y) & np.isfinite(s)
    if m.sum() < 8: return None
    z = s[m] - z0; e = shapely.distance(shapely.points(X[m], Y[m]), g.exterior); near, far = z[e < 2.2], z[e >= np.percentile(e, 70)]
    if np.median(z) < 1.8: return None
    return dict(top=float(np.percentile(z, 96)), med=float(np.median(z)), eave=float(np.median(near)) if len(near) > 4 else float(np.median(z)), ridge=float(np.percentile(far, 80)))


def approx(r):
    """tagged height if known, for deciding which walls rise above a neighbour"""
    return r.get('lh') or r['height'] or (r['num_floors'] * 3.2 if r['num_floors'] else None)


def build(i):
    r = G['B'][i]; g = r['geom']; rng = np.random.default_rng(zlib.crc32(r['id'].encode()) + i % 7); zf = G['zf']
    if r['name'] in SKIP and g.area > 5: return None
    style, ov = classify(r, rng); s = dict(STYLES[style]); s.update(ov); A = g.area; cx, cy = g.centroid.coords[0]; zn = zone(cx, cy)
    if r['name'] in KNOWN: s['rear'] = s['wall']
    if r.get('tower') or (r['is_part'] and r['num_floors']): s.pop('floors', None); s.pop('h', None)
    elif r.get('facade_material') in ('brick', 'concrete'): s['wall'] = r['facade_material']
    if r['name'] not in KNOWN and r.get('facade_material') == 'stone' and s['wall'] not in ('ashlar', 'rubble'): s['wall'] = 'ashlar'
    ring = merge(list(np.asarray(g.exterior.coords)[:-1])); rings = [ring] + [merge(list(np.asarray(q.coords)[:-1])) for q in g.interiors if Polygon(q).area > 4]
    if len(ring) < 3: return None
    P = Polygon(ring, rings[1:]); P = P if P.is_valid else g
    o = np.array((cx, cy)); allp = np.concatenate(rings); gz = zf(allp); zlow = gz.min()
    # ---- edges: party walls and street frontage
    E = []
    for R in rings:
        for k in range(len(R)):
            a, b = R[k], R[(k + 1) % len(R)]; L = np.hypot(*(b - a))
            if L < .08: continue
            d = (b - a) / L; n = np.array((d[1], -d[0])); mid = (a + b) / 2; party = 0; nh = []
            for t in (.2, .5, .8):
                q = Point(*(a + d * L * t + n * .6)); hit = [j for j in G['tree'].query(q) if j != i and G['B'][j]['geom'].contains(q)]; party += bool(hit); nh += [approx(G['B'][j]) for j in hit]
            low = max(nh) if nh and None not in nh else None; mine = approx(r); over = low if party >= 2 and low and mine and mine - low > 5 else 0
            e = dict(a=a, b=b, L=L, d=d, n=n, over=over, party=party >= 2 and not over, road=99., ring=R is rings[0])
            if not e['party'] and L > 2.2 and e['ring']:
                pt = Point(*mid); j = G['rtree'].query_nearest(pt, max_distance=26)
                if len(j):
                    q = np.asarray(shapely.shortest_line(pt, G['roads'][j[0]]['geom']).coords)[1] - mid; dd = np.hypot(*q)
                    if dd < .5 or q @ n / dd > .45:
                        sight = LineString([mid + n * .8, mid + n * .8 + q * .9]); block = any(jj != i and G['B'][jj]['geom'].intersects(sight) for jj in G['tree'].query(sight))
                        if not block: e['road'] = dd; e['rn'] = G['roads'][j[0]]['name']
                if e['road'] > 20 and G['plaza'].contains(Point(*(mid + n * 2.5))): e['road'] = 6.
            E.append(e)
    for k, e in enumerate(E):   # chamfered corners and short returns take the street treatment
        if not e['party'] and e['road'] > 26 and e['L'] < 7 and any(E[j % len(E)]['road'] < 26 and E[j % len(E)]['n'] @ e['n'] > -.2 for j in (k - 1, k + 1)): e['road'] = 25.
    fr = [e for e in E if e['road'] < 26]; front = max(fr, key=lambda e: e['L'] - e['road'] * .35) if fr else max((e for e in E), key=lambda e: e['L'] * (0 if e['party'] else 1))
    if s.get('face'): front = max((e for e in E if not e['party']), key=lambda e: e['L'] * max(0, e['n'] @ np.array(s['face'])) ** 3); front['road'] = min(front['road'], 9.)
    front['front'] = True
    mid = (front['a'] + front['b']) / 2; gf = float(zf([mid + front['n'] * .5])[0]) + .12
    # ---- height
    fl = s.get('floors') or r['num_floors']; H = s.get('h') or r['height']; pitched = s['roof'] in ('gable', 'hip'); rh = 0
    if r.get('roof_shape') == 'flat' or s.get('known_flat'): s['roof'] = 'flat' if s['roof'] != 'hidden' else 'hidden'; s['para'] = 'plain' if s['para'] == 'eaves' else s['para']; pitched = False
    elif r.get('roof_shape') in ('gabled', 'hipped', 'pyramidal'): s['roof'] = 'gable' if r['roof_shape'] == 'gabled' else 'hip'; pitched = True
    mr = P.minimum_rotated_rectangle; mc = np.asarray(mr.exterior.coords); rect = A / max(mr.area, 1); w1, w2 = np.hypot(*(mc[1] - mc[0])), np.hypot(*(mc[2] - mc[1])); wmin = min(w1, w2)
    li = lidar(g, gf) if not r['is_part'] else None
    if li:
        if li['ridge'] - li['eave'] > 1.3 and rect > .62 and A < 1800 and style not in ('office_glass', 'carpark'): pitched = True; s['roof'] = s['roof'] if s['roof'] in ('gable', 'hip') else 'gable'
        elif li['ridge'] - li['eave'] < .7 and not style == 'church': pitched = False
    if pitched and (rect < .6 or A > 2600 or (A > 900 and style.startswith('flat'))): pitched = False
    if not pitched and s['roof'] in ('gable', 'hip'): s['roof'] = 'flat'; s['para'] = 'plain' if s['para'] == 'eaves' else s['para']
    fh, gfh = s['fh'], s['gfh']
    if not fl and not H:
        C, F, AA = G['fk']; d2 = np.hypot(*(C - o).T); w = np.exp(-d2 / 45) * np.exp(-np.abs(np.log(AA / A)) * .8); m = np.argsort(-w)[:8]; fl = int(np.clip(round((w[m] * F[m]).sum() / (w[m].sum() + 1e-9)), 1, 6))
        if style == 'garage': fl = 1
        elif A < 45: fl = min(fl, 2)
        elif style in ('victorian_terrace',): fl = 2
        elif style in ('georgian_render', 'georgian_brick', 'georgian_stone', 'victorian_villa'): fl = int(np.clip(fl, 2, 4))
        elif style == 'shed': fl = 1
        elif style == 'retail50': fl = int(np.clip(fl, 2, 4))
        elif style == 'church': fl = 1
    slope = np.tan(np.radians(50 if style == 'church' else (14 if style == 'shed' else 35)))
    if pitched:
        ax = front['d'] if (style != 'church' and style != 'shed' and wmin < 16 and (front['L'] < 16 or w1 / max(w2, .1) < 1.6 and w2 / max(w1, .1) < 1.6)) else ((mc[1] - mc[0]) / w1 if w1 > w2 else (mc[2] - mc[1]) / w2)
        nx = np.array((-ax[1], ax[0])); t = allp @ nx; t0, t1 = t.min(), t.max(); half = (t1 - t0) / 2; rh = min(half * slope, 6.5 if style != 'church' else 12); slope = rh / half
    if li:
        eave = li['eave'] if pitched else li['med']
        if pitched: eave = max(2.2, min(li['eave'] - .8, li['top'] - .6)); rh = np.clip(li['top'] - eave, .8, half * 1.6); slope = rh / half
        else: eave = li['med'] + .7
    elif H: eave = max(2.3, H - (rh if pitched else 0)) if not (pitched and H - rh < 2.3) else max(2.3, H * .7)
    else: eave = gfh + (fl - 1) * fh + (.35 if pitched else .95) if style != 'church' else 8.
    top_pad = .3 if pitched else (.9 if style != 'garage' else .35)
    use = eave - top_pad; nfl = max(1, int(round((use - gfh) / fh)) + 1) if style != 'church' else 1
    if fl and li is None and not H: nfl = int(fl)
    if nfl > 1: sc = use / (gfh + (nfl - 1) * fh); gfh *= sc; fh *= sc
    else: gfh = use
    zt = gf + eave
    tint = s.get('tint') or ((CREAMS if zn not in ('southville', 'kingsdown') else CREAMS + PASTEL)[int(rng.integers(0, len(CREAMS)))] if s['wall'] == 'render' else stone(rng.normal(0, .055, 3), rng.normal(0, .09)))
    if s['wall'] == 'render' and zn in ('southville', 'kingsdown') and not s.get('tint') and rng.random() < .55: tint = PASTEL[int(rng.integers(0, len(PASTEL)))]
    if s['wall'] == 'cladding' and not s.get('tint'): tint = [(.85, .85, .83), (.35, .37, .40), (.62, .60, .56), (.2, .21, .23), (.70, .45, .30)][int(rng.integers(0, 5))]
    if s['wall'] == 'seam' and not s.get('tint'): tint = [(1.1, 1.1, 1.1), (.55, .65, .75), (.6, .7, .6), (.45, .46, .48)][int(rng.integers(0, 4))]
    ttint = tuple(np.clip(np.array((1.05, 1.03, 1.0)) * (1 + rng.normal(0, .05)), .8, 1.3)) if s['trim'] != 'render' else (.95, .94, .90)
    if s['trim'] == 'cladding': ttint = (.28, .29, .31)
    fc = (1, 1, 1) if style not in ('office_modern', 'office_glass', 'flats_modern', 'warehouse', 'retail50') else [(.06, .065, .07), (.12, .125, .13), (.35, .36, .37)][int(rng.integers(0, 3))]
    mb = MB(); W = []; signs = []
    def V(e, u, z, out=0.): p = e['a'] + e['d'] * u + e['n'] * out; return (p[0] - cx, p[1] - cy, z)
    def quad(e, u0, u1, v0, v1, mat, tn, out=0., uo=0.):
        if u1 - u0 < .004 or v1 - v0 < .004: return
        mb.face([V(e, u0, v0, out), V(e, u1, v0, out), V(e, u1, v1, out), V(e, u0, v1, out)], mat, tn, [(u0 + uo, v0 - gf), (u1 + uo, v0 - gf), (u1 + uo, v1 - gf), (u0 + uo, v1 - gf)])
    def slab(e, u0, u1, v0, v1, out0, out1, mat, tn):
        """box projecting from a facade"""
        a, b = u0, u1; f = lambda u, v, o_: V(e, u, v, o_)
        mb.face([f(a, v0, out1), f(b, v0, out1), f(b, v1, out1), f(a, v1, out1)], mat, tn, [(a, v0), (b, v0), (b, v1), (a, v1)])
        mb.face([f(a, v1, out1), f(b, v1, out1), f(b, v1, out0), f(a, v1, out0)], mat, tn); mb.face([f(a, v0, out0), f(b, v0, out0), f(b, v0, out1), f(a, v0, out1)], mat, tn)
        mb.face([f(a, v0, out0), f(a, v0, out1), f(a, v1, out1), f(a, v1, out0)], mat, tn); mb.face([f(b, v0, out1), f(b, v0, out0), f(b, v1, out0), f(b, v1, out1)], mat, tn)
    def unit(e, kind, u, z, w, h, out=0., tn=None):
        p = V(e, u, z, out); W.append((*p, np.arctan2(e['d'][1], e['d'][0]), w / WIN[kind][0], h / WIN[kind][1], WT[kind], *(tn or fc)))
    # shops: named places that fall inside / against this footprint
    pl = [G['places'][j] for j in G['ptree'].query(g.buffer(1.5)) if g.buffer(1.5).contains(G['places'][j]['geom'])] if A > 25 else []
    CAT = ('restaurant', 'cafe', 'bar', 'pub', 'shop', 'store', 'retail', 'bank', 'salon', 'food', 'coffee', 'bakery', 'hotel', 'barber', 'gym', 'pharmacy', 'supermarket', 'boutique', 'theatre', 'museum', 'takeaway', 'pizza', 'club', 'agent')
    pl = [p for p in pl if any(c in str((p.get('categories') or {}).get('primary') or p.get('basic_category') or '').lower() for c in CAT)]; pl.sort(key=lambda p: -(p.get('confidence') or 0))
    shopz = zn in ('broadmead', 'cabotcircus', 'parkst', 'oldcity', 'centre'); shop = style not in ('church', 'garage', 'carpark', 'shed', 'civic') and s.get('shop', 1) and gfh > 2.6 and (r['class'] in ('retail', 'supermarket') or bool(pl) or (shopz and r['class'] in (None, 'commercial') and A < 700 and rng.random() < .5))
    shopc = SHOPC[int(rng.integers(0, len(SHOPC)))]; names = [p['name'] for p in pl if len(p['name']) < 30]
    if r['name'] and shop and len(r['name']) < 28 and r['name'] not in names: names.insert(0, r['name'])
    minz = 0.
    if r['is_part'] and (r.get('min_height') or r.get('min_floor')): minz = r.get('min_height') or (r['min_floor'] * 3.1)
    def topz(p):  # wall top (follows gable line)
        if not pitched: return zt
        t = p @ nx - (t0 + t1) / 2
        if s['roof'] == 'hip': ta = p @ ax; m = min(half - abs(t), ta - ta0, ta1 - ta); return zt + max(0, m) * slope
        return zt + max(0, half - abs(t)) * slope
    if pitched: ta_ = allp @ ax; ta0, ta1 = ta_.min(), ta_.max()
    # ---- which architectural dressings this building gets
    q2 = np.random.default_rng(zlib.crc32(r['id'].encode()) ^ 0x5bd1); hist = style.startswith(('georgian', 'victorian')) or style in ('civic', 'tudor'); sfx = '' if s['trim'] == 'ashlar' else 'P'; orn = ttint if s['trim'] != 'brick_buff' else (.60, .46, .29)
    rust = hist and s['wall'] in ('ashlar', 'render', 'brick') and s['para'] == 'cornice' and q2.random() < .5; rustm = 'stucco' if s['wall'] == 'render' else 'rustic'; rustt = tint if s['wall'] != 'brick' else W1
    pil = q2.random() < .6 and style in ('civic', 'victorian_commercial') and nfl >= 3 and s.get('pil', 1); nobs = q2.choice(['hood', 'pediment', 'key', 'mix', 'plain'], p=[.32, .16, .22, .15, .15]) if hist else 'plain'; area_ = style.startswith('georgian') and q2.random() < .6; balcn = style.startswith('georgian') and nfl > 2 and q2.random() < .28; quo = hist and s['wall'] != 'render' and s['trim'] != 'render' and q2.random() < .7
    pipec = [(.03, .03, .035), (.03, .03, .035), (.16, .17, .17), (.55, .54, .50), (.06, .12, .10)][int(q2.integers(0, 5))]; accent = [(.55, .20, .10), (.10, .22, .30), (.62, .50, .20), (.20, .30, .24), (.35, .36, .38), (.12, .13, .14)][int(q2.integers(0, 6))]
    def strip(e, kind, u0, u1, z, h=None, tn=None, out=0.):
        if u1 - u0 < .3: return
        n = max(1, int(round((u1 - u0) / WIN[kind][0]))); w = (u1 - u0) / n
        for k in range(n): unit(e, kind, u0 + w * (k + .5), z, w, h or WIN[kind][1], out, tn)
    def convex(e, f, at_a):   # a visible outside corner between two street-facing walls
        return np.hypot(*((f['b'] - e['a']) if at_a else (f['a'] - e['b']))) < .4 and (f['d'][0] * e['d'][1] - f['d'][1] * e['d'][0]) * (1 if at_a else -1) > .5 and not f['party']
    uo = 0.
    for ei, e in enumerate(E):
        cva, cvb = convex(e, E[ei - 1], True), convex(e, E[(ei + 1) % len(E)], False)
        L = e['L']; street = e['road'] < 26; isf = e.get('front', False); fz = zf([e['a'], (e['a'] + e['b']) / 2, e['b']]); base = min(fz.min(), gf) - .5 if not minz else gf + minz
        wall = s['wall'] if (street or not e['party'] and s['rear'] == s['wall']) else s['rear']; tn = tint if wall == s['wall'] else tuple(np.clip(np.array(tint) * (.95 if s['wall'] != 'render' else 1), .55, 1.1))
        if s['rear'] == 'render' and wall == 'render': tn = tint
        ztl = zt
        plain = e['party'] or L < 1.5 or style == 'garage'
        if style == 'garage' and isf and L > 2.4 and gfh > 2.2: plain = False
        cols = []
        if not plain:
            ww, wh = s.get('ww', WIN[s['win']][0]), s.get('wh', WIN[s['win']][1]); mg = .55 if L > 3 else .25; bay = s['bay'] * (1.25 if not street and style not in ('office_glass', 'office_modern', 'carpark') else 1); nb = max(1, int((L - 2 * mg + (bay - ww) * .6) / bay))
            if L < ww + .4: nb = 0
            bw = (L - 2 * mg) / max(nb, 1); cols = [mg + bw * (k + .5) for k in range(nb)]
            if ww > bw - .12: ww = bw - .12
            if ww < .4: cols = []
        ops = collections.defaultdict(list)  # floor -> [(u0,u1,v0,v1,kind)]
        lo_f = -int(max(0, (gf - fz.min() - 1.2) // 2.9)) if cols else 0
        shopf = shop and street and not e['over'] and L > 2.8 and e['road'] < 24 and fz.max() - fz.min() < 2.4
        for f in range(lo_f, nfl):
            z0 = gf + (0 if f <= 0 else gfh + (f - 1) * fh) + (f * 2.9 if f < 0 else 0); hh = gfh if f == 0 else (2.9 if f < 0 else fh)
            if z0 < base + .3 and minz or z0 < gf + e['over'] - .3 and e['over']: continue
            if f == 0 and shopf:
                n_ = max(1, int(round((L - .5) / 3.4))); bw_ = (L - .5) / n_; di = int(rng.integers(0, n_))
                for k in range(n_):
                    uc = .25 + bw_ * (k + .5); zz = float(zf([e['a'] + e['d'] * uc + e['n'] * .4])[0]) + .1; hs = min(3.0, z0 + hh - .75 - zz)
                    if hs > 1.9: ops[0].append((uc - bw_ / 2 + .14, uc + bw_ / 2 - .14, zz, zz + hs, 'shop'))
                continue
            for k, uc in enumerate(cols):
                kind = s['win']; w, h, sl = ww, min(wh, hh - s['sill'] * .8 - .25), s['sill']
                if f == nfl - 1 and style.startswith('georgian') and nfl > 2: h *= .8
                gzc = float(zf([e['a'] + e['d'] * uc + e['n'] * .5])[0])
                if f == 0 and isf and k == (0 if len(cols) < 4 else len(cols) // 2) and style not in ('carpark',):
                    kind = {'office_modern': 'gdoor', 'office_glass': 'gdoor', 'office60': 'gdoor', 'retail50': 'gdoor', 'flats_modern': 'gdoor', 'flats60': 'gdoor', 'church': 'gdoor', 'shed': 'roller', 'warehouse': 'roller' if A > 300 else 'door', 'civic': 'gdoor', 'garage': 'roller'}.get(style, 'door')
                    w = min(WIN[kind][0], L - .5, max(bw - .1, 1.)); h = min(WIN[kind][1], hh - .3); ops[f].append((uc - w / 2, uc + w / 2, max(z0, gzc + .06), max(z0, gzc + .06) + h, kind)); continue
                if style == 'garage': continue
                if f == 0 and s.get('bayw') and isf and k == len(cols) - 1 and bw > 2.0: continue
                if h < .5 or z0 + sl < gzc + .35: continue
                ops[f].append((uc - w / 2, uc + w / 2, z0 + sl, z0 + sl + h, kind))
        # wall with real openings
        rows = sorted(ops); zc = base; rd = {'office_glass': .06, 'office_modern': .16, 'carpark': .3, 'church': .4, 'flats_modern': .14, 'warehouse': .28}.get(style, .13)
        for f in rows:
            O = sorted(ops[f])
            if not O: continue
            v0, v1 = min(q[2] for q in O), max(q[3] for q in O); v0 = max(v0, zc)
            wall_, tn_ = wall, tn
            if rust and street and f == 0 and not shopf: wall, tn = rustm, rustt
            quad(e, 0, L, zc, v0, wall, tn, uo=uo); u = 0.
            for (a, b, c, d_, kind) in O:
                quad(e, u, a, v0, v1, wall, tn, uo=uo); quad(e, a, b, v0, c, wall, tn, uo=uo); quad(e, a, b, d_, v1, wall, tn, uo=uo); u = b
                rt = s['trim'] if s['surround'] else wall; rtn = ttint if s['surround'] else tn
                if kind == 'shop': rt, rtn = 'paint', shopc
                mb.face([V(e, a, c), V(e, a, c, -rd), V(e, a, d_, -rd), V(e, a, d_)], rt, rtn); mb.face([V(e, b, c, -rd), V(e, b, c), V(e, b, d_), V(e, b, d_, -rd)], rt, rtn)
                mb.face([V(e, a, d_, -rd), V(e, b, d_, -rd), V(e, b, d_), V(e, a, d_)], rt, rtn); mb.face([V(e, a, c), V(e, b, c), V(e, b, c, -rd), V(e, a, c, -rd)], rt, rtn)
                unit(e, kind, (a + b) / 2, c, b - a, d_ - c, -rd, shopc if kind == 'shop' else (SHOPC[int(rng.integers(0, 8))] if kind == 'door' else None))
                if s['surround'] and kind in ('sash66', 'sash22', 'arch', 'tall', 'lancet') and (street or zn == 'cliftonwood'):
                    q = .15; o1 = .05
                    slab(e, a - q, a, c, d_, 0, o1, s['trim'], ttint); slab(e, b, b + q, c, d_, 0, o1, s['trim'], ttint); slab(e, a - q, b + q, d_, d_ + .2, 0, o1 + .01, s['trim'], ttint); slab(e, a - q, b + q, c - .1, c, 0, .12, s['trim'], ttint) if f != 1 else unit(e, 'sillb' + sfx, (a + b) / 2, c - .24, b - a + .42, .24, 0., orn)
                    top = d_ + .2; um = (a + b) / 2; wd = b - a + .44
                    if f == 1 and nfl > 1 and kind != 'arch' and nobs != 'plain' and gf + gfh + fh * 2 - top > (.75 if nobs in ('pediment', 'mix') else .45):
                        kd = {'hood': 'hood', 'pediment': 'pediment', 'key': 'keystone', 'mix': 'pediment' if round(a / max(bw, .1)) % 2 else 'segped'}[nobs]
                        if kd == 'keystone': unit(e, 'keystone' + sfx, um, d_ - .02, .26, .34, .05, orn)
                        else: unit(e, kd + sfx, um, top - .18, wd, WIN[kd][1], .03, orn)
                    elif nobs in ('key', 'pediment') and kind != 'arch' and f != nfl - 1: unit(e, 'keystone' + sfx, um, d_ - .02, .22, .30, .05, orn)
                    if balcn and f == 1 and kind != 'arch': unit(e, 'balconette', um, c - .06, wd + .1, 1.0, .02)
                elif kind == 'door' and hist and b - a > .7:
                    dc = d_ - c; (unit(e, 'doorcase' + sfx, (a + b) / 2, c, (b - a) / 1.1 * 1.9, 3.35 * dc / 2.75, 0., orn) if street and d_ + .75 < gf + gfh + .5 and L > 3 else slab(e, a - .15, b + .15, d_, d_ + .18, 0, .10, s['trim'], ttint))
                elif kind in ('case', 'sash22', 'sash66') : slab(e, a - .06, b + .06, c - .07, c, 0, .07, 'concrete', W1)
                if kind == 'door' and hist: unit(e, 'steps', (a + b) / 2, c - .36, b - a + .4, .36, 0.); q2.random() < .5 and unit(e, 'bracketlamp', b + .35, c + 1.9, .4, .5, 0.)
                if kind == 'arch' and street and style in ('warehouse', 'victorian_commercial', 'church'): unit(e, 'archring' + sfx, (a + b) / 2, c + 1.6 * (d_ - c) / 2.2, b - a, .85 * (d_ - c) / 2.2, .0, orn)
                if style == 'flats_modern' and kind == 'tall' and f > 0:
                    if (int(a * 7) % 2 or L <= 6) and b - a > 1.: unit(e, 'juliet', (a + b) / 2, c, b - a + .16, 1.1, 0., fc)
                    if street and bw - (b - a) > .8 and q2.random() < .9: unit(e, 'spandrel', b + .28, c, .42, d_ - c, 0., accent)
                if style in ('office60', 'flats60') and street and kind in ('ribbon', 'case') and f > 0 and c - .95 > gf + gfh - .2: unit(e, 'spandrel', (a + b) / 2, c - .82, b - a, .74, 0., accent if style == 'office60' else (.55, .55, .52))
                if s.get('balc') and f > 0 and kind == 'tall' and b - a > 1.2 and (int(a * 7) + f * 0) % 2 == 0 and L > 6: unit(e, 'balcony', (a + b) / 2, c - .02, min(bw * .96, 3.4), 1.1, 0.)
            quad(e, u, L, v0, v1, wall, tn, uo=uo); zc = v1
            if wall != wall_ and gf + gfh + .12 > zc: quad(e, 0, L, zc, gf + gfh + .12, wall, tn, uo=uo); zc = gf + gfh + .12
            wall, tn = wall_, tn_
        # wall head, following the gable
        if zc < ztl:
            if pitched:
                ks = [0., L]; ta, tb = e['a'] @ nx - (t0 + t1) / 2, e['b'] @ nx - (t0 + t1) / 2
                if ta * tb < -1e-6: ks.append(L * ta / (ta - tb))
                if s['roof'] == 'hip':
                    for aa in (.25, .5, .75): ks.append(L * aa)
                ks = sorted(ks); q = [V(e, u, topz(e['a'] + e['d'] * u) - .02) for u in ks[::-1]]
                mb.face([V(e, 0, zc), V(e, L, zc)] + q, wall, tn, [(uo, zc - gf), (L + uo, zc - gf)] + [(u + uo, topz(e['a'] + e['d'] * u) - gf) for u in ks[::-1]])
            else: quad(e, 0, L, zc, ztl, wall, tn, uo=uo)
        if not e['party'] and L > 1.2:
            if shopf and ops.get(0):
                zs = max(q[3] for q in ops[0]) + .04; slab(e, .08, L - .08, zs, zs + .62, 0, .11, 'paint', shopc); slab(e, .02, L - .02, zs + .62, zs + .72, 0, .24, 'paint', tuple(np.array(shopc) * .7 + .05))
                for u in (0.02, L - .24): slab(e, u, u + .22, min(q[2] for q in ops[0]) - .1, zs, 0, .10, 'paint', shopc)
                if names and (isf or L > 5): t = names.pop(0) if len(names) > 1 or not signs else names[0]; signs.append((V(e, L / 2, zs + .31, .125), float(np.arctan2(e['d'][1], e['d'][0])), L - .9, .36, t, sum(shopc) < .9))
                if rng.random() < .16 and L < 9: unit(e, 'awning', L / 2, zs - .05, L * .86, 1., .02, [(.5, .05, .05), (.05, .2, .12), (.06, .1, .25), (.7, .65, .5)][int(rng.integers(0, 4))])
            elif s.get('bayw') and isf and len(cols) and bw > 2.0:
                for f in range(min(nfl, 2)): unit(e, 'bay', cols[-1], gf + (gfh if f else 0) + (.1 if not f else -.1), 2.3, 2.6, 0., None)
            if hist and street and s['trim'] != 'render':
                for f in range(1, nfl):
                    if f == 1 or q2.random() < .5: strip(e, 'string' + sfx, -.05 * cva, L + .05 * cvb, gf + gfh + (f - 1) * fh + .10, .24, orn, .0)
            elif s['course'] and street:
                for f in range(1, nfl): z_ = gf + gfh + (f - 1) * fh; slab(e, 0, L, z_ + .12, z_ + .30, 0, .07 if s['trim'] != 'concrete' else .12, s['trim'], ttint)
            if s['para'] == 'cornice' and street:
                strip(e, 'cornice' + sfx, -.40 * cva, L + .40 * cvb, zt - 1.30, .55, orn); style in ('civic', 'victorian_commercial') and strip(e, 'dentil' + sfx, 0, L, zt - 1.58, .30, orn)
                if style == 'civic' and L > 5 and q2.random() < .5: strip(e, 'baluster' + sfx, 0, L, zt - .02, .85, orn, -.02)
                elif style == 'victorian_commercial' and L > 4: [unit(e, 'urn' + sfx, u_, zt, .5, 1., -.05, orn) for u_ in (.4, L - .4)]
            elif s['para'] == 'cornice': slab(e, 0, L, zt - .12, zt, 0, .08, s['trim'], ttint)
            z1_ = zt - (1.35 if s['para'] == 'cornice' else .3)
            if quo and street and not e['over']:     # dressed corner stones
                for on, u_, sg in ((cva, 0., 1), (cvb, L, -1)):
                    if on and L > 1.5: [unit(e, 'quoin' + sfx, u_, z_, .6 * sg, .70, 0., orn) for z_ in np.arange((gf + gfh + .4) if rust or shopf else gf + .5, z1_ - .6, .70)]
            if pil and street and len(cols) > 1 and L > 6 and not e['over']:      # giant order between the bays
                zb = gf + gfh + .36; zt_ = zt - 1.6
                for k in range(len(cols) + 1):
                    u_ = np.clip(cols[0] - bw / 2 + bw * k, .32, L - .32); unit(e, 'pilbase' + sfx, u_, zb, .46, .55, 0., orn); unit(e, 'pilaster' + sfx, u_, zb + .55, .46, zt_ - .6 - zb - .55, 0., orn); unit(e, 'pilcap' + sfx, u_, zt_ - .6, .46, .60, 0., orn)
            if area_ and street and not shopf and e['road'] > 6.5 and L > 3.5 and not s.get('bayw') and fz.max() - fz.min() < .8:     # area railings with a gap at the door
                dr = [((q[0] + q[1]) / 2 - .95, (q[0] + q[1]) / 2 + .95) for q in ops.get(0, []) if q[4] == 'door']; u_ = .1
                for a_, b_ in dr + [(L - .1, L)]:
                    if a_ - u_ > .8: strip(e, 'arearail', u_, a_, float(fz.mean()) + .22, 1.15, None, 1.05)
                    u_ = b_
            if style == 'warehouse' and len(cols) > 1 and not e['over']:      # brick piers, corbel table, iron tie plates
                for k in range(len(cols) + 1): slab(e, max(0, cols[0] - bw / 2 + bw * k - .22), min(L, cols[0] - bw / 2 + bw * k + .22), base, zt - .75, 0, .11, s['wall'], tint)
                slab(e, 0, L, zt - .75, zt - .45, 0, .13, s['wall'], tint); strip(e, 'dentilP', 0, L, zt - 1.05, .30, orn)
                if street: [unit(e, 'tieplate', cols[0] - bw / 2 + bw * k, gf + gfh + (f_ - 1) * fh + .15, .42, .42, .11) for f_ in range(1, nfl) for k in range(1, len(cols)) if q2.random() < .5]; isf and nfl > 2 and unit(e, 'hoist', L / 2, zt - 1.1, 1.4, .9, .1)
            if style in ('office_modern', 'office_glass') and len(cols) > 1 and nfl > 1 and not e['over']:      # full-height fins and floor bands
                zf0 = gf + gfh; fn = q2.random() < .5
                for k in range(len(cols) + 1): (fn or k % 3 == 0) and street and unit(e, 'fin', np.clip(cols[0] - bw / 2 + bw * k, .05, L - .05), zf0, .09, zt - .5 - zf0, .0, fc)
                for f_ in range(1, nfl): slab(e, 0, L, gf + gfh + (f_ - 1) * fh - .16, gf + gfh + (f_ - 1) * fh + .10, 0, .05, 'cladding', (.42, .43, .45) if sum(fc) > .6 else (.16, .165, .175))
            if style == 'tudor' and street and not e['over']:     # exposed oak frame
                tb = (.30, .24, .20); hf = [gf + .05] + [gf + gfh + k_ * fh for k_ in range(nfl)]; tm = lambda *a_: slab(e, *a_, 0, .05, 'timber', tb)
                for k_, z_ in enumerate(hf[:-1]):
                    z2 = min(hf[k_ + 1], zt - .1); tm(0, L, z2 - .11, z2 + .11)
                    if k_: slab(e, 0, L, z_ - .16, z_ + .10, 0, .16, 'timber', tb)
                    for k in range(len(cols) + 1):
                        u_ = float(np.clip(cols[0] - bw / 2 + bw * k if cols else 0, .1, L - .1)); tm(u_ - .10, u_ + .10, z_, z2)
                        if cols and k < len(cols): [tm(cols[k] + o_ - .05, cols[k] + o_ + .05, z_, min(z2, z_ + s['sill'] - .08)) for o_ in (-.38, 0, .38)]
            if isf and s.get('portico'):     # columned porch with pediment
                nc, dep, hc = s['portico']; sp = min(2.9, (L - 1.5) / (nc - 1)); w_ = sp * (nc - 1) + 1.4; u0 = L / 2 - w_ / 2; zb = gf + .66
                for k in range(4): slab(e, u0 - .35 * (3 - k), u0 + w_ + .35 * (3 - k), gf - .6 if not k else gf + .165 * k, gf + .165 * (k + 1), 0, dep + .6 + .35 * (3 - k), 'ashlar', ttint)
                for rw_, ks in ((dep, range(nc)), (.45, (0, nc - 1))):
                    for k in ks:
                        p = V(e, u0 + .7 + sp * k, zb, rw_)[:2]; rr_ = hc * .052; mb.lathe(p, [(rr_ * 1.35, zb), (rr_ * 1.35, zb + .22), (rr_ * 1.1, zb + .42), (rr_, zb + .5), (rr_, zb + .55), (rr_ * .995, zb + hc * .33), (rr_ * .87, zb + hc * .85), (rr_ * .86, zb + hc * .868), (rr_ * .95, zb + hc * .872), (rr_ * .95, zb + hc * .885), (rr_ * .95, zb + hc * .92), (rr_ * 1.5, zb + hc)], 'ashlar', ttint, 20)
                zt2 = zb + hc; slab(e, u0, u0 + w_, zt2, zt2 + 1.35, 0, dep + .55, 'ashlar', ttint); strip(e, 'cornice', u0 - .2, u0 + w_ + .2, zt2 + 1.1, .55, orn, dep + .5); za = zt2 + 1.65; ap = za + w_ * .13
                for o1, o2, zo in ((dep + .95, 0, .0),):
                    A0, B0, C0 = V(e, u0 - .4, za, o1), V(e, u0 + w_ + .4, za, o1), V(e, L / 2, ap + .3, o1); A1, B1, C1 = V(e, u0 - .4, za, o2), V(e, u0 + w_ + .4, za, o2), V(e, L / 2, ap + .3, o2)
                    mb.face([V(e, u0 + .2, za, dep + .5), V(e, u0 + w_ - .2, za, dep + .5), V(e, L / 2, ap, dep + .5)], 'ashlar', ttint); mb.face([A0, C0, C1, A1][::-1], 'seam', (.55, .56, .58)); mb.face([B0, B1, C1, C0][::-1], 'seam', (.55, .56, .58))
                    for a_, b_ in ((A0, C0), (C0, B0)): a_, b_ = np.array(a_), np.array(b_); mb.face([tuple(a_ - (0, 0, .38)), tuple(b_ - (0, 0, .38)), tuple(b_), tuple(a_)], 'ashlar', ttint)
            if style in ('office60', 'flats60', 'retail50') and len(cols) > 1 and street and not e['over']:     # expressed frame
                z0_ = gf + gfh
                for k in range(len(cols) + 1):
                    if style != 'flats60' or k % 2 == 0: slab(e, max(0, cols[0] - bw / 2 + bw * k - .15), min(L, cols[0] - bw / 2 + bw * k + .15), z0_, zt - .25, 0, .14, s['trim'], ttint)
                slab(e, 0, L, zt - .30, zt + .02, 0, .20, s['trim'], ttint)
            if style == 'retail50' and shopf and ops.get(0) and L > 5 and q2.random() < .55: strip(e, 'canopy', .1, L - .1, gf + gfh - .42, .40, (.12, .125, .13))
            if style == 'church' and L > 6 and not e['over']:
                for k in range(len(cols) + 1): unit(e, 'buttress', np.clip((cols[0] if cols else 0) - bw / 2 + bw * k if cols else 0, .35, L - .35), base + .3, .6, max(2., (zt - base) * .86), 0.)
                slab(e, 0, L, base, gf + .7, 0, .10, 'ashlar', (.85, .85, .83)); slab(e, 0, L, zt - .30, zt - .05, 0, .14, 'ashlar', ttint)
            if L > 3.2 and s['fh'] < 4.2 and not e['over'] and style not in ('office_glass', 'office_modern', 'church', 'garage', 'carpark'):     # rainwater pipe, vents, alarm box, sign
                u_ = .17 if not cva else L - .17; zb = float(max(base + .5, fz[0 if u_ < 1 else 2])) + .05; zp = z1_ - .12
                if zp - zb > 2 and (ei + int(A)) % 2 == 0 or not street and L > 5:
                    if not (pil and street): unit(e, 'downpipe', u_, zb, .11, zp - zb, .02, pipec); unit(e, 'hopper', u_, zp - .05, .32, .42, .02, pipec); [unit(e, 'pipeclip', u_, z_, .18, .08, .0, pipec) for z_ in np.arange(zb + .5, zp - .3, 1.8)]
                if street and L > 4 and q2.random() < .45: unit(e, 'alarm', L - .6 if u_ < 1 else .6, gf + gfh + .55, .3, .36, 0., [(.75, .74, .70), (.60, .08, .06), (.10, .20, .45), (.80, .65, .10)][int(q2.integers(0, 4))])
                for _ in range(int(q2.integers(0, 3))): unit(e, 'vent', q2.uniform(.4, L - .4), gf + .3 + (0 if street else gfh * q2.integers(0, nfl)), .23, .23, .0, (.6, .58, .54)) if not shopf else None
                if shopf and ops.get(0) and q2.random() < .55: unit(e, 'projsign', L - .35 if u_ < 1 else .35, gf + gfh - .30, .7, .8, .05, shopc)
            if s['para'] == 'eaves' and pitched and abs((e['a'] + e['b']) @ nx / 2 - (t0 + t1) / 2) > half * .7: slab(e, -.05, L + .05, zt - .16, zt - .02, 0, .16, 'metal_dark', W1)
            L > 4 and rng.random()
            if style.startswith('georgian') and street or style == 'civic': slab(e, 0, L, base, gf + .45, 0, .05, 'rubble' if s['wall'] != 'render' else 'render', (.8, .8, .8))
        uo = (uo + L) % 97
    # ---- roof
    unit_ = lambda p, z, kind, a, sx=1., sz=1., tn=W1: W.append((p[0], p[1], z, a, sx, sz, WT[kind], *tn))
    loc = lambda q: shapely.transform(q, lambda c: c - o); PL = loc(P)
    if pitched:
        rmat = 'pantile' if zn not in ('templequay',) and rng.random() < (.62 if style != 'church' else .25) else 'slate'
        if style == 'shed': rmat = 'seam'
        tn = tuple(np.clip(1 + rng.normal(0, .1, 3), .7, 1.3)); big = 4000.; c0 = ax * 0 + nx * ((t0 + t1) / 2) - o; pieces = []
        up = lambda a_, q_: np.array(a_) * q_
        cen = nx * ((t0 + t1) / 2) + ax * ((ta0 + ta1) / 2) - o; lh = (ta1 - ta0) / 2
        def region(pts): return Polygon([cen + ax * p + nx * q for p, q in pts])
        ov_ = .28 if s['para'] == 'eaves' else 0.
        Pov = PL.buffer(ov_, join_style=2) if ov_ else PL
        if ov_:  # no overhang into neighbours
            for j in G['tree'].query(P.buffer(.6)):
                if j != i: Pov = Pov.difference(loc(G['B'][j]['geom']))
            Pov = max(polys(Pov), key=lambda q: q.area) if polys(Pov) else PL
        if s['roof'] == 'hip' and lh > half * .6:
            k = min(half, lh); R = [(region([(-lh - k * 9, -half * 10), (lh + k * 9, -half * 10), (lh - k, 0), (-lh + k, 0)]) if False else region([(-lh - 9 * half, -10 * half), (lh + 9 * half, -10 * half), (lh - half, 0), (-lh + half, 0)]), nx, -1), (region([(-lh + half, 0), (lh - half, 0), (lh + 9 * half, 10 * half), (-lh - 9 * half, 10 * half)]), nx, 1), (region([(lh - half, 0), (lh + 9 * half, -10 * half), (lh + 9 * half, 10 * half)]), ax, 1), (region([(-lh + half, 0), (-lh - 9 * half, 10 * half), (-lh - 9 * half, -10 * half)]), ax, -1)] if lh > half else []
        else: s['roof'] = 'gable'; R = [(region([(-500, -500), (500, -500), (500, 0), (-500, 0)]), nx, -1), (region([(-500, 0), (500, 0), (500, 500), (-500, 500)]), nx, 1)]
        if not R: R = [(region([(-500, -500), (500, -500), (500, 0), (-500, 0)]), nx, -1), (region([(-500, 0), (500, 0), (500, 500), (-500, 500)]), nx, 1)]
        sec = np.sqrt(1 + slope ** 2)
        for reg, dr, sg in R:
            hl = half if dr is nx else lh; per = np.array((-dr[1], dr[0]))
            for q in polys(Pov.intersection(reg.buffer(0))):
                b0 = len(mb.uv); n0 = mb.n; f0 = len(mb.sizes); mb.poly(q, lambda XY: zt + (hl - ((XY - cen) @ dr) * sg) * slope, rmat, tn)
                li_ = np.array(mb.loops[b0:]); vv = np.array(mb.v)[li_][:, :2] if len(li_) else np.zeros((0, 2)); d_ = ((vv - cen) @ dr) * sg; mb.uv[b0:] = [tuple(k) for k in np.column_stack([(vv - cen) @ per, (hl - d_) * sec])]
                if ov_: mb.poly(q, lambda XY: zt - .07 + (hl - ((XY - cen) @ dr) * sg) * slope, 'timber', (.9, .9, .9), flip=True)
        rl = lh if s['roof'] == 'gable' else lh - half; ln = PL.intersection(LineString([cen - ax * rl, cen + ax * rl]))
        for q in lines(ln): c = np.asarray(q.coords); mb.tube([(c[0][0], c[0][1], zt + rh + .01), (c[-1][0], c[-1][1], zt + rh + .01)], .09, 'pantile' if rmat == 'pantile' else 'metal_dark', tn, 6)
        if style in ('georgian_render', 'victorian_terrace', 'victorian_villa', 'georgian_brick', 'georgian_stone') and A > 35:
            for sg in ((-1, 1) if rng.random() < .3 or style == 'victorian_villa' else (1,)):
                p = cen + ax * (lh - .55) * sg
                if PL.buffer(.1).contains(Point(*p)):
                    nw = 1.5 + .4 * int(rng.integers(0, 3)); mb.box(p, nx, zt + rh - 1.4, zt + rh + 1.15, nw, .62, 'brick' if s['wall'] != 'rubble' else 'rubble', tint if s['wall'] == 'brick' else W1); mb.box(p, nx, zt + rh + 1.15, zt + rh + 1.27, nw + .14, .76, 'concrete'); q2.random() < .45 and unit_(p, zt + rh + .9, 'aerial', q2.uniform(0, 6.28)); q2.random() < .18 and unit_(p + front['n'] * .34, zt + rh + .2, 'dish', np.arctan2(front['d'][1], front['d'][0]))
                    for k in range(int(nw / .42)): q = p + nx * (-nw / 2 + .3 + k * .42); W.append((q[0], q[1], zt + rh + 1.27, 0., 1, 1, WT['pot'], .62, .27, .16))
            if rng.random() < .22 and slope > .4 and half > 3 and s['roof'] == 'gable':
                p = cen + nx * half * .45 * (1 if front['n'] @ nx > 0 else -1); W.append((p[0], p[1], zt + half * .30 * slope, np.arctan2(front['d'][1], front['d'][0]), 1.1, 1.1, WT['dormer'], *fc))
    else:
        ph = {'cornice': .85, 'plain': .7, 'eaves': .25}[s['para']] if style != 'garage' else .12; zr = zt - ph; inner = PL.buffer(-.28, join_style=2)
        if polys(inner) and inner.area > 4:
            cop = PL.difference(inner); mb.poly(cop, zt, 'concrete' if s['trim'] != 'ashlar' else 'ashlar', (.95, .95, .95)); mb.poly(inner, zr, 'membrane', tuple(np.array(W1) * rng.uniform(.7, 1.25)))
            for q in polys(inner):
                for ring_ in [q.exterior] + list(q.interiors):
                    c = np.asarray(ring_.coords)[:, :2]; c = c if (shapely.is_ccw(ring_) == (ring_ is q.exterior)) else c[::-1]
                    for a, b in zip(c[:-1], c[1:]): mb.face([(b[0], b[1], zr), (a[0], a[1], zr), (a[0], a[1], zt), (b[0], b[1], zt)], s['wall'], tint)
            # mansard / slate pitched roof hidden behind Georgian parapets
            core = PL.buffer(-1.0, join_style=2)
            if s['roof'] == 'hidden' and A < 900 and rect > .6 and polys(core):
                lvl = rng.random() < .45; k = min(1.6, wmin * .18); top = PL.buffer(-1.0 - k, join_style=2); hh = 2.1 if lvl else 1.2
                for q in polys(core):
                    c = np.asarray(q.exterior.coords)[:-1, :2]; c = c if shapely.is_ccw(q.exterior) else c[::-1]; m_ = len(c); T_ = []
                    for j in range(m_):
                        a, b, d2 = c[j - 1], c[j], c[(j + 1) % m_]; u, v = (b - a) / (np.hypot(*(b - a)) + 1e-9), (d2 - b) / (np.hypot(*(d2 - b)) + 1e-9); nn = np.array((-(u + v)[1], (u + v)[0])); nn /= np.hypot(*nn) + 1e-9; T_.append(b + nn * min(2.5 * k, k / max(.35, nn @ np.array((-v[1], v[0])))))
                    if Polygon(T_).is_valid and Polygon(T_).area > 3 and core.buffer(.01).contains(Polygon(T_)):
                        for j in range(m_): a, b = c[j], c[(j + 1) % m_]; mb.face([(*a, zr), (*b, zr), (*T_[(j + 1) % m_], zr + hh), (*T_[j], zr + hh)], 'slate' if rng.random() < .99 else 'pantile', W1)
                        mb.poly(Polygon(T_), zr + hh, 'seam', (.6, .6, .62))
                        if lvl and front['L'] > 4:
                            nd = int(front['L'] // 3.2)
                            for j in range(nd): p = front['a'] + front['d'] * (front['L'] * (j + .5) / nd) - front['n'] * 1.45 - o; W.append((p[0], p[1], zr + .25, np.arctan2(front['d'][1], front['d'][0]), 1, 1, WT['dormer'], 1, 1, 1))
                p = o * 0
                for sg in (-1, 1):
                    ed = front['d'] * sg; far = max(((allp - (front['a'] + front['b']) / 2) @ ed)); p = (front['a'] + front['b']) / 2 + ed * (min(far, front['L'] / 2) - .5) - front['n'] * min(5, wmin * .45) - o
                    if PL.contains(Point(*p)) and rng.random() < .75:
                        mb.box(p, front['n'], zr, zt + 2.1, 2.2, .6, 'brick' if s['wall'] == 'brick' else 'ashlar', (.9, .85, .8)); mb.box(p, front['n'], zt + 2.1, zt + 2.22, 2.34, .74, 'concrete')
                        for k_ in range(4): q = p + front['n'] * (-.8 + k_ * .53); W.append((q[0], q[1], zt + 2.22, 0., 1, 1, WT['pot'], .62, .27, .16))
            elif s['roof'] in ('hidden', 'mansard') and polys(core) and (A < 2500 or s['roof'] == 'mansard'):
                k = 2.6 if s['roof'] == 'hidden' else 4.2; hh = 1.9 if s['roof'] == 'hidden' else 6.; top = PL.buffer(-1.0 - k, join_style=2)
                for q in polys(core): mb.poly(q.difference(top.buffer(0)), lambda XY: zr + hh * np.clip(shapely.distance(shapely.points(XY), q.boundary) / k, 0, 1), s.get('rmat', 'slate'), s.get('rtint', W1))
                mb.poly(top, zr + hh, 'seam', (.6, .6, .62))
            elif A > 180 and style not in ('garage', 'carpark', 'church'):
                b = inner.bounds; ang = np.arctan2(front['d'][1], front['d'][0])
                pc = np.array(inner.representative_point().coords[0]); sz = min(np.sqrt(A) * .28, 11)
                pb = Polygon([pc + front['d'] * a_ * sz / 2 + front['n'] * b_ * sz * .32 for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); pb = pb if shapely.is_ccw(pb.exterior) else pb.reverse()
                if inner.buffer(-1).contains(pb): mb.prism(list(np.asarray(pb.exterior.coords)[:-1]), zr, zr + 2.7, 'cladding' if rng.random() < .6 else 'louvre' if False else 'concrete', (.6, .61, .62), topmat='membrane')
                for _ in range(int(min(14, A / 110))):
                    p = np.array((rng.uniform(b[0], b[2]), rng.uniform(b[1], b[3])))
                    if inner.buffer(-1.4).contains(Point(*p)) and not pb.buffer(1.2).contains(Point(*p)): W.append((p[0], p[1], zr, ang, rng.uniform(.7, 1.6), rng.uniform(.7, 1.4), WT['ac'], .7, .72, .73))
                if style in ('office60', 'office_modern', 'office_glass', 'flats_modern', 'flats60', 'retail50', 'civic'):
                    for _ in range(int(min(5, A / 260))):
                        p = np.array((q2.uniform(b[0], b[2]), q2.uniform(b[1], b[3])))
                        if inner.buffer(-1.6).contains(Point(*p)) and not pb.buffer(1.2).contains(Point(*p)): unit_(p, zr, ('stack', 'skylight', 'skylight', 'hatch', 'stack')[int(q2.integers(0, 5))], ang)
                    if style != 'civic' and nfl > 2:     # edge-protection rail set back from the parapet
                        for q in polys(inner.buffer(-.9, join_style=2)):
                            c = np.asarray(q.exterior.coords)[:, :2]
                            for a, b_ in zip(c[:-1], c[1:]):
                                l = np.hypot(*(b_ - a)); m_ = int(round(l / 1.5))
                                if m_ > 1: [unit_(a + (b_ - a) * (j_ + .5) / m_, zr, 'roofrail', np.arctan2(*(b_ - a)[::-1]), l / m_ / 1.5) for j_ in range(m_)]
                if rng.random() < .22:
                    for u in np.arange(b[0] + 2, b[2] - 2, 2.):
                        for v in np.arange(b[1] + 2, b[1] + (b[3] - b[1]) * .45, 2.2):
                            if inner.buffer(-1.6).contains(Point(u, v)) and not pb.buffer(1.5).contains(Point(u, v)): W.append((u, v, zr + .15, 0., 1, 1, WT['solar'], 1, 1, 1))
        else: mb.poly(PL, zt, 'membrane')
        if minz: mb.poly(PL, gf + minz, 'concrete', flip=True)
    return dict(name=r['name'] or f'{(r["class"] or "building")}', id=r['id'], style=style, zone=zn, origin=(cx, cy), top=zt + rh, mesh=mb.data(), win=np.asarray(W, np.float32).reshape(-1, 10), signs=[((q[0][0] + cx, q[0][1] + cy, q[0][2]), *q[1:]) for q in signs])


def safe(i):
    try: return build(i)
    except Exception as ex:
        import traceback; return dict(err=f"{i} {G['B'][i]['name']} {ex!r} {traceback.format_exc().splitlines()[-3]}")


if __name__ == '__main__':
    d = sys.argv[1]; init(d); n = len(G['B'])
    import multiprocessing as mp
    with ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: out = [x for x in ex.map(safe, range(n), chunksize=60) if x]   # fork shares G
    er = [x['err'] for x in out if 'err' in x]; out = [x for x in out if 'err' not in x]
    pickle.dump(out, open(d + '/buildings.pkl', 'wb'), protocol=4)
    print(n, 'footprints ->', len(out), 'buildings;', len(er), 'errors;', sum(len(x['mesh']['sizes']) for x in out), 'faces;', sum(len(x['win']) for x in out), 'units;', sum(len(x['signs']) for x in out), 'signs')
    print(collections.Counter(x['style'] for x in out).most_common()); print('\n'.join(er[:8]))
