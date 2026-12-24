"""Package C, feed-force limiter (CR-C3): time simulation of the arm on its oil and steel springs when the drum meets a hard inclusion, or
breaks into a void and strikes its far side. Three joints and the body (x, z, pitch) on its legs, all poses of calc.py, five feed directions. Writes limiter_data.json. Run: python limiter.py (about 2 min)"""
import json,math,sys,numpy as np
import arm as A
from arm import P,T,FM,CP,LIFT,STICK,TILT,GROW
D=json.load(open(A.HERE/'arm_data.json')); cyl=D['cylinders']; m=D['mass_kg']['parts']; CM=P['cutting_model']; O={}
BE,PLATE,Z=1.2e9,1.35,.08          # Pa oil and hose, plate give, damping: same values as calc.py section 5 (A)
FN0=A.f.working_force_kN(T)*1e3; FT=72e3; M2=FM['M2']*1e3; FNOK=math.sqrt(M2**2-FT**2)   # rated push; chain force at the 324 bar cutter relief (D-24); push that gives M2 together with it
GR=[(round(max(r,4.62) if z>5.5 else r,2),z) for r in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]
poses=getattr(A,'POSES',None) or {**{k:A.pose(*v)[0] for k,v in CP.items() if not k.endswith('R')},**{f'r{r} z{z}':A.pose(r,z)[0] for r,z in GR}}      # A.POSES: poses of the real cutting path, set by swing_output.py
DIR=(0,-30,-60,-90,30); a_=math.radians(CM['pick_tip_angle_deg']/2+CM['pick_friction_angle_deg'])
crush=lambda ucs,n=25:n*4*math.pi*ucs/CM['ucs_to_tensile_ratio']*1e6*math.sin(a_)**2/math.cos(a_)      # N/m2: push = crush x depth^2, the same pick model as production.py
pp=lambda v:np.array([-v[1],v[0]])
KLV,KLH=14.8e6,5e6                  # N/m per leg: vertical from package E (B has 10); horizontal is an assumption
c0=A.M(); MB,cb=A.f.masses(c0,'mine'); FX=np.array([l['foot'][0] for l in c0['legs']],float)-cb[0]; MB-=sum(m[k] for k in m)*GROW
def base(kv=KLV,kh=KLH):
    h=cb[2]; K=np.zeros((6,6)); K[0,0]=8*kh; K[1,1]=8*kv; K[0,2]=K[2,0]=8*kh*h; K[2,2]=8*kh*h*h+kv*(FX**2).sum(); K[1,2]=K[2,1]=kv*FX.sum(); return K
def model(q):
    t1,t2,b=q; p=A.pts(q); a=A.arms(q); lv=[p['E']-p['S'],p['W']-p['E'],p['D']-p['W']]; g=np.array([[0,0,-a['lift'][1],a['lift'][1],0,0],[0,0,0,-a['stick'][1],a['stick'][1],0],[0,0,0,0,-a['tilt'][1],a['tilt'][1]]]); k=[]; sh=pp(p['S']+[1-cb[0],-cb[2]])
    for j,c in (('lift',LIFT),('stick',STICK),('tilt',TILT)):
        s=cyl[j]['stroke']; x=min(max(a[j][0]-cyl[j]['pin_min'],.08*s),.92*s); k.append(c['n']*BE*(A.area(c['bore'])/(x+.05)+(A.area(c['bore'])-A.area(c['rod']))/(s-x+.05))/PLATE)
    def J(f1,f2,f3): return np.column_stack([np.eye(2),sh,f1*pp(lv[0]),f2*pp(lv[1]),f3*pp(lv[2])])
    B_=[(m['boom']+m['hoses']+m['liftcyl']/2,J(.52,0,0),m['boom']*A.L1**2/12*np.diag([0,0,0,1.,0,0])),(m['stickcyl'],J(.45,0,0),0),(m['stick']+m['guards']+m['tiltcyl'],J(1,.42,0),m['stick']*A.L2**2/12*np.diag([0,0,0,0,1.,0])),(m['hitch'],J(1,1,.06),0),(m['cutter'],J(1,1,A.CG_T/A.LT),m['cutter']*(1.9**2+.7**2)/12*np.diag([0,0,0,0,0,1.]))]
    Mq=GROW*sum(x*j.T@j+i for x,j,i in B_)+np.diag([MB,MB,MB*(10**2+2**2)/12,0,0,0]); lev=[np.hypot(*(p['D']-p[n])) for n in 'SEW']; return Mq,g,np.array(k),J(1,1,1),np.array(lev),J(1,1,A.CG_T/A.LT)
