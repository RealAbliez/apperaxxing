"""Package D: cab and safety calculations. Geometry, mass and limits from params.yaml; ROPS loads from phase2/loads/loads.json.
Prints every key figure in report.md. Run rops_fe.py (cases base, plus20, t10) and visibility.py first: their json results are read here.
(A) marks an assumption. Run stability_d.py and vibration.py first too. Run time about 5 s."""
import os; os.environ.setdefault('OMP_NUM_THREADS','1')
import sys,json,math,csv,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); from machine import f,P,M
G=9.81; c=M(); L=json.load(open(H.parent/'loads/loads.json')); R=L['cab_ROPS_ISO3471_crawler_row_over_59.5t']; m=L['machine']['mass_kg']; W=m*G/1e3
def h(t): print('\n## '+t)
def sh(k,v,u='',lim=None,ok=None): print(f'  {k}: {v} {u}'+(f'  [limit {lim}]' if lim is not None else '')+('' if ok is None else ('  PASS' if ok else '  FAIL')))
r1=lambda x,n=1: round(float(x),n) if n else int(round(float(x)))
print('params',P['meta']['revision'],'mass',m,'kg')
# ------------------------------------------------------------------ 1. cab envelope
h('1 Cab envelope and operator fit')
X,Y,Z=(.05,1.75),(.45,1.85),(3.05,4.80); SIP=(.80,1.15,3.57); post=(.12,.20); head=(.135,.165,1.01); torso=(.25,.65)  # DLV half sizes and heights above SIP (A); only the 270 x 330 head is confirmed (ISO 3471)
inw=Y[1]-Y[0]-2*post[1]; sh('outside length x width x height',f'{X[1]-X[0]:.2f} x {Y[1]-Y[0]:.2f} x {Z[1]-Z[0]:.2f}','m'); sh('clear width between posts',r1(inw,2),'m'); sh('floor to roof plate',r1(Z[1]-.01-Z[0]-.09,2),'m')
sh('head of DLV below roof plate',r1((Z[1]-.01-SIP[2]-head[2])*1e3,0),'mm'); sh('eye height above ground, 0.68 m above SIP (ISO 5006); small slumped operator 0.585',f'{SIP[2]+.68:.2f}; {SIP[2]+.585:.2f}','m')
ax=c['slew']['axis'][0]; sh('radius swept by cab corners about the slew axis',r1(max(math.hypot(x-ax,Y[1]) for x in X),2),'m')
# ------------------------------------------------------------------ 2. ROPS by hand
h('2 ROPS, plastic hinge calculation (ISO 3471:2008, crawler row above 59.5 t)')
Fl,Ul,Fv,Fx=R['lateral_kN'],R['lateral_energy_kJ'],R['vertical_kN'],R['longitudinal_kN']; assert abs(10*m/1e3-Fl)<1 and abs(2.03*m/1e3-Ul)<1
hh,bb,t,fy=200.,120.,12.5,355.
def Wp(a,b,t): return (b*a*a-(b-2*t)*(a-2*t)**2)/4e3        # cm3
def I(a,b,t): return (b*a**3-(b-2*t)*(a-2*t)**3)/12e4       # cm4
A=hh*bb-(hh-2*t)*(bb-2*t); My,Mz=Wp(hh,bb,t)*fy/1e3,Wp(bb,hh,t)*fy/1e3; h0=1.45  # hinge to hinge: between the 1.55 m centre-line height and the 1.35 m clear height
sh('post and ring section',f'RHS {hh:.0f} x {bb:.0f} x {t}, S355NH, area {A:.0f} mm2, {A*7.85e-3:.1f} kg/m'); sh('flat width / thickness (class 1 limit)',r1((hh-3*t)/t),'', r1(33*math.sqrt(235/fy)),(hh-3*t)/t<33*math.sqrt(235/fy))
sh('plastic moment strong / weak',f'{My:.0f} / {Mz:.0f}','kNm')
Fp,Fpx=8*My/h0,8*Mz/h0; k=54e3; de=Fp/k; Dl=Ul/Fp+de/2   # 54 kN/mm initial stiffness from the FE model
sh('lateral plastic load, 8 hinges',r1(Fp,0),'kN',Fl,Fp>Fl); sh('longitudinal plastic load, no hardening',r1(Fpx,0),'kN',Fx,Fpx>Fx); sh('deflection needed for the lateral energy',r1(Dl*1e3,0),'mm')
frac=lambda z:(z-Z[0]-.1)/1.55; Da=min((inw/2-head[1])/frac(SIP[2]+head[2]),(inw/2-torso[0])/frac(SIP[2]+torso[1])); sh('roof deflection at which a post reaches the DLV (upright, no sideways tilt credited)',r1(Da*1e3,0),'mm')
sh('hand energy capacity at that deflection',r1(Fp*(Da-de/2),0),'kJ',Ul,Fp*(Da-de/2)>Ul)
sh('vertical: squash load of 4 posts',r1(4*A*fy/1e3,0),'kN',Fv,4*A*fy/1e3>Fv); sh('second-order sway under the vertical load, share of lateral plastic load',r1(Fv*Dl/1.55/Fp,2))
for q in (.8,1.2): d=Ul*q/Fp+de/2; sh(f'loads x {q}: lateral, longitudinal use; deflection',f'{Fl*q/Fp:.2f}, {Fx*q/Fpx:.2f}; {d*1e3:.0f} mm')
FE=json.load(open(H/'rops_fe.json'))
for k0,v in FE.items(): print(f'  finite element, {k0}:',{a:([round(x) for x in b] if a=='hit' and b else b) for a,b in v.items() if a!='curve_mm_kN_kJ'})
cur=np.array(FE['base']['curve_mm_kN_kJ']); Ucap=float(np.interp(Da*1e3,cur[:,0],cur[:,2])); sh('FE lateral energy up to DLV contact',r1(Ucap,0),'kJ',Ul,Ucap>Ul); Fmax=FE['base']['hit'][1]
print('  ISO 12117-2 (excavators 6-50 t), equations as commonly quoted, NOT read at source, TO VERIFY:'); mm=m/1e4; print(f'    lateral {35*mm**1.2:.0f} kN, {13*mm**1.25:.0f} kJ; vertical {12.75*m/1e3:.0f} kN; longitudinal energy {4.3*mm**1.25:.0f} kJ')
lev=4.70-Z[0]; ov=1.2; T=Fmax*ov*lev/(2*1.20); V=Fmax*ov/4; Ft,Fsv=4*.9*1000*561/1.25e3,4*.5*1000*561/1.25e3
sh('corner mount pull or push / shear at the lateral peak x 1.2 overstrength',f'{T:.0f} / {V:.0f}','kN per corner'); sh('4 x M30 class 10.9 per corner, combined use',r1(V/Fsv+T/(1.4*Ft),2),'',1.0,V/Fsv+T/(1.4*Ft)<1); sh('vertical per corner',r1(Fv/4,0),'kN')
# ------------------------------------------------------------------ 3. FOPS
h('3 FOPS level II, 11.6 kJ'); E=11.6; tp=10.; Rr,a=.58,.10; Pc=4*math.pi*fy*1e3*(tp/1e3)**2/4; km=2*math.pi*fy*1e3*tp/1e3/math.log(Rr/a); d=(-Pc+math.sqrt(Pc**2+2*km*E))/km; cl=Z[1]-.01-SIP[2]-head[2]
sh('roof plate 10 mm S355: bending collapse load',r1(Pc,0),'kN'); sh('dent with membrane action',r1(d*1e3,0),'mm',r1(cl*1e3,0),d<cl); sh('peak force / punching capacity',f'{Pc+km*d:.0f} / {math.pi*2*a*tp*.577*470:.0f}','kN')
d=(-Pc+math.sqrt(Pc**2+2*km*E*1.2))/km; sh('dent at energy x 1.2',r1(d*1e3,0),'mm')
for H0 in (1.2,3,6,10): sh(f'rock that gives 11.6 kJ from {H0} m above the roof',f'{E*1e3/G/H0:.0f} kg, {(E*1e3/G/H0/2500)**(1/3):.2f} m cube')
# ------------------------------------------------------------------ 4. tip-over
h('4 Tip-over on 25 deg: rigid polygon roll down the slope, inelastic impacts, legs do not crush (A)')
Mt,cg=f.masses(c,'walk'); cy,cz=cg[1],cg[2]; J=0
own={'leg':(2.5,1.2),'hip frame':(2.6,.6),'torso':(2.2,1.3),'cab':(1.4,1.8)}
for i in c['masses']:
    p=i.get('pos_walk',i['pos']); b=next((v for k0,v in own.items() if i['name'].startswith(k0)),(1.2,1.2)); J+=i['kg']*1.15*((p[1]-cy)**2+(p[2]-cz)**2+(b[0]**2+b[1]**2)/12)
