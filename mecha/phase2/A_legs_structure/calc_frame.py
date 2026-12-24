"""Hip frame: 3D beam model (12 dof elements) of the spine with rigid leg stations, yaw brackets, fatigue, lifting, towing, torso frame, mass.
Run: python calc_frame.py [load factor]"""
from spectrum import *; from design import *; from calc_leg import king
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; R={}; MPa=1e6; E_,G_=210e9,81e9
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:78s} {v:9.2f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
BAL=os.environ.get('BAL')      # BAL=1: 6.5 t of ballast hung under the spine, everything else reduced so that the machine still weighs its 76.5 t maximum
if BAL:
    g_=1+P['calc']['mass_growth_allowance']; m0=sum(i['kg'] for i in C['masses']); nb=BL['n'][0]*BL['n'][1]; mb=nb*BL['lx']*BL['ly']*BL['t']*7850; q_=(m0*g_-mb)/(m0*g_)
    C['masses']=[dict(i,kg=i['kg']*q_) for i in C['masses']]+[dict(name='ballast',kg=mb/g_,pos=[BL['x0']+BL['pitch']*BL['n'][0]/2,0.,FZB-BL['gap']-BL['t']/2])]
Mm,cgw=f.masses(C,'walk'); W=Mm*9.81; feet={i['id']:np.array(i['foot'],float) for i in C['legs']}; ZF=1.70
hd=FD-FTD; hw=FW-FTW_; A0=hd*hw; J=.8*4*A0**2/(hw/FTD+hw/FTBW+2*hd/FTW_)     # 0.8: allowance for the yaw-cylinder slots at each station (assumption)
As=FW*(FTD+FTBW)+2*hd*FTW_
def sec(eff): b=FW*eff; A=b*(FTD+FTBW)+2*hd*FTW_; y=(b*FTD*hd+2*hd*FTW_*hd/2)/A; I=b*FTD*(hd-y)**2+b*FTBW*y**2+2*(FTW_*hd**3/12+FTW_*hd*(hd/2-y)**2); return A,y,I
_,yb,Iy=sec(1.); Iz=(FTD+FTBW)*FW**3/12+2*hd*FTW_*(hw/2)**2
XN=sorted(set([FX[0],FX[1],1.0,0.,-1.,-3.,-4.]+[v[0] for v in feet.values()]+[-3.4,2.9])); n=len(XN)
C_AR=json.load(open(H.parent/'C_mining_tool/arm_data.json'))
def ke(L):
    a=E_*As/L; t=G_*J/L; k=np.zeros((12,12))
    for i,j,v in ((0,0,a),(0,6,-a),(6,6,a),(3,3,t),(3,9,-t),(9,9,t)): k[i,j]=k[j,i]=v
    for I,(w,r),s in ((Iz,(1,5),1),(Iy,(2,4),-1)):
        d=[w,r,w+6,r+6]; q=E_*I/L**3*np.array([[12,6*L*s,-12,6*L*s],[6*L*s,4*L*L,-6*L*s,2*L*L],[-12,-6*L*s,12,-6*L*s],[6*L*s,2*L*L,-6*L*s,4*L*L]]); k[np.ix_(d,d)]+=q
    return k
KG=np.zeros((6*n,6*n))
for e in range(n-1): KG[6*e:6*e+12,6*e:6*e+12]+=ke(XN[e+1]-XN[e])
def solve(P):
    """P: list of (point xyz, force xyz). Self-balanced sets; inertia relief spreads any residual. Returns nodal disp and element end forces"""
    Q=np.zeros(6*n)
    for p,F in P:
        p,F=np.array(p,float),np.array(F,float); i=int(np.argmin([abs(x-p[0]) for x in XN])); Q[6*i:6*i+3]+=F; Q[6*i+3:6*i+6]+=np.cross(p-np.array([XN[i],0,ZF]),F)
    fx=[0,1,2,3,4,5]; fr=np.setdiff1d(np.arange(6*n),fx); u=np.zeros(6*n); u[fr]=np.linalg.solve(KG[np.ix_(fr,fr)],Q[fr]); res=np.linalg.norm((KG@u-Q)[:6]); el=[ke(XN[e+1]-XN[e])@u[6*e:6*e+12]-0 for e in range(n-1)]; return u,el,res
def massload(pose_,ax,fac=1.,psi=0.):
    """gravity plus horizontal field: ax = unit gravity direction vector"""
    o=[]
    for i in C['masses']:
        p=np.array(i.get('pos_'+pose_,i['pos']),float); a=np.array([*C['slew']['axis'],0.])
        if i.get('slews') and psi: v=p-a; p=a+np.array([v[0]*math.cos(psi)-v[1]*math.sin(psi),v[0]*math.sin(psi)+v[1]*math.cos(psi),v[2]])
        g=i['kg']*(1+P['calc']['mass_growth_allowance'])*9.81*fac*np.array(ax); o.append((p,g))
    return o
def boxs(el,eff=.75,bimom=1.10):
    """worst nominal stress, MPa: bending with 75 % effective deck width (shear lag), 10 % added for warping and distortion between bulkheads"""
    A,y,I=sec(eff); m=0
    for q in el:
        for s in (0,6):
            N,Vy,Vz,T,My,Mz=[abs(v) for v in q[s:s+6]]; sg=N/As+My*max(y,hd-y)/I+Mz*(FW/2)/Iz; tau=T/(2*A0*FTBW)+Vz/(2*hd*FTW_); m=max(m,math.sqrt((sg*bimom)**2+3*tau**2))
    return m/MPa
if __name__=='__main__':
    print(f'{n-1} beam elements; == spine box {FW} x {FD} m: Iy {Iy*1e3:.2f}e-3 m4, J {J*1e3:.2f}e-3 m4, GJ {G_*J/1e6:.0f} MNm2, EIy {E_*Iy/1e6:.0f} MNm2')
    out={}; relv=[]
    def case(name,sup,L,grav,fac=1.,pose_='walk',tool=None,psi=0.):
        """sup foot xy, L loads; horizontal reaction shared in proportion"""
        P_=massload(pose_,grav,fac*K,psi)
        if tool: P_.append((tool[0],np.array(tool[1])*K))
        Ft=-sum(F for _,F in P_); Lz=np.array(L)*K
        fr_=[np.array([Ft[0]*N/Lz.sum(),Ft[1]*N/Lz.sum(),N]) for N in Lz]; sp=np.array([q[:2] for q in sup]); d_=sp-sp.mean(0)      # shear with vertical load, then a rotation field that balances the yaw moment
        mz=-(sum(np.cross(np.array(p,float),F)[2] for p,F in P_)+sum(p[0]*F[1]-p[1]*F[0] for p,F in zip(sup,fr_))); 
        for p,F,e in zip(sup,fr_,d_): P_.append(((p[0],p[1],0.),F+mz/(d_**2).sum()*np.array([-e[1],e[0],0])))
        u,el,res=solve(P_); s=boxs(el); T=max(abs(q[3]) for q in el); B=max(max(abs(q[4]),abs(q[10])) for q in el); tw=[u[6*i+3] for i in range(n)]
        if s>out.get(name,(0,))[0]: out[name]=(s,T,B,max(tw)-min(tw),res/W)
    sh=np.array(C['gait']['body_shift_xy_per_phase'],float); S=[]
    lean=math.radians(LEAN)
    for ph in range(8):
        for fr in (0,1):
            ft=f.gait_feet(C,ph,fr); ids=list(ft)
            for az in range(0,360,45):
                uu=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); g=np.array([(math.tan(lean)+.05)*uu[0],(math.tan(lean)+.05)*uu[1],-1.]); q=cgw[:2]+sh[ph]+cgw[2]*(math.tan(lean)+.05)*uu
                b=[ft[i]-sh[ph]+C['gait']['uphill_shift_m']*uu for i in ids]; qb=q-sh[ph]      # body frame
                L=f.loads(b,qb,W); case('W1 walking on 25 deg at the 21 deg lean trip, x1.3',b,L*1.3,g,1.3)
                for x in range(len(ids)):
                    bb=[b[j] for j in range(len(ids)) if j!=x]
                    if f.margin(bb,qb)>0: case('W4/W5 a further leg lost or not bearing, 21 deg lean, static',bb,f.loads(bb,qb,W),g)
    NT_=[0,0]; CL_=dict(C); CL_['gait']=dict(C['gait'],phases=C['gait_level']['pairs'],body_shift_xy_per_phase=C['gait']['body_shift_xy_per_phase'][:4]); shl=np.array(CL_['gait']['body_shift_xy_per_phase'],float)      # level gait: two legs swing, six stand; checked with a 10 deg lean
    for ph in range(len(shl)):
        for fr in (0,1):
            ft=f.gait_feet(CL_,ph,fr); b=[ft[i]-shl[ph] for i in ft]
            for az in range(0,360,45):
                uu=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); tn=math.tan(math.radians(10))+.05; qb=cgw[:2]+cgw[2]*tn*uu; g=(tn*uu[0],tn*uu[1],-1.)
                if f.margin(b,qb)>0: case('level gait, six feet, 10 deg lean, x1.3',b,f.loads(b,qb,W)*1.3,g,1.3)
                for x in range(len(b)):
                    bb=b[:x]+b[x+1:]; NT_[0]+=1
                    if f.margin(bb,qb)>0: case('level gait, a further leg lost (five feet), 10 deg lean, static',bb,f.loads(bb,qb,W),g)
                    else: NT_[1]+=1
    print(f' level gait with a further leg lost: {NT_[1]} of {NT_[0]} combinations are outside the support polygon (tip onto the lifted legs), not a stress case')
    al=[feet[i] for i in ('L1','L2','R3','R4')]; Lq=np.linalg.lstsq(np.array([[1]*4,[p[0] for p in al],[p[1] for p in al]]),W*np.array([1,cgw[0],cgw[1]]),rcond=None)[0]
    case('uneven ground: only L1, L2, R3, R4 bearing (torsion case)',al,Lq,(0,0,-1.)); al=[feet[i] for i in ('L1','L4','R1','R4')]; case('uneven ground: only the four corner feet bearing (hogging/sagging)',al,np.linalg.lstsq(np.array([[1]*4,[p[0] for p in al],[p[1] for p in al]]),W*np.array([1,cgw[0],cgw[1]]),rcond=None)[0],(0,0,-1.))
    case('uneven ground: only the middle four feet bearing',[feet[i] for i in ('L2','L3','R2','R3')],f.loads([feet[i] for i in ('L2','L3','R2','R3')],cgw[:2],W),(0,0,-1.))
    t=C['tool']; FA_=list(feet.values())
    for lc,F0 in (('M1 cutting',f.working_force_kN(t)),('M2 stall',t['max_cutting_force_kN'])):
        for cn,p in t['cut_points'].items():
            p=np.array(p,float); psi=f.heading(C,p); cg=f.cog_slewed(C,psi)
            for k,Fv in f.tool_forces(t,np.array([-1.,0,0]),F0*1250,1.,'any'):
                if k[0]%45 or k[1]%45: continue
                N=W-Fv[2]; Mo=np.cross(cg,[0,0,-W])+np.cross(p,Fv); q=np.array([Mo[1],-Mo[0]])/N
                if f.margin(FA_,q)>0: case(lc,FA_,f.loads(FA_,q,N),(0,0,-1.),pose_='mine',tool=(p,Fv),psi=psi)
    print('case, worst nominal stress in the spine, torsion, bending, end-to-end twist, out-of-balance/weight')
    for k,v in out.items(): print(f'  torsion {v[1]/1e3:5.0f} kNm, bending {v[2]/1e3:5.0f} kNm, twist {math.degrees(v[3]):.3f} deg, residual {v[4]:.1e}'); say('spine '+k,v[0],180)
    L19=feet['L1'][0]-feet['L4'][0]; kt=G_*J/L19; print(f' torsion stiffness between end leg stations ({L19} m): {kt/1e6:.0f} MNm/rad = {kt*math.pi/180/1e3:.0f} kNm/deg')
    tw=out['uneven ground: only L1, L2, R3, R4 bearing (torsion case)']; print(f' foot height change from frame twist in the torsion case: {tw[3]*3.4*1e3:.1f} mm at y = 3.4 m; twist needed to follow 0.15 m of uneven ground across the end feet would take {kt*(.15/6.8)/1e3:.0f} kNm, so the legs, not the frame, must follow the ground')
    # leg structure deflection, unit load, W1 vertical at nominal stance
    d=0
    p0=pose(1.5,0.,N1*K,0,0); pu=pose(1.5,0.,1.,0,0); from calc_leg import ft,fb,fz,th_,tb,tz
    for s in np.linspace(.1,1.95,38): a,b=ft(s),fb(s); A,Wp,_,_=box(a-b,FB,*fz(s)); d+=femur(p0,s,(a+b)/2)[3][0]*femur(pu,s,(a+b)/2)[3][0]/(E_*Wp*(a-b)/2)*.05
    for x in np.linspace(.05,1.6,32): A,Wp,_,_=box(th_(x),tb(x),*tz(x)); d+=tibia(p0,x)[3][0]*tibia(pu,x)[3][0]/(E_*Wp*th_(x)/2)*.05
    print(f' leg steel bending deflection at the foot, W1 vertical, nominal stance: {d*1e3:.1f} mm (plus oil compression, package B)')
    # plate buckling
    kb=lambda t,b,k=4.: k*math.pi**2*E_/12/(1-.09)*(t/b)**2/MPa; print('\n== plate buckling (elastic, simply supported)'); say('top deck 8 mm between stiffeners at 350 mm: 1.5 x stress / critical',1.5*max(v[0] for v in out.values())/kb(FTD,.35),1,'-'); say('bottom deck 8 mm between stiffeners at 300 mm',1.5*max(v[0] for v in out.values())/kb(FTBW,.30),1,'-'); say('side web 8 mm, 850 deep, shear + bending, one mid stiffener',1.5*max(v[0] for v in out.values())/kb(FTW_,.42,5.34),1,'-'); say('femur flange, W4',1.5*177/kb(FTF2,FB-2*FTW2),1,'-'); say('tibia web x 390 deep, W4',1.5*160/kb(TTW2,.39),1,'-')
    As1,Ap=STFH*.008,.24*FTD; y1=As1*(STFH+FTD)/2/(As1+Ap); I1=.008*STFH**3/12+As1*((STFH+FTD)/2-y1)**2+Ap*y1**2; say('deck stiffener 90 x 8 with 240 mm of deck as a strut, 1.2 m between bulkheads: 1.5 x stress / critical',1.5*max(v[0] for v in out.values())/(math.pi**2*E_*I1/(As1+Ap)/1.2**2/MPa),1,'-')
    # yaw brackets
    print('\n== yaw brackets on the frame (two per leg, boxed)'); CS=cases(); Al=2*LUG_T*(LUG_W+.02); Ab=2*LUG_T*LUG_WR
    def br(p,WR=LUG_WR,ecc=0.,LT=LUG_T,yl=1.45-LUG_Y):     # yl: distance from the kingpin line to the section (root by default); radial membrane, sideways bending of the bracket in plan, vertical thrust bending; four corners, signed
        F=p['F']*K; M_=np.cross(p['foot']+[CX,0,0],F); h=M_[:,1]/KSP+F[:,0]/2; Ab_,An_=.16**2,.16**2-.11**2; t_=abs(M_[:,0]/KSP)+(abs(F[:,1])+abs(M_[:,2])/LK['yaw']['arm_m']*(Ab_-An_)/(Ab_+An_))/2
        g_=yl/(1.45-LUG_Y); wy=LUG_W+(WR-LUG_W)*g_; Ab=2*LT*wy; I=Ab*((LUG_H-LT)/2)**2; v=F[:,2]*yl*(LUG_H/2)/I; s=(t_*yl+abs(h)*ecc*g_)/(2*LT*wy**2/6); return np.stack([h/Ab+a*v+b*s for a in(1,-1) for b in (1,-1)])
    WF=FX[1]-(4.5-LUG_WR/2); EF=4.5-(FX[1]+4.5-LUG_WR/2)/2; brf=lambda p,yl=1.45-LUG_Y: br(p,WF,EF,LUG_TF,yl); YL=np.linspace(.135,1.45-LUG_Y,8); STF=FSTL; print(f' front brackets (L1, R1): root cut to {WF:.2f} m to end with the recessed spine, {EF*1e3:.0f} mm off centre, plates {LUG_TF*1e3:.0f} mm; deck strip there {STF:.2f} m wide, 12 mm')
    for k in ('W1','W4','W5'):
        u,Ty,Fz=king(CS[k][0]); H_=u.max(); V=Fz.max(); I=2*LUG_T*LUG_WR*((LUG_H-LUG_T)/2)**2; Mv=V*(1.45-LUG_Y)
        print('   along the bracket from the eye edge to the root:',[round(float(abs(br(CS[k][0],yl=y)).max())/MPa) for y in YL],'front',[round(float(abs(brf(CS[k][0],y)).max())/MPa) for y in YL]); say(f'yaw bracket, eye edge to spine web, membrane + bending both ways {k}',max(abs(br(CS[k][0],yl=y)).max() for y in YL)/MPa,LIMP); say(f'front yaw bracket (L1, R1), recessed spine {k}',max(abs(brf(CS[k][0],y)).max() for y in YL)/MPa,LIMP); say(f'front deck strip (L1, R1) {k}',H_/(STF*STT)/MPa,LIMP); An=(LUG_W-.27)*2*LUG_T+(.27-.202)*LUG_H; say(f'bracket eye net section {k}',H_/An/MPa,LIMP); say(f'station deck strip, membrane {k}',H_/(STL*STT)/MPa,LIMP); say(f'spine side web shear at a station, slotted (0.55 m net height) {k}',V/(2*.55*FTW_)/MPa,180/math.sqrt(3))
        print(f'   {k}: radial {H_/1e3:.0f} kN on one bracket, vertical {V/1e3:.0f} kN')
    ST_=stance(); 
    for nme,cat,fn in (('bracket plate to side web and deck strip, full penetration T/butt, ground',71,br),('front bracket L1/R1 to side web, recessed spine',71,brf),('station strip to deck butt weld, two-sided',80,lambda p:br(p)*0+(np.cross(p['foot']+[CX,0,0],p['F']*K)[:,1]/KSP/(STL*STT))[None]),('bulkhead to deck fillet across the strip',80,lambda p:(np.cross(p['foot']+[CX,0,0],p['F']*K)[:,1]/KSP/(STL*STT))[None])):
        rg=ranges(fn,ST_); D={i:damage(cat,v) for i,v in rg.items()}; w_=max(D,key=D.get); dc=damage(cat,cutting(fn)); print(f' fatigue {nme}: cat {cat}, top range {rg[w_][0][0].max()/MPa:.0f} MPa, damage {D[w_]+dc:.2f}, life {5000/max(D[w_]+dc,1e-6):.0f} h'); R['fatigue '+nme]=(D[w_]+dc,1,'-','OK' if D[w_]+dc<=1 else 'FAIL')
    # lifting and towing
    print('\n== lifting (factor 1.5), towing')
    mod={'hip frame with power pack, access kit':(C['masses'],['engine','cooling','pumps','fuel','hydraulic oil','central valves','hip frame','electrics','access','slew ring'])}
    mf=sum(i['kg'] for i in C['masses'] if any(i['name'].startswith(q) for q in mod['hip frame with power pack, access kit'][1]))*1.15; mt=sum(i['kg'] for i in C['masses'] if i['name'].startswith(('torso','cab')))*1.15
    print(f' module masses with growth: hip frame with power pack {mf/1e3:.1f} t; torso with cab {mt/1e3:.1f} t; one leg {next(i['kg'] for i in C['masses'] if i['name']=='leg L1')*1.15/1e3:.2f} t; whole machine {Mm/1e3:.1f} t')
    T4=Mm*9.81*1.5*K/2/math.cos(math.radians(30)); print(f' whole-machine lift, 4 points, 2 carrying (rigid slings), 30 deg from vertical: {T4/1e3:.0f} kN per point'); t_,r_,d_=.060,.13,.100
    say('lifting eye net section, 60 mm plate, 260 wide, 100 hole',T4/(2*(r_-d_/2)*t_)/MPa,180); say('lifting eye pin bearing',T4/(.095*t_)/MPa,360); Lf=[(3.4,.95),(3.4,-.95),(-3.4,.95),(-3.4,-.95)]
    # lift: 4 eyes at x +/-3.4 over the webs, body centre of mass
    P_=massload('walk',(0,0,-1.),1.5*K); a=(cgw[0]+3.4)/6.8; tot=Mm*9.81*1.5*K
    for (x,y),s in zip(Lf,(a/2,a/2,(1-a)/2,(1-a)/2)): P_.append(((x,y,2.2),(0,0,tot*s)))
    P_[-1]=(P_[-1][0],P_[-1][1]); u,el,res=solve(P_); say('spine stress, whole-machine lift x1.5',boxs(el),180)
    TP=LD['handling']['tow_or_recovery_pull_kN']*1e3; say('spine axial from 784 kN recovery pull at one end',TP/As/MPa,180); say('tow eye, one of two, 784 kN on one (60 mm, 260 wide, 100 hole)',TP/(2*(r_-d_/2)*t_)/MPa,180)
    say('stand load, four stands, static, worst pair',Mm*9.81*K*a/2/1e3,300,'kN')
    # torso frame
    print('\n== torso frame: base plate 22, two main plates 25 x 855 with 200 x 25 caps, at y = +/-0.30'); Md=(LD['M2_LC2']['slew_overturning_moment_from_tool']+LD['slew_dead_load']['moment_kNm'])*1e3*K
    hm=HM; Iw=2*(.025*hm**3/12)+2*2*.20*.025*(hm/2)**2; Wm=Iw/(hm/2+.025); say('main plates in bending, M2 + dead',Md/Wm/MPa,180); Mz=LD['M2_LC2']['slew_torque_if_slew_locked']*1e3*K; Wz=2*.20*.025*2*.30*.9; say('main plate caps, sideways bending from 749 kNm slew torque',Mz/2/(Wz)/2/MPa+Md/Wm/MPa,180)
    # cab mount beams: D's corner loads at 1.2 overstrength, so the limit is yield: S960QL, 960 MPa to 53 mm, taken as 860 beside the welds (assumption). Welds and pads stay at 650. Lateral shear acts 0.10 m above the beam
    Tc,Vc,Vx=869e3*K,316e3*K,LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']['longitudinal_kN']*1e3*1.2/4*K
    print(f' cab mount beams at x = {CBX}, corners at y = {CBY}, top z = {CBZ}; one end pulls 869 kN while the other pushes 869 kN, 316 kN sideways per corner')
    def cbm(y): h_=np.interp(y,(.30,.60,.92),(CBD[0],CBD[0],CBD[1])); return Tc*max(CBY[1]-y,0)-Tc*max(CBY[0]-y,0)+Vc*(2 if y<CBY[0] else 1)*(.10+h_/2),h_
    w_=[]
    for y in (.325,.45,.60,.92,1.2,1.5):
        M_,h_=cbm(y); A,Wp,Ws,A2=box(h_,CBB,CBT,CBW_); sg=M_/Wp+Vc*2/A; tau=Tc/(2*(h_-2*CBT)*CBW_); w_.append(math.sqrt(sg**2+3*tau**2)/MPa)
    print('   von Mises along the beam',[round(float(x)) for x in w_]); say('cab mount beam, corner loads at 1.2 overstrength',max(w_),860); say('cab mount beam web buckling, bending, at yield case',cbm(.6)[0]/box(CBD[0],CBB,CBT,CBW_)[1]/(23.9*math.pi**2*E_/12/.91*(CBW_/(CBD[0]-2*CBT))**2),1,'-')
    F2=cbm(.30)[0]/.60; say('main plate web under the beam couple (over the ring at x 0.11 and 1.69), shear on 0.855 m',F2/(.025*HM)/MPa,650/math.sqrt(3)); say('beam to main plate weld, 2 x 600 mm x 8 mm full penetration webs',(F2)/(2*.576*CBW_)/MPa,650/math.sqrt(3))
    say('mount pad: 4 x M30-10.9 tapped into 45 mm pad, thread shear',Tc/4/(PI*.030*.036*.75)/MPa,650/math.sqrt(3))
    # slew crank through the ring, cylinders of package B inside the frame
    Fs=PI/4*.14**2*35e6; Ts=(Fs+PI/4*(.14**2-.09**2)*35e6)*.65; rt_,tt_=.24,.020; print(f' slew crank: tube 500 x 20 through the ring with two lug arms at 0.65 m; cylinders 140/90 at z = 1.95, base pins x = -0.75, y = +/-0.65; torque at 350 bar {Ts/1e3:.0f} kNm, one cylinder {Fs/1e3:.0f} kN')
    say('crank tube shear at 350 bar',Ts/(2*PI*rt_**2*tt_)/MPa,180/math.sqrt(3)); say('crank arm root bending at 350 bar (2 plates 25 x 400)',Fs*(.65-.25)/(2*.025*.40**2/6)/MPa,180)
    H4=max(king(CS['W4'][0])[0]); say('station deck strip through the 0.55 m crank hole, with the 45 mm seat ring as edge stiffening, W4, x 1.5 for the hole',1.5*H4/(2*.14*.045+STT*(STL-.55))/MPa,180)
    A2=C_AR['torso_loads_kN']['M2']; Fs_,Fl_,Fy_=max(1469,A2['shoulder_pin'][0])*1e3*K,max(814,A2['lift_base_each'][0])*1e3*K,141e3*K; print(f' package C loads, M2: shoulder {Fs_/1e3:.0f} kN a side with {Fy_/1e3:.0f} kN sideways, lift base {Fl_/1e3:.0f} kN each, rake post 312 kNm (limit 180: M2 is a working stall case)')
    W1p=Wm/2; say('main plate ahead of the ring, lift base load square to the plate, 0.47 m arm',Fl_*.47/W1p/MPa+Fl_/(HM*.025+2*.2*.025)/MPa*.5,180); say('main plate shear between shoulder pin and lift base, 1.0 m of plate',(1355e3*K)/(.025*1.0)/MPa,180/math.sqrt(3))
    say('shoulder boss, 160 pin in 25 + 2 x 20 mm cheeks, bearing, M2',Fs_/.16/.065/MPa,360); say('shoulder boss net section, 360 mm wide boss',Fs_/((.36-.16)*.065)/MPa,180); Az,Wz_,*_=box(.25,.25,.0125,.0125); say('lift base cross tube 250 x 250 x 12.5, pins 0.14 m outside the main plates',Fl_*.14/Wz_/MPa,180)
    say('shoulder sideways 141 kN: transverse plate 600 x 12 between the main plates, 0.78 m high, bending',Fy_*.78/(.025*.20*.6+.012*.6**2/6)/MPa,180); A,Wp,Ws,A2_=box(.40,.50,.016,.016); say('rake post cantilever box 500 x 400 x 16, 312 kNm in bending',312e3*K/min(Wp,Ws)/MPa,180); say('rake post cantilever box, 312 kNm as torsion',312e3*K/(A2_*.016)/MPa,180/math.sqrt(3)); say('rake post box root at the main plate, couple over 0.6 m into 25 mm plate, shear on 0.4 m',312e3*K/.6/(.4*.025)/MPa,180/math.sqrt(3))
    qw=(WK[1]-WK[0])*(WK[3]-WK[2])*4500+3000; say('walkway brackets, 2 of 80 x 80 x 6 box, 4.5 kN/m2 + 3 kN',qw/2*(WK[3]-WK[2])/2*1.5/box(.08,.08,.006,.006)[1]/MPa,180)
    # roll-over through the torso cross plates: ring load q0 cos on the outer bolt circle (outer ring on the torso, inner ring on the frame), cantilever outside the main plates at y 0.30
    RM=(LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']['lateral_kN']*(4.9-2.212)+LD['slew_dead_load']['moment_kNm'])*1e3*K; r_=RING['La']/2; ph=np.linspace(math.asin(.30/r_),PI-math.asin(.30/r_),400); Mx=np.trapezoid(RM/(PI*r_**2)*np.sin(ph)*(r_*np.sin(ph)-.30)*r_,ph)
    a1,a2=.012*.55,.022*.40; yb_=(a2*.011+a1*.297)/(a1+a2); Ic=a2*(yb_-.011)**2+a1*(.297-yb_)**2+.012*.55**3/12; say('torso cross plates, 3 x 12 x 550 with 400 mm of base plate each, roll-over (yield 650)',Mx/(3*Ic/(.572-yb_))/MPa,650)
    say('ring drum on the frame, 1.90 m x 14 mm, roll-over, x 2 for the windows',2*RM/(PI*.95**2*.014)/MPa,355)
    # CR-D10: rear step on two cantilever brackets, 3 kN at the outer edge on one; cover 5 mm on stiffeners at 0.35 m
    say('rear step, 2 brackets 60 x 60 x 5, 3 kN at the outer edge on one, x 1.5',3e3*1.5*(STEP[1]-STEP[0])/box(.06,.06,.005,.005)[1]/MPa,180)
    sm={'step plate or grating 25 kg/m2':25*(STEP[1]-STEP[0])*(STEP[3]-STEP[2]),'two brackets':2*.6*box(.06,.06,.005,.005)[0]*RHO,'handrails, bolts':10}; print(' CR-D10 step and handrails, kg (carried by D-35 in package D; the valve cover, 45 kg, is package B):',{k:round(v) for k,v in sm.items()},round(sum(sm.values())))
    # masses
    bx8=box(.08,.08,.005,.005)[0]*RHO; aw=(WKR-WK[0])*(WK[3]-WK[2]); RW={'two arms 80 x 80 x 5 box with braces, 1.05 m each':2*1.05*bx8,'grating 25 kg/m2 on 0.85 x 0.65 m':25*aw,'edge frame 50 x 5 angle, 3.0 m at 3.8 kg/m':11,'ladder 1.75 m, 0.45 wide, 5 treads, folding':20,'rail, gate, hinges, latch':16,'self-dropping latch and damper (CR-D10)':8}; RW['total']=sum(RW.values()); R['right walkway and ladder']=(RW['total'],None,'kg','')
    print(' right-hand walkway and ladder:',{k:round(v) for k,v in RW.items()})
    print('\n== mass, kg'); Lx=FX[1]-FX[0]; stn=4
    fr={'top deck':pl(Lx,FW,FTD),'bottom deck':pl(Lx,FW,FTBW),'side webs':2*pl(Lx,FD-.02,FTW_)*.93,'front end plate, extra over a bulkhead':pl(FW,FD,FBE-.008)*.7,'front brackets, extra thickness':4*2*pl(.61,(LUG_W+.80)/2,LUG_TF-LUG_T),'station strips, extra thickness':(stn-1)*(pl(STL,FW,STT-FTD)+pl(STL,FW,STT-FTBW))+2*pl(FSTL,FW,STT-FTD),'yaw brackets (16)':16*(2*pl(.61,(LUG_W+LUG_WR)/2,LUG_T)+2*pl(.62,LUG_H-.036,.010)+cyl(.27,LUG_H,.202)),
     'bulkheads 10 x 8 mm, 70 % solid':10*pl(FW,FD-.02,.008)*.7,'longitudinal stiffeners 10 x (90 x 8)':10*pl(Lx,STFH,.008),'yaw cylinder anchors':16*11,'slew ring seat ring and drum':cyl(1.96,.045,1.74)+PI*1.90*.22*.014*RHO+16*pl(.18,.20,.010),'lock housing, stops, slew cylinder brackets, drum windows':95,'power-pack rails and mounts':300,'lift, tow and jacking points':8*22+80,'inspection covers, steps, brackets':180,'right-hand escape walkway and ladder (CR-D7)':RW['total'],'bushes, thrust rings, seals':16*4.5}
    fr['weld metal 2 %']=.02*sum(fr.values()); mfr=sum(fr.values()); print(' hip frame '+', '.join(f'{k} {v:.0f}' for k,v in fr.items())); say('hip frame mass',mfr,None,'kg')
    to={'base plate 22 mm':pl(2.6,2.2,.022)*.88,'main plates':2*pl(2.4,hm,.025)*.85,'caps':4*pl(2.4,.20,.025),'cross plates 3 x 12 mm':3*pl(2.0,.55,.012)*.8,'lift base cross tube':box(.25,.25,.0125,.0125)[0]*.88*RHO,'arm foot bosses, boxes':380,'brace arm post, right side':430,'cab mount beams':2*sum(box(h_,CBB,CBT,CBW_)[0]*L_*RHO for h_,L_ in ((CBD[0],.90),(.525,.32),(CBD[1],.96))),'cab mount pads and diaphragms':4*(pl(.28,.28,.045)+pl(.28,.42,.010)),'left edge beam, deck plate at z 2.95':2*pl(1.45,.20,.008)+pl(1.45,1.35,.005)*.5,'side beam, right':pl(2.6,.9,.012)*.55*2,'slew crank and lock lug':cyl(.50,.425,.46)+2*pl(1.50,.40,.025)*.70+20,'decking, brackets, covers':240,'lifting eyes':60,'seat ring for the slew ring, 42 mm let into the base plate':cyl(2.045,.018,1.905)}
    to['weld metal 2 %']=.02*sum(to.values()); mto=sum(to.values()); print(' torso frame '+', '.join(f'{k} {v:.0f}' for k,v in to.items())); say('torso frame mass',mto,None,'kg'); say('hip frame width over yaw brackets',2*(1.45+LUG_W/2),3.5,'m')
    json.dump({'R':R,'frame':fr,'torso':to,'module_t':mf/1e3},open(H/('results_frame_ballast.json' if BAL else 'results_frame.json'),'w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
