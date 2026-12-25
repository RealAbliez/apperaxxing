"""Recheck 4, second part: bored rods, limiter settings and test, press-down, yaw after a lost leg, feed cap, through drive, masses. Own arithmetic; reads bom.yaml only. Writes repair4b_own.json"""
import math, json, yaml, pathlib, collections; import numpy as np
H = pathlib.Path(__file__).parent; ROOT = H.parents[2]; R = {}; pr = print; pi = math.pi; E = 210e9; ar = lambda a, b=0.: pi/4*(a*a-b*b)
pr('1. BORED RODS'); mu = .15
C = dict(hip=(.19, .13, .095, .59, 1.729, .080, .120, 375e5), knee=(.22, .16, .12, .64, 1.914, .075, .150, 375e5), yaw=(.16, .11, .08, .42, 1.31, .045, .100, 375e5), lift=(.20, .14, .07, 1.04, 2.666, .070, .130, 1271e3/ar(.2)), stick=(.26, .18, .125, 1.15, 2.929, .08, .17, 1034e3/ar(.26)), tilt=(.24, .14, .07, .40, 1.468, .07, .13, 1110e3/ar(.24)))
def euler(D, do, di, st, L, n=4000):
    """own Rayleigh-Ritz, 12 sine terms, pinned ends, rod over stroke + 0.2 m, barrel 1.2 D"""
    x = (np.arange(n)+.5)*L/n; I = np.where(x > L-st-.2, pi/64*(do**4-di**4), pi/64*((1.2*D)**4-D**4)); k = np.arange(1, 13)[:, None]*pi/L; S, Cc = np.sin(k*x), np.cos(k*x); K = E*(k*k*S*I)@(k*k*S).T*L/n; G = (k*Cc)@(k*Cc).T*L/n; return float(np.linalg.eigvals(np.linalg.solve(G, K)).real.min())
for nm, (D, do, di, st, L, rp, dn, p) in C.items():
    F = p*ar(D); A = ar(do, di); W = pi/32*(do**4-di**4)/do; Pc = euler(D, do, di, st, L); M = F*(mu*rp+L/400); s = (F/A+M/(1-F/Pc)/W)/1e6; a, b = 1/A, mu*rp/W; base = 1.25*a; inner = 1.25*(a+b*di/do); out = a+b; f = max(inner, out)/base
    fy = 700 if do <= .16 else 600; t = 750e5*do**2/(do**2-di**2)/1e6; du = 375e5*do/E*((do**2+di**2)/(do**2-di**2)-.3)*1e6; pf = 375e5*ar(di); d3 = dn-.0037; ns = ar(d3, di); ns5 = ar(d3, di+.010); pull = 375e5*ar(D, do)
    R[nm] = dict(stress=s, buckling=Pc/F, hoop=t, thinner_um=du, fatigue_factor=f, plug_kN=pf/1e3)
    pr(f"  {nm}: {F/1e3:.0f} kN, stress {s:.0f} MPa of {fy/1.5:.0f}, buckling {Pc/F:.1f}, oil outside {t:.0f} MPa hoop, {du:.0f} um thinner; plug pushed in with {pf/1e3:.0f} kN; thread root wall {(d3-di)*500:.1f} mm, {pull/ns/1e6:.0f} MPa at full pull, {pull/ns5/1e6:.0f} if a 5 mm step holds the plug; pin friction 0.15 raises the fatigue stress x {f:.2f}, damage x {f**3:.1f} to {f**5:.1f}")
B_ = dict(hip=.142, knee=.001, yaw=.085, lift=.74, stick=.36, tilt=.55); pr('  damage with pin friction in it (B without):', {k: (v, round(v*R[k]['fatigue_factor']**3, 2), round(v*R[k]['fatigue_factor']**5, 2)) for k, v in B_.items()})
sv = lambda k: 7850*(ar(C[k][2])*(C[k][3]+.06-C[k][2]/3)); pr('  steel taken out, kg each (before the plug):', {k: round(sv(k), 1) for k in C}); el = {k: 1063 if k == 'hip' else 1425 if k == 'knee' else 754 for k in ('hip', 'knee', 'yaw')}
for k, w in (('hip', .13), ('knee', .13), ('yaw', .09)): d = 2*C[k][5]; pr(f"  {k} eye, my assumption 2 x pin outside, {w*1e3:.0f} mm wide, bush 1.4 x pin: pin bearing {el[k]*1e3/d/w/1e6:.0f} MPa push, net section {375e5*ar(C[k][0], C[k][1])/((2-1.4)*d*w)/1e6:.0f} MPa pull")
pr('2. LIMITERS'); 
for nm, q, p0 in (('hip 28', 28, (14, 10, 7, 5)), ('knee 44', 44, (14, 10, 7))): pr(f"  {nm} wide open at 216 bar:", {p: round(q*math.sqrt(216/p)) for p in p0}, 'l/min for control starting at', p0)
pr(f"  hip passes 130 only if control starts at {216*(28/130)**2:.1f} bar or more")
d = math.degrees(28/6e4/(2*ar(.19))/.4968*.6) if 0 else .48; q2 = 28*(1.05*d+.28)/d; k = q2/math.sqrt(70); R['hidden hip out'] = k*math.sqrt(216); pr(f"  half-jammed hip outflow cartridge that still passes (0.48 deg good, +5 %, 0.14 deg twice): {q2:.0f} l/min in the test, {k*math.sqrt(216):.0f} at 216 bar; B says 54, package E allows 130")
pr('3. V3 CAPS: maker says +/-10 % at 30-114 l/min; the curve starts to control at about 18-20 bar, B used 14')
for t in (.9, .95, 1., 1.05, 1.1): pr(f"  caps at {t:.2f}: {88*t+28*(.95 if t < 1 else 1.05 if t > 1 else 1):.0f} l/min on slopes, {(88+56)*t+28*(.95 if t < 1 else 1.05 if t > 1 else 1):.0f} on the level")
tb = .565; hipT = tb-.02-.055-.05-.075-.0; n0, n1 = 116*.95, 88*.9+28*.95; press = .27*n0/n1; pr(f"  press-down of 0.27 s at {n0:.0f} l/min becomes {press:.2f} s at {n1:.0f}: next leg after {tb+press-.27:.3f} s at 80 t, 0.57 allowed"); R['ready at -10 %'] = tb+press-.27
def v3(st, Q, p0, wm=116., ring=13., sp0=80.):
    """spool drop with rail 300, two stages in series; each a list of (l/min, state)"""
    f = lambda br, p: sum(q*(0 if m == 0 else math.sqrt(max(p, 0)/p0) if m == 'o' else min(1, math.sqrt(max(p, 0)/p0))) for q, m in br); X = 300-ring; a, b = 0., X
    for _ in range(60):
        d = (a+b)/2; rest = X-d; lo, hi = 0., rest
        for _ in range(50): m = (lo+hi)/2; lo, hi = (m, hi) if f(st[0], m) < f(st[1], rest-m) else (lo, m)
        q = 28*min(1, math.sqrt(rest/14))+min(f(st[0], hi), f(st[1], rest-lo)+1e-6); a, b = (d, b) if Q*math.sqrt(d/sp0) < q else (a, d)
    return d
