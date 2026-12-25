"""Package B, part 6: every chamber of the leg in every state (outlet, inlet, relief), hip rod 2, the landing test and what pressure says about foot load, cylinder stroke in the poses package E releases, sink and slide when the gait computer opens every spool, limiters stuck open or shut.
Reads poses_E.json. Writes leg.json. About 10 s."""
import json,math,time,numpy as np; from legflow import *
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); LD=loads90(); PO={k:np.array(v) for k,v in json.load(open(HERE/'poses_E.json'))['poses'].items()}; ALL=np.concatenate(list(PO.values()))
OR=dict(hip_pair=100.,knee_bore=250.,knee_rod=100.); AY6=A['yaw']*6e4; LIM=dict(slope=dict(hip=HP,knee_in=KB,knee_out=KB,knee_rod=KR,yaw=YS*AY6),level=dict(hip=HP,knee_in=KB,knee_out=KBL,knee_rod=KR,yaw=YL*AY6)); TOL=.05; O['LIM']=LIM      # LANDS: press-down on slopes, over 10 deg. OR: the old fixed restrictors, l/min at 320 bar, for comparison. LIM: flow limiters of calc_gait.py (CR-E23), l/min
P_('1. HIP ROD 2 (review C, C1)')
def stance(sh,up,n=201):
    x=np.linspace(sh+.5,sh-.5,n); r=np.hypot(x,Y0)-l['coxa_m']; z=H0-up*(x-sh)*math.tan(math.radians(5)); th,kn,_,_=torques(l,r,z,0,0); return clen('hip',th),clen('knee',kn)
for nm,sh,u in (('level',SHIFT,0),('25 deg up',SHIFT-UPS,1),('25 deg up, other end',SHIFT-UPS,-1)):
    h_,_=stance(sh,u); big=max(float((h_[i:]-h_[i]).max()) for i in range(len(h_))); O[f'rod2_{nm}']=round(big*1e3,1); print(f"  {nm}: hip lengthens up to {big*1e3:.1f} mm during one stance = {big*AN['hip']*1e3:.2f} l out of rod 2")
print(f"  old circuit: no way out, two bores at 206 bar could force it to {206*2*A['hip']/AN['hip']:.0f} bar. New circuit: no valve at all between rod 2 and its corner of the prefill rail, 12-15 bar in every state; the relief RV6 of the corner is always open to it")
back=13.5*AN['hip']/(2*A['hip']); O['rod2_bar']=round(back,1); W4=LD['joints']['pressure_bar_W4']['hip']; W1=LD['joints']['pressure_bar_W1']['hip']; print(f"  price: rod 2 at 13.5 bar pushes back, so both hip bores carry {back:.1f} bar more: W1 {W1:.0f} -> {W1+back:.0f}, W4 {W4:.0f} -> {W4+back:.0f} bar (relief 332 or more, {(332/(W4+back)-1)*100:.0f} % above). Metering stays with rod 1 and the bores: both hip rods are tied to one femur")
P_('2. EVERY CHAMBER, EVERY STATE'); ST_=['stance, moving','swing','landing, loading','landing, hold','square stop, locked','power off','recovery (service pack)']
CH={'hip bore 1':'b','hip bore 2':'b','hip rod 1':'r1','hip rod 2':'r2','knee bore':'b','knee rod':'r','yaw bore 1':'b','yaw bore 2':'b','yaw rod 1':'y','yaw rod 2':'y'}
# valve states: S spool open, A and B holding stages piloted open, W prefill valves piloted open and second stage B valves of the rods open, R prefill rail charged, L landing enable LE on
VS=dict(zip(ST_,(dict(S=1,A=1,B=1,W=0,R=1),dict(S=1,A=1,B=1,W=1,R=1,L=1),dict(S=1,A=1,B=1,W=0,R=1,L=1),dict(S=0,A=0,B=0,W=0,R=1),dict(S=0,A=0,B=0,W=0,R=1),dict(S=0,A=0,B=0,W=0,R=1),dict(S=1,A=1,B=1,W=1,R=1))))
def paths(kind,v,ch):
    if kind=='r2': return ['rail, always open'],['rail, always open'],'RV6'
    out=[]; inn=[]
    if v['S'] and v['B'] and (v['A'] or kind=='r1'): out.append('spool' if kind in ('r1','y') else 'spool through its limiter')
    if kind=='r' and v.get('L') and v['S'] and v['A']: out.append('second limiter, 30 l/min, opened by LE')
    if v['W']: out+=['prefill valve'] if kind=='b' else ['spool through 2nd stage B valves'] if kind=='r' and v['S'] and v['A'] else []
    if v['S']: inn.append('spool, holding checks open freely inward')
    if v['R']: inn.append('prefill valve opens by itself' if kind=='b' else 'CV from the rail, checks open freely inward')
    return out,inn,'RV8' if kind=='y' else 'RV5'
bad=[]; O['table']={}
for ch,k in CH.items():
    for s_,v in VS.items():
        o,i,rv=paths(k,v,ch); O['table'].setdefault(ch,{})[s_]=[o,i,rv]; locked=s_ in ST_[3:6]
        if not i or not rv or (not o and not locked): bad.append((ch,s_))
        if locked and not o: O['table'][ch][s_][0]=['held on purpose; '+rv]
print(f"  {len(CH)} chambers x {len(ST_)} states = {len(CH)*len(ST_)}: {len(bad)} without an outlet, inlet or relief {bad}. A held chamber has its relief as only outlet, on purpose")
for ch in ('hip bore 1','hip rod 1','hip rod 2','knee rod','yaw rod 1'): print(f"  {ch}:"); [print(f"     {s_}: out {', '.join(x[0])} | in {', '.join(x[1])} | relief {x[2]}") for s_,x in O['table'][ch].items()]
vm=json.load(open(HERE/'gait.json'))['vpk']; dT=30; print(f"  oil that warms {dT} K in a shut chamber grows {.0007*dT*100:.1f} %: {.0007*dT*(2*A['hip']*.3)*1e3:.2f} l from both hip bores, through RV5; oil shut in between the two holding stages or between spool and stage B passes the next check into the cylinder")
print('  filling: a cylinder that shortens gets its rod oil from its own bore, which gives more (area ratio '+', '.join(f"{k} {AN[k]/A[k]:.2f}" for k in A)+'), through the tank gallery of its bank; check RC1, 3 bar in the return main, keeps that gallery full. A bore that opens against its load fills from the prefill rail. P1 fills only chambers that push')
P_('2b. LANDING TEST: ROD SIDES OPEN WHILE THE FOOT IS LOADED (review C, recheck 1)'); rr_,An,A2=1.6,AN['hip'],2*A['hip']; th_,kn_=[np.asarray(x_) for x_ in torques(l,np.array([rr_]),np.array([H0]),0,0)[:2]]; fz=lambda N,h=0.:[float(x_[0]) for x_ in (lambda q_:(q_['hip'],q_['knee']))(stance_bar(th_,kn_,N,h,rr_,H0))]; h0_,k0_=fz(100.); lv=abs(rr_/float(darm('hip',th_)[0])); O['land']={}; N_=110.
print(f"  the finding is right: with stage B shut, hip rod 1 has no way out while the bores are pumped. Reach {rr_} m, foot load {N_:.0f} kN needs {N_*h0_/100:.0f} bar in the bores before rod back pressure")
for g_ in (0.,.010,.020,.050):
    dx=(N_*1e3/14.8e6+g_)/lv; pr=min(341.,1.2e9*An*dx/(An*.21+.0006)/1e5); O['land'][f'{g_*1e3:.0f}']=[round(pr),round(N_*h0_/100+(pr+13.5)*An/A2),round(N_*h0_/100+(6.5+13.5)*An/A2)]; print(f"    ground gives {g_*1e3:.0f} mm: rod 1 shut would hold {pr:.0f} bar and the bores would need {N_*h0_/100+(pr+13.5)*An/A2:.0f}; with rod 1 open to tank it stays at 5-8 bar and the bores need {N_*h0_/100+(6.5+13.5)*An/A2:.0f}")
