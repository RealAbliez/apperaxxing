"""Package E: the command check ("gate") between the gait computer and the leg valves (SF02b, first layer). About 90 s. Writes gate_results.json
1 how much a correct walk differs from one rigid body motion as each safety set sees it, so how wide the band must be; 2 the same for wrong commands; 3 wrong but consistent body motion; 4 slow common sinking;
5 slope reading while the body sways; 6 frozen load signals against statics at every lift and landing; 7 height correction needed; 8 walking speed that leaves it free inside the flow limits; 9 how often a limit on the sideways part gathered over time would refuse a correct step. Sensor errors ASSUMED: joint angles 0.3 deg (1 sd) in the gait computer and in each set, foot loads 2.5 % and 2 kN (1 sd)."""
import json; from fault_model import *
O={}; rg=np.random.default_rng(3); BH,BV=.010,.015; TR=.005; N_=20000      # TR: most height correction a foot may get, m/s (was 10 mm/s; see need() and speeds())
def pv(n,x): O[n]=x; print(f'{n}: {x}',flush=True)
def seen(c,j,err):
    """leg geometry as a computer with angle errors err (rad: hip, knee, yaw) sees it"""
    R=c['_R']; b=(c['F'][j]-c['gc'])@R+CG; i=c['ids'][j]; d=b[:2]-np.r_[FT[i,0],np.sign(FT[i,1])*YAWY]; re=math.hypot(*d)-l['coxa_m']; de=ZF-b[2]; th,kn,_,_=torques(l,re,de,1.,0.); th=float(th)+err[0]; ti=th-(float(kn)+err[1]); A,B=l['femur_m'],l['tibia_m']; r=A*math.cos(th)+B*math.cos(ti); z=-(A*math.sin(th)+B*math.sin(ti))
    a=math.atan2(d[1],d[0])+err[2]; d2=(r+l['coxa_m'])*np.array([math.cos(a),math.sin(a)]); return leg_jac(r,z,d2)[0],np.array([d2[0]+FT[i,0],d2[1]+np.sign(FT[i,1])*YAWY,ZF-z])-CG
def fit(V,P):
    """one rigid body motion (six numbers) through the foot speeds; returns what is left at each foot, sideways and up-down"""
    n=len(P); A=np.zeros((3*n,6)); 
    for j in range(n): x,y,z=P[j]; A[3*j:3*j+3]=[[-1,0,0,0,-z,y],[0,-1,0,z,0,-x],[0,0,-1,-y,x,0]]
    s=np.linalg.lstsq(A,V.ravel(),rcond=None)[0]; r=(V.ravel()-A@s).reshape(n,3); return np.hypot(r[:,0],r[:,1]),abs(r[:,2]),s
