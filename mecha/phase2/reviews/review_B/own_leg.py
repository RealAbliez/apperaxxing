"""Review B: own leg statics from free-body diagrams. No project module is imported.
Axes at the hip pin: r outboard, t along the pins, z up. Units N, m, Pa. Dimensions typed in from A's design.py and params.yaml."""
import numpy as np, json, math, pathlib
H=pathlib.Path(__file__).resolve().parent
FEM,TIB,ZH=2.0,1.8,1.70
HB_ARM,HB_ANG=0.60,65.0; HL=1.60            # hip cylinder: base arm and angle above horizontal, lug on femur
KB,KL=1.60,0.52; KBang,KLang=12.5,7.5        # knee cylinder: base 1.60 m from knee, 12.5 deg below the femur line; lug 7.5 deg outboard of tibia line
def poses(reach,drop,N,k,ang):
    """returns dict of arrays over reach x drop x push direction"""
    R,D,A=[x.ravel() for x in np.meshgrid(reach,drop,ang,indexing='ij')]; z=ZH+D
    L=np.hypot(R,z); keep=(L<FEM+TIB-.02); R,D,A,z,L=R[keep],D[keep],A[keep],z[keep],L[keep]
    al=np.arctan2(-z,R); be=np.arccos((FEM**2+L**2-TIB**2)/(2*FEM*L)); th=al+be
    ur,uz=np.cos(th),np.sin(th); kr,kz=FEM*ur,FEM*uz; vr,vz=(R-kr)/TIB,(-z-kz)/TIB
    Fr,Ft,Fz=k*N*np.cos(A),k*N*np.sin(A),np.full_like(A,N)
    m2=lambda ar,az,fr,fz: ar*fz-az*fr        # moment in the leg plane (r to z positive)
    # hip cylinder
    br,bz=HB_ARM*math.cos(math.radians(HB_ANG)),HB_ARM*math.sin(math.radians(HB_ANG)); lr,lz=HL*ur,HL*uz
    er,ez=lr-br,lz-bz; Lh=np.hypot(er,ez); er,ez=er/Lh,ez/Lh; Fh=-m2(R,-z,Fr,Fz)/m2(lr,lz,er,ez)
    # knee cylinder: base on the femur below the line, lug on the tibia turned outboard
    c,s=math.cos(math.radians(KBang)),math.sin(math.radians(KBang)); nr,nz=-uz,ur       # n = u turned +90 deg (upward side)
    pr,pz=kr-KB*(c*ur+s*nr),kz-KB*(c*uz+s*nz)
    c,s=math.cos(math.radians(KLang)),math.sin(math.radians(KLang)); wr,wz=-vz,vr       # outboard side of the tibia
    qr,qz=kr+KL*(c*vr+s*wr),kz+KL*(c*vz+s*wz); gr,gz=qr-pr,qz-pz; Lk=np.hypot(gr,gz); gr,gz=gr/Lk,gz/Lk
    Fk=-m2(R-kr,-z-kz,Fr,Fz)/m2(qr-kr,qz-kz,gr,gz)
    return dict(R=R,D=D,A=A,z=z,th=th,u=(ur,uz),n=(nr,nz),v=(vr,vz),w=(wr,wz),k=(kr,kz),F=(Fr,Ft,Fz),Fh=Fh,eh=(er,ez),Lh=Lh,Fk=Fk,ek=(gr,gz),Lk=Lk,lug=(lr,lz),kb=(pr,pz),kl=(qr,qz),
      hippin=np.hypot(np.hypot(Fr+Fh*er,Fz+Fh*ez),Ft),kneepin=np.hypot(np.hypot(Fr+Fk*gr,Fz+Fk*gz),Ft))
