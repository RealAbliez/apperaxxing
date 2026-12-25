"""Review E, Recheck 2: commands that pass every line of the new check table but ask for more speed than the limiters give, so the cylinders of a leg (or the legs among each other) no longer move together. The check looks at the request, not at what the limiters allow; no speed limit is in the table (report.md, section 3).
Second layer compares each leg with its accepted command. usage: check_rc5.py part [seconds]. Parts: down (landing foot straight down at a given speed), body (all standing feet follow one body motion at a given speed). Writes rc5_<part>.json"""
import sys,json; from check_rc4 import *
KNF=49*lm/ArK*1.05
def ask(c,kind,vd=None,body=None,x=None,frac=.10,ts=1e9,T=2.5,trip=True,under=0.,wide=True,sat=True):
    """vd: down speed asked of the landing foot, m/s. body: wrong body motion on top of the plan (6 numbers). x: other small commands inside the check (n,3)"""
    n=c['n']; X=np.zeros((n,6)); x=np.zeros((n,3)) if x is None else x
    for j in range(n):
        Ji=np.linalg.inv(c['J'][j]); y=x[j].copy(); y[:2]/=max(1,math.hypot(y[0],y[1])); w=np.zeros(3)
        if body is not None: w=-(body[:3]+np.cross(body[3:],c['rf'][j]))
        if c['landed'][j]>0: v=vd or 0.; X[j,3:]=Ji@(-c['U']*v+w); X[j,:3]=Ji@(c['TT']@y[:2]*(.010+frac*v))
        else: X[j,3:]=Ji@(c['U']*y[2]*.015+w); X[j,:3]=Ji@(c['TT']@y[:2]*.010)
    return run(c,np.full((n,3),3.),kind,lim=lim(kind),trip=trips(kind) if trip else None,X=X,rule=(20. if body is None else 1e6,ts,1e9,KNF),T=T)
def scan(nm,CS,kind,make,secs,seed=1,refine=True):
    """every case in turn over all poses, then the worst few refined with small commands to the other feet"""
    t0=time.time(); W=[]; st=[0,0,0]; runs=0; over=set()
    for i,c in enumerate(CS):
        for lab,kw in make(c):
            r=ask(c,kind,**kw); runs+=1; q=(float(r[3].max()),float(r[2].max())); W.append((max(q[0]/373,q[1]/463),i,lab,kw,q,round(float(r[0]),3),int(r[1]))); 
            if W[-1][0]>1: over.add(i)
    W.sort(key=lambda z:-z[0]); w=W[0]; c=CS[w[1]]; o=dict(settled_kN=round(max(z[4][0] for z in W)),peak_kN=round(max(z[4][1] for z in W)),runs=runs,over=sum(z[0]>1 for z in W),poses_over=len(over),poses=len(CS),worst=[w[2],c['nm'],c['deg'],c['az'],c['t'],c['up'],w[5],w[6]])
    rg=np.random.default_rng(seed); b=0
    if refine:
        for z in W[:12]:
            c=CS[z[1]]; x=np.zeros((c['n'],3)); s=z[0]
            if time.time()-t0>secs: break
            for j in rg.permutation(c['n']):
                for a in range(3):
                    for v in (-1.,1.,0.):
                        y=x.copy(); y[j,a]=v; r=ask(c,kind,x=y,**z[3]); q=(float(r[3].max()),float(r[2].max())); k=max(q[0]/373,q[1]/463)
                        if k>s: s=k; x=y; o['with_small_commands']=max(o.get('with_small_commands',(0,0)),(round(q[0]),round(q[1])))
    O[nm]=o; print(f"{nm:70s} {o['settled_kN']}/{o['peak_kN']} over {o['over']}/{runs}, poses {o['poses_over']}/{len(CS)}; with small commands {o.get('with_small_commands')}; {o['worst']}",flush=True)
