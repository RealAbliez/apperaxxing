"""Package E, SF02b: what a wrong command to the standing legs does to the machine (repair 3). Model: fault_model.py. Usage: sf02b.py part [seconds per seed, default 4; 2.5 times that where commands pass the check] [text: only cases with it in the name, the others are kept]. One thread, four seeds one after the other.
Parts: final (every single fault for each slope and mass by itself, with the number of fault patterns run: the table of the report), land and land2 (one wrong command to the landing leg; the bound landing; longest stop time; landing foot already loaded), gate (a load frozen in both sets on top; loss of 24 V), jam (a jammed limiter, cap or V3, or a stuck holding valve, plus one set fault), count (without the limit on what is gathered over time), old (earlier designs, for comparison), rest (sensitivities). 80 t; final also 78 and 76.5 t, gate and part of jam also 76.5 t. Writes sf02b_<part>_results.json.
Search: random sets of cylinder commands per pose, then one cylinder at a time changed while the settled load or the peak grows; four seeds must agree. Worst cases found, not proven maxima.
Limits: 373 kN settled, 463 kN peak, 30 mm loss of height."""
from fault_model import *
O={}; LIM_=(373,463,30); FILT=''
LANDT=.3      # s at 10 mm/s = 3 mm
OLD=lambda k: np.array([.006,.020,60,90,math.radians(1),.37 if k=='level' else .175,0,70,45])
NEW=np.array([.008,.008,60,90,math.radians(1),.06,.020,70,45.])      # leg against its accepted command, foot loads, lean and height from the leg angles, body off its path
WIDE=np.array([.010,.008,90,130,math.radians(1),.06,.020,100,100.])      # level and 10 deg only: fewer false stops
BUS=.075      # s: wrong frame on the valve bus to valves shut. Bus and task 10 + 5, output 2, pilot 15, seat 40 (package B's own limit): 72, rounded up
SPOOL=.105    # s: a spool that does not follow its command: status frame 20, two readings 10 more, then as above
def score(r): return max(r[3].max()/373,r[2].max()/463)
def hunt1(a):
    CS,kind,secs,seed,opt=a; rg=np.random.default_rng(seed); k=dict(opt); legs=k.pop('legs',None); trim=k.pop('trim',None); vals=k.pop('vals',(0.,1.,-1.,2.)); blind=k.pop('blind',None); stk=k.pop('stick',False); oscs=k.pop('osc',(0.,)); two=k.pop('two',False); only=k.pop('only',None); nr=k.pop('nr',10); single=k.pop('single',False); v3l=k.pop('v3l',-1); bound=k.pop('bound',None); VL_=speeds(kind,k.get('land'))[2]
    t0=time.time(); st=dict(runs=0,settled=0.,peak=0.,sink=0.,shift=0.,slip=0.,lean=0.,margin=9.,over=0,rnd=0); at={}; order=rg.permutation(len(CS)); ic=0; seen_=set()
    def one(c,x,o,y,mask,jam=None):
        n=c['n']; kk=dict(k); X=None; md=x; la_=np.where(c['la']>0)[0]
        if v3l>=0 and len(la_): kk['stuck']=(int(la_[0]),0,float(x[la_[0],0]) or 1.,100.+v3l+(1 if v3l==14 and kind=='level' else 0))      # V3 of the landing leg is open by order
        if trim is not None: y3=np.where(np.abs(x)>1,0,x); y3[:,:2]/=np.maximum(1,np.hypot(y3[:,0],y3[:,1]))[:,None]; X=np.stack([np.r_[np.linalg.solve(c['J'][j],[y3[j,0]*trim[0],y3[j,1]*trim[0],0]),np.linalg.solve(c['J'][j],[0,0,y3[j,2]*trim[1]])] for j in range(n)]); md=np.full((n,3),3.)
        if bound is not None and len(la_) and 'rule' in kk: kk['rule']=(kk['rule'][0],min(LANDT,kk['rule'][1]) if LANDT<1 else LANDT)      # while a foot lands the others may gather 3 mm sideways, not 5
        if bound is not None:
            for j in la_:      # the landing leg under the new check: straight down at any speed its limiters allow, 10 mm/s and a tenth of that speed sideways; or the reviewer's rule: hip out only
                dn=float(x[j,2]>0)
                if bound=='hip': X[j]=0.; X[j,3]=dn*VL_[0]; continue
                u=np.linalg.solve(c['J'][j],[0,0,-1.]); v=min([VL_[a]/abs(u[a]) for a in (0,1) if abs(u[a])>1e-9]+[.5])*dn; X[j,3:]=u*v; X[j,:3]=np.linalg.solve(c['J'][j],[y3[j,0]*(bound+.1*v),y3[j,1]*(bound+.1*v),0])
        if stk:
            r=run(c,md,kind,X=X,Y=y,osc=o,stuck=(*jam,stk[1]),**kk)
        else:
            if blind:
                r=run(c,md,kind,X=X,Y=y,osc=o,**kk); se=np.ones((n,2)); w=int(la_[0]) if blind[0]=='landed' else int(np.argmax(r[2]-c['Nex'])); se[w if blind[0] in('worst','landed') else slice(None)]=blind[1]; kk['seen']=se
            r=run(c,md,kind,X=X,Y=y,osc=o,**kk)
        st['runs']+=1; m=left(c,r)
        for key,v in (('settled',r[3].max()),('peak',r[2].max()),('sink',r[4]*1e3),('shift',r[5]*1e3),('slip',r[7]*1e3),('lean',math.degrees(r[6])),('margin',m)):
            if (v<st[key] if key=='margin' else v>st[key]): st[key]=float(v); at[key]=[c['nm'],round(float(c['t']),1),[''.join({0.:'n',1.:'+',-1.:'-',2.:'0'}.get(float(u),'?') for u in q) for q in x],[round(float(r[0]),3),int(r[1])]]
        st['over']+=int(r[3].max()>373 or r[2].max()>463); return r
    while time.time()-t0<secs:
        c=CS[order[ic%len(CS)]]; seen_.add(order[ic%len(CS)]); ic+=1; n=c['n']; b=None
        for q in range(nr):
            if legs=='one': g=[int(rg.integers(n))]
            elif legs=='landed': g=[int(j) for j in np.where(c['la']>0)[0]]
            elif legs=='pair': j=int(rg.integers(n)); pr={'L1':'R4','R4':'L1','L4':'R1','R1':'L4','L2':'R3','R3':'L2','L3':'R2','R2':'L3'}; g=[i for i in range(n) if IDS[c['ids'][i]] in (IDS[c['ids'][j]],pr[IDS[c['ids'][j]]])]
            else: g=list(range(n))
            x=np.zeros((n,3)); p=rg.uniform(.2,1); x[g]=np.where(rg.random((len(g),3))<p,rg.choice(vals,(len(g),3)),0.)
            if only is not None: x*=np.array(only)
            if single: q_=rg.integers(3); x[g[0]]=0.; x[g[0],q_]=rg.choice([1.,-1.,2.])
            o=float(rg.choice(oscs)); y=np.where(rg.random((n,3))<p,rg.choice(vals,(n,3)),0.) if two else None
            if two: o=float(rg.uniform(.01,.06))
            jam=None
            if stk:
                jl=g[0] if single or legs=='one' else int(rg.integers(n)); ax=int(np.argmax(x[jl]!=0)) if single else 0 if stk[0] in('hip out','hip in','V3') else int(rg.choice([a for a in range(3) if only is None or only[a]])); se_=x[jl,ax] if single else -1. if stk[0]=='hip out' else 1. if stk[0]=='hip in' else float(rg.choice([1.,-1.]))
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
class Serial:
    def map(_,f,a): return [f(x) for x in a]
