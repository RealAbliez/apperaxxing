"""Package B, part 9: weight. 1 bored piston rods of the 40 leg cylinders and of the arm and slew cylinders; 2 carbon-wound barrels, option only; 3 tanks and 100 l less oil; 4 new stick and tilt cylinders of package H; 5 tolerance of the arm feed supply.
Own calculation, not package I's. Writes weight.json. Run calc_gait.py, calc_feed.py and calc_arm_level.py first, then: python calc_weight.py (about 15 s)."""
import json,math,sys,time,importlib.util,io,contextlib,itertools,numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl; from legflow import *
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); pi=math.pi; RHO=7850.; E=210e9; FT=MASS/76.5; GA=json.load(open(HERE/'gait.json')); AL=json.load(open(HERE/'armlevel.json')); ST_=json.load(open(HERE.parent/'H_arm_structure/statics.json')); AMP=json.load(open(HERE.parent/'H_arm_structure/amplification.json'))
ar=lambda a,b=0.: pi/4*(a*a-b*b)
def cm(D,rod,s): return RHO*pi/4*(((1.2*D)**2-D*D)*(s+.12)+rod*rod*(s+.20))+90*(D/.2)**1.8      # common mass rule, any rod
def kt(b,a,L=.25,S=.14,ns=160,nr=40,flat=0.):
    """axisymmetric finite elements: highest stress at a blind bore end / mean stress of the bored part. b,a outer and bore radius; bore length modelled L, solid length S beyond the end of the bore; elliptic end, depth a*(1+flat)"""
    e=a*(1+flat); s=np.linspace(0,1,ns+1); In=[];Ou=[]
    n1=ns//2; z1=L*(1-np.linspace(1,0,n1+1)**1.0); 
    for z in np.linspace(0,1,n1+1)[:-1]: zz=L*(1-(1-z)**1.6); In.append((a,zz)); Ou.append((b,zz))
    for t in np.linspace(0,1,ns-n1+1):
        ph=t*np.pi/2; In.append((a*np.cos(ph),L+e*np.sin(ph)))
        H=L+e+S; tc=.6
        Ou.append((b,L+(H-L)*t/tc) if t<=tc else (b*(1-(t-tc)/(1-tc)),H))
    In,Ou=np.array(In),np.array(Ou); g=np.linspace(0,1,nr+1)**1.6; X=np.stack([In*(1-w)+Ou*w for w in g],1); N=X.reshape(-1,2); nx=nr+1
    el=np.array([[i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j] for i in range(ns) for j in range(nr)]); E,v=210e9,.3; c=E/(1+v)/(1-2*v); D=c*np.array([[1-v,v,v,0],[v,1-v,v,0],[v,v,1-v,0],[0,0,0,(1-2*v)/2]])
    xe=N[el]; Ke=np.zeros((len(el),8,8)); gp=1/3**.5
    def B(xi,et):
        dN=.25*np.array([[-(1-et),(1-et),(1+et),-(1+et)],[-(1-xi),-(1+xi),(1+xi),(1-xi)]]); Nf=.25*np.array([(1-xi)*(1-et),(1+xi)*(1-et),(1+xi)*(1+et),(1-xi)*(1+et)]); J=np.einsum('ai,eib->eab',dN,xe); dt=np.linalg.det(J); d=np.linalg.solve(J,np.broadcast_to(dN,(len(el),2,4))); r=xe[:,:,0]@Nf; b_=np.zeros((len(el),4,8)); b_[:,0,0::2]=d[:,0]; b_[:,1,1::2]=d[:,1]; b_[:,2,0::2]=Nf/np.maximum(r,1e-9)[:,None]; b_[:,3,0::2]=d[:,1]; b_[:,3,1::2]=d[:,0]; return b_,dt,r
    for xi in (-gp,gp):
        for et in (-gp,gp): b_,dt,r=B(xi,et); Ke+=np.einsum('eki,kl,elj,e->eij',b_,D,b_,abs(dt)*r)
    dof=np.stack([2*el,2*el+1],2).reshape(len(el),8); K=sp.csr_matrix((Ke.ravel(),(np.repeat(dof,8,1).ravel(),np.tile(dof,(1,8)).ravel())),shape=(2*len(N),)*2)
    bot=np.where(N[:,1]<1e-9)[0]; ax=np.where(N[:,0]<1e-9)[0]; top=np.where(N[:,1]>L+e+S-1e-9)[0]; fix=np.r_[2*bot+1,2*ax]; u=np.zeros(2*len(N)); F=np.zeros(2*len(N))
    # unit pressure on the solid end, 1 Pa pull
    o=top[np.argsort(N[top,0])]
    for p,q in zip(o[:-1],o[1:]): r0,r1=N[p,0],N[q,0]; h=r1-r0; F[2*p+1]+=h*(2*r0+r1)/6; F[2*q+1]+=h*(r0+2*r1)/6
    fr=np.setdiff1d(np.arange(2*len(N)),fix); u[fr]=sl.spsolve(K[np.ix_(fr,fr)].tocsc() if 0 else K[fr][:,fr].tocsc(),F[fr]); b_,_,_=B(0,-1); s_=np.einsum('kl,elj,ej->ek',D,b_,u[dof]); sg=s_*(b*b-a*a)/b/b; w=[]
    for x in sg: m=np.array([[x[0],x[3]],[x[3],x[1]]]); w.append(max(np.abs(np.linalg.eigvalsh(m)).max(),abs(x[2])))
    w=np.array(w).reshape(ns,nr)[:,0]; return w.max(),w[2],X[int(w.argmax()),0]