def section(p,X,which):
    """forces on the section centroid X=(r,z) from everything on the foot side: returns Fr,Ft,Fz,Mr,Mt,Mz. which: extra (force, point) in the leg plane"""
    Fr,Ft,Fz=[f.copy() for f in p['F']]; ar,az=p['R']-X[0],-p['z']-X[1]
    Mr=0*Fr-az*Ft; Mt=az*Fr-ar*Fz; Mz=ar*Ft               # a x F with a=(ar,0,az): (0*Fz-az*Ft, az*Fr-ar*Fz, ar*Ft)
    for F,e,q in which:
        fr,fz=F*e[0],F*e[1]; a,b=q[0]-X[0],q[1]-X[1]; Fr=Fr+fr; Fz=Fz+fz; Mt=Mt+b*fr-a*fz
    return Fr,Ft,Fz,Mr,Mt,Mz
def boxp(h,b,tf,tw):
    hi,bi=h-2*tf,b-2*tw; A=h*b-hi*bi; Wp=(b*h**3-bi*hi**3)/6/h; Ws=(h*b**3-hi*bi**3)/6/b; return A,Wp,Ws,2*(h-tf)*(b-tw)
def vm_box(axial,Vn,Vt,Mp,Ms,T,h,b,tf,tw):
    A,Wp,Ws,A2=boxp(h,b,tf,tw); s=abs(axial)/A+abs(Mp)/Wp+abs(Ms)/Ws; tau=abs(T)/A2/min(tf,tw)+np.maximum(abs(Vn)/(2*(h-2*tf)*tw),abs(Vt)/(2*(b-2*tw)*tf)); return np.sqrt(s*s+3*tau*tau)/1e6
def femur_vm(p,s):
    top=np.interp(s,(.10,.25,.45,.60,1.40,1.85),(.19,.25,.35,.37,.35,.21)); bot=np.interp(s,(.10,.25,.45,1.30,1.85),(-.19,-.19,-.19,-.19,-.17)); t=.022 if s<.65 else .018
    e=(top+bot)/2; u,n=p['u'],p['n']; X=(s*u[0]+e*n[0],s*u[1]+e*n[1]); sk=FEM-KB*math.cos(math.radians(KBang))
    # the knee cylinder force crosses the cut only if its femur end is on the hip side of the cut: then its rod end pushes the tibia. Otherwise it is internal.
    ex=[]
    if s>sk: ex.append((p['Fk'],p['ek'],p['kl']))
    if s<HL: ex.append((p['Fh'],p['eh'],p['lug']))
    Fr,Ft,Fz,Mr,Mt,Mz=section(p,X,ex); d=lambda a,b,q:a*q[0]+b*q[1]
    return vm_box(d(Fr,Fz,u),d(Fr,Fz,n),Ft,Mt,d(Mr,Mz,n),d(Mr,Mz,u),top-bot,.40,t,t)
def tib_dim(x): return np.interp(x,(.15,.52,1.5),(.34,.50,.24)),np.interp(x,(0,.52,1.5),(.50,.50,.275))
def tibia_vm(p,x):
    """beam theory only. closed box below x 0.92; above it a channel (two 23 mm webs + 22 mm outer flange); torsion of the open part is NOT included here, see fe_tibia.py"""
    h,b=tib_dim(x); v,w=p['v'],p['w']; ex=[(p['Fk'],p['ek'],p['kl'])] if x<KL*math.cos(math.radians(KLang)) else []; d=lambda a,b_,q:a*q[0]+b_*q[1]
    if x>=.92:
        X=(p['k'][0]+x*v[0],p['k'][1]+x*v[1]); Fr,Ft,Fz,Mr,Mt,Mz=section(p,X,ex); return vm_box(d(Fr,Fz,v),d(Fr,Fz,w),Ft,Mt,d(Mr,Mz,w),d(Mr,Mz,v),h,b,.016,.012)
    tw,tf=.023,.022; Aw,Af=2*h*tw,(b-2*tw)*tf*(x>.12); yb=math.sqrt(max(.145**2-x*x,0)); Ab=2*.023*2*yb; A=Aw+Af+Ab; e=Af*(h/2-tf/2)/A
    I=2*tw*h**3/12+Aw*e*e+Ab*e*e+2*.023*(2*yb)**3/12+Af*(h/2-tf/2-e)**2; Iz=2*(h*tw**3/12+h*tw*((b-tw)/2)**2)+Ab*((b-2*tw)/2-.0115)**2+(tf*(b-2*tw)**3/12 if x>.12 else 0)
    X=(p['k'][0]+x*v[0]+e*w[0],p['k'][1]+x*v[1]+e*w[1]); Fr,Ft,Fz,Mr,Mt,Mz=section(p,X,ex); N,Vn,Mp,Ms=d(Fr,Fz,v),d(Fr,Fz,w),Mt,d(Mr,Mz,w)
    s=abs(N)/A+abs(Ms)*(b/2)/Iz+abs(Mp)*(h/2+e)/I
    tau=abs(Vn)/(2*h*tw); return np.sqrt(s*s+3*tau*tau)/1e6
