"""Package E: ISO 13849-1 evaluation, network load, controller load, 24 V, staffing, mass and cost. Writes signal_list.csv and bom.yaml. A few seconds.
PL from the simplified table (Category, DCavg, MTTFd) and PFHd by a two-channel formula. Method, bands, common-cause points, hydraulic MTTFd classes and coverage values read in
IFA Report 2/2017e (S-E9, EN ISO 13849-1:2015); the formula is checked below against eleven worked examples of that report. The 2023 edition of the standard was not read."""
import csv,json,math,pathlib,yaml; HERE=pathlib.Path(__file__).resolve().parent; H=8760.; R={}
# ---- 1 ISO 13849-1
D=dict(press=(981,'P92S current output, MTTFd 981 y (S-E4)'),enc=(100,'WV58MR channel, ASSUMED'),imu=(200,'IMS365R, MTTF 203 y (S-E6)'),pilot=(150,'hydraulic valve, 150 y at a million or more operations a year (S-E9)'),hv=(150,'as pilot'),spool=(150,'as pilot'),cma=(50,'valve electronics, ASSUMED'),out=(200,'controller output stage, ASSUMED'),gait=(20,'gait computer, not certified, ASSUMED'),relay=(100,'ASSUMED'),sw=(100,'positive-break switch at low use, ASSUMED'),ecu=(30,'engine ECU, ASSUMED'),prox=(100,'ASSUMED'),radio=(100,'SIL 3 claimed (S-E11), entered as 100'))
CTRL=2e-7      # safety controller PFHd allowance per function, ASSUMED (20 % of the PL d ceiling); certified PL d (S-E1)
TAB={('3','low'):('b','c','d'),('3','medium'):('c','d','d'),('2','low'):('a','b','c'),('2','medium'):('b','c','d')}
def ch(parts,cap=100.): return min(cap,1/sum(n/D[p][0] for p,n in parts.items()))
def dcavg(chs): a=sum(n*dc/D[p][0] for c_ in chs for p,(n,dc) in c_.items()); b=sum(n/D[p][0] for c_ in chs for p,(n,dc) in c_.items()); return a/b
def pfh(m1,m2,dc,beta=.02,T1=20*H,T2=1.): l1,l2=1/m1/H,1/m2/H; return (1-beta)**2*l1*l2*((1-dc)*T1+dc*T2)+beta*(l1+l2)/2
PLR={r['id']:(r['PL_required'],r['function']) for r in csv.DictReader(open(HERE.parent/'D_cockpit_safety/safety_functions.csv'))}      # required levels: package D's risk graph, read live
PLR['EX4']=('e',PLR['EX4'][1])      # INTERFACES section 9 (P2-1.5) raises the limiter to PL e; package D's table still shows d
U=1e-8; HB=json.load(open(HERE.parent/'B_actuators_power/hold.json'))['sf02']      # U: one HIMatrix F35, PFHd ASSUMED (value not found; Pilz PNOZ m B1 excerpt gives 4.2e-10). HB: package B's hydraulic SF02 numbers
D.update(vB=(600,'holding check or its pilot on a leg, 250 000 to 500 000 operations a year (S-E9; B); Danfoss has not confirmed'),vA=(1200,'arm shut-off or pilot, under 250 000 a year: 40 cuts an hour (C) x 2 000 h = 80 000'))
OUT1=dict(out=(1,.99),pilot=(1,.90)); OUT2=dict(relay=(1,.90),pilot=(1,.90))     # channel 1: corner controller and SE2 or WE2. channel 2: main controller cuts the coil supply of SE1 and WE1 by relay
SF=[('SF01','Leg release, leg-pair and main controllers only','3',[dict(press=(1,.90),enc=(3,.90),**OUT1),dict(pin=(1,.90),enc=(3,.90),**OUT2)]),
('SF02','Load holding: valve fault, hose burst, power loss (per leg)','4',[dict(pin=(1,.99),out=(1,.99),vB=(7,.99)),dict(press=(1,.99),out=(1,.99),vB=(7,.99))],2*U),
('SF03','Landing proof, leg-pair and main controllers only','3',[dict(press=(1,.90),**OUT1),dict(pin=(1,.90),**OUT2)]),
('SF04','Lean limit and levelling','3',[dict(imu=(1,.99),**OUT1),dict(imu=(1,.99),**OUT2)]),
('SF04','Uphill-shift check, trips below 0.10 m','3',[dict(imu=(1,.99),enc=(3,.90),**OUT1),dict(imu=(1,.99),pin=(2,.90),**OUT2)]),
('SF05','No unexpected start','3',[dict(sw=(1,.90),**OUT1),dict(sw=(1,.90),**OUT2)]),
('SF06','Emergency stop, legs (cutter as SF08)','3',[dict(sw=(1,.99),**OUT1,hv=(5,.90)),dict(sw=(1,.99),relay=(1,.90),spool=(5,.99))]),
('SF06','Emergency stop, engine','3',[dict(sw=(1,.99),ecu=(1,.60)),dict(sw=(1,.99),relay=(1,.90))]),
('SF07','Operator present, belted, door shut','3',[dict(sw=(3,.90),**OUT1),dict(sw=(3,.90),**OUT2)]),
('SF08','Cutter stop; no cutting while walking','3',[dict(sw=(1,.90),**OUT1),dict(sw=(1,.90),relay=(1,.90),pilot=(1,.99))]),
('SF10','Slew speed and angle','3',[dict(enc=(1,.90),**OUT1),dict(enc=(1,.90),relay=(1,.90),pilot=(1,.99))]),
('SF11','Stop cutting on slip, unloading or lean','3',[dict(press=(1,.90),enc=(3,.90),**OUT1),dict(pin=(1,.90),imu=(1,.99),**OUT2)]),
('SF12','Slope and friction limit','3',[dict(imu=(1,.99),**OUT1),dict(imu=(1,.99),**OUT2)]),
('SF16','Foot-camera integrity','3',[dict(cam=(1,.90),disp=(1,.90)),dict(cam=(1,.90),disp=(1,.90))]),
('EX1','Maintenance key: pumps isolated, accumulators dumped','3',[dict(sw=(1,.90),pilot=(1,.90)),dict(sw=(1,.90),pilot=(1,.99))]),
('EX2','Exclusion-zone key: no walking, slewing, cutting','3',[dict(sw=(1,.90),**OUT1),dict(sw=(1,.90),**OUT2)]),
('EX4','Feed-force limiter on the arm (package C)','4',[dict(pin=(2,.99),vA=(7,.99)),dict(pin=(2,.99),vA=(3,.99))],2*U),
('EX4b','Feed-speed trip at 24 mm/s (jammed feed valve)','3',[dict(enc=(3,.90),**OUT1),dict(enc=(3,.90),**OUT2)]),
('EX5','Uncrewed trial mode: cab proved empty, enable held outside','3',[dict(sw=(3,.90),**OUT1),dict(sw=(3,.90),**OUT2)]),
('EX3','Radio stop on ground staff (does SF06)','3',[dict(radio=(1,.99),**OUT1),dict(radio=(1,.99),**OUT2)])]
D.update(pin=(100,'ankle pin channel, ASSUMED'),cam=(20,'ASSUMED'),disp=(20,'ASSUMED'))
CCF=dict(separation=15,diversity=0,overload_protection=15,well_tried=5,failure_analysis=5,training=5,EMC_and_contamination=25,other_environment=10); R['ccf']=sum(CCF.values()); LV='abcde'
def ev(cat,chs,ctrl=CTRL):
    m=[ch({p:v[0] for p,v in c_.items()},2500. if cat=='4' else 100.) for c_ in chs]; dc=dcavg(chs); db='high' if dc>=.99-1e-9 else 'medium' if dc>=.90-1e-9 else 'low' if dc>=.6 else 'none'
    if len(m)==1: M=m[0]; q=1/M/H*(1-dc)+ctrl
    else: M=2/3*(m[0]+m[1]-1/(1/m[0]+1/m[1])); q=pfh(m[0],m[1],dc)+ctrl
    mb=0 if M<10 else 1 if M<30 else 2; pl='-' if db=='none' else 'e' if cat=='4' and db=='high' and mb==2 else TAB[('3' if cat=='4' else cat),('medium' if db=='high' else db)][mb]
    return m,M,dc,db,pl,q,'e' if q<1e-7 else 'd' if q<1e-6 else 'c' if q<3e-6 else 'b'