# ------------------------------------------------------------------ 1
P_('1. BORED PISTON RODS'); FY=lambda d:700. if d<=.16 else 600.; FYO=lambda d:550. if d<=.16 else 500.; RM=900.      # 34CrNiMo6+QT and, for the solid rod, 42CrMo4+QT, 100-160 and 160-250 mm, EN 10083-3 from memory [A]
print("  design: rod and eye are ONE forging, or the eye is screwed on the solid end. The bore is blind, drilled from the PISTON end, stops 140 mm before the eye end with a pointed (elliptic) end twice as deep as its radius, and is shut by a plug with two seals inside the piston nose; the plug rests on a step in the bore. The lift and tilt rods are SOLID (review C, recheck 4). No weld anywhere on the rod. The bore is dry: no position sensor sits in it (package E reads the joints)")
print("  steel 34CrNiMo6+QT, not 42CrMo4: yield 700 MPa up to 160 mm, 600 above, tensile 900 (42CrMo4: 550, 500, 800) [A: EN 10083-3 from memory, TO VERIFY]; limits: yield / 1.5 at the highest pressure a chamber sees, 380 / 410 / 375 bar at hip / knee / yaw after a leg is lost at 90 t; buckling factor 3.5 as usual for cylinders")
# name: number, bore, rod, rod bore, stroke, longest pin length, pin radius, nose thread outside diameter
STICK=.115; SEAT=dict(hip=.005,knee=.005,yaw=.003,stick=.005,slew=.003); EYE=dict(hip=.32,knee=.30,yaw=.18,lift=.26,stick=.30,tilt=.28,slew=.18); GAP=dict(lift=.185)      # step in the bore radius that the plug rests on, m; outside diameter of the rod eye, m: lift, stick from package H's design.py, tilt 280 and not H's 260 (part 4b), others twice the pin [A]; barrel end to rod pin when closed, m, package H's request
rng={'hip':1.729,'knee':1.914,'yaw':1.31}
CY={'hip':(16,.200,.140,.105,.59,rng['hip'],.080,.130),'knee':(8,.230,.175,.140,.64,rng['knee'],.075,.165),'yaw':(16,.170,.115,.085,.42,rng['yaw'],.045,.105),'lift':(2,.200,.140,0.,1.04,2.666,.070,.130),'stick':(1,.260,.180,STICK,1.15,2.929,.080,.170),'tilt':(1,.240,.140,0.,.40,1.468,.075,.130),'slew':(2,.140,.090,.060,.87,1.90,.045,.080)}
def column(D,do,di,st,Lm,gap=.20):
    """Euler load, N, pinned ends: rod over stroke + gap, barrel over the rest; barrel outside 1.2 x bore"""
    n=120; h=Lm/n; x=(np.arange(n-1)+1)*h; I=np.where(x>Lm-(st+gap),pi/64*(do**4-di**4),pi/64*((1.2*D)**4-D**4)); K=(2*np.eye(n-1)-np.eye(n-1,k=1)-np.eye(n-1,k=-1))/h**2; w=np.linalg.eigvals(E*np.diag(I)@K); return float(np.sort(w.real)[0])
MU=.15; LEG=('hip','knee','yaw'); PX=dict(hip=380e5,knee=410e5,yaw=375e5)      # highest pressure a chamber sees, Pa: a leg lost at 90 t (calc_loss.py: 371 to 380 / 409 / 353)
def rod(nm,di):
    n,D,do,_,st,Lm,rp,dn=CY[nm]; leg=nm in LEG; p=PX[nm] if leg else {'lift':1271e3/ar(D),'stick':1299e3/ar(D,do),'tilt':1290e3/ar(D,do),'slew':155e5}[nm]; F=p*ar(D) if nm not in ('stick','tilt') else {'stick':795e3,'tilt':854e3}[nm]*1.3      # stick and tilt mostly pull; push at 260 kN scaled from package H's 200 kN case
    Z=[]
    for d in (0.,di): A_,W=ar(do,d),pi/32*(do**4-d**4)/do; Pc=column(D,do,d,st,Lm,GAP.get(nm,.20)); M=F*(MU*rp+Lm/400)+1.3*cm(D,do,st)*9.81*Lm/8; Z.append((F/A_/1e6,(F/A_+M/(1-F/Pc)/W)/1e6,Pc/F))
    pull={'lift':1530e3,'stick':1299e3,'tilt':1290e3}.get(nm,p*ar(D,do)); d3=dn-1.227*.003; pe=max(p,350e5) if nm!='slew' else 155e5
    ds=di+2*SEAT.get(nm,0.) if di else 0.; N1=pull/ar(d3,ds)/1e6; ew=EYE[nm]/2/rp; lug=pull*(ew**2+1)/(ew**2-1)/(2*rp*WE[nm])/1e6      # ds: bore in the nose in front of the step; lug: hoop stress at the eye bore, thick ring under pin pressure
    hoop=(2*pe*do**2/(do**2-di**2) if di else pe)/1e6; axp=pull/ar(do,di)/1e6; vm=math.sqrt(axp**2+axp*hoop+hoop**2); leak=pe*(do**2+di**2)/(do**2-di**2)/1e6 if di else 0.; tp=math.ceil(ds/2*math.sqrt(1.24*pe/250e6)*1e3)/1e3; du=pe*do/E*((do**2+di**2)/(do**2-di**2)-.3)*1e6 if di else pe*do/E*.7*1e6; push_plug=pe*ar(ds) if di else 0.; seat=push_plug/ar(ds,di)/1e6 if di else 0.
    s_=RHO*ar(di)*(st+.06-di/3)-RHO*ar(ds)*tp*1.6 if di else 0.; r=dict(n=n,rod=f'{do*1e3:.0f}/{di*1e3:.0f}',push_kN=round(F/1e3),pull_kN=round(pull/1e3),stress=[round(Z[0][1]),round(Z[1][1])],axial=round(Z[1][0]),reserve=[round(FYO(do)/Z[0][1],2),round(FY(do)/Z[1][1],2)],limit=round(FY(do)/1.5),buckling=[round(Z[0][2],1),round(Z[1][2],1)],nose=round(N1),nose_preloaded=round(1.5*N1),nose_bore_mm=round(ds*1e3),plug_push_kN=round(push_plug/1e3),seat_MPa=round(seat),eye_MPa=round(lug),oil_outside=round(vm),leak=round(leak),plug_mm=round(tp*1e3),squeeze_um=round(du),kg_solid=round(cm(D,do,st),1),saves=round(s_,1),oil_if_leaking_l=round(ar(di)*(st+.06)*1e3,1))
    lim=FY(do)/1.5; r['pass']=bool(Z[1][1]<=lim and Z[1][2]>=3.5 and r['nose_preloaded']<=lim and seat<=lim and lug<=lim and vm<=lim); return r
