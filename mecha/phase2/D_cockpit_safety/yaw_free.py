"""One leg yaw joint without hold on 25 deg: can the other legs keep the machine still? Own limit-load check (linear programme), static.
Every stance foot pushes with three force components. Limits: no pulling on the ground, friction, hip and knee cylinders at the lowest relief opening (332 bar), yaw cylinders at theirs (304 bar).
s = smallest share of all cylinder limits that balances weight + 0.05 g + 0.05 m centre-of-mass error; s below 1 holds. A leg with no yaw hold carries no force across its own direction.
Every phase of the slope gait, start and end, ahead and astern, every 30 deg of heading. Writes yaw_free.json. About 60 s. Foot friction per case is params mu_walk; also run at 0.6."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,numpy as np; sys.dont_write_bytecode=True
from scipy.optimize import linprog
import stability_d as D; from machine import f; from legmodel import *
c=D.c; g=c['leg_geometry']; K=c['leg_linkage']; W=D.W; MU=f.S['mu_walk']['value']; HIPREL,YAWREL=332.,304.; Y=K['yaw']; YA=(area(Y['bore'])+ann(Y['bore']) if Y['bore'] in BORES else None)
s_={k:dict(which=k,n=K[k]['n'],bore=K[k]['bore'],rod=K[k]['rod'],a=K[k]['base_arm_m'],b=K[k]['lug_arm_m'],g=math.radians(K[k]['offset_deg']),sign=K[k]['sign']) for k in ('hip','knee')}
AX=[np.array([l['foot'][0],l['foot'][1]-math.copysign(g['nominal_reach_m']+g['coxa_m'],l['foot'][1])]) for l in c['legs']]; ZH=g['femur_joint_height_m']
def pose(ph,fr,ast,z,slope=25,lean=20,up=D.UP):
    ids,p=D.feet(ph,fr,ast); u=np.array([math.cos(math.radians(z)),math.sin(math.radians(z))]); a,b=math.radians(slope),math.radians(lean); Ru,Rb=D.rot(u,a),D.rot(u,b)
    X=((np.c_[p,np.zeros(len(p))]@Ru.T)+np.r_[up*math.cos(a)*u,0])@Rb-np.r_[D.SH,0]; nb=Rb.T@Ru@np.r_[0,0,1.]                       # feet and ground normal in the body frame
    cgb=np.array(D.cg)+Rb.T@np.r_[D.ERR*u,0]; w=Rb.T@np.r_[D.ACC*u*W,-W]; L_=[]
    for i,n in enumerate(ids):
        d=X[i,:2]-AX[D.IDS.index(n)]; R=np.hypot(*d); er=np.r_[d/R,0]; et=np.cross([0,0,1.],er); r,zd=R-g['coxa_m'],ZH-X[i,2]; q={}
        for w_,j in (('hip',2),('knee',3)):
            th,kn,*_=torques(g,r,zd,1.,0.); col=[]
            for sg in (1.,-1.): col.append(float(bar(s_[w_],th,kn,sg)))
            tn,to=torques(g,r,zd,1.,0.)[j],torques(g,r,zd,0.,1.)[j]; q[w_]=(float(tn),float(to),col)
        L_.append((n,X[i],er,et,R,q))
    return L_,nb,cgb,w
def solve(P_,free=(),lost=(),mu=MU):
    L_,nb,cgb,w=P_; L_=[l for l in L_ if l[0] not in lost]; n=len(L_); A=[];b=[];E=np.zeros((6,3*n+1)); t1=np.cross(nb,[1.,0,0]); t1/=np.linalg.norm(t1); t2=np.cross(nb,t1)
    for i,(nm,X,er,et,R,q) in enumerate(L_):
        B=np.c_[er,et,[0,0,1.]]; E[:3,3*i:3*i+3]=B; E[3:,3*i:3*i+3]=np.cross(X-cgb,B.T).T
        for a_ in np.radians(np.arange(0,360,30)):                                             # friction cone, 12 inner faces
            v=np.zeros(3*n+1); v[3*i:3*i+3]=((math.cos(a_)*t1+math.sin(a_)*t2)-mu*math.cos(math.radians(15))*nb)@B; A.append(v); b.append(0)
        for w_ in ('hip','knee'):
            tn,to,(cp,cm)=q[w_]
            for sg,k in ((1,cp),(-1,cm)): v=np.zeros(3*n+1); v[3*i]=sg*to*k/HIPREL; v[3*i+2]=sg*tn*k/HIPREL; v[-1]=-1; A.append(v); b.append(0)
        for sg in (1,-1):
            v=np.zeros(3*n+1); v[3*i+1]=sg
            if nm not in free: v[3*i+1]=sg*R/Y['arm_m']/YA/100/YAWREL; v[-1]=-1
            A.append(v); b.append(0)
    r=linprog(np.r_[np.zeros(3*n),1],A_ub=np.array(A),b_ub=b,A_eq=E,b_eq=-np.r_[w,0,0,0],bounds=[(None,None)]*(3*n)+[(0,None)],method='highs'); return r.x[-1] if r.success else 9.99
if __name__=='__main__':
    assert YA is not None; R0=g['nominal_reach_m']+g['coxa_m']; top=320*1.05; Fs=top*100*YA*Y['arm_m']/R0
    print(f"  yaw axis to foot {R0:.2f} m; side force at the foot at the yaw relief 304 / 336 bar: {304*100*YA*Y['arm_m']/R0:.0f} / {Fs:.0f} kN; friction grip of a 124 / 197 kN foot at {MU}: {124*MU:.0f} / {197*MU:.0f} kN"); O={'R':R0,'Fs':Fs}
    SETS={'all hold':[()],'one yaw free':[(i,) for i in D.IDS],'corner pair free':D.CORNER,'one side free':[('L1','L2','L3','L4'),('R1','R2','R3','R4')],'all free':[tuple(D.IDS)]}
    Tm=304*100*YA*Y['arm_m']; Tx=top*100*YA*Y['arm_m']
    def PS_(lean,up=D.UP,dz=30): return [(pose(ph,fr,a,z,25,lean,up),(ph,fr,'astern' if a else 'ahead',z)) for a in (False,True) for ph in range(8) for fr in (0,1) for z in range(0,360,dz)]
    def run(nm,PS,S,mu,lost=False):
        v=[(solve(p,() if lost else k,k if lost else (),mu),w_,k) for p,w_ in PS for k in S if len(k)!=1 or any(l[0]==k[0] for l in p[0])]; x=max(v,key=lambda t:t[0]); bad=float(np.mean([t[0]>1 for t in v])); O[nm]=[round(float(x[0]),2),round(bad,3)]
        print(f'  {nm}: worst share of cylinder limits',f'{x[0]:.2f}' if x[0]<9 else 'none, no balance possible',f'; {bad*100:.0f} % of cases cannot be held; worst at phase, end, direction, heading {x[1]}, legs {x[2]}',flush=True); return x[0]
    ONE=[(i,) for i in D.IDS]; SIDE=[('L1','L2','L3','L4'),('R1','R2','R3','R4')]; P20=PS_(20)
    h0=run('lean 20, all hold',P20,[()],MU); run('lean 20, one yaw free',P20,ONE,MU); run('lean 20, one corner pair yaw free',P20,D.CORNER,MU); run('lean 20, four legs of one side yaw free',P20[::2],SIDE,MU); run('lean 20, all eight yaw free',P20[::2],[tuple(D.IDS)],MU); run('lean 20, one leg lost',P20,ONE,MU,True)
    run('lean 20, friction 0.6, one yaw free',P20,ONE,.6); run('lean 22.8, one yaw free',PS_(22.8),ONE,MU)
    run('lean 22.8, shift 0.074, one leg lost',PS_(22.8,.074),ONE,MU,True)
    print(f'  yaw driven at full pressure ({top:.0f} bar): torque {Tx:.0f} kNm at most. A neighbour it strikes resists with its yaw cylinders {Tm:.0f} x (1 - {h0:.2f} already used) + grip of a 124 kN foot {124*MU*R0:.0f} = {Tm*(1-h0)+124*MU*R0:.0f} kNm (static)'); O['strike']=[round(Tx),round(Tm*(1-h0)+124*MU*R0)]
    PBc=D.PB; O['bars']={}
    for lean,up in ((21,.074),(21.8,.074),(22,.074),(22.8,.074)):
        r=D.case(25,lean,up=up,load=True,az=range(0,360,30)); O['bars'][f'{lean}/{up}']=[round(r[0],2),round(r[2]*PBc)]; print(f'  one leg lost, lean {lean}, shift {up}: margin {r[0]:.2f} m, hip {r[2]*PBc:.0f} bar at worst reach, own model (lowest relief 332)',flush=True)
    json.dump(O,open(D.H/'yaw_free.json','w'),indent=1)
