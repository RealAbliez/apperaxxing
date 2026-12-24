"""3D leg statics for package A. Leg-plane axes: r outboard, t sideways (along the pins), z up; origin at the hip pin.
SI inside (N, m, Pa). Geometry and loads come only from params.yaml and phase2/loads/loads.json."""
import sys,os,json,math,pathlib,numpy as np
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'common')); sys.dont_write_bytecode=True
from machine import f,P,ST,M
LD=json.load(open(H.parent/'loads/loads.json')); C=P['machine']; LG=C['leg_geometry']; LK=C['leg_linkage']
A_,B_,CX=LG['femur_m'],LG['tibia_m'],LG['coxa_m']; Hh=LG['femur_joint_height_m']; SIG=ST['weld_design_stress_mpa']*1e6
KH_,KK=LK['hip'],LK['knee']; HB=KH_['base_arm_m']; HL=KH_['lug_arm_m']; KB,KL=KK['base_arm_m'],KK['lug_arm_m']; AHB=90+KH_['offset_deg']   # D-9 linkage: arms from the pins, base angle above horizontal
BASE_H=HB*np.array([math.cos(math.radians(AHB)),0,math.sin(math.radians(AHB))])       # hip cylinder base pin on the coxa
OFB=float(os.environ.get('OFB',12.5)); OFL=OFB+KK['offset_deg']                       # own choice: split of the fixed knee offset. Base pin OFB deg below the femur line, lug OFL deg outboard of the tibia line
SK,NK=A_-KB*math.cos(math.radians(OFB)),-KB*math.sin(math.radians(OFB)); XL=KL*math.cos(math.radians(OFL))      # knee cylinder base pin on the femur (s, n); lug along the tibia
LCL={'hip':1.143,'knee':1.305}; LOP={k:LCL[k]+LK[k]['stroke_m'] for k in LCL}      # closed pin lengths, INTERFACES section 3 (hip) and section 9 (knee, CR-B17); strokes from params
AR=lambda d: math.pi/4*d*d; ROD={'hip':KH_['rod']/1e3,'knee':KK['rod']/1e3}; BO={'hip':KH_['bore']/1e3,'knee':KK['bore']/1e3}
def cylbar(which,F): n=LK[which]['n']; return np.where(F>0,F/AR(BO[which]),-F/(AR(BO[which])-AR(ROD[which])))/n/1e5
# Sizing loads of the lead's round 4: W1 263 kN at 0.47 sideways, W4 373 kN at 0.38, W5 in the ratio of loads.json. loads.json governs if it is higher.
# W4D is accidental: 1.3 x 373 = 485 kN, once in the machine's life (calc_accidental.py)
NL=lambda k,v:max(LD['foot'][k],v)*1e3; KH=P['calc']['horiz_to_vert_leg_load']
N1,N4,N5=NL('W1_walking_vertical_incl_1.3',263.),NL('W4_leg_lost_static_vertical',373.),NL('W5_one_more_foot_not_bearing_static',365.); N4D=485e3
KM=f.masses(C,'walk')[0]/sum(i['kg'] for i in C['masses'])      # the one mass rule: the list holds real masses, loads are taken at machine.max_mass_kg (D-22), so weights are list x KM. No separate growth factor anywhere
GOWN=('tibia','coxa','ball neck','stud root','yaw bracket','front yaw bracket','front deck strip','station deck strip','station strip','bulkhead to deck fillet across','bracket eye','hip cheek eye','knee cheek eye','front bracket','bracket plate')      # parts package G took over in P2-0.8: figures below are first sizing only, no pass is claimed here
LEAN=LD['foot']['W4_W5_lean_deg']; T20=math.tan(math.radians(LEAN)); RR=LD['foot']['pose_range']['reach_from_hip_m']
def rows(*a): return np.stack([np.asarray(x,float) for x in np.broadcast_arrays(*a)],-1)
def pose(r,d,N,h,q):
    """arrays: reach r, foot drop d relative to nominal, foot force (h outboard, q sideways, N up). Returns dict of geometry and forces."""
    r,d,N,h,q=[np.atleast_1d(np.asarray(x,float)) for x in np.broadcast_arrays(r,d,N,h,q)]; z=Hh+d; D=np.hypot(r,z)
    th=np.arctan2(-z,r)+np.arccos((A_**2+D**2-B_**2)/(2*A_*D)); o=0*r
    u=rows(np.cos(th),o,np.sin(th)); n=rows(-np.sin(th),o,np.cos(th)); foot=rows(r,o,-z); knee=A_*u; v=(foot-knee)/B_; F=rows(h,q,N)
    cb,sb=math.cos(math.radians(OFL)),math.sin(math.radians(OFL)); wv=rows(-v[:,2],o,v[:,0]); lugk=knee+KL*(cb*v+sb*wv); basek=SK*u+NK*n; e=lugk-basek; Lk=np.linalg.norm(e,axis=1); e/=Lk[:,None]
    my=lambda x,y:x[:,2]*y[:,0]-x[:,0]*y[:,2]                                        # moment about +t of force y at arm x
    Fk=-my(foot-knee,F)/my(lugk-knee,e)
    lugh=HL*u; g=lugh-BASE_H; Lh=np.linalg.norm(g,axis=1); g=g/Lh[:,None]; Fh=-my(foot,F)/my(lugh,g)      # total of both hip cylinders, push +
    return dict(th=th,u=u,n=n,v=v,foot=foot,knee=knee,F=F,lugk=lugk,basek=basek,ek=e,Fk=Fk,Lk=Lk,lugh=lugh,eh=g,Fh=Fh,Lh=Lh,
        hippin=F+Fh[:,None]*g,kneepin=F+Fk[:,None]*e,Mlat_hip=np.cross(foot,F),Mlat_knee=np.cross(foot-knee,F))
