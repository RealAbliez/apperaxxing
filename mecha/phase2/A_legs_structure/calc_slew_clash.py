"""Slew ring in working loads, its bolts, end stops, travel lock, the enquiry to Liebherr; leg-to-leg, ladder and headroom clearances. The roll-over is NOT carried by the ring: see calc_catcher.py. All-pairs clash test: calc_clash.py. Run: python calc_slew_clash.py [load factor]"""
from legforce import *; from design import *
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; MPa=1e6; R={}
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:78s} {v:9.2f} {u:4s}"+(f" limit {'max' if hi else 'min'} {lim:g}  {ok}" if lim is not None else ''))
# Ring read at source: Liebherr metric catalogue p. 124 table and curve, method pp. 60-65, K_rep p. 32 (S-A1). The catalogue gives f1 = 1.4 for "double-row" rings without saying whether this four-point type counts, so the worse reading is tested and the other printed
C0,CD,DP,NB,PCI,PCE=[RING[k] for k in ('C0','CD','DP','n','Li','La')]; F1=1.4; D0=LD['slew_dead_load']; Wd=D0['mass_kg']*9.81; Md=D0['moment_kNm']*1e3
print(f"== slew ring {RING['name']} ({RING['kg']} kg, raceway {DP*1e3:.0f} mm, static rating {C0/1e3:.0f} kN). Maker method: P0 = K_rep f1 (Fa + 1.93 Fr + 4 M/D), S0 = Cstat/P0 > 1, K_rep 1.8 for hydraulic excavators; load point below the limiting-load curve; radial load above 0.25 Fa goes to Liebherr")
KREP=1.8; S0=lambda Fa,Mo,Fr: C0/KREP/F1/(Fa+4*Mo/DP+1.93*Fr); CUR=((0,7500,22017),(3150,6900,0)); lim=lambda Fa: np.interp(Fa/1e3,*CUR)*1e3; m2,m1=LD['M2_LC2'],LD['M1_LC1']; RL=LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']
cs={'M2 stall + dead load':(Wd+m2['slew_axial_from_tool']*1e3,Md+m2['slew_overturning_moment_from_tool']*1e3,m2['slew_radial']*1e3),'M1 cutting + dead load':(Wd+m1['slew_axial_from_tool']*1e3,Md+m1['slew_overturning_moment_from_tool']*1e3,m1['slew_radial']*1e3)}
k17=200/m2['tool_force_resultant_incl_1.25']; T7=json.load(open(H/'results_torso.json'))['200 kN ring loads']      # overturning, radial, slewing torque, least and largest axial from the torso model
cs['accidental tool force 200 kN, once']=(max(T7[3],.9*Wd/1e3)*1e3 if False else Wd+k17*m2['slew_axial_from_tool']*1e3,max(Md+k17*m2['slew_overturning_moment_from_tool']*1e3,T7[0]*1e3),max(k17*m2['slew_radial'],T7[1])*1e3)
cs[f'walking, {LEAN:.0f} deg lean, x1.3']=(Wd*1.3,1.3*(Md+Wd*math.tan(math.radians(LEAN))*1.4),1.3*Wd*math.tan(math.radians(LEAN)))
As30=RING['As']; pre=RING['pre']
for k,(Fa,Mo,Fr) in cs.items():
    Fa,Mo,Fr=[x*K for x in (Fa,Mo,Fr)]; T=4*Mo/(PCI*NB)-Fa/NB
    print(f' {k}: axial {Fa/1e3:.0f} kN, moment {Mo/1e3:.0f} kNm, radial {Fr/1e3:.0f} kN'); say('  static safety S0, K_rep 1.8, f1 1.4 '+k,S0(Fa,Mo,Fr),1.0,'-',False); print(f'     with f1 1.0: {S0(Fa,Mo,Fr)*F1:.2f}'); say('  moment / limiting-load curve '+k,Mo/lim(Fa),1,'-'); print(f'     curve use with K_rep applied to the loads as well: {KREP*Mo/lim(KREP*Fa):.2f}; radial/axial {Fr/Fa:.2f}'+(' > 0.25: OUTSIDE THE MAKER METHOD, so the lines above are only a guide until Liebherr answers' if Fr>.25*Fa else '')); say('  worst bolt working load / M27-10.9 preload 342 kN '+k,T/pre,1.0 if 'once' in k else .8,'-')
