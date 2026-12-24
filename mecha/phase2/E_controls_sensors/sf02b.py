"""Package E, safety function SF02b: unplanned movement of standing legs while walking (CR-D11). One gait-computer fault may drive any set of standing legs to sink or to push, and any
set of yaw cylinders either way, all at once, while both holding stages are open by command. The two safety sets look only at their own sensors and shut the stages.
Model: rigid machine, 6 degrees of freedom, on 6 to 8 legs, each a spring in three directions (vertical 10.7 MN/m on rubble, 14.8 on floor, 21.8 on bare rock; radial 12, ASSUMED; yaw from its oil),
feet lift off at zero load and slip at 0.7 (ASSUMED), 5 % damping (ASSUMED). Cylinder speeds follow the port flow limits, the pressures and the lever arms of each pose; rail 300 bar drives every fault.
Leg stiffness in one leg direction; the links' change of angle inside the few mm of travel is ignored. All poses are gait_check.py's, at the 21 deg lean trip with the uphill shift at its trip (0.16 m).
Faults: 25 random sets per pose, then the worst is changed leg by leg twice to make it worse. Limits 373 kN settled, 463 kN peak. Not a proof for every set. Usage: sf02b.py (faults, 60 s), sf02b.py normal (soft yaw oil, landing time, rough ground, levelling speed, 50 s), sf02b.py sensors (dead signals, 60 s), sf02b.py dense (every pose, 8 min). Writes sf02b_faults_results.json sf02b_normal_results.json and sf02b_sensors_results.json"""
import sys,time,json,pathlib; t0=time.time(); sys.dont_write_bytecode=True; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import gait_check as G; from gait_check import *
Ab,Ak,arh,ark=area(190),area(220),ann(190),ann(220); AY=area(160)+ann(160); ARMY=.32      # m
CC=.058e-3      # m/kN, stored leg give used to take load-change movement out of the measured leg movement. True value 0.036 (stiffest pose, 27.9 MN/m) to 0.081 (review C: 6.8 mm for 84 kN)
KYAW=1.2e9*ARMY**2*(area(160)**2/(area(160)*.21+.0012)+ann(160)**2/(ann(160)*.21+.0012))      # leg yaw on its shut oil, N m/rad, package B's volumes; B's own slide model uses only one rod side, 4.0e6

def levers(r,N0):
    """cylinder force, kN per kN of vertical foot load, hip (one of two) and knee, + = pushing"""
    fz=r['R'][2]; e=r['d']/np.hypot(*r['d'].T)[:,None]; th,kn,T1,T2=torques(l,r['re'],r['de'],fz[2],e@fz[:2]); k=np.zeros((len(N0),2))
    for j,(q,T) in enumerate((('hip',T1),('knee',T2))):
        d=CYL[q]; ph=phi(q,th,kn)+d['g']; k[:,j]=d['sign']*T*np.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*np.cos(ph))/(d['a']*d['b']*np.sin(ph))/d['n']
    return k
