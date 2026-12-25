"""Review E, Recheck 2: package E repair 3 with my own gait and fault models. usage: check_rc4.py part [seconds a case]. Mass centre D-48, feet 0.108 m further ahead, uphill shift at its 0.26 m trip on 25 deg, body parallel up to 10 deg, limiters of D-58.
Parts: slope, wrong, land, late, share, delay, sets, jam (yaw: check_rc6.py, check_rc7.py). In late, the case 'one spool of the landing leg' moves all three cylinders of that leg; single spools: check_rc6.py spool. Writes rc4_<part>.json"""
import sys,json; import own_gait as og,check_rc1 as R1; from check_rc1 import *
CGN=np.array([.241,-.004,2.357]); og.CG=CGN; og.BACK=og.BACK+.108; ANK=.17; O=R1.O
def lim(kind,land=None,hip=28.,ko=None):
    """hip 28; knee bore out 44 / 78; press-down 28 + 88 (116) on slopes, 28 + 144 (172) level, caps +10 %, limiters +5 %; knee rod 19, 49 landing"""
    a,b,c=limits(kind,hip=hip); b=b.copy(); b[1]=(ko or dict(slope=44,level=78)[kind])*lm/AbK*1.05; land=land or dict(slope=116.,level=172.)[kind]; return a,b,((land-28)*1.1+28*1.05)*lm/(2*AbH)
def ankle(p,up=0.):
    F=p['F']+np.array([0,0,ANK]); c=p['c']+np.array([0,0,up]); O_=p['O']+np.array([0,0,up]); return dict(p,F=F,c=c,O=O_,B=(F-O_)@p['R'])
SIG8=.82/(.82+.60)
def gaits(deg,az=range(0,360,45),sh=.26,lev=None):
    L=[]
    for a in (az if deg else (0,)):
        if deg<=10: k=dict(deg=deg,az=a,sig=SIGP,lev=0. if lev is None else lev); L+=[('ahead',Gait(PAIR,1.1,**k),4,8,.26,0.),('sideways',Gait(PAIR,.5,90,**k),4,8,.05,0.),('turning',Gait(PAIR,0,turn=6,**k),0,4,.55,0.),('start',Gait(PAIR,1.1,start=True,**k),0,3,.13,0.),('stop',Gait(PAIR,1.1,end=12,**k),9,12,.13,0.)]
        else: k=dict(deg=deg,az=a,sig=SIG8,shift=sh,lev=4. if lev is None else lev); L+=[('ahead',Gait(W1,1.,**k),8,16,.106,0.),('sideways',Gait(CRAB,.5,90,**k),8,16,.03,.17),('turning',Gait(TURN,0,turn=6,**k),0,8,.35,.17),('start',Gait(W1,1.,start=True,**k),0,6,.053,0.),('stop',Gait(W1,1.,end=24,**k),18,24,.053,0.)]
    return L
def P(deg,m,pre=0.,only=None,kg=200,az=range(0,360,45)):
    out=[]
    for nm,g,a,b,s,h in gaits(deg,az):
        for t,up,la in g.events(a,b):
            if only=='landed' and not la: continue
            p=ankle(g.pose(t,up),h); e=ground(deg,g.az)[1][:,1 if nm=='sideways' else 0]; v=np.r_[e*s,0,0,0] if nm!='turning' else np.r_[0,0,0,p['R'][:,2]*math.radians(s)]; c=case(p,m*G/1e3,kg,la,vel=v,pre=pre)
            if c: c.update(O=p['O'],nm=nm,deg=deg,az=g.az,t=round(t,2),up='+'.join(up) or ('landed '+'+'.join(la) if la else 'all down'),mass=m,la=la); out.append(c)
    return out
