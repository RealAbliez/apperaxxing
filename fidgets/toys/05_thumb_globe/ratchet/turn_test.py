import numpy as np, trimesh, manifold3d as md
from scipy.spatial import cKDTree
S='/tmp/claude-0/s/209172964151/scratchpad/rat/'
def L(n): m=trimesh.load(S+n+'.stl'); m.merge_vertices(); return m
P,C=L('pod_new'),L('collar'); M=lambda m: md.Manifold(md.Mesh(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'u4'))); p,c=M(P),M(C)
def hit(a,z=0):
    o=p^c.rotate((0,0,a)).translate((0,0,z)); v=o.volume()
    if v<.01: return 0,0
    q=o.to_mesh().vert_properties[:,:3]; th=(np.degrees(np.arctan2(q[:,1],q[:,0]))-a)%120; return round(v,2),round(((abs(th-60)<7)&(q[:,2]<-2.9)).mean(),2)
print('drop in at 40:',[(z,hit(40,z)[0]) for z in(12,6,3,1,.5,.05)])
print('turn (overlap, share at bumps):',{a:hit(a,.02) for a in(38,35,30,25,20,15,10,9,8,5,0,-3)})
print('lift at 30/20/10:',{a:[(z,hit(a,z)[0]) for z in(.3,.6,1,1.5,2.5)] for a in(30,20,10)})
W=np.inf
for a in np.arange(0,360,5):
    for z in(-6.4,-5.5,-4.6,-3,-1,.5):
        r=np.radians(a); d=np.array([[np.cos(r),np.sin(r),0]]); h=P.ray.intersects_location(np.array([[0,0,z]]),d)[0]; q=np.sort(np.hypot(h[:,0],h[:,1])); q=q[q>17]
        if len(q)>1 and q[-1]-q[-2]<W: W=q[-1]-q[-2]; w=(a,z,q.round(2))
print('thinnest outer wall',round(W,2),w)
def sm(m,n): q,i=trimesh.sample.sample_surface(m,n,seed=2); return q,m.face_normals[i]
Pp,Pn=sm(P,220000); r=np.hypot(Pp[:,0],Pp[:,1]); k=(r>17.6)&(r<24.6)&(Pp[:,2]>-6.6); Pp,Pn=Pp[k],Pn[k]; T=cKDTree(Pp)
Cp,_=sm(C,70000); r=np.hypot(Cp[:,0],Cp[:,1]); th=np.degrees(np.arctan2(Cp[:,1],Cp[:,0]))%120; b=(abs(th-60)<7)&(r>20.51)&(Cp[:,2]<-2.9); Q,Qb=Cp[(r>17.6)&(Cp[:,2]<4)&~b],Cp[b]
def gap(q,a,z):
    t=np.radians(a); R=np.array([[np.cos(t),np.sin(t),0],[-np.sin(t),np.cos(t),0],[0,0,1]]); q=q@R+[0,0,z]; d,i=T.query(q,distance_upper_bound=1.2,workers=4); ok=np.isfinite(d); s=np.einsum('ij,ij->i',q[ok]-Pp[i[ok]],Pn[i[ok]]); return np.quantile(s[np.abs(s)>.6*d[ok]],.0005)
A=[40,35,30,25,20,15,10,5,0]; G=[max(gap(Q,a,z) for z in np.arange(-.2,2.01,.1)) for a in A]; print('room left at each angle',dict(zip(A,np.round(G,2)))); D=[gap(Qb,a,0) for a in(35,25,15)]; print('bump digs in',np.round(D,2))
dig=-min(D)
for g in(-.1,-.05,0,.05,.1,.15,.2,.25):
    e=np.interp(2*g,G[::-1],A[::-1]) if 2*g>min(G) else 0; e=e if 2*g<=G[0] else None
    d=dig+2*g; t=1.0+2*g; l=14.0; F=3*3000*2.7*t**3/12*d/l**3; al=np.arccos(1-d/2.5); w=(.4+np.tan(al))/(1-.4*np.tan(al))
    print(f'faces {g:+.2f}:', 'WILL NOT DROP IN' if e is None else f'turns to {e:.0f} deg, clicks passed {sum(1 for x in(30,20,10,0) if x>=e-1)}', f'bump {d:.2f} mm, strain {300*t*d/(2*l*l):.2f}%, {3*F*w*21:.0f} N mm per click')
