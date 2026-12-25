"""Package B, part 3: load holding and limits. Relief window, reaction chain, PL e arithmetic (method of package E, calc_safety.py), prefill interlock and timing,
single-fault release check with the diagonal controller pairs, power loss in swing, fixed arm reliefs (geometry from package C, read only), drum speed. Needs gait.json and leg.json (calc_gait.py, calc_leg.py). About 10 s."""
import json,math,sys,time,itertools,numpy as np; from legflow import *
t0=time.time(); G=json.load(open(HERE/'gait.json')); LD=loads90(); P_=lambda s:print('\n== '+s); O={}
CD,RHO=.62,870.; qor=lambda d,dp: CD*math.pi/4*(d*1e-3)**2*math.sqrt(2*max(dp,0)*1e5/RHO)*6e4     # orifice flow l/min, d mm, dp bar
P_('1. LEG PORT RELIEF WINDOW'); W4=LD['joints']['pressure_bar_W4']; W1=LD['joints']['pressure_bar_W1']; LG=json.load(open(HERE/'leg.json')); PR=LG['press']['25 deg, lean 21 deg, shift at its trips | lost | 90 t']; W0_=round(W4['hip']+LG['rod2_bar'],1); W4=dict(hip=float(PR[3]),knee=float(PR[4])); pr=350.; need=W4['hip']*331/326; lo,hi=332.,pr; sett=(lo+hi)/2
print(f"  must stay shut at, 90 t: lost leg settled at {W4F:.0f} kN in every released pose with a side push of 0.38 any way: hip {W4['hip']} (with {LG['rod2_bar']} bar for the oil in rod 2), knee {W4['knee']}; W1 knee {W1['knee']}, W1 yaw {LD['joints']['yaw_pressure_bar_W1']} bar. {W4F:.0f} kN at the worst reach of loads.json would give {W0_} bar at the hip: package E's foothold rule must bar it. Taken at the 21 deg lean trip; a lean sensor 0.8 deg wrong gives about {need:.0f} (package D's ratio 331/326). Must open by {pr:.0f} bar, the rating of the holding, prefill and relief parts")
for s,t in ((350,.05),(333,.05),(sett,(hi-lo)/2/sett),(sett,.05)):
    a,b=s*(1-t),s*(1+t); print(f"  set {s:.0f} bar +/-{t*100:.1f} %: opens {a:.0f}-{b:.0f} bar; above W4 by {(a/W4['hip']-1)*100:.1f} %, against {need:.0f} {(a/need-1)*100:+.1f} %; {'inside' if b<=pr+.5 else 'ABOVE'} the {pr:.0f} bar rating -> {'pass' if a>=need and b<=pr+.5 else 'FAIL'}")
