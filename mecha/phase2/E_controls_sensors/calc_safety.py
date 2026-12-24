"""Package E: ISO 13849-1 evaluation, network load, controller load, 24 V, staffing, mass and cost. Writes signal_list.csv and bom.yaml. A few seconds.
PL from the simplified table (Category, DCavg, MTTFd) and, as a cross-check, PFHd by a two-channel formula. The standard was not available at source: the
table, 150-year hydraulic value and CCF points are from maker guides or memory and must be checked against a purchased copy (sources.md)."""
import csv,json,math,pathlib,yaml; HERE=pathlib.Path(__file__).resolve().parent; H=8760.; R={}
# ---- 1 ISO 13849-1
D=dict(press=(100,'P92S, MTTFd > 100 y (S-E4)'),enc=(100,'WV58MR channel, ASSUMED'),imu=(200,'IMS365R, MTTF 203 y (S-E6)'),pilot=(150,'hydraulic valve, 150 y (S-E9)'),hv=(150,'as pilot'),spool=(150,'as pilot'),cma=(50,'valve electronics, ASSUMED'),out=(200,'controller output stage, ASSUMED'),gait=(20,'gait computer, not certified, ASSUMED'),relay=(100,'ASSUMED'),sw=(100,'positive-break switch at low use, ASSUMED'),ecu=(30,'engine ECU, ASSUMED'),prox=(100,'ASSUMED'),radio=(100,'SIL 3 claimed (S-E11), entered as 100'))
CTRL=2e-7      # safety controller PFHd allowance per function, ASSUMED (20 % of the PL d ceiling); certified PL d (S-E1)
TAB={('3','low'):('b','c','d'),('3','medium'):('c','d','d'),('2','low'):('a','b','c'),('2','medium'):('b','c','d')}
def ch(parts): return min(100.,1/sum(n/D[p][0] for p,n in parts.items()))
def dcavg(chs): a=sum(n*dc/D[p][0] for c_ in chs for p,(n,dc) in c_.items()); b=sum(n/D[p][0] for c_ in chs for p,(n,dc) in c_.items()); return a/b
def pfh(m1,m2,dc,beta=.02,T1=20*H,T2=1.): l1,l2=1/m1/H,1/m2/H; return (1-beta)**2*l1*l2*((1-dc)*T1+dc*T2)+beta*(l1+l2)/2
PLR={r['id']:(r['PL_required'],r['function']) for r in csv.DictReader(open(HERE.parent/'D_cockpit_safety/safety_functions.csv'))}      # required levels: package D's risk graph, read live
OUT1=dict(out=(1,.99),pilot=(1,.90)); OUT2=dict(relay=(1,.90),pilot=(1,.90))     # channel 1: corner controller and SE2 or WE2. channel 2: main controller cuts the coil supply of SE1 and WE1 by relay
SF=[('SF01','Leg release inhibit','3',[dict(press=(1,.90),enc=(3,.90),**OUT1),dict(pin=(1,.90),enc=(3,.90),**OUT2)]),
('SF02','Load holding, valve fault or power loss (per leg)','3',[dict(**OUT1,hv=(5,.90)),dict(relay=(1,.90),cma=(1,.90),spool=(5,.99))]),
('SF02','Load holding, hose burst (one port, one valve)','2',[dict(press=(1,.90),**OUT1,hv=(1,.90))]),
('SF03','Landing proof','3',[dict(press=(1,.90),**OUT1),dict(pin=(1,.90),**OUT2)]),
('SF04','Lean limit and levelling','3',[dict(imu=(1,.99),**OUT1),dict(imu=(1,.99),**OUT2)]),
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
('EX4','Feed-force limiter on the arm (package C)','3',[dict(press=(2,.90),enc=(3,.90),**OUT1),dict(pin=(1,.90),**OUT2)]),
('EX3','Radio stop on ground staff (does SF06)','3',[dict(radio=(1,.99),**OUT1),dict(radio=(1,.99),**OUT2)])]
D.update(pin=(100,'ankle pin channel, ASSUMED'),cam=(20,'ASSUMED'),disp=(20,'ASSUMED'))
CCF=dict(separation=15,diversity=0,overload_protection=15,well_tried=5,failure_analysis=5,training=5,EMC_and_contamination=25,other_environment=10); R['ccf']=sum(CCF.values()); LV='abcde'
def ev(cat,chs,ctrl=CTRL):
    m=[ch({p:v[0] for p,v in c_.items()}) for c_ in chs]; dc=dcavg(chs); db='high' if dc>=.99-1e-9 else 'medium' if dc>=.90-1e-9 else 'low' if dc>=.6 else 'none'
    if len(m)==1: M=m[0]; q=1/M/H*(1-dc)+ctrl
    else: M=2/3*(m[0]+m[1]-1/(1/m[0]+1/m[1])); q=pfh(m[0],m[1],dc)+ctrl
    mb=0 if M<10 else 1 if M<30 else 2; pl='-' if db=='none' else 'e' if cat=='4' and db=='high' and mb==2 else TAB[('3' if cat=='4' else cat),('medium' if db=='high' else db)][mb]
    return m,M,dc,db,pl,q,'e' if q<1e-7 else 'd' if q<1e-6 else 'c' if q<3e-6 else 'b'
