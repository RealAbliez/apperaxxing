"""Review E, Recheck 1: own fault search for the command check of repair 2. usage: check_rc1.py part [seconds a case]. Limits 373 kN settled, 463 peak, 30 mm. Writes rc1_<part>.json"""
import sys,json,time,pathlib; from own_dyn2 import *
O={}; HERE=pathlib.Path(__file__).parent; IDX={k:i for i,k in enumerate(IDS)}
VEL=dict(level=(.26,.06,.66),slope=(.11,.045,.55))
def poses(kind,mass=MASS,kg=200,az=range(0,360,45),pre=0.,only=None):
    W=mass*G/1e3; out=[]; va,vs,vt=VEL[kind]; L=[]
    if kind=='level':
        for d,A in ((0,(0,)),(10,az)):
            for a in A:
                k=dict(deg=d,az=a,sig=SIGP); L+=[('ahead',Gait(PAIR,1.1,**k),4,8,va),('sideways',Gait(PAIR,.5,90,**k),4,8,vs),('turning',Gait(PAIR,0,turn=6,**k),0,4,vt),('start',Gait(PAIR,1.1,start=True,**k),0,3,va/2),('stop',Gait(PAIR,1.1,end=12,**k),9,12,va/2)]
    else:
        for a in az: k=dict(deg=25,az=a,sig=.61,shift=.16,lev=4.); L+=[('ahead',Gait(W1,1.,**k),8,16,va),('sideways',Gait(CRAB,.5,90,**k),8,16,vs),('turning',Gait(TURN,0,turn=6,**k),0,8,vt),('start',Gait(W1,1.,start=True,**k),0,5,va/2)]
    for nm,g,a,b,s in L:
        for t,up,la in g.events(a,b):
            if only=='landed' and not la: continue
            if only=='standing' and la: continue
            p=g.pose(t,up); e=p['R']@np.array([1.,0,0]) if nm!='sideways' else p['R']@np.array([0,1.,0]); v=np.r_[e*s,0,0,0] if nm!='turning' else np.r_[0,0,0,p['R'][:,2]*math.radians(s)]
            c=case(p,W,kg,la,vel=v,pre=pre)
            if c is None: continue
            c.update(nm=nm,deg=g.deg,az=g.az,t=round(t,2),up='+'.join(up) or ('landed '+'+'.join(la) if la else 'all down'),mass=mass,la=la); out.append(c)
    return out
def score(r): return max(r[3].max()/373,r[2].max()/463)
def search(nm,CS,kind,secs,mask=(1,1,1),legs='all',vals=(0.,1.,-1.,2.),jam=None,blind=False,band=None,seed=1,nr=8,osc=(0.,),**k):
    """random start, then one cylinder at a time while it gets worse. legs: all, one, landed. jam: (cylinder choices, share). band: (sideways, up-down m/s) small commands inside the check"""
    rg=np.random.default_rng(seed); t0=time.time(); st=dict(settled=0.,peak=0.,sink=0.,travel=0.); at={}; runs=0; ns=0; order=rg.permutation(len(CS)); rnd=ro=0
    def one(c,x,jm,o):
        nonlocal runs
        kk=dict(k); y=x
        if band is not None:
            Q=np.where(np.abs(x)>1,0,x); kk['X']=np.stack([np.r_[np.linalg.solve(c['J'][j],c['T'][j]*Q[j,2]*band[0]+np.cross(c['T'][j],c['U'])*Q[j,0]*band[0]),np.linalg.solve(c['J'][j],c['U']*Q[j,1]*band[1])] for j in range(c['n'])]); y=np.full((c['n'],3),3.)
        if jm: kk['jam']=jm
        if blind:
            r=run(c,y,kind,osc=o,**kk); se=np.ones((c['n'],2)); se[int(np.argmax(r[2]-c['Nex'])),1 if blind=='load' else 0]=0; kk['seen']=se
        r=run(c,y,kind,osc=o,**kk); runs+=1
        for key,v in (('settled',r[3].max()),('peak',r[2].max()),('sink',r[4]*1e3),('travel',r[6]*1e3)):
            if v>st[key]: st[key]=float(v); at[key]=[c['nm'],c['deg'],c['az'],c['t'],c['up'],[''.join({0.:'n',1.:'+',-1.:'-',2.:'0'}[float(u)] for u in q) for q in x],jm,round(float(r[0]),3),int(r[1])]
        return r
    while time.time()-t0<secs:
        c=CS[order[ns%len(CS)]]; ns+=1; n=c['n']; b=None; la=[j for j in range(n) if c['landed'][j]>0]
        for _ in range(nr):
            g=list(range(n)) if legs=='all' else [int(rg.integers(n))] if legs=='one' else la
            x=np.zeros((n,3)); x[g]=np.where(rg.random((len(g),3))<rg.uniform(.3,1),rg.choice(vals,(len(g),3)),0.); x*=np.array(mask); jm=None; o=float(rg.choice(osc))
            if jam:
                j=int(rg.choice(la)) if jam[2:] and la else int(rg.integers(n)); a=int(rg.choice(jam[0])); s=float(rg.choice([1.,-1.])); jm=(j,a,s,jam[1]); x[j,a]=s
            r=one(c,x,jm,o); rnd+=1; ro+=score(r)>1
            if b is None or score(r)>b[0]: b=[score(r),x,g,jm,o]
        for _ in range(3):
            up=False
            for j in rg.permutation(b[2]):
                for a in range(3):
                    if not mask[a] : continue
                    for v in vals:
                        if v==b[1][j,a]: continue
                        x=b[1].copy(); x[j,a]=v; r=one(c,x,b[3],b[4])
                        if score(r)>b[0]+1e-3: b[0]=score(r); b[1]=x; up=True
            if not up: break
    r=dict(settled_kN=round(st['settled']),peak_kN=round(st['peak']),sink_mm=round(st['sink'],1),travel_mm=round(st['travel']),runs=runs,poses=min(ns,len(CS)),of=len(CS),random_over=round(ro/max(rnd,1),4),worst=at); r['ok']=bool(r['settled_kN']<=373 and r['peak_kN']<=463 and r['sink_mm']<=30); O[nm]=r
    print(f"{nm:88s} {'ok  ' if r['ok'] else 'OVER'} {r['settled_kN']}/{r['peak_kN']} sink {r['sink_mm']} travel {r['travel_mm']} runs {runs} poses {r['poses']}/{len(CS)} over {r['random_over']} {str(at.get('settled'))[:210]}",flush=True); return r
