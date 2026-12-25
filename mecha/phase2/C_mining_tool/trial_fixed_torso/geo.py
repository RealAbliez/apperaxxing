"""Package C, trial only: fixed torso and cab, cutting arm on an upright post at x 1.45 (package I, second study). My own bodies and distance checks, not package I's. Everything outside this folder is read only.
Cutting arm: boxes and cylinders from package H's plate outlines (design.py), in the arm plane r (from the swing post), y, z. Rake arm: sample points of ../brace_park.py. Legs: capsules of all of package E's released poses at yaw -35 to +35 deg, plus the hip barrels as in package G.
Machine axes: x forward, y left, z up. Swing + = left. Fields of distance are worked out on a 0.10 m grid once and kept in the scratch folder; final figures are exact, not from the grid. Run: python geo.py (check of package I's clash, about 1 min)"""
import os,sys,json,math,pathlib,importlib.util,numpy as np
sys.dont_write_bytecode=True; HERE=pathlib.Path(__file__).resolve().parent; C=HERE.parent; P2=C.parent; sys.path[:0]=[str(C),str(P2/'common')]; SCR=pathlib.Path(os.environ.get('W','/tmp'))/'ft'; SCR.mkdir(exist_ok=True,parents=True)
import arm as A, brace_park as B
sp=importlib.util.spec_from_file_location('h_design',P2/'H_arm_structure/design.py'); H=importlib.util.module_from_spec(sp); sp.loader.exec_module(H); JL=json.load(open(P2/'H_arm_structure/limits.json')); rd,dg=math.radians,math.degrees
XP=1.45; SH=np.array([1.90-XP,3.00]); H.S=SH            # post axis; shoulder pin stays at x 1.90, z 3.00
def bodies(q):
    """oriented boxes (origin r,z; angle; s range; n range; half width in y; y centre) and capsules (a,b in r,z; y; radius) of the arm in its own plane"""
    a1,a2,a3=q; g=H.geo(q); bx=[(SH,a1,-.20,2.86,-.34,.35,.36,0.),(g['E'],a2,-.19,1.29,-.18,.27,.253,0.),(g['E'],a2,-.96,0.,-.19,.52,.245,0.),(g['W'],a3,-.60,.30,-.30,.52,.304,0.),(g['W'],a3,.30,H.LT,H.EO-.35,H.EO+.35,.35,0.)]
    bx+=[(np.array([0.,0.]),0.,-.20,.95,2.20,3.00,.45,0.),(np.array([0.,0.]),0.,.20,1.15,2.20,2.62,.56,0.)]       # post with cheeks; lift cylinder bases
    cp=[(*g['lift'],s*.44,.125) for s in (1,-1)]+[(*g['stick'],0.,.165),(*g['tilt'],0.,.15)]
    return bx,cp,g['D']
def dist(R,Y,Z,q):
    """distance of points (arm plane) to the arm at pose q; negative values are cut at 0"""
    bx,cp,D=bodies(q); d=np.full(R.shape,99.)
    for o,a,s0,s1,n0,n1,h,yc in bx:
        dr,dz=R-o[0],Z-o[1]; c,s=math.cos(a),math.sin(a); S=dr*c+dz*s; N=-dr*s+dz*c; e=np.maximum(np.maximum(s0-S,S-s1),0)**2+np.maximum(np.maximum(n0-N,N-n1),0)**2+np.maximum(np.abs(Y-yc)-h,0)**2; d=np.minimum(d,np.sqrt(e))
    for a,b,y,r in cp:
        u=b-a; t=np.clip(((R-a[0])*u[0]+(Z-a[1])*u[1])/(u@u),0,1); d=np.minimum(d,np.sqrt((R-a[0]-t*u[0])**2+(Z-a[1]-t*u[1])**2+(Y-y)**2)-r)
    rr=np.maximum(np.hypot(R-D[0],Z-D[1])-H.RD,0); return np.minimum(d,np.hypot(rr,np.maximum(np.abs(Y)-.40,0)))
def inside(q): v=(q[0],q[1]-q[0],q[2]-q[1]); return all(JL['joint_deg'][k][0]-.1<=dg(x)<=JL['joint_deg'][k][1]+.1 for k,x in zip(('boom','stick_to_boom','tool_to_stick'),v))
ALL={k:tuple(v) for k,v in H.POSES.items()}; HP={k:v for k,v in ALL.items() if k!='walking'}
def turn(p,psi):
    """machine axes -> arm plane of an arm swung by psi (rad)"""
    c,s=math.cos(psi),math.sin(psi); x=p[...,0]-XP; return x*c+p[...,1]*s,-x*s+p[...,1]*c,p[...,2]
def cutgap(p,r,psis,poses=None):
    """smallest exact gap of points p with radii r to the arm, for each swing (deg)"""
    o={}
    for s in psis:
        R,Y,Z=turn(p,rd(s)); b=(9,)
        for n,q in (poses or HP).items():
            g=dist(R,Y,Z,q)-r; k=int(g.argmin()); b=min(b,(round(float(g[k]),3),n))
        o[s]=b
    return o
# ------------------------------------------------ cutting path of the pattern: three strips, webs at drum centre x 5.8 and 6.2, sump at the crest, retract 0.05 m, raising free of the rock
STRIPS=[(x,y) for x in (5.8,6.2) for y in (0.,.72,-.72)]
def path():
    o={}
    for x,y in STRIPS:
        for z in (6.,5.,4.,3.,2.,1.,.425):
            r=math.hypot(x-XP,y); s=round(dg(math.atan2(y,x-XP)),1); b0=A.beta(z); c=[q for b in np.arange(-95,40,2.5) if (q:=H.ik(r,z,rd(b))) is not None and inside(q)]
            for q in sorted(c,key=lambda q:abs(dg(q[2])-b0))[:5]: o.setdefault(s,{})[f'x{x} y{y} z{z} {dg(q[2]):.0f}']=q        # the five nearest pitches: the path is free to use any of them
            if not c: o.setdefault(s,{}); print('no pose for',x,y,z)
    return o
