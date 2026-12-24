"""Review E: search for the worst gait computer fault with my own model (own_dyn.py). Limits: 373 kN settled, 463 peak, 30 mm sink.
usage: check_sf02b.py part [seconds]. Parts: base, single, mass80, sensors, time, ground. Writes sf02b_own_<part>.json"""
import sys,json,time,pathlib; from own_dyn import *
part=sys.argv[1]; LIMT=float(sys.argv[2]) if len(sys.argv)>2 else 60.; O={}; HERE=pathlib.Path(__file__).parent
def poses(kind,mass=MASS,kg=200,az=range(0,360,45),fric=True,imb=None,which='all',likeE=False):
    """dynamic cases over every instant of the released gaits. kind level: 0 and 10 deg pairs. slope: 25 deg single legs at the 21 deg lean and 0.16 m shift trips"""
    W=mass*G/1e3; out=[]
    if kind=='level':
        L=[]
        for d,A in ((0,(0,)),(10,az)):
            for a in A:
                k=dict(deg=d,az=a,sig=SIGP)
                L+=[('ahead',Gait(PAIR,1.1,**k),4,8),('sideways',Gait(PAIR,.5,90,**k),4,8),('turning',Gait(PAIR,0,turn=6,**k),0,4),('start',Gait(PAIR,1.1,start=True,**k),0,3),('stop',Gait(PAIR,1.1,end=12,**k),9,12)]
    else:
        L=[]
        for a in az:
            k=dict(deg=25,az=a,sig=.61,shift=.16,lev=4.)
            L+=[('ahead',Gait(W1,1.,**k),8,16),('sideways',Gait(CRAB,.5,90,**k),8,16),('turning',Gait(TURN,0,turn=6,**k),0,8),('start',Gait(W1,1.,start=True,**k),0,5)]
    for nm,g,a,b in L:
        if which!='all' and nm not in which: continue
        for t,up,la in g.events(a,b):
            p=g.pose(t,up); c=case(p,W,kg,la,likeE=likeE,fric_plane=fric,imb=None if imb is None else imb.normal(0,15,8))
            if c is None: continue
            c.update(nm=nm,deg=g.deg,az=g.az,t=round(t,2),up='+'.join(up) or ('landed '+'+'.join(la) if la else 'all down'),p=p); out.append(c)
    return out
def after(c,r):
    q=r[5]; c2=c['c']+np.array([q[0],q[1],q[2]]); return margin(c['F'],c2)-ERR
def ev(c,x,kind,**k):
    r=run(c,x,kind,**k); return r,r[3].max()