@njit(cache=False)
def fl(q,dp,comp,stuck=False): return 0. if dp<=0 else q/6e4*((math.sqrt(dp/14.) if stuck else min(1.,math.sqrt(dp/14.))) if comp else math.sqrt(dp/320.))      # limiter regulates from 14 bar (package B); stuck open it passes like a plain orifice
@njit(cache=False)
def sim(rf,U,E3,T3,rho,N0,Nex,k,mode,ym,KL,Kr,KT,Q,comp,uy,prail,m,I,T,dt,vb,dd,band,lr,vy,dy,chain,trip_on,pb,travel,blindA,blindL,mu,KC,cc,off,sm,chA,oj,op,sz):
    n=len(N0); q=np.zeros(6); v=np.zeros(6); s=np.zeros((n,3)); F=np.zeros((n,3)); F[:,2]=N0; F0=F.copy(); pk=np.zeros(n); Ns=np.zeros(n); ns=0; tt=-1.; why=0; tj=-1; ts=1e9; tn=0.; cu=np.zeros((n,2)); xl=np.zeros(n); yl=np.zeros(n); cy=np.zeros((n,2)); pyk=0.; vmax=0.; lp=N0.copy(); lS=0.;
    Fr=np.zeros(3); Mr=np.zeros(3); mm=np.array([m,m,m,I[0],I[1],I[2]]); Kt=np.array([5*KL,5*KL,n*KL,KL*(rf[:,1]**2).sum(),KL*(rf[:,0]**2).sum(),.5*KL*((rf[:,:2])**2).sum()]); C=.05*2*np.sqrt(Kt*mm); st=np.zeros(3); W_=N0.sum()
    for i in range(int(T/dt)):
        t=i*dt; S=np.zeros(3); Mo=np.zeros(3)
        for j in range(n):
            r=rf[j]; dx=q[0]+q[4]*r[2]-q[5]*r[1]; dY=q[1]+q[5]*r[0]-q[3]*r[2]; dz=q[2]+q[3]*r[1]-q[4]*r[0]; a=np.array([s[j,0]-0.,s[j,1],s[j,2]])
            eu=a[0]-(U[j,0]*dx+U[j,1]*dY+U[j,2]*dz); er=a[1]-(E3[j,0]*dx+E3[j,1]*dY+E3[j,2]*dz); et=a[2]-(T3[j,0]*dx+T3[j,1]*dY+T3[j,2]*dz)
            Ft0=F0[j,2]*T3[j,2]; ft=Ft0+KT[j]*et; fm=341e2*AY*ARMY/rho[j]
            if abs(ft)>fm: s[j,2]-=(ft-math.copysign(fm,ft))/KT[j]; ft=math.copysign(fm,ft)
            pyk=max(pyk,abs(ft)*rho[j]/(AY*ARMY)/1e2)
            fu=F0[j,2]*U[j,2]+KL*eu; fr=F0[j,2]*E3[j,2]+Kr*er
            for a_ in range(3): F[j,a_]=U[j,a_]*fu+E3[j,a_]*fr+T3[j,a_]*ft
            if F[j,2]<=0: F[j]=0.
            else:
                h=math.hypot(F[j,0],F[j,1])
                if h>.7*F[j,2]: F[j,0]*=.7*F[j,2]/h; F[j,1]*=.7*F[j,2]/h
            if F[j,2]>pk[j]: pk[j]=F[j,2]
            R0=r[0]-dx; R1=r[1]-dY; R2=r[2]-dz
            for a_ in range(3): S[a_]+=F[j,a_]
            Mo[0]+=R1*F[j,2]-R2*F[j,1]; Mo[1]+=R2*F[j,0]-R0*F[j,2]; Mo[2]+=R0*F[j,1]-R1*F[j,0]
            if t<ts:
                if ym[j]!=0:
                    p=ft*rho[j]/(AY*ARMY)/1e2*ym[j]      # + = load against the motion
                    sp=uy*rho[j]/ARMY*math.sqrt(max(0.,min(1.,(prail-p)/10.))); s[j,2]+=ym[j]*sp*dt
                if mode[j]!=0:
                    dr=0.
                    for c_ in range(2):
                        f1=k[j,c_]*F[j,2]*1e3; A=Ab if c_==0 else Ak; Ar=arh if c_==0 else ark; nn=2. if c_==0 else 1.; lev=abs(k[j,c_])*nn; push=k[j,c_]>=0
                        if mode[j]==1:
                            if push: u=fl(Q[0 if c_==0 else 1],f1/A/1e5+prail*Ar/A*(.5 if c_==0 else 1.),comp,j==oj and op==c_)/A/nn
                            else: u=fl(Q[2],-f1/Ar/1e5+prail*A/Ar,comp,j==oj and op==2)/Ar/nn
                            dr-=u*lev
                        else:
                            if push: st_=j==oj and op==3+c_; dp_=prail-f1/A/1e5; u=(max(fl(Q[3],dp_,comp,True),fl(Q[3]*mu[j],dp_,comp)) if c_==0 and st_ else fl(Q[3]*mu[j] if c_==0 else Q[4],dp_,comp,st_))/A/nn
                            else: u=fl(Q[4],prail+f1/Ar/1e5,comp)/A/nn
                            dr+=u*lev
                    s[j,0]+=dr*dt
        if i==0: Fr[:]=S; Mr[:]=Mo
        for a_ in range(3):
            v[a_]+=dt*(S[a_]-Fr[a_]-C[a_]*v[a_])/m; v[a_+3]+=dt*(Mo[a_]-Mr[a_]-C[a_+3]*v[a_+3])/I[a_]
        q+=v*dt; vmax=max(vmax,math.hypot(v[0],v[1]))
        if trip_on and tt<0 and t>=tn:
            tn+=.005
            if sm>0:          # sum of all foot readings against the machine weight; a dead signal keeps its last value, wrong by `off`. Limit sm, or sz while a reading has stood still for 30 ms
                rS=0.
                for j in range(n): rS+=(F0[j,2]+off if j==blindL else F[j,2])
                rS-=W_; lS=lS+(rS-lS)*.5 if t>0 else rS
                if abs(lS)>sm or (blindL>=0 and t>.03 and abs(lS)>sz): tt=t; why=8; tj=max(blindL,0); ts=tt+chain
            for j in range(n):
                if tt>=0: break
                tj=j; x=s[j,0]-(F[j,2]-F0[j,2])/KC+(0. if j==blindL else cc*(lp[j]-F0[j,2])); dx=x-xl[j]; xl[j]=x; cu[j,0]=max(0.,cu[j,0]+dx-vb*.005); cu[j,1]=max(0.,cu[j,1]-dx-vb*.005)
                y=s[j,2]-(F[j]@T3[j]-F0[j,2]*T3[j,2])/KT[j]; dY=y-yl[j]; yl[j]=y; cy[j,0]=max(0.,cy[j,0]+dY-vy*.005); cy[j,1]=max(0.,cy[j,1]-dY-vy*.005)
                if (j!=blindA or chA>0) and max(cu[j,0] if mu[j]<=1. else 0.,cu[j,1])>dd: tt=t; why=1; ts=tt+(chA if j==blindA else chain); break
                if j!=blindL and F[j,2]>Nex[j]+band: tt=t; why=2; break
                lp[j]+=(F[j,2]-lp[j])*.25
                if j!=blindL and F[j,2]+chain*(F[j,2]-lp[j])/.015>Nex[j]+pb: tt=t; why=5; break
                if (j!=blindA or chA>0) and max(cy[j,0],cy[j,1])>dy: tt=t; why=4; ts=tt+(chA if j==blindA else chain); break
            if tt<0 and math.hypot(v[3],v[4])>lr: tt=t; why=3
            if tt<0 and math.hypot(q[3],q[4])>.01745: tt=t; why=6
            if tt<0 and math.hypot(q[0],q[1])>travel: tt=t; why=7
            if tt>=0 and ts>1e8: ts=tt+chain
        if t>T-.15: Ns+=F[:,2]; ns+=1
    return tt,why,pk,Ns/ns,s,q,pyk,tj