g=c['leg_geometry']; dd,zz=g['nominal_reach_m'],g['femur_joint_height_m']; Lr=math.hypot(dd,zz); th=math.atan2(-zz,dd)+math.acos((g['femur_m']**2+Lr*Lr-g['tibia_m']**2)/(2*g['femur_m']*Lr)); foy=abs(c['legs'][0]['foot'][1]); ky,kz=foy-dd+g['femur_m']*math.cos(th),zz+g['femur_m']*math.sin(th)
Rf=math.sqrt(c['foot_area_m2']/math.pi); fy_=foy+Rf; sh('knee pin (y, z)',f'{ky:.2f}, {kz:.2f}','m'); sh('roll inertia about centre of mass',r1(J/1e3,0),'t m2'); sh('static lean at which it tips over the downhill foot edge',r1(math.degrees(math.atan2(fy_-cy,cz))),'deg')
def roll(s,al=25.,w0=.05):
    al=math.radians(al); up=[('cab outer edge',1.85,4.80),('boom',.30,5.75),('boom',-.30,5.75),('brace',-1.37,3.0)]
    q=sorted({('feet uphill',-fy_,0.),('feet',fy_,0.),('knees',ky+.27,kz),('knees uphill',-ky-.27,kz)}|{(n,s*y,z) for n,y,z in up},key=lambda v:v[1:]); lo=[];hi=[]
    X0=lambda o,a,b:(a[1]-o[1])*(b[2]-o[2])-(a[2]-o[2])*(b[1]-o[1])
    for A_,seq in ((lo,q),(hi,q[::-1])):
        for p in seq:
            while len(A_)>1 and X0(A_[-2],A_[-1],p)<=0: A_.pop()
            A_.append(p)
    hu=lo[:-1]+hi[:-1]; i0=[j for j,p in enumerate(hu) if p[0]=='feet'][0]; hu=hu[i0:]+hu[:i0]; n=len(hu); gc=np.array([s*cy,cz]); ph=0.; w=None; out=[]
    for j in range(2*n):
        p,nx=np.array(hu[j%n][1:]),np.array(hu[(j+1)%n][1:]); a=gc-p; Ip=J+Mt*(a@a); e=nx-p; ph1=math.atan2(e[1],e[0])
        while ph1<ph-1e-9: ph1+=2*math.pi
        hs=np.array([-a[0]*math.sin(al+q)+a[1]*math.cos(al+q) for q in np.linspace(ph,ph1,400)])    # height of the mass centre above the pivot
        if w is None: K=.5*Ip*w0**2+Mt*G*(hs.max()-hs[-1])                                          # starts from the balance point
        else:
            K=.5*Ip*w*w
            if K<Mt*G*(hs.max()-hs[0]): out.append(('comes to rest lying on',hu[j%n][0]+' and '+hu[(j-1)%n][0])); break
            K+=Mt*G*(hs[0]-hs[-1])
        w1=math.sqrt(2*K/Ip); b=gc-nx; In=J+Mt*(b@b); w2=max(0,w1*(J+Mt*(a@b))/In)
        out.append(('hits',hu[(j+1)%n][0],math.degrees(ph1),K/1e3,w1*np.linalg.norm(e),(.5*Ip*w1**2-.5*In*w2**2)/1e3)); w=w2; ph=ph1
        if ph>2*math.pi: out.append(('still rolling after a full turn','')); break
    return out