def search(nm,CS,kind,secs,own=True,shares=(1.,),blind=None,seed=1,nr=14,osc=(0.,),switch=False,only=None,**k):
    """random start, then change one cylinder command at a time while it gets worse"""
    rg=np.random.default_rng(seed); t0=time.time(); st=dict(runs=0,settled=0.,peak=0.,sink=0.,travel=0.,slip=0.,horiz=0.,over=0,open=0,late=0.,cases=0,rnd=0,rover=0); at={}; sh=[]; order=rg.permutation(len(CS)); low=9.
    vals=[0.]+[s*q for q in shares for s in (1,-1)]
    def one(c,x,o_,sw,x2):
        nonlocal low
        kk=dict(k); 
        if blind is not None:
            r=run(c,x,kind,osc=o_,sw=sw,cmd2=x2,**kk); se=np.ones((c['n'],2)); w=int(np.argmax(r[2]-c['Nex'])) if blind[0]=='worst' else 0
            if blind[0]=='worst': se[w]=blind[1]
            else: se[:]=blind[1]
            kk['seen']=se
        r=run(c,x,kind,osc=o_,sw=sw,cmd2=x2,**kk); st['runs']+=1
        for key,v in (('settled',r[3].max()),('peak',r[2].max()),('sink',r[4]*1e3),('travel',r[6]*1e3),('slip',r[7]*1e3),('horiz',r[9])):
            if v>st[key]: st[key]=v; at[key]=[c['nm'],c['deg'],c['az'],c['t'],c['up'],['%s%s%s'%tuple('-0+'[int(np.sign(u))+1] for u in y) for y in x],round(float(v),1),dict(trip_ms=round(r[0]*1e3) if r[0]>=0 else None,cause=int(r[1]))]
        st['over']+=int(r[3].max()>373 or r[2].max()>463)
        if r[0]<0 and np.abs(x).max()>0: st['open']+=1
        elif r[0]>=0: sh.append(r[0]*1e3)
        return r
    while time.time()-t0<secs:
        c=CS[order[st['cases']%len(CS)]]; st['cases']+=1; n=c['n']; best=None; o_=osc[rg.integers(len(osc))]
        for _ in range(nr):
            w=rg.random((n,3))<rg.uniform(.2,1); x=rg.choice(vals,(n,3))*w
            if not own: s=rg.integers(-1,2,n)*(rg.random(n)<rg.uniform(.1,1)); x=np.stack([s,s,rg.integers(-1,2,n)*(rg.random()<.6)],1).astype(float)     # package E's set: both cylinders lower or both push
            if only is not None: x=x*np.array(only,float)
            sw=rg.uniform(.02,.4) if switch else 1e9; x2=(rg.choice(vals,(n,3)) if switch else x)
            r=one(c,x,o_,sw,x2); st['rnd']+=1; st['rover']+=int(r[3].max()>373 or r[2].max()>463)
            if best is None or r[3].max()>best[0]: best=[r[3].max(),x,sw,x2,r]
        for _ in range(2):
            better=False
            for j in rg.permutation(n):
                for a in ((0,1,2) if own else (0,2)):
                    if only is not None and not only[a]: continue
                    for v in vals:
                        y=best[1].copy()
                        if not own and a==0: y[j,:2]=v
                        else: y[j,a]=v
                        if (y==best[1]).all(): continue
                        r=one(c,y,o_,best[2],best[3] if switch else y)
                        if r[3].max()>best[0]+.1: best=[r[3].max(),y,best[2],best[3] if switch else y,r]; better=True
            if not better: break
        low=min(low,after(c,best[4]))
    r=dict(runs=st['runs'],poses=min(st['cases'],len(CS)),of=len(CS),settled_kN=round(st['settled']),peak_kN=round(st['peak']),sink_mm=round(st['sink'],1),travel_mm=round(st['travel']),foot_slip_mm=round(st['slip']),horizontal_foot_kN=round(st['horiz']),share_of_random_faults_over=round(st['rover']/max(1,st['rnd']),4),never_tripped=st['open'],fault_to_trip_ms_median_max=[round(float(np.median(sh))),round(max(sh))] if sh else None,lowest_margin_m=round(low,2),worst=at); O[nm]=r
    print(f"{nm:66s} {'ok  ' if r['settled_kN']<=373 and r['peak_kN']<=463 and r['sink_mm']<=30 else 'OVER'} settled {r['settled_kN']} peak {r['peak_kN']} sink {r['sink_mm']} travel {r['travel_mm']} slip {r['foot_slip_mm']} horiz {r['horizontal_foot_kN']} random over {r['share_of_random_faults_over']} open {st['open']} trip {r['fault_to_trip_ms_median_max']} margin {r['lowest_margin_m']} runs {st['runs']} poses {r['poses']}/{len(CS)} {at['settled']}",flush=True)
T0=time.time()
if part=='like':
    LV=poses('level',likeE=True); SL=poses('slope',likeE=True); search("package E's simplifications and fault set, level and 10 deg, rock",LV,'level',LIMT/2,own=False); search("package E's simplifications and fault set, 25 deg, rock",SL,'slope',LIMT/2,own=False)
elif part=='base':
    LV=poses('level'); SL=poses('slope'); print(len(LV),len(SL),time.time()-T0); s=LIMT/6
    search("level and 10 deg, package E's fault set, rock",LV,'level',s,own=False); search('level and 10 deg, each cylinder on its own, rock',LV,'level',2*s)
    search("25 deg, package E's fault set, rock",SL,'slope',s,own=False); search('25 deg, each cylinder on its own, rock',SL,'slope',2*s)
elif part=='level2':
    LV=poses('level'); s=LIMT/2; search("level and 10 deg, package E's fault set, rock, seed 2",LV,'level',s,own=False,seed=2); search('level and 10 deg, each cylinder on its own, rock, seed 2',LV,'level',s,seed=2)
elif part=='ground':
    s=LIMT/6
    for kg,nm in ((48,'floor'),(19,'rubble')): LV=poses('level',kg=kg); search(f'level and 10 deg, each cylinder on its own, {nm}',LV,'level',s)
    LV=poses('level'); 
    for mu in (.5,.9): search(f'level and 10 deg, each cylinder on its own, rock, friction {mu}',LV,'level',s,mu=mu)
    LV=poses('level',imb=np.random.default_rng(5)); search('level and 10 deg, rock, feet share the load up to 30 kN unevenly at the start',LV,'level',s)
    SL=poses('slope',kg=19); search('25 deg, each cylinder on its own, rubble',SL,'slope',s)
elif part=='sensors':
    LV=poses('level'); s=LIMT/4
    search('level and 10 deg, MOVEMENT HALF ALONE: every load signal frozen in both sets',LV,'level',s,blind=('all',(1,0)))
    search('level and 10 deg, LOAD HALF ALONE: every angle frozen in both sets',LV,'level',s,blind=('all',(0,1)))
    search('level and 10 deg, loads of the worst leg frozen in both sets',LV,'level',s,blind=('worst',(1,0)))
    search('level and 10 deg, angles of the worst leg frozen in both sets',LV,'level',s,blind=('worst',(0,1)))
