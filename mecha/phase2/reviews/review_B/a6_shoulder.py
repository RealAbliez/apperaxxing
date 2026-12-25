"""Method check of package A revision 6: the torso shoulder, own shell model (own mesh code g_fe.py, S6 triangles). Plate outlines of A read as data; hook ring, hook foot and crank tube left out.
Held at the slew ring seat; each pin is a round steel beam through both eyes, eyes rigid on the pin (tight pins), loads of the boom bosses and lift cylinders on the pin. Run: python a6_shoulder.py size local"""
import sys,time; from g_fe import *
t0=time.time(); SZ,LO=float(sys.argv[1]),float(sys.argv[2]); RAW=json.load(open(H/'a6_torso_plates.json')); PL=[]; T72=np.arange(72)*math.pi/36; ng=lambda x,y,z,r:[[x+r*math.cos(a),y+r*math.sin(a),z] for a in T72]
g={}
for p in RAW:
    q=dict(name=p['name'],t=p['t'])
    if 'cyl' in p or p['name']=='hook foot': continue
    if 'ring' in p: x,y,z,ro,ri=p['ring']; q.update(pts=ng(x,y,z,ro),cuts=[ng(x,y,z,ri)])
    elif 'ringy' in p: x,y,z,ro,ri=p['ringy']; q.update(pts=[[x+ro*math.cos(a),y,z+ro*math.sin(a)] for a in T72[::2]],holes=[((x,y,z),ri)])
    else:
        P=[a for i,a in enumerate(p['pts']) if np.linalg.norm(np.subtract(a,p['pts'][i-1]))>1e-3]; q.update(pts=P,holes=[((h[0],h[1],h[2]),h[3]) for h in p.get('holes',[]) if h[3]<200],cuts=[ng(h[0],h[1],h[2],h[3]) for h in p.get('holes',[]) if h[3]>=200]+p.get('cuts',[]))
    PL.append(q)
rf=[((2165,s*425.5,2605),70,LO) for s in (1,-1)]+[((1900,s*y,3000),90,30) for s in (1,-1) for y in (425.5,194.5)]+[((2440,s*y,2410),60,25) for s in (1,-1) for y in (350,530)]
m=Sh(PL,SZ,rf); print(len(m.C),'triangles',len(m.X),'nodes',round(m.mass()),'kg',round(time.time()-t0),'s',flush=True)
R=[]; B=[]; 
for (x,z,r,ys,yl,D_) in ((1900,3000,80,(425.5,194.5),289.5,160.),(2440,2410,50,(530,350),440,100.)):
    for s in (1,-1):
        k=len(R); R+=[(m.ring((x,s*ys[0],z),r),(x,s*ys[0],z)),(m.ring((x,s*ys[1],z),r),(x,s*ys[1],z))]; B.append(dict(st=[((x,s*ys[0],z),k),((x,s*yl,z),None),((x,s*ys[1],z),k+1)],D=D_,d=0.))
seat=np.unique(m.C[np.isin(m.PI,[i for i,p in enumerate(PL) if p['name']=='base plate, ring seat'])]); q=np.hypot(m.X[seat,0]-1000,m.X[seat,1]); seat=seat[abs(q-990)<25]
U=1e5; st=[[(1,'B',1,U)],[(1,'B',3,U)],[(101,'B',1,U)],[(101,'B',3,U)],[(0,'T',2,U/2),(2,'T',2,U/2)],[(201,'B',1,U/2),(301,'B',1,U/2)],[(201,'B',3,U/2),(301,'B',3,U/2)]]
m.run('a6s',R,[('N',seat,1,3)],st,B); m.save(f'm6/shoulder_{SZ:.0f}_{LO:.0f}'); print('solved',round(time.time()-t0),'s')