fa,mo,fr=cs['M1 cutting + dead load']; P_=KREP**.66*(.63*fr+Wd+2*(Md+.5*(mo-Md))/DP); rev=LD['fatigue']['cutting_h']*360*4*20/360; say('ring life / need: L10 revolutions over 0.24 M equivalent revolutions (20 deg sweeps every 10 s)',(CD/P_)**3*1e6/rev,1,'-',False)
Lr=.028; dF=4*(m1['slew_overturning_moment_from_tool']*1e3)/(PCI*NB)*.25*K; say('bolt fatigue: 25 % of the M1 moment load into the bolt',dF/As30/MPa,.737*50/1.35)
print('\n== slew end stops and travel lock: two lugs under the torso base plate, front and rear, 1.17 m from the axis. Always a pair, so the ring gets no side force'); rs=sum(STOP['r'])/2; b_=STOP['r'][1]-STOP['r'][0]; hc=STOP['z'][1]-STOP['z'][0]; LA=650/1.21
T17=max(k17*m2['slew_torque_if_slew_locked'],T7[2])*1e3*K; Fs=T17/2/rs; arm_=ZB-(STOP['z'][0]+hc/2); print(f' tool force 200 kN sideways with the torso on its stops: {T17/1e3:.0f} kNm, {Fs/1e3:.0f} kN on each of two stops'); say(' stop face pressure',Fs/b_/hc/MPa,LA); say(' lug root bending + shear, 200 x 180 mm, von Mises',math.sqrt((6*Fs*arm_/b_/STOP['lug']**2)**2+3*(1.5*Fs/b_/STOP['lug'])**2)/MPa,LA*.8)
hb=STOP['z'][1]-hc/2-FZT; say(' stop block root bending + shear, 180 x 140 mm, von Mises',math.sqrt((6*Fs*hb/b_/STOP['blk']**2)**2+3*(1.5*Fs/b_/STOP['blk'])**2)/MPa,LA*.8); say(' two 16 x 220 mm gussets under the deck at each block, bending',Fs*(hb+.1)/2/(.016*.22**2/6)/MPa,LA*.8); say(' stop load at the M2 stall, lug root, bending',6*Fs/k17*arm_/b_/STOP['lug']**2/MPa,180)
sl=[i for i in C['masses'] if i.get('slews')]; ms=sum(i['kg'] for i in sl); xs=sum(i['kg']*i.get('pos_walk',i['pos'])[0] for i in sl)/ms-C['slew']['axis'][0]; ys=sum(i['kg']*i.get('pos_walk',i['pos'])[1] for i in sl)/ms
Tw=ms*KM*9.81*(math.sin(math.radians(LEAN))+.05)*math.hypot(xs,ys)*1.3; dp=STOP['pin']; print(f' travel lock, two {dp*1e3:.0f} mm pins raised from below the deck into the lugs; holding torque walking on 25 deg with 1.3 factor: {Tw/1e3:.0f} kNm; design torque: M2 locked by mistake {m2["slew_torque_if_slew_locked"]} kNm')
V=m2['slew_torque_if_slew_locked']*1e3*K/2/rs; A=PI/4*dp**2; say(' pin shear (yield 800 at 110 mm)',V/A/MPa*4/3,800/math.sqrt(3)/1.5); say(' pin bending, 60 mm from bush to lug centre',V*.06/(PI/32*dp**3)/MPa,800/1.5); say(' pin bearing in the lug, 80 mm deep',V/dp/.08/MPa,360)
Tr=max(abs(d['M'][2]) for d in json.load(open(H/'results_roll_joint.json')).values())*1e3*K; V=Tr/2/rs; Mp,Vp=dp**3/6*800e6,A*800e6/math.sqrt(3); print(f' roll with the outer frame, torso locked at zero slew: {Tr/1e3:.0f} kNm at worst for 10 ms (package D), {V/1e3:.0f} kN on each lock pin, once'); say(' lock pin, plastic bending and shear together, once',V*.06/Mp+(V/Vp)**2,1,'-'); say(' lug: tearing beside the 120 mm bush, 80 mm deep',V/(2*(STOP['lug']-.120)/2*.080)/MPa,650/math.sqrt(3)); say(' pin housing on the 25 mm deck insert, bearing',V/(.180*.025)/MPa,650); say(' insert to the 8 mm deck, shear along two 0.40 m sides',V/(2*.40*.008)/MPa,650/math.sqrt(3))
def enquiry():
    print("\n== enquiry to Liebherr, ring "+RING['name']+": loads as the ring sees them (outer ring on the torso, axis upright)"); print('   case | axial kN | overturning kNm | radial kN | radial/axial | how often')
    for k,(Fa,Mo,Fr) in cs.items(): print(f'   {k} | {Fa/1e3:.0f} | {Mo/1e3:.0f} | {Fr/1e3:.0f} | {Fr/Fa:.2f} | '+('once in the machine life' if 'once' in k else 'rare stall, up to 1 000 times (assumed)' if 'M2' in k else 'every step on the steepest slope' if 'walking' in k else 'steady work, 3 000 h'))
    print('   1 Is the ring good for each case, since radial/axial is above 0.25? 2 Which f1 applies to this type, 1.0 or 1.4, and does K_rep 1.8 apply to the curve as well? 3 Play and tilt of the ring under each case: our catcher has 3 mm of free travel and must not touch in work.\n   4 Which three-row roller ring of about the same size would you offer if the answer to 1 is no? 5 Flatness needed for the seat, against the deflection in results_frame_fe.json. 6 Bolt tightening for 52 x M27-10.9 through the 45 mm torso seat, as studs with nuts on top.')