print('  NEW ORDER: 1. WE pilots off, prefill valves seat. 2. SE1 and SE2 on; every rod spool of the leg (hip rod 1, knee rod, yaw rods) open to tank; V1 and the landing bypass V3 on; bores pumped to 1.1 x the coming load. 3. Spools centred, SE1, SE2, V3 off together: every loaded port is now shut twice. 4. 0.05 s hold: no pressure or foot movement beyond the limit. 5. SE1 and SE2 on for stance; one of them later than the other on alternate landings (the vent test)')
print(f"  LOAD FROM PRESSURE, for package E. Net hip pressure p_net = p_bore - {An/A2:.3f} x (p_rod1 + p_corner): both rods push back, rod 1 by its own sensor, rod 2 by the corner of the prefill rail"); O['pnet_k']=round(An/A2,3)
print('  then T_hip = 2 A p_net dL/dtheta and T_knee = (A p_bore - A_rod p_rod) dL/dkn, each less the torque of the leg weight in that pose; both together give the load N and the outward push H from the joint angles (legmodel.torques). One pressure alone cannot')
a1,b1=fz(101.); a2,b2=fz(100.,1.); M_=np.array([[a1-h0_,a2-h0_],[b1-k0_,b2-k0_]]); Mi=np.linalg.inv(M_); O['p_per_kN']=M_.round(3).tolist(); O['p_inv']=Mi.round(3).tolist(); print(f"    at reach {rr_} m, level: hip {M_[0,0]:.3f} bar per kN of N and {M_[0,1]:+.3f} per kN of H; knee {M_[1,0]:.3f} and {M_[1,1]:+.3f}. So N = {Mi[0,0]:.2f} p_net,hip {Mi[0,1]:+.2f} p_net,knee. 15 kN of outward push moves the hip reading like {15*M_[0,1]/M_[0,0]:.0f} kN of load")
sg_=[math.hypot(2.,3+.02*abs(x_)) for x_ in (h0_,k0_)]; e_=math.hypot(Mi[0,0]*sg_[0],Mi[0,1]*sg_[1]); O['p_err']=round(e_); print(f"    error of N at 100 kN: about {e_:.0f} kN [A: sensors +/-2 bar, seal friction 3 bar + 2 %]. The ankle gauges (package A) stay the main measure of foot load")
print('    pressure adds three things the ankle sensor cannot show: (1) whether the shut ports leak during the hold; (2) whether a rod side is trapped: rod 1 above 15 bar while loading fails the test; (3) a check by another kind of sensor that the ankle gauges are alive: refuse the foothold if the two differ by more than 30 kN'); O['land_time']={}
KRL=LIM['slope']['knee_rod']+KR2; SEAT=.02; O['KR2']=KR2      # second knee rod limiter beside LIM 19, opened by LE. SEAT: prefill valves still to seat at contact
def down(r_,h_,z_):      # cylinder strokes, mm per m of foot travel straight down
    q_=[torques(l,np.array([r_]),np.array([x_]),0,0)[:2] for x_ in (h_,h_+z_)]; return [float(clen(k_,q_[1][i_])[0]-clen(k_,q_[0][i_])[0]) for i_,k_ in enumerate(('hip','knee'))]
print('  TIME, WITH THE KNEE COUNTED (review C, R2). The foot goes straight down, so the knee cylinder must lengthen too; its rod oil had only the 19 l/min limiter of stance')
print(f"    fix 1: a second limiter of {KR2:.0f} l/min beside it, same cartridge, opened by its own switch check from the LE line: {KRL:.0f} l/min while the leg swings and lands, 19 in stance. The knee bore fills from the ring; its {KB:.0f} l/min feed only builds the pressure")
print(f"    fix 2: WE goes off 0.05 s before the planned contact. The prefill valves then work as plain checks and still let the lengthening bores fill, so {SEAT:.2f} s and not 0.07 is left at contact. If the foot meets ground early, 0.05 s is added")
O['land_knee']={}
for g_ in (0,12,27):
    T2=[]; old=[]
    for nm_,Nl,PS in (('level',F_LV,((1.6,H0),)),('25 deg',F_SL,[(r_,h_) for r_ in (1.3,1.5,1.7,1.87) for h_ in (1.13,1.53,1.93)])):
        w_=(0,)
        for r_,h_ in PS:
            z_=Nl*1e3/14.8e6+g_/1e3; dh,dk_=down(r_,h_,z_); ph_,pk2=[float(x_[0]) for x_ in (lambda q_:(q_['hip'],q_['knee']))(stance_bar(*[np.asarray(x_) for x_ in torques(l,np.array([r_]),np.array([h_]),0,0)[:2]],Nl,0.,r_,h_))]
            Vh=(A2*dh+(A2*.28+.006)*max(ph_,0)*1e5/1.2e9)*1e3; Vr=AN['knee']*max(dk_,0)*1e3; Vb=(A['knee']*.32+.003)*max(pk2,0)*1e5/1.2e9*1e3; th_l=Vh/((LAND if nm_=='level' else LANDS)*(1-TOL))*60; tr,tr0=Vr/(KRL*(1-TOL))*60,Vr/(KR*(1-TOL))*60; tb=Vb/(LIM['slope']['knee_in']*(1-TOL))*60; w_=max(w_,(max(th_l,tr,tb),th_l,tr,tb,max(th_l,tr0,tb),r_,h_,Vh,Vr))
        T2.append(SEAT+w_[0]+.055+.05+.07); old.append(.07+w_[4]+.055+.05+.07); O['land_knee'][f'{nm_} {g_}']=[round(x_,3) for x_ in w_]
        print(f"    {nm_}, {Nl:.0f} kN, ground gives {g_} mm: hip bores {w_[7]:.2f} l in {w_[1]:.2f} s, knee rod {w_[8]:.3f} l in {w_[2]:.2f} s, knee bore pressure {w_[3]:.2f} s; seat {SEAT:.2f} + {w_[0]:.2f} + shut 0.055 + hold 0.05 + watch 0.07 = {T2[-1]:.2f} s of {.53 if nm_=='level' else .60:.2f} (without the two fixes {old[-1]:.2f}); worst at reach {w_[5]} m, hip height {w_[6]:.1f} m")
    O['land_time'][g_]=[round(x_,3) for x_ in (*T2,*old)]
