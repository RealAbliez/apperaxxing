"""Review D: cutting arm (with cylinders and true widths) and parked rake arm against each other, cab, front legs. World axes, torso and both arms turned together by the slew angle.
Rake arm from brace.py and its data file: post (2.10,-1.15), boom foot z 2.70, boom 3.20 (400 x 500), stick 3.00 (340 x 420), blade 1.80 x 0.65; parked 'swing 20 deg outwards, blade at z about 3.2'. C gives no reach for the parked arm: every reach is tried."""
from own_clash import *
def leg(ix,sgn,dx=0):
    hx=ix; Hp=np.array([hx,1.9*sgn,1.7]); F=np.array([hx-dx,3.4*sgn,0]); d=F-Hp; w=np.array([d[0],d[1],0]); r=np.linalg.norm(w); w/=r; D=math.hypot(r,1.7); th=math.atan2(-1.7,r)+math.acos((4+D*D-3.24)/(4*D)); K=Hp+2*(math.cos(th)*w+math.sin(th)*np.array([0,0,1])); return [(Hp,K,.30),(K,F,.24)]
def dcap(X,a,b): d=b-a; t=np.clip((X-a)@d/(d@d),0,1); return np.linalg.norm(X-a-t[:,None]*d,axis=1)
def obox(c,ex,ey,ez,l): g=[np.arange(-a/2,a/2+.01,.05) for a in l]; G=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3); return c+G@np.stack([ex,ey,ez])
def rake(R,swing,zb,t_up=True):
    e=np.array([math.cos(math.radians(swing)),math.sin(math.radians(swing)),0]); s=np.array([-e[1],e[0],0]); k=np.array([0,0,1.]); P0=np.array([2.10,-1.15,2.70]); hh=zb+.45-2.70; D=math.hypot(R,hh)
    if D>6.1 or D<.25: return None
    a=math.atan2(hh,R)+math.acos(min(1,(3.2**2+D*D-9)/(2*3.2*D))); E=P0+3.2*(math.cos(a)*e+math.sin(a)*k); W=P0+R*e+hh*k; o=[]
    for A,B,b,h_ in ((P0,E,.40,.50),(E,W,.34,.42)): d=(B-A)/np.linalg.norm(B-A); o.append(obox((A+B)/2,d,s,np.cross(d,s),(np.linalg.norm(B-A),b,h_)))
    o.append(obox(W-[0,0,.125],e,s,k,(.20,1.80,.65))); return o
def toworld(X,psi): c,s_=math.cos(psi),math.sin(psi); x=X[:,0]; return np.stack([1+x*c-X[:,1]*s_,x*s_+X[:,1]*c,X[:,2]],1)
if __name__=='__main__':
    O={}; CPs={k:(math.radians(v['slew_deg']),tuple(math.radians(x) for x in v['joint_deg'])) for k,v in CP.items()}; ARM={}
    names=['boom box','lift lug cheeks','stick box','stick tail','stick wrist bosses','stick cylinder lugs on tail','hitch horn','cutter body','cutter drum','lift cylinders','lift rods','stick cylinders','stick rods','boom shoulder bosses','stick cylinder lugs on boom','tilt cylinder']
    cab=0; L={(x,s):leg(x,s) for x in (4.5,1.33) for s in (1,-1)}
    for k,(psi,q) in CPs.items():
        P=parts(q); X={n_:P[n_].pts()[::3] for n_ in names}; c=min((float(P['cab'].sd(x).min()) if False else float(np.linalg.norm(np.maximum(np.maximum([-.95,.45,3.05]-x,x-[.75,1.85,4.80]),0),axis=1).min()),n_) for n_,x in X.items()); W=np.vstack(list(X.values())); lg=min((float(min(dcap(toworld(x,psi),a,b).min()-r for a,b,r in l)),n_,str(key)) for n_,x in X.items() for key,l in L.items()); ARM[k]=(psi,W); O[k]=dict(cab_gap=[round(c[0],3),c[1]],leg_gap=[round(lg[0],3),*lg[1:]]); print(k,'cab gap',O[k]['cab_gap'],'leg gap',O[k]['leg_gap'])
    print('parked rake arm, swing 20 deg outwards (to the right), blade edge z 3.2: reach, smallest gap to cutting arm, to right legs, over all cut points with their slews')
    best=[]
    for R in np.arange(1.0,5.6,.5):
        B=rake(R,-20,3.2)
        if B is None: continue
        Y=np.vstack(B); Z=Y-[1,0,0]; ga=min((float(cKDTree(W).query(Z[::4])[0].min()),k) for k,(psi,W) in ARM.items()); gl=min((float(min(dcap(toworld(Z,psi),a,b).min()-r for a,b,r in L[key])),k,n_) for k,(psi,W) in ARM.items() for key in L for n_ in ['']); top=max(float(b[:,2].max()) for b in B); best.append((round(float(R),1),round(ga[0],2),ga[1],round(gl[0],2),gl[1],round(top,1))); print('  ',best[-1])
    for sw in (0,-10,-20): 
        print('  swing',sw,[(round(float(R),1),round(min(float(cKDTree(W).query((np.vstack(rake(R,sw,3.2))-[1,0,0])[::4])[0].min()) for psi,W in ARM.values()),2)) for R in (1.5,2.5,3.5,4.5)])
    O['rake parked']=best; json.dump(O,open(H/'own_outer.json','w'),indent=1)
