"""Cutting arm model: geometry, linkage, clearance, loads. Used by calc.py. Frame as INTERFACES.md; arm plane uses r = radius from the
waist axis (x = 1.0 + r at zero slew) and z. SI, kN, m. Rock-cutting and machine data come only from 00_master/params.yaml."""
import sys,math,pathlib,numpy as np
sys.dont_write_bytecode=True; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'common'))
from machine import f,P,ST,M
C0=M(); G=9.81e-3; AX=np.array(C0['slew']['axis'],float); T=C0['tool']
GROW=1+P['calc']['mass_growth_allowance']
# ---------------------------------------------------------------- design (package C)
S=np.array([0.90,3.00])          # shoulder pin (r,z): x = 1.90
L1,L2=2.65,1.15                  # boom shoulder-elbow, stick elbow-wrist
HITCH=0.30                       # wrist pin to KEMROC mounting face
TOOL_A,R=2.15,T['drum_diameter_m']/2     # catalogue length A (mounting face to drum tip, reading of the drawing TO VERIFY); drum radius
LT=HITCH+TOOL_A-R                # wrist pin to drum centre
CG_T=LT-0.75                     # cutter CoG 0.75 m behind drum centre (params, A)
# joint linkages: base/lug given in the frame of the inboard body / outboard body
LIFT=dict(n=2,bore=200,rod=140,base=(0.54,-0.59),lug=(2.20,-0.38))    # base rel. shoulder (torso frame, r and z); lug along/normal to boom from shoulder
STICK=dict(n=2,bore=180,rod=125,base=(-0.20,0.65),lug=(-0.85,0.38))  # base along/normal to boom from shoulder; lug along/normal to stick from elbow
TILT=dict(n=1,bore=220,rod=140,base=(-0.70,0.20),hlen=0.80,hoff=162.)  # base along/normal to stick from elbow; hitch horn length and angle from the tool axis (points back over the stick, away from the rock)
CAB=dict(c=np.array([0.90,1.15,3.925]),h=np.array([0.85,0.70,0.875]))   # package D cab: x 0.05-1.75, y 0.45-1.85, z 3.05-4.80
NOSE=[(4.85,0.,1.05),(4.975,1.05,1.85)]; NZ=(1.27,2.13)   # frame front x for |y| from-to: spine (A has 5.05; 4.85 is the recess asked for), yaw brackets; deck levels from A
HW=dict(boom=.30,stick=.29,tool=.35,drum=.40); HD=dict(boom=.40,stick=.37,tool=.35)   # half widths, half depths of the bodies
u=lambda a:np.array([math.cos(a),math.sin(a)]); nrm=lambda a:np.array([-math.sin(a),math.cos(a)]); rad=math.radians
BZ,BB=[0.3,0.9,1.6,3.0,4.5,6.0],[-90,-84,-70,-52,-30,-8]
beta=lambda z:float(np.interp(z,BZ,BB))              # tool pitch law, deg, + up: vertical at the toe, pointing up at the crest
def ik(r,z,b=None):
    """joint angles (rad) boom, stick, tool for the drum centre at (r,z) with tool pitch b (deg); None if out of reach"""
    b=rad(beta(z) if b is None else b); W=np.array([r,z])-LT*u(b); d=W-S; D=np.hypot(*d)
    if D>.985*(L1+L2) or D<abs(L1-L2)*1.02: return None
    a=math.atan2(d[1],d[0]); t1=a+math.acos((L1**2+D*D-L2**2)/(2*L1*D)); E_=S+L1*u(t1); t2=math.atan2(*(W-E_)[::-1]); return t1,t2,b
# strengthened details: hole d, total thickness t, outer radius Ro, m; thickness t0 already in the hand weights of calc.py; how many on boom, stick, hitch
LG=dict(shoulder=dict(d=.160,t=.162,R=.200,t0=.150,n=(2,0,0)),elbow=dict(d=.140,t=.138,R=.165,t0=.100,n=(2,2,0)),wrist=dict(d=.130,t=.141,R=.140,t0=.080,n=(0,2,2)),
        tail=dict(d=.100,t=.116,R=.115,t0=.070,n=(2,2,0)),lift=dict(d=.110,t=.176,R=.145,t0=.100,n=(2,0,0)),tilt=dict(d=.120,t=.164,R=.125,t0=.090,n=(0,1,1)))
BOX=dict(boom=(.60,.80,.023,.018),boom_root=(.60,.80,.028,.018),stick=(.58,.74,.023,.016),tail=(.58,.0325,.018),hitch=(.50,.50,.023,.023)); ROOT=1.45      # boom_root: thicker plates over the first ROOT m from the shoulder
WELD=dict(tail=.015,lift=.020,tilt=.017)     # fillet throat of the lug welds, m
def pts(q):
    t1,t2,b=q; E_=S+L1*u(t1); W=E_+L2*u(t2); return dict(S=S,E=E_,W=W,D=W+LT*u(b),CT=W+CG_T*u(b))