A_,B_=(1,0,0),(0,1,1); BUS=dict(tforce=.075); BANDK=dict(band=(.010,.015),rule=(20.,.5),T=2.5)
FEED=600*lm/(2*AbH)      # m/s: highest press-down the rail is allowed to feed here, 600 l/min
if __name__=="__main__":
    part=sys.argv[1]; S=float(sys.argv[2]) if len(sys.argv)>2 else 8.; M8=((MASS,'76.5 t'),(80000.,'80 t')); K2=(('level','level and 10 deg'),('slope','25 deg')); T0=time.time()
    for m,q in M8:
        for k,kn in K2:
            tr=trips(k); n_=f', {q}, {kn}'
            if part=='sets':
                CS=poses(k,m); search('set A anything on all hips'+n_,CS,k,S,mask=A_,**BUS); search('set B anything on all knees and yaws'+n_,CS,k,S,mask=B_,**BUS); search('one leg, all spools, 105 ms or trip'+n_,CS,k,S,legs='one',tforce=.105,trip=tr)
            if part=='band':
                CS=poses(k,m); search('worst commands the check lets through'+n_,CS,k,S,vals=(0.,1.,-1.),trip=tr,**BANDK); search('the same, load signal of the worst leg frozen in both sets'+n_,CS,k,S,vals=(0.,1.,-1.),trip=tr,blind='load',**BANDK)
            if part=='landing':
                for pre in (0.,.5,.9,1.1):
                    CS=poses(k,m,pre=pre,only='landed'); search(f'set A, landing leg already at {pre*100:.0f} % of its load, 170 l/min'+n_,CS,k,S/2,mask=A_,vals=(0.,1.,-1.),**BUS)
                    search(f'the same, press-down path without a hardware cap (up to 600 l/min)'+f' {pre*100:.0f} %'+n_,CS,k,S/2,mask=A_,vals=(0.,1.,-1.),uncap=FEED,**BUS)
            if part=='free':
                CS=poses(k,m,only='landed')
                for u,un in ((0.,'170 l/min'),(FEED,'no hardware cap')): search(f'landing leg only, all its cylinders, trip alone, {un}'+n_,CS,k,S,legs='landed',trip=tr,uncap=u); search(f'landing leg only, hip only, trip alone, {un}'+n_,CS,k,S/2,legs='landed',mask=A_,trip=tr,uncap=u)
            if part=='jam':
                CS=poses(k,m); search('set A, any hip limiter wide open'+n_,CS,k,S,mask=A_,jam=((0,),1.),**BUS); search('set B, any knee or yaw limiter wide open'+n_,CS,k,S,mask=B_,jam=((1,2),1.),**BUS); search('set A, V3 stuck open, 170 l/min'+n_,CS,k,S/2,mask=A_,jam=((0,),2.),**BUS); search('set A, V3 stuck open, no hardware cap'+n_,CS,k,S/2,mask=A_,jam=((0,),2.),uncap=FEED,**BUS); search('trip only, one leg free, own limiter wide open'+n_,CS,k,S/2,legs='one',jam=((0,1,2),1.),tforce=.105)
                if k=='slope': search('set B, both level valves stuck open'+n_,CS,k,S/2,mask=B_,lim=limits(k,level='level'),**BUS)
            if part=='both': CS=poses(k,m); search('same error in both sets, trip alone'+n_,CS,k,S,trip=tr); search('both sets, one load frozen as well'+n_,CS,k,S/2,trip=tr,blind='load')
            if part=='jam149': CS=poses(k,m); search('hip limiter 26 jammed, passes 149 l/min at 216 bar, not 102: set A'+n_,CS,k,S,mask=A_,jam=((0,),1.46),**BUS)
            if part=='jam38' and k=='slope': CS=poses(k,m); [search(f'hip limiter 38, set A, one jammed to {h*100:.0f} %'+n_,CS,k,S,mask=A_,jam=((0,),h),lim=limits(k,hip=38.),**BUS) for h in (.46,1.)]
    json.dump(O,open(HERE/f'rc1_{part}.json','w'),indent=1,default=float); print('time',round(time.time()-T0))
