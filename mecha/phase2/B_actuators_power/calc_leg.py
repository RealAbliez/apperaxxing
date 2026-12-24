"""Package B, part 6: every chamber of the leg in every state (outlet, inlet, relief), hip rod 2, cylinder stroke in the poses package E releases, sink when the gait computer opens every spool.
Reads poses_E.json. Writes leg.json. About 10 s."""
import json,math,time,numpy as np; from legflow import *
t0=time.time(); O={}; P_=lambda s:print('\n== '+s); LD=json.load(open(HERE.parent/'loads/loads.json')); PO={k:np.array(v) for k,v in json.load(open(HERE/'poses_E.json'))['poses'].items()}; ALL=np.concatenate(list(PO.values()))
OR=dict(hip_pair=100.,knee_bore=250.,knee_rod=100.); O['OR']=OR      # l/min at 320 bar, outflow only
P_('1. HIP ROD 2 (review C, C1)')
def stance(sh,up,n=201):
    x=np.linspace(sh+.5,sh-.5,n); r=np.hypot(x,Y0)-l['coxa_m']; z=H0-up*(x-sh)*math.tan(math.radians(5)); th,kn,_,_=torques(l,r,z,0,0); return clen('hip',th),clen('knee',kn)
for nm,sh,u in (('level',SHIFT,0),('25 deg up',SHIFT-UPS,1),('25 deg up, other end',SHIFT-UPS,-1)):
    h_,_=stance(sh,u); big=max(float((h_[i:]-h_[i]).max()) for i in range(len(h_))); O[f'rod2_{nm}']=round(big*1e3,1); print(f"  {nm}: hip lengthens up to {big*1e3:.1f} mm during one stance = {big*AN['hip']*1e3:.2f} l out of rod 2")
print(f"  old circuit: no way out, two bores at 206 bar could force it to {206*2*A['hip']/AN['hip']:.0f} bar. New circuit: no valve at all between rod 2 and its corner of the prefill rail, 12-15 bar in every state; the relief RV6 of the corner is always open to it")
back=13.5*AN['hip']/(2*A['hip']); O['rod2_bar']=round(back,1); W4=LD['joints']['pressure_bar_W4']['hip']; W1=LD['joints']['pressure_bar_W1']['hip']; print(f"  price: rod 2 at 13.5 bar pushes back, so both hip bores carry {back:.1f} bar more: W1 {W1:.0f} -> {W1+back:.0f}, W4 {W4:.0f} -> {W4+back:.0f} bar (relief 332 or more, {(332/(W4+back)-1)*100:.0f} % above). Metering stays with rod 1 and the bores: both hip rods are tied to one femur")
P_('2. EVERY CHAMBER, EVERY STATE'); ST_=['stance, moving','swing','landing test','square stop, locked','power off','recovery (service pack)']
CH={'hip bore 1':'b','hip bore 2':'b','hip rod 1':'r1','hip rod 2':'r2','knee bore':'b','knee rod':'r','yaw bore 1':'b','yaw bore 2':'b','yaw rod 1':'y','yaw rod 2':'y'}
# valve states: S spool open, A and B holding stages piloted open, W prefill valves piloted open and second stage B valves of the rods open, R prefill rail charged
VS=dict(zip(ST_,(dict(S=1,A=1,B=1,W=0,R=1),dict(S=1,A=1,B=1,W=1,R=1),dict(S=1,A=1,B=0,W=0,R=1),dict(S=0,A=0,B=0,W=0,R=1),dict(S=0,A=0,B=0,W=0,R=1),dict(S=1,A=1,B=1,W=1,R=1))))
def paths(kind,v,ch):
    if kind=='r2': return ['rail, always open'],['rail, always open'],'RV6'
    out=[]; inn=[]
    if v['S'] and v['B'] and (v['A'] or kind=='r1'): out.append('spool' if kind=='r1' or 'yaw' in ch else 'spool through OR')
    if v['W']: out+=['prefill valve'] if kind=='b' else ['spool through 2nd stage B valves'] if kind=='r' and v['S'] and v['A'] else []
    if v['S']: inn.append('spool, holding checks open freely inward')
    if v['R']: inn.append('prefill valve opens by itself' if kind=='b' else 'CV from the rail, checks open freely inward')
    return out,inn,'RV8' if kind=='y' else 'RV5'