def coxa_vm(p,r):
    Fr,Ft,Fz,Mr,Mt,Mz=section(p,(r,0.),[]); return vm_box(Fr,Fz,Ft,Mt,Mz,Mr,.62,.50,.024,.022)
def tube(D,d): return math.pi/4*(D*D-d*d),math.pi/32*(D**4-d**4)/D
def pin(D,d,V,M): A,W=tube(D,d); return np.sqrt((M/W)**2+3*(V/A)**2)/1e6
def eyecouple(p,nm,sp):
    """larger of the two side reactions of a pin joint, spacing sp"""
    if nm=='hip': q=(0*p['R'],0*p['R']); f=(p['F'][0]+p['Fh']*p['eh'][0],p['F'][2]+p['Fh']*p['eh'][1])
    else: q=p['k']; f=(p['F'][0]+p['Fk']*p['ek'][0],p['F'][2]+p['Fk']*p['ek'][1])
    ar,az=p['R']-q[0],-p['z']-q[1]; Mr,Mz=-az*p['F'][1],ar*p['F'][1]
    # couple +-c on sides t=+-sp/2: moment (sp/2 t) x c *2 = sp*(cz, ., -cr) -> cz=Mr/sp, cr=-Mz/sp
    return np.max([np.hypot(f[0]/2+s*(-Mz/sp),f[1]/2+s*Mr/sp) for s in (1,-1)],0)
