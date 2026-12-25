"""Package B, part 5: a leg lost suddenly and the port reliefs (review A, M2); cutter relief settings; valve movements and replacement. Needs gait.json. Writes loss.json. About 15 s."""
import json,math,sys,time,itertools,numpy as np; from numba import njit; from legflow import *
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); LD=json.load(open(HERE.parent/'loads/loads.json')); G=json.load(open(HERE/'gait.json'))
CD,RHO=.62,870.; qor=lambda d,dp:CD*math.pi/4*(d*1e-3)**2*math.sqrt(2*max(dp,0)*1e5/RHO)*6e4
mt,cg=f.masses(c,'walk'); KF=float(sys.argv[1])/(mt/1e3) if len(sys.argv)>1 else 1.; mt*=KF;      # argument: machine mass in t for a separate check, prints section 1 only and writes nothing
m=mt/1e3; W=m*9.81; h=float(cg[2]); LEAN=math.radians(21); ID=[x['id'] for x in c['legs']]; FT=np.array([x['foot'] for x in c['legs']],float); N4=LD['foot']['W4_leg_lost_static_vertical']; PB=LD['joints']['pressure_bar_W4']; 
P_('1. A STANCE LEG IS LOST AT ONCE ON 25 DEG: DO THE RELIEFS OPEN, AND SHUT AGAIN?')
SETL,PEAK,SENS=356.*KF,463.*KF,485.*KF      # kN: lead's restated case (package E's highest settled load over every released manoeuvre at the trip, and 1.3 x that); 485 kN of the old 373 kN case kept as a sensitivity
RULE=280/387.; SHTRIP=.26; KW=PB['knee']/N4      # 280 bar rule as package E enforces it: bar per kN of foot load allowed at a foothold; uphill shift at its own trip; highest knee bar per kN (loads.json, worst reach)
print(f"  model: rigid machine {m:.1f} t, centre of mass {h:.2f} m high, box inertia as review A, on locked legs that only push, 5 % damping, lean 21 deg, uphill shift at its trip {SHTRIP} m; one leg lifted, then a second lost in no time")
print(f"  rule: a foothold is refused if 387 kN there would pass 280 bar = {RULE:.3f} bar per kN at the hip. The worst reach of loads.json has {PB['hip']/N4:.3f} and is barred on slopes. Knee, any reach: {KW:.3f}")
def setup(up,lose,az,KL):
    keep=[i for i,n in enumerate(ID) if n!=up]; X=FT[keep]-cg[:2]+np.array([-c['gait']['body_shift_xy_per_phase'][0][0],0])+SHTRIP*np.array([math.cos(az),math.sin(az)]); n=len(keep); R=np.c_[np.ones(n),X[:,1],-X[:,0]]; Mt_=W*h*math.sin(LEAN); L=np.array([W*math.cos(LEAN),Mt_*math.sin(az),-Mt_*math.cos(az)])     # load vector: weight and downhill tipping moment (az = downhill direction)
    a=np.ones(n,bool)
    for _ in range(9):
        q=np.linalg.lstsq((R*a[:,None]).T@R*KL,L,rcond=None)[0]; N=KL*(R@q); b=N>0
        if (b==a).all(): break
        a=b
    return keep,X,R,L,np.maximum(N,0),keep.index(ID.index(lose))
@njit(cache=False)
def core(R,L,N0,j,KL,k,A_,sf,po,nv,ov,rc,T,dt,I0,Cd,m,h,W,LN,VB):
    """leg loads on springs; the relief of the most loaded leg passes oil behind its 1.5 mm orifice, opens at po, shuts at rc x po"""
    n=len(N0); q=np.zeros(3); v=np.zeros(3); s=np.zeros(n); x0=N0/KL; pk=pp=vol=to=0.; op=np.zeros(n); Kq=.62*math.pi/4*(1.5e-3)**2*math.sqrt(2*1e5/870.)
    N=np.zeros(n)
    for i in range(int(T/dt)):
        for a in range(n): N[a]=max(0.,KL*(x0[a]+R[a,0]*q[0]+R[a,1]*q[1]+R[a,2]*q[2]-s[a])) if a!=j else 0.
        for d in range(3):
            g_=W*h*math.cos(LN)*q[d] if d else 0.; r=0.
            for a in range(n): r+=R[a,d]*N[a]
            v[d]+=dt/I0[d]*(L[d]+g_-r-Cd[d]*v[d])
        for d in range(3): q[d]+=dt*v[d]
        pk=max(pk,N.max())
        if k>0:
            for a in range(n):
                p=k*sf*N[a]*ov; pp=max(pp,p); op[a]=1. if p>po or (op[a]>0 and p>rc*po) else 0.
                if op[a]>0: Q=nv*Kq*math.sqrt(max(p-rc*po,0.)); vol+=Q*dt; to+=dt; s[a]+=dt*Q*p*1e5/(max(N[a],1.)*sf*ov*1e3)      # power balance: load x sink rate = pressure x flow
    return pk*sf,N.max()*sf,pp,vol*1e3,s.max()*1e3,math.degrees(math.hypot(q[1],q[2])),to
