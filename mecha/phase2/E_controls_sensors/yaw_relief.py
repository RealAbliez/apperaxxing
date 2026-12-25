"""Package E: one more leg lost on 25 deg while the yaw cylinders can hold only their relief pressure (review finding on load case W4). For every step of every released slope manoeuvre (lower_body.py setting: uphill 0.30 m at its 0.26 and 0.34 m trips, lean 21 deg, D-48 mass centre),
one leg is in the air and one more is lost: six feet are left. 0.05 g pushes downhill, uphill and to both sides.
1. All feet carry load parallel to the effective weight, shared equally as in gait_check.py: yaw pressure needed. 2. If that is over a relief: a linear programme looks for any set of foot forces that balances the machine with friction 0.7, yaw, hip and knee inside 304 and 332 bar and no foot over 373 kN; it returns the lowest highest yaw pressure
(a structure that yields at constant force stands if such a set exists). 3. For the 40 cases with the highest yaw pressure and about 110 spread over the rest above 215 bar: how the loads really move. Least elastic energy from the loads before the loss, reliefs as plastic limits, friction cones; leg stiffness of fault_model.py on rock. Foot load is not limited there but reported. Friction movement follows the cone's own normal, an approximation.
The peak in the first 0.1 s is taken as 485/373 = 1.30 times the static weight, held still: more than the short real peak can turn a leg. Yaw lever 0.32 m times cos(yaw). Writes yaw_relief_results.json. Usage: yaw_relief.py. One thread"""
import json,time,io,contextlib; import numpy as np, lower_body as LB, gait_check as G, gait_starts as S, fault_model as FM; from lower_body import *; from scipy.optimize import linprog,minimize,lsq_linear
AY,ARM=FM.A_Y,FM.ARM; CAP=dict(yaw=304e2,hip=332e2,knee=332e2); MU=.7; O={}; LIMF=373.; DYN=485/373; PSI=np.arange(8)*math.pi/4      # CAP kN/m2
def recs():
    G.LEV=rd(25-TRIP); dl=FM.setm(); LB.S.CG=G.CG; o=[]
    for nm,s in [(S.MAN[i][0]+t_,man(i,h_,-.17 if i in (2,3,4,5) else 0,dl)) for h_,t_ in ((.26,''),(.34,', other trip')) for i in range(8)]+[('along a 0.5 m step',steps(.26,.2,dl,.6)),('along a 0.5 m step, other trip',steps(.34,.2,dl,.6)),('across a 0.5 m step',across(.14,.2,dl)),('across a 0.5 m step, other trip',across(.22,.2,dl)),('across toe and crest',crest(.26,.2,dl)),('across toe and crest, other trip',crest(.34,.2,dl))]:
        G.Sim.rec=[]; s(); q=[r for r in G.Sim.rec if len(r['ids'])==7]; G.Sim.rec=None; o.append((nm,q))
    return o
def pack(r,m):
    """forces to cylinder pressures for the feet of one instant; F in kN, world axes"""
    c=FM.make(r,list(r['ids']),r['F'],r['gc'],None,'',(0,0,0),m,'rock'); lev=np.cos(np.radians(r['ya'])); return c,lev
def need(c,lev,f):
    """kN/m2 in hip, knee (bore side when positive, rod side when negative) and yaw"""
    P=-np.einsum('jab,ja->jb',c['J'],f); a=lambda x,b,q: np.where(x>0,x/b,x/q); return np.c_[a(P[:,0],FM.A_H,2*FM.AR_H),a(P[:,1],FM.A_K,FM.AR_K),P[:,2]/(AY*lev)]
def grav(c,kp,u,W_):
    hz=ACC*(c['gc'][2]-c['F'][:,2].mean()); g=np.r_[ACC*u,-1.]; N=f.loads(c['F'][kp][:,:2],c['gc'][:2]+hz*u,W_); return N[:,None]*np.r_[-ACC*u,1.][None],W_*g if False else -W_*np.r_[ACC*u,-1.]*np.array([1,1,1.])
def eq(c,kp,u,W_):
    """balance: sum f = weight up and push held; moments about the mass centre"""
    n=len(kp); A=np.zeros((6,3*n))
    for i,j in enumerate(kp):
        A[:3,3*i:3*i+3]=np.eye(3); x,y,z=c['rf'][j]; A[3:,3*i:3*i+3]=[[0,-z,y],[z,0,-x],[-y,x,0]]
    return A,np.r_[-ACC*u*W_,W_,0,0,0]