enquiry()
# ------------------------------------------------ plan clash
def rect(x0,x1,h): return np.array([[x0,-h],[x1,-h],[x1,h],[x0,h]])
def disc(x,r,n=16): a=np.arange(n)*2*PI/n; return np.stack([x+r/math.cos(PI/n)*np.cos(a),r/math.cos(PI/n)*np.sin(a)],1)
def disc_(p,r,n=16): return disc(0.,r,n)+p
def seg(p,a,b): t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1); return np.linalg.norm(p-(a+t*(b-a)))
def dist(A,B):     # convex polygons: separating-axis test, then vertex-edge distance
    for Q in (A,B):
        for a,b in zip(Q,np.roll(Q,-1,0)):
            n=np.array([b[1]-a[1],a[0]-b[0]]); n/=np.linalg.norm(n); u,v=A@n,B@n
            if u.max()<v.min() or v.max()<u.min(): break
        else: continue
        break
    else: return 0.
    return min([seg(p,a,b) for p in A for a,b in zip(B,np.roll(B,-1,0))]+[seg(p,a,b) for p in B for a,b in zip(A,np.roll(A,-1,0))])
def place(Q,yaw,x,y=1.45): c,s=math.cos(yaw),math.sin(yaw); return np.stack([x+Q[:,0]*s+Q[:,1]*c,y+Q[:,0]*c-Q[:,1]*s],1)
def leg(r,th): kn=CX+A_*math.cos(th); return [rect(CX+ARMR-ARM[0]/2,.80,.405),rect(.60,CX+HL*math.cos(th)+.125,.445),rect(CX,kn,.20),rect(min(CX+r,kn)-.13,kn+.18,.25),disc(CX+r,math.sqrt(FA/PI))]
def poseth(r,d=0.): z=Hh+d; D_=math.hypot(r,z); return math.atan2(-z,r)+math.acos((A_**2+D_**2-B_**2)/(2*A_*D_))
rd=math.radians; pitch=min(abs(a-b) for a,b in ((4.5,1.33),(1.33,-1.83),(-1.83,-5.0))); print(f'\n== clash, plan view (all parts projected, so height differences are ignored: conservative). Smallest leg pitch {pitch:.2f} m')
def ll(y1,y2,r1,r2,d1=0.,d2=0.): A=[place(q,y1,0.) for q in leg(r1,poseth(r1,d1))]; B=[place(q,y2,pitch) for q in leg(r2,poseth(r2,d2))]; return min(dist(a,b) for a in A for b in B)
# leg 1 (behind) yawed forward by y1 and leg 2 (in front) yawed back by y2; closing angle = y1 - y2
worst={}
for cl in range(0,71,5): worst[cl]=min(ll(rd(cl/2+o),rd(-cl/2+o),r1,r2) for o in np.arange(-(35-cl/2),35-cl/2+.1,5) for r1 in RR for r2 in RR)
print(' closing angle between neighbours (deg): smallest gap (m)',{k:round(float(v),2) for k,v in worst.items()}); ok=max(k for k,v in worst.items() if v>=.10); print(f' both neighbours at 35 deg toward each other: gap {worst[70]:.2f} m, so the interlock is essential'); print(f' -> neighbours may close by up to {ok} deg with at least 0.10 m gap'); say('leg-to-leg gap at the 50 deg interlock limit (D-11)',worst[50],.10,'m',False)
from spectrum import stance; ST_=stance(range(0,360,180))
for sel,nm in ((0,'level gait, pairs'),(10,'slope gait, one leg at a time')):
    g=9.; cmax=0; ph_={i:{round(p[0],1):(p[5],p[1]) for p in h} for i,s,a,w,h in ST_ if s==sel and a==0}; ys=[v[0] for q in ph_.values() for v in q.values()]
    for a,b in (('L2','L1'),('L3','L2'),('L4','L3')):
        for t in set(ph_[a])|set(ph_[b]):      # a swinging leg may be anywhere between its lift-off and touch-down yaw
            A1=[(*ph_[a][t],0.)] if t in ph_[a] else [(y,1.5,-.65) for y in (min(ys),max(ys))]; B1=[(*ph_[b][t],0.)] if t in ph_[b] else [(y,1.5,-.65) for y in (min(ys),max(ys))]
            for (y1,r1,d1) in A1:
                for (y2,r2,d2) in B1: cmax=max(cmax,y1-y2); g=min(g,ll(rd(y1),rd(y2),max(1.5,r1),max(1.5,r2),d1,d2))
    say(f'leg-to-leg gap, {nm}; largest closing angle {cmax:.0f} deg',g,.10,'m',False)
