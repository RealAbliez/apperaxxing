"""Package B, part 2: cylinders, slew relief, cutter circuit, engine, fuel, cooling, cold start, oil, hoses, 24 V, masses. Run calc_gait.py and calc_hold.py first (gait.json, hold.json), then: python calc_system.py (about 40 s)."""
import json,math,time,numpy as np; from legflow import *
t0=time.time(); G=json.load(open(HERE/'gait.json')); HO=json.load(open(HERE/'hold.json')); RL=350.; LD=json.load(open(HERE.parent/'loads/loads.json')); W=LD['machine']['weight_kN']; P_=lambda s:print('\n== '+s); ENG,RPM=315.,1700.; AUX=c['drive']['aux_kW']; EP,EG=.90,.97
lev,upS=G['cases']['level 0.25 m/s'],G['cases']['25 deg up 0.10 m/s']
P_('1. CYLINDERS'); E=210e9
rng=LD['cylinder_pin_length_range_m']; Fm={'hip':LD['joints']['hip_cyl_force_each_push_pull'][0],'knee':LD['joints']['knee_cyl_force_push_pull'][0],'yaw':LD['joints']['yaw_torque']/K['yaw']['arm_m']*A['yaw']/(A['yaw']+AN['yaw'])}
dead={}
for k in ('hip','knee','yaw'):
    D,d,st=K[k]['bore']/1e3,K[k]['rod']/1e3,K[k]['stroke_m']; I=math.pi/64*d**4; Lmax=rng[k][1] if k in rng else 1.30; F350=350e5*A[k]/1e3; pcr=math.pi**2*E*I/Lmax**2/1e3; kk=1.2; hoop=35*(kk*kk+1)/(kk*kk-1)
    s=f"  {k}: {K[k]['n']} x {D*1e3:.0f}/{d*1e3:.0f} stroke {st} m; push {Fm[k]:.0f} kN in service, {F350:.0f} kN at 350 bar; Euler on the rod alone over {Lmax:.2f} m {pcr:.0f} kN, factor {pcr/F350:.0f}; rod stress {F350/(math.pi/4*d*d)/1e3:.0f} MPa; tube hoop {hoop:.0f} MPa at 350 bar (outside/bore 1.2)"
    if k in rng: a,b=rng[k]; s+=f"; used stroke {b-a:.3f} m, {(st-(b-a))/2*1e3:.0f} mm spare each end; closed dead length {a-(st-(b-a))/2-st:.3f} m"; dead[k]=a-(st-(b-a))/2-st
    print(s)
dead['yaw']=1.10-K['yaw']['stroke_m']/2-K['yaw']['stroke_m']; ser=dict(hip=(.720,.750),knee=(.800,.800),yaw=(.622,.622)); print('  closed dead length against the Liebherr 380 bar series (closed length minus stroke; 190/140 and 190/125, 220/150, 160/110):',{k:f'{dead[k]:.2f} m available, {ser[k][0]:.2f}-{ser[k][1]:.2f} needed' for k in ser},'-> no series cylinder fits; short-built cylinders are needed')
print('   piston speeds m/s',{k:round(v,2) for k,v in G['vpk'].items()},'; travel km in 5 000 h',{k:round(v) for k,v in G['travel_km'].items()})
Iy=G['Iy']; om=G['vpk']['yaw']/K['yaw']['arm_m']; Ek=.5*Iy*om**2; cl=.03; print(f"  yaw end stop: swinging leg {Ek/1e3:.1f} kJ at full speed; a 30 mm cushion on both cylinders (annulus of one, bore of other shut) needs {Ek/cl/(A['yaw']+AN['yaw'])/1e5:.0f} bar mean"); mr=.1*Fm['hip']*.05; print(f"  side load: spherical bearing friction 0.1 x 50 mm x {Fm['hip']:.0f} kN = {mr:.1f} kNm; rod bending {mr*1e3/(math.pi/32*.125**3)/1e6:.0f} MPa; gland force over 0.25 m guide length {mr/.25:.0f} kN = {mr/.25*1e3/(.125*.06)/1e6:.1f} MPa on a 60 mm guide ring")
P_('2. SLEW CYLINDERS AND RELIEF'); tM,cg0=f.masses(c,'mine'); ws=tM*g; ax=np.array(c['slew']['axis'],float); SB=dict(bore=.140,rod=.090,r=.65,xb=-1.75)     # lug radius r on the ring, base pins xb behind the axis at y=+/-r
As=math.pi/4*SB['bore']**2; Aa=As-math.pi/4*SB['rod']**2
def arms(psi):
    o=[];L=[]
    for s in (1,-1): lug=np.array([-SB['r']*math.sin(psi)*s,SB['r']*math.cos(psi)*s]); b=np.array([SB['xb'],SB['r']*s]); u=lug-b; L.append(np.linalg.norm(u)); u=u/L[-1]; o.append(abs(lug[0]*u[1]-lug[1]*u[0]))
    return o,L
