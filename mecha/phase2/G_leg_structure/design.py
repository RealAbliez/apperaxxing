"""Leg plate structure: every dimension in one place (m), and the plate outlines built from them (mm) for finite elements, clash check, masses and CAD.
Pin positions, linkage and pin sizes come from params.yaml and package A's design.py."""
import sys,pathlib,math,importlib.util,numpy as np; HERE=pathlib.Path(__file__).resolve().parent
from loads import LK,XL,KL,OFL,B_,A_,HL,SK,NK,BASE_H,CX,A_DIR
_s=importlib.util.spec_from_file_location('designA',A_DIR/'design.py'); A=importlib.util.module_from_spec(_s); _s.loader.exec_module(A)
RHO=7850.; LKY=LK['yaw']['arm_m']; YL=KL*math.sin(math.radians(OFL)); mm=lambda L:[tuple(1e3*np.array(p,float)) for p in L]; ip=lambda x,T:float(np.interp(x,*T))
# ------------------------------------------------------------------ TIBIA. x down from the knee pin, w outboard, t along the pins
# A closed box on the outboard side for the whole length. Its inner wall ("ramp") bends round the pocket in which the knee cylinder works; the cheeks run on inboard as lugs.
TI=dict(t_in=.229,                       # inner face of the cheeks
 cheek=.025, band=((.20,-.105),(.66,-.105)), cheeko=.015, thin=((.30,.050),(.64,.050),(.82,-.060),(1.04,-.12)), outer=.009, ramp=.009, ramp1=.018, low=.014, lowf=.014, top=.020, dia=.008, end=.032,
 node=.032, nodex=(-.16,.30), nodew=-.12,   # forged knee node: thickness, x range, inboard limit (the hip-lug boss sweeps past further inboard)
 win=((0,.15,.52,1.50),(-.150,-.170,-.250,-.120)),                       # inner edge of the cheeks, later inner flange
 out=((.05,.25,.60,1.04,1.50),(.260,.380,.430,.345,.120)),               # outer face of the outer flange
 rmp=((.05,.30,.45,.64,1.04),(.175,.215,.250,.250,None)),                # mid-plane of the ramp; ends on the inner edge
 xk=1.04, half_end=.135,                 # fold of the cheeks and diaphragm; half width (mid-plate) at the ankle end
 xd=(.45,.75), xd2=1.30, x_end=1.50, slot=.155, hornt=.020, horn=(.52,.76,.89,1.01),   # horns of the inner flange along the cheek edges: tip, full width, start and bottom of the U-shaped end (the round barrel fits the U)
 eye=(.145,.050), lug=(.115,.050))