print(f"  chosen: {sett:.0f} bar, opening {lo:.0f}-{hi:.0f} bar proved for every cartridge on a test bench, sealed, and re-checked in the machine with the leg pressure sensors. The data sheet prints no tolerance"); O['rv5']=[sett,lo,hi,W4['hip'],round(need,1)]; print(f"  if W4 is 2 % higher than calculated ({1.02*W4['hip']:.0f} bar) the lowest cartridge opens: the hip then sinks through the 1.5 mm orifice, {qor(1.5,20)/6e4/(2*A['hip'])*1e3*60:.0f} mm of cylinder a minute at 20 bar excess")
print(f"  tolerance stack, bar, ASSUMED: bench gauge 0.5 % {.005*sett:.1f}, adjusting resolution 3, oil 20-75 C 3, back pressure 2: sum {.005*sett+8:.1f}, root sum square {math.sqrt((.005*sett)**2+9+9+4):.1f}, allowed {hi-sett:.0f}")
print(f"  1.5 mm orifice in front: {qor(1.5,350):.0f} l/min at 350 bar, below the 20 l/min limit of size 4")
P_('2. REACTION CHAINS'); tail_=dict(output=1,pilot_valve_off=15,holding_valve_seat=40); c1=dict(detect_10_bar_change=16,sensor=3,controller=10,**tail_); c2=dict(movement_gathers_6_mm=74,angle_signal=10,package_E_after_detection=74); mx_=16+3+10+56
print('  pressure channel, stopped leg, ms:',c1,'=',sum(c1.values()),"(package E: up to 112 for the lightest legs)"); print('  motion channel, moving leg, ms:',c2,'=',sum(c2.values())); print('  pilot off 10-15 ms on DC without rectifier: maker (RE 22058). Holding valve seat 40 ms: ASSUMED, no maker gives it')
Qpv=25.; NC=12; v40=Qpv/60*40; TT={}
print(f"  CLOSING TIME OF THE HOLDING CHECKS. Danfoss, Sun and Rexroth print none. One pilot valve empties the pilot pistons of {NC} checks (one stage of one leg). At its rated {Qpv:.0f} l/min (24 bar from A to T, read from the maker's curve) {v40:.1f} cm3 leave in 40 ms: {v40/NC:.1f} cm3 a check")
for nm,vol_ in (('all checks with 2.5 cm3, Rexroth SV size 10 (RE 21468)',NC*2.5),('8 large checks with 10.8 cm3, Rexroth SV size 20, and 4 with 2.5',8*10.8+4*2.5)):
    t_=vol_/(Qpv/60); TT[nm]=[round(vol_,1),round(t_),round(t_+35)]; print(f"    {nm}: {vol_:.0f} cm3, {t_:.0f} ms to empty; with bus and task 15, output 2, pilot 15 and seat {t_:.0f} = {t_+32:.0f} ms in all (package E: 75 late in a landing, 105 elsewhere, 130 fails)")
print('    these are other valves, not ours: they only show the size of the question. Danfoss must give the pilot oil per stroke. If it is over 1.4 cm3 a check, each stage needs a larger pilot seat valve or one for each joint: about 16 valves, 2 kg and GBP 500 each [A]. So the 74 ms trip is NOT PROVEN with any make'); O['close']=dict(cm3_per_check_for_40ms=round(v40/NC,2),others={k:[v[0],v[1],v[1]+32] for k,v in TT.items()}); O['chain']=[sum(c1.values()),sum(c2.values())]
P_('3. SF02 LOAD HOLDING, PERFORMANCE LEVEL BY THE METHOD OF PACKAGE E'); H=8760.
pfh=lambda m1,m2,dc,beta=.02,T1=20*H,T2=1.:(1-beta)**2/(m1*H)/(m2*H)*((1-dc)*T1+dc*T2)+beta*(1/m1/H+1/m2/H)/2
print(f"  check on package E: its two channels, coverage 0.932, controller 2e-7 -> {pfh(1/(1/200+6/150),1/(1/100+1/50+5/150),.932)+2e-7:.1e} per hour (E gives 7.5e-7)")
def sf02(y=150,n=8,dc=.99,ctrl=1e-8,k=1.,beta=.02,out=200,press=981,relay=100,two=True):
    a=k/(1/press+1/out+(1+n)/y); b=k/(1/relay+(1+n)/y) if two else k/(1/relay+1/50+5/150); q=pfh(a,b,dc,beta)+ctrl; pl='e' if min(a,b)>=30 and dc>=.99 and q<1e-7 else 'd'; return a,b,q,pl
