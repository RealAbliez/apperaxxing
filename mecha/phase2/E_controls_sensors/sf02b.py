"""Package E, SF02b: what a wrong command to the standing legs does to the machine (repair 2, after review E). Model: fault_model.py. Usage: sf02b.py part [seconds a case, default 35] [text: only cases with it in the name, the others are kept]. Four processes.
Parts: jam (a jammed limiter as well), old (the design review E failed, and the new one without its checks), gate (new design, 76.5 t), mass80 (the same at 80 t), rest (sensitivities, 80 t). At 35 s a case about 16, 5, 9, 9 and 24 minutes. Writes sf02b_<part>_results.json.
Search: random sets of cylinder commands per pose, then one cylinder at a time changed while the settled load or the peak grows; four seeds side by side must agree. Worst cases found, not proven maxima.
Limits: 373 kN settled, 463 kN peak, 30 mm loss of height."""
import json,multiprocessing as mp; from fault_model import *
O={}; LIM_=(373,463,30); FILT=''
OLD=lambda k: np.array([.006,.020,60,90,math.radians(1),.37 if k=='level' else .175,0,70,45])
NEW=np.array([.008,.008,60,90,math.radians(1),.06,.020,70,45.])      # leg against its accepted command, foot loads, lean and height from the leg angles, body off its path
WIDE=np.array([.010,.008,90,130,math.radians(1),.06,.020,100,100.])      # level and 10 deg only: fewer false stops
BUS=.075      # s: wrong frame on the valve bus to valves shut. Bus and task 10 + 5, output 2, pilot 15, seat 40 (package B's own limit): 72, rounded up
SPOOL=.105    # s: a spool that does not follow its command: status frame 20, two readings 10 more, then as above
def score(r): return max(r[3].max()/373,r[2].max()/463)
def hunt1(a):
    CS,kind,secs,seed,opt=a; rg=np.random.default_rng(seed); k=dict(opt); legs=k.pop('legs',None); trim=k.pop('trim',None); vals=k.pop('vals',(0.,1.,-1.,2.)); blind=k.pop('blind',None); stk=k.pop('stick',False); oscs=k.pop('osc',(0.,)); two=k.pop('two',False); only=k.pop('only',None); nr=k.pop('nr',10); single=k.pop('single',False)
    t0=time.time(); st=dict(runs=0,settled=0.,peak=0.,sink=0.,shift=0.,slip=0.,lean=0.,margin=9.,over=0,rnd=0); at={}; order=rg.permutation(len(CS)); ic=0; seen_=set()
    def one(c,x,o,y,mask,jam=None):
        n=c['n']; kk=dict(k); X=None; md=x
        if trim is not None: y3=np.where(np.abs(x)>1,0,x); X=np.stack([np.r_[np.linalg.solve(c['J'][j],[y3[j,0]*trim[0],y3[j,1]*trim[0],0]),np.linalg.solve(c['J'][j],[0,0,y3[j,2]*trim[1]])] for j in range(n)]); md=np.full((n,3),3.)
        if stk:
            r=run(c,md,kind,X=X,Y=y,osc=o,stuck=(*jam,stk[1]),**kk)
        else:
            if blind:
                r=run(c,md,kind,X=X,Y=y,osc=o,**kk); se=np.ones((n,2)); w=int(np.argmax(r[2]-c['Nex'])); se[w if blind[0]=='worst' else slice(None)]=blind[1]; kk['seen']=se
            r=run(c,md,kind,X=X,Y=y,osc=o,**kk)
        st['runs']+=1; m=left(c,r)
        for key,v in (('settled',r[3].max()),('peak',r[2].max()),('sink',r[4]*1e3),('shift',r[5]*1e3),('slip',r[7]*1e3),('lean',math.degrees(r[6])),('margin',m)):
            if (v<st[key] if key=='margin' else v>st[key]): st[key]=float(v); at[key]=[c['nm'],round(float(c['t']),1),[''.join({0.:'n',1.:'+',-1.:'-',2.:'0'}.get(float(u),'?') for u in q) for q in x],[round(float(r[0]),3),int(r[1])]]
        st['over']+=int(r[3].max()>373 or r[2].max()>463); return r
    while time.time()-t0<secs:
        c=CS[order[ic%len(CS)]]; seen_.add(order[ic%len(CS)]); ic+=1; n=c['n']; b=None
        for q in range(nr):
            if legs=='one': g=[int(rg.integers(n))]
            elif legs=='pair': j=int(rg.integers(n)); pr={'L1':'R4','R4':'L1','L4':'R1','R1':'L4','L2':'R3','R3':'L2','L3':'R2','R2':'L3'}; g=[i for i in range(n) if IDS[c['ids'][i]] in (IDS[c['ids'][j]],pr[IDS[c['ids'][j]]])]
            else: g=list(range(n))
            x=np.zeros((n,3)); p=rg.uniform(.2,1); x[g]=np.where(rg.random((len(g),3))<p,rg.choice(vals,(len(g),3)),0.)
            if only is not None: x*=np.array(only)
            if single: q_=rg.integers(3); x[g[0]]=0.; x[g[0],q_]=rg.choice([1.,-1.,2.])
            o=float(rg.choice(oscs)); y=np.where(rg.random((n,3))<p,rg.choice(vals,(n,3)),0.) if two else None
            if two: o=float(rg.uniform(.01,.06))
            jam=None
            if stk:
                jl=g[0] if single or legs=='one' else int(rg.integers(n)); ax=int(np.argmax(x[jl]!=0)) if single else 0 if stk[0] in('hip out','V3') else int(rg.choice([a for a in range(3) if only is None or only[a]])); se_=x[jl,ax] if single else -1. if stk[0]=='hip out' else float(rg.choice([1.,-1.]))
                if se_ not in(1.,-1.): se_=1.
                jam=(jl,ax,se_); x[jl,ax]=se_
            r=one(c,x,o,y,g,jam); st['rnd']+=int(r[3].max()>373 or r[2].max()>463)
            if b is None or score(r)>b[0]: b=[score(r),x,o,y,g,jam]
        for _ in range(3):
            up=False
            for j in rg.permutation(b[4]):
                for a in range(3):
                    if (only is not None and not only[a]) or (single and b[1][j,a]==0): continue
                    for v_ in vals:
                        if v_==b[1][j,a]: continue
                        x=b[1].copy(); x[j,a]=v_; r=one(c,x,*b[2:])
                        if score(r)>b[0]+1e-3: b=[score(r),x,*b[2:]]; up=True
            if not up: break
    return st,at,seen_,ic*nr