EX=dict(Ex14=(75,.765,1.1e-7),Ex15=(88,.86,6.2e-8),Ex17=(68.9,.62,1.8e-7),Ex18=(70,.662,1.6e-7),Ex22=(35,.63,5.2e-7),Ex23=(82,.95,4.3e-8),Ex27=(88,.73,9.4e-8),Ex29=(100,.90,4.3e-8),Ex30=(64,.98,4.4e-8),Ex31=(289,.99,8.1e-9),Ex35=(41,.99,6.7e-8))
R['formula_check']={k:round(pfh(m_,m_,d_)/q_,2) for k,(m_,d_,q_) in EX.items()}; print('--- 0 PFHd formula over IFA report worked examples:',R['formula_check'])
print('--- 1 ISO 13849-1. CCF points',CCF,'=',R['ccf'],'(65 needed)'); R['sf']=[]
for i_,n,cat,chs,*ct in SF:
    req=PLR[i_][0] if i_ in PLR else 'd'; m,M,dc,db,pl,q,qpl=ev(cat,chs,*ct); got=min(pl,qpl); ok=got>=req
    R['sf'].append(dict(id=i_,name=n,required=req,provisional=i_ not in PLR,category=cat,MTTFd=[round(x) for x in m],MTTFd_used=round(M),DCavg=round(dc*100),PL_table=pl,PFHd=float(f'{q:.1e}'),PL_formula=qpl,PL=got,ok=bool(ok)))
    print(f"{i_} {n:52s} req {req} Cat {cat} MTTFd {'/'.join(f'{x:.0f}' for x in m):6s} DCavg {dc*100:3.0f} % {db:6s} PL {pl} PFHd {q:.1e} (PL {qpl}) -> {got} {'ok' if ok else 'SHORT'}")