def cases(nm,S,n,fr,vy=.125,land=True):
    """standing legs of every step, and the moment a foot has landed: eight feet down, the landed one still unloaded, the next leg not yet lifted"""
    S.rec=[]; S.press=False; S.run(n,fr); o=[]
    def add(t,F,gc,R,j):
        m_=len(F); v=(F-gc)@R+CG; ids_=o_ids; d=v[:,:2]-np.c_[FT[ids_,0],np.sign(FT[ids_,1])*YAWY]; ln=np.hypot(*d.T); r=dict(d=d,re=ln-l['coxa_m'],de=ZF-v[:,2],R=R); Nex=f.loads(F[:,:2],gc[:2],W); mu=np.zeros(m_); N0=Nex.copy()
        if j is not None: kp=[i for i in range(m_) if i not in j]; N0=np.zeros(m_); N0[kp]=f.loads(F[kp][:,:2],gc[:2],W); mu[j]=1.
        e=np.c_[d/ln[:,None],np.zeros(m_)]@R.T; U=np.tile(R[:,2],(m_,1)); ks=KYAW/ln**2/1e3
        o.append(dict(nm=nm+(' landing' if j is not None else ''),t=t,rf=F-gc,F=F,gc=gc,U=U,E=e,T=np.cross(U,e),rho=ln,N0=np.maximum(N0,0),Nex=np.maximum(Nex,N0),mu=mu,k=levers(r,N0),KT=1/(1/ks+1/40e3),vy=vy))
    p=None
    for r in S.rec:
        o_ids=list(r['ids']); add(r['t'],r['F'],r['gc'],r['R'],None)
        if land and p is not None:
            up=[i for i in range(8) if i not in o_ids]; la=[i for i in range(8) if i not in p['ids']]
            if la and all(i in o_ids for i in la) and all(i in p['ids'] for i in up): F8=np.vstack([r['F']]+[p['F'][p['ids'].index(i)][None] for i in up]); o_ids=o_ids+up; add(r['t'],F8,r['gc'],r['R'],[o_ids.index(i) for i in la])
        p=r
    return o
Mt=MASS/1e3
def run(c_,mode,ym,d,KL=14.8e3,T=.9,bA=-1,bL=-1,oj=-1,op=-1):
    h=-c_['rf'][:,2].mean(); I=np.array([Mt*(6.8**2+4)/12,Mt*(9.6**2+4)/12,Mt*(9.6**2+6.8**2)/12])
    return sim(c_['rf'],c_['U'],c_['E'],c_['T'],c_['rho'],c_['N0'],c_['Nex'],c_['k'],np.array(mode,float),np.array(ym,float),KL,12e3,c_['KT'],np.array(d['Q'],float),d['comp'],d['uy'],300.,Mt,I,T,5e-4,d['vb'],d['dd'],d['band'],d['lr'],c_['vy'],d['dy'],d['chain'],d['trip'],d['pb'],.37 if c_['vy']>.2 else .175,bA,bL,1+c_['mu']*(d['land']-1),12.4e3 if KL<12e3 else 27.9e3,CC,d.get('off',0.),d.get('sm',0.),d.get('chA',0.),oj,op,d.get('sz',45.))
def after(c_,q):
    """lost margin and margin left: centre of mass moved and body leaned, all standing feet still count"""
    gc=c_['gc']; h=-c_['rf'][:,2].mean(); g2=gc+np.array([q[0],q[1],0]); a=mrg(c_['F'],gc,ACC)-ERR; b=mrg(c_['F'],g2,ACC)-ERR; return a,b,min(mrg(np.delete(c_['F'],j,0),g2,ACC) for j in range(len(c_['F'])))-ERR if len(c_['F'])==7 else 9.