def tib_z(x): T=TI; z0=T['t_in']+T['cheek']/2; return z0 if x<=T['xk'] else z0+(T['half_end']-z0)*(x-T['xk'])/(T['x_end']-T['xk'])
def tib_in(x): return ip(x,TI['win'])+TI['lowf']/2
def tib_out(x): return ip(x,TI['out'])-TI['outer']/2
def tib_ramp(x): r=TI['rmp']; return ip(x,(r[0],r[1][:-1]+(tib_in(TI['xk']),)))
def tibia_plates():
    T=TI; P=[]; xk,xe=T['xk'],T['x_end']; F,G,R=tib_out,tib_in,tib_ramp; rk,re=T['eye'][0],T['lug'][0]; RK,RL=A.PIN['knee']['D']/2,A.PIN['kneelug']['D']/2; wi=lambda x:ip(x,T['win'])
    for s in (1,-1):
        z=s*tib_z(0); c=(0,0,1e3*z); l=(1e3*XL,1e3*YL,1e3*z); x0=T['out'][0][0]
        out=[(0,-rk-.005),(.15,wi(.15)),(T['horn'][0],G(T['horn'][0])),(xk,G(xk)),(xk,F(xk)),(.60,F(.60)),(.25,F(.25)),(x0,F(x0)),(-.05,.145)]
        P.append(dict(name=f'cheek {s}',t=1e3*T['cheek'],pts=mm([(a,b,z) for a,b in out]),disks=[(c,1e3*rk+5)],holes=[(c,1e3*RK),(l,1e3*RL)],zones=[(mm([(a_,b_,z) for a_,b_ in T['thin']]+[(xk,.6,z),(T['thin'][0][0],.6,z)]),1e3*T['cheeko']),(mm([(T['nodex'][0],T['nodew'],z),(T['nodex'][1],T['nodew'],z),(T['nodex'][1],.6,z),(T['nodex'][0],.6,z)]),1e3*T['node']),(mm([(*T['band'][0],z),(*T['band'][1],z),(T['band'][1][0],-.5,z),(T['band'][0][0],-.5,z)]),1e3*T['node'])],rings=[(c,1e3*rk,1e3*T['eye'][1]),(l,1e3*re,1e3*T['lug'][1])]))
        q=lambda a,b,t,n:P.append(dict(name=f'{n} {s}',t=1e3*t,pts=mm([(a,G(a),s*tib_z(a)),(b,G(b),s*tib_z(b)),(b,F(b),s*tib_z(b)),(a,F(a),s*tib_z(a))])))
        q(xk,xe,T['low'],'lower web')
        a,b,u,u1=T['horn']; zt=tib_z(0); H=lambda x:G(x)
        P.append(dict(name=f'horn {s}',t=1e3*T['hornt'],pts=mm([(a,H(a),s*zt),(a,H(a),s*(zt-.012)),(b,H(b),s*T['slot']),]+[(u+(u1-u)*math.sin(q),H(u+(u1-u)*math.sin(q)),s*T['slot']*math.cos(q)) for q in np.linspace(0,math.pi/2*.98,9)]+[(xk,H(xk),0.),(xk,H(xk),s*zt)])))
    fl=lambda a,b,W,t,n:P.append(dict(name=n,t=1e3*t,pts=mm([(a,W(a),-tib_z(a)),(b,W(b),-tib_z(b)),(b,W(b),tib_z(b)),(a,W(a),tib_z(a))])))
    for a,b in zip(T['out'][0][:3],T['out'][0][1:4]): fl(a,b,F,T['outer'],f'outer flange x {a:g}')
    fl(xk,xe,F,T['lowf'],'lower outer flange'); fl(xk,xe,G,T['lowf'],'lower inner flange')
    for a,b in zip(T['rmp'][0],T['rmp'][0][1:]): fl(a,b,R,T['ramp1'] if a<.1 else T['ramp'],f'ramp x {a:g}')
    d=lambda x,t,n,a,b:P.append(dict(name=n,t=1e3*t,pts=mm([(x,a(x),-tib_z(x)),(x,b(x),-tib_z(x)),(x,b(x),tib_z(x)),(x,a(x),tib_z(x))])))
    d(T['out'][0][0],T['top'],'top plate',R,F); [d(x,T['dia'],f'diaphragm x {x:g}',R,F) for x in T['xd']]; d(xk,T['dia'],'diaphragm at the fold',G,F); d(T['xd2'],T['dia'],'lower diaphragm',G,F); d(xe,T['end'],'stud plate',G,F)
    return P
# ------------------------------------------------------------------ COXA. r outboard from the hip pin, t sideways, z up
# Three boxes side by side: centre box between the cheeks with a full-height king tube, and a side box each side whose outer web runs straight from the outer lug of the hip-cylinder base pin to the bottom deck.
CO=dict(cheek_t=.229, cheek=.027, cheekb=.036, zlow=-.085, cheekr=.019, cheekt=.024, zarm=.263, rbutt=-.260, web_t=.408, web=.011, zd=.263, deck=.030, deckfr=.014, bot=.035, botfr=.024, bots=.010, boss=(.205,.055), rear=-.61, post=.009, close=-.20, closet=.017, deckf=-.005, botf=.05,
 side_r=-.32, side=.008, rf=.017, rfm=.012, ff=.017, ffc=.025, lugz=.160, lugt=.028, access=(.100,.140,.030),                   # side box: rear wall, thickness; rear flange, front flange; hole in the outer web to draw the hip pin
 front=((.050,-.263),(.200,-.080),(.215,.060),(.250,.398)),               # front edge of cheek and outer web: clears the hip barrel
 ears=((-.61,.227),(-.55,.290),(-.32,.408)),                              # deck outline behind the side boxes: inside the swing radius of the yaw axis
 eye=(.165,.055), base=(.128,.048), king_od=.270, king_id=.180, king_mid=.215, zking=.360, kr=-CX,
 yarm_z=.080, yarm=.019, yarm_w=.170, yarm_r=.080, yarm_t=.034, win_r=-.440, win_t=.105, win=.010)      # win: between the arm plates the rear corners are cut away and closed by a slanting plate, so the yaw cylinder rod passes at 35 deg
