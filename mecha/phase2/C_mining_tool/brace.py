"""Package C, brace and rake arm (AB): reach, blade, rake rate (R20), loads, cylinders, sections, mass. Run: python brace.py  (under 1 s)"""
import json,math,numpy as np
import arm as A, armstruct as B
from arm import P,ST,GROW,G
PV,ZP=np.array([2.10,-1.15]),2.70          # swing post, torso axes (x, y) and boom foot pin height
L1,L2,BH=3.20,3.00,.45                     # boom, stick, wrist height above the blade edge
BW,BHT=1.80,.65                            # blade width, height
FT,FL=45.,15.                               # kN, blade edge force in the arm plane, any direction (port relief), and sideways (swing cylinder relief yields above it)
LEG=A.legs(0); HI=np.array([5.05,1.85,A.NZ[1]]); LO=np.array([-9,-1.85,A.NZ[0]]); O={}
def solve(tx,ty,z=BH):
    best=(-9,)
    for psi in range(-40,41,5):
        c,s=math.cos(math.radians(psi)),math.sin(math.radians(psi)); pv=np.array([1+c*(PV[0]-1)-s*PV[1],s*(PV[0]-1)+c*PV[1]]); d=np.array([tx,ty])-pv; r=np.hypot(*d); sw=math.degrees(math.atan2(d[1],d[0]))-psi; h=z-ZP; D=math.hypot(r,h)
        if abs(sw)>25 or D>.985*(L1+L2): continue
        t1=math.atan2(h,r)+math.acos((L1**2+D*D-L2**2)/(2*L1*D)); E=L1*A.u(t1); e=d/r; t2=math.atan2(h-E[1],r-E[0]); w=lambda q:np.array([pv[0]+e[0]*q[0],pv[1]+e[1]*q[0],ZP+q[1]])
        p=np.vstack([A.seg(w((0,0)),w(E),12),A.seg(w(E),w((r,h)),12)]); hd=np.r_[np.full(12,.22),np.full(12,.17)]
        g=min(min((A.dseg(p,a,b)-q-hd).min() for a,b,q in LEG),(np.linalg.norm(np.maximum(np.maximum(LO-p,p-HI),0),axis=1)-hd)[4:].min())
        if g>best[0]: best=(round(float(g),2),psi,round(sw),round(float(r),2),t1,t2)
    return best
print('== REACH: blade centre on the ground; gap to front legs and frame, m')
TG={'right foothold near':(5.6,-3.4),'right foothold far':(6.2,-3.4),'toe right':(5.6,-1.8),'toe centre':(5.6,0),'toe centre far':(6.2,0),'toe left':(5.6,1.8),'left foothold near':(5.6,3.4),'left foothold far':(6.2,3.4)}
S_={k:solve(*v) for k,v in TG.items()}
for k,v in S_.items(): print(f"{k:20} x {TG[k][0]} y {TG[k][1]:5} gap {v[0]:5.2f}  torso slew {v[1]:4} swing {v[2]:4} radius {v[3]} boom {math.degrees(v[4]):.0f} stick {math.degrees(v[5]):.0f}")
O['reach']={k:dict(xy=TG[k],gap=v[0],torso_slew=v[1],swing=v[2]) for k,v in S_.items()}
print('== RAKE RATE (R20: at least 0.5 m3/min loose)'); prism=.5*BW*BHT**2/math.tan(math.radians(35))
for n,fill,cy in (('nominal',.75,25),('low: fill -33 %, cycle +20 %',.5,30)): q=prism*fill*60/cy; O['rake_'+n[:3]]=round(q,2); print(f"{n}: prism {prism:.2f} m3 x {fill} every {cy} s = {q:.2f} m3/min")
drag=prism*1.6*9.81*1.3*math.tan(math.radians(35)); print(f"force to push the full prism {drag:.0f} kN; design force {FT:.0f} kN")
print('== CYLINDERS at %.0f kN blade force, any direction in the arm plane, 320 bar'%FT)
W=dict(boom=520,stick=360,blade=430,cyl2=130); pose=[(v[4],v[5]) for v in S_.values()]+[solve(5.0+a,-2.3,z)[4:6] for a in(0,.8) for z in (.45,1.5,2.4)]
def pt(q): E=L1*A.u(q[0]); Wp=E+L2*A.u(q[1]); return E,Wp,Wp+np.array([0,-BH])
def tri(phi,lo,hi,n,bore,rod,amax,bmax,dl):
    best=(1e9,)
    for a in np.arange(.35,amax+.01,.1):
        for b in np.arange(.4,bmax+.01,.1):
            for off in range(-60,121,5):
                x=phi+math.radians(off); Ls=np.sqrt(a*a+b*b-2*a*b*np.cos(x)); ar=a*b*np.sin(x)/Ls; s=Ls.max()-Ls.min()+.03
                if ar.min()<.1 or Ls.min()<s+dl: continue
                v=np.r_[lo/ar,hi/ar]; p=max(v.max()/(n*A.area(bore)*100),-v.min()/(n*(A.area(bore)-A.area(rod))*100))
                if p<best[0]: best=(p,a,b,off,s,Ls.min(),Ls.max())
    return best