ps=np.radians(np.arange(-40,41,5)); T1=[1e5*(As*arms(p)[0][0]+Aa*arms(p)[0][1])/1e3 for p in ps]; T1+= [1e5*(Aa*arms(p)[0][0]+As*arms(p)[0][1])/1e3 for p in ps]; Ls=[x for p in ps for x in arms(p)[1]]; tmin,tmax=min(T1),max(T1); print(f"  2 x {SB['bore']*1e3:.0f}/{SB['rod']*1e3:.0f} mm, lug radius {SB['r']} m, pin length {min(Ls):.2f}-{max(Ls):.2f} m (stroke {max(Ls)-min(Ls)+.04:.2f} m, closed dead length {min(Ls)-.02-(max(Ls)-min(Ls)+.04):.2f} m, rod Euler factor at 350 bar {math.pi**2*210e9*math.pi/64*SB['rod']**4/max(Ls)**2/(350e5*As):.1f}); torque per bar {tmin:.3f}-{tmax:.3f} kNm over +/-40 deg")
sl=[i for i in c['masses'] if i.get('slews')]; msl=sum(i['kg'] for i in sl)*GROW; off=sum(i['kg']*(np.array(i.get('pos_mine',i['pos']))[:2]-ax) for i in sl)/sum(i['kg'] for i in sl); arm=float(np.linalg.norm(off)); t=c['tool']; rt=6.2-ax[0]; Fw,Fs=f.working_force_kN(t)*1.25,t['max_cutting_force_kN']*1.25; Tg=msl*g/1e3*math.sin(math.radians(10))*arm
hold1,hold2=.1*Fw*rt+Tg,.1*Fs*rt+Tg; print(f"  must hold: slope {Tg:.0f} kNm ({msl/1e3:.1f} t at {arm:.2f} m on 10 deg) + 10 % side force {.1*Fw*rt:.0f} = {hold1:.0f} kNm in M1 ({hold2:.0f} at the M2 force)")
feet=[x['foot'] for x in c['legs']]; pts_=np.array(feet,float); mu=f.S['mu_mine']['value']; th=math.radians(10); D_=f.P['cutting_model']
def slide(Ft,Tr):
    """lowest sliding factor with cutter forces plus a lateral push at the tool from slew torque Tr (kNm)"""
    w=(99,None)
    for cn,p in t['cut_points'].items():
        p=np.array(p,float); psi=f.heading(c,p); face=-np.array([math.cos(psi),math.sin(psi),0]); e=np.cross(face,[0,0,1.]); cg=f.cog_slewed(c,psi); rr=float(np.linalg.norm(p[:2]-ax))
        base=[F for k,F in f.tool_forces({**t},face,Ft*1e3,1.,'axis_horizontal') if k[-1]==1] if Ft else [np.zeros(3)]
        for F0 in base:
            F0=F0-(F0@e)*e if Ft else F0
            for s in (-1,1):
                F=F0+s*Tr/rr*1e3*e
                for az in range(0,360,45):
                    a=math.radians(az); gv=ws*np.array([math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),-math.cos(th)]); R=gv+F; N=-R[2]; Mo=np.cross(cg,gv)+np.cross(p,F); q=np.array([Mo[1],-Mo[0]])/N
                    if N<=0 or f.margin(feet,q)<=0: return 0,cn
                    v=f.slide_fos(pts_,mu*f.loads(feet,q,N),R[:2],Mo[2]); w=min(w,(float(v),cn),key=lambda x:x[0])
    return w