print('SF09 people detection: no product with a proven performance level outdoors in dust -> none, req',PLR['SF09'][0],'SHORT. SF13, SF14, SF15, SF17, SF18 belong to B, C and D and are not evaluated here')
E01=[dict(pin=(2,.99),pilot=(1,.99)),dict(press=(2,.99),pilot=(1,.99))]; E03=[dict(pin=(1,.99),pilot=(1,.99)),dict(press=(1,.99),pilot=(1,.99))]; E02=next(x[3] for x in SF if x[0]=='SF02'); E04=next(x[3] for x in SF if x[0]=='EX4'); R['supervisor']=[]
m_=[ch({p:v[0] for p,v in c_.items()},2500.) for c_ in (dict(press=(1,.99),out=(1,.99),vB=(7,.99)),dict(out=(1,.99),vB=(7,.99)))]; q_=pfh(*m_,.99); hb=HB['CHOSEN: 600 y, second channel from a certified output (200 y)']; R['sf02_B']=dict(B_channels=hb[:2],B_PFHd=hb[2],mine=[round(m_[0]),round(m_[1]),float(f'{q_+U:.1e}')],hydraulics_and_outputs_only=float(f'{q_:.1e}')); print("  package B's hydraulic SF02, repeated here:",R['sf02_B'])
NA=dict(leg_sensors=8,hitch_pins_2_axes_x2=4); ND=dict(WE_supply=8,SE_supply_per_diagonal_pair=4,arm_shut_off=1); R['f35_io_per_channel']=dict(analogue=sum(NA.values()),outputs=sum(ND.values()),one_F35=[8,8],units=2); print('  I/O one channel must have:',NA,'=',sum(NA.values()),';',ND,'=',sum(ND.values()),'; one F35 has 8 and 8 -> two F35 per channel, four in all')
print('  PL e route: F35 channel A (ankle pins, hitch channel 1) and channel B (hip bores, hitch channel 2). SF01 and SF03 are taken at four units, for the legs whose pilot supply sits on the second unit')
for nm,mod in (('base',{}),('all MTTFd 20 % lower','x'),('coverage 95 %, not 99',.95),('common cause 5 %, not 2','b'),('next hydraulic class down: leg checks 300 y, arm valves 600 y','p'),('pressure sensor at 100 y, not 981','s'),('all eight sensor pairs counted','8'),('an extra output switch at 200 y in each channel','o'),('PL d controllers in place of the F35 pair','d'),('load pins at 300 y a channel, not 100','q'),('load pins at 300 y, everything else 20 % lower','qx')):
    for i_,chs,un in (('SF01 lift permission',E01,4),('SF02 load holding',E02,2),('SF03 landing proof',E03,4),('EX4 feed limiter',E04,2)):
        if (mod=='8' and i_[:4]!='SF01') or (mod=='o' and i_[:4]=='SF02'): continue
        SUP=CTRL if mod=='d' else un*U
        keep=dict(D); cs=[{p:(v[0],mod if mod==.95 else v[1]) for p,v in c_.items()} for c_ in chs]
        if mod=='x' or mod=='qx': D.update({k:(v[0]*.8,v[1]) for k,v in D.items()})
        if mod=='p': D.update(vB=(300,''),vA=(600,''))
        if mod in ('q','qx'): D.update(pin=(300,''))
        if mod=='o': cs=[dict(c_,out=(1,.99)) for c_ in cs]
        if mod=='s': D.update(press=(100,''))
        if mod=='8': cs=[{p:((8 if p!='pilot' else 1),v[1]) for p,v in c_.items()} for c_ in cs]
        m=[ch({p:v[0] for p,v in c_.items()},2500.) for c_ in cs]; dc=dcavg(cs)
        q=pfh(m[0],m[1],dc,beta=.05 if mod=='b' else .02)+SUP; D.clear(); D.update(keep); ok=min(m)>=30 and dc>=.99-1e-9 and q<1e-7
        R['supervisor'].append([nm,i_,round(m[0]),round(m[1]),round(dc*100),float(f'{q:.1e}'),'e' if ok else 'd']); print(f"    {i_:22s} {nm:60s} channels {m[0]:.0f}/{m[1]:.0f} y, DC {dc*100:.0f} %, PFHd {q:.1e} -> PL {'e' if ok else 'd'} by numbers")
print('  old layout with the gait computer as second channel:',[f"{x[1]:.0f} y, DC {x[2]*100:.0f} %, PL {min(x[4],x[6])}" for x in [ev('3',[dict(press=(7,.9),enc=(3,.9),pilot=(1,.9)),dict(gait=(1,.6),pilot=(1,.9),press=(2,.9))])]],'-> rejected')
e1=pfh(100,100,.9); R['enc24']=24*e1; print(f"  encoders if any one of 24 could be dangerous: 24 x {e1:.1e} = {24*e1:.1e} per h, over PL d. So no single false leg may matter: that is what the lost-leg margin provides")
keep=dict(D); D.update({k:(v[0]*.8,v[1]) for k,v in D.items()}); R['minus20']=[]
for i_,n,cat,chs,*ct in SF:
    m,M,dc,db,pl,q,qpl=ev(cat,chs,*ct)
    if min(pl,qpl)<('d' if i_!='SF16' else 'c'): R['minus20'].append([i_,n,min(pl,qpl),float(f'{q:.1e}')])
D.update(keep); print('  all MTTFd 20 % lower: these fall below PL d (SF16: c):',R['minus20'])
m,M,dc,db,pl,q,qpl=ev('4',[{**E02[0],'vB':(7,0.)},E02[1]],2*U); R['sf02_no_vent_test']=[round(dc*100),min(pl,qpl)]; print(f"  SF02 if one stage is never proved shut by itself: DCavg {dc*100:.0f} %, PFHd {q:.1e}, PL {min(pl,qpl)}")
R['ops_per_walking_hour']=2*3600*.25/1.0; print(f"  each pilot and holding valve moves {R['ops_per_walking_hour']:.0f} times per hour of level walking (step and vent test), a million in {1e6/R['ops_per_walking_hour']:.0f} h. SF02 by hydraulic class:"); R['sf02_classes']=[]
for y in (150,300,600):
    keep=dict(D); D.update(vB=(y,'')); m,M,dc,db,pl,q,qpl=ev('4',E02,2*U); D.clear(); D.update(keep); R['sf02_classes'].append([y,[round(x) for x in m],float(f'{q:.1e}')]); print(f"    {y} y per valve: channels {m[0]:.0f}/{m[1]:.0f} y, PFHd {q:.1e}, PL {min(pl,qpl)}")
