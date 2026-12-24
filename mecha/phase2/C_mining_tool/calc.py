"""Package C, cutting arm: kinematics, clearance, cylinders, stress, fatigue, masses, interface loads. Prints every arm figure in report.md and writes
arm_data.json. Run: python calc.py   (about 4 s). Cutting output, picks, pattern and dust: production.py. Brace arm: brace.py."""
import json,math,numpy as np
import arm as A, armstruct as B
from arm import P,T,ST,FM,CP,LIFT,STICK,TILT,GROW,G
H=lambda s:print('\n== '+s); O={}; deg=math.degrees; J3=(('lift',LIFT,'S'),('stick',STICK,'E'),('tilt',TILT,'W'))
# ---- plate sections chosen here (S690QL): boom, stick, brace arm in brace.py
BOOM=B.box(*A.BOX['boom']); ROOT=B.box(*A.BOX['boom_root']); STK=B.box(*A.BOX['stick'])
DETAIL=1.45                      # bosses, diaphragms, brackets on top of plain box (Phase 1 rule)
GRID=[(round(max(r,4.62) if z>5.5 else r,2),z) for r in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]
Q={k:A.pose(*v) for k,v in CP.items()}; Q.update({f'r{r} z{z}':A.pose(r,z) for r,z in GRID})
H('1. KINEMATICS'); print(f"shoulder x {1+A.S[0]:.2f} z {A.S[1]:.2f}; boom {A.L1}, stick {A.L2}, wrist to drum centre {A.LT:.3f} m; Phase 1 arm: boom 2.6, stick 1.7")
print(f"{'point':12}{'r':>6}{'z':>6}{'slew':>6}{'boom':>6}{'stick':>6}{'tool':>6} | gap frame legs ground cab, m")
for k in CP:
    q,g=Q[k]; r,z,psi=CP[k]; print(f"{k:12}{r:6.2f}{z:6.1f}{deg(psi):6.1f}{deg(q[0]):6.0f}{deg(q[1]):6.0f}{deg(q[2]):6.0f} | "+' '.join(f'{g[x]:.2f}' for x in('frame','legs','ground','cab')))
O['cut_points']={k:dict(r=round(CP[k][0],3),z=CP[k][1],slew_deg=round(deg(CP[k][2]),1),joint_deg=[round(deg(x),1) for x in Q[k][0]],gap={a:round(b,2) for a,b in Q[k][1].items()}) for k in CP}
allc=[min(g[x] for x in('frame','legs','cab')) for q,g in Q.values()]; print('smallest gap over named points and working grid',round(min(allc),2),'m, with the frame spine front recessed to x = 4.85')
g5=A.clearance(Q['low'][0],0,nose=[(5.05,0,1.05),(4.975,1.05,1.85)]); print(f"with package A's spine front at x = 5.05 the gap at the low point is {g5['frame']:.2f} m: clash" if g5['frame']<.05 else g5)
cyl={}
for k,g,_ in J3:
    L=[A.arms(q)[k] for q,_ in Q.values()]; lo,hi=min(l for l,_ in L)-.015,max(l for l,_ in L)+.015; need=hi-lo+.42+.0006*g['bore']
    cyl[k]=dict(n=g['n'],bore=g['bore'],rod=g['rod'],stroke=round(hi-lo,3),pin_min=round(lo,3),pin_max=round(hi,3),closed_needs=round(need,3),arm=[round(min(abs(a) for _,a in L),2),round(max(abs(a) for _,a in L),2)],kg_each=round(B.cyl_mass(g['bore'],g['rod'],hi-lo)))
    I=math.pi*(g['rod']/1e3)**4/64; cyl[k]['euler_kN']=round(math.pi**2*2.06e8*I/hi**2); print(k,cyl[k]); assert lo>=need-.02,(k,lo,need)
