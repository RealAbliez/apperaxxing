"""Package E: walking speeds with the climb against the ground counted, 0.56 s of transfer at 80 t, and whether the body may stay parallel to a 10 deg slope with crew aboard (repair 3). Writes slope_speed_results.json. About 6 minutes, one thread"""
import contextlib,io,gate as GT,gait_starts as S; from fault_model import *
O={}; t0=time.time(); H_=HERE
def pv(n,x): O[n]=x; print(f'{n}: {x}',flush=True)
if __name__=='__main__':
    # 1 flow limits: highest speed with every standing leg free to correct its height by 0 or 5 mm/s
    W3=('ahead','sideways','turning')
    def sp(nm,kind,d0,P,ways=W3): GT.PC={kind:P}; pv(f'speed, {nm}, 0 / 5 mm/s of height correction',{w:[GT.speeds_for(kind,d0,t/1e3,way=w) for t in (0,5)] for w in ways})
    sp('level','level','0',poses('level',80000.,what=0))
    for lv in (5,3,2,1,0): sp(f'10 deg, body levelled by {lv} deg','level','10',poses('level',80000.,what=10,lev=lv))
    for nm,sw,low in (('uphill 0.20, normal height',.20,(0,0,0)),('chosen setting: uphill 0.30, 0.17 m higher sideways and turning',.30,LOW)): sp(f'25 deg, levelled by 4 deg (at the trip), {nm}','slope','25',poses('slope',80000.,sway=sw,low=low))
    # 1b package D's mass centre lies 0.10 m ahead of the one in params. If all feet follow it, the rear legs reach further and every leg gets slower. How far must the feet follow? Speeds with 5 mm/s of correction, margins at the trips, 80 t, calm
    import lower_body as LB; SH0=G.SH
    for follow in (.10,.07,.04,0.,-.05):
        dl=setm(); q=follow-dl; G.SH=SH0+q; r={}
        for kind,d0,kw in (('level','0',dict(what=0)),('level','10',dict(what=10,lev=0)),('slope','25',{})): GT.PC={kind:poses(kind,80000.,**kw)}; r[d0+' deg']=[GT.speeds_for(kind,d0,.005,way=w) for w in W3]
        G.LEV=rd(25-TRIP); LB.setm(CGD,80.); G.XR=XR0+dl; d_=dl; o={}
        with contextlib.redirect_stdout(io.StringIO()):
            for i in range(8):
                for sh in (.26,.34): x=LB.case('y',LB.man(i,sh,(-.17 if i in (2,3,4,5) else 0),d_),geo=True); o[S.MAN[i][0],sh]=(x['lost_leg_margin_m'],x['kN_at_76p5_78_80'][2],x['mass_limit_t'],x['yaw'],x['stroke_spare_mm'],x['belly_m'],x['fails'])
        G.LEV=LEV0; r['25 deg, eight manoeuvres, worst: lost leg m, kN, mass t, yaw, stroke mm, belly m']=[f([v[i] for v in o.values()]) for i,f in enumerate((min,max,min,max,min,min))]+[sorted({f'{k[0]}: {z}' for k,v in o.items() for z in v[6]})]
        pv(f'feet moved {follow:.2f} m ahead with the mass centre (shift {SH0+follow:.2f}), speeds ahead/sideways/turning',r)
    G.SH=SH0
    # 2 step time on 25 deg: speed = stride / (8 (swing + transfer) - swing): one foot off at a time, the body moves on all the time (package B's cycle)
    pv('25 deg, speed allowed by step time, 0.56 s of transfer, by swing time',{f'{s:.2f} s':round(1/(8*(s+.56)-s),3) for s in (.60,.65,.70,.76,.82)}); pv('25 deg, longest swing for 0.10 m/s, by transfer time',{f'{t:.2f} s':round((10-8*t)/7,2) for t in (.53,.55,.56,.60)})
    # 3 parallel to the ground on 10 deg, pairs, every manoeuvre a crew may use, from a square stop to a square stop
    dl=setm(); acc=G.ACC
    MANP=(('ahead',dict(stride=G.STRL,N=4)),('astern',dict(stride=G.STRL,N=4,psi=math.pi)),('sideways',dict(stride=.5,N=4,psi=rd(90))),('turning',dict(stride=0,N=4,turn=rd(6))))
    for m,FOL in ((76.5,dl),(76.5,0.),(80.,dl),(80.,.04),(80.,0.)):
        G.W=m*9.81; S.W=G.W; S.CG=G.CG
        for deg,lv,v in ((10,5,0),(10,5,22),(10,0,0),(10,0,10),(10,0,16),(10,0,20),(10,0,22),(11,0,0),(11,0,22)):
            G.LEV=rd(lv); G.ACC=acc+(S.gust(v)[1] if v else 0); r={}
            for n_,kw in MANP:
                kw=dict(kw); st=kw.pop('stride'); N=kw.pop('N')
                with contextlib.redirect_stdout(io.StringIO()): S.rec('x',[((a,),Sim(Terr(slope(a,deg)),walk(st,N,kw['psi'],ramp=4,end=12) if 'psi' in kw else walk(st,N,ramp=4,end=12,**kw),PAIR[::-1] if n_=='astern' else PAIR,start=True,end=12,shift=G.SH+FOL).run(12,(0,1.))) for a in S.A24],(0.,))
                x=S.RES_['x']; r[n_]=dict(standing_m=x['standing'],lost_leg_m=x['leg_lost'],foot_kN=[x['foot_walking_kN'],x['foot_leg_lost_kN']],belly_m=min(x['belly_ballast_m']),yaw=x['yaw'],bar=x['bar_walking'],hip_bar=x['hip_leg_lost_pose'],fails=x['fails'])
            w=dict(standing_m=min(a['standing_m'] for a in r.values()),lost_leg_m=min(a['lost_leg_m'] for a in r.values()),foot_kN=[max(a['foot_kN'][i] for a in r.values()) for i in (0,1)],fails=sorted({f'{k}: {q}' for k,a in r.items() for q in a['fails']}))
            pv(f'{deg} deg, {m} t, feet {FOL:.2f} m ahead, pairs, body levelled by {lv} deg, wind {v} m/s, worst',w); O[f'{deg} deg, {m} t, feet {FOL:.2f} m ahead, levelled {lv}, wind {v}, each']=r
    G.LEV=LEV0; G.ACC=acc; json.dump(O,open(H_/'slope_speed_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