elif part=='time':
    LV=poses('level'); s=LIMT/5
    search('level and 10 deg, commands that swing to and fro, 2 to 10 Hz',LV,'level',s,osc=(2.,3.,4.,5.,6.,7.,8.,10.))
    search('level and 10 deg, two different commands one after the other',LV,'level',s,switch=True)
    search('level and 10 deg, part speeds 0.25, 0.5, 1',LV,'level',s,shares=(.25,.5,1.))
    SQ=[c for c in LV if c['up']=='all down']; search('square or all eight feet down, level and 10 deg',SQ,'level',s)
    LA=[c for c in LV if c['up'].startswith('landed')]; search('landing test, level and 10 deg',LA,'level',s)
elif part=='fix':
    LV=poses('level'); s=LIMT/6; tb=trips('level'); 
    def T(**k):
        x=tb.copy(); 
        for a,b in k.items(): x[dict(band=2,pred=3,move=0,ysp=7,ymm=8)[a]]=b
        return x
    def LM(sc,land=170,yaw=59e-3): vx,vr,vl=limits('level',scale=sc); vx=vx.copy(); vr=vr.copy(); vx[2]=vr[2]=yaw*1.05; return vx,vr,land*lm/(2*AbH)*1.05
    search('fix: press-down 100 l/min',LV,'level',s,lim=LM(1.,100)); search('fix: band 40, predicted 60 kN',LV,'level',s,trip=T(band=40.,pred=60.)); search('fix: valves shut in 50 ms',LV,'level',s,chain=.05)
    search('fix: yaw 22 mm/s as on slopes',LV,'level',s,lim=LM(1.,170,22e-3),trip=np.r_[tb[:7],[.125,.005],tb[9:]]); search('fix: all limits x 0.7',LV,'level',s,lim=LM(.7,119,41e-3)); search('fix: limits x 0.7, band 40 / 60, 50 ms',LV,'level',s,lim=LM(.7,119,41e-3),trip=T(band=40.,pred=60.),chain=.05)
elif part=='fix2':
    LV=poses('level'); s=LIMT/3; tb=trips('level'); tf=np.r_[40*0+tb[:2],[40.,60.],tb[4:7],[.125,.005],tb[9:]]; 
    def LM(land,yaw): vx,vr,vl=limits('level'); vx=vx.copy(); vr=vr.copy(); vx[2]=vr[2]=yaw*1.05; return vx,vr,land*lm/(2*AbH)*1.05
    search('fix: yaw 22 mm/s, band 40 / 60 kN',LV,'level',s,lim=LM(170,22e-3),trip=tf); search('fix: yaw 22 mm/s, band 40 / 60 kN, press-down 100 l/min',LV,'level',s,lim=LM(100,22e-3),trip=tf); search('fix: the same, valves in 60 ms',LV,'level',s,lim=LM(100,22e-3),trip=tf,chain=.06)
elif part=='slow':
    print('all standing legs lowered together by the hips, share of the limit speed; does anything trip, and how far has the body gone down'); W=MASS*G/1e3
    for kind,CS in (('level',poses('level')),('slope',poses('slope'))):
        CS=[c for c in CS if not c['up'].startswith('landed')][::40]; vx,vr,vl=limits(kind)
        for sh in (.15,.25,.35,.5,.75,1.):
            T_=5.; o=[]
            for c in CS:
                # hip speed shares chosen leg by leg so that every foot goes down at the same rate, the slowest leg at the named share
                g=np.array([abs(c['J'][j][:,0]@c['U']) for j in range(c['n'])]); v=sh*vr[0]*g.min(); x=np.zeros((c['n'],3)); x[:,0]=-v/(g*vr[0]); r=run(c,x,kind,T=T_); o.append((r[0],r[1],r[4]*1e3,v*1e3))
            o=np.array(o); no=o[:,0]<0; O[f'{kind}, share {sh}']=dict(poses=len(o),never_trips_in_5_s=round(float(no.mean()),2),sink_mm_max=round(float(o[:,2].max())),foot_speed_mm_s=[round(float(o[:,3].min()),1),round(float(o[:,3].max()),1)]); print(kind,sh,O[f'{kind}, share {sh}'],flush=True)
elif part=='mass80':
    LV=poses('level',80000.); SL=poses('slope',80000.); s=LIMT/4; search("80 t, level and 10 deg, package E's fault set, rock",LV,'level',s,own=False,mass=80000.); search('80 t, level and 10 deg, each cylinder on its own, rock',LV,'level',s,mass=80000.); search("80 t, 25 deg, package E's fault set, rock",SL,'slope',s,own=False,mass=80000.); search('80 t, 25 deg, each cylinder on its own, rock',SL,'slope',s,mass=80000.)
json.dump(O,open(HERE/f'sf02b_own_{part}.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
