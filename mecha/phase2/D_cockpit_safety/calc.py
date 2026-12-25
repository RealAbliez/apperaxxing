"""Package D: cab and safety calculations. Geometry, mass and limits from params.yaml; ROPS loads from phase2/loads/loads.json.
Prints every key figure in report.md. Run rops_fe.py (cases base, plus20, t10) and visibility.py first: their json results are read here.
(A) marks an assumption. Run stability_d.py, lean_w4.py, yaw_free.py and vibration.py first too. Run time about 5 s."""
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
X,Y,Z=(.05,1.75),(.45,1.85),(3.05,4.80); SIP=(.80,1.15,3.57); post=(.15,.20); head=(.135,.165,1.01); torso=(.25,.65)  # DLV half sizes and heights above SIP (A); only the 270 x 330 head is confirmed (ISO 3471)
inw=Y[1]-Y[0]-2*post[1]; sh('outside length x width x height',f'{X[1]-X[0]:.2f} x {Y[1]-Y[0]:.2f} x {Z[1]-Z[0]:.2f}','m'); sh('clear width between posts',r1(inw,2),'m'); sh('floor to roof plate',r1(Z[1]-.01-Z[0]-.09,2),'m')
sh('head of DLV below roof plate',r1((Z[1]-.01-SIP[2]-head[2])*1e3,0),'mm'); sh('eye height above ground, 0.68 m above SIP (ISO 5006); small slumped operator 0.585',f'{SIP[2]+.68:.2f}; {SIP[2]+.585:.2f}','m')
ax=c['slew']['axis'][0]; sh('radius swept by cab corners about the slew axis',r1(max(math.hypot(x-ax,Y[1]) for x in X),2),'m')
# ------------------------------------------------------------------ 2. ROPS by hand
h('2 ROPS, plastic hinge calculation (ISO 3471:2008, crawler row above 59.5 t)')
Fl,Ul,Fv,Fx=R['lateral_kN'],R['lateral_energy_kJ'],R['vertical_kN'],R['longitudinal_kN']; assert abs(10*m/1e3-Fl)<1 and abs(2.03*m/1e3-Ul)<1
hh,bb,t,fy=200.,150.,12.5,355.
def Wp(a,b,t): return (b*a*a-(b-2*t)*(a-2*t)**2)/4e3        # cm3
def I(a,b,t): return (b*a**3-(b-2*t)*(a-2*t)**3)/12e4       # cm4
A=hh*bb-(hh-2*t)*(bb-2*t); My,Mz=Wp(hh,bb,t)*fy/1e3,Wp(bb,hh,t)*fy/1e3; h0=1.55  # hinge to hinge: full centre-line height, the low side (review B)
sh('post and ring section',f'RHS {hh:.0f} x {bb:.0f} x {t}, S355NH, area {A:.0f} mm2, {A*7.85e-3:.1f} kg/m'); sh('flat width / thickness (class 1 limit)',r1((hh-3*t)/t),'', r1(33*math.sqrt(235/fy)),(hh-3*t)/t<33*math.sqrt(235/fy))
sh('plastic moment strong / weak',f'{My:.0f} / {Mz:.0f}','kNm')
Fp,Fpx=8*My/h0,8*Mz/h0; k=62e3; de=Fp/k; Dl=Ul/Fp+de/2   # 62 kN/mm initial stiffness from the FE model
sh('lateral plastic load, 8 hinges',r1(Fp,0),'kN',Fl,Fp>Fl); sh('longitudinal plastic load, no hardening',r1(Fpx,0),'kN',Fx,Fpx>Fx); sh('  in hand over the required load',r1(100*(Fpx/Fx-1),0),'%',15,Fpx/Fx>=1.15); sh('deflection needed for the lateral energy',r1(Dl*1e3,0),'mm')
frac=lambda z:(z-Z[0]-.1)/1.55; Da=min((inw/2-head[1])/frac(SIP[2]+head[2]),(inw/2-torso[0])/frac(SIP[2]+torso[1])); sh('roof deflection at which a post reaches the DLV (upright, no sideways tilt credited)',r1(Da*1e3,0),'mm')
sh('hand energy capacity at that deflection',r1(Fp*(Da-de/2),0),'kJ',Ul,Fp*(Da-de/2)>Ul)
sh('vertical: squash load of 4 posts',r1(4*A*fy/1e3,0),'kN',Fv,4*A*fy/1e3>Fv); sh('second-order sway under the vertical load, share of lateral plastic load',r1(Fv*Dl/1.55/Fp,2))
for q in (.8,1.2): d=Ul*q/Fp+de/2; sh(f'loads x {q}: lateral, longitudinal use; deflection',f'{Fl*q/Fp:.2f}, {Fx*q/Fpx:.2f}; {d*1e3:.0f} mm')
t1=10.; F1y,F1z=8*Wp(hh,bb,t1)*fy/1e3/h0,8*Wp(bb,hh,t1)*fy/1e3/h0; A1=hh*bb-(hh-2*t1)*(bb-2*t1); de1=F1y/k
sh('10 mm wall: lateral / longitudinal plastic load by hand',f'{F1y:.0f} / {F1z:.0f}','kN',f'{Fl:.0f} / {Fx:.0f}',F1y>Fl and F1z>Fx); sh('  in hand lengthways; with loads x 1.2',f'{100*(F1z/Fx-1):.0f} %; {F1z:.0f} against {1.2*Fx:.0f} kN'); sh('  squash load of 4 posts',r1(4*A1*fy/1e3,0),'kN',Fv,4*A1*fy/1e3>Fv); sh('  energy to operator space contact by hand',r1(F1y*(Da-de1/2),0),'kJ',Ul,F1y*(Da-de1/2)>Ul); sh('  mass saved  (17 m of tube)',r1(17*(A-A1)*7.85e-3,0),'kg')
FE=json.load(open(H/'rops_fe.json')); m9=90.; F9,U9,V9,X9=10*m9,2.03*m9,19.61*m9,8*m9
print(f'  Design mass {m9:.0f} t (D-66): lateral {F9:.0f} kN and {U9:.0f} kJ, vertical {V9:.0f} kN, lengthways {X9:.0f} kN')
print(f'    ISO 12117-2 equations stretched to {m9:.0f} t, NOT read, TO VERIFY: {35*9**1.2:.0f} kN, {13*9**1.25:.0f} kJ')
for t_ in (10.,12.5,14.2):
    a_,b_=8*Wp(hh,bb,t_)*fy/1e3/h0,8*Wp(bb,hh,t_)*fy/1e3/h0; e_=a_*(Da-a_/k/2); u_=np.array(FE['t10' if t_==10 else 'base']['curve_mm_kN_kJ']); ef=float(np.interp(Da*1e3,u_[:,0],u_[:,2])) if t_<14 else None
    sh(f'  {t_:g} mm wall: lateral / lengthways by hand',f'{a_:.0f} / {b_:.0f} kN, in hand {100*(a_/F9-1):.0f} / {100*(b_/X9-1):.0f} %; energy to operator space {e_:.0f} kJ by hand'+(f', {ef:.0f} FE = {ef/U9:.1f} x the need' if ef else ''),'',f'{F9:.0f} / {X9:.0f}; {U9:.0f}'); print('     ','meets the 90 t loads' if a_>F9 and b_>X9 and e_>U9 else 'DOES NOT meet the 90 t loads by hand')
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
def roll(s,al=25.,w0=.05,ex=(),ks=1.,kn=True):                                                   # ex: extra outline points; ks: scale on mass and inertia
    J,Mt=J0*ks,Mt0*ks; al=math.radians(al); up=list(ex)+[('cab outer edge',1.85,4.80),('boom',.30,5.75),('boom',-.30,5.75),('brace',-1.37,3.0)]
    q=sorted({('feet uphill',-fy_,0.),('feet',fy_,0.),*([('knees',ky+.27,kz)] if kn else []),('knees uphill',-ky-.27,kz)}|{(n,s*y,z) for n,y,z in up},key=lambda v:v[1:]); lo=[];hi=[]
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
J0,Mt0=J,Mt; RO={}
for s,nm in ((1,'cab side downhill'),(-1,'cab side uphill')):
    for al in (25.,15.,10.,.01):
        o=roll(s,al); RO[nm,al]=o; print(f'  {nm}, slope {al:.0f}:')
        for q in o: print('   ',q[0],q[1],'' if q[0]!='hits' else f'after {q[2]:.0f} deg of roll; kinetic energy {q[3]:.0f} kJ, edge speed {q[4]:.1f} m/s, energy lost in this impact {q[5]:.0f} kJ')
