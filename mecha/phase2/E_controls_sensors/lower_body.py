"""Package E, addendum 1, items 1 and 3a: body carried lower and further uphill on slopes; which mass can walk. Same model and limits as gait_starts.py (every manoeuvre from a square stop to a square stop, 24 slope directions, 0.05 g, 0.05 m centre-of-mass error).
Centre of mass: package D's latest roll frame of 5.3 t (D-48, frame_study.json '107 t'), no ballast, same for every mass; package I's two-arm machine as a check. Loads go with the mass, margins do not, so each case gives the highest mass directly: 373 kN after a leg loss, 263 kN walking (with 1.3).
'low' = body lowered straight down by that much. All at the lean trip (21 deg) and with the uphill shift 0.04 m short, as filed. Writes lower_body_results.json. About 5 minutes, one thread"""
import sys,json,time,io,contextlib,warnings; warnings.filterwarnings('ignore'); import numpy as np, gait_check as G, gait_starts as S; from gait_check import *; import fault_model as FM
O={}; FS=json.load(open(HERE.parent/'D_cockpit_safety/frame_study.json')); CGD=FS['107 t']['stab']['with frame']['centre']; CGI=[.18,0.,2.27]; M0=(G.CG.copy(),G.W,G.XR,G.PLAN,G.LEV,G.ACC); REF=80.
def setm(cg=CGD,m=REF): G.CG=np.array(cg,float); G.W=m*9.81; S.W=G.W; S.CG=G.CG; dl=float(G.CG[0]-M0[0][0]); G.XR=M0[2]+dl; return dl
def cl(j,r,h): th,kn,_,_=torques(l,r,h,1.,0.); return cyl(j,th,kn)
def spare(P):
    """mm of stroke left at the worst end, with 0.15 m of rough ground and 0.05 m of placing error; share of poses where either stroke runs out"""
    r,h=np.concatenate([np.c_[p['re'],p['de']] for p in P]).T; lo=1e9; b=np.zeros(len(r),bool)
    for a in (-.05,0,.05):
        for d in (-.15,0,.15):
            for j in CYL: x=cl(j,r+a,h+d); s=np.minimum(x-LIM[j][0],LIM[j][1]-x); s=np.where(np.isfinite(s),s,-1); lo=min(lo,s.min()); b|=s<0
    return round(float(lo)*1e3),round(float(h.min()),2),round(float(b.mean()),4)
def case(nm,sims,wind=0.,geo=False):
    G.ACC=M0[5]+(S.gust(wind)[1] if wind else 0.); G.Sim.rec=[] if geo else None
    with contextlib.redirect_stdout(io.StringIO()): S.rec(nm,sims(),(0.,))
    r=S.RES_[nm]; G.ACC=M0[5]; m=min(REF*373/r['foot_leg_lost_kN'],REF*263/r['foot_walking_kN']); o=dict(lost_leg_margin_m=r['leg_lost'],controller_lost_m=r['controller_lost'],kN_per_t=[round(r['foot_walking_kN']/REF,3),round(r['foot_leg_lost_kN']/REF,3)],kN_at_76p5_78_80=[round(r['foot_leg_lost_kN']*x/REF) for x in (76.5,78,80)],mass_limit_t=round(m,1),bar_walking=r['bar_walking'],hip_bar_lost=r['hip_leg_lost_pose'],hip_bar_if_373_on_any_foot=r['hip_if_W4_on_any_foot'],yaw=r['yaw'],belly_m=min(r['belly_ballast_m']),fails=[x for x in r['fails'] if 'foot' not in x])
    if geo: s=spare(G.Sim.rec); G.Sim.rec=None; o.update(stroke_spare_mm=s[0],lowest_hip_over_ankle_m=s[1],poses_out_of_stroke=s[2])
    if r['leg_lost']<0: o['mass_limit_t']=0.
    O[nm]=o; print(f"{nm:78s} lost {o['lost_leg_margin_m']:.3f} m, {o['kN_at_76p5_78_80']} kN, up to {o['mass_limit_t']} t, belly {o['belly_m']}, yaw {o['yaw']}, stroke {o.get('stroke_spare_mm')}, hip {o['hip_bar_if_373_on_any_foot']} {o['fails']}",flush=True); return o