# ------------------------------------------------ what stands still
def tubes():
    f=SCR/'tubes.json'
    if not f.exists():
        os.environ['MECHA_SCRATCH']=str(SCR); sys.path[:0]=[str(P2/'I_weight')]; import ft_roll as FR
        keep=FR.F.ZT; T={}
        cfg,sec=FR.setv('V5'); N,M=FR.F.model(); T['V5']=[(list(map(float,N[a])),list(map(float,N[b])),sec[g][0]/2e3*1.2,a+'-'+b) for a,b,g in M]
        FR.F.ZT=keep; FR.F.model=FR._dm; s=FR.F.LEV[107]; N,M=FR.F.model(s); T['D-48']=[(list(map(float,N[a])),list(map(float,N[b])),s[g][0]/2e3*1.2,a+'-'+b) for a,b,g in M]; f.write_text(json.dumps(T))
    return {k:[(np.array(a),np.array(b),r,n) for a,b,r,n in v] for k,v in json.load(open(f)).items()}
TB=tubes(); LEG35=B.legcaps(); STD=B.STD
for x,s in ((1.33,-1),(4.5,-1),(-1.83,-1),(4.5,1)):          # hip barrels 1.33 / -1.83: base pin 0.60 m from the hip pin, on the coxa, 0.12 m each side of the leg centre plane, barrel radius 0.115 m
    for yaw in (-35,-18,0,18,35):
        w=np.array([math.sin(rd(yaw)),s*math.cos(rd(yaw)),0]); t=np.array([w[1],-w[0],0]); hp=np.array([x,s*1.45,1.7])+.45*w; LEG35+= [(hp+.25*w+[0,0,.54]+k*.263*t,hp+1.0*w+[0,0,1.0]+k*.263*t,.115) for k in (1,-1)]; LEG35+=[(np.array([x,s*1.45,1.35]),np.array([x,s*1.45,2.02]),.40)]
BOX={'fixed torso, low box':((-.69,-1.05,2.13),(1.22,1.05,2.45)),'fixed torso, tower':((-.69,-.30,2.13),(1.22,.30,3.08)),'cab, moved':((-.65,.45,2.40),(1.10,1.85,4.30)),'hip frame':((-5.55,-1.05,1.27),(5.05,1.05,2.13)),'person on right walkway':((-.80,-1.72,2.13),(.05,-1.07,4.03)),'machinery':((-4.05,-1.,2.18),(-1.31,1.,4.0))}
def capgap(p,r,L): return min(float((A.dseg(p,c[0],c[1])-c[2]-r).min()) for c in L)
def still(p,r,legs=None,face=None,post=5):
    k=np.ones(len(p),bool); k[-post:]=False; o={'legs, all poses, yaw to 35 deg':capgap(p,r,legs or LEG35),'roll frame V5':capgap(p,r,TB['V5']),'roll frame D-48':capgap(p,r,TB['D-48'])}
    for n,b in BOX.items(): o[n]=float((B.dbox(p,*b)-r)[k if n=='hip frame' else slice(None)].min())
    o['ground']=float((p[:,2]-r).min())
    if face: o['rock face, uncut']=face-float((p[:,0]+r).max())
    return o
def rake(q1,q2,sw,tl=0.,pv=None,zp=None,l1=None,l2=None):
    k=(B.PV,B.ZP,B.L1,B.L2); B.PV=np.array(pv) if pv is not None else k[0]; B.ZP,B.L1,B.L2=zp or k[1],l1 or k[2],l2 or k[3]
    try: return B.pts(rd(q1),rd(q2),rd(sw),rd(tl))
    finally: B.PV,B.ZP,B.L1,B.L2=k
if __name__=='__main__':
    O={}; print('check of the bodies: arm at zero swing against package H\'s own walking and high poses, highest point', {n:round(max(float((H.geo(q)['E'])[1]),0),2) for n,q in list(ALL.items())[:3]})
    print('== smallest gap, m, cutting arm in all of H\'s poses to the rake arm in its present place (post 2.10, -1.15), by swing; first swing to the right under 0.10 m')
    SW=[0,-5,-8,-10,-12,-15,-20,-25,-30,-35,-40]
    for nm,a,b,sws in (('upright 70/-60',70,-60,(-20,-30,-40,-60,-80)),('walking park 36/-68',36,-68,(4,-20,-40,-60,-80))):
        for sw in sws:
            p,r=rake(a,b,sw); g=cutgap(p,r,SW); f=next((s for s in SW if g[s][0]<.10),None); O[f'{nm}, rake {sw}']=dict(first_under_0p10=f,gaps={s:g[s] for s in (-10,-15,-20,-40)}); print(f'  {nm}, rake arm swung {sw}: under 0.10 m from {f} deg;',{s:g[s][0] for s in (-10,-15,-20,-25,-40)},flush=True)
    p=np.array([[2.10,-1.15,z] for z in (2.46,2.7,3.0,3.3)]); g=cutgap(p,np.full(4,.21),SW); print('  rake post alone (0.42 m wide, z 2.46 to 3.3):',{s:g[s] for s in SW}); O['post alone']={s:g[s] for s in SW}
    json.dump(O,open(HERE/'check_of_I.json','w'),indent=1)
