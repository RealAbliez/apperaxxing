"""Package B, part 3: load holding and limits. Relief window, reaction chain, PL e arithmetic (method of package E, calc_safety.py), prefill interlock and timing,
single-fault release check with the diagonal controller pairs, power loss in swing, fixed arm reliefs (geometry from package C, read only), drum speed. Needs gait.json. About 10 s."""
import json,math,sys,time,itertools,numpy as np; from legflow import *
t0=time.time(); G=json.load(open(HERE/'gait.json')); LD=json.load(open(HERE.parent/'loads/loads.json')); P_=lambda s:print('\n== '+s); O={}
CD,RHO=.62,870.; qor=lambda d,dp: CD*math.pi/4*(d*1e-3)**2*math.sqrt(2*max(dp,0)*1e5/RHO)*6e4     # orifice flow l/min, d mm, dp bar
P_('1. LEG PORT RELIEF WINDOW'); W4=LD['joints']['pressure_bar_W4']; W1=LD['joints']['pressure_bar_W1']; pr=350.; need=331.; lo,hi=332.,pr; sett=(lo+hi)/2
print(f"  must stay shut at: W4 hip {W4['hip']}, W1 knee {W1['knee']}, W1 yaw {LD['joints']['yaw_pressure_bar_W1']}, package D lean trip 326 (22 deg, load not shared) and {need:.0f} (sensor 0.8 deg wrong) bar. Must open by {pr:.0f} bar, the rating of the holding, prefill and relief parts")
for s,t in ((350,.05),(333,.05),(sett,(hi-lo)/2/sett),(sett,.05)):
    a,b=s*(1-t),s*(1+t); print(f"  set {s:.0f} bar +/-{t*100:.1f} %: opens {a:.0f}-{b:.0f} bar; above W4 by {(a/W4['hip']-1)*100:.0f} %, above {need:.0f} by {(a/need-1)*100:+.1f} %; {'inside' if b<=pr+.5 else 'ABOVE'} the {pr:.0f} bar rating -> {'pass' if a>=need and b<=pr+.5 else 'FAIL'}")
print(f"  chosen: {sett:.0f} bar, opening {lo:.0f}-{hi:.0f} bar proved for every cartridge on a test bench, sealed, and re-checked in the machine with the leg pressure sensors. The data sheet prints no tolerance"); O['rv5']=[sett,lo,hi]
print(f"  tolerance stack, bar, ASSUMED: bench gauge 0.5 % {.005*sett:.1f}, adjusting resolution 3, oil 20-75 C 3, back pressure 2: sum {.005*sett+8:.1f}, root sum square {math.sqrt((.005*sett)**2+9+9+4):.1f}, allowed {hi-sett:.0f}")
print(f"  1.5 mm orifice in front: {qor(1.5,350):.0f} l/min at 350 bar, below the 20 l/min limit of size 4")
P_('2. REACTION CHAIN (package E)'); ch_=dict(detect_10_bar_mismatch=16,sensor=3,controller=10,output=1,pilot_valve_off=15,holding_valve_seat=40); print('  ms:',ch_,'=',sum(ch_.values())); print('  pilot off 10-15 ms on DC without rectifier: maker (RE 22058). Holding valve seat 40 ms: ASSUMED, no maker gives it')
P_('3. SF02 LOAD HOLDING, PERFORMANCE LEVEL BY THE METHOD OF PACKAGE E'); H=8760.
pfh=lambda m1,m2,dc,beta=.02,T1=20*H,T2=1.:(1-beta)**2/(m1*H)/(m2*H)*((1-dc)*T1+dc*T2)+beta*(1/m1/H+1/m2/H)/2
print(f"  check on package E: its two channels, coverage 0.932, controller 2e-7 -> {pfh(1/(1/200+6/150),1/(1/100+1/50+5/150),.932)+2e-7:.1e} per hour (E gives 7.5e-7)")
def sf02(y=150,n=6,dc=.99,ctrl=1e-8,k=1.,beta=.02,out=200,press=981,relay=100,two=True):
    a=k/(1/press+1/out+(1+n)/y); b=k/(1/relay+(1+n)/y) if two else k/(1/relay+1/50+5/150); q=pfh(a,b,dc,beta)+ctrl; pl='e' if min(a,b)>=30 and dc>=.99 and q<1e-7 else 'd'; return a,b,q,pl
