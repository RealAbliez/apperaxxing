"""Package C, feed-force limiter (CR-C3): time simulation of the arm on its oil and steel springs when the drum meets a hard inclusion, or
breaks into a void and strikes its far side. Three joints and the body (x, z, pitch) on its legs, all poses of calc.py, five feed directions. Writes limiter_data.json. Run: python limiter.py (about 45 s)"""
import json,math,numpy as np
import arm as A
from arm import P,T,FM,CP,LIFT,STICK,TILT,GROW
D=json.load(open(A.HERE/'arm_data.json')); cyl=D['cylinders']; m=D['mass_kg']['parts']; CM=P['cutting_model']; O={}
BE,PLATE,Z=1.2e9,1.35,.08          # Pa oil and hose, plate give, damping: same values as calc.py section 5 (A)
FN0=A.f.working_force_kN(T)*1e3; FT=79.1e3; M2=FM['M2']*1e3; FNOK=math.sqrt(M2**2-FT**2)   # rated push; chain force at the hitch relief (B); push that gives M2 together with it
GR=[(round(max(r,4.62) if z>5.5 else r,2),z) for r in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]
poses={**{k:A.pose(*v)[0] for k,v in CP.items() if not k.endswith('R')},**{f'r{r} z{z}':A.pose(r,z)[0] for r,z in GR}}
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
def run(v,gap=None,ucs=200.,F0=FN0,delay=.085,trip=75e3,stop=True,relief=None,tv=.010,npk=25,T_=.45,dt=1e-4,free=False,fixed=False,sense='hitch'):
    """v m/s feed; gap None = inclusion under the picks, else rock again after gap (m). Feed stops 'delay' after the push passes 'trip'. relief: push (N) held by pose-set relief
    valves on the cylinders, time constant tv. free: arm starts unloaded. fixed: the fixed port reliefs of CR-D6 act. Returns peak push at the tool and peak load carried by the arm and by the hitch, all as push in N, per case"""
    c=crush(ucs,npk); F0=0. if free else F0; th=np.zeros((N,6)); w=np.zeros((N,6)); y=np.zeros((N,3)); g3=g[:,:,3:]; dg=np.abs(np.diagonal(g3,axis1=1,axis2=2)); f0=np.linalg.solve(np.swapaxes(g3,1,2),Je[:,3:,None])[:,:,0]*F0   # cylinder force carrying F0
    if free: w=thc*v
    d0=math.sqrt(F0/c) if gap is None else -gap; dm=np.full(N,max(d0,0)); tt=np.full(N,np.inf); pk=np.full(N,F0); ap=np.zeros(N); hp=np.zeros(N); Jce=np.einsum('nij,ni->nj',Jc,e); fcap=None if relief is None else relief*lev/dg; HI=CU*np.array(A.RELIEF_BAR[:3])*1e3-HOLD; LO=-CD*np.array(A.RELIEF_BAR[3:])*1e3-HOLD
    for i in range(int(T_/dt)):
        t=i*dt; x=np.einsum('nj,nj->n',Je,th)+d0; dm=np.maximum(dm,x); F=c*dm**2*np.clip((x-dm+.001)/.001,0,1)*(dm>0); pk=np.maximum(pk,F)
        fs=K*(y-np.einsum('nij,nj->ni',g,th)); ft=f0+fs; ap=np.maximum(ap,(np.abs(ft)*dg/lev).max(1))
        rd=F if sense=='hitch' else np.hypot(*np.einsum('nij,nj->ni',GI,ft).T); tt=np.where((rd>trip)&np.isinf(tt),t,tt); go=(t<tt+delay) if stop else np.ones(N,bool); yv=yd*(v*go)[:,None]
        if relief is not None:
            ex=np.sign(ft)*np.maximum(np.abs(ft)-fcap,0); yv=yv-ex/K/tv
        if fixed: yv=yv-(np.maximum(ft-HI,0)+np.minimum(ft-LO,0))/K/tv
        ac=np.einsum('nij,nj->ni',Mi,np.einsum('nji,nj->ni',g,fs)-np.einsum('ij,nj->ni',KB,th)-np.einsum('nij,nj->ni',Cq,w-(thc*(v*go)[:,None]))-Je*(F-F0)[:,None]); hp=np.maximum(hp,np.abs(F+CUT*np.einsum('nj,nj->n',Jce,ac))); w=w+ac*dt; th=th+w*dt; y=y+yv*dt
    return pk,ap,hp
GI=np.stack([np.linalg.pinv(np.linalg.solve(g[i][:,3:].T,Jt[i][:,3:].T)) for i in range(N)])   # tool push (2 components) from the three cylinder forces, for the fallback sensing
R=lambda x:np.sqrt(x*x+np.minimum(x,FT)**2)/1e3
def show(n,*rs,key=None):
    a,b,h=[max(float(R(r[i]).max()) for r in rs) for i in (0,1,2)]; i_=max(rs,key=lambda r:r[1].max()); w=cases[int(i_[1].argmax())]; lim=M2/1e3+.5
    print(f"  {n:72} picks {a:4.0f}  hitch {h:4.0f}  arm {b:4.0f} kN  {'OK' if max(a,b,h)<=lim else 'OK behind the hitch, picks over' if max(b,h)<=lim else 'OVER M2'}   ({w[0]}, {w[1]} deg)"); O[key or n]=dict(picks_kN=round(a),hitch_kN=round(h),arm_kN=round(b)); return a,h,b