CUT=m['cutter']   # catalogue mass; its inertia takes part of the push before the hitch
MO={k:model(q) for k,q in poses.items()}
CU,CD=[np.array([A.cap(c,x,1) for c in (LIFT,STICK,TILT)]) for x in (True,False)]; hold=lambda q:np.array([-A.dead(q,J_)/A.arms(q)[j][1]*1e3 for j,J_ in (('lift','S'),('stick','E'),('tilt','W'))])
cases=[(k,d) for k in MO for d in DIR]; N=len(cases)
HOLD=np.stack([hold(poses[k]) for k,_ in cases]); Mi=np.stack([np.linalg.inv(MO[k][0]) for k,_ in cases]); g=np.stack([MO[k][1] for k,_ in cases]); K=np.stack([MO[k][2] for k,_ in cases]); Jt=np.stack([MO[k][3] for k,_ in cases]); lev=np.stack([MO[k][4] for k,_ in cases]); Jc=np.stack([MO[k][5] for k,_ in cases]); e=np.array([[math.cos(math.radians(d)),math.sin(math.radians(d))] for _,d in cases])
Je=np.einsum('nij,ni->nj',Jt,e); KB=base(); Kq=np.einsum('nji,nj,njk->nik',g,K,g)+KB; Mq=np.stack([MO[k][0] for k,_ in cases])
Cq=[]
for M_,K_ in zip(Mq,Kq):          # modal damping
    L_=np.linalg.cholesky(M_); Li=np.linalg.inv(L_); w2,V=np.linalg.eigh(Li@K_@Li.T); Cq.append(L_@V@np.diag(2*Z*np.sqrt(w2))@V.T@L_.T)
Cq=np.stack(Cq); comp=np.einsum('ni,nij,nj->n',Je,np.linalg.inv(Kq),Je); meff=1/np.einsum('ni,nij,nj->n',Je,Mi,Je)
thc=np.zeros((N,6)); thc[:,3:5]=np.stack([np.linalg.solve(Jt[i][:,3:5],e[i]) for i in range(N)]); yd=np.einsum('nij,nj->ni',g,thc)      # cylinder speeds for 1 m/s along e, tool pitch held
print(f"stiffness at the drum along the feed {1/comp.max()/1e6:.1f}-{1/comp.min()/1e6:.1f} MN/m; mass felt at the drum {meff.min()/1e3:.1f}-{meff.max()/1e3:.1f} t; push that gives M2 with the chain at {FT/1e3:.0f} kN: {FNOK/1e3:.0f} kN; rated push {FN0/1e3:.0f} kN")
PK=200e3     # accidental force behind the hitch, N, once (D-29)
RT=1.05     # fixed arm reliefs taken 5 % high here
VF=.013      # fastest feed while cutting, m/s
def runs(v,combos,F0=FN0,delay=.060,trip=90e3,slow=75e3,Tw=1.0,stop=True,relief=None,tv=.010,npk=25,T_=None,dt=4e-4,fixed=False,sense='hitch',mean=.10,lock=None):
    """v m/s feed; combos: list of (gap, rock MPa, free), solved side by side for every pose and direction. gap None = harder rock under the picks, else rock again after gap (m); free: the arm meets the rock unloaded and moving. Fast trip: feed stops 'delay' after the push,
    averaged over 'mean' seconds, passes 'trip'; slow trip: its mean over Tw seconds passes 'slow'. relief: push (N) held by pose-set relief valves, time constant tv. fixed: the fixed port reliefs of CR-D6 act, RT times nominal; lock (bar): once the feed is stopped the holding valves shut the port reliefs off and only their own relief is left. T_: length, by default long enough to cross the void
    and then trip, stop and settle (0.45 s was used until this repair: too short below about 20 mm/s and for voids over 9 mm). Returns peak push at the tool and peak load carried by the arm and by the hitch, all as push in N, array (combo, case)"""
    nc=len(combos); tl=lambda x:np.tile(x,(nc,)+(1,)*(x.ndim-1)); Mi_,g_,K_,Jt_,lev_,Jc_,e_,Je_,Cq_,HO_,yd_,th_,GI_=[tl(x) for x in (Mi,g,K,Jt,lev,Jc,e,Je,Cq,HOLD,yd,thc,GI)]; n=nc*N; rp=lambda f:np.repeat(np.array([f(*q) for q in combos],float),N)
    c=rp(lambda g0,u,fr:crush(u,npk)); F0=rp(lambda g0,u,fr:0. if fr else F0); d0=np.where(rp(lambda g0,u,fr:g0 is None),np.sqrt(F0/c),-rp(lambda g0,u,fr:g0 or 0.)); fr=rp(lambda g0,u,fr:fr)[:,None]
    if T_ is None: T_=max((q[0] or 0.) for q in combos)/v+max(.45,min(1.3,.45*.020/v+.6))
    th=np.zeros((n,6)); w=th_*v*fr; y=np.zeros((n,3)); g3=g_[:,:,3:]; dg=np.abs(np.diagonal(g3,axis1=1,axis2=2)); f0=np.linalg.solve(np.swapaxes(g3,1,2),Je_[:,3:,None])[:,:,0]*F0[:,None]   # cylinder force carrying F0
    dm=np.maximum(d0,0); tt=np.full(n,np.inf); pk=F0.copy(); ap=np.zeros(n); hp=np.zeros(n); Jce=np.einsum('nij,ni->nj',Jc_,e_); fcap=None if relief is None else relief*lev_/dg; HI=CU*RT*np.array(A.RELIEF_BAR[:3])*1e3-HO_; LO=-CD*RT*np.array(A.RELIEF_BAR[3:])*1e3-HO_
    gT=np.swapaxes(g_,1,2); mv=lambda M_,x:(M_@x[:,:,None])[:,:,0]; nw=int(Tw/dt); buf=np.tile(F0,(nw,1)); av=F0.copy(); nf=max(1,int(mean/dt)); bf=np.tile(F0,(nf,1)); lf=F0.copy()
    for i in range(int(T_/dt)):
        t=i*dt; x=(Je_*th).sum(1)+d0; dm=np.maximum(dm,x); F=c*dm**2*np.clip((x-dm+.001)/.001,0,1)*(dm>0); pk=np.maximum(pk,F)
        fs=K_*(y-mv(g_,th)); ft=f0+fs; ap=np.maximum(ap,(np.abs(ft)*dg/lev_).max(1))
        rd=F if sense=='hitch' else np.hypot(*mv(GI_,ft).T); lf=lf+(rd-bf[i%nf])/nf; bf[i%nf]=rd; av=av+(rd-buf[i%nw])/nw; buf[i%nw]=rd; tt=np.where(((lf>trip)|(av>slow))&np.isinf(tt),t,tt); go=(t<tt+delay) if stop else np.ones(n,bool); yv=yd_*(v*go)[:,None]
        if relief is not None: ex=np.sign(ft)*np.maximum(np.abs(ft)-fcap,0); yv=yv-ex/K_/tv
        if fixed and lock: sh=(t>=tt+delay)[:,None]; hi=np.where(sh,CU*RT*lock*1e3-HO_,HI); lo=np.where(sh,-CD*RT*lock*1e3-HO_,LO); yv=yv-(np.maximum(ft-hi,0)+np.minimum(ft-lo,0))/K_/tv
        elif fixed: yv=yv-(np.maximum(ft-HI,0)+np.minimum(ft-LO,0))/K_/tv
        ac=mv(Mi_,mv(gT,fs)-th@KB.T-mv(Cq_,w-(th_*(v*go)[:,None]))-Je_*(F-F0)[:,None]); hp=np.maximum(hp,np.abs(F+CUT*(Jce*ac).sum(1))); w=w+ac*dt; th=th+w*dt; y=y+yv*dt
        if i%50==0 and stop and t>tt.max()+delay+.4: break
    return [q.reshape(nc,N) for q in (pk,ap,hp)]