for nm in ('cab side downhill','cab side uphill'):
    hits=[q for q in RO[nm,25.] if q[0]=='hits' and 'cab' in q[1]]
    if hits: sh(f'{nm}, 25 deg: impact on the cab edge, against ROPS {Ucap:.0f} kJ to DLV contact and 153 kJ in the standard',r1(hits[0][5],0),'kJ'); sh('  cut in cab energy needed with 1.25 in hand',r1(max(0,1-Ucap/1.25/hits[0][5]),2)); sh('  share the ground, boom and legs must absorb',r1(max(0,1-Ucap/hits[0][5]),2))
# ------------------------------------------------------------------ 4b. stronger or energy-absorbing cab, money no limit, NOT in the frozen design
h('4b What a stronger or energy-absorbing structure would need (study only)')
Ec=max(q[5] for q in RO['cab side downhill',25.] if 'cab' in q[1]); rho=7.85e-3
def frame(F,hgt,L_,fy_,tie):                                                              # two portals, 8 hinges, RHS with b = 0.65 h and t = h/14; 30 % extra for joints and gussets (A)
    M=F*hgt/8; h_=next(x for x in range(150,700,5) if Wp(x,.65*x,x/14)*fy_/1e3>=M); a_=h_*.65*h_-(h_-h_/7)*(.65*h_-h_/7); return h_,a_*rho,a_*rho*(2*(2*hgt+L_)+tie)*1.3
print('  force needed = energy x 1.25 / crush distance; mean deceleration = force / machine mass')
E10=max(q[5] for q in RO['cab side downhill',10.] if 'cab' in q[1])
for nm_,Eo in (('10 deg',E10),('25 deg',Ec)):
    F1=Eo*1.25/Da; hq,kgm,mq=frame(F1,h0,1.28,690.,4*1.6); print(f'  Option 3, stronger cab for {nm_}, {Eo:.0f} kJ: lateral strength {F1:.0f} kN, S690 posts {hq} mm, frame {mq:.0f} kg against {(4*1.75+4*1.46+4*1.0)*A*7.85e-3:.0f}; slew ring reaches its limit near 1 054 kN (review B), so ring and torso must carry {F1/1054:.1f} times that')
