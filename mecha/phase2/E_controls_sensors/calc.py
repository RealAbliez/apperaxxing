"""Package E calculations other than the gait (gait_check.py) and the safety functions (calc_safety.py): load sharing, loops, centre-of-mass error,
cutting stance, landing test, reaction time. SI, kN, m, bar. Assumed inputs are marked A-E. A few seconds."""
import math,json,time; import numpy as np; from scipy.optimize import linprog,brentq
from gait_check import *
t0=time.time(); rng=np.random.default_rng(1); R={}
def out(k,v,txt):
    v=json.loads(json.dumps(v,default=float)); R[k]=v; print(f"{txt}: {v}",flush=True)
print('--- 1 leg stiffness and load sharing')
BETA=1.2e6; KSOIL={'bench floor':48e3,'loose rubble':19e3}      # oil 1.2 GPa (package B), trapped in the cylinder by the holding valves; A-E1 pad 0.87 m on ground of 50 / 20 MPa, k = E d/0.91
def leg(r,z):
    th,kn,_,_=[float(x) for x in torques(l,r,z,1.,0.)]; xk=r-l['femur_m']*math.cos(th); arm={}; comp=0
    for j,lev in (('hip',r),('knee',xk)):
        d=CYL[j]; L=float(cyl(j,th,kn)); ph=phi(j,th,kn)+d['g']; a=d['a']*d['b']*math.sin(ph)/L; arm[j]=a; push=lev*d['sign']>0; A=area(d['bore']) if push else ann(d['bore'])
        st=c['leg_linkage'][j]['stroke_m']; Lmin=LIM[j][0]; x=(L-Lmin if push else Lmin+st-L)+.03; comp+=lev**2/(d['n']*BETA*A/x*a*a)
    return 1/comp,arm,th,kn,xk
kc,arm,th,kn,xk=leg(1.5,1.7); ks={g:1/(1/kc+1/v+1/200e3) for g,v in KSOIL.items()}     # A-E2 leg steel 200 MN/m
out('leg_stiffness_MN_m',{'cylinders only':round(kc/1e3,1),**{g:round(v/1e3,1) for g,v in ks.items()}},'vertical stiffness of one locked leg (package B assumed 10)')
B=np.c_[np.ones(8),FT-FT.mean(0)]; H=B@np.linalg.inv(B.T@B)@B.T; PN=np.eye(8)-H; k=ks['bench floor']; Fm=W/8
out('kN_per_10mm_at_that_foot',[round(k*.01*PN[i,i]) for i in range(4)],'load change at a foot 10 mm high or low, joints locked, L1..L4')
out('mm_low_until_foot_unloads',round(min(Fm/(k*PN[i,i]) for i in range(8))*1e3),'a mean-loaded foot goes light when its ground is lower by, mm'); out('mm_high_until_202kN',round(min((202-Fm)/(k*PN[i,i]) for i in range(8))*1e3),'and passes its 202 kN static design load when higher by, mm')
def uneven(kk,dz):
    """foot loads on uneven ground, locked legs, feet that can only push (contact set by iteration)"""
    on=np.ones(8,bool)
    for _ in range(30):
        Bo=B[on]; q=np.linalg.solve(Bo.T@Bo,-np.array([W/kk,0,0])+Bo.T@dz[on]) if on.sum()>2 else None; gap=B@q-dz; F=np.where(on,-kk*gap,0); new=gap<0
        if (new==on).all() or new.sum()<3: break
        on=new
    return np.maximum(F,0)
for g,s in (('bench floor',.010),('loose rubble',.030)):                # A-E3 scatter of foot height or settlement
    F=np.array([uneven(ks[g],x) for x in rng.normal(0,s,(3000,8))]); out('no_sharing_'+g,{'height sd mm':s*1e3,'rms error kN':round(float((F-Fm).std())),'rms % of mean':round(float((F-Fm).std()/Fm*100)),'worst foot, median and 95 % kN':[round(float(np.quantile(F.max(1),x))) for x in (.5,.95)],'median feet carrying load':float(np.median((F>0).sum(1)))},f'sharing off, {g}')