G.LEV=rd(25-TRIP); SL=[]; LV=[]
for a in range(0,360,45): SL+=cases(f'25 deg ahead, uphill {a}',Sim(Terr(slope(a)),walk(1.,8,ramp=8,end=24),WAVE,sway=.16,start=True,end=24),8,(0.,))+cases(f'25 deg sideways, uphill {a}',Sim(Terr(slope(a)),walk(.5,8,rd(90)),CRAB_L,sway=.16),8,(0.,))
for a in (0,90,180,270): LV+=cases(f'10 deg pairs, uphill {a}',Sim(Terr(slope(a,10)),walk(G.STRL,4),PAIR),4,(0.,.5),.32)
LV+=cases('level pairs',Sim(Terr(),walk(G.STRL,4),PAIR),4,(0.,.5),.32)
# port flows, l/min: hip pair out, knee bore out, knee rod out, hip pair in, knee bore in. uy: yaw cylinder speed, m/s. land: hip inflow of a leg that has just landed, times the stance limit
TODAY=dict(Q=(100,250,100,1342,1342),comp=0,uy=.124,vb=.02,dd=.006,band=60.,pb=90.,lr=.026,dy=.005,chain=.074,trip=True,land=1.)      # package B's repaired circuit: outflow restrictors at 320 bar, none on yaw; inflow 1.5 x 200 l/min spools at 16 bar
HIP=38.; LAND=170.; SLOPE=dict(TODAY,Q=(1.05*HIP,40,20,1.05*HIP,40),comp=1,uy=.0235,land=LAND*1.05/(1.05*HIP)); LEVEL=dict(SLOPE,Q=(1.05*HIP,69.3,20,1.05*HIP,40),uy=.062,land=LAND*1.05/(1.05*HIP))      # upper tolerance (+5 %) of the new pressure-compensated limits
def hunt(nm,CS,d,KL,sub,kind='all',T=.7,nr=25,seed=3,blind=''):
    rg=np.random.default_rng(seed); B=[]
    for c_ in CS[::sub]:
        n=len(c_['N0'])
        def ev(md,y):
            r_=run(c_,md,y,d,KL,T)
            if blind=='S':      # one limiter stuck open, any port of any moving leg
                mv_=[j for j in range(n) if md[j]]; r_=max((run(c_,md,y,d,KL,T,-1,-1,j,p) for j in (mv_ if len(B)%4==0 else mv_[len(B)%max(1,len(mv_)):][:1]) for p in ((0,1,2) if md[j]==1 else (3,4))),key=lambda x:x[3].max(),default=r_)
            elif blind and r_[0]>=0: r_=run(c_,md,y,d,KL,T,*((r_[7],-1) if blind=='A' else (-1,r_[7])))
            tt,why,pk,Ns,s_,q,py,tj=r_; a,b,b1=after(c_,q); st=(md!=1)|(c_['mu']==0); return dict(settled=Ns.max(),peak=pk.max(),sink=max(0,-(s_[:,0]*st).min()*1e3),push=s_[:,0].max()*1e3,lean=math.degrees(math.hypot(q[3],q[4])),shift=math.hypot(q[0],q[1])*1e3,margin=b,lost=a-b,after_leg=b1,yaw_bar=py,shut=(tt+d['chain'])*1e3 if tt>=0 else 1e4,why=why,md=''.join('-SP'[int(x)] for x in md),y=''.join('-0+'[int(x)+1] for x in y),at=f"{c_['nm']}, step {c_['t']:.0f}")
        best=None
        for a in range(nr):
            w=rg.random(n)<rg.uniform(.1,1); md=np.where(w,rg.integers(1,3,n),0) if kind!='yaw' else np.zeros(n,int); y=np.where(w,rg.integers(-1,2,n),0) if kind=='yaw' or rg.random()<.6 else np.zeros(n,int); 
            if kind=='sink': md=np.where(w,1,0); y=y*0
            e=ev(md,y); B.append(e)
            if best is None or e['settled']>best[0]['settled']: best=(e,md,y)
        for _ in range(2 if kind=='all' else 0):
            for j in range(n):
                for m_ in range(3):
                    if best[1][j]==m_: continue
                    md=best[1].copy(); md[j]=m_; e=ev(md,best[2]); B.append(e)
                    if e['settled']>best[0]['settled']: best=(e,md,best[2])
    g=lambda k,f=max: f(b[k] for b in B); tr=[b for b in B if b['shut']<9e3]; w=max(B,key=lambda b:b['settled'])
    r=dict(runs=len(B),settled_kN=round(g('settled')),peak_kN=round(g('peak')),sink_mm=round(g('sink')),push_mm=round(g('push')),lean_deg=round(g('lean'),2),shift_mm=round(g('shift')),lowest_margin_m=round(g('margin',min),2),margin_lost_mm=round(g('lost')*1e3),margin_if_a_leg_is_then_lost_m=round(g('after_leg',min),2),yaw_bar=round(g('yaw_bar')),fault_to_shut_ms=[round(float(np.median([b['shut'] for b in tr]))),round(max(b['shut'] for b in tr))] if tr else None,shut_of_worst_ms=round(w['shut']),still_running=len(B)-len(tr),share_over_limit=round(float(np.mean([b['settled']>373 or b['peak']>463 for b in B])),3),worst=[w['at'],w['md'],w['y']]); r['ok']=r['settled_kN']<=373 and r['peak_kN']<=463 and r['lowest_margin_m']>0
    O[nm]=r; print(f"{nm:66s} {'ok  ' if r['ok'] else 'FAIL'} settled {r['settled_kN']} peak {r['peak_kN']} sink {r['sink_mm']} push {r['push_mm']} mm lean {r['lean_deg']} shift {r['shift_mm']} margin {r['lowest_margin_m']} (-{r['margin_lost_mm']} mm; then a leg lost {r['margin_if_a_leg_is_then_lost_m']}) yaw {r['yaw_bar']} bar shut {r['fault_to_shut_ms']} worst {r['shut_of_worst_ms']} open {r['still_running']} over {r['share_over_limit']} {time.time()-t0:.0f}s",flush=True)
