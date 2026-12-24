"""Review D, recheck 1: how often the new trip pairs (0.1 s mean) act by themselves, on package H's arm. Push at the hitch pins = push at the picks plus the cutter's inertia; swing at 1/2/3 x drum speed, pick scatter 20 %, 10 ms. Trips per hour, counted once a second at most. Run: python rc_trip.py"""
from rc_dyn import *
DT=.002; TT=1000.; N=int(TT/DT); FQ=np.fft.rfftfreq(N,DT); W=2*np.pi*FQ; rng=np.random.default_rng(5); TAU=.0104; O={}
def tf(k,ang=-90,kh=5e6,z=.08):
    d=Dyn(POS[k],kh=kh,z=z); e=np.array([math.cos(math.radians(ang)),0,math.sin(math.radians(ang))]); i=[m[0] for m in d.ms].index('cutter'); q=d.V.T@(d.JD.T@e); j=d.V.T@(d.J[i].T@e); return 1+d.ms[i][1]*((-W[:,None]**2)*(-q*j)/(d.w**2-W[:,None]**2+2j*z*d.w*W[:,None])).sum(1)
def sig(h,F,sw,rpm):
    df=FQ[1]; X=np.sqrt(2)*np.sqrt(4*TAU/(1+(W*TAU)**2)*df)*.2*np.sqrt(-np.log(rng.uniform(size=len(FQ))))*np.exp(2j*np.pi*rng.uniform(size=len(FQ))); X[0]=0
    for n,a in HX.items(): X[int(round(n*rpm/60/df))]+=sw*a*np.exp(2j*np.pi*rng.uniform())
    return F*(1+np.fft.irfft(X*h*N/2,N))
def count(p,trip,ms):
    n=max(1,int(ms/1e3/DT)); c=np.cumsum(np.r_[0.,p]); y=(c[n:]-c[:-n])/n; k=np.flatnonzero((y[1:]>trip)&(y[:-1]<=trip)); o=0; last=-1e9
    for j in k:
        if j-last>1/DT: o+=1; last=j
    return o*3600/TT
if __name__=='__main__':
    ks=WORK[::6]; HH={lab:[tf(k,**a) for k in ks] for lab,a in (('8 %',{}),('5 %',dict(z=.05)))}
    print('scatter at the pins, s.d. kN',round(np.mean([sig(h,54,0,62).std() for h in HH['8 %']]),1))
    for lab,F,rpm in (('8 %',54,62),('8 %',48,62),('5 %',54,62)):
        for t,ms in ((90,10),(89,100),(96,100)):
            for g,gl in ((1.,'exact'),(1.078,'pins high')):
                r=[(s,round(float(np.mean([count(sig(h,F,s,rpm)*g,t,ms) for h in HH[lab]])),1)) for s in (0,.1,.2,.3,.5)]; O[f'damping {lab}, push {F} kN, trip {t} over {ms} ms, {gl}']=r; print(f'damping {lab} push {F} trip {t}/{ms} ms {gl}: trips/h by swing',r,flush=True)
    json.dump(O,open(H/'rc_trip.json','w'),indent=1)