qx=31*math.sqrt((210-186)/(190-180)); vx=qx/60*.2; O['cross']=[round(qx),round(vx/(64*160/200**2),1)]
print(f"  V1 AND V2 are open together while a leg lands (review C, R3): on the level the swing rail feeds the stance rail through the gallery of that leg. Review C's model gave 31 l/min at 190 against 180 bar; with the rail at 210 against 186 that scales to {qx:.0f} l/min, {vx:.2f} l in the 0.2 s LE is on = {O['cross'][1]} bar off the swing accumulators. P2 carries that share. Harmless at 0.25 m/s; at 0.275 it takes part of the last 2 bar")
print("  STANCE RAIL MARGIN is 20 bar above the highest need, limiter loss counted, not 30 as in the first issue (30 would cost 5 kW and 0.002 m/s, review C). Two landing feet at 188 l/min pull the rail down 11-14 bar in 0.15 s if P1 does not react, so P1 has to answer within that time. AC1 (20 l) is precharged to 150 bar")
P_('3. STROKE IN THE POSES PACKAGE E RELEASES'); f_=lambda r,z,q=None:torques(l,r,np.clip(z,.77,2.63),0,0)[:2]
def need(base=None,stroke=None):
    kk=K['knee']; o=(kk['base_arm_m'],kk['stroke_m'])
    if base: kk['base_arm_m']=base
    H=[];N=[]
    for r,z in [(ALL[:,0]+a,ALL[:,1]+b) for a in (-.05,.05) for b in (-.15,.15)]+[(ALL[:,0],ALL[:,1]-.25)]: th,kn=f_(r,z); a_,b_=clen('hip',th),clen('knee',kn); H+=[np.nanmin(a_),np.nanmax(a_)]; N+=[np.nanmin(b_),np.nanmax(b_)]
    kk['base_arm_m'],kk['stroke_m']=o; return min(H),max(H),min(N),max(N)
th,kn=f_(ALL[:,0],ALL[:,1]); e=[clen('hip',th),clen('knee',kn)]; h0,h1,k0,k1=need(); SN,BN=K['knee']['stroke_m'],K['knee']['base_arm_m']; mid=(k0+k1)/2; PN=dict(hip=(1.143,1.729),knee=(mid-SN/2,mid+SN/2)); sp=[(h0-PN['hip'][0])*1e3,(PN['hip'][1]-h1)*1e3,(k0-PN['knee'][0])*1e3,(PN['knee'][1]-k1)*1e3]
print(f"  {len(ALL)} stance poses from {len(PO)} manoeuvres, starts and stops included. Hip {e[0].min():.3f}-{e[0].max():.3f} m, knee {e[1].min():.3f}-{e[1].max():.3f} m"); print(f"  with 0.15 m rough ground, 0.05 m placing error and 0.25 m lift, inside the released height 0.77-2.63 m: hip {h0:.3f}-{h1:.3f} (cylinder {PN['hip'][0]}-{PN['hip'][1]}: {sp[0]:.0f} and {sp[1]:.0f} mm to spare); knee {k0:.3f}-{k1:.3f} (cylinder {PN['knee'][0]:.3f}-{PN['knee'][1]:.3f}: {sp[2]:.0f} and {sp[3]:.0f} mm)")
print(f"  CR-B17 is adopted in params: knee base pin {BN} m, stroke {SN} m. Closed dead length {PN['knee'][0]-SN:.3f} m (reviewer's build-up needs 0.62). No foothold has to be barred for stroke any more"); O['stroke']=dict(hip=[round(float(x),3) for x in (h0,h1)],knee=[round(float(x),3) for x in (k0,k1)],knee_E=[round(float(e[1].min()),3),round(float(e[1].max()),3)],spare=[round(float(x)) for x in sp],knee_pins=[round(float(x),3) for x in PN['knee']],knee_dead=round(float(PN['knee'][0]-SN),3))
P_('3b. PRESSURES IN THE RELEASED POSES, 90 t: uphill shift 0.30 m, ball 1.53 m below the hip pin (D-50, D-52)'); O['press']={}; LO=json.load(open(HERE/'poses_E.json'))['loads']; bk=13.5*AN['hip']/(2*A['hip'])
for grp,sel in (('level and 10 deg',lambda k:k[:2]!='25'),('25 deg',lambda k:k.startswith('25 deg, ') and 'trips' not in k),('25 deg, lean 21 deg, shift at its trips',lambda k:'trips' in k)):
    for tag in ('walk','lost'):
        q_=np.concatenate([np.array(v) for k,v in LO.items() if sel(k) and k.endswith(tag)]); r_,z_,N_,H_,Y_,V_=q_.T; th_,kn_=torques(l,r_,z_,0,0)[:2]
        for m_ in (MASS,):
            sc=m_/80 if tag=='walk' else W4F/370; s_=stance_bar(th_,kn_,N_*sc,H_*sc,r_,z_); y_=Y_*sc*(r_+l['coxa_m'])/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100; kh_=KH if tag=='walk' else .38; any_=[stance_bar(th_,kn_,V_*sc,sg_*kh_*V_*sc,r_,z_) for sg_ in (-1,1)]
            w_=[float(np.nanmax(np.abs(s_['hip'])))+bk,float(np.nanmax(np.abs(s_['knee']))),float(np.nanmax(y_)),max(float(np.nanmax(np.abs(a_['hip']))) for a_ in any_)+bk,max(float(np.nanmax(np.abs(a_['knee']))) for a_ in any_),float((kh_*V_*sc*(r_+l['coxa_m'])).max()/K['yaw']['arm_m']/(A['yaw']+AN['yaw'])/100)]; O['press'][f'{grp} | {tag} | {m_:.0f} t']=[round(x) for x in (*w_,V_.max()*sc)]
            print(f"  {grp}, {'walking, 1.3 factor' if tag=='walk' else 'one leg lost, static'}, {m_:.0f} t: foot {V_.max()*sc:.0f} kN; hip {w_[0]:.0f}, knee {w_[1]:.0f}, yaw {w_[2]:.0f} bar; with a side push of {kh_:.2f} of the load in any direction {w_[3]:.0f} / {w_[4]:.0f} / {w_[5]:.0f}. Reliefs open at 332 / 332 / 304 or more")