# yaw arm: horizontal plates, run right through both cheeks and round the king tube
def cox_rear():
    """top of the arm: point where the rear edge touches the lug circle"""
    a=np.array([CO['close'],CO['zd']]); c=BASE_H[[0,2]]; R=CO['base'][0]; d=c-a; L=np.linalg.norm(d); g=math.atan2(d[1],d[0])+math.asin(R/L); l=math.sqrt(L*L-R*R); return a,a+l*np.array([math.cos(g),math.sin(g)])
def coxa_plates():
    C=CO; P=[]; zd=C['zd']; b=BASE_H[[0,2]]; a,T=cox_rear(); RB,RH=A.PIN['hipbase']['D']/2,A.PIN['hip']['D']/2; y1,y2=C['cheek_t'],C['web_t']; kr=C['kr']; F=C['front']; sr=C['side_r']; fb=F[0][0]
    lug=np.array([b[0]+C['base'][0]*math.cos(-.95),b[1]+C['base'][0]*math.sin(-.95)])
    for s in (1,-1):
        q=lambda L,y: mm([(r,s*y,z) for r,z in L])
        for n,y,t,r0,hole in (('cheek',y1,C['cheek'],C['rear'],RH),('outer web',y2,C['web'],sr,C['access'][0])):
            hc,c=(0,1e3*s*y,0),(1e3*b[0],1e3*s*y,1e3*b[1]); P.append(dict(name=f'{n} {s}',t=1e3*t,pts=q([(r0,-zd),*F,tuple(lug),tuple(b),tuple(T),tuple(a),(r0,zd)],y),disks=[(c,1e3*C['base'][0])]+([(hc,1e3*C['eye'][0])] if n=='cheek' else []),holes=[(hc,1e3*hole),(c,1e3*RB)],cuts=([q([(-.7,-C['yarm_z']),(C['win_r'],-C['yarm_z']),(C['win_r'],C['yarm_z']),(-.7,C['yarm_z'])],y)] if n=='cheek' else []),zones=([(q([(-.7,-.5),(C['rbutt'],-.5),(C['rbutt'],.5),(-.7,.5)],y),1e3*C['cheekr']),(q([(C['rbutt'],-.5),(.6,-.5),(.6,C['zlow']),(C['rbutt'],C['zlow'])],y),1e3*C['cheekb']),(q([(-.4,C['zarm']),(.6,C['zarm']),(.6,.9),(-.4,.9)],y),1e3*C['cheekt'])] if n=='cheek' else [(q([(-.4,C['lugz']),(.6,C['lugz']),(.6,.9),(-.4,.9)],y),1e3*C['lugt'])]),rings=[(c,1e3*C['base'][0]-10,1e3*C['base'][1])]+([(hc,1e3*C['eye'][0]-12,1e3*C['eye'][1])] if n=='cheek' else [(hc,1e3*C['access'][1],1e3*C['access'][2])])))
        P.append(dict(name=f'rod recess plate {s}',t=1e3*C['win'],pts=mm([(C['rear'],s*C['win_t'],-C['yarm_z']),(C['win_r'],s*y1,-C['yarm_z']),(C['win_r'],s*y1,C['yarm_z']),(C['rear'],s*C['win_t'],C['yarm_z'])])))
        w=lambda p,r_,n,t,ya=y1,yb=y2:P.append(dict(name=f'{n} {s}',t=1e3*t,pts=mm([(p[0],s*ya,p[1]),(r_[0],s*ya,r_[1]),(r_[0],s*yb,r_[1]),(p[0],s*yb,p[1])])))
        w((sr,-zd),(sr,zd),'side box rear wall',C['side'])
        for i,(p,r_) in enumerate(zip(F,F[1:])): w(p,r_,f'front flange {"abc"[i]}',C['ffc'] if i==2 else C['ff'])
    top=a+(T-a)*.93; P.append(dict(name='rear flange',t=1e3*C['rf'],pts=mm([(a[0],-y2,a[1]),(top[0],-y2,top[1]),(top[0],y2,top[1]),(a[0],y2,a[1])]),zones=[(mm([(a[0],-y1,a[1]),(top[0],-y1,top[1]),(top[0],y1,top[1]),(a[0],y1,a[1])]),1e3*C['rfm'])]))
    hk=lambda z,t=0:[((1e3*kr,0,1e3*z),500*C['king_od']+t)]; E=C['ears']
    ring=lambda z:[((1e3*kr,0,1e3*z),1e3*C['boss'][0],1e3*C['boss'][1])]; rs=C['close']; half=[*E,(rs,y2),(rs,y1),(C['deckf'],y1)]
    P.append(dict(name='top deck',t=1e3*C['deck'],pts=mm([(r,-t,zd) for r,t in half]+[(r,t,zd) for r,t in half[::-1]]),zones=[(mm([(rs,-y1,zd),(.3,-y1,zd),(.3,y1,zd),(rs,y1,zd)]),1e3*C['deckfr'])],holes=hk(zd),rings=ring(zd)))
    P.append(dict(name='bottom deck',t=1e3*C['bot'],pts=mm([(C['rear'],-y1,-zd),(fb,-y1,-zd),(fb,y1,-zd),(C['rear'],y1,-zd)]),zones=[(mm([(rs,-y1,-zd),(.3,-y1,-zd),(.3,y1,-zd),(rs,y1,-zd)]),1e3*C['botfr'])],holes=hk(-zd),rings=ring(-zd)))
    for s in (1,-1): P.append(dict(name=f'side box bottom {s}',t=1e3*C['bots'],pts=mm([(sr,s*y1,-zd),(fb,s*y1,-zd),(fb,s*y2,-zd),(sr,s*y2,-zd)])))
    v=lambda r,t,n:P.append(dict(name=n,t=1e3*t,pts=mm([(r,-y1,-zd),(r,y1,-zd),(r,y1,zd),(r,-y1,zd)]))); v(C['rear'],C['post'],'rear plate'); P[-1]['cuts']=[mm([(C['rear'],s*C['win_t'],-C['yarm_z']),(C['rear'],s*.5,-C['yarm_z']),(C['rear'],s*.5,C['yarm_z']),(C['rear'],s*C['win_t'],C['yarm_z'])]) for s in (1,-1)]; v(C['close'],C['closet'],'closing plate')
    ay=LKY; h=C['yarm_w']/2
    for z in (C['yarm_z'],-C['yarm_z']): P.append(dict(name=f'yaw arm plate {1 if z>0 else -1}',t=1e3*C['yarm'],pts=mm([(C['rear'],-C['win_t'],z),(C['rear'],-y1,z),(kr-h,-ay,z),(kr+h,-ay,z),(kr+.155,-y1,z),(kr+.155,y1,z),(kr+h,ay,z),(kr-h,ay,z),(C['rear'],y1,z),(C['rear'],C['win_t'],z)]),disks=[((1e3*kr,1e3*s*ay,1e3*z),1e3*C['yarm_r']+5) for s in (1,-1)],rings=[((1e3*kr,1e3*s*ay,1e3*z),1e3*C['yarm_r']-5,1e3*C['yarm_t']) for s in (1,-1)],holes=hk(z)+[((1e3*kr,1e3*s*ay,1e3*z),500*A.PIN['yawarm']['D']) for s in (1,-1)]))
    return P
