"""Review D, recheck 1: package H's STEP bodies, taken apart and put together again with my own kinematics in poses of my choice (not H's). 1: masses from the volumes. 2: overlap volume of every pair whose boxes touch (solid modeller).
3: smallest distance to the cab side |y| 450 (box x 0-1.75, z 3.05-4.80) and between parts that do not share a pin (meshes, python-fcl). Run: python rc_clash.py"""
import cadquery as cq,json,math,itertools,time,numpy as np,fcl
from rc_statics import *
V=cq.Vector; t0=time.time(); A=cq.Assembly.importStep(str(PH/'layout_toe.step')); PT={}
def walk(x,l=cq.Location()):
    l=l*x.loc
    if x.obj is not None: PT[x.name]=(x.obj if isinstance(x.obj,cq.Shape) else x.obj.val()).moved(l)
    for c in x.children: walk(c,l)
walk(A); q0=POS['low']; LINK=dict(boom='boom',elbow_pin='boom',stick_cylinder_base_pin='boom',lift_pins='boom',stick='stick',tail_pin='stick',tilt_base_pin='stick',hitch='tool',wrist_load_pins='tool',tilt_load_pin='tool',cutter='tool')
def frame(n,q):
    g=geo(q)
    if n in LINK: J,i=dict(boom=('S',0),stick=('E',1),tool=('W',2))[LINK[n]]; return g[J],q[i]
    k=n.split('_')[0]; b,a=g[k]; an=math.atan2(a[1]-b[1],a[0]-b[0]); return (b if 'cylinder' in n else a),an
def T(o,a): return cq.Location(V((AX+o[0])*1e3,0,o[1]*1e3),V(0,1,0),-math.degrees(a))
if __name__=='__main__' or True: PT={n:s for n,s in PT.items() if 'hose' not in n and 'line' not in n}; LOC={n:s.moved(T(*frame(n,q0)).inverse) for n,s in PT.items()}
O=dict(mass={n:round(s.Volume()/1e9*7850,1) for n,s in PT.items()})
box=lambda s:(lambda b:np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]]))(s.BoundingBox())
rng=np.random.default_rng(11); J=json.load(open(PH/'limits.json'))['joint_deg']; rd=math.radians
def rq(f=None): b,s,t=[lo+(hi-lo)*x for (lo,hi),x in zip((J['boom'],J['stick_to_boom'],J['tool_to_stick']),rng.random(3) if f is None else f)]; return rd(b),rd(b+s),rd(b+s+t)
if __name__=='__main__':
    MY={f'mine {i}':rq() for i in range(4)}; MY['all closed']=rq((1,1,1)); MY['all open']=rq((0,0,0)); MY['H low (as filed)']=q0
    O['overlap_mm3']={}
    for k,q in MY.items():
        P={n:s.moved(T(*frame(n,q))) for n,s in LOC.items()}; B={n:box(s) for n,s in P.items()}; c=0; w={}
        for a,b in itertools.combinations(P,2):
            if (np.maximum(B[a][0],B[b][0])>np.minimum(B[a][1],B[b][1])).any(): continue
            c+=1; x=P[a].intersect(P[b]); v=sum(s.Volume() for s in x.Solids())
            if v>1: w[f'{a}/{b}']=round(v)
        O['overlap_mm3'][k]=dict(deg=[round(math.degrees(x),1) for x in q],pairs=c,found=w); print(k,O['overlap_mm3'][k],round(time.time()-t0),'s',flush=True)
    def bvh(s):
        v,t=s.tessellate(.5,.12); v=np.array([p.toTuple() for p in v]); m=fcl.BVHModel(); m.beginModel(len(v),len(t)); m.addSubModel(v,np.array(t)); m.endModel(); return m
    M={n:bvh(s) for n,s in LOC.items()}; cab=fcl.CollisionObject(fcl.Box(1750,1400,1750),fcl.Transform(np.eye(3),np.array([875.,1150.,3925.]))); W={}
    MATE=[{'boom','stick'},{'stick','hitch'},{'boom','lift_rod_L'},{'boom','lift_rod_R'}]
    for i in range(60):
        q=rq() if i>8 else rq(((i%3)/2,(i//3)/2,.5)); o={}
        for n in M: p,a=frame(n,q); c,s=math.cos(a),math.sin(a); o[n]=fcl.CollisionObject(M[n],fcl.Transform(np.array([[c,0,-s],[0,1,0],[s,0,c]]),np.array([(AX+p[0])*1e3,0,p[1]*1e3])))
        o['cab']=cab
        for a,b in itertools.combinations(o,2):
            if LINK.get(a) and LINK.get(a)==LINK.get(b): continue
            d=fcl.distance(o[a],o[b],fcl.DistanceRequest(),fcl.DistanceResult()) if not fcl.collide(o[a],o[b],fcl.CollisionRequest(),fcl.CollisionResult()) else 0.
            r=W.setdefault(f'{a}/{b}',[9e9,None])
            if d<r[0]: W[f'{a}/{b}']=[round(d,1),[round(math.degrees(x)) for x in q]]
    O['gaps']=dict(sorted(W.items(),key=lambda t:t[1][0])[:40]); O['cab']={k:v for k,v in sorted(W.items(),key=lambda t:t[1][0]) if 'cab' in k and v[0]<900}
    for k in ('gaps','cab'): print(k); [print('  ',a,b) for a,b in O[k].items()]
    json.dump(O,open(H/'rc_clash.json','w'),indent=1); print(round(time.time()-t0),'s')
