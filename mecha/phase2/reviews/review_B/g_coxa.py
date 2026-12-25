"""Review B, recheck 1: package G's coxa, own shell model. X outboard, Y=t, Z up from the hip pin. Run: python g_coxa.py size local [free]"""
import sys,time; from g_fe import *; import g_loads as L; from g_tibia import report
C=G=json.load(open(H/'g_plates.json')); C=G['CO']; PN=G['PIN']; U=1e5; b=[1e3*G['BASE'][0],1e3*G['BASE'][2]]; kr=1e3*C['kr']; LKY=G['LKY']; Y1,Y2=1e3*C['cheek_t'],1e3*C['web_t']; SP=PN['hip']['sp']; AB,AN_=math.pi/4*.16**2,math.pi/4*(.16**2-.11**2); SH=AB/(AB+AN_)
def build(h,loc,spots,free=False):
    m=Sh(G['coxa'],h,[(c,r,loc) for c,r in spots]); zd,za,ay=1e3*C['zd'],1e3*C['yarm_z'],1e3*LKY; e=1e3*G['EH']; w=1e3*G['EYE']/4; zk=1e3*C['zking']
    R=[(m.ring((0,s*Y1,0),500*PN['hip']['D']),(0,s*Y1,0)) for s in(1,-1)]+[(m.ring((b[0],s*y,b[1]),500*PN['hipbase']['D']),(b[0],s*y,b[1])) for s in(1,-1) for y in(Y1,Y2)]+[(m.ring((kr,0,q),500*C['king_od']),(kr,0,q)) for q in(zd,za,-za,-zd)]+[(np.r_[m.ring((kr,s*ay,za),500*PN['yawarm']['D']),m.ring((kr,s*ay,-za),500*PN['yawarm']['D'])],(kr,s*ay,0)) for s in(1,-1)]
    B=[dict(st=[((0,q,0),k) for q,k in((Y1,0),(500*SP,None),(0,None),(-500*SP,None),(-Y1,1))],D=160,d=70)]+[dict(st=[((b[0],s*q,b[1]),k) for q,k in((Y1,i),(e-w,None),(e+w,None),(Y2,i+1))],D=110,d=75) for s,i in((1,2),(-1,4))]+[dict(st=[((kr,0,q),k) for q,k in((zk,None),(zd,6),(za,7),(-za,8),(-zd,9),(-zk,None))],D=1e3*C['king_od'],d=1e3*C['king_id'])]
    bc=[(300,'B',1,2),(305,'B',1,2),(6,'T',3,3),(6,'R',3,3)]; st=[[(1,'B',1,U)],[(1,'B',3,U)],[(3,'B',1,U)],[(3,'B',3,U)],[(0,'T',2,U)],[(1,'T',2,U)]]+[[(q,'B',d,U/4) for q in(101,102,201,202)] for d in(1,3)]+[[(k,'T',d,U)] for k in(10,11) for d in(1,2)]
    if free:      # sliding pins: eye forces by statics, eyes free to tilt
        a=(Y1+500*SP)/2/Y1; c=(Y2-e)/(Y2-Y1); st=[[(0,'T',d,a*U),(1,'T',d,(1-a)*U)] for d in(1,3)]+[[(0,'T',d,(1-a)*U),(1,'T',d,a*U)] for d in(1,3)]+[[(0,'T',2,U)],[(1,'T',2,U)]]+[[(2,'T',d,c*U/2),(3,'T',d,(1-c)*U/2),(4,'T',d,c*U/2),(5,'T',d,(1-c)*U/2)] for d in(1,3)]+[[(k,'T',d,U)] for k in(10,11) for d in(1,2)]; B=[B[3]]; bc=[(0,'B',1,2),(5,'B',1,2)]+bc[2:]
    m.run('gc',R,bc,st,B); return m