br_=np.array([[-LUG_WR/2,LUG_Y],[LUG_WR/2,LUG_Y],[LUG_W/2,1.45],[.15,1.60],[0,1.66],[-.15,1.60],[-LUG_W/2,1.45]]); sp=np.array([[-3,-1],[3,-1],[3,LUG_Y+.02],[-3,LUG_Y+.02]]); y35=[rd(v) for v in range(-35,36,5)]
say('coxa cylinder arms (above bracket level) to frame bracket, yaw +/-35',min(dist(place(rect(CX+ARMR-ARM[0]/2,.80,.405),y,0),br_) for y in y35),.02,'m',False); say('coxa body and yaw arms (between brackets) to spine side, yaw +/-35',min(min(dist(place(rect(-.17,.30,.27),y,0),sp),dist(place(rect(-.07,.07,.39),y,0),sp)) for y in y35),.02,'m',False)
say('femur box and hip cylinders to frame bracket, yaw +/-35',min(dist(place(rect(.62,2.08,.445),y,0),br_) for y in y35),.05,'m',False)
rT=min(np.linalg.norm(q-np.array([1.0-1.33,0.])) for y in y35 for e in [place(rect(CX+ARMR-ARM[0]/2,.80,.405),y,0.)] for a,b in zip(e,np.roll(e,-1,0)) for t in np.linspace(0,1,9) for q in [a+t*(b-a)]); print(f' torso parts below z = 2.45 m must stay within {rT-.08:.2f} m of the slew axis (0.08 m gap to the coxa arms of L2/R2); the 2.6 x 2.2 m base plate corner is at {math.hypot(1.5,1.1):.2f} m, so its corners are cut back')
# ------------------------------------------------ side view
ft=lambda s:np.interp(s,*FTOP); fb=lambda s:np.interp(s,*FBOT); s=np.linspace(.10,.8,60); gt=gb=9
for th in np.radians(np.linspace(-25,31,29)):
    c,q=math.cos(th),math.sin(th); r,z=s*c-ft(s)*q,s*q+ft(s)*c; m=r<.03; gt=min(gt,(CH/2-CTT-z[m]).min() if m.any() else 9); r,z=s*c-fb(s)*q,s*q+fb(s)*c; m=r<.03; gb=min(gb,(z[m]+CH/2-CTB).min() if m.any() else 9)
