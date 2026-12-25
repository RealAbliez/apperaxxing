"""Review E, Recheck 1: own_dyn.py extended for the command check of repair 2. New: the machine walks when the fault comes (healthy cylinders go on with the plan), valves shut at a fixed time or by the trip, spools open over a lag,
limiters can be jammed, the press-down path may have no hardware cap, a landing leg can be part loaded already, small commands inside the check band.
Base text: own dynamic model for safety function SF02b: a rigid machine on legs with real linkage geometry.
Differences from package E's model, on purpose: each cylinder (hip pair, knee, yaw pair) is a separate fault command, so a foot also moves inward and outward; leg stiffness comes from the oil columns of the
actual pose plus ground and steel, coupled in three directions; the friction cone stands on the real ground plane, not on the horizontal; commands may change with time.
Ground kv MN/m: rubble 19, floor 48, rock 200, sideways 0.8 of that. Steel 200 / 60 / 40 MN/m (vertical, radial, sideways) ASSUMED. Oil 1.2 GPa. Damping about 5 % from 17 to 40 rad/s (2.4 % from mass, the rest from stiffness). Settled = mean of the last 0.4 s, 1.0 s after shutting. Friction 0.7 unless named."""
import math; import numpy as np; from numba import njit
from own_gait import *
AR=lambda d: math.pi/4*(d/1e3)**2
LK=M['leg_linkage']; H_,K_=LK['hip'],LK['knee']; AbH,ArH=AR(H_['bore']),AR(H_['bore'])-AR(H_['rod']); AbK,ArK=AR(K_['bore']),AR(K_['bore'])-AR(K_['rod']); AY=2*AR(160)-AR(110); ARM=.32; BETA=1.2e9
def legkin(B,i):
    """femur, knee geometry; cylinder lengths and Jacobian d(foot in body axes)/d(hip length, knee length, yaw cylinder travel); oil stiffness of each group, N/m"""
    yaw,r,z,rho=legpose(B,i); d=math.hypot(r,z); be=math.acos((FEM**2+d*d-TIB**2)/(2*FEM*d)); th=math.atan2(-z,r)+be; kr,kz=FEM*math.cos(th),FEM*math.sin(th); ti=math.atan2(-z-kz,r-kr); kn=th-ti
    ph=math.pi/2-th+math.radians(H_['offset_deg']); a,b=H_['base_arm_m'],H_['lug_arm_m']; L1=math.sqrt(a*a+b*b-2*a*b*math.cos(ph)); dL1=a*b*math.sin(ph)/L1          # per rad of ph; ph falls as th rises
    pk=math.pi-kn+math.radians(K_['offset_deg']); a,b=K_['base_arm_m'],K_['lug_arm_m']; L2=math.sqrt(a*a+b*b-2*a*b*math.cos(pk)); dL2=a*b*math.sin(pk)/L2
    # foot (outward r, up w=-z): rotation of the whole leg about the hip by dth moves it (z, r)*dth in (r, up); knee fold kn = th - ti: with th fixed, dti = -dkn
    e=np.array([(B[0]-FT[i,0]),(B[1]-SIDE[i]*YAWY),0.])/rho; t=np.array([-e[1],e[0],0.]); zz=np.array([0,0,1.])
    vth=e*z+zz*r; dr,dz=r-kr,-z-kz; vti=e*(-dz)+zz*dr
    # hip length L1 depends on ph = pi/2 - th + g : dth = -dL/dL1 (whole leg turns, knee length fixed so kn fixed). knee: pk = pi - kn + g, dkn = -dL/dL2, dti = +dL/dL2
    J=np.stack([-vth/dL1,vti/dL2,t*rho/ARM],1)
    s1,s2=H_['stroke_m'],K_['stroke_m']; m1,m2=1.439,1.613      # mid pin lengths
    x1=min(s1,max(0,L1-(m1-s1/2)))+.03; x2=min(s2,max(0,L2-(m2-s2/2)))+.03
    k1=BETA*(2*AbH**2/(AbH*x1+.0015)+ArH**2/(ArH*(s1+.06-x1)+.0015)); k2=BETA*(AbK**2/(AbK*x2+.0015)+ArK**2/(ArK*(s2+.06-x2)+.0015)); k3=BETA*(AR(160)**2/(AR(160)*.21+.0012)+(AR(160)-AR(110))**2/((AR(160)-AR(110))*.21+.0012))
    return J,np.array([k1,k2,k3]),rho,t,e
