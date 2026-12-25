"""Method check of package A revision 6: torso fatigue. A's stored unit stresses and force histories as data; own balance, rainflow, joint finding.
Question: which elements lie beside a butt joint between two plates in one plane (another thickness), and what class did they get? read_toe.py line 41 only sees plates that cross at an angle."""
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
print('elements beside a butt joint in one plane:',int((butt>0).sum()),'of which not beside a crossing plate:',int(((butt>0)&~cross).sum()))
e=np.argsort(-top*(butt>0)); done={}
for k in e[:60]:
    key=(pn[k],bn[k][0])
    if done.setdefault(key,0)>=2: continue
    done[key]+=1; t=tk[k]; tmin=min(t,bn[k][1]); x=[X[i] for i in bn[k][2]]; dirn=np.array(x[1])-np.array(x[0])
    print(f'{pn[k]} {t:.0f} mm beside {bn[k][0]} {bn[k][1]:.0f} mm, {"crossing plate too" if cross[k] else "no crossing plate, class 125 in A"}, at {np.round(cen[k]).astype(int).tolist()}; life h at class 125 {3000/max(dam(k,125,t)[0],1e-3):.0f}, 100 {3000/max(dam(k,100,t)[0],1e-3):.0f}, 90 {3000/max(dam(k,90,tmin)[0],1e-3):.0f}, 80 {3000/max(dam(k,80,tmin)[0],1e-3):.0f}; mean of force lines at 90 {3000/max(dam(k,90,tmin)[1],1e-3):.0f}')
print('--- highest anywhere'); done={}
for k in np.argsort(-top)[:200]:
    if done.setdefault(pn[k],0)>=2: continue
    done[pn[k]]+=1; print(f'{pn[k]} {tk[k]:.0f} mm {np.round(cen[k]).astype(int).tolist()} cross {cross[k]} butt {bn.get(k,("-",))[0]} life at 125 {3000/dam(k,125,tk[k])[0]:.0f}, at 100 {3000/dam(k,100,tk[k])[0]:.0f}, at 90 {3000/dam(k,90,tk[k])[0]:.0f}, 100 mean line {3000/dam(k,100,tk[k])[1]:.0f}')
