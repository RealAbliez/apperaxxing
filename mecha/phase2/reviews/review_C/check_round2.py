"""After the load change (body 0.20 m uphill, INTERFACES P2-1.9): cylinder stroke against the pose range; second feed shut-off pair (CR-E17). Writes round2_own.json"""
import json; from own_core import *
R = {}; pr = print; LD = json.load(open(ROOT/'phase2/loads/loads.json')); rr = LD['foot']['pose_range']
pr('1. STROKE NEEDED, m (own geometry, corners and grid of the reach x height range)')
def span(r0, r1, z0, z1):
    rg, dg = np.meshgrid(np.linspace(r0, r1, 80), np.linspace(z0, z1, 120)); ok = np.hypot(rg, dg) < .999*(FEM+TIB); th, kn = ik(rg[ok], dg[ok]); return {k: (float(L.min()), float(L.max())) for k, L in (('hip', Lhip(th)), ('knee', Lknee(kn)))}
hz = rr['height_below_hip_m']
for nm, re_ in (('reach now 1.30-1.87', rr['reach_from_hip_m']), ('reach before 1.38-1.79', (1.38, 1.79)), ('as B ran 1.38-1.88', (1.38, 1.88)), ('all released manoeuvres 0.97-2.01', (.97, 2.01))):
    o = span(*re_, *hz)
    for k, (a, b) in o.items(): st = LK[k]['stroke_m']; pr(f"  {nm}, {k}: {a:.3f}-{b:.3f} = {b-a:.3f} of {st} -> {'spare %.0f mm in all' % ((st-b+a)*1e3) if b-a <= st else 'SHORT by %.0f mm' % ((b-a-st)*1e3)}"); R[f'{nm} {k}'] = [a, b, st-(b-a)]
a = LD['cylinder_pin_length_range_m']; pr('  loads.json ranges:', {k: (v, round(v[1]-v[0], 3)) for k, v in a.items()})
pr('2. FEED SHUT-OFF: resultant at the drum, kN, chain force 79 kN with the push; own stiffness 7 (middle pose) to 20 (stiffest) MN/m, static, limit 141')
FT = 79.1; res = lambda x: math.hypot(x, min(x, FT))
for v, n in ((20, 'normal feed'), (25, 'one jam'), (49, 'two jams'), (67, 'three jams')):
    row = {d: [round(res(80+K*v*d/1e3)) for K in (7, 20)] for d in (46, 60, 81, 100)}; pr(f"  {n}, {v} mm/s, force trip 80 kN then stop after 60 / 81 / 100 ms: {row[60]} / {row[81]} / {row[100]}"); R[n] = row
x = math.sqrt(141**2-FT**2); pr(f"  caps alone, nothing shuts: 141 kN is passed {(x-80)/(20*.025):.0f}-{(x-80)/(7*.025):.0f} ms after the 80 kN trip; the push then climbs to the arm reliefs"); R['caps alone ms'] = [(x-80)/(20*.025), (x-80)/(7*.025)]
Ab, Aa = 2*math.pi/4*.2**2, 2*math.pi/4*(.2**2-.14**2)
pr(f"  only the RETURN valve shuts (lift pair): bore still fed at 130 bar (its relief), rod side held at 122 bar by RV9, which drains straight to tank: net push {(130*Ab-122*Aa)*1e2:.0f} kN and oil still passes. So one supply valve per channel is what stops the feed"); R['return only kN'] = (130*Ab-122*Aa)*1e2
grow = .075*.18*.08*7850*.85; pr(f"  mass: two more valves 5.0 kg by B's own figure, block 75 mm longer {grow:.1f} kg; central valves 1 687 + {5+grow:.0f} = {1692+grow:.0f} of 1 690"); R['mass'] = 5+grow
json.dump(R, open(pathlib.Path(__file__).with_name('round2_own.json'), 'w'), indent=1, default=float)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import check_gait as G
pr('3. KNEE AND HIP LENGTHS THE STRAIGHT GAITS THEMSELVES USE, m')
lo = {'hip': 9, 'knee': 9}; hi = {'hip': 0, 'knee': 0}
for kd, v, sg in (('level', .25, 1), ('s', .1, 1), ('s', .1, -1)):
    for s, a in G.gait(kd, v, sg)['A'].values():
        for k, L in (('hip', s.Lh), ('knee', s.Lk)): lo[k] = min(lo[k], L.min()); hi[k] = max(hi[k], L.max())
pr('  ', {k: (round(lo[k], 3), round(hi[k], 3), round(hi[k]-lo[k], 3)) for k in lo}); R['gait lengths'] = {k: [lo[k], hi[k]] for k in lo}
json.dump(R, open(pathlib.Path(__file__).with_name('round2_own.json'), 'w'), indent=1, default=float)
