"""Recheck 3, second part: the X12 package at 80 t, masses, feed supply pressure, arm push with the reliefs alone, slew damper pressures. Own model. Writes repair3b_own.json. Usage: a (balance), b, c, d (speed limits), e (rest)"""
import json, io, contextlib, sys, yaml, collections; from own_core import *
import check_repair2 as C2, check_repair1 as C1
HERE = pathlib.Path(__file__).parent; R = {}; pr = print; W8 = 80000*g; RPM = 1750.; PUMP = .280*RPM*.95; P3 = .97*223*RPM/1500; KW3 = 9.1; AUX = 35.; EF = .90
def engine(c, g_, m=20.): q2 = 1.05*c['qd'].mean()+g_['makeup']; php = max(c['pB']+m, 150); return (1.05*c['qd'].mean()*max(c['need']+20, 200)+g_['makeup']*210+1.05*(c['qs']+c['pre'])*php+600)/600/EF+KW3+AUX, q2, php
def rail(c, q2): return C2.G.rail(c['qd'], c['dt'], q2, 64., 160., 210.)
def good(k, v, sg, lim, W=W8, **kw):
    c = C2.case(k, v, sg, W=W, n=1000, **kw)
    if c is None: return False, 'time'
    g_ = C1.ring(c, p3=P3, sub=4, cyc=4); e_, q2, php = engine(c, g_); lv = C2.LIM['level' if k == 'level' else 'slope']; u = max(c['use'][a]/lv[a]/.95 for a in lv)
    for t, b in ((q2 > PUMP, 'P2'), (e_ > lim, 'engine'), (c['need'] > rail(c, q2), 'swing rail'), (c['spare'] < 0, 'lowering'), (g_['lo'] < 9, 'ring'), (g_['hi'] > 16, 'ring high'), (u > 1, 'limiters'), (1.05*(c['qs']+c['pre']) > PUMP, 'P1')):
        if t: return False, b
    return True, ''
def vmax(k, sg, lim, **kw):
    a, b = (.24, .29) if k == 'level' else (.10, .125); w = '-'
    while b-a > .0008:
        m = (a+b)/2; o, x = good(k, m, sg, lim, **kw)
        if o: a = m
        else: b, w = m, x
    return a, w
BP = lambda sg: (.45, .20) if sg > 0 else (.20, .45)
part = sys.argv[1]; LIM = .95*373*1750/1800
if part == 'a':
    pr(f"limit {LIM:.0f} kW, pumps {PUMP:.0f} l/min, P3 {P3:.0f} l/min")
    for nm, k, v, sg in (('level 0.25', 'level', .25, 1), ('level 0.275', 'level', .275, 1), ('up 0.10', 's', .10, 1), ('down 0.10', 's', .10, -1)):
        C2.AX = BP(sg); c = C2.case(k, v, sg, W=W8); g_ = C1.ring(c, p3=P3); e_, q2, php = engine(c, g_); u = max(c['use'][a]/c['L'][a]/.95 for a in c['use']); R[nm] = [e_, q2, c['need'], rail(c, q2), u, g_['lo'], g_['hi']]
        pr(f"  {nm}: engine {e_:.0f} kW = {e_*1e3/(RPM*math.pi/30):.0f} Nm at {RPM:.0f} rpm; P2 {q2:.0f}; need {c['need']:.0f}, holds {rail(c, q2):.0f}; limiters {u*100:.0f} %; ring {g_['lo']:.1f}-{g_['hi']:.1f}; stance {1.05*(c['qs']+c['pre']):.0f} at {php:.0f}; heat {e_-AUX:.0f} kW")
        if k == 'level':          # height control left inside the limiters: body raised or lowered at w on every foot
            f0 = c['use']['kout'] ; J = C2.jac(np.array([1.6]), np.array([H0])); dk = abs(float(num(Lknee, ik(1.6, H0)[1]))*float(J[1][1][0])); w = (66*.95-f0)/LPM/BO['knee']/dk; R['level control '+nm] = w*1e3; pr(f"     knee out limiter: {f0:.1f} of {66*.95:.1f} l/min used; height control left at that instant {w*1e3:.0f} mm/s (package E uses 15)")
if part in 'bcd':
    for nm, k, sg, ax in {'b': [('level, B path', 'level', 1, (.45, .20)), ('level, even path', 'level', 1, None)], 'c': [('up', 's', 1, (.45, .20)), ('down', 's', -1, (.20, .45))], 'd': [('level, without P3', 'level', 1, (.45, .20))]}[part]: 
        C2.AX = ax
        if part == 'd': P3 = 0.; KW3 = 0.
        v, w = vmax(k, sg, LIM); R['vmax '+nm] = [v, w]; pr(f"  {nm}: {v:.3f} m/s, stopped by {w}")