bad=[]; O['table']={}
for ch,k in CH.items():
    for s_,v in VS.items():
        o,i,rv=paths(k,v,ch); O['table'].setdefault(ch,{})[s_]=[o,i,rv]; locked=s_ in ST_[2:5]
        if not i or not rv or (not o and not locked): bad.append((ch,s_))
        if locked and not o: O['table'][ch][s_][0]=['held on purpose; '+rv]
print(f"  {len(CH)} chambers x {len(ST_)} states = {len(CH)*len(ST_)}: {len(bad)} without an outlet, inlet or relief {bad}. A held chamber has its relief as only outlet, on purpose")
for ch in ('hip bore 1','hip rod 1','hip rod 2','knee rod','yaw rod 1'): print(f"  {ch}:"); [print(f"     {s_}: out {', '.join(x[0])} | in {', '.join(x[1])} | relief {x[2]}") for s_,x in O['table'][ch].items()]
vm=json.load(open(HERE/'gait.json'))['vpk']; dT=30; print(f"  oil that warms {dT} K in a shut chamber grows {.0007*dT*100:.1f} %: {.0007*dT*(2*A['hip']*.3)*1e3:.2f} l from both hip bores, through RV5; oil shut in between the two holding stages or between spool and stage B passes the next check into the cylinder")
print('  filling: a cylinder that shortens gets its rod oil from its own bore, which gives more (area ratio '+', '.join(f"{k} {AN[k]/A[k]:.2f}" for k in A)+'), through the tank gallery of its bank; check RC1, 3 bar in the return main, keeps that gallery full. A bore that opens against its load fills from the prefill rail. P1 fills only chambers that push')
P_('3. STROKE IN THE POSES PACKAGE E RELEASES'); f_=lambda r,z,q=None:torques(l,r,np.clip(z,.77,2.63),0,0)[:2]
def need(base=None,stroke=None):
    kk=K['knee']; o=(kk['base_arm_m'],kk['stroke_m'])
    if base: kk['base_arm_m']=base
    H=[];N=[]
    for r,z in [(ALL[:,0]+a,ALL[:,1]+b) for a in (-.05,.05) for b in (-.15,.15)]+[(ALL[:,0],ALL[:,1]-.25)]: th,kn=f_(r,z); a_,b_=clen('hip',th),clen('knee',kn); H+=[np.nanmin(a_),np.nanmax(a_)]; N+=[np.nanmin(b_),np.nanmax(b_)]
    kk['base_arm_m'],kk['stroke_m']=o; return min(H),max(H),min(N),max(N)
