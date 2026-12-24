"""Recheck 1, second part: rods shut in the landing test, sink and slide after a gait computer fault, lost leg at the new design loads, new knee cylinder. Uses package E's pose list as data. Writes repair1b_own.json"""
import json, io, contextlib; from own_core import *
with contextlib.redirect_stdout(io.StringIO()): import check_cyl_loss as CL
R = {}; pr = print; PO = np.concatenate([np.array(v) for v in json.load(open(ROOT/'phase2/B_actuators_power/poses_E.json'))['poses'].values()]); r_, d_, N_ = PO[:, 0], np.clip(PO[:, 1], .77, 2.63), PO[:, 2]*1e3; LV = lambda r, d: 2e-5/np.abs(Lhip(ik(r, d+1e-5)[0])-Lhip(ik(r, d-1e-5)[0]))
pr('1. KNEE AND HIP CYLINDER WITH THE ADOPTED PIN (params %s)' % P['meta']['revision'])
for k, L in (('hip', Lhip), ('knee', Lknee)):
    j = 0 if k == 'hip' else 1; v = []
    for a in (-.05, .05):
        for b in (-.15, .15): v.append(L(ik(r_+a, np.clip(PO[:, 1]+b, .77, 2.63))[j]))
    v.append(L(ik(r_, np.clip(PO[:, 1]-.25, .77, 2.63))[j])); lo, hi = np.min(v), np.max(v); st = LK[k]['stroke_m']; pr(f"  {k}: {lo:.3f}-{hi:.3f} = {hi-lo:.3f} of {st}: {(st-hi+lo)*500:.0f} mm spare at each end if centred; dead length {lo-(st-hi+lo)/2-st:.3f} m"); R['stroke '+k] = [float(lo), float(hi), float((st-hi+lo)*500)]
pr('2. LANDING TEST AS TABLED: rods shut (stage B off), bores pumped')
for nm, N, r, sink in (('level 94 kN, hard ground', 94e3*1.1, 1.6, 0), ('slope 118 kN, hard ground', 118e3*1.1, 1.6, 0), ('ground gives 10 mm', 94e3*1.1, 1.6, .01), ('ground gives 20 mm', 94e3*1.1, 1.6, .02), ('ground gives 50 mm (package E allows it)', 94e3*1.1, 1.6, .05)):
    lv = float(LV(r, H0)); dL = (N/14.8e6+sink)/lv; free = LK['hip']['stroke_m']/2; p1 = 1.2e9*dL*AN['hip']/(AN['hip']*free+.0008)/1e5; fh, _ = foot_static(r, H0, N, 0); pb = fh/BO['hip']/1e5; pp = min(p1, 341); need = pb+pp*AN['hip']/2/BO['hip']+3.6; ex = max(0, dL-341e5*(AN['hip']*free+.0008)/1.2e9/AN['hip'])*AN['hip']; t = ex/(19/6e4)
    pr(f"  {nm}: hip lengthens {dL*1e3:.1f} mm, shut hip rod 1 goes to {pp:.0f} bar{' (relief)' if p1 > 341 else ''}, bores need {need:.0f} instead of {pb+3.6:.0f} bar; {t:.2f} s to pass the rest through the 1.5 mm orifice"); R['landing '+nm] = [dL, pp, need, t]
pr('3. SINK, EVERY SPOOL OPENED BY THE GAIT COMPUTER')
def rate(prs, kro=100.):
    w = np.zeros(len(r_))
    for sh in np.linspace(-.36, .36, 7):
        e = 1e-6; J = [[(ik(r_+e, d_)[m]-ik(r_-e, d_)[m])/2/e, -(ik(r_, d_+e)[m]-ik(r_, d_-e)[m])/2/e] for m in (0, 1)]; th, kn = ik(r_, d_); lh, lk = num(Lhip, th), num(Lknee, kn); A = np.array([[lh*J[0][0], lk*J[1][0]], [lh*J[0][1], lk*J[1][1]]]).transpose(2, 0, 1); F = np.linalg.solve(A, -np.stack([sh*N_, N_], 1)[:, :, None])[:, :, 0]
        ph = np.maximum((F[:, 0]+prs*AN['hip'])/2/BO['hip'], 0); vh = np.where(F[:, 0] > 0, 100/6e4*np.sqrt(ph/320e5)/2/BO['hip'], 0)      # rods fed at prs: bore pressure rises
        fk = F[:, 1]; pb = (np.maximum(fk, 0)+prs*AN['knee'])/BO['knee']; pr_ = (np.maximum(-fk, 0)+prs*BO['knee'])/AN['knee']; vk = np.where(fk > 0, 250/6e4*np.sqrt(pb/320e5)/BO['knee'], kro/6e4*np.sqrt(np.minimum(pr_, 341e5 if prs else 1e9)/320e5)/AN['knee'])
        w = np.maximum(w, (np.maximum(F[:, 0], 0)*vh+np.abs(fk)*vk)/N_)
    return w
