"""Static stress on the solid models: every pose, 61 force directions, both ways of sharing the side force. For every surface point the von Mises stress at the surface, and at mid-plate (mean of the stress tensors of the two opposite faces). Writes strength.json. Run: python strength.py tag 141.4 147 200 ... | python strength.py fit tag (M2 with pins loose and tight) | python strength.py roll tag"""
import sys,json,time,numpy as np; from design import *; import solid as S,combine as C,statics as ST; from scipy.spatial import cKDTree
fy=C.fy
def faces(R):
    """index of the point on the opposite face of the plate, plate thickness (0: none found)"""
    T=cKDTree(R.X); j=np.full(len(R.X),-1); th=np.zeros(len(R.X))
    for t in sorted({B['foot_t'],B['foot_t']-B['pk_foot_d'],B['web_t'],B['fork_t'],B['flange_t'],B['top_t'],B['close_t'],K['node_t'],K['web_t'],K['cheek_t'],K['flange_t'],K['top_t'],K['close_t'],K['tip_t'],52.,77.,72.,97.,12.,38.,Hh['top_t'],Hh['low_t'],Hh['low_t_end'],80.,98.,111.,86.,80.}):
        m=np.nonzero(j<0)[0]; d,i=T.query(R.X[m]-R.N[m]*t); ok=(d<max(7.,.18*t))&((R.N[i]*R.N[m]).sum(1)<-.95); j[m[ok]]=i[ok]; th[m[ok]]=t
    return j,th
def vm(s): x,y,z,a,b,c=np.moveaxis(s,-1,0); return np.sqrt(np.maximum(.5*((x-y)**2+(y-z)**2+(z-x)**2)+3*(a*a+b*b+c*c),0))
def envelope(R,A,Ms,FD,chunk=20):
    """A [units, points, 6]; Ms list of unit-factor matrices (3 force columns + dead load); FD [cases, 3]. Largest von Mises and which case"""
    nu,n,_=A.shape; Af=A.reshape(nu,-1); best=np.zeros(n); who=np.zeros((n,2),int); D=np.c_[FD,np.ones(len(FD))]
    for i,M in enumerate(Ms):
        V=(M@D.T).T.astype(np.float32)
        for c in range(0,len(V),chunk): v=vm((V[c:c+chunk]@Af).reshape(-1,n,6)); k=v.argmax(0); x=v[k,np.arange(n)]; m=x>best; best[m]=x[m]; who[m,0]=i; who[m,1]=c+k[m]
    return best,who
def spots(R,b,who,key,FD,top=5,ok=None,th=None):
    o=[]; seen=[]
    for i in np.argsort(-np.where(ok,b,0) if ok is not None else -b):
        x=R.X[i]
        if any(np.linalg.norm(x-y)<150 for y in seen): continue
        seen.append(x); o.append(dict(MPa=round(float(b[i])),at=np.round(x).astype(int).tolist(),pose=key[who[i,0]],force=np.round(FD[who[i,1]]).astype(int).tolist(),**(dict(t=float(th[i])) if th is not None else {})))
        if len(o)>=top: break
    return o
def put(k,v): f=HERE/'strength.json'; J=json.load(open(f)) if f.exists() else {}; J[k]=v; json.dump(J,open(f,'w'),indent=1)
def load(p,tag,fit=None):
    R=S.Sol(p,tag); R=S.moved(R,S.pinfit(R,'M2')[fit]) if fit else R; j,th=faces(R); m=j>=0; A=R.S.astype(np.float32); mid=(A[:,m]+A[:,j[m]])/2; return R,A,mid,m,th
if __name__=='__main__':
    if sys.argv[1]=='roll':
        import roll; q=POSES['walking']; g=geo(q); R,A,mid,m,th=load('boom',sys.argv[2]); M=np.stack([R.vec(*C.partload('boom',q,[('stick',g['E'],e)],g=g,share=dict(S=0.,W=0.,E=0.)),q[0]) for e in np.eye(3)]+[np.zeros(len(R.names))],1); D=[r['F_kN'] for r in json.load(open(HERE/'roll_loads.json')) if r['at'] and r['part']=='boom']
        for n,FF in (('1.6 MN any direction',1600*roll.sphere(200)),('forces of the roll runs',np.array(D+[[a,-b,c] for a,b,c in D],float))):
            b,w=envelope(R,mid,[M],FF); f=np.zeros(len(R.X)); f[m]=b; ww=np.zeros((len(R.X),2),int); ww[m]=w; o=spots(R,f,ww,['walking'],FF,4,m,th); put(f'boom roll {n}, mid-plate, elastic',o); print(n,o)
    elif sys.argv[1]=='fit':
        d=ST.dirs(6,12)
        for p in ('boom','stick','hitch'):
            for n in ('loose','tight'):
                R,A,mid,m,th=load(p,sys.argv[2],n); sw=C.Sweep(R); b,w=envelope(R,mid,sw.M,M2*d); f=np.zeros(len(R.X)); f[m]=b; ww=np.zeros((len(R.X),2),int); ww[m]=w; o=dict(mid=spots(R,f,ww,sw.key,M2*d,5,m,th)); b,w=envelope(R,A,sw.M,M2*d); o['surface']=spots(R,b,w,sw.key,M2*d,3); put(f'{p} M2 pins {n}',o); print(p,n,'mid',[(x['MPa'],x['at'],x['t']) for x in o['mid'][:4]],'surface',[(x['MPa'],x['at']) for x in o['surface']],flush=True)
    else:
        FS=[float(a) for a in sys.argv[2:]]; d=ST.dirs(6,12)
        for p in ('boom','stick','hitch'):
            R,A,mid,m,th=load(p,sys.argv[1]); sw=C.Sweep(R); print(p,len(R.X),'points,',round(m.mean()*100),'% with an opposite face; poses x sharing',len(sw.M),flush=True)
            for F in FS:
                b,w=envelope(R,mid,sw.M,F*d); f=np.zeros(len(R.X)); f[m]=b; ww=np.zeros((len(R.X),2),int); ww[m]=w; o=dict(mid=spots(R,f,ww,sw.key,F*d,5,m,th)); b,w=envelope(R,A,sw.M,F*d); o['surface']=spots(R,b,w,sw.key,F*d,5); o['share of the surface over 600 MPa, %']=round(float((b>600).mean()*100),3)
                put(f'{p} {F:g} kN',o); print(p,F,'mid',[(x['MPa'],x['at'],x['t']) for x in o['mid'][:3]],'surface',[(x['MPa'],x['at']) for x in o['surface'][:3]],flush=True)
                if abs(F-M2)<1e-6: np.savez_compressed(S.SD/f'{p}_{sys.argv[1]}_M2.npz',mid=f,surf=b)