def dead(q,J): E,Wp,_=pt(q); c=np.zeros(2) if J=='S' else E; m=[(W['stick'],E+.45*L2*A.u(q[1])),(W['blade'],Wp)]+([(W['boom'],.5*E),(W['cyl2'],.6*E)] if J=='S' else []); return -sum(k*GROW*G*(x[0]-c[0]) for k,x in m)
C={}
for n,J,cnt,bore,rod,phi in (('lift','S',2,125,80,np.array([q[0] for q in pose])),('stick','E',1,160,100,np.array([q[0]-q[1] for q in pose]))):
    lev=np.array([FT*np.hypot(*(pt(q)[2]-(0 if J=='S' else pt(q)[0]))) for q in pose]); d=np.array([dead(q,J) for q in pose]); r=tri(phi,-(d+lev),-(d-lev),cnt,bore,rod,.75,1.7,.42+.0006*bore)
    C[n]=dict(n=cnt,bore=bore,rod=rod,bar=round(r[0]),stroke=round(float(r[4]),2),pins=[round(float(r[5]),2),round(float(r[6]),2)],kg_each=round(B.cyl_mass(bore,rod,r[4]))); print(n,C[n],f"joint torque {max(abs(-(d+lev)).max(),abs(d-lev).max()):.0f} kNm")
tb=FT*BHT; C['blade']=dict(n=1,bore=100,rod=70,bar=round(tb/.30/(A.area(100)-A.area(70))/100),stroke=.45,kg_each=round(B.cyl_mass(100,70,.45))); print('blade',C['blade'],'(0.30 m arm, A)')
tsw=FL*max(v[3] for v in S_.values()); C['swing']=dict(n=1,bore=125,rod=80,bar=round(tsw/.42/(A.area(125)-A.area(80))/100),stroke=.40,kg_each=round(B.cyl_mass(125,80,.40))); print('swing',C['swing'],f"holds {FL:.0f} kN sideways at full reach, 0.42 m arm; its relief yields above that")
print('== SECTIONS (S690QL, limit 180 MPa) with the design force, any direction in plane, plus the side force'); X1,X2=B.box(.40,.50,.010,.010),B.box(.34,.42,.010,.008); out={}
for n,X,c0 in (('boom foot',X1,'S'),('stick at elbow',X2,'E')):
    w=0
    for q in pose:
        E,Wp,D=pt(q); c=np.zeros(2) if c0=='S' else E; l=D-c; Md=abs(dead(q,c0)); th=q[0] if c0=='S' else q[1]; al,no=abs(l@A.u(th)),abs(l@A.nrm(th))
        sg=(FT*np.hypot(*l)+Md)/X['Wy']+FL*al/X['Wz']+FT/X['A']; ta=FL*no/(2*X['Am']*X['tw'])+FT/(2*X['h']*X['tw']); w=max(w,math.sqrt(sg**2+3*ta**2)/1e3)
    out[n]=round(w); print(f"{n}: {w:.0f} MPa, {X['kgm']:.0f} kg/m")
N=5000*P['duty']['time_split']['clearing']*3600/25; r=out['boom foot']; print(f"fatigue: {N:.0f} rake cycles; damage at FAT 71: {B.damage(71,[(r*.6,N*.9),(r,N*.1)]):.2f} with 10 % of cycles at the full design force and the rest at 60 %")
kg=dict(boom=X1['kgm']*(L1+.3)*1.45,stick=X2['kgm']*(L2+.5)*1.45,blade_and_link=430,swing_post=300,cylinders=2*C['lift']['kg_each']+C['stick']['kg_each']+C['blade']['kg_each']+C['swing']['kg_each'],hoses_pins=230); kg={k:round(v) for k,v in kg.items()}; tot=sum(kg.values())
print('== MASS before growth, kg',kg,'total',tot,'budget 3200, saved',3200-tot)
print('== LOADS ON TORSO at the swing post'); M=max(FT*np.hypot(*pt(q)[2])+abs(dead(q,'S')) for q in pose); Wt=tot*GROW*G
print(f"force {FT:.0f} kN in the arm plane and {FL:.0f} kN sideways plus {Wt:.0f} kN weight; moment {M:.0f} kNm; with 0.60 m between the post bearings {M/.6:.0f} kN each, horizontal")
O.update(cylinders=C,stress=out,mass_kg=kg,total_kg=tot,post=dict(xy=list(PV),z=ZP,moment_kNm=round(M),bearing_kN=round(M/.6),design_force_kN=FT),park='swing 20 deg outwards, blade at z about 3.2 while cutting')
fl=.12; print('flow at %.2f m/s rod speed, l/min:'%fl,{k:round(v['n']*A.area(v['bore'])*fl*6e4) for k,v in C.items()})
json.dump(O,open(A.HERE/'brace_data.json','w'),indent=1)