NAMES={0:'ahead',2:'sideways',4:'turning',6:'curve'}
def man(i,sh,low,dl,deg=25,az=S.A24): _,kw,o,side=S.MAN[i]; return lambda: S.run(kw,o,sh,deg,az,shift=G.SH+dl,up=-low)
def steps(sh,up,dl,sr=.8): return lambda: [((a,y0,s),Sim(Terr(slope(a),s*STEP,(0,1),y0),walk(sr,8,ramp=8,end=24),WAVE,up=up,sway=sh,start=True,end=24,shift=G.SH+dl).run(24,(0,1.))) for a in range(0,360,45) for y0 in (0,1.5) for s in (1,-1)]
def across(sh,up,dl): return lambda: [((a,s),cross(a,0,s,up=up,sway=sh,shift=G.SH+dl)) for a in (0,90,180,270) for s in (1,-1)]
def crest(sh,up,dl): return lambda: [((k,x0,d),Sim(Terr((S.g25,0),kind=k),walk(.8,8,0,0 if d>0 else math.pi,(x0,0),ramp=8,end=24),WAVE,start=True,end=24,sway=sh,up=up,shift=G.SH+dl).run(24,(0,1.))) for k in ('toe','crest') for x0 in (-6,-3,0,3) for d in (1,-1)]
def heading(t): print(t,flush=True)
if __name__=='__main__':
    t0=time.time(); G.LEV=rd(25-TRIP); dl=setm()
    heading('A Lowering alone, and package I\'s way of lowering: square to the body, which also moves the mass uphill by 0.3 sin 25 = 0.127 m')
    for low,sh,t in ((0,.16,'normal height, uphill 0.20 as filed'),(.3,.16,'0.3 m lower straight down, uphill 0.20'),(.27,.16+.127,'0.3 m lower square to the body (= 0.27 m down and 0.127 m further uphill)'),(0,.16+.127,'normal height, the same 0.127 m further uphill')):
        for i in (0,2): case(f'25 deg, {NAMES[i]}, {t}',man(i,sh,low,dl),geo=True)
    heading('B Chosen setting: uphill 0.30 m, trips at 0.26 and 0.34; normal height ahead, astern and in curves, 0.17 m higher sideways and turning')
    LOW={0:0,1:0,2:-.17,3:-.17,4:-.17,5:-.17,6:0,7:0}
    for sh in (.26,.34):
        for i in range(8): case(f'25 deg, chosen setting, shift trip {sh:.2f}, {S.MAN[i][0]}',man(i,sh,LOW[i],dl),geo=True)
    dl=setm(CGI)
    for i in (0,2): case(f'25 deg, chosen setting, shift trip 0.26, {NAMES[i]}, centre of mass of package I with two arms',man(i,.26,LOW[i],dl))
    dl=setm()
    heading('C Steps, toe and crest, body 0.2 m raised')
    for sh in (.26,.34): case(f'25 deg, along a 0.5 m step, stride 0.6 m, uphill 0.30 (trip {sh:.2f})',steps(sh,.2,dl,.6),geo=True)
    for sh in (.14,.22): case(f'25 deg, across a 0.5 m step, uphill 0.18 (trip {sh:.2f})',across(sh,.2,dl),geo=True)
    for sh in (.26,.34): case(f'25 deg, across toe and crest, uphill 0.30 (trip {sh:.2f})',crest(sh,.2,dl),geo=True)
    case('25 deg, along a 0.5 m step, stride 0.6 m, body not raised, uphill 0.30 (trip 0.34), rejected',steps(.34,0,dl,.6),geo=True)
    for v in (15,20,22): case(f'25 deg, along a 0.5 m step, stride 0.6 m, uphill 0.30 (trip 0.26), wind {v} m/s',steps(.26,.2,dl,.6),wind=v)
    case('25 deg, across a 0.5 m step, uphill 0.18 (trip 0.14), wind 22 m/s',across(.14,.2,dl),wind=22)
    heading('D Wind, chosen setting, worst manoeuvre (ahead)')
    for m in (76.5,78.,80.):
        REF=m; dl=setm(CGD,m); lim=None
        for v in range(8,27):
            o=case(f'25 deg, chosen setting, trip 0.26, ahead, {m} t, wind {v} m/s',man(0,.26,0,dl),wind=v)
            if o['mass_limit_t']<m: break
            lim=v
        O[f'wind limit {m} t']=dict(ms=lim); print('   wind limit',m,'t:',lim,'m/s')
    REF=80.; dl=setm()
    heading('E From which slope: uphill 0.20 (trip 0.16), normal height; the body is 1 deg short of its 5 deg of levelling')
    for deg in (10,14,16,18,20,22,25):
        for i in (0,): case(f'{deg} deg, uphill 0.20 (trip 0.16), normal height, ahead',man(i,.16,0,dl,deg),geo=False); case(f'{deg} deg, uphill 0.20 (trip 0.16), normal height, ahead, wind 20 m/s',man(i,.16,0,dl,deg),wind=20)
    json.dump(O,open(HERE/'lower_body_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