def femur(p,s,e):
    """internal force and moment on the femur at distance s from the hip pin, section centroid offset e above the pin line -> axial, Vn, Vt, Mpitch, Mside, torsion"""
    X=s*p['u']+e*p['n']; F=p['F'].copy(); Mo=np.cross(p['foot']-X,p['F'])
    if s>SK: G=p['Fk'][:,None]*p['ek']; F+=G; Mo+=np.cross(p['lugk']-X,G)
    if s<HL: G=p['Fh'][:,None]*p['eh']; F+=G; Mo+=np.cross(p['lugh']-X,G)
    dot=lambda a,b:(a*b).sum(1); return dot(F,p['u']),dot(F,p['n']),F[:,1],Mo[:,1],dot(Mo,p['n']),dot(Mo,p['u'])
def tibia(p,x,e=0.):
    w=rows(-p['v'][:,2],0,p['v'][:,0]); X=p['knee']+x*p['v']+e*w; F=p['F'].copy(); Mo=np.cross(p['foot']-X,p['F'])
    if x<XL: G=p['Fk'][:,None]*p['ek']; F+=G; Mo+=np.cross(p['lugk']-X,G)
    dot=lambda a,b:(a*b).sum(1); return dot(F,p['v']),dot(F,w),F[:,1],Mo[:,1],dot(Mo,w),dot(Mo,p['v'])
def box(h,b,tf,tw):
    """box: depth h, width b, flange tf, web tw -> A, Wpitch, Wside, 2*A0, area properties"""
    hi,bi=h-2*tf,b-2*tw; A=b*h-hi*bi; Iy=(b*h**3-bi*hi**3)/12; Iz=(h*b**3-hi*bi**3)/12; return A,Iy/(h/2),Iz/(b/2),2*(h-tf)*(b-tw)
def stress(w,h,b,tf,tw):
    """corner normal stress sum and von Mises with torsion and shear, Pa"""
    Fa,Vn,Vt,Mp,Ms,T=[abs(x) for x in w]; A,Wp,Ws,A2=box(h,b,tf,tw); s=Fa/A+Mp/Wp+Ms/Ws
    tau=T/(A2*min(tf,tw))+np.maximum(Vn/(2*(h-2*tf)*tw),Vt/(2*(b-2*tw)*tf)); return s,np.sqrt(s**2+3*tau**2)
AN=np.radians(np.arange(0,360,15)); DZ=.93; DZ4=.68
def grid(N,k,dz,nr=5,nd=13,ang=AN,r=RR):
    r,d,a=[x.ravel() for x in np.meshgrid(np.linspace(*r,nr),np.linspace(-dz,dz,nd),ang,indexing='ij')]; return pose(r,d,N,k*N*np.cos(a),k*N*np.sin(a)),r,d,a
def cases():
    m=lambda c:(LD[c]['foot_vertical_max']*1e3,LD[c]['foot_shear_share_max']/LD[c]['foot_vertical_max'])
    return {'W1':grid(N1,KH,DZ),'W4':grid(N4,T20,DZ4),'W5':grid(N5,T20,DZ4),'M1':grid(*m('M1_LC1'),DZ4),'M2':grid(*m('M2_LC2'),DZ4)}