def Nerr(r,z,dph,dpk,ncyl=1):
    """error of the vertical foot load from a pressure error on ncyl hip bores and on the knee rod side"""
    _,arm,th,kn,xk=leg(r,z); zk=z+l['femur_m']*math.sin(th); return np.linalg.solve(np.array([[r,z],[xk,zk]]),np.array([dph*100*area(CYL['hip']['bore'])*ncyl*arm['hip'],dpk*100*ann(CYL['knee']['bore'])*arm['knee']]))
pst=float(bar(CYL['hip'],*[float(x) for x in torques(l,1.5,1.7,Fm,0.)[:3]])); e1,e2=[abs(Nerr(1.5,1.7,x,0)[0]) for x in (.05*pst,.025*600)]; jj=1
out('hip_bar_mean_load',round(pst),'hip pressure at mean foot load, bar'); out('sensor_drift_estimate_kN',{'5 % of reading':round(e1,1),'2.5 % of 600 bar span':round(e2,1)},'foot load estimate error, one hip bore transmitter off by 5 % of reading, or by the worst maker error over temperature (S-E4)')
out('sensor_drift_real_load',{n:{'kN':round(float(PN[jj,jj]*e),1),'% of mean':round(float(PN[jj,jj]*e/Fm*100),1),'worst neighbour kN':round(float(max(abs(np.delete(PN[:,jj],jj)))*e),1)} for n,e in (('5 % of reading',e1),('2.5 % of span',e2))},'real load error that sharing then drives, leg L2')
sN=float(np.hypot(*[abs(Nerr(1.5,1.7,*x)[0]) for x in ((.005*600*.5*math.sqrt(.5),0,2),(0,.005*600*.5))])); fr=.03*Fm; s1=math.hypot(sN,fr)       # A-E4 0.5 % of 600 bar = 2 sd after zeroing at each swing, ASSUMED (maker: 1 to 2.5 % over temperature); A-E5 seal and pin friction 3 % of load, 1 sd
out('foot_load_sd_kN',round(s1,1),'normal foot load estimate error, 1 sd'); out('weight_check_kN',round(3*s1*math.sqrt(8),1),'weight check alarm (3 sd) on the sum of eight loads, kN; the span drift gives '+str(round(e2,1))+'; the twin hip bores catch it at 8 bar, but only if both are zeroed at each swing')
print('--- 2 loops with the CMA200 valve (17.5 Hz, S-B2)'); wv,zv=2*math.pi*17.5,.7
def pm(w,Td): return 90-math.degrees(math.atan2(2*zv*w/wv,1-(w/wv)**2))-math.degrees(w*Td)
bw={f'{T*1e3:.0f} ms':round(brentq(lambda w:pm(w,T)-60,.5,60)/2/math.pi,1) for T in (.015,.035)}; out('sharing_bandwidth_Hz',bw,'sharing loop crossover for 60 deg phase margin, by loop delay (local; through the gait computer)')
Iyy=MASS*(9.6**2+2**2)/12; X=FT-FT.mean(0); fb=math.sqrt(8*k/MASS*1e3)/2/math.pi; fpi=math.sqrt(k*1e3*(X[:,0]**2).sum()/Iyy)/2/math.pi; out('body_modes_Hz',{'bounce':round(fb,1),'pitch':round(fpi,1),'body loop at a quarter':round(fb/4,1)},'body on eight locked legs')
def sim(fc,Td=.035,drop=.03,T=3.,gain=1.,on=True,spread=.5):
    """heave, roll, pitch on 8 legs whose stiffness is scattered +/-spread; foot L2 settles by drop in 0.1 s"""
    dt=.001; kk=k*(1+spread*np.array([1,-1,1,-1,-1,1,-1,1])); I=np.array([MASS/1e3,MASS*(6.8**2+4)/12e3,Iyy/1e3]); Bq=np.c_[np.ones(8),FT[:,1]*1.,X[:,0]]; Pn=np.eye(8)-Bq@np.linalg.inv(Bq.T@Bq)@Bq.T; G=np.array([W,0,0]); x=np.linalg.solve(kk[:,None]*np.eye(8),np.full(8,Fm)); q=np.zeros(3); q0=q.copy(); qd=np.zeros(3); v=np.zeros(8); vd=np.zeros(8); cd=.06*2*np.sqrt(kk*MASS/8e3); s=np.zeros(8); n=int(Td/dt); buf=[]; Fr=[]; Kf=gain*2*math.pi*fc/k
    for i in range(int(T/dt)):
        so=s.copy(); s[1]=drop*min(1,max(0,(i*dt-.2)/.1)); F=np.maximum(0,kk*(x-Bq@q-s)+cd*(v-Bq@qd-(s-so)/dt)); buf.append((F.copy(),q.copy())); Fd,qq=buf[max(0,i-n)]
        u=-Kf*(Pn@Fd)+Bq@(2*math.pi*fb/8*(q0-qq)) if on else np.zeros(8); vd+=dt*(wv*wv*(u-v)-2*zv*wv*vd); v=v+dt*vd; x=x+dt*v; qd=qd+dt*(Bq.T@F-G)/I; q=q+dt*qd; Fr.append(F[1])
        if abs(F).max()>1e5 or not np.isfinite(F).all(): return None
    Fr=np.array(Fr); bad=np.where(abs(Fr[200:]-Fm)>.2*Fm)[0]; return dict(lowest_kN=round(float(Fr[200:].min())),back_within_20pct_s=round((bad.max()+1)*dt,2) if len(bad) else 0.,ripple_kN=round(float(np.ptp(Fr[-300:])),1))