inr=lambda q:all(cyl[k]['pin_min']-.001<=A.arms(q)[k][0]<=cyl[k]['pin_max']+.001 for k in cyl)
horn=max((A.tilt(q[1],q[2],A.pts(q)['W'])[1][0]+.08)-(A.pts(q)['D'][0]+A.R) for q,_ in Q.values()); print(f"tilt horn stays {-horn:.2f} m behind the cut face at the closest pose")
CARRY=min(((r,z,b) for r in np.arange(2.6,4.6,.1) for z in np.arange(2.6,4.2,.1) for b in range(-90,-19,5) for q in [A.ik(r,z,b)] if q and inr(q) and (lambda g:min(g['frame'],g['legs'])>=.24)(A.clearance(q,0,A.legs(.6)))),key=lambda x:x[0]+.25*x[1]); qc=A.ik(*CARRY); gc=A.clearance(qc,0,A.legs(.6))
O['carry_pose']=dict(drum_xz=[round(1+CARRY[0],2),round(float(CARRY[1]),2)],tool_deg=CARRY[2],cutter_cog_xz=[round(float(1+A.pts(qc)['CT'][0]),2),round(float(A.pts(qc)['CT'][1]),2)])
print(f"walking carry pose: drum at x {1+CARRY[0]:.2f}, z {CARRY[1]}, cutter CoG x {1+A.pts(qc)['CT'][0]:.2f} z {A.pts(qc)['CT'][1]:.2f}, within strokes {inr(qc)}, gaps",{k:round(v,2) for k,v in gc.items()})
pat={}
for x in (5.4,5.6,5.9,6.2):
    for y in (0.,.72):
        o=[A.pose(math.hypot(x-1,y),z,math.atan2(y,x-1),.10) for z in (.425,.8,1.2,1.6,2.,2.5,3.5,5.,6.)]; pat[x,y]=round(min(min(g['frame'],g['legs']) for _,g in o),2)
print('cutting pattern, smallest gap to frame and legs over all heights, (x, y): m',pat); O['pattern_gap_m']={f'x{a} y{b}':v for (a,b),v in pat.items()}
H('1b. LOW CUTS, side reach before the drum or body meets the front legs or frame (0.08 m gap)')
for dx in (0,.4):
    Lg=A.legs(0,dx); row=[]
    for z in (.425,1,1.5,2,2.5):
        m=0
        for psi in range(0,41,1):
            x=A.pose(5.2,z,math.radians(psi),.08,Lg)
            if x is None or min(x[1][k] for k in('frame','legs','cab'))<.08: break
            m=psi
        row.append((z,m,round(5.2*math.sin(math.radians(m)),2)))
    print(f"front feet {dx} m back: (height, slew deg, y m)",row); O[f'low_side_reach_feet_back_{dx}']=row
# ---- masses
kg=lambda X,L:X['kgm']*L*DETAIL
m=dict(boom=kg(BOOM,A.L1+.35),stick=kg(STK,A.L2+.75),liftcyl=2*cyl['lift']['kg_each'],stickcyl=2*cyl['stick']['kg_each'],tiltcyl=cyl['tilt']['kg_each'],hoses=250,guards=120,cutter=3650)
HB=B.box(*A.BOX['hitch']); m['hitch']=B.box(.50,.50,.0215,.0215)['kgm']*A.HITCH*1.2+1*.70*.70*.036*B.RHO+2*.80*.25*.020*B.RHO+20; m['boom']+=200; m['stick']+=58; dk=lambda R,d,dt:math.pi*(R*R-d*d/4)*dt*B.RHO   # extra thickness dt on a boss or lug of outer radius R, hole d
gx=[sum(L['n'][k]*dk(L['R'],L['d'],L['t']-L['t0']) for L in A.LG.values()) for k in (0,1,2)]; pin=[round(sum(L['n'][k]*math.pi/4*L['d']**2*(L['t']-L['t0'])*B.RHO for L in A.LG.values())) for k in (0,1,2)]   # everything above the first issue's sizes
t0_=B.box(.58,.55,.028,.018); m['boom']+=gx[0]+(ROOT['kgm']-BOOM['kgm'])*(A.ROOT+.35)*1.05; m['stick']+=gx[1]+(B.box(A.BOX['tail'][0],.55,*A.BOX['tail'][1:])['kgm']-t0_['kgm'])*.85*1.05; m['hitch']+=gx[2]+pin[2]-math.pi*.17**2*.036*B.RHO   # thicker boom root and tail plates; hitch walls 23 mm at the wrist tapering to 20 at the cutter; 340 mm hole in the middle of the hitch flange plate
m={k:round(v) for k,v in m.items()}   # local strengthening found in lugs_welds.py: shoulder boss, lift lug, elbow boss, tail flange (hand weights)
H('2. MASSES before growth, kg'); bo=m['boom']+m['liftcyl']+m['hoses']; so=m['stick']+m['stickcyl']+m['tiltcyl']+m['guards']; print(m); pins=dict(boom=130+pin[0],stick=110+pin[1])   # longer pins for the thicker lugs
bo+=pins['boom']; so+=pins['stick']
tot=bo+so+m['hitch']+3650; print(f"boom assembly {bo} (cap 3500), stick assembly {so} (cap 2700), hitch {m['hitch']} (cap 400), cutter 3650; arm total {tot} of 9700, saved {9700-tot}")
O['mass_kg']=dict(cutter=3650,hitch=m['hitch'],stick_assembly=so,boom_assembly=bo,saved_vs_budget=9700-tot,parts=m)
mw={**m}; mw['stick']+=mw.pop('guards')
H('3. CYLINDER PRESSURES, bar (tool force any direction in the arm plane, plus dead load with growth)')
worst={}
for c in ('M1','M2'):
    for k,(q,_) in Q.items():
        for j,v in A.bars(A.joint(q,FM[c],mw)).items():
            for d,x in zip(('push','pull'),v): worst[(c,j,d)]=max(worst.get((c,j,d),(0,)),(x,k))
