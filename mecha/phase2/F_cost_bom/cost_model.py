"""Package F: base estimate, Monte Carlo, schedule, cash flow, gates, upgrades, sensitivities and self-checks.
Needs bom_results.json (run build_bom.py first). All inputs in cost_inputs.yaml. Writes cost_results.json and Budget.xlsx. About 30 s. GBP excl. VAT."""
import ast, copy, json, pathlib, re, yaml, numpy as np
from scipy.stats import norm
H = pathlib.Path(__file__).resolve().parent; P2 = H.parent
I0 = yaml.safe_load(open(H/'cost_inputs.yaml')); B = json.load(open(H/'bom_results.json')); W2M = 12/52.18; REF = I0['reference_gbp']
# ---------------------------------------------------------------- package E staffing and package C trial cost, read from their files
src = (P2/'E_controls_sensors/calc_safety.py').read_text(); m = re.search(r'^P=(\[\(.*?\)\])$', src, re.M)
E_LIST = ast.literal_eval(m.group(1)); E_PY = sum(x for _, x in E_LIST); CH = []
for n, x in E_LIST:
    k = next((k for k in I0['controls_challenge'] if n.startswith(k)), None); v = I0['controls_challenge'][k] if k else [x, 'no F view, E value kept']; CH.append((n, x, v[0], v[1]))
F_PY = sum(c[2] for c in CH)
t = (P2/'C_mining_tool/trial_spec.md').read_text(); q = re.search(r'\*\*Total\*\*\s*\|\s*\*\*([\d ]+)-([\d ]+)\*\*', t); C_LO, C_HI = (int(x.replace(' ', ''))/1e3 for x in q.groups())
# ---------------------------------------------------------------- staff rates
def rates(I):
    r = I['staff_rate']; s = r['salary']; ni = r['employer_ni']['rate']*(s-r['employer_ni']['threshold']); own = s+ni+s*(r['pension']+r['levy_insurance_benefits']+r['overhead_on_salary'])
    return own, (1-r['contractor_share'])*own+r['contractor_share']*r['contractor']
N, SEED = I0['montecarlo']['runs'], I0['montecarlo']['seed']
def tri(u, a, m, b):
    if b <= a: return np.full_like(u, m)
    f = (m-a)/(b-a); return np.where(u < f, a+np.sqrt(np.maximum(u*(b-a)*(m-a), 0)), b-np.sqrt(np.maximum((1-u)*(b-a)*(b-m), 0)))
class Draw:                                             # one fixed random stream per named item, so options are compared on the same runs
    def __init__(s, I, n):
        s.n = n; s.f = np.random.default_rng(SEED).standard_normal(n); s.rho, s.re = I['montecarlo']['rho'], I['montecarlo']['rho_events']
    def z(s, name): return np.random.default_rng([SEED, *name.encode()]).standard_normal(s.n)
    def u(s, name, rho=None): r = s.rho if rho is None else rho; return norm.cdf(np.sqrt(r)*s.f+np.sqrt(1-r)*s.z(name))
    def t(s, name, v): return tri(s.u(name), *v)
    def ev(s, name, p): return s.u('event '+name, s.re) > 1-p
class ML(Draw):                                         # most likely values, no events
    def __init__(s, I): s.n = 1; s.f = np.zeros(1)
    def u(s, name, rho=None): return np.array([.5])
    def z(s, name): return np.zeros(1)
    def t(s, name, v): return np.array([float(v[1])])
    def ev(s, name, p): return np.array([False])
def schedule(I, D, extra):
    T = I['tasks']; d, ES, EF = {}, {}, {}
    lf = D.t('lead factor', I['lead_factor'])
    for k, v in T.items():
        x = D.t('task '+k, v['d'])
        if 'lead' in v: x = x+B['lead_weeks'][v['lead']]*W2M*lf
        d[k] = x+extra.get(k, 0); ES[k] = np.max([EF[p] for p in v['after']], axis=0) if v['after'] else np.zeros(D.n); EF[k] = ES[k]+d[k]
    end = np.max(list(EF.values()), axis=0); LF = {k: end.copy() for k in T}
    for k in reversed(list(T)):
        for p in T[k]['after']: LF[p] = np.minimum(LF[p], LF[k]-d[k])
    return d, ES, EF, end, {k: LF[k]-EF[k] for k in T}
