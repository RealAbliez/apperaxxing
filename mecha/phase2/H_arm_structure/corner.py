"""Corner welds between web and flanges inside the box of boom and stick. The model has a sharp corner there, so the stress read on the corner itself depends on the mesh. This reads it by the rule of INTERFACES P2-3.14: surface stress at 0.4 t and 1.0 t from the corner, on the web and on the flange, 1.67 and -0.67, every 12 mm along the box, class 100.
Also gives the life of all other places with the band of 0.4 t beside the corner left out, and the raw reading on the corner. Writes corner.json. Run: python corner.py stick|boom tag damping"""
import sys,json; from design import *; import solid as S; from scipy.spatial import cKDTree; import copy
def at(poly,s): P=np.array(poly,float); return np.interp(s,P[:,0],P[:,1])
def corner(R):
    d=B if R.part=='boom' else K; yw=(BY if R.part=='boom' else SY)-d['web_t']/2; hf=d['flange_t']/2; tt,tb,tw=d['top_t'],d['flange_t'],d['web_t']; x0,x1=(B['x_foot'],B['x_fork']) if R.part=='boom' else (K['x_node'],K['x_cheek'])
    top=lambda x:at(d['top_fl'],x)+hf-tt; bot=lambda x:at(d['bot'],x)+hf; T=cKDTree(R.X); r=copy.copy(R); XX,NN,SS=[],[],[]
    for x in np.arange(x0+S.LAND+24,x1-S.LAND-24,12.):
        if any(abs(x-xd)<40 for xd in d['dia']): continue                       # diaphragm toes are read by solid.Hot
        for f,sg,tf in ((top,-1.,tt),(bot,1.,tb)):
            for n,t,pt in ((np.array([0,-1.,0]),tw,lambda a:np.array([x,yw,f(x)+sg*a])),(np.array([0,0,sg]),tf,lambda a:np.array([x,yw-a,f(x)]))):
                v=0
                for a,w in ((.4*t,1.67),(1.*t,-.67)):
                    p=pt(a); i=np.array(T.query_ball_point(p,45.),int); ds=abs(R.X[i][:,2]-f(R.X[i][:,0])) if n[1] else yw-R.X[i][:,1]; i=i[(R.N[i]@n>.9)&(ds>.25*t)] if len(i) else i
                    if len(i)<6: v=None; break
                    i=i[np.argsort(np.linalg.norm(R.X[i]-p,axis=1))[:14]]; dx=R.X[i]-p; e2=np.cross(n,[1.,0,0]); A=np.stack([np.ones(len(i)),dx[:,0],dx@e2],1); v=v+w*np.tensordot(np.linalg.pinv(A)[0],R.S[:,i],(0,1))
                if v is not None: XX.append((x,yw,f(x))); NN.append(n); SS.append(v)
    r.X,r.N,r.S,r.name=np.array(XX),np.array(NN),np.stack(SS,1),R.name+' box corner, extrapolated'
    X=R.X; box=(X[:,0]>x0+S.LAND)&(X[:,0]<x1-S.LAND)&(X[:,1]>yw-.4*max(tt,tb))&(X[:,1]<yw+1); near=np.minimum(abs(X[:,2]-top(X[:,0])),abs(X[:,2]-bot(X[:,0])))<.4*tw
    return r,box&near
if __name__=='__main__':
    p,tag,var=sys.argv[1:4]; R=S.Sol(p,tag); C_,band=corner(R); f=HERE/'corner.json'; J=json.load(open(f)) if f.exists() else {}; print(p,tag,len(C_.X),'corner points;',int(band.sum()),'nodes in the band')
    J[f'{p} {tag} {var} corner, extrapolated']=S.life(C_,var,cat=100.,top=4)[0]
    Q=S.comps(R.S,R.N); q=np.nonzero(band&(abs(R.N[:,1])<.95)&(abs(R.N[:,2])<.95))[0]; J[f'{p} {tag} {var} corner, raw']=S.life(R,var,comp=Q,sel=q,top=4)[0]
    for w in (112.,100.): S.WELD=w; print('weld class',w); J[f'{p} {tag} {var} elsewhere, weld class {w:.0f}']=S.life(R,var,comp=Q,skip=lambda X:band,top=8)[0]
    json.dump(J,open(f,'w'),indent=1)
