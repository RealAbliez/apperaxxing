"""Puts the real loads of every pose on the unit-load results of fem.py: plate stresses, hot-spot stresses at welds. N, mm, MPa inside; loads kN, m."""
import sys,json,math,numpy as np
from design import *; import statics as ST; from statics import solve,dead_loads,MASS,GROW; import fe; from fe import vm
rot=lambda v,a:np.array([v[0]*math.cos(a)+v[-1]*math.sin(a),-v[0]*math.sin(a)+v[-1]*math.cos(a)])      # (r,z) -> (s,n)
ZB_={('boom','E'):BY/1e3,('boom','S'):BY/1e3,('stick','E'):(150+K['el_y'])/2e3,('stick','W'):(120+K['wr_y'])/2e3,('hitch','W'):Hh['wr_act']/1e3}      # where the pin force of one side acts, m
XF=.300-Hh['flange'][1]/2000
def partload(part,q,loads,own=np.zeros(3),g=None,o=None,share=dict(S=1.,W=1.,E=0.)):
    """{unit step: factor} for the left half (z > 0) with the side force of each joint on the left boss (share 1) or on both alike (share 0). loads: external loads for statics.solve; own: force (r,y,z) spread over the part itself (also contained in loads)"""
    g=g or geo(q); o=o or solve(q,loads,g); a=dict(boom=q[0],stick=q[1],hitch=q[2])[part]; L={}
    def put(k,f2,d2=None,y=0.):
        s=rot(f2,a); 
        for i,c in enumerate('xy'): L[f'sym {k} {c}']=L.get(f'sym {k} {c}',0)+s[i]/200     # half of the joint force on this half; unit step 100 kN
        if d2 is not None:
            d=rot(d2,a)*ST.BW[k]/ZB_[part,k]; 
            for i,c in enumerate('xy'): L[f'anti {k} {c}']=L.get(f'anti {k} {c}',0)+d[i]/100
            sh=share[k]; L[f'anti {k} z']=y/200; L[f'sym {k} z']=y/200*sh
    ext=lambda b,pt:sum((np.asarray(f) for bb,x,f in loads if bb==b and np.hypot(*(np.asarray(x)-pt))<1e-6),np.zeros(3))      # cylinder half weights act at the pins
    J=lambda k,sg:(sg*o[k]['R'][[0,2]],sg*o[k]['dP'],sg*o[k]['R'][1])
    if part=='boom':
        put('E',*J('E',-1)); put('S',*J('S',1)); put('ST',-o['stick']*o['stick_e']+ext('boom',g['stick'][0])[[0,2]]); put('LF',o['lift']*o['lift_e']+ext('boom',g['lift'][1])[[0,2]])
    elif part=='stick':
        put('E',*J('E',1)); put('W',*J('W',-1)); put('TL',o['stick']*o['stick_e']+ext('stick',g['stick'][1])[[0,2]]); put('TB',-o['tilt']*o['tilt_e']+ext('stick',g['tilt'][0])[[0,2]])
    else:
        put('W',*J('W',1)); put('TR',o['tilt']*o['tilt_e']+ext('tool',g['tilt'][1])[[0,2]]); PF=loc(g['W'],q[2],(XF,EO)); F=np.zeros(3,complex); mz=0; ds=dn=0.; mx=my=0
        hit=loc(g['W'],q[2],MASS['hitch']['cg'])
        for b,x,f in loads:
            if b!='tool' or np.hypot(*(x-hit))<1e-6 or np.hypot(*(x-g['tilt'][1]))<1e-6: continue
            d=rot(np.asarray(x)-PF,a); fl=rot(np.asarray(f),a); F=F+np.array([fl[0],f[1],fl[1]]); mz+=d[0]*fl[1]-d[1]*fl[0]; mx+=d[1]*f[1]; my+=-d[0]*f[1]
        re=lambda v:v if np.iscomplexobj(np.asarray(o['tilt'])) else np.real(v)
        L['sym FL x'],L['sym FL y'],L['anti FL z']=re(F[0])/200,re(F[2])/200,re(F[1])/200; L['sym FL mz']=re(mz)/200; L['anti FL my'],L['anti FL mx']=re(my)/100,re(mx)/100
    return L,own
