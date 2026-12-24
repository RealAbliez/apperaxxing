"""Package E: every released manoeuvre from a square stance at rest, through its true first cycle, a steady cycle and its last cycle, back to a square stance at rest (independent review A, M1 and M3).
A manoeuvre may only follow another through such a stop, so no other change needs a check. Same model and limits as gait_check.py, all phases, slope from any side.
First and last cycle: body at half speed. On slopes the body leans 0.20 m uphill before the first leg lifts and until the last one is down. 'T' rows: lean and shift both at their trips
(21 deg, 0.16 m). 'H': sensor errors hide 0.2 to 0.8 deg and 0.026 m more; 21.6 deg is the second trip at 21.4 plus 0.2. 'W': wind on top, trip values. 'X': rejected starts. Writes gait_starts_results.json. '80 t': no ballast, roll frame fitted. About 90 s"""
import json,time; import gait_check as G; from gait_check import *
FOOT=373.; CW,AW,HW,CDF,ZFR=1.3,40.,1.2,19.5,4.7      # kN allowed after a leg loss (lead). Wind on the machine: shape factor, side area m2 (10 x 4 m), height of wind centre / height of centre of mass: ASSUMED. Roll frame: 19.5 m2 of drag area at 4.7 m (package D, CR-D23)
MIR=lambda o:[[x[0].translate(str.maketrans('LR','RL'))] for x in o]; ROT=lambda o,k:o[k:]+o[:k]; A24=range(0,360,15); LEVN=G.LEV
def lean_in(hi,lo,n):
    """uphill shift over time: hi in the first and last five phases, lo from phase 8 to n - 8"""
    return lambda t: lo+(hi-lo)*max(0.,min(1.,1-(t-5)/3),min(1.,1-(n-5-t)/3))
def run(kw,order,sway,deg=25,az=A24,n=24,r=8,ter=None,**k): return [((a,),Sim(ter(a) if ter else Terr(slope(a,deg)),walk(**kw,ramp=r,end=n),order,start=True,end=n,sway=sway,**k).run(n,(0,1.))) for a in az]
def gust(v): q=.5*1.25*v*v/1e3; return q*(CW*AW+CDF),q*(CW*AW*HW+CDF*ZFR/CG[2])/W      # kN; tilting effect as a sideways acceleration in g at the centre of mass
def rec(nm,rows,wb=None):
    m,k=min(rows,key=lambda r:r[1]['m']),min(rows,key=lambda r:r[1]['l']); o=lambda q,j: max(r[1][q][j] for r in rows if r[1][q]); y=[min(r[1]['yaw'][0] for r in rows),max(r[1]['yaw'][1] for r in rows)]; F=max(o('pl','N'),o('pp','N') if any(r[1]['pp'] for r in rows) else 0)
    hip=max((r[1][q]['hip'],r[1][q]['hip_at']) for r in rows for q in ('pl','pp') if r[1][q]); wr=max(wb or W4B)*F; walkbar=max(o('p',j) for j in ('hip47','knee47','yaw47')); lost=max(o('pl',j) for j in ('hip','knee','yaw')); cy={j:[min(r[1]['cyl'][j][0] for r in rows),max(r[1]['cyl'][j][1] for r in rows)] for j in CYL}; dep=[min(r[1]['dep'][0] for r in rows),max(r[1]['dep'][1] for r in rows)]; con=min(r[1]['pr'] for r in rows); bel=[min(r[1][k_] for r in rows) for k_ in ('belly','ballast')]
    bad=[n_ for n_,x in (('standing margin',m[1]['m']<.30),('leg lost',k[1]['l']<0),('controller lost',con<0),('foot load',F>FOOT+.5),('walking pressure',walkbar>P_DES),('walking foot load over 263',o('p','N')>W1MAX),('belly',min(bel)<LIM['belly']),('hip in pose over 280',hip[0]>P_HIP),('pressure after a leg loss',max(wr,lost)>P_REL),('leg yaw',y[0]<-35.05 or y[1]>35.05),('depth',dep[0]<LIM['depth'][0]-.005 or dep[1]>LIM['depth'][1]+.005),('stroke',any(cy[j][0]<LIM[j][0]-.005 or cy[j][1]>LIM[j][1]+.005 for j in CYL))) if x]
    RES_[nm]=dict(standing=round(m[1]['m'],2),leg_lost=round(k[1]['l'],3),leg_lost_case=[str(k[0]),str(k[1]['wl'])],controller_lost=round(con,2),foot_walking_kN=o('p','N'),foot_leg_lost_kN=F,bar_walking=walkbar,bar_leg_lost_worst_reach=round(wr),bar_leg_lost_pose=lost,hip_leg_lost_pose=hip[0],hip_if_W4_on_any_foot=max(r[1][q]['hip_at_W4'] for r in rows for q in ('pl','pp') if r[1][q]),hip_worst_leg=dict(reach_m=hip[1][0],below_hip_m=hip[1][1],load_kN=hip[1][2]),yaw=[round(float(x),1) for x in y],belly_ballast_m=[round(float(x),2) for x in bel],fails=bad)
    print(f"{nm:66s} {m[1]['m']:.2f} {k[1]['l']:.3f} foot {o('p','N')}/{F} kN, walking {walkbar} bar, after a leg loss {wr:.0f} worst reach, {lost} in pose, hip {hip[0]} at reach {hip[1][0]}, yaw {y[0]:.1f}..{y[1]:.1f} belly {bel[0]:.2f} ballast {bel[1]:.2f} {'ok' if not bad else 'FAIL '+', '.join(bad)} | {k[0]} {k[1]['wl']}",flush=True)
