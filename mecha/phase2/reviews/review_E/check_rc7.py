"""Review E, Recheck 2, after the lead's addition. usage: check_rc7.py part [seconds a case]
yaw: one more leg lost on 25 deg (ground gives way under a standing foot in 0.02 s while walking, valves shut 75 ms later): 1 forces parallel to the weight, in package B's way (0.384 = tan 21 deg of the load across the leg, any direction) and in its real direction; 2 the loss itself in my dynamic model on rubble, floor and rock, yaw relief absent, at 304 bar, or 5 % low (289), shutting at 90 % of its setting.
jam: one limiter jammed open unseen plus one set fault at 80 t, limiters 28 and 44/78: standing and landing at 90 %, hip limiter passing 110, 130 and 156 l/min at 216 bar.
cap: commands no faster than the limiters allow (0.15 m/s down), small wrong commands on top: the remedy for the case of check_rc5 both.
Writes rc7_<part>.json"""
import sys,json; from check_rc5 import *
part=sys.argv[1]; S=float(sys.argv[2]) if len(sys.argv)>2 else 5.; T0=time.time(); O.clear(); TAN=math.tan(math.radians(21))
if part=='yaw':
    for m in (78000.,80000.):
        W=m*G/1e3; anyd=real=(0,); hv=[]
        for sh in (.26,.34):
            for nm,g,a,b,s,h in gaits(25,range(0,360,15),sh)[::1]:
                if nm not in ('ahead','start','stop'): continue
                for t,up,la in list(g.events(a,b))[::4]:
                    if not up: continue
                    p=ankle(g.pose(t,up),h); F,c,R=p['F'],p['c'],p['R']
                    for q in range(len(F)):
                        K_=np.delete(F,q,0); ids=[x for x in range(len(F)) if x!=q]; N=share(K_,c,W)
                        if N is None: continue
                        for i,x in enumerate(ids):
                            j0,_,rho,_t,e=legkin(p['B'][x],p['ids'][x]); ya=math.radians(legpose(p['B'][x],p['ids'][x])[0]); ar=AY*math.cos(ya)*1e5; lr=np.linalg.norm(j0[:,2]); f=N[i]*1e3
                            pr=abs(np.r_[0,0,f]@(R@j0[:,2]))/ar; an=f*math.sin(math.radians(21))*lr/ar; row=(round(pr),round(an),nm,g.az,round(t,2),IDS[p['ids'][q]]+' lost',IDS[p['ids'][x]],round(N[i]),round(rho,2),round(math.degrees(ya)))
                            if pr>real[0]: real=row
                            if an>(anyd[1] if len(anyd)>1 else 0): anyd=row
                            if N[i]>.97*350*m/80000: hv.append((pr,an))
        hv=np.array(hv); O[f'static {m/1e3:g} t']=dict(real=real,any_direction=anyd,heaviest_feet_real_max=float(hv[:,0].max()) if len(hv) else None,heaviest_any_max=float(hv[:,1].max()) if len(hv) else None)
        print(f'{m/1e3:g} t static, forces along the weight: highest real {real}; highest any-direction {anyd}; feet over {.97*350*m/80000:.0f} kN: real up to {hv[:,0].max():.0f}, any direction {hv[:,1].max():.0f}',flush=True)
    for kg in (19,48,200):
        CS=[c for c in P(25,80000.,kg=kg,az=range(0,360,30)) if not c['la'] and c['n']==7 and c['nm'] in ('ahead','start','stop','sideways','turning')][::2]
        for c in CS:      # lever 0.32 cos(yaw)
            c['J']=c['J'].copy()
            for j,i in enumerate(c['ids']): c['J'][j][:,2]/=math.cos(math.radians(legpose((c['F'][j]-c['O'])@c['R'],i)[0]))
        for lab,po in (('no relief',1e6),('relief 304',304.),('relief 289, 5 % low',289.)):
            w=[0]*7; at=None; op=0; n=0; tip=0
            for c in CS:
                for q in range(7):
                    if c['N0'][q]<20: continue
                    r=run(c,np.zeros((7,3)),'slope',lim=lim('slope'),T=2.2,lag=.024,tforce=.125,drop=(q,.6,.05,.02),rule=(0.,1e9,0.,0.,po,.9)); n+=1; k=[j for j in range(7) if j!=q]
                    if r[4]>.4: tip+=1; continue
                    v=[r[8][k,0].max(),r[3][k].max(),r[2][k].max(),r[8][k,1].max()*1e3*max(c['rho'])/ARM,r[4]*1e3 if False else r[6]*1e3,r[7]*0]
                    op+=v[3]>0
                    for i in range(5):
                        if v[i]>w[i]: w[i]=float(v[i]); at=[c['nm'],c['az'],c['t'],c['up'],IDS[c['ids'][q]]] if i==0 else at
            O[f'dynamic {kg} {lab}']=dict(yaw_peak_bar=w[0],settled=w[1],peak=w[2],foot_moves_mm_by_relief=w[3],body_mm=w[4],opened=op,cases=n,fell=tip,at=at); print(f'ground {kg} MN/m, {lab}: yaw peak {w[0]:.0f} bar, foot {w[1]:.0f}/{w[2]:.0f} kN, relief lets a foot move {w[3]:.0f} mm, body {w[4]:.0f} mm, opened in {op} of {n}, fell {tip}; {at}',flush=True)