steps=LD['fatigue']['leg_steps_per_leg']; yrs=5000/2000.; nop=steps*1.5/yrs; print(f"  loaded ports per stage: hip bore 2, knee rod 2 in parallel, yaw 2 = 6 valves. Movements: one per step plus a vent test every second step (stage A one step, stage B the next) = {steps*1.5/1e6:.2f} million in 5 000 h, {nop/1e3:.0f} thousand a year at 2 000 h a year [A-B7]: maker's class 250 000 to 500 000 a year = 600 y (RE 08012); 300 y above 500 000, 150 y above a million"); O['sf02']={}
for nm,kw in (('valves 150 y, relay',dict()),('valves 300 y, relay',dict(y=300)),('600 y, relay',dict(y=600)),('CHOSEN: 600 y, second channel from a certified output (200 y)',dict(y=600,relay=200)),('chosen, every MTTFd 20 % lower',dict(y=600,relay=200,k=.8)),('chosen, machine used over 2 470 h a year (300 y)',dict(y=300,relay=200)),('chosen, coverage 95 %',dict(y=600,relay=200,dc=.95)),('chosen, common cause 5 %',dict(y=600,relay=200,beta=.05)),('chosen valves, controller PL d as now (2e-7)',dict(y=600,relay=200,ctrl=2e-7))):
    a,b,q,pl=sf02(**kw); O['sf02'][nm]=[round(a),round(b),float(f'{q:.1e}'),pl]; print(f"  {nm}: channels {a:.0f} / {b:.0f} y, {q:.1e} per hour -> PL {pl} by numbers")
P_('4. PREFILL VALVE: HYDRAULIC INTERLOCK AND TIME (RE 20478)'); 
ZS={'NG40':(13.52,3.14,29,162,None),'NG50':(21.24,4.71,49,261,4.2),'NG63':(32.67,7.07,63,348,7.8)}; O['pf']={}
for n,(A1,A3,F1,F2,V) in ZS.items():
    p=[16+((ps-16)*A3*10-F1-F2)/A1/10 for ps in (120,135,142)]; O['pf'][n]=[round(x) for x in p]; print(f"  {n}: with 120 / 135 / 142 bar pilot it can open only below {p[0]:.0f} / {p[1]:.0f} / {p[2]:.0f} bar in the bore"+(f"; 0.8 mm nozzle at 121 bar passes {qor(.8,121):.1f} l/min, opening {V/1e3/qor(.8,121)*60:.2f} s" if V else ''))
print('  the 14-16 bar pilot of the first issue would not have opened any of them: the valve needs about 1/4.5 of bore pressure')
print('  pilot rail 135 bar +/-5 % for release and swing pilots (X port limit 150)'); O['swing_start']={}
for n,u,p0,k in (('level',.13,45.,'level'),('25 deg up',.21,57.,'up'),('25 deg down',.22,58.,'down')):
    po=O['pf']['NG50'][1]; t=max(.04,u*(p0-po)/(p0-30))+4.2e-3/qor(.8,121)*60; T=.27+t; mx=G['tt_max'][k]; O['swing_start'][n]=[round(T,2),mx]; print(f"  {n}: seat test 0.27 s, then the bore falls from {p0:.0f} to {po} bar and the prefill valves open: ready after {T:.2f} s; budget 0.44, longest that still meets the speed {mx} s -> {'pass' if T<=mx else 'FAIL'}")
