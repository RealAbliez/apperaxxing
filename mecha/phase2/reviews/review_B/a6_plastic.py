"""Method check of package A revision 6: "mid-plate 650, surface 975, once" for the roll. A's stored torso stresses as data. Full plastic section of a plate: (mid / fy)^2 + bending / (1.5 fy) <= 1 (von Mises of each part).
Points inside crossing plates: with and without. Also: what the line force of the hidden points means for the weld."""
import numpy as np
W='/tmp/claude-0/s/358939643665/scratchpad/A_legs_structure/w/fe/'; vm=lambda a:np.sqrt(np.maximum(.5*((a[...,0]-a[...,1])**2+(a[...,1]-a[...,2])**2+(a[...,2]-a[...,0])**2)+3*(a[...,3:]**2).sum(-1),0))
z=np.load(W+'torso60f.npz'); S=z['S']; nm=[str(q) for q in z['names']]; pl=z['pl']; pn=z['pn'][pl]; tk=z['t'][pl]; cen=z['cen']; n=len(pl)
X={}; E={}; mode=None
for l in open(W+'torso60f_step.inp'):
    if l[0]=='*':
        if l.startswith('*STEP'): break
        mode='N' if l.startswith('*NODE,') else 'E' if l.startswith('*ELEMENT') else None; continue
    if mode=='N': v=l.split(','); X[int(v[0])]=np.array([float(q) for q in v[1:4]])
    elif mode=='E': v=[int(q) for q in l.split(',')]; E[v[0]-1]=v[1:]
el=[E[k][:len(E[k])//2] for k in range(n)]; C=[np.array([X[i] for i in e]) for e in el]; nr=np.array([np.cross(c[1]-c[0],c[2]-c[0]) for c in C]); nr/=np.linalg.norm(nr,axis=1)[:,None]; ed={}
for k,e in enumerate(el):
    for a,b in zip(e,np.roll(e,-1)): ed.setdefault((min(a,b),max(a,b)),[]).append(k)
L={}
for (a,b),ks in ed.items():
    for k in ks:
        o=[tk[m]/2 for m in ks if abs(nr[k]@nr[m])<.94]
        if o: L.setdefault(pl[k],[]).append((X[a],X[b],max(o)))
r=1/3**.5; g4=np.array([[(1-u)*(1-v),(1+u)*(1-v),(1+u)*(1+v),(1-u)*(1+v)] for u,v in ((-r,-r),(r,-r),(-r,r),(r,r))])/4; g3=np.array([[2/3,1/6,1/6],[1/6,2/3,1/6],[1/6,1/6,2/3],[1/6,1/6,2/3]]); ins=np.zeros((n,4),bool)
for p,v in L.items():
    A,B,o=np.array([q[0] for q in v]),np.array([q[1] for q in v]),np.array([q[2] for q in v]); d=B-A; dd=(d*d).sum(1); e=np.nonzero(pl==p)[0]; P=np.stack([(g4 if len(C[k])==4 else g3)@C[k] for k in e]).reshape(-1,3); out=np.zeros(len(P),bool)
    for i in range(0,len(P),500): q=P[i:i+500]; w=np.clip(((q[:,None]-A)*d).sum(2)/dd,0,1); out[i:i+500]=(np.linalg.norm(q[:,None]-A-w[:,:,None]*d,axis=2)<o-.01).any(1)
    ins[e]=out.reshape(-1,4)
fy=np.where(np.char.startswith(pn.astype(str),'cab beam'),860.,650.); ok=~np.isin(pn,('hook ring','hook foot'))
for k,s in enumerate(nm):
    if not s.startswith('roll on'): continue
    a=S[k].astype(float); mid=vm(a[:,:,1]); ben=vm((a[:,:,2]-a[:,:,0])/2); face=np.maximum(vm(a[:,:,0]),vm(a[:,:,2])); u=(mid/fy[:,None])**2+ben/(1.5*fy[:,None])
    for lab,mk in (('outside crossing plates',~ins),('all points',ins|True)):
        q=np.where(mk&ok[:,None],u,0).max(1); i=int(q.argmax()); j=int(np.where(mk[i],u[i],0).argmax()); q2=np.where(mk&ok[:,None],mid/fy[:,None],0); i2,j2=np.unravel_index(q2.argmax(),q2.shape)
        print(f'{s}, {lab}: section use {q[i]:.2f} in {pn[i]} {np.round(cen[i]).astype(int).tolist()} mid {mid[i,j]:.0f} bending {ben[i,j]:.0f} surface {face[i,j]:.0f}; highest mid {mid[i2,j2]:.0f} in {pn[i2]} {tk[i2]:.0f} mm {np.round(cen[i2]).astype(int).tolist()}; elements over 1: {int((q>1).sum())}')
