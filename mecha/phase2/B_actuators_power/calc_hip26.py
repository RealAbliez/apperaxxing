"""Package B, part 10: package E's hip limiter of 26 l/min instead of 38 (CR-E30, D-43 provisional) and press-down of 230 l/min on the level (CR-E31). Run calc_gait.py, calc_hold.py and calc_80t.py first. Writes hip26.json. About 40 s."""
import json,time,math; import calc_gait as G; from calc_gait import *
t0=time.time(); O={}; TW=1-B['lim_tol']; qor=lambda d,dp: .62*math.pi/4*(d*1e-3)**2*math.sqrt(2*dp*1e5/870)*6e4; LG=json.load(open(HERE/'leg.json')); GJ=json.load(open(HERE/'gait.json')); HO=json.load(open(HERE/'hold.json')); W0=G.W; BASE=dict(B)
def lims(h): return {k:{**x,'hip':h} for k,x in BASE['lim'].items()}
P_('1. SPEED LIMITS FROM POWER, RAILS, SWING AND LIMITERS, no height correction, m/s'); O['power']={}
for m in (76.5,80.):
    for h in (38.,26.):
        G.W=m*g; B.update(BASE); B['lim']=lims(h); L=[vmax('level'),vmax('slope'),vmax('slope',sgn=-1)]; B['f_level']=math.sin(math.radians(10))+f.C['walk_accel_g']; L.append(vmax('level')); a=balance('level',.25); B['f_level']=BASE['f_level']; r=[balance('level',.25),balance('slope',.10),balance('slope',.10,sgn=-1)]
        O['power'][f'{m:g} t, hip {h:.0f}']=dict(vmax=L,kw=[round(x['shaft']) for x in r]+[round(a['shaft'])],share=[round(x['lim_share'],2) for x in r],rail=[round(x['hp_rail']) for x in r]+[round(a['hp_rail'])],use=[round(x['lim_flow']['hip'],1) for x in r]); print(f"  {m:g} t, hip {h:.0f}: level {L[0]:.3f}, 25 deg up {L[1]:.3f}, down {L[2]:.3f}, 10 deg up in pairs {L[3]:.3f}; at 0.25 / 0.10 / 0.10 / 10 deg 0.25: engine {' / '.join(str(round(x['shaft'])) for x in (*r,a))} kW of {.95*ENG:.0f}; stance rail {' / '.join(str(round(x['hp_rail'])) for x in (*r,a))} bar; hip pair uses {' / '.join(format(x['lim_flow']['hip'],'.1f') for x in (*r,a))} of {h*TW:.1f} l/min",flush=True)
B.clear(); B.update(BASE); G.W=W0
print('  10 deg: the level gait with the climbing force of 10 deg + 0.05 g; the 5 deg of body tilt left is in part 2, not here')
# ---------------------------------------------------------------- limiters alone, any direction, with height correction
def vlim(set_,h,S,d,tilt=0.,az=0.,trim=0.,ups=0.,noyaw=False,n=81):
    """highest body speed (m/s) in direction d (rad, 0 = ahead) at which every standing leg can still be raised or lowered at `trim` m/s inside its limiters (-5 %). Ground rises toward az at `tilt` left after the body has levelled; body held `ups` uphill. The 0.05 s next to lift and landing are left out"""
    LM=lims(h)[set_]; q6=TW/6e4; hi=dict(hip=(LM['hip']*q6/2/A['hip'],)*2,knee=(min(LM['knee_in']/A['knee'],LM['knee_rod']/AN['knee'])*q6,LM['knee_out']/A['knee']*q6),yaw=(LM['yaw']*q6/A['yaw'],)*2); s=np.linspace(-.47,.47,n)*S; b=9.; who=''
    u=np.array([math.cos(d),math.sin(d)]); ug=np.array([math.cos(az),math.sin(az)]); tg=math.tan(math.radians(tilt))
    def cy(i,s,dz):
        sd=math.copysign(1,FEET[i][1]); x=SHIFT-s*u[0]-ups*ug[0]; y=sd*Y0-s*u[1]-ups*ug[1]; X=FEET[i][0]+x-SHIFT; Yb=FEET[i][1]+(y-sd*Y0); hh=H0+dz-(X*ug[0]+Yb*ug[1])*tg; r=np.hypot(x,y)-l['coxa_m']; th,kn=torques(l,r,hh,0,0)[:2]; return dict(hip=clen('hip',th),knee=clen('knee',kn),yaw=np.arctan2(x,y*sd)*K['yaw']['arm_m'])
    for i in FEET:
        e=.002; a,b_=cy(i,s+e,0.),cy(i,s-e,0.); z1,z2=cy(i,s,e+0*s),cy(i,s,-e+0*s)
        for k in ('hip','knee','yaw'):
            if noyaw and k=='yaw': continue
            Ls=(a[k]-b_[k])/2/e; Lz=(z1[k]-z2[k])/2/e
            for sg in ((1,-1) if trim else (0,)):
                room=np.where(Ls>0,hi[k][0]-Lz*trim*sg,hi[k][1]+Lz*trim*sg); v=np.where(np.abs(Ls)>1e-6,room/np.maximum(np.abs(Ls),1e-6),9.); j=float(v.min())
                if j<b: b,who=j,k
    return b,who