steps=LD['fatigue']['leg_steps_per_leg']; yrs=5000/2000.; nop=steps*1.5/yrs; print(f"  loaded ports per stage: stage A hip bore 2, knee rod 3, yaw bore 1, yaw rod 2 = 8 valves; stage B hip bore 2, knee rod 1 + 2, yaw bore 1, yaw rod 2 = 8. Movements: one per step plus a vent test every second step (stage A one step, stage B the next) = {steps*1.5/1e6:.2f} million in 5 000 h, {nop/1e3:.0f} thousand a year at 2 000 h a year [A-B7]: maker's class 250 000 to 500 000 a year = 600 y (RE 08012); 300 y above 500 000, 150 y above a million"); O['sf02']={}
for nm,kw in (('valves 150 y, relay',dict()),('valves 300 y, relay',dict(y=300)),('600 y, relay',dict(y=600)),('CHOSEN: 600 y, second channel from a certified output (200 y)',dict(y=600,relay=200)),('chosen, every MTTFd 20 % lower',dict(y=600,relay=200,k=.8)),('chosen, machine used over 2 470 h a year (300 y)',dict(y=300,relay=200)),('chosen, coverage 95 %',dict(y=600,relay=200,dc=.95)),('chosen, common cause 5 %',dict(y=600,relay=200,beta=.05)),('chosen valves, controller PL d as now (2e-7)',dict(y=600,relay=200,ctrl=2e-7))):
    a,b,q,pl=sf02(**kw); O['sf02'][nm]=[round(a),round(b),float(f'{q:.1e}'),pl]; print(f"  {nm}: channels {a:.0f} / {b:.0f} y, {q:.1e} per hour -> PL {pl} by numbers")
q8=8*O['sf02']['CHOSEN: 600 y, second channel from a certified output (200 y)'][2]; O['sf02_all']=float(f'{q8:.1e}'); print(f"  EIGHT LEGS (review C, M8): 8 x one leg = {q8:.1e} per hour, inside the PL d band (1e-7 to 1e-6). PL e by numbers is a figure for ONE leg; whether the function is counted per leg or per machine is for the assessor")
print('  YAW PORTS (sideways hold): two holding stages in series, PL d by the ruling of package D (D-20); no added signals')
yo=G['poses']['25 deg, one more leg lost, static']['yaw']; O['yaw_left']=round((304/yo-1)*100); print(f"    if one stance leg holds nothing sideways on 25 deg, the others go to {yo:.0f} bar static; their yaw rod reliefs open at 304 or more ({(304/yo-1)*100:.0f} % left)")
P_('4. PREFILL VALVE: HYDRAULIC INTERLOCK AND TIME (RE 20478)'); NOZ=1.2      # pilot nozzle of the prefill valves, mm; the maker's is 0.8, TO VERIFY with Rexroth
 
ZS={'NG32':(8.04,2.01,22,109,1.3),'NG40':(13.52,3.14,29,162,2.2),'NG50':(21.24,4.71,49,261,4.2),'NG63':(32.67,7.07,63,348,7.8)}; O['pf']={}
for n,(A1,A3,F1,F2,V) in ZS.items():
    p=[16+((ps-16)*A3*10-F1-F2)/A1/10 for ps in (120,135,142)]; O['pf'][n]=[round(x) for x in p]; print(f"  {n}: with 120 / 135 / 142 bar pilot it can open only below {p[0]:.0f} / {p[1]:.0f} / {p[2]:.0f} bar in the bore"+(f"; 0.8 mm nozzle at 121 bar passes {qor(.8,121):.1f} l/min, opening {V/1e3/qor(.8,121)*60:.2f} s" if V else ''))
print('  the 14-16 bar pilot of the first issue would not have opened any of them: the valve needs about 1/4.5 of bore pressure')
print('  pilot rail 135 bar +/-5 % for release and swing pilots (X port limit 150)'); O['swing_start']={}
for n,k,key in (('level','level','level 0.25 m/s'),('25 deg up','up','25 deg up 0.10 m/s'),('25 deg down','down','25 deg down 0.10 m/s')):
    u,p0=G['unload'][key]
    po=O['pf']['NG40'][1]; t=max(.04,u*(p0-po)/(p0-30))+2*2.2e-3/qor(NOZ,121)*60; sq=LG['land_time']['12'][0 if k=='level' else 1]-.07; T=sq+max(t,.07); mx=G['tt_max'][k]; bud=G['cases'][key]['tt']; O['swing_start'][n]=[round(T,3),bud,mx]; print(f"  {n}: seat test to the end of the hold {sq:.2f} s on ground that gives 12 mm; during the 0.07 s watch the next leg starts to unload: its bore falls from {p0:.0f} to {po} bar and the prefill valves open: ready after {T:.2f} s; the gait allows {bud} s; longest that still meets the speed {mx:.2f} s -> {'pass' if T<=bud+.004 else 'FAIL'}")
