"""Progress pictures in Blender (Cycles) from the meshes of export_meshes.py.
Usage: PYTHONPATH=<bpy site> python scene.py DATA_DIR OUT.png VIEW [width] [samples]     VIEW: mining | walking | status | detail
Colours of 'status': blue = shaped by the engineering packages, amber = roll frame (new), grey = envelope box, not detailed yet."""
import sys,math,pickle,random; import numpy as np, bpy; from mathutils import Vector,Matrix
D,OUT,VIEW=sys.argv[1:4]; WD=int(sys.argv[4]) if len(sys.argv)>4 else 800; SM=int(sys.argv[5]) if len(sys.argv)>5 else 24
load=lambda n:pickle.load(open(f'{D}/{n}.pkl','rb')); LG,AR,RF=load('legs'),load('arm'),load('roll'); ST=VIEW=='status'; random.seed(4); rng=np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
# ---------------------------------------------------------------- materials
def mat(n,c,r=.5,m=0.,wear=0.,noise=0.,bump=0.,scale=6.,trans=0.):
    M=bpy.data.materials.new(n); M.use_nodes=True; N,L=M.node_tree.nodes,M.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if trans: b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=1.12
    if noise or bump:
        g=N.new('ShaderNodeNewGeometry'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.65; L.new(g.outputs['Position'],t.inputs['Vector'])
        if noise:
            q=N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position=.35; q.color_ramp.elements[1].position=.72; q.color_ramp.elements[0].color=(*c,1); q.color_ramp.elements[1].color=(*[x+(y-x)*noise for x,y in zip(c,(.42,.38,.31))],1); L.new(t.outputs['Fac'],q.inputs['Fac']); L.new(q.outputs['Color'],b.inputs['Base Color'])
        if bump: u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.05; L.new(t.outputs['Fac'],u.inputs['Height']); L.new(u.outputs['Normal'],b.inputs['Normal'])
    return M
if ST:
    E=mat('eng',(.045,.17,.42),.42); G=mat('env',(.42,.43,.44),.6); A=mat('roll',(.85,.33,.03),.42); CH=mat('chrome',(.75,.77,.8),.18,1.); GL=mat('glass',(.42,.43,.44),.6); DK=mat('dk',(.07,.075,.08),.55)
    MT=dict(paint=E,dark=E,roll=A,env=G,chrome=CH,cyl=E,glass=G,black=DK,tool=G,ballast=G,cab=G,pin=CH)
else:
    MT=dict(paint=mat('paint',(.74,.33,.018),.42,0,noise=.55,scale=2.2),dark=mat('dark',(.075,.08,.088),.5,.2,noise=.45,scale=2.5),roll=mat('roll',(.16,.17,.18),.45,.3,noise=.3,scale=3.),env=mat('env',(.56,.56,.53),.5,noise=.5,scale=2.),chrome=mat('chrome',(.8,.82,.84),.12,1.),cyl=mat('cyl',(.10,.105,.115),.38,.4,noise=.35,scale=4.),glass=mat('glass',(.04,.065,.075),.04,.0),black=mat('black',(.015,.015,.016),.6),tool=mat('tool',(.13,.13,.135),.45,.7,noise=.6,scale=5.),ballast=mat('ballast',(.10,.10,.105),.7,noise=.5),cab=mat('cab',(.60,.60,.57),.42,noise=.3,scale=2.5),pin=mat('pin',(.45,.42,.36),.35,.9))
ROCK=mat('rock',(.36,.325,.27),.95,noise=.75,bump=.9,scale=1.6); DIRT=mat('dirt',(.27,.235,.185),.97,noise=.6,bump=.8,scale=2.4)
# ---------------------------------------------------------------- helpers
def weld(V,F):
    V=np.asarray(V,float); _,i,j=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True); j=j.ravel(); G=[]
    for f in F:
        g=[int(j[k]) for k in f]; g=[g[k] for k in range(len(g)) if g[k]!=g[k-1]]
        if len(set(g))>2: G.append(g)
    return V[i],G