WE=dict(hip=.100,knee=.095,yaw=.060,lift=.110,stick=.150,tilt=.140,slew=.060)      # width of the rod eye, m: lift, stick, tilt from package H (110, 150, 140), others [A]
I_={'hip':.090,'knee':.115,'yaw':.075}; RI={k:rod(k,v) for k,v in I_.items()}; O['package_I_sizes']={k:dict(saves=v['saves'],stress=v['stress'][1],ok=v['pass']) for k,v in RI.items()}; w=sum(v['n']*v['saves'] for v in RI.values()); O['package_I_saves']=round(w)
print(f"  package I's bores 90 / 115 / 75 mm in these rods: {[(k,v['stress'][1],'MPa',v['buckling'][1],'PASS' if v['pass'] else 'FAILS') for k,v in RI.items()]}; but with the pointed end and the plug they save {w:.0f} kg, not 1 242. CHOSEN: 105 / 140 / 85 mm")
R1={k:rod(k,CY[k][3]) for k in CY}; tot=dict(leg=sum(R1[k]['n']*R1[k]['saves'] for k in LEG),arm=sum(R1[k]['n']*R1[k]['saves'] for k in ('lift','stick','tilt')),slew=2*R1['slew']['saves'])
for nm,r in R1.items(): D=CY[nm][1]; print(f"  {nm} {r['n']} x {D*1e3:.0f}/{r['rod']}: push {r['push_kN']} kN; axial {r['axial']}, with pin friction 0.15, crookedness and weight {r['stress'][0]} solid -> {r['stress'][1]} MPa of {r['limit']}; yield / stress {r['reserve'][0]} -> {r['reserve'][1]}; buckling factor {r['buckling'][0]} -> {r['buckling'][1]}; piston nose {r['nose']} MPa at {r['pull_kN']} kN pull, {r['nose_preloaded']} with the nut preloaded (1.5 x)"+(f", bore there {r['nose_bore_mm']} mm: oil pushes the plug on its step with {r['plug_push_kN']} kN, {r['seat_MPa']} MPa" if CY[nm][3] else ', no bore, no plug')+f"; eye {r['eye_MPa']} MPa; oil squeezing the empty bore plus pull {r['oil_outside']} MPa, rod gets {r['squeeze_um']} um thinner; plug leaking {r['leak']} MPa, {r['oil_if_leaking_l']} l; plug {r['plug_mm']} mm; saves {r['saves']} of {r['kg_solid']} kg -> {'PASS' if r['pass'] else 'FAILS'}")
O['rods']=R1; O['saves']={k:round(v) for k,v in tot.items()}; O['saves_per_leg']=round(tot['leg']/8,1); print(f"  saved: leg cylinders {tot['leg']:.0f} kg ({tot['leg']/8:.1f} a leg; plan D-40 1 240), arm {tot['arm']:.0f}, slew {tot['slew']:.0f}")
q=CY['lift']; O['lift_stop']={f'{b*1e3:.0f}':round(3600e3/ar(q[7]-1.227*.003,b)/1e6) for b in (0.,.07)}; print(f"  lift cylinders hit by package H's largest end-stop pull, 3 600 kN: piston nose {O['lift_stop']['0']} MPa solid, {O['lift_stop']['70']} with the 70 mm bore of the last issue, yield 700. Gland, cushion and barrel thread for that pull are the maker's: TO VERIFY")
print(f"  proof test 1.5 x 350 = 525 bar on the rod side: empty bore {max(2*52.5*CY[k][2]**2/(CY[k][2]**2-CY[k][3]**2) for k in CY):.0f} MPa hoop at most. Oil: outside sizes stay, so flows, speeds and forces do not change and no oil is added or saved")
b=lambda k:1/(1/(1.2e9*ar(CY[k][1])/(.5*CY[k][4]+.05))+(CY[k][4]+.2)/(E*ar(CY[k][2],CY[k][3])))/(1/(1/(1.2e9*ar(CY[k][1])/(.5*CY[k][4]+.05))+(CY[k][4]+.2)/(E*ar(CY[k][2])))); print('  stiffness of oil and rod together, bored against solid:',{k:round(b(k),3) for k in ('hip','knee','yaw','lift','stick','tilt')})
P_('1c. ROD DATA FOR A POSITION SENSOR (package E, CR-E30)'); O['sensor']={}; TO,TI,PM=.020,.014,410e5      # guide tube outside, bore, m [A]; highest pressure
for k in ('hip','knee'):
    n,D,do,di,st,Lm,rp,dn=CY[k]; dep=st+.06; tip=di; r_=lambda x:di/2*math.sqrt(max(0,1-max(0,(x-(dep-tip))/tip)**2)); tp=R1[k]['plug_mm']/1e3; tph=math.ceil(di/2*math.sqrt(2.47*PM/250e6)*1e3)/1e3; Lt=dep-.020; It=pi/64*(TO**4-TI**4); mt=RHO*ar(TO,TI)+870*ar(TI); f1=15.42/2/pi*math.sqrt(E*It/mt/Lt**4); wet=ar(TI)*Lt*1e3; full=ar(di)*(dep-di/3)*1e3
    dm_=RHO*(ar(TO,TI)*Lt+ar(di)*(tph-tp)*1.6)+870*ar(TI)*Lt; hp=52.5*(TO**2+TI**2)/(TO**2-TI**2)
    O['sensor'][k]=dict(rod_mm=do*1e3,bore_mm=di*1e3,wall_mm=round((do-di)*500,1),stroke_mm=st*1e3,rod_length_mm=round((st+.20)*1e3),bore_depth_from_piston_end_mm=round(dep*1e3),tip_ellipse_depth_mm=round(tip*1e3),bore_diameter_20mm_before_tip_mm=round(2e3*r_(dep-.02)),solid_to_eye_mm=140,plug_mm=round(tp*1e3),plug_with_20mm_hole_mm=round(tph*1e3),nose_thread_mm=dn*1e3,eye_pin_radius_mm=rp*1e3,tube_length_mm=round(Lt*1e3),room_beyond_stroke_mm=round((Lt-st)*1e3),tube_hoop_MPa_at_525_bar=round(hp),tube_first_mode_Hz=round(f1),oil_in_tube_l=round(wet,2),oil_if_bore_open_l=round(full,1),added_kg=round(dm_,1)); print(f"  {k}: {O['sensor'][k]}")
hb_=2*A['hip']*.28+.006; hs_=ar(CY['hip'][3])*(.65-CY['hip'][3]/3); kb__=A['knee']*.32+.003; ks_=ar(CY['knee'][3])*(.70-CY['knee'][3]/3); O['sensor']['softer_if_open']=[round(100*hs_*2/hb_),round(100*ks_/kb__)]
print(f"  a normal open rod bore, filled with oil, would add {100*2*hs_/hb_:.0f} % to the oil behind both hip pistons ({100*hs_/hb_:.0f} % if only one has it) and {100*ks_/kb__:.0f} % at the knee: softer legs and slower landing. So the bore stays dry: a closed steel tube, 20 mm outside and 14 inside, sits in a central hole of the plug; the probe slides in the tube, the magnet ring sits on the plug, the far tube end rests in a spider")
print("  open: probe diameter, magnet size, dead zone at the probe tip and head size of the sensor (data sheet not read); the head must sit in the cylinder base, beside the base eye, and the dead lengths are already short")
P_('1b. FATIGUE, 5 000 h'); KT={k:[kt(CY[k][2]/2,CY[k][3]/2,flat=f_)[0] for f_ in (0.,1.)] for k in CY if CY[k][3]}; KTD=1.25; O['kt']={k:[round(float(x),2) for x in v] for k,v in KT.items()}; print(f"  stress at the end of the bore / mean stress of the bored part, own axisymmetric finite elements: round end {max(v[0] for v in KT.values()):.2f}, pointed end {max(v[1] for v in KT.values()):.2f} at most; {KTD} used, for tool marks and shape"); STEPS=900e3; KD=[(1.05,.60),(1.15,.30),(1.30,.10)]; KS=[(.8,.35),(1.,.35),(1.25,.299),(1.75,.001)]; K3=[(a*b_,x*y) for a,x in KD for b_,y in KS]
print(f"  loads: package A's step spectrum (75 / 20 / 5 % of steps on 0 / 10 / 25 deg, rough ground, touchdown 1.05 to 1.30, uneven sharing up to 1.75) x 90/76.5, {STEPS/1e3:.0f} 000 steps a leg (loads.json 675 000); each step also pulls the rod back with the highest swing pressure. Classes from memory of EN 1993-1-9, factor 1.35: TO VERIFY")
sys.path.insert(0,str(HERE.parent/'A_legs_structure')); import spectrum as SP; ann=GA['cases']['level 0.25 m/s']['ann_p']; ROW={k:[] for k in ('hip','knee','yaw')}
for i,sl,az,w,h in SP.stance():
    for d in SP.ROUGH[sl]:
        R_,N,hr,ht=h[:,1],h[:,2]/1e3,h[:,3]/1e3,h[:,4]/1e3; th,kn,_,_=torques(l,R_,H0-d,0,0); s=stance_bar(th,kn,N,hr,R_,H0-d); y=np.abs(ht)*(R_+l['coxa_m'])/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100
        mx=dict(hip=(max(np.nanmax(s['hip']),0),max(-np.nanmin(s['hip']),0)),knee=(max(np.nanmax(s['knee']),0),max(-np.nanmin(s['knee']),0)),yaw=(y.max(),y.max()))
        for k in ROW:
            for f_,wk in K3: ROW[k].append((mx[k][0]*f_*FT,max(mx[k][1]*f_*FT,ann[k]),STEPS*w/3*wk/8*0+w/3*wk,i))