def run(cs,KL,k=0.,A_=0.,sf=1.,po=1e9,nv=1,ov=1.,rc=.95,T=1.6,dt=1e-4):
    """peak load, final load, peak pressure, oil l, sink mm, extra tilt deg, time open s"""
    keep,X,R,L,N0,j=cs; n=len(keep); I=np.array([m,m*(6.8**2+4)/12,m*(9.6**2+4)/12]); C=.05*2*np.sqrt(I*np.array([n*KL,KL*(X[:,1]**2).sum(),KL*(X[:,0]**2).sum()])); return core(R,L,N0,j,KL,k,A_,sf,po,float(nv),ov,rc,T,dt,I,C,m,h,W,LEAN,0.)
KL=14.8e3; AZ=range(0,360,15); CS=[(run(setup(u,o,math.radians(z),KL),KL,T=.8,dt=5e-4),u,o,z) for u in ID for o in ID if o!=u and o[0]==u[0] for z in AZ]; CS=[x for x in CS if x[0][5]<3]; w=max(CS,key=lambda x:x[0][0]); u,o_,z=w[1:]; b=run(setup(u,o_,math.radians(z),KL),KL,T=4.); sf=PEAK/b[0]
print(f"  {len(CS)} cases: every lifted leg, every lost leg on the same side, 24 downhill directions. Worst: {u} lifted, {o_} lost, downhill towards {z} deg: own peak {b[0]:.0f} kN, settling at {b[1]:.0f} (ratio {b[0]/b[1]:.2f}; the lead asks for 1.30). Own values, not scaled up, are below the design case; all runs are scaled by {sf:.3f} so that the worst peaks at {PEAK:.0f}"); O['own']=[round(b[0]),round(b[1]),round(b[0]/b[1],2)]; O['cases']=len(CS)
O['loss']={}
def show(nm,k,nv,sf_=1.,po=332.,rc=.95,ov=1.,KL_=KL,T=15.,every=1):
    """all 24 directions, worst pair in each; prints the worst outcome"""
    o=[]
    for z_ in AZ:
        x=max((x for x in CS if x[3]==z_),key=lambda x:x[0][0]); cs=setup(x[1],x[2],math.radians(z_),KL_); fk=1. if KL_==KL else run(setup(x[1],x[2],math.radians(z_),KL),KL,T=.8,dt=5e-4)[0]/run(cs,KL_,T=.8,dt=5e-4)[0]; r=run(cs,KL_,k,0.,sf*sf_*fk,po,nv,ov,rc,T=T,dt=2e-4); o.append((r[4],r,z_,r[1]*k*ov))
    y=max(o,key=lambda x:x[0]); pm=max(x[1][2] for x in o); st=max(x[3] for x in o); bad=sum(x[1][6]>T/3 for x in o); O['loss'][nm]=[round(float(v),2) for v in (pm,y[1][6],y[1][3],y[1][4],st)]+[bad]
    print(f"    {nm}: peak {pm:.0f} bar; relief open {y[1][6]*1e3:.0f} ms, {y[1][3]*1e3:.0f} ml; foot sinks {y[1][4]:.1f} mm (worst direction {y[2]} deg); settles at {st:.0f} bar, relief shuts at {rc*po:.0f} ({(rc*po/st-1)*100:+.0f} %) -> {'does not open' if y[1][6]==0 else 'HOLDS in all 24 directions' if not bad else f'STAYS OPEN in {bad} of 24 directions'}")
print(f"  DESIGN CASE {PEAK:.0f} kN peak, {SETL:.0f} settled, at the steepest pose the rule allows, relief at its lowest 332 bar, 15 s:")
print(f"    by hand: settled {SETL*RULE:.0f} bar hip, {SETL*KW:.0f} knee; a relief that opens at 332 must shut by itself above {SETL*RULE:.0f} bar = {SETL*RULE/332*100:.0f} % of its opening pressure (hip) or {SETL*KW/332*100:.0f} % (knee)"); O['reclose']=[round(SETL*RULE/332*100),round(SETL*KW/332*100)]
show('hip at the rule, design case',RULE,2); show('hip at the rule, relief shuts only at 88 %',RULE,2,rc=.88); show('hip at the rule, load 10 % higher',RULE,2,ov=1.1); show('knee, any reach, design case',KW,1); show('knee, any reach, relief shuts only at 88 %',KW,1,rc=.88)
print(f"  SENSITIVITY, {SENS:.0f} kN peak:"); show('hip at the rule, 485 kN',RULE,2,SENS/PEAK); show('knee, any reach, 485 kN',KW,1,SENS/PEAK); show('hip at the rule, 485 kN, leg 10.7 MN/m',RULE,2,SENS/PEAK,KL_=10.7e3)
print('  WITHOUT the rule, worst reach, for comparison:'); show('hip, worst reach, design case',PB['hip']/N4,2); show('hip, worst reach, 485 kN',PB['hip']/N4,2,SENS/PEAK)
gp=G['poses']['25 deg, one more leg lost, static']; print(f"  THE POSES THE STRAIGHT GAIT USES (hip {gp['hip']/gp['N']:.3f} bar per kN):"); show('hip, worst gait pose, design case',gp['hip']/gp['N'],2)
print(f"  each 1.5 mm orifice passes only {qor(1.5,20):.1f}-{qor(1.5,80):.1f} l/min at 20-80 bar excess, so a relief cannot clip a peak: the parts see it in full. Rated 350 bar: checks, prefill and relief valves")
if len(sys.argv)>1: sys.exit()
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
