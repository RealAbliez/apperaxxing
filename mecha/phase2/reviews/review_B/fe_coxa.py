"""Review B: coxa of revision 4 as a shell model: open fork between the closing plate (r -0.20) and the hip pin, and the two hip-cylinder arms that stand OUTSIDE the box (t 0.252 to 0.410 m, box edge 0.250).
A gives no structure under the outer arm plate. The kindest reading is used: inner arm plate in the cheek plane, both flanges and an added 35 mm root plate join the outer plate to it. 'tie' adds a 24 mm deck strip from cheek to outer plate.
Axes X = r outboard, Y = z up, Z = t; origin at the hip pin. Pins rigid and tight in their eyes (kind). Kingpin housings rigid, upper held sideways, lower held in all directions and in yaw. Run: python fe_coxa.py [mesh mm]"""
import sys,json; from fe_common import *; import own_leg as ol
sz=float(sys.argv[1]) if len(sys.argv)>1 else 40.; inline='inline' in sys.argv     # inline: cylinder force put in the cheek plane, no sideways lever (what A's formula assumes)
Z=(0,0,1);XA=(1,0,0);YA=(0,1,0); tc,to=239.,396.5; bx,by=600*math.cos(math.radians(65)),600*math.sin(math.radians(65)); c0=np.array([20.,300.]); d=np.array([bx,by])-c0; d/=np.linalg.norm(d); m=np.array([-d[1],d[0]]); er,ef=np.array([bx,by])+110*m,np.array([bx,by])-110*m; rr,rf=np.array([-185.,310.]),c0-205*m; P=[]
for s in (1,-1):
    q=lambda L,z: [(a,b,s*z) for a,b in L]
    P.append(dict(name=f'cheek {s}',t=22,tb=55,pts=q([(-610,-310),(20,-310),(165,-60),(165,60),(20,310),(-610,310)],tc),add=[q([rr,(20,250),(100,60),(165,60),rf,ef,er],tc)],disks=[((0,0,s*tc),Z,165,XA),((bx,by,s*tc),Z,110,XA)],holes=[((0,0,s*tc),Z,80,XA),((bx,by,s*tc),Z,55,XA)],boss=[((0,0,s*tc),Z,164,XA)]))
    P.append(dict(name=f'arm outer plate {s}',t=22,pts=q([rr,rf,ef,er],to),disks=[((bx,by,s*to),Z,110,XA)],holes=[((bx,by,s*to),Z,55,XA)]))
    w=lambda a,b: [(a[0],a[1],s*tc),(b[0],b[1],s*tc),(b[0],b[1],s*to),(a[0],a[1],s*to)]
    P+= [dict(name=f'arm rear flange {s}',t=35,pts=w(rr,er)),dict(name=f'arm front flange {s}',t=35,pts=w(rf,ef)),dict(name=f'arm root plate {s}',t=35,pts=w(rr,rf))]