def run(v,gap=None,ucs=200.,free=False,**k): return [q[0] for q in runs(v,[(gap,ucs,free)],**k)]
GI=np.stack([np.linalg.pinv(np.linalg.solve(g[i][:,3:].T,Jt[i][:,3:].T)) for i in range(N)])   # tool push (2 components) from the three cylinder forces, for the fallback sensing
R=lambda x:np.sqrt(x*x+np.minimum(x,FT)**2)/1e3
def show(n,*rs,key=None):
    a,b,h=[max(float(R(r[i]).max()) for r in rs) for i in (0,1,2)]; i_=max(rs,key=lambda r:r[1].max()); w=cases[int(i_[1].argmax())]; lim=PK/1e3+.5
    print(f"  {n:88} picks {a:4.0f}  hitch {h:4.0f}  arm {b:4.0f} kN  {'within M2' if max(b,h)<=M2/1e3+.5 else 'over M2, below the accidental 200 kN' if max(b,h)<=lim else 'OVER'}   ({w[0]}, {w[1]} deg)",flush=True); O[key or n]=dict(picks_kN=round(a),hitch_kN=round(h),arm_kN=round(b)); return a,h,b
GAPS=(.0025,.005,.0075,.01,.0125,.015,.0175,.02,.03)     # wider voids: the arm is unloaded and moving steadily when it meets the far side, same as the free arm (free=True), which every worst case includes
if __name__=='__main__':
    print(f"\nLimit for normal events {M2/1e3:.0f} kN resultant behind the hitch; accidental case {PK/1e3:.0f} kN once. Fast trip on the push averaged over 100 ms, slow trip 75 kN over 1.0 s, feed stopped 60 ms later, reliefs 5 % high. 'hitch' = what passes the hitch into arm and machine")
    U=(100.,200.,300.); G0=(None,0.,*GAPS)
    def all_(n,ucs=U,gaps=G0,fixed=True,**k): r_=runs(k.pop('v'),[(g_,u_,False) for g_ in gaps for u_ in ucs]+[(0.,u_,True) for u_ in ucs],fixed=fixed,**k); return show(n,*[[q[j] for q in r_] for j in range(len(r_[0]))])
    part=sys.argv[1] if len(sys.argv)>1 else 'ABCDE'; fn=A.HERE/'limiter_data.json'; SET=(('soft rock: 13 mm/s, 90 kN',.013,90e3),('hard rock: 10 mm/s, 97 kN',.010,97e3))
    if 'A' in part:
        print('== A. INCLUSION OR VOID, 100-300 MPa')
        for n_,v,t_ in SET: all_(n_,v=v,trip=t_); all_(n_+', pins 7 kN low',v=v,trip=t_+7e3); all_(n_+', pins low, stop 72 ms',v=v,trip=t_+7e3,delay=.072); all_(n_+', pins low, stop 72 ms, feed at the speed trip, 1.25 x',v=1.25*v,trip=t_+7e3,delay=.072)
        all_('old settings as filed: 90 kN at once, 20 mm/s',v=.020,trip=90e3,mean=0.); all_('old settings, pins 7 kN low',v=.020,trip=97e3,mean=0.); all_('87 kN at once, 20 mm/s, pins 7 kN low',v=.020,trip=94e3,mean=0.); all_('hard-rock trip with soft-rock feed by mistake, pins low',v=.013,trip=104e3)
    if 'B' in part:
        print('== B. JAMMED FEED SPOOLS (speeds from jams.py), trip level of the hard-rock setting'); J=json.load(open(A.HERE/'jams_data.json'))['jam_mm_s']
        for lab,k in (('line caps only',"line caps"),('shared cap too',"shared cap")):
            for n_,v in zip(('one','two','three'),J[k]):
                if k=='shared cap' and n_!='three': continue
                v/=1e3; h=f'{n_} jammed, {lab}, {v*1e3:.0f} mm/s, '; all_(h+'force trip only',v=v,trip=97e3); all_(h+'force trip only, pins low, 72 ms',v=v,trip=104e3,delay=.072); all_(h+'speed trip, feed stopped 110 ms after the jam',v=v,trip=0.,mean=0.,delay=.110); all_(h+'no trip at all, reliefs only',v=v,stop=False)
    if 'C' in part:
        print('== C. SLOW JAM, FREE ARM, STOP FAILS')
        for u_ in (1.,3.,10.,30.,100.): show(f'slow contact {u_:.0f} MPa, 13 mm/s, 90 kN',run(.013,ucs=u_,T_=6.,trip=90e3,fixed=True))
        show('stuck cutter, feed creeping at 2 mm/s on 200 MPa',run(.002,T_=8.,fixed=True)); all_('stop fails, 13 mm/s, fixed reliefs only',v=.013,stop=False); all_('stop fails, big arm spool open at 110 mm/s, fixed reliefs only',v=.110,stop=False)
    if 'D' in part:
        print('== D. SENSITIVITY, soft-rock setting, pins exact'); K0,KB0=K.copy(),KB.copy(); q=dict(v=.013,trip=90e3)
        all_('push already 70 kN',F0=70e3,**q); all_('mean push 54 kN (62 rpm)',F0=54.4e3,**q); KB[:]=2*KB0; all_('legs twice as stiff',**q); KB[:]=base(kh=1.1e6); all_('legs 1.1 MN/m sideways and fore-aft (package D)',**q); KB[:]=KB0; K[:]=1.2*K0; all_('oil and plates 20 % stiffer',**q); K[:]=K0; FT=79.1e3; all_('chain at 79 kN',**q); FT=72e3; all_('arm reliefs ignored',fixed=False,**q)
    if 'E' in part:
        print('== E. JAMS WITH THE SETTINGS FILED BEFORE: 90 kN at once, 60 ms, line caps only')
        for n_,v in (('one',.0249),('two',.0486),('three',.0659)): all_(f'{n_} jammed, {v*1e3:.0f} mm/s, old settings',v=v,trip=90e3,mean=0.); all_(f'{n_} jammed, {v*1e3:.0f} mm/s, old settings, pins low, 72 ms',v=v,trip=97e3,mean=0.,delay=.072)
    old=json.load(open(fn)) if len(sys.argv)>1 and fn.exists() else {}; old.update(O); json.dump(old,open(fn,'w'),indent=1)