RO={}
for s,nm in ((1,'cab side downhill'),(-1,'cab side uphill')):
    for al in (25.,15.):
        o=roll(s,al); RO[nm,al]=o; print(f'  {nm}, slope {al:.0f}:')
        for q in o: print('   ',q[0],q[1],'' if q[0]!='hits' else f'after {q[2]:.0f} deg of roll; kinetic energy {q[3]:.0f} kJ, edge speed {q[4]:.1f} m/s, energy lost in this impact {q[5]:.0f} kJ')
for nm in ('cab side downhill','cab side uphill'):
    hits=[q for q in RO[nm,25.] if q[0]=='hits' and 'cab' in q[1]]
    if hits: sh(f'{nm}: impact on the cab edge, against ROPS {Ucap:.0f} kJ to DLV contact and 153 kJ in the standard',r1(hits[0][5],0),'kJ'); sh('  cut in cab energy needed with 1.25 in hand',r1(max(0,1-Ucap/1.25/hits[0][5]),2)); sh('  share the ground, boom and legs must absorb',r1(max(0,1-Ucap/hits[0][5]),2))
# ------------------------------------------------------------------ 5. lean limit
h('5 Lean limit (stability_d.py, own code, 0.05 g and 0.05 m mass-centre error included)'); lim=P['structure_common']['cylinder_relief_bar']; ST=json.load(open(H/'stability_d.json')); LE={int(k):v for k,v in ST['lean'].items()}
for k,v in LE.items(): print(f'  25 deg slope, lean {k} deg: margin after losing a leg {v[0]:.2f} m; hip of worst survivor {v[3]} bar with load sharing, {v[4]} without; relief {lim}, 5 % low {lim*.95:.0f}')
li=lambda x,n: float(np.interp(x,list(LE),[v[n] for v in LE.values()])); trip,serr=22.,.8
sh('trip at 22 deg indicated, sensor 0.8 deg low: true lean, margin, hip pressure',f'{trip+serr:.1f} deg, {li(trip+serr,0):.2f} m, {li(trip+serr,4):.0f} bar','',f'{lim*.95:.0f} bar',li(trip+serr,4)<lim*.95)
sh('lean at which a relief 5 % low would open after a lost leg',r1(np.interp(lim*.95,[v[4] for v in LE.values()],list(LE))),'deg'); sh('gap between normal lean and trip, against sensor error 0.8',2.0,'deg',.8,True); sh('without the uphill shift, lean 22',f"{ST['no_shift_22'][0]:.2f} m, {ST['no_shift_22'][3]} bar",'')
for k,v in ST['two'].items(): print(f'  slope {k}: margin after losing one leg {v[0]:.2f}, a corner pair {v[1]:.2f}, a diagonal pair {v[2]:.2f}, any two {v[3]:.2f} m')
for k,v in ST['landed'].items(): print(f'  slope {k}: corner pair lost, frame corner lands at up to {v[1]:.0f} deg lean (tips over at about 62); static margin then {v[0]:.2f} m')
q=7.5e-7*8; sh('load-holding faults, 8 legs at package E 7.5e-7 each',f'{q:.1e}','per h'); sh('two legs at once if 2 % share a common cause (A)',f'{q*.02:.1e}','per h',1e-7,q*.02<1e-7); sh('controller failures, 4 corners at 2e-7 each, both legs lost',f'{4*2e-7:.0e}','per h',1e-7,False)
F2=W*math.cos(math.radians(25))*-ST['two']['25'][1]/2.5; sh('uphill rope pull at 2.5 m height that would hold a corner-pair loss on 25 deg, static',r1(F2,0),'kN')
for le in (25,20,13,8): print(f'  lean {le} deg: {G*math.sin(math.radians(le)):.2f} m/s2 = {math.sin(math.radians(le)):.2f} g sideways on the operator')
sh('head shift from 12 deg seat roll',r1(head[2]*1e3*math.sin(math.radians(12)),0),'mm, uphill, away from the downhill posts')
# ------------------------------------------------------------------ 5b. package B single-valve-fault claim
h('5b Test of the package B claim (its report on params P2-0.2, 180 mm bore): one valve fault leaves a stance leg 72 % of its load'); q230=127*math.sqrt(230/320); Ah=2*math.pi/4*.18**2; dV0=q230*.1/60/.28; mmL=q230*.1/60*1e-3/Ah/12e-3   # l; hip bore travel per mm of leg shortening, both backed out of B's 28 % and 12 mm
Lt=dV0*1e-3/Ah/mmL; soil=202e3/10e6; oil=Lt-soil; sh('leg shortening that sheds the whole 202 kN (B): total, foot and ground part at 10 MN/m, oil part',f'{Lt*1e3:.0f} = {soil*1e3:.0f} + {oil*1e3:.0f}','mm')
for kg,nm in ((10e6,'10 MN/m, B value'),(14.8e6,'14.8 MN/m, package E value'),(30e6,'30 MN/m, firm bench (A)'),(100e6,'100 MN/m, bare rock (A)')):
    dv=(oil+202e3/kg)*Ah*mmL*1e3; keep=lambda t: max(0,1-q230/60*t/2/dv)**2; print(f'  {nm}: load kept with holding valves shut in 0.085 / 0.10 / 0.15 / 0.20 / 0.30 s:',' / '.join(f'{keep(t)*100:.0f} %' for t in (.085,.1,.15,.2,.3)))