def run(reach=(1.38,1.88)):
    ang=np.radians(np.arange(0,360,15)); out={}
    for c,N,k,dz in (('W1',263e3,.47,.93),('W4',373e3,.384,.68),('W4D',485e3,.384,.68)):
        p=poses(np.linspace(*reach,11),np.linspace(-dz,dz,29),N,k,ang); o={}
        o['hip cylinder each, kN']=p['Fh'].max()/2e3; o['knee cylinder push / pull, kN']=[p['Fk'].max()/1e3,p['Fk'].min()/1e3]
        a=lambda D,d=0:math.pi/4*(D*D-d*d); o['hip bar']=p['Fh'].max()/2/a(.19)/1e5; o['knee bar']=max(p['Fk'].max()/a(.22),-p['Fk'].min()/(a(.22,.16)))/1e5
        o['hip pin, knee pin resultant, kN']=[p['hippin'].max()/1e3,p['kneepin'].max()/1e3]
        o['femur box, MPa']=max(femur_vm(p,s).max() for s in np.r_[np.arange(.10,1.86,.02),.649,.651,1.599,1.601]); o['tibia beam theory, MPa']=max(tibia_vm(p,x).max() for x in np.r_[np.arange(.10,1.5,.02),.119,.121,.919])
        o['tibia by x']={round(float(x),2):round(float(tibia_vm(p,x).max()),0) for x in (.1,.119,.121,.2,.4,.6,.8,.919,.921,1.2,1.49)}
        o['coxa body r -0.21, MPa']=coxa_vm(p,-.21).max(); o['coxa body r -0.31 (kingpin bore edge), gross section']=coxa_vm(p,-.31).max()
        # section through the coxa at the kingpin housing: 202 mm bore in both decks
        Fr,Ft,Fz,Mr,Mt,Mz=section(p,(-.45,0.),[]); o['moment on kingpin set, kNm']=np.hypot(Mr,Mt).max()/1e3; kp=np.hypot(Mt/.72+0*Fr,Mr/.72)+(np.hypot(Fr,Ft)+abs(Mz)/.32*(.16**2-(.16**2-.11**2))/(2*.16**2-.11**2))/2; o['kingpin radial, kN']=kp.max()/1e3
        o['kingpin, MPa']=pin(.18,.11,kp,kp*.09).max(); o['yaw torque, kNm']=abs(Mz).max()/1e3
        ch=eyecouple(p,'hip',.48); bh=eyecouple(p,'hip',.29); ck=eyecouple(p,'knee',.46); bk=eyecouple(p,'knee',.29)
        o['hip pin, MPa']=pin(.16,.07,ch,ch*.095).max(); o['hip bush, MPa']=bh.max()/.16/.105/1e6; o['knee pin, MPa']=pin(.13,.06,ck,ck*.085).max(); o['knee bush, MPa']=bk.max()/.13/.10/1e6
        f=p['Fh'].max()/2; o['hip lug pin, MPa']=float(pin(.16,.10,f,f*.14))
        # yaw bracket root: A's plate widths; radial kp, plus sideways and vertical
        o['radial per yaw bracket, kN']=kp.max()/1e3
        # ankle neck and stud: transverse force at the tibia axis
        v,w=p['v'],p['w']; Vn=np.hypot(p['F'][0]*w[0]+p['F'][2]*w[1],p['F'][1]); Na=p['F'][0]*v[0]+p['F'][2]*v[1]; A,W=tube(.095,.05); o['ankle neck bending only, MPa']=(Vn*.085/W).max()/1e6; o['ankle neck bending + axial, von Mises, MPa']=np.sqrt((Vn*.085/W+abs(Na)/A)**2+3*(Vn/A)**2).max()/1e6
        A,W=tube(.155,.05); o['stud root bending + axial at 190 mm, MPa']=(Vn*.19/W+abs(Na)/A).max()/1e6
        A,W=tube(.095,.05); o['bore surface at the gauge, 105 mm: bending, MPa']=(Vn*.105/tube(.095,.05)[1]*(.05/.095)).max()/1e6
        A_,W_,_,_=boxp(.41,.155,.035,.022)[0],boxp(.41,.155,.035,.022)[1],0,0; Rx,Rz=.25357-.02,.54378-.31; Fb=p['Fh']/2; M=abs(Rx*Fb*p['eh'][1]-Rz*Fb*p['eh'][0]); o['coxa cylinder arm root, in-plane, MPa']=(abs(Fb)/A_+M/W_).max()/1e6
        o['coxa arm: sideways lever 0.33-0.239 m, moment carried into each cheek, kNm']=(abs(Fb)*.091).max()/1e3
        out[c]={k_:(round(float(v_),1) if np.isscalar(v_) else ([round(float(q),1) for q in v_] if isinstance(v_,list) else v_)) for k_,v_ in o.items()}
    return out
if __name__=='__main__':
    o={'reach 1.38-1.88 (A report)':run(),'reach 1.38-1.79 (loads.json P2-0.8)':run((1.38,1.79))}
    json.dump(o,open(H/'own_leg.json','w'),indent=1)
    for k,v in o.items():
        print('==',k); 
        for q in v['W1']: print(f'  {q:75s}',*[v[c][q] for c in ('W1','W4','W4D')],sep='  ')