P_('5. CAN ONE FAULT RELEASE A LOADED LEG?'); DIAG={'A':('L1','R4'),'B':('L4','R1'),'C':('L2','R3'),'D':('L3','R2')}; CORN={'A':('L1','L2'),'B':('L3','L4'),'C':('R1','R2'),'D':('R3','R4')}; legs=[x for p in DIAG.values() for x in p]
near=lambda a,b:(a[0]==b[0] and abs(int(a[1])-int(b[1]))==1)
def released(F,pof):
    """legs whose loaded port opens. two holding stages in series and a shut spool; prefill valve needs WE1, WE2 and a bore below 36 bar, so a loaded leg has a third barrier that is not counted here"""
    o=[]
    for x in legs:
        p=pof[x]; h2=lambda *n:any(k in F for k in n)
        stA=h2(f'controller {p} commands all on',f'SE2 {x} stuck',f'drain of pair {p} blocked',f'HV-A {x} stuck open')
        stB=h2('gait computer commands all on',f'SE1 {x} stuck','drain of the B lines blocked',f'HV-B {x} stuck open','main relay welded')
        sp=h2('gait computer commands all on',f'spool {x} stuck open')
        w=h2(f'controller {p} commands all on',f'WE2 {x} stuck',f'drain of pair {p} blocked') and h2('gait computer commands all on',f'WE1 {x} stuck','drain of the B lines blocked')
        if (stA and stB and sp) or w or f'PF {x} stuck open' in F: o.append(x)
    return o
FL=['gait computer commands all on','main relay welded','drain of the B lines blocked']+[f'controller {p} commands all on' for p in DIAG]+[f'drain of pair {p} blocked' for p in DIAG]+[f'{c_} {x}{s}' for x in legs for c_,s in (('SE1',' stuck'),('SE2',' stuck'),('WE1',' stuck'),('WE2',' stuck'),('HV-A',' stuck open'),('HV-B',' stuck open'),('spool',' stuck open'),('PF',' stuck open'))]
for nm,PR_ in (('diagonal pairs (chosen)',DIAG),('one controller and drain per corner (as before)',CORN)):
    pof={x:k for k,p in PR_.items() for x in p}; one={F:released({F},pof) for F in FL}; nb=lambda r:any(near(a,b) for a,b in itertools.combinations(r,2)); bad=[F for F,r in one.items() if nb(r)]; two=[(a,b,released({a,b},pof)) for a,b in itertools.combinations(FL,2)]; seat=[x for x in two if nb(x[2]) and x[0][:2]==x[1][:2]=='PF']; tb=[x for x in two if nb(x[2]) and x not in seat]
    print(f"  {nm}: {len(FL)} single faults, {sum(bool(r) for r in one.values())} release a leg (each a broken prefill seat, one leg only), {len(bad)} release two neighbours. {len(two)} fault pairs: {len(tb)} release neighbours through controls or pilots, {len(seat)} through two broken seats; legs released together: {sorted({' '.join(sorted(r)) for a,b,r in two if len(r)>1 and 'PF' not in a+b})}")
    if PR_ is DIAG: O['faults']=[len(FL),len(bad),len(two),len(tb)]
P_('6. POWER LOST AT FULL SWING SPEED'); I=G['Iy']; r=K['yaw']['arm_m']; w0=G['vpk']['yaw']/r; a1,b1=AN['yaw'],A['yaw']; Ko=1.2e9; Va,Vb=a1*.21+.0012,b1*.21+.0008
def stop(qn,pf_t,rod_open=320.,slope=.12):
    """rod side of one cylinder and bore of the other trapped; relief on the rod passes qn l/min fully open, straight-line above its opening pressure"""
    w,x=w0,0.; pa,pb=125.,14.; pk=0; dt=2e-5; t=0.
    while w>0 and t<1:
        sh=t>.055; ob=t>pf_t; Q=max(0,min(qn,(pa-rod_open)/(rod_open*slope)*qn))/6e4; Qb=max(0,min(20,(pb-341)/10*20))/6e4
        pa+=(Ko*(a1*r*w-Q)/Va*dt/1e5) if sh else 0; pb+=(Ko*(b1*r*w-Qb)/Vb*dt/1e5) if ob else 0; w-=((pa-0)*a1+(pb-14)*b1)*1e5*r/I*dt; x+=w*dt; pk=max(pk,pa,pb); t+=dt
    return pk,x*(l['nominal_reach_m']+l['coxa_m']),t
for nm,q,tp in (('size-4 relief behind the orifice on the yaw rods',5.,.15),('size-20 relief set 320 bar, 250 l/min, on the yaw rods',250.,.15),('same, prefill valves shut in 0.10 s',250.,.10),('same, prefill valves never shut',250.,9.)):
    p,x,t=stop(q,tp); print(f"  {nm}: peak {p:.0f} bar, foot runs on {x*1e3:.0f} mm, stopped in {t:.2f} s"); O.setdefault('runon',{})[nm]=[round(p),round(x*1e3)]