STEEL=np.diag([60e6,40e6,200e6])
def case(p,Wk,kg,up=None,fric_plane=True,imb=None,likeE=False,vel=None,pre=0.):
    """one instant of a gait as a dynamic case. up: tuple of legs just landed (not loaded yet)"""
    ids=p['ids']; n=len(ids); F=p['F']; c=p['c']; R=p['R']; N0=share(F,c,Wk); Nex=N0.copy(); landed=np.zeros(n)
    if up:
        j=[q for q in range(n) if IDS[ids[q]] in up]; kp=[q for q in range(n) if q not in j]; N0=np.zeros(n); s_=share(F[kp],c,Wk); N0[kp]=s_ if s_ is not None else np.nan; N0=(1-pre)*N0+pre*Nex; landed[j]=1
    if N0 is None: return None
    if imb is not None:
        A=np.vstack([np.ones(n),(F[:,:2]-c[:2]).T]); null=np.eye(n)-np.linalg.pinv(A)@A; v=null@imb[:n]; v*= (landed==0); v=null@v; v=v if abs(v).max()<1e-9 else v*min(1,30/abs(v).max()); N0=np.maximum(0,N0+v)
    J=np.zeros((n,3,3)); C=np.zeros((n,3,3)); Kc=np.zeros((n,3)); T=np.zeros((n,3)); rho=np.zeros(n); nn=p['n'] if fric_plane else np.array([0,0,1.]); Gr=ground(math.degrees(math.acos(p['n'][2])),0)[1]
    a1=np.cross(p['n'],[0,1.,0]); a1/=np.linalg.norm(a1); a2=np.cross(p['n'],a1); Tn=np.stack([a1,a2,p['n']],1); Cg=Tn@np.diag([1/.8,1/.8,1])@Tn.T/(kg*1e6)
    for j,i in enumerate(ids):
        j0,k,rh,t,e=legkin(p['B'][j],i); J[j]=R@j0; Kc[j]=k; T[j]=R@t; rho[j]=rh; Q=R@np.stack([e,t,[0,0,1.]],1); C[j]=J[j]@np.diag(1/k)@J[j].T+Q@np.linalg.inv(STEEL)@Q.T+Cg
    K=np.linalg.inv(C)/1e3
    if likeE:      # package E's simplifications: hip and knee move the foot along the body normal only, no coupling, radial 12 MN/m, vertical as named, friction cone on the horizontal
        nn=np.array([0,0,1.]); U=R[:,2]; kvE={19:10.7e3,48:14.8e3,200:21.8e3}[kg]
        for j in range(n):
            e=np.cross(T[j],U); K[j]=kvE*np.outer(U,U)+12e3*np.outer(e,e)+1/(rho[j]**2/ARM**2/Kc[j,2]*1e3+1/40e3)*np.outer(T[j],T[j])
            for a in (0,1): J[j][:,a]=(J[j][:,a]@U)*U
    b1=np.cross(nn,[0,1.,0]); b1/=np.linalg.norm(b1); TT=np.stack([b1,np.cross(nn,b1)],1)
    v0=np.zeros(6) if vel is None else np.asarray(vel,float); base=np.stack([-np.linalg.solve(J[j],v0[:3]+np.cross(v0[3:],F[j]-c)) for j in range(n)])
    if not np.isfinite(N0).all(): return None
    return dict(v0=v0,base=base,n=n,rf=F-c,N0=N0,Nex=np.maximum(np.maximum(Nex,0),N0),K=K,J=J,Kc=Kc/1e3,T=T,U=R[:,2].copy(),nn=nn,TT=TT,rho=rho,landed=landed,F=F,c=c,ids=ids,R=R)