RES_={}
W8=dict(N=8); AHEAD=dict(stride=1.,**W8); AST=dict(stride=1.,dirn=math.pi,**W8); LEFT=dict(stride=.5,dirn=rd(90),**W8); RIGHT=dict(stride=.5,dirn=rd(-90),**W8); TL,TR=dict(stride=0,turn=rd(6),**W8),dict(stride=0,turn=-rd(6),**W8); CR,CL=dict(stride=.6,turn=-rd(3),**W8),dict(stride=.6,turn=rd(3),**W8)
OL=ROT(CRAB_L,4); OT=ROT(TURN_L,4)      # first leg to lift matters: sideways and turning start half a cycle on
MAN=(('ahead, stride 1.0',AHEAD,WAVE,0),('astern, stride 1.0',AST,AFT,0),('sideways left, stride 0.5',LEFT,OL,1),('sideways right, stride 0.5',RIGHT,MIR(OL),1),('turn left, 6 deg',TL,OT,1),('turn right, 6 deg',TR,MIR(OT),1),('curve right, stride 0.6',CR,WAVE,1),('curve left, stride 0.6',CL,MIR(WAVE),1))
g25=math.tan(rd(25))
def astep(tag,hi,lo,az,wb=None): rec(tag+'along a 0.5 m step, stride 0.8',[((a,y0,s),Sim(Terr(slope(a),s*STEP,(0,1),y0),walk(.8,8,ramp=8,end=24),WAVE,up=.1,sway=lean_in(hi,lo,24),start=True,end=24).run(24,(0,1.))) for a in az for y0 in (0,1.5) for s in (1,-1)],wb)
def terrain(tag,hi,lo,full):
    sw=lean_in(hi,lo,24); tr=lambda kind,d,x0: Sim(Terr((g25,0),kind=kind),walk(.8,8,0,0 if d>0 else math.pi,(x0,0),ramp=8,end=24),WAVE,start=True,end=24,sway=sw,up=.1).run(24,(0,1.))
    rec(tag+'across a toe or crest, stride 0.8, started anywhere',[((k,x0,d),tr(k,d,x0)) for k in ('toe','crest') for x0 in ((-6,-4.5,-3,-1.5,0,1.5,3,4.5) if full else (-3,0,3)) for d in (1,-1)])
    rec(tag+'along a toe or crest, stride 0.8',[((k,y0,d),Sim(Terr((g25,0),kind=k),walk(.8,8,0,d*math.pi/2,(y0,0),ramp=8,end=24),WAVE,start=True,end=24,sway=sw,up=.1).run(24,(0,1.))) for k in ('toe','crest') for y0 in ((-3,-1.5,0,1.5,3) if full else (-1.5,1.5)) for d in (1,-1)])
    astep(tag,hi,lo,range(0,360,45) if full else (45,135,225,315))