def KND(d): return 'slope' if d>10 else 'level'
def pas(nm,CS,kind,secs,bh=.010,frac=.10,dn=None,T=2.5,ts=.5,tl=.3,gate=20.,under=0.,seed=1,nr=8,hiponly=False,flip=False,lm_=None):
    """commands that pass the new check. Choice per leg: sideways along the slope axes x, y (-1, 0, 1) and up-down z (-1, 0, 1). Landing foot: down at the speed its limiters allow (or not), sideways bh + frac x down speed for tl s.
    ts: how long the sideways part of the other feet may last. under: both sets read the landing (or worst) foot that many kN too low (one wrong number in the shared parameter file)"""
    rg=np.random.default_rng(seed); t0=time.time(); st=[0.]*3; at=None; runs=0; order=rg.permutation(len(CS)); ns=0; L=lm_ or lim(kind); tr=trips(kind)
    def one(c,x):
        nonlocal runs,at
        n=c['n']; X=np.zeros((n,6))
        for j in range(n):
            y=x[j].copy(); r=math.hypot(y[0],y[1]); y[:2]/=max(1,r); side=c['TT']@y[:2]; Ji=np.linalg.inv(c['J'][j])
            if c['landed'][j]>0:
                u=Ji@(-c['U']); v=min([ (L[2] if (a==0 and u[a]>0) else (min(38/AbK,49/ArK)*lm*1.05 if (a==1 and u[a]>0) else (L[0][a] if u[a]>0 else L[1][a])))/abs(u[a]) for a in range(2) if abs(u[a])>1e-9]+[.5])*(1. if x[j,2]>0 else 0.); X[j,3:]=u*v; X[j,:3]=Ji@(side*(bh+frac*v))
            else: X[j,:3]=Ji@(side*bh); X[j,3:]=Ji@(c['U']*y[2]*.015)
        c2=c
        if under: Nx=c['Nex'].copy(); la=c['landed']>0; j=int(np.argmax(np.where(la,Nx,-1))) if la.any() else int(np.argmax(Nx)); Nx[j]+=under; c2=dict(c,Nex=Nx)
        r=run(c2,np.full((n,3),3.),kind,lim=L,trip=tr,X=X,rule=(gate,ts,tl),T=T); runs+=1; s=(float(r[3].max()),float(r[2].max()),float(r[4]*1e3))
        if s[0]>st[0]: at=[c['nm'],c['deg'],c['az'],c['t'],c['up'],x.astype(int).tolist(),round(float(r[0]),2),int(r[1]),IDS[c['ids'][int(r[3].argmax())]]]
        for i in range(3): st[i]=max(st[i],s[i])
        return max(s[0]/373,s[1]/463)
    while time.time()-t0<secs:
        c=CS[order[ns%len(CS)]]; ns+=1; n=c['n']; b=None
        for _ in range(nr):
            x=np.where(rg.random((n,3))<rg.uniform(.3,1),rg.choice([-1.,1.],(n,3)),0.); q=one(c,x)
            if b is None or q>b[0]: b=[q,x]
        for _ in range(3):
            up=False
            for j in rg.permutation(n):
                for a in range(3):
                    for v in (-1.,0.,1.):
                        if v==b[1][j,a]: continue
                        x=b[1].copy(); x[j,a]=v; q=one(c,x)
                        if q>b[0]+1e-3: b=[q,x]; up=True
            if not up: break
    o=dict(settled_kN=round(st[0]),peak_kN=round(st[1]),sink_mm=round(st[2],1),runs=runs,poses=min(ns,len(CS)),of=len(CS),worst=at); O[nm]=o; print(f"{nm:92s} {'ok  ' if st[0]<=373.5 and st[1]<=463.5 and st[2]<=30 else 'OVER'} {o['settled_kN']}/{o['peak_kN']} sink {o['sink_mm']} runs {runs} poses {o['poses']}/{len(CS)} {at}",flush=True); return o
