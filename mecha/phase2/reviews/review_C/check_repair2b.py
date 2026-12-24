"""Recheck 2, second part: load from pressure, landing time with the knee counted, V2 and V1 open together, limiter faults, can the limiter test be read, masses, valve count, 80 t. Own model. Writes repair2b_own.json"""
import json, yaml, collections; from own_core import *
from check_repair2 import jac, push, LIM, LEV
R = {}; pr = print; B = ROOT/'phase2/B_actuators_power'; r = 1.6; d = H0; A2 = 2*BO['hip']
pr('1. PRESSURE PER KN AT 1.6 m')
f = lambda N, H: push(np.array([r]), np.array([d]), N, H)[0]; hp = lambda N, H: (f(N, H)[0]/A2/1e5, f(N, H)[1]/BO['knee']/1e5); m = np.array([hp(1e3, 0), hp(0, 1e3)]).T; R['bar_per_kN'] = m.tolist(); pr(f"  hip {m[0,0]:.3f} per kN of N, {m[0,1]:+.3f} per kN of H; knee {m[1,0]:.3f}, {m[1,1]:+.3f}; rod share {AN['hip']/A2:.3f}; 15 kN of H reads as {15*m[0,1]/m[0,0]:.0f} kN of N")
for rr in (1.4, 1.6, 1.86): F = push(np.array([rr]), np.array([d]), 1e3, 0)[0]; pr(f"    reach {rr}: hip {F[0]/A2/1e5:.3f}, knee {F[1]/BO['knee']/1e5:.3f} bar per kN of N")
pr('2. LANDING: OIL AND TIME, foot goes straight down'); J = jac(np.array([r]), np.array([d])); lh, lk = float(num(Lhip, ik(r, d)[0])), float(num(Lknee, ik(r, d)[1])); 
dLh = -lh*float(J[0][1][0]); dLk = -lk*float(J[1][1][0]); pr(f"  per mm of foot travel straight down: hip {dLh:.3f} mm, knee {dLk:+.3f} mm; hip alone would move the foot {float(1):.0f} mm down and drag it {abs(float((J[1][1]/J[1][0])[0])):.2f} mm sideways per mm with the knee held")
# hip only, knee length fixed: dkn = 0 -> direction (dr, dz) with J[1].(dr,dz) = 0
drdz = -float(J[1][1][0]/J[1][0][0]); hip_only = -(lh*float(J[0][0][0]*drdz+J[0][1][0])); pr(f"  knee shut: dr/dz {drdz:+.2f}; hip {hip_only:.3f} mm per mm down"); R['land_dir'] = [dLh, dLk, drdz]
for N, nm in ((103., 'mean level load x 1.1'), (118*1.1, '25 deg, 118 kN x 1.1')):
    for g_ in (0, 12, 27):
        z = N*1e3/14.8e6+g_/1e3; ph, pk = hp(N*1e3, 0); Vh = A2*z*abs(dLh)*1e3+(A2*.28+.006)*ph*1e5/1.2e9*1e3; Vk = max(0, BO['knee']*z*dLk*1e3)+(BO['knee']*.32+.003)*max(pk, 0)*1e5/1.2e9*1e3; kr = AN['knee']*z*max(-dLk, 0)*1e3; th, tk = Vh/(170*.95)*60, Vk/(38*.95)*60; tkr = (kr if dLk < 0 else 0)/(38*.95)*60; kb = BO['knee']*z*max(-dLk, 0)*1e3/(38*.95)*60
        T = .07+max(th, tk, kb)+.055+.05+.07; R[f'land {N:.0f} {g_}'] = [Vh, Vk, th, tk, kb, T]; pr(f"  {nm}, ground gives {g_} mm: hip {Vh:.2f} l in {th:.2f} s; knee bore in {Vk:.2f} l in {tk:.2f} s, or out {BO['knee']*z*max(-dLk,0)*1e3:.2f} l in {kb:.2f} s through its 38 l/min limiter; whole landing {T:.2f} s (hip only {.245+th:.2f})")
