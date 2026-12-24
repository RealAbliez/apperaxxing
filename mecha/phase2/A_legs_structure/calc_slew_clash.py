"""Slew ring, bolts, travel lock; clash checks in plan and side view. Run: python calc_slew_clash.py [load factor]"""
from legforce import *; from design import *
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; MPa=1e6; R={}
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:78s} {v:9.2f} {u:4s}"+(f" limit {'max' if hi else 'min'} {lim:g}  {ok}" if lim is not None else ''))
# Liebherr KUD01800-050VJ15-900-000, product page figures from a search excerpt (grade B)
C0,CD,DP,NB,PCI,PCE=13028e3,1168e3,1.800,36,1.695,1.905; D0=LD['slew_dead_load']; Wd=D0['mass_kg']*9.81; Md=D0['moment_kNm']*1e3
print('== slew ring Liebherr KUD01800-050VJ15 (raceway 1 800 mm, static rating 13 028 kN). Limiting-load curve not reachable; static factor from the ball-load formula C0/(Fa + 4M/D + 2 Fr tan45)')
S0=lambda Fa,Mo,Fr: C0/(Fa+4*Mo/DP+2*Fr); m2,m1=LD['M2_LC2'],LD['M1_LC1']; RL=LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']
cs={'M2 stall + dead load':(Wd+m2['slew_axial_from_tool']*1e3,Md+m2['slew_overturning_moment_from_tool']*1e3,m2['slew_radial']*1e3),'M1 cutting + dead load':(Wd+m1['slew_axial_from_tool']*1e3,Md+m1['slew_overturning_moment_from_tool']*1e3,m1['slew_radial']*1e3)}
cs['M2 with the travel lock left in (749 kNm on one pin)']=(cs['M2 stall + dead load'][0],cs['M2 stall + dead load'][1],m2['slew_torque_if_slew_locked']*1e3/.75+m2['slew_radial']*1e3)
cs['walking, 20 deg lean, x1.3']=(Wd*1.3,1.3*(Md+Wd*math.tan(math.radians(20))*1.4),1.3*Wd*math.tan(math.radians(20)))
ropsM=RL['lateral_kN']*1e3*(4.9-2.19); cs['ROPS lateral 756 kN at z = 4.9 m + dead load']=(Wd,Md+ropsM,RL['lateral_kN']*1e3)
As30=561e-6; pre=.7*1000e6*As30
for k,(Fa,Mo,Fr) in cs.items():
    Fa,Mo,Fr=[x*K for x in (Fa,Mo,Fr)]; T=4*Mo/(PCI*NB)-Fa/NB
    print(f' {k}: axial {Fa/1e3:.0f} kN, moment {Mo/1e3:.0f} kNm, radial {Fr/1e3:.0f} kN'); say('  static factor',S0(Fa,Mo,Fr),1.45 if 'ROPS' not in k else 1.0,'-',False); say('  worst bolt working load / M30-10.9 preload 393 kN',T/pre,.8 if 'ROPS' not in k else 1.0,'-')