P_('4. SINK IF THE GAIT COMPUTER OPENS EVERY SPOOL IN A MOVING STANCE (review C, M3)')
print('  in a moving stance leg both holding stages are open by command. Worst case as the reviewer sets it: the bores that carry the load open to tank AND the opposite chambers joined to the stance rail. Sink rate by virtual work: sum of (pressure per kN of load) x flow. E trip: 6 mm gathered above 20 mm/s, then 84 ms (74 and the angle signal)')
Qf=lambda p,q:q*np.sqrt(np.maximum(p,0)/320)/6e4; Qc=lambda p,q:(1+TOL)*q*np.minimum(1.,np.sqrt(np.maximum(p,0)/14))/6e4; O['sink']={}; X=ALL; th,kn=f_(X[:,0],X[:,1]); CH_=.084
def vz(q,law,rail):
    w=np.zeros(len(X))
    for s_ in np.linspace(-1,1,5):
        s=stance_bar(th,kn,X[:,2],s_*.36*X[:,2],X[:,0],X[:,1]); h_,k_=np.maximum(s['hip'],0),s['knee']; kb_,kr_=np.maximum(k_,0),np.maximum(-k_,0)
        w=np.maximum(w,(h_*law(h_+rail*AN['hip']/2/A['hip'],q[0])+kb_*law(kb_+rail*AN['knee']/A['knee'],q[1])+kr_*law(kr_+rail*A['knee']/AN['knee'],q[2]))*1e5/X[:,2]/1e3)
    return w
tL=LIM['slope']; tV=LIM['level']
for key,nm,a_,law in (('old','old restrictors',(OR['hip_pair'],OR['knee_bore'],OR['knee_rod']),Qf),('slope','limiters, slope setting +5 %',(tL['hip'],tL['knee_out'],tL['knee_rod']),Qc),('level','limiters, level setting +5 %',(tV['hip'],tV['knee_out'],tV['knee_rod']),Qc)):
    for rl in (0.,216.,300.):
        v=vz(a_,law,rl); m1=float((3+v*CH_*1e3).max()); u_=v[v>.03]; m2=float((6*u_/(u_-.02)+u_*CH_*1e3).max()); O['sink'][f'{key} {rl:.0f}']=[round(float(v.max()*1e3)),round(m1,1),round(m2,1)]; print(f"  {nm}, opposite side at {rl:.0f} bar: at most {v.max()*1e3:.0f} mm/s; sink {m1:.0f} mm with a 3 mm trip, {m2:.0f} mm with package E's present trip")
O['sink']['mm']=max(O['sink'][k_][2] for k_ in ('slope 300','level 300')); O['sink']['rate']=max(O['sink'][k_][0] for k_ in ('slope 300','level 300'))
print('  AGREED with the reviewer (28-30 mm): 20 mm was only the tank-only case. A fixed orifice passes more when the rail pushes; a pressure-compensated limiter does not, so the sink rate no longer depends on the rail or on the load')
s=stance_bar(th,kn,X[:,2],0*X[:,2],X[:,0],X[:,1]); lh,lk=np.maximum(s['hip'],0)*1e5/X[:,2]/1e3,np.maximum(s['knee'],0)*1e5/X[:,2]/1e3; vo=np.maximum(lh,lk)*400/6e4; vp=(lh*tL['hip']+lk*tL['knee_in'])*(1+TOL)/6e4; O['push']=[round(float(vo.max()*1e3)),round(float(vp.max()*1e3))]
print(f"  THE OTHER WAY, legs pushed down by the rail: without inlet limits one leg could take 400 l/min or more and push at {vo.max()*1e3:.0f} mm/s; now {vp.max()*1e3:.0f} mm/s")
v_=O['sink']['rate']/1e3; dF=v_*math.sqrt(14.8e6*MASS*1e3/8)/1e3; O['sink']['stop_kN']=round(dF); O['sink']['lean']=round(math.degrees(math.atan(O['sink']['mm']/1e3/6.8)),2); print(f"  catching the machine from {v_*1e3:.0f} mm/s adds about {dF:.0f} kN a leg (14.8 MN/m); if only one side sinks the machine leans {O['sink']['lean']} deg")
P_('4b. BODY LEVEL CONTROL INSIDE THE LIMITERS'); from calc_gait import gait; O['level']={}
for nm,kd,v,sg in (('level 0.25 m/s','level',.25,1),('level 0.26 m/s','level',.26,1),('25 deg up 0.10','slope',.10,1),('25 deg down 0.10','slope',.10,-1)):
    Gt=gait(kd,v,sgn=sg); C=Gt['L']['L1']['C']; k5=int(.05/Gt['dt']); near=np.convolve(np.r_[C['sw'][-k5:],C['sw'],C['sw'][:k5]],np.ones(2*k5+1),'same')[k5:-k5]>0; m_=~near; L_=LIM['level' if kd=='level' else 'slope']; e_=.005; hp=lambda z,w:clen(w,torques(l,C['r'],z,0,0)[0 if w=='hip' else 1]); vh,vk=C['V']['hip'],C['V']['knee']; dh,dk=[(hp(C['h']+e_,w)-hp(C['h']-e_,w))/2/e_ for w in ('hip','knee')]; T_=1-TOL
    hi=lambda v0,d,up,lo:np.where(d>0,(up-v0)/np.maximum(d,1e-6),(lo-v0)/np.minimum(d,-1e-6)); hL=L_['hip']*T_/6e4/2/A['hip']; kU,kD=L_['knee_in']*T_/6e4/A['knee'],-L_['knee_out']*T_/6e4/A['knee']
    raise_=np.minimum(hi(vh,dh,hL,-hL),hi(vk,dk,kU,kD))[m_]; lower=np.minimum(hi(vh,-dh,hL,-hL),hi(vk,-dk,kU,kD))[m_]; w_=np.minimum(raise_,lower); O['level'][nm]=[round(float(raise_.min()*1e3)),round(float(lower.min()*1e3)),round(float((w_>=.015).mean()*100))]; print(f"  {nm}: besides the walking movement each leg can still raise the body at {raise_.min()*1e3:.0f} and lower it at {lower.min()*1e3:.0f} mm/s in the worst instant; package E's 15 mm/s both ways is there {(w_>=.015).mean()*100:.0f} % of the stance")
