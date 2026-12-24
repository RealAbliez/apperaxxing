"""Review E, Recheck 1, second part. usage: check_rc2.py part. Parts: walk (margins and foot loads at 10 deg, body levelled by 5 deg or parallel; 80 t on 25 deg; wrong but consistent body motion), speed (highest speed on 10 deg from the flow limits),
free (every full-speed command on the landing leg, motion trip alone), v3 (bypass V3 with package B's caps, and uncapped 480 l/min). Writes rc2_<part>.json"""
import sys,json,itertools; import own_gait,check_rc1; from check_rc1 import *
part=sys.argv[1]; O=check_rc1.O; FS=json.load(open(HERE.parents[1]/'D_cockpit_safety/frame_study.json')); CG0=own_gait.CG.copy()
def body(ky=None):
    if ky: q=FS[ky]['stab']['with frame']; own_gait.CG=np.array(q['centre'],float); return q['mass_kg']
    own_gait.CG=CG0.copy(); return MASS
AZ=range(0,360,15)
if part=='walk':
    def row(nm,mk,n0,n1,W,acc=.05):
        own_gait.ACC=acc; f=own_gait.sweep.__globals__; f['ACC']=acc; o=own_gait.sweep.__wrapped__(mk,n0,n1,W) if hasattr(own_gait.sweep,'__wrapped__') else own_gait.sweep(mk,n0,n1,W); f['ACC']=.05; O[nm]=o; print(f"{nm:80s} stand {o['stand']:.2f} lost {o['lost']:.2f} foot {o['foot']/1.3:.0f} / {o['foot_lost']:.0f} depth {o['range']['depth']} reach {o['range']['reach']} {o['lost_at']}",flush=True)
    import own_gait as og
    m0=og.margin
    for tag,ky in (('76.5 t',None),('80 t, 4.2 t frame','4 t'),('80 t, 5.3 t frame','5 t')):
        m=body(ky); W=m*G/1e3; print(tag,m,og.CG)
        for lev,nl in ((5.,'body levelled by 5 deg'),(0.,'body parallel')):
            for d in (10,):
                mk=lambda **k:[Gait(PAIR,1.1,deg=d,az=a,sig=SIGP,lev=lev,**k) for a in AZ]
                row(f'{tag}, {d} deg, {nl}, pairs ahead',mk(),4,8,W); row(f'{tag}, {d} deg, {nl}, start and stop',mk(start=True)+mk(end=12),0,12,W)
                row(f'{tag}, {d} deg, {nl}, sideways',[Gait(PAIR,.5,90,deg=d,az=a,sig=SIGP,lev=lev) for a in AZ],4,8,W)
        kw=dict(deg=25,sig=.61,shift=.16,lev=4.); row(f'{tag}, 25 deg, ahead, uphill shift 0.16',[Gait(W1,1.,az=a,**kw) for a in AZ],8,16,W); row(f'{tag}, 25 deg, start and stop',[Gait(W1,1.,az=a,start=True,**kw) for a in AZ]+[Gait(W1,1.,az=a,end=24,**kw) for a in AZ],0,24,W)
    body(); W=MASS*G/1e3; print('wrong but consistent body motion: offset 0.06 m + coast at up to twice the speed, lean 1 deg more')
    for nm,mk,n0,n1,v in (('level',[Gait(PAIR,1.1,sig=SIGP)],4,8,.26),('10 deg levelled',[Gait(PAIR,1.1,deg=10,az=a,sig=SIGP) for a in AZ],4,8,.26),('10 deg parallel',[Gait(PAIR,1.1,deg=10,az=a,sig=SIGP,lev=0.) for a in AZ],4,8,.26),('25 deg',[Gait(W1,1.,az=a,deg=25,sig=.61,shift=.16,lev=4.) for a in AZ],8,16,.11)):
        st=lo=9.; f1=f2=0.
        for g in mk:
            for t,up,la in g.events(n0,n1):
                if la: continue
                p=g.pose(t,up); F=p['F']; h=p['c'][2]-F[:,2].mean(); e=.06+2*v*.075+h*math.radians(1.)
                for a in range(0,360,30):
                    c=p['c']+np.r_[e*math.cos(math.radians(a)),e*math.sin(math.radians(a)),0]; st=min(st,margin(F,c)-ERR); N=share(F,c,W); f1=max(f1,N.max() if N is not None else 9e9)
                    for j in range(len(F)): K_=np.delete(F,j,0); lo=min(lo,margin(K_,c)-ERR); N=share(K_,c,W); f2=max(f2,N.max() if N is not None else 9e9)
        O['wrong motion '+nm]=[st,lo,f1,f2]; print(f'  {nm}: standing {st:.2f}, one more leg lost {lo:.2f} m, foot {f1:.0f} / {f2:.0f} kN')