# ---- 1b one part, two neighbouring legs (CR-D5)
FT={'L':3.4,'R':-3.4}; XL=[4.5,1.33,-1.83,-5.0]; pos=lambda x:(XL[int(x[1])-1],1.45 if x[0]=='L' else -1.45); run=lambda a,b: abs(pos(a)[0]-pos(b)[0])+abs(pos(a)[1]-pos(b)[1])      # leg banks beside the yaw axes, cable run square to the frame
OLD=[('L1','L2'),('L3','L4'),('R1','R2'),('R3','R4')]; NEW=[('L1','R4'),('L4','R1'),('L2','R3'),('L3','R2')]; lo,ln=[sum(run(*p) for p in q_) for q_ in (OLD,NEW)]; ex=ln-lo
cu=(31*.25+6*1.0)*8.96e-3; kgm=cu*2.2+.15; busm=.06*2; dm=ex*(kgm+busm); R['wiring']=dict(trunk_before_m=round(lo,1),trunk_after_m=round(ln,1),extra_m=round(ex,1),longest_run_m=round(max(run(*p) for p in NEW)/2,1),kg_per_m=round(kgm+busm,2),extra_kg=round(dm,1),coil_drop_V=round(2*max(run(*p) for p in NEW)/2*.0178/1.0*30/24,2),sensor_lag_us=round(250*150e-12*12.4*1e6,2))
print('--- 1b diagonal pairs: controller to leg trunk',R['wiring'],'(31 sensor cores 0.25 mm2 and 6 coil cores 1.0 mm2 a leg, cable 2.2 x copper mass, 0.15 kg/m of conduit, two bus cables: ASSUMED). The lag is under a microsecond and pilots are released by switching off, so the 86 ms chain does not change')
ONE=[('Safety controller (one of four)','L1+R4, L4+R1, L2+R3 or L3+R2','leg stays held unless SE1 or WE1 is also wrongly on; if both drop, margin 0.18 m or more','re-paired'),
('Encoder bus','same diagonal pairs','angles lost, legs lock','re-paired'),('Valve bus (CMA)','same diagonal pairs','spools centre or misbehave; holding valves shut in 86 ms','re-paired'),
('24 V feed or fuse, ground return','per diagonal pair; own return per leg','coils drop, every valve springs shut','re-paired'),
('Leg connector or trunk crushed','one leg','one leg; SE1/WE1 and SE2/WE2 run in separate cables','as designed'),
('Main controller or its relays','all eight, SE1 supply only','cannot open SE2, WE1 or WE2','as designed'),('Supervisor channel A or B','all eight, one stage of SE and WE only','the other channel still blocks the lift and holds the load','as designed'),
('Gait computer','all eight spools, SE1, WE1 command','cannot lift. **It can move the spools of all loaded legs at once: SF02 must then shut the holding valves**','SF02'),
('Pilot supply 120 bar or 16 bar','all eight','loss shuts every valve','as designed'),('Pilot drain line','one leg, one stage','a blocked drain disables one stage only; the other stage holds; found by the vent test','closed by B: two drains per leg'),
('Prefill accumulator','two neighbours (one per corner)','prefill valves are held shut by a loaded bore; affects a swinging leg only','leave, prove on the leg rig'),
('Dirty or aerated oil','all eight','holding valves of several legs may stick','**OPEN: both stages use the same oil. 2 % shared cause over eight legs, D method, is now 1.3e-8 per h**')]
R['single_parts']=[dict(zip(('part','legs it serves','effect','status'),x)) for x in ONE]; print('  parts reviewed',len(ONE),'; open:',[x[0] for x in ONE if 'OPEN' in x[3]])
# ---- 2 networks and controllers
print('--- 2 networks'); F8=135; F4=95       # bits per CAN frame with 8 / 4 data bytes, worst-case stuffing
V1=(10*(1*F8/.010+2*F8/.020))/500e3; M1=5*4*F8/.010/500e3; M2=(3*2*3*F8/.010+20*F8/.1)/500e3
SAF=(6*2*F4/.010+2*F8/.02)/500e3
for k_,v,t in (('safety bus per leg pair',SAF,'6 encoders as CANopen Safety frame pairs, 10 ms; main controller listens on all four, 500 kbit/s'),('valve bus per leg pair',V1,'10 CMA sections, command 10 ms, two status frames 20 ms'),('safety backbone A',M1,'5 controllers, 4 frames each 10 ms; one shared backbone would be at 98 %'),('safety backbone B',M2,'three inertial units, display')): print(f"  {k_}: {v*100:.0f} % ({t})"); R['bus '+k_]=round(v*100)
flop=8*60+8*24+28*2*8*12+8*21*2*7*12; print(f"  margin check: 8 leg kinematics, 28 foot pairs x 8 feet, then 8 leg-lost sets: about {flop/1e3:.0f} k operations; at an ASSUMED 20 M operations/s on the safety processor {flop/20e6*1e3:.1f} ms of a 20 ms slow task; pressure trips 14 channels in the 5 ms fast task"); R['margin_ops_k']=round(flop/1e3)
# ---- 3 24 V
L=[('safety controllers',5,12,1),('PL e supervisor, 4 units, with heater',1,80,1),('gait computer',1,80,1),('perception computer',1,100,1),('joint encoders',24,1.2,1),('pressure transmitters',97,.5,1),('ankle pins, inertial units, switches',1,30,1),('lidars',4,20,1),('people-detection cameras',6,5,1),('displays, joysticks, radio stop',1,75,1),('40 CMA sections',40,9,.6),('pilot coils SE1 WE1 SE2 WE2 V1',40,30,.55),('other coils: mode, dump, pumps, slew pin',8,30,.6),('work lights',10,50,1),('beacons, horns, exclusion signs',1,60,1),('engine ECU, aftertreatment, sensors',1,250,.8),('fans, wipers, washers, grease, fire panel',1,350,.6)]
print('--- 3 24 V load for package B (excludes cab heating, ventilation and compressor)'); pk=av=0; R['load24']=[]
for n,q,w,d in L: pk+=q*w; av+=q*w*d; R['load24'].append([n,q,w,d,round(q*w*d)]); print(f"  {n:45s} {q:3d} x {w:5.1f} W, duty {d:.2f}: {q*w*d:5.0f} W")
AH=180; hold=5*12+80+30+80+75+60+2*50; print(f"  connected {pk:.0f} W, running {av:.0f} W = {av/28:.0f} A at 28 V; stopped (legs locked, controllers, two lights, beacons) {hold} W: {AH} Ah x 24 V x 0.6 lasts {AH*24*.6/hold:.1f} h"); R.update(run_W=round(av),conn_W=round(pk),stopped_W=hold,hold_h=round(AH*24*.6/hold,1)); print(f"  cable to a rear corner node 14 m, 10 A, 4 mm2: drop {2*14*10*.0178/4:.1f} V")
# ---- 4 signal list
rows=[]; add=lambda *a: rows.append(a); legs=[s+str(i) for s in 'LR' for i in range(1,5)]; NODE={'L1':'1','R4':'1','L4':'2','R1':'2','L2':'3','R3':'3','L3':'4','R2':'4'}; corner=lambda x: NODE[x]      # diagonal pairs (CR-D5, INTERFACES section 9)
for x in legs:
    c_=corner(x); 
    for j,r in (('yaw','-40..40 deg'),('hip','-35..40 deg'),('knee','-20..150 deg')): add(f'{x}_{j}_ang','in','SIKO WV58MR','joint pin, inboard side under guard',2,r,'2 channels in one housing, plus foot-pattern check',f'SC-{c_} and SC-M',f'CANopen Safety {c_}, both controllers listen',10,'SF01 SF11','IP65/67; 500 m/s2')
    for p in ('WE_between','WE_after'): add(f'{x}_ps_{p}','in','hydraulic pressure switch, model TO VERIFY','leg valve bank',1,'on/off','two contacts; proves WE1 and WE2 shut one at a time, every step',f'SV and SC-{c_}','wired',5,'SF01 SF03 test','IP67')
    for v in ('WE1','WE2'): add(f'{x}_{v}_enable','out','coil supply of the pilot','leg valve bank',1,'24 V, off = safe','own output per coil, read back','SV','wired',5,'SF01 SF03','IP67 connector')
    for p in ('hip_bore1','hip_bore2','hip_rod1','knee_bore','knee_rod','yaw_bore1','yaw_bore2'): add(f'{x}_p_{p}','in','Danfoss DST P92S','cylinder holding block',2,'0..600 bar','dual output; zeroed at each swing; twin bores and valve port pressures compared',f'SC-{c_}'+(' and SV (second output)' if p=='hip_bore1' else ''),'analogue pair, wired',5,'SF01 SF02 SF03 channel B; SF11' if p=='hip_bore1' else 'SF02 SF11','IP67; 500 g; 20 g')
    for p in ('SE1_line','SE2_line'): add(f'{x}_p_{p}','in','Danfoss DST P92S','leg valve bank',1,'pilot range TO VERIFY','proves each pilot valve by itself',f'SC-{c_}','analogue, wired',5,'SF01 SF02 test','IP67; 500 g; 20 g')
    add(f'{x}_foot_load','in','ankle load sensor, dual channel, form open','ankle ball joint, place by package A',2,'0..450 kN','independent of cylinder pressure; zeroed at each swing','SV (one output) and SC-M (other output)','4-20 mA, two wires pairs past the corner controller',5,'SF01 SF02 SF03 channel A; SF11','TO VERIFY')
    for s in range(1,6): add(f'{x}_S{s}_cmd','out','Danfoss CMA200','leg valve bank',1,'2 spools','spool position and 2 port pressures returned','GC',f'CAN valve {c_}',10,'- (supply cut: SF02)','maker data TO VERIFY'); add(f'{x}_S{s}_status','in','Danfoss CMA200','leg valve bank',1,'2 positions, 2 pressures','compared with holding-block pressures','GC',f'CAN valve {c_}',20,'SF02 channel 2','maker data TO VERIFY')
    for v,ctl,sf in (('SE1','GC, supply through SV channel A','SF02 channel A'),('WE1','GC, supply through SV','SF01 SF03'),('SE2',f'SC-{c_}, supply through SV channel B','SF02 channel B; SF06'),('WE2',f'SC-{c_}, supply through SV','SF01 SF03'),('V1',f'SC-{c_}','SF02')): add(f'{x}_{v}','out','coil per package B','leg valve bank',1,'24 V, off = safe','in series with its twin' if v!='V1' else 'spring shut',ctl,'wired',5 if ctl[0]=='S' else 10,sf,'IP67 connector')