hub=CH/2-CTT-.18; print(f' femur to coxa decks, side view: top {gt*1e3:.1f} mm, bottom {gb*1e3:.1f} mm'); say('femur to coxa top deck, side view, femur -25 to +31 deg',min(gt,hub),.02,'m',False); say('femur to coxa bottom flange, side view',min(gb,hub),.02,'m',False)
print(' cylinder, lug and barrel clearances over the pose envelope: calc_linkage.py')
print('\n== walkway, ladder, cab corners and rake post')
bx=lambda x0,x1,y0,y1: np.array([[x0,y0],[x1,y0],[x1,y1],[x0,y1]]); wk=bx(*WK); X2,X3=1.33,-1.83; RS=np.linspace(*RR,4)
def gl(Q,x,ys_,ds=(-.68,0.,.68)): return min(dist(place(q,rd(y),x),Q) for y in ys_ for r in RS for d in ds for q in leg(r,poseth(r,d)))
yw=range(-35,36,5)
say('walkway (z 2.13) to leg L2 in plan, L2 yaw +/-35',gl(wk,X2,yw),.02,'m',False); say('walkway to leg L3 in plan, L3 yaw +/-35',gl(wk,X3,yw),.02,'m',False)
w0=range(-27,28,9); b=[]
for x0 in np.arange(-1.0,.21,.1): q=bx(x0,x0+LAD[1]-LAD[0],WK[3],2.15); b.append((min(gl(q,X2,w0),gl(q,X3,w0)),round(float(x0),2)))
print(' ladder start x: smallest plan gap to L2 and L3 at up to 27 deg yaw',{x:round(float(v),2) for v,x in b}); q=bx(*LAD,WK[3],2.15); say(f'ladder at x {LAD[0]} to {LAD[1]} to legs L2 and L3, gait yaw up to 27 deg',min(gl(q,X2,w0),gl(q,X3,w0)),.10,'m',False); say('ladder, passage beside legs parked within +/-5 deg (person: 0.50 m)',min(gl(q,X2,(-5,0,5)),gl(q,X3,(-5,0,5))),.50,'m',False)
# height gap: leg tops under parts that slew over them. Leg top points: femur box, hip cylinder eyes and barrels, coxa arms; z above ground
AX=np.array(C['slew']['axis'][:2],float)
def tops(r,d):
    p=pose(r,d,1,0,0); u=p['u'][0][[0,2]]; n_=p['n'][0][[0,2]]; b_=BASE_H[[0,2]]; l=p['lugh'][0][[0,2]]; o=[]
    for s_ in np.linspace(.1,1.85,15): q=s_*u+ft(s_)*n_; o+=[(q[0],t,q[1]) for t in (-.2,0,.2)]
    e=(l-b_)/np.linalg.norm(l-b_)
    for w in np.linspace(0,1,12): q=b_+w*(l-b_); o+=[(q[0],t,q[1]+.125) for t in (-.445,-.33,.33,.445)]
    o+=[(q0,t,.61) for q0 in (.0,.35) for t in (-.405,.405)]; q=p['knee'][0]; o+=[(q[0],t,q[2]+.18) for t in (-.25,.25)]; return np.array(o)+[CX,0,Hh]