fc=bw['35 ms']; out('settle_30mm_sharing_on',sim(fc),f'foot L2 settles 30 mm in 0.1 s, sharing at {fc} Hz, leg stiffness +/-50 %'); out('settle_30mm_sharing_off',sim(fc,on=False),'the same with sharing off (2.8 s = not recovered)'); out('sharing_gain_margin',next((float(g) for g in np.arange(1,10,.25) if (lambda r:r is None or r['ripple_kN']>10)(sim(fc,gain=g))),'>10'),'gain multiple at which it oscillates, same scatter')
def yaw(Kv,Kp,Td,w0=2*math.pi*3.7,z0=.05):
    """least damping ratio of the leg yaw loop. states: load pos, vel, actuator pos, valve out, valve rate, washout, 2 Pade; load acceleration (= pressure) fed back"""
    A=np.zeros((8,8)); A[0,1]=1; A[1]=[-w0*w0,-2*z0*w0,w0*w0,2*z0*w0,0,0,0,0]; A[2,3]=1; A[3,4]=1; A[4,3]=-wv*wv; A[4,4]=-2*zv*wv; wh=2*math.pi*.3; acc=A[1].copy(); A[5]=wh*acc; A[5,5]-=wh       # washout: hp = acc - x5
    u=np.zeros(8); u[0]=-Kv; u-=Kp*(acc-np.eye(8)[5]); a=2*math.sqrt(3)/Td; A[6,7]=1; A[7]=u; A[7,6]-=a*a; A[7,7]-=math.sqrt(3)*a   # second-order Pade: y = u - 2 sqrt3 a x7' form
    A[4]+=wv*wv*(u-2*math.sqrt(3)*a*np.eye(8)[7]); e=np.linalg.eigvals(A); o=e[abs(e)<2*math.pi*40]; return float((-o.real/abs(o)).min())
z0=yaw(2.,0.,.015); best={}
for Td in (.010,.015,.035):
    b=max(((yaw(Kv,Kp,Td)>=.35)*Kv,yaw(Kv,Kp,Td),Kv,Kp) for Kv in np.arange(.5,14,.5) for Kp in np.arange(0,.12,.004)); best[f'{Td*1e3:.0f} ms']={'position gain 1/s':float(b[2]) if b[0] else None,'damping':round(b[1],2),'pressure gain':round(float(b[3]),3)}