for q_,c_ in (('FL',1),('RL',2),('FR',3),('RR',4)): add(f'{q_}_p_prefill','in','Danfoss DST P92S','corner accumulator',1,'0..25 bar range TO VERIFY','-',f'SC-{c_}','analogue',10,'SF03','IP67')
for t in ('stance_rail','swing_rail','cutter_rail','cutter_return','slew_A','slew_B','accumulator_dump','pilot_120bar','pilot_16bar'): add(f'C_p_{t}','in','Danfoss DST P92S','central manifold',2 if t in ('cutter_rail','accumulator_dump') else 1,'0..600 bar','-','SC-M','analogue',10,'SF08 EX1' if t in ('cutter_rail','accumulator_dump') else 'SF10' if 'slew' in t else '-','IP67')
for i in (1,2): add(f'IMU{i}','in','SIKO IMS365R','hip frame '+('front' if i==1 else 'rear'),1,'2 tilts, 3 rates','two units compared','SC-M and GC','CANopen Safety backbone B',10,'SF04 SF11 SF12','IP65/67; 490 m/s2'); 
add('IMU3','in','SIKO IMS365R','torso',1,'2 tilts','waist angle check','SC-M','CANopen Safety backbone B',10,'SF10','IP65/67')
for i in (1,2): add(f'INCL{i}','in','Baumer GIM600R, redundant','hip frame '+('front' if i==1 else 'rear'),2,'2 tilts','slow reference that corrects the drift of IMU'+str(i),'SC-M','CANopen Safety backbone B',100,'SF04 SF12','IP69K')
for t,sf in (('slew_pin_in_1','SF08'),('slew_pin_in_2','SF08'),('mode_valve_pos','SF08'),('door_closed','SF07'),('seat','SF07'),('belt_buckle','SF07'),('reset','SF05'),('exclusion_key_1','EX2'),('exclusion_key_2','EX2'),('maintenance_key_1','EX1'),('maintenance_key_2','EX1'),('leg_props_stowed','EX1'),('radio_stop_1','EX3'),('radio_stop_2','EX3')): add(t,'in','switch, model TO VERIFY' if 'radio' not in t else 'Cattron Safe-E-Stop','see tag',1,'on/off','pair' if t[-1] in '12' else 'valve pressure compared','SC-M','wired',10,sf,'IP67 switches; radio receiver IP30, in sealed box')
for i,p in enumerate(('cab left','cab right','frame front left','frame front right','frame rear left','frame rear right')): add(f'ESTOP{i+1}','in','emergency stop button, two contacts',p,2,'on/off','two contacts, pulse tested','SC-M','wired loop',10,'SF06','IP67')
for t in ('waist_ang','boom_ang','stick_ang','tilt_ang','brace_1_ang','brace_2_ang'): add(t,'in','SIKO WV58MR','arm joint',2,'deg','2 channels','SC-M' if t=='waist_ang' else 'SC-M and GC','CANopen Safety torso',10,'SF10' if t=='waist_ang' else 'EX4b','IP65/67')
for i in range(1,5): add(f'arm_p_{i}','in','Danfoss DST P92S','arm cylinder holding valve',2,'0..600 bar','control of feed force; plausibility only','SC-M','analogue pair, wired',10,'-','IP67; 500 g; 20 g')
for t,w_ in (('trial_enable_1','three-position enable, contact 1'),('trial_enable_2','three-position enable, contact 2'),('trial_stop','emergency stop on the pendant'),('trial_mode_key','key held by the trial leader; frees the cab lock'),('cab_locked_empty','cab door locked from outside, exclusion key out of the cab')): add(t,'in','pendant or trapped key, model TO VERIFY','outside pendant, 40 m cable or radio' if 'trial_e' in t or t=='trial_stop' else 'cab door',2,'on/off',w_+'; two contacts','SC-M','wired loop',10,'EX5','test programme only')
for t,p in (('hitch_pin_wrist','wrist pin'),('hitch_pin_link','tilt link pin')):
    for k_ in 'AB': add(f'{t}_{k_}','in','Magtrol LE 600 dual-channel class, two-axis special TO VERIFY',p,1,'force, 2 axes','own bridge and amplifier per channel; A against B, and zero with the drum free',f'SV channel {k_}','two 4-20 mA pairs, wired',5,'EX4','TO VERIFY')