def hgap(Q,zb,psis,x,side,ds,ys_):
    g=9.
    for psi in psis:
        c_,s_=math.cos(rd(psi)),math.sin(rd(psi)); V=Q-AX; W_=np.stack([AX[0]+V[:,0]*c_-V[:,1]*s_,AX[1]+V[:,0]*s_+V[:,1]*c_],1); e=np.roll(W_,-1,0)-W_; sg=np.sign((e[:,0]*np.roll(e,-1,0)[:,1]-e[:,1]*np.roll(e,-1,0)[:,0]).sum())
        for r in RS:
            for d in ds:
                T=tops(r,d)
                for y in ys_:
                    q=np.stack([x+T[:,0]*math.sin(rd(y))+T[:,1]*math.cos(rd(y)),side*(1.45+T[:,0]*math.cos(rd(y))-T[:,1]*math.sin(rd(y)))],1); q[:,1]=side*(abs(q[:,1]))
                    k=np.all(sg*(e[None,:,0]*(q[:,None,1]-W_[None,:,1])-e[None,:,1]*(q[:,None,0]-W_[None,:,0]))>=-.05,1)
                    if k.any(): g=min(g,(zb-T[k,2]).min())
    return g
cb=bx(TO['bx'][0][0],TO['bx'][1][1],.92,CBY[1]+.10); zb=CBZ-CBD[1]; stand=(-.68,0.,.68); y27=range(-27,28,9)
say('cab mount beam underside to leg L2 tops, slew 0, any stance or swing pose',hgap(cb,zb,(0,),X2,1,(-.93,-.68,0.,.68,.93),y27),.05,'m',False)
hs={a:round(float(hgap(cb,zb,(a,),X2,1,stand,(0,))),2) for a in range(-40,41,10)}; print(' height gap under the cab beams to L2 at zero leg yaw, against slew angle (9 = not above the leg):',hs); say('cab mount beam to L2 tops, slew +/-40, feet within +/-0.68 m, yaw +/-27',hgap(cb,zb,range(-40,41,10),X2,1,stand,y27),.05,'m',False); say('cab mount beam to L3 tops, same range',hgap(cb,zb,range(-40,41,10),X3,1,stand,y27),.05,'m',False)
rp=bx(1.76,2.45,-1.50,-.80); zr=2.40; say('rake post lower housing (z 2.40) to R2 tops, slew +/-40',hgap(rp,zr,range(-40,41,10),X2,-1,stand,y27),.05,'m',False); say('rake post lower housing to R2, slew 0, swinging leg',hgap(rp,zr,(0,),X2,-1,(-.93,-.68,0.,.68,.93),y27),.05,'m',False)
def over(psi):      # headroom over the walkway: does the cab block it
    c_,s_=math.cos(rd(psi)),math.sin(rd(psi)); V=bx(.0,1.70,.45,1.85)-AX; return dist(np.stack([AX[0]+V[:,0]*c_-V[:,1]*s_,AX[1]+V[:,0]*s_+V[:,1]*c_],1),bx(*LAD,WK[2],WK[3]))