P_('5. THE SAME FAULT SIDEWAYS: ALL YAW SPOOLS OPEN ON 25 DEG'); lev_=l['nominal_reach_m']+l['coxa_m']; ar_=K['yaw']['arm_m']/lev_; AY=A['yaw']+AN['yaw']; mm_=c_m=LD['machine']['weight_kN']*1e3/9.81; kt=json.load(open(HERE/'gait.json'))['kyaw']/lev_**2
kb_=1.2e9*A['yaw']**2/(A['yaw']*.21+.0012)*K['yaw']['arm_m']**2/lev_**2; vc=(1+TOL)*22e-3/ar_
def slip(ang,k,mu=9.,cap=1e9,n=6,dly=.084,old=False):
    F=mm_*9.81*math.sin(math.radians(ang)); lim_=mu*mm_*9.81*math.cos(math.radians(ang)); v=x=el=t=pk=cu=0.; tr=xs=None; dt=1e-4
    while t<3:
        cu=max(0.,cu+(v-.125)*dt)
        if tr is None and ((v>.04 or x>.003) if old else (cu>.005 or x>.175)): tr=t
        R=0.
        if tr is not None and t>tr+dly:
            xs=x if xs is None else xs; el=min(el+v*dt,lim_/n/k); R=min(lim_,n*k*el+.1*math.sqrt(n*k*mm_)*v); pk=max(pk,k*el)
            if v<0: break
        v=v+(F-R)/mm_*dt; v=min(v,cap) if R==0. else v; x+=v*dt; t+=dt
    return xs*1e3,x*1e3,pk/(AY*ar_)/1e5,n*pk/(mm_*9.81*math.cos(math.radians(ang)))
O['slip']={}; print(f"  the yaw limiters (22 mm/s at the cylinder) hold the slide to {vc:.2f} m/s at the foot. Trip of package E: 5 mm gathered above 0.125 m/s, then 84 ms. Six feet down, 25 deg")
for key,nm,k_,mu_,cp,d_,o_ in (('filed','as filed: no limiter, B trip, one rod side holds',kt,9.,1e9,.084,True),('nolim','no limiter, E trip, both yaw cylinders hold',kt+kb_,9.,1e9,.084,False),('new','LIMITERS, E trip, both yaw cylinders hold',kt+kb_,9.,vc,.084,False),('new_mu','same, feet slip at friction 0.7',kt+kb_,.7,vc,.084,False),('late','limiters, valves shut 0.15 s late',kt+kb_,.7,vc,.234,False),('late_nolim','no limiter, valves shut 0.15 s late',kt+kb_,.7,1e9,.234,False)):
    s_=slip(25,k_,mu_,cp,dly=d_,old=o_); O['slip'][key]=[round(float(v),2) for v in s_]; print(f"  {nm}: {s_[0]:.0f} mm until the valves shut, {s_[1]:.0f} mm in all; peak {s_[2]:.0f} bar, needs friction {s_[3]:.2f}")
