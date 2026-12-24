"""Review B: tibia of revision 4 as a shell model, to test the beam formula in the open part (x 0.12 to 0.92 m from the knee pin).
Axes: X down the tibia from the knee pin, Y = w (outboard), Z = t (along the pins). Five unit loads, superposed over all poses and push directions of own_leg.py.
Held at the knee pin eyes (both eyes carry sideways load, eyes cannot tilt: the kind assumption). Ankle end rigid. Run: python fe_tibia.py [mesh size mm]"""
import sys,json; from fe_common import *; import own_leg as ol
sz=float(sys.argv[1]) if len(sys.argv)>1 else 30.; free='free' in sys.argv
tm=238.5; hh=lambda x: np.interp(x,(150,520,1500),(340,500,240)); tt=lambda x: np.interp(x,(520,1500),(250,137.5))-np.where(x>920,6,11.5)
XL,YL=520*math.cos(math.radians(7.5)),520*math.sin(math.radians(7.5)); P=[]
Z=(0,0,1); XA=(1,0,0)
for s in (1,-1):
    P.append(dict(name=f'cheek {s}',t=23,tb=46,pts=[(0,-150,s*tm),(150,-hh(150)/2,s*tm),(520,-250,s*tm),(520,250,s*tm),(150,hh(150)/2,s*tm),(0,150,s*tm)],disks=[((0,0,s*tm),Z,150,XA)],holes=[((0,0,s*tm),Z,65,XA),((XL,YL,s*tm),Z,75,XA)],boss=[((0,0,s*tm),Z,145,XA),((XL,YL,s*tm),Z,115,XA)]))
    P.append(dict(name=f'web {s} open',t=23,pts=[(520,-250,s*tm),(920,-hh(920)/2,s*tt(920.)),(920,hh(920)/2,s*tt(920.)),(520,250,s*tm)]))
    P.append(dict(name=f'web {s} box',t=12,pts=[(920,-hh(920)/2,s*tt(920.)),(1500,-120,s*tt(920.)+s*(131.5-tt(920.)-0)),(1500,120,s*131.5),(920,hh(920)/2,s*tt(920.))]))