def dam(k,sect,cat,comp=1.,hollow_kt=1.,thr=None,bend=0.):
    """EN 1993-1-9 damage of the worst leg; sect m2; comp share of compression that counts; thr: share of the pull that a preloaded thread feels (push goes through the shoulder); bend: stress in Pa per N of pin friction, x MU x pin radius; the friction moment turns round with every load cycle, so its whole range counts, push and pull"""
    best=0; dc=cat/1.35; dd=.737*dc; dl=.549*dd
    for lg in {r[3] for r in ROW[k]}:
        D_=0
        for pb,pr,w,i in ROW[k]:
            if i!=lg: continue
            psh,pul=pb*1e5*A[k],pr*1e5*AN[k]; rg=((comp*psh+pul)/sect+bend*(psh+pul))/1e6*hollow_kt if thr is None else thr*(pul+.3*psh)/sect/1e6
            D_+=0 if rg<dl else STEPS*w*((rg/dc)**3/2e6 if rg>dd else (rg/dd)**5/5e6)
        best=max(best,D_)
    return best
def bnd(k,y,di=None): n,D,do,d_,st,Lm,rp,dn=CY[k]; d_=d_ if di is None else di; return MU*rp*y/(pi/64*(do**4-d_**4))      # bending stress at radius y per N of cylinder force
print("  pin friction 0.15 bends the rod by friction x pin radius x force. UPPER BOUND, as review C: this moment is taken to turn round fully with every load cycle, and is counted at the eye's full value along the whole rod. Two places are checked: the outside of the rod, and the end of the bore (x 1.25)")
O['fatigue']={}
for k,Dw in (('hip',261),('knee',319),('yaw',285)):
    n,D,do,di,st,Lm,rp,dn=CY[k]; Ah=ar(do,di); As=ar(do); sz=lambda d:(30/(d*1e3))**.25; pk=(Dw*1e5*A[k]+ann[k]*1e5*AN[k])/2/1e6
    lim=.45*RM*.80*.85/1.5; r=dict(plain=dam(k,Ah,125,.6,KTD),body=dam(k,Ah,125,.6,bend=bnd(k,do/2)),bore_end=dam(k,Ah,125,.6,KTD,bend=bnd(k,di/2)),weld_hollow=dam(k,Ah,71,bend=bnd(k,do/2)),weld_solid=dam(k,As,71,bend=bnd(k,do/2,0.)),nose_thread=dam(k,ar(dn-.0037,di+2*SEAT[k]),50*sz(dn),thr=.2),eye_thread=dam(k,ar(do-.025),50*sz(do-.02),thr=.2)); O['fatigue'][k]={a:round(v,3) for a,v in r.items()}|dict(endurance=[round(pk*max((1/Ah+bnd(k,di/2))*KTD,1/Ah+bnd(k,do/2))),round(lim)])
    print(f"  {k}: damage, 1 allowed: outside of the bored rod {r['body']:.2f}, end of the bore (stress x 1.25) {r['bore_end']:.2f} ({r['plain']:.2f} without pin friction), screwed eye on the solid end {r['eye_thread']:.2f}, thread at the hollow piston nose {r['nose_thread']:.2f} (both preloaded, feel 20 % of the pull and of 30 % of the push). A one-sided WELD, class 71, across the bored part {r['weld_hollow']:.2f}, across the solid end {r['weld_solid']:.2f}. Second method: every step at the W1 load, highest amplitude {O['fatigue'][k]['endurance'][0]} MPa against an endurance limit of {lim:.0f} (0.45 x 900 x size 0.8 x drilled or chromed surface 0.85 / 1.5)")
print("  so: NO WELD on a rod that has been bored. The bore must end before the eye joint, which stays solid")
NC=3000*65*60; fm=73.4; print(f"  arm, 3 000 h of cutting, {NC/1e6:.1f} million drum turns, 50 % swing at 1, 2 and 3 x drum speed with package H's amplification, phases by chance (300 draws), plus 40 x M1 and 5 x 1.3 M2 an hour")
def rain(x):
    x=np.roll(x,-int(x.argmax())); x=np.r_[x,x[0]]; x=np.r_[x[0],x[1:-1][(x[1:-1]-x[:-2])*(x[2:]-x[1:-1])<0],x[-1]]; st=[];o=[]
    for v in x:
        st.append(v)
        while len(st)>3 and abs(st[-2]-st[-3])<=abs(st[-3]-st[-4]) and abs(st[-2]-st[-3])<=abs(st[-1]-st[-2]): o.append(abs(st[-2]-st[-3])); del st[-3:-1]
    return o+[abs(np.ptp(st))]
dc=125/1.35; dd=.737*dc; dl=.549*dd; one=lambda r:0. if r<dl else (r/dc)**3/2e6 if r>dd else (r/dd)**5/5e6; tt=np.arange(120)/120*2*pi
def armfat(k,d0,d1,di,fric=1.):
    """damage outside and at the end of the bore, largest range, thread stress; di: rod bore, 0 = solid"""
    n,D,do,_,*_r,dn=CY[k]; ratio=(d1-d0)/(141.4-91.7); o=[]
    for c0 in ([1/ar(do,di)+fric*bnd(k,do/2,di)] if not di else [1/ar(do,di)+fric*bnd(k,do/2,di),KTD*(1/ar(do,di)+fric*bnd(k,di/2,di))]):
        rg=np.random.default_rng(1); am=[.5*fm*x*y*ratio*1e3*c0/1e6 for x,y in zip((.85,.40,.34),AMP['nominal'][k][:3])]; ds=[]; mx=0
        for _ in range(300): h=sum(a_*np.cos((i+1)*tt+p_) for i,(a_,p_) in enumerate(zip(am,rg.uniform(0,2*pi,3)))); q=rain(h); mx=max(mx,max(q)); ds.append(sum(map(one,q)))
        c_=ratio*1e3*c0/1e6; o.append((NC*np.mean(ds)+3000*(40*one(2**.5*91.7*c_)+5*one(1.3*141.4*c_)),mx,mx/c0))
    w=max(o); dsn=di+2*SEAT.get(k,0.) if di else 0.; return ratio,float(w[0]),w[1],.2*w[2]/ar(dn-.0037,dsn)