P_('5. CAN ONE FAULT RELEASE A LOADED LEG?'); DIAG={'A':('L1','R4'),'B':('L4','R1'),'C':('L2','R3'),'D':('L3','R2')}; legs=[x for p in DIAG.values() for x in p]; pof={x:k for k,p in DIAG.items() for x in p}
near=lambda a,b:(a[0]==b[0] and abs(int(a[1])-int(b[1]))==1); nb=lambda r:any(near(a,b) for a,b in itertools.combinations(r,2))
def released(F,moving=False):
    """legs whose loaded port opens. Port: two holding stages in series and a shut spool. Prefill valve: WE1 and WE2 both open; the bore above 41 bar then still holds it shut, a further barrier that is not counted here.
    moving: a leg pushing the body along has both stages open by command, so only its spools and flow limiters hold it, until a trip shuts the stages.
    Coils: SE2, WE2 pair controller; SE1, WE1 gait computer; WE1 and WE2 supplies from two separate supervisors; stage A and stage B drains separate for every leg (CR-E8)"""
    o=[]; h=lambda n:n in F
    for x in legs:
        p=pof[x]; ga='gait computer commands all on'; stA=h(f'controller {p} commands all on') or h(f'SE2 {x} stuck') or h(f'drain A {x} blocked') or h(f'HV-A {x} stuck open') or moving; stB=h(ga) or h(f'SE1 {x} stuck') or h(f'drain B {x} blocked') or h(f'HV-B {x} stuck open') or moving; sp=h(ga) or h(f'spool {x} stuck open')
        w1=(h(ga) and h('supervisor 1 supply on')) or h(f'WE1 {x} stuck') or h(f'drain B {x} blocked'); w2=(h(f'controller {p} commands all on') and h('supervisor 2 supply on')) or h(f'WE2 {x} stuck') or h(f'drain A {x} blocked')
        if (stA and stB and sp) or (w1 and w2) or h(f'PF {x} stuck open'): o.append(x)
    return o
FL=['gait computer commands all on','supervisor 1 supply on','supervisor 2 supply on']+[f'controller {p} commands all on' for p in DIAG]+[f'{c_} {x}{s_}' for x in legs for c_,s_ in (('SE1',' stuck'),('SE2',' stuck'),('WE1',' stuck'),('WE2',' stuck'),('drain A',' blocked'),('drain B',' blocked'),('HV-A',' stuck open'),('HV-B',' stuck open'),('spool',' stuck open'),('PF',' stuck open'))]
one=[released({F}) for F in FL]; two=[(a,b,released({a,b})) for a,b in itertools.combinations(FL,2)]; ctl=[x for x in two if 'PF' not in x[0]+x[1]]; ns=[x for x in two if nb(x[2])]; tb=[x for x in ns if 'PF' not in x[0]+x[1]]
print(f"  {len(FL)} single faults: {sum(map(bool,one))} release a leg (each a broken prefill seat, one leg only), {sum(nb(r) for r in one)} release two neighbours. {len(two)} fault pairs: {len(tb)} release neighbours through controls, pilots or drains, {len(ns)-len(tb)} through two broken seats; {sum(bool(x[2]) for x in ctl)} release a leg without a broken seat, together at most: {sorted({' '.join(sorted(x[2])) for x in ctl if len(x[2])>1})}"); O['faults']=[len(FL),sum(nb(r) for r in one),len(two),len(tb),len(ns)-len(tb)]
mo=[(F,released({F},True)) for F in FL]; bg=[x for x in mo if nb(x[1])]; O['moving']=[len(bg),sum(bool(x[1]) for x in mo)]
print(f"  MOVING STANCE LEG (review C, M3): both stages are open by command. {len(bg)} single fault lowers neighbours: {bg[0][0]} ({len(bg[0][1])} legs). {sum(bool(x[1]) for x in mo)-len(bg)} others lower one leg. The holding valves are no second barrier here: flow limiters hold the sink rate and both safety sets shut the stages on package E's trip. So: no single fault releases neighbours of a STOPPED or LOCKED leg; for a moving leg the claim is a sink of {LG['sink']['mm']:.0f} mm or less before it is held")
P_('5b. YAW HOLD OF ALL FOUR LEGS OF ONE SIDE (D-20)'); SIDE={'left':[f'L{i}' for i in range(1,5)],'right':[f'R{i}' for i in range(1,5)]}
SH=['gait computer commands all on','supervisor 1 supply on','supervisor 2 supply on','common pilot supply of SE1 and WE1 at full pressure']+[f'controller {p_} commands all on' for p_ in DIAG]+[f'pilot supply {p_} at full pressure' for p_ in DIAG]
def free(F):      # yaw ports of a leg open: both stages open, or both WE pilots open; the shut spool behind them is a third barrier and is not counted. A pilot supply at full pressure opens nothing while the pilot valves are shut, so it adds no release
    o=[]
    for x in legs: g_='gait computer commands all on' in F; k_=f'controller {pof[x]} commands all on' in F; o+=[x] if (g_ and k_) or (g_ and k_ and 'supervisor 1 supply on' in F and 'supervisor 2 supply on' in F) else []
    return o