p_set=140.; tol=.10; Tlo,Thi=p_set*(1-tol)*tmin,p_set*(1+tol)*tmax; print(f"  relief {p_set:.0f} bar +/-{tol*100:.0f} %: holds at least {Tlo:.0f} kNm (margin {Tlo/hold1:.2f} on M1, {Tlo/hold2:.2f} on M2) and opens by {Thi:.0f} kNm = {Thi/rt:.0f}-{Thi/3.7:.0f} kN at the tool; Phase 1 set 200 kNm")
for nm,F,T in (('slew alone, cutter not cutting',0,Thi),('M1 with the slew pushing at its highest relief torque',Fw,Thi),('M2 with the slew pushing at its highest relief torque',Fs,Thi)): v=slide(F,T); print(f"  {nm}: sliding factor {v[0]:.2f} at {v[1]}")
lo,hi=Thi,3000.
while hi-lo>10: mid=(lo+hi)/2; lo,hi=(mid,hi) if slide(0,mid)[0]>1 else (lo,mid)
print(f"  without the cutter pushing the machine would first slide at {lo:.0f} kNm, {lo/Thi:.1f} x the highest relief torque")
qsl=(As+Aa)*SB['r']*math.radians(10)*6e4*1.0; print(f"  slew at 10 deg/s needs {qsl:.0f} l/min")
P_('3. CUTTER CIRCUIT'); kF=80/380; Qc=float(HO['drum']['65'][0]); pr=150e3/(65*math.pi/30)*380/34000; print(f"  maker: 34 000 Nm and 80 kN at 380 bar, so {kF:.4f} kN per bar; 150 kW at 65 rpm needs {pr:.0f} bar and {Qc:.0f} l/min at the motor (95 % volumetric and mechanical) = {pr*kF:.1f} kN"); 
for n,s,tl,ov in (('pump pressure cut-off',330,.02,0),('main relief at the pump block',345,.03,12),('second relief at the hitch',350,.03,15)): print(f"  {n} {s} bar: highest pressure {s*(1+tl)+ov:.0f} bar = {(s*(1+tl)+ov)*kF:.1f} kN (limit 80)")
dpc=20.*(Qc/350)**2; cutp=(pr+dpc)*Qc/600/EP/EG; print(f"  shaft power at the 150 kW limit incl. {dpc:.0f} bar hose loss: {cutp:.0f} kW")
P_('4. ENGINE'); boom=20/EP/EG; cut=cutp+boom+AUX; clr=200*150/600/EP/EG+AUX   # rake: 150 l/min at 200 bar [A-B6]
rows=[('cutting, cutter at full power, arm moving 20 kW',cut),('level walk 0.25 m/s',lev['shaft']),('25 deg up 0.10 m/s',upS['shaft']),('clearing with the brace arm',clr)]
for n,p in rows: print(f"  {n}: {p:.0f} kW")
pk=max(p for _,p in rows); print(f"  highest steady need {pk:.0f} kW: {pk/285*100:.0f} % of TAD1182VE (285 kW), {pk/ENG*100:.0f} % of TAD1183VE (315 kW at 1 700 rpm), {pk/405*100:.0f} % of TAD1385VE (405 kW)"); Tq=pk*1e3/(RPM*math.pi/30); print(f"  torque {Tq:.0f} Nm at 1 700 rpm; rated {ENG*1e3/(RPM*math.pi/30):.0f} Nm; maker's peak 1 938 Nm at 1 400 rpm")
for n,q in (('swing',lev['q_swing_mean']*1.05),('cutter',Qc),('stance, up-slope',upS['q_stance_mean']+upS['q_preload'])): print(f"  pump for {n}: {q:.0f} l/min = {q/.95/RPM*1e3:.0f} cm3 at 1 700 rpm (A11VLO260 gives {260*RPM/1e3*.95:.0f} l/min)")
P_('5. ENERGY AND FUEL, 8 h'); ts=P['duty']['time_split']; h=8; e={'cutting':h*ts['cutting']*(.75*cutp+boom*.5+AUX),'walking':h*ts['repositioning_walking']*(.8*lev['shaft']+.2*upS['shaft']),'clearing':h*ts['clearing']*clr,'idle or service':h*ts['idle_or_service']*AUX}; tot=sum(e.values()); sfc=f.C['diesel_sfc_kg_kwh']; kg=tot*sfc
L=kg/.84; hv=kg*43./44./.78; print('  ',{k:round(v) for k,v in e.items()},f"= {tot:.0f} kWh at the shaft; {kg:.0f} kg = {L:.0f} l diesel or {hv:.0f} l HVO; +20 % {1.2*hv:.0f} l; tank 550 l, 520 usable: {520/hv:.2f} shifts on HVO; DEF at 6 % {.06*L:.0f} l of 40 l")
P_('6. HEAT AND COOLING at 35 C, 400 m'); qw=lev['shaft']-AUX; qs=upS['shaft']-AUX-W*.1*math.sin(math.radians(25)); qc=(cut-AUX)-150; oil=max(qw,qs,qc); print(f"  heat into oil: level walk {qw:.0f}, up-slope {qs:.0f}, cutting {qc:.0f} kW")
cool,cac=.45*ENG,.20*ENG; hp=oil*1.15+cool+cac; rho=101325*math.exp(-400/8434.)/287/308.15; mdot=hp/1.006/25; Va=mdot/rho; print(f"  design: oil cooler {oil*1.15:.0f} kW (15 % spare), coolant {cool:.0f} and charge air {cac:.0f} kW with the engine at its full 315 kW; total {hp:.0f} kW")
fan=Va*900/.55/1e3; print(f"  air {rho:.2f} kg/m3, rise 25 K: {Va:.1f} m3/s, {Va/8:.1f} m2 of core at 8 m/s, fans {fan:.0f} kW at 900 Pa and 55 %; at the level-walk heat load ({qw+.65*lev['shaft']:.0f} kW) {fan*((qw+.65*lev['shaft'])/hp)**3:.0f} kW")
print(f"  oil 75 C in the tank against 35 C air: cooler duty {oil*1.15/40:.1f} kW/K; cooling mass at 1.7 kg/kW {1.7*hp:.0f} kg (budget 885)"); print(f"  auxiliaries: fans {fan*((qw+.65*lev['shaft'])/hp)**3:.0f} + pilot and make-up 6 + alternator 5 + cab 4 + water and grease 2 = {fan*((qw+.65*lev['shaft'])/hp)**3+17:.0f} kW walking (allowed {AUX})")
P_('7. OIL, COLD START'); ZZ=lambda v:math.log10(math.log10(v+.7)); T_=lambda x:math.log10(x+273.15); B_=(ZZ(46)-ZZ(8.0))/(T_(100)-T_(40)); nu=lambda x:10**10**(ZZ(46)-B_*(T_(x)-T_(40)))-.7
print('  HVLP 46 viscosity mm2/s',{x:round(nu(x)) for x in (-10,0,10,20,50,75,90)},'(pump: start limit 1 600, best 16-36)')
cylv=8*(2*A['hip']*K['hip']['stroke_m']+A['knee']*K['knee']['stroke_m']+2*A['yaw']*.42)*1e3; inc=.62*cylv; acc=4*18+8+8; lines=130; tank=480; oilv=inc+acc+lines+tank; print(f"  oil: leg cylinders {inc:.0f} (62 % extended; {cylv:.0f} full), arms and slew 60, accumulators {acc}, lines {lines}, tank {tank}: {oilv+60:.0f} l = {(oilv+60)*.87:.0f} kg; tank turnover {tank/(lev['q_swing_mean']*1.05+lev['q_stance_mean']+lev['q_preload'])*60:.0f} s")
print(f"  largest tank level change, all legs from 40 to 85 % stroke: {8*.45*((2*A['hip']+A['knee']+2*A['yaw'])-(2*AN['hip']+AN['knee']+2*AN['yaw']))*1e3*.55:.0f} l"); en=(oilv+60)*.87*1.95*30/3600; print(f"  warm-up from -10 to 20 C: {en:.0f} kWh, {en/80*60:.0f} min with 80 kW of throttling")
P_('8. PIPE AND HOSE VELOCITIES')
for n,q,d,k in (('swing rail main, half the peak each way from AC2',lev['q_swing_peak']/2,38.1,2),('swing rail branch to a leg',lev['q_swing_peak']/2,50.8,1),('stance rail main',upS['q_stance_peak'],31.8,1),('hip rod 1',upS['sec']['hip'],25.4,1),('knee rod',G['cases']['25 deg down 0.10 m/s']['sec']['knee'],38.1,1),('yaw rods',lev['sec']['yaw'],25.4,1),('prefill to a leg, 3 hoses',lev['pre_peak_leg'],50.8,3),('return main',lev['q_swing_mean']+lev['q_stance_mean'],63.5,1),('cutter pressure and return',Qc,38.1,1),('pump suction',Qc,88.9,1)):
    v=q/6e4/k/(math.pi/4*(d/1e3)**2); print(f"  {n}: {q:.0f} l/min, {k} x {d} mm bore, {v:.1f} m/s, {.03/(d/1e3)*870*v*v/2/1e5:.2f} bar/m")