def study(CS,kind):
    H=[];Z=[]; W1=[];Wm=[]; vx,vr,vl=speeds(kind)
    for _ in range(N_//2):
        c=CS[rg.integers(len(CS))]; n=c['n']; V=[];P=[];Lw=[];Jt=[]
        g=rg.normal(0,rd(.3),(n,3)); s=rg.normal(0,rd(.3),(n,3)); trim=rg.uniform(-TR,TR,n)
        kf=[j for j in range(n) if c['la'][j]==0]
        for j in kf:
            Jg,Pg=seen(c,j,g[j]); Js,Ps=seen(c,j,s[j]); v=c['_v']; want=-np.array([v[0]-v[2]*Pg[1],v[1]+v[2]*Pg[0],0.])+np.r_[rg.normal(0,.0015,2),-trim[j]]; u=np.linalg.solve(Jg,want); V.append(Js@u); P.append(Ps); Lw.append(u); Jt.append(Js)
        V=np.array(V); P=np.array(P); h,z,_=fit(V,P); H.append(h.max()); Z.append(z.max())
        m=len(kf); x=rg.choice([-1.,0.,1.],(m,3)); sh=rg.uniform(.1,1)
        if (x!=0).sum()>=2:
            U=np.array([[x[j,0]*vx[0],x[j,1]*(vx[1] if x[j,1]>0 else vr[1]),x[j,2]*vx[2]] for j in range(m)]); h2,z2,_=fit(np.array([Jt[j]@(np.where(x[j]!=0,U[j]*sh,Lw[j])) for j in range(m)]),P); W1.append(h2.max()<BH and z2.max()<BV)
    H,Z=np.array(H),np.array(Z); return dict(correct_walk_sideways_mm_s=[round(float(np.quantile(H,q))*1e3,1) for q in (.5,.99,1.)],correct_walk_up_down_mm_s=[round(float(np.quantile(Z,q))*1e3,1) for q in (.5,.99,1.)],refused_wrongly=round(float(((H>BH)|(Z>BV)).mean()),5),random_faults_let_through=round(float(np.mean(W1)),5))
def wrong_motion(CS,kind):
    """the gait computer sends one consistent but wrong body motion: it may leave the planned path by 0.06 m sideways, 20 mm in height and 1 deg in lean before the sets stop it, and coasts 75 ms more"""
    o=dict(standing=9.,lost=9.,foot_lost=0.); d=.06+dict(level=VL,slope=VS)[kind]*.075
    for c in CS:
        if c['la'].any(): continue
        h=c['gc'][2]-c['F'][:,2].mean(); n=c['n']; e=d+h*rd(1.)
        for a in range(0,360,30):
            g=c['gc']+np.array([e*math.cos(rd(a)),e*math.sin(rd(a)),0]); o['standing']=min(o['standing'],mrg(c['F'],g,ACC)-ERR)
            for j in range(n): m=mrg(np.delete(c['F'],j,0),g,ACC)-ERR; o['lost']=min(o['lost'],m)
    return {k:round(float(v),2) for k,v in o.items() if k!='foot_lost'}|dict(off_path_m=round(d,3))
def slow_sink(CS,kind):
    """every standing foot raised at the same speed, i.e. the body comes down evenly: height lost when the height limit (20 mm off the plan, from the leg angles) shuts the valves, 12 s watched"""
    o={}
    T_=np.zeros(9); T_[2]=T_[3]=1e6; T_[7]=T_[8]=1e6; H_=T_.copy(); H_[6]=.020
    for v in (.002,.005,.010,.015,.022):
        w=[];wo=[]
        for c in CS[::max(1,len(CS)//25)]:
            if c['la'].any(): continue
            n=c['n']; X=np.stack([np.r_[0,0,0,np.linalg.solve(c['J'][j],[0,0,v])] for j in range(n)]); md=np.full((n,3),3.); w.append(run(c,md,kind,X=X,trip=H_,T=12.,v0=False)[4]*1e3); wo.append(run(c,md,kind,X=X,trip=T_,T=5.,v0=False)[4]*1e3)
        o[f'{v*1e3:.0f} mm/s']=dict(with_height_limit_mm=round(max(w),1),without_after_5_s_mm=round(max(wo)))
    return o
def tilt():
    """slope reading while the body is pushed 0.05 g to and fro at 0.5 Hz, and while it starts and stops: gravity sensor alone, with 2 s filter, and with a rate gyro (10 s blend). Rate from the leg angles needs no gravity"""
    dt=.005; t=np.arange(0,120,dt); a=.05*np.sin(2*np.pi*.5*t); a[(t>60)&(t<61)]+=.26/9.81; a[(t>90)&(t<90.5)]-=.52/9.81; g=np.degrees(np.arctan(a)); f2=f10=0.; A=[];B=[]
    drift=.02      # deg/s left after zeroing, ASSUMED
    for x in g: f2+=(x-f2)*dt/2.; f10+=(x-f10)*dt/10.+drift*dt; A.append(f2); B.append(f10)
    def mean5(a_): g_=np.degrees(np.arctan(a_)); c_=np.cumsum(np.r_[0,g_]); w_=int(5/dt); return float(abs((c_[w_:]-c_[:-w_])/w_)[int(5/dt):].max())
    a0=a-.05*np.sin(2*np.pi*.5*t); M5=max(mean5(a0+.05*np.sin(2*np.pi*f_*t)) for f_ in (.3,.4,.5,.6,.8,1.))
    k=t>45; return dict(five_second_mean_deg=round(M5,2),gravity_only_deg=round(float(abs(g[k]).max()),2),two_second_filter_deg=round(float(abs(np.array(A))[k].max()),2),with_gyro_deg=round(float(abs(np.array(B))[k].max()),2),gravity_only_rate_deg_s=round(math.degrees(.05)*2*math.pi*.5,1))
def asked(n=400000):
    """in every transfer (eight feet down) the load sharing asks each foot for 10 kN more or less, in a pattern that leaves the body still. A reading that moves by less than 1.5 kN is suspect; two in a row stop the walk. Healthy reading: 10 kN, 1 sd 3 kN ASSUMED"""
    x=rg.normal(10,3,n); z=float((abs(x)<1.5).mean()); return dict(frozen_reading_found='at the second transfer at the latest: 100 % within two steps',healthy_reading_suspect=round(z,5),false_stop_per_hour_level=round(z*z*8*3600/1.29,3))
def frozen():
    """a foot load signal frozen at a random moment: share found at the first, second, ... lift or landing, when every load must change as statics says; limit 25 kN + 5 % off for one phase, or not zero in the air"""
    o={}
    for k,G_ in (('level pairs',[(Sim(Terr(slope(a,d_)) if d_ else Terr(),walk(G.STRL,4),PAIR),4) for a,d_ in ((0,0),(0,10),(90,10),(180,10))]),('25 deg',[(Sim(Terr(slope(a)),walk(1.,8),WAVE,sway=.2),8) for a in range(0,360,90)])):
        D=[]
        for S,N in G_:
            S.rec=[]; S.press=False; S.run(3*N,(0.,)); r=S.rec; E=[]
            for i,x in enumerate(r):
                L6=np.zeros(8); L6[x['ids']]=f.loads(x['F'][:,:2],x['gc'][:2],W); E.append(L6)
                if i+1<len(r): y=r[i+1]; up=[q for q in range(8) if q not in y['ids']]; F8=np.vstack([y['F']]+[x['F'][x['ids'].index(q)][None] for q in up if q in x['ids']]); id8=list(y['ids'])+[q for q in up if q in x['ids']]; L8=np.zeros(8); L8[id8]=f.loads(F8[:,:2],y['gc'][:2],W); E.append(L8)
            E=np.array(E)
            for i in range(2*N):
                for j in range(8):
                    m=[q for q in range(i+1,len(E)) if abs(E[q,j]-E[i,j])>(25+.05*E[i,j] if E[q,j]>0 else 10)]; D.append(m[0]-i if m else 99)
        D=np.array(D); o[k]={'within one step (one lift and one landing)':round(float((D<=2).mean()),2),'within two steps':round(float((D<=4).mean()),2),'longest, steps':int(np.ceil(D.max()/2))}
    return o
def drift(kind):
    """up-down speed of a foot that should stand still, caused by joint angle errors of 0.3 deg (1 sd) in the gait computer, walking ahead at full speed"""
    CS=[c for c in poses(kind) if 'ahead' in c['nm'] and not c['la'].any()]; Z=[]
    for _ in range(4000):
        c=CS[rg.integers(len(CS))]; v=c['_v']
        for j in range(c['n']): Jg,Pg=seen(c,j,rg.normal(0,rd(.3),3)); Js,_=seen(c,j,np.zeros(3)); u=np.linalg.solve(Jg,-np.array([v[0]-v[2]*Pg[1],v[1]+v[2]*Pg[0],0.])); Z.append((Js@u)[2])
    return np.array(Z)
def need(Z,cap,k,settle,n=20000,T=1.29,tau=.25):
    """load error of a foot at the end of a phase (kN, 99 %). Start: pressed down 10 % wrong (1 sd 12 kN) and, on loose ground, a foot that settles later, median 3 mm, in 1 landing of 20; correction = position error / tau, at most cap; load signal off by 2.5 % and 2 kN; k: stiffness of leg and ground, N/m"""
    e=rg.normal(0,12e3,n)/k; s=np.where(rg.random(n)<settle,.003*np.exp(rg.normal(0,math.log(2),n)),0.); d=rg.choice(Z,n); e=e+s; m=rg.normal(0,1,n)*(.025*230e3+2e3)/k; dt=.01
    for _ in range(int(T/dt)): e+=(d-np.clip((e+m)/tau,-cap,cap))*dt
    return round(float(np.quantile(abs(e),.99))*k/1e3)
def speeds_for(kind,d0,trim,hip=HIP,way='ahead'):
    """highest speed, m/s (turning: deg/s), at which every standing leg can still be raised or lowered at `trim` inside the flow limiters (-5 %), even body speed"""
    ko=KBO[kind]; k=np.array([LM/A_H,LM/A_K])*.95; lo=np.array([hip,ko])*k; hi=np.array([hip,min(38,19*A_K/AR_K)])*k; V0=dict(ahead=(VL,VS),sideways=(.06,.045),turning=(.66,.55))[way][kind=='slope']; b=9.
    for c in PC[kind]:
        if c['la'].any() or 'eight' in c['nm'] or not c['nm'].endswith(way) or c['nm'].split(' ')[0]!=d0: continue
        for j in range(c['n']):
            L=c['Li'][j]/V0; z=np.linalg.solve(c['J'][j],-c['U'])
            for g in (trim,-trim):
                for a in (0,1): b=min(b,(hi[a]-z[a]*g)/L[a] if L[a]>0 else (lo[a]+z[a]*g)/-L[a])
    return round(float(b),3)
def bias(CS,T,sg):
    """steady sideways part a correct walk shows when only the angle errors count (sg deg, 1 sd, in the gait computer and in the set); share of steps in which it would pass 3 mm while a foot lands (T s) or 5 mm between two landings (1.3 s)"""
    c0=[c for c in CS if not c['la'].any()]; r=np.random.default_rng(3); H=[]
    for _ in range(4000):
        c=c0[r.integers(len(c0))]; n=c['n']; g=r.normal(0,rd(sg),(n,3)); s=r.normal(0,rd(sg),(n,3)); V=[];P=[]; v=c['_v']
        for j in range(n): Jg,Pg=seen(c,j,g[j]); Js,Ps=seen(c,j,s[j]); V.append(Js@np.linalg.solve(Jg,-np.array([v[0]-v[2]*Pg[1],v[1]+v[2]*Pg[0],0.]))); P.append(Ps)
        H.append(fit(np.array(V),np.array(P))[0].max()*1e3)
    H=np.array(H); return dict(steady_part_mm_s=[round(float(np.quantile(H,q)),1) for q in (.5,.99,.999)],over_3_mm_while_landing=round(float((H*T>3).mean()),3),over_5_mm_between_landings=round(float((H*1.3>5).mean()),3))
if __name__=='__main__':
    t0=time.time()
    for k in ('level','slope'):
        CS=poses(k); pv(f'1 and 2 {k}',study(CS,k)); pv(f'3 wrong but consistent body motion, {k}',wrong_motion(CS,k)); pv(f'4 slow common sinking, {k}',slow_sink(CS,k))
    pv('5 slope reading',tilt()); pv('6 frozen load signal, statics only',frozen()); pv('6 frozen load signal, asked change',asked())
    for k,ks in (('level',(('rock or floor',23e6,0.),('rubble',11e6,.05))),('slope',(('rock',22e6,0.),('rubble',11e6,.05)))):
        Z=drift(k); pv(f'7 foot drift from angle errors, {k}, mm/s (50, 99, 99.9 %)',[round(float(np.quantile(abs(Z),q))*1e3,1) for q in (.5,.99,.999)])
        for g_,st,sh in ks: pv(f'7 load error left at the end of a phase, {k}, {g_}, kN (99 %), by correction limit in mm/s',{f'{c_:g}':need(Z,c_/1e3,st,sh) for c_ in (0,2,3,5,10,15)})
    PC={k:poses(k) for k in ('level','slope')}
    for nm,k,d0 in (('level','level','0'),('10 deg','level','10'),('25 deg','slope','25')): pv(f'8 highest speed ahead, {nm}, by height correction in mm/s',{str(t):speeds_for(k,d0,t/1e3) for t in (0,5,10,15)}|{'15 with the hip limiter at 38':speeds_for(k,d0,.015,38.)})
    for nm,k,d0 in (('10 deg','level','10'),('25 deg','slope','25')):
        for w_ in ('sideways','turning'): pv(f'8 highest speed {w_}, {nm}, by height correction in mm/s',{str(t):speeds_for(k,d0,t/1e3,way=w_) for t in (0,5)}|{f'{t} with the hip limiter at 38':speeds_for(k,d0,t/1e3,38.,w_) for t in (0,5)})
    for k,T in (('level',.53),('slope',.60)):
        for sg in (.3,.1): pv(f'9 false refusals of a limit on what is gathered over time, {k}, angle errors {sg} deg',bias(poses(k),T,sg))
    json.dump(O,open(HERE/'gate_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
