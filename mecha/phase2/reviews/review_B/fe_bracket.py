"""Review B: yaw brackets of one leg on the hip frame, shell model. Spine 2.10 x 0.86 m, 2.7 m long about the station, both ends fixed; decks 8 mm (14 mm for 0.95 m at the station), side webs 8 mm.
Each bracket: two 20 mm plates 0.14 m apart (0.16 m deep), 0.42 m wide at the kingpin and 0.925 m at the web, two 10 mm edge plates, rigid eye ring of 270 mm. One plate of each bracket is in line with the deck; the other lands on the 8 mm web.
Kind assumptions: a full 8 mm bulkhead exactly at the station ('bulk1'), or two more at +/-0.30 m ('bulk3'); no slots for the yaw cylinders; no weight in the frame. A shows no plate behind the second bracket plate.
Run: python fe_bracket.py [mesh mm] [bulk1|bulk3|cont]   cont = 20 mm continuation plate 0.5 m deep inside the web (the obvious repair)"""
import sys,json; from fe_common import *; import own_leg as ol
sz=float(sys.argv[1]) if len(sys.argv)>1 else 40.; var=sys.argv[2] if len(sys.argv)>2 else 'bulk1'
XA=(1,0,0);ZA=(0,0,1); zd,zi=426.,286.; yw=1046.; yk=1450.; P=[]
def flat(z,L): return [(a,b,z) for a,b in L]
R4=lambda x0,x1,y0,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
for s in (1,-1):
    P+= [dict(name=f'deck strip {s}',t=14,pts=flat(s*zd,R4(-475,475,-yw,yw)))]+[dict(name=f'deck {s}',t=8,pts=flat(s*zd,R4(a,b,-yw,yw))) for a,b in ((-1350,-475),(475,1350))]
    for z,n in ((zd,'deck-level plate'),(zi,'inner plate')): P.append(dict(name=f'bracket {n} {s}',t=20,pts=flat(s*z,[(-462.5,yw),(462.5,yw),(210,yk),(-210,yk)]),disks=[((0,yk,s*z),ZA,210,XA)],holes=[((0,yk,s*z),ZA,135,XA)]))
    for q in (1,-1): P.append(dict(name=f'bracket edge plate {s} {q}',t=10,pts=[(q*457,yw,s*zi),(q*205,yk,s*zi),(q*205,yk,s*zd),(q*457,yw,s*zd)]))
    if var=='cont': P.append(dict(name=f'continuation plate {s}',t=20,pts=flat(s*zi,R4(-462.5,462.5,yw-500,yw))))
for q in (1,-1): P.append(dict(name=f'side web {q}',t=8,pts=[(-1350,q*yw,-zd),(1350,q*yw,-zd),(1350,q*yw,zd),(-1350,q*yw,zd)]))
bk=(0.,) if var=='bulk1' else (-300.,0.,300.); P+= [dict(name=f'bulkhead {x:g}',t=8,pts=[(x,-yw,-zd),(x,yw,-zd),(x,yw,zd),(x,-yw,zd)]) for x in bk]
N,E=mesh(P,4*sz,refine=[((0,yw,s*zi),420,sz) for s in (1,-1)]); eye=lambda s:on_circle(N,(0,yk,s*zd),135,axis=ZA)+on_circle(N,(0,yk,s*zi),135,axis=ZA); C0=(zd+zi)/2
ends=[[i for i,x in N.items() if abs(x[0]-q*1350)<.5] for q in (1,-1)]; rig=[(eye(1),(0,yk,C0)),(eye(-1),(0,yk,-C0)),(ends[0],(1350,0,0)),(ends[1],(-1350,0,0))]; bc=[(k,t,1,3) for k in (2,3) for t in 'TR']
F0=1e5; steps=[[(0,'T',1,F0)],[(0,'T',2,F0)],[(1,'T',1,F0)],[(1,'T',2,F0)],[(1,'T',3,F0)],[(0,'T',3,F0)]]
(X,EL,ST),el=solve(f'brk{int(sz)}{var}',N,E,lambda i,b:P[i]['t'],rig,steps,bc)
B,T,W=points(X,EL,el); mid=np.array([(np.array(X[a])+X[b])/2 for a,b in zip(B,T)]); nm=np.array([P[i]['name'] for i,_ in W]); x,y,z=mid.T; st=lambda s:np.array([n.startswith(s) for n in nm]); far=abs(x)<470; w1=st('side web 1')
edge=abs(abs(x)-(457-252*(y-yw)/404))       # distance from the edge plate, along x
Z_={'side web, 20 mm above and below the inner plate':w1&far&(abs(abs(abs(z)-zi)-20)<8)&(abs(x)>40)&(abs(abs(x)-300)>40),'side web, 40 mm or more from every weld':w1&far&(abs(abs(z)-zi)>40)&(abs(z)<zd-40)&(abs(x)>40)&(abs(abs(x)-300)>40),
 'bulkhead, 80 to 200 mm inside the web':st('bulkhead')&(y<yw-80)&(y>yw-200)&(abs(z)<zd-40),
 'bracket deck-level plate, 40 mm clear of web, eye and edge plates':st('bracket deck')&(y>yw+40)&(np.hypot(x,y-yk)>175)&(edge>40)&(y<yk-60),'bracket inner plate, same zone':st('bracket inner')&(y>yw+40)&(np.hypot(x,y-yk)>175)&(edge>40)&(y<yk-60),
 'deck strip, 40 mm or more inside the web, clear of bulkhead':st('deck strip')&(y<yw-40)&(y>0)&(abs(x)<435)&(abs(x)>40)&(abs(abs(x)-300)>40),'continuation plate, 40 mm inside the web':st('continuation')&(y<yw-40)&(abs(x)>40)&(abs(x)<420)}
