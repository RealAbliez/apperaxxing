"""Review D: boom as a plate model. Boom axes: x from the shoulder pin to the elbow, y left, z normal. 600 x 800 mm, webs 18, flanges 28 to x 1.45 m then 23, S690.
closed : the box package C calculates, closed to the elbow bosses
fork   : top flange and inside of the box left out where the stick and its tail pass (own_slots.py: top flange from x 2.06 m, inside from 1.94 m), with a full end plate at 1.92 m
pair of lift lugs: the cylinders run at y +/-0.44, the webs at +/-0.291. 'offset' puts the force where the cylinder is, 'inplane' moves it into the web (kindest)
Kind assumptions: elbow bosses and shoulder bosses in the web plane, each pair joined by a rigid pin; stick cylinder lugs on or inside the webs, not outside; full diaphragms at x 0.3, 1.0 and 1.92 m.
Loads: C's 30 poses, tool force in 200 directions in space, dead load of everything outboard with 15 % growth. Run: python fe_boom.py [mesh mm] [closed|fork] [offset|inplane]"""
import sys,json; from fe_lib import *; from own_arm import *
def dirs(m=200): i=np.arange(m)+.5; ph=np.arccos(1-2*i/m); th=np.pi*(1+5**.5)*i; return np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
R3=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])      # arm axes (r,y,z) -> member axes
v3=lambda p:np.array([p[0],0,p[1]])
def boom_loads(q,F):
    """F (m,3) in arm axes at the drum centre, kN. Returns (m,9): elbow Fx Fy Fz Mx Mz (kN, kNm), stick cylinder base lug Fx Fz (both), lift lug Fx Fz (both), in boom axes"""
    g=geo(q); R=R3(q[0]); o=[]; w=weights(q,g); Wt=sum(m for n_,m,_ in w if n_ in ('stick','tilt','hitch','cutter'))*GROW*G+.5*[m for n_,m,_ in w if n_=='stickcyl'][0]*GROW*G
    base,_=cyl(q,np.zeros(2)); ur,_=cyl(q,np.array([1.,0]),0.); uz,_=cyl(q,np.array([0,1.]),0.)
    f=lambda k:base[k][0]+ur[k][0]*F[:,0]+uz[k][0]*F[:,2]
    es,el=v3(base['stick'][3]),v3(base['lift'][3]); fs,fl=f('stick'),f('lift'); E=F+[0,0,-Wt]+fs[:,None]*es; M=np.cross(v3(g['D']-g['E']),F*[0,1,0]); e=E@R.T; m=M@R.T; b=(-fs[:,None]*es)@R.T; l=(fl[:,None]*el)@R.T
    return np.stack([e[:,0],e[:,1],e[:,2],m[:,0],m[:,2],b[:,0],b[:,2],l[:,0],l[:,2]],1)
Y=(0,1,0)
def geometry(var,side):
    yw=291.; zt=387.; P=[]; xt=1920. if var=='fork' else 2440.; xb=2440.
    rect=lambda x0,x1,z,yy=291.:[(x0,-yy,z),(x1,-yy,z),(x1,yy,z),(x0,yy,z)]
    for nm,z,x1 in (('top flange',zt,2040. if var=='fork' else xb),('bottom flange',-zt,xb)): P+=[dict(name=nm+' 28',t=28,poly=rect(-350,1450,z)),dict(name=nm+' 23',t=23,poly=rect(1450,x1,z))]
    for s in (1,-1):
        y=s*yw; P.append(dict(name=f'web {s}',t=18,poly=[(-350,y,-zt),(2650,y,-zt),(2650,y,zt),(-350,y,zt)] if var!='fork' else [(-350,y,-zt),(2650,y,-zt),(2650,y,zt),(-350,y,zt)],add=[((2650,y,0),Y,165.),((2200,y,-380),Y,145.)],
            holes=[((0,y,0),Y,80.),((2650,y,0),Y,70.),((2200,y,-380),Y,55.)],thick=[((0,y,0),Y,200.,162),((2650,y,0),Y,165.,138),((2200,y,-380),Y,145.,88+18)]))
        for c in (181.,yw): P.append(dict(name='stick cylinder base lug',t=58,poly=[(-380,s*c,zt),(-20,s*c,zt),(-95,s*c,695),(-305,s*c,695)],add=[((-200,s*c,650),Y,115.)],holes=[((-200,s*c,650),Y,50.)]))
    for x in (-350.,300.,1000.,1920.): P.append(dict(name=f'diaphragm {x:.0f}',t=18,poly=[(x,-yw,-zt),(x,yw,-zt),(x,yw,zt),(x,-yw,zt)]))
    return P