P_('2. LIMITERS ALONE, WORST LEG AND SLOPE DIRECTION, m/s, with free height correction of 0 / 5 / 10 / 15 mm/s'); O['lim']={}
AZ=[math.radians(45*i) for i in range(8)]
CASE=(('level ahead','level',B['stride_level'],0.,0.,(0.,),0.),('10 deg ahead, any slope direction','level',B['stride_level'],0.,5.,AZ,0.),('10 deg ahead, body kept parallel to the ground','level',B['stride_level'],0.,0.,(0.,),0.),('10 deg straight up or down','level',B['stride_level'],0.,5.,(0.,math.pi),0.),('25 deg ahead, any slope direction','slope',c['gait']['stride_m'],0.,5.,AZ,UPS),('25 deg straight up or down','slope',c['gait']['stride_m'],0.,5.,(0.,math.pi),UPS),('level sideways','level',.5,math.pi/2,0.,(0.,),0.),('10 deg sideways','level',.5,math.pi/2,5.,AZ,0.),('25 deg sideways','slope',.5,math.pi/2,5.,AZ,UPS))
for nm,st,S,d,tl,az,up in CASE:
    for h in (38.,26.):
        x=[min(vlim(st,h,S,d,tl,a,t/1e3,up) for a in az) for t in (0,5,10,15)]; O['lim'][f'{nm}, hip {h:.0f}']=[round(y[0],3) for y in x]; print(f"  {nm}, hip {h:.0f}: {' / '.join(format(y[0],'.3f') for y in x)}, set by {' / '.join(y[1] for y in x)}")
print('  package E, hip 26, 0 / 5 mm/s (its body moves along its own plane, so on a slope where it is levelled by 5 deg the climb against the ground, v x tan 5 deg = 22 mm/s at 0.25, is missing): level 0.271 / 0.259, 10 deg 0.247 / 0.239, 25 deg 0.127 / 0.119; sideways 10 deg 0.053 / 0.042, 25 deg 0.042 / 0.033 (gate_results.json; its poses also move the body sideways over the feet)')
P_('3. HEIGHT CORRECTION LEFT AT A GIVEN SPEED, mm/s'); O['trim']={}
def room(st,h,S,d,tl,az,up,v):
    lo,hi_=0.,.06
    if min(vlim(st,h,S,d,tl,a,0.,up)[0] for a in az)<v: return -1.
    while hi_-lo>2e-4: m=(lo+hi_)/2; lo,hi_=(m,hi_) if min(vlim(st,h,S,d,tl,a,m,up)[0] for a in az)>=v else (lo,m)
    return lo*1e3
