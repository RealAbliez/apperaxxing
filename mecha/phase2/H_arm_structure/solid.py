"""Solid models of boom, stick and hitch from the CAD bodies of layout.py: 10-node tetrahedra, own assembly, PARDISO, one thread. One half with symmetric and antisymmetric unit loads that carry the names used by combine.py, so statics, vibration model and rainflow of dyn.py use them directly.
Every surface point is judged, not chosen lines. N, mm, MPa. Axes of the results: along the link, normal, left. Run: python solid.py solve boom 40 tag "x,y,z,radius,size;..." | python solid.py life boom tag [variants] | python solid.py check"""
import os; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('MKL_NUM_THREADS','1')
import sys,json,math,time,copy,numpy as np,scipy.sparse as sp
from design import *; import combine as C
from scipy.spatial import cKDTree
from layout import at,E_,ST_,LF_,TL_,TB_,W_,TR_
SD=SCR/'solid'; SD.mkdir(exist_ok=True,parents=True); G9=9.81; PM=[0,2,1]
E0,NU=2.1e5,.3; DM=E0/(1+NU)/(1-2*NU)*np.array([[1-NU,NU,NU,0,0,0],[NU,1-NU,NU,0,0,0],[NU,NU,1-NU,0,0,0],[0,0,0,.5-NU,0,0],[0,0,0,0,.5-NU,0],[0,0,0,0,0,.5-NU]])
ED=((0,1),(1,2),(2,0),(0,3),(1,3),(2,3)); a_,b_=.5854101966,.1381966011; GP=np.full((4,4),b_)+np.eye(4)*(a_-b_)
def dN(L):
    d=np.zeros((10,4)); d[range(4),range(4)]=4*L-1
    for k,(i,j) in enumerate(ED): d[4+k,i]=4*L[j]; d[4+k,j]=4*L[i]
    return d@np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]])
def Bm(X,T,L):
    g=dN(L); J=np.einsum('eni,nj->eij',X[T],g); det=np.linalg.det(J); g=np.einsum('nj,eji->eni',g,np.linalg.inv(J)); B=np.zeros((len(T),6,30)); x,y,z=g[...,0],g[...,1],g[...,2]
    B[:,0,0::3]=x; B[:,1,1::3]=y; B[:,2,2::3]=z; B[:,3,0::3]=y; B[:,3,1::3]=x; B[:,4,1::3]=z; B[:,4,2::3]=y; B[:,5,0::3]=z; B[:,5,2::3]=x; return B,det/6
def body(part):
    import layout as LY,cadquery as cq; return getattr(LY,part)().intersect(cq.Workplane('XY').box(9000,2000,9000,centered=(True,False,True)))