def run(h=40.,var='closed',side='offset'):
    P=geometry(var,side); N,E=shell_mesh(P,h,[((2200,s*291,-380),350,h*.55) for s in (1,-1)]); yl=440. if side=='offset' else 291.
    rg=lambda x,z,r:[i for s in (1,-1) for i in ring(N,(x,s*291,z),Y,r)]
    rig=[(rg(0,0,80.),(0,0,0)),(rg(2650,0,70.),(2650,0,0))]+[([i for c in (181.,291.) for i in ring(N,(-200,s*c,650),Y,50.)],(-200,s*260,650)) for s in (1,-1)]+[(ring(N,(2200,s*291,-380),Y,55.),(2200,s*yl,-380)) for s in (1,-1)]
    st=[[(1,'T',1,1e3)],[(1,'T',2,1e3)],[(1,'T',3,1e3)],[(1,'R',1,1e6)],[(1,'R',3,1e6)]]+[[(2,'T',d,500.),(3,'T',d,500.)] for d in (1,3)]+[[(4,'T',d,500.),(5,'T',d,500.)] for d in (1,3)]
    return (*run_shell(f'boom{h:g}{var}{side}',N,E,rig,[(0,'T',1,2,3),(0,'R',1,3)],st),P,len(N),len(E))
def scan(S,mask,loader,F,poses=POS,chunk=4000):
    """largest von Mises over poses and directions per point: on a plate face, and at mid-plate"""
    A=S[:,mask].reshape(S.shape[0],-1,2,6) if S[:,mask].ndim>4 else S[:,mask]; best=np.zeros((A.shape[1],2)); wh=np.zeros((A.shape[1],2),int); D=dirs(); ks=list(poses)
    L=np.concatenate([loader(poses[k],F*D) for k in ks]); mid=A.mean(2)
    for a in range(0,A.shape[1],chunk):
        X=A[:,a:a+chunk]; f=vm(np.einsum('lpfc,ql->pqfc',X,L,optimize=True)).max(2); m=vm(np.einsum('lpc,ql->pqc',mid[:,a:a+chunk],L,optimize=True)); best[a:a+chunk]=np.stack([f.max(1),m.max(1)],1); wh[a:a+chunk]=np.stack([f.argmax(1),m.argmax(1)],1)
    return best,wh,ks,L
def zones(P,own,X):
    nm=np.array([p['name'] for p in P])[own][:,None].repeat(6,1); x,y,z=X[...,0],X[...,1],X[...,2]; w=np.char.startswith(nm,'web'); tf=np.char.startswith(nm,'top'); bf=np.char.startswith(nm,'bottom'); far=lambda a,b,r:np.hypot(x-a,z-b)>r; c=35.
    joint=(abs(abs(x)-300)>c)&(abs(x-1000)>c)&(abs(x-1920)>c)&(x>-300)
    clear=far(0,0,235)&far(2650,0,200)&far(2200,-380,190)
    return {'flanges, x 0.35 to 1.9 m, clear of joints':(tf|bf)&joint&(x>335)&(x<1885)&(abs(y)<291-c)&(abs(x-1450)>c),'webs, x 0.35 to 1.9 m, clear of joints':w&joint&(x>335)&(x<1885)&(abs(z)<387-c),
     'flange step 28 to 23 mm at x 1.45 m, within 35 mm':(tf|bf)&(abs(x-1450)<35)&(abs(y)<291-c),
     'top flange beside the stick cylinder lugs, 30-80 mm off the weld':tf&(x>-380)&(x<60)&(abs(abs(y)-181)>30)&(abs(y)<291-30)&(abs(abs(y)-181)<80),
     'webs, x 1.95 m to elbow boss, 35 mm clear of flange and bosses':w&(x>1955)&clear&(abs(z)<387-c),'web around the lift lug, 45-120 mm outside its edge':w&(x>1800)&(np.hypot(x-2200,z+380)>190)&(np.hypot(x-2200,z+380)<265)&(z>-352)&(abs(x-1920)>c),
     'web top edge, x 2.06 m to 2.45 m (free edge in the fork)':w&(x>2075)&(x<2450)&(z>330),'bottom flange, x 1.95 to 2.4 m':bf&(x>1955)&(x<2400)&(abs(y)<291-c)}
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else 40.; var=(sys.argv+['']*2)[2] or 'closed'; side=(sys.argv+['']*3)[3] or 'offset'
    S_,X,own,P,nn,ne=run(h,var,side); Z=zones(P,own,X); O=dict(nodes=nn,elements=ne); print(f'{h:g} mm {var} {side}: {nn} nodes, {ne} elements; von Mises MPa [face, mid-plate] M1 | M2 | 180 kN; place of the M2 face value')
    for zn,m in Z.items():
        if not m.any(): continue
        r=[]
        for F in (M1,M2,180.): b,wh,ks,L=scan(S_,m,boom_loads,F); i=b[:,0].argmax(); r.append((round(b[:,0].max()),round(b[:,1].max()),X[m][i].round().tolist(),ks[wh[i,0]//200]))
        O[zn]={c:v for c,v in zip(('M1','M2','180'),r)}; print(f'  {zn:70s}',*[f'{v[0]:5d}/{v[1]:4d}' for v in r],r[1][2],r[1][3])
    f=H/'fe_boom.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{h:g} mm {var} {side}']=O; json.dump(J,open(f,'w'),indent=1)