for k_,d_ in (('A','pilot of the arm cylinder holding valves'),('B','arm section supply and return shut-off, new, CR-E12')):
    add(f'arm_shutoff_{k_}','out',d_,'arm manifold',1,'24 V, off = safe','each closed by itself at every cut start',f'SV channel {k_}','wired',5,'EX4','IP67 connector'); add(f'arm_shutoff_{k_}_closed','in','pressure switch, model TO VERIFY','arm manifold',1,'on/off','proves the shut-off',f'SV channel {k_}','wired',5,'EX4 test','IP67')
for i in range(1,5):
    for k_,v in (('A','SE1'),('B','SE2')): add(f'SC{i}_pair_{v}_supply','out','coil supply of two holding pilots; output switch TO VERIFY (2.5 A)','main electrics box',1,'24 V, off = safe','read back',f'SV channel {k_}','wired',5,f'SF02 channel {k_}','in sealed box')
    add(f'SC{i}_vent_test_ok','in','safety controller output','corner node',2,'on/off','both holding stages proved shut in turn','SV','wired',10,'SF02 test','IP67')
for t in ('joy_left','joy_right'): add(t,'in','Gessmann V28 class','cab armrest',2,'2 axes, enable, 6 buttons','redundant Hall','SC-M and GC','CANopen Safety torso',10,'SF07 SF08','IP67')
for t in ('fuel_level','water_level','oil_level','oil_temp','filter_1','filter_2','filter_3','cutter_speed','ambient_temp'): add(t,'in','per package B or TO VERIFY','tank or line',1,'-','-','GC','analogue or pulse',100,'SF08 read-back' if t=='cutter_speed' else '-','IP67')
for i,p in enumerate(('front','rear','left','right')): add(f'LIDAR{i+1}','in','Ouster OS0',p,1,'point cloud 10 Hz','overlapping views','PC','Ethernet M12',100,'- (foothold aid)','IP68/IP69K')
for i in range(6): add(f'PCAM{i+1}','in','Blaxtair AI camera','around the machine',1,'person flag, picture','overlapping views','PC and display','CAN and video',300,'- (aid, no PL claimed)','IP69K/IP67')
for t,sf in (('mode_valve_a','SF08'),('mode_valve_b','SF08'),('accumulator_dump','EX1'),('P1_destroke','SF06'),('P2_destroke','SF08'),('engine_stop_ECU','SF06'),('engine_supply_relay','SF06'),('leg_enable_relay_1','SF01 SF02 SF03'),('leg_enable_relay_2','SF01 SF02 SF03'),('CMA_supply_relay_1','SF02 SF06'),('CMA_supply_relay_2','SF02 SF06'),('slew_pin','SF08'),('horn_before_move','SF05'),('beacon','-'),('exclusion_sign','EX2')): add(t,'out','coil, relay or lamp per package B','central manifold or panel',1,'24 V, off = safe' if sf!='-' else '24 V','read back','SC-M','wired',10,sf,'IP67 connector')
for t in ('ENGINE_J1939','DISPLAY_1','DISPLAY_2','HEADSET_TONE'): add(t,'in/out','per packages B and D','-',1,'-','-','GC','CAN or Ethernet',100,'-','cab or engine')
with open(HERE/'signal_list.csv','w',newline='') as f_: w=csv.writer(f_); w.writerow('tag,direction,device,location,channels,range,redundancy or check,destination,network,period_ms,safety function,environment rating (maker excerpt)'.split(',')); w.writerows(rows)
ni=sum(r[1]!='out' for r in rows); R['signals']=[len(rows),ni]; cnt=lambda s: sum(r[2]==s for r in rows); R['counts']={'P92S':cnt('Danfoss DST P92S'),'WV58MR':cnt('SIKO WV58MR'),'IMS365R':cnt('SIKO IMS365R')}; ai=2*14+1+2; print(f"--- 4 signals: {len(rows)} rows, {ni} in; {R['counts']}; each leg-pair safety controller needs {ai} analogue inputs and 6 safe outputs")
json.dump(R,open(HERE/'calc_safety_results.json','w'),indent=1)
# ---- 5 bill of materials
E='engineering estimate, no quotation'; B_=[]
def it(id,name,qty,mob,maker,model,kg,gbp,wk,sup,src,st): B_.append(dict(id=id,name=name,assembly='CS',qty=qty,make_or_buy=mob,maker=maker,model=model,unit_mass_kg=kg,unit_cost_gbp=dict(value=gbp,basis=E if gbp is not None else 'costed by package B'),lead_time_weeks=dict(value=wk,basis=E if wk is not None else 'unknown'),supplier=sup,source=src,status=st))
nP,nE,nI=[R['counts'][k] for k in ('P92S','WV58MR','IMS365R')]
it('E-01','Safety controller (4 diagonal leg pairs, 1 main)',5,'buy','TTControl / HYDAC','HY-TTC 580',1.2,2200,16,'HYDAC','S-E1','24 inputs read 4-20 mA direct, 12 more read 0-32 V through a 250 ohm shunt; 31 needed. TO VERIFY: 5 ms task, PFHd, safety rating of the shunt inputs')
nPe=nP-56      # 56 leg port transmitters are in package B's bill
it('E-24','PL e supervisor controller, two per channel (lift permission, landing proof, load holding, feed limiter)',4,'buy','HIMA','HIMatrix F35',1.2,6500,20,'HIMA','S-E20','8 analogue inputs, 24 inputs, 8 outputs each; one channel needs 12 and 13. Excerpt for variant F35 011: 1.2 kg, -20 to 60 C. PFHd, output current and vibration rating TO VERIFY')
it('E-25','Spring-mounted heated tray for the four supervisor units, inside the main electrics box',1,'make','-','-',3,1200,8,'panel shop','-','to design')
it('E-26','Pressure switch: WE pilot lines, 2 per leg, and arm shut-offs, 2',18,'buy','various','TO VERIFY',.12,130,8,'distributor','-','model open')
xc=8.96e-3*2.2*(8*6*1.0+8*2*6*.25+4*2*14*.25+2*2*12*1.0)      # copper x 2.2: SE supplies 8 cores 6 m 1.0 mm2; 8 more transmitters 6 m; hitch pins 4 pairs more 14 m; arm shut-offs 12 m. Lengths ASSUMED
R['extra_cable_kg']=round(xc,1)
it('E-27','Extra cable, supervisor to legs and to the hitch',1,'make','igus cable','chainflex CF9 / CF77.UL.D',round(8+xc,1),1900,10,'harness shop','S-E16','to design')
it('E-28','Longer trunks for diagonal controller pairs, two bus cables each',1,'make','igus cable','chainflex CF9 / CF77.UL.D',round(dm,1),2600,10,'harness shop','S-E16','mass per metre ASSUMED; 24 m more trunk than a corner layout')
it('E-29','Uncrewed trial kit, test programme only: socket and wiring on the machine. Pendant with 40 m cable or radio, and cab trapped-key lock, stay outside or in the cab budget',1,'buy','various','TO VERIFY',.5,6000,12,'distributor','-','enable and stop to PL d; maker open')
it('E-02','Gait computer, prototype',1,'buy','dSPACE','MicroAutoBox III',6,45000,16,'dSPACE','S-E8','TO VERIFY: IP rating (goes in sealed box), mass; series unit chosen later')
it('E-03','Perception computer',1,'buy','Advantech','REX-52N',5,5000,12,'Advantech','S-E12','TO VERIFY: supply voltage, mass')
it('E-04','Joint angle encoder, redundant',nE,'buy','SIKO','WV58MR',.35,650,10,'SIKO','S-E5','PL d per maker; MTTFd and shock on the leg TO VERIFY')
it('E-05','Encoder guard, shaft coupling and bracket',nE,'make','-','-',1.0,150,8,'machine shop','-','screws to the sensor pads A provides on the pin ends')
it('E-06','Pressure transmitter, SIL 2: 16 pilot lines, 13 central, 4 arm. The 56 leg units are in package B bill; use this model there',nPe,'buy','Danfoss','DST P92S',.15,240,10,'Danfoss','S-E4','maker guide: nominal ranges from 0-10 to 0-1200 bar; 0-600 bar seen as 078G1006; low-range codes TO VERIFY. The 16 pilot-line units are counted only here: package B-SN-01 is now 56 cylinder-port units. Proof test or replace every 7.5 years')
it('E-07','Inertial unit, safety rated',nI,'buy','SIKO','IMS365R',.5,1100,10,'SIKO','S-E6','certificate TO VERIFY (sources disagree)')
it('E-08','Ankle load sensor, two separate channels, built into package A ball joint or its stud (extra mass)',8,'buy','TO VERIFY','special, needs in report section 7',1.5,6000,26,'load-cell maker','report section 7','package A ball joint has no pin; place and type open; PL e data needed from the maker')
it('E-30','Precise inclinometer, redundant, reference for the frame inertial units, with bracket and cable',2,'buy','Baumer','GIM600R',.6,900,10,'Baumer','S-E24','excerpt: up to +/-0.1 deg, stable over temperature, redundant version, up to PL d, IP69K. Mass, error over temperature TO VERIFY')
it('E-23','Hitch load pins, wrist and tilt link, two axes, two separate channels each (extra mass over the plain pins in package C pin set)',2,'buy','Magtrol','LE 600 dual-channel class, special',1.5,6000,20,'Magtrol','S-E22','as E-08. Two-axis version TO VERIFY; same part as C-HI-02, count once')
it('E-09','Lidar for footholds',4,'buy','Ouster','OS0',.45,7000,10,'Ouster','S-E7','current shock data TO VERIFY')
it('E-10','People-detection camera set',6,'buy','Arcure','Blaxtair AI camera',1.2,2200,8,'Blaxtair','S-E13','no performance level claimed; range TO VERIFY')
it('E-11','Lidar bracket with wash and air nozzle',4,'make','-','-',2.0,350,8,'machine shop','-','to design')
it('E-13','Radio emergency stop: receiver and 5 worn units',1,'buy','Cattron','Safe-E-Stop',3,9000,12,'Cattron','S-E11','UK 433 MHz version and PL TO VERIFY')
it('E-15','Slew pin, mode valve and leg-prop switches',1,'buy','various','TO VERIFY',3,900,6,'distributor','-','model open')
it('E-16','Leg harness: screened, hose-loop routed, sealed connectors',8,'make','igus cable','chainflex CF9 / CF77.UL.D',11,3200,10,'harness shop','S-E16','flex life at leg radius TO VERIFY')
it('E-17','Hip frame, waist and torso harness',1,'make','-','-',85,24000,12,'harness shop','-','to design')
it('E-18','Corner bracket, guard and moulded M12 junctions (controller itself is IP67, no box)',4,'make','-','-',6,1100,8,'panel shop','-','to design')
ab=2*(.8*.6+.8*.3+.6*.3); sh=ab*.0025*2700+.75*.55*.004*2700; R['box']=dict(shell_and_plate_kg=round(sh,1),same_in_steel_kg=round(ab*.0015*7850+.75*.55*.0025*7850,1),contents_allowance_kg=21); print('--- main electrics box 0.8 x 0.6 x 0.3 m (ASSUMED), aluminium 2.5 mm, plate 4 mm:',R['box'])
it('E-19','Main electrics box in aluminium, fuses, relays, 24 V distribution',1,'make','-','-',round(sh+21),11500,10,'panel shop','-','to design; 21 kg allowance for fuses, relays, terminals, heater; replaces a 45 kg lump estimate')
it('E-20','Network switches, terminators, service port',1,'buy','various','TO VERIFY',4,2500,8,'distributor','-','model open')
it('E-22','Two 12 V 180 Ah batteries, isolators, second 150 A alternator',1,'buy','various','class only',123,4000,8,'distributor','-','replaces 2 x 225 Ah (145 kg): saves about 22 kg; cold-start current TO VERIFY with B and Volvo Penta')
tot=sum(i['qty']*i['unit_mass_kg'] for i in B_); cost=sum(i['qty']*(i['unit_cost_gbp']['value'] or 0) for i in B_); yaml.safe_dump({'package':'E_controls_sensors','note':'All prices and lead times are engineering estimates, not quotations. Carried in other bills, model chosen here: joysticks (Gessmann V28 class), displays, emergency stops, trapped keys (Rockwell 440T Prosafe), work lights, foot cameras in D; 56 leg pressure transmitters (Danfoss DST P92S) in B.','items':B_},open(HERE/'bom.yaml','w'),sort_keys=False,width=200); R.update(mass_kg=round(tot),cost_gbp=round(cost)); print(f"--- 5 mass {tot:.0f} kg of 500 ({500-tot:.0f} spare); hardware GBP {cost/1e3:.0f} k one machine (estimate); spares and second set for the rig x2.0 = {cost*2/1e3:.0f} k")
# ---- 6 staffing (estimate)
P=[('Functional safety: plan, analysis, assessor support',5.0),('Safety controller and supervisor software and its verification',7.5),('Gait, balance and load-sharing control',8.0),('Perception and foothold map',5.0),('Machine simulation and hardware-in-the-loop rig',5.5),('Electrics, harness, electromagnetic compatibility',5.0),('Operator interface software',2.5),('Single-leg bench, valve and landing tests',4.0),('Tethered and quarry trials, controls share',7.0)]
s=sum(x for _,x in P); print('--- 6 staffing (estimate, person-years):',P,f'total {s:.0f}, range {s*.8:.0f}-{s*1.4:.0f}; at 120 k GBP {s*.12:.1f} M'); R.update(staff_py=s)
json.dump(R,open(HERE/'calc_safety_results.json','w'),indent=1)
