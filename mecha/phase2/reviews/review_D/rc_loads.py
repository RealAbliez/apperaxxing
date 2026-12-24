"""Review D, recheck 1: from any force on any arm body to the unit loads of rc_fe.py (left half), by my own free bodies; static envelopes of the real poses. kN, m; stress MPa. Run: python rc_loads.py <npz name> ..."""
import sys,json; from rc_statics import *; from rc_fe import OUT,vm,BORE
from scipy.spatial import cKDTree
LK=dict(boom=1,stick=2,hitch=3); ORG=dict(boom='S',stick='E',hitch='W')
def lin(q,l,x,e,g=None):
    """unit force e (r,y,z) at point x on link l (1 boom 2 stick 3 tool): cylinder forces and, per joint, force of the inner on the outer body (r,z), side couple force on the left bearing (r,z), side force"""
    g=g or geo(q); f2=np.array([e[0],e[2]]); o={}
    for k,J,lj in JT:
        b,a=g[k]; ev=(a-b)/np.hypot(*(a-b))
        if l<lj: o[k]=0.; o[J]=(np.zeros(2),np.zeros(2),0.)
        else: d=np.asarray(x)-g[J]; fc=-cr(d,f2)/cr(a-g[J],ev); o[k]=fc; o[J]=(-(f2+fc*ev),d*e[1]/(2*HB[J]),-e[1])
        o[k+' e']=ev
    return o,g
def partvec(part,q,l,x,e,names,share,own=False,g=None):
    """factors on [sym units, anti units] for the left half. share: how much of the joint side force sits on the left bearing alone (1), on both (0), on the right alone (-1)"""
    o,g=lin(q,l,x,e,g); a=q[LK[part]-1]; ro=lambda v:(v@u(a),v@n(a)); ix={k:i for i,k in enumerate(names)}; S_=np.zeros(len(names)); A_=np.zeros(len(names)); 
    def joint(k,sg):
        R,dR,fy=o[k]; b=BORE[part][k]; lv=HB[k]-(b[3]+b[4])/2e3      # force passes in the gap, so the bore pressure leans to that side
        for Z,v in ((S_,sg*R/2),(A_,sg*dR)):
            s,t=ro(v); Z[ix[k+' x']]+=s/100; Z[ix[k+' z']]+=t/100; Z[ix[k+' xm']]+=s*lv/100; Z[ix[k+' zm']]+=t*lv/100
        A_[ix[k+' y']]+=sg*fy/200; S_[ix[k+' y']]+=share*sg*fy/200
    def pin(k,F,lever=0.): s,t=ro(F/2); S_[ix[k+' x']]+=s/100; S_[ix[k+' z']]+=t/100; S_[ix[k+' xm']]+=s*lever/100; S_[ix[k+' zm']]+=t*lever/100
    if part=='boom': joint('S',1); joint('E',-1); pin('ST',-o['stick']*o['stick e']); pin('LF',o['lift']*o['lift e'],.440-.230)
    if part=='stick': joint('E',1); joint('W',-1); pin('TL',o['stick']*o['stick e']); pin('TB',-o['tilt']*o['tilt e'])
    if part=='hitch':
        joint('W',1); pin('TR',o['tilt']*o['tilt e'])
    e=np.asarray(e,float); fs,fn=ro(np.array([e[0],e[2]])); x=np.asarray(x)
    if l==LK[part]:
        P=dict(boom=dict(ST=g['stick'][0],LF=g['lift'][1]),stick=dict(TL=g['stick'][1],TB=g['tilt'][0]),hitch=dict(TR=g['tilt'][1]))[part]; hit=[k for k,p in P.items() if np.hypot(*(p-x))<1e-6]
        if own: S_[ix['g x']]+=fs/200; S_[ix['g z']]+=fn/200; A_[ix['g y']]+=e[1]/200
        elif hit: pin(hit[0],np.array([e[0],e[2]])); 
        elif part=='hitch':      # cutter side: forces and moments about the flange centre (0.300, 0.100)
            c=loc(g['W'],a,(XFL[0],.100)); d=x-c; ds,dn=ro(d); S_[ix['FL x']]+=fs/200; S_[ix['FL z']]+=fn/200; A_[ix['FL y']]+=e[1]/200; S_[ix['FL my']]+=(dn*fs-ds*fn)/200; A_[ix['FL mz']]+=ds*e[1]/200; A_[ix['FL mx']]+=-dn*e[1]/200
        else: S_[ix['g x']]+=fs/200; S_[ix['g z']]+=fn/200; A_[ix['g y']]+=e[1]/200
    return np.r_[S_,A_]