if part=='speed':
    LEVl=lambda h:limits('level',tol=.95,hip=h)
    def vmax(lev,d,h,trim,kind='level',S=1.1,order=PAIR,sig=SIGP,shift=0.,dirn=0,plane='ground',azs=AZ):
        vx,vr,_=limits(kind,tol=.95,hip=h); b=(9.,)
        for a in azs:
            g=Gait(order,S,dirn,deg=d,az=a,sig=sig,lev=lev,shift=shift)
            for t in np.arange(8,8+g.N,.1):
                k=int(t)%g.N; up=order[k] if t-int(t)<sig else (); p=g.pose(float(t),up); E=ground(d,a)[1]; q=E if plane=='ground' else p['R']; e=q[:,0] if dirn==0 else q[:,1]
                for j,i in enumerate(p['ids']):
                    age=(t-g.k0[i]-sig)%g.N; 
                    if age<.1 or age>g.N-sig-.1: continue      # just landed, about to lift
                    J=p['R']@legkin(p['B'][j],i)[0]; w=np.linalg.solve(J,-e); z=np.linalg.solve(J,p['R'][:,2]*trim)
                    for x in range(3):
                        lim=vx[x] if w[x]>0 else vr[x]; v=(lim-abs(z[x]))/abs(w[x]); 
                        if v<b[0]: b=(float(v),'hip knee yaw'.split()[x],a,round(float(t),1),IDS[i])
        return b
    for nm,k in (('level ahead',dict(lev=5,d=0,azs=(0,))),('10 deg ahead, body levelled 5 deg, path along the ground',dict(lev=5,d=10)),('the same, path along the body plane (package E)',dict(lev=5,d=10,plane='body')),('10 deg ahead, body levelled 2.5 deg',dict(lev=2.5,d=10)),('10 deg ahead, body parallel to the ground',dict(lev=0,d=10)),('8 deg ahead, body levelled 5 deg',dict(lev=5,d=8)),
        ('10 deg sideways, body parallel',dict(lev=0,d=10,dirn=90,S=.5)),('10 deg sideways, body levelled 5 deg',dict(lev=5,d=10,dirn=90,S=.5)),('25 deg ahead, levelled 5 deg, path along the ground',dict(lev=5,d=25,kind='slope',S=1.,order=W1,sig=.61,shift=.2)),('25 deg sideways, levelled 5 deg',dict(lev=5,d=25,kind='slope',S=.5,order=CRAB,sig=.61,shift=.2,dirn=90))):
        r={h:[vmax(h=h,trim=tr,**k) for tr in (0.,.005)] for h in (26.,38.)}; O[nm]=r; print(f"{nm:62s} hip 26: {r[26.][0][0]:.3f} / {r[26.][1][0]:.3f}   hip 38: {r[38.][0][0]:.3f} / {r[38.][1][0]:.3f}   {r[26.][1][1:]}",flush=True)
if part=='free':
    X27=[np.array(x,float) for x in itertools.product((0,1,-1),repeat=3)]
    for kind,az in (('level',range(0,360,45)),('slope',range(0,360,45))):
        for pre in (0.,.5,.9):
            CS=poses(kind,only='landed',pre=pre,az=az); n=bad=0; w=(0,); pb=set(); sev={}; w105=0
            for i,c in enumerate(CS):
                for j in [j for j in range(c['n']) if c['landed'][j]>0]:
                    for x in X27:
                        cm=np.zeros((c['n'],3)); cm[j]=x; r=run(c,cm,kind,trip=trips(kind)); n+=1; s=r[3].max()
                        if s>373 or r[2].max()>463: bad+=1; pb.add(i); k_=''.join('n+-'[int(v)] for v in x); sev[k_]=sev.get(k_,0)+1; w105=max(w105,run(c,cm,kind,trip=trips(kind),tforce=.105)[3].max())
                        if s>w[0]: w=(round(float(s)),round(float(r[2].max())),c['nm'],c['deg'],c['az'],c['t'],IDS[c['ids'][j]],x.tolist(),round(float(r[0]),3),int(r[1]),IDS[c['ids'][int(r[3].argmax())]],round(float(r[6])*1e3))
            O[f'{kind} {pre}']=dict(runs=n,over=bad,poses_over=len(pb),poses=len(CS),worst=w,commands=sev,with_105=float(w105)); print(f'{kind}, landing leg at {pre*100:.0f} %: {bad} of {n} over, in {len(pb)} of {len(CS)} poses; worst {w}; commands {sev}; the same with a 105 ms stop {w105:.0f}',flush=True)