def mesh(w,h,balls=(),name='x'):
    import cadquery as cq,gmsh; f=str(SD/f'{name}.brep'); w.val().exportBrep(f); gmsh.initialize(); O=gmsh.option.setNumber; O('General.Terminal',0); O('General.NumThreads',1); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize(); F=gmsh.model.mesh.field; fl=[]; nv=len(gmsh.model.getEntities(3))
    for x,y,z,r,s in balls: a=F.add('Ball'); [F.setNumber(a,k,float(v)) for k,v in (('XCenter',x),('YCenter',y),('ZCenter',z),('Radius',r),('Thickness',2.2*r),('VIn',s),('VOut',h))]; fl.append(a)
    if fl: a=F.add('Min'); F.setNumbers(a,'FieldsList',fl); F.setAsBackgroundMesh(a)
    for k,v in (('MeshSizeExtendFromBoundary',0),('MeshSizeFromPoints',0),('MeshSizeFromCurvature',0),('MeshSizeMax',h),('MeshSizeMin',2),('Algorithm3D',10)): O('Mesh.'+k,v)
    for a2,a3 in ((6,10),(5,10),(1,10),(6,1),(5,1),(1,1)):          # surface and volume mesher; the next pair only if one fails
        try: O('Mesh.Algorithm',a2); O('Mesh.Algorithm3D',a3); gmsh.model.mesh.clear(); gmsh.model.mesh.generate(3); break
        except Exception as e: print('mesher',a2,a3,'failed',str(e)[:60],flush=True)
    gmsh.model.mesh.setOrder(2); ids,x,_=gmsh.model.mesh.getNodes(); X=np.reshape(x,(-1,3)); mp=np.full(int(ids.max())+1,-1); mp[ids.astype(int)]=np.arange(len(ids))
    T=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(3)[2]]).reshape(-1,10)][:,[0,1,2,3,4,5,6,7,9,8]]; F_=mp[np.concatenate([np.array(c,int) for c in gmsh.model.mesh.getElements(2)[2]]).reshape(-1,6)]; gmsh.finalize(); us,inv=np.unique(T,return_inverse=True); k=np.full(len(X),-1); k[us]=np.arange(len(us)); X=X[us].copy(); T=inv.reshape(T.shape)
    for it in range(20):
        bad=np.unique(np.concatenate([np.nonzero(Bm(X,T,L)[1]<=1e-3)[0] for L in np.vstack([GP,np.eye(4)])]))
        if not len(bad): break
        for n,(i,j) in enumerate(ED): X[T[bad,4+n]]=(X[T[bad,i]]+X[T[bad,j]])/2
    return X,T,k[F_],dict(solids=nv,straightened=it)
def assemble(X,T):
    up=np.triu_indices(30); I=np.empty((len(T),465),np.int32); J=I.copy(); V=np.empty((len(T),465)); vol=np.zeros(len(T))
    for s in range(0,len(T),3000):
        t=T[s:s+3000]; K=0
        for L in GP: B,v=Bm(X,t,L); vol[s:s+3000]+=v/4; K=K+np.matmul(B.transpose(0,2,1)*(v/4)[:,None,None],DM@B)
        d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); i,j=d[:,up[0]],d[:,up[1]]; I[s:s+3000]=np.minimum(i,j); J[s:s+3000]=np.maximum(i,j); V[s:s+3000]=K[:,up[0],up[1]]
    n=3*len(X); A=sp.coo_matrix((V.ravel(),(I.ravel(),J.ravel())),shape=(n,n)).tocsr(); return A,vol
def lump(X,F): a=np.zeros(len(X)); q=X[F[:,:3]]; ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2; [np.add.at(a,F[:,n],ar/3) for n in (3,4,5)]; return a
CROWN=dict(turning=3000.,fixed=1000.)   # crown radius of the hardened sleeves, mm: turning, in the stick's elbow and wrist tubes and the shoulder boss; fixed, in every boss that only holds its pin (the lift stubs are an interference fit); the last number of each seat below is the half width of its contact band, mm
def seats(part):
    """bore: centre, radius, |y| range, |y| where the force acts, half width of the contact band of the crowned sleeve (0: full contact)"""
    b,k,h=B,K,Hh
    return dict(boom=dict(E=(E_,b['el_hole']/2,b['el_y'],BY,20.),S=((0,0),b['sh_hole']/2,b['sh_y'],BY,45.),ST=(ST_,b['st_hole']/2,b['st_y'],sum(b['st_y'])/2,20.),LF=(LF_,b['tube'][1]/2,b['lf_seat'],440.,0)),
        stick=dict(E=((0,0),k['el_tube'][1]/2,(150.,k['el_y']),(150+k['el_y'])/2,40.),W=(W_,k['wr_tube'][1]/2,(120.,k['wr_y']),(120+k['wr_y'])/2,42.),TL=(TL_,k['tail_hole']/2,k['tail_y'],sum(k['tail_y'])/2,20.),TB=(TB_,k['tb_hole']/2,k['tb_y'],sum(k['tb_y'])/2,20.)),
        hitch=dict(W=((0,0),h['wr_hole']/2,h['wr_y'],h['wr_act'],20.),TR=(TR_,h['ti_hole']/2,h['ti_y'],sum(h['ti_y'])/2,20.)))[part]
