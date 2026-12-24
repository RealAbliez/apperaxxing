"""Review D: stick as a plate model. Stick axes: x from the elbow pin to the wrist, y left, z normal (cylinder side up). Box 580 x 740, flange 23, web 16; tail behind the elbow flange 32.5, web 18, tapering to 400 deep.
closed : the box package C calculates
slot   : top flange open for 320 mm in the middle from the tail end to the wrist end, because the tilt cylinder (268 mm barrel) and the hitch horn (284 mm with its rod eye) pass there in every pose (own_slots.py)
Kind assumptions: every boss and lug in the web plane, each pair joined by a rigid pin; the tilt cylinder base pin and the stick cylinder pins carried by the webs; 20 mm half diaphragms below the cylinder; flanges to x 1.00 m.
Run: python fe_stick.py [mesh mm] [closed|slot]"""
import sys,json; from fe_lib import *; from own_arm import *; from fe_boom import scan,R3,v3,Y
def stick_loads(q,F):
    """(m,9): wrist Fx Fy Fz Mx Mz, tilt cylinder base pin Fx Fz, stick cylinder lugs Fx Fz (both), stick axes, kN kNm"""
    g=geo(q); R=R3(q[1]); w=weights(q,g); Wt=sum(m for n_,m,_ in w if n_ in ('hitch','cutter'))*GROW*G; base,_=cyl(q,np.zeros(2)); ur,_=cyl(q,np.array([1.,0]),0.); uz,_=cyl(q,np.array([0,1.]),0.); f=lambda k:base[k][0]+ur[k][0]*F[:,0]+uz[k][0]*F[:,2]
    es,et=v3(base['stick'][3]),v3(base['tilt'][3]); fs,ft=f('stick'),f('tilt'); W=(F+[0,0,-Wt]+ft[:,None]*et)@R.T; M=np.cross(v3(g['D']-g['W']),F*[0,1,0])@R.T; b=(-ft[:,None]*et)@R.T; s=(fs[:,None]*es)@R.T
    return np.stack([W[:,0],W[:,1],W[:,2],M[:,0],M[:,2],b[:,0],b[:,2],s[:,0],s[:,2]],1)
def geometry(var):
    yw=282.; zf=358.5; P=[]; S0=160.
    def flange(nm,t,pts):      # pts: list of (x,z) corners; strips outside the slot if open
        for (x0,z0),(x1,z1) in zip(pts,pts[1:]):
            ys=[(-yw,yw)] if not(var=='slot' and nm.startswith('top')) else [(-yw,-S0),(S0,yw)]
            for a,b in ys: P.append(dict(name=nm,t=t,poly=[(x0,a,z0),(x1,a,z1),(x1,b,z1),(x0,b,z0)]))
    flange('top flange',23,[(0,zf),(1000,zf)]); flange('bottom flange',23,[(0,-zf),(1000,-zf)]); flange('top tail flange',32.5,[(-700,184),(0,zf)]); flange('bottom tail flange',32.5,[(-700,-184),(0,-zf)])
    for s in (1,-1):
        y=s*yw; P.append(dict(name=f'web {s}',t=16,poly=[(0,y,-zf),(1000,y,-zf),(1150,y,-140),(1150,y,140),(1000,y,zf),(0,y,zf)],add=[((1150,y,0),Y,140.)],holes=[((0,y,0),Y,70.),((1150,y,0),Y,65.)],thick=[((0,y,0),Y,165.,138),((1150,y,0),Y,140.,141)]))
        P.append(dict(name=f'web tail {s}',t=18,poly=[(0,y,-zf),(0,y,zf),(-700,y,184),(-850,y,430),(-950,y,330),(-700,y,-184)],add=[((-850,y,380),Y,115.),((-700,y,200),Y,125.)],holes=[((0,y,0),Y,70.),((-850,y,380),Y,50.),((-700,y,200),Y,60.)],thick=[((0,y,0),Y,165.,138),((-850,y,380),Y,115.,116),((-700,y,200),Y,125.,82)]))
    top=lambda x:zf if var=='closed' else 60.
    for x in (150.,700.): P.append(dict(name=f'diaphragm {x:.0f}',t=20,poly=[(x,-yw,-zf),(x,yw,-zf),(x,yw,top(x)),(x,-yw,top(x))]))
    return P
