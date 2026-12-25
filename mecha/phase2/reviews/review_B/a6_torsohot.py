"""Method check of package A revision 6: torso fatigue. A's stored unit stresses and force histories as data; own balance, rainflow, joint finding.
Hot spot reading at the toe of crossing plates: 1.67 x stress at 0.4 t less 0.67 x at 1.0 t from the surface of the crossing plate (weld leg left out as in A). Question of the sister script a6_torsofat.py: which elements lie beside a butt joint between two plates in one plane (another thickness), and what class did they get? read_toe.py line 41 only sees plates that cross at an angle."""
import numpy as np,numba as nb,math
W='/tmp/claude-0/s/358939643665/scratchpad/A_legs_structure/w/fe/'
z=np.load(W+'torso60f.npz'); S=z['S']; nm=[str(q) for q in z['names']]; ix={n:k for k,n in enumerate(nm)}; res=z['res']; pl=z['pl']; pn=z['pn'][pl]; tk=z['t'][pl]; cen=z['cen']; n=len(pl)
# mesh from the solver input
X={}; E={}; mode=None
for l in open(W+'torso60f_step.inp'):
    if l[0]=='*':
        if l.startswith('*STEP'): break
        mode='N' if l.startswith('*NODE,') else 'E' if l.startswith('*ELEMENT') else None; continue
    if mode=='N': v=l.split(','); X[int(v[0])]=[float(q) for v_ in [v[1:4]] for q in v_]
    elif mode=='E': v=[int(q) for q in l.split(',')]; E[v[0]-1]=v[1:]
