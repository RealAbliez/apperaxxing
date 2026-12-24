"""Review A, own first-principles core. Imports nothing from the project; reads only params.yaml. SI: m, kN, kNm, bar, deg at interfaces."""
import math, pathlib, itertools, yaml, numpy as np
from scipy.optimize import linprog, nnls
ROOT=pathlib.Path(__file__).resolve().parents[3]
P=yaml.safe_load(open(ROOT/'00_master/params.yaml')); M=P['machine']; g0=9.81
ID=[l['id'] for l in M['legs']]; FEET=np.array([l['foot'] for l in M['legs']],float)
GROW=1+P['calc']['mass_growth_allowance']
def mass(pose='walk',grow=GROW,skip={}):
    """total kg and centre of mass; skip = {item name start: factor}"""
    m=[];x=[]
    for i in M['masses']:
        k=next((v for s,v in skip.items() if i['name'].startswith(s)),1.); m.append(i['kg']*k); x.append(i.get('pos_'+pose,i['pos']))
    m=np.array(m); return m.sum()*grow,(m[:,None]*np.array(x,float)).sum(0)/m.sum()
def hull2(p):
    """indices of the convex hull, counter-clockwise (monotone chain)"""
    p=np.round(p,9); o=sorted(range(len(p)),key=lambda i:(p[i][0],p[i][1])); cr=lambda a,b,c:(p[b][0]-p[a][0])*(p[c][1]-p[a][1])-(p[b][1]-p[a][1])*(p[c][0]-p[a][0])
    def half(s):
        h=[]
        for i in s:
            while len(h)>1 and cr(h[-2],h[-1],i)<=1e-12: h.pop()
            h.append(i)
        return h[:-1]
    return half(o)+half(o[::-1])
def static_margin(F,G,acc):
    """F: feet (n,3), z up along gravity. G: centre of mass. Distance inside each edge, less acc x height of G above that edge. Smallest over edges."""
    h=hull2(F[:,:2]); m=9e9
    for a,b in zip(h,h[1:]+h[:1]):
        A,B=F[a],F[b]; d=B[:2]-A[:2]; L=math.hypot(*d); n=np.array([-d[1],d[0]])/L; t=np.clip((G[:2]-A[:2])@d/L/L,0,1); m=min(m,(G[:2]-A[:2])@n-acc*(G[2]-(A[2]+t*(B[2]-A[2]))))
    return m
def springs(F,q,W):
    """equal-stiffness feet that can only push; q = resultant point. Closed form with lift-off iteration (contact set), not a least-norm solver"""
    on=np.ones(len(F),bool); W1=W
    for _ in range(40):
        B=np.c_[np.ones(on.sum()),F[on,:2]]; N=np.zeros(len(F)); s=np.linalg.pinv(B.T@B)@np.array([W1,W1*q[0],W1*q[1]]); d=np.c_[np.ones(len(F)),F[:,:2]]@s; new=d>0
        if (new==on).all() or new.sum()<3: break
        on=new
    N[on]=d[on]; return N
def best_split(F,q,W):
    n=len(F); r=linprog(np.r_[np.zeros(n),1],np.c_[np.eye(n),-np.ones(n)],np.zeros(n),np.c_[np.vstack([np.ones(n),F[:,:2].T]),np.zeros(3)],W*np.r_[1,q],bounds=(0,None)); return r.x[-1] if r.status==0 else np.nan
# ---------- leg: hip pin at origin, r outward, up positive. foot at (r,-z)
LG=M['leg_geometry']; a1,a2=LG['femur_m'],LG['tibia_m']; K=M['leg_linkage']
A=lambda b:math.pi*b*b/4e6                                     # mm -> m2
def leg(r,z,N,H):
    """N up and H outward on the foot, kN. Coordinates of every pin, then moments by cross product about hip and knee pins."""
    d=math.hypot(r,z)
    if d>a1+a2-.03: return None
    knee_in=math.acos((a1*a1+a2*a2-d*d)/(2*a1*a2)); th=math.atan2(-z,r)+math.acos((a1*a1+d*d-a2*a2)/(2*a1*d)); kn=np.array([a1*math.cos(th),a1*math.sin(th)]); ft=np.array([r,-z]); F=np.array([H,N]); cr=lambda u,v:u[0]*v[1]-u[1]*v[0]
    Th=cr(ft,F); Tk=cr(ft-kn,F)
    h=K['hip']; base=h['base_arm_m']*np.array([math.cos(math.radians(65)),math.sin(math.radians(65))]); lug=h['lug_arm_m']*np.array([math.cos(th),math.sin(th)]); u=lug-base; Lh=np.linalg.norm(u); u/=Lh; Fh=-Th/cr(lug,u)/2                     # push of each cylinder on the femur balances Th
    k=K['knee']; ang=knee_in+math.radians(k['offset_deg']); Lk=math.sqrt(k['base_arm_m']**2+k['lug_arm_m']**2-2*k['base_arm_m']*k['lug_arm_m']*math.cos(ang)); armk=k['base_arm_m']*k['lug_arm_m']*math.sin(ang)/Lk; Fk=-Tk/armk     # foot force outward/up of the knee opens the leg: cylinder in tension
    pr=lambda F,c:(F/A(c['bore']) if F>0 else -F/(A(c['bore'])-A(c['rod'])))/100
    return dict(th=math.degrees(th),Th=Th,Tk=Tk,Fh=Fh,Fk=Fk,ph=pr(Fh,h),pk=pr(Fk,k),Lh=Lh,Lk=Lk,knee=kn,armh=abs(cr(lug,u)),armk=armk)
def yaw_bar(T,arm=None): y=K['yaw']; return T/(arm or y['arm_m'])/(2*A(y['bore'])-A(y['rod']))/100
