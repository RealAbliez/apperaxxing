"""Recheck 1 of package B's repair: prefill ring with P3, hip rod 2 on the ring, own stance flow and engine load, speed limits, landing time, knee rod restrictor. Own model, no project module. Writes repair1_own.json"""
import json, io, contextlib, sys; from own_core import *
with contextlib.redirect_stdout(io.StringIO()): import check_gait as G
R = {}; pr = print; PUMP = .280*1700*.95; P3 = 177*1700/1500*.97; EF = .90*.97; W = G.W; cg = G.cg; FEET = {l['id']: np.array(l['foot'], float) for l in M['legs']}; IDS = list(FEET); UPS = M['gait']['uphill_shift_m']
CORN = {'L1': 0, 'L2': 0, 'L3': 1, 'L4': 1, 'R1': 2, 'R2': 2, 'R3': 3, 'R4': 3}
def orp(q, q0): return 320*(np.abs(q)/q0)**2
def preload(Nn, r=1.6):
    """litres to load one landed foot to Nn: oil squeezed in both hip bores plus leg and ground spring 14.8 MN/m"""
    fh, _ = foot_static(r, H0, Nn, 0); e = 1e-5; lev = 2*e/abs(float(Lhip(ik(r, H0+e)[0])-Lhip(ik(r, H0-e)[0]))); return ((2*BO['hip']*.28+.006)*fh/BO['hip']/1.2e9+Nn/14.8e6/lev*2*BO['hip'])*1e3