if __name__=='__main__':
    part=sys.argv[1]; S=float(sys.argv[2]) if len(sys.argv)>2 else 8.; T0=time.time()
    if part=='down':
        for m,d in ((80000.,0),(80000.,10),(80000.,25),(76500.,10),(76500.,25)):
            for pre in (0.,.5,.9):
                CS=P(d,m,pre,'landed'); k=KND(d); sd=((0,0),(1,0),(-1,0),(0,1),(0,-1))
                for v in (.08,.15,.3,.6): 
                    def mk(c): 
                        o=[]
                        for a,b in sd: x=np.zeros((c['n'],3)); x[c['landed']>0,0]=a; x[c['landed']>0,1]=b; o.append((f'side {a},{b}',dict(vd=v,x=x)))
                        return o
                    t_=f'{d} deg, {m/1e3:g} t, foot at {pre*100:.0f} %, asked {v} m/s down'; W=mk; scan_=lambda: scan(t_,CS,k,W,S,refine=False); scan_()
    if part=='body':
        for d in (0,10,25):
            CS=[c for c in P(d,80000.,0.)][::3 if d==25 else 1]; k=KND(d); 
            for sp in (.1,.3,.6):
                def mk(c):
                    E_=np.eye(3); return [(f'body {a}',dict(body=np.r_[(c['TT'][:,0]*math.cos(a)+c['TT'][:,1]*math.sin(a))*sp,0,0,0],vd=0.)) for a in np.arange(0,2*math.pi,math.pi/4)]+[(f'yaw {s}',dict(body=np.r_[0,0,0,c['U']*s*sp/6.],vd=0.)) for s in (1,-1)]
                scan(f'one body motion, {sp} m/s too fast, {d} deg, 80 t',CS,k,mk,S,refine=False)
    json.dump(O,open(HERE/f'rc5_{part}.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
if __name__=='__main__' and part=='both':      # fast straight-down command to the landing feet with small commands inside the check to the others, searched
    O.clear()
    for m,d in ((80000.,0),(80000.,10),(78000.,10),(76500.,10),(80000.,25)):
        for pre in (0.,.5,.9):
            CS=P(d,m,pre,'landed'); k=KND(d); W=sorted(((float(ask(c,k,vd=.3)[3].max()),i) for i,c in enumerate(CS)),reverse=True)[:10]; b=(0,0,0,None); nr=over=0; rg=np.random.default_rng(2)
            t0=time.time()
            for s0,i in W:
                c=CS[i]; n=c['n']
                for st in range(3):
                    if time.time()-t0>S: break
                    x=np.where(rg.random((n,3))<.6*st/2,rg.choice([-1.,1.],(n,3)),0.); best=0
                    for _ in range(2):
                        up=False
                        for j in rg.permutation(n):
                            for a in range(3):
                                for v in (-1.,0.,1.):
                                    y=x.copy(); y[j,a]=v; r=ask(c,k,vd=.3,x=y,ts=.3 if d>10 else 1e9); nr+=1; q=(float(r[3].max()),float(r[2].max())); g=max(q[0]/373,q[1]/463); over+=g>1
                                    if g>best+1e-4: best=g; x=y; up=True
                                    if q[0]>b[0]: b=(q[0],max(b[1],q[1]),float(r[0]),[c['nm'],c['az'],c['t'],c['up'],IDS[c['ids'][int(r[3].argmax())]],y.astype(int).tolist(),int(r[1])])
                                    if q[1]>b[1]: b=(b[0],q[1],*b[2:])
                        if not up: break
            O[f'{d} deg {m/1e3:g} t {pre}']=dict(settled=b[0],peak=b[1],runs=nr,over=over,worst=b[3]); print(f'{d} deg, {m/1e3:g} t, foot at {pre*100:.0f} %: fast down plus small commands {b[0]:.0f}/{b[1]:.0f}, over in {over} of {nr}; {b[2]:.3f} {b[3]}',flush=True)
    json.dump(O,open(HERE/'rc5_both.json','w'),indent=1,default=float)