idx=np.unique(np.concatenate([np.where(v)[0] for v in Z_.values()])); g=lambda n: np.array([[s[q] for q in n] for s in ST])/F0; SB,ST_=g(B[idx]),g(T[idx]); SM=(SB+ST_)/2
def scan(n,k,dz):
    p=ol.poses(np.array((1.38,1.54,1.71,1.88)),np.linspace(-dz,dz,7),n,k,np.radians(np.arange(0,360,15))); Fr,Ft,Fz=p['F']; one=np.ones_like(p['R']); arm=.45+p['R']; h=.72
    # forces leg -> frame. Radial r = +Y, sideways t = +X, z up. Moments about the kingpin mid-height, foot p['z'] below (Fz up on the leg)
    d=-p['z'] if np.mean(p['z'])>0 else p['z']; Mr=arm*Fz-d*Fr; Mt=-d*Ft            # Mr tips the leg up and inwards: upper bracket pushed inboard
    up_r=Fr/2-Mr/h; lo_r=Fr/2+Mr/h; up_t=Ft/2+Mt/h; lo_t=Ft/2-Mt/h; a=np.stack([v*one for v in (up_t,up_r,lo_t,lo_r,Fz)]); o=[vm(np.einsum('lpc,lj->pjc',S[:5],a,optimize=True).astype(np.float32)) for S in (SB,ST_,SM)]; return np.maximum(o[0],o[1]),o[2],a
res=dict(mesh_mm=sz,nodes=len(N),elements=len(el))
for c,q in (('W1',(263e3,.47,.93)),('W4',(373e3,.384,.68)),('W4D',(485e3,.384,.68)),('W1 now',(250e3,.47,.93)),('W4 now',(315e3,.384,.68))):
    f_,m_,a=scan(*q); res[c]={'largest radial per bracket, kN':round(float(abs(a[[1,3]]).max())/1e3)}
    for zn,mask in Z_.items():
        k=np.where(mask[idx])[0]
        if len(k): i=k[f_[k].max(1).argmax()]; res[c][zn]=[round(float(f_[k].max())),round(float(m_[k].max())),[round(float(v)) for v in mid[idx[i]]]]
print(sz,'mm',var,len(N),'nodes; von Mises MPa [plate face, mid-plane]; radial',[res[c]['largest radial per bracket, kN'] for c in ('W1','W4','W4D')])
for zn in Z_: 
    if zn in res['W4']: print(f'  {zn:72s}',*[res[c][zn][:2] for c in ('W1','W4','W4D','W1 now','W4 now')],res['W4'][zn][2])
f=ol.H/'fe_bracket.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{sz:g} mm {var}']=res; json.dump(J,open(f,'w'),indent=1)
