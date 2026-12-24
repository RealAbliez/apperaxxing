"""Package C (CR-C10): does a swinging cutting force trip the limiter or open the fixed arm reliefs, and what output is left? Poses are the real cutting path inside the six flow caps (feed_caps.py). The swing is
imposed on the drum at 1, 2 and 3 times drum speed (package D's split 0.85/0.4/0.34); arm on oil springs, body on legs, port reliefs acting; the rock is not allowed to damp the arm, which is the hard side.
Where a relief would open the controller eases the mean push; the rate then falls in proportion to the push (A). Writes swing_output_data.json. Run: python swing_output.py (about 6 min)"""
import io,json,math,contextlib,sys,numpy as np
import arm as A, feed_caps as F_
km,_=F_.kmax(); TABS=F_.table(); QB,QR,TRR=F_.caps(F_.VSEL,km); ZS=(6.0,5.25,4.5,3.75,3.0,2.25,1.5,1.0,.425); NOM=(QB/6e4/F_.Ab,QR/6e4/F_.Ar); LOW=((QB-F_.TB)/6e4/F_.Ab,(QR-TRR)/6e4/F_.Ar); A.POSES={}
for (x,y,rr,_),t in zip(F_.LINES,TABS):
    q=F_.path(t,*LOW,F_.vdown(33.2)); i=t[2]-1-q[3]
    for z in ZS: A.POSES[f'x{x} y{y} z{z}']=A.ik(rr,z,float(q[1][i+int(np.argmin(abs(F_.ZG-z)))]))
with contextlib.redirect_stdout(io.StringIO()): import limiter as L
F0=L.FN0; MIX=((1,.85),(2,.4),(3,.34)); O={}; TW=1.0      # s, averaging time of the slow trip
def sim(sw,rpm=65,bar=None,F=F0,T_=5.,dt=2e-4,z=None,seed=1,relief=True,ratio=1.):
    """cutting down (push -90 deg, chain force pulls the machine side: resultant on the rock down and back) at every pose, sump (push into the face, chain force down) at the crest"""
    ii=[i for i,(k,d) in enumerate(L.cases) if (d==-90) or (d==0 and k.endswith('z6.0'))]; ii=np.array(ii); n=len(ii); sump=np.array([L.cases[i][1]==0 for i in ii])
    e=L.e[ii]; t_=np.where(sump[:,None],np.array([0.,-1.]),np.array([-1.,0.])); dirn=ratio*e+t_; R0=math.hypot(ratio,1.)                    # force on the rock, per kN of push (chain force equal to push)
    Q=np.einsum('nij,ni->nj',L.Jt[ii],dirn); g=L.g[ii]; K=L.K[ii]; Mi=L.Mi[ii]; Cq=L.Cq[ii]; HOLD=L.HOLD[ii]; Je=L.Je[ii]; g3=g[:,:,3:]; b=np.array(bar or A.RELIEF_BAR,float)*1e3; HI,LO=L.CU*b[:3]-HOLD,-L.CD*b[3:]-HOLD
    f0=np.linalg.solve(np.swapaxes(g3,1,2),Q[:,3:,None])[:,:,0]*F; ph=np.random.default_rng(seed).uniform(0,2*np.pi,3); th=np.zeros((n,6)); w=np.zeros((n,6)); y=np.zeros((n,3)); G3=np.linalg.inv(g3); cr=np.zeros(n); op=np.zeros(n); pkh=np.zeros(n); N0=int(1.5/dt); NT=int(T_/dt); cu=0; Jd=np.einsum('nij,ni->nj',L.Jt[ii],dirn/R0); Jcd=np.einsum('nij,ni->nj',L.Jc[ii],dirn/R0); av=np.zeros((n,)); 
    nw=int(TW/dt); buf=np.zeros((nw,n)); avm=np.zeros(n)
    for i in range(NT):
        t=i*dt; s=sum(a*math.sin(2*math.pi*k*rpm/60*t+p) for (k,a),p in zip(MIX,ph))*sw*min(1,t/.5); fs=K*(y-np.einsum('nij,nj->ni',g,th)); ft=f0+fs; ex=(np.maximum(ft-HI,0)+np.minimum(ft-LO,0)) if relief else 0*ft; yv=-ex/K/.010
        ac=np.einsum('nij,nj->ni',Mi,np.einsum('nji,nj->ni',g,fs)-np.einsum('ij,nj->ni',L.KB,th)-np.einsum('nij,nj->ni',Cq,w)-Q*F*s); h=np.abs(F*R0*(1+s)+L.CUT*np.einsum('nj,nj->n',Jcd,ac)); w=w+ac*dt; th=th+w*dt; y=y+yv*dt
        if i>=N0: jv=np.einsum('nij,nj->ni',G3,yv); cr-=np.einsum('nj,nj->n',Je[:,3:],jv)*dt; op+=(np.abs(ex)>0).any(1)*dt; pkh=np.maximum(pkh,h)
        p_=h*ratio/R0; avm+=(p_-buf[i%nw])/nw; buf[i%nw]=p_; av=np.maximum(av,avm) if i>=N0 else av
    D=(NT-N0)*dt; return dict(names=[L.cases[i] for i in ii],sump=sump,creep=cr/D*1e3,open=op/D,peak_push=pkh*ratio/R0/1e3,mean_push=av/1e3)