for k,v in worst.items(): print(*k,round(v[0]),'at',v[1])
O['pressures_bar']={'_'.join(k):[round(v[0]),v[1]] for k,v in worst.items()}
fm={}
for j,g,Jn in J3:                          # static tool push available at 320 bar, and the pressures that hold it to M2 in every pose
    o=[]
    for k,(q,_) in Q.items():
        lev=np.hypot(*(A.pts(q)['D']-A.pts(q)[Jn])); ar=A.arms(q)[j][1]; dq=A.dead(q,Jn,mw)
        for push in (True,False):
            c1=A.cap(g,push,1)*(1 if push else -1); s=np.sign(ar*c1); o.append((push,(abs(c1*320*ar)+s*dq)/lev,(FM['M2']*lev-s*dq)/abs(c1*ar),(FM['M1']*lev-s*dq)/abs(c1*ar)))
    fm[j]={('push' if d else 'pull'):dict(tool_force_at_320_max=round(max(x[1] for x in o if x[0]==d)),limit_bar_for_M2=round(min(x[2] for x in o if x[0]==d)),needed_bar_for_M1=round(max(x[3] for x in o if x[0]==d))) for d in (True,False)}; print(j,fm[j])
O['feed_limit']=fm
for j,g,Jn in J3:
    for d in ('push','pull'):
        ps=1.05*fm[j][d]['needed_bar_for_M1']; o=[]
        for k,(q,_) in Q.items():
            lev=np.hypot(*(A.pts(q)['D']-A.pts(q)[Jn])); ar=A.arms(q)[j][1]; c1=A.cap(g,d=='push',1)*(1 if d=='push' else -1); o.append((abs(c1*ps*ar)+np.sign(ar*c1)*A.dead(q,Jn,mw))/lev)
        fm[j][d]['tool_force_max_if_fixed_limit_set_for_M1']=round(max(o))