BUY = [.30, .60, .10]
def index(I, kind): 
    y = sorted(I['inflation'][kind]); yr = [min(y)]+[a+1 for a in y]; v = np.cumprod([1]+[1+I['inflation'][kind][a]/100 for a in y]); return yr, v
def run(I, D, detail=False):
    BL, YR = {}, {}; ex, evk, standing = {}, {}, 0
    for k, r in I['risks'].items():
        on = D.ev(k, r['p']); evk[k] = on*D.t('cost '+k, r['k'])*1e3; ex[r['at']] = ex.get(r['at'], 0)+on*D.t('delay '+k, r['delay'])
    d, ES, EF, end, fl = schedule(I, D, ex); d0, ES0, EF0, end0, _ = schedule(I, D, {})
    own, eng = rates(I); rf = D.t('rate', I['staff_rate']['rate_factor']); eng, tech = eng*rf, I['staff_rate']['technician']*rf
    out = {}                                            # name -> (group, cost, start, end, profile, labour share)
    span = lambda w: (ES[w[0]], np.maximum(EF[w[1]], ES[w[0]]))
    for k, s in I['staff_effort'].items():
        v = [F_PY*s['low'], F_PY, F_PY*s['high']] if isinstance(s['py'], str) else s['py']; v = [a*s.get('x', 1) for a in v]; out[k] = ('Engineering', D.t('py '+k, v)*eng, *span(s['window']), 'even', 1)
        BL[k] = out[k][1]/eng
    for k, s in I['staff_level'].items():
        a, b = span(s['window']); f = D.t('fte '+k, s['fte']); out[k] = ('Engineering', f*(b-a)/12*(tech if s['rate'] == 'technician' else eng), a, b, 'even', 1); BL[k] = f*(b-a)/12
    slip = np.maximum(end-end0, 0); f = D.t('standing', I['standing_team_fte']); py_slip = f*slip/12
    bf = D.t('bom', I['bom_total_factor'])
    for k, s in I['lines'].items():
        a, b = span(s['window']); lab = 0; x = s.get('x', 1)
        if 'from_bom' in s: c = sum(B['cost_by_scope'].get(z, 0) for z in s['from_bom'])*bf
        elif 'hours' in s: c = D.t(k, s['hours'])*I['workshop_rates_gbp_per_h']['fitter']; lab = 1
        elif 'pct_of_machine' in s: c = D.t(k, s['pct_of_machine'])*B['cost_by_scope']['machine']*bf
        elif 'legs' in s: c = D.t(k, s['legs'])*B['one_leg_cost']
        elif 'per_month' in s: c = D.t(k, s['per_month'])*1e3*(b-a)
        elif isinstance(s['k'], str): c = D.t(k, [C_LO, (C_LO+C_HI)/2, C_HI*s['high_factor']])*1e3
        else: c = D.t(k, s['k'])*1e3
        out[k] = (s['group'], c*x, a, b, s.get('profile', 'even'), lab)
    for k in evk: a = I['risks'][k]['at']; out['risk '+k] = ('Risk events', evk[k], EF[a]-ex[a], EF[a], 'even', 0.5)
    out['slip team'] = ('Risk events', py_slip*eng, end0, end, 'even', 1); BL['slip team'] = py_slip
    yl, vl = index(I, 'earnings'); yc, vc = index(I, 'cpi'); err = D.z('inflation')*I['inflation']['sd_points_per_year']/100
    real, nom = 0, 0
    for k, (g, c, a, b, p, l) in out.items():
        mid = np.maximum(a+(.7*(b-a)) if p == 'buy' else (a+b)/2, 0); y = I['start']+mid/12; f = (l*np.interp(y, yl, vl)+(1-l)*np.interp(y, yc, vc))/np.interp(2027, yc, vc)*(1+err*(y-2027))
        real = real+c; nom = nom+c*f; YR[k] = c*f
    r = dict(real=real, nom=nom, end=end, end0=end0, float=fl, py=sum(BL.values()), EF=EF, ES=ES)
    if detail: r.update(out=out, nomlines=YR, BL=BL, evk=evk, eng=eng, own=own, d=d)
    return r