GAPS=(.005,.01,.015,.02,.03,.05,.1,.2)
def both(n,**k): return show(n,run(**k),*[run(gap=h,**k) for h in GAPS],key=k.pop('key',None))
if __name__=='__main__':
    print(f"\nLimit M2 = {M2/1e3:.0f} kN resultant (push with the chain force). 'hitch' = what passes the hitch into arm and machine; 'arm' = same from joint moments; 'picks' also accelerates the cutter")
    print('== A. HARD INCLUSION 200 MPa under the picks at rated push')
    for v,d in ((.020,.085),(.020,.211),(.024,.085),(.035,.085),(.11,.085),(.34,.085)): show(f'inclusion, feed {v*1e3:.0f} mm/s, stop after {d*1e3:.0f} ms',run(v,delay=d))
    [show(f'inclusion, feed {v*1e3:.0f} mm/s, stop fails, fixed reliefs only, 0.45 s',run(v,stop=False,fixed=True)) for v in (.020,.11)]; show('inclusion, feed 20 mm/s, stop fails, 320 bar supply only, 0.45 s',run(.020,stop=False))
    print('== B. BREAKING INTO A VOID, worst of gaps 5-200 mm, far side 200 MPa')
    for v in (.020,.024,.035,.11): show(f'void, feed {v*1e3:.0f} mm/s, stop after 85 ms',*[run(v,gap=h) for h in GAPS])
    print('== B2. ONE SPOOL JAMS OPEN WHILE CUTTING 100 MPa ROCK: speeds from feed_flow.py for a fixed flow device of 20, 40, 80, 130 l/min; limiter stops the arm in 100 ms, reliefs act')
    [show(f'jammed spool, {q_} l/min device, {v*1e3:.0f} mm/s',run(v,delay=.100,fixed=True,ucs=100.)) for q_,v in ((20,.081),(40,.162),(80,.323),(130,.525))]
    print('== C. FREE ARM DRIVEN INTO ROCK'); [show(f'approach {v*1e3:.0f} mm/s, stop after 85 ms, fixed reliefs',run(v,gap=0.,free=True,fixed=True)) for v in (.020,.11,.34)]
    print('== D. SENSITIVITY at 20 mm/s and 85 ms, worst of inclusion and voids')
    K0,KB0=K.copy(),KB.copy()
    both('fixed reliefs act as well',v=.020,fixed=True); both('push 70 kN when it happens',v=.020,F0=70e3); both('inclusion and far side 300 MPa',v=.020,ucs=300.); both('stop 20 % slower (102 ms)',v=.020,delay=.102); both('guaranteed stop of package E, 100 ms',v=.020,delay=.100); both('100 ms, trip read 5 kN late (80 kN)',v=.020,delay=.100,trip=80e3); both('100 ms, trip at 80 kN, push 70 kN when it happens',v=.020,delay=.100,trip=80e3,F0=70e3); [both(f'fallback: push found from cylinder rod pins, {d_*1e3:.0f} ms, trip {t_/1e3:.0f} kN, {v_*1e3:.0f} mm/s',v=v_,delay=d_,trip=t_,sense='cylinder pins') for v_,d_,t_ in ((.020,.100,75e3),(.020,.100,65e3),(.015,.100,65e3))]; [both(f'slow feed {v_*1e3:.0f} mm/s, 100 ms, trip {t_/1e3:.0f} kN, push {f_/1e3:.0f} kN',v=v_,delay=.100,trip=t_,F0=f_) for v_,t_,f_ in ((.015,85e3,FN0),(.010,85e3,FN0),(.010,95e3,FN0),(.010,95e3,85e3),(.015,85e3,75e3))]; both('chain and push 61 kN (55 rpm, 150 kW), 100 ms',v=.020,delay=.100,F0=61e3)
    KB[:]=2*KB0; both('legs twice as stiff',v=.020); KB[:]=KB0; K[:]=1.2*K0; both('oil and plates 20 % stiffer',v=.020); K[:]=K0; both('feed 20 % fast (24 mm/s)',v=.024); both('arm supply orifice only: 40 l/min feed runaway (34 mm/s)',v=.034)
    print('== E. OIL FLOW'); ar=np.abs(np.diagonal(g[:,:,3:],axis1=1,axis2=2)); Aj=np.array([[D['cylinder_areas'][j]['area_cm2_'+x]/1e4 for x in ('push','pull')] for j in ('lift','stick','tilt')])
    need=np.where(yd>0,yd*Aj[:,0],-yd*Aj[:,1]).sum(1)*6e4*.020; dn=[i for i,(k,d) in enumerate(cases) if d==-90 and k.startswith('r5.05')]
    print(f"  oil for 20 mm/s: cutting down at r 5.05 m {need[dn].min():.0f}-{need[dn].max():.0f} l/min; any pose and direction, middle {np.median(need):.0f}, most {need.max():.0f}. 40 l/min gives {.020*40/need[dn].max()*1e3:.0f}-{.020*40/need[dn].min()*1e3:.0f} mm/s on the way down"); O['flow_20mm_s_l_min']=dict(cut_down=[round(float(need[dn].min())),round(float(need[dn].max()))],worst=round(float(need.max())))
    json.dump(O,open(A.HERE/'limiter_data.json','w'),indent=1)