def obj(n,V,F,m,smooth=False,bev=0.):
    if smooth: V,F=weld(V,F)
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V,float).tolist(),[],[list(map(int,f)) for f in F]); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); me.materials.append(m if not isinstance(m,str) else MT[m])
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.015,n='box'):
    V=[(x,y,z) for x in sorted((x0,x1)) for y in sorted((y0,y1)) for z in (z0,z1)]; return obj(n,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,bev=bev)
def tub(a,b,r,m,n=24,r2=None,name='tube',phase=0.):
    a,b=np.array(a,float),np.array(b,float); e=(b-a)/np.linalg.norm(b-a); u=np.cross(e,[0,0,1.] if abs(e[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); w=np.cross(e,u); an=np.arange(n)*2*np.pi/n+phase; R=lambda q,s:[q+s*(math.cos(t)*u+math.sin(t)*w) for t in an]; r2=r if r2 is None else r2
    return obj(name,R(a,r)+R(b,r2),[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m,smooth=n>8,bev=.012 if n==4 else 0)
sq=lambda a,b,s,m:tub(a,b,s/math.sqrt(2),m,4,phase=math.pi/4)
# ---------------------------------------------------------------- legs
def legmat(k):
    if k.startswith('coxa') or k.startswith('femur w') or k.startswith('femur f') or k.startswith('tibia'): return 'paint'
    if 'rod' in k and 'eye' not in k: return 'chrome'
    if 'barrel' in k or 'eye' in k: return 'cyl'
    if 'pin' in k or 'boss' in k or 'hub' in k: return 'pin'
    return 'dark'
XY={'1':4.5,'2':1.33,'3':-1.83,'4':-5.0}; walk=VIEW in('walking',)
PH=dict(L1='1 down',R4='1 down',L4='2 down',R1='2 down',L2='0 up',R3='0 up',L3='3 down',R2='3 down') if walk else {}
for s,side in ((1,'L'),(-1,'R')):
    for i,x in XY.items():
        n=side+i; ph=PH.get(n,'0 down'); P=LG['poses'][ph]; assert P['ok'],ph
        # left: r -> +y, t -> -x; right: r -> -y, t -> +x. Foot ahead (+x) is t = -dx on the left, +dx on the right
        B=np.array([[0,-s,0],[s,0,0],[0,0,1.]]); o0=np.array([x,s*1.90,1.70]); psi=-s*P['psi']; c,sn=math.cos(psi),math.sin(psi); Rz=np.array([[c,-sn,0],[sn,c,0],[0,0,1.]]); k0=np.array([LG['kr'],0,0]); W=lambda v:(v@B.T)+o0
        for g,(R,o) in P['place'].items():
            for k,(V,F) in LG['groups'][g].items(): obj(f'{n} {k}',W((V@R.T+o-k0)@Rz.T+k0),F,legmat(k),smooth='pin' in k or 'tube' in k or 'barrel' in k or 'rod' in k or 'hub' in k or 'boss' in k or 'ball' in k)
        for k in ('yaw brackets','yaw tray','kingpins'): V,F=LG['groups']['frame'][k]; obj(f'{n} {k}',W(V),F,'pin' if k=='kingpins' else 'dark')
        for k,(V,F) in LG['yaw'][ph][-s if P['psi'] else 1].items(): obj(f'{n} {k}',W(V),F,legmat(k),smooth=True)
        f=W(((P['foot']-k0)@Rz.T+k0)[None])[0]; X,Y,z=f[0],f[1],f[2]-.17
        tub((X,Y,z),(X,Y,z+.03),.437,'dark',48); tub((X,Y,z+.03),(X,Y,z+.182),.16,'dark',40)
        for q in range(8):
            a=q*math.pi/4+.39; d=np.array([math.cos(a),math.sin(a)]); t=np.array([-d[1],d[0]])*.010; p=lambda r,zz,u:(X+d[0]*r+u*t[0],Y+d[1]*r+u*t[1],z+zz)
            obj('rib',[p(r,zz,u) for u in (-1,1) for r,zz in ((.15,.03),(.425,.03),(.425,.09),(.15,.18))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'dark')
# ---------------------------------------------------------------- frame, torso, equipment, roll frame, arm
for k,(V,F) in {**AR['frame'],**{k:v for k,v in AR['torso'].items() if k not in('cab',)}}.items(): obj(k,V,F,'env' if 'rake' in k else 'dark',bev=0)
tub((1,0,2.13),(1,0,2.29),1.02,'pin',72)
for a in range(7):
    for y in (-.785,0): box(-4.95+a*.56,-4.41+a*.56,y+.01,y+.775,1.12,1.26,'ballast',.01)
for (x0,y0,z0),(x1,y1,z1) in (((-4.05,-1,2.15),(-3.55,1,4.0)),((-3.5,-.52,2.15),(-2.25,.52,3.4)),((-3.45,.57,2.15),(-2.35,1,3.0)),((-2.22,-.55,2.15),(-1.88,.55,2.9)),((-1.85,-1,2.15),(-1.31,1,3.28)),((-1.01,-1.05,2.15),(-.55,1.05,2.40)),((-5.5,-.97,2.15),(-4.12,.97,2.46)),((-.80,1.07,2.1),(.40,1.72,2.13)),((-.80,-1.72,2.1),(.05,-1.07,2.13))): box(x0,x1,y0,y1,z0,z1,'env',.03)
if not ST:
    for i in range(17): box(-4.075,-4.05,-.92,.92,2.30+i*.1,2.345+i*.1,'black',0)      # cooler grille
    for i in range(6): tub((-5.3+i*.2,-.55,2.47),(-5.3+i*.2,.55,2.47),.075,'cyl')
    for i in range(9): box(-3.4+i*.12,-3.34+i*.12,-.53,-.52,2.5,3.2,'black',0)
    tub((-2.7,.8,3.0),(-2.7,.8,4.1),.075,'cyl')
N,M=RF['N'],RF['M']
for a,b,g in M: sq(N[a],N[b],RF['sec'][g][0]/1e3,'roll')
for k,p in N.items():
    if k[0] in 'tf': x,y,z=p; box(x-.24,x+.24,y-math.copysign(.16,y),y+math.copysign(.10,y),z-.24,z+.14,'roll',.05)
    if k[0]=='b': x,y,z=p; box(x-.2,x+.2,y-.17,y+.17,z,z+.04,'roll',.004)
pose={'mining':'high','walking':'walking','status':'walking','detail':'high'}[VIEW]
for k,(V,F) in AR[pose].items():
    m='env' if k=='cutter' else 'paint' if k in('boom','stick','hitch') else 'chrome' if 'rod' in k else 'cyl' if 'cylinder' in k else 'pin' if 'pin' in k else 'black'
    if k=='cutter' and not ST: m='tool'
    obj(k,V,F,m,smooth='pin' in k or 'rod' in k or 'cylinder' in k or m=='black')
# cutter picks: for looks only, the pick layout belongs to the maker
V=AR[pose]['cutter'][0]; hi=pose=='high'
rim=V[np.abs(np.abs(V[:,1])-.4)<1e-4]
if len(rim) and not ST:
    c=(rim.max(0)+rim.min(0))/2; R=(rim[:,2].max()-rim[:,2].min())/2
    for j in range(9):
        for q in range(12):
            a=2*math.pi*(q/12+j*.037); y=-.36+j*.09; d=np.array([math.cos(a),0,math.sin(a)]); t=np.array([-d[2],0,d[0]]); p=np.array([c[0],y,c[2]])+d*(R-.045); tub(p,p+(d*.8+t*.6)*.07,.032,'tool',8); tub(p+(d*.8+t*.6)*.07,p+(d*.8+t*.6)*.125,.02,'chrome',8,r2=.003)
# cab: package D envelope x 0.05-1.75, y 0.45-1.85, z 3.05-4.80; posts 120 x 200
x0,x1,y0,y1,z0,z1=.05,1.75,.45,1.85,3.05,4.80
if ST: box(x0,x1,y0,y1,z0,z1,'cab',.04)
else:
    for x in (x0,x1-.12):
        for y in (y0,y1-.16): box(x,x+.12,y,y+.16,z0,z1,'cab',.02)
    box(x0,x1,y0,y1,z0,z0+.14,'cab',.02); box(x0-.03,x1+.12,y0-.02,y1+.02,z1-.14,z1,'cab',.03); box(x0+.03,x1-.03,y0+.03,y1-.03,z0+.14,z0+.42,'cab',.01)
    box(x1-.07,x1-.05,y0+.16,y1-.16,z0+.42,z1-.14,'glass',0); [box(x0+.12,x1-.12,y,y+.02,z0+.42,z1-.14,'glass',0) for y in (y0+.05,y1-.07)]; box(x0+.03,x0+.05,y0+.16,y1-.16,z0+.42,z1-.14,'glass',0)
    for i in range(6): box(x1-.01,x1+.02,y0+.2+i*.19,y0+.225+i*.19,z0+.42,z1-.14,'black',.004)      # front guard bars
    HL=bpy.data.materials.new('lamp'); HL.use_nodes=True; b=HL.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.93,.8,1); b.inputs['Emission Strength'].default_value=6
    for y in (.65,1.65): box(x1+.10,x1+.17,y-.10,y+.10,z1-.02,z1+.12,'black',.01); box(x1+.17,x1+.175,y-.08,y+.08,z1,z1+.10,HL,0)
# rake blade at the end of the parked arm (envelope)
v=AR['torso']['rake arm parked'][0]; tip=v[v[:,0]>v[:,0].max()-.05].mean(0); box(tip[0]-.1,tip[0]+.05,tip[1]-.6,tip[1]+.6,tip[2]-.55,tip[2]+.1,'env',.02)
# person 1.80 m
def person(x,y,face,z=0.):
    vest=mat('vest',(.9,.32,.02),.7) if not ST else MT['black']; tr=mat('tr',(.03,.04,.07),.8) if not ST else MT['black']; hat=mat('hat',(.85,.85,.82),.35) if not ST else MT['black']; sk=mat('sk',(.42,.26,.18),.6) if not ST else MT['black']
    d=np.array([math.cos(face),math.sin(face),0]); l=np.array([-d[1],d[0],0]); o=np.array([x,y,z]); p=lambda a,b,c:o+d*a+l*b+np.array([0,0,c])
    def ball(q,r,m,sc_=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=tuple(q),segments=24,ring_count=14); k=bpy.context.object; k.scale=sc_; k.data.materials.append(m); k.data.polygons.foreach_set('use_smooth',[True]*len(k.data.polygons))
    for s in (1,-1): tub(p(0,s*.10,.05),p(0,s*.10,.88),.065,tr,16,r2=.085); box(*sorted((p(-.09,s*.1,0)[0],p(.17,s*.1,0)[0])) if abs(d[0])>.5 else (x-.06,x+.06),*( (p(0,s*.1,0)[1]-.05,p(0,s*.1,0)[1]+.05) if abs(d[0])>.5 else sorted((p(-.09,0,0)[1],p(.17,0,0)[1]))),z,z+.1,MT['black'],.02); tub(p(0,s*.215,1.42),p(.03,s*.26,1.12),.05,vest,14); tub(p(.03,s*.26,1.12),p(.13,s*.23,.90),.042,vest,14); ball(p(.14,s*.23,.87),.045,sk); ball(p(0,s*.2,1.42),.068,vest)
    tub(p(0,0,.86),p(0,0,1.22),.155,vest,20,r2=.17); tub(p(0,0,1.22),p(0,0,1.48),.17,vest,20,r2=.13); ball(p(0,0,1.45),.13,vest,(1,1,.5)); tub(p(0,0,1.46),p(0,0,1.56),.05,sk,14); ball(p(.01,0,1.655),.105,sk,(1,.88,1.15)); ball(p(0,0,1.70),.125,hat,(1.1,1,.85))
# ---------------------------------------------------------------- surroundings
from mathutils import noise as NZ
fb=lambda x,y,z,s,o=5:sum(NZ.noise(Vector((x*s*2**i,y*s*2**i,z*s*2**i)))*.5**i for i in range(o))
flat=[]
def ground(face=None):
    n=260; X=np.r_[np.linspace(-60,-12,40),np.linspace(-11.8,12,n),np.linspace(12.2,60,40)]; Y=np.r_[np.linspace(-60,-12,40),np.linspace(-11.8,12,n),np.linspace(12.2,60,40)]
    H=np.array([[.10*fb(x,y,0,.7)+.05*fb(x,y,3,2.6,3)+(.012*max(0,math.hypot(x,y)-13)*(1+fb(x,y,9,.08,3))) for y in Y] for x in X])
    XX,YY=np.meshgrid(X,Y,indexing='ij'); feet=[(x,s*3.4) for x in XY.values() for s in (1,-1)]; w=np.ones_like(H)
    for a,b in feet: w=np.minimum(w,np.clip((np.hypot(XX-a,YY-b)-.7)/.8,0,1)) if True else w
    H=H*w-.012; a,b=H.shape; V=np.stack([XX,YY,H],-1).reshape(-1,3); I=np.arange(a*b).reshape(a,b); F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); obj('ground',V,F,DIRT,smooth=False); [setattr(p,'use_smooth',True) for p in bpy.data.objects['ground'].data.polygons]
    return lambda x,y:float(H[np.abs(X-x).argmin(),np.abs(Y-y).argmin()])
def ico(k):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=k,radius=1.); bm.verts.ensure_lookup_table(); V=np.array([v.co[:] for v in bm.verts]); F=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); return V,F
IC={2:ico(2),3:ico(3)}; SV_=[];SF_=[]
def stone(x,y,z,r):      # one mesh for all stones: cut-off icospheres
    V,F=IC[2 if r<.25 else 3]; P=V.copy()
    for _ in range(9): n_=rng.normal(size=3); n_/=np.linalg.norm(n_); e=P@n_-random.uniform(.5,.85); P-=np.outer(np.maximum(e,0),n_)
    P=P*rng.uniform(.65,1.2,3)*(1+.05*rng.normal(size=(len(P),1)))*r+[x,y,z]; SF_.append(F+sum(map(len,SV_))); SV_.append(P)