print('fixed pressure limits just high enough for M1 still allow a static tool push of up to',max(v[d]['tool_force_max_if_fixed_limit_set_for_M1'] for v in fm.values() for d in v),'kN against M2',round(FM['M2']),'kN')
ff={}
for j,g,Jn in J3: ff[j]={'area_cm2_push':round(g['n']*A.area(g['bore'])*1e4,1),'area_cm2_pull':round(g['n']*(A.area(g['bore'])-A.area(g['rod']))*1e4,1)}
vol=lambda a,b_:{j:(lambda d:d*(ff[j]['area_cm2_push'] if d>0 else -ff[j]['area_cm2_pull'])/10)(A.arms(b_)[j][0]-A.arms(a)[j][0]) for j in ff}   # litres
mv={'raise toe to crest':((5.05,.425),(5.05,6.)),'cut down crest to toe':((5.05,6.),(5.05,.425)),'crowd 0.6 m at 3 m':((4.4,3.),(5.0,3.))}; O['moves']={}
for n,(a_,b_) in mv.items():
    if 'cut' in n or 'raise' in n:                      # sum along the path, each cylinder counted in its own direction
        zz=np.linspace(a_[1],b_[1],15); qs=[A.pose(5.05,z)[0] for z in zz]
    else: qs=[A.pose(r,3.)[0] for r in np.linspace(a_[0],b_[0],5)]
    v=sum(sum(vol(x,y).values()) for x,y in zip(qs,qs[1:])); d=math.hypot(b_[0]-a_[0],b_[1]-a_[1]); O['moves'][n]=dict(litres=round(v,1),s_at_130=round(v/130*60),s_at_400=round(v/400*60)); print(f"{n}: {v:.0f} l of oil over {d:.1f} m; {v/130*60:.0f} s at 130 l/min (cutter running), {v/400*60:.0f} s at 400 l/min; tip speed at 130 l/min {d/(v/130*60)*1e3:.0f} mm/s")
O['cylinders']=cyl; O['cylinder_areas']=ff
H('4. STRESS, M1 and M2 in every direction in space, dead load included; limit %d MPa at welds'%ST['weld_design_stress_mpa'])
SEC=[('boom',s,ROOT if s<A.ROOT else BOOM) for s in (0.,.4,1.1,1.5,1.8,2.19,2.21,2.5)]+[('stick',s,STK) for s in (0.,.35,.7,1.0)]
MX={(b,s,k):B.matrix(q,b,s,mw) for b,s,_ in SEC for k,(q,_) in Q.items()}; res={}
for b,s,X in SEC:
    r={c:max((B.stress(X,FM[c],MX[b,s,k])[0],k) for k in Q) for c in FM}; g=max((B.stress(X,1,MX[b,s,k])[1],k) for k in Q); gt=max(B.stress(X,1,MX[b,s,k])[2] for k in Q); ds=max(B.stress(X,1,MX[b,s,k])[3] for k in Q)
    res[b,s]=(r,g,gt,ds); print(f"{b:6} {s:4.2f} m  M1 {r['M1'][0]:4.0f}  M2 {r['M2'][0]:4.0f} MPa at {r['M2'][1]:12} | {g[0]:.3f} MPa per kN, dead {ds:.0f}")
O['stress_MPa']={b:{c:round(max(res[x,s][0][c][0] for x,s in res if x==b)) for c in FM} for b in('boom','stick')}
hs=(FM['M2']*A.LT/HB['Wy']+FM['M2']/HB['A'])/1e3; print(f"hitch box 500 x 500 x 23 at the wrist: M2 {hs:.0f} MPa any direction, {A.LT/HB['Wy']/1e3:.3f} MPa per kN (one-piece forging, no weld at the corner)"); O['stress_MPa']['hitch']=dict(M1=round(hs*FM['M1']/FM['M2']),M2=round(hs))
lift15={b:max(1.5*res[x,s][3] for x,s in res if x==b) for b in('boom','stick')}; print('lifting 1.5 x dead load:',{k:round(v) for k,v in lift15.items()},'MPa; walking 1.3 x dead:',{k:round(v*1.3/1.5) for k,v in lift15.items()})
H('5. ARM NATURAL FREQUENCY AND FATIGUE')
BE=1.2e6                                                # kPa, effective oil and hose stiffness (A)
def fn(q):
    a=A.arms(q); p=A.pts(q); c=0
    for j,g,Jn in J3:
        s=cyl[j]['stroke']; x=min(max(a[j][0]-cyl[j]['pin_min'],.08*s),.92*s); kc=g['n']*BE*(A.area(g['bore'])/(x+.05)+(A.area(g['bore'])-A.area(g['rod']))/(s-x+.05)); c+=(np.hypot(*(p['D']-p[Jn]))/a[j][1])**2/kc
    me=GROW*(m['cutter']+m['hitch']+.5*(m['stick']+m['tiltcyl'])+.25*(m['boom']+m['stickcyl']))/1e3; return math.sqrt(1/(1.35*c)/me)/2/math.pi     # 1.35: plate and pin give (A)