@njit(cache=True)
def sim(rf,N0,Nex,K,J,Kc,TY,U,nn,TT,landed,cmd,sw,cmd2,osc,vext,vret,vland,areas,W,m,I,mu,dt,T,trip,cc,chain,filt,seen,pr,rec,drop,base,v0,tforce,lag,jam,uncap,X,rule):
    """cmd (n,3): speed share -1..1 for hip, knee (+ lengthens) and yaw. cmd2 replaces cmd at time sw. osc: square wave on the whole command, Hz. vext, vret: cylinder speeds m/s (hip, knee, yaw)
    trip: 0 leg movement m, 1 its leak m/s, 2 band kN, 3 predicted band kN, 4 lean rate, 5 lean, 6 travel, 7 yaw leak m/s, 8 yaw m, 9 sum kN, 10 sum when a reading stands still
    seen (n,2): 1 = angles / loads of that leg are alive in the safety sets; 0 = frozen at its first value
    Returns trip time, cause (1 leg, 2 band, 3 lean rate, 4 yaw, 5 predicted, 6 lean, 7 travel, 8 sum), peak and settled foot loads, sink of a standing foot, body movement, travel, largest foot slip, valve movement, largest horizontal foot force, sum trip time"""
    n=len(N0); q=np.zeros(6); v=v0.copy(); on=np.ones(n); f1_=N0.copy(); f2_=N0.copy(); ff=N0.copy(); L=np.zeros((n,3)); F=np.zeros((n,3)); slip=np.zeros((n,3)); pk=N0.copy(); mean=np.zeros(n); nm=0; old=np.zeros((n,3)); Pn=np.zeros((n,3)); P0=np.zeros((n,3))
    tt=-1.; why=0; ts=tforce; lp=N0.copy(); acc=np.zeros((n,4)); xl=np.zeros((n,2)); tn=0.; lS=0.; ft=N0.copy(); sink=0.; Lc=np.zeros((n,3)); yop=np.zeros(n); ypk=np.zeros(n); al=2*.05/40.; bod=0.; hz=0.; af=dt/max(filt,dt); M0=np.zeros(3); S0=W*1.; f=np.zeros(3); d=np.zeros(3); now=np.zeros(3); S=np.zeros(3); Mo=np.zeros(3); S0=0.
    KT=np.zeros((n,3,2)); DT=np.zeros((n,4))
    for j in range(n):
        F[j,2]=N0[j]; S0+=N0[j]
        for a in range(3): P0[j,a]=-J[j,2,a]*N0[j]
        M0[0]+=rf[j,1]*N0[j]; M0[1]-=rf[j,0]*N0[j]
        for a in range(3):
            for b in range(2): KT[j,a,b]=K[j,a,0]*TT[0,b]+K[j,a,1]*TT[1,b]+K[j,a,2]*TT[2,b]
        a11=KT[j,0,0]*TT[0,0]+KT[j,1,0]*TT[1,0]+KT[j,2,0]*TT[2,0]; a12=KT[j,0,1]*TT[0,0]+KT[j,1,1]*TT[1,0]+KT[j,2,1]*TT[2,0]; a22=KT[j,0,1]*TT[0,1]+KT[j,1,1]*TT[1,1]+KT[j,2,1]*TT[2,1]; de=a11*a22-a12*a12; DT[j,0]=a22/de; DT[j,1]=a12/de; DT[j,2]=a11/de
    it=0; tend=T
    while it*dt<tend:
        t=it*dt; S[:]=0; Mo[:]=0; C_=cmd if t<sw else cmd2; sg=1.
        if osc>0: sg=1. if (t*osc)%1.<.5 else -1.
        if ts<1e8: tend=min(T,ts+1.0)
        tm=min(t,ts); rmp=1. if lag<=0 else min(1.,t/lag)
        last=t>tend-.4
        for j in range(n):
            r0,r1,r2=rf[j,0],rf[j,1],rf[j,2]
            now[0]=q[0]+q[4]*r2-q[5]*r1; now[1]=q[1]+q[5]*r0-q[3]*r2; now[2]=q[2]+q[3]*r1-q[4]*r0
            for a in range(3): now[a]+=J[j,a,0]*L[j,0]+J[j,a,1]*L[j,1]+J[j,a,2]*L[j,2]
            for a in range(3): d[a]=slip[j,a]-now[a]-(al*(now[a]-old[j,a])/dt if it>0 else 0.); old[j,a]=now[a]
            if j==int(drop[0]) and t>drop[2]: d[2]-=drop[1]*min(1.,(t-drop[2])/drop[3])      # the ground under this foot gives way
            for a in range(3): f[a]=K[j,a,0]*d[0]+K[j,a,1]*d[1]+K[j,a,2]*d[2]
            f[2]+=N0[j]
            Fn=f[0]*nn[0]+f[1]*nn[1]+f[2]*nn[2]; f1=f[0]*TT[0,0]+f[1]*TT[1,0]+f[2]*TT[2,0]; f2=f[0]*TT[0,1]+f[1]*TT[1,1]+f[2]*TT[2,1]; h=math.sqrt(f1*f1+f2*f2)
            if h>mu*max(Fn,0.):
                s1=-DT[j,0]*f1+DT[j,1]*f2; s2=DT[j,1]*f1-DT[j,2]*f2; dn=0.
                for a in range(3): dn+=(KT[j,a,0]*s1+KT[j,a,1]*s2)*nn[a]
                if Fn+dn<=0.:
                    hi=1.; f[:]=0.
                else:
                    lo=0.; hi=1.
                    for _ in range(10):
                        x=.5*(lo+hi)
                        if h*(1-x)>mu*(Fn+x*dn): lo=x
                        else: hi=x
                    for a in range(3): f[a]+=(KT[j,a,0]*s1+KT[j,a,1]*s2)*hi
                for a in range(3): slip[j,a]+=(TT[a,0]*s1+TT[a,1]*s2)*hi
            for a in range(3): F[j,a]=f[a]; S[a]+=f[a]
            if f[2]>pk[j]: pk[j]=f[2]
            hz=max(hz,math.sqrt(f[0]**2+f[1]**2)); R0=r0+slip[j,0]-q[0]; R1=r1+slip[j,1]-q[1]; R2=r2+slip[j,2]-q[2]
            Mo[0]+=R1*f[2]-R2*f[1]; Mo[1]+=R2*f[0]-R0*f[2]; Mo[2]+=R0*f[1]-R1*f[0]
            for a in range(3): Pn[j,a]=-(J[j,0,a]*f[0]+J[j,1,a]*f[1]+J[j,2,a]*f[2])
            if rule[4]>0:      # Recheck 2: yaw relief. Opens at rule[4] bar, passes 250 l/min at 12 % over, shuts at rule[5] of the setting; always there, also with the valves shut
                py=abs(Pn[j,2])*1e3/areas[2]/1e5; ypk[j]=max(ypk[j],py)
                if py>rule[4]: yop[j]=1.
                elif py<rule[4]*rule[5]: yop[j]=0.
                if yop[j]>0: vy=250/6e4/areas[2]*min(1.,max(0.,py-rule[4]*rule[5])/(.12*rule[4])); L[j,2]+=(-vy if Pn[j,2]>0 else vy)*dt; Lc[j,2]+=vy*dt
            if t<ts:
                for a in range(3):
                    cm=C_[j,a]
                    if cm==0.: L[j,a]+=base[j,a]*dt; continue
                    if cm==2.: L[j,a]+=base[j,a]*(1-rmp)*dt; continue
                    if cm==3. and rule[3]>0:      # Recheck 2: the command that passed the check, but each cylinder no faster than its limiters let it; the knee bore of a landing leg also fills from the prefill ring while it needs under 13 bar, then only the 49 l/min rod limiter holds it
                        vc=base[j,a]+X[j,a]*(1. if t<(rule[2] if (landed[j]>0 and rule[2]>0) else rule[1]) else 0.)+X[j,3+a]*on[j]; Lc[j,a]+=vc*dt
                        if vc>0: sp=vland if (a==0 and landed[j]>0) else (max(vext[1],rule[3]) if (a==1 and landed[j]>0 and Pn[j,1]*1e3<13e5*areas[1]) else vext[a]); w_=min(vc,sp)
                        else: w_=max(vc,-vret[a])
                        L[j,a]+=(base[j,a]+(w_-base[j,a])*rmp)*dt; continue
                    if cm==3.: L[j,a]+=(base[j,a]+(X[j,a]*(1. if t<(rule[2] if (landed[j]>0 and rule[2]>0) else rule[1]) else 0.)+X[j,3+a]*on[j])*rmp)*dt; continue
                    cm*=sg; P=Pn[j,a]*1e3
                    if a==2: need=P*cm/areas[2]; sp=vext[2]
                    elif cm>0: need=P/areas[a]; sp=vland if (a==0 and landed[j]>0) else (max(vext[1],rule[3]) if (a==1 and landed[j]>0 and need<13e5) else vext[a])
                    else: need=-P/areas[a]-pr*(.27 if a==0 else .47); sp=vret[a]
                    dp=max(0.,(pr-need)/14e5); g=math.sqrt(min(1.,dp))
                    if uncap>0 and a==0 and cm>0 and landed[j]>0: g=min(uncap/sp,math.sqrt(dp))      # press-down path: open spool and bypass, no limiter; uncap = highest speed the rail can feed
                    if jam[0]==j and jam[1]==a and jam[2]*cm>0:
                        if a<2 and cm<0: dp=max(0.,-need/14e5)
                        if jam[3]>1.5: sp=vland; g=math.sqrt(dp) if uncap>0 else math.sqrt(min(1.,dp))
                        else: g=max(g,jam[3]*math.sqrt(dp)*(vext[0] if (a==0 and cm>0) else sp)/sp)
                    L[j,a]+=(base[j,a]*(1-rmp)+cm*sp*g*rmp)*dt
            if landed[j]==0:
                u=0.
                for a in range(3): u+=(J[j,a,0]*(L[j,0]-base[j,0]*tm)+J[j,a,1]*(L[j,1]-base[j,1]*tm)+J[j,a,2]*(L[j,2]-base[j,2]*tm))*U[a]
                if u>sink: sink=u
            ft[j]+=(f[2]-ft[j])*af; ff[j]+=(f[2]-ff[j])*dt/(.004+dt)
            if last: mean[j]+=f[2]
        if last: nm+=1
        v[0]+=dt*S[0]/m; v[1]+=dt*S[1]/m; v[2]+=dt*(S[2]-S0)/m
        for a in range(3): v[3+a]+=dt*(Mo[a]-M0[a])/I[a]
        for a in range(6): v[a]*=1-.8*dt; q[a]+=v[a]*dt
        e0=q[0]-v0[0]*tm; e1=q[1]-v0[1]*tm; hl=-((q[0]-v0[0]*tm)*U[0]+(q[1]-v0[1]*tm)*U[1]+(q[2]-v0[2]*tm)*U[2]); bod=max(bod,math.sqrt(e0**2+e1**2))
        if tt<0 and t>=tn and (trip[0]>0 or rule[0]>0):
            tn+=.005; rS=-S0; frozen=False
            for j in range(n):
                rS+=ft[j] if seen[j,1]>0 else N0[j]
                if seen[j,1]==0 and t>.03: frozen=True
            lS+=(rS-lS)*.5
            if trip[0]<=0: pass
            elif abs(lS)>trip[9] or (frozen and abs(lS)>trip[10]): tt=t; why=8
            for j in range(n):
                me=ft[j] if seen[j,1]>0 else N0[j]; up=0.
                for a in range(3): up-=(J[j,0,a]*U[0]+J[j,1,a]*U[1]+J[j,2,a]*U[2])*X[j,3+a]
                on[j]=0. if (rule[0]>0 and not (landed[j]>0 and rule[2]>0) and ((up>0 and me>Nex[j]+rule[0]) or (up<0 and me<Nex[j]-rule[0]))) else 1.
                if tt>=0 or trip[0]<=0: continue
                lp[j]+=(ft[j]-lp[j])*.25
                if seen[j,0]>0:
                    up=0.; ty=0.
                    for a in range(3):
                        la=L[j,a]-(Lc[j,a] if (rule[3]>0 and cmd[j,a]==3.) else base[j,a]*tm)-(Pn[j,a]-P0[j,a])/Kc[j,a]
                        for b in range(3): up-=J[j,b,a]*la*U[b]; ty+=J[j,b,a]*la*TY[j,b]
                    up+=cc*((lp[j] if seen[j,1]>0 else N0[j])-N0[j]); d1=up-xl[j,0]; d2=ty-xl[j,1]; xl[j,0]=up; xl[j,1]=ty
                    acc[j,0]=max(0.,acc[j,0]+d1-trip[1]*.005); acc[j,1]=max(0.,acc[j,1]-d1-trip[1]*.005); acc[j,2]=max(0.,acc[j,2]+d2-trip[7]*.005); acc[j,3]=max(0.,acc[j,3]-d2-trip[7]*.005)
                    if acc[j,1]>trip[0] or (acc[j,0]>trip[0] and landed[j]==0): tt=t; why=1; break
                    if max(acc[j,2],acc[j,3])>trip[8]: tt=t; why=4; break
                if seen[j,1]>0:
                    if landed[j]>0:
                        ra=(ff[j]-f2_[j])/.010; f2_[j]=f1_[j]; f1_[j]=ff[j]
                        if ff[j]+chain*ra>Nex[j]+10.: tt=t; why=2; break
                    else:
                        if ft[j]>Nex[j]+trip[2]: tt=t; why=2; break
                        if ft[j]+chain*(ft[j]-lp[j])/.015>Nex[j]+trip[3]: tt=t; why=5; break
            if trip[0]>0 and tt<0:
                if math.sqrt(q[3]**2+q[4]**2)>trip[5]: tt=t; why=6
                elif math.sqrt(e0**2+e1**2)>trip[6]: tt=t; why=7
                elif trip[11]>0 and abs(hl)>trip[11]: tt=t; why=9
            if tt>=0: ts=min(ts,tt+chain)
        if rec.shape[0]>it:
            rec[it,0]=t; 
            for j in range(n): rec[it,1+j]=F[j,2]
        it+=1
    sl=0.
    for j in range(n): sl=max(sl,math.sqrt(slip[j,0]**2+slip[j,1]**2+slip[j,2]**2))
    if rule[4]>0: L[:,0]=ypk; L[:,1]=Lc[:,2]
    return tt,why,pk,mean/nm,max(sink,hl),q,bod,sl,L,hz