print('  the friction number of the reviewer (1.1) is right for the filed case: the feet would have slipped. With the limiter it is 0.9, so feet at 0.7 still slip a little; the travel hardly changes')
P_('6. ONE LIMITER STUCK, AND THE VALVES THAT SWITCH THEM'); hs=lambda q:q/6e4/A2*lv*1e3; O['stuck']={}
print(f"  STUCK OPEN, hip outflow: harmless until the gait computer also fails. Then this one leg sinks at up to {hs(HP*math.sqrt(160/14)):.0f} mm/s [A: it then passes like an open orifice, {HP:.0f} l/min at 14 bar, {HP*math.sqrt(160/14):.0f} at 160], the trip acts in the first 6 mm and the other legs take its load: the lost-leg case of calc_loss.py bounds it. Found by the standstill test of section 7, before the first step of every walk")
_g=json.load(open(HERE/'gait.json'))['cases']['level 0.25 m/s']['lim_flow']; O['stuck']['level_lost']=round(min(LIM['slope']['yaw']/_g['yaw'],KB/_g['knee_out'])*.95*.25,2)
print('  the yaw limiters sit between the bank and the holding valves in the bore lines; swing oil for the bores goes through the prefill valves, so 446 l/min in swing never passes a limiter. The knee rod limiter replaces the old restrictor in the branch of SE1; the two wide checks beside it carry the swing flow')
vk_=_g['knee_out']/6e4/A['knee']*1e3; dk_=float(abs(darm('knee',torques(l,np.array([1.6]),np.array([H0]),0,0)[1])[0])); O['stuck']['knee_shut_mm_s']=round(vk_*l['tibia_m']/dk_); O['stuck']['hip_shut_kN_per_0.1s']=round(_g['hip']/6e4/A2*lv*14.8e6*.1/1e3)
print(f"  STUCK SHUT in figures, level 0.25 m/s: knee port shut, the knee should shorten at {vk_:.0f} mm/s, so the foot is pushed sideways at {O['stuck']['knee_shut_mm_s']} mm/s until it slips, at friction 0.7 x 124 kN = 87 kN side force; the vertical load stays bounded. Hip limiter shut: the load on that leg grows by {O['stuck']['hip_shut_kN_per_0.1s']} kN in 0.1 s (review C: 105 mm/s, 88 kN, 27 kN)")
print(f"  STUCK SHUT or blocked: the port cannot let oil out by the spool; its relief RV5 stays on the cylinder side of the limiter and passes 19 l/min, and bores still fill from the prefill rail. The leg stops following the body, its load leaves the statics, package E's load trip stops the machine locked. The leg can still be lifted: swing uses the prefill valves and the rod lines, not the limiters")
print(f"  CENTRAL LEVEL PAIR LV1 + LV2 in series, one per safety set, both needed to open the level setting. Either stuck open: the other still shuts; a pressure switch after each finds it at the next slope change. Pair or one leg's branch stuck shut: level speed falls to {O['stuck']['level_lost']:.2f} m/s, nothing else")
print('  LANDING PATH: V2 (swing rail to leg) and V3 (bypass around both hip limiters, two cap stages in series and a check that lets oil in only) of a leg, and the second knee rod limiter, share one electrical output LE. The four pair controllers each own one diagonal pair; the coil supply comes from safety set 1 and its return is switched by safety set 2, both working out whose turn it is. A pressure switch on each leg pilot line goes to both sets: more than one diagonal pair above 20 bar shuts all. So one fault can open at most one diagonal pair. V3 stuck open: that leg can be pushed down at 188 l/min, at 128 over 10 deg; oil still leaves only through the 31 l/min limiters. Found by the same test in the air. V3 stuck shut: the leg loads at 31 l/min, the landing test runs out of time and the machine stops standing. V2 stuck open: a stance leg can draw from the swing rail, still through its limiters. V2 stuck shut: the leg does not lift')
print('  FOUND ON THE WAY: V2 was a plain check. On the level the swing rail (190-210 bar) is above what stance needs, so stance legs would have drawn from P2 through it. V2 is now piloted: check when LE is on, shut when it is off')
P_('7. LIMITER TEST AT STANDSTILL, ONE LEG LIFTED, SEVEN LOCKED, BEFORE THE FIRST STEP OF A WALK'); RT,LIFT=1.6,.10; C=dict(q=np.zeros(40),th=np.zeros(40),kn=np.zeros(40),dt=.01); a_,b_=torques(l,np.array([RT]),np.array([H0-LIFT]),0,0)[:2]; C['th']+=a_[0]; C['kn']+=b_[0]; Tw=[float(x_[20]) for x_ in swing_torque(C)]; Fh,Fk=Tw[1]/float(darm('hip',a_)[0]),Tw[2]/float(darm('knee',b_)[0]); RAIL,RING=300.,13.; An,Ak=AN['hip'],AN['knee']; O['test']={}
print(f"  leg in the air at reach {RT} m, foot {LIFT*100:.0f} cm up: its weight pulls each joint with {Fh/1e3:.0f} kN at the hip pair and {Fk/1e3:.0f} kN at the knee cylinder (+ = cylinders must push)")
print('  other seven legs: spools centred, SE1, SE2, WE1, WE2, LE off: two shut seats in every loaded port. Their pilot supplies stay off in both safety sets. A computer fault can then move only the leg in the air, so the test itself leaves nothing uncovered')
ph=(RING*1e5*2*A['hip']-RING*1e5*An-Fh)/An/1e5; pk_=(RING*1e5*A['knee']-Fk)/Ak/1e5; O['test']['rod_hold']=[round(ph),round(pk_)]
DP0,E1,EA=80.,(6.,15.),.05; T_IN=.30      # DP0: bar over the part-open spool at the right flow; E1: error of one DST P92S, 1 and 2.5 % of 600 bar (package E, S-E4); EA: error of the spool opening [A, TO VERIFY]
print(f"  A. INFLOW LIMITS (review C, R1), the leg does not move. SE1 and SE2 off, WE1 and WE2 on: the bores are joined to the prefill ring and the shut rod sides hold the leg (hip rod 1 {ph:.0f}, knee rod {pk_:.0f} bar). V1 on, LE off, P1 at {RAIL:.0f} bar. ONE bore spool at a time is opened only so far that the right flow costs {DP0:.0f} bar in it (90 for the level setting). Reading: rail pressure less port pressure, both sensors of the bank")
O['read']={}; X_=RAIL-RING; HQ=LIM['slope']['hip']; DPC=20.; HH=HPS[1]; HG=HPS[0]; TCAP=.10; ES=math.hypot(EA,TOL)      # V3 line: two stages in series, each a 97 l/min cap (Danfoss FAR1-16) with a 60 l/min cap (Danfoss 2CFRC60) beside it behind its own switch check; stage 1 opened by LV1, stage 2 by LV3; DPC: pressure at which a V3 cap starts to control, bar (18 to 20 on the maker's curve); TCAP: maker's tolerance of FAR1-16; HH: the hip limiter is a 15 and a 16 l/min cartridge side by side for each direction; ES: spool opening and limiter setting together
for k_,q_ in (('hip pair',HQ),('knee bore',LIM['slope']['knee_in']),('yaw bore, each',LIM['slope']['yaw']),('yaw bore, each, level',LIM['level']['yaw'])):
    DPS=90. if 'level' in k_ else DP0; op=q_/(200*math.sqrt(DPS/16)); lv2='level' in k_ or k_=='hip pair'; s1=HH if k_=='hip pair' else LIM['slope']['yaw']
    def dp_spool(kind):      # flow through the spool in series with the limiters, orifice law for a stuck one (14 bar at its set flow)
        lo_,hi_=0.,X_
        for _ in range(60):
            d_=(lo_+hi_)/2; q=q_*math.sqrt(d_/DPS); rest=X_-d_; cap=lambda Q:Q*min(1.,math.sqrt(max(rest,0)/14)); stk=lambda Q:Q*math.sqrt(max(rest,0)/14)
            lim_=dict(good=cap(q_),open=(cap(s1)+stk(q_-s1)) if lv2 else stk(q_),shut=0. if not lv2 else cap(s1),open1=(stk(s1)+cap(q_-s1)) if lv2 else stk(q_))[kind]
            lo_,hi_=(d_,hi_) if q<lim_ else (lo_,d_)
        return d_
    R3={kd:dp_spool(kd) for kd in ('good','open','shut','open1')}; Rb={}
    for kd,d_ in R3.items(): sl_=2*d_*(1-d_/X_ if kd.startswith('open') else 1); ea=ES*sl_; eb=(EA+TOL)*sl_; Rb[kd]=[(d_-math.hypot(e_*2**.5,ea),d_+math.hypot(e_*2**.5,ea)) for e_ in E1]+[(d_-2*E1[1]-eb,d_+2*E1[1]+eb)]
    gap_o=min(Rb['open'][2][0],Rb['open1'][2][0])-Rb['good'][2][1]; gap_s=Rb['good'][2][0]-Rb['shut'][2][1]; q3={kd:q_*math.sqrt(d_/DPS) for kd,d_ in R3.items()}
    O['read'][k_]=dict(right_l_min=round(q_,1),spool_area_share=round(op,3),bar={kd:round(v_) for kd,v_ in R3.items()},l_min={kd:round(v_) for kd,v_ in q3.items()},error_1pct=round(Rb['good'][0][1]-R3['good']),error_2p5pct=round(Rb['good'][1][1]-R3['good']),error_worst=round(Rb['good'][2][1]-R3['good']),gap_open=round(gap_o),gap_shut=round(gap_s))
    print(f"    {k_}: spool {op*100:.0f} % open. Good {R3['good']:.0f} bar ({q3['good']:.0f} l/min); stuck open {min(R3['open'],R3['open1']):.0f} ({min(q3['open'],q3['open1']):.0f}); stuck shut {R3['shut']:.0f} ({q3['shut']:.0f}). Error of the good reading +/-{Rb['good'][0][1]-R3['good']:.0f} bar with 1 % sensors, {Rb['good'][1][1]-R3['good']:.0f} with 2.5 %, {Rb['good'][2][1]-R3['good']:.0f} if all errors add up. Clear gap even then: {gap_o:.0f} bar to stuck open, {gap_s:.0f} to stuck shut -> {'readable' if min(gap_o,gap_s)>0 else 'NOT READABLE'}")