def loads(part,X,F,T,vol,shift={}):
    """nodal forces of the unit steps on the half, in CAD axes (x, left, normal)"""
    o={}; A=lump(X,F); U=X[:,PM]                       # U: along, normal, left
    def add(n,f): g=np.zeros((len(X),3)); g[:]=f[:,PM]; o[n]=g
    for key,(c,r,(y0,y1),ya,cr) in seats(part).items():
        ya=ya+shift.get(key,0); rr=np.hypot(U[:,0]-c[0],U[:,1]-c[1]); on=(abs(rr-r)<.7)&(U[:,2]>=y0-1)&(U[:,2]<=y1+1); fb=F[on[F].all(1)]; w=lump(X,fb); wf=w.copy()
        if cr: w=w*np.clip(1-((U[:,2]-ya)/cr)**2,0,None)
        n=(U[:,:2]-np.array(c))/r
        for i,ax in enumerate('xy'):
            p=w*n[:,i]; f=np.zeros((len(X),3)); f[:,:2]=p[:,None]*n; s0=f[:,i].sum(); yc=(f[:,i]*U[:,2]).sum()/s0; q=f*(U[:,2]-yc)[:,None]; m=(q[:,i]*U[:,2]).sum(); f=f*1e5/s0+q*1e5*(ya-yc)/m; f[:,1-i]-=w*f[:,1-i].sum()/w.sum()
            for kd in ('sym','anti'): add(f'{kd} {key} {ax}',f)
            pm=wf*n[:,i]; h_=np.zeros((len(X),3)); h_[:,:2]=pm[:,None]*n; ym=(h_[:,i]*U[:,2]).sum()/h_[:,i].sum(); q=h_*(U[:,2]-ym)[:,None]; q[:,:2]*=1e7/(q[:,i]*U[:,2]).sum(); q[:,1-i]-=wf*q[:,1-i].sum()/wf.sum()          # moment of 100 kN x 100 mm in the bore, over its whole width: moves the pin force along the bore
            for kd in ('sym','anti'): add(f'{kd} M{key} {ax}',q)
        if key in ('E','S','W'): P_=np.stack([np.ones(len(X)),(U[:,0]-c[0])/r,(U[:,1]-c[1])/r],1); f=np.zeros((len(X),3)); f[:,2]=wf*(P_@np.linalg.solve((P_*wf[:,None]).T@P_,[1e5,0,0])); [add(f'{kd} {key} z',f) for kd in ('sym','anti')]          # side force: over the bore face, resultant exactly on the bore axis
    if part=='hitch':
        on=abs(U[:,0]-U[:,0].max())<.1; fb=F[on[F].all(1)]; cc=U[fb[:,:3]].mean(1); fb=fb[np.hypot(cc[:,1]-EO*1e3,cc[:,2])>250]; w=lump(X,fb); w/=w.sum(); z=U[:,2]; q=U[:,1]-EO*1e3; q=q-(w*q).sum(); e=np.eye(3)
        add('sym FL x',w[:,None]*e[0]*1e5); add('sym FL y',w[:,None]*e[1]*1e5); add('anti FL z',w[:,None]*e[2]*1e5); f=np.zeros((len(X),3)); f[:,0]=-w*q/(w*q*q).sum()*1e8; add('sym FL mz',f)
        f=np.zeros((len(X),3)); f[:,0]=w*z/(w*z*z).sum()*1e8/2; add('anti FL my',f); I=(w*(z*z+q*q)).sum(); f=np.zeros((len(X),3)); f[:,1]=-w*z/I*1e8/2; f[:,2]=w*q/I*1e8/2; add('anti FL mx',f)
    m=np.zeros(len(X)); [np.add.at(m,T[:,n],vol*(-.05 if n<4 else .2)*7.85e-6*G9) for n in range(10)]
    for nm,i in (('sym g x',0),('sym g y',1),('anti g z',2)): f=np.zeros((len(X),3)); f[:,i]=m; add(nm,f)
    return o