print('--- 1 ISO 13849-1. CCF points',CCF,'=',R['ccf'],'(65 needed)'); R['sf']=[]
for i_,n,cat,chs in SF:
    req=PLR[i_][0] if i_ in PLR else 'd'; m,M,dc,db,pl,q,qpl=ev(cat,chs); got=min(pl,qpl); ok=got>=req
    R['sf'].append(dict(id=i_,name=n,required=req,provisional=i_ not in PLR,category=cat,MTTFd=[round(x) for x in m],MTTFd_used=round(M),DCavg=round(dc*100),PL_table=pl,PFHd=float(f'{q:.1e}'),PL_formula=qpl,PL=got,ok=bool(ok)))
    print(f"{i_} {n:52s} req {req} Cat {cat} MTTFd {'/'.join(f'{x:.0f}' for x in m):6s} DCavg {dc*100:3.0f} % {db:6s} PL {pl} PFHd {q:.1e} (PL {qpl}) -> {got} {'ok' if ok else 'SHORT'}")
print('SF09 people detection: no product with a proven performance level outdoors in dust -> none, req',PLR['SF09'][0],'SHORT. SF13, SF14, SF15, SF17, SF18 belong to B, C and D and are not evaluated here')
print('  what PL e would take (Category 4: both channels 30 y or more, DC 99 %, PFHd below 1e-7), pilot valves proved one at a time by a line pressure sensor, all DC 99 %, controller pair at an ASSUMED 1e-8:'); R['PLe']=[]
for i_,n,cat,chs in SF:
    if i_ in ('SF01','SF02','SF03') and cat=='3':
        m,M,dc,db,pl,q,qpl=ev('4',[{p:(v[0],.99) for p,v in c_.items()} for c_ in chs],1e-8); e='e' if min(m)>=30 and qpl=='e' else 'd'; R['PLe'].append([i_,round(m[0]),round(m[1]),float(f'{q:.1e}'),e]); print(f"  {i_}: channels {m[0]:.0f} and {m[1]:.0f} y, PFHd {q:.1e} -> PL {e} by numbers")
