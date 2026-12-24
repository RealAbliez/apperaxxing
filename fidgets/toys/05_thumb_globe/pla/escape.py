# Can the ball's centre travel out of the pod by any path at all? Flood fill of every position where the ball fits.
import numpy as np, trimesh, sys
from scipy.ndimage import label
S=sys.argv[1]; P=[]
for n,c in(('pod',600000),('crown',500000)):
    m=trimesh.load(f'{S}/{n}.stl'); np.random.seed(1); p=np.vstack([m.sample(c),m.vertices]); P.append(p[np.linalg.norm(p,axis=1)<18.6])
P=np.vstack(P); _,i=np.unique((P/.25).round().astype(int),axis=0,return_index=True); P=P[i].astype('f4'); print('surface points',len(P))
h=.25; x=np.arange(-5,5.01,h); z=np.arange(-1.5,13.01,h); G=np.stack(np.meshgrid(x,x,z,indexing='ij'),-1); g=G.reshape(-1,3).astype('f4'); q=(P**2).sum(1)
D=np.concatenate([np.sqrt(((c**2).sum(1)[:,None]+q-2*c@P.T).min(1)) for c in np.array_split(g,60)]).reshape(G.shape[:3])
o=len(x)//2; K=[int(round((v+1.5)/h)) for v in(0,.25,.5,.75,1)]
for loose in(0,.1,.2,.3,.4,.6,.8,.9,1.0,1.2,1.4):
    F=D>=16.5-loose-.05; L,_=label(F); k=next((L[o,o,a] for a in K if L[o,o,a]),0)
    if not k: print(loose,'start blocked',D[o,o,K]); continue
    w=G[L==k]; hi=w[:,2].max(); print(f'{loose:.1f} mm loose: lifts {hi:.2f} mm, slides {np.hypot(w[:,0],w[:,1]).max():.2f} mm ->','ESCAPES' if hi>12 else 'held in')