RS=json.load(open(H/'frame_study.json')); FE_=json.load(open(H/'roll_frame_fe.json')); q_=RS['4 t']['no frame']; print('  Outer roll frame on the hip frame (D-31): roll_frame_fe.py and frame_study.py. Runs on the level and on 10 deg, all directions, start 0.05 to 0.3 rad/s')
print(f"    no frame, 80 t: cab touched in {sum(x['cab_touched'] for al_ in q_ for x in q_[al_].values())} of {sum(x['runs'] for al_ in q_ for x in q_[al_].values())} runs, up to {max(x['cab_work_max_kJ'] for al_ in q_ for x in q_[al_].values())} kJ")
print('    With the arm as package H built it (parked), with the boom against its upper stop (stop) and with no help from the arm (none). The earlier runs with 1.6 to 4 MN of help are withdrawn')
for t_,nm_ in (('5 t','S690, old shape, 5 272 kg'),('94 t','S960, old shape, 4 181 kg (package I)'),('105 t','S960, new shape, 5 052 kg'),('107 t','S960, new shape, 5 327 kg, D-48'),('108 t','S960, D-48 with stronger front, 5 583 kg, CHOSEN for 90 t'),('106 t','S960, new shape, lighter'),('66 t','S690, new shape')):
    for k_,v_ in RS.get(t_,{}).get('real arm',{}).items(): x=v_['all']; print(f"    {nm_} | {k_}: cab touched in {x['cab_touched']} of {x['runs']}, up to {x['cab_work_max_kJ']} kJ; {x['stop_on_side']} of {x['side_rolls']} side rolls stop; crush up to {x['crush_max_m']} m")
for t_ in ('107 t','108 t'):
    for a_,y_ in RS[t_].items():
        if a_.startswith('extra'):
            for k_,x in y_.items(): print(f"    {'CHOSEN' if t_=='108 t' else 'D-48'}, {a_}, {k_}: cab touched in {x['cab_touched']} of {x['runs']}, up to {x['cab_work_max_kJ']} kJ")
v_=[x['all']['cab_touched'] for k_,x in RS['108 t']['real arm'].items() if ' 90 t | rake walk' in k_ and 'pads' not in k_]+[x['cab_touched'] for a_,y_ in RS['108 t'].items() if a_.startswith('extra') for k_,x in y_.items() if '90 t' in k_]
sh(f'chosen frame at 90 t: cab touched, 3 x 288 rolls, in-between directions, forward falls, torso slewed, 15 deg ({len(v_)} groups)',sum(v_),'runs',0,sum(v_)==0)
for t_ in ('5 t','94 t','105 t','107 t','108 t'):
    for ft in ('B','M'): v=[b_ for k_,x in FE_.items() if k_.endswith('| '+t_) for n_,b_ in x['base_at_peak_kN'].items() if n_[1]==ft]; print(f"    {t_}: force at one {'rear' if ft=='B' else 'mid'} foot on the hip frame x 1.25, lengthways / sideways / vertical: {' / '.join(f'{1.25*max(abs(b_[i_]) for b_ in v):.0f}' for i_ in range(3))} kN")
q_=RS['108 t']['real arm']; g_,g5=(q_['none | 90 t | rake walk'+z_] for z_ in ('',' | 50 ms')); jy=next(k_ for k_ in g_ if k_.startswith('slew joint peak')); jz=next(k_ for k_ in g_ if k_.startswith('slew joint sideways'))
sh('seat acceleration, 10 / 50 ms, worst run',f"{g_['all']['acc_max_g']} / {g5['all']['acc_max_g']}",'g'); sh('belt load, 100 kg person: 10 ms worst x 1.5 for belt slack and stretch (A)',r1(g_['all']['acc_max_g']*.981*1.5,1),'kN')
for nm_,x in (('10 ms',g_),('50 ms',g5)): print(f"    slew joint, {nm_} average: sideways median {x[jz][0]:.0f}, 90 % of runs under {x[jz][1]:.0f}, worst {x[jy][0]:.0f} kN; pressing the torso on the frame {x[jy][3]:.0f}, pulling it away {x[jy][4]:.0f} kN; overturning {x[jy][5]:.0f} kNm")
print('    all four at the moment one of them peaks, 90 t (sideways kN, vertical kN with + pressing the torso on the frame, overturning, twist kNm; slope, direction, start, legs giving way):')
for n_,x in next(v for k_,v in g_.items() if k_.startswith('slew joint at the moment')).items(): print('     ',n_,x)
for a_,y_ in RS['108 t'].items():
    for k_,x in y_.items() if a_.startswith('extra') else ():
        if 'slew_joint_at_each_peak' in x and '90 t' in k_: print(f"      {a_}, {k_}: pressing {x['slew_joint_at_each_peak']['pressing']}, pulling away {x['slew_joint_at_each_peak']['pulling away']}")
def sgap(q,xp=-.85,yp=.27):                                                             # rear step (package A: x -0.62 to -0.30, y 0.20 to 0.80) against package A's pump line, torso slewed up to 40 deg
    g_=9.
    for i_ in range(-400,401,2):
        c_,s_=math.cos(math.radians(i_/10)),math.sin(math.radians(i_/10))
        for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]):
            for u_ in np.linspace(0,1,21): x,y=x0+(x1-x0)*u_-1,y0+(y1-y0)*u_; g_=min(g_,math.hypot(max(0,1+c_*x-s_*y-xp),max(0,abs(s_*x+c_*y)-yp)))
    return g_*1e3
print('  Rear step to pump line, mm: now',*(f'{n_} {sgap(q):.0f};' for n_,q in (('',[(-.62,.2),(-.3,.2),(-.3,.8),(-.62,.8)]),('50 mm off the depth (0.27 m left)',[(-.57,.2),(-.3,.2),(-.3,.8),(-.57,.8)]),('outer rear corner cut 100 x 100, depth 0.32 m kept',[(-.62,.2),(-.3,.2),(-.3,.8),(-.52,.8),(-.62,.7)]))))
print('  Set-back from a crest below the machine: width lying on its side + ground that can break away')
wl=6.5                                                                                     # height of the front pads: the machine on its side reaches 6.5 m (was 5.0 without the roll frame)
for H_ in (6.,10.,15.):
    z_=[H_*(1/math.tan(math.radians(b))-1/math.tan(math.radians(80))) for b in (60,50)]; print(f'    bench {H_:.0f} m high, face 80 deg, break-back at 60 / 50 deg (A): {z_[0]:.1f} / {z_[1]:.1f} m; crewed set-back {wl+z_[0]:.1f} / {wl+z_[1]:.1f} m; falling over that bench: {m*G*H_/1e6:.1f} MJ')