y=lambda x: hh(x)/2-11
h1=hh(150.)/2
P.append(dict(name='outer flange a',t=22,pts=[(120,h1-11,-tm),(150,h1-11,-tm),(150,h1-11,tm),(120,h1-11,tm)]))
P.append(dict(name='outer flange b',t=22,pts=[(150,h1-11,-tm),(520,239,-tm),(520,239,tm),(150,h1-11,tm)]))
P.append(dict(name='outer flange c',t=22,pts=[(520,239,-tm),(920,y(920),-tt(920.)),(920,y(920),tt(920.)),(520,239,tm)]))
P.append(dict(name='outer flange d',t=16,pts=[(920,y(920),-tt(920.)),(1500,112,-131.5),(1500,112,131.5),(920,y(920),tt(920.))]))
P.append(dict(name='inner flange',t=16,pts=[(920,-hh(920)/2+8,-tt(920.)),(1500,-112,-131.5),(1500,-112,131.5),(920,-hh(920)/2+8,tt(920.))]))
def plane(x,t): a=np.interp(x,(920,1500),(tt(920.),131.5)); return dict(name=f'diaphragm {x}',t=t,pts=[(x,-hh(x)/2+8,-a),(x,y(x) if x<=920 else np.interp(x,(920,1500),(y(920),112)),-a),(x,y(x) if x<=920 else np.interp(x,(920,1500),(y(920),112)),a),(x,-hh(x)/2+8,a)])
P+=[plane(920,8),plane(1210,8),plane(1500,30)]
N,E=mesh(P,sz,quad=False)
rig=[]; 
for s in (1,-1): rig.append((on_circle(N,(0,0,s*tm),65,axis=Z),(0,0,s*tm)))
for s in (1,-1): rig.append((on_circle(N,(XL,YL,s*tm),75,axis=Z),(XL,YL,s*tm)))
end=[i for i,x in N.items() if abs(x[0]-1500)<.1]; rig.append((end,(1800,0,0)))
bc=[(0,'T',1,3),(1,'T',1,3)]+([] if free else [(0,'R',1,2),(1,'R',1,2)])+[(4,'T',2,2)]      # the ankle is also held across the leg: in every superposed case that reaction equals the true foot force, by balance about the knee pin
F0=1e5
steps=[[(4,'T',d,F0)] for d in (1,2,3)]+[[(2,'T',d,F0/2),(3,'T',d,F0/2)] for d in (1,2)]
(X,EL,ST),el=solve(f'tibia{int(sz)}',N,E,lambda i,b:P[i]['tb'] if b else P[i]['t'],rig,steps,bc)
B,T,W=points(X,EL,el); mid=np.array([(np.array(X[a])+X[b])/2 for a,b in zip(B,T)]); nm=[P[i]['name'] for i,_ in W]; boss=np.array([b for _,b in W])
r0=np.hypot(mid[:,0],mid[:,1]); rl=np.hypot(mid[:,0]-XL,mid[:,1]-YL); web=np.array([n.startswith(('cheek','web')) and 'box' not in n for n in nm]); wbox=np.array(['box' in n for n in nm]); fl=np.array(['flange' in n for n in nm]); x,yy=mid[:,0],mid[:,1]
yin=-np.interp(x,(0,150,520,1500),(150,170,250,120)); yout=-yin; clear=(r0>145+23)&(rl>115+23); Z_={}
for x0,x1 in ((165,300),(300,420),(620,760),(760,880)): Z_[f'free inner edge of the cheek, x {x0}-{x1}']=web&clear&(yy<yin+1.5)&(x>=x0)&(x<x1)
Z_['cheek beside the outer flange weld, 23 mm off the flange, x 165-420 and 620-880']=web&clear&(abs(yy-(yout-11-11-23))<14)&(((x>165)&(x<420))|((x>620)&(x<880)))
Z_['cheek, inner edge, 23 mm before the 23/12 butt weld and inner flange start (x 890-900)']=web&(yy<yin+1.5)&(x>885)&(x<=900)
Z_['12 mm web, inner side, 12-30 mm past the butt weld']=wbox&(yy<yin+45)&(x>931)&(x<952)
Z_['12 mm web, inner side, x 980-1150']=wbox&(yy<yin+45)&(x>980)&(x<1150)
Z_['outer flange, x 165-880, 23 mm clear of the cheeks']=fl&(abs(mid[:,2])<165)&(x>165)&(x<880)&(yy>0)
Z_['cheek at the knee eye boss toe, 23 mm off']=web&(abs(r0-(145+23))<12)
Z_['cheek at the cylinder boss toe, 23 mm off']=web&(abs(rl-(115+23))<12)
idx=np.unique(np.concatenate([np.where(m)[0] for m in Z_.values()])); g=lambda n: np.array([[st[q] for q in n] for st in ST])/F0
SB,ST_=g(B[idx]),g(T[idx]); SM=(SB+ST_)/2
def scan(case,reach=(1.38,1.54,1.71,1.88),nd=9,step=15):
    n,k,dz=case; p=ol.poses(np.array(reach),np.linspace(-dz,dz,nd),n,k,np.radians(np.arange(0,360,step))); v,w=p['v'],p['w']; d=lambda f,q:f[0]*q[0]+f[1]*q[1]
    a=np.stack([d((p['F'][0],p['F'][2]),v),0*p['R'],p['F'][1],p['Fk']*d(p['ek'],v),p['Fk']*d(p['ek'],w)]); o=[]      # model axes X=v, Y=w, Z=t; both signs of the sideways push are in the scan
    for S in (SB,ST_,SM):
        q=np.einsum('lpc,lj->pjc',S,a,optimize=True).astype(np.float32); o.append(vm(q))
    return np.maximum(o[0],o[1]),o[2],p,a
if __name__=='__main__':
    res=dict(mesh_mm=sz,nodes=len(N),elements=len(el),eyes='free to tilt' if free else 'held against tilt')
    for c,q in (('W1',(263e3,.47,.93)),('W4',(373e3,.384,.68)),('W4D',(485e3,.384,.68))):
        f,m,p,a=scan(q); o={}
        for z,mask in Z_.items():
            k=np.where(mask[idx])[0]
            if len(k): i=k[f[k].max(1).argmax()]; o[z]=[round(float(f[k].max())),round(float(m[k].max())),[round(float(v)) for v in mid[idx[i]]]]
        res[c]=o
    print(sz,'mm',len(N),'nodes; von Mises MPa: [plate face, mid-plane only, where]')
    for z in res['W4']: print(f'  {z:88s}',*[res[c][z][:2] for c in ('W1','W4','W4D')],res['W4'][z][2])
    f=ol.H/'fe_tibia.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{sz:g} mm'+(' eyes free' if free else '')]=res; json.dump(J,open(f,'w'),indent=1)