for (nm,st,S,d,tl,az,up),vs in zip(CASE,((.25,.26,.275),(.25,.12,.115),(.25,),(.25,.14),(.10,.11,.112),(.10,.11,.112),(.06,),(.05,.04),(.046,.04,.03))):
    for v in vs: x=[room(st,h,S,d,tl,az,up,v) for h in (38.,26.)]; O['trim'][f'{nm} {v}']=[round(y,1) for y in x]; print(f"  {nm} at {v:.3f} m/s: hip 38 {x[0]:.1f}, hip 26 {x[1]:.1f}"+(' (-1: the limiter cannot even follow the walk)' if min(x)<0 else '')+f" of 5 needed: {'pass' if x[1]>=5 else 'FAILS'}")
P_('4. SIDESTEP WITH SWING TIME'); sd=O['side']=dict(swing=round(sidestep()[1],4)); print(f"  25 deg: swing and landing times alone allow {sd['swing']:.3f} m/s; with hip 26 and 5 mm/s of height correction {min(sd['swing'],O['lim']['25 deg sideways, hip 26'][1]):.3f}")
P_('5. SWING, UNLOADING AND LANDING TIMES'); O['time']={}
print('  Swing: bores fill through the prefill valves and rods are driven behind the limiters, so swing times do not change (0.76 s level, 0.82 s on 25 deg). Pressing down goes through V3: 0.35 / 0.38 s at 12 mm of give stay')
for m in (76.5,80.):
    G.W=m*g; B['lim']=lims(26.)
    for nm,kd,v,sg,key in (('level','level',.25,1,'level'),('25 deg up','slope',.10,1,'25 deg up'),('25 deg down','slope',.10,-1,'25 deg down')):
        Gt=gait(kd,v,sgn=sg); po=HO['pf']['NG40'][1]; sq=LG['land_time']['12'][0 if kd=='level' else 1]-.07; R_=[]
        for h in (38.,26.): B['lim']=lims(h); u=unload(Gt); p0=u[3]; t=max(.04,u[0]*(p0-po)/(p0-30))+2*2.2e-3/qor(.8,121)*60; R_+=[u[0],sq+max(t,.07)]
        u38,T38,u26,T=R_; O['time'][f'{m:g} t {nm}']=[round(x,3) for x in R_]; print(f"  {m:g} t, {nm}: unloading to 30 bar through the hip limiter {u26:.2f} s (hip 38: {u38:.2f}); next leg ready after {T:.3f} s of {B['tt_level']:.2f} (hip 38: {T38:.3f}): {'pass' if T<=B['tt_level'] else 'FAILS'}")
O['tt56']={}
for m in (76.5,80.): G.W=m*g; B['lim']=lims(26.); B['tt_slope']=.56; x=[vmax('slope'),vmax('slope',sgn=-1)]; O['tt56'][f'{m:g} t']=x; print(f"  {m:g} t with 0.56 s of transfer on slopes: {x[0]:.3f} up, {x[1]:.3f} down m/s")
B.clear(); B.update(BASE); G.W=W0
print(f"  V3 fails to open: the leg loads at 26, not 38 l/min: {LG['land_knee']['level 12'][7]/(26*TW)*60:.1f} s instead of {LG['land_knee']['level 12'][7]/(38*TW)*60:.1f} for the hip bores. The landing test runs out of time either way and the machine stops standing")
P_('6. LIMITER STUCK WIDE OPEN'); O['open']={}
for nm,q,dp,n in (('one FCDB at 38',38.,14.,1),('one FCDB at 26',26.,14.,1),('one Danfoss 2CFRC60 at 26, curve too coarse, 14 assumed',26.,14.,1),('two Danfoss FR5-10 side by side, 13 each, one jammed',12.9,10.,2)):
    x=q*math.sqrt(216/dp)+(n-1)*q; O['open'][nm]=round(x); print(f"  {nm}: {x:.0f} l/min at 216 bar, if the pressure drop at the start of control ({dp:.0f} bar) is all in the fixed orifice")