fr={k:fn(q) for k,(q,_) in Q.items()}; print(f"first in-plane mode {min(fr.values()):.1f}-{max(fr.values()):.1f} Hz; chain drive turns at {T['rpm']/60:.2f} Hz")
Fm=FM['M1']/P['cutting_model']['tool_dynamic_factor']; NP=25; COV=1/math.sqrt(NP); v=math.pi*T['drum_diameter_m']*T['rpm']/60; tau=.03/v; hrs=3000
def respsd(f0,cov=COV,z=.08):
    """tool-force-equivalent response s.d.: exponential-correlation pick noise, background + resonance"""
    S1=lambda f:4*tau/(1+(2*math.pi*f*tau)**2); return Fm*cov*math.sqrt(4*tau*f0*.9+math.pi*f0*S1(f0)/(4*z))
def spectrum(f0,cov=COV,z=.08,stall=5,cyc=40):
    sd=respsd(f0,cov,z); return B.rayleigh(sd,f0*3600*hrs)+[(.2*Fm,T['rpm']*60*hrs),(math.sqrt(2)*FM['M1'],cyc*hrs),(1.3*FM['M2'],stall*hrs)]
f0=float(np.median(list(fr.values()))); print(f"mean resultant {Fm:.1f} kN; {NP} picks engaged -> force s.d. {COV*100:.0f} % (chi-square, 2 d.o.f. per pick); pick speed {v:.2f} m/s, chip time {tau*1e3:.0f} ms; at {f0:.1f} Hz response s.d. {respsd(f0):.1f} kN")
KAP=.20                                                 # sideways share of the fluctuating force; twice the 10 % side force in params (A-CUT-8), measured in the trial
NW=843750*8                                             # leg steps in the life (loads.json), each cycling the dead load by +/-15 %
GP=[k for k in Q if k.startswith('r')]                  # equal time over the working grid (heights 0.4-6 m, four reaches)
GRk=lambda ks:{(b,s):np.array([[np.hypot(g[0],g[2])+ks*abs(g[1]) for g in B.corner_grad(X,MX[b,s,k][0])] for k in GP]) for b,s,X in SEC}; GRS={x:GRk(x) for x in(KAP,.5)}   # pose x corner, worst in-plane direction
def life(cat,b,s,bound=False,kap=KAP,**k):
    GR=GRS[kap]
    sp=spectrum(f0,**k); w=[(.3*res[b,s][3],NW)]
    if bound: return hrs/max(B.damage(cat,[(r*res[b,s][1][0],n) for r,n in sp]+w),1e-9)
    return hrs/max(max(np.mean([B.damage(cat,[(r*g,n) for r,n in sp]+w) for g in GR[b,s][:,c]]) for c in range(4)),1e-9)
fat={}
for b,s,X in SEC:
    L={c:life(c,b,s) for c in (71,80,90)}; fat[b,s]=L; print(f"{b:6} {s:4.2f} m  life, cutting hours: FAT 71 {L[71]:9.0f}  FAT 80 {L[80]:9.0f}  FAT 90 {L[90]:9.0f} | bound (worst pose and direction in space all the time, FAT 80) {life(80,b,s,True):7.0f}")