def option(I, ops):
    I = copy.deepcopy(I)
    for w, path, f in ops:
        a, b = path.split('.'); o = I[a][b]
        if w == 'scale_delay': o['delay'] = [x*f for x in o['delay']]; continue
        if a == 'tasks': o['d'] = [x*f for x in o['d']]
        elif a == 'risks': o['p'] *= f
        elif a == 'staff_level': o['fte'] = [x*f for x in o['fte']]
        else: o['x'] = o.get('x', 1)*f
    return I
def stat(r): n = r['nom']; return dict(P10=np.percentile(n, 10), P50=np.percentile(n, 50), P80=np.percentile(n, 80), P90=np.percentile(n, 90), mean=n.mean(), p_in=float((n <= REF).mean()), P50_real=np.percentile(r['real'], 50), P80_real=np.percentile(r['real'], 80), p_in_real=float((r['real'] <= REF).mean()), T50=np.percentile(r['end'], 50), T80=np.percentile(r['end'], 80), py50=np.percentile(r['py'], 50))
def spent_at(r, g):                                    # money of the day spent by the end of a gate, every run
    t = r['EF'][g]; return sum(r['nomlines'][k]*np.clip((t-a)/np.maximum(b-a, 1e-6), 0, 1) for k, (_, c, a, b, p, l) in r['out'].items())
