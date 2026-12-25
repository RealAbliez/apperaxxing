"""Hip frame: 3D beam model (12 dof elements) of the spine with rigid leg stations, yaw brackets, fatigue, lifting, towing, torso frame, mass.
Run: python calc_frame.py [load factor]"""
from spectrum import *; from design import *; from calc_leg import king
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; R={}; MPa=1e6; E_,G_=210e9,81e9
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else 'G' if n.startswith(GOWN) else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:78s} {v:9.2f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
BAL=os.environ.get('BAL')      # the master list holds ten blocks. BAL=14 or BAL=0: that many blocks instead; the machine is still loaded at machine.max_mass_kg
if BAL is not None:
    nb=int(BAL); mb=nb*BL['lx']*BL['ly']*BL['t']*7850; C['masses']=[i for i in C['masses'] if not i['name'].startswith('ballast')]+([dict(name='ballast',kg=mb,pos=[BL['x0']+BL['pitch']*nb/4,0.,FZB-BL['gap']-BL['t']/2])] if nb else [])
    KM=C['max_mass_kg']/sum(i['kg'] for i in C['masses'])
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
        g=i['kg']*KM*9.81*fac*np.array(ax); o.append((p,g))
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
    kb=lambda t,b,k=4.: k*math.pi**2*E_/12/(1-.09)*(t/b)**2/MPa; print('\n== plate buckling (elastic, simply supported)'); say('top deck 8 mm between stiffeners at 350 mm: 1.5 x stress / critical',1.5*max(v[0] for v in out.values())/kb(FTM,.35),1,'-'); say('bottom deck 8 mm between stiffeners at 300 mm',1.5*max(v[0] for v in out.values())/kb(FTM,.30),1,'-'); say('side web 8 mm, 850 deep, shear + bending, one mid stiffener',1.5*max(v[0] for v in out.values())/kb(FTM,.42,5.34),1,'-'); say('femur flange, W4',1.5*177/kb(FTF2,FB-2*FTW2),1,'-'); say('tibia web x 390 deep, W4',1.5*160/kb(TTW2,.39),1,'-')
    As1,Ap=STFH*STFT,.24*FTM; y1=As1*(STFH+FTM)/2/(As1+Ap); I1=STFT*STFH**3/12+As1*((STFH+FTM)/2-y1)**2+Ap*y1**2; say('deck stiffener 80 x 6 with 240 mm of 8 mm deck as a strut, 1.2 m between bulkheads: 1.5 x stress / critical',1.5*max(v[0] for v in out.values())/(math.pi**2*E_*I1/(As1+Ap)/1.2**2/MPa),1,'-')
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
        rg=ranges(fn,ST_); D={i:damage(cat,v) for i,v in rg.items()}; w_=max(D,key=D.get); dc=damage(cat,cutting(fn)); print(f' fatigue {nme}: cat {cat}, top range {rg[w_][0][0].max()/MPa:.0f} MPa, damage {D[w_]+dc:.2f}, life {5000/max(D[w_]+dc,1e-6):.0f} h'); R['fatigue '+nme]=(D[w_]+dc,1,'-','G' if nme.startswith(GOWN) else 'OK' if D[w_]+dc<=1 else 'FAIL')
    # lifting and towing
    print('\n== lifting (factor 1.5), towing')
    mod={'hip frame with power pack, access kit':(C['masses'],['engine','cooling','pumps','fuel','hydraulic oil','central valves','hip frame','electrics','access','slew ring'])}
    mf=sum(i['kg'] for i in C['masses'] if any(i['name'].startswith(q) for q in mod['hip frame with power pack, access kit'][1]))*KM; mt=sum(i['kg'] for i in C['masses'] if i['name'].startswith(('torso','cab')))*KM
    print(f' module masses, list x {KM:.3f}: hip frame with power pack {mf/1e3:.1f} t; torso with cab {mt/1e3:.1f} t; one leg {next(i['kg'] for i in C['masses'] if i['name']=='leg L1')*KM/1e3:.2f} t; whole machine {Mm/1e3:.1f} t')
    T4=Mm*9.81*1.5*K/2/math.cos(math.radians(30)); print(f' whole-machine lift, 4 points, 2 carrying (rigid slings), 30 deg from vertical: {T4/1e3:.0f} kN per point'); t_,r_,d_=.060,.13,.100
    say('lifting eye net section, 60 mm plate, 260 wide, 100 hole',T4/(2*(r_-d_/2)*t_)/MPa,180); say('lifting eye pin bearing',T4/(.095*t_)/MPa,360); Lf=[(a*LFE[0],b*LFE[1]) for a in (1,-1) for b in (1,-1)]
    # lift: 4 eyes at x +/-3.4 over the webs, body centre of mass
    P_=massload('walk',(0,0,-1.),1.5*K); a=(cgw[0]+3.4)/6.8; tot=Mm*9.81*1.5*K
    for (x,y),s in zip(Lf,(a/2,a/2,(1-a)/2,(1-a)/2)): P_.append(((x,y,2.2),(0,0,tot*s)))
    P_[-1]=(P_[-1][0],P_[-1][1]); u,el,res=solve(P_); say('spine stress, whole-machine lift x1.5',boxs(el),180)
    TP=LD['handling']['tow_or_recovery_pull_kN']*1e3; say('spine axial from 784 kN recovery pull at one end',TP/As/MPa,180); say('tow eye, one of two, 784 kN on one (60 mm, 260 wide, 100 hole)',TP/(2*(r_-d_/2)*t_)/MPa,180)
    say('stand load, four stands, static, worst pair',Mm*9.81*K*a/2/1e3,300,'kN')
    # torso: checked by shell model, calc_torso_fe.py
    # slew crank through the ring, cylinders of package B inside the frame
    Fs=PI/4*.14**2*35e6; Ts=(Fs+PI/4*(.14**2-.09**2)*35e6)*.65; rt_,tt_=.25,TO['tct']; print(f' slew crank: tube 500 x 15 through the ring with two lug arms at 0.65 m; cylinders 140/90 at z = {SCZ}, base pins x = -0.75, y = +/-0.65; torque at 350 bar {Ts/1e3:.0f} kNm, one cylinder {Fs/1e3:.0f} kN')
    say('crank tube shear at 350 bar',Ts/(2*PI*rt_**2*tt_)/MPa,180/math.sqrt(3)); say('crank arm root bending at 350 bar (2 plates 25 x 400)',Fs*(.65-.25)/(2*.025*.40**2/6)/MPa,180)
    qw=(WK[1]-WK[0])*(WK[3]-WK[2])*4500+3000; say('walkway brackets, 2 of 80 x 80 x 6 box, 4.5 kN/m2 + 3 kN',qw/2*(WK[3]-WK[2])/2*1.5/box(.08,.08,.006,.006)[1]/MPa,180)
    # CR-D10: rear step on two cantilever brackets, 3 kN at the outer edge on one; cover 5 mm on stiffeners at 0.35 m
    say('rear step, 2 brackets 60 x 60 x 5, 3 kN at the outer edge on one, x 1.5',3e3*1.5*(STEP[1]-STEP[0])/box(.06,.06,.005,.005)[1]/MPa,180)
    sm={'step plate or grating 25 kg/m2':25*(STEP[1]-STEP[0])*(STEP[3]-STEP[2]),'two brackets':2*.6*box(.06,.06,.005,.005)[0]*RHO,'handrails, bolts':10}; print(' CR-D10 step and handrails, kg (carried by D-35 in package D; the valve cover, 45 kg, is package B):',{k:round(v) for k,v in sm.items()},round(sum(sm.values())))
    say('power-pack rails 80 x 80 x 6: 1 381 kg engine and pump line at 3 g on two rails, 1.1 m between bulkheads',1381*9.81*3/2*1.1/4/box(.08,.08,.006,.006)[1]/MPa,180)
    # masses
    bx8=box(.08,.08,.005,.005)[0]*RHO; aw=(WKR-WK[0])*(WK[3]-WK[2]); RW={'two arms 80 x 80 x 5 box with braces, 1.05 m each':2*1.05*bx8,'grating 25 kg/m2 on 0.85 x 0.65 m':25*aw,'edge frame 50 x 5 angle, 3.0 m at 3.8 kg/m':11,'ladder 1.75 m, 0.45 wide, 5 treads, folding':20,'rail, gate, hinges, latch':16,'self-dropping latch and damper (CR-D10)':8}; RW['total']=sum(RW.values()); R['right walkway and ladder']=(RW['total'],None,'kg','')
    print(' right-hand walkway and ladder:',{k:round(v) for k,v in RW.items()})
    print('\n== mass, kg'); Lx=FX[1]-FX[0]; stn=4
    PF=json.load(open(H/'results_frame_fe.json'))['plates_kg']; gg=lambda n: n.startswith(('bracket','continuation','bay','yaw tray')) or n.endswith('rim') and True; skip=('catcher','seat ring','seat step','ring drum'); mnt=('foot','hoop to ring zone','bulkhead -1.16')
    fr={'my plates, from the shell model':sum(v for n,v in PF.items() if not gg(n) and not n.startswith(skip+mnt)),'roll frame mounts: inserts, foot bulkheads, thick zone from the front hoop to the ring, bulkhead -1.16':sum(v for n,v in PF.items() if n.startswith(mnt)),'package G bay plates, from the shell model':sum(v for n,v in PF.items() if gg(n)),
     'frame ring: slew ring seat and plate for the catcher':cyl(1.96,.090,1.732)+cyl(1.732,CAT['ts'],2*CAT['bi']),'catcher lip ring, two halves, with bolts':json.load(open(H/'results_catcher.json'))['R']['lip ring, two halves, with bolts'][0],'ring drum':PI*1.90*.15*.014*RHO+16*pl(.18,.20,.010),'slew stop blocks, two lock pins and housings, slew cylinder brackets, two 25 mm deck inserts at the pins':95+32+2*pl(.40,.40,.015)+4*pl(.18,.14,.129)+20,'power-pack rails 80 x 80 x 6, six mounts, cooler feet, tank cradles, two well inserts':2*3.1*box(.08,.08,.006,.006)[0]*RHO+48+20+30+15+25,'lift, tow and jacking points':8*22+80,'inspection covers and steps in 5083 aluminium, brackets':95,'right-hand escape walkway and ladder (CR-D7)':RW['total'],'bushes, thrust rings, seals':16*4.5}
    fr['weld metal 2 %']=.02*sum(fr.values()); mfr=sum(fr.values()); print(' hip frame '+', '.join(f'{k} {v:.0f}' for k,v in fr.items())); say('hip frame mass',mfr,None,'kg')
    TM=json.load(open(H/'results_torso.json'))['mass']; to=TM; mto=sum(to.values()); print(' torso frame, from calc_torso_fe.py '+', '.join(f'{k} {v:.0f}' for k,v in to.items())); say('torso frame mass',mto,None,'kg'); say('hip frame with roll frame mounts, and torso with hook ring, together',mfr+mto,None,'kg'); say('   of that, roll frame mounts, whole plates',next(v for n,v in fr.items() if n.startswith('roll frame mounts')),None,'kg'); say('hip frame width over yaw brackets',2*(1.45+LUG_W/2),3.5,'m')
    json.dump({'R':R,'frame':fr,'torso':to,'module_t':mf/1e3},open(H/(f'results_frame_ballast{BAL}.json' if BAL is not None else 'results_frame.json'),'w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
