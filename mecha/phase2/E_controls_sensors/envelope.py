"""Package E: released leg pose envelope for package B (cylinder sizing). Replays every released manoeuvre of gait_starts.py and gait_check.py, normal and at the 21 deg lean trip, with the setting of repair 2 and the slope setting of repair 3, and lists
by ankle height which reach is used, the hip and knee pin-to-pin lengths and the pressures at the leg-loss loads (settled 356, peak 463 kN). Then the rule the software enforces: what the strokes and
the 280 bar limit allow. Heights are ankle below hip joint in body axes. Writes pose_envelope.csv, pose_envelope_poses.csv and envelope_results.json. About 40 s"""
import json,time,csv; import gait_check as G; import gait_starts as S; from gait_check import *
t0=time.time(); ROUGH,PLACE,END=.15,.05,.005; F4_,FPK=356.,463.; O={}; ALLP=[]
def cl(j,r,h): th,kn,_,_=torques(l,r,h,1.,0.); return cyl(j,th,kn)
def pr(r,h,N,tl): th,kn,a,b=torques(l,r,h,N,tl*N); return bar(CYL['hip'],th,kn,a),bar(CYL['knee'],th,kn,b)
def take(nm,sims):
    G.Sim.rec=[]; sims(); q=[]
    for r in G.Sim.rec:
        e=r['d']/np.hypot(r['d'][:,0],r['d'][:,1])[:,None]; fz=r['R'][2]; q.append(np.c_[r['re'],r['de'],(e@fz[:2])/fz[2]])
    G.Sim.rec=None; ALLP.append((nm,np.concatenate(q)))
def allm():
    for tag,lev,hi,lo in (('',LEV,SHW[0],SHL[0]),('T ',rd(25-TRIP),SHW[1],SHL[1])):
        G.LEV=lev; lin=S.lean_in(hi,lo,24)
        for nm,kw,o,side in S.MAN: take(tag+nm,lambda: S.run(kw,o,hi if side else lin,az=range(0,360,15)))
        take(tag+'toe, crest, 0.5 m step along',lambda: ([Sim(Terr((S.g25,0),kind=k),walk(.8,8,0,0 if d>0 else math.pi,(x0,0),ramp=8,end=24),WAVE,start=True,end=24,sway=lin,up=.1).run(24,(0,1.)) for k in ('toe','crest') for x0 in (-6,-3,0,3) for d in (1,-1)],
            [Sim(Terr((S.g25,0),kind=k),walk(.8,8,0,d*math.pi/2,(y0,0),ramp=8,end=24),WAVE,start=True,end=24,sway=lin,up=.1).run(24,(0,1.)) for k in ('toe','crest') for y0 in (-1.5,1.5) for d in (1,-1)],
            [Sim(Terr(slope(a),s_*STEP,(0,1),y0),walk(.8,8,ramp=8,end=24),WAVE,up=.1,sway=lin,start=True,end=24).run(24,(0,1.)) for a in range(0,360,45) for y0 in (0,1.5) for s_ in (1,-1)]))
        take(tag+'0.5 m step on 25 deg',lambda: [cross(a,0,s_,up=.1,sway=SHL[0] if not tag else SHL[1],shift=SH) for a in (0,90,180,270) for s_ in (1,-1)])
    G.LEV=LEV
    for dg in (0,10): take(f'pairs, {dg} deg',lambda: sum((S.run(kw_,o_,0.,dg,range(0,360,30),n=12,r=4) for kw_,o_ in ((dict(stride=G.STRL,N=4),PAIR),(dict(stride=G.STRL,N=4,dirn=math.pi),PAIR[::-1]),(dict(stride=.5,dirn=rd(90),N=4),PAIR),(dict(stride=.5,dirn=rd(-90),N=4),PAIR),(dict(stride=0,turn=rd(6),N=4),PAIR),(dict(stride=0,turn=-rd(6),N=4),PAIR))),[]))
    take('0.5 m step, level',lambda: [cross(None,h,s_,up=.1) for h in (-5,0,5) for s_ in (1,-1)])
def slopes():      # slope setting of repair 3 (lower_body.py): uphill 0.30 with trips at 0.26 and 0.34, feet 0.10 m ahead, 0.17 m higher sideways and turning, 0.2 m raised at steps, toe and crest
    import lower_body as LB
    G.LEV=rd(25-TRIP); dl=LB.setm()
    for sh in (.26,.34):
        for i in range(8): take(f'slope setting, trip {sh:.2f}, '+S.MAN[i][0],LB.man(i,sh,-.17 if i in (2,3,4,5) else 0,dl))
        take(f'slope setting, trip {sh:.2f}, along a 0.5 m step',LB.steps(sh,.2,dl,.6)); take(f'slope setting, trip {sh:.2f}, across toe and crest',LB.crest(sh,.2,dl)); take(f'slope setting, trip {sh-.12:.2f}, across a 0.5 m step',LB.across(sh-.12,.2,dl))
    G.LEV=LEV