th,kn=f_(ALL[:,0],ALL[:,1]); e=[clen('hip',th),clen('knee',kn)]; PN=dict(hip=(1.143,1.729),knee=(1.275,1.855)); h0,h1,k0,k1=need()
print(f"  {len(ALL)} stance poses from {len(PO)} manoeuvres, starts and stops included. Hip {e[0].min():.3f}-{e[0].max():.3f} m, knee {e[1].min():.3f}-{e[1].max():.3f} m"); print(f"  with 0.15 m rough ground, 0.05 m placing error and 0.25 m lift, inside the released height 0.77-2.63 m: hip {h0:.3f}-{h1:.3f} (cylinder {PN['hip'][0]}-{PN['hip'][1]}: {(h0-PN['hip'][0])*1e3:.0f} and {(PN['hip'][1]-h1)*1e3:.0f} mm to spare); knee {k0:.3f}-{k1:.3f} (cylinder {PN['knee'][0]}-{PN['knee'][1]}: {(k0-PN['knee'][0])*1e3:.0f} and {(PN['knee'][1]-k1)*1e3:.0f} mm)")
O['stroke']=dict(hip=[round(float(x),3) for x in (h0,h1)],knee=[round(float(x),3) for x in (k0,k1)],knee_E=[round(float(e[1].min()),3),round(float(e[1].max()),3)]); BN,SN=1.66,.64; _,_,n0,n1=need(BN); mid=(n0+n1)/2; lo,hi=mid-SN/2,mid+SN/2; O['knee_new']=dict(base_arm_m=BN,stroke_m=SN,need=[round(float(n0),3),round(float(n1),3)],pins=[round(float(lo),3),round(float(hi),3)],spare_mm=round(float((SN-(n1-n0))/2*1e3)),dead=round(float(lo-SN),3)); old=K['knee']['base_arm_m']
print(f"  CHANGE ASKED FOR: knee base pin {BN} m from the knee pin (now {old}), 0.34 m from the hip pin, and stroke {SN} m (now {K['knee']['stroke_m']}): needs {n0:.3f}-{n1:.3f}, cylinder {lo:.3f}-{hi:.3f} m, {O['knee_new']['spare_mm']} mm to spare at each end; closed dead length {lo-SN:.3f} m (now {PN['knee'][0]-K['knee']['stroke_m']:.3f}; reviewer's build-up needs 0.62). A longer stroke on the old pins would leave {k0-.01-(k1-k0+.02):.3f} m: too short")
print(f"  mass +{cyl_mass(220,SN)-cyl_mass(220,K['knee']['stroke_m']):.1f} kg a leg by the project rule"); O['knee_new']['kg']=round(float(cyl_mass(220,SN)-cyl_mass(220,K['knee']['stroke_m'])),1)
r_,d_,sg=[x.ravel() for x in np.meshgrid(np.linspace(1.3,1.87,7),np.linspace(1.02,2.38,17),[-1,0,1],indexing='ij')]; pq=[]
for b in (old,BN): K['knee']['base_arm_m']=b; t_,k_,_,_=torques(l,r_,d_,0,0); pq.append(float(np.nanmax(np.abs(stance_bar(t_,k_,250.5,sg*117.8,r_,d_)['knee']))))
K['knee']['base_arm_m']=old; O['knee_new']['dp_pct']=round((pq[1]/pq[0]-1)*100,1); print(f"  knee pressure over the W1 envelope changes by {(pq[1]/pq[0]-1)*100:+.1f} %")
G_=lambda r,z:[float(x[0]) for x in (lambda q:(clen('hip',q[0]),clen('knee',q[1])))(f_(np.array([r]),np.array([z])))]
print('  UNTIL THEN the software must refuse every foothold whose knee length, with the foot 0.15 m higher or lower, leaves 1.280-1.850 m. Shut corners:'); bar=[]
for z in (.77,.92,1.02,1.12,2.42,2.52,2.63):
    rr=np.arange(.95,2.03,.01); kk=np.array([G_(x,z)[1] for x in rr]); okk=rr[(kk>=1.280)&(kk<=1.850)]; bar.append((z,round(float(okk.min()),2),round(float(okk.max()),2))); print(f"    ankle {z:.2f} m below the hip pin: reach {okk.min():.2f}-{okk.max():.2f} m allowed")
O['barred']=bar; nb={k:float(((lambda q:(clen('knee',q[1])<1.280)|(clen('knee',q[1])>1.850))(f_(v[:,0],v[:,1]))).mean()) for k,v in PO.items()}; O['barred_now']=sum(x>0 for x in nb.values()); print(f"    manoeuvres with a planned pose already inside a shut corner: {O['barred_now']} of {len(nb)}")
P_('4. SINK IF THE GAIT COMPUTER OPENS EVERY SPOOL IN A MOVING STANCE (review C, M3)')
print('  in a moving stance leg both holding stages are open by command, so nothing but the trip stops this fault. Oil leaves through the restrictors; sink rate by power balance: load x speed = sum of pressure x flow')
Qf=lambda p,q:q*np.sqrt(np.maximum(p,0)/320)/6e4; O['sink']={}; X=ALL; th,kn=f_(X[:,0],X[:,1]); shut=.074; samp=.010
def vz(rod,kb=OR['knee_bore']):
    w=np.zeros(len(X))
    for s_ in np.linspace(-1,1,5):
        s=stance_bar(th,kn,X[:,2],s_*.36*X[:,2],X[:,0],X[:,1]); qr=Qf(-s['knee'],rod) if rod else .8/60*np.sqrt(np.maximum(-s['knee'],0)/16); w=np.maximum(w,(np.maximum(s['hip'],0)*Qf(s['hip'],OR['hip_pair'])+np.maximum(s['knee'],0)*Qf(s['knee'],kb)+np.maximum(-s['knee'],0)*qr)*1e5/X[:,2]/1e3)
    return w
