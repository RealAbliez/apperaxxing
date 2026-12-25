"""Package E: steepest slope against mass and wind with the 0.30 m uphill shift of D-52 (trips 0.26 and 0.34 m), for the client's information. The 25 deg requirement is not relaxed.
Same model and limits as lower_body.py: every manoeuvre from a square stop to a square stop, one more leg lost, 373 kN, 263 kN walking, 0.05 g and 0.05 m centre-of-mass error, body 1 deg short of its 5 deg of levelling. Loads go with the mass and margins with the sideways acceleration,
so each slope is run at six accelerations (0.05 g plus gust) and every mass and wind is read from those. Mass centre: package D's latest roll frame (D-48, frame_study.json '107 t'). First block: why the older table (repair 2) was worse. Writes slope_mass_results.json. About 10 minutes, one thread"""
import json,time,io,contextlib; import lower_body as LB, gait_check as G, gait_starts as S; from lower_body import *
FS=json.load(open(HERE.parent/'D_cockpit_safety/frame_study.json')); C5,C4,CN=(FS[k]['stab']['with frame']['centre'] for k in ('5 t','4 t','107 t')); GUST=(0,.012,.024,.036,.05,.064); O={}
def one(nm,sims,ga=0.):
    G.ACC=M0[5]+ga
    with contextlib.redirect_stdout(io.StringIO()): S.rec(nm,sims(),(0.,))
    G.ACC=M0[5]; r=S.RES_[nm]; return dict(kNt=r['foot_leg_lost_kN']/REF,walk=r['foot_walking_kN']/REF,lost=r['leg_lost'],bar=r['bar_walking']/REF,fails=[x for x in r['fails'] if x not in ('foot load','walking foot load over 263')])
def steps_(sh,up,dl,deg): return lambda: [((a,y0,s),Sim(Terr(slope(a,deg),s*STEP,(0,1),y0),walk(.6,8,ramp=8,end=24),WAVE,up=up,sway=sh,start=True,end=24,shift=G.SH+dl).run(24,(0,1.))) for a in range(0,360,45) for y0 in (0,1.5) for s in (1,-1)]
def tab(cs,deg,sh,dl): return {'ahead':man(0,sh,0,dl,deg),'curve':man(6,sh,0,dl,deg),'along a 0.5 m step':steps_(sh,.2,dl,deg)}[cs]
if __name__=='__main__':
    t0=time.time(); G.LEV=rd(25-TRIP); print('why the table of repair 2 was worse: 80 t, 25 deg, ahead, shift trip 0.26, calm')
    for nm,cg in (('first 5.3 t frame (repair 2)',C5),('4.2 t frame (lower_body.py until now)',C4),('latest frame, 5.3 t, D-48',CN)):
        dl=LB.setm(cg)
        r=one(nm,man(0,.26,0,dl)); O['25 deg, 80 t: '+nm]=dict(centre=cg,feet_moved_m=round(dl,3),kN=round(r['kNt']*80),lost_m=r['lost']); print('  ',nm,O['25 deg, 80 t: '+nm],flush=True)
    dl=LB.setm(CN); K_={}
    for deg in (10,14,16,18,20,21,22,23,24,25):
        for cs in ('ahead','curve','along a 0.5 m step'):
            if deg<18 and cs=='curve': continue
            K_[deg,cs]=[one(f'{deg} {cs} {g_}',tab(cs,deg,.26,dl),g_) for g_ in GUST]; r=K_[deg,cs]; O[f'{deg} deg, {cs}']=dict(kN_per_t_at_extra_g=dict(zip(GUST,[round(x['kNt'],3) for x in r])),lost_m=[x['lost'] for x in r],walking_kN_per_t=round(r[0]['walk'],3),fails=sorted(set(sum((x['fails'] for x in r),[])))); print(deg,cs,O[f'{deg} deg, {cs}'],flush=True)
    G.W=80*9.81; ga=lambda v,m: .5*1.25*v*v/1e3*(S.CW*S.AW*S.HW+S.CDF*S.ZFR/G.CG[2])/(m*9.81)
    degs=sorted({d for d,_ in K_})
    def ok(deg,m,v):
        g_=ga(v,m)
        if g_>GUST[-1]: return False
        for (d,cs),r in K_.items():
            if d==deg and (np.interp(g_,GUST,[x['kNt'] for x in r])*m>373.5 or r[0]['walk']*m>263 or np.interp(g_,GUST,[x['lost'] for x in r])<0 or r[0]['bar']*m>320): return False
        return True
    for m in (76.5,78,80,82,84,87):
        w={d:max((v for v in range(0,26) if ok(d,m,v)),default=None) for d in degs}
        def steep(v):
            # between two slopes the load per tonne is taken as straight; answer rounded down to 0.5 deg
            b=0.
            for a in np.arange(10,25.01,.5):
                g_=ga(v,m); good=True
                for cs in ('ahead','curve','along a 0.5 m step'):
                    ds=[d for d in degs if (d,cs) in K_]
                    if a<ds[0]: continue
                    f_=lambda h: np.interp(a,ds,[h(K_[d,cs]) for d in ds])
                    if f_(lambda r: np.interp(g_,GUST,[x['kNt'] for x in r]))*m>373.5 or f_(lambda r: r[0]['walk'])*m>263 or f_(lambda r: np.interp(g_,GUST,[x['lost'] for x in r]))<0: good=False
                if good: b=float(a)
                else: break
            return b
        O[f'{m} t']=dict(steepest_calm_deg=steep(0),steepest_10_deg=steep(10),steepest_15_deg=steep(15),steepest_20_deg=steep(20),wind_trip_ms_by_slope=w); print(m,'t',O[f'{m} t'],flush=True)
    json.dump(O,open(HERE/'slope_mass_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