def clear(x,y): return all(math.hypot(x-a,y-s*3.4)>.8 for a in XY.values() for s in (1,-1))
if ST:
    bpy.ops.mesh.primitive_plane_add(size=400); bpy.context.object.data.materials.append(mat('floor',(.80,.81,.82),.8))
else:
    hz=ground()
    if VIEW in('mining','detail'):      # quarry face 7 m high in front, cut back where the drum works
        fx=float(AR[pose]['cutter'][0][:,0].max())-.06; nz=130; Yy=np.r_[np.linspace(-32,-3,110),np.linspace(-2.95,2.95,240),np.linspace(3,32,110)]; ny=len(Yy); T=np.linspace(0,1,nz+30); V=[]
        for y in Yy:      # crest 6.5 m; one strip of drum width (0.80 m) is being cut from the crest down
            for t in T:
                if t<.8: z=t/.8*6.8-.3; x=max(fx-.62,fx-.42+.75*abs(fb(y,z,1,.16,3))+.30*fb(y,z,5,.55,4)+.08*abs(fb(y,z,7,2.4,3)))+.035*max(0,z-2)
                else: z=6.5+.2*fb(y,t*30,3,.5,3)+(t-.8)*3; x=fx-.10+(t-.8)*150
                if abs(y)<.43 and z>5.55: x=max(x,fx+.03+.03*math.sin(z*38)+.35*(max(0,5.62-z)/.07))
                V.append((x,y,z))
        m=len(T); I=np.arange(ny*m).reshape(ny,m); obj('face',V,np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4),ROCK)
        for _ in range(230):
            x=fx-abs(rng.normal(0,.8))+.5; y=rng.normal(0,3.2)
            if clear(x,y): stone(x,y,.06+max(0,(x-fx+1.0))*.30,min(.42,.06+rng.exponential(.10)))
    for _ in range(420):
        x,y=rng.uniform(-13,8 if VIEW!='walking' else 13),rng.uniform(-13,13)
        if clear(x,y): stone(x,y,hz(x,y),min(.38,.03+rng.exponential(.06)))
    if VIEW=='walking':
        ny=200; V=[]; Yy=np.linspace(-90,90,ny); m=60
        for y in Yy:
            for t in np.linspace(0,1,m): b=min(2,int(t*3)); V.append((-34-b*7-1.5*fb(y,t*9,1,.12,4)-(t*3-b)*1.0-(6.2 if (t*3-b)>.93 else 0),y,b*7.5+min(1,(t*3-b)/.93)*7.5-.5))
        I=np.arange(ny*m).reshape(ny,m); obj('benches',V,np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4),ROCK)