def run(h,var):
    P=geometry(var); N,E=shell_mesh(P,h,[((0,s*282,0),300,h*.6) for s in (1,-1)]); rg=lambda x,z,r:[i for s in (1,-1) for i in ring(N,(x,s*282,z),Y,r)]
    rig=[(rg(0,0,70.),(0,0,0)),(rg(1150,0,65.),(1150,0,0)),(rg(-700,200,60.),(-700,0,200)),(rg(-850,380,50.),(-850,0,380))]
    st=[[(1,'T',1,1e3)],[(1,'T',2,1e3)],[(1,'T',3,1e3)],[(1,'R',1,1e6)],[(1,'R',3,1e6)]]+[[(k,'T',d,1e3)] for k in (2,3) for d in (1,3)]
    return (*run_shell(f'stick{h:g}{var}',N,E,rig,[(0,'T',1,2,3),(0,'R',1,3)],st),P,len(N),len(E))
def zones(P,own,X):
    nm=np.array([p['name'] for p in P])[own][:,None].repeat(6,1); x,y,z=X[...,0],X[...,1],X[...,2]; w=np.char.startswith(nm,'web'); tf=np.char.startswith(nm,'top'); bf=np.char.startswith(nm,'bottom'); c=30.; far=lambda a,b,r:np.hypot(x-a,z-b)>r
    j=(abs(x-150)>c)&(abs(x-700)>c)&(abs(x)>c); iny=(abs(y)<282-c); ed=(abs(y)<200)
    return {'bottom flange, x 0.03 to 0.95 m':bf&j&iny&(x>0)&(x<950),'top flange, x 0.03 to 0.95 m':tf&j&iny&(x>0)&(x<950),'top tail flange, x -0.6 to 0':tf&j&iny&(x<0)&(x>-600),'bottom tail flange, x -0.6 to 0':bf&j&iny&(x<0)&(x>-600),
     'webs, x 0.2 to 0.95 m':w&j&(x>200)&(x<950)&(abs(z)<358-c)&far(1150,0,175),'web round the elbow boss, 30-100 mm off':w&j&(np.hypot(x,z)>195)&(np.hypot(x,z)<265),'tail webs, clear of bosses':w&j&(x<-30)&(x>-640)&far(0,0,200)&far(-700,200,155)&far(-850,380,145)&(abs(z)<358-c-(-x)*.25),
     'web front of the last flange, round the wrist boss':w&(x>1000)&far(1150,0,170)}
if __name__=='__main__':
    h=float(sys.argv[1]) if len(sys.argv)>1 else 35.; var=(sys.argv+['']*2)[2] or 'closed'
    S_,X,own,P,nn,ne=run(h,var); Z=zones(P,own,X); O=dict(nodes=nn,elements=ne); print(f'{h:g} mm {var}: {nn} nodes, {ne} elements; von Mises MPa [face/mid-plate] M1 | M2 | 180 kN; place, pose of the M2 face value')
    for zn,m in Z.items():
        if not m.any(): continue
        r=[]
        for F in (M1,M2,180.): b,wh,ks,L=scan(S_,m,stick_loads,F); i=b[:,0].argmax(); r.append((round(float(b[:,0].max())),round(float(b[:,1].max())),X[m][i].round().tolist(),ks[wh[i,0]//200]))
        O[zn]=dict(zip(('M1','M2','180'),r)); print(f'  {zn:55s}',*[f'{v[0]:5d}/{v[1]:4d}' for v in r],r[1][2],r[1][3])
    f=H/'fe_stick.json'; J=json.load(open(f)) if f.exists() else {}; J[f'{h:g} mm {var}']=O; json.dump(J,open(f,'w'),indent=1)
