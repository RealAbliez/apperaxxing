"""Review D, recheck 1: own time simulation of the feed limiter on package H's NEW arm (C's runs use C's old arm). Model rc_dyn (10 freedoms). Longer runs than my first issue (0.45 s was too short, C is right). Trip on the push at the hitch pins averaged over 'mean' s, feed stops 'delay' later, slow trip 75 kN over 1 s, fixed reliefs 5 % high.
Rock: 25 picks, push = c x depth^2. Run: python rc_limiter.py"""
from rc_dyn import *; import numba as nb
FT=72e3; a_=math.radians(47.5); CR=lambda ucs:25*4*math.pi*ucs/12*1e6*math.sin(a_)**2/math.cos(a_)
@nb.njit(cache=False)
def core(Mi,K,C,Je,Jc,G,kc,yd,vd,HO,f0,cu,cd,c,d0,F0,v,mc,trip,delay,nm,T,dt,tv,free,slow):
    x=np.zeros(10); w=vd*v*free; y=np.zeros(3); dm=max(d0,0.); buf=np.full(nm,F0); av=F0; ns=int(1./dt); b2=np.full(ns,F0); a2=F0; tt=1e9; pp=F0; ph=F0
    for i in range(int(T/dt)):
        t=i*dt; s=Je@x+d0; dm=max(dm,s); cut=(s-dm+.001)/.001; F=c*dm*dm*min(max(cut,0.),1.) if dm>0 else 0.
        go=v if t<tt+delay else 0.; f=G.T@(kc*y)-K@x-C@(w-vd*go)-Je*(F-F0); a=Mi@f; h=abs(F+mc*(Jc@a)); pp=max(pp,F); ph=max(ph,h)
        av+=(h-buf[i%nm])/nm; buf[i%nm]=h; a2+=(h-b2[i%ns])/ns; b2[i%ns]=h
        if tt>1e8 and (av>trip or a2>slow): tt=t
        w=w+a*dt; x=x+w*dt; y=y+yd*go*dt; fs=HO+f0+kc*(y-G@x)
        for j in range(3): y[j]-=(max(fs[j]-cu[j],0.)+min(fs[j]+cd[j],0.))/kc[j]/tv*dt
        if t>tt+delay+.4: break
    return pp,ph,tt
def cases(z=.08,kh=5e6,poses=None,tilt=75):
    o=[]; PU_,PL_=PU,PL|dict(tilt=tilt)
    for k in poses or list(POS):
        if k=='walking': continue
        d=Dyn(POS[k],kh=kh,z=z); w2=d.w**2; Mi=np.linalg.inv(d.M); C=d.M@d.V@np.diag(2*z*d.w)@d.V.T@d.M; dead,_=forces(POS[k],np.zeros(3)); ic=[i for i,m in enumerate(d.ms) if m[0]=='cutter'][0]; mc=d.ms[ic][1]
        for a in (0,-30,-60,-90,30):
            e=np.array([math.cos(math.radians(a)),0,math.sin(math.radians(a))]); J3=d.JD[:,[7,8,9]]; om=np.linalg.lstsq(np.vstack([J3[[0,2]],[0,0,1e3]]),np.r_[e[[0,2]],0],rcond=None)[0]; Je=d.JD.T@e; Gc=d.G[:,7:10]
            o.append(dict(k=k,a=a,Mi=Mi,K=d.K,C=C,Je=Je,Jc=d.J[ic].T@e,G=d.G,kc=d.kc,yd=Gc@om,vd=np.r_[np.zeros(7),om],HO=np.array([float(dead[j][0])*1e3 for j in ('lift','stick','tilt')]),fu=np.linalg.solve(Gc.T,Je[7:10]),cu=np.array([1.05*PU_[j]*AB(j)*1e5 for j in ('lift','stick','tilt')]),cd=np.array([1.05*PL_[j]*AR(j)*1e5 for j in ('lift','stick','tilt')]),mc=mc))
    return o
RS=lambda p:math.hypot(p,min(p,FT))/1e3
def worst(C,v,trip=89e3,delay=.06,mean=.1,F0=52e3,gaps=(None,0.,.0025,.005,.0075,.01,.015,.03),ucs=(100,300),dt=2.5e-4,slow=75e3):
    b=(0,)
    for u_ in ucs:
        c=CR(u_)
        for g_ in list(gaps)+['free']:
            F=0. if g_=='free' else F0; d0=math.sqrt(F0/c) if g_ is None else 0. if g_=='free' else -g_; T=(g_ if isinstance(g_,float) else 0)/v+1.3
            for q in C:
                p,h,tt=core(q['Mi'],q['K'],q['C'],q['Je'],q['Jc'],q['G'],q['kc'],q['yd'],q['vd'],q['HO'],q['fu']*F,q['cu'],q['cd'],c,d0,F,v,q['mc'],trip,delay,max(1,int(mean/dt)),T,dt,.010,1. if g_=='free' else 0.,slow)
                if RS(h)>b[0]: b=(round(RS(h),1),q['k'],q['a'],u_,g_,round(RS(p)))
    return b
if __name__=='__main__':
    import sys,time; t0=time.time(); O={}; sel=[k for k in POS if k.startswith('work')][::5]+['r5.32 z0.425','r4.4 z3.0','r5.32 z6.0','r5.05 z6.0']; C=cases(poses=sel); C5=cases(poses=sel,tilt=51)
    R=[('soft pair 13 mm/s, 89 kN exact',C,.013,dict(trip=89e3)),('soft pair, pins 7 kN low',C,.013,dict(trip=96e3)),('hard pair 10 mm/s, 96 kN, pins 7 kN low',C,.010,dict(trip=103e3)),('hard pair, pins low, 72 ms',C,.010,dict(trip=103e3,delay=.072)),('three jammed, shared cap 33.3 mm/s, force trip',C,.0333,dict(trip=89e3)),('same, hard trip 96 kN, pins low, 72 ms',C,.0333,dict(trip=103e3,delay=.072)),
       ('three jammed, no shared cap 66 mm/s, force trip',C5,.066,dict(trip=90e3)),('same, pins low, 72 ms',C5,.066,dict(trip=104e3,delay=.072)),('shared cap, both trips dead, tilt relief 75 bar',C,.0333,dict(trip=9e9,slow=9e9)),('shared cap, both trips dead, tilt relief 51 bar',C5,.0333,dict(trip=9e9,slow=9e9)),('soft pair, pins low, legs 1.1 MN/m, 5 %',cases(.05,1.1e6,sel),.013,dict(trip=96e3))]
    for n_,c_,v,k in R: O[n_]=worst(c_,v,**k); print(f'{n_:52s}',O[n_],round(time.time()-t0),'s',flush=True)
    json.dump(O,open(H/'rc_limiter.json','w'),indent=1)