import re
def gust(v,m,cg): s=open(HERE.parents[1]/'E_controls_sensors/gait_starts.py').read(); CW,AW,HW,CDF,ZF_=[float(x) for x in re.search(r'CW,AW,HW,CDF,ZFR=([\d.,]+)',s).group(1).strip(',').split(',')]; return .5*1.25*v*v/1e3*(CW*AW*HW+CDF*ZF_/cg[2])/(m*G/1e3)
if __name__=='__main__':
    part=sys.argv[1]; S=float(sys.argv[2]) if len(sys.argv)>2 else 5.; T0=time.time()
    if part=='slope':
        f=og.sweep.__globals__
        def tab(deg,ms,winds,lev=4.,sh=.26,step=15):
            for v in winds:
                for m in ms:
                    acc=.05+gust(v,m,CGN); f['ACC']=acc; f['margin'].__defaults__=(acc,); kw=dict(deg=deg,sig=SIG8,shift=sh,lev=lev); W=m*G/1e3; o=og.sweep([Gait(W1,1.,az=a,start=True,**kw) for a in range(0,360,step)],0,8,W); o2=og.sweep([Gait(W1,1.,az=a,end=24,**kw) for a in range(0,360,step)],16,24,W); r=[min(o['stand'],o2['stand']),min(o['lost'],o2['lost']),max(o['foot'],o2['foot']),max(o['foot_lost'],o2['foot_lost'])]; O[f'{deg} deg {m/1e3:g} t {v} m/s lev {lev}']=r; print(f"{deg} deg, {m/1e3:g} t, wind {v} m/s, lean {deg-lev:.1f}: stand {r[0]:.2f} lost {r[1]:.2f} walking x1.3 {r[2]:.0f} after a loss {r[3]:.0f} {'ok' if r[3]<=373.5 and r[2]<=263.5 and r[1]>0 else 'OVER'}",flush=True)
        tab(25,(76500.,78000.,80000.),(0,)); tab(25,(80000.,),(10,20)); tab(24,(80000.,),(20,)); tab(21.5,(84000.,),(0,20)); tab(25,(76500.,),(20,25)); tab(25,(78000.,),(20,))
    if part=='wrong':
        for d in (0,10,25):
            CS=P(d,80000.); k=KND(d); pas(f'passes the check, standing and landing, count as filed, {d} deg, 80 t',CS,k,S,ts=.5 if d>10 else 1e9,tl=.3 if d>10 else 1e9,T=2.5)
            pas(f'the same, sideways part never counted out, 4 s, {d} deg, 80 t',CS,k,S,ts=1e9,tl=1e9,T=4.)
            pas(f'the same, 5 mm again after each of 7 landings (3.5 s), {d} deg, 80 t',CS,k,S,ts=3.5,tl=.3,T=4.)
    if part=='land':
        for pre in (0.,.5,.9):
            for d in (10,25):
                CS=P(d,80000.,pre,'landed'); k=KND(d); q=f'{d} deg, 80 t, landing foot at {pre*100:.0f} %'
                pas(f'bound landing as filed, {q}',CS,k,S,ts=.3 if d>10 else 1e9,tl=.3 if d>10 else 1e9)
                pas(f'landing foot itself may go sideways until its load is proved, {q}',CS,k,S,ts=.3,tl=1e9)
                if pre==0: pas(f'sideways a fifth of the down speed (2 x angle error), {q}',CS,k,S,frac=.2,ts=.3,tl=1e9)
    if part=='share':
        for d in (10,25):
            for u in (20.,40.,60.):
                k=KND(d); pas(f'shared file: landing foot read {u:.0f} kN low in both sets, at 90 %, {d} deg, 80 t',P(d,80000.,.9,'landed'),k,S,ts=.3 if d>10 else 1e9,tl=1e9,under=u); 
    if part=='sets' or part=='late' or part=='delay' or part=='jam':
        for m in ((76500.,80000.) if part=='sets' else (80000.,)):
            for d in ((0,10,25) if part=='sets' else (10,25)):
                k=KND(d); L=lim(k); q=f'{d} deg, {m/1e3:g} t'; tr=trips(k)
                if part=='sets':
                    CS=P(d,m); search(f'set A, {q}',CS,k,S,mask=A_,lim=L,tforce=.075); search(f'set B, {q}',CS,k,S,mask=B_,lim=L,tforce=.075); search(f'one leg, all spools, 105 ms or trip, {q}',CS,k,S,legs='one',lim=L,tforce=.105,trip=tr)
                if part=='late':
                    for pre in (.9,1.1): search(f'set A late in a landing at {pre*100:.0f} %, V3 open, {q}',P(d,m,pre,'landed'),k,S,mask=A_,vals=(0.,1.,-1.),lim=L,tforce=.075)
                    CS=P(d,m,.9,'landed'); search(f'set B late in a landing at 90 %, {q}',CS,k,S,mask=B_,lim=L,tforce=.075); search(f'one spool of the landing leg, node lies, trip only, at 90 %, {q}',CS,k,S,legs='landed',lim=L,trip=tr)
                if part=='delay':
                    CS=P(d,m); CL=P(d,m,.9,'landed')
                    for t in (.075,.09,.105,.13): search(f'set A or B stopped after {t*1e3:.0f} ms: A, {q}',CS,k,S/2,mask=A_,lim=L,tforce=t); search(f'   A late in a landing, {t*1e3:.0f} ms, {q}',CL,k,S/2,mask=A_,vals=(0.,1.,-1.),lim=L,tforce=t); search(f'   B, {t*1e3:.0f} ms, {q}',CS,k,S,mask=B_,lim=L,tforce=t)
                if part=='jam':
                    CS=P(d,m); search(f'set A, any hip limiter wide open, {q}',CS,k,S,mask=A_,jam=((0,),1.),lim=L,tforce=.075); search(f'set B, any knee or yaw limiter wide open, {q}',CS,k,S,mask=B_,jam=((1,2),1.),lim=L,tforce=.075); search(f'set A, V3 stuck open, {q}',CS,k,S,mask=A_,jam=((0,),2.),lim=L,tforce=.075)
                    if d>10: search(f'set A, LV1 and LV3 open (172 l/min), landing at 100 %, {q}',P(d,m,1.,'landed'),k,S,mask=A_,vals=(0.,1.,-1.),lim=lim(k,172.),tforce=.075); search(f'both holding stages of a leg stuck open 0.3 s, set A, {q}',CS,k,S,legs='one',mask=A_,lim=L,tforce=.3)
    json.dump(O,open(HERE/f'rc4_{part}.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