mn=next(n for n in range(1,len(SH)+1) if any(set(v)<=set(free(set(F))) for F in itertools.combinations(SH,n) for v in SIDE.values())); w2=max((free(set(F)) for F in itertools.combinations(SH,2)),key=len); O['side']=[len(SH),mn,len(w2)]
print(f"  {len(SH)} parts shared by more than one leg were failed in every combination: one fault frees no leg, two free at most {len(w2)} ({' and '.join(w2)}, one on each side), and it takes {mn} (the gait computer and all four pair controllers) to free one whole side")
print('  this too is true only with the legs locked. In a moving stance all yaw stages are open by command: one gait computer fault frees both sides until the motion trip (yaw angle against the pair controller\'s own reference) shuts stage A')
SL=LG['slip']['new']; print(f"    25 deg, all yaw spools open: {SL[0]:.0f} mm of slip before the valves shut, {SL[1]:.0f} mm with the swing on the oil (calc_leg.py section 5)")
print('  why: each diagonal pair has one leg on each side; SE1 (stage B) shares one oil supply but SE2 (stage A) does not; pilot block, valve bank and both drains belong to one leg. All yaw holding valves shut by spring when the pilot is vented')
print(f"  common tank: drains enter the tank separately above the oil, no filter or valve in them. A back pressure of p bar opens a check only if it passes about a third of the load pressure [A: pilot ratio 3:1], {164/3:.0f} bar at the static 164 bar; the tank breather holds well below 1 bar. Dirty oil still reaches every leg and is not excluded")
P_('6. POWER LOST AT FULL SWING SPEED, YAW ROD RELIEF RV8'); I=G['Iy']; r=K['yaw']['arm_m']; w0=G['vpk']['yaw']/r; a1,b1=AN['yaw'],A['yaw']; Ko=1.2e9; Va,Vb=a1*.21+.0012,b1*.21+.0008
def stop(qn,pf_t,rod_open=320.,slope=.12,shut=.055,k=1.):
    """rod side of one cylinder and bore of the other trapped; relief on the rod passes qn l/min at `slope` over its opening pressure [A: curve not read], straight line; shut: s until the spools are shut; k: swing speed factor. Returns peak bar, foot run-on m, s, highest relief flow l/min"""
    w,x=w0*k,0.; pa,pb=125.,14.; pk=qm=0; dt=2e-5; t=0.
    while w>0 and t<1:
        sh=t>shut; ob=t>pf_t; Q=max(0,(pa-rod_open)/(rod_open*slope)*qn)/6e4; qm=max(qm,Q*6e4); Qb=max(0,min(20,(pb-341)/10*20))/6e4
        pa+=(Ko*(a1*r*w-Q)/Va*dt/1e5) if sh else 0; pb+=(Ko*(b1*r*w-Qb)/Vb*dt/1e5) if ob else 0; w-=((pa-0)*a1+(pb-14)*b1)*1e5*r/I*dt; x+=w*dt; pk=max(pk,pa,pb); t+=dt
    return pk,x*(l['nominal_reach_m']+l['coxa_m']),t,qm