class Res:
    def __init__(s,name):
        z=np.load(fe.SCR/f'{name}.npz'); s.names=[str(x) for x in z['names']]; s.S=z['S']; s.U=z['U']; s.X=z['X']; s.cen=z['cen']; s.pl=z['pl']; s.pn=np.array([str(x) for x in z['pn']]); s.t=z['t']; s.E=[c[c>=0] for c in z['E']]; s.mass=float(z['mass']); s.part=''.join(c for c in name.split('_')[0] if c.isalpha()); s.name=name; s.el=s.pn[s.pl]; s.geom()
    def vec(s,L,own,a):
        v=np.zeros(len(s.names),complex if any(np.iscomplexobj(np.asarray(x)) for x in L.values()) or np.iscomplexobj(own) else float); ix={n:i for i,n in enumerate(s.names)}
        for k,x in L.items(): v[ix[k]]=x
        w=s.mass*9.81e-3; f=rot(np.asarray(own),a); v[ix['sym g x']],v[ix['sym g y']],v[ix['anti g z']]=f[0]/w,f[1]/w,own[1]/w; return v
    def geom(s):
        s.nrm=[];s.ax=[]; ed={}
        for i,c in enumerate(s.E):
            q=s.X[c[:len(c)//2]]; n=np.cross(q[1]-q[0],q[2]-q[0]) if len(q)==3 else np.cross(q[2]-q[0],q[3]-q[1]); n/=np.linalg.norm(n); x=np.array([1.,0,0]); x=x-(x@n)*n
            if np.linalg.norm(x)<.0017: x=np.array([0,0,1.])-n[2]*n
            x/=np.linalg.norm(x); s.nrm.append(n); s.ax.append((x,np.cross(n,x))); m=len(q)
            for j in range(m): ed.setdefault(tuple(sorted((c[j],c[(j+1)%m]))),[]).append(i)
        s.nrm=np.array(s.nrm); s.junc=[]
        smooth={'foot plate':'foot plate'}
        for e,l in ed.items():
            if len(l)>2 or (len(l)==2 and (s.el[l[0]]!=s.el[l[1]] or abs(s.nrm[l[0]]@s.nrm[l[1]])<(.3 if 'cyl' in s.el[l[0]] or s.el[l[0]] in ('lift tube','lift collar','elbow tube','wrist tube','wrist collar') else .97))): s.junc.append((e,l))
        from scipy.spatial import cKDTree
        mp=np.array([(s.X[e[0]]+s.X[e[1]])/2 for e,_ in s.junc]); s.jp=mp; T=cKDTree(mp); tj=np.array([0. if len(l)==2 and abs(s.nrm[l[0]]@s.nrm[l[1]])>.97 else max(s.t[s.pl[i]] for i in l) for _,l in s.junc]); d,_=T.query(s.cen); s.dj=d; dd,ii=T.query(s.cen,k=min(12,len(mp))); s.clear=(dd>.5*tj[ii]+12).all(1)       # outside half the thicker plate + 12 mm of every T or corner joint, 12 mm of joints within a plane
class Sweep:
    """load matrix of every pose: 3 columns for the tool force, one for the dead load; for both ends of the side-force sharing"""
    def __init__(s,R,poses=None,shares=(dict(S=1.,W=1.,E=0.),dict(S=0.,W=0.,E=0.),dict(S=-1.,W=-1.,E=0.))):
        s.R=R; s.M=[]; s.key=[]; a_={'boom':0,'stick':1,'hitch':2}[R.part]; nm=dict(boom='boom',stick='stick',hitch='tool')[R.part]
        for k,q in (poses or POSES).items():
            g=geo(q); dl=dead_loads(q,g); own=sum((f for b,x,f in dl if (b==nm and any(np.hypot(*(x-loc(*dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),hitch=(g['W'],q[2]))[R.part],MASS[c]['cg'])))<1e-6 for c in dict(boom=('boom','hoses'),stick=('stick','guards'),hitch=('hitch',))[R.part]))),np.zeros(3))
            for sh in shares:
                cols=[R.vec(*partload(R.part,q,[('tool',g['D'],e)],g=g,share=sh),q[a_]) for e in np.eye(3)]; cols.append(R.vec(*partload(R.part,q,dl,own,g=g,share=sh),q[a_])); s.M.append(np.stack(cols,1)); s.key.append(k)
        s.M=np.array(s.M)
def envelope(R,F,dirs,sw,layer,chunk=48):
    """largest von Mises per element (mean of its four points) at mid-plane (layer 1) or worst face (0,2); returns value and case index"""
    ns=len(R.names); best=np.zeros(len(R.E)); who=np.zeros((len(R.E),2),int); fl=[layer] if layer==1 else [0,2]
    A=[R.S[:,:,:,l].mean(2).reshape(ns,-1).astype(np.float32) for l in fl]; D_=np.c_[F*dirs,np.ones(len(dirs))]
    for i,M in enumerate(sw.M):
        V=(M@D_.T).T.astype(np.float32)
        for a in A:
            v=vm((V@a).reshape(len(dirs),-1,6)); j=v.argmax(0); x=v[j,np.arange(v.shape[1])]; m=x>best; best[m]=x[m]; who[m,0]=i; who[m,1]=j[m]
    return best,who
def table(R,best,who,sw,dirs,clear=True):
    o={}
    for p in dict.fromkeys(R.el):
        e=np.nonzero((R.el==p)&(R.clear if clear else True))[0]
        if len(e)==0: e=np.nonzero(R.el==p)[0]
        i=e[np.argmax(best[e])]; o[p]=(round(float(best[i])),sw.key[who[i,0]],np.round(R.cen[i]).astype(int).tolist(),np.round(dirs[who[i,1]],2).tolist())
    return o
def fy(t): return 690 if t<=50 else 650 if t<=100 else 630      # S690QL by thickness, standard not read: TO VERIFY
if __name__=='__main__':
    d=ST.dirs(6,12); PR=json.load(open(HERE/'fe_results.json')) if (HERE/'fe_results.json').exists() else {}
    for n in sys.argv[1:]:
        R=Res(n); sw=Sweep(R); print('==',n,len(R.E),'elements; largest unit factor:',np.abs(sw.M).max().round(2)); T={}
        for c,F in (('M1',M1),('M2',M2),('ACC',ACC)): b,w=envelope(R,F,d,sw,1); T[c]=table(R,b,w,sw,d)
        b,w=envelope(R,M2,d,sw,2); T['M2 face']=table(R,b,w,sw,d); PR[n]={}
        for p in T['M2']:
            al=fy(R.t[R.pl[np.nonzero(R.el==p)[0][0]]])/1.21; r=dict(M1=T['M1'][p][0],M2=T['M2'][p][0],ACC=T['ACC'][p][0],ACC_limit=round(al),M2_face=T['M2 face'][p][0],pose=T['M2'][p][1],at=T['M2'][p][2],direction=T['M2'][p][3]); PR[n][p]=r
            print(f"  {p:20s} M1 {r['M1']:4d}  M2 {r['M2']:4d}/180  ACC {r['ACC']:4d}/{r['ACC_limit']}  face at M2 {r['M2_face']:4d}  {r['pose']:16s} at {r['at']} dir {r['direction']}")
    json.dump(PR,open(HERE/'fe_results.json','w'),indent=0)