print('  not claimable even where the numbers reach e: the controller is certified to PL d and the ankle pin to PL c')
print('  old layout with the gait computer as second channel:',[f"{x[1]:.0f} y, DC {x[2]*100:.0f} %, PL {min(x[4],x[6])}" for x in [ev('3',[dict(press=(7,.9),enc=(3,.9),pilot=(1,.9)),dict(gait=(1,.6),pilot=(1,.9),press=(2,.9))])]],'-> rejected')
e1=pfh(100,100,.9); R['enc24']=24*e1; print(f"  encoders if any one of 24 could be dangerous: 24 x {e1:.1e} = {24*e1:.1e} per h, over PL d. So no single false leg may matter: that is what the lost-leg margin provides")
keep=dict(D); D.update({k:(v[0]*.8,v[1]) for k,v in D.items()}); R['minus20']=[]
for i_,n,cat,chs in SF:
    m,M,dc,db,pl,q,qpl=ev(cat,chs)
    if min(pl,qpl)<('d' if i_!='SF16' else 'c'): R['minus20'].append([i_,n,min(pl,qpl),float(f'{q:.1e}')])
D.update(keep); print('  all MTTFd 20 % lower: these fall below PL d (SF16: c):',R['minus20'])
m,M,dc,db,pl,q,qpl=ev('3',[dict(**OUT1,hv=(5,0.)),SF[1][3][1]]); R['sf02_no_vent_test']=[round(dc*100),min(pl,qpl)]; print(f"  SF02 if the holding valves are never proved shut by themselves: DCavg {dc*100:.0f} %, PFHd {q:.1e}, PL {min(pl,qpl)}")
# ---- 2 networks and controllers
print('--- 2 networks'); F8=135; F4=95       # bits per CAN frame with 8 / 4 data bytes, worst-case stuffing
V1=(10*(1*F8/.010+2*F8/.020))/500e3; M1=5*4*F8/.010/500e3; M2=(3*2*3*F8/.010+20*F8/.1)/500e3
SAF=(6*2*F4/.010+2*F8/.02)/500e3
for k_,v,t in (('safety bus per corner',SAF,'6 encoders as CANopen Safety frame pairs, 10 ms; main controller listens on all four, 500 kbit/s'),('valve bus per corner',V1,'10 CMA sections, command 10 ms, two status frames 20 ms'),('safety backbone A',M1,'5 controllers, 4 frames each 10 ms; one shared backbone would be at 98 %'),('safety backbone B',M2,'three inertial units, display')): print(f"  {k_}: {v*100:.0f} % ({t})"); R['bus '+k_]=round(v*100)
flop=8*60+8*24+28*2*8*12+8*21*2*7*12; print(f"  margin check: 8 leg kinematics, 28 foot pairs x 8 feet, then 8 leg-lost sets: about {flop/1e3:.0f} k operations; at an ASSUMED 20 M operations/s on the safety processor {flop/20e6*1e3:.1f} ms of a 20 ms slow task; pressure trips 14 channels in the 5 ms fast task"); R['margin_ops_k']=round(flop/1e3)
# ---- 3 24 V
L=[('safety controllers',5,12,1),('gait computer',1,80,1),('perception computer',1,100,1),('joint encoders',24,1.2,1),('pressure transmitters',89,.5,1),('ankle pins, inertial units, switches',1,30,1),('lidars',4,20,1),('people-detection cameras',6,5,1),('displays, joysticks, radio stop',1,75,1),('40 CMA sections',40,9,.6),('pilot coils SE1 WE1 SE2 WE2 V1',40,30,.55),('other coils: mode, dump, pumps, slew pin',8,30,.6),('work lights',10,50,1),('beacons, horns, exclusion signs',1,60,1),('engine ECU, aftertreatment, sensors',1,250,.8),('fans, wipers, washers, grease, fire panel',1,350,.6)]
print('--- 3 24 V load for package B (excludes cab heating, ventilation and compressor)'); pk=av=0; R['load24']=[]
for n,q,w,d in L: pk+=q*w; av+=q*w*d; R['load24'].append([n,q,w,d,round(q*w*d)]); print(f"  {n:45s} {q:3d} x {w:5.1f} W, duty {d:.2f}: {q*w*d:5.0f} W")
hold=5*12+30+80+75+60+2*50; print(f"  connected {pk:.0f} W, running {av:.0f} W = {av/28:.0f} A at 28 V; stopped (legs locked, controllers, two lights, beacons) {hold} W: 225 Ah x 24 V x 0.6 lasts {225*24*.6/hold:.1f} h"); R.update(run_W=round(av),conn_W=round(pk),stopped_W=hold,hold_h=round(225*24*.6/hold,1)); print(f"  cable to a rear corner node 14 m, 10 A, 4 mm2: drop {2*14*10*.0178/4:.1f} V")
# ---- 4 signal list
rows=[]; add=lambda *a: rows.append(a); legs=[s+str(i) for s in 'LR' for i in range(1,5)]; corner=lambda x: ('F' if x[1] in '12' else 'R')+x[0]
for x in legs:
    c_=corner(x); 
    for j,r in (('yaw','-40..40 deg'),('hip','-35..40 deg'),('knee','-20..150 deg')): add(f'{x}_{j}_ang','in','SIKO WV58MR','joint pin, inboard side under guard',2,r,'2 channels in one housing, plus foot-pattern check',f'SC-{c_} and SC-M',f'CANopen Safety {c_}, both controllers listen',10,'SF01 SF11','IP65/67; 500 m/s2')
    for p in ('hip_bore1','hip_bore2','hip_rod1','knee_bore','knee_rod','yaw_bore1','yaw_bore2'): add(f'{x}_p_{p}','in','Danfoss DST P92S','cylinder holding block',2,'0..500 bar','dual output; twin bores and valve port pressures compared',f'SC-{c_}','analogue pair, wired',5,'SF01 SF02 SF03 SF11','IP67; 500 g; 20 g')
    for p in ('SE_line','WE_line'): add(f'{x}_p_{p}','in','Danfoss DST P92S','leg valve bank',1,'pilot range TO VERIFY','proves each pilot valve by itself',f'SC-{c_}','analogue, wired',5,'SF01 SF02 test','IP67; 500 g; 20 g')
    add(f'{x}_foot_pin','in','BROSA 0201 family','ankle pin',2,'0..400 kN','independent of cylinder pressure','SC-M','4-20 mA pair, wired past the corner controller',10,'SF01 SF03 SF11 channel 2','IP67, IP69 option')
    for s in range(1,6): add(f'{x}_S{s}_cmd','out','Danfoss CMA200','leg valve bank',1,'2 spools','spool position and 2 port pressures returned','GC',f'CAN valve {c_}',10,'- (supply cut: SF02)','maker data TO VERIFY'); add(f'{x}_S{s}_status','in','Danfoss CMA200','leg valve bank',1,'2 positions, 2 pressures','compared with holding-block pressures','GC',f'CAN valve {c_}',20,'SF02 channel 2','maker data TO VERIFY')
    for v,ctl,sf in (('SE1','GC, supply through SC-M relay','SF02 channel 2'),('WE1','GC, supply through SC-M relay','SF01 SF03 channel 2'),('SE2',f'SC-{c_}','SF02 SF06'),('WE2',f'SC-{c_}','SF01 SF03'),('V1',f'SC-{c_}','SF02')): add(f'{x}_{v}','out','coil per package B','leg valve bank',1,'24 V, off = safe','in series with its twin' if v!='V1' else 'spring shut',ctl,'wired',5 if ctl[0]=='S' else 10,sf,'IP67 connector')