for nm,q,tp in (('size-4 relief behind the orifice on the yaw rods',5.,.15),('size-20 relief set 320 bar, 250 l/min, on the yaw rods',250.,.15),('same, prefill valves shut in 0.10 s',250.,.10),('same, prefill valves never shut',250.,9.)):
    p,x,t,qm=stop(q,tp); print(f"  {nm}: peak {p:.0f} bar, relief flow {qm:.0f} l/min, foot runs on {x*1e3:.0f} mm, stopped in {t:.2f} s"); O.setdefault('runon',{})[nm]=[round(p),round(x*1e3)]
print(f"  RV8 SIZE: the rod of one yaw cylinder pushes out {a1*r*w0*6e4:.0f} l/min at full swing speed (235 with the bores of 80 t), more than the 250 l/min of one DBDS 20. Its relief never sees that: oil in the shut line gives way and the leg slows first. Highest flow and pressure over the setting band 304-336 bar and curves of 3 to 12 % rise at 250 l/min:"); O['rv8']={}
for nm,k_,sh_ in (('spools shut in 55 ms',1.,.055),('10 % faster swing',1.1,.055),('spools shut at once, upper bound',1.,0.)): R_=[stop(250.,9.,ro,sl,sh_,k_) for ro in (304.,320.,336.) for sl in (.03,.12)]; O['rv8'][nm]=[round(max(x[3] for x in R_)),round(max(x[0] for x in R_))]; print(f"    {nm}: {O['rv8'][nm][0]} l/min of 250, {O['rv8'][nm][1]} bar of 400 (rating of DBDS 20)")
print('    so ONE DBDS 20 a rod stays; a second one or a larger size is not needed. DBDS 30 passes 330 l/min but only up to 315 bar. Curve TO VERIFY with the maker')
O['yaw_stuck']=[round(G['poses'][k]['yaw']*(a1+b1)/b1) for k in ('25 deg, static','25 deg, 1.3 factor')]; print(f"  yaw rod relief 320 bar +/-5 % = 304-336, above W1 {LD['joints']['yaw_pressure_bar_W1']}. If it sticks open on a stance leg, the other yaw cylinder's bore holds alone: {O['yaw_stuck'][0]} bar static, {O['yaw_stuck'][1]} bar with the 1.3 factor (above its relief, so the leg would yield sideways, not drop)")
P_('7. ARM RELIEFS, SETTINGS OF PACKAGE C'); sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as AR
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
KEY=(('lift',0),('stick',0),('tilt',0),('lift',1),('stick',1),('tilt',1)); CUT=(130,58,130,122,99,75); PF=dict(zip(KEY,CUT))      # fixed settings, decided by the lead; no lifting mode
S_=lambda f_,X=PF:[(f_(X[j,0]),f_(X[j,1])) for j,_,_ in J3]; rk=(DG<=90)|(DG>=225)
def summ(S): F=[(force(d,S),n) for dl in DL for d,n in zip(DD[dl],NM)]; mr=max(F,key=lambda x:x[0][rk].max()); mb=max(F,key=lambda x:x[0][~rk].max()); return float(mr[0][rk].max()),float(mb[0][~rk].max()),mr[1]
# tilt pull 75 bar from CR-C16; package C's arm.py still says 51
assert tuple(AR.RELIEF_BAR)[:5]==CUT[:5] and AR.RELIEF_BAR[5] in (51,75),"package C uses other settings"; print(f"  settings push lift/stick/tilt {[PF[j,0] for j,_,_ in J3]}, pull {[PF[j,1] for j,_,_ in J3]} bar. Largest static push into rock / pulling back, kN:"); O['arm']={}
for nm,S in (('+5 %',S_(lambda s:1.05*s)),('+5 % and +4 bar flow rise at 130 l/min',S_(lambda s:1.05*s+4)),('no relief, 320 bar supply',[(320,320)]*3)): m_=summ(S); O['arm'][nm]=[round(m_[0]),round(m_[1])]; print(f"    {nm}: {m_[0]:.0f} / {m_[1]:.0f} ({m_[2]})")
print('  pressure that only holds the arm up, worst pose, and share of the lowest opening (setting -5 %), dead load with 15 % growth, x 1.5 as package C uses for lifting:'); O['arm_lift']={}
for i,(j,gm,J) in enumerate(J3):
    for k in (0,1):
        h_=max(-d[i][1]/(d[i][0]*(d[i][3] if k==0 else -d[i][4])) for d in DD[1.]); lo_=.95*PF[j,k]
        if h_>1: O['arm_lift'][f'{j} {"push" if k==0 else "pull"}']=[round(h_),round(lo_),round(lo_/h_,2)]; print(f"    {j} {'push' if k==0 else 'pull'}: holds at {h_:.0f} bar, x 1.5 {1.5*h_:.0f}; relief opens at {lo_:.0f} or more -> {'lifts with 1.5' if lo_>1.5*h_ else f'lifts slowly, factor {lo_/h_:.2f}' if lo_>h_ else 'CANNOT LIFT'}")