def hunt(nm,CS,kind,secs=None,**opt):
    if FILT not in nm: return
    secs=secs or SECS; R=POOL.map(hunt1,[(CS,kind,secs,s,opt) for s in (1,2,3,4)]); mx=lambda k_: [x[0][k_] for x in R]; at={}
    for k_ in ('settled','peak','sink','margin'): i=int(np.argmin(mx(k_)) if k_=='margin' else np.argmax(mx(k_))); at[k_]=R[i][1].get(k_)
    r=dict(settled_kN=round(max(mx('settled'))),peak_kN=round(max(mx('peak'))),sink_mm=round(max(mx('sink')),1),each_seed_settled=[round(x) for x in mx('settled')],each_seed_peak=[round(x) for x in mx('peak')],body_shift_mm=round(max(mx('shift'))),foot_slip_mm=round(max(mx('slip'))),lean_deg=round(max(mx('lean')),2),lowest_margin_m=round(min(mx('margin')),2),runs=sum(mx('runs')),poses=len(set().union(*[x[2] for x in R])),of=len(CS),random_faults_over=round(sum(mx('rnd'))/max(1,sum(x[3] for x in R)),5),worst=at)
    r['ok']=bool(r['settled_kN']<=373 and r['peak_kN']<=463 and r['sink_mm']<=30 and r['lowest_margin_m']>0); O[nm]=r
    print(f"{nm:84s} {'ok  ' if r['ok'] else 'FAIL'} {r['settled_kN']}/{r['peak_kN']} seeds {r['each_seed_settled']} {r['each_seed_peak']} sink {r['sink_mm']} shift {r['body_shift_mm']} slip {r['foot_slip_mm']} lean {r['lean_deg']} margin {r['lowest_margin_m']} random over {r['random_faults_over']} runs {r['runs']} poses {r['poses']}/{r['of']} {at['settled']}",flush=True); return r
