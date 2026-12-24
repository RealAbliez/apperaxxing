"""Space swept by the arm (steel, cylinders, hoses, cutter; no growth allowance added) for slew -40 to +40 deg, for the packages that must keep clear of it.
swept_profile.csv: arm plane, 50 mm cells of r (from the waist axis, x = 1.0 + r) and z: smallest and largest y touched. swept_slew40.stl: outside surface in machine axes (mm), 50 mm cells, rounded outwards. swept.json: key numbers.
Poses: all of package C's cutting points, 24-point grid and cutting path, the walking pose, and straight joint moves between neighbouring path points and to the walking pose. Run: python swept.py"""
import json,math,struct,numpy as np
import clash as CL, render; from layout import *
H_=50.; lo=np.array([-1500.,-6500.,-500.]); hi=np.array([8000.,6500.,9000.]); N=((hi-lo)/H_).astype(int)       # box in axes from the waist axis
def samples(v,t,h=25.):
    """points on a triangle mesh, not farther apart than h"""
    o=[]; T=v[t]; L=np.max([np.linalg.norm(T[:,i]-T[:,(i+1)%3],axis=1) for i in range(3)],0); n=np.ceil(L/h).astype(int)
    for k in np.unique(n):
        q=T[n==k]; ij=[(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]; o.append(np.concatenate([q[:,0]+a*(q[:,1]-q[:,0])+b*(q[:,2]-q[:,0]) for a,b in ij]))
    p=np.concatenate(o); return p[np.unique(np.round(p/h*1.5).astype(int),axis=0,return_index=True)[1]]
def main():
    Lc=local(); PT={n:samples(*render.mesh(Lc[n].val(),1.,.2)) for n in FRAME}
    for k in ('lift','stick','tilt'):
        for a,w in zip('br',cylinder(k)): PT[k,a]=samples(*render.mesh(w.val(),1.,.2))
    wk=[k for k in POSES if k.startswith('work')]; Q=[np.array(q) for q in POSES.values()]; seq=[np.array(POSES[k]) for k in wk]
    for a,b in zip(seq,seq[1:]): Q+=[a+(b-a)*s for s in (.25,.5,.75)]
    for k in ('reach','r4.4 z3.0'): a,b=np.array(POSES[k]),np.array(POSES['walking']); Q+=[a+(b-a)*s for s in np.linspace(0,1,9)]
    P3=np.zeros(N,bool); top=[]
    for q in Q:
        q=tuple(q); g=geo(q); fr=dict(boom=(g['S'],q[0]),stick=(g['E'],q[1]),tool=(g['W'],q[2])); X=[]
        def put(p,org,ang,y=0.): R,t=CL.Tf(org,ang,y); X.append(p@R.T+t)
        for n,f in FRAME.items(): put(PT[n],*fr[f])
        for k in ('lift','stick','tilt'):
            b,a=g[k]; an=math.atan2(*(a-b)[::-1])
            for y in ((440.,-440.) if k=='lift' else (0.,)): put(PT[k,'b'],b,an,y); put(PT[k,'r'],a,an,y)
        try:
            for n,(P,r) in hose_lines(q).items(): v,t=CL.capsule(P-np.array([AX*1e3,0,0]),r); X.append(samples(v,t))
        except Exception: pass
        i=np.floor((np.concatenate(X)-lo)/H_).astype(int); P3[tuple(i.T)]=True
    r,y,z=np.nonzero(P3); rows=[]
    for a,c in sorted(set(zip(r.tolist(),z.tolist()))): j=np.nonzero(P3[a,:,c])[0]; rows.append((lo[0]+a*H_,lo[2]+c*H_,lo[1]+j[0]*H_,lo[1]+(j[-1]+1)*H_))
    with open(HERE/'swept_profile.csv','w') as f: f.write('# arm plane at zero slew, mm; r from the waist axis (x = 1000 + r), cell 50 x 50; cell lower corner r, z; y range touched (left +)\nr_mm,z_mm,y_min_mm,y_max_mm\n'); [f.write('%d,%d,%d,%d\n'%w) for w in rows]
    pts=lo+(np.stack([r,y,z],1)+.5)*H_; V3=np.zeros(N,bool)
    for a in np.arange(-40,40.1,.5): c,s=math.cos(rad(a)),math.sin(rad(a)); x=np.stack([pts[:,0]*c-pts[:,1]*s,pts[:,0]*s+pts[:,1]*c,pts[:,2]],1); i=np.floor((x-lo)/H_).astype(int); ok=((i>=0)&(i<N)).all(1); V3[tuple(i[ok].T)]=True
    from scipy.ndimage import binary_closing; W=np.pad(binary_closing(V3,iterations=1)|V3,1); F=[]      # outer faces of the cells
    for ax in range(3):
        for sg in (1,-1):
            q=np.argwhere(W&~np.roll(W,-sg,ax)); o=lo+(q-1)*H_; e=np.eye(3)*H_; u_,v_=e[(ax+1)%3],e[(ax+2)%3]; o=o+(e[ax] if sg>0 else 0); a,b,c,d=o,o+u_,o+u_+v_,o+v_; n=np.eye(3)[ax]*sg
            for t in ((a,b,c),(a,c,d)): t=t if sg>0 else (t[0],t[2],t[1]); F.append((n,np.stack(t,1)))
    tot=sum(len(t) for _,t in F); rec=np.zeros(tot,dtype=[('n','<3f4'),('v','<9f4'),('a','<u2')]); k=0
    for n,t in F: rec['n'][k:k+len(t)]=n; rec['v'][k:k+len(t)]=(t+[AX*1e3,0,0]).reshape(-1,9); k+=len(t)
    with open(HERE/'swept_slew40.stl','wb') as f: f.write(b'arm swept volume, slew +/-40 deg, mm, machine axes'.ljust(80)); f.write(struct.pack('<I',tot)); f.write(rec.tobytes())
    rr=np.hypot(pts[:,0],pts[:,1]); O=dict(poses=len(Q),cell_mm=H_,largest_radius_from_waist_axis_mm=round(float(rr.max()+35)),top_mm=float(pts[:,2].max()+25),bottom_mm=float(pts[:,2].min()-25),largest_abs_y_at_40deg_mm=round(float(abs(pts[:,0]*math.sin(rad(40))+abs(pts[:,1])*math.cos(rad(40))).max()+25)),triangles=tot)
    # what a roll frame wants: lowest radius touched by height band, any slew within +/-40
    O['nearest_radius_by_height_mm']={f'{int(z0)}-{int(z0+500)}':round(float(rr[(pts[:,2]>=z0)&(pts[:,2]<z0+500)&(pts[:,0]>0)].min()-35)) for z0 in range(0,8000,500) if ((pts[:,2]>=z0)&(pts[:,2]<z0+500)&(pts[:,0]>0)).any()}
    json.dump(O,open(HERE/'swept.json','w'),indent=1); print(O)
if __name__=='__main__': main()
