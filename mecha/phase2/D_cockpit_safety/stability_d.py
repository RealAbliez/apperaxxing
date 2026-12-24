"""Independent check of lean limit and lost-leg margins (does not use firstpass.walking or package E code).
Feet stand on a plane tilted by the slope; the body is levelled by LEV about the ground origin and held uphill by the shift in params.
Every phase of the slope gait, start and end, every fall-line direction (15 deg). Added against the machine: 0.05 g horizontal and 0.05 m centre-of-mass error, both in the
worst direction for each edge. Leg loads: 'best' = smallest possible worst leg (load sharing works), 'stiff' = least-norm split with no foot pulling. A relief that opens sheds load towards the 'best' split, so 'best' decides whether the machine stays up. Static. Writes stability_d.json. About 50 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,pathlib,numpy as np
from itertools import combinations; from scipy.optimize import linprog,nnls
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); sys.dont_write_bytecode=True; from machine import f,P,M
c=M(); m,cg=f.masses(c,'walk'); W=m*9.81e-3; G_=c['gait']; S=G_['stride_m']; IDS=[l['id'] for l in c['legs']]; F0=np.array([l['foot'][:2] for l in c['legs']],float)
SH=np.array(G_['body_shift_xy_per_phase'],float)[0]; UP=G_['uphill_shift_m']; ACC,ERR=.05,.05; L=json.load(open(H.parent/'loads/loads.json')); PB=L['joints']['pressure_bar_W4']['hip']/L['foot']['W4_leg_lost_static_vertical']
ORD=[p[0] for p in G_['phases']]; CORNER=[('L1','L2'),('L3','L4'),('R1','R2'),('R3','R4')]; DIAG=[('L1','R4'),('L4','R1'),('L2','R3'),('L3','R2')]
def feet(ph,fr,astern=False):
    o=ORD[::-1] if astern else ORD; d=-1 if astern else 1; ids=[];p=[]
    for i,n in enumerate(IDS):
        if o[ph]==n: continue
        ids.append(n); p.append(F0[i]+[d*S*(.5-(((ph-o.index(n)-1)%8)+fr)/7),0])
    return ids,np.array(p)
def rot(u,t): k=np.array([-u[1],u[0],0.]); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K   # tips z toward u (downhill)
def margin(p,q):
    best=9e9; n=len(p); cen=p.mean(0)          # distance to every supporting line that has all feet on one side
    for i in range(n):
        for j in range(n):
            t=p[j]-p[i]; l=math.hypot(*t)
            if i==j or l<1e-9: continue
            nrm=np.array([-t[1],t[0]])/l; s=(p-p[i])@nrm
            if s.min()>-1e-9: best=min(best,float((q-p[i])@nrm))
    return best
def best_load(p,q): n=len(p); r=linprog(np.r_[np.zeros(n),1],A_ub=np.c_[np.eye(n),-np.ones(n)],b_ub=np.zeros(n),A_eq=np.c_[np.vstack([np.ones(n),p.T]),np.zeros(3)],b_eq=W*np.r_[1,q],method='highs'); return r.x[-1] if r.success else math.inf
def case(slope,lean,up=UP,sets='one',load=False,az=range(0,360,15),err=ERR):
    mm=9e9; hi=0; st=0; a,b=math.radians(slope),math.radians(lean)
    for ast in (False,True):
        for ph in range(8):
            for fr in (0,1):
                ids,p=feet(ph,fr,ast)
                for z in az:
                    u=np.array([math.cos(math.radians(z)),math.sin(math.radians(z))]); Ru,Rb=rot(u,a),rot(u,b)
                    pp=(np.c_[p,np.zeros(len(p))]@Ru.T)[:,:2]; body=np.r_[SH,0]+np.array([cg[0],cg[1],cg[2]]); q=(Rb@body)[:2]-(up*math.cos(a))*u if slope>0 else body[:2]
                    q=q+ACC*cg[2]*u
                    if sets=='none': gone=[()]
                    elif sets=='one': gone=[(k,) for k in ids]
                    elif sets=='corner': gone=CORNER
                    elif sets=='diag': gone=DIAG
                    else: gone=list(combinations(ids,2))
                    for g in gone:
                        keep=[k for k,n in enumerate(ids) if n not in g]; k=margin(pp[keep],q)-err; mm=min(mm,k)
                        if load and k+err>0:
                            hi=max(hi,best_load(pp[keep],q)); A=np.vstack([np.ones(len(keep)),pp[keep].T]); b_=W*np.r_[1,q]; v=np.linalg.lstsq(A,b_,rcond=None)[0]
                            if v.min()<0: v=nnls(np.vstack([A*1e3,np.eye(len(keep))]),np.r_[b_*1e3,np.zeros(len(keep))])[0]
                            st=max(st,v.max())
    return mm,hi,st
FR=[(-5.0,-1.3),(-5.0,1.3),(4.85,-1.3),(4.85,1.3)]; BELLY=1.27   # frame underside corners and height over the feet (package A figure quoted by E)
def landed(slope):
    """both legs of one corner controller lost with one more in the air: does the machine come to rest on its frame corner, or roll on? Static margin of the centre of mass inside
    remaining feet + frame corner after the body has turned about the support edge until the corner touches. Legs still standing are taken as rigid"""
    mm=9e9; tl=0; a=math.radians(slope); b=math.radians(max(0,slope-5))
    for ph in range(8):
        for g in CORNER:
            ids,p=feet(ph,0); k=[i for i,n in enumerate(ids) if n not in g]; pp=np.c_[p[k],np.zeros(len(k))]
            for z in range(0,360,15):
                u=np.array([math.cos(math.radians(z)),math.sin(math.radians(z))]); Ru,Rb=rot(u,a),rot(u,b); X=pp@Ru.T; cm=Rb@np.r_[SH+cg[:2],cg[2]]-np.r_[(UP if slope>5 else 0)*u,0]; q=cm[:2]+ACC*cg[2]*u
                if margin(X[:,:2],q)>=0: continue
                cr=np.array([Rb@np.r_[np.array(c_)+[SH[0],0],BELLY] for c_ in FR]); best=None; n=len(X)
                for i in range(n):
                    for j in range(n):
                        t=X[j]-X[i]; l=np.linalg.norm(t[:2])
                        if i==j or l<1e-9: continue
                        nr=np.array([-t[1],t[0]])/l
                        if ((X[:,:2]-X[i,:2])@nr).min()<-1e-9: continue
                        s=(q-X[i,:2])@nr
                        if s<0 and (best is None or s<best[0]): best=(s,i,j)
                _,i,j=best; ax=(X[j]-X[i])/np.linalg.norm(X[j]-X[i]); N=Ru@np.r_[0,0,1.]
                for t in np.radians(np.arange(0,70,.5)):     # turn the body about the edge until a corner reaches the ground plane; feet on the edge stay, others lift
                    K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Q=np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K; Q=Q.T if (Q@np.r_[0,0,1.])[:2]@np.r_[-ax[1],ax[0]]>0 else Q
                    c2=(cr-X[i])@Q.T+X[i]
                    if ((c2-X[i])@N).min()<=0: break
                w=((c2-X[i])@N)<.3; cm2=Q@(cm-X[i])+X[i]; poly=np.vstack([X[[i,j],:2],c2[w][:,:2]]); q2=cm2[:2]
                mm=min(mm,margin(poly,q2) if len(poly)>2 else -9); tl=max(tl,math.degrees(math.acos(min(1,(Q@Rb)[2,2]))))
    return mm,tl
if __name__=='__main__':
    print(f'mass {m:.0f} kg, W {W:.1f} kN, cg {cg.round(3)}, stride {S}, uphill {UP}, hip bar per kN {PB:.3f}'); O={'PB':PB}
    O['lean']={}
    for lean in (20,21,22,23,24,25):
        r=case(25,lean,load=True); O['lean'][lean]=[round(x,3) for x in r]+[round(r[1]*PB),round(r[2]*PB)]; print(f'  slope 25, lean {lean}: lost-leg margin {r[0]:.3f} m; worst leg {r[1]:.0f} kN = {r[1]*PB:.0f} bar with load sharing, {r[2]:.0f} kN = {r[2]*PB:.0f} bar without')
    r=case(25,22,up=0,load=True); O['no_shift_22']=[round(x,3) for x in r]+[round(r[1]*PB)]; print(f'  slope 25, lean 22, no uphill shift: {r[0]:.3f} m, {r[1]*PB:.0f} bar')
    O['two']={}
    for sl in (0,10,25):
        a=max(0,sl-5); r=[case(sl,a,sets=k)[0] for k in ('one','corner','diag','two')]; O['two'][sl]=[round(x,3) for x in r]; print(f'  slope {sl}, one leg in the air: margin after losing one leg {r[0]:.2f}, both legs of one corner {r[1]:.2f}, a diagonal pair (L1+R4, L4+R1, L2+R3, L3+R2) {r[2]:.2f}, any two {r[3]:.2f} m')
    O['landed']={}
    for sl in (0,10,25): mm,tl=landed(sl); O['landed'][sl]=[round(mm,2),round(tl)]; print(f'  slope {sl}: corner pair lost, body comes down on the frame corner at up to {tl:.0f} deg to gravity; static margin on the remaining edge plus that corner {mm:.2f} m')
    y=case(25,20,sets='corner',az=(0,180))[0]; O['two_fall_line_25']=round(y,3); print(f'  slope 25, machine pointing up or down the fall line, corner pair lost: {y:.2f} m')
    json.dump(O,open(H/'stability_d.json','w'),indent=1)