pr('2b. THE KNEE DURING THE PRESS-DOWN: its rod side leaves only through LIM 19 (the wide checks open with WE, which is off)')
for N, nm in ((103., 'level'), (118*1.1, 'slope')):
    for g_ in (0, 12, 27):
        z = N*1e3/14.8e6+g_/1e3; V = AN['knee']*z*dLk*1e3; t1 = V/(19*.95)*60; slack = min(.3*N*1e3/5e6, 1.06*z); t2 = t1*(1-slack/(1.06*z)); th = R[f'land {N:.0f} {g_}'][2]; R[f'kneerod {N:.0f} {g_}'] = [V, t1, t2, .245+max(th, t1), .245+max(th, t2)]
        pr(f"  {nm}, ground gives {g_} mm: {V:.3f} l out of the knee rod side takes {t1:.2f} s against {th:.2f} s for the hips; landing {.245+max(th, t1):.2f} s, or {.245+max(th, t2):.2f} s if the foot may carry a side force of 0.3 N meanwhile [assumed 5 MN/m sideways]")
for rr, N in ((1.6, 103.), (1.4, 130.)): F = push(np.array([rr]), np.array([d]), N*1e3, 0)[0][1]/BO['knee']/1e5; K1 = abs(push(np.array([rr]), np.array([d]), 0, 1e3)[0][1]/BO['knee']/1e5); pr(f"  knee bore needs {F:.0f} bar at {N:.0f} kN and {rr} m; fed only from the 13 bar ring the foot carries {(F-13)/K1:.0f} kN of side force instead"); R[f'knee ring {rr}'] = (F-13)/K1
pr('3. V1 AND V2 OPEN TOGETHER WHILE A LEG LANDS ON THE LEVEL'); lc = lambda Q: 4.4*(Q/720)**2
for dp in (2., 5., 10.): pr(f"  swing rail {dp:.0f} bar above the stance rail: {720*math.sqrt(dp/2/4.4):.0f} l/min per leg from the swing rail through V2, the bank gallery and V1 into the stance rail")
gas = lambda p: 64*(146/(p+1))**(1/1.3); pr(f"  the two swing accumulators give {gas(180)-gas(190):.1f} l between 190 and 180 bar; preload of a level landing pair needs {2*R['land 103 12'][0]:.1f} l"); R['gas'] = gas(180)-gas(190)
pr('4. A LIMITER STUCK SHUT WHILE THE BODY MOVES (force growth until the valves lock; 14.8 MN/m foot, 1.2 GPa oil)')
for nm, q, area, lev_ in (('hip pair out, level 19 l/min', 19., A2, LEV), ('knee bore out, level 57', 57., BO['knee'], 1/abs(dLk)), ('knee bore out, down 32', 32., BO['knee'], 1/abs(dLk))):
    v = q/6e4/area*lev_; g_ = [v*t*1e3 for t in (.10, .20)]; pr(f"  {nm}: foot error grows {v*1e3:.0f} mm/s, load by {v*14.8e6*.1/1e3:.0f} kN in 0.10 s and {v*14.8e6*.2/1e3:.0f} kN in 0.20 s if the foot spring takes it all"); R['shut '+nm] = v
ky = 1.2e9*BO['yaw']**2/(BO['yaw']*.21+.0012)*ARM**2/YN**2; v = 49/6e4/BO['yaw']*YN/ARM; pr(f"  one yaw bore out, level: foot error {v*1e3:.0f} mm/s sideways to the leg, oil spring {ky/1e6:.1f} MN/m: {v*ky*.1/1e3:.0f} kN in 0.10 s; a 125 kN foot at friction 0.7 slips at 88 kN"); R['shut yaw'] = v
pr('5. CAN THE STANDSTILL TEST READ THE FLOW?')
for nm, q, so in (('hip pair in', 38, 131), ('knee bore in', 38, 131), ('yaw bore in', 26.5, 92), ('yaw bore in, level', 71, 180)): s = lambda x: 16*(x/200)**2; pr(f"  {nm}: open spool loses {s(q):.2f} bar at {q} l/min, {s(q*1.1):.2f} at +10 %, {s(so):.1f} stuck wide open at {so}; a 600 bar transmitter with 1 % error is 6 bar"); R['read '+nm] = [s(q), s(q*1.1), s(so)]
for nm, q, so in (('hip or knee bore', 38, 131), ('yaw bore', 26.5, 92)):
    p0 = 50.; q2 = q*math.sqrt(167/(p0+14)); er = math.hypot(6, 6); pr(f"  {nm} with the spool throttled to {p0:.0f} bar at {q}: a limiter stuck open gives {q2:.0f} l/min and {p0*(q2/q)**2:.0f} bar; two 6 bar errors are {er/2/p0*100:.0f} % of flow"); R['throttled '+nm] = [q2, p0*(q2/q)**2, er/2/p0]