def solve(part,h,tag,balls=(),shift={},w=None,keep=True):
    import pypardiso; t0=time.time(); X,T,F,inf=mesh(w if w is not None else body(part),h,balls,f'{part}_{tag}'); A,vol=assemble(X,T); L=loads(part,X,F,T,vol,shift); print(part,tag,len(T),'elements',len(X),'nodes',inf,'half mass',round(vol.sum()*7.85e-6,1),'kg',round(time.time()-t0),'s',flush=True)
    n=len(X); ext=np.unique(F); z0=np.nonzero(X[:,1]<1e-3)[0]; U_=X[:,PM]; a,b=ext[np.argmin(X[ext,0])],ext[np.argmax(X[ext,0])]; far=ext[np.argmax(U_[ext,1]-1e-3*U_[ext,2])]; full=A+sp.triu(A,1).T; NM=[]; SG=[]; FL=[]; mx=0
    P=np.vstack([np.eye(4)]+[[(np.eye(4)[i]+np.eye(4)[j])/2 for i,j in ED]])@np.linalg.inv(GP); cnt=np.zeros(n); [np.add.at(cnt,T[:,k],1) for k in range(10)]; idx=np.full(n,-1); idx[ext]=np.arange(len(ext)); te=T[(idx[T]>=0).any(1)]
    for kd in ('sym','anti'):
        nm=[k for k in L if k.startswith(kd)]; R=np.stack([L[k].ravel() for k in nm],1); fx=np.r_[z0*3+1,a*3,a*3+2,b*3+2] if kd=='sym' else np.r_[z0*3,z0*3+2,a*3+1,b*3+1,far*3+1]; fr=np.setdiff1d(np.arange(3*n),fx); Kf=A[fr][:,fr].tocsr(); Kf.sort_indices(); ps=pypardiso.PyPardisoSolver(mtype=2); ps.factorize(Kf); x=np.zeros((3*n,len(nm))); x[fr]=ps.solve(Kf,R[fr]); ps.free_memory(everything=True); mx=max(mx,abs((full@x-R)[fr]).max()); rc=(full@x-R)
        S=np.zeros((len(nm),len(ext),6),np.float32)
        for s in range(0,len(te),3000):
            t=te[s:s+3000]; d=(t[:,:,None]*3+np.arange(3)).reshape(len(t),30); u=x[d]; g=np.stack([np.matmul(DM@Bm(X,t,Lg)[0],u) for Lg in GP],0); q=np.einsum('ng,geic->neic',P,g)
            for k in range(10): i=idx[t[:,k]]; m=i>=0; np.add.at(S.transpose(1,2,0),i[m],q[k][m].astype(np.float32))
        S/=cnt[ext][None,:,None]; NM+=nm; SG.append(S); FL.append(R.T@x)
    # surface normals, tangent stresses
    Fe=idx[F]; q=X[F[:,:3]]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); N=np.zeros((len(ext),3)); [np.add.at(N,Fe[:,k],nn) for k in range(6)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    np.savez(SD/f'{part}_{tag}.npz',names=NM,S=np.concatenate(SG),X=X[ext],F=Fe,N=N,mass=2*vol.sum()*7.85e-6,h=h,flex_sym=FL[0],flex_anti=FL[1]); print('   residual',round(float(mx),2),'N of 100 000; surface nodes',len(ext),round(time.time()-t0),'s',flush=True); return X,T,F,x
class Sol(C.Res):
    def __init__(s,part,tag): z=np.load(SD/f'{part}_{tag}.npz'); s.part=part; s.name=f'{part}_{tag}'; s.names=[str(i) for i in z['names']]; s.S,s.X,s.F,s.N,s.mass=z['S'],z['X'],z['F'],z['N'],float(z['mass']); s.t=None; s.flex={k:z[f'flex_{k}'] for k in ('sym','anti')} if 'flex_sym' in z.files else None
LAND=35.      # butt weld of a thick plate to its web sits this far beyond the end of the 1:4 taper, in the thin plate
WELD=112.     # class of the butt welds, ground flush on both faces; INTERFACES P2-3.14 allows 100 at most: verify.py part w reads the lives again with that
def classes(R):
    """fatigue class of every surface node. 160: machined parent metal. 112: butt weld ground flush on both faces, and the whole box part between the thick plates (its corner welds run along the stress). 100: within 25 mm of every plate that meets another square (diaphragms, closing plate end, tubes, tip plates); the stress there is the full surface stress at the corner, no reading away from it.
    112 is lowered by (25/t)^0.2 above 25 mm (EN 1993-1-9 / IIW as commonly quoted, not read: TO VERIFY). Weld bands: 12 mm either side of the seam"""
    X=R.X[:,PM]; x,z,y=X[:,0],X[:,1],X[:,2]; c=np.full(len(X),160.); f=lambda t:WELD*min(1,(25/t)**.2); low=lambda m,v:np.minimum.at(c,np.nonzero(m)[0],v); b,k=B,K; seg=lambda p,q:np.abs((x-p[0])*(q[1]-p[1])-(z-p[1])*(q[0]-p[0]))/math.dist(p,q); near=lambda c_,r,w:abs(np.hypot(x-c_[0],z-c_[1])-r)<w
    if R.part=='hitch':
        for yy,m,t in ((Hh['side_y'][0]-Hh['ledge_low'],z<0,Hh['low_t_end']),(Hh['side_y'][0]-Hh['ledge'],z>400,Hh['top_t'])): low((abs(y-yy)<12)&(x<300-Hh['flange'][1]-1)&m,f(t))
        low((z>400)&(abs(x-212)<12)&(y<Hh['side_y'][0]-Hh['ledge']),f(Hh['top_t']))
    if R.part=='boom':
        hf,hw,hk=b['foot_t']/2,b['web_t']/2,b['fork_t']/2; box=(x>b['x_foot']+LAND-12)&(x<b['x_fork']-LAND+12); low(box,125.); e_=np.minimum(abs(z-np.interp(x,*np.array(b['top']).T)),abs(z-np.interp(x,*np.array(b['bot']).T))); low(box&(y>BY-hw-35)&(e_<50),f(b['flange_t'])); low((abs(x-b['x_foot']-LAND)<12)|(abs(x-b['x_fork']+LAND)<12),f(b['web_t']))
        low((abs(y-(BY-hf-b['led_foot']))<12)&(x<b['x_foot']),f(max(b['flange_t'],b['top_t']))); low((abs(y-(BY-hk-b['led_fork']))<12)&(x>b['x_fork'])&(z<-300)&(x<LF_[0]-120),f(b['flange_t']))
        for xd in b['dia']: c[(abs(x-xd)<b['dia_t']/2+.4*b['web_t'])&(y<BY-hw+1)&(abs(z)<9e9)]=1e6          # weld toe of a diaphragm: read by hot() instead
        p,q=b['close']; led=BY-hk-b['led_fork']; low((seg(p,q)<b['close_t']/2+17)&(x>p[0]-30)&(x<q[0]+30)&(z>q[1])&(abs(y-led)<12),f(b['close_t'])); low((x>b['x_fork'])&(x<2105)&(abs(z-np.interp(x,*np.array(b['top']).T))<45)&(abs(y-led)<12),f(b['top_t'])); low((np.hypot(x-p[0],z-p[1])<40)&(y<led),100.)
        low((np.hypot(x-LF_[0],z-LF_[1])<b['tube'][0]/2+15)&(x<LF_[0])&(z<LF_[1])&(y<BY-hk-b['led_fork']),100.)          # lower flange to lift tube
        low((abs(y-(BY-b['ledge']))<12)&(np.hypot(x-LF_[0],z-LF_[1])<b['tube'][0]/2+1),f((b['tube'][0]-b['tube'][1])/2))
    if R.part=='stick':
        hn,hw,hc=k['node_t']/2,k['web_t']/2,k['cheek_t']/2; box=(x>k['x_node']+LAND-12)&(x<k['x_cheek']-LAND+12); low(box,125.); e_=np.minimum(abs(z-np.interp(x,*np.array(k['top']).T)),abs(z-np.interp(x,*np.array(k['bot']).T))); low(box&(y>SY-hw-35)&(e_<50),f(k['flange_t'])); low((abs(x-k['x_node']-LAND)<12)|(abs(x-k['x_cheek']+LAND)<12),f(k['web_t'])); low((abs(y-(SY-hn-60))<12)&(x<k['x_node'])&(near((0,0),170,9e9)),f(k['flange_t']))
        for xd in k['dia']: c[(abs(x-xd)<8+.4*k['web_t'])&(y<SY-hw+1)]=1e6
        for yy in (SY-32,SY+28): low(near((0,0),k['el_tube'][0]/2+4,21)&(abs(y-yy)<17),100.)
        low((x>k['x_cheek'])&(abs(y-(SY-hc-k['tip_ledge']))<12),f(k['flange_t'])); low((x>1045)&(abs(y-(SY-hc-k['tip_ledge']))<12),f(k['tip_t']))
    return c
def moved(R,d):
    """the same model with the pin force of seat k moved by d[k] mm along the bore (outwards +)"""
    r=copy.copy(R); r.S=R.S.copy(); ya={k:v[3] for k,v in seats(R.part).items()}; ix={n:i for i,n in enumerate(R.names)}
    for k,v in d.items():
        for kd in ('sym','anti'):
            for c in 'xy':
                n=ix[f'{kd} {k} {c}']; r.S[n]+=v/100*R.S[ix[f'{kd} M{k} {c}']]
                if kd=='anti': r.S[n]*=ya[k]/(ya[k]+v)          # the couple between the two sides stays the same, its arm changes
    return r
PLAY=dict(new=.15,worn=.5,flat=10.)    # play in the diameter, mm: H8/f7 at 120 to 180 mm gives 0.04 to 0.15; the sleeve is changed at 0.5 mm play or when its crown is worn flat over 20 mm
def pinfit(R,F=None):
    """movement of the pin force along each bore, mm (outwards +), on crowned sleeves: crown radius x tilt of the pin in the boss. tight: tilt by pin bending alone, bosses rigid. loose: worn sleeve, plus tilt by the play and 1/3 of the half width of the worn flat (force on a triangle). F: largest pin forces at M1 (fatigue) or M2 (strength), statics.json"""
    st=seats(R.part); J=lambda d,b:2.1e5*math.pi/64*(d**4-b**4); f=lambda k,c='M1':max(v[0] for n,v in json.load(open(HERE/'statics.json'))[F or c].items() if n.split()[0]==k and 'side' not in n)*1e3; o=dict(tight={},loose={}); yt=dict(E=(150+K['el_y'])/2,W=(120+K['wr_y'])/2); yo=dict(E=BY,W=Hh['wr_act'])
    for k in st:
        if k=='LF': continue
        if k=='S': th=2e-3; sp=2*BY; sg=-1          # package A's pin: tilt assumed
        elif k in 'EW':
            EI=J(*((PIN['elbow'],PIN_BORE) if k=='E' else (PIN['wrist'],WR_BORE))); ys,a=yt[k],yo[k]-yt[k]; inner=R.part=='stick'; th=f(k)*a*(ys if inner else ys+a/2)/EI; sg=1 if inner else -1; sp=2*(ys if inner else yo[k])
        else:
            d,w=dict(ST=(PIN['stickbase'],EYE['stick']['w']),TL=(PIN['tail'],EYE['stick']['w']),TB=(PIN['tiltbase'],EYE['tilt']['w']),TR=(PIN['tiltrod'],EYE['tilt']['w']))[k]; bo=TI_BORE if k=='TR' else PIN_BORE; sp=2*st[k][3]; th=f(dict(ST='stick',TL='stick',TB='tilt',TR='tilt')[k])/2/J(d,bo)*(sp**2/8-w*w/24); sg=-1
        cr=CROWN['turning' if k=='S' or (k in 'EW' and R.part=='stick') else 'fixed']; o['tight'][k]=sg*cr*th; o['loose'][k]=sg*(cr*(th+PLAY['worn']/sp)+PLAY['flat']/3)
    return o
class Hot(C.Res):
    """weld toes of the diaphragms on webs and flanges by the structural hot-spot method: surface stress at 0.4 t and 1.0 t from the joint, 1.67 and -0.67; class 100. Values by a straight-line fit through the surface points around each place"""
    def __init__(s,R):
        d=B if R.part=='boom' else K; yw=(BY if R.part=='boom' else SY)-d['web_t']/2; ht=d.get('dia_t',16.)/2; tt=d['top_t']; tb=d['flange_t']; hf=tb/2; T=cKDTree(R.X); s.part,s.name,s.names,s.mass=R.part,R.name+' diaphragm toes',R.names,R.mass; s.X=[];s.N=[];s.S=[]; U=R.X[:,PM]
        for xd in d['dia']:
            zt=lambda x:at(d['top_fl'],x)+hf-tt; zb=lambda x:at(d['bot'],x)+hf
            for sg in (1,-1):
                P=[((xd+sg*ht,yw,z),(0,-1,0),d['web_t']) for z in np.linspace(zb(xd)+12,zt(xd)-12,24)]+[((xd+sg*ht,y,None),(0,0,-1),tt) for y in np.linspace(5,yw-12,12)]+[((xd+sg*ht,y,None),(0,0,1),tb) for y in np.linspace(5,yw-12,12)]
                for q,n,t in P:
                    n=np.array(n,float); v=0; bad=False; f=zt if n[2]<0 else zb
                    for a,w in ((.4,1.67),(1.,-.67)):
                        x=q[0]+sg*a*t; pt=np.array([x,q[1],q[2] if q[2] is not None else f(x)]); i=np.array(T.query_ball_point(pt,45.)); i=i[(R.N[i]@n>.9)&(sg*(R.X[i][:,0]-q[0])>=.3*t)] if len(i) else i
                        if len(i)<6: bad=True; break
                        r=np.linalg.norm(R.X[i]-pt,axis=1); i=i[np.argsort(r)[:14]]; dx=R.X[i]-pt; e2=np.cross(n,[1.,0,0]); A=np.stack([np.ones(len(i)),dx[:,0],dx@e2],1); v=v+w*np.tensordot(np.linalg.pinv(A)[0],R.S[:,i],(0,1))
                    if not bad: s.X.append((q[0],q[1],q[2] if q[2] is not None else f(q[0]))); s.N.append(n); s.S.append(v)
        s.X,s.N,s.S=np.array(s.X),np.array(s.N),np.stack(s.S,1)
ANG=[(math.cos(a),math.sin(a)) for a in np.arange(8)*math.pi/8]
def tangent(N): t=np.cross(N,np.where(abs(N[:,[1]])>.9,[[1.,0,0]],[[0,1.,0]])); t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; return t,np.cross(N,t)
def comps(S,N):
    """normal stress in eight directions of the surface: [units, nodes, 8]"""
    t,q=tangent(N); M=np.stack([np.stack([S[...,0],S[...,3],S[...,5]],-1),np.stack([S[...,3],S[...,1],S[...,4]],-1),np.stack([S[...,5],S[...,4],S[...,2]],-1)],-2); d=np.stack([c*t+s*q for c,s in ANG],1); return np.einsum('nai,unij,naj->una',d,M,d)
def life(R,var='nominal',cat=None,skip=None,top=12,ntop=400,hours=3000.,gam=1.35,share=None,verbose=True,sel=None,comp=None,sw=.5,hx=None,wsh=1.,full=False):
    """rainflow life at the worst surface points. A first pass uses the variance of every point (cheap) to rank them all; then the ntop worst get the full count. share: part of the side force on each side of the elbow (0 both alike)"""
    import dyn as Y; v=Y.VAR[var]; hx=hx or v.get('hx',Y.HX); Q=comps(R.S,R.N) if comp is None else comp; cl=np.full(len(R.X),float(cat)) if cat else classes(R); nu,nn,na=Q.shape; Qf=Q.reshape(nu,-1); rng=np.random.default_rng(3); fi=np.nonzero(Y.FQ<Y.FCUT)[0]; HL=[]; rank=np.zeros((8,Qf.shape[1]),np.float32)
    for k in Y.WORK:
        q=POSES[k]; d=Y.Dyn(q,**v); Fi=d.force(Y.FQ[fi]); um={s:Y.unitmap(R,q,d,dict(S=float(s),W=float(s)*wsh,E=(share or 0.)*s)) for s in (1,-1)}
        for j,(e,sh,_) in enumerate(Y.dirset(q[2])):
            U=um[int(sh['S'])]; H=np.zeros((len(Y.FQ),nu),complex); H[fi]=((U[:,:3]@e)[None]+(Fi@e)@U[:,3:].T)*Y.drive(rng,hx,sw)[fi,None]; Lt=np.fft.irfft(H*Y.NT_/2,Y.NT_,axis=0); HL.append((j,Lt.astype(np.float32),U[:,:3]@e)); Co=np.cov(Lt.T); w,V=np.linalg.eigh(Co); P=(V*np.sqrt(np.maximum(w,0))).T.astype(np.float32); s=np.einsum('ij,ij->j',P@Qf,P@Qf); rank[j]+=s**2.5
    rk=rank.max(0).reshape(nn,na); ang=rk.argmax(1); val=rk.max(1).astype(float); ok=np.ones(nn,bool) if skip is None else ~skip(R.X); val=np.where(ok,val*(160/cl)**5,0); pick=np.argsort(-val)[:ntop] if sel is None else sel; q=Qf[:,pick*na+ang[pick]]; D=np.zeros((8,len(pick))); rg=np.zeros(len(pick)); reps=hours*3600/Y.TT/len(Y.WORK); ca=cl[pick]
    for j,Lt,st in HL:
        H=np.ascontiguousarray((Lt@q).T.astype(float)); D[j]+=reps*Y.many(H,ca,gam,False); rg=np.maximum(rg,np.ptp(H,1)); s0=abs(st@q)
        for F,m in ((2**.5*M1,40*hours),(1.3*M2,5*hours)): D[j]+=m/len(Y.WORK)*Y.many(np.stack([0*s0,F*s0,0*s0],1),ca,gam,False)
    T=D.max(0); o=[]; seen=[]
    for i in np.argsort(-T):
        x=R.X[pick[i]]
        if any(np.linalg.norm(x-y)<60 for y in seen): continue
        seen.append(x); o.append(dict(at=np.round(x).astype(int).tolist(),life_h=round(hours/max(T[i],1e-9)),range_MPa=round(float(rg[i])),cls=round(float(ca[i])),reserve=round(float((1/max(T[i],1e-9))**.2),2),direction=int(D[:,i].argmax())))
        if len(o)>=top: break
    if verbose: print(R.name,var); [print('   ',r) for r in o]
    return (o,T,pick,val) if full else (o,T,pick)
if __name__=='__main__':
    if sys.argv[1]=='solve': solve(sys.argv[2],float(sys.argv[3]),sys.argv[4],[tuple(map(float,b.split(','))) for b in (sys.argv[5].split(';') if len(sys.argv)>5 and sys.argv[5] else [])])
    elif sys.argv[1]=='life':
        R=Sol(sys.argv[2],sys.argv[3]); Q=comps(R.S,R.N)
        for v in sys.argv[4:] or ['nominal']: life(R,v,comp=Q)