nk=max((Kv for Kv in np.arange(.1,14,.1) if yaw(Kv,0,.015)>=.35),default=0); out('yaw_no_pressure_feedback',{'damping at gain 2/s':round(z0,2),'highest gain for damping 0.35':round(float(nk),1)},'leg yaw 3.7 Hz (package B), position loop alone'); out('yaw_with_pressure_feedback',best,'with washed-out pressure feedback (0.3 Hz), highest gain that keeps damping 0.35, by loop delay')
print('--- 2b lean limit'); G=json.load(open(HERE/'gait_check_results.json'))
W4=(LD['joints']['pressure_bar_W4']['hip'],LD['foot']['W4_leg_lost_static_vertical'])
hp=lambda k_: G[k_]['bar_leg_lost_worst_reach'][0]; brief=lambda k_: {'worst surviving foot kN':G[k_]['foot_kN'][1],'hip bar at worst reach (W4 scaled by foot load)':hp(k_),'pressures in the pose, hip knee yaw':G[k_]['bar_leg_lost'],'margin after losing a leg m':G[k_]['leg_lost'],'at or below 332':bool(hp(k_)<=P_REL)}
for nm,kk in (('normal, 20 deg lean','4 25 deg astern, stride 1.0'),('trip, 21 deg and 0.10 m','T 4 25 deg astern, stride 1.0'),('trip, start from square','T 8 25 deg start from square stance, stride 0.8'),('no levelling','S levelling only 0 deg')): out('lean_'+nm,brief(kk),nm)
rel=[k_ for k_ in G if k_[0] in '123456789T' and not k_.startswith('15')]; wl=max(rel,key=hp); ww=max(rel,key=lambda k_:max(G[k_]['bar_with_0p47'])); out('released_all',{'manoeuvres and trip repeats':len(rel),'any fail':[k_ for k_ in rel if G[k_]['fails']],'highest walking bar':[ww,max(G[ww]['bar_with_0p47'])],'highest after a leg loss, worst reach':[wl,hp(wl)],'highest after a leg loss, in the pose':max(max(G[k_]['bar_leg_lost']) for k_ in rel),'lowest margins':[min(G[k_]['margin'] for k_ in rel),min(G[k_]['leg_lost'] for k_ in rel)],'highest foot after a leg loss kN':max(G[k_]['foot_kN'][1] for k_ in rel),'W4 kN':W4[1]},'released manoeuvres, normal and at the trip')
SHF={x:hp(f'S lean at trip, uphill shift {x}, astern') for x in ('0.00','0.08','0.12')}; SHF['0.10']=hp('T 4 25 deg astern, stride 1.0'); out('shift_monitor',{'hip bar astern at 21 deg after a leg loss, by shift':SHF,'lowest relief opening':P_REL,'shift error 1 sd mm (joint angles and tilt, section 3)':13,'trip below, measured m':SHT,'true shift at trip, 2 sd low, m':HID},'uphill shift check')
HR={}
for k_ in G:
    if k_[0]=='H': a_=k_[2:k_.rindex(',')]; HR.setdefault(a_,{})[k_[k_.rindex(',')+2:]]=[hp(k_),max(G[k_]['bar_leg_lost']),G[k_]['leg_lost'],max(G[k_]['bar_with_0p47'])]