def yawf(p,psi):
    """axial forces of the two yaw cylinders at yaw psi: +push. Cylinder from the frame pin (0.35 m from the middle, 0.295 aside) to the arm pin; same pressure in both. Returns forces on the arms in leg axes, and axial forces with unit vectors in frame axes (y outboard, x along)"""
    T=(p['r']+.45)*p['Ft']; o=[]; c,s=math.cos(psi),math.sin(psi); lev=[];E=[]
    for sg in(1,-1):
        a=np.array([.35,sg*.295]); q=np.array([1.45,0])+.32*sg*np.array([-s,c]); e=(q-a)/np.linalg.norm(q-a); r=q-np.array([1.45,0]); lev.append(r[0]*e[1]-r[1]*e[0]); E.append(e)
    # torque of a push f along e about the yaw axis = lev*f. Bore side pushes, annulus pulls. Side +1 has negative lever
    push1=T>0; P=np.where(push1,-T/(lev[0]*AB-lev[1]*AN_),-T/(lev[1]*AB-lev[0]*AN_))*np.where(push1,1,1); P=np.abs(P); f1=np.where(push1,P*AB,-P*AN_); f2=np.where(push1,-P*AN_,P*AB)
    leg=lambda e:np.array([e[0]*c+e[1]*s,-e[0]*s+e[1]*c]); return f1,f2,leg(E[0]),leg(E[1]),E,P/1e5
def fac(p,psis=(0.,)):
    out=[]
    for psi in psis:
        fr=p['Fr']+p['Fh']*p['eh'][0]; fz=p['Fz']+p['Fh']*p['eh'][1]; cz=p['z']*p['Ft']/SP; cr=-p['r']*p['Ft']/SP; f1,f2,e1,e2,_,_=yawf(p,psi); t=p['Ft']; o=0*t
        out.append(np.stack([fr/2+cr,fz/2+cz,fr/2-cr,fz/2-cz,np.where(t>0,t,0),np.where(t<0,t,0),-p['Fh']*p['eh'][0],-p['Fh']*p['eh'][1],f1*e1[0],f1*e1[1],f2*e2[0],f2*e2[1]])/U)
    return np.concatenate(out,1)
def skip(m):
    x,y,z=m.px.T; n=m.name.astype(str); s=np.char.startswith; return (s(n,'cheek')&(np.hypot(x,z)<1e3*C['eye'][0]))|((s(n,'cheek')|s(n,'outer web'))&(np.hypot(x-b[0],z-b[1])<1e3*C['base'][0]))|((s(n,'top deck')|s(n,'bottom deck'))&(np.hypot(x-kr,y)<1e3*C['boss'][0]))|(s(n,'yaw arm')&(np.hypot(x-kr,abs(y)-1e3*LKY)<1e3*C['yarm_r']))
SPOTS=[((250,s*300,398),130,) for s in(1,-1)]+[((-250,s*160,263),110) for s in(1,-1)]+[((-200,s*130,-200),110) for s in(1,-1)]+[((-5,s*229,263),60) for s in(1,-1)]+[((-320,s*229,-263),60) for s in(1,-1)]+[((-335,s*283,z),70) for s in(1,-1) for z in(80,-80)]
def cases(): 
    a=np.radians((-35,0,35)); return {'W1':fac(L.grid(263e3,.47)),'W4':fac(L.W4()),'W4 yaw 15':fac(L.W4(),a*3/7),'W4 yaw 23':fac(L.W4(),a*23/35),'W4 yaw 35':fac(L.W4(),a),'W1 yaw 23':fac(L.grid(263e3,.47),a*23/35),'W1 yaw 35':fac(L.grid(263e3,.47),a),'W4 any direction':fac(L.W4(own_dir=False)),'W4D':fac(L.grid(485e3,.384,drop=.68))}
if __name__=='__main__':
    p=L.W4(); 
    for a in(0,20,35): print('yaw',a,'yaw cylinder pressure W1, W4, bar',[round(float(yawf(q,math.radians(a))[5].max())) for q in (L.grid(263e3,.47),p)])
    h,l=map(float,sys.argv[1:3]); t0=time.time(); fr='free' in sys.argv; m=build(h,l,SPOTS,fr); print(h,l,len(m.X),'nodes',round(m.mass()),'kg',round(time.time()-t0),'s',flush=True); report(m,None,skip,cases(),'coxa',f'{h:g}/{l:g}'+(' free' if fr else '')); print(round(time.time()-t0),'s'); m.save(f'gc_{h:g}_{l:g}'+('_free' if fr else ''))