O['bore_choice']={}
for k,(d0,d1) in dict(lift=(603,800),stick=(533,759),tilt=(509,739)).items():
    n,D,do,di,*_,dn=CY[k]; ratio,dm,mx,th_=armfat(k,d0,d1,di); d_nf=armfat(k,d0,d1,di,0.)[1]; cl=50*(30/(dn*1e3))**.25/1.35*.737; O['fatigue'][k]=dict(damage=round(dm,2),without_friction=round(d_nf,2),largest_range=round(mx),thread=[round(th_,1),round(cl,1)])
    alt={f'{b_*1e3:.0f}':round(armfat(k,d0,d1,b_)[1],2) for b_ in ((0.,.07) if k!='stick' else (0.,.10,.11,.115,.125))}; O['bore_choice'][k]=alt; print(f"    {k}: {ratio:.1f} kN in the cylinder per kN at the drum; rod {'solid' if not di else f'bored {di*1e3:.0f} mm'}: damage {dm:.2f} of 1 ({d_nf:.2f} without pin friction), largest range {mx:.0f} MPa; nose thread {th_:.0f} MPa, endless life below {cl:.0f} -> {'PASS' if dm<1 and th_<cl else 'FAILS'}. Damage by rod bore, mm: {alt}")
print('  at 4 x drum speed package H finds a resonance in the arm; that spectrum must be measured first, for the rods as for the plates')
# ------------------------------------------------------------------ 2
P_('2. CARBON-WOUND BARRELS: OPTION ONLY, NOT IN ANY MASS'); wb={}
for k,(n,D,do,di,st,Lm,rp,dn) in list(CY.items())[:3]:
    t=.1*D; ts=t/2; Ec=130e9; hs=37.5e6*D/2/t/1e6; hw=37.5e6*D/2/(ts+ts*Ec/E)/1e6; hc=hw*Ec/E; mb=RHO*ar(1.2*D,D)*(st+.12); mw=(RHO*ar(1.1*D,D)+1550*ar(1.2*D,1.1*D))*(st+.12)*1.05; wb[k]=round(mb-mw,1); print(f"  {k}: wall {ts*1e3:.1f} mm steel + {ts*1e3:.1f} mm carbon: hoop {hw:.0f} MPa in the steel ({hs:.0f} now), {hc:.0f} in the carbon at 375 bar; axial pull on the thin steel {37.5e6*ar(D,do)/ar(1.1*D,D)/1e6:.0f} MPa; barrel {mb:.0f} -> {mw:.0f} kg")
O['wound_kg']=round(sum(CY[k][0]*v for k,v in wb.items())); O['wound_net_kg']=O['wound_kg']-120; print(f"  my estimate {O['wound_kg']} kg, less 120 kg of rock guards = {O['wound_net_kg']} kg; package I 633 to 1 386. The steel sees MORE hoop stress than now and the short build leaves little length for the change from winding to steel head: a maker must prove it")
print('  a maker must confirm in writing: 350 bar working, 375 peaks, 525 proof, burst figure; 900 000 pressure cycles at 0 to 300 bar; closed dead length 0.55 / 0.654 / 0.47 m; a stone hit of a stated energy, and how damage is found; oil at 70 C and storage at -20 C; ports and holding-valve block on a steel head, never on the winding; end-stop pull 565 / 672 / 398 kN; water and stone dust under the winding; repair, inspection interval, life')
# ------------------------------------------------------------------ 3
P_('3. TANKS AND 100 l LESS OIL'); nu60=22e-6; lev=GA['cases']['level 0.25 m/s']; Qr=lev['q_swing_mean']*1.05+lev['q_stance_mean']+lev['q_preload']+252; Lt,Bt=1.20,.80; Ap=Lt*Bt; swing=8*.45*((2*A['hip']+A['knee']+2*A['yaw'])-(2*AN['hip']+AN['knee']+2*AN['yaw']))*1e3*.55; armv=(2*ar(.14)*1.04+ar(.18)*1.15+ar(.14)*.40)*1e3
print(f"  all oil through the tank, prefill pump included: {Qr:.0f} l/min. Floor area kept at {Lt} x {Bt} m: a bubble leaves if it climbs faster than flow / floor area, so the LEVEL may drop but not the area")
T={}
for q in (480.,380.):
    vb=Qr/6e4/Ap; db=math.sqrt(18*nu60*vb/9.81)*1e3; low=q-swing-armv-22-.7e-3*50*1036; dep=low/Ap/1e3; Dm=.16; Qp=466/6e4; need=Dm+2.3*Qp/(ar(Dm)*math.sqrt(9.81*Dm))*Dm; top=q+8*.40*((2*A['hip']+A['knee']+2*A['yaw'])-(2*AN['hip']+AN['knee']+2*AN['yaw']))*1e3*.55+.7e-3*30*1036; T[q]=dict(stay_s=round(q/Qr*60),bubble_mm=round(db,2),lowest_l=round(low),depth_m=round(dep,2),needed_m=round(need,2),full_l=round(top),gross_l=round(top*1.08)); print(f"  {q:.0f} l: oil stays {q/Qr*60:.0f} s; bubbles over {db:.2f} mm leave at 60 C; lowest {low:.0f} l (legs up {swing:.0f}, arms {armv:.0f}, burst hose 22, cold oil 36) = {dep:.2f} m over the floor, a {Dm*1e3:.0f} mm suction bell needs {need:.2f} m against a vortex; fullest {top:.0f} l, tank {top*1.08:.0f} l")
sump=.20; O['tank']=T; a_=T[380.]; print(f"  380 l therefore needs two suction wells {sump*1e3:.0f} mm deep under the floor ({2*ar(.30)*sump*1e3:.0f} l more steel box, no more oil in the balance): {a_['depth_m']+sump:.2f} m against {a_['needed_m']:.2f} -> {'PASS' if a_['depth_m']+sump>=a_['needed_m'] else 'FAILS'} by calculation. Without wells it FAILS; so does the present 480 l tank ({T[480.]['depth_m']:.2f} m), which needs wells too")
print("  bubbles smaller than that stay in both tanks. HVLP 46 may take up to about 10 to 13 minutes to give off fine air in the DIN test [A, from memory], so neither tank gives it the time: the air must be kept out (return below the level, diffusers, no leaking suction). 100 l less makes the stay 21 % shorter. A FULL-SIZE TANK TEST decides: at most 0.5 % [A] of free air at the pump inlet at 60 C; TO VERIFY. If it fails, 87 kg of oil come back; the tank is built tall enough for 480 l")
def panel(mat,t,b=.22,h=.62):
    """panel between ribs b apart, clamped at the ribs; first frequency wet and dry, Hz; stress under shock and range under vibration"""
    Em,rh=dict(steel=(200e9,7900.),alu=(70e9,2660.))[mat]; D_=Em*t**3/12/.91; dry=rh*t; wet=dry+870*.32*b; fr=[22.4/2/pi/b**2*math.sqrt(D_/m) for m in (dry,wet)]; ps=870*9.81*4*h+5e3; pv=870*9.81*.3*2*h; return fr[1],fr[0],ps*b*b/2/t**2/1e6,pv*b*b/2/t**2/1e6