allm(); slopes(); A=np.concatenate([a for _,a in ALLP]); r,h,tl=A.T; L={j:cl(j,r,h) for j in CYL}; hb,kb=pr(r,h,F4_,tl); hk,kk=pr(r,h,FPK,tl); rng=lambda x:[round(float(np.nanmin(x)),3),round(float(np.nanmax(x)),3)]
def corners(j):
    x=[cl(j,r+a,np.clip(h+b,.77,2.63)) for a in (-PLACE,0,PLACE) for b in (-ROUGH,0,ROUGH)]; return [round(float(min(np.nanmin(y) for y in x)),3),round(float(max(np.nanmax(y) for y in x)),3)]
W_='used_with_0.15_rough_ground_and_0.05_placing_m'; O['poses']=len(A); O['pin_to_pin_available_m']={j:list(LIM[j]) for j in CYL}
O['used_in_planned_poses_m']={j:rng(L[j]) for j in CYL}; O[W_]={j:corners(j) for j in CYL}
O['stroke_used_m']={j:round(O[W_][j][1]-O[W_][j][0],3) for j in CYL}; O['stroke_available_m']={j:K[j]['stroke_m'] for j in CYL}
O['spare_at_ends_mm']={j:[round((O[W_][j][0]-LIM[j][0])*1e3),round((LIM[j][1]-O[W_][j][1])*1e3)] for j in CYL}
def barred(r,h):
    b_=np.zeros(len(r),bool)
    for a in (-PLACE,0,PLACE):
        for b in (-ROUGH,0,ROUGH):
            for j in CYL: x=cl(j,r+a,np.clip(h+b,.77,2.63)); b_|=~((x>=LIM[j][0]+END)&(x<=LIM[j][1]-END))
    return b_
O['share_of_planned_poses_barred']=round(float(barred(r,h).mean()),4); O['if_356_kN_on_any_planned_pose_bar']={'hip':round(float(np.nanmax(hb))),'knee':round(float(np.nanmax(kb)))}; O['peak_463_kN_on_any_planned_pose_bar']={'hip':round(float(np.nanmax(hk))),'knee':round(float(np.nanmax(kk)))}
O['hip_limit_bar_per_kN_at_356']=round(280/F4_,3)
# rule by height band: reach allowed by both strokes with the rough-ground margin, and by 280 bar at 356 kN with the load upright and leaning 21 deg outward in the leg plane
RR=np.arange(.6,2.6,.01); rows=[]; bands=np.r_[.77,np.arange(.9,2.6,.1),2.63]
for a,b in zip(bands[:-1],bands[1:]):
    k=(h>=a)&(h<b+1e-9); ok=np.ones(len(RR),bool); lim={0:ok.copy(),21:ok.copy()}
    for hh in (a,(a+b)/2,b):
        ok&=~barred(RR,np.full(len(RR),hh))
        for q in lim: lim[q]&=np.nan_to_num(pr(RR,hh,F4_,math.tan(rd(q)))[0],nan=999)<=280
    f_=lambda m:[round(float(RR[m].min()),2),round(float(RR[m].max()),2)] if m.any() else ['none','none']
    u=lambda x:rng(x[k]) if k.any() else ['','']
    rows.append([round(float(a),2),round(float(b),2),*f_(ok),f_(lim[0])[1],f_(lim[21])[1],*u(r),*u(L['hip']),*u(L['knee']),*([round(float(np.nanmax(x[k]))) for x in (hb,kb,hk,kk)] if k.any() else ['']*4)])
HD=['ankle_below_hip_from_m','ankle_below_hip_to_m','reach_min_strokes_m','reach_max_strokes_m','reach_max_280bar_load_upright_m','reach_max_280bar_load_21deg_outward_m','planned_reach_min_m','planned_reach_max_m','hip_pin_min_m','hip_pin_max_m','knee_pin_min_m','knee_pin_max_m','hip_bar_356kN','knee_bar_356kN','hip_bar_463kN','knee_bar_463kN']
w=csv.writer(open(HERE/'pose_envelope.csv','w',newline='')); w.writerow(HD); w.writerows(rows); [print(*x) for x in [HD]+rows]
from scipy.spatial import ConvexHull
w=csv.writer(open(HERE/'pose_envelope_poses.csv','w',newline='')); w.writerow(['manoeuvre','reach_m','ankle_below_hip_m','load_lean_outward_tan','hip_pin_m','knee_pin_m'])
for nm,q in ALLP:
    v=ConvexHull(q[:,:2]).vertices if np.ptp(q[:,1])>.01 else [int(q[:,0].argmin()),int(q[:,0].argmax())]
    for x in q[v]: w.writerow([nm,*[round(float(y),3) for y in x],*[round(float(cl(j,x[0],x[1])),3) for j in CYL]])
g_=np.array([(a,b) for a in np.arange(1.3,1.8701,.03) for b in np.arange(.77,2.6301,.03)]); ba=barred(*g_.T)
O['share_of_loads_json_box_barred_reach_1.30_1.87_depth_0.77_2.63']=round(float(ba.mean()),3); O['params']=f.P['meta']['revision']; O['box_corners_barred_reach_depth']=[[round(float(x),2) for x in y] for y in g_[ba]]
json.dump(O,open(HERE/'envelope_results.json','w'),indent=1); [print(k,v) for k,v in O.items()]; print('time',round(time.time()-t0,1))