M = 1e6; r2 = lambda x: float(np.round(x, 3)); R = {}
if __name__ == '__main__':
    base = run(I0, ML(I0), True); mc = run(I0, Draw(I0, N), True); s = stat(mc); o = base['out']
    own, eng = rates(I0); print(f'staff rate: own {own:,.0f}, blended {eng:,.0f} GBP a person-year')
    print('controls effort, E and F:', *[f'  {a[:50]:52s}{b:5.1f}{c:6.1f}  {d}' for a, b, c, d in CH], f'  total {E_PY} -> {F_PY}', sep='\n')
    lines = {k: dict(name=(I0['staff_effort'].get(k) or I0['staff_level'].get(k) or I0['lines'].get(k) or {'name': k})['name'], group=v[0], real=float(v[1][0]), nominal=float(base['nomlines'][k][0]), start=float(v[2][0]), end=float(v[3][0]), py=float(base['BL'][k][0]) if k in base['BL'] else None, mc_mean_real=float(np.mean(mc['out'][k][1]))) for k, v in o.items() if v[0] != 'Risk events'}
    grp = {}; [grp.__setitem__(v['group'], grp.get(v['group'], 0)+v['real']) for v in lines.values()]
    b_real, b_nom = float(base['real'][0]), float(base['nom'][0])
    print('\nBASE', f'real {b_real/M:.2f}  money of the day {b_nom/M:.2f}  duration {base["end"][0]:.1f} months  person-years {base["py"][0]:.0f}'); print({k: round(v/M, 2) for k, v in grp.items()})
    for k, v in lines.items(): print(f"  {k:15s} {v['name'][:70]:72s}{v['real']/1e3:9.0f} k  {v['start']:5.1f}-{v['end']:5.1f}  {'' if v['py'] is None else round(v['py'], 1)}")
    print('\nMONTE CARLO', {k: round(float(v)/M, 2) if v > 1000 else round(float(v), 3) for k, v in s.items()}); print('  standard error of P(in)', round((s['p_in']*(1-s['p_in'])/N)**.5, 4))
    half = [float(np.percentile(mc['nom'][i::2], 80)/M) for i in (0, 1)]; print('  P80 from each half of the runs', np.round(half, 2))
    crit = {k: float((v < .01).mean()) for k, v in mc['float'].items()}; cp = [k for k, v in base['float'].items() if v[0] < .01]; print('critical path', cp); print('criticality', {k: round(v, 2) for k, v in crit.items()})
    # ---- correlation
    rho = {}
    for x in (0, .3, .6): J = copy.deepcopy(I0); J['montecarlo'].update(rho=x, rho_events=x/2); q = stat(run(J, Draw(J, N))); rho[x] = tuple(float(v) for v in (q['P50']/M, q['P80']/M, q['p_in']))
    print('correlation', rho)
    # ---- risks: cost of each event with its delay, by removing it on the same runs
    rk = []
    for k, v in I0['risks'].items():
        q = run(option(I0, [['scale', 'risks.'+k, 0]]), Draw(I0, N)); dn = mc['nom']-q['nom']; on = mc['evk'][k] > 0
        rk.append(dict(key=k, name=v['name'], p=v['p'], mean=float(dn.mean()/M), if_happens=float(dn[on].mean()/M), delay_if=float((mc['end']-q['end'])[on].mean()), dP80=float((s['P80']-np.percentile(q['nom'], 80))/M)))
    rk.sort(key=lambda a: -a['mean']); print('\nRISKS'); [print(f"  {a['name'][:62]:64s} p {a['p']:.2f} mean {a['mean']:.2f} if it happens {a['if_happens']:.2f} M, {a['delay_if']:.1f} months") for a in rk]
    # ---- +/-20 % on drivers
    drv = {'Staff rate': ['staff'], 'Engineering effort without controls': ['eff'], 'Controls and software effort': ['ctl'], 'All task durations': ['dur'], 'Machine, assembly, tooling, spares': ['hw'], 'Rigs, trials and safety purchases': ['rig'], 'Facilities and overheads': ['fac']}; sens = {}
    for n, (w,) in drv.items():
        row = []
        for x in (.8, 1.2):
            J = copy.deepcopy(I0); 
            if w == 'staff': J['staff_rate']['rate_factor'] = [a*x for a in J['staff_rate']['rate_factor']]
            if w == 'eff': [v.__setitem__('x', x) for k, v in J['staff_effort'].items() if k != 'controls']; [v.__setitem__('fte', [a*x for a in v['fte']]) for v in J['staff_level'].values()]
            if w == 'ctl': J['staff_effort']['controls']['x'] = x
            if w == 'dur': [v.__setitem__('d', [a*x for a in v['d']]) for v in J['tasks'].values()]; J['lead_factor'] = [a*x for a in J['lead_factor']]
            G = dict(hw=['Prototype'], rig=['Rigs and early trials', 'Trials', 'Safety and approval'], fac=['Facilities and overheads']).get(w, [])
            for v in J['lines'].values():
                if v['group'] in G: v['x'] = x
            q = stat(run(J, Draw(J, N))); row += [float(q['P50']/M), float(q['P80']/M), q['p_in']]
        sens[n] = row
    sens = dict(sorted(sens.items(), key=lambda a: a[1][1]-a[1][4])); print('\n+/-20 %: P50, P80, P(in) at 0.8 | at 1.2'); [print(f'  {k:40s}', np.round(v, 3)) for k, v in sens.items()]
    # ---- upgrades: extra cost, cost avoided through lower risk, effect on time, benefit points
    up = {}
    def tryout(ids):
        J = option(I0, [z for k in ids for z in I0['upgrades'][k]['ops']])
        for k in ids: v = I0['upgrades'][k]; J['lines']['up_'+k] = dict(name=v['name'], k=v['k'], window=v['window'], group='Upgrades')
        q, b = run(J, Draw(J, N), True), run(J, ML(J), True); g = sum(q['nomlines']['up_'+k] for k in ids); gb = sum(float(b['nomlines']['up_'+k][0]) for k in ids); t = stat(q); dn = q['nom']-mc['nom']
        return dict(gross=gb/M, low=sum(I0['upgrades'][k]['k'][0] for k in ids)/1e3, high=sum(I0['upgrades'][k]['k'][2] for k in ids)/1e3, avoided=float((g-dn).mean()/M), net_mean=float(dn.mean()/M), P50=float(t['P50']/M), P80=float(t['P80']/M), p_in=t['p_in'], months=float(t['T50']-s['T50']), base_months=float(b['end'][0]-base['end'][0]))
    for k, v in I0['upgrades'].items():
        z = tryout([k]); risk = min(5, max(0, z['avoided']/0.2)); pts = v['safety']+v['quality']+risk
        up[k] = dict(name=v['name'], improves=v['improves'], mass=v['mass'], basis=v['basis'], safety=v['safety'], quality=v['quality'], risk_points=risk, points=pts, per_million=pts/z['gross'], **z)
    up = dict(sorted(up.items(), key=lambda a: -a[1]['per_million'])); print('\nUPGRADES, ranked by benefit points per GBP M')
    [print(f"  {k:4s}{v['name'][:74]:76s} {v['low']:.2f}-{v['high']:.2f} likely {v['gross']:.2f} | avoided {v['avoided']:.2f} net {v['net_mean']:+.2f} | points {v['safety']}+{v['quality']}+{v['risk_points']:.1f} per M {v['per_million']:.1f} | months {v['months']:+.1f} | P80 {v['P80']:.1f}") for k, v in up.items()]
    packs = {k: dict(name=v['name'], of=v['of'], **tryout(v['of'])) for k, v in I0['packages'].items()}
    [print(f"  {k} {v['name']:62s} likely {v['gross']:.1f} avoided {v['avoided']:.1f} net {v['net_mean']:+.1f} P50 {v['P50']:.1f} P80 {v['P80']:.1f} P(in 50) {v['p_in']:.2f} months {v['months']:+.1f}") for k, v in packs.items()]
    J = option(I0, [['scale', 'lines.rework', 1e-9]]); ov = stat(run(J, Draw(J, N), True)); overlap = dict(P50=float(ov['P50']/M), P80=float(ov['P80']/M)); print('without the rework line', overlap)
    needs = {x: float((mc['nom'] <= x*M).mean()) for x in (50, 55, 60, 65, 70, 75, 80, 85, 90)}; print('chance of finishing within, GBP M', {k: round(v, 2) for k, v in needs.items()})
    # ---- cash flow by quarter, base in money of the day; contingency up to P50 and P80 spread with the spend after Gate 1
    TT = float(base['end'][0]); nq = int(np.ceil(TT/3-1e-9))+1; cash = {}; 
    for k, v in lines.items():
        a, b, c = v['start'], max(v['end'], v['start']+1e-6), v['nominal']; e = np.arange(nq+1)*3.0
        if o[k][4] == 'buy': w = np.zeros(nq); [w.__setitem__(int(min(t//3, nq-1)), w[int(min(t//3, nq-1))]+f) for t, f in zip((a+.5, b, b+2), BUY)]
        else: w = np.clip(np.minimum(e[1:], b)-np.maximum(e[:-1], a), 0, None)/(b-a)
        cash.setdefault(v['group'], np.zeros(nq)); cash[v['group']] += w*c
    tot = sum(cash.values()); cum = np.cumsum(tot); cash_ok = abs(tot.sum()-b_nom) < 1
    qn = [f"{2027+(1+i)//4} Q{(1+i)%4+1}" for i in range(nq)]
    after1 = np.clip(np.arange(1, nq+1)*3-float(base['EF']['G1'][0]), 0, 3)/3*tot; k80 = (s['P80']-b_nom)/after1.sum(); k50 = (s['P50']-b_nom)/after1.sum(); c80 = tot+k80*after1; c50 = tot+k50*after1
    # ---- commitment at each gate: spent, plus orders placed at the gate, plus cost of stopping there
    gates = []; burn = float(base['eng'][0])/12
    for k, v in I0['tasks'].items():
        if 'gate' not in v: continue
        g = float(base['EF'][k][0]); sp = float(np.interp(g, np.arange(nq+1)*3.0, np.r_[0, cum])); orders = 0
        for j, z in lines.items():
            if I0['lines'].get(j, {}).get('from_bom') and z['start'] <= g+.1 < z['end'] and o[j][4] == 'buy' : orders += z['nominal']
            if j == 'rig_leg' and k == 'G1': orders += z['nominal']
            if j == 'leg_rig' and k == 'G1': orders += z['nominal']
        fte = sum(z['py']/((z['end']-z['start'])/12) for z in lines.values() if z['py'] and z['start'] <= g < z['end']-1e-6); stop = (3*fte*burn+6*I0['lines']['facility']['per_month'][1]*1e3) if k not in ('G5',) else 0
        gates.append(dict(gate=k, name=v['name'], month=g, spent=sp/M, orders=orders/M, stop=stop/M, committed=(sp+orders+stop)/M, fte=fte, spent50=float(np.percentile(spent_at(mc, k), 50)/M), spent80=float(np.percentile(spent_at(mc, k), 80)/M), month50=float(np.percentile(mc['EF'][k], 50))))
    for a, b in zip(gates, gates[1:]+[None]): a['next'] = (b['spent']-a['spent']) if b else 0
    dates = lambda m: f"{int(I0['start']+m/12)}-{int(((I0['start']+m/12)%1)*12)+1:02d}"
    print('\nGATES'); [print(f"  {g['gate']} {dates(g['month'])} month {g['month']:.1f} spent {g['spent']:.1f} orders {g['orders']:.1f} stop {g['stop']:.1f} committed {g['committed']:.1f} next stage {g['next']:.1f} M, {g['fte']:.0f} people; with risk spent P50 {g['spent50']:.1f} P80 {g['spent80']:.1f}, month {g['month50']:.0f}") for g in gates]
    print('CASH', [(a, round(float(b)/M, 2)) for a, b in zip(qn, tot)])
    # ---- second method: independent sums straight from the inputs
    E = I0['tasks']; ef = {}
    for k, v in E.items(): ef[k] = max([ef[p] for p in v['after']] or [0])+v['d'][1]+(B['lead_weeks'][v['lead']]*12/52.18 if 'lead' in v else 0)
    st = {k: ef[k]-(v['d'][1]+(B['lead_weeks'][v['lead']]*12/52.18 if 'lead' in v else 0)) for k, v in E.items()}; w = lambda x: ef[x[1]]-st[x[0]]
    chk = sum((F_PY if isinstance(v['py'], str) else v['py'][1])*eng for v in I0['staff_effort'].values())+sum(v['fte'][1]*w(v['window'])/12*(eng if v['rate'] == 'engineer' else I0['staff_rate']['technician']) for v in I0['staff_level'].values())
    bs, f = B['cost_by_scope'], I0['bom_total_factor'][1]; L = I0['lines']
    chk += f*sum(bs.values())+L['assembly']['hours'][1]*55+L['rework']['pct_of_machine'][1]*f*bs['machine']+(C_LO+C_HI)/2*1e3+L['rig_leg']['legs'][1]*B['one_leg_cost']+1e3*sum(v['k'][1] for v in L.values() if isinstance(v.get('k'), list))+1e3*sum(v['per_month'][1]*w(v['window']) for v in L.values() if 'per_month' in v)
    checks = dict(base_model=b_real, base_second_method=chk, agree=abs(chk-b_real) < 1, cash_sums_to_base=bool(cash_ok), schedule_second=max(ef.values()), schedule_model=TT, halves_P80=half)
    print('\nCHECKS', checks)
    hw = lines['machine_parts']['real']; asm = lines['assembly']['real']; mt = B['bom_mass']/1e3
    bench = dict(prototype_parts=hw/M, prototype_with_assembly_tooling=(hw+asm+lines['tooling']['real'])/M, per_tonne_built_k=(hw+asm+lines['tooling']['real'])/mt/1e3, programme_per_tonne_k=b_real/mt/1e3, excavator_per_tonne_k=450000/1.278/72/1e3, terrier_per_tonne_k=322e6/60/30/1e3, tbm_per_tonne_k=[15e6/2000/1e3, 20e6/1000/1e3]); print('BENCHMARKS', bench)
    det = dict(own=own, blended=eng, base_real=b_real, base_nom=b_nom, py=float(base['py'][0]), months=TT, groups=grp, lines=lines, mc={k: float(v) for k, v in s.items()}, controls=dict(E=E_PY, F=F_PY, rows=CH), critical=cp, criticality=crit, correlation={str(k): v for k, v in rho.items()}, risks=rk, sensitivity=sens, upgrades=up, packages=packs, overlap=overlap, gates=gates, quarters=qn, cash={k: v.tolist() for k, v in cash.items()}, cash_total=tot.tolist(), cash_p50=c50.tolist(), cash_p80=c80.tolist(),
        schedule={k: dict(name=v['name'], start=float(base['ES'][k][0]), end=float(base['EF'][k][0]), p80_end=float(np.percentile(mc['EF'][k], 80)), critical=k in cp, gate=v.get('gate'), after=v['after'], float=float(base['float'][k][0])) for k, v in E.items()}, checks=checks, bench=bench, hist=np.histogram(mc['nom']/M, bins=np.arange(35, 121, 1))[0].tolist(), cdf=[[float(p), float(np.percentile(mc['nom'], p)/M)] for p in range(1, 100)],
        contingency=dict(base_plus_20=b_nom*1.2, p80_over_base=s['P80']/b_nom-1, mean_risk_events=float(np.mean(sum(v[1] for k, v in mc['out'].items() if v[0] == 'Risk events')))/M), chance=needs, vat=dict(peak_quarter=max(tot)*.2/M))
    json.dump(det, open(H/'cost_results.json', 'w'), indent=1, default=float)
    # ---- workbook
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook(); wb.remove(wb.active)
    def sheet(n, head, data, wid, fmt='#,##0'):
        w = wb.create_sheet(n); w.append(head); [w.append(list(x)) for x in data]
        for c in w[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F3A5F'); c.alignment = Alignment(wrap_text=True)
        for i, x in enumerate(wid): w.column_dimensions[chr(65+i)].width = x
        for row in w.iter_rows(min_row=2):
            for c in row:
                if isinstance(c.value, (int, float)): c.number_format = fmt if abs(c.value) >= 100 else '0.00'
        w.freeze_panes = 'A2'; return w
    L2 = list(lines.values()); n = len(L2)+1
    w = sheet('Base estimate', ['Group', 'Line', 'Person-years', 'GBP, Dec 2026 prices', 'GBP, money of the day', 'Start month', 'End month'], [(v['group'], v['name'], v['py'], v['real'], v['nominal'], v['start'], v['end']) for v in L2], [24, 70, 13, 20, 20, 12, 12]); w.append(['Total', '', f'=SUM(C2:C{n})', f'=SUM(D2:D{n})', f'=SUM(E2:E{n})'])
    for c in w[n+1]: c.font = Font(bold=True); c.number_format = '#,##0'
    sheet('Result', ['Item', 'Value'], [('Base estimate, Dec 2026 prices', b_real), ('Base estimate, money of the day', b_nom)]+[(k, v) for k, v in det['mc'].items()]+[('Client reference figure', REF)], [40, 20])
    sheet('Risks', ['Event', 'Probability', 'Average cost over all runs, GBP M', 'Cost if it happens, GBP M', 'Delay if it happens, months', 'P80 without it falls by, GBP M'], [(a['name'], a['p'], a['mean'], a['if_happens'], a['delay_if'], a['dP80']) for a in rk], [60, 12, 18, 18, 18, 18])
    sheet('Upgrades', ['ID', 'Upgrade', 'Improves', 'Low GBP M', 'High GBP M', 'Likely GBP M, money of the day', 'Average cost avoided GBP M', 'Net GBP M', 'Safety points', 'Quality points', 'Risk points', 'Points per GBP M', 'Median time change, months', 'Mass', 'Basis'], [(k, v['name'], v['improves'], v['low'], v['high'], v['gross'], v['avoided'], v['net_mean'], v['safety'], v['quality'], v['risk_points'], v['per_million'], v['months'], v['mass'], v['basis']) for k, v in up.items()]+[(k, v['name'], ', '.join(v['of']), v['low'], v['high'], v['gross'], v['avoided'], v['net_mean'], '', '', '', '', v['months'], '', f"P50 {v['P50']:.1f}, P80 {v['P80']:.1f}") for k, v in packs.items()], [6, 76, 40, 9, 9, 12, 12, 9, 9, 9, 9, 10, 12, 36, 70])
    sheet('Schedule', ['ID', 'Task', 'After', 'Start month', 'End month', 'Start', 'End', 'P80 end month', 'Float, months', 'Critical'], [(k, v['name'], ', '.join(v['after']), v['start'], v['end'], dates(v['start']), dates(v['end']), v['p80_end'], v['float'], 'yes' if v['critical'] else '') for k, v in det['schedule'].items()], [6, 66, 14, 10, 10, 10, 10, 12, 12, 9])
    sheet('Gates', ['Gate', 'Decision', 'Month', 'Date', 'Spent GBP M', 'Orders placed GBP M', 'Cost of stopping GBP M', 'Committed GBP M', 'Next stage GBP M', 'People', 'Spent by gate P50', 'Spent by gate P80'], [(g['gate'], g['name'], g['month'], dates(g['month']), g['spent'], g['orders'], g['stop'], g['committed'], g['next'], g['fte'], g['spent50'], g['spent80']) for g in gates], [6, 44, 8, 10, 12, 12, 12, 12, 12, 9, 12, 12])
    sheet('Cash flow', ['Quarter']+list(cash)+['Base total', 'Base cumulative', 'At P50', 'At P80'], [[a]+[float(cash[g][i]) for g in cash]+[float(tot[i]), float(cum[i]), float(c50[i]), float(c80[i])] for i, a in enumerate(qn)], [10]+[18]*10)
    sheet('Controls effort', ['Work', 'Package E, person-years', 'F, person-years', 'Reason'], CH+[('Total', E_PY, F_PY, '')], [66, 14, 14, 80], '0.0')
    wb.save(H/'Budget.xlsx')