P3='A2. V3 CAPS'; O['caps']={}
def dpc(st,Qset,dp0=DPC):
    """bar over the hip bore spool, opened so that Qset costs DP0; st: two stages in series, each a list of (l/min, state): 1 good, 'o' jammed wide open, 0 shut"""
    fl=lambda br,p:sum(Q*(0. if m==0 else math.sqrt(max(p,0)/dp0) if m=='o' else min(1.,math.sqrt(max(p,0)/dp0))) for Q,m in br)
    def line(R):
        lo_,hi_=0.,R
        for _ in range(50): p1=(lo_+hi_)/2; lo_,hi_=(p1,hi_) if fl(st[0],p1)<fl(st[1],R-p1) else (lo_,p1)
        return fl(st[0],hi_) if fl(st[0],hi_)<=fl(st[1],R-hi_)+1 else fl(st[1],R-hi_)
    lo_,hi_=0.,X_
    for _ in range(50): d_=(lo_+hi_)/2; R=X_-d_; q=HQ*min(1.,math.sqrt(max(R,0)/14))+line(R); lo_,hi_=(d_,hi_) if Qset*math.sqrt(d_/DP0)<q else (lo_,d_)
    return d_
def band(d_,all_=False): sl_=2*d_; tq=(CAP*TCAP+HP*TOL)/LANDS; return 2*E1[1]+(EA+tq)*sl_ if all_ else math.hypot(E1[1]*2**.5,math.hypot(EA,tq)*sl_)      # tq: tolerance of 97 +/-10 % and 31 +/-5 % together
print(f"  {P3}: same stand as A, LE on, so V3 is open: oil goes through the hip limiter and the V3 line. Its two cap stages in series: 97 l/min always, 60 more behind a switch check. LV1 (safety set 1) opens the switch of stage 1, LV3 (new, safety set 2) that of stage 2. Swing rail 210 bar is below the {RAIL:.0f} of the gallery, so V2 stays shut")
for grp,Qs_,rows in (('a. LV1 on, LV3 off: stage 2 alone holds the flow at 128',LANDS,(('good',[[(CAP,1),(CAPL,1)],[(CAP,1)]]),('cap 97 of stage 2 jammed open',[[(CAP,1),(CAPL,1)],[(CAP,'o')]]),('switch of stage 2 stuck open',[[(CAP,1),(CAPL,1)],[(CAP,1),(CAPL,1)]]),('cap 97 of stage 2 shut',[[(CAP,1),(CAPL,1)],[(CAP,0)]]))),('b. LV3 on, LV1 off: stage 1 alone, the same readings',LANDS,()),('c. both on: 188 for the level',LAND,(('good',[[(CAP,1),(CAPL,1)],[(CAP,1),(CAPL,1)]]),('one 60 cap jammed open',[[(CAP,1),(CAPL,'o')],[(CAP,1),(CAPL,1)]]),('both 60 caps jammed open',[[(CAP,1),(CAPL,'o')],[(CAP,1),(CAPL,'o')]]),('one 60 cap or switch shut',[[(CAP,1)],[(CAP,1),(CAPL,1)]])))):
    print(f"    {grp}; spool {Qs_/(200*math.sqrt(DP0/16))*100:.0f} % open"); gd=None
    for nm,st in rows:
        d_=dpc(st,Qs_); gd=gd or d_; gap=abs(d_-gd)-band(d_)-band(gd); ga=abs(d_-gd)-band(d_,True)-band(gd,True); O['caps'][grp[:1]+' '+nm]=[round(d_),round(Qs_*math.sqrt(d_/DP0)),round(band(d_)),round(gap),round(ga)]; print(f"      {nm}: {d_:.0f} bar ({Qs_*math.sqrt(d_/DP0):.0f} l/min) +/-{band(d_):.0f}"+('' if nm=='good' else f"; clear of good by {gap:.0f} bar, by {ga:.0f} if all errors add up -> {'readable' if gap>0 else 'NOT READABLE'}{'' if ga>0 or gap<=0 else ', but not if all errors add up'}"))