# ------------------------------------------------------------------ FRAME BAY. x along the machine from the leg station, y outboard, z from the hip-pin level. One design for all four stations; a station serves a left and a right leg
BY=dict(L=1.35, yw=A.FW/2-A.FTW_/2, zd=A.FD/2-A.FTD/2, deckt=A.FTD, webt=A.FTW_, strip=.475, stript=.014, edget=.018, edgew=.017, mid=.010, web=.021,          # spine from package A; web insert at the station
 bd=.043, bdu=.037, zi=.306, bi=.017, wr=.420, wri=.344, we=.250, eye=.135, eyer=.195, eyet=.050, yaw=1.45,                                     # bracket: deck-level plate, inner plate, half widths at the web and at the eye; housing ring forged
 rib_x=.100, rib=.028, cont_y=.80, cont=.012, gus_y=.78, gus=.012, beam=.100, beamt=.010,                                    # ribs in line with gusset bulkheads and deck beams; continuation plate behind the inner bracket plate
 slot=(.295,.250,.240), anc_x=.295, anc_y=.35, anc=.014, anct=.040)                                                         # yaw-cylinder slot in the web: x, width, height; anchor plate under the cylinders
BY.update(ins_x=.560, ins_y=.790, ins=.022, insw=.030, inswu=.028, insu=.020, insw_y=.880, blkt=.018, blkt_y=.740, edge_x=.720, edge_y=.680, chf=.080, slotc=.296, slotr=.136, slotring=(.225,.040),     # deck-level bracket plate runs on into the frame as a thick deck insert (half width, inner edge); bulkheads thicker beside the web; round hole in the web for the yaw cylinder with a thick rim
 blk_x=.100, blk=.008, blk2_x=.4625, blk2=.007, man=(.200,.200), rim=.060, rimt=.012,      # two full bulkheads in line with the bracket ribs; outer bulkheads (package A's lines) with the same central opening |y|, |z| < 0.20 and a flat rim
 tray_z=.065, tray=.016, tray_y=(.180,.420), tray_x=.165, lugr=.080, lugt=.034)                          # yaw tray: two horizontal plates that carry the vertical base pins of the yaw cylinders, between the bulkheads and out to the side web