def easeable(sw,rpm=65,seeds=(1,2,3),ratio=1.):
    """largest mean push, share of the rated push, at which no relief lets the arm creep more than 0.3 mm/s; per pose, cutting down and sump"""
    best=None
    for e_ in (1.,.93,.86,.79,.72,.65,.58,.5):
        c=np.max([sim(sw,rpm,F=F0*e_,T_=4.,seed=k,ratio=ratio)['creep'] for k in seeds],0)
        if best is None: best=np.zeros(len(c)); nm=sim(0.,T_=1.6)
        best=np.where((best==0)&(c<.3),e_,best)
        if (best>0).all(): break
    return {(n[0],bool(u)):float(b) for n,u,b in zip(nm['names'],nm['sump'],best)},best,nm['sump']
def output(E,which,p=1.):
    """t/h while cutting; E None = no easing"""
    o={}
    for u in F_.RATE:
        o[u]=[]
        for R in F_.RATE[u]:
            v=F_.vdown(R); T=0.
            for (x,y,*_),t,w in zip(F_.LINES,TABS,F_.WT):
                g=[E[f'x{x} y{y} z{z}',False]**p for z in ZS] if E else None; su=E[f'x{x} y{y} z6.0',True]**p if E else 1.
                def ease(r,z,s):
                    if not E: return 1.
                    if s: return su
                    k=max(n for n,h in enumerate(ZS) if h>=z-1e-6); return min(g[k],g[min(k+1,len(ZS)-1)])      # lower of the two neighbouring heights
                T+=w*F_.path(t,*which,v,ease)[0]
            o[u].append(F_.thr(T))
    return o
PIN=1.078     # the three pins may read this much too high (hitch_pins.py)
def peak(sw,rpm=65,ratio=1.,what='peak_push'): return max(sim(sw,rpm,T_=4.,seed=k,ratio=ratio)[what].max() for k in (1,2,3))
def swing_no_trip(trip,err=PIN,g={}):
    """largest swing, 45-65 rpm, whose peak never reaches the fast trip; peaks at five swings, straight lines between"""
    if not g: g.update({x:max(peak(x,n) for n in (65,55,45)) for x in (.15,.3,.45,.6)})
    return float(np.interp(trip/err,list(g.values()),list(g)))
