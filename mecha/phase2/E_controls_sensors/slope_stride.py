"""Package E: may the slope stride be 1.1 m, not 1.0 (lead, D-47)? 25 deg ahead and astern, square stop to square stop, 24 slope directions, walking setting of lower_body.py (uphill 0.30, trips 0.26 and 0.34, normal height), at the 21 deg lean trip; strokes with 0.15 m of rough ground and 0.05 m of placing error. Feet moved ahead with the mass centre by 0.10 m (all of package D's shift) or less. Writes slope_stride_results.json. About 9 minutes, one thread"""
import contextlib,io,json,time,lower_body as LB,gait_starts as S,gate as GT,fault_model as FM; from fault_model import *
O={}; t0=time.time(); SH0=G.SH
def pv(n,x): O[n]=x; print(f'{n}: {x}',flush=True)
def mv(i,st,sh,low,f): _,kw,o,side=S.MAN[i]; return lambda: S.run(dict(kw,stride=st),o,sh,25,S.A24,shift=SH0+f,up=-low)
if __name__=='__main__':
    dl=setm(); walk0=FM.walk
    def body(): LB.setm(CGD,80.); G.XR=XR0+dl; G.LEV=rd(25-TRIP)
    body()
    for f in (dl,.07,.05,.04,0.):
        for st in (1.0,1.05,1.1):
            for low in (0.,.10):
                if low and f!=dl: continue
                r=[]
                with contextlib.redirect_stdout(io.StringIO()):
                    for i in (0,1):
                        for sh in (.26,.34): r.append(LB.case('y',mv(i,st,sh,low,f),geo=True))
                pv(f'stride {st} m, feet {f:.2f} m ahead, body {low:.2f} m lower',dict(lost_leg_m=min(x['lost_leg_margin_m'] for x in r),kN_at_76p5_78_80=[max(x['kN_at_76p5_78_80'][j] for x in r) for j in range(3)],mass_limit_t=min(x['mass_limit_t'] for x in r),hip_bar_80t=max(x['hip_bar_lost'] for x in r),hip_bar_if_373=max(x['hip_bar_if_373_on_any_foot'] for x in r),walking_bar=max(x['bar_walking'] for x in r),yaw=[min(x['yaw'][0] for x in r),max(x['yaw'][1] for x in r)] if isinstance(r[0]['yaw'],(list,tuple)) else [x['yaw'] for x in r],stroke_spare_mm=min(x['stroke_spare_mm'] for x in r),poses_out_of_stroke=max(x['poses_out_of_stroke'] for x in r),belly_m=min(x['belly_m'] for x in r),fails=sorted({z for x in r for z in x['fails']})))
    for st in (1.0,1.1):
        for m in (76.5,78.,80.):
            for f in (dl,.05,.04):
                lim=None
                for v in (0,4,8,10,12,15,18,20,22,25):
                    with contextlib.redirect_stdout(io.StringIO()): a=min((LB.case('y',mv(i,st,.26,0.,f),wind=v) for i in (0,1)),key=lambda x:x['mass_limit_t'])
                    if a['mass_limit_t']<m or a['fails'] and a['lost_leg_margin_m']<0: break
                    lim=v
                pv(f'highest wind, m/s, stride {st} m, {m} t, feet {f:.2f} m ahead',lim)
    G.LEV=LEV0
    for st in (1.0,1.05,1.1):
        FM.walk=lambda s,*a,**k: walk0(st if s==1. else s,*a,**k)
        for f in (dl,.07,.05,.04,0.): setm(); G.SH=SH0+f-dl; GT.PC={'slope':poses('slope',80000.)}; pv(f'speed allowed by the limiters, stride {st} m, feet {f:.2f} m ahead, 0 / 5 mm/s of height control',[GT.speeds_for('slope','25',t) for t in (0.,.005)])
    G.SH=SH0; FM.walk=walk0
    pv('speed allowed by step time, swing 0.76 s, by transfer time',{f'{t:.2f} s':[round(st/(8*(.76+t)-.76),3) for st in (1.,1.05,1.1)] for t in (.56,.60,.73)})
    json.dump(O,open(HERE/'slope_stride_results.json','w'),indent=1,default=float); print('time',round(time.time()-t0))