XFL=[.300]      # flange face; .500 when the stiff block is on
PINS=dict(hitch=dict(TR=(.140,.251,.035)),stick=dict(TL=(.150,.205,.0375),TB=(.140,.205,.035)),boom=dict(ST=(.160,.285,.0375)))      # through pins with a cylinder eye in the middle: diameter, boss middle |y|, middle of half the eye; bored 60
def clamp(P,B):
    """the bent pin is held by its bosses: end moment that makes pin slope and bore slope equal (no clearance), added to the unit factors"""
    B=B.copy(); n=len(P.names); ix={k:i for i,k in enumerate(P.names)}; pk=list(PINS[P.part]); A=[];r=[]
    for k in pk:
        d,yb,ye=PINS[P.part][k]; EI=2.05e11*math.pi/64*(d**4-.06**4); L=2*yb; a=yb-ye; j=P.sk.index(k)
        for c,x in enumerate('xz'):
            row=np.zeros(2*len(pk)); [row.__setitem__(2*i+e,P.sl[j,c,ix[f'{kk} {y}m']]) for i,kk in enumerate(pk) for e,y in enumerate('xz')]; row[2*pk.index(k)+c]+=1e5*L/(2*EI); A.append(row); r.append(-B[ix[f'{k} {x}']]*1e5*a*(L-a)/(2*EI)-P.sl[j,c]@B[:n])
    m=np.linalg.solve(np.array(A),np.array(r))
    for i,k in enumerate(pk):
        for e,y in enumerate('xz'): B[ix[f'{k} {y}m']]+=m[2*i+e]
    return B
OWN=dict(boom=('boom','hoses'),stick=('stick','guards'),hitch=('hitch',))
def basis(part,q,names,share):
    """columns: 3 for unit tool force (r,y,z), 1 for the dead load, 3 per arm mass for unit forces on it"""
    g=geo(q); c=[partvec(part,q,3,g['D'],e,names,share,g=g) for e in np.eye(3)]; dead=0; M=[]
    for nm,m,x,l in masses(q,g):
        v=[partvec(part,q,l,x,e,names,share,own=nm in OWN[part],g=g) for e in np.eye(3)]; dead=dead-v[2]*m*GROW*G; M+=v
    return np.stack(c+[dead]+M,1)
class Part:
    def __init__(s,name):
        z=np.load(OUT/f'rc_{name}.npz'); s.names=[str(x) for x in z['names']]; s.X=z['X']; s.F=z['F']; s.S=np.concatenate([z['sym'],z['anti']]); s.part=name.split('_')[0]; XFL[0]=.500 if name.endswith('b') else .300; s.name=name; s.res=z['res']; s.sk=[str(x) for x in z['sk']]; s.sl=z['sl']; q=s.X[s.F[:,:3]]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]; s.fn=nn; s.fa=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2
        N=np.zeros_like(s.X); [np.add.at(N,s.F[:,k],nn) for k in range(6)]; ln=np.linalg.norm(N,axis=1); cnt=np.bincount(s.F.ravel(),minlength=len(s.X)); s.flat=ln/np.maximum(cnt,1)>.97; s.nrm=N/np.maximum(ln,1e-9)[:,None]; e=~s.flat; s.edge=cKDTree(s.X[e]).query(s.X)[0]      # distance to the nearest edge or corner
        s.cut=s.X[:,1]>2
def envelope(P,F,poses=POS,shares=(1,0,-1),dirs=None,X=None,batch=4000):
    dirs=sph(7,16) if dirs is None else dirs; w=np.zeros(P.S.shape[1]); who=np.zeros(len(w),int); kk=[]
    for k,q in poses.items():
        for sh in shares:
            B=basis(P.part,q,P.names,sh); V=(B[:,:4]@np.c_[F*dirs,np.ones(len(dirs))].T).T.astype(np.float32); 
            for a in range(0,P.S.shape[1],batch): v=vm(np.einsum('dc,cni->dni',V,P.S[:,a:a+batch],optimize=True)); j=v.argmax(0); m=v[j,np.arange(v.shape[1])]; b=m>w[a:a+batch]; w[a:a+batch][b]=m[b]; who[a:a+batch][b]=len(kk)
            kk.append((k,sh))
    return w,[kk[i] for i in who]
def spots(P,w,who,sel,n=8,gap=70):
    o=[]; 
    for i in np.argsort(-np.where(sel,w,0)):
        if all(np.linalg.norm(P.X[i]-P.X[j])>gap for j in o): o.append(i)
        if len(o)==n: break
    return [(round(float(w[i])),P.X[i].round().astype(int).tolist(),who[i],round(float(P.edge[i]))) for i in o]
if __name__=='__main__':
    hv={k:POS[k] for k in ('r5.32 z0.425','r4.4 z3.0','r5.05 z6.0','work r4.6 z2.5','r5.32 z6.0','work r4.8 z5.5','work r4.6 z1.5','r4.4 z2.0','work r4.8 z0.425','high')}
    f=H/'rc_loads.json'; O=json.load(open(f)) if f.exists() else {}
    for nm in sys.argv[1:]:
        P=Part(nm); q=POS['r4.4 z3.0']; B=basis(P.part,q,P.names,1.); print(nm,len(P.X),'surface nodes; largest unit factor per kN',abs(B[:,:3]).max().round(4),'; left over, kN or kNm per kN (or total dead load):',abs(P.res.T@B[:,:4]).max(0).round(4))
        for F in (M2,200.,260.):
            w,who=envelope(P,F,hv); r=dict(clear_of_edges=spots(P,w,who,(P.edge>12)&P.cut),all_nodes=spots(P,w,who,P.cut,4)); O[f'{nm} {F:.0f}']=r; print(f'  {F:.0f} kN, surface von Mises, 12 mm or more from any edge:'); [print('     ',x) for x in r['clear_of_edges']]; print('      any node (sharp CAD corners):',r['all_nodes'])
        json.dump(O,open(f,'w'),indent=0,default=str)