print('  Mean ground pressure under one foot, 90 t (loads D-66 over',c['foot_area_m2'],'m2):',{n_:round(q/c['foot_area_m2']) for n_,q in (('walking W1',293),('one leg lost, settled W4',440),('one leg lost, peak W4D',580))},'kPa')
for sb in (10,15): print(f'    bench width with a face in front and {sb} m behind: 1.19 to the face + {2*Rf+9.5:.1f} over the feet + {sb} = {1.19+2*Rf+9.5+sb:.0f} m')
W5r=json.load(open(H/'lean_w4.json')); print(f'  mass the frozen legs can still take before a lost leg opens the lowest relief, centre of mass unchanged: {m*(332/W5r["21"][1]-1)/1e3:.1f} t at 21 deg, {m*(332/W5r["21.8"][1]-1)/1e3:.1f} t at 21 deg with the sensor 0.8 deg low')
# ------------------------------------------------------------------ 5. lean limit
h('5 Lean limit (stability_d.py, own code, 0.05 g and 0.05 m mass-centre error included)'); lim=P['structure_common']['cylinder_relief_bar']; ST=json.load(open(H/'stability_d.json')); LE={int(k):v for k,v in ST['lean'].items()}
for k,v in LE.items(): print(f'  25 deg slope, lean {k} deg: margin after losing a leg {v[0]:.2f} m; hip of worst survivor {v[3]} bar with load sharing, {v[4]} without; reliefs set 341, opening 332-350')
li=lambda x,n: float(np.interp(x,list(LE),[v[n] for v in LE.values()])); trip,serr=21.,.8
sh('trip at 21 deg indicated, sensor 0.8 deg low: true lean, margin, hip pressure',f'{trip+serr:.1f} deg, {li(trip+serr,0):.2f} m, {li(trip+serr,4):.0f} bar','',f'{lim*.95:.0f} bar',li(trip+serr,4)<lim*.95)
print(f'  own model: {LE[25][4]} bar at 25 deg of lean, still below the lowest relief'); sh('gap between normal lean and trip, against sensor error 0.8',2.0,'deg',.8,True); sh('without the uphill shift, lean 22',f"{ST['no_shift_22'][0]:.2f} m, {ST['no_shift_22'][3]} bar",'')
for k,v in ST['two'].items(): print(f'  slope {k}: margin after losing one leg {v[0]:.2f}, a corner pair {v[1]:.2f}, a diagonal pair {v[2]:.2f}, any two {v[3]:.2f} m')
for k,v in ST['landed'].items(): print(f'  slope {k}: corner pair lost, frame corner lands at up to {v[1]:.0f} deg lean (tips over at about 62); static margin then {v[0]:.2f} m')
for nm_,q in (('package E 3.6e-8 a leg',3.6e-8*8),('package B 6.1e-8 a leg',6.1e-8*8)):
    sh(f'load holding, {nm_}: any one of 8 legs lost',f'{q:.1e}','per h',1e-6,q<1e-6); sh('  two legs together at 2 % shared cause (A)',f'{q*.02:.1e}','per h',1e-7,q*.02<1e-7); sh('  shared cause at which that reaches the PL e ceiling',r1(1e-7/q*100,0),'%'); sh('  a second, separate leg fails within 24 h of the first, before anyone recovers it',f'{q*q*24:.0e}','per h',1e-7,q*q*24<1e-7)
sh('one leg-pair controller lost, now a diagonal pair, 25 deg: margin left',f"{ST['two']['25'][2]:.2f}",'m',0,ST['two']['25'][2]>0); sh('two of the four controllers lost at once: legs of a corner can go, 25 deg',f"{ST['two']['25'][3]:.2f}",'m',0,ST['two']['25'][3]>0)
F2=W*math.cos(math.radians(25))*-ST['two']['25'][1]/2.5; sh('uphill rope pull at 2.5 m height that would hold a corner-pair loss on 25 deg, static',r1(F2,0),'kN')
for le in (25,20,13,8): print(f'  lean {le} deg: {G*math.sin(math.radians(le)):.2f} m/s2 = {math.sin(math.radians(le)):.2f} g sideways on the operator')
sh('head shift from 12 deg seat roll',r1(head[2]*1e3*math.sin(math.radians(12)),0),'mm, uphill, away from the downhill posts')
# ------------------------------------------------------------------ 5b. package B single-valve-fault claim, current circuit
h('5b One valve fault on a stance leg, own calculation on the current circuit: 100 l/min restrictor at 320 bar, 190 mm bores, linkage from params')
hp=c['leg_linkage']['hip']; Ab=2*math.pi/4*(hp['bore']/1e3)**2; Kq,Qo=1.2e9,100/6e4      # oil 1.2 GPa and 6 l of hose and block volume as package B
def leg(N,k,r_):                                                                          # N kN straight down at reach r_: bore pressure Pa, foot speed per cylinder speed, oil volume m3 that sheds the load
    L_=math.hypot(r_,zz); t1=math.atan2(-zz,r_)+math.acos((g['femur_m']**2+L_*L_-g['tibia_m']**2)/(2*g['femur_m']*L_)); ph=math.pi/2-t1+math.radians(hp['offset_deg']); a_,b_=hp['base_arm_m'],hp['lug_arm_m']
    arm=a_*b_*math.sin(ph)/math.sqrt(a_*a_+b_*b_-2*a_*b_*math.cos(ph)); p=N*1e3*r_/(Ab*arm); return p,r_/arm,(Ab*.28+.006)*p/Kq+N*1e3/k/(r_/arm)*Ab
def kept(N,k,t_,sq): 
    o=[]
    for r_ in (1.4,1.6,1.86): p,q,v=leg(N,k,r_); fl=Qo*math.sqrt(p/320e5)*t_/v; o.append(max(0,1-fl/2)**2 if sq else max(0,1-fl))
    return min(o)*100