P_('7. PRESS-DOWN 230 l/min ON THE LEVEL'); O['press']={}
r=balance('level',.25); n=r['Gt']['n']; dt=.002; vol=LG['land_knee']; PM=.95*B['p2_vg']*B['rpm']; pr=r['hp_rail']; pn=r['p_stance']; Qs=r['HPn']; q2k=(r['kw_swing'])/B['eta_pump']; free=.95*ENG-c['drive']['aux_kW']-B['kw_p3']-q2k; PP=min(PM,free*B['eta_pump']*600/pr); print(f"  stance walking flow {Qs.mean():.0f} mean, {Qs.max():.0f} peak l/min at {pr:.0f} bar, {pn:.0f} needed; P1 can give {PM:.0f}, or {PP:.0f} inside 95 % engine power")
def dip(q,V,lag,V0=20.,p0=150.,ff=0.,cap=None):
    """lowest stance rail pressure while two feet take V litres each at q l/min (+5 %) with the highest walking flow; P1 answers with first-order lag, told `ff` s ahead"""
    Vg=V0*((p0+1)/(pr+1))**(1/1.3); qb=float(Qs.max())*1.05; qp=qb; t=-ff; lo=pr; T=V/(q*1.05)*60; cap=cap or PP
    while t<T+.3:
        d=2*q*1.05 if 0<=t<T else 0.; p=(p0+1)*(V0/min(Vg,V0*.999))**1.3-1; want=qb+2*q*1.05 if t<T else qb; want=min(max(want+(pr-p)*20,0),cap) if p<=pr+1 else qb*.5; qp+=(want-qp)*dt/max(lag,dt); Vg+=(qb+d-qp)*dt/60; lo=min(lo,p); t+=dt
    return lo
for q in (170.,230.):
    for gv in (0,12,27):
        w=vol[f'level {gv}']; Vh,Vr=w[7],w[8]; t=max(Vh/(q*TW),Vr/(49*TW))*60; tt=.02+t+.055+.05+.07; d=[dip(q,Vh,lag,ff=ff) for lag,ff in ((9e9,0.),(.15,0.),(.15,.15),(.05,.05))]; O['press'][f'{q:.0f}, give {gv} mm']=[round(tt,3)]+[round(x) for x in d]; print(f"  {q:.0f} l/min, ground gives {gv} mm: hip {Vh/(q*TW)*60:.3f} s, knee rod {Vr/(49*TW)*60:.3f} s, ready after {tt:.2f} s; stance rail falls from {pr:.0f} to {d[0]:.0f} bar if P1 does not react, {d[1]:.0f} with 0.15 s lag, {d[2]:.0f} if told 0.15 s ahead, {d[3]:.0f} with 0.05 s lag; {pn:.0f} needed")
print('  with a larger AC1:',{V0:round(dip(230.,vol['level 27'][7],.15,V0=V0)) for V0 in (20.,32.,50.)},'bar at 230 l/min, 27 mm, 0.15 s lag'); O['ac1']={V0:round(dip(230.,vol['level 27'][7],.15,V0=V0)) for V0 in (20.,32.,50.)}
q=230*1.05; ls=dict(spool=B['dp_sec']*(q/200)**2,V1=8*(q/640)**2,V3=7*(q/400)**2,checks=2*10*(q/2/300)**2,hose=3*(q/250)**2); O['loss230']={k:round(x,1) for k,x in ls.items()}; print(f"  pressure lost at {q:.0f} l/min: "+', '.join(f'{k} {x:.1f}' for k,x in ls.items())+f" = {sum(ls.values()):.0f} bar; spool at {q/200*100:.0f} % of its rating (150 allowed)")
wide=200*math.sqrt((pr-80)/(16+(8/640**2+7/400**2)*200**2)); O['v3wide']=round(wide); print(f"  WHAT CAPS V3? In the circuit up to repair 5 nothing but the spool. V3 is a plain seat valve: with the hip spool jammed fully open and 80 bar in the bore the leg would take about {wide:.0f} l/min, not 170. Package E's fault runs assume a hard 170 (+5 %) and already fail at 200 on 25 deg. FIX, adopted: two Danfoss FAR1-16 (3.8-114 l/min, 350 bar, S-B45) side by side at 72 l/min in series with V3: 144 + 26 = 170. For 230 on the level a third at 60 l/min, opened only by LV1 and LV2")
json.dump(O,open(HERE/'hip26.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s, processor {time.process_time():.0f} s')