print(f"  DOES THE ARM HOLD M1 ({M1:.0f} kN at the drum, mean {M1/1.25:.0f})? Least force held, reliefs 5 % low, work strips (r 4.75 and 5.05 m), dead load with and without growth:"); O['holds_M1']={}
def least(d0,d1,sel,fac=.95): ii=(DG>=d0)&(DG<=d1); return min(float(force(d,S_(lambda s:fac*s))[ii].min()) for dl in DL for d,n in zip(DD[dl],NM) if sel(n))
wk=lambda n:n[0]=='r' and n[1]!='e' and 4.7<float(n.split()[0][1:])<5.2
for nm,d0,d1,sel in (('cutting down, drum pushes down and back',210,255,lambda n:wk(n) and not n.endswith('z6.0')),('straight down',267,273,wk),('crest sump, down and into the face',300,330,lambda n:wk(n) and n.endswith('z6.0')),('straight into the face',0,3,wk),('up',30,90,wk)):
    v=least(d0,d1,sel); O['holds_M1'][nm]=round(v); print(f"    {nm}: {v:.0f} kN -> {'holds M1' if v>=M1 else 'holds the mean, gives way on peaks' if v>=M1/1.25 else 'DOES NOT HOLD'}")
v=least(210,255,lambda n:n[0]=='r' and n[1]!='e' and not n.endswith('z6.0')); O['holds_M1']['edge']=round(v); print(f"    cutting down at the edges of reach, r 4.4 and 5.32 m: {v:.0f} kN")
td=[]
for j_,gm_,J_ in J3:
    i=[x[0] for x in J3].index(j_); rA=1-(gm_['rod']/gm_['bore'])**2
    for k in (0,1):
        n_=0; w_=1e9
        for d in DD[1.]: h_=-d[i][1]/(d[i][0]*(d[i][3] if k==0 else -d[i][4])); bp=(.95*PF[j_,k]-h_)*(1/rA if k==0 else rA) if h_>0 else 1e9; w_=min(w_,bp)
        if w_<60: td.append((j_,('push','pull')[k],round(w_,1)))