for k,nk in ((14.8e6,'14.8 MN/m (E)'),(100e6,'100 MN/m, bare rock')):
    for N in (197,124): print(f'  {N} kN leg, {nk}: load kept after 85 / 100 / 200 ms, constant outflow',' / '.join(f'{kept(N,k,t_,0):.0f}' for t_ in (.085,.1,.2)),'%; outflow falling with pressure',' / '.join(f'{kept(N,k,t_,1):.0f}' for t_ in (.085,.1,.2)),'%')
w4=json.load(open(H/'lean_w4.json')); lo5=332; wp=lambda le: float(np.interp(le,[float(k) for k in w4],[v[1] for v in w4.values()]))
print('whole leg lost instead: hip of worst survivor by the common model that sets W4 (lean_w4.py) and by my own 3-D model; lowest relief opens at 332 bar')
for tr in (21,): 
    for er in (0,.8): print(f'  trip at {tr} deg, sensor {er} deg low: common {wp(tr+er):.0f} bar','PASS' if wp(tr+er)<lo5 else 'FAIL',f'; own {li(tr+er,4):.0f} bar','PASS' if li(tr+er,4)<lo5 else 'FAIL',f'; margin common {np.interp(tr+er,[float(k) for k in w4],[v[2] for v in w4.values()]):.2f}, own {li(tr+er,0):.2f} m')
print(f'  common model: {wp(22.8):.0f} bar at 22.8 deg of lean, still below the lowest relief')
h('5c Yaw hold and stacked sensor errors (yaw_free.py)')
YF=json.load(open(H/'yaw_free.json')); print('  share of cylinder limits needed, share of cases that cannot be held:')
for k,v in YF.items(): print('   ',k,v)
print('  package E at the 21 deg trip with both hidden errors (true lean 21.8 deg, shift 0.134 m): 305 bar, 368 kN, margin 0.15 m; lowest relief 332')
h('5d Gait computer opens the spools of several standing legs: sinking until the valves shut')
kb=299/250.5; track=2*abs(c['legs'][0]['foot'][1])                       # hip 0.840 bar/kN at worst reach (stability_d), knee from W1 299 bar at 250.5 kN
for N in (124,197):
    o=[]
    for t_ in (.085,.1,.112):
        z=[pk*N*1e5*(100/6e4)*math.sqrt(pk*N/320)/(N*1e3)*t_*1e3 for pk in (.840,kb)]; o.append(z)                      # foot speed = pressure x flow / load; flow 100 l/min at 320 bar through the leg restrictor
    print(f'  {N} kN leg, valves shut after 85 / 100 / 112 ms: from the hip',' / '.join(f'{x[0]:.0f}' for x in o),'mm, from the knee',' / '.join(f'{x[1]:.0f}' for x in o),'mm; both',' / '.join(f'{sum(x):.0f}' for x in o),'mm (outflow not falling with load: high side)')
zw=sum(o[2]); print(f'  legs of one side only, {zw:.0f} mm: {math.degrees(zw/1e3/track):.1f} deg of extra lean over {track:.1f} m; two neighbours only: they carry nothing until the body has leaned that far, up to {math.degrees(zw/1e3/1.2):.1f} deg about a line 1.2 m away (A)')
print(f'  stiffness 14.8 MN/m: a 124 kN leg is empty after {124/14.8:.0f} mm, so neighbours are fully unloaded before the valves shut; the locked legs then catch the body (impact NOT calculated)')
fr=1/(30*8760.); sh('gait computer dangerous faults if it fails once in 30 years (A)',f'{fr:.0e}','per h'); 
for nm_,pf in (('PL d',1e-6),('PL e',1e-7)): print(f'    trip at the {nm_} ceiling, tested once a year at 4 000 h: machine lost {fr*pf*2000:.0e} per h from this cause')
# ------------------------------------------------------------------ 6. visibility
h('6 Visibility (visibility.py)'); VI=json.load(open(H/'visibility.json'))
for k0,v in VI.items():
    if isinstance(v,dict): print('  ',k0,{a:b for a,b in v.items() if not a.endswith('_operator')})
