"""Package C (review D, M4): how often does the fast force trip act by itself in normal cutting? Push at the hitch pins = push at the picks plus the cutter's inertia, linear arm-on-legs model of limiter.py at poses of the capped cutting path.
Cutting force = mean x (1 + swing at 1, 2, 3 x drum speed + pick scatter); chain force and push move together. Scatter: 25 picks, each with a chi-square (2 degrees of freedom) force, so 20 % of the mean, skewed, correlation time 10 ms
(as calc.py and review D). The rock is not allowed to damp the arm. A trip is counted once, then the count starts again 1 s later. Writes trip_noise_data.json. Run: python trip_noise.py (about 8 min)"""
import io,json,math,contextlib,sys,numpy as np
from scipy.signal import lfilter
import arm as A
with contextlib.redirect_stdout(io.StringIO()): import swing_output as S
L=S.L; O={}; rng=np.random.default_rng(7); DT=.001; N=2**20; HRS=N*DT/3600; FQ=np.fft.rfftfreq(N,DT); W=2*np.pi*FQ; TAU=.0104; NP=25; T0=52.
II=[i for i,(k,d) in enumerate(L.cases) if d==-90][::3]
def tf(i,z=1.,kb=None):
    """push read by the pins per unit push at the picks, against frequency; z: damping as a share of 8 %"""
    e=L.e[i]; d=np.array([-1.,0.])+e; Q=L.Jt[i].T@d; J=L.Jc[i].T@e; M_=L.Mq[i]; K_=L.Kq[i]+(0 if kb is None else L.base(kh=kb)-L.base()); Li=np.linalg.inv(np.linalg.cholesky(M_)); w2,V=np.linalg.eigh(Li@K_@Li.T); P=Li.T@V; q=P.T@Q; j=P.T@J
    return 1+L.CUT*((-W[:,None]**2)*(-q*j)/(w2-W[:,None]**2+2j*.08*z*np.sqrt(w2)*W[:,None])).sum(1)
H=[tf(i) for i in II]
def scatter():
    g=lfilter([math.sqrt(1-math.exp(-2*DT/TAU))],[1,-math.exp(-DT/TAU)],rng.standard_normal(N)); return (1-1/(9*NP)+g/(3*math.sqrt(NP)))**3-1       # gamma law with shape 25
def signal(h,F,sw,rpm):
    x=scatter() if NP else np.zeros(N); t=np.arange(N)*DT
    if sw: x=x+sw*sum(a*np.sin(2*np.pi*k*rpm/60*t+rng.uniform(0,2*np.pi)) for k,a in S.MIX)
    return F*(1+np.fft.irfft(np.fft.rfft(x)*h,N))
def count(p,trip,n):
    y=p
    if n>1: c=np.cumsum(np.r_[0.,p]); y=(c[n:]-c[:-n])/n
    k=np.flatnonzero((y[1:]>trip)&(y[:-1]<=trip)); o=0; last=-1e9
    for j in k:
        if j-last>1000: o+=1; last=j
    return o
def rate(sw,sets,F=54.4e3,rpm=62,hs=None,draws=2):
    """trips per hour, {(trip kN, averaging ms, reading factor): (mean over the poses, worst pose)}"""
    n={x:np.zeros(len(II)) for x in sets}
    for a,h in enumerate(hs or H):
        for _ in range(draws):
            p=signal(h,F,sw,rpm)/1e3
            for x in sets: n[x][a]+=count(p*x[2],x[0],x[1])
    return {x:(float(v.mean()/draws/HRS),float(v.max()/draws/HRS)) for x,v in n.items()}
SW=(0.,.05,.1,.15,.2,.25,.3,.4)
def limit(res,x):
    """largest swing with at most one trip an hour on average over the poses, straight line in log(rate) between the runs"""
    v=[res[s][x][0] for s in SW]; k=next((i for i,r in enumerate(v) if r>1),None)
    if k is None: return SW[-1]
    if k==0: return None
    f=lambda r:math.log(max(r,.05)); return SW[k-1]+(SW[k]-SW[k-1])*(f(1)-f(v[k-1]))/(f(v[k])-f(v[k-1]))
if __name__=='__main__':
    print(f'{len(II)} poses, {HRS*2*len(II):.1f} h simulated for each swing; scatter alone at the pins: s.d. {np.mean([signal(h,L.FN0,0.,65).std() for h in H])/1e3:.1f} kN')
    sets=[(t,n,g) for t,n in ((90,10),(87,10),(90,100),(97,100)) for g in (1.,S.PIN)]
    for F,rpm in ((L.FN0,65),(54.4e3,62),(48e3,62)):
        res={s_:rate(s_,sets,F,rpm) for s_ in SW}
        for x in sets: lim=limit(res,x); O[f'mean push {F/1e3:.0f} kN, {rpm} rpm, trip {x[0]} kN over {x[1]} ms, pins x {x[2]}']=dict(per_hour={s_:[round(q,1) for q in res[s_][x]] for s_ in SW},swing_for_one_per_hour=lim and round(lim,2)); print(f'push {F/1e3:.0f} kN {rpm} rpm, trip {x[0]} kN over {x[1]} ms, pins x{x[2]}: one an hour at swing {"none" if lim is None else f"{lim:.0%}"}; trips/h mean (worst pose) '+' '.join(f'{s_:.0%}: {res[s_][x][0]:.1f} ({res[s_][x][1]:.0f})' for s_ in SW),flush=True)
    x=[(t,100,g) for t in (90,97) for g in (1.,S.PIN)]; print('sensitivity, 54 kN, 62 rpm')
    for lab,hs in (('5 % damping',[tf(i,.625) for i in II]),('legs 1.1 MN/m',[tf(i,1.,1.1e6) for i in II])): r=rate(.15,x,hs=hs); O[lab+', swing 15 %']={str(k):[round(q,1) for q in v] for k,v in r.items()}; print(' ',lab,'swing 15 %',r)
    print('largest mean push, kN, with at most one trip an hour, by swing: 90 kN exact pins, 7.8 % high; 97 kN exact, high')
    for s_ in (0.,.1,.15,.2,.25,.3,.4,.5):
        o=[]
        for g in x:
            b=0
            for F in range(54,29,-1):
                if rate(s_,[g],F*1e3,62,draws=1)[g][0]<=1: b=F; break
            o.append(b)
        O[f'push for one trip an hour, swing {s_}']=o; print(f'  {s_:.0%}: {o}',flush=True)
    json.dump(O,open(A.HERE/'trip_noise_data.json','w'),indent=1)