# ---------------------------------------------------------------- light, camera
if SV_: obj('stones',np.concatenate(SV_),np.concatenate(SF_),ROCK)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']
sun=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so); sun.angle=math.radians(1.2 if not ST else 12)
if ST: bg.inputs[0].default_value=(.90,.93,.97,1); bg.inputs[1].default_value=.75; sun.energy=2.2; so.rotation_euler=(math.radians(38),0,math.radians(35))
else:
    g=nt.nodes.new('ShaderNodeTexGradient'); tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs['Z'],r.inputs['Fac']); nt.nodes.remove(g)
    e=r.color_ramp.elements; e[0].position=0.; e[0].color=(.78,.76,.72,1); e[1].position=.55; e[1].color=(.20,.36,.62,1); k=r.color_ramp.elements.new(.12); k.color=(.60,.68,.76,1); nt.links.new(r.outputs['Color'],bg.inputs[0]); bg.inputs[1].default_value=1.0; sun.energy=4.4; sun.color=(1,.90,.76); so.rotation_euler=(math.radians(50),0,math.radians({'mining':-28,'detail':-28,'walking':62}[VIEW]))
C=dict(mining=((-6.4,-15.6,2.7),(.9,0,3.15),30),walking=((12.6,11.4,2.5),(-.6,0,2.75),32),status=((14.6,-16.4,8.2),(-.3,-.3,2.35),39),detail=((-1.2,9.0,2.0),(2.5,2.4,2.5),30))[VIEW]
{'mining':lambda:person(-3.4,-5.6,.5),'walking':lambda:person(1.2,8.0,-1.7+math.pi) if False else person(-1.5,7.6,0),'status':lambda:person(6.4,-5.0,-.6),'detail':lambda:None}[VIEW]()
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; cd.lens=C[2]; co.location=C[0]; co.rotation_euler=(Vector(C[1])-Vector(C[0])).to_track_quat('-Z','Y').to_euler()
import time; print('built',round(time.process_time()),'s cpu',flush=True); sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SM; cy.use_denoising=True; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.max_bounces=6; sc.render.threads_mode='FIXED'; sc.render.threads=2; sc.render.resolution_x=WD; sc.render.resolution_y=int(WD*9/16); sc.view_settings.view_transform='AgX' if not ST else 'Standard'
try: sc.view_settings.look='AgX - Medium High Contrast' if not ST else 'None'
except Exception as e_: print(e_)
sc.render.filepath=OUT; sc.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('done',VIEW)