out('hidden_errors',HR,'sensor errors at the trip: hip bar at worst reach, highest in the pose, lost-leg margin m, walking bar')
print('--- 2c false trips at 21 deg. The body is levelled to 20 deg on the mean of the front and rear unit, so a shared offset shifts the true lean, not the reading; a difference between them shows as half')
def tilt(drop,T=3.):
    """measured body tilt (deg, roll and pitch combined) after foot L2 settles; sharing and body loops on"""
    dt=.001; H_=[]; kk=k*(1+.5*np.array([1,-1,1,-1,-1,1,-1,1])); I=np.array([MASS/1e3,MASS*(6.8**2+4)/12e3,Iyy/1e3]); Bq=np.c_[np.ones(8),FT[:,1]*1.,X[:,0]]; Pn=np.eye(8)-Bq@np.linalg.inv(Bq.T@Bq)@Bq.T; G_=np.array([W,0,0]); x=np.linalg.solve(np.diag(kk),np.full(8,Fm)); q=np.zeros(3); qd=np.zeros(3); v=np.zeros(8); vd=np.zeros(8); cd=.06*2*np.sqrt(kk*MASS/8e3); s_=np.zeros(8); n=35; buf=[]; Kf=2*math.pi*bw['35 ms']/k
    for i in range(int(T/dt)):
        so=s_.copy(); s_[1]=drop*min(1,max(0,(i*dt-.2)/.1)); F=np.maximum(0,kk*(x-Bq@q-s_)+cd*(v-Bq@qd-(s_-so)/dt)); buf.append((F.copy(),q.copy())); Fd,qq=buf[max(0,i-n)]
        u=-Kf*(Pn@Fd)+Bq@(2*math.pi*fb/8*(-qq)); vd+=dt*(wv*wv*(u-v)-2*zv*wv*vd); v=v+dt*vd; x=x+dt*v; qd=qd+dt*(Bq.T@F-G_)/I; q=q+dt*qd; H_.append(math.degrees(math.hypot(q[1],q[2])))
    return np.array(H_)
AV=lambda h,w_: h if w_==0 else np.convolve(h,np.ones(int(w_*1e3))/int(w_*1e3),'valid')
DR=(0,.01,.02,.03,.05); TL={d_:tilt(d_) for d_ in DR[1:]}; PK={w_:[0]+[float(AV(TL[d_],w_).max()) for d_ in DR[1:]] for w_ in (0,.5,1.)}; out('tilt_after_settling_deg',{f'{int(d_*1e3)} mm':[round(PK[w_][i+1],2) for w_ in PK] for i,d_ in enumerate(DR[1:])},'peak body tilt when one foot settles in 0.1 s: raw, 0.5 s mean, 1 s mean')
LH=3600/(1/7/.10); rg=np.random.default_rng(3); NS=400; out('landings_per_hour_25deg',round(LH),'')
def false(e_,sd_,w_,trip,tw=.1,acc=.10,one=False):
    """A-E8 false trips per hour, median and 95 % over random sensor pairs. e_: +/- error of each unit (uniform). sd_: settlement 1 sd, capped at the 50 mm the landing test allows. acc: 1 sd tilt error from body acceleration, falls with averaging over 0.5 s. tw: frame twist between units, 1 sd. All ASSUMED"""
    o_=[]
    for _ in range(NS):
        a_,b_=rg.uniform(-e_,e_,2); t_=rg.normal(0,tw); off=(abs(a_-b_)+abs(t_))/(1 if one else 2); n_=int(LH); d_=np.minimum(abs(rg.normal(0,sd_,n_)),.05); m_=np.interp(d_,DR,PK[w_])*rg.uniform(-1,1,n_)+rg.normal(0,acc/math.sqrt(1+w_/.5),n_); o_.append(int((off+m_>trip-20).sum()))
    return [round(float(np.median(o_)),1),round(float(np.quantile(o_,.95)),1),round(100*float(np.mean(np.array(o_)>0)))]
FT_={}
for nm,e_ in (('present sensors, +/-0.8 over temperature',.8),('present sensors at 25 C, +/-0.3',.3),('corrected, +/-0.2',.2)):
    for ac_,an in ((.1,'calm, 0.1 deg'),(.3,'rough, 0.3 deg')):
        for w_,tr in ((0,21.),(.5,21.),(0,21.4)): FT_[f'{nm}; motion error {an}; mean {w_} s; trip {tr}']=false(e_,.03,w_,tr,acc=ac_)