P_('9. 24 V'); L24={'controllers, displays, radio':25,'56 valve sections, 3 feed valves and pilots':47,'sensors':6,'lights':18,'cab fans and HVAC controls':20,'cameras and wipers':8,'engine and aftertreatment':12,'fire, pumps, grease':8}; tA=sum(L24.values()); print(f"  {tA} A at 28 V = {tA*28/1e3:.1f} kW; electric cab compressor 3 kW adds {3000/28:.0f} A; the engine's own alternator, the second alternator and the batteries are in package E")
P_('10. MASS'); FE=json.load(open(HERE/'feed.json')); s6=24.7+5*(77.4-24.7)/7
leg={'cylinders (common mass rule)':2*cyl_mass(190,K['hip']['stroke_m'])+cyl_mass(220,K['knee']['stroke_m'])+2*cyl_mass(160,.42),'prefill valves (6 NG40, 1 NG32)':6*4.2+3.5,'holding blocks, 15 checks 4CK300, 8 checks 4CK120, 9 reliefs':15*.86+8*.28+7*.3+2*.5+30/19*(15+8*(1.3125/1.625)**3),'hoses, pipes, guards':50,'sensors and wiring':10}; pw={'engine set (1 450)':{'TAD1183VE':1057,'aftertreatment [A]':180,'coupling, mounts, intake, exhaust [A]':190},'cooling (885)':{'cores and fans':1.7*hp,'ducts and frame [A]':60},'pumps (640)':{'2 x A11VLO260':276,'splitter PVG 350 B':160,'fan and pilot pumps [A]':60,'brackets, couplings [A]':60},'fuel (650)':{'fuel':550*.84,'DEF':44,'tank':145},'oil (1 350)':{'oil':(oilv+60)*.87,'tank, filters [A]':330,'remote shut-offs [A]':40},'central valves (1 625)':{'8 leg valve banks, 6 sections each':8*s6,'V1 and pilot blocks [A]':8*15,'rail, mode, cutter, slew manifolds [A]':155,'pilot drains, two per leg [A]':10,'arm control valve, 8 sections':77.4,'second arm shut-off: 2 cartridges, 2 covers, pilot, block [A]':.75+6.5+1.5+15,'feed block with monitored spools and line caps':FE['feed_block_kg'],'accumulators':102+63+4*42,'rails: stance 9 m x 5, swing 18 x 5, tank 9 x 8, prefill 9 x 5 kg/m, pilots 10, waist loop 50, fittings 30 % [A]':1.3*(45+90+72+45+10+50)}}
print('  block steel [A]: 30 kg for 19 large cavities scaled per cavity by thread size cubed (1-5/16 against 1-5/8 in)'); print(f"  per leg {sum(leg.values()):.1f} kg of 1 215:",{k:round(v) for k,v in leg.items()}); T=0
for k,v in pw.items(): T+=sum(v.values()); print(f"  {k}: {sum(v.values()):.0f}",{a:round(b) for a,b in v.items()})
print(f"  power total {T:.0f} kg of 6 600; the walk-on valve cover, {FE['cover_kg']:.0f} kg, is on the access line as package D asked, not in this total")
P_('11. SPILL AND FIRE DATA'); ao=lambda v,p0,p:v*(1-((p0+1)/(p+1))**(1/1.3)); sw_=390*1.5/60+ao(32,145,215); st_=(upS['q_stance_mean']+upS['q_preload'])*1.5/60+ao(20,150,300); pf_=ao(50,9,16); print(f"  total oil {oilv+60:.0f} l. Burst hose, pumps stopped in 1.5 s [A]: swing rail {sw_:.0f} l, stance rail {st_:.0f} l, prefill corner {pf_:.0f} l plus the line; suction or return line at the tank up to {tank} l without a shut-off, with the remote shut-offs shut in 5 s [A] {Qc/60*5:.0f} l at full pump flow or less; fuel 550 l behind its own shut-off")
print('  spring-shut remote valves (CR-D4): 2 pump suctions, 1 fan and pilot pump suction, 1 prefill return and make-up, fuel feed, fuel return, tank drains plugged. Suction valves have position switches: engine start blocked unless open; fire handle stops the engine first')
P_('12. COLD START ON TWO 12 V 180 Ah BATTERIES (CR-E10), -10 deg C'); O12={}
crank=lambda fmep,vis,cd=2e5,n=130.:(fmep*1e5*10.84e-3/(4*math.pi)+1.15*2*cd*260e-6/2/math.pi*vis*1e-6*870*n*math.pi/30)      # engine friction (mean friction pressure bar) + drag of two pumps at zero stroke with small pumps; Nm at 130 rpm
print('  assumed [A-B11]: cranking 130 rpm, friction 4 bar cold and 2.5 bar with a block heater, pump drag 2e5 x viscosity x speed x displacement, starter 55 % at 18 V or more, cables 1.5 mohm. No maker data for starter or battery')
for nm,cca in (('1 000 A (EN) type',1000.),('1 400 A (EN) type',1400.)):
    ri=(12.2-7.5)/cca; I=(24.4-18)/(2*ri+.0015); Pm=I*18*.55/1e3
    for cn,fm,vv in (('no heating',4.,nu(-10)),('block heater, oil tank at 10 C',2.5,nu(10))):
        Tq=crank(fm,vv); Pn=Tq*130*math.pi/30/1e3; O12[f'{nm}, {cn}']=[round(Pm,1),round(Pn,1),round(1.2*Pn,1)]; print(f"  {nm}, {cn}: {I:.0f} A gives {Pm:.1f} kW at the crank; needs {Tq:.0f} Nm = {Pn:.1f} kW ({1.2*Pn:.1f} with +20 %) -> {'pass, %.0f %% spare'%((Pm/Pn-1)*100) if Pm>=1.2*Pn else 'pass, thin' if Pm>=Pn else 'FAIL'}")
hold=450/24.; cap=180*.8*.95; print(f"  three 15 s attempts at 800 A use {3*15*800/3600:.0f} Ah. Stopped load 450 W = {hold:.1f} A; keeping 50 % of a cold battery ({cap:.0f} Ah usable at -10 C) for the start limits the stopped time to {cap*.5/hold:.1f} h, against 5.8 h to 60 % discharge at 20 C")
json.dump(dict(cold=O12,hold_h=cap*.5/hold,engine_kw=ENG,need_kw=pk,heat_oil=oil,heat_total=hp,air_m3s=Va,oil_l=oilv+60,fuel_l=L,hvo_l=hv,energy_kwh=tot,slew_relief_bar=p_set,power_mass=T,leg_mass=sum(leg.values())),open(HERE/'system.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
