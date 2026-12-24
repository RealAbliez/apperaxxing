"""Recheck 2, third part: swing rail when V1 and V2 stand open together at each level landing; stance rail during a landing; knee bore limiter stuck shut. Own model. Writes repair2c_own.json"""
import json; from own_core import *
from check_repair2 import case, jac, LEV, PUMP, W0
R = {}; pr = print
def sim(v, cross, tl=.30, stance=180., W=W0, S=1.1, tt=.53, n_=2):
    """swing rail with P2 as a pressure-controlled pump (452 l/min at most, set 190 bar), 64 l gas at 145 bar; during tl after touchdown the landing pair joins it to the stance rail (4.4 bar at 720 l/min in V2 and again in V1)"""
    c = case('level', v, 1, W=W, S=S, tt=tt); N = 4; n = len(c['qd']); dt = c['dt']; t = np.arange(n)*dt; per = c['Tc']/N; land = np.array([((x % per) >= c['ta']) and ((x % per) < c['ta']+tl) for x in t]); lo = 64*(146/191)**(1/1.3); V = lo; pm = 999; xs = 0; pre = c['pre']/ (tl/per); cyc = 6; pf = 0
    for k in range(cyc):
        for i in range(n):
            p = 146*(64/V)**1.3-1; q = 1.05*c['qd'][i]
            if cross and land[i]:
                x = n_*720*math.sqrt(max(0, p-stance)/8.8); q += x+(pre if p > stance else 0); xs += x*dt/60 if k == cyc-1 else 0
            V = max(lo, V+(q-PUMP)*dt/60)
            if k == cyc-1: pm = min(pm, p); pf += min(PUMP, q if V <= lo else PUMP)*dt/60
    return pm, xs/c['Tc']*60, pf/c['Tc']*60, c['need']
pr('1. SWING RAIL ON THE LEVEL, lowest pressure, bar')
for v in (.25, .26):
    for cr in (False, True): p, x, q2, need = sim(v, cr); R[f'{v} {cr}'] = [p, x, q2, need]; pr(f"  {v} m/s, V1 and V2 {'joined at landing' if cr else 'separate'}: lowest {p:.0f}, needed {need:.0f} bar; {x:.0f} l/min crosses to the stance rail; P2 mean {q2:.0f} of {PUMP:.0f} l/min")
pr('2. STANCE RAIL WHILE TWO FEET ARE PRESSED DOWN AT 170 l/min EACH (P1 held at its mean flow, 20 l accumulator)')
for nm, k, v, ns, php, nl in (('level', 'level', .25, 2, 180., .15), ('up', 's', .10, 1, 191., .17)):
    c = case(k, v, 1); q = c['Q']; take = float(q.max())+ns*170; 
    for p0 in (100., 145.): V0 = 20*((p0+1)/(php+1))**(1/1.3); dV = max(0, take-1.05*(c['qs']+c['pre']))*nl/60; p1 = (p0+1)*(20/(V0+dV))**1.3-1; R[f'stance {nm} {p0}'] = p1; pr(f"  {nm}: rail gives {take:.0f} l/min at worst against P1 mean {1.05*(c['qs']+c['pre']):.0f} (452 at most); after {nl} s at {p0:.0f} bar precharge {php:.0f} -> {p1:.0f} bar if P1 does not react; load with limiters needs {c['pReal']:.0f}")
pr('3. KNEE BORE LIMITER STUCK SHUT ON THE LEVEL: the leg cannot shorten as the body passes'); J = jac(np.array([1.6]), np.array([H0])); lk = float(num(Lknee, ik(1.6, H0)[1])); lh = float(num(Lhip, ik(1.6, H0)[0])); kr = abs(lk*float(J[1][0][0])); vr = 57/6e4/BO['knee']/kr; R['knee shut'] = vr; pr(f"  knee length changes {kr:.3f} mm per mm of reach; 57 l/min is {vr*1e3:.0f} mm/s of reach; the foot is pushed sideways, not down; a 125 kN foot slips at 88 kN (friction 0.7), so the load stays bounded")
json.dump(R, open(pathlib.Path(__file__).with_name('repair2c_own.json'), 'w'), indent=1, default=float)