fa,mo,fr=cs['M1 cutting + dead load']; P_=.75*fr+Wd+2*(Md+.5*(mo-Md))/DP; rev=LD['fatigue']['cutting_h']*360*4*20/360; say('ring life / need: L10 revolutions over 0.24 M equivalent revolutions (20 deg sweeps every 10 s)',(CD/P_)**3*1e6/rev,1,'-',False)
Lr=.028; dF=4*(m1['slew_overturning_moment_from_tool']*1e3)/(PCI*NB)*.25*K; say('bolt fatigue: 25 % of the M1 moment load into the bolt',dF/As30/MPa,.737*50/1.35)
print('\n== slew travel lock: one 90 mm pin at 0.75 m radius, double shear, spring-in, hydraulic out')
sl=[i for i in C['masses'] if i.get('slews')]; ms=sum(i['kg'] for i in sl); xs=sum(i['kg']*i.get('pos_walk',i['pos'])[0] for i in sl)/ms-C['slew']['axis'][0]; ys=sum(i['kg']*i.get('pos_walk',i['pos'])[1] for i in sl)/ms
Tw=ms*1.15*9.81*(math.sin(math.radians(20))+.05)*math.hypot(xs,ys)*1.3; print(f' holding torque walking on 25 deg with 1.3 factor: {Tw/1e3:.0f} kNm; design torque: M2 locked by mistake {m2["slew_torque_if_slew_locked"]} kNm')
V=m2['slew_torque_if_slew_locked']*1e3*K/.75; A=PI/4*.09**2; say(' pin shear (34CrNiMo6, yield 800 at 90 mm)',V/2/A/MPa,800/math.sqrt(3)/1.5); say(' pin bending, 60 mm plate between 2 x 35 mm',V/4*(.035+.065/2)/(PI/32*.09**3)/MPa,800/1.5); say(' pin bearing on 60 mm plate',V/.09/.06/MPa,360)
# ------------------------------------------------ plan clash
def rect(x0,x1,h): return np.array([[x0,-h],[x1,-h],[x1,h],[x0,h]])
def disc(x,r,n=16): a=np.arange(n)*2*PI/n; return np.stack([x+r/math.cos(PI/n)*np.cos(a),r/math.cos(PI/n)*np.sin(a)],1)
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
def leg(r,th): kn=CX+A_*math.cos(th); return [rect(.30,.80,.405),rect(.60,CX+HL*math.cos(th)+.10,.42),rect(CX,kn,.20),rect(min(CX+r,kn)-.13,kn+.18,.25),disc(CX+r,math.sqrt(FA/PI))]
def poseth(r,d=0.): z=Hh+d; D_=math.hypot(r,z); return math.atan2(-z,r)+math.acos((A_**2+D_**2-B_**2)/(2*A_*D_))
rd=math.radians; pitch=min(abs(a-b) for a,b in ((4.5,1.33),(1.33,-1.83),(-1.83,-5.0))); print(f'\n== clash, plan view (all parts projected, so height differences are ignored: conservative). Smallest leg pitch {pitch:.2f} m')
def ll(y1,y2,r1,r2,d1=0.,d2=0.): A=[place(q,y1,0.) for q in leg(r1,poseth(r1,d1))]; B=[place(q,y2,pitch) for q in leg(r2,poseth(r2,d2))]; return min(dist(a,b) for a in A for b in B)
# leg 1 (behind) yawed forward by y1 and leg 2 (in front) yawed back by y2; closing angle = y1 - y2
worst={}
for cl in range(0,71,5): worst[cl]=min(ll(rd(cl/2+o),rd(-cl/2+o),r1,r2) for o in np.arange(-(35-cl/2),35-cl/2+.1,5) for r1 in RR for r2 in RR)
print(' closing angle between neighbours (deg): smallest gap (m)',{k:round(float(v),2) for k,v in worst.items()}); ok=max(k for k,v in worst.items() if v>=.10); say('leg-to-leg gap, both neighbours at 35 deg toward each other',worst[70],.10,'m',False); print(f' -> neighbours may close by up to {ok} deg with at least 0.10 m gap')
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
say('coxa cylinder arms (above bracket level) to frame bracket, yaw +/-35',min(dist(place(rect(.30,.80,.405),y,0),br_) for y in y35),.02,'m',False); say('coxa body and yaw arms (between brackets) to spine side, yaw +/-35',min(min(dist(place(rect(-.17,.30,.27),y,0),sp),dist(place(rect(-.07,.07,.39),y,0),sp)) for y in y35),.02,'m',False)
say('femur box and hip cylinders to frame bracket, yaw +/-35',min(dist(place(rect(.62,1.9,.44),y,0),br_) for y in y35),.05,'m',False)
rT=min(np.linalg.norm(q-np.array([1.0-1.33,0.])) for y in y35 for e in [place(rect(.30,.80,.405),y,0.)] for a,b in zip(e,np.roll(e,-1,0)) for t in np.linspace(0,1,9) for q in [a+t*(b-a)]); print(f' torso parts below z = 2.45 m must stay within {rT-.08:.2f} m of the slew axis (0.08 m gap to the coxa arms of L2/R2); the 2.6 x 2.2 m base plate corner is at {math.hypot(1.5,1.1):.2f} m, so its corners are cut back')
# ------------------------------------------------ side view
ft=lambda s:np.interp(s,*FTOP); fb=lambda s:np.interp(s,*FBOT); s=np.linspace(.10,.8,60); gt=gb=9
for th in np.radians(np.linspace(-25,31,29)):
    c,q=math.cos(th),math.sin(th); r,z=s*c-ft(s)*q,s*q+ft(s)*c; m=r<.03; gt=min(gt,(CH/2-CTT-z[m]).min() if m.any() else 9); r,z=s*c-fb(s)*q,s*q+fb(s)*c; m=r<.03; gb=min(gb,(z[m]+CH/2-CTB).min() if m.any() else 9)
hub=CH/2-CTT-.18; say('femur to coxa top deck, side view, femur -25 to +31 deg',min(gt,hub),.02,'m',False); say('femur to coxa bottom flange, side view',min(gb,hub),.02,'m',False)
g=9
for r in np.linspace(*RR,4):
    for d in np.linspace(-.93,.93,25):
        p=pose(r,d,1,0,0); u,v=p['u'][0],p['v'][0]; b,l=p['basek'][0],p['lugk'][0]; e=(l-b)/np.linalg.norm(l-b)
        for t in np.linspace(.12,p['Lk'][0]-.25,20): q=b+t*e; sq=q@u; g=min(g,fb(sq)-(q@p['n'][0])-.132)       # barrel top to femur underside
say('knee cylinder barrel (264 mm assumed) to femur underside',g,.01,'m',False); g=9
for r in np.linspace(*RR,4):
    for d in np.linspace(-.93,.93,25):
        p=pose(r,d,1,0,0); v=p['v'][0]; w=np.array([-v[2],0,v[0]]); w=w if w@(p['basek'][0]-p['knee'][0])>0 else -w; k=p['knee'][0]; b,l=p['basek'][0],p['lugk'][0]; e=(l-b)/np.linalg.norm(l-b); c=np.array([v@(k*0)+TOPEN[1],np.interp(TOPEN[1],*TH)/2]); a=np.array([(l-k)@v,(l-k)@w]); f_=np.array([-e@v,-e@w]); t=(c-a)@f_; g=min(g,(np.cross(np.r_[f_,0],np.r_[c-a,0])[2]*-1)-.080)
say('knee cylinder rod to the start of the tibia inner flange',g,.01,'m',False)
say('hip cylinder barrel (216 mm assumed) to femur side',EH-.108-FB/2,.01,'m',False)
json.dump(R,open(H/'results_slew.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