db_,dg_=dpc([[(CAP,1),(CAPL,'o')],[(CAP,1),(CAPL,'o')]],LAND),dpc([[(CAP,1),(CAPL,1)],[(CAP,1),(CAPL,1)]],LAND); bs=lambda d_,e_:math.hypot(e_*2**.5,2*d_*math.hypot(EA,TOL)); O['caps_stored']=[round(db_-dg_-bs(db_,e_)-bs(dg_,e_)) for e_ in E1]
print(f"    Both 60 caps jammed open is lost in the maker's +/-10 %. FIX: the readings of new, bench-checked caps are stored at the first test and later readings are compared with them, so that only drift counts [A: 5 %]: clear by {O['caps_stored'][0]} bar with 1 % sensors, {O['caps_stored'][1]} with 2.5 %")
print("    So every part that matters on a slope is tested alone. One jammed 60 cap cannot be seen: on the level the other one still holds 188, on a slope both switches are shut. Shut parts only cost time: the landing timer sees them too")
print("    LV1 or LV3 STUCK in the level setting on a slope: one stage goes to 157, the other holds 97: still 128. Each has a pressure switch; both must show none before ground over 10 deg is released. One switch check stuck: same. Both LV1 and LV3 stuck, or one stuck and the cap of the other stage jammed: 188 or more on a slope")
print("    OUTFLOW THROUGH V3: the caps let oil flow back freely, so V3 stuck open would have let the leg sink without a limit. A plain check (4CK300 with its pilot port vented) in series now lets oil IN only. It is proved shut by doing the hip outflow test of part B with LE on: no extra time")
print("    NOT FOUND until the next test: a cap that jams during the walk; the other stage holds the flow until then")
thr=120.; qh_=HQ*math.sqrt((thr+46)/DP0); ko=(qh_-HG*(1-TOL))/math.sqrt(X_-thr-46); O['partial']=[round(qh_),round(ko*math.sqrt(216)+HG*(1+TOL))]; print(f"       pass if the reading is 36 to {thr:.0f} bar (45 to {thr:.0f} for the level setting). A limiter jammed HALF open could still pass if it lets less than {qh_:.0f} l/min through here; against 216 bar in a fault that is {O['partial'][1]} l/min through the pair, not {HQ:.0f}; package E allows 130. The hip figure also proves V3 shut")
bh=((RAIL+RING)*1e5*An+Fh)/(2*A['hip'])/1e5; bk_=(RAIL*1e5*Ak+Fk)/A['knee']/1e5; by=RAIL*AN['yaw']/A['yaw']; br=(RING*1e5*A['knee']-Fk)/Ak/1e5; EENC=.1*2**.5
print(f"  B. OUTFLOW LIMITS, the foot moves. WE1 and WE2 off, SE1 and SE2 on, V1 on. The rod sides are driven from the {RAIL:.0f} bar rail and one bore spool at a time opens to tank. The second yaw cylinder fills from the ring, so each yaw bore is tested alone. Knee rod: spool to tank, the ring pushes the knee bore. Reading: turn of the joint; error {EENC:.2f} deg (two readings of +/-0.1)")
tm={}; O['read_out']={}
for k_,q_,p_,ar,arm_,t_ in (('hip pair out',HQ,bh,2*A['hip'],float(abs(RT/float(darm('hip',a_)[0]))),.80),('knee bore out',LIM['slope']['knee_out'],bk_,A['knee'],None,.40),('knee rod out',KR,br,Ak,None,.60),('yaw bore out, each',LIM['slope']['yaw'],by,A['yaw'],Y0/K['yaw']['arm_m'],.40),('knee bore out, level',LIM['level']['knee_out'],bk_,A['knee'],None,.25),('yaw bore out, each, level',LIM['level']['yaw'],by,A['yaw'],Y0/K['yaw']['arm_m'],.25),('knee rod out, LE on',KRL,br,Ak,None,.50)):
    base_=dict(zip(('knee bore out, level','yaw bore out, each, level','knee rod out, LE on','hip pair out'),(LIM['slope']['knee_out'],LIM['slope']['yaw'],KR,HH))).get(k_,0.)      # the always active limiter beside the switched one
    v_=q_/6e4/ar; dk=float(abs(darm('knee',b_)[0])); lv_=arm_ or l['tibia_m']/dk; dp_=p_-5; dj=(K['yaw']['arm_m'] if 'yaw' in k_ else dk if 'knee' in k_ else abs(float(darm('hip',a_)[0]))); jt=math.degrees(v_*t_/dj); ra=math.sqrt(dp_/14); so=min((base_+(q_-base_)*ra)/q_,(base_*ra+(q_-base_))/q_) if base_ else ra; ss=base_/q_; ok_=dp_>=14 and jt*(so-1)>2*EENC and jt*(1-ss)>2*EENC; tm[k_]=t_+.10
    O['read_out'][k_]=dict(bar=round(dp_),seconds=t_,good=round(jt,2),open=round(jt*so,2),shut=round(jt*ss,2),error=round(EENC,2),foot_mm=round(v_*lv_*t_*1e3),ok=bool(ok_)); O['test'][k_]=[round(dp_),round(v_*1e3*t_,1),round(v_*lv_*t_*1e3),round(jt,2),round(so,1)]
    print(f"    {k_}: {dp_:.0f} bar over the limiter; in {t_:.2f} s good {jt:.2f} deg, stuck open {jt*so:.2f}, stuck shut {jt*ss:.2f}, each +/-{EENC:.2f}; foot moves {v_*lv_*t_*1e3:.0f} mm -> {'readable' if ok_ else 'NOT READABLE'}")
st7=dict(unload_and_lift=.55,four_inflow_slope=4*T_IN,two_inflow_level=2*T_IN,V3_caps_three_readings=3*T_IN,five_outflow_slope=tm['hip pair out']+tm['knee bore out']+tm['knee rod out']+2*tm['yaw bore out, each'],three_outflow_level=tm['knee bore out, level']+2*tm['yaw bore out, each, level'],knee_rod_with_LE=tm['knee rod out, LE on'],change_pilots=8*.08,back_and_land=.40+.53,read_and_decide=.20); one=sum(st7.values()); O['test']['leg_s']=round(one,1); O['test']['all_s']=round(8*one+.9,0)
jo,db=O['read_out']['hip pair out'],O['read_out']['hip pair out']['bar']; O['partial_out']=round((HQ*(jo['good']+2*EENC)/jo['good']-HG*(1-TOL))*math.sqrt(216/db)+HG*(1+TOL)); O['dp130']=round(216*(HH/(130-HG*(1+TOL)))**2,1); O['one_open']={d_:round(HH*math.sqrt(216/d_)+HG*(1+TOL)) for d_ in (14,10,7,5)}; print(f"  130 l/min CONDITION (review E), hip pair = a {HG:.0f} and a {HH:.0f} l/min cartridge side by side in each direction. One jammed wide open and one good pass at 216 bar, by the pressure at which control starts: {O['one_open']} l/min. 130 is reached only if control starts at {O['dp130']} bar or less (one 31 l/min cartridge: {216*(HP/130)**2:.1f}). Half-jammed and not seen by the test: inflow side up to {O['partial'][1]}, outflow side up to {O['partial_out']} l/min")
print('  time for one leg, s:',{k_:round(v_,2) for k_,v_ in st7.items()},f"= {one:.1f}; eight legs, the level pair and P1 to {RAIL:.0f} bar {8*one+.9:.0f} s [A: 0.10 s to settle, then 0.20 s to read a pressure or 0.25-0.80 s to read a joint]")
print('  C. LEVEL PAIR, 0.4 s, at the start of the test and again at every change to level walking, on the move: LV1 alone 0.1 s, its switch must show pressure and the one after LV2 none (LV2 is shut); LV1 off; LV2 alone 0.1 s, both switches must show none (LV1 is shut); then both. On the way back both off, and both switches must show none before ground over 10 deg is released')
cg_=f.masses(c,'walk')[1]; Wt=MASS*g; F8=[tuple(x_['foot'][:2]) for x_ in c['legs']]; O['test']['margin']={}
for nm,t_,ac_,up_ in (('level',0,.05,0.),('10 deg',10,.05,0.),('25 deg, body uphill',25,0.,UPS)):
    m1=m2=9.; n1=n2=0.
    for a0 in np.radians(range(0,360,15)):
        q0_=np.array(cg_[:2])+(cg_[2]*(math.tan(math.radians(max(0,t_-5)))+ac_)-up_)*np.array([math.cos(a0),math.sin(a0)])
        for k_ in range(8):
            p7=F8[:k_]+F8[k_+1:]; m1=min(m1,f.margin(p7,q0_)); n1=max(n1,f.loads(p7,q0_,Wt).max())
            for j_ in range(7): p6=p7[:j_]+p7[j_+1:]; m2=min(m2,f.margin(p6,q0_)); n2=max(n2,f.loads(p6,q0_,Wt).max())
    O['test']['margin'][nm]=[round(float(x_),2) for x_ in (m1,m2,n1,n2)]; print(f"  standing on seven, {nm}: margin {m1:.2f} m, {m2:.2f} if one more leg is lost; foot load {n1:.0f} and {n2:.0f} kN (D-66: 440 settled)")
print('  a leg that fails stays down and locked; no walking until the cartridge is changed. The unseen time is then only the walk itself')
json.dump(O,open(HERE/'leg.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