def lift(t1,g=LIFT): B=S+np.array(g['base']); A=S+g['lug'][0]*u(t1)+g['lug'][1]*nrm(t1); return B,A
def stick(t1,t2,g=STICK): E_=S+L1*u(t1); return S+g['base'][0]*u(t1)+g['base'][1]*nrm(t1),E_+g['lug'][0]*u(t2)+g['lug'][1]*nrm(t2)
def tilt(t2,b,W=np.zeros(2),g=TILT): return W-L2*u(t2)+g['base'][0]*u(t2)+g['base'][1]*nrm(t2),W+g['hlen']*u(b+rad(g['hoff']))
ln=lambda z:None if z is None else float(np.hypot(*(z[1]-z[0])))
def arms(q,h=1e-4):
    """cylinder length and signed moment arm dL/dq for each joint; tilt also reacts on the stick through b-t2"""
    t1,t2,b=q; o={}
    for k,fn,x in (('lift',lambda x:ln(lift(x)),t1),('stick',lambda x:ln(stick(t1,x)),t2),('tilt',lambda x:ln(tilt(t2,x)),b)):
        l0,a,c=fn(x),fn(x+h),fn(x-h)
        if None in (l0,a,c): return None
        o[k]=(l0,(a-c)/(2*h))
    return o
area=lambda d:math.pi*d*d/4e6
def cap(g,push,bar): return g['n']*(area(g['bore']) if push else area(g['bore'])-area(g['rod']))*bar*100   # kN
# ---------------------------------------------------------------- clearance: distance from arm bodies to frame nose, cab, front legs, ground
def seg(a,b,n=9): return a+np.linspace(0,1,n)[:,None]*(b-a)
def dseg(p,a,b):
    """distance from points p (n,3) to segment a-b"""
    d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def legs(raise_=0.0,dx=0.0):
    """front-leg capsules (a,b,radius). raise_: ground under the foot higher than nominal; dx: foot placed further back"""
    g=C0['leg_geometry']; o=[]
    for s in (1,-1):
        H=np.array([4.5,1.9*s,g['femur_joint_height_m']]); F=np.array([4.5-dx,3.4*s,raise_]); d=F-H; w=np.array([d[0],d[1],0]); rh=np.linalg.norm(w); w/=rh
        D=math.hypot(rh,d[2]); al=math.acos((g['femur_m']**2+D*D-g['tibia_m']**2)/(2*g['femur_m']*D)); th=math.atan2(d[2],rh)+al
        up=np.array([0,0,1.]); K=H+g['femur_m']*(math.cos(th)*w+math.sin(th)*up); Bc=H+.23*w+.50*up; Lg=H+1.4*(math.cos(th)*w+math.sin(th)*up)
        o+=[(H,K,.30),(K,F,.24),(Bc,Lg,.15),(F,F+[0,0,.2],math.sqrt(C0['foot_area_m2']/math.pi))]
    return o
def body3(q,psi):
    """sample points on the arm bodies in 3D: dict name -> (points, half depth used as radius)"""
    p=pts(q); t1,t2,b=q; c,s=math.cos(psi),math.sin(psi)
    def w(P2,y): return np.array([[AX[0]+r*c-y*s,AX[1]+r*s+y*c,z] for r,z in P2])
    o={}
    for n,a,e in (('boom',p['S'],p['E']),('stick',p['E'],p['W']),('tool',p['W'],p['D']-R*u(b))):
        o[n]=(np.vstack([w(seg(a,e),y) for y in (-HW[n]+.1,0,HW[n]-.1)]),HD[n])
    ring=p['D']+R*np.array([u(a) for a in np.linspace(0,2*math.pi,24,endpoint=False)]); o['drum']=(np.vstack([w(ring,y) for y in (-.4,0,.4)]),0.); return o