for c_ in ('FL','RL','FR','RR'): add(f'{c_}_p_prefill','in','Danfoss DST P92S','corner accumulator',1,'0..25 bar range TO VERIFY','-',f'SC-{c_}','analogue',10,'SF03','IP67')
for t in ('stance_rail','swing_rail','cutter_rail','cutter_return','slew_A','slew_B','accumulator_dump','pilot_120bar','pilot_16bar'): add(f'C_p_{t}','in','Danfoss DST P92S','central manifold',2 if t in ('cutter_rail','accumulator_dump') else 1,'0..500 bar','-','SC-M','analogue',10,'SF08 EX1' if t in ('cutter_rail','accumulator_dump') else 'SF10' if 'slew' in t else '-','IP67')
for i in (1,2): add(f'IMU{i}','in','SIKO IMS365R','hip frame '+('front' if i==1 else 'rear'),1,'2 tilts, 3 rates','two units compared','SC-M and GC','CANopen Safety backbone B',10,'SF04 SF11 SF12','IP65/67; 490 m/s2'); 
add('IMU3','in','SIKO IMS365R','torso',1,'2 tilts','waist angle check','SC-M','CANopen Safety backbone B',10,'SF10','IP65/67')
for t,sf in (('slew_pin_in_1','SF08'),('slew_pin_in_2','SF08'),('mode_valve_pos','SF08'),('door_closed','SF07'),('seat','SF07'),('belt_buckle','SF07'),('reset','SF05'),('exclusion_key_1','EX2'),('exclusion_key_2','EX2'),('maintenance_key_1','EX1'),('maintenance_key_2','EX1'),('leg_props_stowed','EX1'),('radio_stop_1','EX3'),('radio_stop_2','EX3')): add(t,'in','switch, model TO VERIFY' if 'radio' not in t else 'Cattron Safe-E-Stop','see tag',1,'on/off','pair' if t[-1] in '12' else 'valve pressure compared','SC-M','wired',10,sf,'IP67 switches; radio receiver IP30, in sealed box')
for i,p in enumerate(('cab left','cab right','frame front left','frame front right','frame rear left','frame rear right')): add(f'ESTOP{i+1}','in','emergency stop button, two contacts',p,2,'on/off','two contacts, pulse tested','SC-M','wired loop',10,'SF06','IP67')
for t in ('waist_ang','boom_ang','stick_ang','tilt_ang','brace_1_ang','brace_2_ang'): add(t,'in','SIKO WV58MR','arm joint',2,'deg','2 channels','SC-M' if t=='waist_ang' else 'SC-M and GC','CANopen Safety torso',10,'SF10' if t=='waist_ang' else 'EX4','IP65/67')
for i in range(1,5): add(f'arm_p_{i}','in','Danfoss DST P92S','arm cylinder holding valve',2,'0..500 bar','feed force from pressure and arm angles','SC-M','analogue pair, wired',10,'EX4','IP67; 500 g; 20 g')
add('hitch_pin','in','BROSA 0201 family','cutter hitch',2,'force, 2 axes TO VERIFY','independent of cylinder pressure','SC-M','4-20 mA pair, wired',10,'EX4','IP67, IP69 option')
for t in ('joy_left','joy_right'): add(t,'in','Gessmann V28 class','cab armrest',2,'2 axes, enable, 6 buttons','redundant Hall','SC-M and GC','CANopen Safety torso',10,'SF07 SF08','IP67')
for t in ('fuel_level','water_level','oil_level','oil_temp','filter_1','filter_2','filter_3','cutter_speed','ambient_temp'): add(t,'in','per package B or TO VERIFY','tank or line',1,'-','-','GC','analogue or pulse',100,'SF08 read-back' if t=='cutter_speed' else '-','IP67')
for i,p in enumerate(('front','rear','left','right')): add(f'LIDAR{i+1}','in','Ouster OS0',p,1,'point cloud 10 Hz','overlapping views','PC','Ethernet M12',100,'- (foothold aid)','IP68/IP69K')
for i in range(6): add(f'PCAM{i+1}','in','Blaxtair AI camera','around the machine',1,'person flag, picture','overlapping views','PC and display','CAN and video',300,'- (aid, no PL claimed)','IP69K/IP67')
for t,sf in (('mode_valve_a','SF08'),('mode_valve_b','SF08'),('accumulator_dump','EX1'),('P1_destroke','SF06'),('P2_destroke','SF08'),('engine_stop_ECU','SF06'),('engine_supply_relay','SF06'),('leg_enable_relay_1','SF01 SF02 SF03'),('leg_enable_relay_2','SF01 SF02 SF03'),('CMA_supply_relay_1','SF02 SF06'),('CMA_supply_relay_2','SF02 SF06'),('slew_pin','SF08'),('horn_before_move','SF05'),('beacon','-'),('exclusion_sign','EX2')): add(t,'out','coil, relay or lamp per package B','central manifold or panel',1,'24 V, off = safe' if sf!='-' else '24 V','read back','SC-M','wired',10,sf,'IP67 connector')
for t in ('ENGINE_J1939','DISPLAY_1','DISPLAY_2','HEADSET_TONE'): add(t,'in/out','per packages B and D','-',1,'-','-','GC','CAN or Ethernet',100,'-','cab or engine')
with open(HERE/'signal_list.csv','w',newline='') as f_: w=csv.writer(f_); w.writerow('tag,direction,device,location,channels,range,redundancy or check,destination,network,period_ms,safety function,environment rating (maker excerpt)'.split(',')); w.writerows(rows)
ni=sum(r[1]!='out' for r in rows); R['signals']=[len(rows),ni]; cnt=lambda s: sum(r[2]==s for r in rows); R['counts']={'P92S':cnt('Danfoss DST P92S'),'WV58MR':cnt('SIKO WV58MR'),'IMS365R':cnt('SIKO IMS365R')}; ai=2*14+1+4; print(f"--- 4 signals: {len(rows)} rows, {ni} in; {R['counts']}; each corner safety controller needs {ai} analogue inputs and 6 safe outputs")
json.dump(R,open(HERE/'calc_safety_results.json','w'),indent=1)
# ---- 5 bill of materials
E='engineering estimate, no quotation'; B_=[]
def it(id,name,qty,mob,maker,model,kg,gbp,wk,sup,src,st): B_.append(dict(id=id,name=name,assembly='CS',qty=qty,make_or_buy=mob,maker=maker,model=model,unit_mass_kg=kg,unit_cost_gbp=dict(value=gbp,basis=E if gbp is not None else 'costed by package B'),lead_time_weeks=dict(value=wk,basis=E if wk is not None else 'unknown'),supplier=sup,source=src,status=st))
nP,nE,nI=[R['counts'][k] for k in ('P92S','WV58MR','IMS365R')]
it('E-01','Safety controller (4 corner, 1 main)',5,'buy','TTControl / HYDAC','HY-TTC 580',1.5,2200,16,'HYDAC','S-E1','TO VERIFY: analogue inputs per unit (33 needed), 5 ms task, mass')
nPe=nP-56      # 56 leg transmitters are in package B's bill
it('E-02','Gait computer, prototype',1,'buy','dSPACE','MicroAutoBox III',6,45000,16,'dSPACE','S-E8','TO VERIFY: IP rating (goes in sealed box), mass; series unit chosen later')
it('E-03','Perception computer',1,'buy','Advantech','REX-52N',5,5000,12,'Advantech','S-E12','TO VERIFY: supply voltage, mass')
it('E-04','Joint angle encoder, redundant',nE,'buy','SIKO','WV58MR',.35,650,10,'SIKO','S-E5','PL d per maker; MTTFd and shock on the leg TO VERIFY')
it('E-05','Encoder guard, shaft coupling and bracket',nE,'make','-','-',1.0,150,8,'machine shop','-','screws to the sensor pads A provides on the pin ends')
it('E-06','Pressure transmitter, SIL 2: 16 pilot lines, 13 central, 4 arm. The 56 leg units are in package B bill; use this model there',nPe,'buy','Danfoss','DST P92S',.15,240,10,'Danfoss','S-E4','500 bar range and 16 bar range TO VERIFY')
it('E-07','Inertial unit, safety rated',nI,'buy','SIKO','IMS365R',.5,1100,10,'SIKO','S-E6','certificate TO VERIFY (sources disagree)')
it('E-08','Ankle load pin, redundant, made to measure (extra mass over a plain pin)',8,'buy','BROSA','0201 family, special',1.5,2800,20,'BROSA','S-E10','PL c only; used for diagnosis')
it('E-23','Hitch load pin for the feed-force limiter, made to measure',1,'buy','BROSA','0201 family, special',4,3500,20,'BROSA','S-E10','needed by package C CR-C3; two-axis version TO VERIFY')
it('E-09','Lidar for footholds',4,'buy','Ouster','OS0',.45,7000,10,'Ouster','S-E7','current shock data TO VERIFY')
it('E-10','People-detection camera set',6,'buy','Arcure','Blaxtair AI camera',1.2,2200,8,'Blaxtair','S-E13','no performance level claimed; range TO VERIFY')
it('E-11','Lidar bracket with wash and air nozzle',4,'make','-','-',2.0,350,8,'machine shop','-','to design')
it('E-13','Radio emergency stop: receiver and 5 worn units',1,'buy','Cattron','Safe-E-Stop',3,9000,12,'Cattron','S-E11','UK 433 MHz version and PL TO VERIFY')
it('E-15','Slew pin, mode valve and leg-prop switches',1,'buy','various','TO VERIFY',3,900,6,'distributor','-','model open')
it('E-16','Leg harness: screened, hose-loop routed, sealed connectors',8,'make','igus cable','chainflex CF9 / CF77.UL.D',11,3200,10,'harness shop','S-E16','flex life at leg radius TO VERIFY')
it('E-17','Hip frame, waist and torso harness',1,'make','-','-',85,24000,12,'harness shop','-','to design')
it('E-18','Corner bracket, guard and moulded M12 junctions (controller itself is IP67, no box)',4,'make','-','-',6,1100,8,'panel shop','-','to design')
it('E-19','Main electrics box, fuses, relays, 24 V distribution',1,'make','-','-',45,11000,10,'panel shop','-','to design')
it('E-20','Network switches, terminators, service port',1,'buy','various','TO VERIFY',4,2500,8,'distributor','-','model open')
it('E-22','Batteries 12 V 225 Ah, isolators, second alternator (mass only)',1,'buy','various','per package B',145,None,None,'package B','package B bom','mass here as B asked; B bill also lists the set, at 60 kg, which looks low')
tot=sum(i['qty']*i['unit_mass_kg'] for i in B_); cost=sum(i['qty']*(i['unit_cost_gbp']['value'] or 0) for i in B_); yaml.safe_dump({'package':'E_controls_sensors','note':'All prices and lead times are engineering estimates, not quotations. Carried in other bills, model chosen here: joysticks (Gessmann V28 class), displays, emergency stops, trapped keys (Rockwell 440T Prosafe), work lights, foot cameras in D; 56 leg pressure transmitters (Danfoss DST P92S) in B.','items':B_},open(HERE/'bom.yaml','w'),sort_keys=False,width=200); R.update(mass_kg=round(tot),cost_gbp=round(cost)); print(f"--- 5 mass {tot:.0f} kg of 500 ({500-tot:.0f} spare); hardware GBP {cost/1e3:.0f} k one machine (estimate); spares and second set for the rig x2.0 = {cost*2/1e3:.0f} k")
# ---- 6 staffing (estimate)
P=[('Functional safety: plan, analysis, assessor support',5.0),('Safety controller software and its verification',6.0),('Gait, balance and load-sharing control',8.0),('Perception and foothold map',5.0),('Machine simulation and hardware-in-the-loop rig',5.5),('Electrics, harness, electromagnetic compatibility',5.0),('Operator interface software',2.5),('Single-leg bench, valve and landing tests',4.0),('Tethered and quarry trials, controls share',7.0)]
s=sum(x for _,x in P); print('--- 6 staffing (estimate, person-years):',P,f'total {s:.0f}, range {s*.8:.0f}-{s*1.4:.0f}; at 120 k GBP {s*.12:.1f} M'); R.update(staff_py=s)
json.dump(R,open(HERE/'calc_safety_results.json','w'),indent=1)
