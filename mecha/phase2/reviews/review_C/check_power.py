"""Own engine load, oil heat, cooler, fans, tank, fuel, viscosity, cold start, PFHd arithmetic, mass and parts-list sums. Writes power_own.json"""
import json, yaml as Y; from own_core import *
R = {}; pr = print; GO = json.load(open(pathlib.Path(__file__).with_name('gait_own.json'))); W, cg = mass_cg(); Wk = W*g/1e3; EF = .90*.97; AUX = 35.
pr('1. ENGINE, kW (pump 0.90, gearbox 0.97, 35 kW auxiliaries as B)')
def lev(nm, qst, pst): q = GO[nm]['mean']; mk = max(GO[nm]['makeup'], 0); a = (q*198+qst*pst+20*30)/600/EF+AUX; b = a+mk*198/600/EF; return a, b, mk
for nm, qst, pst in (('level 0.250', 254, 159), ('up 0.100', 324, 206), ('down 0.100', 202, 230)): a, b, mk = lev(nm, qst, pst); R[nm] = [a, b]; pr(f"  {nm}: {a:.0f} (B's method), {b:.0f} with {mk:.0f} l/min prefill make-up taken from the 198 bar swing rail")
ideal = .15*Wk*.25; pr(f"  check on the stance share, level: rolling-type resistance 0.15 x {Wk:.0f} kN x 0.25 m/s = {ideal:.0f} kW useful, stance oil {254*159/600:.0f} kW")
q = 405; p = 150e3/(65*math.pi/30)*380/34000; pr(f"  cutter: 150 kW at 65 rpm needs {p:.0f} bar at the motor, {p*q/600:.0f} kW oil, +27 bar line = {(p+27)*q/600:.0f} kW oil, {(p+27)*q/600/EF:.0f} at the engine; + arm 20 kW {20/EF:.0f} + 35 = {(p+27)*q/600/EF+20/EF+35:.0f}"); R['cut'] = (p+27)*q/600/EF+20/EF+35
pr('2. HEAT AND COOLER, 35 deg C, 400 m')
rho = 101325*math.exp(-400/8434)/287/308.15
for nm, oil, eng in (('level, B', R['level 0.250'][0]-35, R['level 0.250'][0]), ('level with make-up', R['level 0.250'][1]-35, R['level 0.250'][1])):
    pr(f"  {nm}: oil heat {oil:.0f} kW, coolant and charge air {.65*eng:.0f}, total {oil+.65*eng:.0f}; B's cooler 257 oil, 461 total -> oil spare {(257/oil-1)*100:.0f} %"); R['heat '+nm] = oil