for nm, p in (('to tank (B)', 0.), ('rod or bore that drives the leg down also joined to the 216 bar stance rail', 216e5), ('same, 300 bar', 300e5)):
    w = rate(p); s_ = 3+w*84; pr(f"  {nm}: {w.max()*1e3:.0f} mm/s worst, {np.percentile(w, 95)*1e3:.0f} in 95 %; 3 mm trip + 84 ms: {s_.max():.0f} mm" if False else f"  {nm}: {w.max()*1e3:.0f} mm/s worst, {np.percentile(w, 95)*1e3:.0f} in 95 %; 3 mm trip then 84 ms: {3+w.max()*84:.0f} / {3+np.percentile(w, 95)*84:.0f} mm; with 20 % slower chain {3+w.max()*101:.0f}"); R['sink '+nm] = [float(w.max()), 3+float(w.max()*84), 3+float(w.max()*101)]
w = rate(0., 1e4*1.); pr('4. SLIDE ON 25 DEG, ALL YAW OPEN: frictionless body on six yaw springs')
ky = 1.2e9*AN['yaw']**2/(AN['yaw']*.21+.0012)*ARM**2/YN**2*6; m = W_ = CL.W; gs = g*math.sin(math.radians(25))
for nm, dly in (('B chain 84 ms', .084), ('chain 20 % slower', .101)):
    t = .04/gs+dly; v = gs*t; x = gs*t*t/2; om = math.sqrt(ky/m); x0 = gs/om**2; am = math.hypot(x0, v/om); pk = ky*(x0+am)/m/g; pr(f"  {nm}: slides {x*1e3:.0f} mm at {v:.2f} m/s, then sways to {(x+x0+am)*1e3:.0f} mm (undamped); peak force {pk:.2f} x weight = friction {pk/math.cos(math.radians(25)):.2f}"); R['slide '+nm] = [x, x+x0+am, pk/math.cos(math.radians(25))]
pr('5. LEG LOST, 463 kN PEAK, my model scaled, eight lean directions of R2 up / R1 lost')
for nm, bk, ps in (('hip, 0.724 bar/kN (280 bar rule)', .724, .95), ('hip, same, shuts at 88 %', .724, .88), ('knee, 0.784 bar/kN', 247/315.4, .95), ('knee, same, shuts at 88 %', 247/315.4, .88), ('hip, worst reach barred by the rule', 265/315.4+3.6/463, .95)):
    o = []
    for az in range(0, 360, 45):
        b = CL.sim('R2', 'R1', math.radians(az), T=2, dt=5e-4)
        if not b or b['fell'] or b['pk'] < 300: continue
        x = CL.sim('R2', 'R1', math.radians(az), bpk=bk, p_open=332., p_shut=ps, scale=463/b['pk'], T=5, dt=5e-4); o.append((x['sink'], x['pp'], x['ton'], az))
    m_ = max(o); pr(f"  {nm}: peak {max(i[1] for i in o):.0f} bar, worst sink {m_[0]:.1f} mm at {m_[3]} deg, open {m_[2]:.2f} s -> {'DOES NOT HOLD' if m_[2] > 3 else 'holds'}"); R['loss '+nm] = [float(i) for i in m_]
json.dump(R, open(pathlib.Path(__file__).with_name('repair1b_own.json'), 'w'), indent=1, default=float)
