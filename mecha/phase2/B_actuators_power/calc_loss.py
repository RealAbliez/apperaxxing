"""Package B, part 5: a leg lost suddenly and the port reliefs (review A, M2); cutter relief settings; valve movements and replacement. Needs gait.json. Writes loss.json. About 15 s."""
import json,math,time,itertools,numpy as np; from legflow import *
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); LD=json.load(open(HERE.parent/'loads/loads.json')); G=json.load(open(HERE/'gait.json'))
CD,RHO=.62,870.; qor=lambda d,dp:CD*math.pi/4*(d*1e-3)**2*math.sqrt(2*max(dp,0)*1e5/RHO)*6e4
mt,cg=f.masses(c,'walk'); m=mt/1e3; W=m*9.81; h=float(cg[2]); LEAN=math.radians(21); ID=[x['id'] for x in c['legs']]; FT=np.array([x['foot'] for x in c['legs']],float); N4=LD['foot']['W4_leg_lost_static_vertical']; PB=LD['joints']['pressure_bar_W4']; ND=485.
P_('1. A STANCE LEG IS LOST AT ONCE ON 25 DEG: DO THE RELIEFS OPEN?')
print(f"  model: rigid machine {m:.1f} t, centre of mass {h:.2f} m high, box inertia as review A, on locked legs that only push, 5 % damping, lean 21 deg; one leg lifted, then a second lost in no time. The worst neighbour is scaled so that it peaks at the lead's design load {ND:.0f} kN without a relief. Pressure at the worst reach: {PB['hip']} bar hip and {PB['knee']} knee at {N4} kN (loads.json), in proportion to load")
def setup(up,lose,az,KL):
    keep=[i for i,n in enumerate(ID) if n!=up]; X=FT[keep]-cg[:2]+.12*np.array([math.cos(az),math.sin(az)]); n=len(keep); R=np.c_[np.ones(n),X[:,1],-X[:,0]]; Mt_=W*h*math.sin(LEAN); L=np.array([W*math.cos(LEAN),Mt_*math.sin(az),-Mt_*math.cos(az)])     # load vector: weight and downhill tipping moment (az = downhill direction)
    a=np.ones(n,bool)
    for _ in range(9):
        q=np.linalg.lstsq((R*a[:,None]).T@R*KL,L,rcond=None)[0]; N=KL*(R@q); b=N>0
        if (b==a).all(): break
        a=b
    return keep,X,R,L,np.maximum(N,0),keep.index(ID.index(lose))
def run(cs,KL,k=0.,A_=0.,sf=1.,po=1e9,nv=1,pmn=0.,ov=1.,T=1.6,dt=1e-4):
    """returns peak load, final load, peak pressure, oil l, sink mm, extra tilt deg, time open s. k = bar per kN; A_ = bore area; nv = cylinders; the relief shuts at 95 % of its opening pressure [A]"""
    keep,X,R,L,N0,j=cs; n=len(keep); I=np.diag([m,m*(6.8**2+4)/12,m*(9.6**2+4)/12]); C=.05*2*np.sqrt(np.diag(I)*np.array([n*KL,KL*(X[:,1]**2).sum(),KL*(X[:,0]**2).sum()])); q=np.zeros(3); v=np.zeros(3); s=np.zeros(n); mk=np.ones(n); mk[j]=0; x0=N0/KL; pk=0; pp=0; vol=0; to=0; op=False; Ii=1/np.diag(I)
    for i in range(int(T/dt)):
        N=np.maximum(0,KL*(x0+R@q-s))*mk; a=int(N.argmax()); g_=W*h*math.cos(LEAN)*np.array([0,q[1],q[2]]); v+=dt*Ii*(L+g_-R.T@N-C*v); q+=dt*v; pk=max(pk,N[a]); p=k*sf*N[a]*ov
        if k:
            pp=max(pp,p); op=p>po or (op and p>.95*po)
            if op: Q=nv*qor(1.5,p-.95*po)/6e4; vol+=Q*dt; to+=dt; s[a]+=dt*Q*p*1e5/(N[a]*sf*ov*1e3)      # power balance: load x sink rate = pressure x flow
    return pk*sf,float(N.max())*sf,pp,vol*1e3,s.max()*1e3,math.degrees(math.hypot(q[1],q[2])),to