for T in (75, 70, 65): pr(f"  oil {T} deg C over 35 deg C air: 257 kW needs {257/(T-35):.1f} kW/K ({(75-35)/(T-35):.2f} x B's core); prefill valve limit 70 deg C (RE 20478)")
Va = 461/1.006/25/rho; pr(f"  air {rho:.3f} kg/m3, {Va:.1f} m3/s at 25 K rise, fan {Va*900/.55/1e3:.0f} kW at 900 Pa and 55 %; leaving air 60 deg C: with oil at 65-70 the oil side has only 5-10 K left at the hot end")
pr(f"  tank 480 l: {480/(413+254)*60:.0f} s, with make-up {480/(413+254+GO['level 0.250']['makeup'])*60:.0f} s")
pr('3. FUEL'); e = {'cut': 4.8*(.75*((p+27)*q/600/EF)+.5*20/EF+35), 'walk': 1.2*(.8*R['level 0.250'][0]+.2*R['up 0.100'][0]), 'clear': .8*(200*150/600/EF+35), 'idle': 1.2*35}; E = sum(e.values()); l_ = E*.21/.84; hv = E*.21*43/44/.78; pr(f"  {({k: round(v) for k, v in e.items()})} = {E:.0f} kWh, {l_:.0f} l diesel, {hv:.0f} l HVO, {520/hv:.2f} shifts from 520 l"); R['fuel'] = [E, l_, hv]
E2 = E+4.8*.25*((p+27)*q/600/EF); pr(f"  cutter at 100 % instead of 75 % of rated power all the cutting time: {E2:.0f} kWh, {E2*.21*43/44/.78:.0f} l HVO, {520/(E2*.21*43/44/.78):.2f} shifts")
pr('4. OIL VISCOSITY, HVLP 46 (45.3 and 8.0 mm2/s at 40 and 100 deg C), mm2/s'); Z = lambda v: math.log10(math.log10(v+.7)); T_ = lambda t: math.log10(t+273.15); B_ = (Z(45.3)-Z(8.))/(T_(100)-T_(40)); nu = lambda t: 10**10**(Z(45.3)-B_*(T_(t)-T_(40)))-.7
pr('  ', {t: round(nu(t)) for t in (-10, -8, -5, 0, 5, 10, 65, 75)}); 
for lim, who in ((1600, 'pump'), (800, 'prefill valve and DBDS'), (500, 'M-3SEW 6 pilots and LC cartridges')): t = -30.
for lim, who in ((800, 'prefill valve ZSF, DBDS 4 (RE 20478, 25710)'), (500, 'LC cartridges V1, AV1, AV2 (RE 21004-01)')):
    t = -25.
    while nu(t) > lim: t += .1
    pr(f"  {lim} mm2/s, {who}: reached at {t:.1f} deg C"); R[f'visc {lim}'] = t
for vis, n_ in ((nu(-10), '-10'), (nu(10), '+10')):
    fm = 4e5 if n_ == '-10' else 2.5e5; T = fm*10.84e-3/4/math.pi+1.15*2*2e5*260e-6/2/math.pi*vis*1e-6*870*130*math.pi/30; pr(f"  cranking at 130 rpm, oil {n_}: {T:.0f} Nm = {T*130*math.pi/30/1e3:.1f} kW (B's assumed friction)")
I = 6.4/(2*4.7/1400+.0015); pr(f"  1 400 A batteries: {I:.0f} A at 18 V x 0.55 = {I*18*.55/1e3:.1f} kW"); 
pr('5. SF02 ARITHMETIC (B formula, 600-year valves, one tested stage of 1 pilot + 7 valves)'); H = 8760
def pf(a, b, dc=.99, be=.02): return (1-be)**2/(a*H)/(b*H)*((1-dc)*20*H+dc*2)+be*(1/a+1/b)/2/H
a, b = 1/(1/981+1/200+8/600), 1/(1/200+8/600); pr(f"  channels {a:.0f}/{b:.0f} y, {pf(a, b)+1e-8:.1e} per hour for one leg; eight legs {8*pf(a, b)+1e-8:.1e}"); R['sf02'] = [a, b, pf(a, b)+1e-8]
pr('6. PARTS LIST'); D = ROOT/'phase2/B_actuators_power'; IT = Y.safe_load(open(D/'bom.yaml'))['items']; S = {}; C = {}
for i in IT: S[i['assembly']] = S.get(i['assembly'], 0)+i['qty']*(i['unit_mass_kg'] or 0); C[i['assembly']] = C.get(i['assembly'], 0)+i['qty']*(i['unit_cost_gbp']['value'] or 0)
pr('   mass kg', {k: round(v) for k, v in S.items()}, '| LG per leg', round(S['LG']/8, 1)); pr('   GBP', {k: round(v) for k, v in C.items()}, 'machine total', round(sum(v for k, v in C.items() if k != 'TEST'))); R['bom'] = [S, C]
cy = lambda n, b, r, st: n*(7850*math.pi/4*(((1.2*b)**2-b*b)*(st+.12)+r*r*(st+.20))+90*(b/.2)**1.8); pr(f"   cylinder mass rule per leg {cy(2, .19, .13, .59)+cy(1, .22, .16, .58)+cy(2, .16, .11, .42):.0f} kg; Budget per leg 1 215")
json.dump(R, open(pathlib.Path(__file__).with_name('power_own.json'), 'w'), indent=1, default=float)