def case(kind, v, sg=1, tt=.44, lift=.25, n=1600, knee_or=100., yaw_or=None, resist=.15):
    """all legs on one clock. Foot loads: rigid body on equal push-only springs. Drag along the ground shared in proportion to load."""
    lev = kind == 'level'; ph = M['gait_level']['pairs'] if lev else M['gait']['phases']; N = len(ph); ta = (1/v-N*tt)/(N-1)
    if ta < .25: return None
    sh = .32-(0 if lev else sg*UPS); LG_ = {}
    for j, grp in enumerate(ph):
        for i in grp: s = Swing(v, N, tt=tt, shift=sh, lift=lift, tilt=0 if lev else math.radians(5)*sg, xhip=FEET[i][0], slope=0 if lev else math.radians(20)*sg, n=n); LG_[i] = (s, G.analyse(s, rail=13.), j*n//N)
    s = LG_['L1'][0]; dt, Tc = s.dt, s.Tc; ro = lambda i, a: np.roll(a, LG_[i][2]); on = np.array([~ro(i, LG_[i][0].sw) for i in IDS]); X = np.array([FEET[i][0]+ro(i, LG_[i][0].x)-sh for i in IDS]); Y = np.array([[FEET[i][1]]*n for i in IDS])
    off = np.array([cg[0]-sh, cg[1]]) + (np.array([-sg*cg[2]*(math.tan(math.radians(20))+.05), 0]) if not lev else np.array([-cg[2]*.05, 0])); Nf = np.zeros((8, n))
    for t in range(0, n, 10):
        a = on[:, t].copy()
        for _ in range(8):
            S = np.c_[np.ones(8), X[:, t]-off[0], Y[:, t]-off[1]]; K = (S*a[:, None]).T@S; f = S@np.linalg.solve(K, np.array([W, 0, 0]))*a
            if (f >= 0).all(): break
            a &= f > 0
        Nf[:, t:t+10] = f[:, None]
    H = (resist if lev else math.sin(math.radians(25))+.05)*W*Nf/W*(1 if lev or sg > 0 else -1)   # force the ground must give along +x
    Q = np.zeros(n); pm = np.zeros(n); fill = {}; parts = dict(swing=0, rod2=0, yaw=0); kback = 0; kmax = 0
    for k, i in enumerate(IDS):
        s, a, _ = LG_[i]; st = ~s.sw; vh, vk, vy = s.vh, s.vk, s.vy; Nn = np.roll(Nf[k], -LG_[i][2]); Hh = np.roll(H[k], -LG_[i][2]); Hr = Hh*np.sin(s.q); Ht = Hh*np.cos(s.q); e = 1e-6
        J = [[(ik(s.r+e, s.d)[m]-ik(s.r-e, s.d)[m])/2/e, -(ik(s.r, s.d+e)[m]-ik(s.r, s.d-e)[m])/2/e] for m in (0, 1)]; lh, lk = num(Lhip, s.th), num(Lknee, s.kn)
        A = np.array([[lh*J[0][0], lk*J[1][0]], [lh*J[0][1], lk*J[1][1]]]).transpose(2, 0, 1); F = np.linalg.solve(A, -np.stack([Hr, Nn], 1)[:, :, None])[:, :, 0]; q = np.zeros(n); p = np.zeros(n)
        ph_ = np.where(F[:, 0] > 0, F[:, 0]/2/BO['hip'], -F[:, 0]/2/AN['hip'])/1e5+3.6; pump = st & (F[:, 0]*vh > 0); q += np.where(pump, np.abs(vh)*np.where(F[:, 0] > 0, 2*BO['hip'], AN['hip']), 0)*LPM; p = np.maximum(p, np.where(pump, ph_, 0))
        pk = np.where(F[:, 1] > 0, F[:, 1]/BO['knee'], -F[:, 1]/AN['knee'])/1e5; pump = st & (F[:, 1]*vk > 0); bk = np.where(F[:, 1] > 0, orp(vk*AN['knee']*LPM, knee_or)*AN['knee']/BO['knee'], orp(vk*BO['knee']*LPM, 250.)*BO['knee']/AN['knee'])
        q += np.where(pump, np.abs(vk)*np.where(F[:, 1] > 0, BO['knee'], AN['knee']), 0)*LPM; p = np.maximum(p, np.where(pump, pk+bk, 0)); rodout = st & (vk > 0); kmax = max(kmax, float((np.abs(vk)*AN['knee']*LPM)[rodout].max(initial=0))); kback = max(kback, float(orp(kmax, knee_or)))
        Fy = np.abs(Ht)*(s.r+COX)/ARM; push = (Ht*1. >= 0) if sg > 0 or lev else np.zeros(n, bool); ay, by = BO['yaw'], AN['yaw']; bo = 0 if yaw_or is None else orp(np.abs(vy)*ay*LPM, yaw_or)*ay+orp(np.abs(vy)*by*LPM, yaw_or)*by; preg = Fy/(ay-by)/1e5+bo/(ay-by); reg = preg < (280 if lev else 200)
        if lev or sg > 0: q += np.where(st, np.abs(vy)*np.where(reg, ay-by, ay+by), 0)*LPM; p = np.maximum(p, np.where(st, np.where(reg, preg, Fy/(ay+by)/1e5+bo/(ay+by)), 0))
        yb = np.where(st, np.abs(vy)*ay*LPM, 0) if not (lev or sg > 0) else 0*vy          # braking downhill: the opening yaw bore fills from the ring
        r2 = np.where(st, -vh*AN['hip']*LPM, 0); sw_ = np.where(s.sw, (vh*(2*BO['hip']-AN['hip'])+vk*BO['knee'])*LPM, 0); fill[i] = np.roll(sw_+r2+yb, LG_[i][2]); [parts.__setitem__(a_, parts[a_]+float(b_.mean())) for a_, b_ in (('swing', sw_), ('rod2', r2), ('yaw', yb))]
        Q += np.roll(q, LG_[i][2]); pm = np.maximum(pm, np.roll(p, LG_[i][2]))
    qd = sum(ro(i, a['drive']) for i, (s, a, _) in LG_.items()); pre = preload(W/(6 if lev else 7))*8/Tc*60
    return dict(Tc=Tc, ta=ta, dt=dt, fill=fill, parts=parts, qs=float(Q.mean()), pst=float(pm.max()), pre=pre, qd=qd, need=max(a['need'] for _, a, _ in LG_.values()), spare=min(a['spare'] for _, a, _ in LG_.values()), kmax=kmax, kback=kback, Nmax=float(Nf.max()/1e3), Nf=Nf, legs=LG_)
def ring(c, p3=P3, lag=0., rv=13.5, slope=1.5, ringd=.076, pr1=12., cyc=6, sub=6, rvn=4, mixed=False):
    """corner pressures, bar(g): 50 l at 9 bar precharge each; relief opens at rv and rises slope bar per 300 l/min (own reading of curve 3, RE 25802 p. 9), first-order lag s; ring pipes with inertia and friction"""
    n = len(c['qd']); Qc = np.zeros((4, n)); [Qc.__setitem__(CORN[i], Qc[CORN[i]]+f) for i, f in c['fill'].items()]
    if mixed: Qc[:] = Qc.mean(0)
    V = np.full(4, 50*(10/(rv+1))**(1/1.3)); q = np.zeros(4); r = np.zeros(4); Ar = math.pi/4*ringd**2; ed = ((0, 1, 6.3), (2, 3, 6.3), (0, 2, 3.), (1, 3, 3.)); h = c['dt']/sub; lo, hi, sp, mk, rmax = 99, 0, 0, 0, 0
    for cy in range(cyc):
        for t in range(n):
            for _ in range(sub):
                p = 10*(50/V)**1.3-1; m = 250*min(1, max(0, pr1-min(p[1], p[3]))); net = np.array([0, (p3+m)/2, 0, (p3+m)/2])
                for j, (a, b, L) in enumerate(ed): u = q[j]/LPM/Ar; q[j] += h*((p[a]-p[b])*1e5-(.03*L/ringd+.6)*435*u*abs(u))*Ar/870/L*LPM; net[a] -= q[j]; net[b] += q[j]
                tg = np.maximum(0, (p-rv)/slope*300)*(rvn/4); r = tg if lag == 0 else r+(tg-r)*h/lag; V = np.maximum(V-(net-Qc[:, t]-r)*h/60, .5)
                if cy == cyc-1: lo = min(lo, p.min()); hi = max(hi, p.max()); sp += r.sum(); mk += m; rmax = max(rmax, r.max())
    k = n*sub; return dict(lo=float(lo), hi=float(hi), spill=float(sp/k), makeup=float(mk/k), rmax=float(rmax), mean=float(Qc.sum(0).mean()), peak=float(Qc.sum(0).max()))
def rail(q, dt, qp, V0=64., p0=140., pmax=205.): return G.rail(q, dt, qp, V0, p0, pmax)
def engine(c, g_): q2 = 1.05*c['qd'].mean()+g_['makeup']; php = max(c['pst']+30, 150); return ((1.05*c['qd'].mean()*max(c['need']+20, 196)+g_['makeup']*205+1.05*(c['qs']+c['pre'])*php+600)/600/EF + P3*14.5/600/.70/.97 + 35, q2, php)
def line(nm, c, g_):
    e, q2, php = engine(c, g_); lo = rail(c['qd'], c['dt'], q2); pr(f"  {nm}: ring needs {g_['mean']:.0f} mean ({', '.join(k+' '+format(v, '.0f') for k, v in c['parts'].items())}), {g_['peak']:.0f} peak l/min; corners {g_['lo']:.1f}-{g_['hi']:.1f} bar, one RV6 up to {g_['rmax']:.0f} l/min, spill {g_['spill']:.0f}, PR1 {g_['makeup']:.0f} | P2 {q2:.0f} of {PUMP:.0f} | swing needs {c['need']:.0f}, holds {lo:.0f} bar, lowering spare {c['spare']:.0f} | stance {c['qs']:.0f}+{c['pre']:.0f} l/min at {php:.0f} bar | engine {e:.0f} kW | knee rod out {c['kmax']:.0f} l/min = {c['kback']:.0f} bar over its restrictor"); return dict(engine=e, q2=q2, php=php, rail=lo, **{k: g_[k] for k in g_}, parts=c['parts'], need=c['need'], spare=c['spare'], qs=c['qs'], kmax=c['kmax'], kback=c['kback'])
if __name__ == '__main__':
    pr(f"P2 {PUMP:.0f} l/min, P3 {P3:.0f} l/min\n1. REPAIRED CIRCUIT"); CS = {}
    for nm, k, v, sg, tt in (('level 0.25', 'level', .25, 1, .44), ('up 0.10', 's', .10, 1, .46), ('down 0.10', 's', .10, -1, .46)): c = CS[nm] = case(k, v, sg, tt); R[nm] = line(nm, c, ring(c))
    pr('2. RING VARIANTS, level 0.25'); c = CS['level 0.25']
    for nm, kw in (('relief answers with a 50 ms lag', dict(lag=.05)), ('one corner relief share lost (3 of 4)', dict(rvn=3)), ('set 5 % high', dict(rv=14.2)), ('set 5 % high and 50 ms lag', dict(rv=14.2, lag=.05)), ('P3 stopped', dict(p3=0.))): g_ = ring(c, **kw); R['ring '+nm] = g_; pr(f"  {nm}: {g_['lo']:.1f}-{g_['hi']:.1f} bar, RV6 up to {g_['rmax']:.0f} l/min, PR1 {g_['makeup']:.0f}")
    pr('3. SPEED LIMITS: P2, engine 299 kW, swing rail, lowering, ring above 9 bar'); 
    def good(k, v, sg, tt):
        c = case(k, v, sg, tt, n=1000)
        if c is None: return False, 'time'
        g_ = ring(c, sub=4, cyc=4); e, q2, php = engine(c, g_)
        for t, b in ((q2 > PUMP, 'P2'), (e > 299.25, 'engine'), (c['need'] > rail(c['qd'], c['dt'], q2), 'rail'), (c['spare'] < 0, 'lowering'), (g_['lo'] < 9, 'ring'), (1.05*(c['qs']+c['pre']) > PUMP, 'P1')):
            if t: return False, b
        return True, ''
    def vmax(k, sg, tt):
        a, b = (.15, .32) if k == 'level' else (.05, .16); w = ''
        while b-a > .0015:
            m = (a+b)/2; o, x = good(k, m, sg, tt)
            if o: a = m
            else: b, w = m, x
        return a, w
    for nm, k, sg, tts in (('level', 'level', 1, (.44, .50, .528)), ('up', 's', 1, (.44, .46, .552)), ('down', 's', -1, (.44, .46, .552))):
        for tt in tts: a, w = vmax(k, sg, tt); R[f'vmax {nm} {tt}'] = [a, w]; pr(f"  {nm}, transfer {tt} s: {a:.3f} m/s, stopped by {w}")
    c2 = case('level', .25, 1, .44, yaw_or=150.); g2 = ring(c2); pr(f"4. YAW RESTRICTORS of 150 l/min kept, level 0.25: engine {engine(c2, g2)[0]:.0f} kW instead of {R['level 0.25']['engine']:.0f}"); R['yaw_or'] = engine(c2, g2)[0]
    pr('5. HOW FAR A SOUND LEG MOVES AS ITS LOAD CHANGES IN STANCE: hip bore oil only, against the 3 mm motion trip')
    for nm, c in CS.items():
        w = []
        for k, i in enumerate(IDS):
            s, _, sh_ = c['legs'][i]; N = np.roll(c['Nf'][k], -sh_)[~s.sw]; rr, dd, L = s.r[~s.sw], s.d[~s.sw], s.Lh[~s.sw]; e = 1e-5; lv = 2*e/np.abs(Lhip(ik(rr, dd+e)[0])-Lhip(ik(rr, dd-e)[0])); j0 = len(N)//20
            z = N*lv*(2*BO['hip']*(L-1.143)+.0044)/1.2e9/(2*BO['hip'])**2*lv*1e3; w.append((float(np.ptp(z[j0:-j0])), i, float(N[j0:-j0].min()/1e3), float(N[j0:-j0].max()/1e3)))
        m = max(w); pr(f"  {nm}: up to {m[0]:.1f} mm ({m[1]}, {m[2]:.0f}-{m[3]:.0f} kN), least-moving leg {min(w)[0]:.1f} mm"); R['compliance '+nm] = m[0]
    json.dump(R, open(pathlib.Path(__file__).with_name('repair1_own.json'), 'w'), indent=1, default=float)