CS=[(run(setup(u,o,math.radians(z),14.8e3),14.8e3,T=.5,dt=5e-4)[0],u,o,z) for u,o in (('L1','L2'),('L2','L3'),('L3','L4'),('R1','R2'),('R2','R3'),('R3','R4')) for z in range(0,360,45)]; w=max(CS); u,o_,z=w[1:]
b=run(setup(u,o_,math.radians(z),14.8e3),14.8e3); sf=ND/b[0]; print(f"  worst case found: {u} lifted, {o_} lost, downhill towards {z} deg: own peak {b[0]:.0f} kN, settling at {b[1]:.0f}, peak/settled {b[0]/b[1]:.2f} (review A 1.21-1.27); scaled by {sf:.2f}: {ND:.0f} kN peak, {b[1]*sf:.0f} settled"); O['ratio']=round(b[0]/b[1],2)
O['loss']={}
for jn,Ab,nv in (('hip',A['hip'],2),('knee',A['knee'],1)):
    k=PB[jn]/N4; print(f"  {jn}: {ND:.0f} kN = {k*ND:.0f} bar at the worst reach, {k*b[1]*sf:.0f} after it settles")
    for nm,KL,po,ov in (('leg 14.8 MN/m, relief at its lowest 332 bar',14.8e3,332.,1.),('same, relief at its highest 350',14.8e3,350.,1.),('leg 10.7 MN/m, 332 bar',10.7e3,332.,1.),('14.8 MN/m, 332 bar, load 10 % higher',14.8e3,332.,1.1)):
        cs=setup(u,o_,math.radians(z),KL); e=run(cs,KL); r=run(cs,KL,k,Ab,sf*b[0]/e[0],po,nv,ov=ov); O['loss'][f'{jn}, {nm}']=[round(x,2) for x in r]
        pe=r[1]*k*ov; print(f"    {nm}: peaks at {r[2]:.0f} bar; relief open {r[6]*1e3:.0f} ms, {r[3]*1e3:.0f} ml pass, foot sinks {r[4]:.1f} mm, lean +{r[5]-e[5]*1.:.3f} deg more than the {e[5]:.2f} without it; settles at {pe:.0f} bar -> {'holds, shut' if pe<.95*po else 'settles above the 95 % closing pressure: may keep seeping' if pe<po else 'STAYS OPEN'}")
print(f"  each 1.5 mm orifice passes only {qor(1.5,20):.1f}-{qor(1.5,80):.1f} l/min at 20-80 bar excess, so the relief cannot clip the peak: the parts see the full peak pressure. Rated 350 bar: checks, prefill and relief valves. Their makers must accept the peak as a rare event")
print(f"  in the poses the gait uses at that moment review A finds 140-157 bar hip, 143-201 knee, 170-213 yaw at 367-460 kN: there no relief opens")
gp=G['poses']['25 deg, one more leg lost, static']; print(f"  LONGER RUN, 15 s, and the poses the gait really uses (worst of {gp['cases']}: hip {gp['hip']:.0f} bar, knee {gp['knee']:.0f} at up to {gp['N']:.0f} kN):"); cs=setup(u,o_,math.radians(z),14.8e3)
for nm,k_,A_,nv,sf_ in (('worst reach, hip, 332 bar valve, settled load 387 kN',PB['hip']/N4,A['hip'],2,sf),('worst reach, hip, 332 bar valve, load 4 % lower (lead: 373 kN settled)',PB['hip']/N4,A['hip'],2,sf*373/387),('worst gait pose, hip, 332 bar valve',gp['hip']/gp['N'],A['hip'],2,sf),('worst gait pose, hip, 332 bar valve, load 10 % higher',gp['hip']/gp['N'],A['hip'],2,1.1*sf),('worst gait pose, knee, 332 bar valve',gp['knee']/gp['N'],A['knee'],1,sf)):
    r=run(cs,14.8e3,k_,A_,sf_,332.,nv,T=15.,dt=2e-4); e=run(cs,14.8e3,T=3.,dt=2e-4); O['loss'][nm]=[round(x,2) for x in r]; print(f"    {nm}: peak {r[2]:.0f} bar, relief open {r[6]*1e3:.0f} ms, {r[3]*1e3:.0f} ml, sink {r[4]:.1f} mm, lean +{max(0,r[5]-e[5]):.2f} deg beyond the elastic {e[5]:.2f} -> {'the relief does not shut again: the leg keeps sinking and the machine leans over' if r[6]>5 else 'shuts, holds' if r[6]>0 else 'relief stays shut, holds'}")
print("  so the design case needs two rules: on slopes no foot may stand where the static hip pressure at 361 kN passes 280 bar (the gait stays below 261), and each relief must shut again at 95 % of its opening pressure or more, proved on the bench")
P_('1b. YAW: THE SAME EVENT SIDEWAYS'); r=K['yaw']['arm_m']; An,Bb=AN['yaw'],A['yaw']; ps=G['poses']['25 deg, one more leg lost, static']['yaw'] if 'poses' in G else 281; Ko=1.2e9; Va,Vb=An*.21+.0012,Bb*.21+.0008; kt=Ko*r*r*(An**2/Va+Bb**2/Vb); lv=Y0; Me=mt/6*lv**2      # Nm/rad; six legs share the machine sideways
def yaw(p1,rod_o,fac,T=1.5,dt=5e-5,bore_o=332.):
    """twist of one leg's yaw joint about its axis: load step to static p1 bar from p0, chosen so that the elastic peak is fac x p1; rod relief 250 l/min at 12 % over, bore relief behind 1.5 mm"""
    z=.05; os_=math.exp(-math.pi*z/math.sqrt(1-z*z)); p0=p1-(fac-1)*p1/os_; M1_=p1*1e5*(An+Bb)*r; pa=pb=p0; w_=x=0.; cd=2*z*math.sqrt(kt*Me); vol=pk=to=0
    for i in range(int(T/dt)):
        Qa=min(250,max(0,(pa-rod_o)/(rod_o*.12)*250))/6e4; Qb=qor(1.5,pb-bore_o)/6e4 if pb>bore_o else 0; pa+=(Ko*(An*r*w_-Qa)/Va)*dt/1e5; pb+=(Ko*(Bb*r*w_-Qb)/Vb)*dt/1e5; w_+=dt*(M1_-(max(pa,0)*An+max(pb,0)*Bb)*1e5*r-cd*w_)/Me; x+=w_*dt; vol+=(Qa+Qb)*dt; pk=max(pk,pa,pb); to+=dt*(Qa>0)
    return pk,vol*1e3,x*lv*1e3,pa,pb,to