sh('cameras',len(VI['cameras']))
# ------------------------------------------------------------------ 7. dust
h('7 Dust (three-filter layout and equation 5.1 of NIOSH 2021-119)'); Qf,Qr=100.,400.; src=.002*60   # m3/h; dust brought in on boots mg/h (A)
def cin(Co,lk=0.,ei=.95,li=.05,er=.95,ef=.99): return (Co*(Qf*(1-ei+li*ei)*(1-ef)+lk)+src)/(Qf+Qr+lk-Qr*(1-er)*(1-ef))
def pfN(qi,qr,ei,er,ef,li=.05): return (qi+qr-qr*(1-er)*(1-ef))/(qi*(1-ei+li*ei)*(1-ef))
for a_ in ((50,200,.95,.75,.95,1015),(50,200,.95,0,.95,985),(50,100,.95,.75,.95,610),(50,200,.95,.75,0,41)): assert abs(pfN(*a_[:5])/a_[5]-1)<.02
print('  my form of the equation gives all four table 5.4 values within 2 %')
print(f'  design, clean air 100 m3/h, recirculation 400, filters 95 / 95 / 99 %, 5 % leak round the first: calculated protection factor {50/cin(50):.0f}. NOT USED as proof: field studies read 2.5 to 89, and "greater than 100" for a three-filter cab')
RAW,SP,DU=50*.20*1e3,.60,4.8/8                                                                       # ug/m3 silica outside, dusty case (A); share left after drum water (40 % cut, NIOSH); cutting hours / 8
print(f'  outside silica in the dusty case (A) {RAW:.0f} ug/m3, with drum sprays {RAW*SP:.0f}; protection needed for 100 ug/m3 over the shift {RAW*SP*DU/100:.0f} with sprays, {RAW*DU/100:.0f} without; for 50 ug/m3 {RAW*SP*DU/50:.0f}')
for nm_,pf_ in (('poor drill cab',17.8),('dozer, best',45),('drill, best',89.3),('three-filter cab, proven lower bound',100)): a_=RAW/pf_; sh(f'cab factor {pf_} ({nm_}): in cab while cutting without / with sprays; 8 h average with sprays',f'{a_:.0f} / {a_*SP:.0f}; {a_*SP*DU:.0f}','ug/m3',100,a_*SP*DU<=100)
Al=Qf/3600/(.61*math.sqrt(2*139/1.2)); pr=lambda q_,k0=1: .6*(q_/3600/.61/(Al*k0))**2; vw=lambda p_: math.sqrt(p_/.6)
sh('allowed leak area, tested at 139 Pa',r1(Al*1e4,0),'cm2'); 
for q_,k0 in ((100,1),(135,1),(180,1),(180,2),(180,3)): print(f'  {q_} m3/h, leak {k0} x allowed: {pr(q_,k0):.0f} Pa, keeps out wind of {vw(pr(q_,k0)):.0f} m/s')
Co=50*SP
for lk in (60.,): x=cin(Co,lk)*.2*1e3; sh('door seal failed, 60 m3/h unfiltered in, with sprays',r1(x,0),'ug/m3',100,x<100); sh('  same with a respirator of factor 20 (FFP3) / 40 (TH3 powered hood)',f'{x/20:.0f} / {x/40:.0f}','ug/m3',100,x/20<100)
sh('alarm and cutter stop 1.5 min after the seal fails: added to the 8 h average',r1(cin(Co,60)*.2*1e3*1.5/480,0),'ug/m3'); sh('monitor stop: running 8 h silica at 50 ug/m3 = respirable dust in the cab at 20 % quartz over 4.8 h',r1(50/.2/DU,0),'ug/m3')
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
h('10 Climate and cab electrical load'); UA=4.5*5.0+7.5*1.5; dT=35-23; Q=UA*dT+4.5*600*.45*.45+Qf/3600*1.15*(1006*dT+2.45e6*.004)+120+500; sh('cooling load at 35 deg C',r1(Q/1e3),'kW'); Qh=UA*30+Qf/3600*1.3*1006*30; sh('same with the boost blower on',r1((Q+80/3600*1.15*(1006*dT+2.45e6*.004))/1e3),'kW',4.5,True); sh('heating load at -10 deg C',r1(Qh/1e3),'kW')
el={'air conditioning, 107 A at 24 V (B)':107*24/1e3,'fans and filter blower':.45,'cameras, displays, radio':.45,'work lights':1.0,'wipers, screen heat, seat':.55,'seat levelling, peak':.3}; sh('24 V supply for the cab',r1(sum(el.values())),'kW',6,sum(el.values())<6)
# ------------------------------------------------------------------ 11. escape and fire
h('11 Escape and fire (step times estimated)')
TQ=np.array([[-.30,-.70],[.10,-1.10],[2.30,-1.10],[2.30,1.10],[-.30,1.10]]); WL,WR=(-.80,.40,1.05,1.72),(-.80,.05,-1.72,-1.05); HL,HR=np.array([-.28,1.60]),np.array([-.28,-1.60])   # package A: torso outline, walkways (z 2.13), ladder heads
def rot(p,s_): p=np.atleast_2d(p)-[ax,0]; a_=math.radians(s_); return p@np.array([[math.cos(a_),math.sin(a_)],[-math.sin(a_),math.cos(a_)]])+[ax,0]
def clear(p,s_):                                                                          # distance outside the slewed torso outline (half planes, never too large)
    q_=rot(p,-s_); m=[]
    for u,v in zip(TQ,np.roll(TQ,-1,0)): e=v-u; nrm=np.array([e[1],-e[0]])/np.hypot(*e); m.append((q_-u)@nrm)
    return np.max(m,0)
def seg(a_,b_): return a_+np.linspace(0,1,25)[:,None]*(b_-a_)
def onfloor(p): return (abs(p[1])<=1.05 and p[0]>-5.5) or any(w_[0]<=p[0]<=w_[1] and w_[2]<=p[1]<=w_[3] for w_ in (WL,WR))
def walk(s_,head_):                                                                       # rear ledge (z 2.95, 0.35 m deep, x -0.30 to 0.05) to a ladder head: ledge walk + frame walk round the torso, 0.2 m clear
    best=(9e9,None); gx=[p for a_ in np.arange(-1.3,.41,.1) for b_ in np.arange(-1.6,1.61,.2) for p in [np.array([a_,b_])] if onfloor(p) and clear(p,s_)[0]>=.2]
    for yl in np.arange(.45,1.06,.1):
        p=rot([-.60,yl],s_)[0]
        if not onfloor(p): continue
        led=abs(yl-.75)
        if clear(seg(p,head_),s_).min()>=.2: best=min(best,(led+np.hypot(*(head_-p)),round(yl,2))); continue
        for g_ in gx:
            if clear(seg(p,g_),s_).min()>=.2 and clear(seg(g_,head_),s_).min()>=.2: best=min(best,(led+np.hypot(*(g_-p))+np.hypot(*(head_-g_)),round(yl,2)))
    return best