el=[E[k][:len(E[k])//2] for k in range(n)]; P=lambda k: np.array([X[i] for i in el[k]]); nr=np.array([np.cross(P(k)[1]-P(k)[0],P(k)[2]-P(k)[0]) for k in range(n)]); nr/=np.linalg.norm(nr,axis=1)[:,None]
edge={}
for k,e in enumerate(el):
    for a,b in zip(e,np.roll(e,-1)): edge.setdefault((min(a,b),max(a,b)),[]).append(k)
butt=np.zeros(n); cross=np.zeros(n,bool); step=np.zeros(n); bn={}
for (a,b),ks in edge.items():
    for k in ks:
        for m in ks:
            if m==k: continue
            c=abs(nr[k]@nr[m])
            if c<.94 : cross[k]=True
            elif pl[m]!=pl[k] and abs(tk[m]-tk[k])>.5: butt[k]=max(butt[k],tk[m]); bn[k]=(pn[m],float(tk[m]),(a,b))
@nb.njit
def rain(x,c):
    D=.737*c; L=.549*D; st=np.empty(len(x)); n=0; dm=0.
    for v in x:
        if n>1 and (st[n-1]-st[n-2])*(v-st[n-1])>=0: st[n-1]=v
        else: st[n]=v; n+=1
        while n>=4 and abs(st[n-2]-st[n-3])<=abs(st[n-3]-st[n-4]) and abs(st[n-2]-st[n-3])<=abs(st[n-1]-st[n-2]):
            r=abs(st[n-2]-st[n-3]); dm+=(r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.); st[n-3]=st[n-1]; n-=2
    for i in range(n-1): r=abs(st[i+1]-st[i]); dm+=.5*((r/c)**3/2e6 if r>D else ((r/D)**5/5e6 if r>L else 0.))
    return dm
import sys; q=np.load(sys.argv[1] if len(sys.argv)>1 else W+'arm_history.npz'); h=q['h']; un=q['unit']; TT=float(q['TT']); npose=36; reps=3000*3600/TT/npose; C=[]
for ks in (('shoulder L x',),('shoulder L z',),('shoulder R x',),('shoulder R z',),('shoulder L y','shoulder R y'),('lift L x','lift R x'),('lift L z','lift R z')):
    v=np.zeros(len(nm))
    for k in ks: v[ix[k]]=.01/len(ks)
    r=v@res
    for k in range(6): v[ix[f'ring {k}']]-=r[k]/(1e5 if k<3 else 1e8)
    C.append(v)
U=np.tensordot(np.array(C),S,1)[:,:,:,[0,2]]; an=np.arange(12)*math.pi/12; c,s=np.cos(an),np.sin(an); Q=(U[...,0,None]*c**2+U[...,1,None]*s**2+2*U[...,3,None]*c*s).reshape(7,n,-1)
rk=np.zeros((8,)+Q.shape[1:])
for i in range(len(h)): w,v=np.linalg.eigh(np.cov(h[i].T)); rk[i%8]+=(np.tensordot((v*np.sqrt(np.maximum(w,0))).T.astype(np.float32),Q,1)**2).sum(0)**2.5
rk=rk.max(0); bd=rk.argmax(1); top=rk.max(1); top[np.isin(pn,('hook ring','hook foot'))]=0
def dam(k,cat,t):
    s=Q[:,k,bd[k]].astype(float); d=np.zeros(8); cl=cat*min(1,(25/t)**.2)/1.35
    for i in range(len(h)):
        a=abs(un[i]@s); d[i%8]+=reps*rain(h[i]@s,cl)+40*3000/npose*rain(np.array([0,2**.5*91.7*a,0]),cl)+5*3000/npose*rain(np.array([0,1.3*141.4*a,0]),cl)
    return d.max(),d.mean()

from scipy.spatial import cKDTree
r3=math.sqrt(3); trees={p:(lambda e:(e,cKDTree(cen[e])))(np.nonzero(pl==p)[0]) for p in np.unique(pl)}
def at(p,x):
    """weights of the integration points of the element of plate p that holds point x"""
    e,t=trees[p]
    for k in e[t.query(x,k=min(12,len(e)))[1].ravel()]:
        c=P(k); m=len(c)
        if m==3:
            A=np.stack([c[1]-c[0],c[2]-c[0]],1); w,*_=np.linalg.lstsq(A,x-c[0],rcond=None); u,v=w
            if u>-.02 and v>-.02 and u+v<1.02: a,b=2*(u-1/6),2*(v-1/6); return k,np.array([1-a-b,a,b,0])
        else:
            u=v=0.
            for _ in range(12):
                N=np.array([(1-u)*(1-v),(1+u)*(1-v),(1+u)*(1+v),(1-u)*(1+v)])/4; du=np.array([-(1-v),(1-v),(1+v),-(1+v)])/4; dv=np.array([-(1-u),-(1+u),(1+u),(1-u)])/4; w,*_=np.linalg.lstsq(np.stack([du@c,dv@c],1),x-N@c,rcond=None); u+=w[0]; v+=w[1]
                if abs(u)>4 or abs(v)>4: break
            if max(abs(u),abs(v))<1.02: a,b=u*r3,v*r3; return k,np.array([(1-a)*(1-b),(1+a)*(1-b),(1-a)*(1+b),(1+a)*(1+b)])/4
    return None
V=[v*np.sqrt(np.maximum(w,0)) for w,v in (np.linalg.eigh(np.cov(x.T)) for x in h)]; Q4=Q.reshape(7,n,4,2,12); R=[]
for (a,b),ks in edge.items():
    for k in ks:
        o=[tk[m]/2 for m in ks if abs(nr[k]@nr[m])<.94]
        if not o or pn[k] in ('hook ring','hook foot'): continue
        A,B=np.array(X[a]),np.array(X[b]); t=(B-A)/np.linalg.norm(B-A); d=np.cross(nr[k],t); mid=(A+B)/2; d*=np.sign(d@(cen[k]-mid)); T=tk[k]; q0=[at(pl[k],mid+d*(max(o)+f*T)) for f in (.4,1.)]
        if q0[0] is None or q0[1] is None: continue
        s4,s1=[np.einsum('p,cpfd->cfd',w,Q4[:,e]) for e,w in q0]; hot=1.67*s4-.67*s1; rkk=np.zeros((8,2,12))
        for i in range(len(h)): rkk[i%8]+=((np.tensordot(V[i].T,hot,1))**2).sum(0)**2.5
        r=rkk.max(0); j=np.unravel_index(r.argmax(),r.shape); R.append((r[j]*T,k,hot[:,j[0],j[1]],mid+d*max(o),pn[[m for m in ks if abs(nr[k]@nr[m])<.94][0]]))
R.sort(key=lambda q:-q[0]); seen={}; print(len(R),'toe sides read')
for r,k,s,x,ot in R[:400]:
    if seen.setdefault(pn[k],0)>=1: continue
    seen[pn[k]]+=1; L=[]
    for cat in (100,90):
        cl=cat*min(1,(25/tk[k])**.2)/1.35; dd=np.zeros(8)
        for i in range(len(h)): u=abs(un[i]@s); dd[i%8]+=reps*rain(h[i]@s,cl)+40*3000/npose*rain(np.array([0,2**.5*91.7*u,0]),cl)+5*3000/npose*rain(np.array([0,1.3*141.4*u,0]),cl)
        L+=[3000/dd.max(),3000/dd.mean()]
    print(f'{pn[k]:26s} {tk[k]:.0f} mm at {ot:24s} toe {np.round(x).astype(int).tolist()} life class 100 {L[0]:.0f} h (mean line {L[1]:.0f}), class 90 {L[2]:.0f} h; range {max(np.ptp(h[i]@s) for i in range(len(h))):.0f} MPa')