# ---- normal walking on rough ground: every foot creeps up to 5 mm/s (seat-test limit), one drops suddenly in 0.1 s, body pushed to and fro with 0.05 g, sharing at 1 Hz and 15 mm/s at most,
# sensors 2.5 % (1 sd) and 2 kN noise, centre of mass 0.05 m wrong, leg stiffness +/-30 % (all ASSUMED)
@njit(cache=False)
def rough(rf,N0,m,Ix,Iy,k,T,dt,drop,creep,bias,noise,seed,rate,g,acc,vb,dd,KC,dcg,cc):
    np.random.seed(seed); n=len(N0); q=np.zeros(3); v=np.zeros(3); s=np.zeros(n); gr=np.zeros(n); N=N0.copy(); h=-rf[:,2].mean(); W_=N0.sum(); I=np.array([m,Ix,Iy]); C=.05*2*np.sqrt(np.array([m*k.sum(),Ix*(k*rf[:,1]**2).sum(),Iy*(k*rf[:,0]**2).sum()]))
    jd=np.random.randint(n); td=1.; ph=np.random.rand()*6.28; az=np.random.rand()*6.28; dm=0.; cu=np.zeros((n,2)); xl=np.zeros(n); cm=0.; lr=0.; al=1-math.exp(-dt/.015); fm=np.zeros(n); lo=1e9; tn=0.; lp=N0.copy(); pm=0.; sS=0.; sP=0.; sM=0.; sF=0.; rf_=N0.copy(); tf_=np.zeros(n); lS=0.; dd2=0.; b2=np.random.randn(n)*.04
    for i in range(int(T/dt)):
        t=i*dt
        for j in range(n):
            gr[j]=-creep[j]*t-(drop*min(1.,(t-td)/.1) if (j==jd and t>td) else 0.)
            e=s[j]+gr[j]-(q[0]+rf[j,1]*q[1]-rf[j,0]*q[2]); N[j]=max(0.,N0[j]+k[j]*e)
        a=acc*9.81*math.sin(2*math.pi*.5*t+ph)*min(1.,t); f0=N.sum()-W_; f1=0.; f2=0.
        for j in range(n): f1+=(N[j]-N0[j])*rf[j,1]; f2-=(N[j]-N0[j])*rf[j,0]
        f1+=m*a*h*math.sin(az); f2-=m*a*h*math.cos(az)
        v[0]+=dt*(f0-C[0]*v[0])/I[0]; v[1]+=dt*(f1-C[1]*v[1])/I[1]; v[2]+=dt*(f2-C[2]*v[2])/I[2]; q+=v*dt
        for j in range(n): fm[j]+=al*(N[j]*(1+bias[j])-fm[j]) if i else N[j]*(1+bias[j])
        S_=fm.sum()/W_
        for j in range(n): s[j]+=max(-rate,min(rate,g*(N0[j]*S_-fm[j])/k.mean()))*dt
        if t>=tn and t>.3:
            tn=t+.005; lr=max(lr,math.hypot(v[1],v[2])); rS=-W_
            fz=False
            for j in range(n):
                rd_=N[j]*(1+bias[j])+noise*np.random.randn(); rS+=rd_
                if abs(rd_-rf_[j])>1.: rf_[j]=rd_; tf_[j]=t
                elif t-tf_[j]>.03: fz=True
                dd2=max(dd2,abs(N[j]*(bias[j]-b2[j])+noise*.3*np.random.randn())/(20.+.10*N[j]))
            lS+=(rS-lS)*.5; sF=max(sF,abs(lS)) if fz else sF; sP+=(rS-sP)*.01; sS=max(sS,abs(lS)); sM=max(sM,abs(sP))
            for j in range(n):
                r_=fm[j]+noise*np.random.randn(); dm=max(dm,r_-N0[j]-dcg[j]); lp[j]+=(r_-lp[j])*.25; pm=max(pm,r_+.074*(r_-lp[j])/.015-N0[j]-dcg[j]) if t>.4 else 0.; x=s[j]-(N[j]-N0[j])/KC+.0004*np.random.randn()+cc*(lp[j]-N0[j]); dx=x-xl[j]; xl[j]=x; cu[j,0]=max(0.,cu[j,0]+dx-vb*.005); cu[j,1]=max(0.,cu[j,1]-dx-vb*.005); cm=max(cm,cu[j,0],cu[j,1])
                if t>td: lo=min(lo,N[j])
        elif t<=.3:
            for j in range(n): xl[j]=s[j]-(N[j]-N0[j])/KC+cc*(lp[j]-N0[j])
    return dm,cm,lr,lo,pm,sS,sM,dd2,sF
def rstudy(drop,kg,n=1000,rate=.015,seed=5,cc=CC,noise=2.):
    rg=np.random.default_rng(seed); o=[]; P=[c for c in SL+LV if c['mu'].max()==0]
    for a in range(n):
        c_=P[rg.integers(len(P))]; m_=len(c_['N0']); kc=rg.uniform(12.4e3,27.9e3); k=1/(1/kc+1/200e3+1/kg)*(1+.3*rg.uniform(-1,1,m_)); g2=c_['gc'][:2]+.05*np.array([math.cos(x:=rg.random()*6.28),math.sin(x)]); dcg=f.loads(c_['F'][:,:2],g2,W)-c_['Nex']
        o.append(rough(c_['rf'],c_['N0'],Mt,Mt*(6.8**2+4)/12,Mt*(9.6**2+4)/12,k,4.,1e-3,drop,rg.uniform(0,.005,m_),rg.normal(0,.025,m_),noise,int(rg.integers(1e9)),rate,2*math.pi*1.0,.05,.02,.006,kc,dcg,cc))
    return np.array(o)
def press_time(N,q,r=1.6,h=1.7,give=0.):
    """time to press a landed foot to N kN with the hip alone at q l/min: bore oil squeezed (package B's volume), steel and foot 200 MN/m, and ground that gives way by `give` m, s"""
    th,kn,T1,_=[np.asarray(x,float) for x in torques(l,r,h,N,0.)]; d=CYL['hip']; ph=phi('hip',th,kn)+d['g']; arm=d['a']*d['b']*np.sin(ph)/np.sqrt(d['a']**2+d['b']**2-2*d['a']*d['b']*np.cos(ph)); pr=T1/arm/(2*Ab)*1e3; return ((2*Ab*.28+.006)*pr/1.2e9+(N*1e3/200e6+give)*arm/r*2*Ab)*6e4/q
def landing(ground,q,n=20000,seed=8):
    """seat test of one landing, s: pilot and prefill valve, pressing to 1.1 x the coming static share, shutting both stages (the rod sides must stay open to tank until the foot is loaded, review C), hold and settlement watch.
    The ground's give is random: median and 1 sd factor per ground, ASSUMED (no test yet); above 50 mm the foothold is refused. Returns median, 90 %, 95 %, 99 % and share refused"""
    rg=np.random.default_rng(seed); md,f_=dict(rock=(.001,2.),floor=(.004,2.),rubble=(.012,2.))[ground]; g=md*np.exp(rg.normal(0,math.log(f_),n)); ref=g>.05; g=g[~ref]; m_=len(g); N=1.1*rg.uniform(85,127,m_)
    t=rg.normal(.07,.01,m_)+press_time(N,q*rg.normal(1,.03,m_),rg.uniform(1.1,1.95,m_),rg.uniform(1.2,2.2,m_),g)+rg.normal(.055,.007,m_)+.05+.07
    return dict(share_over_053_s=round(float((t>.53).mean()),3),median=round(float(np.median(t)),2),p90=round(float(np.quantile(t,.9)),2),p95=round(float(np.quantile(t,.95)),2),p99=round(float(np.quantile(t,.99)),2),sd=round(float(t.std()),3),refused=round(float(ref.mean()),3))