low=lambda x,c=71,**k:min(life(c,b,s,**k) for b,s,_ in SEC if b==x)
for n,k in (('base',{}),('pick scatter +20 %',dict(cov=COV*1.2)),('pick scatter -20 %',dict(cov=COV*.8)),('damping 5 %, not 8 %',dict(z=.05)),('stalls x4',dict(stall=20)),('cut cycles x2',dict(cyc=80)),('side share 0.5, not 0.2',dict(kap=.5))): print(f"  {n:22} lowest life FAT 71: boom {low('boom',**k):8.0f} h, stick {low('stick',**k):8.0f} h")
O['fatigue_life_h_FAT71']={b:round(min(fat[x,s][71] for x,s in fat if x==b)) for b in('boom','stick')}; O['natural_frequency_Hz']=[round(min(fr.values()),1),round(max(fr.values()),1)]
H('6. LOADS ON THE TORSO (package A), kN, tool force any direction incl. 1.25, dead load x growth')
SPR=.62; best={c:dict(shoulder_pin=[0,''],shoulder_side_y=0,lift_base_each=[0,'']) for c in FM}; tab=[]
for c in FM:
    for k,(q,_) in Q.items():
        p=A.pts(q); dv=A.v3 if hasattr(A,'v3') else B.v3
        for az in range(0,360,30):
            for el in range(-90,91,30):
                e=np.array([math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))])*FM[c]; lev=p['D']-A.S
                M=lev[0]*e[2]-lev[1]*e[0]+A.dead(q,'S',mw); a=A.arms(q)['lift'][1]; fc=-M/a; Bp,Lp=A.lift(q[0]); ec=(Lp-Bp)/np.hypot(*(Lp-Bp)); Wt=sum(w for _,w,_ in A.weights(q,mw))
                Rr,Rz=e[0]+fc*ec[0],e[2]-Wt+fc*ec[1]; yaw=e[1]*lev[0]; roll=e[1]*lev[1]                       # lateral couples at the shoulder
                for sg in(1,-1):
                    fr_,fz=Rr/2+sg*yaw/SPR,Rz/2+sg*roll/SPR; best[c]['shoulder_pin']=max(best[c]['shoulder_pin'],[round(math.hypot(fr_,fz)),k,round(fr_),round(fz)])
                best[c]['shoulder_side_y']=max(best[c]['shoulder_side_y'],round(abs(e[1]))); best[c]['lift_base_each']=max(best[c]['lift_base_each'],[round(abs(fc)/2),k,'push' if fc>0 else 'pull'])
    print(c,best[c])
print(f"shoulder bosses {SPR} m apart (centres), pin at x {1+A.S[0]:.2f} z {A.S[1]:.2f}; lift cylinder base pin x {1+A.S[0]+LIFT['base'][0]:.2f} z {A.S[1]+LIFT['base'][1]:.2f}, cylinders at y +/-0.44")
O['torso_loads_kN']=best; O['shoulder_pin_xz']=[1+float(A.S[0]),float(A.S[1])]; O['lift_base_pin_xz']=[round(1+A.S[0]+LIFT['base'][0],3),round(A.S[1]+LIFT['base'][1],3)]
H('7. PINS (42CrMo4 QT, bush pressure limit 100 MPa, shear 150 MPa at M2; A)')
for n,F,d,w,pl in (('shoulder, each side',best['M2']['shoulder_pin'][0],160,130,1),('lift cylinder',best['M2']['lift_base_each'][0],110,110,2),('stick cylinder',worst['M2','stick','pull'][0]*A.cap(STICK,0,1)/2,100,100,2),('tilt cylinder',max(worst['M2','tilt','pull'][0]*A.cap(TILT,0,1),worst['M2','tilt','push'][0]*A.cap(TILT,1,1)),120,120,2)):
    print(f"{n:22} {F:5.0f} kN  pin {d}: bush {F*1e3/d/w:4.0f} MPa, shear {F*1e3/pl/(math.pi*d*d/4):4.0f} MPa")
H('8. VISIBILITY (package D): direction of arm parts from the eye point, torso axes, + left/up')
eye=np.array([.80,1.15,4.25]); O['arm_from_eye_deg']={}; print('eye point from package D',eye)
for k,q in [(k,Q[k][0]) for k in CP if 'R' not in k and 'L' not in k]+[('carry',qc)]:
    p=A.pts(q); o={}
    for n in 'EWD':
        x=np.array([1+p[n][0],0,p[n][1]])-eye; o[n]=(round(deg(math.atan2(x[1],x[0]))),round(deg(math.atan2(x[2],math.hypot(x[0],x[1])))))
    O['arm_from_eye_deg'][k]=o; print(f"{k:11} elbow {o['E']}  wrist {o['W']}  drum {o['D']} (azimuth, elevation)")
O['arm_half_width_m']=A.HW; O['arm_half_depth_m']=A.HD
json.dump(O,open(A.HERE/'arm_data.json','w'),indent=1)
