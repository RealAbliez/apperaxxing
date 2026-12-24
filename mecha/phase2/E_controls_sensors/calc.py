"""Package E calculations other than the gait (gait_check.py) and the safety functions (calc_safety.py): load sharing, loops, centre-of-mass error,
cutting stance and wind, landing test, reaction time against leg load. SI, kN, m, bar. Assumed inputs are marked A-E. A few seconds."""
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
S=json.load(open(HERE/'gait_starts_results.json')); rows=[]
for src,d_ in (('steady',G),('start',S)):
    for k_,v in d_.items():
        if not isinstance(v,dict) or 'fails' not in v: continue
        if src=='steady':
            if k_[:2]=='15' or k_[0] not in '123456789T': continue
            grp='trip' if k_[0]=='T' else 'normal'; rows.append(dict(src=src,name=k_,grp=grp,standing=v['margin'],lost=min(v['leg_lost'],v['controller_lost']),foot_walk=v['foot_kN'][0],foot_lost=max(v['foot_kN'][1],v['foot_controller_lost_kN']),bar_walk=max(v['bar_with_0p47']),bar_reach=v['bar_leg_lost_worst_reach'][0],bar_pose=max(v['bar_leg_lost']),hip_pose=max(v['bar_leg_lost'][0],v['bar_controller_lost'][0]),hip_any=v['hip_if_W4_on_any_foot'],belly=v['belly'],ballast=v['ballast'],yaw=max(map(abs,v['yaw'])),fails=v['fails']))
        else:
            grp={'X':'rejected','S':'other order','H':'hidden sensor error','W':'wind'}.get(k_[0],'trip' if k_[:2]=='T ' else 'normal') if k_[:2] in ('X ','S ','H ','W ','WH','T ') else 'normal'; grp='trip' if k_[:2]=='T ' else grp
            rows.append(dict(src=src,name=k_,grp=grp,standing=v['standing'],lost=min(v['leg_lost'],v['controller_lost']) if grp!='x' else 0,foot_walk=v['foot_walking_kN'],foot_lost=v['foot_leg_lost_kN'],bar_walk=v['bar_walking'],bar_reach=v['bar_leg_lost_worst_reach'],bar_pose=v['bar_leg_lost_pose'],hip_pose=v['hip_leg_lost_pose'],hip_any=v['hip_if_W4_on_any_foot'],belly=v['belly_ballast_m'][0],ballast=v['belly_ballast_m'][1],yaw=max(map(abs,v['yaw'])),fails=v['fails']))
for grp in ('normal','trip','hidden sensor error','wind'):
    q_=[r for r in rows if r['grp']==grp]; ex=lambda k_,f_: (lambda r:[r[k_],r['name']])(f_(q_,key=lambda r:r[k_])); out('worst_'+grp,{'rows':len(q_),'fails':[r['name'] for r in q_ if r['fails']],**{k_:ex(k_,min) for k_ in ('standing','lost','belly','ballast')},**{k_:ex(k_,max) for k_ in ('foot_walk','foot_lost','bar_walk','bar_reach','bar_pose','hip_pose','hip_any','yaw')}},f'worst over {grp} rows, steady and from a square start')
out('rejected_or_failing_rows',{k_:v['fails'] for d_ in (G,S) for k_,v in d_.items() if isinstance(v,dict) and v.get('fails')},'every failing row in the two gait files'); BP=356.      # kN, load a leg settles at after a leg loss at the trip (CR-D16 round: settled 356, peak 463); was 387
ha=max(r['hip_any'] for r in rows if r['grp']!='rejected'); out('hip_rule',{'highest static hip bar in the pose':max(r['hip_pose'] for r in rows if r['grp']!='rejected'),f'if {BP:.0f} kN stood on any foot position used':round(ha*BP/F4),'limit':P_HIP,'bar per kN allowed at 356 kN':round(P_HIP/BP,3)},'280 bar rule')
tb=[]
for deg_ in (-21,0,21):
    r_=np.arange(.9,2.2,.01); w_=[max(float(bar(CYL['hip'],*[float(x) for x in torques(l,a_,d_,BP,math.tan(rd(deg_))*BP)[:3]])) if np.isfinite(torques(l,a_,d_,BP,0.)[0]) else 0. for d_ in np.linspace(.96,2.44,12)) for a_ in r_]; ok_=[a_ for a_,x in zip(r_,w_) if x<=P_HIP]; tb.append([deg_,round(float(max(ok_)),2) if ok_ else None])