O['yaw_stuck']=[round(G['poses'][k]['yaw']*(a1+b1)/b1) for k in ('25 deg, static','25 deg, 1.3 factor')]; print(f"  yaw rod relief 320 bar +/-5 % = 304-336, above W1 283. If it sticks open on a stance leg, the other yaw cylinder's bore holds alone: {O['yaw_stuck'][0]} bar static, {O['yaw_stuck'][1]} bar with the 1.3 factor (above its relief, so the leg would yield sideways, not drop)")
P_('7. FIXED RELIEFS ON THE ARM CYLINDERS (CR-D6)'); sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as AR
AD=json.load(open(HERE.parent/'C_mining_tool/arm_data.json')); mw=dict(AD['mass_kg']['parts']); mw['stick']+=mw.pop('guards'); J3=(('lift',AR.LIFT,'S'),('stick',AR.STICK,'E'),('tilt',AR.TILT,'W'))
NM=list(AR.CP)+[f'r{r_} z{z}' for r_ in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]; QQ=[AR.pose(*v)[0] for v in AR.CP.values()]+[AR.pose(round(max(r_,4.62) if z>5.5 else r_,2),z)[0] for r_ in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]
TH=np.radians(np.arange(0,360,2)); DG=np.arange(0,360,2); DL=(1.,1/1.15); CAPF=216.; M1=AR.FM['M1']; Pn=AR.P['cutting_model']
def data(q,dl):
    P=AR.pts(q); o=[]
    for j,gm,J in J3: rr=P['D']-P[J]; o.append((AR.arms(q)[j][1],AR.dead(q,J,mw)*dl,rr[0]*np.sin(TH)-rr[1]*np.cos(TH),AR.cap(gm,True,1),AR.cap(gm,False,1),float(np.hypot(*rr))))
    return o
DD={dl:[data(q,dl) for q in QQ] for dl in DL}
def force(d,S):      # largest static push in each direction with every cylinder at its limit pressure
    F=np.full(len(TH),1e9)
    for (ar,dq,m,cp,cl,_),(sp,sl) in zip(d,S):
        a,b=ar*cp*sp,-ar*cl*sl; h_,l_=max(a,b)+dq,min(a,b)+dq; F=np.minimum(F,np.where(m>1e-9,h_/np.maximum(m,1e-9),np.where(m<-1e-9,l_/np.minimum(m,-1e-9),1e9)))
    return np.maximum(F,0)
need_,capb={},{}
for i,(j,gm,J) in enumerate(J3):
    for k,pu in enumerate((True,False)):
        n_=[];u_=[]
        for dl in DL:
            for d in DD[dl]: ar,dq,m,cp,cl,lev=d[i]; c1=(cp if pu else -cl); s=np.sign(ar*c1); n_.append((M1*lev-s*dq)/abs(c1*ar)); u_.append((CAPF*lev-s*dq)/abs(c1*ar))
        need_[j,k]=(sorted(n_)[-1],sorted(n_)); capb[j,k]=min(u_)