S_o=2*(Lt*Bt+(Lt+Bt)*T[480.]['gross_l']/1e3/Ap)+1.5*Bt*.5+.4; S_f=2*(.9*.75+(.9+.75)*.75)+.5
OP={}
for nm,mat,t,rh,cut,fy,extra in (('stainless 2.5 mm, ribs every 220 mm','steel',.0025,7900.,71/1.35*.405,230.,0.),('steel 4 mm','steel',.004,7850.,71/1.35*.405,235.,0.),('aluminium 6 mm, ribs every 220 mm','alu',.006,2660.,28/1.35*.38,85.,1.)):
    f1,f0,ss,sv=panel(mat,t); sh=(S_o*.6+S_f*.6)*(1.0e-3*7900+25e-3*128+.8)*extra; mo,mf_=[S*t*rh*1.12 for S in (S_o,S_f)]; OP[nm]=dict(oil=round(mo),fuel=round(mf_),shield=round(sh),total=round(mo+mf_+sh),wet_Hz=round(f1),shock_MPa=round(ss),yield_MPa=fy,vib_MPa=round(sv,1),vib_limit=round(cut,1)); print(f"  {nm}: oil tank {S_o:.1f} m2 {mo:.0f} kg, fuel tank {S_f:.1f} m2 {mf_:.0f} kg, fire shield {sh:.0f}: {mo+mf_+sh:.0f} kg; first panel mode {f1:.0f} Hz full, {f0:.0f} empty (engine turns at 29 Hz, fires at 88); 4 g shock {ss:.0f} of {fy:.0f} MPa; 0.3 g vibration {sv:.1f} MPa range of {cut:.1f} for endless life")
q=85e3; print('  FIRE, bare wall above the oil level in burning oil, 85 kW/m2 taken up [A]:'); O['fire']={}
for nm,mc,T1,mel in (('aluminium 6 mm',6e-3*2660*950,250.,6e-3*2660*(950*570+390e3)),('stainless 2.5 mm',2.5e-3*7900*550,700.,None)): x=mc*(T1-65)/q; O['fire'][nm]=[round(x),None if mel is None else round(mel/q)]; print(f"    {nm}: half its strength is gone after {x:.0f} s"+(f", a hole after about {mel/q:.0f} s" if mel else '; it does not melt in such a fire'))
qs=.17*(800-150)/.025; x=6e-3*2660*950*185/qs; O['fire']['aluminium behind shield']=round(x); print(f"    aluminium behind 25 mm of blanket and 1 mm of steel: {qs/1e3:.1f} kW/m2, {x/60:.0f} minutes. The crew needs 30 to 36 s to get out (package D), 380 l of oil and 470 l of fuel stand behind the cab, so bare aluminium is not acceptable")
al,ss=OP['aluminium 6 mm, ribs every 220 mm'],OP['stainless 2.5 mm, ribs every 220 mm']; print(f"  also: 5083 has over 3 % magnesium and can crack from long use above about 65 C; the tank runs at 60 to 65. It would have to be 5454. TO VERIFY")
print(f"  DECISION: stainless 2.5 mm with pressed ribs. {ss['total']} kg against {al['total']} for aluminium with the shield it needs: the same weight, no fire penalty")
old=330.+124.; fit=dict(oil=160.,fuel=34.); newt=ss['oil']+fit['oil']+8.; newf=ss['fuel']+fit['fuel']; O['tanks_kg']=dict(oil=round(newt),fuel=round(newf),old=[330,124],oil_l=380); print(f"  filters, valves, brackets [A] stay: 160 and 34 kg, wells 8. Oil tank 330 -> {newt:.0f} kg, fuel and DEF tank 124 -> {newf:.0f} kg, oil 87 kg less: {old-newt-newf+87:.0f} kg saved (package I 150 to 300)"); O['tank_saves']=round(old-newt-newf+87)
# ------------------------------------------------------------------ 4
P_('4b. TWO REQUESTS OF PACKAGE H'); O['H']={}
def eyefat(k,rp,W,w,sh=1.):
    """rod eye, outside W, width w, m: net section stress x 3.0 at the hole edge (round lug with a close pin, from memory of Peterson [A]); damage over the arm spectrum of armfat, whole push and pull range counted, plain machined steel class 160, slope 5 to 1e7 and 9 beyond (IIW, from memory [A]), factor 1.35; sh: share of the load that pulls"""
    d0,d1=dict(lift=(603,800),tilt=(509,739))[k]; ratio=(d1-d0)/(141.4-91.7); c0=3.*sh/((W-2*rp)*w)/1e3; dk=160/1.35*(2e6/1e7)**.2; rg=np.random.default_rng(1); am=[.5*fm*x*y*ratio*c0 for x,y in zip((.85,.40,.34),AMP['nominal'][k][:3])]; dm=lambda r:(r/dk)**(5 if r>dk else 9)/1e7; ds=[]; mx=0
    for _ in range(300): q=rain(sum(a_*np.cos((i+1)*tt+p_) for i,(a_,p_) in enumerate(zip(am,rg.uniform(0,2*pi,3))))); mx=max(mx,max(q)); ds.append(sum(map(dm,q)))
    c_=ratio*c0; return NC*np.mean(ds)+3000*(40*dm(2**.5*91.7*c_)+5*dm(1.3*141.4*c_)),mx
for k,rp,w,W,sh,tx in (('tilt',.070,.140,.26,1.,'rod eye with the bore of 140, as before'),('tilt',.075,.140,.26,1.,"rod eye with the bore of 150 in package H's 260 eye"),('tilt',.075,.140,.28,1.,'CHOSEN: rod eye with the bore of 150'),('lift',.070,.110,.26,221/606,'rod eye, bore 140, unchanged (it mostly pushes; pull at M1 221 kN against 606 push)')):
    pul=dict(lift=1530e3,tilt=1290e3)[k]; net=pul/((W-2*rp)*w)/1e6; dm_,mx=eyefat(k,rp,W,w,sh); ok=3*net<467 and dm_<1; O['H'][f'{k} {2e3*rp:.0f} in {W*1e3:.0f}']=dict(net_MPa=round(net),edge_MPa=round(3*net),bearing_MPa=round(pul/(2*rp*w)/1e6),damage=round(float(dm_),2),range_MPa=round(mx))
    print(f"  {k} {tx}, outside {W*1e3:.0f}, width {w*1e3:.0f} mm: at {pul/1e3:.0f} kN pull {net:.0f} MPa in the net section, {3*net:.0f} at the hole edge of 467 allowed, {pul/(2*rp*w)/1e6:.0f} bearing; 3 000 h of cutting: largest range {mx:.0f} MPa at the edge, damage {dm_:.2f} of 1 -> {'PASS' if ok else 'FAILS'}")