def setup(mass=MASS,**k):
    """poses, four processes and one warm-up run in each (compiling must not eat search time)"""
    global LV,SL,POOL
    try: POOL.terminate()
    except NameError: pass
    LV=poses('level',mass,**k); SL=poses('slope',mass,**k); POOL=mp.get_context('fork').Pool(4); POOL.map(warm,range(16),chunksize=1); return (('level and 10 deg',LV,'level',WIDE),('25 deg',SL,'slope',NEW))
def warm(i): time.sleep(.1); return run(LV[0],np.zeros((LV[0]['n'],3)),'level',T=.1)[0]
A_,B_=(1,0,0),(0,1,1)      # what a faulty set can move: A commands the hip valve sections (S1), B the knee and yaw sections (S2 to S6). Before: A hip and knee bores, up to 393 kN with a jammed limiter
LIM2=dict(trim=(.010,.015),rule=(20.,.5),T=2.5)      # widest command set the check lets through: 10 mm/s sideways (5 mm in all), 15 mm/s up or down and only toward the planned foot load
if __name__=='__main__':
    part=sys.argv[1]; FILT=sys.argv[3] if len(sys.argv)>3 else ''; SECS=float(sys.argv[2]) if len(sys.argv)>2 else 35.; t0=time.time(); bus=dict(tshut=BUS,lag=.024)
    if part=='old':
        for k_,CS,k,_ in setup(): hunt(f'design reviewed (repair 1): motion trip only, {k_}',CS,k,trip=OLD(k),hip=38.,rod=19.,land=170.)
        for k_,CS,k,tr in setup(): hunt(f'both command checks fooled by the same error, second layer only, {k_}',CS,k,trip=tr,lag=.024); hunt(f'one set may command everything (one shared valve bus), {k_}',CS,k,hip=38.,**bus)
    if part in('gate','mass80'):
        m=80000. if part=='mass80' else MASS
        for k_,CS,k,tr in setup(m):
            hunt(f'computer fault, worst commands the check lets through, {k_}',CS,k,trip=tr,**LIM2); hunt(f'the same, one leg load frozen in both sets, {k_}',CS,k,trip=tr,blind=('worst',(1,0)),**LIM2)
            hunt(f'set A sends anything, set B shuts, {k_}',CS,k,only=A_,**bus); hunt(f'set B sends anything, set A shuts, {k_}',CS,k,only=B_,**bus)
            hunt(f'one spool stuck or drifting, node admits it, {k_}',CS,k,legs='one',single=True,tshut=SPOOL,lag=.024); hunt(f'one spool stuck, node reports it well, second layer only, {k_}',CS,k,legs='one',single=True,trip=tr,lag=.024)
            hunt(f'one leg, all its spools at once, {k_}',CS,k,legs='one',trip=tr,tshut=SPOOL,lag=.024); hunt(f'locks at walking speed (all 24 V lost), {k_}',CS,k,hold=1,vals=(0.,1.),nr=1,secs=10)
    if part=='jam':      # a limiter jammed open that the standstill test may miss, then a fault of one safety set (package C reviewer, Recheck 3)
        for m,q in ((MASS,'76.5 t'),(80000.,'80 t')):
            for k_,CS,k,tr in setup(m):
                for s_,o_ in (('A',A_),('B',B_)): hunt(f'set {s_} fault, any one limiter jammed wide open, {q}, {k_}',CS,k,only=o_,stick=('any',1.),**bus)
                hunt(f'set A fault, one hip limiter jammed wide open for oil out, {q}, {k_}',CS,k,only=A_,stick=('hip out',1.),**bus); hunt(f'set A fault, one hip bypass V3 stuck open, {q}, {k_}',CS,k,only=A_,stick=('V3',2.),**bus)
                hunt(f'one spool sticks and its own limiter is jammed wide open, {q}, {k_}',CS,k,legs='one',single=True,stick=('own',1.),tshut=SPOOL,lag=.024)
            for p_ in (.46,.6,1.): hunt(f'hip limiters left at 38 l/min: set A fault, one hip limiter jammed to {p_*100:.0f} %, oil in or out, {q}, 25 deg',CS,k,only=A_,hip=38.,stick=('any',p_),**bus)
            for h_,P_ in ((38.,(.46,.76,1.)),): [hunt(f'hip limiters left at {h_:.0f} l/min: set A fault, one hip limiter jammed to {p_*100:.0f} % for oil out, {q}, 25 deg',CS,k,only=A_,hip=h_,stick=('hip out',p_),**bus) for p_ in P_]
    if part=='rest':      # at 80 t
        for k_,CS,k,tr in setup(80000.):
            hunt(f'set B: two commands in turn, {k_}',CS,k,only=B_,two=True,**bus); hunt(f'set B: to and fro 5 to 20 Hz, {k_}',CS,k,only=B_,osc=(-5.,-8.,-12.,-20.),**bus)
            for s_,o_ in (('A',A_),('B',B_)):
                for mu in (.5,.9): hunt(f'set {s_}, friction {mu}, {k_}',CS,k,only=o_,mu=mu,**bus)
                hunt(f'set {s_}, valves 20 % slower (86 ms), {k_}',CS,k,only=o_,tshut=.086,lag=.024)
            hunt(f'set A, press-down 200 l/min, not 170, {k_}',CS,k,only=A_,land=200.,**bus); hunt(f'one leg, all its spools, press-down 200 l/min, {k_}',CS,k,legs='one',trip=tr,tshut=SPOOL,lag=.024,land=200.); hunt(f'set A, hip limiter 38 l/min, not 26, {k_}',CS,k,only=A_,hip=38.,**bus); hunt(f'set B, knee rod 19 l/min on the landing leg, not 49, {k_}',CS,k,only=B_,rod=19.,**bus); hunt(f'earlier split: set A commands hip and knee bores, {k_}',CS,k,only=(1,1,0),**bus)
            if k=='level':
                for nm_,kw_ in (('set A',dict(only=A_,**bus)),('one leg, all its spools',dict(legs='one',trip=tr,tshut=SPOOL,lag=.024)),('one spool stuck, second layer only',dict(legs='one',single=True,trip=tr,lag=.024)),('worst commands the check lets through, one load frozen',dict(trip=tr,blind=('worst',(1,0)),**LIM2))): hunt(f'{nm_}, press-down 230 l/min, {k_}',CS,k,land=230.,**kw_)
            if k=='slope': hunt('set A, level setting stuck open on 25 deg',CS,'level',only=A_,**bus); hunt('set B, level setting stuck open on 25 deg',CS,'level',only=B_,**bus)
        for k_,CS,k,tr in setup(80000.,imb=np.random.default_rng(5)): [hunt(f'set {s_}, feet loaded unevenly by up to 30 kN before, {k_}',CS,k,only=o_,**bus) for s_,o_ in (('A',A_),('B',B_))]
        for k_,CS,k,tr in setup(80000.,kg='rubble'): [hunt(f'set {s_} on rubble, {k_}',CS,k,only=o_,**bus) for s_,o_ in (('A',A_),('B',B_))]
    F_=HERE/f'sf02b_{part}_results.json'; O=(json.load(open(F_)) if FILT and F_.exists() else {})|O
    json.dump(O,open(HERE/f'sf02b_{part}_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0)); POOL.terminate()