FT_['present sensors, +/-0.8, levelled on one unit only; calm; mean 0.5 s; trip 21']=false(.8,.03,.5,21.,one=True)
print('  false trips an hour on rubble (30 mm settlement, 1 sd): median, 95 % worst sensor pair, % of sensor pairs that trip within an hour')
for k_,v_ in FT_.items(): print('   ',k_,v_)
R['false_trips_per_hour_median_95pct_shareofmachines']=FT_
rate_=.17/6.8*180/math.pi; out('runaway_lean',{'fastest body rotation deg/s':round(rate_,1),'gained in a 0.5 s mean, half the window, deg':round(rate_*.25,2)},'one side driven at 0.17 m/s across the 6.8 m track (ASSUMED worst): why an unfiltered second trip at 21.4 deg is kept')
print('--- 2d ankle load sensor'); dN=.0028*17*197; out('ankle_sensor_need',{'load change to see in 17 ms, kN':round(dN,1),'proof load, highest static share x 1.1 kN':209,'axial reading / true vertical at 10 and 33 deg leg tilt, 0.47 side load':[[round(math.cos(rd(a_))+x_*KH*math.sin(rd(a_)),2) for x_ in (-1,1)] for a_ in (10,33)]},'ankle load sensor')
print('--- 3 centre-of-mass and margin error (Monte Carlo, worst case of gait_check case 3)')
S3=Sim(Terr(slope(315)),walk(1.,8),WAVE,sway=SWU,press=False); ids=[0,1,4,5,6,7]; F0=np.array([S3.foot(i,((0-1-S3.sw[i])//8)*8+S3.sw[i]+1) for i in ids]); q,psi,g=S3.at(0); Rb=basis(g*math.tan(rd(20))/math.tan(rd(25)),psi)
v=F0@Rb[:,2]; Q3=np.array([*(q+SWU*g/np.linalg.norm(g)),0]); Q3[2]=((F0-Q3)@Rb[:,2]).mean()/Rb[2,2]; gc=Q3+Rb@(CG-np.array([XR,0,0])); m0=mrg(F0,gc,ACC); print('margin before error',round(float(m0),3))
def mc(which='all',sj=.25,simu=.20,smod=(.015,.015,.03),fluid=.05,mud=100,cargo=0.,n=6000):
    """A-E6 1 sd: joint angle 0.25 deg (sensor +/-0.1 at 20 C, drift, mounting), tilt 0.20 deg, weighed mass model 15/15/30 mm, fuel and water level 5 %, mud 100 kg per leg"""
    e=[]
    for _ in range(n):
        dF=np.zeros_like(F0); dg=np.zeros(3)
        if which in ('all','joint angles'): a=rng.normal(0,rd(sj),(len(ids),3)); dF=(Rb@np.stack([a[:,0]*1.95,a[:,1]*1.7+a[:,2]*(1.7+.7),a[:,1]*1.5+a[:,2]*.4],0)).T
        if which in ('all','body tilt'): w=rng.normal(0,rd(simu),2); dg[:2]+=w*(gc[2]-F0[:,2].mean()); dF[:,:2]+=w*(F0[:,2:]-F0[:,2].mean())
        if which in ('all','mass model'): dg+=Rb@rng.normal(0,smod)
        if which in ('all','fluids and mud'):
            for kg,p in ((460*rng.normal(0,fluid),(-1.4,0,2.)),(700*rng.normal(0,fluid),(-1.,0,2.3))): dg+=Rb@((np.array(p)-CG)*kg/MASS)
            m_=rng.normal(0,mud,8); dg+=Rb@((np.c_[FT,np.full(8,.3)]-CG)*m_[:,None]).sum(0)/MASS
        if cargo: dg+=Rb@((np.array([5.5,-1.15,1.5])-CG)*cargo/MASS)
        e.append(mrg(F0+dF,gc+dg,ACC)-m0)
    e=np.array(e); return {'1 sd mm':round(float(e.std()*1e3)),'mean mm':round(float(e.mean()*1e3)),'1 in 740 mm':round(float(np.quantile(e,.00135)*1e3))}
for w in ('joint angles','body tilt','mass model','fluids and mud','all'): out('margin_error_'+w,mc(w),f'margin error, {w}')
mg=[]
for a in range(0,360,30): dg=np.array([5.5,-1.15,1.5])-CG; dg=dg*500/MASS; mg.append(float(np.hypot(*dg[:2])))
out('rock_500kg_mm',round(max(mg)*1e3),'centre-of-mass shift from 500 kg of rock left on the rake arm, mm'); out('cop_check_mm',[round(s1*math.sqrt((X[:,i]**2).sum())/W*1e3) for i in (0,1)],'independent check: centre of pressure from the eight foot loads, 1 sd x, y, one reading, mm')
print('--- 4 cutting stance, all force directions, 10 deg'); Mx,cg0=f.masses(c,'mine'); th10=rd(10); dirs=np.array([u for _,u in f.tool_forces(c['tool'],np.array([-1.,0,0]),1.,1.,'any')])
def tip(ids,F):
    b=99
    for cn,p in c['tool']['cut_points'].items():
        p=np.array(p,float); cg=f.cog_slewed(c,f.heading(c,p)); h=f.hull(FT[ids])
        for A_,B_ in zip(h,np.roll(h,-1,0)):
            A3=np.array([*A_,0.]); tt=np.array([*(B_-A_),0.]); tt/=np.linalg.norm(tt); v=np.cross(tt,cg-A3); mg=Mx*9.81e-3*(math.sin(th10)*math.hypot(v[0],v[1])-math.cos(th10)*v[2]); mf=(np.cross(p-A3,dirs)@tt).max()*F*1.25
            if mf>0: b=min(b,-mg/mf)
    return round(float(b),2)
FW=f.working_force_kN(c['tool']); A8=list(range(8)); out('cut_all_feet',[tip(A8,FW),tip(A8,80.)],'tipping factor at rated power and at stall (limits 1.5, 1.1)'); out('cut_leg_lost',{IDS[i]:tip([j for j in A8 if j!=i],FW) for i in A8},'R29 tipping factor with that leg lost (limit 1.0)')
print('--- 5 landing test: load that can be put on the new foot, 25 deg, case 3'); rat=[]
for a in range(0,360,45):
    S_=Sim(Terr(slope(a)),walk(1.,8),WAVE,sway=SWU,press=False); td=lambda j,kk: ((kk-1-S_.sw[j])//8)*8+S_.sw[j]+1
    def gp(tt): q,psi,g=S_.at(tt); Rb=basis(g*math.tan(rd(20))/math.tan(rd(25)),psi); return (np.array([*(q+SWU*g/np.linalg.norm(g)),0])+Rb@(CG-np.array([XR,0,0])))[:2]
    for kp in range(8,16):
        i=IDS.index(WAVE[kp%8][0]); Fz=np.array([S_.foot(j,kp+1 if j==i else td(j,kp)) for j in range(8)]); r=linprog(-np.eye(8)[i],A_eq=np.vstack([np.ones(8),Fz[:,:2].T]),b_eq=W*np.r_[1,gp(kp+1)],bounds=[(20,None)]*8); pk=0
        for kk in range(kp+1,kp+8):
            idd=[j for j in range(8) if IDS[j] not in WAVE[kk%8]]; Fk=np.array([S_.foot(j,td(j,kk)) for j in idd]); pk=max([pk]+[f.loads(Fk[:,:2],gp(kk+x),W)[idd.index(i)] for x in (0.,1.)])
        rat.append((-r.fun/pk,pk,-r.fun))
rat=np.array(rat); out('proof_load',{'highest static share in the coming stance kN':[round(float(rat[:,1].min())),round(float(rat[:,1].max()))],'load that can be applied kN':[round(float(rat[:,2].min())),round(float(rat[:,2].max()))],'ratio min / median':[round(float(rat[:,0].min()),2),round(float(np.median(rat[:,0])),2)],'share of landings that reach 1.1':round(float((rat[:,0]>=1.1).mean()),2)},'proof load, other feet kept above 20 kN')
print('--- 6 phase time against the landing test'); GL=c['gait_level']; SWL=.8/(3*.275)-.20; SWD=.8/(7*.105)-.20; KS=(1/(3*.315)-.20)/SWL     # shortest swing from package B speed limits: 0.275 level, 0.105 downhill, 0.315 level at 1.0 m stride
need=dict(pilot_and_prefill_seat=.07,preload_076l_at_300_l_min=.15,hold=.05); nt=sum(need.values()); full=nt+.17      # A-E7 0.10 s to proof load, 0.07 s settlement watch
print(f'  shortest swing at 0.8 m stride: level {SWL:.2f}, downhill {SWD:.2f} s; x{KS:.2f} at 1.0 m'); print(f'  seat test {nt:.2f} s, with proof load and settlement watch {full:.2f} s')
vent=.024+.010+.024; out('vent_test_s',vent,'proving a holding valve by itself: valve side vented (24 ms step), read, refilled; fits the 0.07 s settlement watch'); print('  shares the watch time, so it needs the full test')
for nm,S_,N,v,sw in (('level pairs, stride 0.8',.8,4,.25,SWL),('level pairs, stride 1.0 (params swing)',GL['stride_m'],4,.25,GL['swing_s']),('level pairs, stride 1.0, B shortest swing',1.,4,.25,SWL*KS),('25 deg wave, stride 0.8',.8,8,.10,SWD),('25 deg wave, stride 1.0',1.,8,.10,SWD*KS)): tp=S_/(N-1)/v; out('phase, '+nm,{'phase s':round(tp,2),'swing s':round(sw,2),'left for transfer s':round(tp-sw,2),'seat test fits':bool(tp-sw>=nt-.005),'full test fits':bool(tp-sw>=full-.005),'speed with full test m/s':round(S_/(N-1)/(sw+full),3)},nm)
print('--- 7 reaction: spool stuck open to tank on a loaded stance leg (package B: 28 % of the load gone 0.10 s after the fault at 180 mm bore; same force rate, lower pressure rate at the present bore)')
SB=(180/CYL['hip']['bore'])**2; rate=.28*230/100.*SB; thr=10.; vc=127/6e4/(2*area(CYL['hip']['bore']))       # bar/ms; bar; m/s
dt_=thr/rate       # pilot off-time 10-15 ms from the RE 22058 excerpt (coil switched without a freewheel diode); package B allowed 30. Seat 40 ms: package B, not measured
for nm,ch in (('pressure wired to the leg-pair safety controller, 5 ms task',dict(detect=dt_,sensor_filter=3,controller=10,output=1,pilot=15,seat=40)),('same, 10 ms task',dict(detect=dt_,sensor_filter=3,controller=20,output=1,pilot=15,seat=40)),('same, 10 ms task, pilot 30 ms',dict(detect=dt_,sensor_filter=3,controller=20,output=1,pilot=30,seat=40)),('pressure over CAN to one central controller, 10 ms',dict(detect=dt_,sensor_filter=3,node=10,bus=10,controller=20,output=12,pilot=15,seat=40)),('5 mm cylinder movement on CAN encoders',dict(detect=5e-3/vc*1e3,sensor=10,bus=5,controller=20,output=1,pilot=15,seat=40))):
    T_=sum(ch.values()); out('react, '+nm,{'fault to shut ms':round(T_),'after detection ms':round(T_-ch['detect']),'load kept %, foot stiffness 10 MN/m':round(100-.28*T_),f"same, {ks['bench floor']/1e3:.1f} MN/m on hard floor":round(100-.28*ks['bench floor']/1e4*T_)},nm)
out('react_plus20',{'5 ms task, valves 20 % slower ms':round(dt_+3+10+1+1.2*55),'10 ms task, pilot 30 ms, valves 20 % slower ms':round(dt_+3+20+1+1.2*70)},'fault to shut'); out('gait_stop_mm',{'body':round(.25*110),'swing foot':round(1.0*4/3/.858*1.5*110)},'travel in 0.11 s at 0.25 m/s, mm (then B: foot runs on 0.10 m)')
print('--- 8 feed-force limiter: delay budget. The force response itself is in feed_check.py, on package C model')
Tf=dict(sensor_and_filter=10,controller=20,output=1,pilot=15,seat=40); T0=sum(Tf.values()); out('feed_delay_ms',{'calculated':T0,'with pilot and seat 20 % slower':T0+11,'guaranteed':100,**Tf},'push over the trip force to arm valves shut; the pilot and seat times are the leg-valve values')
json.dump(R,open(HERE/'calc_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0,1),'s')