n,D,do,di,st,Lm,rp,dn=CY['lift']; room=Lm-2*st-GAP['lift']; fl,pi_,hd=.170,.100,.120; Fg=MU*rp*1271e3/((pi_+hd)/2); O['H']['lift_room_mm']=round((room-fl-pi_-hd)*1e3); print(f"  lift: closed length {Lm-st:.3f} m less stroke {st:.2f} = {(Lm-2*st)*1e3:.0f} mm; less {GAP['lift']*1e3:.0f} from the barrel end to the rod pin leaves {room*1e3:.0f} mm for base ({fl*1e3:.0f}: eye 130 and floor 40), piston ({pi_*1e3:.0f}) and head with seals ({hd*1e3:.0f}) [A]: {(room-fl-pi_-hd)*1e3:.0f} mm to spare, stroke kept. Bare rod between eye and barrel end {GAP['lift']*1e3-130:.0f} mm. Buckling factor {R1['lift']['buckling'][1]} (3.5 needed). Fully out, pin friction puts {Fg/1e3:.0f} kN on each guide, {Fg/(.14*.05)/1e6:.0f} MPa on 50 mm of ring. No room for a stop tube or longer cushions: the maker must confirm")
P_('4. NEW ARM CYLINDERS (PACKAGE H)'); sp=importlib.util.spec_from_file_location('hdesign',HERE.parent/'H_arm_structure/design.py'); H=importlib.util.module_from_spec(sp); sys.modules['hdesign']=H; sp.loader.exec_module(H); JN=('lift','stick','tilt'); Ab=np.array([H.CYL[k]['n']*H.AB(k) for k in JN]); Ar=np.array([H.CYL[k]['n']*H.AR(k) for k in JN]); FD=json.load(open(HERE/'feed.json')); OB=np.array([2*ar(.2),2*ar(.18),ar(.22)]); OR=np.array([2*ar(.2,.14),2*ar(.18,.125),ar(.22,.14)])
print('  oil area, cm2, lift / stick / tilt: bore',(Ab*1e4).round(),'(old',(OB*1e4).round(),'), rod side',(Ar*1e4).round(),'(old',(OR*1e4).round(),')')
sys.path.insert(0,str(HERE.parent/'C_mining_tool')); import arm as AR, feed_caps as FC; C=[]; PO=[]
def pose(r,z,b_):
    """cylinder lengths of the new arm, or None: inside the strokes, 0.10 m clear of frame, legs and cab (package C's boxes), tilt lug behind the cut face"""
    q=H.ik(r,z,math.radians(b_))
    if q is None: return None
    G_=H.geo(q); Ls=[H.length(G_,k) for k in JN]
    if not H.LIM['joint_deg']['tool_to_stick'][0]<=math.degrees(q[2]-q[1])<=H.LIM['joint_deg']['tool_to_stick'][1]: return None   # outside, the tilt cylinder is past its dead point (package C, CR-C24)
    if any(not H.LIM[k]['pin_min']-.001<=x<=H.LIM[k]['pin_max']+.001 for k,x in zip(JN,Ls)): return None
    c_=AR.clearance(q,0.); return None if min(c_['frame'],c_['legs'],c_['cab'])<.10 or c_['ground']<-.03 or G_['tilt'][1][0]+.08>r+H.RD-.05 else (G_,Ls)
for r in (4.4,4.6,4.75,4.9,5.05,5.2,5.3):
    for z in np.r_[.425,.6:6.01:.3]:
        for b_ in np.arange(-88,30,4.):
            if (x:=pose(r,z,b_)): G_=x[0]; C.append(np.stack([np.array([-(G_['D']-G_[J])[1],(G_['D']-G_[J])[0]])/H.lever(G_,k,J)[0] for k,J in H.ORDER])); PO.append((r,z,b_))
J=np.stack(C)*1e3/6e4; km=np.array([np.hypot(*J[:,i].T).max()/Ab[i] for i in range(3)]); RT=Ar/Ab; VM=25.; q_=VM/km*RT; TR=np.full(3,.20); TB=np.where(VM/km>16,.5,.32); qb,qr=VM/km-TB,q_-TR; O['caps']=dict(bore=qb.round(1).tolist(),rod=qr.round(1).tolist(),old_bore=FD['caps']['bore'],old_rod=FD['caps']['rod'])
print(f"  {len(C)} poses. Drum speed per l/min of bore oil {km.round(2)} mm/s. Line caps for 25 mm/s with one jammed spool: bore {qb.round(1)} l/min, rod {qr.round(1)} (filed for the old arm: {FD['caps']['bore']}, {FD['caps']['rod']}); new caps: the lower of the two")
def jam(cb,cr,Q=None):
    o=[]
    for n in (1,2,3):
        w=0.
        for S in itertools.combinations(range(3),n):
            for sg in itertools.product((1,-1),repeat=n):
                for od in itertools.permutations(range(n)):
                    left=Q or 1e9; v=0.
                    for i in od: x=min((cb if sg[i]>0 else cr)[S[i]],left); left-=x; v=v+sg[i]*J[:,S[i]]*x/(Ab if sg[i]>0 else Ar)[S[i]]
                    w=max(w,float(np.hypot(*v.T).max()))
        o.append(round(w,1))
    return o