f=lambda x0,x1,y:[(x0,y,-tc),(x1,y,-tc),(x1,y,tc),(x0,y,tc)]
P.append(dict(name='top deck',t=24,tb=90,boss=[((-450,298,0),YA,135,XA)],pts=f(-610,0,298),holes=[((-450,298,0),YA,101,XA)])); P.append(dict(name='bottom deck',t=26,tb=90,boss=[((-450,-297,0),YA,135,XA)],pts=f(-610,-30,-297),holes=[((-450,-297,0),YA,101,XA)]))
P+= [dict(name='closing plate',t=16,pts=[(-200,-297,-tc),(-200,298,-tc),(-200,298,tc),(-200,-297,tc)]),dict(name='post plate',t=16,pts=[(-610,-297,-tc),(-610,298,-tc),(-610,298,tc),(-610,-297,tc)])]
N,E=mesh(P,sz); C=lambda c,r,a:on_circle(N,c,r,axis=a)
rig=[(C((0,0,tc),80,Z)+C((0,0,-tc),80,Z),(0,0,0))]+[(C((bx,by,s*tc),55,Z)+C((bx,by,s*to),55,Z),(bx,by,s*(tc if inline else 330.))) for s in (1,-1)]+[(C((-450,298,0),101,YA),(-450,298,0)),(C((-450,-297,0),101,YA),(-450,-297,0))]
bc=[(3,'T',1,1),(3,'T',3,3),(4,'T',1,3),(4,'R',2,2)]
F0=1e5; M0=1e8
steps=[[(0,'T',k,F0)] for k in (1,2,3)]+[[(0,'R',k,M0)] for k in (1,2)]+[[(1,'T',k,F0),(2,'T',k,F0)] for k in (1,2)]
(X,EL,ST),el=solve(f'coxa{int(sz)}{int(inline)}',N,E,lambda i,b:P[i]['tb'] if b else P[i]['t'],rig,steps,bc)
B,T,W=points(X,EL,el); mid=np.array([(np.array(X[a])+X[b])/2 for a,b in zip(B,T)]); nm=np.array([P[i]['name'] for i,_ in W]); boss=np.array([b for _,b in W]); x,y,z=mid.T; r0=np.hypot(x,y); rb=np.hypot(x-bx,y-by); st=lambda s:np.array([n.startswith(s) for n in nm])
ck=st('cheek')&~boss; o_=st('arm outer'); td=st('top deck'); al=y-(rr[1]+(x-rr[0])*(rf[1]-rr[1])/(rf[0]-rr[0]))         # height above the arm root line
Z_={'cheek, fork between closing plate and hip eye, clear of welds, boss and 150 mm from the arm front flange end':ck&(x>-178)&(r0>187)&(y>-275)&(al<-60)&(np.hypot(x-rf[0],y-rf[1])>150),
 'cheek beside the closing plate weld, 22 mm off (x -178 to -160)':ck&(x>-180)&(x<-155)&(y>-270)&(al<-60),
 'cheek, body behind the closing plate':ck&(x<-222)&(x>-590)&(abs(y)<275),
 'cheek or inner arm plate at the arm root, 22 mm above and below the root line':ck&(abs(abs(al)-28)<12)&(x>-150)&(x<150),
 'inner arm plate, higher up':ck&(al>45)&(rb>132),
 'outer arm plate, 28 mm off its root':o_&(abs(al-28)<12)&(x>-150)&(x<150),
 'arm root plate, 35 mm clear of the cheek':st('arm root')&(abs(z)>274)&(abs(z)<360),
 'top deck between closing plate and front edge':td&(x>-175)&(abs(z)<215),'top deck, body, 24 mm clear of welds and housing':td&(x<-225)&(x>-590)&(abs(z)<215)&(np.hypot(x+450,z)>160)&~boss,
 'bottom deck, all, clear of welds and housing':st('bottom')&(abs(x+200)>25)&(x>-590)&(abs(z)<215)&(np.hypot(x+450,z)>160)&~boss}
idx=np.unique(np.concatenate([np.where(v)[0] for v in Z_.values()])); g=lambda n: np.array([[s[q] for q in n] for s in ST]); u=np.array([F0]*3+[M0]*2+[F0]*2)[:,None,None]; SB,ST_=g(B[idx])/u,g(T[idx])/u; SM=(SB+ST_)/2
def scan(case,reach=(1.38,1.54,1.71,1.88),nd=9,step=15):
    n,k,dz=case; p=ol.poses(np.array(reach),np.linspace(-dz,dz,nd),n,k,np.radians(np.arange(0,360,step))); Fr,Ft,Fz=p['F']; H=p['Fh']; e=p['eh']
    # moment of the foot force about the hip pin centre in the axes X=r, Y=z, Z=-t (right-handed): force (Fr,Fz,-Ft) at (R,-z,0). Mx=Y*Fz' = (-z)(-Ft)=z*Ft ; My = -(R*(-Ft)) = R*Ft. Moment about Z is taken by the cylinder
    a=np.stack([Fr+H*e[0],Fz+H*e[1],-Ft,p['z']*Ft*1e3,p['R']*Ft*1e3,-H/2*e[0],-H/2*e[1]]); o=[vm(np.einsum('lpc,lj->pjc',S,a,optimize=True).astype(np.float32)) for S in (SB,ST_,SM)]; return np.maximum(o[0],o[1]),o[2],p,a
if __name__=='__main__':
    res=dict(mesh_mm=sz,nodes=len(N),elements=len(el)); 
    for c,q in (('W1',(263e3,.47,.93)),('W4',(373e3,.384,.68)),('W4D',(485e3,.384,.68))):
        f_,m_,p,a=scan(q); o={}
        for zn,mask in Z_.items():
            k=np.where(mask[idx])[0]
            if len(k): i=k[f_[k].max(1).argmax()]; j=f_[i].argmax(); o[zn]=[round(float(f_[k].max())),round(float(m_[k].max())),[round(float(v)) for v in mid[idx[i]]],[round(float(p['R'][j]),2),round(float(p['D'][j]),2),round(float(np.degrees(p['A'][j])))]]
        res[c]=o
    print(sz,'mm','cylinder force in the cheek plane' if inline else 'cylinder force at t 0.33 m',len(N),'nodes; von Mises MPa: [plate face, mid-plane only], where, pose (reach, drop, push direction)')
    for zn in res['W4']: print(f'  {zn:108s}',*[res[c][zn][:2] for c in ('W1','W4','W4D')],*res['W4'][zn][2:])
    f=ol.H/'fe_coxa.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{sz:g} mm'+(' inline' if inline else '')]=res; json.dump(J,open(f,'w'),indent=1)