print('  Left door: package A gives headroom at the left ladder only at slew -40 to 0. Reach from the door to the 2.13 m walkway:')
for s_ in (0,-5,-10,-20,-40): e_=rot([X[0]+.12,Y[1]],s_)[0]; print(f'    slew {s_}: rear edge of the door opening at x {e_[0]:.2f}, y {e_[1]:.2f}; past the walkway end (x 0.40) by {max(0,e_[0]-.40):.2f} m, outside its edge (y 1.72) by {max(0,e_[1]-1.72):.2f} m')
base=[('react; engine stop, fire release and ladder drop are automatic',2,2,2),('open single-point harness',2,2,2),('open door / rear door / hatch, one pull',2,2,2),('leave seat and pass the opening / turn round the seat / climb out',4,6,7),('step down: ledge to walkway / rear ledge, fixed step, frame / clip on line',3,4,4),('ladder 2.1 m at 0.35 m/s / same / descend 4.8 m at 0.8 m/s',6,6,6)]
for q in base: print('   ',q[0],q[1:],'s')
B0=[sum(q[k] for q in base) for k in (1,2,3)]
def rowt(n,x): sh(f'{n}: base / +20 % / +50 %',f'{x:.0f} / {x*1.2:.1f} / {x*1.5:.0f}','s',30,x*1.2<=30); return x
rowt('left door, slew -5 to 0',B0[0]+2); RD={}
for s_ in (-40,-30,-20,-10,0,10,20,30,40):
    for nm,hd,ok in (('left',HL,s_<=0),('right',HR,True)):
        if ok: wl,yl=walk(s_,hd); RD[s_,nm]=rowt(f'rear door, slew {s_:+d}, {nm} ladder, {wl:.1f} m at 1 m/s',B0[1]+wl)