fb,fr_=np.array(FD['caps']['bore']),np.array(FD['caps']['rod']); ob,or_=fb+[.32,.5,.32],fr_+.2; nb,nr=np.minimum(fb,np.floor(qb*10)/10),np.minimum(fr_,np.floor(qr*10)/10); O['caps'].update(chosen_bore=nb.round(1).tolist(),chosen_rod=nr.round(1).tolist()); nB,nR=nb+[.32,.5,.32],nr+.2; O['jam']={'old arm, shared cap 12':FC.jam(ob,or_,12.32),'new arm, shared cap 12':jam(nB,nR,12.32),'new arm, first cap stuck open, second holds 13.4':jam(nB,nR,13.4),'the same with a fixed Danfoss FR5-10, 14 l/min +10 %':jam(nB,nR,15.4),'old arm, shared cap stuck open':FC.jam(ob,or_),'new arm, both shared caps stuck open':jam(nB,nR)}
with contextlib.redirect_stdout(io.StringIO()): AR.RELIEF_BAR=(130,58,130,122,99,75); import limiter as LM
pk={}
for k,v in O['jam'].items(): pk[k]=max(float(LM.R(LM.run(v[2]/1e3,gap=g_,delay=.06,trip=96e3,fixed=True,ucs=u_)[2]).max()) for g_ in (None,.01,.03) for u_ in (100.,300.))
sc=187/pk['old arm, shared cap 12']; O['jam_kN']={k:round(v*sc) for k,v in pk.items()}
for k,v in O['jam'].items(): print(f"    {k}: one, two, three jammed spools move the drum at most {v} mm/s; force trip only, pins low: {O['jam_kN'][k]} kN of 200 -> {'PASS' if O['jam_kN'][k]<200 else 'FAILS'} (package C's 187 kN scaled by my runs of its model)")
print('  shared caps: the first, 12 l/min +/-0.32 (Rexroth 2FRM 6), always sets the flow; the second, behind the filter, bench-set to stay inside 12.5 to 13.4 l/min from 14 to 190 bar (Danfoss 2CFRC60, code 4), only works if the first is stuck. A fixed Danfoss FR5-10 of 14 l/min +/-10 % is too loose: 15.4 fails. Second cap stuck open: nothing changes, 12.32 l/min')
ZG=np.r_[6.0:.42:-.125]; ZG=np.r_[ZG[ZG>.43],.425]; BG=np.arange(-88,30,1.); O['descent_mm_s']={}
print(f"  chosen line caps: bore {nb.round(1)}, rod {nr.round(1)} l/min")
def down(L,ab,arr,Q,v,fb,fr_):
    t=np.where(np.isnan(L[0][:,0]),np.inf,0.)
    for n in range(1,len(ZG)): d=L[n][:,None]-L[n-1][None]; D=np.maximum(np.where(d>0,d*ab/(fb-.3),-d*arr/(fr_-.2)).max(2),np.where(d>0,d*ab,-d*arr).sum(2)/Q)*6e4; D=np.where(np.isnan(D),np.inf,np.maximum(D,(ZG[n-1]-ZG[n])/v)); t=(D+t[None]).min(1)
    return (ZG[0]-ZG[-1])/float(t.min())*1e3
nan=[np.nan]*3; fo=lambda r,z,b_:nan if (x:=FC.feas(r,z,b_,0.)) is None else x; fn=lambda r,z,b_:nan if (x:=pose(r,z,b_)) is None else x[1]
for nm,fx,ab,arr,cp_ in (('old arm',fo,FC.Ab,FC.Ar,(fb,fr_)),('new arm',fn,Ab,Ar,(nb,nr))):
    TT=[np.array([[fx(r,z,b_) for b_ in BG] for z in ZG],float) for r in (4.6,4.9)]
    for Q in (11.68,): O['descent_mm_s'][f'{nm}, shared cap {Q+.32:.0f}']=round(float(np.mean([down(t,ab,arr,Q,.013,*cp_) for t in TT])),2)
print(f"  mean speed down the face when 13 mm/s is wanted, caps at the low end, pitch free to follow: {O['descent_mm_s']} mm/s. The shared cap is 12 l/min again (D-46)")
vol=sum(Ab[i]*H.LIM[k]['stroke'] for i,k in enumerate(JN))*1e3; volo=(OB*[1.056,1.117,.518]).sum()*1e3; O['arm_oil_l']=[round(volo),round(vol)]; print(f"  oil to fill all three bores: {volo:.0f} -> {vol:.0f} l. In 20 s the stick takes {Ab[1]*1.15*6e4/20:.0f} l/min, the tilt {Ab[2]*.40*6e4/20:.0f}, the lift pair {Ab[0]*1.04*6e4/20:.0f}: each inside one 200 l/min spool")
RB,RP=(130,58,130),(122,99,75); print('  force at the present relief settings, kN, new against old: push',{k:f'{RB[i]*100*Ab[i]:.0f} ({RB[i]*100*OB[i]:.0f})' for i,k in enumerate(JN)},'pull',{k:f'{RP[i]*100*Ar[i]:.0f} ({RP[i]*100*OR[i]:.0f})' for i,k in enumerate(JN)},': the tilt pulls',f"{Ar[2]/OR[2]-1:.0%} harder at the same 75 bar; package H finds 255 kN of static push")
lk={'lift push':1271e3/ar(.2)/1e5,'stick pull':1299e3/Ar[1]/1e5,'tilt pull':1290e3/Ar[2]/1e5}; print('  LOCKED at 260 kN:',{k:round(v) for k,v in lk.items()},'bar here; package H finds up to 541. The port reliefs RV9 sit between spool and holding valve, so they do NOT protect a locked cylinder. Request to package C: arm holding valves with their own relief on the cylinder side, 380 bar (M2 needs 275), and cylinders proof-tested at 525 bar. Rods pass at 541 bar and more (above); barrel hoop',round(54.1*(1.44+1)/.44),'MPa at 541 bar: tube of 480 MPa yield or better [A], factor 1.6')
O['arm_kg']={}; hm=json.load(open(HERE.parent/'H_arm_structure/masses.json')); o_=dict(lift=2*R1['lift']['saves'],stick=R1['stick']['saves'],tilt=R1['tilt']['saves']); SOL=dict(lift=374.,stick=700.,tilt=293.+RHO*.140*(ar(.280,.260)-ar(.150,.140))); O['arm_kg']=dict(lift=round(SOL['lift']-R1['lift']['saves']),stick=round(SOL['stick']-R1['stick']['saves']),tilt=round(SOL['tilt']-R1['tilt']['saves']),slew=round(150-R1['slew']['saves'])); print(f"  masses, kg each: lift {hm['lift']['kg']} -> {O['arm_kg']['lift']}, stick {hm['stickcyl']['kg']} -> {O['arm_kg']['stick']}, tilt {hm['tiltcyl']['kg']} -> {O['arm_kg']['tilt']}, slew 150 -> {O['arm_kg']['slew']}")
# ------------------------------------------------------------------ 5
P_('5. ARM FEED SUPPLY, TOLERANCE'); need=1.05*130+14+14+14+10+5; TOL=.04; O['feed_supply']={}
for s in (194.,201.7): O['feed_supply'][f'{s:g}']=[round(s*(1-TOL),1),round(s*(1+TOL),1)]; print(f"  {s:g} bar +/-4 %: {s*(1-TOL):.1f} to {s*(1+TOL):.1f}; needed {need:.1f}, plates and filter element allow 210 -> {'PASS' if s*(1-TOL)>=need and s*(1+TOL)<=210 else 'FAILS'}")
print(f"  setting changed from 194 to 201.7 bar for the second cap (window {need/.96:.1f} to {210/1.04:.1f}); it may drift {(1-need/201.7)*100:.1f} % down or {(210/201.7-1)*100:.1f} % up. 14 bar for the second cap: Danfoss prints no figure, and its sheet FAR1-16 shows 18 to 20 at much higher flow. If the cap needs more, only the feed gets slower. +/-4 % covers setting, sag with flow, temperature [A]: maker's curve TO VERIFY. A reducer stuck open would put 320 bar on 210 bar parts: the supply pressure sensor must shut SV1 and SV3 at 212 bar (was 205, now inside the normal band; a stuck reducer jumps to 320 at once, so nothing is lost)")
json.dump(O,open(HERE/'weight.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