if __name__=='__main__':
    print(f'{len(A.POSES)} poses on the capped path; caps for {F_.VSEL:.0f} mm/s, bore {QB.round(1)} rod {QR.round(1)}'); f1=lambda o:' | '.join(f'{a:.1f}-{b:.1f}' for a,b in o.values())
    print('== 1. PUSH READ BEHIND THE HITCH, kN: largest peak / largest 1.0 s mean, full mean push 52, all poses')
    for rpm in (65,55,45):
        for sw in (.15,.3,.4,.5): q=[sim(sw,rpm,T_=4.,seed=k) for k in (1,2,3)]; a,b=max(x['peak_push'].max() for x in q),max(x['mean_push'].max() for x in q); O.setdefault('push_kN',{})[f'{rpm} rpm, {sw}']=[round(a,1),round(b,1)]; print(f'  {rpm} rpm, swing {sw:.0%}: peak {a:.0f}, mean {b:.0f}',flush=True)
    print('== 2. OUTPUT WHILE CUTTING, t/h at 50 / 75 / 100 MPa, low-high; caps at the low end of tolerance unless stated'); a=output(None,NOM); print('  no swing, caps at nominal',f1(a)); O['nominal']={u:[round(x,1) for x in v] for u,v in a.items()}
    for t in (80,90,100): u,w=swing_no_trip(t),swing_no_trip(t,1.); O[f'swing without a trip, {t} kN']=[round(u,2),round(w,2)]; print(f'  fast trip {t} kN: no trip up to {u:.0%} swing with the full pin error, {w:.0%} with exact pins',flush=True)
    for sw in (0.,.15,.3,.4,.5):
        E=None
        if sw: E,b,s=easeable(sw)
        for p in ((1.,1.5) if sw else (1.,)): o=output(E,LOW,p); n=output(E,NOM,p); O[f'swing {sw}, power {p}']=dict(low=[[round(x,1) for x in v] for v in o.values()],nominal=[[round(x,1) for x in v] for v in n.values()]); print(f'  swing {sw:.0%}, rate ~ push^{p}: {f1(o)}; caps nominal {f1(n)}'+(f'; mean push kept: cutting down {b[~s].min():.0%} worst, {np.mean(b[~s]):.0%} mean, sump {b[s].min():.0%}' if sw else ''),flush=True)
    print('== 3. SAME WITH THE PUSH ALSO EASED SO THAT THE FAST TRIP NEVER ACTS, full pin error, caps at the low end, rate ~ push')
    for sw in (.3,.4,.5):
        E,_,_=easeable(sw); pk=peak(sw)
        for t in (80,90,100): m=min(1.,t/PIN/pk); o=output({k:min(v,m) for k,v in E.items()},LOW); O[f'swing {sw}, trip {t}']=dict(push=round(m,2),low=[[round(x,1) for x in v] for v in o.values()]); print(f'  swing {sw:.0%}, trip {t} kN: push at most {m:.0%}; {f1(o)}',flush=True)
    print('== 4. WORN PICKS: push 1.2 (change) and 1.3 (stop) times the chain force, chain force 52 kN, 90 kN fast trip and 75 kN mean trip with the full pin error, caps at the low end')
    for ra in (1.2,1.3):
        for sw in (0.,.15,.3): E,b,q_=easeable(sw,ratio=ra); pk,mn=[max(peak(sw,n,ra,w) for n in ((65,) if w=='peak_push' else (65,45))) for w in ('peak_push','mean_push')]; m=min(1.,90/PIN/pk,75/PIN/mn); o=output({k:min(v,m) for k,v in E.items()},LOW); O[f'push ratio {ra}, swing {sw}']=dict(peak=round(pk,1),mean=round(mn,1),chain_share=round(m,2),low=[[round(x,1) for x in v] for v in o.values()]); print(f'  ratio {ra}, swing {sw:.0%}: push peak {pk:.0f}, 1 s mean {mn:.0f}; trips allow {m:.0%} of the rated chain force, reliefs {b[~q_].min():.0%} cutting down (mean {b[~q_].mean():.0%}), {b[q_].min():.0%} in the sump; {f1(o)}',flush=True)
    json.dump(O,open(A.HERE/'swing_output_data.json','w'),indent=1)