def healthy(dN,Tt,soft,comp,vb=.02,dt=1e-3,mm3=False):
    """a sound leg whose load changes by dN kN over Tt s (sine ramp): what the motion trip adds up, mm; limit 6. soft: true give, m/kN. mm3: package B's proposal instead, plain movement against 3 mm"""
    t=np.arange(0,Tt+.1,dt); N=dN*.5*(1-np.cos(np.pi*np.minimum(t/Tt,1))); lf=0.; x0=0.; c1=c2=mx=0.
    for x_ in N:
        lf+=(x_-lf)*(1-math.exp(-dt/.015)); x=-x_*soft+(CC*lf if comp else 0.); d_=x-x0; x0=x
        c1=max(0,c1+d_-vb*dt); c2=max(0,c2-d_-vb*dt); mx=max(mx,abs(x) if mm3 else max(c1,c2))
    return round(mx*1e3,1)
def slide(ky,cap=None,n=7,ang=25.,vt=.125,dt_=.005,dly=.074,r=1.95):
    """package B's slide case: every yaw spool opened to tank on a slope, all legs turned so that only yaw oil holds the body (no help from hip and knee). Slide until shut, total with the sway, mm; peak yaw bar"""
    k=ky/r**2; F=MASS*9.81*math.sin(rd(ang)); g_=ARMY/r; x=v=el=cu=t=pk=0.; tr=None; xs=None; dt=1e-4; vc=1e9 if cap is None else cap/g_
    while t<3:
        cu=max(0.,cu+(v-vt)*dt)
        if tr is None and (cu>dt_ or x>.175): tr=t
        shut=tr is not None and t>tr+dly
        if shut: xs=x if xs is None else xs; el+=v*dt; v+=(F-n*k*el-.1*math.sqrt(n*k*MASS)*v)/MASS*dt
        else: v=min(vc,v+F/MASS*dt)
        pk=max(pk,k*el)
        if shut and v<0: break
        x+=v*dt; t+=dt
    return [round(xs*1e3),round(x*1e3),round(pk/(AY*g_)/1e5)]
def side():
    """poses of sideways walking and turning, not in SL and LV"""
    L2=[]; S2=[]
    for a in (0,90,180,270):
        L2+=cases(f'10 deg sideways pairs, uphill {a}',Sim(Terr(slope(a,10)),walk(.5,4,rd(90)),PAIR),4,(0.,.5),.32)+cases(f'10 deg turning pairs, uphill {a}',Sim(Terr(slope(a,10)),walk(0,4,turn=rd(6)),PAIR),4,(0.,.5),.32); S2+=cases(f'25 deg turning, uphill {a}',Sim(Terr(slope(a)),walk(0,8,turn=rd(6)),TURN_L,sway=.16),8,(0.,))
    return L2,S2
def dead_signal(cases_,n=4000,seed=4):
    """a foot load or angle signal freezes at a random moment of normal walking: how long until the checks see it. Load: ankle against pressure, limit 20 kN + 10 % of the load, 0.1 s mean; sum of the feet against the weight,
    limit 30 kN, 0.5 s mean. Angle: against the other set and the joint encoder, limit 0.6 deg. A load that has not changed by the limit is a hidden error below the limit"""
    rg=np.random.default_rng(seed); H=[]
    for S,n_ph,tp in cases_:
        S.rec=[]; S.press=False; S.run(n_ph,(0.,.5,1.)); r=S.rec; m_=len(r); N=np.zeros((m_,8)); A=np.full((m_,8,3),np.nan)
        for i,x in enumerate(r): ll=f.loads(x['F'][:,:2],x['gc'][:2],W); N[i,x['ids']]=ll; th,kn,_,_=torques(l,x['re'],x['de'],1.,0.); A[i,x['ids']]=np.degrees(np.c_[th,kn,np.radians(x['ya'])])
        H.append((np.array([x['t'] for x in r])*tp,N,A,tp*len(S.ph)))
    o={k:[] for k in ('ankle against pressure','sum of the feet, if both are dead')}; an=[]
    for _ in range(n):
        T,N,A,cyc=H[rg.integers(len(H))]; tp=cyc/(8 if cyc>8 else 4); t0_=rg.uniform(T[0],T[0]+cyc); j=rg.integers(8); i=int(np.searchsorted(T,t0_)); N0=np.interp(t0_,T,N[:,j])
        for k,lim,lag in (('ankle against pressure',lambda x:20+.10*max(x,N0),.1),('sum of the feet, if both are dead',lambda x:30.,.35)):
            if N[max(i-1,0),j]<=0 or N0<=0: continue
            h=[q for q in range(i,len(T)) if abs(N[q,j]-N0)>lim(N[q,j])]; o[k].append(((T[h[0]]-t0_+lag) if h else np.inf,tp,cyc))
        q=rg.integers(3); a=A[:,j,q]
        if np.isfinite(a[max(i-1,0)]) and np.isfinite(a[min(i,len(T)-1)]) and T[i]>T[i-1]:
            a0=np.interp(t0_,T[i-1:i+1],a[i-1:i+1]); d_=np.abs(a-a0); b=[q_ for q_ in range(i,len(T)) if not np.isfinite(d_[q_]) or d_[q_]>.6]; q_=b[0] if b else None
            if q_ is None: an.append((np.inf,tp,cyc))
            else:
                p0=max(0.,d_[q_-1]) if q_-1>=i else 0.; ta=T[q_-1] if q_-1>=i else t0_; an.append((ta+(T[q_]-ta)*((.6-p0)/max(d_[q_]-p0,.6)) if np.isfinite(d_[q_]) else T[q_],0,0)[0:1]+(tp,cyc)); an[-1]=(an[-1][0]-t0_+.02,tp,cyc)
    o['angle against the other set and the encoder']=an; R_={}
    for k,v in o.items(): v=np.array(v); R_[k]=dict(median_s=round(float(np.median(v[:,0])),2),p95_s=round(float(np.quantile(v[:,0],.95)),2),longest_s=round(float(v[:,0].max()),1),share_within_one_step=round(float((v[:,0]<=v[:,1]).mean()),3),share_within_two_steps=round(float((v[:,0]<=2*v[:,1]).mean()),3),share_within_one_cycle=round(float((v[:,0]<=v[:,2]+.4).mean()),3),runs=len(v))
    return R_