sh('whole leg lost instead: margin on 25 deg and hip pressure on the worst survivor',f'{LE[20][0]:.2f} m, {LE[20][4]} bar')
# ------------------------------------------------------------------ 6. visibility
h('6 Visibility (visibility.py)'); VI=json.load(open(H/'visibility.json'))
for k0,v in VI.items():
    if isinstance(v,dict): print('  ',k0,{a:b for a,b in v.items() if not a.endswith('_operator')})
sh('cameras',len(VI['cameras']))
# ------------------------------------------------------------------ 7. dust
h('7 Dust'); Qf,Qr,eta,etar=60.,400.,.9995*.98,.99; src=.002*60   # m3/h; H13 at 99.95 % and 2 % seat bypass (A); dust brought in on boots 2 ug/m3 x 60 m3/h (A)
def cin(Co,lk=0.): return (Co*(Qf*(1-eta)+lk)+src)/(Qf+lk+Qr*etar)
for Co,q in ((5,.05),(20,.10),(50,.20)): Ci=cin(Co); print(f'  outside respirable {Co} mg/m3, {q*100:.0f} % quartz (A): inside {Ci*1e3:.1f} ug/m3 dust, {Ci*q*1e3:.2f} ug/m3 RCS (limit 100); protection factor {Co/Ci:.0f}')
for Co,q in ((20,.10),(50,.20)): x=cin(Co,60)*q*1e3; sh(f'door seal failed, 60 m3/h unfiltered in, {Co} mg/m3 at {q*100:.0f} % quartz: RCS',r1(x,0),'ug/m3',100,x<100)
dp=50.; Al=Qf/3600/(.61*math.sqrt(2*dp/1.2)); sh(f'leak area allowed for {dp:.0f} Pa at {Qf:.0f} m3/h',r1(Al*1e4,0),'cm2'); sh('pressure left if the leak area doubles',r1(dp/4,0),'Pa'); sh('wind pressure at 10 m/s',60,'Pa'); Qb=180.
for k0 in (1,2,3,4): p_=.6*(Qb/3600/.61/(Al*k0))**2; print(f'  boost blower {Qb:.0f} m3/h, leak area {k0} x allowed: {p_:.0f} Pa','PASS' if p_>=20 else 'FAIL')
for k0 in (1.5,5.5): print(f'  alarm and cutter stop {k0} min after the seal and boost both fail: adds {cin(50,60)*.2*1e3*k0/480:.0f} ug/m3 to the 8 h average (limit 100)')
sh('cab CO2, 0.02 m3/h breathed out (A)',r1(420+.02/Qf*1e6,0),'ppm')
# ------------------------------------------------------------------ 8. noise
h('8 Noise at the ear'); add=lambda *x:10*math.log10(sum(10**(v/10) for v in x)); r_=math.dist((5.7,0,6.0),(.9,1.15,4.2)); base=73+11*math.log10(max(315,361)/361)   # not credited for the smaller engine
walk=add(base+2,65); idle=add(base-6,60); D=P['duty']['time_split']
def noise(Lw,NR): out=Lw-20*math.log10(r_)-11+3; return out,add(base,out-NR,65)
def day(cut): return 10*math.log10(sum(a*10**(b/10) for a,b in ((D['cutting'],cut),(D['repositioning_walking']+D['clearing'],walk),(D['idle_or_service'],idle))))
sh('cutter to ear',r1(r_),'m'); sh('engine, hydraulics and structure-borne in cab, from Cat 374 (361 kW, 73 dB(A))',r1(base),'dB(A)')
for Lw,NR in ((112,27),(118,27),(118,22),(124,27),(124,22)): o,cu=noise(Lw,NR); print(f'  cutter sound power {Lw}, cab reduction {NR}: outside {o:.0f}, at ear when cutting {cu:.1f}, daily {day(cu):.1f} dB(A)','PASS' if day(cu)<=80 else 'FAIL')
sh('distance at which cutter 118 dB(A) falls to 85 / 80 dB(A)',f'{10**((118-8-85)/20):.0f} / {10**((118-8-80)/20):.0f}','m')
# ------------------------------------------------------------------ 9. vibration
h('9 Whole-body vibration (vibration.py)'); VB=json.load(open(H/'vibration.json'))
for k0,v in VB.items(): print('  ',k0,v)
sh('two operators sharing the shift: cutting value each may take',r1(math.sqrt((.25*8-.49**2*1)/2.4),2),'m/s2')
# ------------------------------------------------------------------ 10. climate
h('10 Climate and cab electrical load'); UA=4.5*5.0+7.5*1.5; dT=35-23; Q=UA*dT+4.5*600*.45*.45+Qf/3600*1.15*(1006*dT+2.45e6*.004)+120+500; sh('cooling load at 35 deg C',r1(Q/1e3),'kW'); Qh=UA*30+Qf/3600*1.3*1006*30; sh('same with the boost blower on',r1((Q+120/3600*1.15*(1006*dT+2.45e6*.004))/1e3),'kW',4.5,True); sh('heating load at -10 deg C',r1(Qh/1e3),'kW')
el={'air conditioning, 107 A at 24 V (B)':107*24/1e3,'fans and filter blower':.45,'cameras, displays, radio':.45,'work lights':1.0,'wipers, screen heat, seat':.55,'seat levelling, peak':.3}; sh('24 V supply for the cab',r1(sum(el.values())),'kW',6,sum(el.values())<6)
# ------------------------------------------------------------------ 11. escape and fire
h('11 Escape and fire (step times estimated)')
st=[('react; engine stop and fire release are automatic',2,2,2),('open single-point harness',2,2,2),('open door / rear exit / hatch, one pull',2,2,2),('leave seat and pass the opening',4,6,7),('step down to walkway / torso deck and down / clip on line',3,3,4),('along walkway',2,3,0),('ladder 2.0 m at 0.35 m/s / same / descend 4.8 m at 0.8 m/s',6,6,6)]
for n,k0 in (('left door',1),('rear exit to right-hand ladder',2),('roof hatch and line, third way',3)): x=sum(q[k0] for q in st); sh(f'{n}: base / +20 % / +50 %',f'{x} / {x*1.2:.0f} / {x*1.5:.0f}','s',30,x*1.2<30)
def dist(p,a,b): p,a,b=map(np.array,(p,a,b)); t=(b-a)/np.linalg.norm(b-a); return abs(float(t[0]*(p-a)[1]-t[1]*(p-a)[0]))
sh('machine on its left side: roof hatch centre above ground',r1(dist((1.15,4.8),(ky+.27,kz),(1.85,4.8)),1),'m'); sh('machine on its right side',r1(dist((1.15,4.8),(-ky-.27,kz),(-.30,5.75)),1),'m'); sh('on its side: react 2, harness while hanging 6, hatch 2, climb out 8, move clear 5; base / +20 %','23 / 28','s',30,True)
for nm,vol in (('rail hose burst',19),('tank line with shut-off valves',20),('tank line without them',480),('fuel tank',550)): print(f'  {nm}: {vol} l, about {vol*.87*43 if vol<500 else vol*.84*43:.0f} MJ of heat')
# ------------------------------------------------------------------ 12. rockfall
h('12 Stand-off (R24)'); tx=c['tool']['cut_points']['high'][0]; face=tx+c['tool']['drum_diameter_m']/2; so=face-X[1]; sh('face to cab front at the 6 m cut',r1(so,2),'m'); sh('face to front foot edge',r1(face-c['legs'][0]['foot'][0]-Rf,2),'m'); sh('catch width 0.2 H + 4.5 for a 6 m face (B)',r1(.2*6+4.5),'m')
v=math.sqrt(2*G*2*(math.sin(math.pi/4)-.7*math.cos(math.pi/4))); vx=v*math.cos(math.pi/4); tt=(-vx+math.sqrt(vx**2+2*G*(6-Z[0])))/G; sh('block sliding 2 m down a 45 deg plane at the crest: throw on reaching cab floor level',r1(vx*tt,1),'m',r1(so,2),vx*tt<so)
z0=np.linspace(0,3,301); hit=[(6-z)>=math.hypot(so,max(0,Z[0]-z)) for z in z0]; sh('tallest standing slab (top at 6 m) that cannot reach the cab when it topples',r1(6-z0[hit.index(False)],1),'m')
sh('pick tip speed',r1(math.pi*c['tool']['drum_diameter_m']*c['tool']['rpm']/60),'m/s'); sh('10 kg fragment falling 1.7 m to window level',r1(10*G*1.7,0),'J'); sh('25 kg block bouncing off the boom at 7 m/s (A)',r1(.5*25*49,0),'J (front guard 11 600 J)')
h('12b Feed-force limiter'); m2=L['M2_LC2']['tool_force_resultant_incl_1.25']; sm=json.load(open(H.parent/'loads/stability.json'))['mining']['LC2_stall']['any']; tp=next(v for k,v in sm.items() if 'tip' in k)
sh('tool force that slides / tips the machine, 10 deg bench',f"{m2*sm['sliding_fos']:.0f} / {m2*tp:.0f}",'kN'); sh('force with fixed arm reliefs only (C) / with nothing (C)','216 / 532','kN'); sh('arm stress at 216 kN',r1(88*216/m2,0),'MPa',180,88*216/m2<180)
# ------------------------------------------------------------------ 13. ground friction and recovery
h('13 Wet or icy ground (R28) and recovery (R26)')
for mu in (.7,.6,.5,.4,.3,.15): print(f'  friction {mu}: walking slope limit at slip factor 1.3 = {math.degrees(math.atan(mu/1.3)):.0f} deg')
SB=json.load(open(H.parent/'loads/stability.json'))['mining']; mu0=P['site']['mu_mine']['value']; print(f"  bench friction needed, force in any direction: cutting {mu0*1.3/SB['LC1_working']['any']['sliding_fos']:.2f}, stall {mu0/SB['LC2_stall']['any']['sliding_fos']:.2f}")
for sl in (0,10,25): print(f'  dead machine dragged up {sl} deg at friction 0.7: {W*(math.sin(math.radians(sl))+.7*math.cos(math.radians(sl))):.0f} kN')
# ------------------------------------------------------------------ 14. masses
h('14 Cab mass'); wm=A*7.85e-3; tube=4*1.75+4*1.46+4*1.0; MB={'ROPS tube':tube*wm,'roof plate 10 mm and hatch frame':141,'floor plate 6 mm':112,'corner mounts, gussets, captive pins':100,'door with second seal':97,'front and roof grille':110,'glazing 4.5 m2 at 29 kg/m2':130,'lining and acoustic trim':90,'seat with harness':50,'seat levelling module':120,'consoles and controls':60,'air conditioning, heater, filter unit with boost blower':118,'displays and cab electronics':30,'wipers, washers, lights, mirrors':30,'hatch, rear exit fittings, escape gear, extinguisher':46,'cab isolators':40,'cab wiring':40,'operator':100}
for k0,v in MB.items(): print(f'  {k0}: {v:.0f} kg')
bud=next(i['kg'] for i in c['masses'] if i['name'].startswith('cab')); sh('total',r1(sum(MB.values()),0),'kg',bud,sum(MB.values())<=bud)
# ------------------------------------------------------------------ 15. safety functions and registers
h('15 Safety functions: ISO 13849-1 risk graph'); RG={'S1F1P1':'a','S1F1P2':'b','S1F2P1':'b','S1F2P2':'c','S2F1P1':'c','S2F1P2':'d','S2F2P1':'d','S2F2P2':'e'}
for q in csv.DictReader(open(H/'safety_functions.csv')):
    if q['PL_required']=='none claimed': print(f"  {q['id']} {q['function'][:80]}: no level claimed"); continue
    g_=RG[q['S']+q['F']+q['P']]; print(f"  {q['id']} {q['function'][:80]}: {q['S']} {q['F']} {q['P']} -> PL {g_}"); assert g_==q['PL_required'],q['id']
rows=list(csv.DictReader(open(H/'fmea.csv')))
for q in rows: assert int(q['S'])*int(q['O'])*int(q['D'])==int(q['RPN']) and int(q['S_after'])*int(q['O_after'])*int(q['D_after'])==int(q['RPN_after']),q['id']
print(f'  fmea.csv: {len(rows)} rows; highest before {max(int(q["RPN"]) for q in rows)}; at or above 80 after:',[(q['id'],q['RPN_after']) for q in rows if int(q['RPN_after'])>=80])
rows=list(csv.DictReader(open(H/'risk_register.csv')))
for q in rows: assert int(q['severity'])*int(q['likelihood'])==int(q['score']) and int(q['residual_severity'])*int(q['residual_likelihood'])==int(q['residual_score']),q['id']
print(f'  risk_register.csv: {len(rows)} rows; 15 or more before: {sum(int(q["score"])>=15 for q in rows)}; 10 or more after:',[(q['id'],q['residual_score']) for q in rows if int(q['residual_score'])>=10])
