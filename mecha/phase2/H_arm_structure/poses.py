"""Working poses of the new arm: package C's own list (cut points, 24-point grid, cutting path, walking pose), found with C's own pose search and clearance test, fed with the new joints. Reads package C, edits nothing. Writes poses.json, limits.json. Run: python poses.py"""
import sys,json,math,numpy as np; import design as D
sys.path.insert(0,str(D.HERE.parent/'C_mining_tool')); import arm as A
A.L1,A.L2=D.L1,D.L2; A.ik=lambda r,z,b=None: D.ik(r,z,D.rad(A.beta(z) if b is None else b))
def pts(q): g=D.geo(q); return dict(S=g['S'],E=g['E'],W=g['W'],D=g['D'],CT=g['CT'])
A.pts=pts; A.arms=lambda q:1
P={k:A.pose(*v)[0] for k,v in A.CP.items()}
P.update({f'r{r} z{z}':A.pose(r,z)[0] for r,z in [(round(max(r,4.62) if z>5.5 else r,2),z) for r in (4.4,4.75,5.05,5.32) for z in (.425,1.,2.,3.,4.5,6.)]})
P.update({f'work r{r} z{z}':A.pose(max(r,4.62),z)[0] for r in (4.6,4.8,4.95) for z in (.425,1.,1.5,2.,2.5,3.,3.5,4.,4.5,5.,5.5,6.)})
g=lambda q:A.clearance(q,0,A.legs(.6)); best=None
def inside(q,E): a=[q[0],q[1]-q[0],q[2]-q[1]]; return all(E[i][0]-1e-9<=a[i]<=E[i][1]+1e-9 for i in range(3))
R=np.array([[q[0],q[1]-q[0],q[2]-q[1]] for q in P.values()]); lim=[(R[:,i].min(),R[:,i].max()) for i in range(3)]
for r in np.arange(2.8,3.6,.1):
    for z in np.arange(2.6,3.6,.1):
        for b in range(-90,-40,5):
            q=D.ik(r,z,D.rad(b))
            if q and inside(q,lim):
                c=g(q)
                if min(c['frame'],c['legs'])>=.24 and (best is None or r+.25*z<best[0]): best=(r+.25*z,q,r,z,b)
P['walking']=best[1]; print('walking pose: drum x %.2f z %.2f, tool %d deg'%(1+best[2],best[3],best[4]))
for k,q in P.items():
    if k in A.CP: r,z,_=A.CP[k]; assert np.hypot(*(D.geo(q)['D']-[r,z]))<1e-6
json.dump({k:[float(x) for x in q] for k,q in P.items()},open(D.HERE/'poses.json','w'),indent=0)
ex=D.rad(.4); L=[(a-ex,b+ex) for a,b in lim]; out=dict(joint_deg={n:[round(D.deg(x),2) for x in v] for n,v in zip(('boom','stick_to_boom','tool_to_stick'),L)})
for i,k in enumerate(('lift','stick','tilt')):
    v=[]
    for a in np.linspace(*L[i],41): q=[.8,.8,.8]; q=(a,a,a) if i==0 else (.8,.8+a,.8+a) if i==1 else (.8,.4,.4+a); v.append(D.length(D.geo(q),k))
    b=D.CYL[k]['bore']; out[k]=dict(pin_min=round(min(v),3),pin_max=round(max(v),3),stroke=round(max(v)-min(v),3),closed_needs=round(max(v)-min(v)+.42+.0006*b,3)); print(k,out[k])
print(out['joint_deg']); json.dump(out,open(D.HERE/'limits.json','w'),indent=1)