ov={a:round(float(over(a)),2) for a in range(-40,41,10)}; print(' plan distance from the cab outline to the ladder head, against slew angle:',ov); print(' ladder head is free of the cab above it for slew (deg):',[a for a in range(-40,41,2) if over(a)>0])
print('\n== right-hand walkway and ladder between R2 and R3 (CR-D7), mirror image of the left but ending at x 0.05: leg gaps are at least those above by symmetry')
lr=bx(*LAD,-2.15,-WK[2]); wr=bx(WK[0],WKR,-WK[3],-WK[2]); PV=np.array(json.load(open(H.parent/'C_mining_tool/brace_data.json'))['post']['xy'])
def rot(Q,psi): c_,s_=math.cos(rd(psi)),math.sin(rd(psi)); V=np.asarray(Q,float)-AX; return AX+np.stack([V[...,0]*c_-V[...,1]*s_,V[...,0]*s_+V[...,1]*c_],-1)
def arm_(psi,sw): h_=rd(psi+sw); e=np.array([math.cos(h_),math.sin(h_)]); m=np.array([-e[1],e[0]]); p0=rot(PV,psi); return np.array([p0-.35*e+.25*m,p0-.35*e-.25*m,p0+6.2*e-.25*m,p0+6.2*e+.25*m])      # package C boom and stick in plan, 0.25 m half width, 0.35 m tail behind the post, full reach, swing +/-25 deg
pg=min(min(dist(disc_(rot(PV,a),.35),q) for q in (lr,wr)) for a in range(-40,41,5)); ag=min((min(dist(arm_(a,s_),q) for q in (lr,wr)),a,s_) for a in range(-40,41,5) for s_ in range(-25,26,5))
print(f' worst arm case: slew {ag[1]} deg, arm swing {ag[2]} deg'); say('rake post housing (0.35 m radius) to right walkway and ladder, slew +/-40',pg,.50,'m',False); say('rake arm, any swing within +/-25 deg, to right walkway and ladder, slew +/-40',ag[0],.50,'m',False)
tq=np.array([[-.30,-.70],[.10,-1.10],[2.30,-1.10],[2.30,1.10],[-.30,1.10]]); tg={a:round(float(dist(rot(tq,a),lr)),2) for a in range(-40,41,10)}; print(' torso outline (2.6 x 2.2 m, right rear corner cut back 0.40 m at all levels) to the right ladder head in plan, against slew:',tg); print(' right ladder head clear of the torso and cab above it for slew (deg):',[a for a in range(-40,41,2) if dist(rot(tq,a),lr)>0 and dist(rot(bx(.0,1.70,.45,1.85),a),lr)>0])
# CR-D10: rear step on the torso (z 2.54), swept over the frame, walkway and legs
sq=bx(*STEP[:4]); rot_=lambda q,a: (q-AX)@np.array([[math.cos(rd(a)),math.sin(rd(a))],[-math.sin(rd(a)),math.cos(rd(a))]])+AX; sw=[rot_(sq,a) for a in range(-40,41,5)]; print(f'\n== rear step (CR-D10) x {STEP[0]} to {STEP[1]}, y {STEP[2]} to {STEP[3]}, z {STEP[4]}: levels 2.95, 2.68, cover 2.40, deck 2.13 m: rises 0.27-0.28 m')
und=STEP[4]-.03-.06; say('rear step underside over package B valve cover (top 2.40)',und-COV[3],.05,'m',False); cv=bx(COV[0],COV[1],-COV[2],COV[2]); rq=min(np.linalg.norm(np.array([COV[1],y_])-AX) for y_ in np.linspace(-COV[2],COV[2],43)); say('torso parts below z 2.45 (inside their radius) to the valve cover, any slew',rq-(rT-.08),.05,'m',False); say('torso parts above z 2.45 over the valve cover',2.45-COV[3],.05,'m',False)
for s_,hd_ in ((1,'left'),(-1,'right')): lh=bx(LAD[0],LAD[1],1.10,1.72)*np.array([1,s_]); print(f'   step over the {hd_} ladder landing in plan at slew',[a for a in range(-40,41,5) if dist(rot_(sq,a),lh)<=0])
say('valve cover to the walkways and ladder heads in plan',WK[2]-COV[2],.0,'m',False)
say('rear step corner inside the walkway edge (y 1.72), slew +/-40',1.72-max(abs(q[:,1]).max() for q in sw),.05,'m',False); say('rear step to legs L2, L3, R2, R3 in plan, slew +/-40, yaw +/-27',min(gl(np.stack([q[:,0],s_*q[:,1]],1),x,y27) for q in sw[::2] for s_ in (1,-1) for x in (X2,X3)),.02,'m',False)
say('slew cylinder lugs (0.65 m radius, 0.10 m eye) to the ring bore',RING['Di']/2-.75,.05,'m',False)
print(' headroom where the torso overhangs the walkway: torso underside at least z 2.45 against walkway z 2.13')
json.dump(R,open(H/'results_slew.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