def cone(c,kp,lev,capN=True,caps=CAP):
    """rows G f <= h: hip, knee, yaw both ways, friction (8 sides, inside the cone), foot load"""
    R=[];h=[];tag=[]
    for i,j in enumerate(kp):
        J=c['J'][j]; row=lambda v: np.concatenate([np.zeros(3*i),v,np.zeros(3*(len(kp)-i-1))])
        for a,(k_,ap,am) in enumerate((('hip',FM.A_H,2*FM.AR_H),('knee',FM.A_K,FM.AR_K),('yaw',AY*lev[j],AY*lev[j]))): R+= [row(-J[:,a]),row(J[:,a])]; h+=[caps[k_]*ap,caps[k_]*am]; tag+=[(i,k_,1),(i,k_,-1)]
        for p in PSI: t=c['TT']@np.array([math.cos(p),math.sin(p)]); R.append(row(t-MU*math.cos(math.pi/8)*c['nn'])); h.append(0.); tag.append((i,'slip',p))
        if capN: R.append(row(np.array([0,0,1.]))); h.append(LIMF); tag.append((i,'foot',0))
    return np.array(R),np.array(h),tag
def lp(c,kp,lev,u,W_):
    A,b=eq(c,kp,u,W_); Gm,h,tag=cone(c,kp,lev); y=[k for k,t in enumerate(tag) if t[1]=='yaw']; B=np.c_[Gm,np.zeros(len(Gm))]; hh=h.copy(); B[y,-1]=-h[y]; hh[y]=0.      # yaw <= s x 304
    q=linprog(np.r_[np.zeros(3*len(kp)),1.],B,hh,np.c_[A,np.zeros(6)],b,[(None,None)]*(3*len(kp))+[(0,None)],method='highs'); return (q.x[-1]*304,q.x[:-1].reshape(-1,3)) if q.status==0 else (None,None)
def real(c,kp,lev,u,W_,start,caps=CAP,W0=None):
    """forces after the loss: least 0.5 (f-f0) C (f-f0), balance and limits kept. Then the body movement and what every relief gave way"""
    n=len(kp); A,b=eq(c,kp,u,W_); Gm,h,tag=cone(c,kp,lev,False,caps); al=list(range(c['n'])); N7=f.loads(c['F'][:,:2],c['gc'][:2],W0 or W_); f0=np.c_[np.zeros((c['n'],2)),N7][kp].ravel(); C=np.zeros((3*n,3*n))
    for i,j in enumerate(kp): C[3*i:3*i+3,3*i:3*i+3]=np.linalg.inv(c['K'][j])*1e3      # mm per kN
    q=minimize(lambda x: .5*(x-f0)@C@(x-f0),start.ravel(),jac=lambda x: C@(x-f0),constraints=[dict(type='eq',fun=lambda x: A@x-b,jac=lambda x: A),dict(type='ineq',fun=lambda x: h-Gm@x,jac=lambda x: -Gm)],method='SLSQP',options=dict(maxiter=300,ftol=1e-7)); x=q.x
    act=np.where(h-Gm@x<1e-2*np.maximum(1,abs(h)/100))[0]; M_=np.c_[A.T,Gm[act].T]; sc=np.linalg.norm(M_,axis=0); s=lsq_linear(M_/sc,-C@(x-f0),([-np.inf]*6+[0.]*len(act),np.inf)); lam=s.x/sc; res=np.abs(M_@lam+C@(x-f0)).max(); gv={}
    for k_,i_ in zip(act,range(6,6+len(act))):
        if lam[i_]>1e-9: i,nm,_=tag[k_]; mm=lam[i_]*np.linalg.norm(Gm[k_]); gv[i,nm]=gv.get((i,nm),0)+mm
    turn=max([math.degrees(v/1e3/np.linalg.norm((c['J'][kp[i]][:,2]))/ARM/1.) if False else math.degrees(v/1e3/(np.linalg.norm(c['J'][kp[i]][:,2])*ARM)) for (i,nm),v in gv.items() if nm=='yaw'],default=0.); mm=lambda k_: max([v for (i,nm),v in gv.items() if nm==k_],default=0.)
    return bool(q.success and res<.3),x.reshape(-1,3),dict(yaw_turn_deg=turn,foot_moves_mm_yaw=mm('yaw'),foot_moves_mm_hip=mm('hip'),foot_moves_mm_knee=mm('knee'),foot_slips_mm=mm('slip'),body_moves_mm=float(np.linalg.norm(lam[:3])),kkt_mm=float(res))