if __name__=='__main__':
    t0=time.time()
    print('name, standing margin, margin after one more leg lost (limits 0.30 and 0; both after 0.05 g and 0.05 m)')
    for dg in (0,10):
        for nm,kw,o in (('ahead',dict(stride=G.STRL,N=4),PAIR),('astern',dict(stride=G.STRL,N=4,dirn=math.pi),PAIR[::-1])): rec(f'pairs, {dg} deg, {nm}, stride 1.1',run(kw,o,0.,dg,A24 if dg else (0,),n=12,r=4))
    for dg in (0,10):
        for nm,kw in (('sideways left, stride 0.5',dict(stride=.5,dirn=rd(90),N=4)),('sideways right, stride 0.5',dict(stride=.5,dirn=rd(-90),N=4)),('turn left, 6 deg',dict(stride=0,turn=rd(6),N=4)),('turn right, 6 deg',dict(stride=0,turn=-rd(6),N=4))): rec(f'pairs, {dg} deg, {nm}',run(kw,PAIR,0.,dg,range(0,360,30) if dg else (0,),n=12,r=4))
    for tag,lev,hi,lo in (('',LEVN,SHW[0],SHL[0]),('T ',rd(25-TRIP),SHW[1],SHL[1])):
        G.LEV=lev
        for nm,kw,o,side in MAN: rec(tag+nm,run(kw,o,hi if side else lean_in(hi,lo,24)))
        terrain(tag,hi,lo,tag!='')
    print('-- rejected starts, at 21 deg'); rec('X ahead, no uphill shift',run(AHEAD,WAVE,0.)); rec('X sideways, 0.10 m shift, first leg as in the steady order',run(LEFT,CRAB_L,.10)); rec('S sideways, 0.16 m shift, first leg as in the steady order',run(LEFT,CRAB_L,SHW[1]))
    HI,LO=SHW[1]-HID,SHL[1]-HID; print(f'-- sensor errors hide more: shift truly {HI:.3f} m at the trip')
    for e_,ms in ((.2,[MAN[0],MAN[2]]),(.6,[MAN[i] for i in (0,2,4,6)]),(.8,MAN[:1])):
        G.LEV=rd(25-TRIP-e_); wb=w4bar(TRIP+e_)
        for nm,kw,o,side in ms: rec(f'H {TRIP+e_:.1f} deg, '+nm,run(kw,o,HI if side else lean_in(HI,LO,24)),wb)
        if e_<.8: astep(f'H {TRIP+e_:.1f} deg, ',HI,LO,(135,225),wb)
    G.LEV=rd(25-TRIP); acc0=G.ACC; print('-- wind gust from any side, at the trip')
    for v,ms in ((15,(0,2,6)),(20,(0,2,4,6)),(22,(0,2,6)),(25,(0,))):
        Fw,ga=gust(v); G.ACC=acc0+ga; RES_[f'wind {v}']=dict(kN=round(Fw,1),margin_lost_mm=round(ga*CG[2]*1e3)); print(f'{v} m/s: {Fw:.1f} kN, about {ga*CG[2]*1e3:.0f} mm of margin')
        for i_ in ms: nm,kw,o,side=MAN[i_]; rec(f'W {v} m/s, '+nm,run(kw,o,SHW[1] if side else lean_in(SHW[1],SHL[1],24)))
        for nm,kw,o in (('pairs ahead',dict(stride=G.STRL,N=4),PAIR),('pairs astern',dict(stride=G.STRL,N=4,dirn=math.pi),PAIR[::-1]),('pairs sideways',dict(stride=.5,dirn=rd(90),N=4),PAIR),('pairs turning',dict(stride=0,turn=rd(6),N=4),PAIR)): rec(f'W {v} m/s, crewed, 10.5 deg, {nm}',run(kw,o,0.,10.5,range(0,360,30),n=12,r=4))
        if v<=22: astep(f'W {v} m/s, ',SHW[1],SHL[1],(135,225))
    G.LEV=rd(25-TRIP-.6); G.ACC=acc0+gust(15)[1]; nm,kw,o,side=MAN[0]; rec('WH 15 m/s and 21.6 deg true together, '+nm,run(kw,o,lean_in(HI,LO,24)),w4bar(TRIP+.6))
    G.ACC=acc0; G.LEV=rd(25-TRIP); mass0=(G.CG.copy(),G.W,G.XR)
    print('-- 80 t, no ballast, with roll frame: centre of mass from package D (frame_study.json, 5.3 and 4.2 t frame), at the trip; body shift as now, then moved back over the feet')
    FS=json.load(open(HERE.parent/'D_cockpit_safety/frame_study.json'))
    for fr,ky in (('5.3 t frame','5 t'),('4.2 t frame','4 t')):
        q_=FS[ky]['stab']['with frame']; G.CG=np.array(q_['centre'],float); G.W=q_['mass_kg']*9.81e-3; W=G.W; CG=G.CG
        for nm_,dl in (('shift as now',0.),('shift corrected',float(G.CG[0]-mass0[0][0]))):
            G.XR=mass0[2]+dl
            for i_ in ((0,1,2,6) if fr[0]=='5' else (0,1)): nm,kw,o,side=MAN[i_]; rec(f'80 t, {fr}, {nm_}, {nm}',run(kw,o,SHW[1] if side else lean_in(SHW[1],SHL[1],24),shift=G.SH+dl),(0.,))
            if fr[0]=='5' and not dl:
                for sh_ in (.16,.20): rec(f'80 t, {fr}, {nm_}, steady walk ahead, uphill shift {sh_:.2f}',[((a_,),Sim(Terr(slope(a_)),walk(1.,8),WAVE,sway=sh_).run(16,(0,1.))) for a_ in A24],(0.,))
            if fr[0]=='5' and dl:
                for i_ in (0,2,6): nm,kw,o,side=MAN[i_]; rec(f'80 t, {fr}, {nm_}, uphill shift 0.30 (trip 0.26), {nm}',run(kw,o,.26,shift=G.SH+dl),(0.,))
                G.ACC=acc0+gust(20)[1]; nm,kw,o,side=MAN[0]; rec(f'80 t, {fr}, {nm_}, uphill shift 0.30 (trip 0.26), {nm}, wind 20 m/s',run(kw,o,.26,shift=G.SH+dl),(0.,)); G.ACC=acc0+gust(10)[1]; rec(f'80 t, {fr}, {nm_}, uphill shift 0.30 (trip 0.26), {nm}, wind 10 m/s',run(kw,o,.26,shift=G.SH+dl),(0.,)); G.ACC=acc0
            if fr[0]=='5': G.ACC=acc0+gust(20)[1]; nm,kw,o,side=MAN[1]; rec(f'80 t, {fr}, {nm_}, {nm}, wind 20 m/s',run(kw,o,lean_in(SHW[1],SHL[1],24),shift=G.SH+dl),(0.,)); G.ACC=acc0; rec(f'80 t, {fr}, {nm_}, crewed, 10 deg, pairs ahead',run(dict(stride=G.STRL,N=4),PAIR,0.,10,A24,n=12,r=4,shift=G.SH+dl),(0.,))
    G.CG,G.W,G.XR=mass0; W=G.W; CG=G.CG
    G.LEV=LEVN; RES_['_']=dict(params=f.P['meta']['revision'],foot_limit_kN=FOOT,uphill_shift_and_trip_m=SHW); json.dump(RES_,open(HERE/'gait_starts_results.json','w'),indent=1); print('time',round(time.time()-t0,1),'s')