if part == 'e':
    pr('MASS'); bom = yaml.safe_load(open(ROOT/'phase2/B_actuators_power/bom.yaml'))['items']; T = collections.defaultdict(float); [T.__setitem__(i['assembly'], T[i['assembly']]+(i['unit_mass_kg'] or 0)*i['qty']) for i in bom]; R['bom'] = dict(T); pr('  parts list', {a: round(b) for a, b in T.items()}, f"; leg {T['LG']/8:.0f}; power + 470 l fuel and DEF {T['PW']+470*.84+44:.0f}, with HVO at 0.78 {T['PW']+470*.78+44:.0f}"); [pr('   ', i['id'], i['name'][:70], i['qty'], i['unit_mass_kg']) for i in bom if i['id'][:4] in ('B-EN', 'B-PU', 'B-GB')]
    pr('ENGINE'); w = lambda n: n*math.pi/30; pr(f"  373 kW at 1 800 = {373e3/w(1800):.0f} Nm; 383 at 1 900 = {383e3/w(1900):.0f} Nm; 363 at 1 750 needs {363e3/w(1750):.0f}. The 373 kW rating peaks at 2 169 Nm at 1 400 rpm, the 383 kW one at 2 299. Straight line between the published points: {373e3/w(1800)+(2169-373e3/w(1800))*50/400:.0f} Nm = {(373e3/w(1800)+(2169-373e3/w(1800))*50/400)*w(1750)/1e3:.0f} kW at 1 750")
    pr('FEED SUPPLY'); n_ = 1.05*130+14+14+10+5; pr(f"  1.05 x 130 + two flow controls 14 + 14 + filter 10 + lines 5 = {n_:.1f} bar of 185, {185-n_:.1f} spare; with 3 % reducer droop {185*.97-n_:.1f}"); R['feed'] = n_
    pr('ARM PUSH WITH THE RELIEFS ALONE, static')
    with contextlib.redirect_stdout(io.StringIO()): import check_arm as A
    for tp in (51., 75.):
        RV = [(130, 122), (58, 99), (130, tp)]; best = (0,); bb = (0,)
        for r, z, bd, q in A.PO:
            if not 4.6 <= r <= 5.0: continue
            JL = np.array([[A.grad(q, lambda *a: A.length(*a)[j])[i] for j in A.JN] for i in range(3)]); JD = A.grad(q, lambda *a: A.geom(*a)[2]); Fd = np.linalg.solve(JL, A.grad(q, lambda *a: A.dead(a)))
            hi = np.array([1.05e5*RV[j][0]*A.Ab[n] for j, n in enumerate(A.JN)]); lo = -np.array([1.05e5*RV[j][1]*A.Aa[n] for j, n in enumerate(A.JN)])
            for an in range(-135, 91, 15):
                u = np.array([math.cos(math.radians(an)), math.sin(math.radians(an))]); dF = np.linalg.solve(JL, JD@u); P_ = min((hi[j]-Fd[j])/dF[j] if dF[j] > 1e-9 else (lo[j]-Fd[j])/dF[j] if dF[j] < -1e-9 else 9e9 for j in range(3))
                if P_ > best[0]: best = (P_, r, z, bd, an)
        R[f'arm {tp:.0f}'] = [float(x) for x in best]; pr(f"  tilt pull {tp:.0f} bar: {best[0]/1e3:.0f} kN at r {best[1]}, z {best[2]:.2f}, pitch {best[3]}, push at {best[4]} deg")
    pr('SLEW DAMPER: 1.4 l, precharge 30 bar, both lines trapped at 70 bar'); a = math.pi/4*.14**2; b = a-math.pi/4*.09**2; V0 = (a+b)*(.435+.05)*1.35; vol = lambda p: V0*(p-70)*1e5/1.2e9+(1.4e-3*((31/71)**(1/1.3)-(31/(max(p, 30)+1))**(1/1.3)))
    for T_ in (111., 127., 147.):
        for ar in (1.17, 1.45):
            dp = T_/ar; lo_, hi_ = 70., 70+dp
            for _ in range(60): m_ = (lo_+hi_)/2; lo_, hi_ = (m_, hi_) if vol(m_)+vol(max(m_-dp, 0.)) < 0 else (lo_, m_)
            pr(f"  {T_:.0f} kNm at {ar} kNm per bar: difference {dp:.0f}, high line {m_:.0f}, low line {m_-dp:.0f} bar{' (below precharge: that gas spring is empty)' if m_-dp < 30 else ''}"); R[f'damper {T_:.0f} {ar}'] = [m_, m_-dp]
    for dT in (10, 20): f = lambda p: V0*(p-70)*1e5/1.2e9+(1.4e-3*((31/71)**(1/1.3)-(31/(max(p, 30)+1))**(1/1.3)))-7e-4*dT*V0; x = next(p for p in np.arange(70, 400, .5) if f(p) > 0); pr(f"  trapped lines, oil {dT} K warmer: 70 -> {x:.0f} bar at rest; cooler: {next(p for p in np.arange(70, 0, -.5) if V0*(p-70)*1e5/1.2e9+(1.4e-3*((31/71)**(1/1.3)-(31/(max(p, 30)+1))**(1/1.3)))+7e-4*dT*V0 < 0):.0f}"); R[f'trap {dT}'] = float(x)
f = HERE/'repair3b_own.json'; o = json.loads(f.read_text()) if f.exists() else {}; o.update(R); f.write_text(json.dumps(o, indent=1, default=float))
