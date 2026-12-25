"""Package B, part 11: pressing a landed foot down at 116 l/min on 25 deg instead of 172 (package E, repair 3): time until the next leg may lift, speed against R07 at 76.5, 78 and 80 t, and what brings the margin back. Run calc_leg.py and calc_hold.py first. Writes slope_land.json. About 50 s."""
import json,time,math; import calc_gait as G; from calc_gait import *
t0=time.time(); O={}; TW=1-B['lim_tol']; BASE=dict(B); W0=G.W; HO=json.load(open(HERE/'hold.json')); po=HO['pf']['NG40'][1]; qor=lambda d,dp: .62*math.pi/4*(d*1e-3)**2*math.sqrt(2*dp*1e5/870)*6e4; A2=2*A['hip']
def land(q,m,give):
    """s from contact to the start of the watch, worst of 12 poses, 130 kN at 80 t scaled with the mass: seat 0.02, press, shut 0.055, hold 0.05"""
    w=0.
    for r_ in (1.3,1.5,1.7,1.87):
        for h_ in (1.13,1.53,1.93):
            N=130.*m/80; z=N*1e3/B['foot_k']+give; a_,b_=[torques(l,np.array([r_]),np.array([x]),0,0)[:2] for x in (h_,h_+z)]; dh,dk=[float(clen(k,b_[i])[0]-clen(k,a_[i])[0]) for i,k in enumerate(('hip','knee'))]; ph=float(stance_bar(np.asarray(a_[0]),np.asarray(a_[1]),N,0.,r_,h_)['hip'][0])
            w=max(w,(A2*dh+(A2*.28+.006)*max(ph,0)*1e5/1.2e9)*6e4/q/TW,AN['knee']*max(dk,0)*6e4/49/TW)
    return .02+w+.055+.05
def ready(q,m,sg,noz,give):
    """s until the next leg may lift: during the 0.07 s watch it already lets its load down through its hip limiter until the prefill valves can open; noz: their pilot nozzle, mm"""
    G.W=m*g; u=unload(gait('slope',.10,sgn=sg)); return land(q,m,give)+max(.07,max(.04,u[0]*(u[3]-po)/(u[3]-30))+2*2.2e-3/qor(noz,121)*60)
def case(nm,m=80.,q=116.,noz=1.2,give=.012,stride=1.,lift=None):
    o=[]; kw=dict(stride=stride)
    for sg in (1,-1): B.update(BASE); B['lift']=lift or BASE['lift']; T=ready(q,m,sg,noz,give); B['tt_slope']=math.ceil(T*100-1e-6)/100; o+=[round(T,3),vmax('slope',sgn=sg,**kw)]
    B.clear(); B.update(BASE); G.W=W0; O[nm]=dict(ready=[o[0],o[2]],speed=[o[1],o[3]]); lo=min(o[1],o[3]); print(f"  {nm}: next leg after {o[0]:.2f} up / {o[2]:.2f} s down; {o[1]:.3f} up / {o[3]:.3f} m/s down -> {'pass, %.0f %%'%((lo/.10-1)*100) if lo>=.10 else 'FAILS'}",flush=True)
P_('1. PRESS-DOWN 170 AGAINST 116 l/min, stride 1.0 m, ground gives 12 mm, maker\'s 0.8 mm nozzle; R07 needs 0.10 m/s')
for m in (76.5,78.,80.): case(f'{m:g} t, 172 l/min, 0.8 mm',m,172.,.8); case(f'{m:g} t, 116 l/min, 0.8 mm',m,116.,.8)
P_('2. CHOSEN: 116 l/min and a 1.2 mm pilot nozzle in the prefill valves')
for m in (76.5,78.,80.): case(f'{m:g} t, chosen',m)
P_('3. SOFT GROUND, 27 mm')
case('80 t, chosen, 27 mm',give=.027); case('76.5 t, chosen, 27 mm',76.5,give=.027); case('80 t, 172 l/min, 1.2 mm, 27 mm',q=172.,give=.027); case('80 t, chosen, 27 mm, stride 1.1 m',give=.027,stride=1.1)
P_('4. OTHER WAYS, 80 t, 0.8 mm nozzle'); case('foot lift 0.20 m, not 0.25',noz=.8,lift=.20); case('stride 1.1 m',noz=.8,stride=1.1)
print("  pressing before contact gains nothing: until contact the bores fill from the prefill ring anyway, and the oil that takes the time is what the ground and the leg give under load, after contact")
P_('5. PRESSURE LEFT FOR THE SECOND CAP STAGE IN SERIES')
for nm,q,N,rail,PS in (('level',172.,103.,175.,((1.6,H0),)),('25 deg',116.,130.,185.,[(r_,h_) for r_ in (1.3,1.5,1.7,1.87) for h_ in (1.13,1.53,1.93)])):
    q=q*1.09; pb=max(float(stance_bar(*[np.asarray(x) for x in torques(l,np.array([r_]),np.array([h_]),0,0)[:2]],N,0.,r_,h_)['hip'][0]) for r_,h_ in PS); q5=q; ls=B['dp_sec']*(q5/200)**2+8*(q5/640)**2+7*(q5/400)**2+20*(q5/2/300)**2+10*(q5/300)**2+3*(q5/250)**2; O['p '+nm]=[round(pb),round(ls),round(rail-pb-ls)]
    print(f"  {nm}, {N:.0f} kN: hip bore at most {pb:.0f} bar at the end, lines and valves {ls:.0f}; of {rail:.0f} bar in the dipped rail {rail-pb-ls:.0f} are left; two stages need 40 (they start to control at 18 to 20 bar each) -> {'pass' if rail-pb-ls>=40 else 'FAILS'}")
P_('6. V3 CAPS AT BOTH ENDS OF THE MAKER\'S +/-10 %'); LO,HI=88*.9+28*.95,88*1.1+28*1.05; LL,LH=88*.9+56*.95+28*.95,88*1.1+56*1.05+28*1.05; O['ends']=dict(slope=[round(LO,1),round(HI,1)],level=[round(LL,1),round(LH,1)])
print(f"  FAR1-16 is 88 l/min +/-10 % (maker's sheet), the hip pair and the 56 l/min cap +/-5 % (bench): slopes {LO:.0f} to {HI:.0f} l/min, level {LL:.0f} to {LH:.0f}. Package E ran 116 and 172 with 5 %: it must run {HI:.0f} and {LH:.0f}")
for m in (76.5,78.,80.): case(f'{m:g} t, caps -10 %: {LO:.0f} l/min',m,LO/TW); case(f'{m:g} t, caps +10 %: {HI:.0f} l/min',m,HI/TW)
case(f'80 t, caps -10 %, 27 mm',q=LO/TW,give=.027)
w=json.load(open(HERE/'leg.json'))['land_knee']['level 12']
for nm,q in (('nominal -5 %',172*TW),('caps -10 %',LL),('caps +10 %',LH)):
    t_=max(w[7]/q,w[8]/(49*TW))*60; B.update(BASE); base_t=max(w[7]/(172*TW),w[8]/(49*TW))*60; B['tt_level']=BASE['tt_level']+max(0,t_-base_t); G.W=80*g; v_=vmax('level'); B.clear(); B.update(BASE); G.W=W0; O['level '+nm]=[round(t_,3),round(v_,3)]; print(f"  level, 80 t, {nm} ({q:.0f} l/min): foot pressed in {t_:.3f} s; {v_:.3f} m/s of 0.25 needed")
json.dump(O,open(HERE/'slope_land.json','w'),indent=1,default=float); print(f'\nrun time {time.time()-t0:.0f} s, processor {time.process_time():.0f} s')