if part=='jam':
    for d in (0,10,25):
        k=KND(d); L=lim(k); CS=P(d,80000.); CL=P(d,80000.,.9,'landed')
        for fl in (110,130,156): search(f'set A, hip limiter passes {fl}, {d} deg, 80 t',CS,k,S,mask=A_,jam=((0,),fl/110.),lim=L,tforce=.075)
        search(f'set A, landing 90 %, V3 open, hip limiter passes 130, {d} deg, 80 t',CL,k,S,mask=A_,vals=(0.,1.,-1.),jam=((0,),130/110.),lim=L,tforce=.075)
        search(f'set B, knee or yaw limiter wide open, {d} deg, 80 t',CS,k,S,mask=B_,jam=((1,2),1.),lim=L,tforce=.075); search(f'set B, landing 90 %, knee or yaw limiter wide open, {d} deg, 80 t',CL,k,S,mask=B_,jam=((1,2),1.),lim=L,tforce=.075)
        search(f'one spool with its own limiter wide open, node lies, {d} deg, 80 t',CS,k,S,legs='one',jam=((0,1,2),1.),lim=L,trip=trips(k))
if part=='cap':
    for m in (80000.,):
        for v in (.15,.18,.2,.3):
            CS=P(10,m,.9,'landed'); k='level'; W=sorted(((float(ask(c,k,vd=v)[3].max()),i) for i,c in enumerate(CS)),reverse=True)[:10]; b=(0,0); nr=ov=0; rg=np.random.default_rng(2); t0=time.time()
            for s0,i in W:
                c=CS[i]; n=c['n']
                for st in range(3):
                    if time.time()-t0>S: break
                    x=np.where(rg.random((n,3))<.3*st,rg.choice([-1.,1.],(n,3)),0.); best=0
                    for _ in range(2):
                        for j in rg.permutation(n):
                            for a in range(3):
                                for u in (-1.,0.,1.):
                                    y=x.copy(); y[j,a]=u; r=ask(c,k,vd=v,x=y); nr+=1; q=(float(r[3].max()),float(r[2].max())); ov+=q[0]>373 or q[1]>463; g=max(q[0]/373,q[1]/463); b=(max(b[0],q[0]),max(b[1],q[1]))
                                    if g>best+1e-4: best=g; x=y
            O[f'10 deg, {v}']=dict(settled=b[0],peak=b[1],runs=nr,over=ov); print(f'10 deg, 80 t, foot at 90 %, asked {v} m/s down, small commands on top: {b[0]:.0f}/{b[1]:.0f}, over {ov} of {nr}',flush=True)
json.dump(O,open(HERE/f'rc7_{part}.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
if part=='one':      # truly one spool with its own limiter wide open; every leg, cylinder and direction in every pose, no search
    if len(sys.argv)>3: O.update(json.load(open(HERE/'rc7_one.json')) if (HERE/'rc7_one.json').exists() else {})
    for m in ((76500.,80000.) if len(sys.argv)<4 else (80000.,)):
        for d in ((0,10,25) if len(sys.argv)<4 else (int(sys.argv[3]),)):
            k=KND(d); L=lim(k); CS=P(d,m)+P(d,m,.9,'landed')
            for nm,kw in (('node lies, trip only',dict(trip=trips(k))),('node reports, 105 ms',dict(trip=trips(k),tforce=.105))):
                for fl in (.01,1.,130/110.):
                    b=[0,0,None]; n=ov=0
                    for c in CS:
                        for j in range(c['n']):
                            for a in range(3 if fl==1 else 1):
                                for v in (1.,-1.):
                                    x=np.zeros((c['n'],3)); x[j,a]=v; r=run(c,x,k,lim=L,jam=(j,a,v,fl),**kw); n+=1; q=(float(r[3].max()),float(r[2].max())); ov+=q[0]>373.5 or q[1]>463.5; b[1]=max(b[1],q[1])
                                    if q[0]>b[0]: b[0]=q[0]; b[2]=[c['nm'],c['az'],c['t'],c['up'],IDS[c['ids'][j]],'hip knee yaw'.split()[a],v,round(float(r[0]),3),int(r[1])]
                    O[f'{d} {m} {nm} {fl:.2f}']=dict(settled=b[0],peak=b[1],runs=n,over=ov,at=b[2]); print(f'one spool, own limiter wide open (hip {110*fl:.0f} l/min; 1 = limiter good), {nm}, {d} deg, {m/1e3:g} t: {b[0]:.0f}/{b[1]:.0f}, over {ov} of {n}; {b[2]}',flush=True)
    json.dump(O,open(HERE/'rc7_one.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
if part=='sig':      # package B's 0.57 s transfer: 0.609 s up / 0.587 s down swing at 0.106 / 0.108 m/s
    f=og.sweep.__globals__; f['ACC']=.05; f['margin'].__defaults__=(.05,); W=80000.*G/1e3
    for nm,sg in (('E, 0.82/0.60',SIG8),('0.106 m/s, 0.57 s',.609/(.609+.57)),('0.108 m/s, 0.57 s',.587/(.587+.57))):
        kw=dict(deg=25,sig=sg,shift=.26,lev=4.); o=[og.sweep([Gait(W1,1.,az=a,**{**kw,**x}) for a in range(0,360,15)],a_,b_,W) for x,a_,b_ in ((dict(start=True),0,8),(dict(end=24),16,24))]
        O[nm]=[min(x['stand'] for x in o),min(x['lost'] for x in o),max(x['foot'] for x in o),max(x['foot_lost'] for x in o)]; print(nm,[round(x,3) for x in O[nm]],flush=True)
    json.dump(O,open(HERE/'rc7_sig.json','w'),indent=1,default=float)