O['arm_back']=td; print('  WHILE MOVING the return oil pushes back. Return pressure that stalls the arm, cutter up, relief 5 % low:',', '.join(f'{a_} {b_} {c_} bar' for a_,b_,c_ in td),'. With the tilt pull relief at 51 bar (before CR-C16) the tilt stalled at 8.5 bar; the return line of S7 must stay below the lower figure')
P_('7b. SECOND ARM SHUT-OFF, LIMITER CHANNEL B (CR-E12), AND ARM CONTROL VALVE')      # Rexroth LC cartridges, RE 21004: pilot volume 2.8 cm3 size 16, 7.4 size 25; pilot M-3SEW 6, 25 l/min, off 10-15 ms
tc=(2.8+7.4)/(25/60)       # ms: cm3 / (cm3 per ms)
print('  AV1 and AV2 shut off the arm valve S7 only. While cutting they are shut already and the feed runs past them: they are NOT a channel of the cutting feed. That is the job of SV1/SV2 and SV3/SV4, see calc_feed.py')
dv=.5e3*(320-100)/(1+.6**2)*1e5/1.2e9; ov=dv/(134/5.5); te=ov/20*1e3; O['e12']=dict(close_ms=round(15+tc),creep_mm=round(ov,2),total_ms=round(46+tc+te)); print(f"  pilot off 15 ms + 10.2 cm3 of pilot oil at 25 l/min {tc:.0f} ms = {15+tc:.0f} ms (package E allows 55). Oil trapped between shut-offs and spools, 0.5 l each side [A], lets the tool creep {ov:.2f} mm = {te:.0f} ms at 20 mm/s. Whole chain with E's sensor 10, controller 20, output 1: {46+tc+te:.0f} ms of 100 guaranteed")
print("  pressure drop from the maker's curves (size 16, form D, A to B; size 25, form D, B to A): supply about 7 bar at 400 l/min, under 1 at 130; return about 8 bar at 640 l/min, about 1 at 210")
lf=2*math.pi/4*2.0**2*10.56; print(f"  arm control valve, CMA200 with 8 sections: lift, stick, tilt, brace lift, brace stick, blade, brace swing, slew. Raising the arm in 20 s fills {lf:.0f} l in the two lift cylinders = {lf*3:.0f} l/min on the lift spool, {16*(lf*3/200)**2:.0f} bar loss; slew at 10 deg/s 166 l/min")
P_('8. DRUM SPEED 45-65 rpm (CR-D6)'); T380,Pr=34000.,150e3; Vg=2*math.pi*T380/380e5*1e3; Tr=Pr/(65*math.pi/30); qmax=280*G['rpm']*.95; CO=306.; print(f"  oil per drum turn from the maker's 34 000 Nm at 380 bar: {Vg:.2f} l at 100 % efficiency, {Vg/.95:.2f} l at 95 % [A-B9]; the maker lists 65 rpm at 350 l/min on one page and 60 rpm at 290-330 on another. P2 gives {qmax:.0f} l/min at full stroke")
O['drum']={}
for n in (65,60,55,50,45):
    q=n*Vg/.95/.95; om=n*math.pi/30; dph=20*(q/350)**2; dpm=min(380.,CO-dph); Tm=T380*dpm/380; pr_=Tr*380/T380+dph; O['drum'][n]=[round(q),round(Tr*om/1e3),round(min(Tm*om,150e3)/1e3)]; print(f"  {n} rpm ({n/60:.2f} Hz): {q:.0f} l/min = {q/qmax*100:.0f} % of P2 stroke; rated torque {Tr/1e3:.1f} kNm needs {pr_:.0f} bar at the pump and gives {Tr*om/1e3:.0f} kW; at the {CO:.0f} bar cut-off {Tm/1e3:.1f} kNm, {min(Tm*om,150e3)/1e3:.0f} kW")
print('  harmonics 2 and 3 at 45-65 rpm lie at 1.5-2.2 and 2.3-3.3 Hz: speed choice moves them inside the 1.4-3.5 Hz band, it cannot take them all out')
json.dump(O,open(HERE/'hold.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