a=vz(None); b=vz(OR['knee_rod']); O['sink']['rate_before']=round(float(a.max()*1e3)); O['sink']['rate']=round(float(b.max()*1e3)); O['sink']['p95']=round(float(np.percentile(b,95)*1e3))
print(f"  FOUND ON THE WAY: the knee rod had no restrictor. When the foot is pushed inward the knee hangs on its rod side, and four open spools would let the leg down at up to {a.max()*1e3:.0f} mm/s. The knee rod now has one: in stance its oil passes one stage B check with a restrictor; the two wide checks beside it open only with the swing pilot")
trip=3.; ts=trip/1e3/b.max(); sk=trip+b*(shut+samp)*1e3; O['sink']['mm']=round(float(sk.max()),1); O['sink']['mm_p95']=round(float(np.percentile(sk,95)),1); print(f"  now at most {b.max()*1e3:.0f} mm/s (95 % of poses under {np.percentile(b,95)*1e3:.0f}), hip and knee together, foot shear up to 0.36 of the load any way in the leg plane")
print(f"  motion trip at {trip:.0f} mm: seen after {ts*1e3:.0f} ms, angle signal {samp*1e3:.0f}, then package E's 74 ms: the body sinks {sk.max():.0f} mm at most, {np.percentile(sk,95):.0f} in 95 % of poses, on all legs opened"); 
v_=b.max(); dF=v_*math.sqrt(14.8e6*76500/8)/1e3; O['sink']['stop_kN']=round(dF); O['sink']['lean']=round(math.degrees(math.atan(sk.max()/1e3/6.8)),2); print(f"  catching the machine from {v_*1e3:.0f} mm/s adds about {dF:.0f} kN a leg (14.8 MN/m); if only one side sinks the machine leans {O['sink']['lean']} deg")
qs=.112; print(f"  if only a pressure trip worked, at package E's slowest {qs*1e3:.0f} ms: {b.max()*qs*1e3:.0f} mm. If all legs sink together the leg loads hardly change, so a pressure trip alone may never see it: the motion trip is needed")
P_('5. THE SAME FAULT SIDEWAYS: ALL YAW SPOOLS OPEN ON 25 DEG'); lev_=l['nominal_reach_m']+l['coxa_m']; ar_=K['yaw']['arm_m']/lev_; AY=A['yaw']+AN['yaw']; mm_=c_m=LD['machine']['weight_kN']*1e3/9.81; kt=json.load(open(HERE/'gait.json'))['kyaw']/lev_**2
def slip(ang,n=6,trip_v=.04,trip_x=.003,dly=.084,pr=304.,qr=250.):
    F=mm_*9.81*math.sin(math.radians(ang)); v=x=el=t=pk=0.; tr=xs=None; dt=1e-4; Fr=pr*1e5*AY*ar_
    while t<2:
        if tr is None and (v>trip_v or x>trip_x): tr=t
        R=0.
        if tr is not None and t>tr+dly:
            xs=x if xs is None else xs; el+=v*dt; p=kt*el/(AY*ar_)/1e5
            if p>pr: el=max(el-min(qr,(p-pr)/(pr*.12)*qr)/6e4/AY/ar_*dt,Fr/kt)
            R=n*kt*el+.1*math.sqrt(n*kt*mm_)*v; pk=max(pk,kt*el)
            if v<0: break
        v+=(F-R)/mm_*dt; x+=v*dt; t+=dt
    return xs*1e3,x*1e3,pk/(AY*ar_)/1e5,n*pk/(mm_*9.81)
O['slip']={}
for a_ in (10,25): s_=slip(a_); O['slip'][a_]=[round(float(v),2) for v in s_]; arm_=s_[3]*2.11/math.cos(math.radians(a_)); O['slip'][a_].append(round(arm_,2)); print(f"  {a_} deg, six feet down, no resistance at all: trip at 40 mm/s, all yaw stages shut 84 ms later; the body has slipped {s_[0]:.0f} mm, then swings on the oil springs to {s_[1]:.0f} mm; peak {s_[2]:.0f} bar (mean of the legs, relief 304 or more), force along the slope {s_[3]:.2f} x weight, which needs {arm_:.2f} m of support downhill")
print('  a rigid mass on six oil springs; feet may slide first if friction is below that force over the weight on the slope. Restrictors do not help: the machine is still speeding up when the valves shut, and on the level they would cost 70 kW or more of engine power (calc_gait.py section 11). So the yaw ports have none')
json.dump(O,open(HERE/'leg.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s')