if __name__=='__main__':
    O={}; K3=(('rubble',10.7e3),('floor',14.8e3),('bare rock',21.8e3)); part=sys.argv[1] if len(sys.argv)>1 else 'faults'
    if part=='faults':
        print('-- circuit as package B has it, with the new trip'); hunt('today, 25 deg, bare rock',SL,TODAY,21.8e3,16); hunt('today, 25 deg, floor',SL,TODAY,14.8e3,12); hunt('today, sinking only, floor',SL,TODAY,14.8e3,8,'sink'); hunt('today, level and 10 deg, floor',LV,TODAY,14.8e3,4)
        print('-- new flow limits, no trip'); hunt('limits only, no trip, 1.5 s, floor',SL,dict(SLOPE,trip=False),14.8e3,20,T=1.5)
        print('-- new flow limits and trip')
        for g_,KL in K3: hunt(f'chosen, 25 deg, {g_}',SL,SLOPE,KL,3 if KL>2e4 else 9)
        for g_,KL in K3[1:]: hunt(f'chosen, level and 10 deg, {g_}',LV,LEVEL,KL,2)
        hunt('chosen, yaw only, bare rock',SL,SLOPE,21.8e3,6,'yaw',T=2.5); hunt('chosen, yaw only, level and 10 deg, bare rock',LV,LEVEL,21.8e3,3,'yaw',T=2.5); hunt('chosen, sinking only, bare rock',SL,SLOPE,21.8e3,6,'sink')
        for g_,x in (('all angles','A'),('the load signal','L')): hunt(f'chosen, {g_} of the leg that would trip first dead, rock',SL,SLOPE,21.8e3,9,blind=x)
        hunt('chosen, valves 20 % slower (85 ms), bare rock',SL,dict(SLOPE,chain=.085),21.8e3,9)
        hunt('chosen, level limit left open on a slope, bare rock',SL,LEVEL,21.8e3,9)
        hunt('chosen, slow fault at a quarter of the limits, 2.5 s, bare rock',SL,dict(SLOPE,Q=(10,10,5,10,10),uy=.014),21.8e3,20,T=2.5)
    elif part=='sensors':
        print('-- a sensor fault and the computer fault in the same step'); LS_=dict(SLOPE,chA=.084,sm=70.); LL_=dict(LEVEL,chA=.084,sm=70.); L2,S2=side()
        for g_,KL in K3:
            hunt(f'pressure and ankle of one leg frozen in both sets, sum check, 25 deg, {g_}',SL,LS_,KL,8,blind='L')
            hunt(f'angles of one leg frozen in both sets, encoder through the pair controller, 25 deg, {g_}',SL,LS_,KL,8,blind='A')
        for x in (29.,-29.): hunt(f'load signals frozen earlier and wrong by {x:+.0f} kN (just unseen), 25 deg, bare rock',SL,dict(LS_,off=x),21.8e3,8,blind='L')
        hunt('pressure and ankle frozen in both sets, level and 10 deg, bare rock',LV,LL_,21.8e3,3,blind='L'); hunt('angles frozen in both sets, level and 10 deg, bare rock',LV,LL_,21.8e3,3,blind='A')
        for t_,b_ in (('computer fault alone',''),('loads frozen','L'),('angles frozen','A')): hunt(f'10 deg, sideways and turning in pairs, {t_}, bare rock',L2,LL_,21.8e3,5,blind=b_); hunt(f'25 deg, turning, {t_}, bare rock',S2,LS_,21.8e3,5,blind=b_)
        O['not covered']='angles frozen in both sets AND the encoder of the same leg: 35 mm sink; ankle and pressure frozen in both sets AND no sum check: 429 / 498 kN (sf02b.py faults)'
        rg_=[(Sim(Terr(slope(a)),walk(1.,8),WAVE,sway=.2),24,1/7/.11) for a in range(0,360,45)]+[(Sim(Terr(slope(a)),walk(.5,8,rd(90)),CRAB_L,sway=.2),24,.5/7/.051) for a in range(0,360,90)]+[(Sim(Terr(slope(a,d_)),walk(1.,4),PAIR),12,1/3/.265) for a,d_ in ((0,0),(0,10),(90,10))]; O['detection']=dead_signal(rg_); [print(k_,v_) for k_,v_ in O['detection'].items()]
        for g_,kg in (('floor',48e3),('rubble',19e3),('bare rock',200e3)): o=rstudy(.005 if kg<1e5 else .003,kg,500); O[f'normal walking, {g_}']=q_=dict(sum_error_fast_kN_limit_70=round(o[:,5].max()),share_over_70=round(float((o[:,5]>70).mean()),4),sum_error_while_a_reading_stands_still_kN_limit_45=round(o[:,8].max()),share_over_45=round(float((o[:,8]>45).mean()),4),sum_error_half_s_kN_limit_30=round(o[:,6].max()),ankle_against_pressure_share_of_limit=round(float(o[:,7].max()),2)); print(g_,q_)
    elif part=='dense':      # every pose, three searches: the worst figures quoted in the report. About 8 min, or in halves with a second word: slope, level
        w2=sys.argv[2] if len(sys.argv)>2 else 'all'; D_=dict(chA=.084,sm=70.); L2,S2=side()
        for g_,CS,d,sb in (('25 deg',SL+S2,SLOPE,(1,3,3)),('level and 10 deg',LV+L2,LEVEL,(1,2,2))):
            if w2!='all' and (w2=='slope')!=(g_=='25 deg'): continue
            for nm_,b_ in (('computer fault alone',''),('loads of a leg frozen in both sets','L'),('angles of a leg frozen in both sets','A'),('one limiter stuck open','S')):
                for sd,sb_ in zip((3,21,31),sb): hunt(f'{g_}, {nm_}, search {sd}',CS,dict(d,**D_),21.8e3,sb_*(3 if b_=='S' else 1),blind=b_,seed=sd)
            if g_=='25 deg':
                for sd in (3,21,31): hunt(f'25 deg, level setting stuck open, search {sd}',CS,dict(LEVEL,**D_),21.8e3,3,seed=sd)
                hunt('25 deg, level setting stuck open, search 21, every fourth pose',SL,dict(LEVEL,**D_),21.8e3,4,seed=21)
            else:
                for sd in (3,21,31): hunt(f'{g_}, press-down 200 l/min instead of 170 (rejected), search {sd}',LV,dict(LEVEL,land=200./HIP,**D_),21.8e3,2,seed=sd)
        part+='_'+w2
    else:
        KY=KYAW; KYAW=4.03e6
        SOFT=[cases(f'25 deg ahead, uphill {a}',Sim(Terr(slope(a)),walk(1.,8,ramp=8,end=24),WAVE,sway=.16,start=True,end=24),8,(0.,))+cases(f'25 deg sideways, uphill {a}',Sim(Terr(slope(a)),walk(.5,8,rd(90)),CRAB_L,sway=.16),8,(0.,)) for a in (0,90,180,270)]; SOFT=sum(SOFT,[]); KYAW=KY
        hunt("yaw only, today's circuit, B's soft yaw oil, floor",SOFT,TODAY,14.8e3,6,'yaw',T=1.2); hunt("yaw only, chosen, B's soft yaw oil, floor",SOFT,SLOPE,14.8e3,6,'yaw',T=1.2)
        O['slide_mm']={n_:slide(*a_) for n_,a_ in (('B: one rod side holds, no yaw limit, six legs, trip at 40 mm/s',(4.03e6,None,6,25.,.04,0.,.084)),('both sides hold, no yaw limit, seven legs, my trip',(KYAW,)),('both sides hold, yaw limit, seven legs, my trip',(KYAW,.0235)),('one rod side holds, yaw limit, seven legs, my trip',(4.03e6,.0235)),('level limit left open, both sides hold',(KYAW,.055)))}; [print(k_,v_) for k_,v_ in O['slide_mm'].items()]
        print('-- normal walking'); O['landing_time_s']={f'{g_}, hip {q:.0f} l/min':landing(g_,q) for g_ in ('rock','floor','rubble') for q in (38,170,200,300)}; [print('landing',k_,v_) for k_,v_ in O['landing_time_s'].items()]
        O['sound_leg_load_change']={f'{dN} kN in {Tt} s':{'moves mm (soft 0.081, stiff 0.036 mm/kN)':[round(dN*.081,1),round(dN*.036,1)],'plain 3 mm trip acts':healthy(dN,Tt,.081e-3,False,mm3=True)>3,'counted, no compensation, soft':healthy(dN,Tt,.081e-3,False),'counted, compensated, soft / stiff':[healthy(dN,Tt,x_,True) for x_ in (.081e-3,.036e-3)]} for dN,Tt in ((84,.19),(84,.11),(84,.05),(110,.11),(110,.05))}; [print('sound leg',k_,v_) for k_,v_ in O['sound_leg_load_change'].items()]
        for g_,kg in (('floor',48e3),('rubble',19e3),('bare rock',200e3)):
            for dr in ((0,.005,.01,.03) if kg<1e5 else (0,.003)):
                o=rstudy(dr,kg,500); O[f'rough {g_}, drop {dr*1e3:.0f} mm']=r=dict(load_over_reference_kN=round(o[:,0].max()),predicted_kN=round(o[:,4].max()),leg_speed_sum_mm=round(o[:,1].max()*1e3,1),lean_rate=round(o[:,2].max(),4),share_tripped=round(float(((o[:,0]>60)|(o[:,4]>90)|(o[:,1]>.006)|(o[:,2]>.026)|(o[:,5]>70)|(o[:,8]>45)).mean()),4)); print(g_,dr*1e3,'mm',r)
        # package B's limiters leave 15 mm/s for levelling in 77 % of a downhill stance and 7 mm/s in the worst instant: the slower speeds held all the time
        for v_ in (.015,.010,.007):
            for g_,kg,dr in (('floor',48e3,.005),('rubble',19e3,.005),('rubble',19e3,.012)):
                o=rstudy(dr,kg,300,rate=v_); O[f'levelling at {v_*1e3:.0f} mm/s all the time, {g_}, foot drops {dr*1e3:.0f} mm']=r=dict(load_over_reference_kN=round(o[:,0].max()),lean_rate=round(o[:,2].max(),4),lowest_foot_kN=round(o[:,3].min()),share_tripped=round(float(((o[:,0]>60)|(o[:,4]>90)|(o[:,1]>.006)|(o[:,2]>.026)|(o[:,5]>70)|(o[:,8]>45)).mean()),4)); print('levelling',v_,g_,dr,r)
        O['a foot 30 mm low is level again after, s']={f'{v_} mm/s':round(30/v_,1) for v_ in (15,.77*15+.23*7,7)}; O['levelling needed on rubble, mm/s']=round(12/1.35,1); print(O['a foot 30 mm low is level again after, s'],O['levelling needed on rubble, mm/s'])
    json.dump(O,open(HERE/f'sf02b_{part}_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0,1))