O['yaw']={}
for nm,p1,ro,fa in (('281 bar static x 1.3, rod relief at its lowest 304',ps,304.,1.3),('same, rod relief at 320',ps,320.,1.3),('review A pose, 213 bar x 1.3',213.,304.,1.3)):
    e=yaw(p1,9e9,fa,bore_o=9e9); y=yaw(p1,ro,fa); O['yaw'][nm]=[round(v,2) for v in y]; print(f"  {nm}: elastic peak {e[0]:.0f} bar; with reliefs {y[0]:.0f} bar, rod relief open {y[5]*1e3:.0f} ms, {y[1]*1e3:.0f} ml pass, foot moves {y[2]-e[2]:.1f} mm further sideways; settles at {y[3]:.0f} bar rod, {y[4]:.0f} bore -> {'holds' if max(y[3],0)<ro and y[4]<332 else 'keeps creeping'}")
P_('2. CUTTER CIRCUIT: CHAIN FORCE AGAINST SETTING'); kF=80/380; dpc=27.; nd=246.+dpc; O['cutter']={}
print(f"  chain force = pressure x {kF:.4f} kN/bar (maker: 80 kN at 380 bar); no allowance for motor friction, so true stall force is lower. Full 150 kW at 65 rpm needs {nd:.0f} bar at the pump. Relief: bench-set +/-2 % [A] and +12 bar override at 405 l/min [A]; pump cut-off +/-2 %")
print('  relief set | opens | highest pressure | highest chain force | highest cut-off setting that keeps 5 bar below the relief | chain force with cut-off working | full 150 kW at 65 rpm?')
def cut(s,t=.02,ov=12.): lo=s*(1-t); hi=s*(1+t)+ov; co=(lo-5)/1.02; return lo,hi,hi*kF,co,co*1.02*kF,co*.98>=nd
for s in (290,300,310,320,330,345): x=cut(s); O['cutter'][s]=[round(v,1) for v in x[:5]]+[bool(x[5])]; print(f"  {s} | {x[0]:.0f}-{s*1.02:.0f} | {x[1]:.0f} bar | {x[2]:.1f} kN | {x[3]:.0f} bar | {x[4]:.1f} kN | {'yes' if x[5] else f'no: {min(1,(x[3]*.98-dpc)/246)*150:.0f} kW'}")
for F in (68,70,72,74): s=(F/kF-12)/1.02; x=cut(s); O['cutter'][f'{F} kN']=[round(s),round(x[3])]; print(f"  never above {F} kN: set both reliefs at {s:.0f} bar and the cut-off at {x[3]:.0f} -> {'full 150 kW at 65 rpm' if x[5] else f'{min(1,(x[3]*.98-dpc)/246)*150:.0f} kW at 65 rpm'}")
print('  smooth range: the cut-off is an electric pump setting with a mechanical limit; the reliefs are bench-set and sealed. Both reliefs (pump block and hitch) take the same value')
P_('3. HOLDING VALVE MOVEMENTS A YEAR AND REPLACEMENT'); st=LD['fatigue']['leg_steps_per_leg']; yr=2.5; n1=st/yr; O['mov']={}
for nm,x in (('now: one step, plus each stage vented every second step',1.5),('advised: each stage vented every fourth step',1.25)): q=n1*x; O['mov'][nm]=round(q); print(f"  {nm}: {n1/1e3:.0f} thousand steps x {x} = {q/1e3:.0f} thousand a year, {(1-q/5e5)*100:.0f} % below the 500 000 limit of the 600-year class; walking may rise {(5e5/q-1)*100:.0f} % before the class drops to 300 years (PL d)")
q=n1*1.25; print(f"  replacement does not change the class: that depends on movements a year, so a counter must hold every valve below 450 000 in any 12 months. Replace all holding, pilot and prefill valves at 800 000 movements or 5 years, whichever is first: {8e5/q:.1f} years, about {8e5/q*2000:.0f} h, at the advised rate, {8e5/(n1*1.5):.1f} years now. The life test (B-TS-02) must show 1 600 000 [A: factor 2]"); O['mov']['replace_at']=800000; O['mov']['years']=round(8e5/q,1)
print(f"  package E's count, 540 000 at 1 800 a walking hour, would be {540/1.5*1.25:.0f} thousand with the advised test")
json.dump(O,open(HERE/'loss.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