lm=1/6e4
def limits(kind,tol=1.05,hip=26.,land=170.,rod=49.,level=None):
    """cylinder speeds from the port limits of repair 2, +5 %: out, in, hip out of a landing leg"""
    q=dict(slope=(38,38,22e-3),level=(38,66,59e-3))[level or kind]; vh=hip*lm/(2*AbH); return np.array([vh,min(q[0]*lm/AbK,19*lm/ArK),q[2]])*tol,np.array([vh,q[1]*lm/AbK,q[2]])*tol,land*lm/(2*AbH)*tol
AREAS=np.array([2*AbH,AbK,AY])
def trips(kind): return np.array([.010,.008,90.,130.,0,math.radians(1),.06,.008,.010,100.,100.,.020]) if kind=='level' else np.array([.008,.008,60.,90.,0,math.radians(1),.06,.008,.008,70.,45.,.020])      # package E, repair 2, second layer
OFF=np.zeros(12)
NOREC=np.zeros((0,9))
def run(c,cmd,kind,T=1.6,trip=None,tforce=1e9,lag=.024,chain=.074,lim=None,mu=.7,osc=0.,sw=1e9,cmd2=None,seen=None,jam=(-1,0,0,0),uncap=0.,X=None,rule=(0.,1e9),filt=.015,dt=1e-3,cc=.058e-3,mass=None,rec=None,drop=None):
    vx,vr,vl=lim or limits(kind); n=c['n']; cmd=np.asarray(cmd,float); mass=mass or c['mass']
    return sim(c['rf'],c['N0'],c['Nex'],c['K'],c['J'],c['Kc'],c['T'],c['U'],c['nn'],c['TT'],c['landed'],cmd,sw,cmd if cmd2 is None else np.asarray(cmd2,float),osc,vx,vr,vl,AREAS,mass*G/1e3,mass/1e3,INERT*mass/MASS,mu,dt,T,OFF if trip is None else trip,cc,chain,filt,np.ones((n,2)) if seen is None else seen,300e5,NOREC if rec is None else rec,np.array([-1.,0,0,.1] if drop is None else drop,float),c['base'],c['v0'],tforce,lag,np.array(jam,float),uncap,np.zeros((n,6)) if X is None else X,np.array((*rule,0.,0.,0.,0.)[:6],float))      # rule: load gate kN, time the sideways part may last s, the same for the landing foot (0: as the others)