def side(c,kp,x): t=c['T'][kp]; return np.abs((x*t).sum(1))
if __name__=='__main__':
    t0=time.time(); Q=recs(); print('instants',sum(len(q) for _,q in Q),round(time.time()-t0),flush=True)
    for m in (76.5,78.,80.):
        W_=m*9.81; tot=over=bad=0; top=[]; LOW_=215*m/76.5; wneed=0.; wlp=0.; by={}; wf=[]
        for nm,q in Q:
            for r in q:
                c,lev=pack(r,m*1e3); g=r['g']/np.linalg.norm(r['g']) if np.linalg.norm(r['g'])>1e-6 else np.array([1.,0]); 
                for k in range(c['n']):
                    kp=[j for j in range(c['n']) if j!=k]
                    for iu,u in enumerate((-g,g,np.array([-g[1],g[0]]),np.array([g[1],-g[0]]))):
                        N=f.loads(c['F'][kp][:,:2],c['gc'][:2]+ACC*(c['gc'][2]-c['F'][:,2].mean())*u,W_); fx=N[:,None]*np.r_[-ACC*u,1.]; p=need(dict(J=c['J'][kp]),lev[kp],fx)/100; tot+=1; ym=float(abs(p[:,2]).max()); w=by.setdefault(nm,[0.,0.,0]); w[0]=max(w[0],ym)
                        if ym>LOW_: top.append((ym,nm,r['who'],round(float(r['t']),1),IDS[c['ids'][k]],iu,r,kp,u,fx))
                        if ym<=304 and abs(p[:,:2]).max()<=332 and N.max()<=373.5: continue
                        over+=1; v,x=lp(c,kp,lev,u,W_); w[2]+=1
                        if v is None or v>304.05: bad+=1; wf.append((nm,r['who'],IDS[c['ids'][k]],iu,None if v is None else round(v))); w[1]=max(w[1],v or 9999.)
                        else: w[1]=max(w[1],v)
        top.sort(key=lambda z:-z[0]); T_=f'{m} t'; O[T_]=dict(cases=tot,over_a_relief_with_equal_sharing=over,no_balance_found=bad,highest_yaw_bar_equal_sharing=round(max(w[0] for w in by.values())),yaw_bar_needed_with_best_sharing=round(max(w[1] for w in by.values())),by_manoeuvre={k:dict(yaw_bar_equal=round(w[0]),yaw_bar_best=round(w[1]),cases_over=w[2]) for k,w in by.items()},first_without_balance=wf[:5]); print(T_,O[T_],round(time.time()-t0),flush=True)
        sel=top[:40]+top[40::max(1,len(top)//110)]; R=[]
        for ym,nm,who,t,lost,iu,r_,kp,u,x in sel:
            c,lev=pack(r_,m*1e3); ok,xr,d=real(c,kp,lev,u,W_,x); big=dict(yaw=1e6,hip=1e6,knee=1e6); ok2,xe,_=real(c,kp,lev,u,W_,xr,big); p=need(dict(J=c['J'][kp]),lev[kp],xr)/100; pe=need(dict(J=c['J'][kp]),lev[kp],xe)/100
            R.append(dict(case=f'{nm}, {who}, t {t}, then lose {lost}, push {("down","up","left","right")[iu]}',ok=ok,yaw_bar_without_relief=float(abs(pe[:,2]).max()),yaw_bar=float(abs(p[:,2]).max()),hip_knee_bar=float(abs(p[:,:2]).max()),foot_kN=float(xr[:,2].max()),foot_kN_without_relief=float(xe[:,2].max()),side_kN=float(side(c,kp,xr).max()),side_kN_without_relief=float(side(c,kp,xe).max()),**d))
        good=[r for r in R if r['ok']]; M=lambda k_: round(max(r[k_] for r in good),2); O[T_]['loads_after_the_loss']=dict(solved=len(good),tried=len(R),**{k_:M(k_) for k_ in good[0] if k_ not in ('case','ok')},worst_foot=max(good,key=lambda r:r['foot_kN'])['case']); print('   ',O[T_]['loads_after_the_loss'],round(time.time()-t0),flush=True); R=[]
        for ym,nm,who,t,lost,iu,r_,kp,u,x in sel:
            c,lev=pack(r_,m*1e3); ok,xr,d=real(c,kp,lev,u,W_*DYN,x*DYN,W0=W_); ok2,xe,_=real(c,kp,lev,u,W_*DYN,xr,dict(yaw=1e6,hip=1e6,knee=1e6),W0=W_); p,pe=(need(dict(J=c['J'][kp]),lev[kp],y)/100 for y in (xr,xe))
            if ok and ok2: R.append(dict(case=f'{nm}, {who}, t {t}, then lose {lost}, push {("down","up","left","right")[iu]}',yaw_bar_without_relief=float(abs(pe[:,2]).max()),yaw_bar=float(abs(p[:,2]).max()),hip_knee_bar=float(abs(p[:,:2]).max()),foot_kN=float(xr[:,2].max()),foot_kN_without_relief=float(xe[:,2].max()),side_moment_kNm=float((abs(p[:,2])*1e2*AY*lev[kp]*ARM).max()),side_moment_kNm_without_relief=float((abs(pe[:,2])*1e2*AY*lev[kp]*ARM).max()),**d))
        O[T_]['peak_as_1.30_times_static']=dict(solved=len(R),tried=len(sel),yaw_opens_in=sum(q['yaw_turn_deg']>1e-3 for q in R),**{k_:round(max(q[k_] for q in R),2) for k_ in R[0] if k_!='case'},worst_turn=max(R,key=lambda q:q['yaw_turn_deg'])['case']); print('    peak',O[T_]['peak_as_1.30_times_static'],round(time.time()-t0),flush=True)
    json.dump(O,open(HERE/'yaw_relief_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