if part=='v3':
    q=lambda x:x*lm/(2*AbH); S=6.
    for m,qn in ((MASS,'76.5 t'),(80000.,'80 t')):
        for k,kn in (('level','level and 10 deg'),('slope','25 deg')):
            for pre in (0.,.9,1.):
                CS=poses(k,m,pre=pre,only='landed'); t=f' {pre*100:.0f} %, {qn}, {kn}'
                for lab,La,u in (('caps at +10 %, 186 l/min',186.,0.),('one cap jammed open, up to 290 l/min',178.,290.),('no caps, up to 480 l/min',178.,480.)): search(f'set A, landing leg, {lab},{t}',CS,k,S/2,mask=A_,vals=(0.,1.,-1.),lim=limits(k,land=La/1.05),uncap=q(u),**BUS)
            CS=poses(k,m); [search(f'set A, V3 stuck open, {lab}, {qn}, {kn}',CS,k,S,mask=A_,jam=((0,),2.),lim=limits(k,land=La/1.05),uncap=q(u),**BUS) for lab,La,u in (('caps at +10 %, 186 l/min',186.,0.),('no caps, up to 480 l/min',178.,480.))]
json.dump(O,open(HERE/f'rc2_{part}.json','w'),indent=1,default=float)
if part=='par':      # body parallel to the ground on 10 deg: wind, and the fault runs in that pose
    f=own_gait.sweep.__globals__
    for tag,ky in (('76.5 t',None),('80 t, 4.2 t frame','4 t')):
        W=body(ky)*G/1e3
        for w,acc in (('calm',.05),('wind 20 m/s',.05+float(sys.argv[2]))):
            f['ACC']=acc; f['margin'].__defaults__=(acc,); o=own_gait.sweep([Gait(PAIR,1.1,deg=10,az=a,sig=SIGP,lev=0.,start=True) for a in AZ]+[Gait(PAIR,1.1,deg=10,az=a,sig=SIGP,lev=0.) for a in AZ],0,8,W); O[f'{tag} {w}']=o; print(f"10 deg, body parallel, {tag}, {w}: standing {o['stand']:.2f}, lost {o['lost']:.2f} m, foot {o['foot']/1.3:.0f} / {o['foot_lost']:.0f} kN",flush=True)
    f['ACC']=.05; f['margin'].__defaults__=(.05,); body(); k='level'; tr=trips(k)
    for m in (MASS,80000.):
        def P10(pre,only=None):
            out=[]
            for a in range(0,360,45):
                for nm,g,n0,n1 in (('ahead',Gait(PAIR,1.1,deg=10,az=a,sig=SIGP,lev=0.),4,8),('start',Gait(PAIR,1.1,deg=10,az=a,sig=SIGP,lev=0.,start=True),0,3)):
                    for t,up,la in g.events(n0,n1):
                        if only and not la: continue
                        p=g.pose(t,up); c=case(p,m*G/1e3,200,la,vel=np.r_[p['R']@np.array([.26,0,0]),0,0,0],pre=pre)
                        if c: c.update(nm=nm,deg=10,az=a,t=round(t,2),up='+'.join(up),mass=m,la=la); out.append(c)
            return out
        q_=f', body parallel, 10 deg, {m/1e3:g} t'; CS=P10(0.); La=limits(k,land=186/1.05)
        search('set A'+q_,CS,k,5.,mask=A_,lim=La,**BUS); search('set B'+q_,CS,k,8.,mask=B_,**BUS); search('commands the check lets through'+q_,CS,k,8.,vals=(0.,1.,-1.),trip=tr,**BANDK); search('set B, any knee or yaw limiter wide open'+q_,CS,k,8.,mask=B_,jam=((1,2),1.),**BUS); search('set A, V3 stuck open, capped'+q_,CS,k,5.,mask=A_,jam=((0,),2.),lim=La,**BUS); search('set A, landing leg at 100 %, capped'+q_,P10(1.,1),k,4.,mask=A_,vals=(0.,1.,-1.),lim=La,**BUS)
    json.dump(O,open(HERE/f'rc2_{part}.json','w'),indent=1,default=float)