SETP={('lift',0):184,('lift',1):156,('stick',0):66,('stick',1):202,('tilt',0):80,('tilt',1):177}; tol,rise=.05,4.
print('  port: bar needed for M1 (91.7 kN across the lever, worst pose) | bar that gives 216 kN across the lever | setting, lowest and highest (+/-5 %, +4 bar at 130 l/min)')
for (j,k),s in SETP.items(): a,b=s*(1-tol),s*(1+tol)+rise; n_=need_[j,k]; print(f"    {j} {'push' if k==0 else 'pull'}: {n_[0]:.0f} | {capb[j,k]:.0f} | {s} ({a:.0f}-{b:.0f}) {'cap met' if b<=capb[j,k] else 'CAP MISSED'}; M1 {'met at every pose' if a>=n_[0] else 'met at %d of %d poses and weights'%(sum(x<=a for x in n_[1]),len(n_[1]))}")
S_=lambda f_:[(f_(SETP[j,0]),f_(SETP[j,1])) for j,_,_ in J3]; hiS,loS=S_(lambda s:s*(1+tol)+rise),S_(lambda s:s*(1-tol)); O['arm']={f'{a} {"push" if b==0 else "pull"}':v for (a,b),v in SETP.items()}
def summ(S): F=[(force(d,S),n) for dl in DL for d,n in zip(DD[dl],NM)]; mx=max(F,key=lambda x:x[0].max()); return mx[0].max(),mx[1],DG[mx[0].argmax()],np.mean([(f_>CAPF).mean() for f_,_ in F]),min(f_.min() for f_,_ in F)
for nm,S in (('no fixed relief, 320 bar',[(320,320)]*3),('fixed reliefs at their highest',hiS),('fixed reliefs at their lowest',loS)): m_=summ(S); print(f"  {nm}: largest static push in ANY direction {m_[0]:.0f} kN ({m_[1]}, {m_[2]} deg from horizontal); above 216 kN in {m_[3]*100:.0f} % of poses and directions; least push {m_[4]:.0f} kN"); O[nm]=[round(float(m_[0])),round(m_[3]*100),round(float(m_[4]))]
PR=[max(max(((SETP[j,k]*(1+tol)+rise)*abs(d[i][0]*(d[i][3] if k==0 else d[i][4]))+(np.sign(d[i][0]*(1 if k==0 else -1)))*d[i][1])/d[i][5] for d in DD[dl]) for dl in DL) for i,(j,_,_) in enumerate(J3) for k in (0,1)]; print(f"  each cylinder alone, push square to its lever: {max(PR):.0f} kN at most (this is the 216 kN of packages C and D)"); O['arm_square']=round(max(PR))
rng=np.random.default_rng(1); sc=lambda x:(lambda F:F[1]-10*max(0,F[0]-CAPF))((lambda q:(q[0],q[4]))(summ([(x[0],x[1]),(x[2],x[3]),(x[4],x[5])]))); x=np.array([110,40,60,130,40,90.]); s=sc(x); st=20.
for k in range(1500):
    y=np.clip(x+rng.normal(0,st,6)*(rng.random(6)<.5),0,320); sy=sc(y); x,s=(y,sy) if sy>s else (x,s); st*=.9975
m_=summ([(x[0],x[1]),(x[2],x[3]),(x[4],x[5])]); Fr=AR.FM['M1']/1.25; print(f"  best fixed settings that keep EVERY direction at or below 216 kN: {np.round(x)} bar, largest {m_[0]:.0f}, but only {m_[4]:.0f} kN left in the weakest direction; cutting at rated force needs {Fr:.0f} kN. No set of fixed reliefs does both"); O['arm_all_dir']=[round(float(m_[0])),round(float(m_[4])),round(Fr)]
P_('8. DRUM SPEED 45-65 rpm (CR-D6)'); T380,Pr=34000.,150e3; Vg=2*math.pi*T380/380e5*1e3; Tr=Pr/(65*math.pi/30); qmax=260*1.7*.95; print(f"  oil per drum turn from the maker's 34 000 Nm at 380 bar: {Vg:.2f} l at 100 % efficiency, {Vg/.95:.2f} l at 95 % [A-B9]; the maker lists 65 rpm at 350 l/min on one page and 60 rpm at 290-330 on another. P2 gives {qmax:.0f} l/min at full stroke")
O['drum']={}
for n in (65,60,55,50,45):
    q=n*Vg/.95/.95; om=n*math.pi/30; dph=20*(q/350)**2; dpm=min(380.,330-dph); Tm=T380*dpm/380; pr_=Tr*380/T380+dph; O['drum'][n]=[round(q),round(Tr*om/1e3),round(min(Tm*om,150e3)/1e3)]; print(f"  {n} rpm ({n/60:.2f} Hz): {q:.0f} l/min = {q/qmax*100:.0f} % of P2 stroke; rated torque {Tr/1e3:.1f} kNm needs {pr_:.0f} bar at the pump and gives {Tr*om/1e3:.0f} kW; at the 330 bar cut-off {Tm/1e3:.1f} kNm, {min(Tm*om,150e3)/1e3:.0f} kW")
print('  harmonics 2 and 3 at 45-65 rpm lie at 1.5-2.2 and 2.3-3.3 Hz: speed choice moves them inside the 1.4-3.5 Hz band, it cannot take them all out')
json.dump(O,open(HERE/'hold.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