for p0 in (14., 20.):
    g_ = [(88, 1), (56, 1)]; r = dict(good=v3([g_, [(88, 1)]], 116, p0), stage_open=v3([g_, [(88, 'o')]], 116, p0), stage_shut=v3([g_, [(88, 0)]], 116, p0), both_level_good=v3([g_, g_], 172, p0), one56_open=v3([[(88, 1), (56, 'o')], g_], 172, p0), both56_open=v3([[(88, 1), (56, 'o')]]*2, 172, p0), one56_shut=v3([[(88, 1), (56, 0)], g_], 172, p0)); R[f'v3 {p0:.0f}'] = r; pr(f"  control from {p0:.0f} bar:", {a: round(b) for a, b in r.items()})
hi, lo = [v3([[(88*t, 1), (56, 1)], [(88*t, 1)]], 116*(.95 if t > 1 else 1.05), 20.) for t in (1.1, .9)]; pr(f"  a good stage with caps +/-10 % and spool opening 5 % the other way reads {lo:.0f} to {hi:.0f} bar; B's pass band 52 to 106"); R['v3 good range'] = [lo, hi]
pr('4. YAW AFTER A LOST LEG, 80 t'); As = ar(.16)+ar(.16, .11); arm = .32; 
for V, rr in ((370, 2.27), (370, 1.95)): H_ = .38*V; pr(f"  {V} kN with 0.38 sideways at {rr} m from the yaw axis: {H_*1e3*rr/arm/As/1e5:.0f} bar; relief 304 bar holds {304e5*As*arm/rr/1e3:.0f} kN sideways")
need = 80*9.81*math.sin(math.radians(25)); cap = 304e5*As*arm/2.27/1e3; R['yaw'] = [need, cap]; pr(f"  whole machine on 25 deg pushes {need:.0f} kN along the slope (+0.05 g {need+80*9.81*.05:.0f}); six feet at their relief hold {6*cap:.0f}, four {4*cap:.0f}. One leg over by {.38*370-cap:.0f} kN hands that to five others: {(.38*370-cap)/5:.1f} kN each")
pr('5. SHARED FEED CAP: a second one in series'); base = 1.05*130+14+14+10+5; 
for nm, n_ in (('today', base), ('second 2FRM 6 in series, 14 bar', base+14), ('second at the 6 bar the sheet allows at low flow', base+6)): s = n_/.96; pr(f"  {nm}: {n_:.1f} bar needed; setting {s:.1f} at least, {210/1.04:.1f} at most (+/-4 %, 210 limit) -> {'fits' if s <= 210/1.04 else 'does not fit'}"); R['feed '+nm] = [n_, s]
pr('6. TORQUE'); T = lambda v, p: v*1e-6*p*1e5/2/pi; pr(f"  one A15VLO280 at 350 bar {T(280, 350):.0f} Nm; P1 through drive carries P2 + P3 (36) {T(280, 350)+36:.0f} of 1 915 (lowest copy); input {2*T(280, 350)+36:.0f} of 5 780. Engine at 345 kW {345e3/(1750*pi/30):.0f} Nm; pumps can ask {2*T(280, 350)+36:.0f} Nm, so the power limiter must work"); pr(f"  pump line 425 kg over 1.45 m: about {425*9.81*.65/1e3:.1f} kNm at the flywheel housing unless the rear support carries it")
pr('7. MASSES'); b = yaml.safe_load(open(ROOT/'phase2/B_actuators_power/bom.yaml'))['items']; t = collections.defaultdict(float); [t.__setitem__(i['assembly'], t[i['assembly']]+(i['unit_mass_kg'] or 0)*i['qty']) for i in b]; pr(f"  parts list: leg {t['LG']/8:.0f} kg, power {t['PW']:.0f} + fuel and DEF {470*.84+44:.0f} = {t['PW']+470*.84+44:.0f}"); R['mass'] = [t['LG']/8, t['PW']+470*.84+44]; none = [i['id'] for i in b if i['unit_mass_kg'] is None and i['assembly'] != 'TEST']; pr('  no mass given:', none)
json.dump(R, open(H/'repair4b_own.json', 'w'), indent=1, default=float)