b_=[min(v for (a_,n_),v in RD.items() if a_==s_) for s_ in range(-40,41,10)]; sh('rear door, nearest open ladder, best to worst slew',f'{min(b_):.0f} to {max(b_):.0f}','s'); sh('same, +20 % / +50 % at the worst slew',f'{max(b_)*1.2:.1f} / {max(b_)*1.5:.0f}','s',30,max(b_)*1.2<=30)
sh('same if the ladder must be dropped by hand, 2 s more, +20 %',r1((max(b_)+2)*1.2),'s',30,(max(b_)+2)*1.2<=30); rowt('roof hatch and line, any slew',B0[2])
def dist(p,a,b): p,a,b=map(np.array,(p,a,b)); t=(b-a)/np.linalg.norm(b-a); return abs(float(t[0]*(p-a)[1]-t[1]*(p-a)[0]))
sh('machine on its left side: roof hatch centre above ground',r1(dist((1.15,4.8),(ky+.27,kz),(1.85,4.8)),1),'m'); sh('machine on its right side',r1(dist((1.15,4.8),(-ky-.27,kz),(-.30,5.75)),1),'m'); sh('on its side: react 2, harness while hanging 6, hatch 2, climb out 8, move clear 5; base / +20 %','23 / 28','s',30,True)
for nm,vol in (('rail hose burst',19),('tank line with shut-off valves',20),('tank line without them',480),('fuel tank',550)): print(f'  {nm}: {vol} l, about {vol*.87*43 if vol<500 else vol*.84*43:.0f} MJ of heat')
# ------------------------------------------------------------------ 12. rockfall
h('12 Stand-off (R24)'); tx=c['tool']['cut_points']['high'][0]; face=tx+c['tool']['drum_diameter_m']/2; so=face-X[1]; sh('face to cab front at the 6 m cut',r1(so,2),'m'); sh('face to front foot edge',r1(face-c['legs'][0]['foot'][0]-Rf,2),'m'); sh('catch width 0.2 H + 4.5 for a 6 m face (B)',r1(.2*6+4.5),'m')
v=math.sqrt(2*G*2*(math.sin(math.pi/4)-.7*math.cos(math.pi/4))); vx=v*math.cos(math.pi/4); tt=(-vx+math.sqrt(vx**2+2*G*(6-Z[0])))/G; sh('block sliding 2 m down a 45 deg plane at the crest: throw on reaching cab floor level',r1(vx*tt,1),'m',r1(so,2),vx*tt<so)
z0=np.linspace(0,3,301); hit=[(6-z)>=math.hypot(so,max(0,Z[0]-z)) for z in z0]; sh('tallest standing slab (top at 6 m) that cannot reach the cab when it topples',r1(6-z0[hit.index(False)],1),'m')
sh('pick tip speed',r1(math.pi*c['tool']['drum_diameter_m']*c['tool']['rpm']/60),'m/s'); sh('10 kg fragment falling 1.7 m to window level',r1(10*G*1.7,0),'J'); sh('25 kg block bouncing off the boom at 7 m/s (A)',r1(.5*25*49,0),'J (front guard 11 600 J)')
h('12b Feed-force limiter'); m2=L['M2_LC2']['tool_force_resultant_incl_1.25']; sm=json.load(open(H.parent/'loads/stability.json'))['mining']['LC2_stall']['any']; tp=next(v for k,v in sm.items() if 'tip' in k)
sh('tool force that slides / tips the machine, 10 deg bench',f"{m2*sm['sliding_fos']:.0f} / {m2*tp:.0f}",'kN'); sl_,tp_=m2*sm['sliding_fos'],m2*tp
LT={'ready':1.,'72 t':72/76.5}; mfs=1.022*m2; print(f'  lightest cutting mass, 72.7 t, 80 kN chain: slides at {mfs:.0f} kN (loads/light_mass.py), tips at about {tp_*72/76.5:.0f} kN (scaled with mass)')
FF=json.load(open(H/'feed_fault.json')); print('  own runs of package C time model (feed_fault.py):'); [print('   ',k,v,'' if isinstance(v,dict) or 'cutting' in k else 'kN') for k,v in FF.items()]
for nm,Fq in (('limiter working, 20 mm/s, 80 kN level, 60 ms (E)',130),('one spool jammed, 25 mm/s, limiter only (E)',130),('same, spool check acts',112),('two jammed, limiter only / check (E)',144),('three jammed, spool check (E)',145),('three jammed, limiter only (E)',155),('three opened by command, speed trip (E)',140),('limiter dead, reliefs act into rock (B)',220),('package C design peak',180),('fixed reliefs, pulling back (B)',509),('big arm spool with AV1 and AV2 open (E)',609)): print(f'  {nm}: {Fq} kN;','below' if Fq<mfs else 'ABOVE',f'{mfs:.0f} kN to slide the lightest machine,','below' if Fq<tp_*72/76.5 else 'ABOVE',f'{tp_*72/76.5:.0f} kN to tip it')
AS=json.load(open(H/'arm_strike.json')); print('  own arm against the machine (arm_strike.py):'); [print('   ',k,v) for k,v in AS.items()]
SL=json.load(open(H/'site_limits.json')); PK=json.load(open(H/'picks.json'))
h('12c Worn picks, wind and a dead leg on the slope (picks.py, site_limits.py)')
for k,v in PK['picks'].items(): print(f'  push / chain force {k}: sliding factor {v[0]:.2f}, wind that uses up the rest above 1.30: {v[3]} m/s')
Fc=52.; sh('ratio at which the factor is 1.30',PK['ratio at 1.3']); sh('change limit 1.2 read with the pins 6 kN low and rated chain force',f'{(1.2*Fc+6)/Fc:.2f}','true ratio',PK['ratio at 1.3'],(1.2*Fc+6)/Fc<PK['ratio at 1.3'])
xs=[float(k) for k in PK['picks']]; print('  wind limit against ratio:',{r:round(float(np.interp(r,xs,[v[3] for v in PK['picks'].values()])),0) for r in (1.0,1.1,1.2)},'m/s')
for k,v in SL.items(): print('   ',k,v)
q=5.6e-7*2000*8*6.1e-8; sh('foot beyond the reach limit unnoticed (E 5.6e-7 per h, tested yearly) and a leg lost (B)',f'{q:.0e}','per h',1e-7,q<1e-7)
# ------------------------------------------------------------------ 13. ground friction and recovery
h('13 Wet or icy ground (R28) and recovery (R26)')
for mu in (.7,.6,.5,.4,.3,.15): print(f'  friction {mu}: walking slope limit at slip factor 1.3 = {math.degrees(math.atan(mu/1.3)):.0f} deg')
SB=json.load(open(H.parent/'loads/stability.json'))['mining']; mu0=P['site']['mu_mine']['value']; print(f"  bench friction needed, force in any direction: cutting {mu0*1.3/SB['LC1_working']['any']['sliding_fos']:.2f}, stall {mu0/SB['LC2_stall']['any']['sliding_fos']:.2f}")
for sl in (0,10,25): print(f'  dead machine dragged up {sl} deg at friction 0.7: {W*(math.sin(math.radians(sl))+.7*math.cos(math.radians(sl))):.0f} kN')
# ------------------------------------------------------------------ 14. masses
h('14 Cab mass'); wm=A*7.85e-3; tube=4*1.75+4*1.46+4*1.0; MB={'ROPS tube':tube*wm,'roof plate 10 mm and hatch frame':141,'floor plate 6 mm':112,'corner mounts, gussets, captive pins':100,'left door with second seal':97,'rear door 0.6 x 1.3 m, net of the window and panel it replaces':8,'front and roof grille':110,'glazing 4.5 m2 at 29 kg/m2':130,'lining and acoustic trim':90,'seat with harness':50,'seat levelling module':120,'consoles and controls':60,'air conditioning, heater, filter unit with three stages and boost blower':126,'displays, dust and pressure monitors, cab electronics':33,'wipers, washers, lights, mirrors':30,'hatch, rear exit fittings, escape gear, extinguisher':46,'cab isolators':40,'cab wiring':40,'operator':100}
for k0,v in MB.items(): print(f'  {k0}: {v:.0f} kg')
bud=2600; old=next(i['kg'] for i in c['masses'] if i['name'].startswith('cab')); print(f'  budget raised by the lead to 2 600 kg; params still carries {old}'); sh('total',r1(sum(MB.values()),0),'kg',bud,sum(MB.values())<=bud)
# ------------------------------------------------------------------ 15. safety functions and registers
h('15 Safety functions: ISO 13849-1 risk graph'); RG={'S1F1P1':'a','S1F1P2':'b','S1F2P1':'b','S1F2P2':'c','S2F1P1':'c','S2F1P2':'d','S2F2P1':'d','S2F2P2':'e'}
for q in csv.DictReader(open(H/'safety_functions.csv')):
    if q['PL_required']=='none claimed': print(f"  {q['id']} {q['function'][:80]}: no level claimed"); continue
    g_=RG[q['S']+q['F']+q['P']]; g_=chr(ord(g_)-1) if 'ONE LEVEL LOWER' in q['note'] else g_; print(f"  {q['id']} {q['function'][:80]}: {q['S']} {q['F']} {q['P']} -> PL {g_}"); assert g_==q['PL_required'],q['id']
rows=list(csv.DictReader(open(H/'fmea.csv')))
for q in rows: assert int(q['S'])*int(q['O'])*int(q['D'])==int(q['RPN']) and int(q['S_after'])*int(q['O_after'])*int(q['D_after'])==int(q['RPN_after']),q['id']
print(f'  fmea.csv: {len(rows)} rows; highest before {max(int(q["RPN"]) for q in rows)}; at or above 80 after:',[(q['id'],q['RPN_after']) for q in rows if int(q['RPN_after'])>=80])
rows=list(csv.DictReader(open(H/'risk_register.csv')))
for q in rows: assert int(q['severity'])*int(q['likelihood'])==int(q['score']) and int(q['residual_severity'])*int(q['residual_likelihood'])==int(q['residual_score']),q['id']
print(f'  risk_register.csv: {len(rows)} rows; 15 or more before: {sum(int(q["score"])>=15 for q in rows)}; 10 or more after:',[(q['id'],q['residual_score']) for q in rows if int(q['residual_score'])>=10])