BY.update(L1=dict(front=.350, tray_y0=.040, wrf=.300, tray=.026, mid=.017, lowmid=.022, edget=.020, bi=.021, endt=.028, endz=(.620,.440)),      # station L1, R1: the end plate of the frame stands 0.35 m ahead; the inner bracket plates stop 50 mm behind it (they ended 6 mm from it before); the yaw trays are welded to it over 0.24 m instead of 0.10 m; the end plate is thicker round the cylinder window
 L2=dict(top=.080, blk=.012, tongue_x=.170, tongue_y=.900, tongue=.020, tray=.020, man=(.150,-.230,-.030), blk2=.010, insu=.030, edgu=.022, bdu=.038, bi=.020, blkt=.031, web=.031, wru=.340, lowmid=.012, lowedge=.019, flange=(-.545,-.435,.020)))      # station L2, R2, under the slew ring: bulkheads end at z +0.08 inboard of y 0.82; the upper yaw tray runs on between the kingpin bulkheads as their top flange; smaller opening (half width, z from, z to); half-height rear outer bulkhead that carries the rear tray ends
def bay_plates(kind='std'):
    """left half (y > 0) of the spine round one leg station; the right half is its mirror. kind std: L3, L4; L1: at the front end plate; L2: under the slew ring, bulkheads stop below the slew crank. Package A adds the end plate, ring, drum, gussets and its own bulkheads"""
    B=BY; P=[]; yw,zd,zi,L=B['yw'],B['zd'],B['zi'],B['L']; ry=B['yaw']-math.sqrt(B['eye']**2-B['rib_x']**2); S=B['strip']; c2=B['blk2_x']; m0,m1=B['man']; ty0,ty1=B['tray_y']
    add=lambda n,t,pts,**k:P.append(dict(name=n,t=1e3*t,pts=mm(pts),**k)); R=lambda z,x0,x1,y0,y1:[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]; an=B['anc_x']; V=lambda x,y0,y1,z0,z1:[(x,y0,z0),(x,y1,z0),(x,y1,z1),(x,y0,z1)]
    oct_=lambda x,a,b,c:[(x,-.1,-b),(x,a-c,-b),(x,a,c-b),(x,a,b-c),(x,a-c,b),(x,-.1,b)]
    for s in (1,-1):
        nm='upper' if s>0 else 'lower'; c=lambda z:(0,1e3*B['yaw'],1e3*z)
        add(f'{nm} deck',B['deckt'],R(s*zd,-L,L,0,yw),zones=[(mm(R(s*zd,-S,S,-.1,yw+.1)),1e3*B['mid']),(mm(R(s*zd,-B['edge_x'],B['edge_x'],B['edge_y'],yw+.1)),1e3*B['edget']),(mm([(-B['wr']+.05,B['ins_y'],s*zd),(B['wr']-.05,B['ins_y'],s*zd),(B['ins_x'],B['ins_y']+.13,s*zd),(B['ins_x'],yw+.1,s*zd),(-B['ins_x'],yw+.1,s*zd),(-B['ins_x'],B['ins_y']+.13,s*zd)]),1e3*(B['ins'] if s<0 else B['insu'])),(mm(R(s*zd,-B['ins_x'],B['ins_x'],B['insw_y'],yw+.1)),1e3*(B['insw'] if s<0 else B['inswu']))])
        for z,t,n,w in ((zd,B['bd'] if s<0 else B['bdu'],'deck-level plate',B['wr']),(zi,B['bi'],'inner plate',B['wri'])): add(f'bracket {n} {nm}',t,[(-w,yw,s*z),(w,yw,s*z),(B['we'],B['yaw'],s*z),(-B['we'],B['yaw'],s*z)],disks=[(c(s*z),1e3*B['we'])],holes=[(c(s*z),1e3*B['eye'])],rings=[(c(s*z),1e3*B['eyer'],1e3*B['eyet'])])
        add(f'continuation plate {nm}',B['cont'],R(s*zi,-B['wri'],B['wri'],B['cont_y'],yw))
        for x in (1,-1): add(f'bracket rib {nm} {x}',B['rib'],V(x*B['rib_x'],yw,ry,s*zi,s*zd))
    sx,sw,sh=B['slot']
    add('side web',B['webt'],[(-L,yw,-zd),(L,yw,-zd),(L,yw,zd),(-L,yw,zd)],zones=[(mm([(-B['edge_x'],yw,-.6),(B['edge_x'],yw,-.6),(B['edge_x'],yw,.6),(-B['edge_x'],yw,.6)]),1e3*B['edgew']),(mm([(-S,yw,-.6),(S,yw,-.6),(S,yw,.6),(-S,yw,.6)]),1e3*B['web'])],holes=[((1e3*x*B['slotc'],1e3*yw,0),1e3*B['slotr']) for x in (1,-1)],rings=[((1e3*x*B['slotc'],1e3*yw,0),1e3*B['slotring'][0],1e3*B['slotring'][1]) for x in (1,-1)])
    for x in (1,-1):
        for xb,t,n in ((x*B['blk_x'],B['blk'],'bulkhead'),(x*c2,B['blk2'],'outer bulkhead')):
            add(f'{n} {x}',t,V(xb,0,yw,-zd,zd),cuts=[mm(oct_(xb,m0,m1,B['chf']))],zones=[(mm(oct_(xb,m0+B['rim'],m1+B['rim'],B['chf']+.4*B['rim'])),1e3*(t+B['rimt']))]+([(mm(V(xb,B['blkt_y'],yw+.1,-.6,.6)),1e3*B['blkt'])] if n=='bulkhead' else []))
    for z in (1,-1):
        zz=z*B['tray_z']; tx=B['tray_x']; add(f'yaw tray {z}',B['tray'],[(-c2,ty0,zz),(c2,ty0,zz),(c2,ty1,zz),(-c2,ty1,zz)],holes=[((1e3*x*an,1e3*B['anc_y'],1e3*zz),45.) for x in (1,-1)],rings=[((1e3*x*an,1e3*B['anc_y'],1e3*zz),1e3*B['lugr'],1e3*B['lugt']) for x in (1,-1)])
    if kind=='L1':
        q=B['L1']; X=1e3*q['front']
        for p in P:
            n=p['name']
            if n.startswith(('bracket inner','continuation')): p['pts']=[(1e3*q['wrf'] if v[0]>1e3*B['we']+1 else v[0],v[1],v[2]) for v in p['pts']]
            if n.endswith('deck'): p['zones']=[(z,1e3*q['mid' if n[0]=='u' else 'lowmid'] if t==1e3*B['mid'] else 1e3*q['edget'] if t==1e3*B['edget'] else t) for z,t in p['zones']]
            if n.startswith('bracket inner'): p['t']=1e3*q['bi']
            if n.startswith('yaw tray'): p['t']=1e3*q['tray']; p['pts']=[(min(v[0],X),v[1],v[2]) for v in p['pts']]
        for z in (1,-1): add(f'yaw tray foot {z}',q['tray'],R(z*B['tray_z'],B['blk_x'],q['front'],q['tray_y0'],B['tray_y'][0]),holes=[],rings=[])
        P=[p for p in P if p['name']!='outer bulkhead 1']
    if kind=='L2':
        q=B['L2']; T=q['top']; y9=.82; o=[]
        for p in P:
            n=p['name']
            if n=='outer bulkhead 1': continue
            if 'bulkhead' in n:
                x=p['pts'][0][0]/1e3; hw,z0,z1=q['man']; c=.05; hole=[(x,-.1,z0),(x,hw-c,z0),(x,hw,z0+c),(x,hw,z1-c),(x,hw-c,z1),(x,-.1,z1)]; out=n.startswith('outer')
                p.update(t=1e3*(q['blk2'] if out else q['blk']),cuts=[mm(hole),mm(V(x,-.1,1.2 if out else y9,T,.6))]+([] if out else [mm(V(x,-.1,.90,.25,.6))]),zones=[] if out else [(z,1e3*q['blkt']) for z,t in p['zones'] if t==1e3*B['blkt']])
            if n.startswith('yaw tray'): p['t']=1e3*q['tray']
            if n.startswith('bracket inner'): p['t']=1e3*q['bi']
            if n=='bracket deck-level plate upper': p['t']=1e3*q['bdu']; p['pts']=[(math.copysign(1e3*q['wru'],v[0]) if abs(v[0])>1e3*B['we']+1 else v[0],v[1],v[2]) for v in p['pts']]
            if n.endswith('deck'): p['zones']=[(z,{1e3*B['mid']:1e3*q['lowmid'],1e3*B['edget']:1e3*q['lowedge']}.get(t,t) if n[0]=='l' else {1e3*B['edget']:1e3*q['edgu'],1e3*B['insu']:1e3*q['insu'],1e3*B['inswu']:1e3*q['insu']}.get(t,t)) for z,t in p['zones']]
            if n=='side web': p['zones']=[(z,{1e3*B['web']:1e3*q['web']}.get(t,t)) for z,t in p['zones']]
            o.append(p)
        P=o; add('yaw tray tongue',q['tongue'],R(B['tray_z'],-q['tongue_x'],q['tongue_x'],0.,q['tongue_y']),holes=[],rings=[]); P.insert(0,P.pop()); add('yaw tray rear flange',q['flange'][2],R(B['tray_z'],*q['flange'][:2],0.,yw),holes=[],rings=[]); P.insert(0,P.pop())      # one plate with the upper tray; flange on top of the half-height rear bulkhead
    return P