out('reach_limit_table',tb,'largest reach from the hip joint, m, at which 356 kN stays within 280 bar at every height used (0.96-2.44 m), by lean of the load in the leg plane, deg (+ pushes the foot load outward)')
sd=13.; out('shift_monitor',{'used m':SHL[0],'trip m':SHL[1],'gap in sd':round((SHL[0]-SHL[1])*1e3/sd,1),'true shift at trip, 2 sd low, m':round(SHL[1]-HID,3)},'uphill shift check (13 mm 1 sd from joint angles and tilt, section 3)')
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
print('--- 2d ankle load sensor'); dN=.0028*17*197; TH=25.; q20=[(TH-2*2.5)/x for x in (.58,1.10)]; out('foot_threshold',{'reading needed kN':TH,'sensor error at 20 kN (package A estimate)':2.5,'true load at a reading of 25 when the leg leans, corrected by joint angles':[round(TH-2.5,1),round(TH+2.5,1)],'true load at least, even if the correction is wrong by its full range 0.58-1.10':round((TH-2.5)*.58/1.10,1),'lightest foot held by steering':FLOOR},'foot load threshold'); out('ankle_sensor_need',{'load change to see in 17 ms, kN':round(dN,1),'proof load, highest static share x 1.1 kN':209,'axial reading / true vertical at 10 and 33 deg leg tilt, 0.47 side load':[[round(math.cos(rd(a_))+x_*KH*math.sin(rd(a_)),2) for x_ in (-1,1)] for a_ in (10,33)]},'ankle load sensor')
print('--- 3 centre-of-mass and margin error (Monte Carlo, worst case of gait_check case 3)')
S3=Sim(Terr(slope(315)),walk(1.,8),WAVE,sway=SHL[0],press=False); ids=[0,1,4,5,6,7]; F0=np.array([S3.foot(i,((0-1-S3.sw[i])//8)*8+S3.sw[i]+1) for i in ids]); q,psi,g=S3.at(0); Rb=basis(g*math.tan(rd(20))/math.tan(rd(25)),psi)
v=F0@Rb[:,2]; Q3=np.array([*(q+SHL[0]*g/np.linalg.norm(g)),0]); Q3[2]=((F0-Q3)@Rb[:,2]).mean()/Rb[2,2]; gc=Q3+Rb@(CG-np.array([XR,0,0])); m0=mrg(F0,gc,ACC); print('margin before error',round(float(m0),3))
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
print('--- 4 cutting stance, all force directions, 10 deg'); Mx,cg0=f.masses(c,'mine'); Mx=72000.; th10=rd(10); dirs=np.array([u for _,u in f.tool_forces(c['tool'],np.array([-1.,0,0]),1.,1.,'any')])      # 72 t: lightest cutting mass (D-22), not the 76.5 t ceiling
def tip(ids,F):
    b=99
    for cn,p in c['tool']['cut_points'].items():
        p=np.array(p,float); cg=f.cog_slewed(c,f.heading(c,p)); h=f.hull(FT[ids])
        for A_,B_ in zip(h,np.roll(h,-1,0)):
            A3=np.array([*A_,0.]); tt=np.array([*(B_-A_),0.]); tt/=np.linalg.norm(tt); v=np.cross(tt,cg-A3); mg=Mx*9.81e-3*(math.sin(th10)*math.hypot(v[0],v[1])-math.cos(th10)*v[2]); mf=(np.cross(p-A3,dirs)@tt).max()*F*1.25
            if mf>0: b=min(b,-mg/mf)
    return round(float(b),2)
FW=f.working_force_kN(c['tool']); A8=list(range(8)); out('cut_all_feet',[tip(A8,FW),tip(A8,80.)],'tipping factor at rated power and at stall (limits 1.5, 1.1)'); out('cut_leg_lost',{IDS[i]:tip([j for j in A8 if j!=i],FW) for i in A8},'R29 tipping factor with that leg lost (limit 1.0)')
LM=[json.loads(x) for x in open(HERE.parent/'loads/light_mass_results.txt') if x.strip()]; vw=lambda kN: math.sqrt(2e3*max(kN,0)/1.25/(1.3*48)); WC={}
for r_ in LM:
    F_=r_['chain_force_kN']; m_=F_*math.sqrt(2)*1.25; q_=FW*math.sqrt(2)*1.25; a1,a2=(r_['LC2_stall_any'][1]-1.)*m_,(r_['LC1_working_any'][1]/1.3-1)*q_; WC[f'{F_:.0f} kN chain']={'stall sliding factor':r_['LC2_stall_any'][1],'spare kN at 1.0':round(a1,1),'gust m/s':round(vw(a1),1),'working factor':r_['LC1_working_any'][1],'spare kN at 1.3':round(a2,1),'gust working m/s':round(vw(a2),1),'worn picks':r_['LC1w_worn_picks_any'][1],'mass t':r_['mass_t']}
out('wind_when_cutting',WC,'cutting: side force left before sliding on 10 deg, any direction, as wind speed (shape 1.3, 48 m2 ASSUMED: 40 plus 20 % for the roll frame; all of the spare given to wind)')
fr=json.load(open(HERE.parent/'D_cockpit_safety/picks.json'))['picks']; ratio_limit=lambda q: 0. if q>=1.3 else float(np.interp(q,(1.,1.2,1.3),(17.4,11.7,6.2)))      # CR-D14: wind limit falls with pick wear; change the picks at 1.2, no cutting from 1.3. Kept under the capacity line below; a flat 13 m/s from 1.2 to 1.3 would lie above it
cap=lambda q: vw(max(0.,(np.interp(q,[float(k) for k in fr],[v[0] for v in fr.values()])/1.3-1)*np.interp(q,[float(k) for k in fr],[v[1] for v in fr.values()])))
out('pick_rule',{'limit m/s by push/chain ratio':{str(q):round(ratio_limit(q),1) for q in (1.,1.05,1.1,1.15,1.2,1.25,1.3)},"capacity from package D's sliding factors, my wind formula, m/s":{str(q):round(cap(q),1) for q in (1.,1.05,1.1,1.15,1.2,1.25,1.299)},'measured as':'mean hitch-pin push over mean chain force (cutter pressure x motor constant) over 10 min of cutting above half load','error of the ratio (pins 2 %, pressure 1 %, motor efficiency 4 %, root sum square) %':round(100*math.sqrt(.02**2+.01**2+.04**2),1)},'pick wear and wind')
print('--- 5 landing test: load that can be put on the new foot, 25 deg, case 3'); rat=[]
for a in range(0,360,45):
    S_=Sim(Terr(slope(a)),walk(1.,8),WAVE,sway=SHL[0],press=False); td=lambda j,kk: ((kk-1-S_.sw[j])//8)*8+S_.sw[j]+1
    def gp(tt): q,psi,g=S_.at(tt); Rb=basis(g*math.tan(rd(20))/math.tan(rd(25)),psi); return (np.array([*(q+SHL[0]*g/np.linalg.norm(g)),0])+Rb@(CG-np.array([XR,0,0])))[:2]
    for kp in range(8,16):
        i=IDS.index(WAVE[kp%8][0]); Fz=np.array([S_.foot(j,kp+1 if j==i else td(j,kp)) for j in range(8)]); r=linprog(-np.eye(8)[i],A_eq=np.vstack([np.ones(8),Fz[:,:2].T]),b_eq=W*np.r_[1,gp(kp+1)],bounds=[(25,None)]*8); pk=0
        for kk in range(kp+1,kp+8):
            idd=[j for j in range(8) if IDS[j] not in WAVE[kk%8]]; Fk=np.array([S_.foot(j,td(j,kk)) for j in idd]); pk=max([pk]+[f.loads(Fk[:,:2],gp(kk+x),W)[idd.index(i)] for x in (0.,1.)])
        rat.append((-r.fun/pk,pk,-r.fun))
rat=np.array(rat); out('proof_load',{'highest static share in the coming stance kN':[round(float(rat[:,1].min())),round(float(rat[:,1].max()))],'load that can be applied kN':[round(float(rat[:,2].min())),round(float(rat[:,2].max()))],'ratio min / median':[round(float(rat[:,0].min()),2),round(float(np.median(rat[:,0])),2)],'share of landings that reach 1.1':round(float((rat[:,0]>=1.1).mean()),2)},'proof load, other feet kept above 25 kN')
print('--- 6 phase time against the landing test, package B gait of repair 2: phase = swing + transfer (0.53 s), stride = speed x (cycle - swing)'); TT=.53; READY=dict(level=.45,slope=.50)      # s after touch-down until the next leg may lift, ground giving 12 mm, corrected landing test (package B section 2, 200 l/min)
LN=json.load(open(HERE/'sf02b_normal_results.json')).get('landing_time_s',{}) if (HERE/'sf02b_normal_results.json').exists() else {}; d17=(LN['rubble, hip 170 l/min']['median']-LN['rubble, hip 200 l/min']['median']) if 'rubble, hip 170 l/min' in LN else .02
out('extra time at 170 l/min press-down, s',round(d17,2),'my landing model, rubble median, against 200 l/min')
SWG={}
for nm,S_,N,v,k_ in (('level pairs, stride 1.1, 0.25 m/s',1.1,4,.25,'level'),('25 deg up and down, stride 1.0, 0.10 m/s',1.,8,.10,'slope'),('25 deg sideways, stride 0.5, 0.045 m/s',.5,8,.045,'slope'),('25 deg sideways at 0.10 m/s',.5,8,.10,'slope')):
    sw=(S_/v-N*TT)/(N-1); need_=dict(level=.76,slope=.82)[k_] if 'sideways' not in nm else .5/.0459/7-8*TT/7      # shortest swing of package B: 0.76 level, 0.82 slope at the rated speeds; sideways from its 0.046 m/s limit
    out('phase, '+nm,{'cycle s':round(S_/v+sw,2),'time for the swing s':round(sw,2),'swing needed s':round(need_,2),'fits':bool(sw>=need_-.005),'ready to lift s, with 170 l/min':round(READY[k_]+d17,2),'transfer s':TT,'landing test fits':bool(READY[k_]+d17<=TT)},'')
print('--- 7 reaction: spool stuck open to tank on a stance leg. Force rate at 230 bar from package B (28 % of the load in 0.10 s at 180 mm bore, scaled to 190); flow through the open spool goes with the square root of pressure')
SB=(180/CYL['hip']['bore'])**2; k7=.28*230/100.*SB/math.sqrt(230.); bpk=W4B[0]; CH=dict(sensor=3,supervisor=15,output=1,pilot=15,seat=40); CH2=dict(sensor=3,controller=10,output=1,pilot=15,seat=40); aft=sum(CH.values())
# supervisor 15 ms: safe analogue filter 1, bus and logic cycles, output update: ASSUMED budget, to be proven. Pilot 10-15 ms from the RE 22058 excerpt; seat 40 ms package B limit, not measured
KB={124:((85,76,54),(100,72,46),(200,44,0)),197:((85,81,64),(100,78,57),(200,56,14))}      # package B section 4: load kept %, floor 14.8 MN/m and bare rock, worst reach
RT=[]
for N,p0,nm in ((Fm,pst,'mean load, nominal pose'),(124.,124*bpk,'light leg, worst reach'),(197.,197*bpk,'heavy leg, worst reach'),(None,230.,'230 bar, the earlier single case')):
    old=lambda d_: 2/k7*(math.sqrt(p0)-math.sqrt(p0-d_)); thr=max(4.,.04*p0); lin=lambda d_: d_/(.28*SB*p0/100.); t1,t0_=old(thr),old(10.); T1=t1+aft; r_=dict(case=nm,load_kN=None if N is None else round(N),bar=round(p0),trip_bar=round(thr,1),detect_ms=round(t1),fault_to_shut_ms=round(T1),same_valves_20pct_slower=round(T1+11),if_rate_is_proportional_to_pressure=round(lin(thr)+aft),old_fixed_10_bar_ms=round(t0_+aft),old_fixed_10_bar_proportional=round(lin(10.)+aft))
    if N in KB: xs,a_,b_=zip(*KB[N]); r_['load_kept_pct_floor_rock']=[round(float(np.interp(T1,xs,y))) for y in (a_,b_)]
    RT.append(r_); print('  ',r_)
R['reaction_by_load']=RT; out('reaction_chain_ms',{'after detection, supervisor':aft,'after detection, leg-pair controller (5 ms task)':sum(CH2.values()),**CH},'chain after detection'); out('react_guarantee_ms',{'guaranteed for every loaded leg':max(max(r_['fault_to_shut_ms'],r_['if_rate_is_proportional_to_pressure']) for r_ in RT),'rejected: CAN to one central controller':round(RT[3]['detect_ms']+3+10+10+20+12+55),'if the analogue modules update every 200 ms (old firmware)':round(max(r_['fault_to_shut_ms'] for r_ in RT)+200)},'fault to valves shut')
out('gait_stop_mm',{'body':round(.25*110),'swing foot':round(1.0*4/3/.858*1.5*110)},'travel in 0.11 s at 0.25 m/s, mm (then B: foot runs on 0.10 m)')
print('--- 8 feed-force limiter: delay budget. The force response itself is in feed_check.py, on package C model')
Tf=dict(sensor_and_filter=10,supervisor=15,output=1,seat_valve=15); T0=sum(Tf.values()); out('feed_delay_ms',{'oil supply shut, either channel (seat valves SV, 15 ms)':T0,'arm holding valves shut (pilot 15, seat 40)':T0+40,'arm main shut-off AV1/AV2 (39 ms, package B): stops the big spools only; NOT a channel of the feed limiter, it is already shut while cutting and the feed runs past it (D-27)':T0+24,'guaranteed, either channel alone':60,**Tf},'push over the trip force to feed stopped')
r5=5.05; lsb=120/4096; ov=[25,49,67]; out('speed_trip',{'encoder step deg (120 deg over 12 bit, ASSUMED)':round(lsb,3),'drum step at 5.05 m, mm':round(rd(lsb)*r5*1e3,1),'time to see it over 24 mm/s, three steps, ms':{f'{v} mm/s':round(3*rd(lsb)*r5*1e3/max(v-20,1)*1e3) for v in ov}},'feed-speed trip from joint angles: slow at small overspeeds')
print('--- 9 getting about: sideways against turning and walking ahead')
# cylinder flow at a reference speed (walking poses, all slope directions, hip pair / knee bore, l/min) against the agreed limits: 38 and 38 in, 66 out below 10 deg, 38 and 38 on slopes
LT=.95      # limiter tolerance -5 %
SP={'10 deg sideways, pairs, m/s':.10*LT*min(38/44,38/60),'10 deg turn, pairs, deg/s':6/(4*1.33)*LT*min(38/43,38/62),'10 deg ahead, pairs, m/s':.260,'25 deg sideways, m/s':.0459,'25 deg turn, deg/s':6/(8*(.82+TT)),'25 deg ahead, m/s':.109}; FIX=10.      # ahead and 25 deg sideways: package B's limits. Pairs sideways and turning: the knee takes in 60 and 62 l/min at 0.10 m/s and 1.13 deg/s, its limiter passes 38. FIX: s per manoeuvre for lean-in, square stance, mode change, ASSUMED. Half speed in the first and last cycle costs one more cycle
SP={k:float(math.floor(v*1e3)/1e3) for k,v in SP.items()}; out('speeds within the flow limits',SP,'R07 asks 0.25 m/s level and 0.10 on 25 deg')
cyc={'10':dict(s=.5/.75/SP['10 deg sideways, pairs, m/s'],t=6/SP['10 deg turn, pairs, deg/s'],a=1.1/.75/SP['10 deg ahead, pairs, m/s']),'25':dict(s=.5/.875/SP['25 deg sideways, m/s'],t=6/SP['25 deg turn, deg/s'],a=1/.875/SP['25 deg ahead, m/s'])}
def mv(g,D,back=True):
    v,w,u=(SP[k] for k in (('10 deg sideways, pairs, m/s','10 deg turn, pairs, deg/s','10 deg ahead, pairs, m/s') if g=='10' else ('25 deg sideways, m/s','25 deg turn, deg/s','25 deg ahead, m/s'))); c_=cyc[g]; return D/v+c_['s']+FIX,(2 if back else 1)*(90/w+c_['t']+FIX)+D/u+c_['a']+FIX
MV={}
for g in ('10','25'):
    for D in (2.2,10,20,50,100): a_,b_=mv(g,D); b1=mv(g,D,False)[1]; MV[f'{g} deg, {D} m']=dict(sideways_min=round(a_/60,1),turn_ahead_turn_back_min=round(b_/60,1),turn_ahead_min=round(b1/60,1)); print(f'  {g} deg, {D} m',MV[f'{g} deg, {D} m'])
    d_=np.arange(.5,200,.5); MV[f'{g} deg, turning wins beyond, m, with / without turning back']=[float(next(x for x in d_ if mv(g,x,q)[1]<mv(g,x)[0])) for q in (True,False)]; print('  break-even',g,MV[f'{g} deg, turning wins beyond, m, with / without turning back'])
R['moves']=MV
lam=1/(100*8760*1.); gc_=1/(10*8760); Tc=8.7/3600; out('both sets lose one leg load and the computer fails unseen, per h',{'independent':2*lam**2*Tc*gc_*Tc*8,'2 % common cause':.02*lam*8*gc_*Tc},'sensor MTTFd 100 years, computer 10 years, unseen 8.7 s (longest in sf02b.py sensors): ASSUMED rates')
print('--- 10 foot load from pressure, package B formula: p_net = hip bore - 0.266 x (hip rod 1 + corner); hip and knee torque give load N and outward push H')
KN=np.array([[.47,.50],[.20,-.89]]); KI=np.linalg.inv(KN); e_=np.array([2.5,2.5]); sg=np.sqrt((KI**2)@(e_**2)); out('foot load from pressure',{'bar per kN at 1.6 m reach, hip N H / knee N H':KN.tolist(),'1 sd of N with 2.5 bar on each pressure (sensor and seal friction, ASSUMED), kN':round(float(sg[0]),1),'hip pressure alone, error with 15 kN outward push, kN':round(.50*15/.47,1),'set B leaves out hip rod 1: error when it holds 27 bar and the corner 14, kN':round(.266*(27-14)/.47,1)},'so set B needs the knee pressures too')
print('--- 11 stop for crewed walking at 10 deg'); eg=2*math.sqrt(.20**2+(.25*math.sqrt(3)/math.sqrt(8)*1.)**2); out('crewed slope stop',{'error of measured ground slope, 2 sd, deg':round(eg,2),'warn at':8.,'stop at, measured':9.5,'true slope at the stop at most':round(9.5+eg,1)},'tilt 0.20 and joint angles 0.25 deg 1 sd, eight legs')
lv=1/(600*8760); sup=dict(both=2*lv*lv*(1/3600)*0+.02*lv); out('level pair LV1 + LV2',{'one stuck: other still shuts, found by its pressure switch at the next change':True,'both stuck by a shared cause, per h (2 %, 600 years ASSUMED)':sup['both'],'not seen by the switches (99 %)':sup['both']*.01},'')
li=1/(150*8760); nl=9*8+5*8; ex=dict(once_a_shift=5.,first_cycle_of_every_walk=.25); g_=1/(10*8760); out('one limiter stuck open',{'limiters':nl,**{k_+', chance times computer fault, per h':nl*li*t_*g_ for k_,t_ in ex.items()}},'150 years a limiter, computer 10 years, mean hours unseen 5 and 0.25: ASSUMED')
json.dump(R,open(HERE/'calc_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0,1),'s')