def clearance(q,psi,L=None,nose=NOSE):
    """min gap (m) of moving bodies to: frame, front legs, ground, cab (cab turns with the arm)"""
    B=body3(q,psi); L=legs() if L is None else L; g=dict(frame=9,legs=9,ground=9,cab=9)
    for n,(p,hd) in B.items():
        ay=np.abs(p[:,1])
        for x,y0,y1 in nose: g['frame']=min(g['frame'],(np.sqrt(np.maximum(p[:,0]-x,0)**2+np.maximum(np.maximum(y0-ay,ay-y1),0)**2+np.maximum(np.maximum(NZ[0]-p[:,2],p[:,2]-NZ[1]),0)**2)-hd).min())
        g['legs']=min(g['legs'],min(dseg(p,a,b).min()-r-hd for a,b,r in L))
        if n!='drum': g['ground']=min(g['ground'],p[:,2].min()-hd*(abs(math.cos(q[2])) if n=='tool' else 1))
        else: g['ground']=min(g['ground'],p[:,2].min())
    c,s=math.cos(psi),math.sin(psi)
    for n,(p,hd) in B.items():       # cab box in torso axes: side gap when the body passes beside it, else distance
        d=p[:,:2]-AX; loc=np.c_[AX[0]+d[:,0]*c+d[:,1]*s,-d[:,0]*s+d[:,1]*c,p[:,2]]; e=np.maximum(np.abs(loc-CAB['c'])-CAB['h'],0)
        ov=np.c_[np.maximum(e[:,0]-hd,0),np.maximum(e[:,1]-.1,0),np.maximum(e[:,2]-hd,0)]; g['cab']=min(g['cab'],np.linalg.norm(ov,axis=1).min())
    return {k:float(v) for k,v in g.items()}
RELIEF_BAR=(130,58,130,122,99,51)   # fixed port reliefs RV9, final (package B, lead): lift, stick, tilt push side; lift, stick, tilt pull side; same with the cutter on or off
RELIEF_OLD=(184,66,80,156,202,177)  # earlier package B set, for comparison only
REL=(-56,-9)                     # tool-to-stick angle range of the tilt linkage, deg
def pose(r,z,psi=0.,need=.10,L=None):
    """tool pitch nearest the law that is reachable, inside the tilt range, clear of everything, body behind the cut face"""
    b0=beta(z); best=None
    for b in sorted(np.arange(-95,61,2.5),key=lambda b:abs(b-b0)):
        q=ik(r,z,b)
        if q is None or not REL[0]<=math.degrees(q[2]-q[1])<=REL[1] or arms(q) is None: continue
        g=clearance(q,psi,L); m=min(g['frame'],g['legs'],g['cab'])
        if m>=need: return q,g
        if best is None or m>best[2]: best=(q,g,m)
    return (best[0],best[1]) if best else None
# ---------------------------------------------------------------- weights: (kg before growth, body, position along/normal in that body's frame)
W0=dict(boom=1500,stick=900,hitch=330,liftcyl=470,stickcyl=330,tiltcyl=260,hoses=250,cutter=3650)
def weights(q,m=None):
    """list of (name, kN incl. growth, point) for the arm"""
    m=m or W0; p=pts(q); t1,t2,b=q; B,A=lift(t1); Bs,As=stick(t1,t2); x=[('boom',S+.52*L1*u(t1)),('liftcyl',(B+A)/2),('stickcyl',.6*Bs+.4*As),('hoses',S+.6*L1*u(t1)),('stick',p['E']+.42*L2*u(t2)),('tiltcyl',p['E']+.45*L2*u(t2)+.45*nrm(t2)),('hitch',p['W']+.12*u(b)),('cutter',p['CT'])]
    return [(n,m[n]*GROW*G,np.array(v)) for n,v in x]
DIST=dict(E=('stickcyl','stick','tiltcyl','hitch','cutter'),S=('boom','liftcyl','stickcyl','hoses','stick','tiltcyl','hitch','cutter'),W=('hitch','cutter'))
def dead(q,J,m=None):
    p=pts(q)[J]; return sum((-w*(x[0]-p[0])) for n,w,x in weights(q,m) if n in DIST[J])   # moment about J, + raises (counter-clockwise)
def joint(q,F,m=None,kd=1.0):
    """largest cylinder force each way, kN per joint (push +, pull -), tool force F in the arm plane, any direction, plus dead load x kd"""
    a=arms(q); p=pts(q); o={}
    for k,J in (('lift','S'),('stick','E'),('tilt','W')):
        lev=np.hypot(*(p['D']-p[J])); dq=dead(q,J,m)*kd; l0,ar=a[k]; v=[(-(dq+s*F*lev))/ar for s in (1,-1)]; o[k]=(max(v),min(v),l0,ar)
    return o
def bars(o): return {k:(max(v[0],0)/cap(g,True,1),max(-v[1],0)/cap(g,False,1)) for k,g in (('lift',LIFT),('stick',STICK),('tilt',TILT)) for v in (o[k],)}
CP={k:(math.hypot(v[0]-AX[0],v[1]-AX[1]),v[2],math.atan2(v[1],v[0]-AX[0])) for k,v in T['cut_points'].items()}
FM={k:F*P['cutting_model']['tool_dynamic_factor']*math.sqrt(2) for k,F in (('M1',f.working_force_kN(T)),('M2',T['max_cutting_force_kN']))}