# ------------------------------------------------------------------ ANKLE. z up along the stud from the ball centre. One forging: ball, neck, flared stud and the flange that closes the tibia box
AN=dict(ball=.200, neck=.110, bore=.050, fillet=.016, z_neck=.110, flare_r=.060, stud=.170, z_stud=.200, z_flange=.285, flange_t=.045, blend=.030, set_deg=14.,       # stud axis leans 14 deg to the tibia line at the ball, bent back to the box axis by the flange
 cup_od=.320, seat=.104, cup_top=.012, sole=.020, floor=.150, rib_t=.020, rib_h=.150, rib_he=.060, rib_r=.425, nrib=8, foot_r=.437)                      # socket cup: outside diameter, liner seat radius, top edge above the ball centre; foot rib and sole
# ------------------------------------------------------------------ SERVICE BRACKETS for package B. coxa: hip and knee limiter block on the outer web of one side box (either side); frame: valve bank with the yaw limiter block on shelves at the outer bulkhead
SV=dict(box=((-.315,-.155),(.422,.532),(-.235,-.035)), plate=.010, pad=.012, foot_l=.040, bolts=(4,12,.120,.160), coxa_kg=20., bank=dict(size=(.42,.40,.32),kg=80.,shelf=.005,rib=.005,n=2,depth=.36,h=.18), acc=5.)      # envelope of the block r, |t|, z; bracket plate, weld pads; bolts n, M, pitch r and z; design masses with cartridges, oil and hose ends; shock 5 g any direction (assumption, TO VERIFY by package B)
# ------------------------------------------------------------------ FEMUR. s from the hip pin, n up. Package A's box; the knee-cylinder bracket is now cut in one piece with each web (it stood 14 mm beside the web before)
FE=dict(web=.023, web2=.015, wx=.62, webn=.023, nx=1.36, hipr=(.225,.032), top=.014, top2=.012, bot=.022, bot2=.020, web_t=A.FB/2-.0115, eye=.120, eyet=.050, toe=(-.215,.300), dia=(.16,.60,1.10), diat=.008, hub=(.225,.176), knee=(.215,.166), lug=(.250,.162), lugr=(.170,.026), kneer=(.175,.030), land=.030)      # eye radius and thickness; where the bracket runs out into the web, from the pin; diaphragms; hub and boss tubes, plate disc round the lug boss
def femur_plates():
    P=[]; TF=lambda s:ip(s,A.FTOP); BF=lambda s:ip(s,A.FBOT); y=FE['web_t']; xs=[.10,.25,.45,.60,.65,1.30,1.40,1.85]; zt=lambda n,s:FE[('top' if n[0]=='t' else 'bot')+('' if s<A.FZ else '2')]; top=[(s,TF(s)-A.FTF/2) for s in xs]; bot=[(s,BF(s)+A.FTF/2) for s in xs]; rh,rk,rl=[FE[k][0]/2 for k in ('hub','knee','lug')]
    a,b=FE['toe']; Bn=lambda s:ip(s,A.FBOT)+A.FTF/2; ear=[(SK+a,Bn(SK+a)),(SK-FE['eye'],NK),(SK+FE['eye'],NK),(SK+b,Bn(SK+b))]; low=[p for p in bot if p[0]<ear[0][0]-1e-6]+ear+[p for p in bot if p[0]>ear[-1][0]+1e-6]
    for s in (1,-1):
        q=lambda L:mm([(x,s*y,z) for x,z in L]); c=lambda x,z:(1e3*x,1e3*s*y,1e3*z)
        P.append(dict(name=f'web {s}',t=1e3*FE['web'],pts=q([(0,-rh)]+low+[(A_,-rk)]+[(A_,rk)]+top[::-1]+[(0,rh)]),disks=[(c(0,0),1e3*rh+20),(c(A_,0),1e3*rk+20),(c(SK,NK),1e3*FE['eye'])],holes=[(c(0,0),1e3*rh),(c(A_,0),1e3*rk),(c(HL,0),1e3*rl),(c(SK,NK),500*A.PIN['kneebase']['D'])],rings=[(c(SK,NK),1e3*FE['eye']-12,1e3*FE['eyet']),(c(HL,0),1e3*FE['lugr'][0],1e3*FE['lugr'][1]),(c(A_,0),1e3*FE['kneer'][0],1e3*FE['kneer'][1]),(c(0,0),1e3*FE['hipr'][0],1e3*FE['hipr'][1])],zones=[(q([(FE['wx'],-.6),(2.3,-.6),(2.3,.6),(FE['wx'],.6)]),1e3*FE['web2']),(q([(FE['nx'],-.6),(2.3,-.6),(2.3,.6),(FE['nx'],.6)]),1e3*FE['webn'])]))
    e_=FE['land']      # each flange lands on the hub tubes, nearly tangent, full-penetration weld
    for n,L in (('top flange',[(e_,math.sqrt(rh**2-e_**2))]+top+[(A_-e_,math.sqrt(rk**2-e_**2))]),('bottom flange',[(e_,-math.sqrt(rh**2-e_**2))]+bot+[(A_-e_,-math.sqrt(rk**2-e_**2))])):
        for p,r in zip(L,L[1:]): P.append(dict(name=f'{n} s {p[0]:g}',t=1e3*zt(n,(p[0]+r[0])/2),pts=mm([(p[0],-y,p[1]),(r[0],-y,r[1]),(r[0],y,r[1]),(p[0],y,p[1])])))
    for x in FE['dia']: P.append(dict(name=f'diaphragm s {x:g}',t=1e3*FE['diat'],pts=mm([(x,-y,ip(x,([p[0] for p in bot],[p[1] for p in bot]))),(x,y,ip(x,([p[0] for p in bot],[p[1] for p in bot]))),(x,y,ip(x,([p[0] for p in top],[p[1] for p in top]))),(x,-y,ip(x,([p[0] for p in top],[p[1] for p in top])))])))
    return P