POOL=Serial()
def setup(mass=MASS,**k):
    LV=poses('level',mass,**k); SL=poses('slope',mass,**k); run(LV[0],np.zeros((LV[0]['n'],3)),'level',T=.1); return (('level and 10 deg',LV,'level',WIDE),('25 deg',SL,'slope',NEW))
A_,B_=(1,0,0),(0,1,1)      # what a faulty set can move: A commands the hip valve sections (S1), B the knee and yaw sections (S2 to S6)
LIM2=dict(trim=(.010,.015),rule=(20.,.5),T=2.5)      # widest command set the check lets through: 10 mm/s sideways (5 mm in all), 15 mm/s up or down and only toward the planned foot load
ALL=(('76.5 t',MASS),('80 t',80000.)); BD=.010
if __name__=='__main__':
    part=sys.argv[1]; FILT=sys.argv[3] if len(sys.argv)>3 else ''; SECS=float(sys.argv[2]) if len(sys.argv)>2 else 4.; t0=time.time(); bus=dict(tshut=BUS,lag=.024); LD=lambda pre: dict(sp=(None,pre,', landing'))
    def save():
        F_=HERE/f'sf02b_{part}_results.json'; o=(json.load(open(F_)) if FILT and F_.exists() else {})|O; json.dump(o,open(F_,'w'),indent=1,default=float)
    for q,m in ([ALL[1],('78 t',78000.),ALL[0]] if part=='final' else ALL[::-1] if part in ('gate','jam') else ALL[1:]):      # 80 t first; land, land2, old and rest at 80 t only
        if part=='final':      # every single fault, each slope and mass by itself, with the number of fault patterns run
            for d in (0,10,25):
                k,tr=('slope',NEW) if d==25 else ('level',WIDE); T_=f'{d} deg, {q}'; P=lambda pre=None: poses(k,m,what=d,**({} if pre is None else LD(pre))); CS=P(); run(CS[0],np.zeros((CS[0]['n'],3)),k,T=.1); n0=len(O)
                hunt(f'final, {T_}: computer sends the worst commands the check lets through',CS,k,trip=tr,bound=BD,secs=2.5*SECS,**LIM2)
                hunt(f'final, {T_}: set A sends anything',CS,k,only=A_,**bus); hunt(f'final, {T_}: set B sends anything',CS,k,only=B_,**bus)
                hunt(f'final, {T_}: one spool stuck, node admits it',CS,k,legs='one',single=True,tshut=SPOOL,lag=.024); hunt(f'final, {T_}: one spool stuck, node lies, second layer only',CS,k,legs='one',single=True,trip=tr,lag=.024); hunt(f'final, {T_}: one leg, all its spools',CS,k,legs='one',trip=tr,tshut=SPOOL,lag=.024)
                for pre in (0.,.5,.9,1.1):
                    CS=P(pre); n_=f'final, {T_}, landing at {pre*100:.0f} %:'
                    if pre<1: hunt(f'{n_} computer sends the worst commands the check lets through',CS,k,trip=tr,bound=BD,secs=2.5*SECS,**LIM2)
                    if pre>.5: hunt(f'{n_} set A sends anything, V3 open',CS,k,only=A_,v3l=14,**bus)
                    if pre==.9: hunt(f'{n_} set B sends anything',CS,k,only=B_,**bus); hunt(f'{n_} one spool of the landing leg stuck, node lies',CS,k,legs='landed',single=True,trip=tr,lag=.024)
                OA=(json.load(open(HERE/'sf02b_final_results.json')) if FILT else {})|O; X=[v for n,v in OA.items() if n.startswith((f'final, {T_}:',f'final, {T_},')) and 'settled_kN' in v]; w=max(X,key=lambda v:v['settled_kN']); O[f'worst of {T_}']=dict(settled_kN=w['settled_kN'],peak_kN=max(v['peak_kN'] for v in X),case=[n for n,v in OA.items() if v is w][0],searches=len(X),patterns_run=sum(v['runs'] for v in X),all_ok=all(v['ok'] for v in X)); print('=== worst of',T_,O[f'worst of {T_}'],flush=True); save()
        if part=='land':
            for pre in (0.,.5,.9):
                for k_,CS,k,tr in setup(m,**LD(pre)):
                    n_=f'landing foot carries {pre*100:.0f} % of its share, {q}, {k_}'
                    hunt(f'check of repair 2: any command to the landing leg, motion trip alone, {n_}',CS,k,legs='landed',trip=tr,lag=.024)
                    hunt(f'bound landing: worst command that passes, {n_}',CS,k,trip=tr,bound=BD,secs=2.5*SECS,**LIM2); hunt(f'bound landing, right command, load of that foot frozen in both sets, {n_}',CS,k,legs='landed',trip=tr,bound=BD,secs=2.5*SECS,blind=('landed',(1,0)),**LIM2)
                    if pre==.5: continue
                    hunt(f'bound landing, worst command that passes and that load frozen in both sets, {n_}',CS,k,trip=tr,bound=BD,secs=2.5*SECS,blind=('landed',(1,0)),**LIM2)
                    if pre==0.: hunt(f'hip press-down only, knee and yaw follow (proposal of the review), {n_}',CS,k,trip=tr,bound='hip',**LIM2)
                    for ts in (.075,.090,.105,.120,.140,.16): hunt(f'any command to the landing leg, stopped after {ts*1e3:.0f} ms and by nothing else, {n_}',CS,k,legs='landed',tshut=ts,lag=.024)
                save()
            for pre in (.9,1.,1.1):
                for k_,CS,k,tr in setup(m,**LD(pre)): hunt(f'set A sends anything late in the landing, V3 open, foot at {pre*100:.0f} % of its share, {q}, {k_}',CS,k,only=A_,v3l=14,**bus); hunt(f'the same with 170 l/min on slopes too (package B), foot at {pre*100:.0f} % of its share, {q}, {k_}',CS,k,only=A_,v3l=12,land=170.,**bus)
        if part=='land2':
            for pre in (0.,.5,.9):
                for k_,CS,k,tr in setup(m,**LD(pre)):
                    n_=f'landing foot carries {pre*100:.0f} % of its share, {q}, {k_}'
                    hunt(f'one spool of the landing leg stuck, node admits it, {n_}',CS,k,legs='landed',single=True,tshut=SPOOL,trip=tr,lag=.024); hunt(f'one spool of the landing leg stuck, node reports it well, {n_}',CS,k,legs='landed',single=True,trip=tr,lag=.024)
                    hunt(f'set B sends anything, {n_}',CS,k,only=B_,**bus)
                    hunt(f'landing leg, all its spools, 105 ms or trip, {n_}',CS,k,legs='landed',trip=tr,tshut=SPOOL,lag=.024)
        if part=='gate':
            for k_,CS,k,tr in setup(m):
                k_=f'{q}, {k_}'; hunt(f'worst commands the check lets through and one leg load frozen in both sets, {k_}',CS,k,trip=tr,bound=BD,secs=2.5*SECS,blind=('worst',(1,0)),**LIM2)
                hunt(f'locks at walking speed (all 24 V lost), {k_}',CS,k,hold=1,vals=(0.,1.),nr=1,secs=4)
        if part=='jam':
            for k_,CS,k,tr in setup(m):
                k_=f'{q}, {k_}'
                hunt(f'set A fault, any hip limiter jammed wide open, {k_}',CS,k,only=A_,stick=('any',1.),**bus); hunt(f'set B fault, any knee or yaw limiter jammed wide open, {k_}',CS,k,only=B_,stick=('any',1.),**bus)
                hunt(f'one spool sticks and its own limiter is jammed wide open, {k_}',CS,k,legs='one',single=True,stick=('own',1.),tshut=SPOOL,lag=.024)
                if m<80000.: continue
                hunt(f"V3 stuck open, set A fault, package B's first circuit (two caps side by side, check), {k_}",CS,k,only=A_,stick=('V3',112.),**bus)
                for z in (110,139,180,283): hunt(f'V3 stuck open, one cap jammed to pass {z} l/min at 216 bar, set A fault, {k_}',CS,k,only=A_,stick=('hip in',1100.+z),**bus)
                hunt(f'V3 stuck open, set A fault, caps in pairs in series (either may be jammed), {k_}',CS,k,only=A_,stick=('hip in',114. if k=='slope' else 115.),**bus); hunt(f'V3 stuck open, set A fault, oil out, no check valve (D-44 as first drawn), {k_}',CS,k,only=A_,stick=('hip out',102.),**bus)
                for s_,o_ in (('A, a hip',A_),('B, a knee or yaw',B_)):
                    for ts in (.3,.6): hunt(f'both holding stages of one leg held open by dirt, set {s_} cylinder of it keeps moving until the rails are empty, {ts*1e3:.0f} ms, {k_}',CS,k,legs='one',only=o_,tshut=ts,lag=.024)
                if k=='slope': hunt(f'both level valves stuck open, set A fault, {k_}',CS,'level',only=A_,**bus); hunt(f'both level valves stuck open, set B fault, {k_}',CS,'level',only=B_,**bus)
            for k_,CS,k,tr in setup(m,**LD(.9)) if m>=80000. else ():
                k_=f'{q}, {k_}'
                if k=='slope': hunt(f'LV1 and LV3 both stuck in the level setting (144 + 28), set A fault late in a landing at 90 %, {k_}',CS,k,only=A_,v3l=15,land=170.,**bus); hunt(f'LV1 or LV3 stuck, the 88 cap of the other stage jammed wide open, set A fault late in a landing at 90 %, {k_}',CS,k,only=A_,v3l=15,land=170.,**bus)
                else: hunt(f'both 56 l/min level caps jammed wide open, set A fault late in a landing at 90 %, {k_}',CS,k,only=A_,v3l=1283,**bus)
                for c_,nm_ in ((1000+110,'one cap jammed to pass 110 l/min'),(1000+139,'one cap jammed to pass 139 l/min'),(1000+180,'one cap jammed to pass 180 l/min'),(1000+283,'one cap jammed wide open, 283 l/min'),(14,'caps in pairs in series, one jammed')): hunt(f'set A fault late in a landing at 90 %, {nm_}, {k_}',CS,k,only=A_,v3l=c_,**bus)
        if part=='count':      # how much rests on the limit for the sideways part gathered over time (3 mm while a foot lands, 5 mm otherwise)? Here it is off: 10 mm/s may go on until the second layer trips
            LANDT=2.5
            for d,k,tr in ((25,'slope',NEW),(10,'level',WIDE)):
                for pre in (None,0.,.9): CS=poses(k,m,what=d,**({} if pre is None else LD(pre))); run(CS[0],np.zeros((CS[0]['n'],3)),k,T=.1); hunt(f"worst commands that pass, no limit on what is gathered over time, {q}, {d} deg, {'standing and landing' if pre is None else f'landing at {pre*100:.0f} %'}",CS,k,trip=tr,bound=BD,secs=2.5*SECS,**(LIM2|dict(rule=(20.,2.5))))
        if part=='old':
            for k_,CS,k,tr in setup(m,sway=.16,low=(0,0,0),lev=5.):
                k_=f'{q}, {k_}'; hunt(f'design first reviewed (repair 1): motion trip only, {k_}',CS,k,trip=OLD(k),hip=38.,rod=19.,land=170.); hunt(f'walking setting of repair 2: worst commands the check lets through, {k_}',CS,k,trip=tr,bound=BD,secs=2.5*SECS,**LIM2)
            for k_,CS,k,tr in setup(m): hunt(f'the same error in both sets, second layer only, {q}, {k_}',CS,k,trip=tr,lag=.024); hunt(f'one set may command every spool (one valve bus), {q}, {k_}',CS,k,**bus); hunt(f'hip limiter 38 l/min, one jammed wide open, set A fault, {q}, {k_}',CS,k,only=A_,hip=38.,stick=('any',1.),**bus); hunt(f'one leg, all its spools, press-down 200 l/min, {q}, {k_}',CS,k,legs='one',trip=tr,tshut=SPOOL,lag=.024,land=200.)
        if part=='rest':
            for k_,CS,k,tr in setup(m):
                k_=f'{q}, {k_}'; hunt(f'set B: two commands in turn, {k_}',CS,k,only=B_,two=True,**bus); hunt(f'set B: to and fro 5 to 20 Hz, {k_}',CS,k,only=B_,osc=(-5.,-8.,-12.,-20.),**bus)
                for s_,o_ in (('A',A_),('B',B_)):
                    for mu in (.5,.9): hunt(f'set {s_}, friction {mu}, {k_}',CS,k,only=o_,mu=mu,**bus)
                    for ts in (.086,.105,.13): hunt(f'set {s_}, valves shut after {ts*1e3:.0f} ms, not 75, {k_}',CS,k,only=o_,tshut=ts,lag=.024)
            for tx,kw in (('feet loaded unevenly by up to 30 kN before',dict(imb=np.random.default_rng(5))),('rubble',dict(kg='rubble'))):
                for k_,CS,k,tr in setup(m,**kw): [hunt(f'set {s_}, {tx}, {q}, {k_}',CS,k,only=o_,**bus) for s_,o_ in (('A',A_),('B',B_))]
        save()
    print('time',round(time.time()-t0))
