"""Hip frame: 3D beam model (12 dof elements) of the spine with rigid leg stations, yaw brackets, fatigue, lifting, towing, torso frame, mass.
Run: python calc_frame.py [load factor]"""
from spectrum import *; from design import *; from calc_leg import king
K=float(sys.argv[1]) if len(sys.argv)>1 else 1.; R={}; MPa=1e6; E_,G_=210e9,81e9
def say(n,v,lim=None,u='MPa',hi=True):
    ok='' if lim is None else ('OK' if (v<=lim if hi else v>=lim) else 'FAIL'); R[n]=(float(v),lim,u,ok); print(f"{n:78s} {v:9.2f} {u:4s}"+(f" limit {lim:g}  {ok}" if lim is not None else ''))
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
    lean=math.radians(20)
    for ph in range(8):
        for fr in (0,1):
            ft=f.gait_feet(C,ph,fr); ids=list(ft)
            for az in range(0,360,45):
                uu=np.array([math.cos(math.radians(az)),math.sin(math.radians(az))]); g=np.array([(math.tan(lean)+.05)*uu[0],(math.tan(lean)+.05)*uu[1],-1.]); q=cgw[:2]+sh[ph]+cgw[2]*(math.tan(lean)+.05)*uu
                b=[ft[i]-sh[ph] for i in ids]; qb=q-sh[ph]      # body frame
                L=f.loads(b,qb,W); case('W1 walking on 25 deg, x1.3',b,L*1.3,g,1.3)
                for x in range(len(ids)):
                    bb=[b[j] for j in range(len(ids)) if j!=x]
                    if f.margin(bb,qb)>0: case('W4/W5 a further leg lost or not bearing, 25 deg, static',bb,f.loads(bb,qb,W),g)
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
    kb=lambda t,b,k=4.: k*math.pi**2*E_/12/(1-.09)*(t/b)**2/MPa; print('\n== plate buckling (elastic, simply supported)'); say('top deck 8 mm between stiffeners at 350 mm: 1.5 x stress / critical',1.5*max(v[0] for v in out.values())/kb(FTD,.35),1,'-'); say('bottom deck 8 mm between stiffeners at 300 mm',1.5*max(v[0] for v in out.values())/kb(FTBW,.30),1,'-'); say('side web 8 mm, 850 deep, shear + bending, one mid stiffener',1.5*max(v[0] for v in out.values())/kb(FTW_,.42,5.34),1,'-'); say('femur flange 16 mm x 368, W4',1.5*177/kb(.016,.368),1,'-'); say('tibia web 10 mm x 390, W4',1.5*160/kb(.010,.39),1,'-')
    # yaw brackets
    print('\n== yaw brackets on the frame (two per leg, boxed)'); CS=cases(); Al=2*LUG_T*(LUG_W+.02); Ab=2*LUG_T*LUG_WR
    def br(p):     # radial membrane, sideways bending of the bracket in plan, vertical thrust bending; four corners, signed
        F=p['F']*K; M_=np.cross(p['foot']+[CX,0,0],F); h=M_[:,1]/KSP+F[:,0]/2; Ab_,An_=.16**2,.16**2-.11**2; t_=abs(M_[:,0]/KSP)+(abs(F[:,1])+abs(M_[:,2])/LK['yaw']['arm_m']*(Ab_-An_)/(Ab_+An_))/2
        I=2*LUG_T*LUG_WR*((LUG_H-LUG_T)/2)**2; v=F[:,2]*(1.45-LUG_Y)*(LUG_H/2)/I; s=t_*(1.45-LUG_Y)/(2*LUG_T*LUG_WR**2/6); return np.stack([h/Ab+a*v+b*s for a in(1,-1) for b in (1,-1)])
    for k in ('W1','W4'):
        u,Ty,Fz=king(CS[k][0]); H_=u.max(); V=Fz.max(); I=2*LUG_T*LUG_WR*((LUG_H-LUG_T)/2)**2; Mv=V*(1.45-LUG_Y)
        say(f'bracket root at spine web, membrane + bending both ways {k}',abs(br(CS[k][0])).max()/MPa,180); An=(LUG_W-.27)*2*LUG_T+(.27-.202)*LUG_H; say(f'bracket eye net section {k}',H_/An/MPa,180); say(f'station deck strip, membrane {k} (12 mm x 950)',H_/(STL*STT)/MPa,180); say(f'spine side web shear at a station, slotted (0.55 m net height) {k}',V/(2*.55*FTW_)/MPa,180/math.sqrt(3))
        print(f'   {k}: radial {H_/1e3:.0f} kN on one bracket, vertical {V/1e3:.0f} kN')
    ST_=stance(); 
    for nme,cat,fn in (('bracket plate to side web and deck strip, full penetration T/butt, ground',71,br),('station strip to deck butt weld, two-sided',80,lambda p:br(p)*0+(np.cross(p['foot']+[CX,0,0],p['F']*K)[:,1]/KSP/(STL*STT))[None]),('bulkhead to deck fillet across the strip',80,lambda p:(np.cross(p['foot']+[CX,0,0],p['F']*K)[:,1]/KSP/(STL*STT))[None])):
        rg=ranges(fn,ST_); D={i:damage(cat,v) for i,v in rg.items()}; w_=max(D,key=D.get); dc=damage(cat,cutting(fn)); print(f' fatigue {nme}: cat {cat}, top range {rg[w_][0][0].max()/MPa:.0f} MPa, damage {D[w_]+dc:.2f}, life {5000/max(D[w_]+dc,1e-6):.0f} h'); R['fatigue '+nme]=(D[w_]+dc,1,'-','OK' if D[w_]+dc<=1 else 'FAIL')
    # lifting and towing
    print('\n== lifting (factor 1.5), towing')
    mod={'hip frame with power pack, access kit':(C['masses'],['engine','cooling','pumps','fuel','hydraulic oil','central valves','hip frame','electrics','access','slew ring'])}
    mf=sum(i['kg'] for i in C['masses'] if any(i['name'].startswith(q) for q in mod['hip frame with power pack, access kit'][1]))*1.15; mt=sum(i['kg'] for i in C['masses'] if i['name'].startswith(('torso','cab')))*1.15
    print(f' module masses with growth: hip frame with power pack {mf/1e3:.1f} t; torso with cab {mt/1e3:.1f} t; one leg {3.1*1.15:.2f} t; whole machine {Mm/1e3:.1f} t')
    T4=Mm*9.81*1.5*K/2/math.cos(math.radians(30)); print(f' whole-machine lift, 4 points, 2 carrying (rigid slings), 30 deg from vertical: {T4/1e3:.0f} kN per point'); t_,r_,d_=.060,.13,.100
    say('lifting eye net section, 60 mm plate, 260 wide, 100 hole',T4/(2*(r_-d_/2)*t_)/MPa,180); say('lifting eye pin bearing',T4/(.095*t_)/MPa,360); Lf=[(3.4,.95),(3.4,-.95),(-3.4,.95),(-3.4,-.95)]
    # lift: 4 eyes at x +/-3.4 over the webs, body centre of mass
    P_=massload('walk',(0,0,-1.),1.5*K); a=(cgw[0]+3.4)/6.8; tot=Mm*9.81*1.5*K
    for (x,y),s in zip(Lf,(a/2,a/2,(1-a)/2,(1-a)/2)): P_.append(((x,y,2.2),(0,0,tot*s)))
    P_[-1]=(P_[-1][0],P_[-1][1]); u,el,res=solve(P_); say('spine stress, whole-machine lift x1.5',boxs(el),180)
    TP=LD['handling']['tow_or_recovery_pull_kN']*1e3; say('spine axial from 784 kN recovery pull at one end',TP/As/MPa,180); say('tow eye, one of two, 784 kN on one (60 mm, 260 wide, 100 hole)',TP/(2*(r_-d_/2)*t_)/MPa,180)
    say('stand load, four stands, static, worst pair',Mm*9.81*K*a/2/1e3,300,'kN')
    # torso frame
    print('\n== torso frame: base plate 22, two main plates 25 x 900 with 200 x 25 caps, at y = +/-0.30'); Md=(LD['M2_LC2']['slew_overturning_moment_from_tool']+LD['slew_dead_load']['moment_kNm'])*1e3*K
    hm=.90; Iw=2*(.025*hm**3/12)+2*2*.20*.025*(hm/2)**2; Wm=Iw/(hm/2+.025); say('main plates in bending, M2 + dead',Md/Wm/MPa,180); Mz=LD['M2_LC2']['slew_torque_if_slew_locked']*1e3*K; Wz=2*.20*.025*2*.30*.9; say('main plate caps, sideways bending from 749 kNm slew torque',Mz/2/(Wz)/2/MPa+Md/Wm/MPa,180)
    RL=LD['cab_ROPS_ISO3471_crawler_row_over_59.5t']; Mc=RL['lateral_kN']*1e3*1.5*K; say('cab platform box (600 x 300 x 16) under ROPS lateral 756 kN at 1.5 m, yield 650 allowed',Mc/box(.30,.60,.016,.016)[2]/2/MPa,650)
    # slew crank through the ring, cylinders of package B inside the frame
    Fs=PI/4*.14**2*35e6; Ts=(Fs+PI/4*(.14**2-.09**2)*35e6)*.65; rt_,tt_=.24,.020; print(f' slew crank: tube 500 x 20 through the ring with two lug arms at 0.65 m; cylinders 140/90 at z = 1.95, base pins x = -0.75, y = +/-0.65; torque at 350 bar {Ts/1e3:.0f} kNm, one cylinder {Fs/1e3:.0f} kN')
    say('crank tube shear at 350 bar',Ts/(2*PI*rt_**2*tt_)/MPa,180/math.sqrt(3)); say('crank arm root bending at 350 bar (2 plates 25 x 400)',Fs*(.65-.25)/(2*.025*.40**2/6)/MPa,180)
    H4=max(king(CS['W4'][0])[0]); say('station deck strip through the 0.55 m crank hole, with the 45 mm seat ring as edge stiffening, W4, x 1.5 for the hole',1.5*H4/(2*.14*.045+STT*(STL-.55))/MPa,180)
    A2=C_AR['torso_loads_kN']['M2']; say('torso main plates ahead of the ring: lift cylinder base pins 2 x 808 kN at 0.45 m (package C)',2*A2['lift_base_each'][0]*1e3*.45/Wm/MPa,180); say('shoulder boss, 160 pin in 25 + 2 x 20 mm cheeks, bearing, M2',A2['shoulder_pin'][0]*1e3/.16/.065/MPa,360)
    say('brace arm post box 500 x 400 x 16 on the torso, 312 kNm (package C)',312e3*K/box(.50,.40,.016,.016)[1]/MPa,180)
    # masses
    print('\n== mass, kg'); Lx=FX[1]-FX[0]; stn=4
    fr={'top deck':pl(Lx,FW,FTD),'bottom deck':pl(Lx,FW,FTBW),'side webs':2*pl(Lx,FD-.02,FTW_)*.93,'station strips, extra thickness':stn*(pl(STL,FW,STT-FTD)+pl(STL,FW,STT-FTBW)),'yaw brackets (16)':16*(2*pl(.61,(LUG_W+LUG_WR)/2,LUG_T)+2*pl(.62,LUG_H-.036,.010)+cyl(.27,LUG_H,.202)),
     'bulkheads 10 x 8 mm, 70 % solid':10*pl(FW,FD-.02,.008)*.7,'longitudinal stiffeners 10 x (100 x 8)':10*pl(Lx,.10,.008),'yaw cylinder anchors':16*11,'slew ring seat ring and drum':cyl(2.0,.045,1.72)+PI*1.8*.22*.014*RHO+16*pl(.18,.20,.010),'lock housing, stops, slew cylinder brackets, drum windows':95,'power-pack rails and mounts':300,'lift, tow and jacking points':8*22+80,'inspection covers, steps, brackets':180,'bushes, thrust rings, seals':16*4.5}
    fr['weld metal 2 %']=.02*sum(fr.values()); mfr=sum(fr.values()); print(' hip frame '+', '.join(f'{k} {v:.0f}' for k,v in fr.items())); say('hip frame mass',mfr,10200,'kg')
    to={'base plate 22 mm':pl(2.6,2.2,.022)*.88,'main plates':2*pl(2.4,hm,.025)*.85,'caps':4*pl(2.4,.20,.025),'cross plates 5 x 14 mm':5*pl(2.0,.55,.014)*.8,'arm foot bosses, boxes':380,'brace arm post, right side':430,'cab platform box, left side':260,'side beams':2*pl(2.6,.9,.014)*.55*2,'slew crank and lock lug':cyl(.50,.38,.46)+2*pl(1.50,.40,.025)*.70+20,'decking, brackets, covers':240,'lifting eyes':60}
    to['weld metal 2 %']=.02*sum(to.values()); mto=sum(to.values()); print(' torso frame '+', '.join(f'{k} {v:.0f}' for k,v in to.items())); say('torso frame mass',mto,5000,'kg'); say('hip frame width over yaw brackets',2*(1.45+LUG_W/2),3.5,'m')
    json.dump({'R':R,'frame':fr,'torso':to,'module_t':mf/1e3},open(H/'results_frame.json','w'),indent=1); print('\nFAILS:',[k for k,v in R.items() if v[3]=='FAIL'])