for nm, q, a in (('hip out', 38, A2), ('knee out', 38, BO['knee']), ('knee rod out', 19, AN['knee']), ('yaw out', 26.5, BO['yaw'])):
    arm = abs(lh) if nm.startswith('hip') else abs(lk) if 'knee' in nm else ARM; w = q/6e4/a/arm; pr(f"  {nm}: joint turns {math.degrees(w):.2f} deg/s; in 0.15 s {math.degrees(w*.15):.3f} deg, 10 % of it {math.degrees(w*.15)*.1:.3f} deg"); R['turn '+nm] = math.degrees(w*.15)
pr('  time:', .55+1.+.5+1.65+.9+1.45, 's a leg;', 8*(.55+1.+.5+1.65+.9+1.45)+.4, 's in all')
pr('6. PARTS LIST'); bom = yaml.safe_load(open(B/'bom.yaml'))['items']; tot = collections.defaultdict(float); [tot.__setitem__(i['assembly'], tot[i['assembly']]+(i['unit_mass_kg'] or 0)*i['qty']) for i in bom]; pr('  sums', {a: round(b) for a, b in tot.items()}, f"; leg {tot['LG']/8:.0f} kg; power with 506 kg of fuel and DEF {tot['PW']+506:.0f} kg"); R['bom'] = dict(tot)
sysj = json.load(open(B/'system.json')); pr('  B system.json:', {k: v for k, v in sysj.items() if 'mass' in k}); pr('  no mass:', [i['id'] for i in bom if i['unit_mass_kg'] is None]); pr('  limiters', sum(i['qty'] for i in bom if i['id'] in ('B-LV-24', 'B-LV-25')), 'switch checks', sum(i['qty'] for i in bom if i['id'] == 'B-LV-26'), 'V3', sum(i['qty'] for i in bom if i['id'] == 'B-LV-27'))
lim_kg = 112*.3+40*.28+8*.25+8*6.3+8*4.5; pr(f"  limiter package: {lim_kg:.0f} kg on the machine, {lim_kg/8:.1f} a leg"); R['lim_kg'] = lim_kg
pr('7. 80 t'); k = 80/76.5; L = json.load(open(ROOT/'phase2/loads/loads.json'))['joints']; bk = 3.6
for nm, x, lm in (('hip W1', L['pressure_bar_W1']['hip']*k+bk, 332), ('knee W1', L['pressure_bar_W1']['knee']*k, 332), ('hip W4', L['pressure_bar_W4']['hip']*k+bk, 332), ('knee W4', L['pressure_bar_W4']['knee']*k, 332), ('yaw W1', L['yaw_pressure_bar_W1']*k, 304)): pr(f"  {nm}: {x:.0f} bar, relief {lm}, {(lm/x-1)*100:.0f} %"); R['80 '+nm] = x
for nm, x, lm in (('lost leg settled', 356, 373), ('peak', 463, 463), ('fault, one sensor frozen 366', 366, 373), ('fault, limiter open 401', 401, 373)): pr(f"  {nm}: {x*k:.0f} of {lm}")
pr(f"  rule: {280/387/k:.3f} bar per kN; settled hip at {356*k:.0f} kN x 0.724 + 3.6 = {356*k*.724+3.6:.0f} bar against shutting at 90 % of 332 = {.9*332:.0f}")
json.dump(R, open(pathlib.Path(__file__).with_name('repair2b_own.json'), 'w'), indent=1, default=float)
