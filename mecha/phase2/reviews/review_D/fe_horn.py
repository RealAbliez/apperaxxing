"""Review D: tilt horn of the hitch as a plate model at the size C weighs it (calc.py line 72): two plates 250 deep, 20 mm thick, 0.80 m long, with the 82 mm lug disc R125 at the tip and the wrist boss R140 held rigid at the root (kind).
One plate carries half the tilt cylinder force. Run: python fe_horn.py [mesh mm] [plate mm]"""
import sys,json; from fe_lib import *; from own_arm import *
h=float(sys.argv[1]) if len(sys.argv)>1 else 20.; t=float(sys.argv[2]) if len(sys.argv)>2 else 20.; Y=(0,1,0)
P=[dict(name='horn',t=t,poly=[(0,0,-125),(800,0,-125),(800,0,125),(0,0,125)],add=[((800,0,0),Y,125.)],cut=[],holes=[((800,0,0),Y,60.),((0,0,0),Y,140.)],thick=[((800,0,0),Y,125.,82)])]
N,E=shell_mesh(P,h,[((140,0,125),60,h/4),((140,0,-125),60,h/4)]); root=[i for i,x in N.items() if abs(math.hypot(x[0],x[2])-140)<.8]; rig=[(root,(0,0,0)),(ring(N,(800,0,0),Y,60.),(800,0,0))]
S_,X,own=run_shell(f'horn{h:g}_{t:g}',N,E,rig,[(0,'T',1,2,3),(0,'R',1,2,3),(1,'T',2),(1,'R',1,3)],[[(1,'T',1,1e3)],[(1,'T',3,1e3)]]); mid=S_.mean(3); r=np.hypot(X[...,0],X[...,2]); O={}
def tipf(F):
    o=[]
    for k,q in POS.items():
        for a in np.radians(range(0,360,10)):
            c,g=cyl(q,F*u(a)); f,_,_,e=c['tilt']; w=g['tilt'][1]-g['W']; w=w/np.hypot(*w); v=np.array([-w[1],w[0]]); o.append((f*(e@w)/2,f*(e@v)/2))
    return np.array(o)
for F,n_ in ((M1,'M1'),(M2,'M2'),(180.,'180 kN')):
    L=tipf(F); s=vm(np.einsum('lepc,ql->qepc',mid,L)).max(0); m=(r>170)&(X[...,0]<650); m2=(r>150)&(X[...,0]<650); O[n_]=[round(float(s[m].max())),round(float(s[m2].max()))]; i=np.where(m,s,0).argmax(); print(f'{h:g} mm mesh, plates {t:g} mm, {n_}: {s[m].max():.0f} MPa 30 mm clear of the boss weld, {s[m2].max():.0f} at 10 mm; at',X.reshape(-1,3)[i].round())
f=H/'fe_horn.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{h:g} mm mesh, plates {t:g} mm']=dict(nodes=len(N),**O); json.dump(J,open(f,'w'),indent=1)
